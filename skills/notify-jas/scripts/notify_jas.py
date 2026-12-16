#!/usr/bin/python3
"""Send agent notifications through the Pushover API."""

import argparse
import getpass
import http.client
import json
import math
import os
import re
import socket
import stat
import sys
import tempfile
import tomllib
import urllib.parse
import warnings
from pathlib import Path

API = "https://api.pushover.net/1/"
CONFIG = Path.home() / ".config/notify-jas/config.toml"
# The only accepted NOTIFY_JAS_API_URL form (tests). Matching the whole string
# leaves no room for userinfo or parser disagreements about the real host.
LOOPBACK_OVERRIDE = re.compile(r"http://127\.0\.0\.1(:[0-9]{1,5})?/?")
RECEIPT = re.compile(r"[A-Za-z0-9_-]{1,64}")
KEY = re.compile(r"[A-Za-z0-9]+")
MAX_MESSAGE_READ = 4096
MAX_RESPONSE = 1 << 20
SEND_OPTIONS = (
    "title",
    "message",
    "message_file",
    "critical",
    "emergency",
    "normal",
    "url",
    "url_title",
    "retry",
    "expire",
    "dry_run",
)
PRIORITIES = {"normal": 0, "critical": 1, "emergency": 2}


class Failure(Exception):
    def __init__(self, code, message, delivery="not_sent", request_id=None):
        super().__init__(message)
        self.code, self.delivery, self.request_id = code, delivery, request_id


