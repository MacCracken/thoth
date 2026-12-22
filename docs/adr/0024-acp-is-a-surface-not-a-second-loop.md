# 0024 — ACP is a surface, not a second loop

**Status**: Accepted
**Date**: 2026-11-08

## Context

The Agent Client Protocol lets an editor drive a coding agent over newline-delimited JSON-RPC on the agent's stdin and stdout. Serving it puts
thoth in editors that will never run its TUI, at the cost of a fourth surface beside the line REPL, the TUI and the window (gap 6, F13).

Three facts shaped the design:

- **The turn already exists.** `_task_dispatch` owns the loop, the t-ron gate, the tool pins, the budget and the stop reasons. Every line of
  a second implementation would be a place for the surfaces to disagree about what is allowed.
- **stdout has writers that ignore thoth's output mode.** `emit_raw`, darshana and the stdlib's `print` all reach fd 1. ACP requires that fd 1
  carry only protocol, and one stray byte breaks the client's framing.
- **The model's text is hostile.** It already reaches a terminal through sanitisers. Here it reaches a JSON frame that another program parses,
  and a frame a model could close early is a message it could forge.

## Decision

**`thoth acp` is a surface over the existing turn.** `src/acp.cyr` owns the protocol. It owns none of the turn.

- **The turn is `cmd_task`, unchanged.** The module observes it through seams the other surfaces do not use: the reply and reasoning observers
  (`src/hoosh.cyr`), the events observer (`src/events.cyr`), and `confirm_surface_set` (`src/gate.cyr`). The surface's paint path runs as it
  always did, into `OUT_NULL`.
- **stdout is claimed, not trusted.** At startup the real stdout and stdin move to private close-on-exec descriptors, fd 1 becomes stderr, and
  fd 0 becomes `/dev/null`. A writer that ignores the output mode lands in the editor's log. A child cannot reach either stream. AGNOS has no
  `dup2` and keeps fds 0 and 1 under `OUT_NULL`.
- **A permission answer can only narrow.** `session/request_permission` is `confirm` by another route. Only `selected` with an option thoth
  offered, on the id it asked with, allows anything. `cancelled`, an unknown option, an error, a malformed answer and the client leaving all
  deny. A cancel read in the same batch as an allow wins. "For this session" is the same exact-match grant the TUI's `a` makes.
- **One thread, and the turn is on it.** While a turn runs, the wait polls drain stdin for `session/cancel`, which raises the same stop flag as
  Esc. Any other request in that window is refused under its own id. Nothing can start a second turn. A wait outside a turn reads nothing, so a
  reload's probe cannot start another message.
- **Model arguments go out as an object only if a strict reader says so.** rawInput is the one place thoth splices model text instead of
  escaping it, so the judge is `json_is_object`, written for this and not the parser: bayan is forgiving about what follows a value and
  about control bytes in a string. Anything else goes as a string.
- **A session's directory is its own.** `cwd` becomes the working directory, the project config is re-read under the rule that a project may
  only tighten, and memory and the model's project label follow it. thoth never moved directory before this, so each cache that assumed so has
  a named reset.
- **It claims only what it has.** `initialize` advertises no `session/load`, images, audio, embedded context or MCP transports. A block
  it did not advertise refuses the whole prompt, not just that block.
- **Tools come from daimon.** An editor's `mcpServers` are not connected. Reaching a tool an operator configured for another agent would
  bypass t-ron and the pin store, so the session says once that they were not connected.

## Consequences

- **Positive** — a gate, a budget or a stop reason added to the turn reaches the editor with no change here. The authorization path is the one
  already audited, by a new route. The protocol module has no state in the turn.
- **Negative** — one request at a time per process, by construction. An editor that opens two sessions runs them in turns, and switching costs
  a config re-read when their directories differ.
- **Negative** — stderr is the editor's log and is not protocol-clean. thoth's notes go there, as they do for `-p`.
- **Neutral** — a delegated child's words are its result, reported on the `delegate` call. Its tool calls are shown, because the operator
  may be asked to allow them.

## Alternatives considered

