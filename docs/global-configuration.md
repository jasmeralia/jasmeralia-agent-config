# Global agent configuration

This repository is the source of truth for Morgan's global agent guidance. The
installer sorts source filenames in `global/` using the C locale, then concatenates
all `*-global.md` and `*-codex.md` files for Codex, or all `*-global.md` and
`*-claude.md` files for Claude. Numbered subject prefixes make section order explicit.

| Source | Installed file | Applies to |
|---|---|---|
| `global/*-global.md` + `global/*-codex.md` + `~/.codex/RTK.md` | `~/.codex/AGENTS.md` | Codex |
| `global/*-global.md` + `global/*-claude.md` + `~/.claude/RTK.md` | `~/.claude/CLAUDE.md` | Claude Code |
| `global/GLOBAL-CODEX-HOOKS.json` | `~/.codex/hooks.json` | Codex, until instruction-refresh hooks move into plugins |

Each source file covers one focused topic so reviews can isolate changes. For example,
Numbered `*-global.md` files are shared; agent-specific files use `*-codex.md`
and `*-claude.md`. See `global/README.md` for naming and ordering rules. Add a topic in its own file
using a numbered subject prefix and the appropriate `global`, `codex`, or `claude`
suffix. The installer sorts the selected filenames in the C locale before
concatenating them; the generated installed outputs are assembled artifacts, not
editable source files.
Host-local RTK guidance is appended verbatim for its matching tool.

## Change and deployment workflow

1. Edit the tracked source files in this repository. Do not edit an installed copy
   and copy the change back into the repository.
2. Follow the repository-appropriate Git workflow in
   `global/30-git-workflow-global.md`. Merge reviewed PR changes before deploying.
3. On typhoon, TrueNAS, gelfling, and rinling, compare the installed files with the
   assembled versions before replacing them. If an installed copy has changes that
   are absent from the repository or local RTK source, stop and report the
   divergence rather than overwriting it.
4. Deploy the assembled Codex and Claude instructions on all four hosts. If rinling
   is powered off, skip it and record that it still needs deployment when available.
   Some guidance lives in skills that install separately, such as
   `new-jas-git-repo`: run `make install-new-jas-git-repo-skill` on the same hosts.
5. If `global/GLOBAL-CODEX-HOOKS.json` changes, open `/hooks` in Codex on each host, review
   the definition, and trust it. Codex records trust against the hook definition,
   so changed or untrusted hooks remain disabled until reviewed.
6. Verify the installed files and any hook behavior after deployment. A merged
   change alone is not a deployment.

## Install on the current host

From this repository checkout, run:

```bash
make install-global
```

The target assembles and installs both instruction files plus the standalone Codex
hooks on the current host only. It requires both `~/.codex/RTK.md` and
`~/.claude/RTK.md` to exist, appends each to the matching generated instructions,
shows diffs before replacing files, and requires interactive confirmation. It
refuses symlink destinations. Review the diff for local changes before confirming.
Run the target separately on each host after the change is merged.

## Cursor

Cursor's global User Rules are managed in Cursor's Customize settings. Cursor also
supports `AGENTS.md` in a project root, but that is project-scoped. This repository
does not install a machine-wide Cursor instruction file.

## Plugin migration

Codex's global instruction-refresh hooks are being moved from
`global/GLOBAL-CODEX-HOOKS.json` into the `jasmeralia-personal-hooks` plugin. Until that
migration is complete and the plugin is installed, enabled, reviewed, and trusted
on the target hosts, keep deploying and trusting the standalone hooks file as
described above. Once migration is complete, remove this file and its standalone
deployment steps in the same reviewed change that documents the plugin-based
replacement.
