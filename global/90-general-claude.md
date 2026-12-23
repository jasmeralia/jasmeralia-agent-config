## Claude Code private-memory enforcement

The `jasmeralia-personal-hooks` plugin enforces the shared memory guidance with a
`PreToolUse` confirmation hook that fires on writes to Claude's private project memory
and quotes the four exceptions before the write goes through.
