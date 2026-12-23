# 0027 — A running turn is within reach

**Status**: Accepted
**Date**: 2026-12-21

> **Update (2026-12-22, 0.63.2):** thoth told to end by a signal is a stop too, on every surface with something to leave in order.
>
> - **SIGTERM and SIGHUP are held** beside SIGINT, in the line REPL and `thoth acp` as in the TUI and the window: a signalfd on Linux, a kqueue on macOS (`term_end_hold`, `src/term.cyr`). The turn is stopped and saved, jobs and a `/run`
>   are ended, the `session_end` hook runs, and thoth exits 128 + the signal. One-shot holds neither: a script expects it gone at once.
> - **Once told to end, every look at the seam raises the stop again.** A wait compares the stop's generation with the one it began with, so a hook or a request that starts after the signal would otherwise run its whole time.
> - **A second SIGTERM ends thoth at once,** from one second after the first. Until then it is dropped, because `timeout` sends two, microseconds apart. SIGHUP never ends it early: a closing terminal sends one, and the end of its shell another.
> - **A signal that was ignored at the start stays ignored** (`nohup thoth`).
> - **A write, an open and the background are waits as well.** Output that nobody reads (`thoth < script | less`, an editor that hangs) is given up once thoth is told to end; a FIFO at `/reload` is waited for in steps; and a line REPL in the
>   background waits there and is not stopped by the terminal, so `kill %1` ends it in order. A last save that fails is said on stderr.
> - **A `/run` in the line REPL is waited for in steps,** and thoth ends what its shell started as well as the shell. A parent-death signal reaches the shell alone.

## Context

Through 0.59.0 a turn ran with its input blank. The Esc poll read every key while a stream or a tool ran, kept the Esc and threw the rest away, so what was typed during a turn was lost (reproduced in a pty). Nothing could be said to a model until it had
finished, so a turn heading the wrong way ran to its end or was stopped and started again. Ctrl-C did nothing in the TUI: SIGINT was blocked for the alternate screen's sake and read by nothing. Nothing on screen said that Esc stops. The line REPL, which is all
macOS has, had no stop at all: Ctrl-C was SIGINT with its default action, and ended thoth.

Commands had the other half of the problem. A `shell` call ran for `[shell].timeout_ms`, 30 s by default, and the model saw nothing of it until it ended. A build of 40 s was a timeout. A dev server, a watcher or a long test run could not be started and
looked at later: the documented way out was `setsid` with the output sent to a file the model then had to find.

The field has settled on the shape. Claude Code queues what is typed during a turn and gives it to the model between tool calls; Codex steers with Enter and queues with Tab. Both keep a stop on Esc and on Ctrl-C, and ask before a Ctrl-C at the prompt
ends the program. Claude Code's `Bash` takes a timeout of up to ten minutes and a `run_in_background` that a second tool reads; Codex's `exec_command` returns after a yield time with what the command printed so far and a session to read on.

## Decision

**The operator can reach a running turn, and a command can outlast one.**

- **The input stays live through a turn.** In the TUI the terminal stays raw for the length of a line, and the interrupt seam's hook reads keys through `tui_read_key` at every stream frame, between tool calls, and on every tick of a command's or a
  request's wait. Typing edits the input. The window's pump does the same with its composer. A question (the gate's confirm, `ask_user`) still reads a cooked line: its bracket goes to cooked and back, and moves what was typed before it into the input first.
- **Enter queues the input** (`src/steer.cyr`). Words go to the model before its next request, as a message from the operator after the results of the round that just ran, in the same turn. A command waits for the turn's end, and so does everything
  queued behind it, so the order is the order it was typed. What is left at the end runs as if typed then. Up on an empty input takes the last queued line back.
- **A stop gives the queue back to the input, unsent.** Whoever stopped the turn decides again.
- **Esc, Ctrl-C and Ctrl-X stop a turn.** At the prompt Ctrl-C clears a draft into the recall ring, and on an empty input asks to be pressed again within two seconds; Ctrl-X still leaves at once. The working indicator, which lived in the input, stands on
  the rule above it and counts the queue; the input says that typing queues and what stops.
- **The line REPL holds SIGINT for its session** and reads it at every check of the seam, where it is a stop. Linux blocks it and reads a signalfd. macOS ignores it and counts it with kqueue's `EVFILT_SIGNAL`, because its floor routes kqueue and not
  `sigpending`; a command gets the default back. It is held from the session's start, before any thread exists, since a thread made before would not inherit the block. Ctrl-C at an approval prompt is no answer, which refuses, and a stop. Twice at
  the prompt leaves. AGNOS's console sends no SIGINT, so there is nothing to hold; its TUI has the keys.
- **`shell` takes `timeout`,** in seconds, up to `[shell].max_timeout_ms` (ten minutes unless lowered; a project may only lower it), and **`background`**, which starts the command as a job and returns after its first two seconds with what it printed and
  an id. **`shell_job`** reads what a job wrote since the last read, waits up to `wait` seconds for it to end, or stops it. **`/jobs`** lists them, shows one's last output without taking what the model has yet to read, and stops one or all.
- **A job runs under the capture's supervisor and writes to a file,** not a pipe: thoth may sit at a prompt for an hour, and a pipe nobody reads stops its writer at 64 KiB. The file is made `O_EXCL` in the temp directory, opened a second time for
  thoth's reads, and unlinked before the command starts, so no name is left to swap and nothing to clean up. The supervisor stops a job that writes more than 16 MiB. A job ends with thoth, whatever ends it; the session's end stops them in order and says so.
- **A background start is gated like `shell`, under its own verb,** "run in the background", so a session grant for a command does not cover leaving it running. `shell_job` is not gated: it reads and stops only what a gated call started, and the
  operator's `pre_tool` hook still sees it.

## Consequences

- **Positive** — a turn can be corrected while it works, at the cost of one more message, without losing the rounds already run. A queued question waits for the answer it follows.
- **Positive** — every front end has a stop, macOS included. A Ctrl-C after a stop no longer ends thoth with the draft.
- **Positive** — a long build is one call with a longer timeout, and a server is a job the model reads when it needs to.
- **Negative** — a turn's waits are now where keys are read. A wait that does not call the seam holds the input still for its length ([note 008](../architecture/008-a-turns-waits-read-the-keys.md)).
- **Negative** — a job's output takes up to 16 MiB in the temp directory, which is often memory, eight jobs at once at most.
- **Negative** — on macOS the REPL ignores SIGINT for its session. A child gets the default back from thoth, and one started by another program in between would not.
- **Neutral** — words given between rounds are part of the reply's work, which is saved. The TUI's feed shows them where they landed; the window keeps the last sixteen for drawing, so a resumed conversation does not draw them, though the model reads them.

## The rule for new code

**Anything a turn waits on calls the interrupt seam at least every 100 ms, and no reader of fd 0 during a line throws a key away.** A key read during a line goes through `tui_read_key` and `_tui_turn_key`.

## Alternatives considered

- **Queued words only at the turn's end.** Simpler, and a correction would arrive after the work it was meant to change. A command still waits for the end, where it is no surprise.
- **Enter steers and Tab queues, as Codex does.** Two keys for one decision the operator rarely needs to make: words go in as soon as the model can read them, which is what steering is.
- **A pipe for a job's output,** drained on every tick. It is drained only while something ticks, and the REPL waits in a read for as long as the operator thinks.
- **Every command backgrounded after a yield,** as Codex's `exec_command` is. Every call would then end in a second call for most models, and a short command returns whole now.
- **A SIGINT handler.** The floor sets none, and blocking it is what the TUI already did.
