# 006 — AGNOS's console and channels: what thoth still does for them

> Non-obvious invariant — *what's true about the code*. Since 0.55.2: every byte bound for fd 1 goes through `fd1_write`, and the
> TUI reaches AGNOS's keys, console and channels through `src/term.cyr` alone. Since 0.56.4 the full screen needs agnos 1.57.18.

thoth's TUI assumes a VT: raw keys on fd 0, escapes on fd 1, `SIGWINCH` when the window changes. AGNOS has no termios, and its console
was a long way from a VT. From 1.57.18 it is most of one, and `src/term.cyr` supplies the rest: the keys, a second screen, and the glyphs the
font does not have. Nothing above that module knows the difference. These are the rules that keep it so.

## Every byte for fd 1 goes through `fd1_write`

`emit`, `emit_n`, `emit_raw`, `emit_raw_n`, `oprintln`, the frame buffer, the spinner's worker and `/copy` all end there. Darshana's
`tty_*` writers and the stdlib's `println` do not, so thoth uses neither for anything that reaches the screen: `frame_move`,
`frame_clear`, `frame_clear_eol`, `term_alt_enter`, `term_alt_leave` and `term_cursor_show` are the same bytes by a route that passes
the seam. On Linux, macOS and Windows the seam is one compare.

**Never a raw three-argument `syscall(SYS_WRITE, ...)` or `syscall(SYS_READ, ...)`.** AGNOS reads a fourth argument, and a shorter call hands it
whatever the register held. For a write, 0 means wait for room and anything else means take what fits. For a read, anything but 0 means do not
wait. `sys_write` and `sys_read` pass the 0. `ofmt_int` still uses the stdlib: digits have a glyph each, and it is the one exception.

## Two routes, and how thoth picks

`term_raw` decides, from what the kernel says about the fd:

| fd 0 and fd 1 | Keys | Output |
|---|---|---|
| The console (`FDK_CONSOLE`) | `kbscan`#42, through the decoder | The kernel's VT, through the glyph table |
| A sized terminal end (`FDK_CHAN`, and `sys_chan_winsz` above 0) | `read`#5, as the emulator sends them | The emulator's VT |
| Anything else, an unsized end included | None: `term_raw` answers -1 and the session is the line REPL | As written |
| Either of the first two, before agnos 1.57.18 | None: the same, and thoth says which kernel the full screen needs | As written |

The size is what makes a channel a terminal: it is the ring-3 answer to "is this fd a terminal", as a failing `TIOCGWINSZ` is on
Linux. It also keeps thoth out of a window it cannot drive. puka 0.7.3 sets no size and runs its own line discipline, so a program in
a puka window gets whole cooked lines, and Esc, the arrows and every Ctrl key never arrive. The line REPL is the right surface there.

**An emulator that sets a size is taken to deliver keys.** A cooked emulator that started sizing its child would get a TUI with no
Esc and no Ctrl keys, and thoth has no way to tell. When puka adopts `CH_WINSZ_SET`, it needs a raw path for its child at the same
time. The other way round holds too: `--tier=simple` and `NO_COLOR` read cooked lines, so under a raw emulator nothing would echo or
end a line. No such emulator exists yet outside the test host, so that case is unproven.

No TERM is needed on either route. kybernet seeds none, so on AGNOS `term_kernel_terminal` stands in for it, and a TERM that is set
is still honoured, `dumb` included.

## The decoder is what a terminal would have sent

`term_kbd_feed` turns Set-1 scancodes into xterm's bytes, so `tui_read_key` stays one parser and the modals never learn where a key
came from. The kernel keeps no key state, so Shift, Ctrl, Alt, Caps and the `0xE0` prefix live here, and they outlast a drain: a batch
can end anywhere. The layout is US, as the kernel's own cooked line is. `kbscan` drains the ring whoever else wants it, so a backgrounded
`thoth &` would take the shell's keys, which is the convention `kbscan` documents.

Prompts read the same keys through `term_line_read`, because with the keys in hand nothing below thoth cooks a line. That holds on
a channel too, where the bytes are the emulator's and Enter is CR. `term_flush_input` drains them first, so S-3 holds there as well.

## The console draws kashi's CP437 font, and thoth's chrome is not in it

The kernel decodes UTF-8 and draws a codepoint that has a cell. Every other one is a U+FFFD box. The dash, the disc, the arrows, the
spinner's braille and the rounded corners have none, so `term_con_glyph` swaps each for the nearest one the font has: `—` for `─`, `●` for `■`,
`╭` for `┌`, `▸` for `>`. Three rules hold it together.

- **A column for a column.** The TUI has already measured the row.
- **It touches nothing else.** Escapes, wide and combining characters and broken bytes go out as written, because the kernel's rules for them are
  a terminal's. A character cut in two by a write waits for its rest.
- **It agrees with the font.** thoth vendors the same kashi the kernel draws from, and `test_con_font` walks every codepoint: the table replaces
  none the font has and offers none it lacks. A glyph new to the chrome needs a look there.

## The frame is a clear, and is not mirrored

There is no alternate screen, so entering and leaving the frame is `ED 2`, once each: `tui_modes_reassert` enters again under a live frame.
There are no relative cursor moves, no saved cursor and no scroll regions either. The TUI sends none, and must not start.

The kernel copies what a program draws to COM1 and waits on it, which made one 128x64 frame take 236 ms where drawing it takes 35. While the
frame is up thoth sets `CM_NOSERIAL` on itself. The bit is per process and dies with it. So **the serial log no longer shows the TUI**, and a
check of it has to read the framebuffer, as `scripts/live/agnos-tui.py` does.

## Threads run inline, so nothing may wait on a worker

`THREADS_CONCURRENT` is 0 on AGNOS: `thread_create` runs the body before it returns. Two paths broke on that, and both now check it.
`_net_start` declines, so a surface's network call is the plain blocking call, and `spin_anim_arm` declines, because its worker loops
until told to stop. Any new worker that loops or parks needs the same check.

The plain call has a tick of its own while a stream's body is open: sandhi's idle turn runs on the calling thread every 50 ms of silence, and
`_net_plain_idle` polls the surface from it. So the indicator turns and Esc is read in the middle of a silent stream. The wait before the first byte, and
a call that is not a stream, still have none.

The stray `d` this put on the console is worth knowing: `sys_pipe` writes two u64s on AGNOS and two ints everywhere else, so
`_net_pipe` read a write end of 0 and poked `NET_POKE_DONE`, byte 100, into stdin. `_net_pipe` reads both layouts now, but it stays
unreachable on AGNOS while threads are serial.

## Paint at the price the console charges

A console write returns when its glyphs are drawn, so a full frame at 128x64 under QEMU costs tens of milliseconds. `feed_stream_tick` holds a stream's
paints to a quarter of its time there. A channel holds its writer when the inbox is full, so a slow emulator slows thoth down and loses nothing.
Text markers do not show a loss, because a session that lost half its bytes still mostly matched them, so `tests/agnos/tuihost.cyr` checks every
row of a repainted frame, and every numbered line of a 20 KB reply sent to an emulator that looks away for 250 ms at a time.

## Proved where

The decoder and the glyph table are pure and compiled on every target, so `tests/cases/tui.cyr` and `tests/cases/gui.cyr` run them on a host.
Everything that needs the kernel is `scripts/agnos-run.sh --tui`: keys through QEMU's `sendkey` to the real agnsh, the console read back from
screendumps cell by cell against its own font, a real puka window, then a ring-3 emulator on a channel.
