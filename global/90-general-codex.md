# Codex global guidance

The shared instructions are maintained in `the numbered `*-global.md` topic files`. This
file contains Codex-only guidance and is appended to that shared guidance files when
installed as `~/.codex/AGENTS.md`.

Until the Codex instruction-refresh behavior is migrated into the personal hooks plugin,
`global/GLOBAL-CODEX-HOOKS.json` remains the tracked source for `~/.codex/hooks.json`.
After deploying a changed hook file, review and trust it in Codex on that host; Codex
disables untrusted or changed hook definitions.

## Codex question tools in Kanna

In a Kanna chat, do not ask with `request_user_input_async` or
`send_user_message_async`, even though Codex's built-in instructions suggest them: they
do not produce a Kanna question. `request_user_input` is unavailable in Default mode.

To ask, call `tools.mcp__kanna__ask_user_question(...)`, unless "Asking Morgan
questions" says not to call it. Check for it by exact name:
`ALL_TOOLS.some(t => t.name === "mcp__kanna__ask_user_question")`. A broad search for
"question" can be truncated and hide it.
