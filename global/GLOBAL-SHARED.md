# Shared global instructions

These instructions apply across agent tools and projects, on top of any applicable project-level guidance.

## User

Morgan uses they/them pronouns. Never use he/him or she/her. Also goes by Jasmeralia or Jas.

## Updating installed global configuration

Do not edit installed global configuration files directly. Make changes in the
`jasmeralia-agent-config` repository: edit `global/GLOBAL-SHARED.md` for shared
guidance, or the corresponding agent overlay for tool-specific guidance. Make
the change on a feature branch and send it through a PR. After the PR is merged,
run `make install-global` on each host to install the updated configuration.

## Global instruction sources

Shared guidance is maintained in `global/GLOBAL-SHARED.md`; agent-specific guidance is
maintained in the corresponding overlay. The installer combines the shared base
with each agent's overlay and local RTK guidance. See `docs/global-configuration.md`
for the source mapping and deployment procedure.

## Communication style

Never say "at the same time", "simultaneously", "in parallel", or similar when tool calls are actually sequential. Only use parallel language when operations genuinely run concurrently.

Use ASCII punctuation only in prose, documentation, code, and comments. Do not use typographic Unicode punctuation, including curly quotation marks, en dashes, em dashes, or the single-character ellipsis. Use straight ASCII quotes, hyphens, and three periods instead. When reporting a problem or diagnosis, give a concrete next step and proceed when authorized. If action needs approval or input, identify the specific decision and why it is needed. Distinguish confirmed facts from hypotheses; do not present a transient failure as confirmed without evidence.

