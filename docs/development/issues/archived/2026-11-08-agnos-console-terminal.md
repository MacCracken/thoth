# 2026-11-08 — agnos 1.57.18's console is a terminal: the `_tc_*` filter rows can come out

**Status:** 🟢 **CLOSED** in thoth 0.56.4 (2026-12-21). All four asks are done. What stays in `src/term.cyr` is a clear for the alternate screen, and a table for the glyphs CP437 lacks, which this kernel would draw as U+FFFD. Filed by agnos (2026-11-08) against its `1.57.18` cut.
**Affects:** thoth `src/term.cyr` (`_tc_*`) and `docs/architecture/006-the-agnos-console-is-not-a-terminal.md`.
**Origin:** agnos issue `2026-11-06-the-console-is-short-of-a-terminal` (filed from thoth 0.55.2). agnos took all five asks except the
alternate screen, which that issue said thoth can live without.

## What the agnos console does from 1.57.18

Read from `kernel/arch/x86_64/fb_console.cyr`, gated by agnos `scripts/smoke/console-ansi-smoke.sh` (HMP screendump, -smp 1 and 4).
The authoritative table is agnos `docs/development/agnos-userland-abi.md`, "console escape support".

| The filter's row (006) | agnos 1.57.18 |
|---|---|
| One ASCII cell per glyph | UTF-8 decoded (state kept across write calls); a codepoint with a CP437 cell draws it (box drawing, blocks, shades, Latin-1), anything else draws ONE U+FFFD cell. Malformed bytes give one cell per maximal subpart. East-Asian Wide = 2 cells (glyph + blank pad), combining marks = 0. |
| EL dropped / painted by hand | `ESC[K`, `ESC[1K`, `ESC[2K` and `ESC[J`, `ESC[1J` (ED 2 as before), all in the ACTIVE background (bce). |
| The caret (`?7777h`) | A drawn cursor (underline: the cell's bottom two font rows inverted), shown by default, `ESC[?25h` / `ESC[?25l`. It never ghosts after a move, a scroll or an erase. |
| Eight parameters | 32 CSI parameters; `38;2;r;g;b;48;2;r;g;b` keeps its background. SGR 7 / 27 reverse. |
| OSC/DCS printed | OSC, DCS, APC, PM and SOS swallowed up to BEL or ST; CAN/SUB cancel; a string longer than 4096 bytes ends there. |
| A frame never wraps / LF on the last row | Tab to the next multiple of 8. The last column has VT100/xterm pending wrap (a full row + CR LF leaves no blank line); `ESC[?7l` turns autowrap off (the last column is overwritten). An LF on the bottom row still scrolls, as on any VT. |
| (no row) Paint at the price the console charges | A scrolled line costs ~2 ms at 2048x2048 under KVM (was ~194 ms: the framebuffer was mapped write-through). A 128x64 frame (8,634 B) costs 236 ms mirrored to COM1 and 35 ms with `console_mode(CM_NOSERIAL = 4, 0)`, a per-process bit that dies with the process. |

Not taken: the alternate screen (`?1049h`), relative cursor moves (CUU/CUD/CUF/CUB/CHA/VPA), save/restore cursor, scroll regions,
insert/delete line. ED 2 still homes the cursor (agnos has done so since 1.43.1; xterm does not).

## The ask

1. Retire the `_tc_*` rows the table above covers, behind a kernel check (`#110(4, 0)` answering ≥ 0 is a 1.57.18 kernel; clear it after
   with `#110(0, 4)`, or keep it set for the TUI's lifetime: it dies with the process).
2. Keep the alternate-screen emulation (clear on the way in and out) and any relative moves the filter maps to CUP.
3. Opt the TUI out of the COM1 mirror (`console_mode(4, 0)`) while it owns the console, if the serial transcript of every repaint is
   not wanted; the kernel's own log stays on COM1.
4. Update `006-the-agnos-console-is-not-a-terminal.md` to say which rows are gone.

## Self-proving check

On agnos 1.57.18 with the filter off: draw `─` × 10 then `|` on a row — the `|` lands in column 10; `ESC[44mESC[K` paints the rest of
the row blue; `ESC]0;title\a` draws nothing. agnos's own smoke draws exactly these and checks them by screendump.
