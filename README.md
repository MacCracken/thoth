# thoth

A sovereign agentic coding TUI — written in [Cyrius](https://github.com/MacCracken/cyrius).

thoth is the user-facing front-end for the end-user dev workflow on AGNOS: an
interactive REPL/TUI driver that reads a task, plans, edits files, runs tools,
and iterates. Its signature move is being a **model-switching scribe** — it can
switch the backing model mid-session, routing a turn to a different LLM, tier,
or provider when that serves the work.

> **Status: 0.63.0 (pre-1.0).** The full AGNOS spine is wired, the agentic loop closes, and thoth reads *and
> writes* code. **It also runs on AGNOS** — the `--agnos` ELF loads and executes in ring 3 on the real kernel
> (`./scripts/agnos-run.sh`). Real and usable daily; SemVer `0.x` while the surface still moves.

**The loop.** A free-text turn drives a **model-driven agentic loop**: thoth advertises **daimon**'s MCP tools to
**hoosh**, the backing model calls them, thoth executes each through daimon (speaking **bote**, the vendored MCP
protocol) under **t-ron** authorization — deny is final, and no policy means a fail-closed confirm — looping results
back until the model answers. Streaming (SSE), with parallel tool calls.

**The signature move.** Switch the backing model mid-session through hoosh (`/model`, `/models`, or the Ctrl-P
picker). The list is what each provider serves right now: hoosh 2.8.0 asks the providers live, so a model released
tomorrow appears without a release. Each row shows the health of the routes that would serve it, and its rate —
yours from `[pricing]`, else the gateway's, marked `(hoosh)`. The **persona** is sourced from **avatara** and switches mid-session too (`/persona`), with a
trait-derived **role** axis (`/role`).

**Three surfaces, one view-model** — each degrading **closed**:

- **Rich TUI** (the default on a capable terminal; `--tier=simple|rich|auto`) — amber palette, syntax-highlighted
  diffs + fenced code, structural markdown incl. **tables**, a soft-wrapping feed, a word-wrapping composer, a
  file-tree pane (Ctrl-B), feed search (Ctrl-F), themes (`/theme dark|light|rainbow`), a reasoning-effort control,
  and a live repo/branch + spine-health + token/cost status bar under the input.
- **Editor integration** (`thoth acp`) — an [Agent Client Protocol](https://agentclientprotocol.com) agent over stdio, so an editor drives the same turn, gate and budget the TUI does. The model and the persona are chosen in the editor, per session, and the editor is told how full each session's context is and what it has cost. With `[session].file`, the editor can list and reopen its sessions after a restart, and they share the store with your terminal conversations. See [the guide](docs/guides/acp.md).
- **Native desktop GUI** (`thoth gui`) — thoth's OWN sovereign Cyrius window (draw-command IR → kashi CPU rasterizer → a shared
  buffer), on Wayland on Linux and on AGNOS's own desktop, aethersafha, through [cylander](https://github.com/MacCracken/cylander): the same status strip,
  structural-markdown replies, a per-turn thinking fold, tool-call + colored diff cards, and a conversation sidebar (Ctrl+K, F3, or a
  click — the window takes the mouse since 0.49.0: click-to-switch, click-to-focus, wheel scroll).
- **Shell citizen** — a one-shot/argv front door (`thoth 'task'`, `git diff | thoth 'review'`), `--json` for jq/CI,
  `--events` for NDJSON, `-o`/`--out` tee, completion (`--completion bash|zsh`) — on a byte-identical plain line-mode
  floor when piped/CI. In a session, `[alias]` macros and the `/dry` request preview.

**Reads and writes the project it's launched in.** Default-on jailed `read_file` (any part of a file, by line) / `list_dir` / `search`
(regular expressions and path globs, over what `.gitignore` does not leave out) plus `@file` mentions (`/allow` widens the jail); **opt-in** jailed `edit` /
`create_file` / `shell` tools (each t-ron-gated, off by default) so the model can change code, not just read
it; a git producer (`/git`, and `/diff` for the whole tree against HEAD); `web_fetch` / `web_search` via daimon + bote. Every model write is shown
before it is approved, on each surface that asks, and written only if the file is still what was shown ([ADR-0028](docs/adr/0028-a-change-is-seen-before-it-is-approved.md)). Each is snapshotted
first — **`/rewind`** undoes a turn's file changes and leaves alone any file you have changed since, and a write that cannot be snapshotted is refused rather
than performed.

**Remembers what it did.** A turn's tool calls and their results stay with its reply, so "now the second one" reaches a model that has
read the files, after a restart or a switch of model too. thoth asks hoosh how much the model holds and fits each request to it: the oldest
results make way first, and `/context` shows what is carried ([ADR-0025](docs/adr/0025-a-turns-work-stays-in-the-conversation.md)).
Each request is the last one with something added to its end, so a provider's prompt cache has read most of it already, at a tenth of the price or
less. thoth asks for it where it has to be asked for, and `/context` shows the share ([ADR-0026](docs/adr/0026-a-request-is-the-last-one-with-something-added.md)).

**Can be steered while it works.** Keep typing during a turn: Enter queues the line, and the model reads it before its next step, after the
results it is waiting on. Esc or Ctrl-C stops the turn on every surface, the line REPL included, and hands the queue back. A command can ask for
more time, or run in the background as a job the model reads later (`shell_job`, `/jobs`): a dev server, a watcher, a long build
([ADR-0027](docs/adr/0027-a-running-turn-is-within-reach.md)).

**Delegates its own busywork.** The opt-in **`delegate`** tool (`[subagent]`) hands a self-contained sub-task
to a **scoped child agent**: the same tools and the same policy, but its own empty context, returning one
short answer. Locating a symbol in an unfamiliar tree is the most expensive thing a coding agent does, and
this is how that cost stops landing in your conversation. Depth-capped at 1, and the child's tool calls run
through the *same* gate, hook, jail and audit chain as the parent's — there is exactly one dispatch path
([ADR-0018](docs/adr/0018-subagent-delegation-scoped-child-context.md)).

**Ask-me-back.** With `[ask].enabled`, the model can stop mid-turn and ask you a question — suggested
answers plus a free-text field — on the TUI, the desktop GUI, the line REPL, or as a form in an editor
that renders them; one-shot degrades honestly rather than blocking ([ADR-0020](docs/adr/0020-ask-user-the-tool-that-runs-toward-the-operator.md)).

**Security you can point at.** A t-ron-gated tool spine with a fail-closed confirm when no policy is loaded;
**`[redact]`** strips secrets from tool results before they reach the feed, the transcript or the next
request; **`[guard]`** marks untrusted prose (file reads, recalled notes, MCP resources) as data rather than
instructions; **`[hooks]`** gives the operator a blocking `pre_tool` deny a prompt cannot argue with;
**`[toolpin]`** pins every MCP tool definition on first sight and *withholds* one whose definition changes
underneath you (CVE-2025-54136) — across runs since 0.51.0, from a store under `~/.thoth` that is refused
whole if it does not verify (what it cannot catch, a same-uid editor, is said plainly), and with no pin of its own thoth takes daimon's; **`[verify]`** runs your project's own check after each round of model writes and feeds
the result back. `/audit` surfaces the hash-linked libro chain of every gated action and `/audit export`
writes it out. The honest half: the shell glob filter is a pre-filter, not a sandbox, and the project jail is
a boundary, not a sandbox — thoth says so where it matters.

**Speaks MCP's three nouns.** Not just tools: **`/resources`** lists what a server publishes and
**`/resource <uri>`** pulls one into the conversation (redacted and guard-wrapped like any tool result), and
server-published **prompts become slash commands** — a server offering `deploy(env)` gives you
`/deploy staging`. Built-ins and your own `[alias]` entries always win over a server's name.

**Keeps the thread.** Named **multi-conversation management** (`/new`, `/switch`, `/rename`, `/delete`, `/search`),
persisted across restarts with each reply's model, cited sources, and tool calls; `/save` exports (markdown, JSON,
plain); honest history-overflow accounting with optional summarize-on-overflow; and a **memory seam** consuming
**mneme** (the AGNOS memory/RAG domain) when daimon hosts it — `/remember` writes notes, each turn recalls the
relevant ones (semantic `mneme_search`, sources cited `[N]`, green/amber/red grounding), `/notes` browses the vault
— degrading to a local `.thoth/memory/` file otherwise.