def parser():
    p = argparse.ArgumentParser(
        prog="notify-jas",
        description="Priority defaults to config priority, or normal when unset.",
    )
    p.add_argument("--title", help="default: hostname")
    message = p.add_mutually_exclusive_group()
    message.add_argument("--message")
    message.add_argument("--message-file", help="path, or - for stdin")
    priority = p.add_mutually_exclusive_group()
    priority.add_argument(
        "--normal", action="store_true", help="priority 0; override the config"
    )
    priority.add_argument(
        "--critical", action="store_true", help="priority 1; override the config"
    )
    priority.add_argument(
        "--emergency", action="store_true", help="priority 2; override the config"
    )
    p.add_argument("--url")
    p.add_argument("--url-title")
    p.add_argument("--retry", type=int, help="emergency only; default 60")
    p.add_argument("--expire", type=int, help="emergency only; default 600")
    p.add_argument("--json", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--timeout", type=float, default=15)
    p.add_argument("--config")
    sub = p.add_subparsers(dest="command")
    for name in ("configure", "check", "receipt", "cancel"):
        command = sub.add_parser(name)
        if name in ("receipt", "cancel"):
            command.add_argument("receipt")
        # SUPPRESS keeps a value given before the subcommand from being
        # overwritten by the subparser's default.
        command.add_argument("--config", default=argparse.SUPPRESS)
        if name != "configure":
            command.add_argument("--timeout", type=float, default=argparse.SUPPRESS)
            command.add_argument(
                "--json", action="store_true", default=argparse.SUPPRESS
            )
    return p


def request(method, url, params, timeout=15):
    """Make exactly one request and return the accepted response body.

    http.client is used directly so that there are no retries, no redirects and
    no environment proxies: the credentials only ever go to the host in `url`.
    Connecting is separate from sending, so that only failures from before
    anything was sent are reported as safe to retry.
    """
    parts = urllib.parse.urlsplit(url)
    connection_class = (
        http.client.HTTPSConnection
        if parts.scheme == "https"
        else http.client.HTTPConnection
    )
    encoded = urllib.parse.urlencode(params)
    target, body, headers = parts.path, None, {}
    if method == "GET":
        target += "?" + encoded
    else:
        body = encoded.encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    connection = connection_class(parts.hostname, parts.port, timeout=timeout)
    try:
        try:
            connection.connect()
        except (OSError, http.client.HTTPException):
            raise Failure(
                6, "not sent: could not connect (DNS, network or TLS)"
            ) from None
        try:
            connection.request(method, target, body, headers)
            response = connection.getresponse()
        except (OSError, http.client.HTTPException):
            raise Failure(
                7,
                "delivery unknown: connection failed after sending began",
                "unknown",
            ) from None
        status = response.status
        try:
            raw = response.read(MAX_RESPONSE)
        except (OSError, http.client.HTTPException):
            raw = b""
    finally:
        connection.close()
    return interpret(status, raw)


def interpret(status, raw):
    try:
        info = json.loads(raw)
    except ValueError:
        info = None
    if not isinstance(info, dict):
        info = {}
    errors = info.get("errors")
    if isinstance(errors, list) and errors:
        detail = "; ".join(str(item) for item in errors)
    else:
        detail = f"HTTP {status}"
    request_id = info.get("request")
    if status == 429:
        raise Failure(5, f"rate limited: {detail}", request_id=request_id)
    if status >= 500:
        raise Failure(
            7, f"delivery unknown: {detail}", "unknown", request_id=request_id
        )
    if not 200 <= status < 300:
        raise Failure(4, f"rejected by the API: {detail}", request_id=request_id)
    if "status" not in info:
        raise Failure(7, "delivery unknown: unreadable API response", "unknown")
    if info["status"] != 1:
        raise Failure(4, f"rejected by the API: {detail}", request_id=request_id)
    return info


def api_base():
    override = os.environ.get("NOTIFY_JAS_API_URL")
    if override is None:
        return API
    match = LOOPBACK_OVERRIDE.fullmatch(override)
    if not match or (match[1] and int(match[1][1:]) > 65535):
        raise Failure(2, "NOTIFY_JAS_API_URL must be http://127.0.0.1[:port]/")
    return override.rstrip("/") + "/"


def redact(value, secrets):
    """Remove configured credentials from any text that may be displayed."""
    if isinstance(value, str):
        for secret in secrets:
            value = value.replace(secret, "[redacted]")
        return value
    if isinstance(value, list):
        return [redact(item, secrets) for item in value]
    if isinstance(value, dict):
        return {key: redact(item, secrets) for key, item in value.items()}
    return value


def config_path(args):
    chosen = args.config or os.environ.get("NOTIFY_JAS_CONFIG")
    return Path(chosen).expanduser() if chosen else CONFIG


def setting_error(name, value):
    """Why an optional config setting is unusable, or None if it is fine."""
    if name == "device" and (not isinstance(value, str) or not value):
        return "config device must be a non-empty string"
    if name in ("retry", "expire") and type(value) is not int:
        return f"config {name} must be an integer"
    if name == "priority" and (not isinstance(value, str) or value not in PRIORITIES):
        return "config priority must be normal, critical, or emergency"
    return None


def read_config(path):
    """Parse a private config file without checking its settings."""
    try:
        with open(path, "rb") as handle:
            # Check the file that was opened, not whatever the path names later.
            mode = os.fstat(handle.fileno()).st_mode
            if not stat.S_ISREG(mode):
                raise Failure(3, "config is not a regular file")
            if mode & 0o077:
                raise Failure(
                    3, "config must not be accessible to group or others (chmod 600)"
                )
            return tomllib.load(handle)
    except OSError:
        raise Failure(3, "config missing or unreadable") from None
    except ValueError:  # invalid TOML or not UTF-8
        raise Failure(3, "invalid config") from None


def load_config(path):
    cfg = read_config(path)
    for name in ("token", "user"):
        if not isinstance(cfg.get(name), str) or not cfg[name]:
            raise Failure(3, "config missing credentials")
    # priority is checked when sending: a bad one must not stop check or cancel.
    for name in ("device", "retry", "expire"):
        if name in cfg and (error := setting_error(name, cfg[name])):
            raise Failure(3, error)
    return cfg


def configure(path):
    with warnings.catch_warnings():
        # Without a terminal getpass would fall back to reading echoed input.
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            token = getpass.getpass("Application token: ").strip()
            user = getpass.getpass("User key: ").strip()
        except (getpass.GetPassWarning, EOFError):
            raise Failure(
                2, "configure needs an interactive terminal with hidden input"
            ) from None
        except KeyboardInterrupt:
            raise Failure(2, "cancelled; nothing written") from None
    if not KEY.fullmatch(token) or not KEY.fullmatch(user):
        raise Failure(2, "token and user key must be letters and digits only")
    try:
        previous = read_config(path)
    except Failure as exc:
        previous = {}
        if os.path.exists(path):
            print(f"Not keeping previous settings: {exc}", file=sys.stderr)
    values = {"token": token, "user": user}
    for name in ("device", "retry", "expire", "priority"):
        if name not in previous:
            continue
        if error := setting_error(name, previous[name]):
            print(f"Not keeping {name}: {error}", file=sys.stderr)
        else:
            values[name] = previous[name]
    text = "".join(f"{key} = {json.dumps(value)}\n" for key, value in values.items())
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        # mkstemp creates the file 0600, so the secrets are never more exposed.
        descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".config-")
        try:
            with os.fdopen(descriptor, "w") as handle:
                handle.write(text)
            os.replace(temporary, path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
    except OSError:
        raise Failure(3, "could not write config") from None
    print(f"Saved {path}")


def read_message(args):
    if args.message is not None:
        return args.message
    if args.message_file is None:
        raise Failure(2, "one of --message or --message-file is required")
    try:
        if args.message_file == "-":
            return sys.stdin.read(MAX_MESSAGE_READ)
        with open(args.message_file, encoding="utf-8") as handle:
            return handle.read(MAX_MESSAGE_READ)
    except (OSError, ValueError):
        raise Failure(2, "could not read message file") from None


def flag_priority(args):
    """The priority a command-line flag asks for, or None."""
    return next((n for name, n in PRIORITIES.items() if getattr(args, name)), None)


def effective_priority(args, cfg):
    """The flag's priority, else the configured default."""
    configured = cfg.get("priority", "normal")
    if error := setting_error("priority", configured):
        raise Failure(3, error)
    flag = flag_priority(args)
    return PRIORITIES[configured] if flag is None else flag


def message_values(args, cfg):
    """Validate the send options and return the API fields, without credentials."""
    args.priority = priority = effective_priority(args, cfg)
    for name in ("retry", "expire"):
        if getattr(args, name) is not None and priority != 2:
            raise Failure(2, f"--{name} is only valid with emergency priority")
    if args.url_title is not None and not args.url:
        raise Failure(2, "--url-title requires --url")
    message = read_message(args)
    if not message.strip():
        raise Failure(2, "message is empty")
    values = {
        "title": socket.gethostname() if args.title is None else args.title,
        "message": message,
        "priority": priority,
    }
    if args.url:
        values["url"] = args.url
    if args.url_title:
        values["url_title"] = args.url_title
    for name, limit in (
        ("message", 1024),
        ("title", 250),
        ("url", 512),
        ("url_title", 100),
    ):
        value = values.get(name, "")
        if len(value) > limit:
            raise Failure(2, f"{name} exceeds the API limit of {limit} characters")
        try:
            value.encode("utf-8")
        except UnicodeError:
            raise Failure(2, f"{name} is not valid UTF-8") from None
    if "device" in cfg:
        values["device"] = cfg["device"]
    if priority == PRIORITIES["emergency"]:
        retry = args.retry if args.retry is not None else cfg.get("retry", 60)
        expire = args.expire if args.expire is not None else cfg.get("expire", 600)
        if retry < 30 or not 1 <= expire <= 10800 or expire // retry > 50:
            raise Failure(
                2,
                "invalid emergency retry/expire: retry must be at least 30, expire "
                "1 to 10800, and expire/retry at most 50 (Pushover stops after 50)",
            )
        values.update(retry=retry, expire=expire)
    return values


def send(args, cfg, secrets):
    values = message_values(args, cfg)
    result = {}
    if not args.dry_run:
        result = request(
            "POST",
            api_base() + "messages.json",
            {"token": cfg["token"], "user": cfg["user"], **values},
            args.timeout,
        )
    output = redact(
        {
            "ok": True,
            "exit": 0,
            "delivery": "not_sent" if args.dry_run else "accepted",
            "priority": values["priority"],
            "request": result.get("request"),
            "receipt": result.get("receipt"),
            "error": None,
        },
        secrets,
    )
    if args.json:
        print(json.dumps({**output, "dry_run": True} if args.dry_run else output))
    elif args.dry_run:
        level = next(
            name for name, value in PRIORITIES.items() if value == values["priority"]
        )
        print(f"Dry run: priority {level}; input is valid; nothing sent")
    elif output["receipt"]:
        print(f"Accepted by Pushover; receipt: {output['receipt']}")
    else:
        print("Accepted by Pushover")


def follow_up(args, cfg, secrets):
    """The check, receipt and cancel commands."""
    token = {"token": cfg["token"]}
    if args.command == "check":
        params = {**token, "user": cfg["user"]}
        if "device" in cfg:
            params["device"] = cfg["device"]
        method, endpoint = "POST", "users/validate.json"
    else:
        if not RECEIPT.fullmatch(args.receipt):
            raise Failure(2, "invalid receipt")
        params = token
        if args.command == "receipt":
            method, endpoint = "GET", f"receipts/{args.receipt}.json"
        else:
            method, endpoint = "POST", f"receipts/{args.receipt}/cancel.json"
    result = redact(
        request(method, api_base() + endpoint, params, args.timeout), secrets
    )
    if args.json:
        print(json.dumps({"ok": True, "exit": 0, **result}))
    elif args.command == "check":
        devices = ", ".join(map(str, result.get("devices") or [])) or "none listed"
        licenses = ", ".join(map(str, result.get("licenses") or [])) or "none listed"
        print(f"Credentials valid\nActive devices: {devices}\nLicenses: {licenses}")
    elif args.command == "receipt":
        for name in (
            "acknowledged",
            "acknowledged_at",
            "acknowledged_by_device",
            "last_delivered_at",
            "expired",
            "expires_at",
        ):
            print(f"{name}: {result.get(name, 'not reported')}")
    else:
        print("Emergency retries cancelled")


def run(args, secrets):
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        raise Failure(2, "timeout must be positive")
    if args.command:
        # Otherwise `--message text check` would silently send nothing.
        for name in SEND_OPTIONS:
            value = getattr(args, name)
            if value is not None and value is not False:
                option = name.replace("_", "-")
                raise Failure(2, f"--{option} cannot be used with {args.command}")
    if args.command == "configure":
        configure(config_path(args))
        return
    cfg = load_config(config_path(args))
    secrets.extend((cfg["token"], cfg["user"]))
    if args.command:
        follow_up(args, cfg, secrets)
    else:
        send(args, cfg, secrets)


def report_failure(exc, args, secrets):
    message = redact(str(exc), secrets)
    if args.json:
        priority = None
        if not args.command:
            # None when it failed before the configured default was known.
            priority = getattr(args, "priority", flag_priority(args))
        print(
            json.dumps(
                redact(
                    {
                        "ok": False,
                        "exit": exc.code,
                        "delivery": exc.delivery,
                        "priority": priority,
                        "request": exc.request_id,
                        "receipt": None,
                        "error": message,
                    },
                    secrets,
                )
            )
        )
    else:
        print(message, file=sys.stderr)
    return exc.code


def main(argv=None):
    args = parser().parse_args(argv)
    secrets = []
    try:
        run(args, secrets)
    except Failure as exc:
        return report_failure(exc, args, secrets)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (Exception, KeyboardInterrupt):
        # Never emit a traceback: unexpected library errors can contain request
        # details, response bodies, or other values derived from credentials.
        print(
            json.dumps(
                {
                    "ok": False,
                    "exit": 7,
                    "delivery": "unknown",
                    "error": "interrupted or unexpected error; delivery unknown",
                }
            ),
            file=sys.stderr,
        )
        sys.exit(7)
