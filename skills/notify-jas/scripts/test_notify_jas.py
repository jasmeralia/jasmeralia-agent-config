"""Local tests for notify_jas; no external requests or real credentials."""

import contextlib
import http.client
import io
import json
import os
import shutil
import ssl
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import notify_jas

TOKEN = "fakeApplicationTokenNeverPrint"
USER = "fakeUserKeyNeverPrint"
SCRIPT = Path(__file__).with_name("notify_jas.py")
RECEIPT = "rfaketestreceipt0123456789abcd"


class FakeServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.seen = []
        self.status = 200
        self.body = b'{"status":1,"request":"request-id"}'
        self.headers = {}
        self.delay = 0
        self.hang_up = False
        threading.Thread(
            target=self.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True
        ).start()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server_port}/"

    def handle_error(self, request, client_address):
        pass  # the client deliberately gives up in the timeout tests


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.server.seen.append(
            (self.command, self.path, self.rfile.read(length).decode())
        )
        time.sleep(self.server.delay)
        if self.server.hang_up:
            return
        self.send_response(self.server.status)
        for name, value in self.server.headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(self.server.body)))
        self.end_headers()
        self.wfile.write(self.server.body)

    do_GET = do_POST
    do_CONNECT = do_POST

    def log_message(self, *_):
        pass


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.cfg = self.tmp / "config.toml"
        self.write_config()
        # In-process tests must never be able to reach the real service.
        guard = patch.object(
            http.client.HTTPSConnection,
            "connect",
            side_effect=AssertionError("real network used"),
        )
        guard.start()
        self.addCleanup(guard.stop)

    def write_config(self, extra="", mode=0o600, path=None):
        path = path or self.cfg
        path.write_text(f'token = "{TOKEN}"\nuser = "{USER}"\n{extra}')
        path.chmod(mode)

    def server(self, **settings):
        instance = FakeServer()
        for name, value in settings.items():
            setattr(instance, name, value)
        self.addCleanup(instance.server_close)
        self.addCleanup(instance.shutdown)
        return instance

    def invoke(self, *argv, api=None, config=None, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        with (
            patch.dict(os.environ, {"NOTIFY_JAS_CONFIG": str(config or self.cfg)}),
            patch("sys.stdin", io.StringIO(stdin)),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            os.environ.pop("NOTIFY_JAS_API_URL", None)
            if api is not None:
                os.environ["NOTIFY_JAS_API_URL"] = api
            try:
                code = notify_jas.main(list(argv))
            except SystemExit as exc:
                code = exc.code
        self.assert_no_credentials(out.getvalue(), err.getvalue())
        return code, out.getvalue(), err.getvalue()

    def assert_no_credentials(self, *texts):
        for text in texts:
            self.assertNotIn(TOKEN, text)
            self.assertNotIn(USER, text)

    def run_script(self, *args, api, env=None, **kwargs):
        """Run the real executable, as an agent would."""
        script = self.tmp / "notify-jas"
        shutil.copyfile(SCRIPT, script)
        script.chmod(0o755)
        proc = subprocess.run(
            [str(script), *args],
            env={
                "HOME": str(self.tmp),
                "NOTIFY_JAS_CONFIG": str(self.cfg),
                "NOTIFY_JAS_API_URL": api,
                **(env or {}),
            },
            text=True,
            capture_output=True,
            timeout=30,
            **kwargs,
        )
        self.assert_no_credentials(proc.stdout, proc.stderr)
        self.assertNotIn("Traceback", proc.stdout + proc.stderr)
        return proc


class SendTests(Base):
    def test_success_reports_the_api_request_id(self):
        server = self.server()
        proc = self.run_script("--message", "hello", "--json", api=server.url)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            json.loads(proc.stdout),
            {
                "ok": True,
                "exit": 0,
                "delivery": "accepted",
                "priority": 0,
                "request": "request-id",
                "receipt": None,
                "error": None,
            },
        )
        [(method, path, body)] = server.seen
        self.assertEqual((method, path), ("POST", "/messages.json"))
        fields = dict(urllib.parse.parse_qsl(body))
        self.assertEqual(fields["token"], TOKEN)
        self.assertEqual(fields["user"], USER)
        self.assertEqual(fields["message"], "hello")
        self.assertNotIn("retry", fields)

    def test_priorities_emergency_defaults_and_overrides(self):
        server = self.server()

        def fields(*argv):
            server.seen.clear()
            code, _, err = self.invoke("--message", "x", *argv, api=server.url)
            self.assertEqual(code, 0, err)
            return dict(urllib.parse.parse_qsl(server.seen[0][2]))

        self.assertEqual(fields("--critical")["priority"], "1")
        sent = fields("--emergency")
        self.assertEqual(
            (sent["priority"], sent["retry"], sent["expire"]), ("2", "60", "600")
        )
        self.write_config('device = "phone"\nretry = 40\nexpire = 80\n')
        sent = fields("--emergency")
        self.assertEqual(
            (sent["device"], sent["retry"], sent["expire"]), ("phone", "40", "80")
        )
        sent = fields("--emergency", "--retry", "30", "--expire", "90")
        self.assertEqual((sent["retry"], sent["expire"]), ("30", "90"))

    def test_configured_priority_and_explicit_overrides(self):
        server = self.server()
        self.write_config('priority = "emergency"\nretry = 30\nexpire = 60\n')
        code, _, err = self.invoke("--message", "x", api=server.url)
        self.assertEqual(code, 0, err)
        fields = dict(urllib.parse.parse_qsl(server.seen[-1][2]))
        self.assertEqual(
            (fields["priority"], fields["retry"], fields["expire"]),
            ("2", "30", "60"),
        )
        server.seen.clear()
        code, _, err = self.invoke(
            "--message", "x", "--retry", "40", "--expire", "80", api=server.url
        )
        self.assertEqual(code, 0, err)
        fields = dict(urllib.parse.parse_qsl(server.seen[-1][2]))
        self.assertEqual(
            (fields["priority"], fields["retry"], fields["expire"]),
            ("2", "40", "80"),
        )

        server.seen.clear()
        code, _, err = self.invoke("--message", "x", "--normal", api=server.url)
        self.assertEqual(code, 0, err)
        fields = dict(urllib.parse.parse_qsl(server.seen[-1][2]))
        self.assertEqual(fields["priority"], "0")
        self.assertNotIn("retry", fields)

        server.seen.clear()
        code, out, err = self.invoke("--message", "x", "--dry-run", "--json")
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["priority"], 2)
        self.assertEqual(server.seen, [])

    def test_every_flag_overrides_every_configured_priority(self):
        server = self.server()
        flags = {"normal": "0", "critical": "1", "emergency": "2"}
        for configured in flags:
            self.write_config(f'priority = "{configured}"\n')
            for flag, expected in flags.items():
                with self.subTest(configured=configured, flag=flag):
                    server.seen.clear()
                    code, _, err = self.invoke(
                        "--message", "x", f"--{flag}", api=server.url
                    )
                    self.assertEqual(code, 0, err)
                    [(*_, body)] = server.seen
                    sent = dict(urllib.parse.parse_qsl(body))
                    self.assertEqual(sent["priority"], expected)
                    self.assertEqual("retry" in sent, flag == "emergency")

    def test_json_failure_reports_only_a_known_priority(self):
        server = self.server(status=400)
        self.write_config('priority = "critical"\n')
        code, out, _ = self.invoke("--message", "x", "--json", api=server.url)
        self.assertEqual((code, json.loads(out)["priority"]), (4, 1))
        for extra, expected in (([], None), (["--critical"], 1)):
            code, out, _ = self.invoke(
                "--message", "x", "--json", *extra, config=self.tmp / "absent"
            )
            self.assertEqual((code, json.loads(out)["priority"]), (3, expected))

    def test_configured_emergency_priority_prints_receipt(self):
        body = json.dumps({"status": 1, "receipt": RECEIPT}).encode()
        server = self.server(body=body)
        self.write_config('priority = "emergency"\n')
        code, out, err = self.invoke("--message", "x", api=server.url)
        self.assertEqual(code, 0, err)
        self.assertIn(f"receipt: {RECEIPT}", out)

    def test_dry_run_reports_configured_priority(self):
        self.write_config('priority = "critical"\n')
        code, out, err = self.invoke("--message", "x", "--dry-run")
        self.assertEqual(code, 0, err)
        self.assertIn("priority critical", out)

    def test_emergency_prints_receipt(self):
        body = json.dumps({"status": 1, "receipt": RECEIPT}).encode()
        server = self.server(body=body)
        code, out, _ = self.invoke("--message", "x", "--emergency", api=server.url)
        self.assertEqual(code, 0)
        self.assertIn(f"receipt: {RECEIPT}", out)

    def test_message_from_file_and_stdin(self):
        server = self.server()
        source = self.tmp / "message"
        source.write_text("from a file")
        self.assertEqual(
            self.invoke("--message-file", str(source), api=server.url)[0], 0
        )
        self.assertEqual(
            self.invoke("--message-file", "-", api=server.url, stdin="piped")[0], 0
        )
        self.assertEqual(
            [dict(urllib.parse.parse_qsl(body))["message"] for *_, body in server.seen],
            ["from a file", "piped"],
        )

    def test_dry_run_sends_nothing_and_does_not_claim_acceptance(self):
        with patch("socket.create_connection", side_effect=AssertionError("network")):
            code, out, err = self.invoke("--message", "x", "--dry-run", "--json")
            self.assertEqual(code, 0, err)
            result = json.loads(out)
            self.assertEqual(result["delivery"], "not_sent")
            self.assertTrue(result["dry_run"])
            code, out, _ = self.invoke("--message", "x", "--dry-run")
        self.assertIn("nothing sent", out)
        self.assertNotIn("Accepted", out)


