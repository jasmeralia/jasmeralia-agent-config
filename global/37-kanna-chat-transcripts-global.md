## Kanna chat transcripts

**Scope: typhoon and TrueNAS only -- Kanna is not used on gelfling or rinling at
the moment.**

Kanna (a local coding-agent UI) stores every chat as plain JSONL under
`~/.kanna/data` (`~/.kanna-dev/data` if a dev build is running). Read these
files directly with `cat`/`jq`/`grep` -- no DB, no API needed.

- `transcripts/<chatId>.jsonl` -- the actual conversation, one JSON object per
  line, append-only. This is the file to search or replay.
- `snapshot.json` -- periodic compaction of projects + chats metadata
  (id, title, localPath, projectId, timestamps). Cross-reference this (or the
  live `chats.jsonl`/`projects.jsonl` logs if `snapshot.json` is stale) to map
  a `chatId` to a project's `localPath` and title.
- `chats.jsonl`, `projects.jsonl`, `queued-messages.jsonl`, `turns.jsonl` --
  event logs for everything that *isn't* message content (renames, archive
  state, turn start/finish, etc). Rarely what you want; the transcript file is
  where the content lives.

Each transcript line is a `TranscriptEntry` with at least `_id`, `kind`,
`createdAt` (epoch ms). Key `kind` values: `user_prompt` (user's message,
`content`), `assistant_text` (agent's reply, `text`), `tool_call`/`tool_result`
(what tools ran and what they returned), `system_init`, `result`,
`compact_summary`, `handoff_boundary`. Treat unrecognized `kind`s as
informational bookkeeping and skip them.

Practical recipes:

```bash
# Find which chat(s) belong to a project by its local path
jq -r '.projects[] | select(.localPath == "/path/to/project") | .id' ~/.kanna/data/snapshot.json

# List a chat's user prompts and assistant replies in order
jq -r 'select(.kind == "user_prompt") | "[\(.createdAt)] USER: \(.content)"' ~/.kanna/data/transcripts/<chatId>.jsonl
jq -r 'select(.kind == "assistant_text") | "[\(.createdAt)] AGENT: \(.text)"' ~/.kanna/data/transcripts/<chatId>.jsonl

# Full-text search across every transcript for a keyword
grep -l "some search term" ~/.kanna/data/transcripts/*.jsonl

# See what tools an agent ran in a chat
jq -r 'select(.kind == "tool_call") | .tool.toolName' ~/.kanna/data/transcripts/<chatId>.jsonl
```

Caveats:
- These are live, actively-appended files -- read-only for you; never edit or
  truncate them.
- Some entries (`system_init`, Claude `tool_result`) may carry a `debugRaw`
  field with the raw provider payload; ignore it unless you specifically need
  the unprocessed wire format -- it's noisy.
- A chat can be large; prefer `jq`/`grep` streaming over loading a whole file
  into context at once.