- **Drive the `--events` stream.** One-way, with no answer path for a permission, and it would make the event schema carry protocol.
- **A second loop written for ACP.** Fewer seams, and two places to fix every future bug in what is allowed.
- **Trust `OUT_NULL` to keep stdout clean.** It covers what goes through `emit`, which is not everything. The purity would rest on a rule that
  a future `print` breaks silently.
- **Escape rawInput always.** Simple and safe, and it hands every editor a string where the protocol's value is structure.

## 0.62.0 update — sessions that are kept

`initialize` now advertises `loadSession`, `session/list` and `session/resume`, because thoth has them ([ADR-0029](0029-an-editors-session-is-a-conversation.md)). A session is a conversation in the store, named by the conversation's id. The table of 64 is gone. A prompt still runs one at a time.

## 0.62.2 update — the commands an editor is offered

`available_commands_update` follows each new, loaded or resumed session, and lists thirteen of thoth's slash commands. They are the ones that report on the session or act on it without changing which conversation is the session, and without doing what the editor
already does (its buffers, its terminal, its own threads). A prompt whose first line starts with one runs it under a capture: the surface's ring sink is borrowed, every escape is taken out, and the output is one message in a code fence. `/retry` is a
turn, and streams as one. What the model says while a command runs, such as a `/compact` summary, is not sent as the reply. Two acts of authority are refused here, as they are to a repository's alias: `/tools trust` and `/audit export`.

The checkpoint store learned where it is at the same time. It was one per process, keyed by relative paths. An editor's thoth works in each session's directory in turn, so the checkpoint directory was made in the first project only, and every edit of an existing file in a
second project was refused. Each checkpoint now records its project. The directory is made per project, and `/rewind` lists and undoes the writes of the project it is asked in.

## 0.62.4 update — the model and the persona, chosen in the editor

`session/new`, `session/load` and `session/resume` answer with two config options, `model` and `persona`, and `session/set_config_option` changes them. ACP is retiring session modes in favour of these, so thoth sends no modes.

- **The choice belongs to the session.** thoth has one model and one persona in force at a time, and an editor's process has many sessions. A choice is kept on the conversation, written to the store with it, and put in force when a prompt of that session starts.
  The terminal and the window do not read it. A session nobody chose for follows the configuration, and is told with `config_option_update` when that moves.
- **A choice may come during a turn.** The protocol allows it, and it changes nothing the turn uses, so it is the one request answered while a prompt runs. The turn ends with the model and persona it began with.
- **A session does not wait for the gateway.** The list of models is a network request. The session is answered with what is known, and the list follows as an update. It is kept for a minute, and a list that cannot be read again leaves the last one standing, and says so.
- **Only what was offered can be chosen:** a model the gateway lists, the configured one, or the one in use, and an archetype avatara has. The editor is always shown a value that is among the choices.
- **Two processes on one store.** A choice made in one is taken by the other where the other made none, and the editor is told before the next turn. Where both chose, each keeps its own, and the later save is what the store holds.

## 0.62.5 update — what a session holds and has cost

`usage_update` goes out after each round of tools, after a prompt and before its answer, when a session with something in it is opened, and when its model is changed. The same figures are not sent twice running, except to an editor that opens the session again.

- **`size` is where thoth stops, not the model's window.** The protocol calls it the window. A gauge out of a million tokens would read 13 % when thoth begins to leave the oldest work out at 128K, and the operator would lose text with the gauge near empty. Both figures are
  the ones `/context` and the status bar give.
- **The cost is kept on the conversation.** The tally behind the status bar belongs to the process, and an editor's process has many sessions. Every priced reply is added to the conversation it was for, whichever front end asked, and the store keeps the sum in a `CST` frame that
  older thoths skip. When two processes spend on one conversation, a save adds what this one spent to what the store holds, so neither replaces the other.
- **A part is not sent as the whole** ([ADR-0010](0010-data-producer-honest-omit.md)). The protocol has one number for the cost and no way to say that something is missing from it. So the store also counts the replies that had no price, and one of them makes the cost `null`. A
  conversation from a store without the record is the same: what it cost before is not known. Nothing is sent as the cost before anything was priced.
- **A stopped reply is not counted**, because no gateway says what it used. Making the cost unknown at every stop would leave most sessions without one, so the guide says that it is left out.
