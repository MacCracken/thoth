# 0030 — The window has two backends, Wayland and setu

**Status**: Superseded in part by [0031](0031-the-window-is-cylanders.md): the two backends are cylander's now. What the window does on AGNOS stands.
**Date**: 2026-12-21

> **Update (0.63.1):** two things the first cut did not know.
>
> - **A new size is taken at most every 200 ms,** and the last one always. setu's client removes the buffer a size replaces while the desktop may not have read it yet, and on Linux aethersafha then disconnects the client, so an ordinary drag of the window's edge ended thoth. The repair belongs to setu and is filed there.
> - **aethersafha 0.18.3 puts "(gone)" behind a finished client's title.** thoth's own line stays, because it names the key that closes the window. Where the desktop draws with a GPU it does not show a finished client's last frame, and the title is the only sign.

> **Update (2026-12-22, 0.63.2):** the owl's eye beats only while the window has the focus. Both backends now say whether it has: setu's `INPUT_FOCUS`, and `enter` and `leave` of the Wayland keyboard. Without the focus the eye stands open, and nothing is drawn until something changes, so an idle
> window copies its frame eight times a second only while it is the one in use. A desktop that says nothing of the focus counts as giving it. On Wayland a window that opens without the focus is still from the start.

> **Update (2026-12-31):** the last frame that says that thoth has ended is gone, and so is the wait for it. aethersafha 0.19.9 closes the window of a program that ends with status 0, so the line named a key that closes the next window instead. A close and `/quit` must therefore
> end with 0: with anything else the desktop leaves the window on the screen and says so.

## Context

Through 0.62.5 `thoth gui` ran on Linux alone, over Wayland. AGNOS, thoth's primary home, had no window: its compositor, aethersafha, does not speak Wayland. Its clients speak **setu**. A client gets a channel from the compositor that
started it, puts its pixels in a shared buffer, and receives keys, the pointer and sizes as small records.

The roadmap held this work behind "a stable setu contract", because setu has no version on the wire and aethersafha has named changes still to come. Read again against setu 0.9.1 and aethersafha 0.18.2, that gate asked for more than the work needs:

- Three first-party clients already ship on the protocol (puka, crab and aethersafha's own probe).
- aethersafha has written down [what a client may rely on](https://github.com/MacCracken/aethersafha/blob/main/docs/architecture/001-setu-client-contract.md).
- The changes it names add to the protocol: modifiers on keys, damage rectangles, an opt-in for pointer motion. None takes away what is used here.
- thoth vendors a tag, so a change arrives when thoth takes it.

## Decision

**The window seam (`gwl_win_*`) has two backends. The rest of the window does not know which one it has.**

- **setu's client is vendored** as `src/vendor/setu.cyr`, byte for byte from its tag, like every other bundle. thoth's side is `src/gui/gsetu.cyr`, which turns records into the events the window already handles. Nothing of the protocol is written again here.
- **One switch chooses.** AGNOS has setu. Linux has Wayland, or setu when `$SETU_SOCKET` names a compositor. macOS and Windows have neither, and `thoth gui` says so.
- **Keys become the codes the window already reads.** setu sends USB key numbers with a press or a release, no modifiers and no repeats. The backend keeps the modifiers from their own presses, and a held key repeats on the clock the Wayland side uses. A press of a key that is already
  down counts as a repeat, so a held Enter still cannot answer an authorization card.
- **A release can be lost,** since a full channel on AGNOS drops its oldest records. So a change of focus lets every key go, and so does reading a full channel's worth at once. A letter arriving while Ctrl seems held shows that Ctrl was let go, because the desktop keeps every key
  pressed under Ctrl for itself.
- **The F keys do what the Ctrl chords do**: F2 files, F3 conversations, F4 the status strip, F5 a reply's reasoning, F6 the theme. They work on both backends. The hints on screen name them only where the desktop keeps the chords.
- **The window opens at 960 × 540.** Without graphics memory a buffer holds 2 MiB, and the 960 × 600 used on Wayland does not fit. When the desktop asks for a size this machine has no buffer for, thoth draws the largest one of the same shape.
- **A frame that could not be sent is owed,** and is sent again within 100 ms. An authorization card must not wait for the next key to appear.
- **Every number in a record is checked** before it is used, and records for another surface are ignored.
- **The last frame says that thoth has ended.** aethersafha leaves a client's window up after the client is gone, and a window that looks alive and takes no keys is worse than none. thoth waits up to a second before it lets the buffer go, because the desktop reads a frame only when it
  draws its own next one.

## Consequences

- **Positive** — AGNOS has all three tiers: the line, the terminal and the window.
- **Positive** — the backend can be tested on Linux, where a script plays the compositor and misbehaves in ways a real one seldom does.
- **Negative** — without graphics memory, a maximized window is drawn smaller than the screen and leaves the rest of its frame empty.
- **Negative** — every frame is copied whole. setu has no damage rectangles yet, so an idle window sends its 2 MB eight times a second for the owl's eye.
- **Neutral** — a new setu tag is a re-vendor with a list of what to read again, in `scripts/sync-setu.sh`.
