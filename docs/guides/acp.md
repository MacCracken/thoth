# Driving thoth from an editor (ACP)

`thoth acp` makes thoth an [Agent Client Protocol](https://agentclientprotocol.com) agent: an editor starts it and speaks JSON-RPC over its stdin
and stdout (ACP v1). The turn is the same one the TUI runs, under the same t-ron gate, pins and budget. See
[ADR-0024](../adr/0024-acp-is-a-surface-not-a-second-loop.md) for why it is built this way.

## Set it up

Point your editor's custom-agent setting at the binary. In Zed:

```json
{
  "agent_servers": {
    "Thoth": { "type": "custom", "command": "/path/to/thoth", "args": ["acp"], "env": {} }
  }
}
```

thoth reads the same `~/.thoth/config.cyml` as everywhere else, so `[hoosh]`, `[daimon]` and `[tron]` need no editor settings. A project's
`.thoth/config.cyml` is read from the session's directory and may only tighten. Its stderr is the editor's log. An editor that lets it fill unread loses lines of it, and nothing else.

`[hoosh].url` is taken once, when the editor starts thoth, and before any session names its directory: set it in `~/.thoth/config.cyml`. Without one
every prompt ends in an error that says so.

A config file that is damaged (a quote or a bracket that is never closed, a missing comma, `=` or line break) is named in the conversation at the
next prompt, with the line, and so is one that thoth may not read. What thoth had loaded before stays in use; of a project's file that was damaged
from the first, what can be read is used. If your own file is damaged when thoth starts, no prompt can run until you have repaired it and started
thoth again: restart the agent in the editor. What does no harm (a line that sets nothing, a key thoth does not know) is on stderr only.

A session in another directory is refused, and the error says why, when the settings in use are not the ones for that directory:

- Your own file is damaged, and thoth still has the settings of another project, or the new directory has a config file of its own. The error names the
  damaged file and the line. The project whose settings are in use goes on.
- There is no config file for the new directory, in `~/.thoth/` neither, and thoth has another project's settings.

**To keep sessions after the editor or thoth restarts,** set `[session].file` to an absolute or `~/` path in `~/.thoth/config.cyml`, as the terminal
uses it. The editor's sessions go into the same store as your terminal conversations, so a thread started in the editor shows in `/conversations`,
and one continued in the terminal loads in the editor with what was added. Without the setting, sessions last as long as the process. A relative
path is refused here, and thoth says so on stderr: this process moves into each session's directory, and would write the store into whichever
project it was in last ([ADR-0029](../adr/0029-an-editors-session-is-a-conversation.md)).

## What it does

| You do | The editor sees |
|---|---|
| Send a prompt | The reply as it streams, and the model's thinking as thought, when its provider sends it |
| Mention a file in the session's directory | The file attached, as an `@mention` typed in the TUI would be |
| Let the model use a tool | A tool call with its kind, its location and its arguments, then its result |
| Reach a gated action | A permission request: allow once, allow for this session, or reject |
| Let the model ask you something | A form with the question: pick a suggested answer, or type your own. Needs `[ask].enabled`, and an editor that renders forms |
| Let the model change a file | The permission request shows the change as a diff, and the finished call shows it again. A file over 1 MiB is named instead |
| Open the model or persona menu | The gateway's models, by provider, with their rate, window and any trouble; and every archetype, by tradition |
| Work in a session | How full its context is, and what the session has cost, after each round of tools and at the end of a turn |
| Press stop | The turn ends `cancelled`. A running command is stopped |
| Open the history | Every session with something said in it, newest first, with its title (its first prompt) and when it was last used |
| Reopen a past session | What was said, the thinking, each tool call with its arguments and result, and the replies, then the session takes prompts again |

**Choosing the model and the persona.** Each session has its own. It starts with the model its project's configuration names and the persona thoth started with, and what you
choose in the editor holds from the session's next prompt on. You can choose while a turn runs; that turn finishes as it began. The choice stays with the session, in `[session].file` too, so it is there
when you reopen it. The terminal and the window do not take it up: they have a model and a persona of their own. A session you chose nothing for follows the configuration, `/reload` included, and the
menu shows the change. The gateway's list is read when a session opens, at most once a minute, and arrives just after the session does. When it cannot be read, the menu says so and offers the model in
use.

**What the session holds and costs.** An editor that has a gauge for it shows two things. Where it shows them, and whether it does, is the editor's choice.

- **The context** is what the next request will hold, out of what thoth lets a request hold: the figures `/context` gives. The second is not the model's whole window. thoth stops at 128K tokens of a larger
  one unless `[hoosh].context_tokens` says otherwise, and short of a smaller one, to leave room for the answer. So a full gauge means that the oldest work is about to be left out. For a session reopened in a new
  process, the first figure leaves out the instructions and the tools until its first prompt.
- **The cost** is everything the session has come to, in US dollars: every front end's part in it, summaries and delegates included. It is priced by your `[pricing]` table, or by the gateway's own figure. With
  `[session].file` it is kept with the session. Only the whole is shown. Once a reply came with no price or no count of its tokens (a local model, for example, or a reply that was cut off), or if the session is
  older than 0.62.5, the cost is sent as unknown and stays so. A round of tools inside a turn counts as a reply here. A reply you stopped is not in the sum, because the gateway does not say what it used.

**A budget.** When `[budget]` is set and replies come with no count of their tokens, or with no price for a cost ceiling, the ceiling is not enforced or
only partly. thoth says which, once, under the first reply it happens on. `/state` says it for as long as it is true.

**Slash commands.** The editor offers thoth's commands after a `/`:

| Command | What it does |
|---|---|
| `/context` | What fills the model's context window now |
| `/compact [keep]` | Summarizes the older turns and stops sending them |
| `/rewind [n\|last]` | Undoes the model's file writes in this project; bare, it lists them |
| `/retry` | Runs your last message again for a fresh reply |
| `/diff [path]` | What changed against HEAD, as hunks |
| `/git [path]` | The branch and the changed files, or one file's diff |
| `/jobs [id\|stop …]` | The background jobs the model started |
| `/grants [clear]` | The actions allowed for this session |
| `/tools` | The tools the model is offered, and whether each is pinned |
| `/audit` | The authorization record |
| `/models [provider]` | The providers and their health; with one, its models and rates |
| `/state` | This session's model, seams, budget and stores |
| `/reload` | Reads the configuration again |

A command's output comes back as one message in a code fence, with no colour. `/tools trust` and `/audit export` are refused here: the first accepts changed tool
definitions for every session you have, and the second writes a file wherever it is told. Run them in the terminal. Any other line starting with `/` goes to the
model as text. Commands that switch or delete conversations, or do what the editor does itself (files, a terminal, quitting), are not offered.

**What a permission answer means.** Only choosing an offered option allows anything. Dismissing the dialog, an error, or the editor going away
denies. "For this session" covers that exact action, like `a` in the TUI.

**What a form's answer means.** The model reads what you type or pick, and it stays in the conversation, so put no password or key in it. Declining or dismissing the form
tells the model you did not answer, and it goes on with an assumption it states. Pressing stop takes the form down with the turn. An editor that does not offer forms is sent none.

**What each stop reason means.**

| Stop reason | Why |
|---|---|
| `end_turn` | The model finished |
| `max_tokens` | The reply hit the output ceiling or filled the context window, or the session's budget ran out, which the reply then says |
| `max_turn_requests` | The iteration limit or the work-set limit stopped the loop; the reason is said in the reply |
| `refusal` | The model declined, or its provider's safety filter ended the reply |
| `cancelled` | You stopped it |

A turn that failed is a JSON-RPC error and claims no stop reason. So is one whose reply was cut off part way, was refused with an error, or was
only a thought. The error's message says what happened, with the provider's own status and reason when it gave them. What had arrived of a reply
that was cut stays in the session.

## What it does not do yet

- Images, audio, and embedded resources are not advertised. A block thoth did not advertise refuses the whole prompt.
- Sessions are not closed or deleted from the editor. `/delete` in the terminal removes one. A session nothing was said in is not kept.
- Reading through the editor's buffers (`fs/*`) and showing commands in its terminal (`terminal/*`) are not used. thoth reads the disk and runs
  commands itself.
- **`mcpServers` from the editor are not connected.** thoth's tools come from daimon. It says so once, at the session's first prompt.
- One prompt runs at a time per process. Another request during a turn, except a choice of model or persona, is refused with `-32603` until you cancel the turn or it ends.

The roadmap's F13 lists the cuts still to come.

## How a session starts and ends

The `session_start` hook runs once, right after thoth has answered the editor's `initialize`. What the editor asks for next waits until it is over. A hook that fails says so on stderr, which most editors keep in a log.

The editor closes thoth's stdin, or sends it SIGTERM or SIGHUP. A prompt under way is stopped and answered `cancelled`, what it did is kept with the session, commands and background jobs are ended, and
the `session_end` hook runs. thoth then exits 0 for a closed stdin, 143 for SIGTERM and 129 for SIGHUP. A second SIGTERM, a second or more after the first, ends it at once.

## Where it runs

Linux and macOS are full. On AGNOS the protocol, sessions, tools and permissions all work, and the process moves to the session's directory
(from agnos 1.57.18; before that thoth's own file tools honour it and nothing else does). thoth has no shell to start a command with there yet.
Cancelling reaches a silent stream; a wait before the first byte runs to its deadline, because threads run inline there. Windows has no `dup2` in this floor, and `thoth acp` says so and exits 1.

## Check it

The hostile client runs a real `thoth acp` against the stub gateway and holds every line on stdout to the protocol:

```bash
python3 -I scripts/live/acp-drive.py "$PWD/build/thoth"
```

- `THOTH_ACP_DAIMON=/path/to/daimon` also drives a tool from a real daimon.
- `THOTH_ACP_SCHEMA=/path/to/schema.json` validates every frame against ACP's published schema, read as data.

On a real AGNOS guest, the same conversation from ring 3:

```bash
THOTH_HOSTILE_ONLY=acp ./scripts/agnos-run.sh --hostile
```
