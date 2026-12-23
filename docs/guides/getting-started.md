# Getting started with thoth

thoth is an interactive REPL/TUI that reads a line, dispatches it, and iterates.
The full AGNOS capability spine (hoosh/daimon/bote/t-ron/avatara, plus mneme for memory and sit
for git — seven seams) is **wired**
through *seams*: a free-text turn routes to a backing model via **hoosh** and,
when **daimon** is configured, drives a model-driven agentic loop — the model
calls daimon's MCP tools, **t-ron** authorizes each, and results loop back until
the model answers. A seam that isn't configured degrades honestly; nothing is
faked (`/seams` shows the live ladder).

The two things that bind only when you point them at a service: `[hoosh].url`
(model backend) and `[daimon].url` (MCP tool host).

Config is **two layers** ([ADR-0019](../adr/0019-layered-config-global-base-local-override.md)):
`~/.thoth/config.cyml` is the **global base** — the settings that follow you between projects — and the
nearest `.thoth/config.cyml`, found by walking **up** from the current dir, **overrides it per key**
(local, else global, else the built-in default). Both are optional; either alone works. So set your
gateway and model once globally, and let a repo add only what is specific to it. A legacy `./thoth.cyml`
is still read and acts as the local layer. Copy the committed `.thoth/config.cyml.example` to either
location to start; `/state` shows both paths and which is which. Without a
`[hoosh].url` the loop still runs and says so honestly (the greeting states the
config source and whether the gateway actually answers — never a faked READY).

## Build, run, test

```sh
cyrius deps                              # resolve stdlib deps
cyrius build src/main.cyr build/thoth    # compile the binary
cyrius test                              # run the curated suites (tests/thoth_{core,agent,tui,gui,render}.tcyr over tests/cases/*.cyr)
./build/thoth                            # start thoth (rich TUI on a capable terminal; line REPL otherwise)
./build/thoth gui                        # open the desktop GUI (tier T3, needs a compositor)
scripts/gui-live.sh up                   # no desktop (an SSH session)? a private headless one to verify the window on
```

The toolchain pin lives in `cyrius.cyml [package].cyrius`; CI reads it — don't
hardcode it elsewhere.

## Using thoth — interactive and one-shot

Launching `./build/thoth` on a real terminal opens the **T2 rich-TUI** (alt-screen status
bar, scrolling feed, file-tree pane, slash-command palette) — it is the **default** on a
capable terminal; piped / CI / lower tiers fall back to the **line REPL** automatically (the
prompt is `{(o> `). `--tier=simple|rich|auto` forces the mode (the old `THOTH_TIER` env var was
removed). Both drive the same dispatch loop. The prompt below is shown as `{(o> `:

