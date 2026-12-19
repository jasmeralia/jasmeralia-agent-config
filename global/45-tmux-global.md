## tmux

Always use `command tmux` (not `tmux`) to bypass the zsh plugin alias.

The prefix key is `Ctrl-a` (screen-style).

When running background commands in tmux, always create a new **window** in the existing
`default` session -- never a new session:
```bash
command tmux new-window -t default: -n <name>
command tmux send-keys -t default:<name> "<command>" Enter
```

Multiple windows named `zsh` (the default name) are normal in Morgan's session -- only
long-lived windows get renamed. When scripting tmux, target windows by unique window ID
(`#{window_id}`, `@N`), never by `session:name`: an ambiguous name match makes
`move-window`/`select-window` etc. error out.