Config is **two layers** ([ADR-0019](docs/adr/0019-layered-config-global-base-local-override.md)):
`~/.thoth/config.cyml` is the global base and the nearest `.thoth/config.cyml` overrides it **per key**.
Memory layers the same way. What grants the model authority, bounds its spend or guards the session
(`[shell].allow`, `[project].read_roots`, `[budget]`, `[pricing]`, `[hoosh].reasoning` / `max_tokens`, `[guard]`,
`[redact]`, `[subagent]`) the local layer may only *tighten*, while `[shell].deny` unions and the authority keys are
global-only ([ADR-0021](docs/adr/0021-authority-keys-are-global-only.md)) — authority never accumulates from the
less-trusted side. Multi-target (re-measured at 0.63.0 on the 6.7.24 pin, a real turn, the hostile pass, the TUI and the window on AGNOS included): x86_64 Linux ships;
aarch64 Linux builds, all five test suites and the window verified under `qemu-aarch64`; **AGNOS builds *and runs*** — the cross-built ELF loads and executes in ring 3 on
the real kernel under QEMU (`./scripts/agnos-run.sh`), with the rich TUI on the console over agnsh (`--tui`) and the window on the aethersafha desktop (`--gui`); **macOS builds and runs** on Apple Silicon at the line tier
(no BSD termios peer yet, so no rich TUI, and no window), with its full test suite passing natively; Windows is staged on POSIX-only paths in two vendored bundles (t-ron's signal half and parts of sit), none of which thoth
calls — blocked entirely outside thoth's own source. See
[`docs/development/state.md`](docs/development/state.md) and
[`docs/development/roadmap.md`](docs/development/roadmap.md) for the live picture.

## What thoth is

thoth is a **driver**, not a domain. It owns no inference, no protocol, no
security policy, no personality of its own — it drives the AGNOS capability
spine and wraps it in an interactive coding-agent experience. The name is from
the Egyptian Thoth, god of writing, scribes, and wisdom.

Backronym: **T**hinks, **H**andles, **O**rchestrates, **T**ransforms, **H**eals
(code).

## Why use it

- **A model-switching scribe** — route the current turn to a different model,
  tier, or provider mid-session, without leaving the loop.
- **A front-end that owns nothing it shouldn't** — every heavy domain lives in
  a dedicated AGNOS crate that thoth consumes, so there's one implementation of
  each, not a fork buried in a TUI.
- **Everywhere capable, AGNOS canonical** — runs across operating systems,
  first-class on AGNOS (see the stance below).

## Place in the AGNOS stack

thoth is the user-facing coding-agent driver. It owns no domain logic of its
own; it **consumes** the AGNOS spine and is distinct from each part as the
thing that drives them:

| Dependency | Domain it owns |
| ---------- | -------------- |
| **hoosh**  | LLM inference gateway — model routing and mid-session switching |
| **daimon** | agent orchestration, MCP tool execution, host registry |
| **bote**   | the MCP protocol |
| **t-ron**  | MCP per-tool authorization |
| **avatara**| personality / archetype overlay (the Thoth / Librarian persona) |
| **mneme**  | persistent memory / project notes (reached *through* daimon's host registry) |
| **sit**    | version control — branch / status / diff over git and `.sit` repos |
| **agnosai**| the injection heuristics behind `[guard]` and the secret patterns behind `[redact]` (its `[lib.guard]` profile) |

When AGNOS owns a domain, thoth consumes it and never reimplements it. The
"Thoth" archetype pulled from avatara is the personality overlay for
thoth-the-tool — name, archetype, and function aligned on purpose.

**All seven seams are wired.** hoosh and daimon are consumed as
running HTTP services — they ship no linkable crate — reached over the stdlib
`sandhi` transport and configured via `.thoth/config.cyml` (`[hoosh].url`,
`[daimon].url`); **mneme**, the memory seam, is reached *through* daimon's host
registry rather than directly, which is why it binds only once daimon hosts it.
bote, t-ron, avatara and sit's read profile bind **in-process** as vendored dist
bundles (`src/vendor/`): bote is the MCP protocol, t-ron authorizes every gated
action (binding when `[tron].policy` loads, else a fail-closed confirm), avatara
supplies the persona, and sit reads the working repo. Any seam left unconfigured
degrades honestly — `/seams` shows the live ladder, all seven rows.

## OS-agnostic in reach, AGNOS-sovereign in spine

thoth is OS-agnostic at the substrate layer and AGNOS-sovereign at the
capability layer — the two never collide because they govern different layers.

- **The floor is portable.** Below thoth sit syscalls, allocation, argv,
  process spawn, and terminal I/O. The Cyrius toolchain already fans this out
  across one shared codebase to multiple targets behind one stable interface,
  so cross-OS reach is a posture thoth ratifies, not infrastructure it invents.
- **The spine is sovereign.** Above thoth sits the capability spine
  (hoosh/daimon/bote/t-ron/avatara). thoth owns its place in the stack
  precisely **by consuming** that spine rather than reimplementing any part of
  it.

**AGNOS is the primary, fully-realized home** — not because other operating
systems are second-class by neglect, but because on AGNOS the whole spine is
native, co-resident, and sandboxed end to end. Off AGNOS, thoth runs the *same*
sovereign spine reached as a client over a portable transport, capability-gated:
where an AGNOS service is unreachable, the matching feature degrades honestly,
announced to the user, never faked and never re-implemented. Security in
particular degrades **closed** — an absent t-ron means a conservative built-in
deny/prompt, never a silent allow.

The bright line: **port the floor; never fork the spine.** See
[`docs/adr/`](docs/adr/) for the decision that fixes this posture.

## Build / Quick Start

```sh
cyrius deps                              # resolve stdlib deps
cyrius build src/main.cyr build/thoth    # compile (x86_64 Linux)
cyrius test                              # run [build].test + tests/*.tcyr
./build/thoth                            # start the interactive TUI / REPL
```

thoth is also a non-interactive shell citizen — run one task and exit, so it
composes in pipes and scripts:

```sh
thoth 'review this diff'                 # run one task, print the answer, exit
git diff | thoth 'review this'           # piped stdin is appended to the task
thoth --json 'summarize' | jq .response  # one JSON object per turn (for jq/CI)
thoth --events 'refactor this'           # NDJSON events AS the turn runs (watch tool use live)
thoth -o out.md 'draft a README'         # tee the answer to a file as well as stdout
source <(thoth --completion bash)        # tab-complete thoth's flags (bash or zsh)
thoth --help                             # the full one-shot reference
```

For multi-target builds use the driver — `./scripts/build.sh [linux|macos|win|aarch64|agnos|all]`
(x86_64 Linux ships; aarch64 builds; agnos builds and runs; macos builds and runs at the line tier; win gates
closed on the floor — warns and ships no binary — see the Targets matrix in
[`docs/development/state.md`](docs/development/state.md); the multi-target decision itself is
[ADR-0008](docs/adr/0008-multi-target-builds.md)). The `macos` lane only runs on a Mac host: cyrius emits
Mach-O natively there rather than cross-compiling.

The toolchain version is pinned in `cyrius.cyml` (`[package].cyrius`) — that
pin is the source of truth; don't hardcode it elsewhere.

## Documentation


- [`docs/adr/`](docs/adr/) — Architecture Decision Records (*why X over Y?*)
- [`docs/architecture/`](docs/architecture/) — non-obvious invariants about the code
- [`docs/guides/`](docs/guides/) — task-oriented how-tos
- [`docs/examples/`](docs/examples/) — usage cheat-sheet (configs + command recipes, not runnable programs)
- [`docs/development/state.md`](docs/development/state.md) — live state snapshot
- [`docs/development/roadmap.md`](docs/development/roadmap.md) — milestones through v1.0 (forward-facing only)
- [`docs/development/gap-review.md`](docs/development/gap-review.md) — candidate gaps thoth has *not* committed to
- [`docs/doc-health.md`](docs/doc-health.md) — the doc-currency ledger

**The design asset at the repo root**, named here so it does not read as scratch: `thoth_v1.tiff` is the
project emblem — a line-art ibis with the lunar disc, papyrus and uraeus — and the source
`scripts/gen-splash.sh` renders into the generated `src/splash.cyr` startup ibis.

## License

GPL-3.0-only.
