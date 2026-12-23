# jasmeralia-agent-config

Morgan/Jasmeralia's Claude Code / Codex / Cursor hook conventions, packaged
as installable plugins, plus standalone skills for new repository setup, code
review and push notifications.

Pattern: `hooks/hooks.json` declares the automation, `scripts/` holds
whatever the hooks shell out to, and a marketplace manifest declares the
plugin(s) this repo distributes.

## Plugins

| Plugin | Audience | Description |
|---|---|---|
| [`jasmeralia-general-hooks`](plugins/jasmeralia-general-hooks) | Anyone | Universal shell/git/tooling hygiene hooks - no personal or employer specifics. |
| [`jasmeralia-personal-hooks`](plugins/jasmeralia-personal-hooks) | Morgan/Jasmeralia | Personal-infra and workflow-policy guard hooks (TrueNAS, EC2, Odoo, memory policy, CLAUDE.md tracking). |
| [`jasmeralia-work-hooks`](plugins/jasmeralia-work-hooks) | Anyone using similar Jira/Confluence/PagerDuty/Kibana tooling | Employer-tool workflow guard hooks, genericized of any one person's name or employer specifics. |
| [`jasmeralia-nonbinary-hooks`](plugins/jasmeralia-nonbinary-hooks) | Nonbinary people/teams | Pronoun-slip guard for nonbinary people and nonbinary plugin users. |

Each plugin's own README documents its hooks and any cross-ecosystem gaps.

## New repository setup skill

[`new-jas-git-repo`](skills/new-jas-git-repo/SKILL.md) walks any agent
(Claude Code, Codex, Cursor) through setting up a new repository under the
`jasmeralia` GitHub account or on Morgan's Gitea. It is not for forks or other
accounts. The minimum for every new repository:

- a `master` default branch;
- a `.gitignore` that includes `.kanna/`, a `README.md`, an `AGENTS.md`, and a
  `CLAUDE.md` containing `@AGENTS.md`;
- a `LICENSE`: proprietary if private, MIT if public unless Morgan directs
  otherwise;
- on GitHub, `CODEOWNERS`, Dependabot and alert coverage, and Codecov;
- on GitHub, private repositories included, Dependabot auto-merge, always on;
- required checks on public repositories. They are deferred for private ones for
  now, so auto-merge there has no CI gate. Morgan will decide later how to gate
  them (for example, a ruleset that targets specific branches, or requiring pull
  requests);
- CodeQL on public repositories. It is off by default on private ones, and
  enabled only when Morgan asks and confirms.

The skill also covers the CI workflow, secrets and the alert monitor. The
templates it copies are in [`references/`](skills/new-jas-git-repo/references).

```bash
make install-new-jas-git-repo-skill
```

This copies the skill to `~/.claude/skills/` and `~/.agents/skills/` (read by
Codex and Cursor). It does not run from the checkout, so rerun it to update. The
global instructions point to this skill, so install it on each host where you run
`make install-global`.

Ask an agent to `set up this new repository`, or invoke `new-jas-git-repo`
by name.

## Push notification skill

