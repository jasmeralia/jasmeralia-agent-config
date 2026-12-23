## Odoo

### Use verified task URLs

Do not guess or infer an Odoo instance hostname or route when linking to a task. For
Morgan's Odoo instance, use the verified task URL format
`https://winds-of-storm.odoo.com/odoo/all-tasks/{id}`. Replace `{id}` with the numeric
task ID. Do not substitute another hostname or construct a route from an Odoo model
name. If the instance or route has not been verified, provide the task number without a
link.

### Desktop GUI application project

The **Storm Desktop Suite** project (project 5) is exclusively for the three repos
GaleFling, TempestTrace, and StormFuse. No other repo or task belongs in that project,
regardless of whether it is a GUI app or supports Windows.

## Current project routing

The active Odoo projects are:

- **AI Tooling (project 9):** AI agent, provider, plugin, and tooling work, including
  this repository.
- **Jas Finances (project 3):** personal finance work.
- **Jasmeralia.com (project 4):** the Jasmeralia.com website and related services.
- **Media Management (project 6):** media library and media-management work.
- **Rin-City.com (project 1):** Rin-City.com site work.
- **Storm Desktop Suite (project 5):** only GaleFling, TempestTrace, and StormFuse.
- **Twice Burned (project 7):** Eleiri Ren'py AVN work.
- **Winds of Storm (project 2):** Winds of Storm business and infrastructure work.

Use the project matching the task's product or workstream. Do not place unrelated work
in Storm Desktop Suite just because it is a GUI app or supports Windows. If a task does
not clearly fit these scopes, inspect the relevant project's existing tasks or ask
Morgan before filing. Always set appropriate `project.tags`.

### Closing a task requires both `stage_id` AND `state`

To fully close an Odoo project task, always set both fields:

- `stage_id`: the project's Done/Completed stage ID
- `state`: `"1_done"`

Setting only the stage leaves `state` as `"01_in_progress"`, so the task still appears
active in Odoo despite being in the done column.

### Keep task stages in sync with implementation

This workflow applies to Claude, Codex, Cursor, and other agents.

Leave a task in its current stage during planning, research, and discussion. When
implementation begins - when you start changing code, configuration, or infrastructure
for the task - move it to that project's **In Progress** stage. Look up the project's
stage rather than assuming stage IDs are shared between projects.

When implementation is complete but the change needs longer-term monitoring before it
can be closed, move the task to **Pending Verification** if that project has such a
stage. If it does not, leave the task in an appropriate active stage. Close it only
after monitoring is complete, setting both `stage_id` and `state` as described above.

### Chatter messages and comments must be HTML

Always send Odoo chatter messages and comments as HTML. Plain text collapses all
whitespace into one unbroken paragraph.

- Via MCP tool (`mcp__odoo__post_message`): pass `body_is_html=True` with the HTML body.
  - Via direct XML-RPC (`mail.message` create on Odoo 19): just pass the HTML string as
  `body` directly -- `body_is_html` is MCP-tool-specific, not a native Odoo field.

### Always set tags when creating a task, not a title prefix

When creating a `project.task`, look up and set appropriate `tag_ids` (e.g. the
project/product name, "Linux", etc. -- check `project.tags` for existing matches before
assuming one doesn't exist) rather than baking that context into the title as a prefix
like `"GaleFling: ..."`. Tags are the structured field for this; a title prefix
duplicates that information in an unstructured way and doesn't show up in tag-based
filtering/search.

If truly nothing applicable exists, it's fine to file the task untagged -- but always
pair that with an explicit suggestion for what new tag(s) should be created, rather than
silently leaving it untagged with no comment. Don't block filing the task on getting
sign-off for the new tag(s) first.

Creating the suggested new tag(s) still requires the user's actual go-ahead, not an
assumption of it. "Assuming I agree, do X" is conditional, not blanket pre-approval --
wait for a real confirmation (even a quick one) before creating the tag, don't jump
straight to creating it in the same turn.

**Why:** Told this directly after creating a "Flatpak" tag off of exactly that phrasing
without checking back first. Tolerated that once, but flagged as the wrong default going
forward.

### Search for duplicates before filing a new task

Before filing a new task for a bug or follow-up (including one surfaced by the "Fix bugs
when you find them" rule above), search existing `project.task` records -- open *and*
closed/done -- for a prior report of the same issue rather than assuming none exists.
Match on the underlying symptom, not just exact title wording, since a duplicate is
often phrased differently the second time it's noticed.

**Why:** Two duplicate tasks were already filed for issues that had prior reports and
had to be closed out by Morgan.

**How to apply:** Search `project.task` with a keyword filter over the title/description
before creating -- do not scope the search to open stages only, since a duplicate may
have already been triaged and closed. If a plausible match turns up, comment on or link
to that task instead of opening a new one; only file fresh once a search comes back
empty.

### Fork repos: confirm before filing a task for an out-of-scope/pre-existing issue

When a bug is found outside the current change's scope (per "Fix bugs when you find
them" above) in a repository that is a **fork** -- not one Morgan created, e.g.
`jasmeralia/kanna` forking `jakemor/kanna` -- do not file an Odoo task for it without
asking first. Stop and confirm whether Morgan actually wants it tracked at all: they may
prefer to leave it to upstream, or not want task-tracker noise for a repo they don't
maintain long-term. This is a targeted exception to the normal "fix now or file a task"
rule, specific to the filing-a-task branch, and specific to forks.

**How to apply:** Check whether the repo is a fork (e.g. a configured upstream remote
distinct from `origin`, or a project note) before filing. If it is, describe the issue
to Morgan and ask whether to file it, rather than filing by default. Non-fork repos
Morgan created are unaffected -- the normal rule still applies there.

### A task's closure date is not when the underlying change was made

Never assume an Odoo task's `date_end`/`write_date` (when it was moved to done/closed)
reflects when the change it describes was actually implemented. Morgan frequently holds
tickets open for a monitoring period after the real change lands, then closes them later
once satisfied -- so the gap between "change happened" and "task closed" can be a day or
more.

**Why:** While diagnosing a TrueNAS auto-update failure, assumed a credential swap
happened at the task's closure timestamp and used that to argue the swap postdated (and
therefore couldn't explain) an earlier failure. The swap had actually happened via a job
run a day before the task was closed -- Morgan had kept the task open to monitor it. The
closure-date assumption was "v3ry flawed logic," in Morgan's words, and led to a wrong
conclusion that had to be walked back.

**How to apply:** When timeline order matters (e.g. "did change X happen before or after
incident Y"), find the actual change event -- a job/deploy log, a git commit, a config
diff timestamp, chatter history on the task -- rather than reading it off when the task
was marked done. Task closure timing tells you when Morgan finished *watching* the
change, not when it happened.
