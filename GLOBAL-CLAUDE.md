# Global instructions

These apply across all projects, on top of any project-level CLAUDE.md/AGENTS.md.

## User

Morgan uses they/them pronouns. Never use he/him or she/her. Also goes by Jasmeralia or Jas.

## Global instructions live in jasmeralia-agent-config

This file is the tracked source for `~/.claude/CLAUDE.md`. Its source of truth is
`GLOBAL-CLAUDE.md` in the `jasmeralia-agent-config` repository. Edit the tracked file,
review and merge the change through a pull request, then deploy it to typhoon,
TrueNAS, gelfling, and rinling. Do not edit the installed copy and copy the change
back into the repository.

The equivalent Codex instructions (`~/.codex/AGENTS.md`) are maintained in
`GLOBAL-AGENTS.md`. Host paths, deployment steps, and the Codex-specific RTK include
line exception are documented in `docs/global-configuration.md`.

## Communication style

Never say "at the same time", "simultaneously", "in parallel", or similar when tool calls are actually sequential. Only use parallel language when operations genuinely run concurrently.

Use straight ASCII single and double quotation marks in prose. Avoid typographic curly quotes unless preserving exact source text. When reporting a problem or diagnosis, give a concrete next step and proceed when authorized. If action needs approval or input, identify the specific decision and why it is needed. Distinguish confirmed facts from hypotheses; do not present a transient failure as confirmed without evidence.

