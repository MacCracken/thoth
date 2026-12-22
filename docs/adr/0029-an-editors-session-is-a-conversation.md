# 0029 — An editor's session is a conversation

**Status**: Accepted
**Date**: 2026-12-21

## Context

Through 0.61.0 `thoth acp` kept its sessions in a table of 64 in memory, under ids it made up per process (`thoth-<ms>-<pid>-<n>`). An editor that restarted thoth lost every thread, and one that had opened 64 sessions could open no more.
`initialize` said `loadSession: false`, which was true.

thoth already keeps conversations across restarts: with `[session].file`, every conversation goes to one store, under a lock, merged with what other thoth processes saved, each with a stable id (0.56.2). What an editor needs from a session is a conversation that someone
can find again, plus the directory it works in.

ACP v1 has three stable methods for this. `session/load` replays the conversation as updates and then answers. `session/resume` answers without the replay (stable since 2026-04-22). `session/list` returns pages of `{sessionId, cwd, title, updatedAt}` (stable since 2026-03-09), and
`session_info_update` keeps a title and time current.

## Decision

**A session is a conversation in the store. Its id is the conversation's id, and its directory is kept on the conversation.**

- **There is no session table.** A request finds its conversation by id each time. A session another process made is found the same way as one this process made, and a merge that moves conversations in the store moves nothing here. The 64-session limit is gone.
- **The store keeps the directory and the time** in two frames older thoths skip, `CWD` and `AT`. Until now, a conversation's time was reset to the moment it was loaded. A merge that takes another process's newer copy of a conversation takes its directory and time as well.
- **`thoth acp` binds `[session].file`, if one is set,** as the terminal surfaces do. The store's active conversation stays as the process found it, so the operator's terminal resumes where they left it. Keeping conversations on disk stays opt-in: without the setting, sessions last as long
  as the process.
- **A relative `[session].file` is refused under ACP, and the refusal is printed.** A relative path names a store per project, and this process moves into each session's directory. If it bound one, it would write every project's conversations into whichever repository it was last in.
- **`session/list`** shows every conversation that has a directory and at least one message, newest first, 50 to a page, with a cursor thoth makes and checks. It can filter by directory. It reads the store first, so a session saved by another editor's thoth since the last read is listed.
- **`session/load`** replays what the conversation holds, as a live turn would have sent it: the operator's words, the thinking, the words beside each tool call, each call with its arguments, how it ended and what it returned, and the reply. Tool calls are read from the rounds the
  turn sent (`[hoosh].carry_tokens` keeps them). Without those rounds they come from the short record every reply keeps: name, arguments as kept, and how the call ended. Every byte goes through the escaper. **`session/resume`** does the same without the replay. Both take the
  directory the client gives, and look in the store for a session this process has not read.
- **A session is kept once something is said in it.** One that is opened and never prompted is not saved, and is not listed.
- **A prompt ends with `session_info_update`**, carrying the session's title (its first prompt, as in the TUI) and when it was last used.
- **A conversation with no directory is no editor session.** A prompt to one is refused. Loading one by id gives it a directory.

## Consequences

- **Positive** — an editor's threads outlast the process, and another editor's thoth can list and continue them. A conversation started in an editor is in the terminal's `/conversations`, and one continued in the terminal is loaded with what was added.
- **Positive** — a stored conversation keeps the time it was last used, for every surface.
- **Negative** — an older thoth that saves the store drops the frames it does not know. Its editor sessions then lose their directories, and they leave the list until a load gives them one. Their conversations are kept.
- **Negative** — `session/list` and a load of a session this process has not seen write the store. A write is how thoth reads another process's save under the lock.
- **Neutral** — the replay carries only the messages the conversation still holds (60 at most). Older ones were dropped in the process that wrote them, and a replay says so only within that process.

## Alternatives considered

- **Keep sessions on disk by default under ACP.** Editors expect this, and it would write the operator's conversations in plain text to disk without being asked. The setting stays opt-in, and the guide names it.
- **A store per project, beside the repository.** It is easier to find, but it can be committed, and a process that moves between projects would have to switch stores on every request.
- **A table that remembers which sessions this process opened.** That was the old design. It went for its limit, and because the store already answers the question.
- **`session/close` and `session/delete`.** Without a table there is nothing to close. Deleting a conversation from the editor is a separate decision, and the terminal can already do it.
