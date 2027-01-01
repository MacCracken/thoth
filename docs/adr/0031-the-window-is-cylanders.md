# 0031 — The window is cylander's

**Status**: Accepted
**Date**: 2026-12-29

## Context

thoth had its window twice: a Wayland client of its own in `gwindow.cyr` and a setu backend in `gsetu.cyr` ([ADR-0030](0030-the-window-has-two-backends.md)), 1,583 lines in all. puka, from which the Wayland client came, jalwa and cyrius-doom each had one of the same shape, and a repair in one did not reach the others.

[cylander](https://github.com/MacCracken/cylander) is that window as a library: one contract over Wayland and over setu, for all of them. [ADR-0002](0002-consume-the-agnos-stack.md) says that thoth builds no domain logic that the stack has. A window is one.

## Decision

**thoth opens its window through cylander, and speaks neither Wayland nor setu itself.**

- **cylander is vendored** as `src/vendor/cylander.cyr`, with the two it calls: setu (0.9.1 before, 0.10.0 now) and takhti. There are fourteen bundles.
- **`gwindow.cyr` is what is left of the seam**: 242 lines that turn cylander's events into the mask and the two rings that the present loop takes from. `gsetu.cyr` is gone.
- **What ADR-0030 decided about the behaviour stands**, wherever it is done now. A held Enter cannot answer an authorization card, a frame that could not be sent is sent again, the last frame says that thoth has ended (until 2026-12-31, see there), the hints name the F keys where the desktop keeps the Ctrl chords.
- **A gap goes into cylander, not around it.** Five that thoth had closed for itself were open there. They are closed in 0.2.1: a held key that comes back as a fresh press after typed input is dropped, records for another surface, a release lost in a full channel, a close and a size dropped with the typed input, and a window with no buffer large enough.

## Consequences

- **Positive** — 1,341 lines and the tests of two wire formats less here, and a repair reaches every application.
- **Positive** — on Wayland the window has a frame where the desktop draws one, and the pointer is the desktop's own arrow. There are two buffers, so a frame need not wait until the desktop has let go of the last one.
- **Positive** — a new size is taken when it comes. The 200 ms between two sizes were there because setu removed a buffer that the desktop had not read; since 0.9.2 it keeps it until then.
- **Neutral** — the window opens at 960 × 600 on both. On AGNOS without graphics memory, where a buffer holds 2 MiB, cylander opens it at the largest size of that shape, 915 × 572.
- **Neutral** — `scripts/live/setu-drive.py` still drives the whole of it, cylander and setu included, against a desktop that misbehaves.
- **Negative** — a repair of the window waits for a release of cylander.
- **Negative** — cylander's clipboard is not used yet: the composer has no selection to copy.

## Alternatives considered

- **Keep the two backends and take repairs over by hand.** That is what the four applications did, and how they came apart.
- **Call cylander from the present loop, with no seam.** The loop takes keys and the pointer at different times, and drops one of them at some. It needs the rings, and the tests of the loop feed them.