```
{(o> /help               show commands
{(o> /seams              the capability ladder — which spine seams are wired
{(o> /state              session state (turns, model, context, tokens, cost, spine)
{(o> /model [id]         show the model, or switch it mid-session (routes via hoosh)
{(o> /models [provider]  list the models hoosh offers, grouped by provider with health, rates and context windows (or one provider's)
{(o> /read <file>        print a file (safe, read-only; syntax-highlighted in the TUI)
{(o> /write <f> <text>   write a file — t-ron-gated; on approval a colored diff of the change is shown, then the file is written
{(o> /run <cmd>          run a shell command — t-ron-gated (fail-closed)
{(o> /tools              list the MCP tools daimon hosts
{(o> /call <tool> [json] invoke an MCP tool via daimon — t-ron-gated
{(o> /dry <task>         preview the request thoth would send, without sending it
{(o> /audit              show t-ron's audit chain (gated-action log)
{(o> /reset              clear the multi-turn conversation context
{(o> /clear              clear the content window (Shift-↑/↓ scrolls history)
{(o> /theme [dark|light|rainbow] switch the color theme (⌃T cycles it in the TUI; [ui].theme sets the start)
{(o> /persona [name]     show the active persona, or switch it mid-session (from avatara)
{(o> /personas           list the available personas
{(o> /role [name]        show or set the persona's role (the trait-derived third axis)
{(o> /git [path]         the working repo — branch/status, or a per-file diff (consumes sit)
{(o> /diff [path]        what changed against HEAD, as hunks: every changed file, or the one named
{(o> /remember <fact>    save a durable fact to project memory (mneme when hosted, else .thoth/memory/) — t-ron-gated
{(o> /notes <query>      browse the mneme knowledge base directly (needs the memory seam bound)
{(o> /conversations      list conversations (also /convos) — active marked, with message counts
{(o> /new [title]        start a new conversation
{(o> /switch <n>         switch to conversation n (see /conversations)
{(o> /rename <title>     rename the current conversation
{(o> /delete <n>         delete conversation n
{(o> /search <text>      search every conversation for text (jump with /switch)
{(o> /allow [path]       grant the agent a read root beyond the launch dir (/allow vidya for [project].vidya; bare /allow lists the roots)
{(o> /save <file>        export the conversation transcript
{(o> /reload             re-read .thoth/config.cyml mid-session (hot fields apply)
{(o> /context            how much of the model's window the next request takes, the tool work it carries, what is left out, and how much of the input came from the provider's cache
{(o> /compact            summarize the conversation so far to reclaim context
{(o> /rewind [n|last]    undo the model's file writes, one or a turn at a time; a file changed since is left alone
{(o> /fork               branch the current conversation into a new one from this point
{(o> /grants [clear]     the session's authorization grants (an 'a' at a confirm prompt); clear revokes them — read roots are listed by a bare /allow
{(o> /jobs [id|stop <id|all>]  the background jobs the model started: the list, one's last output, or a stop
{(o> /resources          list the MCP resources daimon's hosts expose
{(o> /resource <uri>     read one resource into the conversation (wrapped as untrusted data)
{(o> /prompts            list the MCP prompts daimon's hosts expose (run one as /<name>)
{(o> @file.cyr           mention a file in a message → its contents are appended as context
{(o> write me a quicksort   free text → a coding task → the model, in a loop with its tools
{(o> /quit               exit (also /exit; Ctrl-X in the TUI, Ctrl-D at the line REPL; Ctrl-C twice at an empty prompt)
{(o> /help               everything else — /context /compact /fork /history /bookmark /thumbs /retry /edit /find /copy /reprobe; /save --json|--plain; /tools [trust]; /audit [export F]
```

thoth is also a non-interactive shell citizen (the 0.11.x front-door) — run one task and exit:

```sh
thoth 'review this diff'                 # run one task, print the answer, exit
git diff | thoth 'review this'           # piped stdin is appended to the task
thoth --json 'summarize' | jq .response  # one JSON object per turn (for jq/CI)
thoth -o out.md 'draft a README'         # tee the answer to a file as well as stdout
thoth --logs session.log                 # append a session log (works interactively too)
source <(thoth --completion bash)        # tab-complete thoth's flags (bash or zsh)
thoth gui                                # open the desktop GUI instead of the TUI (on AGNOS: Ctrl+F2 on the desktop, then thoth)
thoth --help                             # every option, and the exit codes
```

`--logs <file>` (0.44.2) records the session — the task, each agentic round, every tool call with
its authorization verdict and result size, and the reply — and binds **before the config is read**,
so a run that crashes, hangs or is killed still leaves a record. `/save <file>` writes a readable
markdown transcript of a session that ended normally. `[hoosh].timeout_ms` (default 3 minutes) is
the stall deadline: before 0.44.2 a gateway that accepted a connection and then went silent hung
thoth with no way out but `kill`. On a stream it counts frames from the model, so a gateway keeping
a stalled stream open with comments no longer holds a turn past it.

**While a turn runs** (0.60.0), keep typing. Enter queues what you typed: words reach the model before its next step, after the
results it is waiting on, and a `/command` runs when the turn is over. The rule above the input counts the queue, and Up on an
empty input takes the last line back. Esc or Ctrl-C stops the turn, in the TUI, the window and the line REPL alike, and gives what
was queued back to the input. At the prompt, Ctrl-C clears a draft (Up brings it back) and asks to be pressed again before it
leaves; Ctrl-X leaves at once. A SIGTERM, or the terminal closing, ends the session in order: the turn is stopped and saved, what
thoth started is ended, and the `session_end` hook runs (0.63.2). A second SIGTERM, a second or more after the first, ends thoth at once.
In the background (started with `&`, or Ctrl-Z and `bg` in the line REPL) thoth waits for the terminal: `fg` brings it back, `kill %1` ends it in order, and it ends when its shell goes.

**Before a write** (0.61.0), the change stands with its question: the lines that go, the lines that come, and three around them.
In the TUI, type the answer on the row under the question (Backspace and Ctrl-U edit it) and press Enter; Esc refuses, and Ctrl-C
refuses and stops the turn. PgUp, PgDn and the wheel page back through a long change while the question waits. The window draws it
in the question's card, PgUp and PgDn paging it. If the file changes while the question stands, nothing is written and the model is
told to read it again. `/diff` shows everything changed against HEAD.

