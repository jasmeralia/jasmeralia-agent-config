# Claude Code-specific instructions

The shared instructions are maintained in `global/10-general-global.md`. This file contains Claude Code-only guidance and is appended to that shared guidance files when installed as `~/.claude/CLAUDE.md`.

## Codex reviews always run in the background

When invoking `/codex:review` or `/codex:adversarial-review` (with or without
extra arguments), always run them in the background -- do not estimate diff
size and do not ask via `AskUserQuestion` whether to wait or background it.
Treat it as if `--background` had been passed, per each command's own
"Background flow" instructions, and skip straight to launching via `Bash`
with `run_in_background: true`. Only skip this default if the user explicitly
types `--wait` themselves.

## Codex mentoring workflow

For substantial implementation tasks: Claude writes a locked-down spec (explicit file paths, decisions already made, non-goals, acceptance criteria -- no open design questions left for Codex), Codex implements, Claude verifies adversarially by reading the actual diff and re-running lint/tests independently rather than trusting Codex's self-report.

After Codex reports done: treat any test-weakening (loosened assertions, softened expectations) as a finding to investigate. Fix trivial one-line nits directly rather than round-tripping to Codex. Reserve Codex round-trips for real, scoped defects.

### Never have Codex perform git write operations

When delegating implementation work to Codex, do not instruct it to create branches, commit, push, or open PRs. Read-only git commands (`git status`, `git diff`, `git log`, etc.) are fine for Codex to run as part of its own investigation, but all git *write* operations are Claude's responsibility, done after reviewing Codex's diff: create the feature branch, stage, commit, push, and open the PR per the Git workflow section above.

### Always surface the live log path when delegating to Codex

Every time a task is handed to Codex (via `codex:codex-rescue` or otherwise), proactively give the user a copy-pasteable `tail -f <path>` block for that job's log file -- don't wait to be asked. This must work when pasted over `/remote-control` (a plain shell command, no session-specific context needed), e.g.:

```bash
tail -f /tmp/codex-companion/<project>-<hash>/jobs/<job-id>.log
```

Quick lookup for the most recent log across all projects:

```bash
ls -t /tmp/codex-companion/*/jobs/*.log | head -1
```