class ValidationTests(Base):
    def assert_usage_error(self, *argv, expected=""):
        with patch("notify_jas.request", side_effect=AssertionError("sent")):
            code, out, err = self.invoke(*argv)
        self.assertEqual(code, 2, out + err)
        self.assertIn(expected, out + err)

    def test_flags(self):
        cases = [
            ([], "one of --message"),
            (["--message", "a", "--message-file", "b"], "not allowed with"),
            (["--message", "a", "--critical", "--emergency"], "not allowed with"),
            (["--message", "a", "--normal", "--emergency"], "not allowed with"),
            (["--message", "a", "--retry", "30"], "--retry is only valid"),
            (["--message", "a", "--expire", "60"], "--expire is only valid"),
            (["--message", "a", "--url-title", "t"], "--url-title requires"),
            (["--message", "a", "--url", "", "--url-title", "t"], "requires --url"),
            (["--message", "a", "--timeout", "0"], "timeout must be positive"),
            (["--message", "a", "--timeout", "nan"], "timeout must be positive"),
            (["--timeout", "-1", "check"], "timeout must be positive"),
            (["--message", "  \n"], "message is empty"),
            (["--message", "bad \udcff byte"], "not valid UTF-8"),
            (["--message-file", str(self.tmp / "absent")], "could not read"),
            (["--message", "a", "check"], "--message cannot be used with check"),
            (["--dry-run", "cancel", RECEIPT], "--dry-run cannot be used"),
            (["--emergency", "receipt", RECEIPT], "--emergency cannot be used"),
        ]
        for argv, expected in cases:
            with self.subTest(argv=argv):
                self.assert_usage_error(*argv, expected=expected)

    def test_non_utf8_message_file(self):
        source = self.tmp / "binary"
        source.write_bytes(b"\xff\xfe")
        self.assert_usage_error(
            "--message-file", str(source), expected="could not read"
        )

    def test_character_limits_are_exact(self):
        url = ["--message", "x", "--url"]
        cases = [
            (["--message"], 1024),
            (["--message", "x", "--title"], 250),
            (url, 512),
            ([*url, "https://example.test", "--url-title"], 100),
        ]
        for prefix, limit in cases:
            with self.subTest(limit=limit):
                code, _, err = self.invoke("--dry-run", *prefix, "a" * limit)
                self.assertEqual(code, 0, err)
                self.assert_usage_error(
                    *prefix, "a" * (limit + 1), expected="exceeds the API limit"
                )
        self.assert_usage_error(
            "--message-file", "/dev/zero", expected="exceeds the API limit"
        )

    def test_emergency_bounds(self):
        for retry, expire in ((29, 600), (60, 0), (300, 10801), (30, 1530)):
            with self.subTest(retry=retry, expire=expire):
                self.assert_usage_error(
                    "--message",
                    "x",
                    "--emergency",
                    "--retry",
                    str(retry),
                    "--expire",
                    str(expire),
                    expected="invalid emergency",
                )
        for retry, expire in ((30, 1), (30, 1500), (216, 10800)):
            with self.subTest(retry=retry, expire=expire):
                code, _, err = self.invoke(
                    "--message",
                    "x",
                    "--emergency",
                    "--dry-run",
                    "--retry",
                    str(retry),
                    "--expire",
                    str(expire),
                )
                self.assertEqual(code, 0, err)

    def test_configured_emergency_bounds(self):
        for retry, expire in ((29, 600), (60, 0), (300, 10801), (30, 1530)):
            with self.subTest(retry=retry, expire=expire):
                self.write_config(
                    f'priority = "emergency"\nretry = {retry}\nexpire = {expire}\n'
                )
                self.assert_usage_error("--message", "x", expected="invalid emergency")