With `[shell].enabled`, the model can ask a command for a longer `timeout`, up to `[shell].max_timeout_ms` (ten minutes), or start
it in the `background` and read it later with `shell_job`: a dev server, a watcher, a long build. `/jobs` shows them, and they end
with thoth.

Define `[alias]` macros in `.thoth/config.cyml` (`ship = "/run git status"`) to add your own
slash commands; an unknown `/<name>` expands and re-dispatches. In the rich TUI, **Ctrl-P**
opens the model picker. Its rows are what each provider serves right now (hoosh 2.8.0 asks the providers live).
Each carries the health of the routes that would serve it, as hoosh's prober reports it: ● green healthy, ● red
unhealthy, ● amber degraded (the routes disagree), ○ disabled or unknown. It also carries its rate: your
`[pricing.<model>]` when declared, else the gateway's own, marked `(hoosh)`. The cost tally uses the same two, in that order.
`/models` and `/models <provider>` print the same facts, with each model's context window, and name a provider whose
key hoosh's catalog request was refused with. thoth also **reads *and edits*** the project it was launched in: the agent has
default-on jailed `read_file` / `list_dir` / `search` tools (a file by line range, a regular expression, a path glob like `src/**/*.ts`; confined to the launch directory,
plus any `/allow`-granted roots) and, since 0.50.0, a two-level map of the launch root on every turn
(`[project].map`), and — opt-in via `[edit].enabled` (off by default) — jailed **`edit`** (surgical
unique-match replace, or every occurrence with `replace_all`) and **`create_file`** (create-only, with the directories it needs) write tools plus an opt-in `shell` tool, each t-ron-gated
under its own verb, so the model can change code, not just explore it. Every model edit/create shows as a colored
diff card in the GUI feed.

`/run`, `/write`, and `/call` route through **one t-ron authorization choke
point**. When `[tron].policy` is configured, t-ron's verdict is final — a policy
deny means the action does not run. When it isn't, a **fail-closed confirm gate**
stands in: it denies by default and proceeds only on an explicit `y`. Either way
security degrades **closed**, never silent-allow — the documented off-AGNOS
posture, made real (see [ADR-0001](../adr/0001-os-agnostic-agnos-primary.md) and
[ADR-0006](../adr/0006-m4-tool-spine-daimon-bote-tron.md)).

## Source layout

- `src/main.cyr` — entry point; includes the modules and runs the loop.
- `src/repl.cyr` — the read → dispatch → iterate loop.
- `src/commands.cyr` — input classification + command handlers (the pure
  `classify_input` / `token_is` / `arg_after` helpers are unit-tested).
- `src/config.cyr` — runtime config (seam URLs, toggles) from the two layers of
  [ADR-0019](../adr/0019-layered-config-global-base-local-override.md): `~/.thoth/config.cyml` (the global base)
  merged per key with the nearest `.thoth/config.cyml` walking up from CWD (the local override; a legacy
  `./thoth.cyml` acts as the local layer); the `_cfg_known_key` table flags unrecognised keys, and the
  [ADR-0021](../adr/0021-authority-keys-are-global-only.md) authority keys a local layer tried to set are named.
  Also resolves the `.thoth/` home the memory + checkpoint stores hang off (walk up, then `~/.thoth`).
