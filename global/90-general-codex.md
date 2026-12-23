# Codex global guidance

The shared instructions are maintained in `the numbered `*-global.md` topic files`. This
file contains Codex-only guidance and is appended to that shared guidance files when
installed as `~/.codex/AGENTS.md`.

Until the Codex instruction-refresh behavior is migrated into the personal hooks plugin,
`global/GLOBAL-CODEX-HOOKS.json` remains the tracked source for `~/.codex/hooks.json`.
After deploying a changed hook file, review and trust it in Codex on that host; Codex
disables untrusted or changed hook definitions.