class FailureTests(Base):
    def test_api_responses_map_to_exit_codes_with_a_single_request(self):
        cases = [
            (400, b'{"errors":["bad user"],"status":0}', 4, "not_sent"),
            (400, b'{"errors":[]}', 4, "not_sent"),
            (403, b"<html>", 4, "not_sent"),
            (200, b'{"status":0}', 4, "not_sent"),
            (429, b'{"errors":["over limit"]}', 5, "not_sent"),
            (500, b"oops", 7, "unknown"),
            (503, b'{"errors":["down"]}', 7, "unknown"),
            (200, b"<html>captive portal</html>", 7, "unknown"),
            (200, b"[1]", 7, "unknown"),
        ]
        for status, body, expected, delivery in cases:
            with self.subTest(status=status, body=body):
                server = self.server(status=status, body=body)
                proc = self.run_script("--message", "x", "--json", api=server.url)
                self.assertEqual(proc.returncode, expected, proc.stdout)
                result = json.loads(proc.stdout)
                self.assertEqual(
                    (result["ok"], result["exit"], result["delivery"]),
                    (False, expected, delivery),
                )
                self.assertEqual(len(server.seen), 1)

    def test_echoed_credentials_are_redacted(self):
        body = json.dumps({"errors": [TOKEN, USER], "request": TOKEN, "status": 0})
        server = self.server(status=400, body=body.encode())
        for extra in ([], ["--json"]):
            proc = self.run_script("--message", "x", *extra, api=server.url)
            self.assertEqual(proc.returncode, 4)
            self.assertIn("[redacted]", proc.stdout + proc.stderr)

    def test_redirect_is_not_followed(self):
        other = self.server()
        server = self.server(status=307, headers={"Location": other.url + "steal"})
        proc = self.run_script("--message", "x", api=server.url)
        self.assertEqual(proc.returncode, 4, proc.stderr)
        self.assertEqual(len(server.seen), 1)
        self.assertEqual(other.seen, [])

    def test_environment_proxies_are_ignored(self):
        proxy = self.server()
        server = self.server()
        names = ("http_proxy", "https_proxy", "all_proxy")
        env = {name: proxy.url for name in names}
        env.update({name.upper(): proxy.url for name in names})
        proc = self.run_script("--message", "x", api=server.url, env=env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proxy.seen, [])
        self.assertEqual(len(server.seen), 1)

    def test_default_api_is_verified_tls_direct_to_pushover_despite_proxies(self):
        seen = []

        def connect(connection):
            context = connection._context
            seen.append(
                (
                    connection.host,
                    connection.port,
                    connection._tunnel_host,
                    context.verify_mode,
                    context.check_hostname,
                )
            )
            raise OSError("offline")

        with (
            patch.object(http.client.HTTPSConnection, "connect", connect),
            patch.dict(os.environ, {"https_proxy": "http://proxy.invalid:3128"}),
        ):
            code, _, _ = self.invoke("--message", "x")
        self.assertEqual(code, 6)
        self.assertEqual(
            seen, [("api.pushover.net", 443, None, ssl.CERT_REQUIRED, True)]
        )

    def test_failures_while_connecting_are_not_sent(self):
        failures = (
            OSError(101, "network unreachable"),
            TimeoutError("connect timed out"),
            ssl.SSLCertVerificationError("bad certificate"),
            ConnectionResetError("reset during handshake"),
        )
        for failure in failures:
            with (
                self.subTest(failure=type(failure).__name__),
                patch.object(
                    http.client.HTTPSConnection, "connect", side_effect=failure
                ),
            ):
                code, out, _ = self.invoke("--message", "x", "--json")
                self.assertEqual(code, 6)
                self.assertEqual(json.loads(out)["delivery"], "not_sent")

    def test_refused_connection_is_not_sent(self):
        server = FakeServer()
        url = server.url
        server.shutdown()
        server.server_close()
        proc = self.run_script("--message", "x", api=url)
        self.assertEqual(proc.returncode, 6, proc.stderr)

    def test_failures_after_sending_are_delivery_unknown(self):
        for settings, extra in (
            ({"hang_up": True}, []),
            ({"delay": 1}, ["--timeout", "0.2"]),
        ):
            with self.subTest(settings=settings):
                server = self.server(**settings)
                proc = self.run_script(
                    "--message", "x", "--json", *extra, api=server.url
                )
                self.assertEqual(proc.returncode, 7, proc.stdout)
                self.assertEqual(json.loads(proc.stdout)["delivery"], "unknown")
                self.assertEqual(len(server.seen), 1)

    def test_tls_error_after_sending_is_delivery_unknown(self):
        server = self.server()
        with patch.object(
            http.client.HTTPConnection,
            "getresponse",
            side_effect=ssl.SSLError("bad record"),
        ):
            code, _, _ = self.invoke("--message", "x", api=server.url)
        self.assertEqual(code, 7)

    def test_unexpected_error_gives_no_traceback(self):
        deep = b"[" * 100000
        server = self.server(body=deep)
        proc = self.run_script("--message", "x", api=server.url)
        self.assertEqual(proc.returncode, 7)
        self.assertIn("delivery unknown", proc.stderr)

    def test_api_override_only_allows_ipv4_loopback_http(self):
        cases = [
            "",
            "http://localhost/",
            "http://127.0.0.2/",
            "http://[::1]/",
            "http://127.0.0.1.example.com/",
            "http://user:pass@127.0.0.1/",
            "http://127.0.0.1@example.com/",
            "http://127.0.0.1:80@example.com/",
            "http://127.0.0.1\\@example.com/",
            "http://127.0.0.1%40example.com/",
            "http://127.0.0.1:99999/",
            "http://127.0.0.1/path",
            "http://127.0.0.1/?q=1",
            "http://127.0.0.1/#f",
            "https://127.0.0.1/",
            "file:///tmp/x",
        ]
        for value in cases:
            with self.subTest(value=value), patch("notify_jas.request") as mocked:
                code, _, _ = self.invoke("--message", "x", api=value)
                self.assertEqual(code, 2)
                mocked.assert_not_called()


