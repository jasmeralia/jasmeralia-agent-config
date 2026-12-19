# Global instruction sources

Files in this directory are concatenated into the installed Codex and Claude
instruction files. Keep each source focused on one topic so changes remain easy to
review. Do not add repository/source-organization headers to included fragments;
write user-facing instructions directly, using section headings where needed.

Use zero-padded numeric prefixes to define order, followed by a topic and scope:

- `NN-topic-global.md`: shared by Codex and Claude
- `NN-topic-codex.md`: Codex only
- `NN-topic-claude.md`: Claude only

The installer selects `*-global.md` plus the matching agent suffix, sorts the full
path list under the C locale, and concatenates in that order. Keep shared material
numbered before agent-specific material. Current shared topics use `20` through
`45`; agent-specific material starts at `90`. This README is intentionally excluded
from the globs. Codex hooks remain separately defined in `GLOBAL-CODEX-HOOKS.json`.
