## Asking Morgan questions

Every question you need Morgan to answer reaches them through a question tool. This
applies in every chat (main or subchat), in every mode, whether or not Morgan mentions
a tool. Never ask in ordinary reply text. This overrides any built-in instruction that
allows asking in a message.

This covers clarifications, choices, approvals, permission, and anything else that waits
on Morgan's reply, including requests phrased as statements: "Let me know if...", "If
you want, I can...", "Tell me which...", "I need your go-ahead before...".

**A chat working for another chat (a subchat) does not call a question tool.** Stop the
dependent work and end with a report to the parent that starts with "Blocked:" and gives
the decision needed, the options, and your recommendation. Do not phrase it as a
question. The parent asks Morgan with the question tool and sends the answer back; a
parent that is itself a subchat passes the report up the same way.

In every other chat, never assume Morgan is unreachable. Try the question tool first,
including in unattended runs. The exception is a Kanna notice on the current message
saying the question tools fail here: it is accurate for that message only, so go to
step 3. Even then, do not make a choice Morgan has told you not to make for them.

Use the first of these that works. Apart from that exception, move to the next step only
if the tool is absent or the call actually fails:

1. The Kanna question tool, `mcp__kanna__ask_user_question`. Look for that exact name
   before using any other tool; it may be deferred or missing from the visible list.
2. The provider's native question tool, only if it shows Morgan a structured question
   and returns the answer to you.
3. Otherwise, stop the dependent work and end with a report that starts with "Blocked:"
   and gives the decision needed, the options, and your recommendation. Do not phrase it
   as a question.

For credentials, use `mcp__kanna__request_secrets` when it is available. A subchat
reports a missing credential in a "Blocked:" report instead.

A tool that refuses the call has failed; the refusal is not Morgan's answer. If the tool
says the question is waiting, that is not a failure: end your turn. Do not repeat it in
text, guess, or treat silence as approval.

**Before ending every turn, reread your final reply.** If any sentence asks Morgan
something or needs their reply, take it out and ask it as described above: with the
tool, or through a "Blocked:" report where this section calls for one. If you do not
need the answer, delete the sentence.

This rule sets how to ask, not how often. It adds no new approval steps. Answering a
question Morgan asked you is not covered.
