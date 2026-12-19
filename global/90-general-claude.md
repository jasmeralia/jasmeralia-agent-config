# Claude Code global guidance

The shared instructions are maintained in `the numbered `*-global.md` topic files`. This file contains Claude Code-only guidance and is appended to that shared guidance files when installed as `~/.claude/CLAUDE.md`.

## Codex mentoring workflow

For substantial implementation tasks: Claude writes a locked-down spec (explicit file paths, decisions already made, non-goals, acceptance criteria -- no open design questions left for Codex), Codex implements, Claude verifies adversarially by reading the actual diff and re-running lint/tests independently rather than trusting Codex's self-report.

After Codex reports done: treat any test-weakening (loosened assertions, softened expectations) as a finding to investigate. Fix trivial one-line nits directly rather than round-tripping to Codex. Reserve Codex round-trips for real, scoped defects.

### Never have Codex perform git write operations

When delegating implementation work to Codex, do not instruct it to create branches, commit, push, or open PRs. Read-only git commands (`git status`, `git diff`, `git log`, etc.) are fine for Codex to run as part of its own investigation, but all git *write* operations are Claude's responsibility, done after reviewing Codex's diff: stage and commit, then follow the repository-appropriate branch, push, and PR workflow in the Git workflow section above.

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

## Claude Code private-memory enforcement

The `jasmeralia-personal-hooks` plugin enforces the shared memory guidance with a `PreToolUse` confirmation hook that fires on writes to Claude's private project memory and quotes the four exceptions before the write goes through.