class ConfigTests(Base):
    def assert_config_error(self, config=None, expected=""):
        with patch("notify_jas.request", side_effect=AssertionError("sent")):
            code, _, err = self.invoke("--message", "x", config=config)
        self.assertEqual(code, 3, err)
        self.assertIn(expected, err)

    def test_group_or_world_access_is_refused(self):
        for mode in (0o640, 0o620, 0o604, 0o644, 0o666):
            with self.subTest(mode=oct(mode)):
                self.cfg.chmod(mode)
                self.assert_config_error(expected="chmod 600")

    def test_missing_malformed_or_wrongly_typed(self):
        self.assert_config_error(self.tmp / "absent", "missing or unreadable")
        self.assert_config_error(self.tmp, "missing or unreadable")
        for content in (
            b"not toml = [",
            b"\xff",
            f'token = "{TOKEN}"\n'.encode(),
            f'token = 3\nuser = "{USER}"\n'.encode(),
            f'token = "{TOKEN}"\nuser = "{USER}"\ndevice = 1\n'.encode(),
            f'token = "{TOKEN}"\nuser = "{USER}"\nretry = "60"\n'.encode(),
            f'token = "{TOKEN}"\nuser = "{USER}"\nexpire = true\n'.encode(),
            f'token = "{TOKEN}"\nuser = "{USER}"\npriority = "urgent"\n'.encode(),
            f'token = "{TOKEN}"\nuser = "{USER}"\npriority = 1\n'.encode(),
        ):
            with self.subTest(content=content):
                self.cfg.write_bytes(content)
                self.assert_config_error()

    @unittest.skipIf(os.geteuid() == 0, "root can read any file")
    def test_unreadable(self):
        self.cfg.chmod(0)
        self.assert_config_error(expected="missing or unreadable")


