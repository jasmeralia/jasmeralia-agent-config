# Global agent configuration

This repository is the source of truth for Morgan's global agent configuration.
The files at the repository root install to these host locations:

| Tracked file | Installed file | Applies to |
|---|---|---|
| `GLOBAL-AGENTS.md` | `~/.codex/AGENTS.md` | Codex |
| `GLOBAL-CLAUDE.md` | `~/.claude/CLAUDE.md` | Claude Code |
| `GLOBAL-CODEX-HOOKS.json` | `~/.codex/hooks.json` | Codex, until its instruction-refresh hooks are migrated into plugins |

## Change and deployment workflow

1. Make changes to the tracked source files in this repository. Do not edit an
   installed copy and copy it back into the repository.
2. Use a feature branch and pull request. Merge the reviewed change before
   deploying it.
3. On typhoon, TrueNAS, gelfling, and rinling, compare the installed file with
   the tracked version before replacing it. If the installed copy has changes
   that are absent from the repository, stop and report the divergence rather
   than overwriting it.
4. Deploy Codex instructions to `~/.codex/AGENTS.md` and Claude instructions to
   `~/.claude/CLAUDE.md` on all four hosts. If rinling is powered off, skip it
   and record that it still needs deployment when it is available.
5. When deploying `GLOBAL-AGENTS.md`, preserve the host's existing trailing
   `@.../RTK.md` include line. Typhoon, rinling, and gelfling use
   `@/home/morgan/.codex/RTK.md`; TrueNAS uses its actual home path under
   `/mnt/myzmirror/myzdset/morgan/.codex/RTK.md`. The tracked file's final line
   is only a local example and must not replace the host-specific include.
   `GLOBAL-CLAUDE.md` ends with the portable `@RTK.md` include and can be copied
   as tracked.
6. If `GLOBAL-CODEX-HOOKS.json` changes, open `/hooks` in Codex on each host,
   review the definition, and trust it. Codex records trust against the hook
   definition, so changed or untrusted hooks remain disabled until reviewed.
7. Verify the installed files and any hook behavior after deployment. A merged
   change alone is not a deployment.

The host-specific Codex include is required because TrueNAS has no
`/home/morgan` path. Keep it intact during both manual copies and automation.

## Install on the current host

From this repository checkout, run:

```bash
make install-global
```

The target installs the two instruction files and the standalone Codex hooks on
the current host only. It uses `$HOME` to set the Codex RTK include when no
installed include exists, and preserves an existing host-specific include. It
shows diffs before replacing files and requires interactive confirmation; it
refuses symlink destinations. Review the diff for local changes before
confirming. Run the target separately on each host after the change is merged.

## Plugin migration

Codex's global instruction-refresh hooks are being moved from
`GLOBAL-CODEX-HOOKS.json` into the `jasmeralia-personal-hooks` plugin. Until that
migration is complete and the plugin is installed, enabled, reviewed, and trusted
on the target hosts, keep deploying and trusting the standalone hooks file as
described above. Once migration is complete, remove this file and its standalone
deployment steps in the same reviewed change that documents the plugin-based
replacement.
