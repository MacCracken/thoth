# 007 — A request only grows at its end

> Non-obvious invariant — *what's true about the code*. Since 0.59.0 ([ADR-0026](../adr/0026-a-request-is-the-last-one-with-something-added.md)): the messages of one request are the messages of the next, byte for
> byte, with more after them. A provider's cache reads up to the first byte that differs, so one that moves costs the price of everything behind it, and nothing fails: the reply is as good and the bill is larger.

**What a request holds, in order:** the persona, `.thoth/memory` or AGENTS.md, a recap; then each message, with what was made for it before it; then the turn's own rounds. The tools are read first of all.

So, when adding to it:

- **Something made anew each turn goes on the message it is about,** as the project map and the recalled notes do (`ctx_beside`, `src/context.cyr`), and is sent there again. Never before the conversation, and never after it for one turn only.
- **`_hoosh_emit_msg_at` is the one writer of a stored message.** All three builders use it. A second one that differs by a space is a second front.
- **Stored text is not edited.** Clearing it is the pruning's business, which takes more than it needs so that the front holds afterwards.
- **No clock, count or path that varies goes into the persona or a tool's description.**
- **A provider that asks for the model's thinking moves the front once** (0.63.1). It is put into every message already sent and stays there for that model, so the next request is the last one with more at its end again. A round goes
  through `ctx_work_put` while its turn runs and after it, and a thought that thoth has not kept is the same few words each time.

`tests/cases/cache.cyr` compares every request of a long conversation with the one before it, and `scripts/live/cache-front.py` does it through a real hoosh. `/context` shows the share the provider read from its cache in the session at hand.
