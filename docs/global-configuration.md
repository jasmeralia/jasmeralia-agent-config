# Global agent configuration

This repository is the source of truth for Morgan's global agent guidance. The
installer assembles each tool's config from one shared base, its specific overlay,
and that tool's host-local RTK file.

| Source | Installed file | Applies to |
|---|---|---|
| `global/GLOBAL-SHARED.md` + `global/GLOBAL-AGENTS.md` + `~/.codex/RTK.md` | `~/.codex/AGENTS.md` | Codex |
| `global/GLOBAL-SHARED.md` + `global/GLOBAL-CLAUDE.md` + `~/.claude/RTK.md` | `~/.claude/CLAUDE.md` | Claude Code |
| `global/GLOBAL-CODEX-HOOKS.json` | `~/.codex/hooks.json` | Codex, until instruction-refresh hooks move into plugins |

`global/GLOBAL-SHARED.md` holds guidance common to both tools. The two `GLOBAL-*.md`
agent files contain only tool-specific guidance. The local RTK file is appended
verbatim for its matching tool, so no path include or host-specific absolute home
path is needed in the generated configuration.

## Change and deployment workflow

1. Edit the tracked source files in this repository. Do not edit an installed copy
   and copy the change back into the repository.
2. Use a feature branch and pull request. Merge the reviewed change before
   deploying it.
3. On typhoon, TrueNAS, gelfling, and rinling, compare the installed files with the
   assembled versions before replacing them. If an installed copy has changes that
   are absent from the repository or local RTK source, stop and report the
   divergence rather than overwriting it.
4. Deploy the assembled Codex and Claude instructions on all four hosts. If rinling
   is powered off, skip it and record that it still needs deployment when available.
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
