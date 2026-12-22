# 008 — A turn's waits read the keys

> Non-obvious invariant — *what's true about the code*. Since 0.60.0 ([ADR-0027](../adr/0027-a-running-turn-is-within-reach.md)): while a line runs, the keys are read only where it waits. The interrupt seam (`intr_check`,
> `src/intr.cyr`) used to be where an Esc was noticed. It is now where everything typed reaches the input, the queue and the stop, in the TUI, the window and the line REPL alike.

**Where the seam is called:** at each stream frame, before each tool call and after the last, on every tick of a command's wait (`exec.cyr`, through the surface's wait poll), on every tick of a request's wait (`netwait.cyr`), in the project walk and
in `search`. A wait that calls none of these holds the input still and makes Esc, Ctrl-C and Enter wait for it.

So, when adding to it:

- **A new wait calls the seam,** through `exec_wait_poll` or `net_poll` where one is bound, at least every 100 ms. A blocking call the main thread cannot leave goes to a worker, as a request does.
- **A key read during a line goes through `tui_read_key` and `_tui_turn_key`.** No reader of fd 0 drains the terminal and drops what it does not want: that is the defect this replaced.
- **A question during a line brackets itself:** `tui_confirm_begin` reads what was typed into the input, and `read_line_prompt` drops what is left in the terminal, so nothing typed ahead answers it. Since 0.61.0 the answer is read raw, by
  `_tui_read_answer` through `tui_read_key` ([ADR-0028](../adr/0028-a-change-is-seen-before-it-is-approved.md)), and the terminal no longer goes cooked; while it waits, the turn's hook stands aside (`_tui_turn_cooked` says a question holds the keys).
- **The hook is the line's, not the session's.** `tui_run_line` sets it and clears it, so a wait at the prompt (a probe, the picker's catalog) keeps reading keys the way it did.

`tests/cases/turnkeys.cyr` drives `_tui_turn_key`, and `scripts/live/turn-drive.py` types into a real TUI and REPL in a pty while a tool and a stream run.