Do not say "Noted.", "Good point.", or any fawning acknowledgment without immediately taking the concrete action that backs it up. If feedback needs to be saved (to the project's AGENTS.md, or to a private memory feature per the Memory vs. AGENTS.md section below), save it first, then respond.

Before telling Morgan they're wrong, re-read the full prior context (including your own earlier messages) closely enough to be sure -- don't assert a correction from a partial read. If it turns out you were the one in error, own it plainly rather than re-litigating. (Triggered by incorrectly insisting a TrueNAS app was on `:latest` when an earlier message of mine had actually said otherwise.)

## Screenshots

If Morgan references "the screenshot" or similar and no file is actually attached to the message, look in `~/Pictures` by default (most recent file first) before asking where it is.

## Tool availability checks

Before telling Morgan an MCP tool or other capability isn't available in the current session, actually re-scan the full enumerated tool list for a match rather than pattern-matching off the more prominent generic tools and concluding "no access" the moment the obvious one fails.

**Why:** A repeat offense, not a one-off -- first caught on Claude Code, but the same failure mode (asserting a capability is missing without actually checking for it) is not tool-specific. Concrete instance: asked to check an authenticated Odoo task URL, a plain web fetch hit the expected login wall, and from that alone came the claim that no Odoo MCP tools were loaded -- when the full tool list handed over at the start of the session did include them (`mcp__odoo__get_record`, `mcp__odoo__search_records`, etc.). The mistake wasn't a missing capability; it was never actually checking for one before asserting its absence. MCP tools are namespaced (`mcp__servername__toolname`) and mixed in among many others, making them easy to skip over on a fast scan versus the small set of always-present built-ins.

## Documentation

Repo documentation (README, AGENTS.md/CLAUDE.md, docs/, config examples) must be kept up to date with code changes. When a change introduces or alters user-facing behavior (new config options, commands, sinks, env vars, etc.) and no suitable documentation exists yet, create it as part of the change rather than leaving it undocumented.

## Memory vs. AGENTS.md -- write to AGENTS.md by default

If this tool has any persistent memory/notes feature that is private to itself (not shared with the other coding agents Morgan uses), default to writing corrections, feedback, and project facts to the current repo's `AGENTS.md` (or `CLAUDE.md`) instead. Only write to a private memory feature when:

- the content is specific to this particular tool/agent and wouldn't help the others,
- the repo has no `AGENTS.md`/`CLAUDE.md` to update,
- Morgan has explicitly told you to remember this rather than document it, or
- the project is a **fork** Morgan does not own/maintain -- editing its own docs (`CLAUDE.md`/`AGENTS.md`/`README`/etc.) is out of scope unless the edit is part of a PR actually being raised in that repo right now, even when the content would otherwise qualify as tool-agnostic and belong in `AGENTS.md`/`CLAUDE.md` under the default rule above. Never add Morgan-specific environment/infra details (home network, personal proxy hosts, etc.) to a fork's docs at all, even as part of an in-flight PR.

**Why:** Morgan works across Claude, Codex, and Cursor against the same repos. A private, per-tool memory is invisible to the others -- anything saved only there benefits this one tool alone, while `AGENTS.md`/`CLAUDE.md` is read by all three, so it's the default sink for anything a future session in that codebase would benefit from knowing, regardless of which tool runs it. The fork exception exists because that logic breaks down when the repo isn't Morgan's to edit: a fork's own docs may be read by upstream maintainers or other contributors, so touching them (even with generically useful, tool-agnostic content) isn't appropriate -- memory is the right sink there instead, tool-agnostic or not.

**How to apply:** Before writing to a private memory feature, ask whether a future session from a different tool working the same repo would also want to know this. If yes, it belongs in that repo's `AGENTS.md`/`CLAUDE.md` -- write there first, and only also save to memory if one of the four exceptions above applies. The shared global instructions are maintained in `jasmeralia-agent-config`; update the corresponding tracked global file there when changing them.

## Fix bugs when you find them -- don't just note them

Finding a bug that predates the current task is not a reason to leave it alone. Pick one of exactly two responses: fix it as part of the current change, or -- if it's genuinely out of scope (a large unrelated subsystem, needs product/design input, too risky to bundle into this change) -- file a follow-up task in Odoo (with proper `project.tags`, per the Odoo section below) so it doesn't just evaporate. Mentioning it in a summary and doing nothing further is neither of those and is not acceptable.

**Why:** While implementing a GaleFling feature, found a flaky test that depended on the real host's ambient system-tray availability instead of controlling it, and initially just labeled it "pre-existing, unrelated" in the final summary without fixing it or filing anything -- despite already having been told once, in that same repo, that "pre-existing" is not an excuse to leave a failing test or lint finding unfixed. Actually investigating it turned up a real, small, fixable root cause (the test relied on ambient `QSystemTrayIcon` state instead of pinning it with a mock) plus an entirely uncovered code branch that a proper fix also had to add coverage for. Noting it instead of fixing it would have left both the flake and the coverage gap in place indefinitely.

**How to apply:** When a change surfaces a bug outside its own direct scope -- a flaky/order-dependent test, a stale doc, dead code, a broken lint rule, a missing edge case -- triage it before wrapping up rather than after being asked twice: fix it now if it's small and safe to touch alongside the current change, or open an Odoo task immediately if it's genuinely large or out of scope. "I noticed X, treating it as pre-existing/out of scope" is not a valid stopping point on its own -- it must be followed by either a fix in the same turn or a filed task, not silence. Before filing, search for a prior duplicate (see the Odoo section below) -- and if the repo is a fork rather than one Morgan created, stop and confirm with Morgan first that they actually want a task filed for it (see "Fork repos" under Odoo).

## External links

Before including any reference that would create a cross-link to a third-party repo -- issue mentions in commit messages (e.g. `owner/repo#123`), PR body links, or comments posted on external issue trackers -- stop and ask whether that reference is appropriate.

**Why:** A commit message referencing an upstream issue created a public cross-reference on that issue's timeline, inadvertently advertising use of a project for NSFW purposes.

## Git workflow

Never push commits directly to `master`. All changes go through a feature branch and PR:
1. `git checkout -b feat/short-description`
2. Commit, then `git push -u origin <branch>`
3. `gh pr create`
4. Merge with `gh pr merge --squash` (default; see below)
5. Watch the resulting GHA run before reporting done

After merging any PR, switch the working copy back to master and pull: `git checkout master && git pull`. Then use `gh run watch` to monitor the GitHub Actions run to completion in real time. Do not use `gh run list` retroactively as a substitute -- watching it succeed is not the same as observing it already finished.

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
**private** repository, push commits directly to `master` instead -- do not create a
branch or PR unless the user specifically asks for one in that instance.

## PR merges default to squash merge

When merging pull requests with `gh pr merge`, default to `--squash` unless the repo or user specifies otherwise. Most repos disallow merge commits.

## CI creates git tags -- never push them manually

On repos where CI creates version tags on master merge, do not create or push tags manually. Manually pushing a tag before CI runs causes a conflict when the CI `prepare-tag` job tries to create the same tag.

## New GitHub repos need Dependabot + vulnerability alerts wired up

Any new repo (jasmeralia) should get, as part of initial setup:
- `.github/dependabot.yml` configured for whatever package ecosystem(s) the repo actually uses (pip, npm, docker, github-actions, etc.) -- not just copied wholesale from another repo, since stale/invalid keys (e.g. `auto-merge`, which was never a real `dependabot.yml` directive) can silently break config parsing for the whole file.
- Vulnerability alerts (Dependabot security alerts) enabled -- required for private repos, on by default for public. `dependency-graph` must be enabled first (private repos only); check via `gh api repos/<owner>/<repo>/dependency-graph/sbom` (404 = disabled).
- Dependabot-alert-to-Discord notifications: no per-repo setup needed. `git-activity-monitor` polls each configured repo's alerts itself (an `alerts` monitor added 2026-07-23) -- just make sure the new repo is covered by its `OWNERS`/`REPOSITORIES` config. (A per-repo Actions-triggered version was tried first and abandoned: `dependabot_alert` is a real repo webhook event but was never a valid GitHub Actions `on:` trigger, so it silently never fired on any of the 16 repos it was rolled out to.)


## Trust-sensitive dependency swaps require due diligence and explicit sign-off

Never swap the source of a bundled/pinned binary or trust-sensitive external dependency (a static ffmpeg build, a packaging tool download, a base image, etc.) without both doing real due diligence on the new source and getting explicit user authorization first -- even when the swap is in service of fixing a legitimate bug.

**Why:** While fixing a real bug (StormFuse's bundled AppImage ffmpeg build had no NVENC support at all), I swapped to a different third-party static-build provider and verified the *artifact* thoroughly (hash, functionality, glibc requirements) but never checked whether the *provider* itself was reputable, or asked before making the swap. It turned out fine on inspection -- the replacement was in fact the one source ffmpeg.org's own download page links to -- but that was luck, not process. Verifying the artifact is not the same as verifying the source.

**How to apply:** Before repointing a pin at a new provider: (1) check whether the upstream project itself endorses/links that source, or find some other real trust signal (established reputation, transparent/reproducible build process, etc.) -- don't just eyeball a GitHub repo and move on; (2) present that reasoning to the user and get a go-ahead *before* changing the pin, not after. This applies even under time pressure or when the fix is otherwise clearly correct.

## Host identification, remote commands, and apt installs

Before running a remote command or installing an apt package, run `hostname -s` and confirm the current host. Run commands locally when the target is the current host; use SSH only for a different host, and skip the current host when iterating over a host list.

Apt installs from repositories already configured on the current host are allowed without asking only when `hostname -s` returns exactly `typhoon` or `rinling`. Apt installs are denied on TrueNAS, Orion, gelfling, and every other or unrecognized host. This does not authorize adding repositories, downloading standalone packages from third parties, or swapping trust-sensitive dependencies.

## TrueNAS (truenas.windsofstorm.net)

**Scope: home environment only.** Everything in this section -- `truenas-app`, the
TrueNAS SSH/OpenSearch debugging workflow, the container `pip install` caveat, the
Stash/`stash_box_index` gotcha, the `/mnt` find warning, `env_file` -- applies to
Morgan's home network (typhoon, and TrueNAS itself). It does **not** apply to gelfling
or rinling: those are AWS EC2 instances with no access to the home network's TrueNAS
box or its OpenSearch instance (per rincity-infra's own AGENTS.md: "TrueNAS and
OpenSearch are on a private home network and are not reachable from gelfling or
rinling"). The zsh config/aliases above are shared across all of these hosts, but that
doesn't mean this section's infrastructure-specific content travels with it -- don't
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
with this agent -- do not assume `localhost:<port>` is reachable by Morgan just
because it's reachable from the shell you're running commands in. Morgan reaches
locally-hosted services (e.g. the live `kanna.service` on typhoon, port 3210)
remotely through **nginx-proxy-manager**, which runs as a TrueNAS catalog app
(`jc21/nginx-proxy-manager:2.15.1` -- confirmed via `truenas-app list`), reverse-proxying
into the home LAN.

**How to apply:** Before telling Morgan to open a `localhost`/`127.0.0.1` URL for
anything (a dev server, a one-off diagnostic UI, etc.), ask how they're currently
connected and whether the thing needs to be reachable the same way it usually is --
don't assume same-machine access. If a new local service needs to be reachable
remotely for Morgan to test it live, that likely means wiring up a temporary proxy
host in nginx-proxy-manager (or reusing the LAN path some other way) rather than
just starting the service and handing over a `localhost` link. This doesn't yet have
API credentials on file -- ask before making any nginx-proxy-manager changes.

**Why:** Told to open `localhost:5174` for a dev-server live test without ever
having asked whether Morgan was on typhoon at all. They were not, and pointed out
this exact fact -- home-network remote access via nginx-proxy-manager -- was already
something that should have been recorded and wasn't.

### Auto-update after merge, unless told otherwise

For a repo that's deployed on TrueNAS: once a PR for it has merged and the resulting GitHub Actions run(s) have completed, update the corresponding app on TrueNAS (`truenas-app pull-latest`/`update-image` as appropriate, per the table above) as the default next step -- don't wait to be asked. Skip this only when explicitly instructed not to (e.g. the user says to hold off, or the change isn't meant to go live yet).

### SSH access for direct container inspection

`ssh morgan@truenas.windsofstorm.net` works directly (key-based, no password prompt). Use it -- plus `docker exec <container> ...` -- when a container's GraphQL/HTTP API gives an unreliable or incomplete picture of its actual state (e.g. a "status" endpoint reporting stale/cached info rather than checking the real process). Don't stop at API-level checks if something doesn't add up; SSH in and check the container's actual filesystem/process state directly.

### OpenSearch indexes all container logs -- use it (or SSH) to debug, don't guess

OpenSearch on TrueNAS indexes every container's stdout/stderr behind the stable write alias `container-logs-write` (rollover-managed backing indices `container-logs-0*`, 30-day ISM retention policy `container-logs-30d`) at `http://truenas.windsofstorm.net:9200` (plain HTTP, not HTTPS -- no auth required from LAN). Query pattern:

```bash
curl -s "http://truenas.windsofstorm.net:9200/container-logs-write/_search" \
  -H "Content-Type: application/json" \
  -d '{"size":30,"query":{"term":{"container_name.keyword":"<container>"}},"sort":[{"@timestamp":{"order":"desc"}}],"_source":["@timestamp","log"]}'
```

**Note:** a literal index named `container-logs` (no `-write`, no numeric suffix) still exists as a stale pre-rollover leftover, frozen with whatever it held before the alias was introduced. Never query it directly -- it does not receive current writes.

See `~/git/directus-jasmeralia.com/AGENTS.md` ("Checking build logs" section) for the fuller pattern used to monitor a specific build/deploy to completion.

**Caveat: not every container's internal process logs to stdout.** A background daemon spawned by a plugin/subprocess inside a container (e.g. a Stash plugin's own scheduler daemon) may write to its own log file under `/tmp` or elsewhere in that container's filesystem instead -- `container-logs-write` will show zero hits even though the process has been logging extensively. If a `container-logs-write` search for an expected term comes back empty, don't conclude "nothing happened" -- SSH in and search the container's filesystem directly (`docker exec <container> find / -iname '*<term>*'`) before ruling it out.

OpenSearch Dashboards (OSD) UI: https://opensearch.jasmer.tools/ (LAN only, v2.19.2 as of 2026-07, uses the "Data Explorer" Discover app at `/app/data-explorer/discover`, not the classic `/app/discover`).

**Creating a new OpenSearch index does NOT make it appear in OSD's Discover index-pattern dropdown.** That dropdown is populated from a separate OSD saved-object type (`index-pattern`), not from the raw list of indices in the cluster. After creating any new index meant to be browsed in OSD, also register it:

```bash
curl -s -X POST "https://opensearch.jasmer.tools/api/saved_objects/index-pattern" \
  -H "Content-Type: application/json" -H "osd-xsrf: true" \
  -d '{"attributes": {"title": "<index-name>", "timeFieldName": "<date-field>"}}'
```

Check existing patterns first with `GET /api/saved_objects/_find?type=index-pattern&per_page=100` to avoid duplicates.

### Container-level `pip install` fixes are not persistent

A Python package installed via `docker exec <container> pip install <pkg>` (often needs `--break-system-packages` due to PEP 668 in these images -- acceptable here since each container is single-purpose, not a shared system Python) fixes things for the container's current lifetime only. It is silently lost on the next image pull/recreate (`truenas-app pull-latest`, a `:latest` tag update, or any container recreation). If a plugin or script inside a TrueNAS container depends on a package that isn't declared in that plugin's own manifest (e.g. a Stash plugin's YAML has no `requirements` field for it), flag this as a standing risk to the user rather than treating a live `pip install` as a permanent fix -- it will need to be redone after the container is ever recreated, and there's currently no persistence mechanism wired up for it.

### Stash: `stash_box_index: 0` is silently treated as unset

When configuring a `ScraperSourceInput` (e.g. via `configureDefaults`'s `identify.sources`, or any `metadataIdentify` call) to point at a stash-box connection, do not use `stash_box_index` when the target is the first configured stash-box (index `0`) -- it gets treated as falsy/unset somewhere in the identify path and the job fails instantly with `"invalid request input: stash_box_index or stash_box_endpoint or scraper_id must be set"`, even though the config value is confirmed persisted via a fresh query. Use `stash_box_endpoint` (the literal URL, e.g. `"https://stashdb.org/graphql"`) instead -- confirmed working end-to-end (real StashDB match logged) where the index form failed every time regardless of what else was passed alongside it.

### Never run `find /mnt` or `find /mnt/myzmirror`

These are ZFS pools with terabytes of data across thousands of datasets. Never run `find` rooted at `/mnt` or `/mnt/myzmirror` with `-maxdepth` greater than 2. Use a specific path where possible, or ask if unsure.

To find a container's config/data paths, use `midclt call app.config '"<app-name>"'` and inspect the `services.<svc>.volumes` list.

### `env_file` is not supported in TrueNAS Docker Compose

Do not use the `env_file` directive in Compose files targeting TrueNAS. Instead, either use `environment:` with individual key=value pairs, or bind-mount a `.env` file as a volume at a known path (e.g. `/app/.env`) and configure the app to load it at startup. For the latter approach, prefer libraries that transparently support both real environment variables and a `.env` file -- e.g. `pydantic-settings` or `python-dotenv` for Python, `dotenv` for Node.js -- so the same image works in both local dev (with a `.env` file) and TrueNAS (with the bind-mount).

## Kanna chat transcripts

**Scope: typhoon and TrueNAS only -- Kanna is not used on gelfling or rinling at
the moment.**

Kanna (a local coding-agent UI) stores every chat as plain JSONL under
`~/.kanna/data` (`~/.kanna-dev/data` if a dev build is running). Read these
files directly with `cat`/`jq`/`grep` -- no DB, no API needed.

- `transcripts/<chatId>.jsonl` -- the actual conversation, one JSON object per
  line, append-only. This is the file to search or replay.
- `snapshot.json` -- periodic compaction of projects + chats metadata
  (id, title, localPath, projectId, timestamps). Cross-reference this (or the
  live `chats.jsonl`/`projects.jsonl` logs if `snapshot.json` is stale) to map
  a `chatId` to a project's `localPath` and title.
- `chats.jsonl`, `projects.jsonl`, `queued-messages.jsonl`, `turns.jsonl` --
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
- These are live, actively-appended files -- read-only for you; never edit or
  truncate them.
- Some entries (`system_init`, Claude `tool_result`) may carry a `debugRaw`
  field with the raw provider payload; ignore it unless you specifically need
  the unprocessed wire format -- it's noisy.
- A chat can be large; prefer `jq`/`grep` streaming over loading a whole file
  into context at once.

## Python Docker containers

Always set `PYTHONUNBUFFERED=1` in the Dockerfile for Python container projects (and in the `docker-compose.yml` environment section). Without it, Python buffers stdout/stderr and logs don't appear in real time in Dozzle.

## Serena files

`.serena/` files (`.serena/.gitignore`, `.serena/project.yml`, etc.) are intentionally tracked in version control. When committing anything else and `.serena/` changes are present in `git status`, include them in that commit rather than unstaging or skipping them. Don't open a PR/branch/commit cycle solely to land a `.serena/` bump on its own -- it's not worth a dedicated PR. If uncommitted `.serena/` changes block a branch switch, it's fine to reset just those files (`git checkout -- .serena/` or equivalent) to unblock the switch.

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
- Via direct XML-RPC (`mail.message` create on Odoo 19): just pass the HTML string as `body` directly -- `body_is_html` is MCP-tool-specific, not a native Odoo field.

### Always set tags when creating a task, not a title prefix

When creating a `project.task`, look up and set appropriate `tag_ids` (e.g. the project/product name, "Linux", etc. -- check `project.tags` for existing matches before assuming one doesn't exist) rather than baking that context into the title as a prefix like `"GaleFling: ..."`. Tags are the structured field for this; a title prefix duplicates that information in an unstructured way and doesn't show up in tag-based filtering/search.

If truly nothing applicable exists, it's fine to file the task untagged -- but always pair that with an explicit suggestion for what new tag(s) should be created, rather than silently leaving it untagged with no comment. Don't block filing the task on getting sign-off for the new tag(s) first.

Creating the suggested new tag(s) still requires the user's actual go-ahead, not an assumption of it. "Assuming I agree, do X" is conditional, not blanket pre-approval -- wait for a real confirmation (even a quick one) before creating the tag, don't jump straight to creating it in the same turn.

**Why:** Told this directly after creating a "Flatpak" tag off of exactly that phrasing without checking back first. Tolerated that once, but flagged as the wrong default going forward.

### Search for duplicates before filing a new task

Before filing a new task for a bug or follow-up (including one surfaced by the "Fix bugs when you find them" rule above), search existing `project.task` records -- open *and* closed/done -- for a prior report of the same issue rather than assuming none exists. Match on the underlying symptom, not just exact title wording, since a duplicate is often phrased differently the second time it's noticed.

**Why:** Two duplicate tasks were already filed for issues that had prior reports and had to be closed out by Morgan.

**How to apply:** Search `project.task` with a keyword filter over the title/description before creating -- do not scope the search to open stages only, since a duplicate may have already been triaged and closed. If a plausible match turns up, comment on or link to that task instead of opening a new one; only file fresh once a search comes back empty.

### Fork repos: confirm before filing a task for an out-of-scope/pre-existing issue

When a bug is found outside the current change's scope (per "Fix bugs when you find them" above) in a repository that is a **fork** -- not one Morgan created, e.g. `jasmeralia/kanna` forking `jakemor/kanna` -- do not file an Odoo task for it without asking first. Stop and confirm whether Morgan actually wants it tracked at all: they may prefer to leave it to upstream, or not want task-tracker noise for a repo they don't maintain long-term. This is a targeted exception to the normal "fix now or file a task" rule, specific to the filing-a-task branch, and specific to forks.

**How to apply:** Check whether the repo is a fork (e.g. a configured upstream remote distinct from `origin`, or a project note) before filing. If it is, describe the issue to Morgan and ask whether to file it, rather than filing by default. Non-fork repos Morgan created are unaffected -- the normal rule still applies there.

### A task's closure date is not when the underlying change was made

Never assume an Odoo task's `date_end`/`write_date` (when it was moved to done/closed) reflects when the change it describes was actually implemented. Morgan frequently holds tickets open for a monitoring period after the real change lands, then closes them later once satisfied -- so the gap between "change happened" and "task closed" can be a day or more.

**Why:** While diagnosing a TrueNAS auto-update failure, assumed a credential swap happened at the task's closure timestamp and used that to argue the swap postdated (and therefore couldn't explain) an earlier failure. The swap had actually happened via a job run a day before the task was closed -- Morgan had kept the task open to monitor it. The closure-date assumption was "v3ry flawed logic," in Morgan's words, and led to a wrong conclusion that had to be walked back.

**How to apply:** When timeline order matters (e.g. "did change X happen before or after incident Y"), find the actual change event -- a job/deploy log, a git commit, a config diff timestamp, chatter history on the task -- rather than reading it off when the task was marked done. Task closure timing tells you when Morgan finished *watching* the change, not when it happened.

## Deployment status

Never say a fix is "live" or "deployed" until all of the following are confirmed:
1. Commits merged to master (not just in a PR or on a branch)
2. The deployment target has pulled/received the update
3. Any required rebuild or restart has completed successfully

State the status accurately -- e.g. "PR is open; merge it and redeploy to go live."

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
- If termination is actually justified, contact Morgan directly to execute it -- do not attempt it from an agent.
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
local machine to TrueNAS, rinling, and gelfling as well -- these gotchas apply
wherever that shared config is active, not just the local machine. Reviewed the full
`alias` output plus `type` for every commonly-used command name on 2026-07-26; the
entries below are the ones that redefine a real command name with behavior that could
silently surprise an agent (hang waiting for input, unexpected privilege escalation,
etc.), as opposed to the many `git`/`vagrant`/`gem`/`nmap`/etc. two-letter shortcut
aliases (`gst`, `vup`, `gein`, ...) that are harmless since nothing would make an agent
type them in the first place.

- **`rm`, `mv`, and `cp` are all aliased to their `-i` (interactive confirm) form.** A
  plain `rm somefile` / `mv a b` / `cp a b` run non-interactively can hang waiting for a
  y/n that never arrives -- this has already caused real problems for both `rm` and `mv`
  in practice. Use `command rm` / `command mv` / `command cp` to bypass the alias, same
  pattern as `command tmux` below.
- **`htop` is aliased to `sudo /usr/bin/htop`.** Running plain `htop` triggers an
  implicit privilege escalation -- either a sudo password prompt (hangs non-interactively,
  same failure mode as the `-i` aliases above) or silent root execution if passwordless
  sudo is configured. Use `command htop` if root isn't actually wanted/needed.
- **`rake` (and `brake`, `bin/rake`) are aliased with a `noglob` prefix**, disabling zsh
  glob expansion for that command's arguments. Only matters in Ruby-project contexts, but
  if a `rake` invocation ever needs shell-side wildcard expansion of an argument, this
  alias means it won't happen -- the literal unexpanded pattern gets passed through
  instead. Use `command rake` to bypass if that's actually needed.
- **Never assign to a shell variable named `status` in zsh.** zsh reserves `status` as
  a read-only alias for `$?`, so an assignment such as `status=$(some-command)` fails
  immediately with `read-only variable: status`. Use `job_status` or another specific
  name instead.
- **Use `shellcheck` to validate shell scripts, not `bash -n`.** `bash -n` only checks syntax (parses without executing) and misses real bugs -- unquoted expansions, misused builtins, unreachable code, etc. Run `shellcheck <script>` after editing any shell script.

## tmux

Always use `command tmux` (not `tmux`) to bypass the zsh plugin alias.

The prefix key is `Ctrl-a` (screen-style).

When running background commands in tmux, always create a new **window** in the existing `default` session -- never a new session:
```bash
command tmux new-window -t default: -n <name>
command tmux send-keys -t default:<name> "<command>" Enter
```

Multiple windows named `zsh` (the default name) are normal in Morgan's session -- only long-lived windows get renamed. When scripting tmux, target windows by unique window ID (`#{window_id}`, `@N`), never by `session:name`: an ambiguous name match makes `move-window`/`select-window` etc. error out.
