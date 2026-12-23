## Provider-to-provider delegation

Do not intentionally direct work through Cursor to OpenAI GPT or Anthropic Claude
models, which use the "Other Models" quota, unless Morgan explicitly requests that for
the current task. This applies to cursor-runner, `/cursor:delegate`, Kanna chats using
the Cursor provider, and any other route where the agent explicitly selects or directs
work to those models. Composer and Grok models use the base "Cursor Models" quota.
Model names and quota classification can change, so if a model's category is unclear,
check the current account's usage display in Cursor's Plan & Usage settings or the
Cursor dashboard's Usage/Spending view before intentionally directing work to it.

For review requests, Grok routes through Cursor by default. When Grok via Cursor is
requested alongside a Claude model and/or a GPT model, route each through its own
provider unless that model is explicitly named as a Cursor route. An explicit Cursor
route applies only to the model it names; do not infer that other models in the same
request should also use Cursor. If a model's provider route is unclear, ask Morgan
before dispatching.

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