class FollowUpTests(Base):
    def test_check_lists_devices(self):
        body = b'{"status":1,"devices":["iphone"],"licenses":["iOS"]}'
        server = self.server(body=body)
        self.write_config('device = "iphone"\n')
        code, out, _ = self.invoke("check", api=server.url)
        self.assertEqual(code, 0)
        self.assertIn("Active devices: iphone", out)
        [(method, path, sent)] = server.seen
        self.assertEqual((method, path), ("POST", "/users/validate.json"))
        self.assertEqual(
            dict(urllib.parse.parse_qsl(sent)),
            {"token": TOKEN, "user": USER, "device": "iphone"},
        )

    def test_receipt_is_a_get_with_only_the_token(self):
        body = json.dumps(
            {"status": 1, "acknowledged": 1, "acknowledged_by": USER, "expired": 0}
        ).encode()
        server = self.server(body=body)
        proc = self.run_script("receipt", RECEIPT, api=server.url)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("acknowledged: 1", proc.stdout)
        self.assertEqual(
            server.seen,
            [("GET", f"/receipts/{RECEIPT}.json?token={TOKEN}", "")],
        )
        proc = self.run_script("receipt", RECEIPT, "--json", api=server.url)
        result = json.loads(proc.stdout)
        self.assertEqual(result["acknowledged_by"], "[redacted]")

    def test_cancel_uses_the_documented_path(self):
        server = self.server()
        proc = self.run_script("cancel", RECEIPT, api=server.url)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(
            server.seen,
            [("POST", f"/receipts/{RECEIPT}/cancel.json", f"token={TOKEN}")],
        )

    def test_receipt_cannot_alter_the_request_path(self):
        for value in ("../users/validate", "a?b=1", "a#b", "a b", ""):
            with self.subTest(value=value), patch("notify_jas.request") as mocked:
                for command in ("receipt", "cancel"):
                    self.assertEqual(self.invoke(command, value)[0], 2)
                mocked.assert_not_called()

    def test_options_before_the_subcommand_are_kept(self):
        server = self.server()
        other = self.tmp / "other.toml"
        self.write_config(path=other)
        code, out, err = self.invoke(
            "--json",
            "--config",
            str(other),
            "check",
            api=server.url,
            config=self.tmp / "absent",
        )
        self.assertEqual(code, 0, err)
        self.assertTrue(json.loads(out)["ok"])
        server.delay = 1
        code, _, _ = self.invoke("--timeout", "0.2", "check", api=server.url)
        self.assertEqual(code, 7)