[`notify-jas`](skills/notify-jas/SKILL.md) is a standalone skill and script that
lets an agent send a [Pushover](https://pushover.net/) notification. It needs
Linux and Python 3.11 or later at `/usr/bin/python3`, standard library only.

```bash
make install-notify                    # copy the script and skill into $HOME
~/.local/bin/notify-jas configure      # type the token and user key, hidden
~/.local/bin/notify-jas check          # validate them and list active devices
~/.local/bin/notify-jas --message 'Hello'
```

`make install-notify` copies the script to `~/.local/share/notify-jas/`, links
`~/.local/bin/notify-jas` to it, and copies the skill to `~/.claude/skills/` and
`~/.agents/skills/`. It does not run from the checkout, so rerun it to update.

Send options: `--message` or `--message-file PATH|-` (one required), `--title`,
`--url`, `--url-title`, `--normal`, `--critical` or `--emergency`, `--retry`
and `--expire`, `--json`, `--dry-run`, `--timeout` and `--config`. Without a
priority flag, the configured priority applies; each flag overrides it. Retry
and expiry are available whenever the effective priority is emergency, with
defaults of 60 and 600 seconds and `expire`/`retry` limited to 50. `receipt
RECEIPT` and `cancel RECEIPT` follow up an emergency alert. Exit codes are
listed in the [skill](skills/notify-jas/SKILL.md).

The config is `~/.config/notify-jas/config.toml` (override with `--config` or
`NOTIFY_JAS_CONFIG`): `token` and `user`, plus optional `device`, `priority`,
`retry` and `expire`. `priority` accepts `normal`, `critical` or `emergency`
and defaults to `normal`. Any other value or type is a config error for every
send, even one with a priority flag; `check`, `receipt` and `cancel` ignore
`priority`. `configure` keeps the optional settings that are valid and says
which it drops. The file must not be accessible to group or others. That keeps
out other users, not agents running as you. Messages pass through Pushover and
Apple, so keep sensitive content out of them.

Run `make test` for the tests, which use only a local fake server.

## Codex skill

[`gemini-adversarial-review`](skills/gemini-adversarial-review/SKILL.md) requests
an independent review through the authenticated Antigravity CLI (`agy`). It
previews selected Git changes, then sends only the selected patch and files to
Google from a read-only `bwrap` snapshot. It requires Linux, Git, Python 3,
`bwrap`, and an authenticated `agy`; it does not use an API key or another
provider. The skill is separate from the hook plugins and their marketplaces.

Install or update it as a user-scoped Codex skill:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/gemini-adversarial-review"
command cp -a skills/gemini-adversarial-review/. "${CODEX_HOME:-$HOME/.codex}/skills/gemini-adversarial-review/"
```

From a Codex or Kanna session, ask `Use $gemini-adversarial-review to review my
changes` or `Use $gemini-adversarial-review to review this PR`. The skill
previews the exact selection and requires its hash before submission. For a PR,
it verifies the checked-out head and reviews committed changes against the
PR's base. Run `python3 skills/gemini-adversarial-review/scripts/test_review.py`
for the disposable Git fixture tests (requires `bwrap`).

## Global agent configuration

Numbered `global/*-global.md`, `global/*-codex.md`, and `global/*-claude.md`
files provide ordered, individually scoped topic sources; the installer assembles
them into generated instruction files. `global/GLOBAL-CODEX-HOOKS.json` tracks Codex
hooks. These were previously maintained in `rincity-infra`.
See [the global configuration deployment guide](docs/global-configuration.md)
for the source-of-truth workflow and host-copy rules.

## Cross-ecosystem support

This repo is a marketplace for three agent ecosystems, each with its own
manifest and marketplace file:

| | Claude Code | Codex | Cursor |
|---|---|---|---|
| Marketplace | `.claude-plugin/marketplace.json` | `.agents/plugins/marketplace.json` | `.cursor-plugin/marketplace.json` |
| Per-plugin manifest | `plugins/<name>/.claude-plugin/plugin.json` | `plugins/<name>/plugin.json` | `plugins/<name>/.cursor-plugin/plugin.json` |
| Hooks file | `plugins/<name>/hooks/hooks.json` | same file (Codex shares Claude's PascalCase event names and matcher vocabulary, and sets `CLAUDE_PLUGIN_ROOT` for compatibility) | `plugins/<name>/hooks/cursor-hooks.json` (hand-translated: camelCase events, `Shell`/`Write` tool names, `${CURSOR_PLUGIN_ROOT}` paths) |

Every hook's actual logic lives once, in each plugin's `scripts/` directory.
Only the hook *wiring* is duplicated per ecosystem where the schemas differ.
Some hooks have no clean Cursor translation (no matching tool-matcher
vocabulary) and are intentionally omitted from `cursor-hooks.json` rather
than guessed at - see each plugin's README for specifics.

## Install

**Claude Code:**
```
/plugin marketplace add <this-repo-url-or-path>
/plugin install jasmeralia-general-hooks@jasmeralia-agent-config
```

**Codex:** add this repo as a local marketplace catalog per Codex's plugin
docs (`.agents/plugins/marketplace.json`), then install the plugin(s) you
want.

**Cursor:** add this repo as a marketplace source per Cursor's plugin docs
(`.cursor-plugin/marketplace.json`), then install the plugin(s) you want.
Confirm "Include Third-Party Plugins, Skills, and Other Configs" doesn't
need to be separately enabled for marketplace-installed plugins (it's a
different code path from Cursor's Claude-`settings.json` import shim).

## Linting

```
make lint      # shellcheck + ruff (plugins and skill) + JSON syntax + yamllint
make test      # notify-jas tests (local fake server only)
make validate  # claude plugin validate for every plugin
```

`make lint` bootstraps its own `.venv/` with pinned `ruff`/`yamllint`
versions from `requirements-dev.txt` (requires `python3`, `shellcheck`, and
`jq` on PATH already) - no manual setup needed, and results are the same
locally and in CI regardless of what's globally installed. CI runs
`make lint` and `make test` on every PR and on push to `master` (see
`.github/workflows/lint.yml`).

## License

MIT - see [LICENSE](LICENSE).
