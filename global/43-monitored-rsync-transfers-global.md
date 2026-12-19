## Monitored rsync transfers

When an `rsync` transfer will be watched through `--info=progress2`, also pass
`--no-inc-recursive` (`--no-i-r`). This makes rsync finish discovering the complete
source file list before copying, so its total byte count and progress percentage are
stable from the start instead of expanding as new directories are scanned. Prefer
`--partial` for long transfers so an interruption leaves resumable data:

```bash
rsync -a --partial --no-inc-recursive --info=progress2 <source> <destination>
```

Expect a longer silent discovery phase and higher memory use before copying begins.
For monitored transfers of ordinary project or media trees, the accurate progress
report is worth that tradeoff.
