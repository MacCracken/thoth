# 008 — A turn's waits read the keys

> Non-obvious invariant — *what's true about the code*. Since 0.60.0 ([ADR-0027](../adr/0027-a-running-turn-is-within-reach.md)): while a line runs, the keys are read only where it waits. The interrupt seam (`intr_check`,
> `src/intr.cyr`) used to be where an Esc was noticed. It is now where everything typed reaches the input, the queue and the stop, in the TUI, the window and the line REPL alike.

**Where the seam is called:** at each stream frame, before each tool call and after the last, on every tick of a command's wait (`exec.cyr`, through the surface's wait poll), on every tick of a request's wait (`netwait.cyr`), in the project walk and
in `search`. A wait that calls none of these holds the input still and makes Esc, Ctrl-C and Enter wait for it.

So, when adding to it:

- **A new wait calls the seam,** through `exec_wait_poll` or `net_poll` where one is bound, at least every 100 ms. A blocking call the main thread cannot leave goes to a worker, as a request does.
- **Told to end, a wait stops whenever it began** (0.63.2). SIGTERM and SIGHUP are seen by the same poll, and from then on each look raises the stop again (`term_end_seen`, `src/term.cyr`). What a surface does last, its save and the
  `session_end` hook, waits with `term_end_last`'s poll instead, which stops nothing.
- **A write can be a wait** (0.63.2). A pipe whose reader has stopped takes no more. The line REPL and `thoth acp` name their output (`term_end_writes`), and every write to it or to stderr goes through `fd1_all`, `emit_err` or
  `_acp_write`, which ask `term_end_room` first. A bare `println` or `fmt_int` there would not see a signal, and neither would sakshi's own write: a log line for stderr goes through `_log_stderr`. The TUI does not ask, so that
  its last bytes still give the terminal back.
- **A terminal that is ready takes 256 bytes, not a file** (0.63.2). The kernel looks for room again at each line break, tab and backspace, inside the write. So text for a terminal goes out in the pieces `_term_piece` cuts.
- **An open can be a wait:** of a FIFO, until the other end comes. A file to be written is opened by `file_open_anew`, a config is waited for by `_cfg_wait_writer`, and what is read is asked for first (`file_is_regular`).
- **In the background, a read of the terminal is a stop** (0.63.2): one signal that thoth does not hold, and again after each SIGCONT. The line REPL asks `term_background` before it reads, and `term_raw` waits until the terminal is thoth's.
  Nobody stops such a thoth, so nobody hangs it up either when its shell goes: `term_left` looks for that. The shell is the first process above thoth in another group (`_term_starter`), not thoth's parent, which may be a script.
  A `/run` can leave the terminal with a group that is gone (`zsh -ic ls`), and that one gives it to nobody: `run_shell` takes it back (`term_take_back`).
- **The first look of a wait may be the one that finds the stop** (0.63.2). A key stays in the terminal until a poll reads it, so the look that gives a wait its generation can also be the one that reads an Esc. A stop raised by
  that look is one for this wait: `exec_shell_capture` does not start the command, and a request is left at its first tick (`net_poll_first`). One that was up before the look is another line's, and stops nothing.
- **A key read during a line goes through `tui_read_key` and `_tui_turn_key`.** No reader of fd 0 drains the terminal and drops what it does not want: that is the defect this replaced.
- **A question during a line brackets itself:** `tui_confirm_begin` reads what was typed into the input, and `read_line_prompt` drops what is left in the terminal, so nothing typed ahead answers it. Since 0.61.0 the answer is read raw, by
  `_tui_read_answer` through `tui_read_key` ([ADR-0028](../adr/0028-a-change-is-seen-before-it-is-approved.md)), and the terminal no longer goes cooked; while it waits, the turn's hook stands aside (`_tui_turn_cooked` says a question holds the keys).
- **The hook is the line's, not the session's.** `_tui_line_begin` sets it and `_tui_line_end` clears it, so a wait at the prompt (a probe, the picker's catalog) keeps reading keys the way it did.
- **The `session_start` hook runs as a line does** (0.63.2), between the same two, once the surface is up. The gateway and git are asked after it, and what was entered meanwhile runs after it.

`tests/cases/turnkeys.cyr` drives `_tui_turn_key`, and `scripts/live/turn-drive.py` types into a real TUI and REPL in a pty while a tool and a stream run.
