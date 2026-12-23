## Tool availability checks

Before telling Morgan an MCP tool or other capability isn't available in the current
session, actually re-scan the full enumerated tool list for a match rather than
pattern-matching off the more prominent generic tools and concluding "no access" the
moment the obvious one fails.

**Why:** A repeat offense, not a one-off -- first caught on Claude Code, but the same
failure mode (asserting a capability is missing without actually checking for it) is not
tool-specific. Concrete instance: asked to check an authenticated Odoo task URL, a plain
web fetch hit the expected login wall, and from that alone came the claim that no Odoo
MCP tools were loaded -- when the full tool list handed over at the start of the session
did include them (`mcp__odoo__get_record`, `mcp__odoo__search_records`, etc.). The
mistake wasn't a missing capability; it was never actually checking for one before
asserting its absence. MCP tools are namespaced (`mcp__servername__toolname`) and mixed
in among many others, making them easy to skip over on a fast scan versus the small set
of always-present built-ins.