class ConfiguredPriorityTests(Base):
    def test_follow_up_commands_work_whatever_the_default_priority(self):
        server = self.server()
        for value in ('"emergency"', '"urgent"', "2", "[]"):
            self.write_config(f"priority = {value}\nretry = 1\n")
            for argv in (["check"], ["receipt", RECEIPT], ["cancel", RECEIPT]):
                with self.subTest(value=value, command=argv[0]):
                    server.seen.clear()
                    code, _, err = self.invoke(*argv, api=server.url)
                    self.assertEqual(code, 0, err)
                    self.assertEqual(len(server.seen), 1)

    def test_invalid_priority_stops_every_send(self):
        self.write_config('priority = "urgent"\n')
        for extra in ([], ["--normal"], ["--emergency"], ["--dry-run"]):
            with (
                self.subTest(extra=extra),
                patch("notify_jas.request", side_effect=AssertionError("sent")),
            ):
                code, _, err = self.invoke("--message", "x", *extra)
                self.assertEqual(code, 3, err)
                self.assertIn("config priority", err)


class ConfigureTests(Base):
    def test_writes_private_file_and_keeps_optional_settings(self):
        target = self.tmp / "new/dir/config.toml"
        with patch("getpass.getpass", side_effect=["NewToken1", "NewUser2"]):
            code, _, err = self.invoke("configure", "--config", str(target))
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)
        self.assertEqual(target.read_text(), 'token = "NewToken1"\nuser = "NewUser2"\n')
        self.write_config('device = "phone"\nretry = 40\npriority = "critical"\n')
        with patch("getpass.getpass", side_effect=[TOKEN, USER]):
            self.assertEqual(self.invoke("configure")[0], 0)
        saved = notify_jas.load_config(self.cfg)
        self.assertEqual((saved["device"], saved["retry"]), ("phone", 40))
        self.assertEqual(saved["priority"], "critical")
        self.assertEqual(list(self.tmp.glob(".config-*")), [])

    def test_drops_only_the_invalid_settings(self):
        for value in ('"urgent"', "1979-05-27", "{ a = 1 }"):
            with self.subTest(value=value):
                self.write_config(f'device = "phone"\nretry = 40\npriority = {value}\n')
                with patch("getpass.getpass", side_effect=[TOKEN, USER]):
                    code, _, err = self.invoke("configure")
                self.assertEqual(code, 0, err)
                self.assertIn("Not keeping priority", err)
                saved = notify_jas.load_config(self.cfg)
                self.assertEqual(
                    saved,
                    {"token": TOKEN, "user": USER, "device": "phone", "retry": 40},
                )

    def test_replaces_a_permissive_file_with_a_private_one(self):
        self.cfg.chmod(0o644)
        with patch("getpass.getpass", side_effect=[TOKEN, USER]):
            code, _, err = self.invoke("configure")
        self.assertEqual(code, 0, err)
        self.assertIn("Not keeping previous settings", err)
        self.assertEqual(self.cfg.stat().st_mode & 0o777, 0o600)

    def test_rejects_blank_or_malformed_keys_without_writing(self):
        before = self.cfg.read_text()
        for values in (["", USER], [TOKEN, "has space"]):
            with patch("getpass.getpass", side_effect=values):
                self.assertEqual(self.invoke("configure")[0], 2)
        self.assertEqual(self.cfg.read_text(), before)

    def test_refuses_to_read_secrets_without_a_terminal(self):
        before = self.cfg.read_text()
        proc = self.run_script(
            "configure",
            api="http://127.0.0.1:1/",
            input=f"{TOKEN}\n{USER}\n",
            start_new_session=True,  # no controlling terminal
        )
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("interactive terminal", proc.stderr)
        self.assertEqual(self.cfg.read_text(), before)