- `src/seams.cyr` — the capability-seam registry (the seven spine seams + status), and the one sentence for why no gateway is in use.
- `src/term.cyr` — the portable terminal-CONTROL floor (0.44.3): the ONE route from thoth source to darshana's Linux/AGNOS-gated termios / winsize / signalfd half, and since 0.55.2 the only way to fd 1 (`fd1_write`), with AGNOS's key decoder and its console's glyph table ([note 006](../architecture/006-the-agnos-console-is-not-a-terminal.md)), and the hold on SIGINT, SIGTERM and SIGHUP that every surface takes at its start (`term_sigint_hold`, `term_end_hold`). On a target without it (macOS, Windows) every entry point answers honestly, so thoth takes the line tier instead of failing to link. **Add new terminal-control calls here, never a raw `tty_*` in thoth source.**
- `src/session.cyr` — session state + the avatara persona overlay, and the **keyed multi-conversation store** (`_conv_store` + the `conv_*` API) that backs `/conversations`/`/new`/`/switch`, with `THOTH-SESSION-2` persistence carrying each reply's model / cited sources / tool calls / reasoning (0.48.0), and the thinking of its tool rounds for a model whose provider wants it back (0.63.1).
- `src/hoosh.cyr` — the hoosh seam client (chat completions, streaming, `/models`, the provider-health table from `GET /v1/health/providers`).
- `src/daimon.cyr` — the daimon seam client (MCP tool list + call).
- `src/agent.cyr` — the model-driven agentic tool-calling loop.
- `src/context.cyr` — what a request carries of the conversation and what it leaves out: finished turns' tool work, the model's thinking where its provider wants it back, the model's window, and the order in which old thinking, results, calls and messages make room ([ADR-0025](../adr/0025-a-turns-work-stays-in-the-conversation.md)), and what goes beside a question, so that the front of a request holds still ([note 007](../architecture/007-a-request-only-grows-at-its-end.md)). Also which refusal is asked again, and with what. `agent.cyr` decides when.
- `src/gate.cyr` — the t-ron authorization choke point (and fail-closed confirm).
- `src/log.cyr` — structured driver-event logging (`[log]`, off by default).
- `src/exec.cyr` — the local shell escape for `/run` (portable `process.cyr`) and the timed, captured `/bin/sh -c` behind `shell`, `[hooks]`, `[verify]` and the TUI's `/run`; its wait loop calls the surface's **wait poll** (0.52.0 — `tui_wait_poll` / the window's `_gwait_poll`), which keeps the front end alive and stops the command when the operator asks. Since 0.60.0 it also starts, reads, waits for and stops background jobs.
- `src/jobs.cyr` — the background jobs' table (0.60.0): memory only, so the status bar can count them on a surface that has no `exec.cyr`.
- `src/roundlog.cyr` — the session-local agentic tool-round trace `/audit` surfaces (0.7.0).
- `src/diff.cyr` — the bounded LCS line-diff + colored renderer behind `/write`, `/git <path>` and `/diff`, and the hunks a write shows before its question (shares its highlighter with `/read`).
- `src/preview.cyr` — the change a write would make, held while it is asked about (0.61.0, [ADR-0028](../adr/0028-a-change-is-seen-before-it-is-approved.md)): memory only, so the window, which has no `diff.cyr`, draws it too.
- `src/mdhl.cyr` — the markdown + fenced-code syntax highlighter for the reply feed and `/read`.
- `src/ui.cyr` — the presentation surface: tier detection + the semantic color-role API (M7).
- `src/surface.cyr` — the tier-agnostic status **view-model** (facts-not-bytes) the line/TUI/GUI renderers share.
- `src/greet.cyr` — the startup greeting's view-model + layout (0.45.3): the ibis splash beside the framed status
  box — owned (role, text) spans, the widest art that fits the grid, word-wrapped rows — painted by the TUI and the GUI.
- `src/splash.cyr` — the ibis as ASCII density art at 32/40/48/56 columns, **generated** from `thoth_v1.tiff` by
  `scripts/gen-splash.sh` (ImageMagick + awk; re-run when the TIFF changes — never edit by hand).
- `src/feed.cyr` — the self-managed T2 feed ring + the escape-aware clip / soft-wrap (M7).
- `src/ftree.cyr` — the togglable file-tree pane: geometry + flattened-tree model (M7).
- `src/intr.cyr` — the turn-interrupt substrate (Esc-abort), decoupled from the TUI: the turn's level flag and (0.52.0) the stop generation `intr_seq` a running command's wait compares — an edge, so a stop left over from an earlier turn never kills a later command. Since 0.60.0 a front end's hook reads every key typed during a line through it ([note 008](../architecture/008-a-turns-waits-read-the-keys.md)).
- `src/steer.cyr` — what the operator types while a turn runs (0.60.0, ADR-0027): the queue, the run of words a turn takes between rounds, what runs after it, and the record the window draws them from.
- `src/acp.cyr` — `thoth acp`, the Agent Client Protocol surface (0.56.0, ADR-0024): JSON-RPC on stdio over the existing turn, with permissions routed to the editor, the model and persona chosen there kept per session (0.62.4), and what a session holds and has cost reported (0.62.5).
- `src/netwait.cyr` — a network call that leaves the surface alive (0.54.0, ADR-0023): while the TUI or the window is up, every sandhi verb runs on a worker, stream events come back to the main thread one at a time, and a stop walks away from a call it cannot cancel. With no surface it is the plain call. Since 0.54.4 a stream's `[hoosh].timeout_ms` counts frames on every path, so a gateway's keep-alive comments do not hold a stalled provider.
- `src/tui.cyr` — the T2 alt-screen front-end: status bar, composer, palette, painter (M7).
- `src/gui/` — the sovereign T3 desktop GUI (`thoth gui`): the draw-command IR (`gdraw`) + kashi CPU rasterizer
  (`graster`) + view-builders (`gstatus`/`gtree`/`gtool`/`gfeed`/`gmem`/`gconv`) + the window seam and its Wayland backend
  (`gwindow`) + the setu backend, AGNOS's (`gsetu`, 0.63.0, [ADR-0030](../adr/0030-the-window-has-two-backends.md)) + present loop (`gpresent`) + evdev input (`ginput`). Renders the same view-models as the line/TUI
  tiers, plus tool-call cards + colored diff cards, a per-turn memory/grounding strip (`gmem`), and a Ctrl+K (or F3)
  conversation sidebar (`gconv`) over the `conv_*` store. Since 0.49.0 the window takes the mouse: a click on a
  sidebar row switches the conversation, on a tree row selects it (a second click acts as Enter), on the feed or
  composer focuses the composer; the wheel scrolls the feed three lines a notch and a touchpad one-to-one (0.52.1: the
  axis source, read at the pointer frame) (`gframe_hit` resolves a point by the rectangles the frame was drawn with;
  `gwindow.cyr` binds `wl_pointer` and draws its own arrow cursor). A resumed reply's tool
  calls and cited sources draw as a summary card / row from the message's persisted record.
- `src/inhist.cyr` — the composer input-history recall ring + opt-in persistence (0.11.x).
- `src/oneshot.cyr` — the one-shot / argv front-door (`thoth 'task'`, `--json`, `-o`, `--completion`, `--tier`).
- `src/memory.cyr` — the memory seam: consumes **mneme** via daimon when hosted (`/remember`, semantic recall, citations, grounding, `/notes`), degrading to the local `.thoth/memory/` reader otherwise.
- `src/memlog.cyr` — the per-turn ring of recalled-source titles + grounding verdict (feeds the GUI `gmem` strip, 0.32.5).
- `src/mention.cyr` — `@file` mention expansion (appends a file's contents to the message).
- `src/project.cyr` — the default-on jailed `read_file` / `list_dir` tools the agent uses to see the project, and (0.50.0) the project-map hint every turn carries as a user message (`[project].map`). A relative path goes through `fs_path` before the filesystem sees it, because an AGNOS before 1.57.18 has no cwd ([note 005](../architecture/005-a-relative-path-is-not-the-kernels-to-resolve.md)).
- `src/edit.cyr` — the opt-in, jailed, `thoth_edit`-gated model `edit` / `create_file` write tools (ADR-0017).
- `src/editlog.cyr` — the session ring of each edit's diff (keyed by turn/round/call), for the GUI diff cards.
- `src/git.cyr` — the git producer (`/state` row, `/git`, status-bar branch) — consumes sit.
- `src/shell.cyr` — the opt-in, t-ron-gated model-invokable `shell` tool (off by default), its `timeout` and `background`, and `shell_job`.
- `src/mpick.cyr` — the Ctrl-P model-picker palette (0.47.0: rows join the catalog's `owned_by` to hoosh's provider-health table).
- `src/fsearch.cyr` — in-feed search.
- `src/search.cyr` — the jailed `search` tool: a regular expression that also matches its own text, path globs, and sit's ignore rules. A line is given to the regular-expression engine only when it holds text every match must (`_search_musts`), because the engine is fifteen times slower than looking for text.
- `src/checkpoint.cyr` — the file-snapshot store behind `/rewind` (a pre-edit copy per model write, 0.40.0), each copy kept with the project it was taken in (0.62.2).
- `src/ask.cyr` — the `ask_user` tool ([ADR-0020](../adr/0020-ask-user-the-tool-that-runs-toward-the-operator.md)): the model asks YOU a question mid-turn and blocks for the answer. Off by default (`[ask].enabled`).
- `src/gui/gask.cyr` — the T3 question modal (view-builder + key fold; the blocking poll loop is in `gpresent`).
- `src/gui/gcmd.cyr` — slash-command output cards (0.46.0): the window routes a slash line through the command
  hub under the feed ring's capture and draws what it printed where it was issued — in the conversation it was
  issued in (0.52.1).
- `src/subagent.cyr` — `delegate(task)`: a scoped child *context*, off by default ([ADR-0018](../adr/0018-subagent-delegation-scoped-child-context.md)).
- `src/budget.cyr` — `[budget]` spend enforcement (0.44.3): session token / cost ceilings checked before every turn and between agentic rounds, delegated children billed to the same tally — and an announcement, on every surface, when some replies or all of them come with no usage, because a ceiling nothing measures is not a bound.
- `src/mcpres.cyr` — MCP resources + prompts (`/resources`, `/resource`, `/prompts`) via daimon.
- `src/hooks.cyr` — operator lifecycle hooks (`[hooks]`); `pre_tool` can BLOCK a tool call.
- `src/toolpin.cyr` — trust-on-first-use SHA-256 pinning of tool definitions (the rug-pull defence, `[toolpin]`); since 0.51.0 the pins are durable across runs in a 0600 store at `[toolpin].file` (default `~/.thoth/toolpins`, a global-only authority key — [ADR-0022](../adr/0022-tool-pins-are-durable-defended-without-a-secret.md)): `/tools` marks each row `pinned` / `WITHHELD` and names the store, `/tools trust` accepts changed definitions and rewrites it, `/state` and the greeting box carry a pins row. Since 0.54.4 it compares its digest with daimon's on every probe and takes daimon's pin where it holds none, with a local pin winning.
- `src/guard.cyr` — the injection-heuristic envelope over untrusted prose (`[guard]`).
- `src/redact.cyr` — secret/PII redaction of tool results (`[redact]`, on by default).
- `src/verify.cyr` — the `[verify].command` gate: the build or tests, once a round, after its last write.
- `src/events.cyr` — the `--events` NDJSON stream (turn/tool brackets for a driving program).
- `src/reasonlog.cyr` — the reasoning capture seam behind the Ctrl+R "thinking" fold (0.48.0: the reasoning lives on the assistant message in `session.cyr` and resumes with it; this file is only `reasonlog_record`, the call the reply-finalize sites make — the `/state` count reads `session_history_reason_count` off the store).
- `src/mdmodel.cyr` — the shared structural-markdown model (facts-not-bytes) the line/TUI/GUI renderers classify with.
- `src/util.cyr` — the output-capture sink (`OUT_FD1`/`OUT_RING`/`OUT_NULL`) + `read_line` / `emit` / helpers.
- `src/version.cyr` — the single runtime version string (generated from `VERSION`).
- `src/vendor/` — committed spine dist bundles (bote-core, libro, t-ron, avatara) plus the vendored vyakarana
  tokenizer (syntax highlighting), darshana TTY substrate (the T2 TUI), kashi font rasterizer (the T3 GUI),
  anuenue (the HSV phase model behind `/theme rainbow`), agnosai-guard (the secret/PII scanner + redactor behind
  `[redact]`), and sankoch (zlib) + sit-read (git read profile) behind the git producer — eleven bundles, each
  version-pinned by `tests/cases/vendor.cyr`.
- `tests/` — the curated suites `tests/thoth_{core,agent,tui,gui,render}.tcyr` (thin drivers; `tui` split out at
  0.44.0 and `agent` at 0.44.2 for the preprocessor ceiling) over the topical bodies in `tests/cases/*.cyr` (core,
  agent, tui, gui, render, greet, vendor + the shared `testutil.cyr`); `src/test.cyr` is the `cyrius test`
  driver. (The old single `tests/thoth.tcyr` was split in 0.30.9.)

## Adding a command

1. Add a `CMD_*` to the `enum Cmd` in `src/commands.cyr`.
2. Recognize it in `classify_input` (add a `token_is` line).
3. Write a `cmd_*` handler and wire it into `_dispatch_d` in `src/commands.cyr` (`dispatch` is the wrapper).
   Add the name to the TUI slash palette (`_slash_name` + bump `SLASH_N` in `src/tui.cyr`) and a `_help_line`
   to `cmd_help`.
4. Add assertions to `tests/cases/core.cyr` (cover `classify_input` + any pure helper), wired via `tests/thoth_core.tcyr`.
5. `cyrius test`, then `cyrius build`.

A capability that belongs to a spine domain (inference, MCP, authorization,
orchestration, personality) is **not** implemented here — it binds to the
owning crate through a seam. See
[architecture note 001](../architecture/001-consumer-only-no-domain-logic.md).
