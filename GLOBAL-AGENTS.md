# Codex-specific instructions

The shared instructions are maintained in `GLOBAL-SHARED.md`. This file contains Codex-only guidance and is appended to that shared base when installed as `~/.codex/AGENTS.md`.

Until the Codex instruction-refresh behavior is migrated into the personal hooks plugin, `GLOBAL-CODEX-HOOKS.json` remains the tracked source for `~/.codex/hooks.json`. After deploying a changed hook file, review and trust it in Codex on that host; Codex disables untrusted or changed hook definitions.
