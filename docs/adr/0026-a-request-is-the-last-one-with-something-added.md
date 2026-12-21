# 0026 — A request is the last one with something added to its end

**Status**: Accepted
**Date**: 2026-12-21

## Context

Every round sends the whole conversation, and a coding turn has many rounds. A provider that has read a prompt's first part before reads it again for a tenth of the price or less, as far as the first byte that
differs from what it read then. Anthropic does so only when a request asks. OpenAI, Gemini, DeepSeek and most local servers do it by themselves, and by the same rule.

hoosh 2.13.0 can ask. What thoth sent would have wasted it. Four things changed the front between turns:

- **the project map,** made anew each turn and placed before the conversation, so a new file moved everything after it;
- **what mneme recalled,** a system message about the question just asked, so it was another one every turn;
- **the fortieth message:** from there on the oldest was dropped each time one was added, and every request began somewhere else;
- **the plain path's budget** of 32 KB, which moved its start by a message or two in every turn once it was reached.

A fifth was finished work: when it came to a third of the room it was cut to a sixth, so with large files the front moved every second turn.

## Decision

**A request is the last one with something added to its end, until room runs out.**

- **What is made for one question is stored on it,** and is sent before it, there, for as long as the question is: the project map and the recalled notes, as user messages. The map goes with a question only when it is not the newest one
  the conversation carries.
- **When something has to go, more goes than is needed.** Messages go twenty at a time past sixty. The plain path keeps three fifths of its budget. Finished work goes from half the room to a sixth. Superseded maps and old notes go in the same step,
  because the front is moving anyway.
- **thoth asks for the cache by default,** `[hoosh].prompt_cache`, in the words Anthropic and OpenRouter use and hoosh passes on. Not for a question with no tools and nothing before it: writing the cache costs a quarter more than not, and
  nothing may follow.
- **What was cached is counted and shown:** `/context`, `/state`, `cached_tokens` in `--json` and the event stream. Whether the front holds still is a number, and a change that moves it can be seen.
- **What is sent begins with a question.** The map always came first and was a user message, so a conversation could begin with a reply behind it. Now what is left out ends before a question, and where `/compact` leaves a reply first, a line stands before it.

## Consequences

- **Positive** — in a conversation of nine turns with two new files and a round of fifteen calls, 90 % of the input came from the cache, and every request read all of the one before it. With 0.58.0's order and the same request for a cache it is 80 %. In 36
  turns over two and a half times the window's worth of files it is 85 %, against 61 %. (`scripts/live/cache-front.py`: real thoth, real hoosh, a stand-in for Anthropic that caches by its published rules.)
- **Positive** — recalled notes and the map are no longer at system level or above the conversation, and a conversation holds sixty messages where it held forty.
- **Negative** — a conversation carries the notes of each question it holds, and not only the last one's, until room is needed. They are up to 8 KB each.
- **Negative** — a change to the persona or to `.thoth/memory` still changes the front, once. Both are rare, and the tools before them stay cached.
- **Neutral** — nothing of this is saved. A resumed conversation gets its map with the next question, and no provider's cache outlives an hour.

## The rule for new code

**Nothing that can change goes before the conversation.** A new source of context is stored on the message it belongs to ([note 007](../architecture/007-a-request-only-grows-at-its-end.md)).

## Alternatives considered

- **The map and the notes after the conversation, made anew each turn.** The front holds, but the last turn's question is then followed by something else than it was, so each turn is paid for again from the turn before.
- **A difference instead of a new map.** Smaller, and the model has to apply it. The map is 2 KB at most.
- **An hour by default.** It costs twice the input price to write where five minutes cost a quarter more, and a turn's rounds are seconds apart. `"1h"` is there for those who read a long answer first.
