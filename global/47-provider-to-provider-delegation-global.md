## Provider-to-provider delegation

Do not delegate work through Cursor when the selected model or route consumes
Cursor's "Other Models" quota unless Morgan explicitly requests that for the current
task. This applies to cursor-runner subagents, `/cursor:delegate`, Kanna chats using
the Cursor provider, and any other route that runs work through Cursor. Determine the
quota category from the current account's usage display in Cursor's Plan & Usage
settings or the Cursor dashboard's Usage/Spending view. Model names and quota
classification can change, so do not rely on a remembered model list. If the route's
quota impact is unclear, do not dispatch it; ask Morgan before using it.

For the two-pool quota terminology used here, Composer and Grok models use the base
"Cursor Models" pool. OpenAI GPT and Anthropic Claude models use the "Other Models"
pool. Do not treat Auto, router modes, or a Cursor subagent as safe based only on the
top-level model selection: check whether the actual route can invoke a GPT or Claude
model. Cursor can also draw on the Other Models pool after the Cursor Models pool is
exhausted on some plans, so use the current account's usage display as the authority.

Prefer Kanna MCP to delegate work to a different chat or provider. Start delegated work
as a subchat (`subchat: true`); Kanna displays it under the main chat. Leave
`showInSidebar` unset or false by default, and set it only if Morgan explicitly asks to
show the subchat in the sidebar. Do not create an independent full chat (`subchat:
false`). For follow-ups, reuse the relevant existing subchat to avoid chat proliferation. If Morgan explicitly directs a fresh chat after a
stalled Luna turn, create a fresh visible subchat. Do not use `codex-plugin-cc` or
similar provider-specific delegation mechanisms unless Morgan specifically requests one.

When a clarification or approval question is needed in a Kanna subchat, use
`mcp__kanna__ask_user_question` when it is available; freeform questions in Kanna are
not acceptable. If that tool is unavailable, use the active provider's native question
tool. If neither tool is available, state that as a blocker and stop. Do not ask the
question freeform in Kanna or another chat.

Codex/Luna or another provider may end a delegated turn after stating next steps,
without completing the work or reporting a real blocker. When this happens in a
delegated Kanna chat, resend the task through a fresh visible Kanna subchat (`subchat:
true`), not a standalone chat. Do not keep retrying the stalled chat. Make up to five
fresh-chat attempts, checking each chat's response. A plan or promise to continue is not
completion; require results or a concrete blocker. Only after five unsuccessful
fresh-chat attempts, stop and ask Morgan how to proceed, identifying the blocker.
