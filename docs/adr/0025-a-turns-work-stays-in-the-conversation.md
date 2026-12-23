# 0025 — A turn's work stays in the conversation, and the oldest results go first

**Status**: Accepted
**Date**: 2026-12-21

> **Update (2026-12-22, 0.63.2):** a turn without tools (`[hoosh].tools = false`) learns the limit from a refusal too, and is asked again with less of the conversation. The first time only the older messages count towards the third
> that goes: what is always sent can be most of so small a request. A question that gets no answer gives back what was left out for it.
>
> **Update (0.63.1):** a provider may refuse a request in which the model's own thinking does not come back (DeepSeek, Moonshot), and others refuse one in which it does. A model is sent none until its provider has refused for want of
> it, and none again if it refuses that later. It is kept beside a turn's work and not in it, in a `THK` frame that an older thoth skips, so the check of a stored file is as strict as it was. When room runs out it goes before the results of the
> same rounds do. hoosh takes a body of 8 MiB from 2.13.2; the 1 MB below is now thoth's own limit.
>
> **Update (0.59.0, [ADR-0026](0026-a-request-is-the-last-one-with-something-added.md)):** hoosh asks for prompt caching now, so what is kept no longer costs its full price in every round. A turn starts with half the room at most in
> finished work, from a third, and when it is more it goes down to a sixth.

## Context

A turn is rounds of tool calls and results, and then a reply. Through 0.57.0 the rounds lived in one buffer that the next turn emptied. The conversation was the operator's words and the final replies, so "now the second one"
reached a model that had read nothing, and it read everything again. Inside a turn nothing ever left: at 384 KB of results the turn ended.

Four facts shaped the answer:

- **Every round sends the whole conversation, and pays for it.** hoosh caches no prefix yet, so what is kept is bought again each time.
- **Providers check pairs.** Anthropic and OpenAI refuse a call with no result, a result with no call, and an id used twice, and the whole conversation with it.
- **hoosh has limits of its own:** 256 messages, 1 MB, and at 80 % of a model's window it leaves messages out in silence.
- **The studies agree on the order:** cap each result, clear the oldest results first, summarize last (gap review, "Where the field is").

## Decision

**The rounds stay on the reply they led to, as the bytes that were sent, and are sent again as those bytes.** `src/context.cyr` is the reading and the pruning; `src/agent.cyr` decides when.

- **Bytes, not a structure.** The front of a request must be the same from turn to turn for any provider's cache to help. A text that is copied cannot differ, and one that is rebuilt can.
- **Room is made in a fixed order, the oldest first:** results become a line, then finished turns' calls go, then old messages, then the first rounds of the turn in progress, which leave a list of what they called. The round the model
  has not seen yet is last. Each step makes more room than it needs, or the front would move at every request.
- **A cleared result says that it was seen, that nothing was lost, and to call again if the answer needs it.** The words were measured on three real models. Told only that a result was cleared, a small one took it for one it had
  never been shown. Told to read again before answering, another read in circles. A line kept from each end was taken for the whole.
- **The room is the model's window,** from hoosh's catalog, less the answer, and at most three quarters of it, which is short of where hoosh begins to trim. Bytes become tokens by the ratio this model's own requests show. Of a larger window
  128,000 tokens are used unless `[hoosh].context_tokens` says more. When a provider still says a request is too long, that is the better measurement: the limit becomes two thirds of what was sent, and the round is asked again.
- **A turn starts with a third of the room at most in finished work** (`[hoosh].carry_tokens`), and keeps the last round longest, because that is what a follow-up is about.
- **Ids are made unique, and plain.** The work outlives the model that made it, and a model switched to has its own rules.
- **A stored file is read back through the same check a provider makes.** A conversation file is anyone's who can write it, and its rounds would go to the model as thoth's own.

## Consequences

- **Positive** — a follow-up needs no second reading, a session resumes with its work, `/model` hands it over, and a long turn ends in its answer.
- **Negative** — a follow-up sends more input than it did, until hoosh caches prefixes. An injected instruction in a tool's result is now in front of the model for more than one turn, inside the same envelope (`[guard]`). `[session].file`
  holds parts of the files the model read.
- **Negative** — a job that needs more at once than the window holds depends on the model writing down what it finds. GPT-5.4-mini answered with a part, and said so, in 1 run of 4; Claude Haiku 5.5 read again both times.
- **Neutral** — a child agent's conversation is its own work, so the same pruning applies to it. The plain path (`[hoosh].tools = false`) sends no calls, because a provider refuses calls to no tools.

## Alternatives considered

- **A summary of each turn's work.** A model call for every turn, and a text that is wrong in its own way. A result can be read again; a summary cannot be checked. It stays the last step, and `[hoosh].summarize` stays the operator's choice.
- **A list of what was called, without the results.** It is what a turn that stopped early already left. The model still reads every file again, and a list in a reply teaches it to write such lists instead of calling.
- **Leaving it to hoosh.** Its trim knows neither which result is old nor which turn is running, and it parts calls from their results.
- **All of a large window by default.** At 1M tokens one round costs what eight do at 128,000, for every round of the turn.
