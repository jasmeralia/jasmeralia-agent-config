## Monitored rsync transfers

Run every monitored `rsync` transfer in a new window under the existing `default` tmux
session so Morgan can watch its progress live. Do not create a new tmux session. Capture
the new window's unique ID and target that ID when sending the command:

```bash
window_id=$(command tmux new-window -t default: -n rsync-transfer -P -F '#{window_id}')
command tmux send-keys \
  -t "$window_id" \
  'rsync -a --partial --no-inc-recursive --info=progress2 <source> <destination>' \
  Enter
```

For monitored transfers, pass `--info=progress2` and `--no-inc-recursive` (`--no-i-r`).
The latter makes rsync finish discovering the complete source file list before copying,
so its total byte count and progress percentage are stable from the start. Prefer
`--partial` for long transfers so an interruption leaves resumable data. Expect a longer
silent discovery phase and higher memory use before copying begins.