The log is a live, human-readable stream (Codex's own progress narration plus command/file-change lines), not just raw tool output, and watching it costs the user zero tokens since it never touches the conversation -- strictly better than relaying progress through chat when the user has their own terminal open.

Each job also has a companion `<job-id>.json` in the same `jobs/` directory with `status`, `phase`, `pid`, and `logFile` fields -- that's what the "check whether the result is a completion or just a handoff" instruction elsewhere in this file depends on. The project directory also has a `state.json` listing all jobs. Find the log path via `<job-id>.json`'s `logFile` field (or the project's `state.json`) right after launching.

**Do not use `~/.claude/plugins/data/codex-openai-codex/state/`.** That path is from older plugin versions and still contains real-looking project directories (`<project>-<hash>`, `agent-<agentId>-<hash>`) whose `jobs/` subdirectories are empty. Searching there returns nothing and reads as "this job has no log" rather than "wrong location". `~/.codex/logs_2.sqlite` is Codex CLI's own internal store, unrelated to plugin job logs.

If a job's log isn't where expected, search before concluding the mechanism changed:

```bash
grep -rl "<task-id>" ~/.claude ~/.codex /tmp
```

### A codex-rescue Agent call finishing is not the same as the actual work finishing -- never just say "I'll report back"

When `codex:codex-rescue` is invoked via the `Agent` tool, the `Agent` call itself can
return in well under a minute after doing nothing but launching an independent
background job tracked by the Codex plugin's own `/tmp/codex-companion/<project>-<hash>/jobs/<job-id>.json` +
`.log` (look for phrasing like "Codex Task started in the background as task-..." in the
Agent's result). That inner job is untracked by the harness's own background-task
system, so its actual completion does **not** trigger an automatic wakeup -- only the
Agent call's own (premature) return does.

**Why:** After delegating a large pylint fix-up to `codex:codex-rescue`, said "I'll
report back when it's done" and then simply stopped acting -- there was no wakeup
mechanism that was ever going to fire, since the real work was a detached job the Agent
call had only just kicked off. When the user asked "Why didn't you wake up when it
finished?", had to admit "I'll report back" was an empty promise, not a real
commitment. That failure mode is a specific case of the general rule above ("Do not say
'Noted.' ... without immediately taking the concrete action that backs it up") -- saying
"I'll report back" or "noted for next time" without a real mechanism behind it is the
same violation, not a lesser one.

**How to apply:** Immediately after a `codex-rescue` Agent call returns, check whether
the result is an actual completion or just a handoff -- read the job's `<job-id>.json`
(same directory as the log file; see the log-path instruction above) and check its
`status` field (`running` vs `completed`). If it's still running, either poll it with `Monitor` on the
log file until `status` flips to `completed`, or use `ScheduleWakeup` at an interval
matched to expected task duration. Never tell the user "I'll report back" or "noted"
and then just stop -- either take the action that makes that true (start a poll/wakeup,
or save to memory/a durable file) in the same turn, or don't say it.

### Never name a shell variable `status` when polling a Codex job

When writing a poll loop (e.g. a `Monitor` command) that reads a Codex job's `<job-id>.json` to watch its `status`/`phase` fields until completion, never assign the result to a shell variable literally named `status` -- this is exactly where it keeps recurring. zsh reserves `status` as a read-only alias for `$?` (last exit code), so `status=$(python3 -c "...")` fails immediately with `read-only variable: status`, silently killing the poll loop. Use `job_status` (or similar) instead.

### Don't use `isolation: "worktree"` for codex-rescue Agent calls

`isolation: "worktree"` on the `Agent` tool call intermittently breaks Codex's own sandbox for that delegation: the Agent tool creates a fresh git worktree directory, but Codex's sandboxed subprocess (`sandbox: "workspace-write"`, scoped to whatever `cwd` it's given -- see `codex-companion.mjs`) sometimes can't actually write inside that freshly-created path, failing with `mkdir: Read-only file system` even though the real filesystem is fully writable (verified directly: plain `mkdir` from the host shell succeeds, `rw` ext4, plenty of free space). This looks like a race or stale-mount issue between worktree creation and Codex's sandbox view of the filesystem being established -- not a real permissions problem, and not something configurable via `~/.codex/config.toml` (per-project `trust_level = "trusted"` is already set there for repos this happens in).

There is no "disable sandbox checking entirely" toggle in the plugin -- `codex-companion.mjs` only exposes the binary `--write` (to `workspace-write` sandbox) vs. read-only choice, no unrestricted mode.

**Workaround**: don't pass `isolation: "worktree"` when delegating to `codex:codex-rescue` for implementation work in a repo you already have checked out on the right branch. Let Codex operate directly on the main working directory instead -- reliable in practice, since the path already exists and is already trusted. Trade-off: Codex shares the literal working tree rather than an isolated copy, which is fine as long as you aren't concurrently editing files yourself while it runs.

## Cursor delegation workflow

Use `cursor-plugin-cc` for small-to-medium implementation tasks whose design is already settled. Claude owns the plan, architectural decisions, and review; Cursor executes the specified edits and verification. When delegating automatically from Claude, use the plugin's `cursor-runner` subagent. For an existing approved plan or spec, use `/cursor:from-plan --delegate`; for a small, obvious one-off, use `/cursor:delegate` directly.

Give Cursor a self-contained task with all five of the plugin's required sections: Goal, Repo context (including the applicable `AGENTS.md`, `CLAUDE.md`, or `.cursor/rules`), Acceptance criteria, Files to touch, and How to verify, followed by explicit guardrails and non-goals. Keep each delegation to at most about 5 steps, 10 files, and 2 architectural layers. Split anything larger into independently reviewable slices and have Claude review each slice before starting the next. A task file generated by `/cursor:from-plan` is the durable contract for the delegation; keep it with the implementation and include it in the eventual commit unless the target repo's conventions say otherwise.

After Cursor reports completion, Claude must read the actual diff and independently rerun the relevant lint and tests rather than trusting Cursor's summary. Treat weakened tests or softened assertions as findings to investigate. Fix trivial one-line nits directly; use `/cursor:resume "fix X"` for a real defect within the same task. Use `--fresh` when the topic changes or the previous Cursor run went off track. Escalate from the default fast Composer model only when the task or a failed attempt gives a concrete reason.

### Never have Cursor perform git write operations

Do not ask Cursor to create or switch branches, commit, push, merge, or open pull requests. Read-only git inspection is fine, but Claude owns every git write after reviewing Cursor's diff and rerunning verification. Because Cursor runs with `--force` by default and can edit the current working tree freely, inspect existing changes before delegation and do not edit overlapping files while a Cursor job is running.

### Track background Cursor jobs through the plugin

The `cursor-runner` subagent should use foreground execution by default, using `--background` only when the user explicitly requests it or the task clearly exceeds roughly five minutes. If a Cursor job is launched in the background, surface its job ID immediately, monitor it with `/cursor:status <job-id>`, and retrieve the completed report with `/cursor:result <job-id>`. Use `/cursor:cancel <job-id>` for a stuck or no-longer-needed job. Do not say "I'll report back" and end the turn without a real polling or wakeup mechanism; the plugin's background worker does not by itself make Claude resume work when it finishes, and `SessionEnd` cancels any still-running jobs from that Claude session.

For normal status and results, use the plugin commands above. The raw `cursor-agent` event stream under the plugin's job-registry root (normally `~/.cursor-plugin-cc/jobs/<repo-hash>/logs/<job-id>.ndjson`, though `CURSOR_PLUGIN_CC_HOME` can override it) is intended for troubleshooting, not the human-readable live-log workflow used by `codex-plugin-cc`.

### `node` isn't on PATH when delegating -- nvm needs an interactive shell to load

The plugin's `delegate.mjs` wrapper needs a JS runtime and expects `node` on PATH, but `node` comes from `nvm`, which is only loaded via a snippet in `~/.zshrc` (`[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"`) -- that only runs for an interactive shell that sources the profile. The non-interactive/sandboxed shell that spawns a Cursor delegation never sources `~/.zshrc`, so `node` isn't there. `bun` (`~/.bun/bin/bun`) is a working drop-in substitute -- it runs `.mjs` files directly and has been confirmed to work without issue as a `node` replacement for this specific wrapper. If a delegation fails with `node: command not found` (or similar), try `bun` before assuming something deeper is broken. This is an environment fact, not Cursor-specific -- any tooling that shells out to a node-based script from a non-interactive context will hit the same thing.

## Claude Code private-memory enforcement

The `jasmeralia-personal-hooks` plugin enforces the shared memory guidance with a `PreToolUse` confirmation hook that fires on writes to Claude's private project memory and quotes the four exceptions before the write goes through.