class InstallTests(Base):
    ROOT = SCRIPT.parents[3]

    def install(self):
        return subprocess.run(
            ["make", "-C", str(self.ROOT), "install-notify", f"HOME={self.tmp}"],
            capture_output=True,
            text=True,
        )

    def test_installs_copies_and_leaves_other_skills_alone(self):
        other = self.tmp / ".claude/skills/other/SKILL.md"
        other.parent.mkdir(parents=True)
        other.write_text("unrelated")
        for _ in range(2):  # reinstalling must work
            result = self.install()
            self.assertEqual(result.returncode, 0, result.stderr)
        link = self.tmp / ".local/bin/notify-jas"
        self.assertEqual(
            link.resolve(), (self.tmp / ".local/share/notify-jas/notify-jas").resolve()
        )
        self.assertTrue(os.access(link, os.X_OK))
        self.assertEqual(link.read_bytes(), SCRIPT.read_bytes())
        for root in (".agents", ".claude"):
            skill = self.tmp / root / "skills/notify-jas"
            self.assertEqual(
                sorted(
                    str(p.relative_to(skill)) for p in skill.rglob("*") if p.is_file()
                ),
                ["SKILL.md", "scripts/notify_jas.py"],
            )
        self.assertEqual(other.read_text(), "unrelated")

    def test_refuses_to_replace_things_it_did_not_create(self):
        elsewhere = self.tmp / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "SKILL.md").write_text("someone else's")
        skill = self.tmp / ".claude/skills/notify-jas"
        skill.parent.mkdir(parents=True)
        skill.symlink_to(elsewhere)
        self.assertNotEqual(self.install().returncode, 0)
        self.assertEqual((elsewhere / "SKILL.md").read_text(), "someone else's")
        self.assertFalse((self.tmp / ".local").exists())

        skill.unlink()
        command = self.tmp / ".local/bin/notify-jas"
        command.parent.mkdir(parents=True)
        command.write_text("a different program")
        self.assertNotEqual(self.install().returncode, 0)
        self.assertEqual(command.read_text(), "a different program")


if __name__ == "__main__":
    unittest.main()