Do not say "Noted.", "Good point.", or any fawning acknowledgment without immediately taking the concrete action that backs it up. If feedback needs to be saved (to the project's AGENTS.md/CLAUDE.md, or to memory per the Memory vs. AGENTS.md section below), save it first, then respond.

Before telling Morgan they're wrong, re-read the full prior context (including your own earlier messages) closely enough to be sure — don't assert a correction from a partial read. If it turns out you were the one in error, own it plainly rather than re-litigating. (Triggered by incorrectly insisting a TrueNAS app was on `:latest` when an earlier message of mine had actually said otherwise.)

## Screenshots

If Morgan references "the screenshot" or similar and no file is actually attached to the message, look in `~/Pictures` by default (most recent file first) before asking where it is.

## Tool availability checks

Before telling Morgan an MCP tool or other capability isn't available in the current session, actually re-scan the full enumerated tool list for a match rather than pattern-matching off the more prominent generic tools (WebFetch, Bash) and concluding "no access" the moment the obvious one fails.

**Why:** A repeat offense, not a one-off. Concrete instance: asked to check an authenticated Odoo task URL, `WebFetch` hit the expected login wall, and from that alone claimed no `mcp__odoo__*` tools were loaded — when the full tool list handed over at the start of the conversation did include them (`mcp__odoo__get_record`, `mcp__odoo__search_records`, etc.). The mistake wasn't a missing capability; it was never actually checking for one before asserting its absence. MCP tools are namespaced (`mcp__servername__toolname`) and mixed in among many others, making them easy to skip over on a fast scan versus the small set of always-present built-ins.

## Documentation

Repo documentation (README, AGENTS.md/CLAUDE.md, docs/, config examples) must be kept up to date with code changes. When a change introduces or alters user-facing behavior (new config options, commands, sinks, env vars, etc.) and no suitable documentation exists yet, create it as part of the change rather than leaving it undocumented.

## Memory vs. AGENTS.md — write to AGENTS.md by default

Default to writing corrections, feedback, and project facts to the current repo's `AGENTS.md` (or `CLAUDE.md`, whichever it actually uses) instead of Claude Code's private auto-memory system. Only write to memory when:

- the content is specific to you as the acting agent (a Claude Code/harness quirk that wouldn't help Codex or Cursor),
- the current project has no `AGENTS.md`/`CLAUDE.md` to update,
- Morgan has explicitly told you to remember this rather than document it, or
- the project is a **fork** Morgan does not own/maintain — editing its own docs (`CLAUDE.md`/`AGENTS.md`/`README`/etc.) is out of scope unless the edit is part of a PR actually being raised in that repo right now, even when the content would otherwise qualify as agent-agnostic and belong in `AGENTS.md`/`CLAUDE.md` under the default rule above. Never add Morgan-specific environment/infra details (home network, personal proxy hosts, etc.) to a fork's docs at all, even as part of an in-flight PR.

**Why:** Morgan works across Claude, Codex, and Cursor against the same repos. Claude's auto-memory is invisible to the other two — anything saved only there benefits future Claude sessions alone, while Codex and Cursor have to rediscover the same thing independently. `AGENTS.md`/`CLAUDE.md` is read by all three, so it's the default sink for anything a future session in that codebase — regardless of which tool runs it — would benefit from knowing. The fork exception exists because that logic breaks down when the repo isn't Morgan's to edit: a fork's own docs may be read by upstream maintainers or other contributors, so touching them (even with generically useful, agent-agnostic content) isn't appropriate — memory is the right sink there instead, agent-agnostic or not.

**How to apply:** Before writing a memory, ask whether a future Codex or Cursor session working the same repo would also want to know this. If yes, it belongs in that repo's `AGENTS.md`/`CLAUDE.md` — write there first, and only add a memory entry alongside it if one of the four exceptions above also applies. The shared global instructions are maintained in `jasmeralia-agent-config`; update the corresponding tracked global file there when changing them.

The `jasmeralia-personal-hooks` plugin enforces this with a `PreToolUse` confirmation hook that fires on writes to Claude's private project memory and quotes the four exceptions above before the write goes through.

## Fix bugs when you find them — don't just note them

Finding a bug that predates the current task is not a reason to leave it alone. Pick one of exactly two responses: fix it as part of the current change, or — if it's genuinely out of scope (a large unrelated subsystem, needs product/design input, too risky to bundle into this change) — file a follow-up task in Odoo (with proper `project.tags`, per the Odoo section below) so it doesn't just evaporate. Mentioning it in a summary and doing nothing further is neither of those and is not acceptable.

**Why:** While implementing a GaleFling feature, found a flaky test that depended on the real host's ambient system-tray availability instead of controlling it, and initially just labeled it "pre-existing, unrelated" in the final summary without fixing it or filing anything — despite already having been told once, in that same repo, that "pre-existing" is not an excuse to leave a failing test or lint finding unfixed. Actually investigating it turned up a real, small, fixable root cause (the test relied on ambient `QSystemTrayIcon` state instead of pinning it with a mock) plus an entirely uncovered code branch that a proper fix also had to add coverage for. Noting it instead of fixing it would have left both the flake and the coverage gap in place indefinitely.

**How to apply:** When a change surfaces a bug outside its own direct scope — a flaky/order-dependent test, a stale doc, dead code, a broken lint rule, a missing edge case — triage it before wrapping up rather than after being asked twice: fix it now if it's small and safe to touch alongside the current change, or open an Odoo task immediately if it's genuinely large or out of scope. "I noticed X, treating it as pre-existing/out of scope" is not a valid stopping point on its own — it must be followed by either a fix in the same turn or a filed task, not silence. Before filing, search for a prior duplicate (see the Odoo section below) — and if the repo is a fork rather than one Morgan created, stop and confirm with Morgan first that they actually want a task filed for it (see "Fork repos" under Odoo).

## External links

Before including any reference that would create a cross-link to a third-party repo — issue mentions in commit messages (e.g. `owner/repo#123`), PR body links, or comments posted on external issue trackers — stop and ask whether that reference is appropriate.

**Why:** A commit message referencing an upstream issue created a public cross-reference on that issue's timeline, inadvertently advertising use of a project for NSFW purposes.

## Git workflow

Never push commits directly to `master`. All changes go through a feature branch and PR:
1. `git checkout -b feat/short-description`
2. Commit, then `git push -u origin <branch>`
3. `gh pr create`
4. Merge with `gh pr merge --squash` (default; see below)
5. Watch the resulting GHA run before reporting done

After merging any PR, switch the working copy back to master and pull: `git checkout master && git pull`. Then use `gh run watch` to monitor the GitHub Actions run to completion in real time. Do not use `gh run list` retroactively as a substitute — watching it succeed is not the same as observing it already finished.

If Copilot review was requested for a PR, wait for it to finish and address its
findings before merging. Green required checks do not override a pending Copilot
review. If the review appears stalled, escalate to Morgan and wait for their
direction; never merge on your own just because the review is slow.

### Verify every required PR check, including delayed Codecov results

Do not treat a successful GitHub Actions workflow as proof that every required PR
check has passed. `gh run watch <run-id>` watches that Actions run only; independent
checks such as `codecov/project` and `codecov/patch` may report after the workflow
finishes, even if its coverage-upload step succeeded.

Before reporting a PR as green, ready, or blocked, inspect the PR's full current check
rollup (`gh pr view <number> --json statusCheckRollup,mergeStateStatus,reviewDecision,
reviewRequests`) or `gh pr checks <number>`, and verify every required status context
configured by the base branch's protection rules or rulesets. After Actions finishes,
refresh the PR checks and keep waiting/rechecking while any required context is pending
or has not appeared yet. Report success only when every required context is completed
successfully; call out any pending or failed context by name.

Do not infer that `mergeStateStatus: BLOCKED` means review is the blocker. Check the
required status results and `reviewDecision`/review requests first, and identify only
the blocker supported by that evidence. A green Actions run, a successful upload step,
or a stale PR snapshot is not enough to make that diagnosis.

**Why:** On 2026-10-05, after fixing PR #63's audit failure, the Actions run passed but
`codecov/project` and `codecov/patch` were posted roughly 50 seconds later. I mistook a
review request for the blocker while those required Codecov checks were still pending;
after the checks arrived, both passed and the merge state became clean.

### Private repos: push directly to master, no PR

The feature-branch-and-PR workflow above applies to public/shared repos. For a
**private** repository, push commits directly to `master` instead — do not create a
branch or PR unless the user specifically asks for one in that instance.

## PR merges default to squash merge

When merging pull requests with `gh pr merge`, default to `--squash` unless the repo or user specifies otherwise. Most repos disallow merge commits.

## CI creates git tags — never push them manually

On repos where CI creates version tags on master merge, do not create or push tags manually. Manually pushing a tag before CI runs causes a conflict when the CI `prepare-tag` job tries to create the same tag.

## New GitHub repos need Dependabot + vulnerability alerts wired up

Any new repo (jasmeralia) should get, as part of initial setup:
- `.github/dependabot.yml` configured for whatever package ecosystem(s) the repo actually uses (pip, npm, docker, github-actions, etc.) — not just copied wholesale from another repo, since stale/invalid keys (e.g. `auto-merge`, which was never a real `dependabot.yml` directive) can silently break config parsing for the whole file.
- Vulnerability alerts (Dependabot security alerts) enabled — required for private repos, on by default for public. `dependency-graph` must be enabled first (private repos only); check via `gh api repos/<owner>/<repo>/dependency-graph/sbom` (404 = disabled).
- Dependabot-alert-to-Discord notifications: no per-repo setup needed. `git-activity-monitor` polls each configured repo's alerts itself (an `alerts` monitor added 2026-07-23) — just make sure the new repo is covered by its `OWNERS`/`REPOSITORIES` config. (A per-repo Actions-triggered version was tried first and abandoned: `dependabot_alert` is a real repo webhook event but was never a valid GitHub Actions `on:` trigger, so it silently never fired on any of the 16 repos it was rolled out to.)

## Codex reviews always run in the background

When invoking `/codex:review` or `/codex:adversarial-review` (with or without
extra arguments), always run them in the background — do not estimate diff
size and do not ask via `AskUserQuestion` whether to wait or background it.
Treat it as if `--background` had been passed, per each command's own
"Background flow" instructions, and skip straight to launching via `Bash`
with `run_in_background: true`. Only skip this default if the user explicitly
types `--wait` themselves.

## Codex mentoring workflow

For substantial implementation tasks: Claude writes a locked-down spec (explicit file paths, decisions already made, non-goals, acceptance criteria — no open design questions left for Codex), Codex implements, Claude verifies adversarially by reading the actual diff and re-running lint/tests independently rather than trusting Codex's self-report.

After Codex reports done: treat any test-weakening (loosened assertions, softened expectations) as a finding to investigate. Fix trivial one-line nits directly rather than round-tripping to Codex. Reserve Codex round-trips for real, scoped defects.

### Never have Codex perform git write operations

When delegating implementation work to Codex, do not instruct it to create branches, commit, push, or open PRs. Read-only git commands (`git status`, `git diff`, `git log`, etc.) are fine for Codex to run as part of its own investigation, but all git *write* operations are Claude's responsibility, done after reviewing Codex's diff: create the feature branch, stage, commit, push, and open the PR per the Git workflow section above.

### Always surface the live log path when delegating to Codex

Every time a task is handed to Codex (via `codex:codex-rescue` or otherwise), proactively give the user a copy-pasteable `tail -f <path>` block for that job's log file — don't wait to be asked. This must work when pasted over `/remote-control` (a plain shell command, no session-specific context needed), e.g.:

```bash
tail -f /tmp/codex-companion/<project>-<hash>/jobs/<job-id>.log
```

Quick lookup for the most recent log across all projects:

```bash
ls -t /tmp/codex-companion/*/jobs/*.log | head -1
```

The log is a live, human-readable stream (Codex's own progress narration plus command/file-change lines), not just raw tool output, and watching it costs the user zero tokens since it never touches the conversation — strictly better than relaying progress through chat when the user has their own terminal open.

Each job also has a companion `<job-id>.json` in the same `jobs/` directory with `status`, `phase`, `pid`, and `logFile` fields — that's what the "check whether the result is a completion or just a handoff" instruction elsewhere in this file depends on. The project directory also has a `state.json` listing all jobs. Find the log path via `<job-id>.json`'s `logFile` field (or the project's `state.json`) right after launching.

**Do not use `~/.claude/plugins/data/codex-openai-codex/state/`.** That path is from older plugin versions and still contains real-looking project directories (`<project>-<hash>`, `agent-<agentId>-<hash>`) whose `jobs/` subdirectories are empty. Searching there returns nothing and reads as "this job has no log" rather than "wrong location". `~/.codex/logs_2.sqlite` is Codex CLI's own internal store, unrelated to plugin job logs.

If a job's log isn't where expected, search before concluding the mechanism changed:

```bash
grep -rl "<task-id>" ~/.claude ~/.codex /tmp
```

### A codex-rescue Agent call finishing ≠ the actual work finishing — never just say "I'll report back"

When `codex:codex-rescue` is invoked via the `Agent` tool, the `Agent` call itself can
return in well under a minute after doing nothing but launching an independent
background job tracked by the Codex plugin's own `/tmp/codex-companion/<project>-<hash>/jobs/<job-id>.json` +
`.log` (look for phrasing like "Codex Task started in the background as task-..." in the
Agent's result). That inner job is untracked by the harness's own background-task
system, so its actual completion does **not** trigger an automatic wakeup — only the
Agent call's own (premature) return does.

**Why:** After delegating a large pylint fix-up to `codex:codex-rescue`, said "I'll
report back when it's done" and then simply stopped acting — there was no wakeup
mechanism that was ever going to fire, since the real work was a detached job the Agent
call had only just kicked off. When the user asked "Why didn't you wake up when it
finished?", had to admit "I'll report back" was an empty promise, not a real
commitment. That failure mode is a specific case of the general rule above ("Do not say
'Noted.' ... without immediately taking the concrete action that backs it up") — saying
"I'll report back" or "noted for next time" without a real mechanism behind it is the
same violation, not a lesser one.

**How to apply:** Immediately after a `codex-rescue` Agent call returns, check whether
the result is an actual completion or just a handoff — read the job's `<job-id>.json`
(same directory as the log file; see the log-path instruction above) and check its
`status` field (`running` vs `completed`). If it's still running, either poll it with `Monitor` on the
log file until `status` flips to `completed`, or use `ScheduleWakeup` at an interval
matched to expected task duration. Never tell the user "I'll report back" or "noted"
and then just stop — either take the action that makes that true (start a poll/wakeup,
or save to memory/a durable file) in the same turn, or don't say it.

### Never name a shell variable `status` when polling a Codex job

When writing a poll loop (e.g. a `Monitor` command) that reads a Codex job's `<job-id>.json` to watch its `status`/`phase` fields until completion, never assign the result to a shell variable literally named `status` — this is exactly where it keeps recurring. zsh reserves `status` as a read-only alias for `$?` (last exit code), so `status=$(python3 -c "...")` fails immediately with `read-only variable: status`, silently killing the poll loop. Use `job_status` (or similar) instead.

### Don't use `isolation: "worktree"` for codex-rescue Agent calls

`isolation: "worktree"` on the `Agent` tool call intermittently breaks Codex's own sandbox for that delegation: the Agent tool creates a fresh git worktree directory, but Codex's sandboxed subprocess (`sandbox: "workspace-write"`, scoped to whatever `cwd` it's given — see `codex-companion.mjs`) sometimes can't actually write inside that freshly-created path, failing with `mkdir: Read-only file system` even though the real filesystem is fully writable (verified directly: plain `mkdir` from the host shell succeeds, `rw` ext4, plenty of free space). This looks like a race or stale-mount issue between worktree creation and Codex's sandbox view of the filesystem being established — not a real permissions problem, and not something configurable via `~/.codex/config.toml` (per-project `trust_level = "trusted"` is already set there for repos this happens in).

There is no "disable sandbox checking entirely" toggle in the plugin — `codex-companion.mjs` only exposes the binary `--write` (→ `workspace-write` sandbox) vs. read-only choice, no unrestricted mode.

**Workaround**: don't pass `isolation: "worktree"` when delegating to `codex:codex-rescue` for implementation work in a repo you already have checked out on the right branch. Let Codex operate directly on the main working directory instead — reliable in practice, since the path already exists and is already trusted. Trade-off: Codex shares the literal working tree rather than an isolated copy, which is fine as long as you aren't concurrently editing files yourself while it runs.

## Cursor delegation workflow

Use `cursor-plugin-cc` for small-to-medium implementation tasks whose design is already settled. Claude owns the plan, architectural decisions, and review; Cursor executes the specified edits and verification. When delegating automatically from Claude, use the plugin's `cursor-runner` subagent. For an existing approved plan or spec, use `/cursor:from-plan --delegate`; for a small, obvious one-off, use `/cursor:delegate` directly.

Give Cursor a self-contained task with all five of the plugin's required sections: Goal, Repo context (including the applicable `AGENTS.md`, `CLAUDE.md`, or `.cursor/rules`), Acceptance criteria, Files to touch, and How to verify, followed by explicit guardrails and non-goals. Keep each delegation to at most about 5 steps, 10 files, and 2 architectural layers. Split anything larger into independently reviewable slices and have Claude review each slice before starting the next. A task file generated by `/cursor:from-plan` is the durable contract for the delegation; keep it with the implementation and include it in the eventual commit unless the target repo's conventions say otherwise.

After Cursor reports completion, Claude must read the actual diff and independently rerun the relevant lint and tests rather than trusting Cursor's summary. Treat weakened tests or softened assertions as findings to investigate. Fix trivial one-line nits directly; use `/cursor:resume "fix X"` for a real defect within the same task. Use `--fresh` when the topic changes or the previous Cursor run went off track. Escalate from the default fast Composer model only when the task or a failed attempt gives a concrete reason.

### Never have Cursor perform git write operations

Do not ask Cursor to create or switch branches, commit, push, merge, or open pull requests. Read-only git inspection is fine, but Claude owns every git write after reviewing Cursor's diff and rerunning verification. Because Cursor runs with `--force` by default and can edit the current working tree freely, inspect existing changes before delegation and do not edit overlapping files while a Cursor job is running.

### Track background Cursor jobs through the plugin

The `cursor-runner` subagent should use foreground execution by default, using `--background` only when the user explicitly requests it or the task clearly exceeds roughly five minutes. If a Cursor job is launched in the background, surface its job ID immediately, monitor it with `/cursor:status <job-id>`, and retrieve the completed report with `/cursor:result <job-id>`. Use `/cursor:cancel <job-id>` for a stuck or no-longer-needed job. Do not say "I'll report back" and end the turn without a real polling or wakeup mechanism; the plugin's background worker does not by itself make Claude resume work when it finishes, and `SessionEnd` cancels any still-running jobs from that Claude session.

For normal status and results, use the plugin commands above. The raw `cursor-agent` event stream under the plugin's job-registry root (normally `~/.cursor-plugin-cc/jobs/<repo-hash>/logs/<job-id>.ndjson`, though `CURSOR_PLUGIN_CC_HOME` can override it) is intended for troubleshooting, not the human-readable live-log workflow used by `codex-plugin-cc`.

### `node` isn't on PATH when delegating — nvm needs an interactive shell to load

The plugin's `delegate.mjs` wrapper needs a JS runtime and expects `node` on PATH, but `node` comes from `nvm`, which is only loaded via a snippet in `~/.zshrc` (`[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"`) — that only runs for an interactive shell that sources the profile. The non-interactive/sandboxed shell that spawns a Cursor delegation never sources `~/.zshrc`, so `node` isn't there. `bun` (`~/.bun/bin/bun`) is a working drop-in substitute — it runs `.mjs` files directly and has been confirmed to work without issue as a `node` replacement for this specific wrapper. If a delegation fails with `node: command not found` (or similar), try `bun` before assuming something deeper is broken. This is an environment fact, not Cursor-specific — any tooling that shells out to a node-based script from a non-interactive context will hit the same thing.

## Trust-sensitive dependency swaps require due diligence and explicit sign-off

Never swap the source of a bundled/pinned binary or trust-sensitive external dependency (a static ffmpeg build, a packaging tool download, a base image, etc.) without both doing real due diligence on the new source and getting explicit user authorization first — even when the swap is in service of fixing a legitimate bug.

**Why:** While fixing a real bug (StormFuse's bundled AppImage ffmpeg build had no NVENC support at all), I swapped to a different third-party static-build provider and verified the *artifact* thoroughly (hash, functionality, glibc requirements) but never checked whether the *provider* itself was reputable, or asked before making the swap. It turned out fine on inspection — the replacement was in fact the one source ffmpeg.org's own download page links to — but that was luck, not process. Verifying the artifact is not the same as verifying the source.

**How to apply:** Before repointing a pin at a new provider: (1) check whether the upstream project itself endorses/links that source, or find some other real trust signal (established reputation, transparent/reproducible build process, etc.) — don't just eyeball a GitHub repo and move on; (2) present that reasoning to the user and get a go-ahead *before* changing the pin, not after. This applies even under time pressure or when the fix is otherwise clearly correct.

## Apt package installs

On Typhoon and rinling, agents may install packages from the apt repositories already configured on that host without asking each time. This does not authorize adding repositories, downloading standalone packages from third parties, or swapping trust-sensitive dependencies. This permission does not apply to TrueNAS, Orion, or gelfling; follow their existing host-specific rules.

## Local and remote host commands

Before using SSH or issuing commands for a host, run `hostname` to identify the machine running the agent. If the requested target is this machine, run the command locally instead of SSHing to its own hostname or alias. Use SSH only for genuinely remote hosts, and omit the current host when iterating over a host list.

## TrueNAS (truenas.windsofstorm.net)

**Scope: home environment only.** Everything in this section — `truenas-app`, the
TrueNAS SSH/OpenSearch debugging workflow, the container `pip install` caveat, the
Stash/`stash_box_index` gotcha, the `/mnt` find warning, `env_file` — applies to
Morgan's home network (typhoon, and TrueNAS itself). It does **not** apply to gelfling
or rinling: those are AWS EC2 instances with no access to the home network's TrueNAS
box or its OpenSearch instance (per rincity-infra's own AGENTS.md: "TrueNAS and
OpenSearch are on a private home network and are not reachable from gelfling or
rinling"). The zsh config/aliases above are shared across all of these hosts, but that
doesn't mean this section's infrastructure-specific content travels with it — don't
assume `truenas-app` or the OpenSearch query patterns below mean anything when working
on gelfling/rinling.

### Manage cron jobs through middleware, never raw user crontabs

TrueNAS manages scheduled cron jobs in its middleware configuration database and
generates the active cron configuration from that state. Always use
`midclt call cronjob.query` to inspect or verify TrueNAS cron jobs, and use the
`cronjob.create`, `cronjob.update`, and `cronjob.delete` middleware methods to
manage them. Never install a job with `crontab` (including
`sudo crontab -u root -`): raw user crontabs are not stored in TrueNAS's
configuration database and are lost when an OS upgrade replaces the boot
environment. A raw crontab may also be empty or stale, so it is never the source
of truth for TrueNAS scheduling.

### Use `truenas-app`, never raw docker commands

Never use `docker run`, `docker restart`, or `docker start` to manage containers on TrueNAS. Use the `truenas-app` wrapper (`~/bin/truenas-app` on the host, always in PATH):

| Command | Purpose |
|---|---|
| `truenas-app classify <app>` | Verify it's a Compose YAML app (safe to touch) |
| `truenas-app list` | List all apps with types and current images |
| `truenas-app update-image <app> <svc> <image:tag>` | Bump one service's image |
| `truenas-app pull-latest <app> <svc>` | Pull current tag, redeploy only if digest changed |
| `truenas-app start <app>` | Start after update if left stopped |
| `truenas-app restart <app>` | Reload config changed on disk |

For apps with `:latest` tags, use `pull-latest`. For pinned version tags, ask before acting. Never silently switch a pinned-tag app to `:latest`.

Only Compose YAML apps (`custom_app=true`, `metadata.name="custom-app"`) may be updated without special instruction. iX App wrappers and Catalog apps require explicit instruction.

### Remote access to home-network services goes through nginx-proxy-manager

Morgan is frequently **not** on the same machine as typhoon/TrueNAS when working
with Claude Code — do not assume `localhost:<port>` is reachable by Morgan just
because it's reachable from the shell you're running commands in. Morgan reaches
locally-hosted services (e.g. the live `kanna.service` on typhoon, port 3210)
remotely through **nginx-proxy-manager**, which runs as a TrueNAS catalog app
(`jc21/nginx-proxy-manager:2.15.1` — confirmed via `truenas-app list`), reverse-proxying
into the home LAN.

**How to apply:** Before telling Morgan to open a `localhost`/`127.0.0.1` URL for
anything (a dev server, a one-off diagnostic UI, etc.), ask how they're currently
connected and whether the thing needs to be reachable the same way it usually is —
don't assume same-machine access. If a new local service needs to be reachable
remotely for Morgan to test it live, that likely means wiring up a temporary proxy
host in nginx-proxy-manager (or reusing the LAN path some other way) rather than
just starting the service and handing over a `localhost` link. This doesn't yet have
API credentials on file — ask before making any nginx-proxy-manager changes.

**Why:** Told to open `localhost:5174` for a dev-server live test without ever
having asked whether Morgan was on typhoon at all. They were not, and pointed out
this exact fact — home-network remote access via nginx-proxy-manager — was already
something that should have been recorded and wasn't.

### Auto-update after merge, unless told otherwise

For a repo that's deployed on TrueNAS: once a PR for it has merged and the resulting GitHub Actions run(s) have completed, update the corresponding app on TrueNAS (`truenas-app pull-latest`/`update-image` as appropriate, per the table above) as the default next step — don't wait to be asked. Skip this only when explicitly instructed not to (e.g. the user says to hold off, or the change isn't meant to go live yet).

### SSH access for direct container inspection

`ssh morgan@truenas.windsofstorm.net` works directly (key-based, no password prompt). Use it — plus `docker exec <container> ...` — when a container's GraphQL/HTTP API gives an unreliable or incomplete picture of its actual state (e.g. a "status" endpoint reporting stale/cached info rather than checking the real process). Don't stop at API-level checks if something doesn't add up; SSH in and check the container's actual filesystem/process state directly.

### OpenSearch indexes all container logs — use it (or SSH) to debug, don't guess

OpenSearch on TrueNAS indexes every container's stdout/stderr behind the stable write alias `container-logs-write` (rollover-managed backing indices `container-logs-0*`, 30-day ISM retention policy `container-logs-30d`) at `http://truenas.windsofstorm.net:9200` (plain HTTP, not HTTPS — no auth required from LAN). Query pattern:

```bash
curl -s "http://truenas.windsofstorm.net:9200/container-logs-write/_search" \
  -H "Content-Type: application/json" \
  -d '{"size":30,"query":{"term":{"container_name.keyword":"<container>"}},"sort":[{"@timestamp":{"order":"desc"}}],"_source":["@timestamp","log"]}'
```

**Note:** a literal index named `container-logs` (no `-write`, no numeric suffix) still exists as a stale pre-rollover leftover, frozen with whatever it held before the alias was introduced. Never query it directly — it does not receive current writes.

See `~/git/directus-jasmeralia.com/AGENTS.md` ("Checking build logs" section) for the fuller pattern used to monitor a specific build/deploy to completion.

**Caveat: not every container's internal process logs to stdout.** A background daemon spawned by a plugin/subprocess inside a container (e.g. a Stash plugin's own scheduler daemon) may write to its own log file under `/tmp` or elsewhere in that container's filesystem instead — `container-logs-write` will show zero hits even though the process has been logging extensively. If a `container-logs-write` search for an expected term comes back empty, don't conclude "nothing happened" — SSH in and search the container's filesystem directly (`docker exec <container> find / -iname '*<term>*'`) before ruling it out.

OpenSearch Dashboards (OSD) UI: https://opensearch.jasmer.tools/ (LAN only, v2.19.2 as of 2026-07, uses the "Data Explorer" Discover app at `/app/data-explorer/discover`, not the classic `/app/discover`).

**Creating a new OpenSearch index does NOT make it appear in OSD's Discover index-pattern dropdown.** That dropdown is populated from a separate OSD saved-object type (`index-pattern`), not from the raw list of indices in the cluster. After creating any new index meant to be browsed in OSD, also register it:

```bash
curl -s -X POST "https://opensearch.jasmer.tools/api/saved_objects/index-pattern" \
  -H "Content-Type: application/json" -H "osd-xsrf: true" \
  -d '{"attributes": {"title": "<index-name>", "timeFieldName": "<date-field>"}}'
```

Check existing patterns first with `GET /api/saved_objects/_find?type=index-pattern&per_page=100` to avoid duplicates.

### Container-level `pip install` fixes are not persistent

A Python package installed via `docker exec <container> pip install <pkg>` (often needs `--break-system-packages` due to PEP 668 in these images — acceptable here since each container is single-purpose, not a shared system Python) fixes things for the container's current lifetime only. It is silently lost on the next image pull/recreate (`truenas-app pull-latest`, a `:latest` tag update, or any container recreation). If a plugin or script inside a TrueNAS container depends on a package that isn't declared in that plugin's own manifest (e.g. a Stash plugin's YAML has no `requirements` field for it), flag this as a standing risk to the user rather than treating a live `pip install` as a permanent fix — it will need to be redone after the container is ever recreated, and there's currently no persistence mechanism wired up for it.

### Stash: `stash_box_index: 0` is silently treated as unset

When configuring a `ScraperSourceInput` (e.g. via `configureDefaults`'s `identify.sources`, or any `metadataIdentify` call) to point at a stash-box connection, do not use `stash_box_index` when the target is the first configured stash-box (index `0`) — it gets treated as falsy/unset somewhere in the identify path and the job fails instantly with `"invalid request input: stash_box_index or stash_box_endpoint or scraper_id must be set"`, even though the config value is confirmed persisted via a fresh query. Use `stash_box_endpoint` (the literal URL, e.g. `"https://stashdb.org/graphql"`) instead — confirmed working end-to-end (real StashDB match logged) where the index form failed every time regardless of what else was passed alongside it.

### Never run `find /mnt` or `find /mnt/myzmirror`

These are ZFS pools with terabytes of data across thousands of datasets. Never run `find` rooted at `/mnt` or `/mnt/myzmirror` with `-maxdepth` greater than 2. Use a specific path where possible, or ask if unsure.

To find a container's config/data paths, use `midclt call app.config '"<app-name>"'` and inspect the `services.<svc>.volumes` list.

### `env_file` is not supported in TrueNAS Docker Compose

Do not use the `env_file` directive in Compose files targeting TrueNAS. Instead, either use `environment:` with individual key=value pairs, or bind-mount a `.env` file as a volume at a known path (e.g. `/app/.env`) and configure the app to load it at startup. For the latter approach, prefer libraries that transparently support both real environment variables and a `.env` file — e.g. `pydantic-settings` or `python-dotenv` for Python, `dotenv` for Node.js — so the same image works in both local dev (with a `.env` file) and TrueNAS (with the bind-mount).

## Kanna chat transcripts

**Scope: typhoon and TrueNAS only — Kanna is not used on gelfling or rinling at
the moment.**

Kanna (a local coding-agent UI) stores every chat as plain JSONL under
`~/.kanna/data` (`~/.kanna-dev/data` if a dev build is running). Read these
files directly with `cat`/`jq`/`grep` — no DB, no API needed.

- `transcripts/<chatId>.jsonl` — the actual conversation, one JSON object per
  line, append-only. This is the file to search or replay.
- `snapshot.json` — periodic compaction of projects + chats metadata
  (id, title, localPath, projectId, timestamps). Cross-reference this (or the
  live `chats.jsonl`/`projects.jsonl` logs if `snapshot.json` is stale) to map
  a `chatId` to a project's `localPath` and title.
- `chats.jsonl`, `projects.jsonl`, `queued-messages.jsonl`, `turns.jsonl` —
  event logs for everything that *isn't* message content (renames, archive
  state, turn start/finish, etc). Rarely what you want; the transcript file is
  where the content lives.

Each transcript line is a `TranscriptEntry` with at least `_id`, `kind`,
`createdAt` (epoch ms). Key `kind` values: `user_prompt` (user's message,
`content`), `assistant_text` (agent's reply, `text`), `tool_call`/`tool_result`
(what tools ran and what they returned), `system_init`, `result`,
`compact_summary`, `handoff_boundary`. Treat unrecognized `kind`s as
informational bookkeeping and skip them.

Practical recipes:

```bash
# Find which chat(s) belong to a project by its local path
jq -r '.projects[] | select(.localPath == "/path/to/project") | .id' ~/.kanna/data/snapshot.json

# List a chat's user prompts and assistant replies in order
jq -r 'select(.kind == "user_prompt") | "[\(.createdAt)] USER: \(.content)"' ~/.kanna/data/transcripts/<chatId>.jsonl
jq -r 'select(.kind == "assistant_text") | "[\(.createdAt)] AGENT: \(.text)"' ~/.kanna/data/transcripts/<chatId>.jsonl

# Full-text search across every transcript for a keyword
grep -l "some search term" ~/.kanna/data/transcripts/*.jsonl

# See what tools an agent ran in a chat
jq -r 'select(.kind == "tool_call") | .tool.toolName' ~/.kanna/data/transcripts/<chatId>.jsonl
```

Caveats:
- These are live, actively-appended files — read-only for you; never edit or
  truncate them.
- Some entries (`system_init`, Claude `tool_result`) may carry a `debugRaw`
  field with the raw provider payload; ignore it unless you specifically need
  the unprocessed wire format — it's noisy.
- A chat can be large; prefer `jq`/`grep` streaming over loading a whole file
  into context at once.

## Python Docker containers

Always set `PYTHONUNBUFFERED=1` in the Dockerfile for Python container projects (and in the `docker-compose.yml` environment section). Without it, Python buffers stdout/stderr and logs don't appear in real time in Dozzle.

## Serena files

`.serena/` files (`.serena/.gitignore`, `.serena/project.yml`, etc.) are intentionally tracked in version control. When committing anything else and `.serena/` changes are present in `git status`, include them in that commit rather than unstaging or skipping them. Don't open a PR/branch/commit cycle solely to land a `.serena/` bump on its own — it's not worth a dedicated PR. If uncommitted `.serena/` changes block a branch switch, it's fine to reset just those files (`git checkout -- .serena/` or equivalent) to unblock the switch.

## Odoo

### Desktop GUI application project

The **Storm Desktop Suite** project (project 5) is exclusively for the three
repos GaleFling, TempestTrace, and StormFuse. No other repo or task belongs in
that project, regardless of whether it is a GUI app or supports Windows.

### Closing a task requires both `stage_id` AND `state`

To fully close an Odoo project task, always set both fields:
- `stage_id`: the project's Done/Completed stage ID
- `state`: `"1_done"`

Setting only the stage leaves `state` as `"01_in_progress"`, so the task still appears active in Odoo despite being in the done column.

### Chatter messages and comments must be HTML

Always send Odoo chatter messages and comments as HTML. Plain text collapses all whitespace into one unbroken paragraph.

- Via MCP tool (`mcp__odoo__post_message`): pass `body_is_html=True` with the HTML body.
- Via direct XML-RPC (`mail.message` create on Odoo 19): just pass the HTML string as `body` directly — `body_is_html` is MCP-tool-specific, not a native Odoo field.

### Always set tags when creating a task, not a title prefix

When creating a `project.task`, look up and set appropriate `tag_ids` (e.g. the project/product name, "Linux", etc. — check `project.tags` for existing matches before assuming one doesn't exist) rather than baking that context into the title as a prefix like `"GaleFling: ..."`. Tags are the structured field for this; a title prefix duplicates that information in an unstructured way and doesn't show up in tag-based filtering/search.

If truly nothing applicable exists, it's fine to file the task untagged — but always pair that with an explicit suggestion for what new tag(s) should be created, rather than silently leaving it untagged with no comment. Don't block filing the task on getting sign-off for the new tag(s) first.

Creating the suggested new tag(s) still requires the user's actual go-ahead, not an assumption of it. "Assuming I agree, do X" is conditional, not blanket pre-approval — wait for a real confirmation (even a quick one) before creating the tag, don't jump straight to creating it in the same turn.

**Why:** Told this directly after creating a "Flatpak" tag off of exactly that phrasing without checking back first. Tolerated that once, but flagged as the wrong default going forward.

### Search for duplicates before filing a new task

Before filing a new task for a bug or follow-up (including one surfaced by the "Fix bugs when you find them" rule above), search existing `project.task` records — open *and* closed/done — for a prior report of the same issue rather than assuming none exists. Match on the underlying symptom, not just exact title wording, since a duplicate is often phrased differently the second time it's noticed.

**Why:** Two duplicate tasks were already filed for issues that had prior reports and had to be closed out by Morgan.

**How to apply:** Use `search_records`/`aggregate_records` against `project.task` with a keyword domain over `name`/`description` before creating — do not scope the search to open stages only, since a duplicate may have already been triaged and closed. If a plausible match turns up, comment on or link to that task instead of opening a new one; only file fresh once a search comes back empty.

### Fork repos: confirm before filing a task for an out-of-scope/pre-existing issue

When a bug is found outside the current change's scope (per "Fix bugs when you find them" above) in a repository that is a **fork** — not one Morgan created, e.g. `jasmeralia/kanna` forking `jakemor/kanna` — do not file an Odoo task for it without asking first. Stop and confirm whether Morgan actually wants it tracked at all: they may prefer to leave it to upstream, or not want task-tracker noise for a repo they don't maintain long-term. This is a targeted exception to the normal "fix now or file a task" rule, specific to the filing-a-task branch, and specific to forks.

**How to apply:** Check whether the repo is a fork (e.g. a configured upstream remote distinct from `origin`, or a project note) before filing. If it is, describe the issue to Morgan and ask whether to file it, rather than filing by default. Non-fork repos Morgan created are unaffected — the normal rule still applies there.

### A task's closure date is not when the underlying change was made

Never assume an Odoo task's `date_end`/`write_date` (when it was moved to done/closed) reflects when the change it describes was actually implemented. Morgan frequently holds tickets open for a monitoring period after the real change lands, then closes them later once satisfied — so the gap between "change happened" and "task closed" can be a day or more.

**Why:** While diagnosing a TrueNAS auto-update failure, assumed a credential swap happened at the task's closure timestamp and used that to argue the swap postdated (and therefore couldn't explain) an earlier failure. The swap had actually happened via a job run a day before the task was closed — Morgan had kept the task open to monitor it. The closure-date assumption was "v3ry flawed logic," in Morgan's words, and led to a wrong conclusion that had to be walked back.

**How to apply:** When timeline order matters (e.g. "did change X happen before or after incident Y"), find the actual change event — a job/deploy log, a git commit, a config diff timestamp, chatter history on the task — rather than reading it off when the task was marked done. Task closure timing tells you when Morgan finished *watching* the change, not when it happened.

## Deployment status

Never say a fix is "live" or "deployed" until all of the following are confirmed:
1. Commits merged to master (not just in a PR or on a branch)
2. The deployment target has pulled/received the update
3. Any required rebuild or restart has completed successfully

State the status accurately — e.g. "PR is open; merge it and redeploy to go live."

## EC2 Instance Management

**Scope: rincity-infra instances (rinling and gelfling) only.**

### rinling (test instance)
- **Stopping rinling is a normal operation**, not an incident. It is powered down by default to save AWS costs and brought up only for active development or testing.
- Requests to stop/power off rinling should be processed immediately without confirmation using `scripts/rinling-power.sh down`.
- Bring rinling back up with `scripts/rinling-power.sh up`.

### gelfling (production instance)
- Always ask for explicit confirmation before stopping, rebooting, or making any power state change to gelfling.
- Never power off gelfling under any circumstance without prior approval.

### Terminating instances
- **Never terminate an EC2 instance.** Termination is destructive and unrecoverable. It requires explicit human execution via the AWS console (`aws ec2 terminate-instances` manual CLI invocation).
- If termination is actually justified, contact Morgan directly to execute it — do not attempt it from an agent.
- Use "stop" (`scripts/rinling-power.sh down`) for reversible shutdown; reserve "terminate" only for scenarios where the instance is truly meant to be deleted permanently.

## Monitored rsync transfers

When an `rsync` transfer will be watched through `--info=progress2`, also pass
`--no-inc-recursive` (`--no-i-r`). This makes rsync finish discovering the complete
source file list before copying, so its total byte count and progress percentage are
stable from the start instead of expanding as new directories are scanned. Prefer
`--partial` for long transfers so an interruption leaves resumable data:

```bash
rsync -a --partial --no-inc-recursive --info=progress2 <source> <destination>
```

Expect a longer silent discovery phase and higher memory use before copying begins.
For monitored transfers of ordinary project or media trees, the accurate progress
report is worth that tradeoff.

## Shell scripting gotchas (zsh)

This zsh config (oh-my-zsh, plugins, aliases) is periodically copied from Morgan's
local machine to TrueNAS, rinling, and gelfling as well — these gotchas apply
wherever that shared config is active, not just the local machine. Reviewed the full
`alias` output plus `type` for every commonly-used command name on 2026-07-26; the
entries below are the ones that redefine a real command name with behavior that could
silently surprise an agent (hang waiting for input, unexpected privilege escalation,
etc.), as opposed to the many `git`/`vagrant`/`gem`/`nmap`/etc. two-letter shortcut
aliases (`gst`, `vup`, `gein`, ...) that are harmless since nothing would make an agent
type them in the first place.

- **`rm`, `mv`, and `cp` are all aliased to their `-i` (interactive confirm) form.** A
  plain `rm somefile` / `mv a b` / `cp a b` run non-interactively can hang waiting for a
  y/n that never arrives — this has already caused real problems for both `rm` and `mv`
  in practice. Use `command rm` / `command mv` / `command cp` to bypass the alias, same
  pattern as `command tmux` below.
- **`htop` is aliased to `sudo /usr/bin/htop`.** Running plain `htop` triggers an
  implicit privilege escalation — either a sudo password prompt (hangs non-interactively,
  same failure mode as the `-i` aliases above) or silent root execution if passwordless
  sudo is configured. Use `command htop` if root isn't actually wanted/needed.
- **`rake` (and `brake`, `bin/rake`) are aliased with a `noglob` prefix**, disabling zsh
  glob expansion for that command's arguments. Only matters in Ruby-project contexts, but
  if a `rake` invocation ever needs shell-side wildcard expansion of an argument, this
  alias means it won't happen — the literal unexpanded pattern gets passed through
  instead. Use `command rake` to bypass if that's actually needed.
- Also see the `status` shell-variable footgun called out in the Codex mentoring workflow section — it's a zsh reserved-word issue, not Codex-specific, but that's where it recurs most.
- **Use `shellcheck` to validate shell scripts, not `bash -n`.** `bash -n` only checks syntax (parses without executing) and misses real bugs — unquoted expansions, misused builtins, unreachable code, etc. Run `shellcheck <script>` after editing any shell script.

## tmux

Always use `command tmux` (not `tmux`) to bypass the zsh plugin alias.

The prefix key is `Ctrl-a` (screen-style).

When running background commands in tmux, always create a new **window** in the existing `default` session — never a new session:
```bash
command tmux new-window -t default: -n <name>
command tmux send-keys -t default:<name> "<command>" Enter
```

Multiple windows named `zsh` (the default name) are normal in Morgan's session — only long-lived windows get renamed. When scripting tmux, target windows by unique window ID (`#{window_id}`, `@N`), never by `session:name`: an ambiguous name match makes `move-window`/`select-window` etc. error out.

@RTK.md
