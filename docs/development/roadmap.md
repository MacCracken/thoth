# thoth — Roadmap

> **Forward-facing only.** This file is the road *ahead*: the blocking gates to v1.0,
> the work that is scheduled against a version, and the known limitations thoth carries
> but has not yet fixed. Nothing that has shipped is narrated here.
>
> - **Shipped history** → [`../../CHANGELOG.md`](../../CHANGELOG.md)
> - **Live state snapshot** (version, surface area, consumers, dep gaps) → [`state.md`](state.md)
> - **Gaps that are NOT on this roadmap** → [`gap-review.md`](gap-review.md)
>
> **This file supersedes the gap review.** Anything scheduled or declared here is thoth's
> plan and is deliberately absent from `gap-review.md`, which carries only the candidate
> gaps that have *not* been committed to. If an item appears in both, this one wins.
>
> **Where we are:** [`state.md`](state.md) has the version and what is in it. The three open
> v1.0 gates below are the blocking work; everything else here is non-gating.

## Framing (read first)

thoth is **OS-agnostic at the substrate layer and AGNOS-sovereign at the
capability layer**. The two never collide because they govern different
layers:

- **The floor — portable.** Syscalls, allocation, argv, process spawn,
  terminal I/O. The vendored Cyrius stdlib already fans this out across
  one shared codebase to multiple targets behind one stable interface
  (`syscalls_x86_64_agnos` / `syscalls_x86_64_linux` /
  `syscalls_aarch64_linux` / `syscalls_macos` / `syscalls_windows`, plus
  matching `alloc_` / `args_` / `process_` variants). thoth writes
  against the portable interface and picks the target at build time —
  never against a per-OS file.
- **The spine — sovereign.** Model routing and mid-session switching
  (hoosh), agent orchestration + MCP tool execution + the host registry
  (daimon), the MCP protocol (bote), per-tool authorization (t-ron), and
  the Thoth/Librarian archetype overlay (avatara). thoth owns **no**
  domain logic of its own; it consumes this spine and never reimplements
  any part of it.

The bright line: **port the floor; never fork the spine.** thoth may
abstract the OS beneath it, but it must never re-create above it anything
AGNOS already owns. AGNOS is the primary, fully-realized home (native,
co-resident, sandboxed end to end); other operating systems run the
**same** spine reached as a client over a portable transport,
capability-gated. The posture: **everywhere capable, AGNOS canonical** —
portability owns the floor (it always runs), AGNOS owns the ceiling (it
runs best), and the gap between them is an explicit, documented contract.

See [ADR-0001](../adr/0001-os-agnostic-agnos-primary.md) for the full reasoning, [ADR-0002](../adr/0002-consume-the-agnos-stack.md) for the consume-the-stack mandate, and [architecture note 001](../architecture/001-consumer-only-no-domain-logic.md) for the invariant.

## Path to v1.0 — the blocking gates

v1.0 is an **AGNOS gate**, and it is met under QEMU: a consumer is green on AGNOS end to end, where the whole spine is native, through
`scripts/agnos-run.sh`, `--turn` and `--tui`. Every release re-runs them. The bare run shells out to AGNOS's own `basestack-run-smoke.sh`
and derives the expected string from `VERSION`, so it cannot pass on a stale binary. Everything thoth owns is shipping.

Two gates remain, both process gates, in dependency order.

1. **Security review pass (process gate) — the external sign-off.** What remains is whatever "pass"
   means to someone who is not the author. Its reading list: the fail-closed posture and the t-ron
   choke point (the internal audits of record are [`../audit/2026-08-24-audit.md`](../audit/2026-08-24-audit.md),
   [`../audit/2026-11-05-audit.md`](../audit/2026-11-05-audit.md) and, on AGNOS,
   [`../audit/2026-11-06-agnos-hostile-pass.md`](../audit/2026-11-06-agnos-hostile-pass.md)),
   the parallel executor's concurrency, the GUI's authorization path — the `ask_user` modal answering
   `confirm` and the session grant it can record
   ([ADR-0020](../adr/0020-ask-user-the-tool-that-runs-toward-the-operator.md)) — the editor's route to the same
   `confirm` ([ADR-0024](../adr/0024-acp-is-a-surface-not-a-second-loop.md)), and the durable
   tool-pin store ([ADR-0022](../adr/0022-tool-pins-are-durable-defended-without-a-secret.md)). It closes
   the 0.x line, after the last arc, so the reviewer reads what ships. **Status: blocking · owner: TBD.**

2. **1.0 versioning scheme decided (deferred ADR).** thoth stays SemVer `0.x` through pre-1.0
   by design ([ADR-0004](../adr/0004-semver-pre-release.md)). Whether 1.0 adopts CalVer (the
   binary standard) or stays SemVer is deferred to a later ADR. **Status: deferred · owner:
   thoth · decide before the 1.0 tag.**

### v1.0 criteria checklist

- [ ] **Security review pass** — gate 1, the external sign-off
- [ ] **1.0 versioning scheme decided (SemVer vs CalVer)** — gate 2

## Versioning

thoth uses **SemVer `0.x`** through its pre-1.0 phase — see
[ADR-0004](../adr/0004-semver-pre-release.md). The 1.0 scheme is gate 2 above.

**Arc discipline:** a feature **arc** is ONE minor; the incremental cuts inside it are
**patches** (`X.Y.0` → `X.Y.1` → …). A new minor is for a genuinely new capability arc. When
unsure, patch.

**Batch discipline:**

- **Patches are repair batches.** Known defects, owed verifications, dep refreshes and polish are
  grouped into a numbered batch and shipped together as the next patch of the current minor. A
  batch is ordered by priority; the top of the next batch is the next thing to build. Nothing in
  a repair batch adds a capability.
- **Minors are feature arcs.** Each arc in the map below is one minor. A minor is never a sweep of small
  things — those are patches.
- **Upstream repairs re-vendor as their own patch** the release after the dependency ships, each
  with a line-anchored needle in `tests/cases/vendor.cyr` ([`../doc-health.md`](../doc-health.md)
  lesson 1: a documented residual is a claim with an expiry date — every waiting item below names
  the version it was last checked against, and a release re-checks them).

## The bar for daily use

The priority now is making thoth good enough at coding to be used for real work. Five steps, in order. The first two are enough to start on small jobs, 3 and 4 make a full day practical,
and 5 makes it pleasant. The gap numbers are [`gap-review.md`](gap-review.md)'s, which keeps the evidence. Steps 2 to 5 have no version yet.

1. **It does not lose or damage work.** The [repair batches](#repair-batches).
2. **It can handle real files** (gap 12). Line ranges past 64 KB, search by regular expression and path, and more than one replacement an edit.
3. **It remembers what it just did** (gap 11). Tool work carries over between turns, and old output is dropped before a turn runs out of room.
4. **It is affordable** (gap 10). Prompt caching in hoosh, and a request from thoth whose front does not change.
5. **It can be seen and steered** (gaps 13 and 14). The diff before the approval, and a message queued while it works.

**Met when** a week's work on one modest repository with good tests is done in thoth. Each time another harness is used instead, write down why: that list orders what comes next.

## Scheduled work

> **The order below is the plan.** Each minor is one arc and its cuts are patches. A pin is a place in the order, not a
> promise that a gate opens: when an arc's turn comes and its gate is still shut, the next open arc takes the number and the
> rest move up. Everything *identified* but not committed lives in [`gap-review.md`](gap-review.md).

| Version | Arc | Gate |
|---|---|---|
| 0.56.3–0.56.4 | [**Repair batches 21–22**](#repair-batches) | none |
| 0.56.x | [**F13 — ACP server mode**](#056x--f13-acp-server-mode): its remaining cuts, after the batches | none |
| 0.57.x | [**F8 — the AGNOS window**](#057x--f8-the-agnos-window) | a stable setu contract |
| 0.58.x | [**F9 — untrusted reads through the subagent context**](#058x--f9-untrusted-reads-through-the-subagent-context) | ruling: gap-review question 2 |
| 0.59.x | [**F11 — git write operations through sit**](#059x--f11-git-write-operations-through-sit) | ruling: question 3 |
| 0.60.x | [**F10 — image input**](#060x--f10-image-input) | hoosh's content parts |
| 0.61.x | [**F12 — OS-enforced sandboxing and network egress**](#061x--f12-os-enforced-sandboxing-and-network-egress) | ruling: question 1 |
| 0.62.x | [**F14 — OTLP export**](#062x--f14-otlp-export-of-the-audit-trail), then the v1.0 gates | none |

### Repair batches

From the 2026-12-20 review. **R** was reproduced on the binary against a scripted gateway; **S** was read in the source and not run.

**Batch 21 → 0.56.3 — results, input, the command line and the docs**

1. **An MCP result keeps only its first content block (S)** (`daimon_extract_text`).
2. **A large MCP registry pushes out thoth's own tools (S).** It fills the 32 KB list first, then `read_file`, `search`, `edit` and `shell` do not fit. Add the local tools first, and name what was left out.
3. **Typed characters outside ASCII are dropped in the TUI (R)** (`src/tui.cyr`). `café naïve` was sent as `caf nave`. Paste works.
4. **An unknown flag becomes part of the prompt (R).** `thoth --model other "fix it"` asks the default model to `--model other fix it`. `gui` and `acp` count only as the sole argument, so `thoth gui --logs f` is a task named "gui" (S).
5. `--events -o FILE` exits 0 when the write failed, and `--events` with no task opens the TUI over its own NDJSON (S).
6. The Delete key, `CSI 1~ 4~ 7~ 8~`, and Esc in find or the picker under kitty's protocol do nothing (S). The window's Esc closes it when no turn runs, so a stop pressed late loses the draft (S).
7. `/run` in the TUI keeps the head of a long output and loses the error at its end, a long alias argument is cut at 1 KB with no word, and `Yes` denies (S).
8. `/context` and the status bar measure the plain path's 32 KiB, not the agentic loop's budget (S).
9. **`dce = true` in `[build]`.** On cyrius 6.7.24 x86_64 goes from 5.26 MB to 2.76 MB, AGNOS from 5.26 to 2.75 and aarch64 from 6.46 to 5.96. The five suites passed that way on 6.7.18. Re-run the lanes with it.
10. `src/exec.cyr` starts a bare `cmd` on the Windows lane; the floor's `_win_sys_exe` names it by its full path.
11. **Docs against code:** the config example on when the loop runs, streaming usage and the budget, and alias refusals; `--help` and the examples on `finish_reason`, `reply_cut` and event order; README on the thinking fold
   (the window's only) and aliases in one-shot; `thoth gui` in getting-started; the completion scripts, which offer neither `gui` nor `acp`.

**Batch 22 → 0.56.4 — what AGNOS closed**

The kernel side is agnos 1.57.18 and the stdlib side cyrius 6.7.22, which the pin has now. cyrius tested its half against a scripted kernel, so thoth's runs may be its first on a real one.

1. `fs_path` becomes the identity where `sys_getcwd` answers, and stays as it is on an older kernel, where removing it would reopen the disk root to the jail. An ACP session's directory also moves with `sys_chdir`, for the commands it starts.
2. The console filter drops the rows the kernel now draws, and thoth opts its frames out of the serial mirror (`sys_console_mode`): agnos measured an 8.6 KB frame at about 220 ms with it and 35 ms without. Both asks are written up in [`issues/`](issues/).
3. The stall deadline should run there now (`fd_wait_ready`). Prove it, and correct the comments and `--help` text that say a file cannot be created 0600, that `fsync` takes the whole disk, and that no fd can be waited on.
4. `src/term.cyr`'s literal `syscall(97, 7, …)` is `sys_chan_winsz`, and `fd1_write`'s pacing may not be needed now that a full channel holds its writer.

### 0.56.x — F13: ACP server mode

`thoth acp` serves prompts, streaming, tool calls and permissions over stdio ([guide](../guides/acp.md), [ADR-0024](../adr/0024-acp-is-a-surface-not-a-second-loop.md)).
The rest of the arc, in the order an editor feels it. **Gate:** none.

- **`session/load`**, `list` and `resume`, with the history replayed as updates. thoth keeps conversations in memory and on disk under `/save`; a loadable one needs a stable id.
- **Diffs on an edit's tool call**: `{"type":"diff"}` content for `edit` and `create_file`, from the checkpoint thoth already takes for `/rewind`.
- **`available_commands_update`**: the slash commands that make sense in an editor.
- **`ask_user` through elicitation**, stable in v1 since July 2026.
- **Config options**: model and persona switching, which is thoth's signature, as `config_option_update`. ACP is retiring modes, so no `current_mode_update`.
- **`usage_update`**: context use and cost, from the tally the status bar has.
- **The editor's `fs/*` and `terminal/*`** last, if at all: the v2 preview (2026-11-20) removes them.
- **On AGNOS, a command's working directory**, with batch 22.

### 0.57.x — F8: the AGNOS window

The GUI's half of "AGNOS canonical", and the last part of thoth that runs only on Linux. Scope: the window seam behind a backend contract
(the wait, the buffer, keys, pointer, configure, close), and an AGNOS backend over **setu** — aethersafha's client protocol, consumed as
`setu/dist/setu.cyr`, never re-implemented. The pattern exists: puka's `src/platform/setu/window_setu.cyr` fills the same `win_*` contract
thoth's seam mirrors. Off Linux `thoth gui` refuses before any call (`gwl_win_backend_select`, the seam's one switch); an AGNOS backend slots
in there, with `gwl_win_wait` as its wait.

**Gate — re-read from the source against setu 0.9.1, aethersafha 0.18.2 and agnos 1.57.20, half met:**

- **The contract is not declared stable.** There is no protocol version on the wire (`SETU_HELLO` is defined but aethersafha's handshake
  refuses anything before `CREATE_SURFACE`), and aethersafha names wire work still to come: modifier state on key events, damage rectangles on
  present, a per-surface opt-in for pointer motion.
- **The channel can be waited on** from agnos 1.57.18: `epoll_wait` watches sockets and channels, and `fd_wait_ready` works there from cyrius 6.7.22, which the pin has.

What the backend must honour — aethersafha's written client contract
([`001-setu-client-contract.md`](https://github.com/MacCracken/aethersafha/blob/main/docs/architecture/001-setu-client-contract.md)):
`/bin/thoth gui` is a launcher row when `/bin/thoth` exists and `--spawn NAME` starts a registered app at boot, with `HOME` and `PWD` inherited;
bare F2/F3 are the client's but Ctrl chords stay the compositor's, so thoth's pane toggles need non-chord routes on AGNOS; the largest surface a
client may attach is 960×540 (a buffer slot is 2 MB without a GPU carve-out), so thoth's 960×600 default does not fit.

### 0.58.x — F9: untrusted reads through the subagent context

Route `@file` / `read_file` / `web_fetch` results through the subagent child context so retrieved text cannot instruct the main thread (gap 3).
The machinery exists, and it is the largest safety delta thoth can deliver alone. **Gate:** gap-review question 2: a model round per `@file`, and a
laundered summary is arguably a more persuasive injection vector than raw text. Ships opt-in (`[guard].isolate`) if at all.

### 0.59.x — F11: git write operations through sit

Stage, commit, branch and worktree from the agent, through sit's write surface behind `thoth_git_write` in t-ron (gap 7). It moves the read-only
boundary. **Gate:** gap-review question 3. It goes ahead of F10 because this ruling is its only gate.

### 0.60.x — F10: image input

A screenshot or an image path as a content part; the GUI can produce one from its own frame (gap 5), which few agents can do. **Gate:** hoosh must
translate content parts per provider (the waiting table). thoth never translates provider shapes itself.

### 0.61.x — F12: OS-enforced sandboxing and network egress

`shell` and `[verify]` confined through kavach (gap 1), the largest safety delta overall. **Gate:** gap-review question 1, which is smaller than it was. kavach's interpreter blocklist sits in `sandbox_exec`;
the confinement itself is an exported function, `confine_child_caps` in `[lib.confine]` (325 KB), and it needs no rootfs. agnosai has run host `sh` and `python` through it since 2.3.x
([its ADR 031](https://github.com/MacCracken/agnosai/blob/main/docs/adr/031-confine-the-process-and-python-tiers-in-agnosais-spawner.md)): the consumer forks, and the child calls it before it execs. The child gets NO_NEW_PRIVS, seccomp, a landlock
allow-list and no capabilities, and its network can be denied, which is gap 2 for `shell`. What is left to rule is which host paths a command may see: a toolchain lives under `$HOME`. Linux only: it exits, closed, on AGNOS.

### 0.62.x — F14: OTLP export of the audit trail

Emit the libro chain to a collector under the OpenTelemetry GenAI conventions (gap 4). They are still marked development, and have no attribute for who allowed an action. The first cut is one `traceparent` header a turn: hoosh joins it since 2.10.3 and exports OTLP itself. **Gate:** none; low priority for an interactive TUI.

**Then the v1.0 gates**, on this minor's last patches: a final P(-1) sweep, the external security review (gate 1) and the versioning ADR (gate 2).

### No slot yet

**Commands on AGNOS, through agnoshi.** `shell`, `[verify]` and the hooks do not run there because thoth looks for `/bin/sh`. AGNOS has a shell: agnoshi 2.2.0's `agnsh -c COMMAND` runs one command, keeps stdout for the program
and answers with its exit status. Without this thoth can edit on AGNOS and cannot build or test what it edited. In order:

1. **agnoshi: a literal-only `-c`.** It tries a command as written first, and reads what does not match as plain English. A command t-ron approved must never run as something else, so what does not match has to fail with 127.
2. **`[verify]` first.** The operator wrote the command, and one like `cyrius test` needs no operators. Not checked: whether cyrius runs natively on AGNOS.
3. **Then the hooks, then `shell`.** agnsh takes pipelines and `cmd > file`. It refuses `>>`, `<`, `2>`, `;`, `&&` and `$()`, which models write constantly, so the tool's description must say what works there.
4. **One side asks.** `-c` runs in agnsh's `auto` mode unless told otherwise, so thoth's gate is the only prompt, and it has to stand in front of `poweroff`, `reboot` and `halt`, which `-c` also runs.

The capture (`src/exec.cyr`) needs its AGNOS half: the output, the deadline and a stop. The kernel calls for it are in the floor (`lib/process_agnos.cyr`).

**Voice / mic** — mic → speech-to-text and read-back. The read-back half exists: hoosh 2.12.2 serves `POST /v1/audio/speech` and the stdlib's `vani` plays it. No AGNOS domain recognises speech yet. The **bhava** mood loop
no longer waits on a port: it is a candidate, gap 23 in [`gap-review.md`](gap-review.md).

**Evaluation** — one set of real coding tasks, each graded by tests the agent does not see, run in containers with the tokens counted at a relay in front of the provider. It answers two questions. Hold the model still
and it compares thoth with other harnesses: pass rate, cost, rounds, time and damage done. Hold thoth still and it compares models, the stack's own checkpoints against open ones when those arrive. The tasks stay out of every
training set, and no model is trained on another model's output. **It is already started:** the `testing` repository on `ecb`
has the runner, the store, paired statistics, regression gates, checkpoint lineage and arms for thoth, Claude Code, Codex and Pi. What it lacks for this is tasks that work on a whole repository, and thoth's events do not carry a tool
result's text, so its `lookup` and `chain` tasks cannot score thoth. Extend it; do not start another. A pilot of three tasks comes first, to check the grading and learn what a run costs. It is worth running once steps 1 and 2 of
[the bar for daily use](#the-bar-for-daily-use) are met: before that it would mostly measure known defects.

**Context for the chat arcs.** SecureYeoman's chat surface — its TUI *and* the chat pane of its web dashboard — is being handed to thoth: thoth's TUI + native T3 GUI
become the canonical AGNOS-family chat/coding front-end. The rule is the same as the rest of the spine — **CONSUME already-built AGNOS domains (mneme, bhava, an
audio/voice domain), never reinvent them.** SY's enterprise guardrail stack (t-ron is thoth's answer), multi-platform group-chat bridges, and the web-dashboard admin
stay **out of scope**. Data fields follow **omit-until-present** ([ADR-0010](../adr/0010-data-producer-honest-omit.md)).

### Waiting on upstream or the floor (repairs owned elsewhere — re-vendor as their own patch)

Each row carries the version it was last checked against, and every row was re-read on 2026-12-20. A release re-checks the list; a closed item becomes a
re-vendor patch with a line-anchored needle in `tests/cases/vendor.cyr`.

| Owner | What | Checked against | thoth's half |
|---|---|---|---|
| **hoosh** | multimodal content parts: `_build_anthropic_body_x` reads `content` as a string (`src/lib/provider.cyr:549`) and a plain `{role,content}` passes through verbatim, so an OpenAI-shaped `image_url` part is never translated to Anthropic `image` / Gemini `inline_data`; the per-model `vision` bit is there (the compiled table, and each live catalog entry's `capabilities.vision`) — the prerequisite for candidate F10 | hoosh **2.12.4** | none yet — thoth sends text only |
| **hoosh** | an OpenAI **Responses API** path: gpt-6-astra and gpt-6.1-sol take no function calling on Chat Completions (OpenAI serves their tools through `/v1/responses` only), and hoosh speaks Chat Completions — so an agentic thoth turn cannot drive them | hoosh **2.12.4** | none — pick another model for agentic turns; a plain turn (`[hoosh].tools = false`) works |
| **hoosh** | `reasoning_effort` on **Gemini and Ollama**: mapped to Anthropic thinking and forwarded to OpenAI-compatible reasoning models, but not to Gemini's `thinkingConfig` or Ollama's `think` | hoosh **2.12.4** | done — thoth sends `reasoning_effort`; the row lights up when hoosh maps it |
| **hoosh** | **prompt caching**: it never sends `cache_control`, so Anthropic caches nothing and every round pays full price for the whole prefix (gap 10). Its roadmap has the counting half only: `cache_creation_input_tokens` / `cache_read_input_tokens` and the cached-input rates | hoosh **2.12.4** | none — thoth prices from `[pricing]`, which has no cache rate either |
| **sit** | `_status_blob_differs` inflates every tracked blob, 84% of a probe in zlib; `.git/index` stat data would spare it. `sit_repo_close` returns nothing to the heap | sit **1.13.5** | done: the walk runs in a child, and sankoch 2.10.2 took it from 9.4 s to 1.9 s over 4,454 files |
| **puka** | no size on its child's terminal (its wrapper shipped in cyrius 6.7.22, and puka plans it for 0.8.6), and a line discipline a child cannot step out of, so Esc, the arrows and the Ctrl keys never reach a program. thoth takes a size to mean keys, so the two must land together: a sized, cooked puka would give a TUI with none of them | puka **0.7.3** | done: an unsized end keeps the line REPL, and `--tui` runs a real puka window |
| **mneme** | `mneme_create_note` answers "Failed to create note" for a title it already holds, so `/remember` of a fact already saved reads as a failed write | mneme **1.3.0** | the message is true: nothing new was written |
| **cyrius** | `scripts/install.sh`, which thoth's CI and Release run. A first install verifies no signature, and its sum sidecar can name another file (B-1); it compiles `programs/dlopen-helper.c` from the caller's working directory, and under root installs the result where setuid consumers trust it (B-2); it deletes real `bin` and `lib` directories under `CYRIUS_HOME` (B-3); its Starship snippet prints a repository's bytes raw (B-4); a broken install reports success (B-5); activation is not atomic (B-6); a fetch failure falls through to a clone, which 6.7.24 refuses where a verifier or the signed floor applies (B-7); a cut `curl \| sh` exits 0 (B-8); a reinstall can exit 1 (B-9); no network timeouts (B-10). Scripts and repros: [`../audit/2026-11-05-not-verified-pass.md`](../audit/2026-11-05-not-verified-pass.md) | cyrius **6.7.24** (B-1, B-5, B-6, B-8 and B-9 at 6.7.18) | done: `scripts/toolchain-install.sh` runs a checked installer on a checked tarball, and thoth selects no libssl, so B-2 does not reach it. Refresh `scripts/toolchain.sums` at a pin bump |
| **sakshi** | no mode parameter on its output file | sakshi **2.7.1** | `_log_open_safe` creates the file first |
| **bayan** | an unterminated array in a config swallows the lines after it | bayan **1.11.7** | none: that direction fails closed |
| **sit + bote profiles** | the sit `[lib.read]` carve (drops the `cmd_reset` duplicate and the `undefined function` warnings — `load_signing_seed`, `sign_commit_body`, `verify_commit_body` — every lane prints; expected output, not a regression) and a bote `[lib.jsonx]` micro-profile (233 fns → 7) — warning hygiene only | neither exists upstream: sit 1.13.5's `[lib.read]` still defines `cmd_reset` and leaves the three unresolved, all unreachable; bote 3.8.15 has `[lib]` and `[lib.core]` only | `sync-*.sh` re-vendor when they do |
| **darshana** | a BSD termios peer → the T2 TUI on macOS (`src/termios.cyr:80` keeps macOS out of scope; thoth's `term_raw` returns -1 there and the line tier is the degradation) | darshana **1.7.0** (vendored 1.7.0) | `src/term.cyr`'s macOS branch collapses into the forwarder when it lands |
| **t-ron / sit** | the Windows lane's blockers, every one in a vendored bundle and none reached by a thoth call: t-ron's `sighup_init` (`SIGHUP`, `SIG_BLOCK`, `SIG_SETMASK`), and POSIX-only paths sit 1.13.5 does not gate (`SYS_GETEUID`, `SYS_FCHMOD`, `SYS_GETCWD`, `O_CLOEXEC`, `O_NONBLOCK`, `sys_fstat`). Through sit 1.7.0 only t-ron's first two stood in the way, and a full PE linked with them defined | t-ron **2.2.5** · sit **1.13.5** | `scripts/build.sh` names them as `VENDOR_GAP`; `TTY_SIGMASK_WINCH` stays off every list as the tripwire. With those names defined a PE ran streaming and blocking turns, `read_file` and a `cmd.exe` capture with its deadline on Windows 11. Before anything ships on PE: a capture that carries an environment block (the PE capture inherits, so `[hooks]` reports "could not run" and a `pre_tool` denies; the floor's `_win_create_process` takes a block, `src/exec.cyr` passes 0), and the jail, which does not hold there: `..\x`, `sub\..\..\x`, `C:\x`, `C:/x`, `\\?\C:\x` and `\\127.0.0.1\C$\x` all read outside the project, and `CON` hangs `read_file` |
| **cyrius (floor)** | a portable `chmod`/`fchmod` (tighten a pre-existing history or pin store to `0600`; `sys_chmod` is a return-0 stub on Windows `syscalls_windows.cyr:610` and AGNOS `syscalls_x86_64_agnos.cyr:1048`; `file_write_atomic` keeps an existing mode on Linux and macOS but never tightens one) | cyrius **6.7.24** | never assert a mode thoth cannot enforce; documented in `.thoth/config.cyml.example` |
| **cyrius (floor)** | `dir_list_into` surfaces no `d_type` (`lib/fs.cyr:310`), so the map's dirs-first order probes every child (`_pmap_is_dir`, up to 256 × 256 opens a turn on a wide tree); an arm that did would make the walk one `getdents` per directory. It records the types now and returns none of them | cyrius **6.7.24** | the per-child probe is `O_NONBLOCK` + `getdents` so a FIFO cannot hang a turn |
| **agnos** | the console has no alternate screen, no relative cursor moves and no scroll regions. The rest closed at 1.57.18, and thoth's half is batch 22 | agnos **1.57.20** | done: `src/term.cyr`'s filter ([note 006](../architecture/006-the-agnos-console-is-not-a-terminal.md)) |
| **secureyeoman** | its model choice, left until its port is further along, by the maintainer's call: spot fixes are not worth making first. It keeps its own catalog, pricing and context tables (TypeScript `model-registry.ts`, `cost-calculator.ts`, `context-compactor.ts`) plus Rust defaults in `sy-core`, its `HooshDelegate` falls back to `gpt-4o`, and about a dozen internal tasks hardcode `claude-haiku-3-5-20241022`, which is not an Anthropic id. The port should read hoosh's `/v1/models/catalog` the way thoth does. agnosai's B33 and agnostic's M9 model picker carry their halves on their own roadmaps | secureyeoman | none: its chat surface comes to thoth anyway |

**The Windows lane has no architectural half left to surface:** the raw socket path left `lib/sandhi.cyr` and the
epoll/futex set no longer appears; `scripts/build.sh`'s `ARCH_GAP` pattern keeps the permanent names as a tripwire.

## Carried defects and degradations (the registry)

> Each entry is a real defect thoth has not yet fixed (**⛔**, scheduled in a batch or waiting on its
> owner above) or an honest degradation gated on a primitive thoth does not have. Every entry names
> where it is scheduled. Recorded here so it is not lost in code comments.

**Scheduled above:** the pointer path being Linux-Wayland only (F8). **Proofs:** the runs behind this table, and how to repeat them, are in [`../guides/verification-pass.md`](../guides/verification-pass.md).

**Degradations, by design or by the floor:**

- **daimon takes 64 KiB a request** (2.5.6: 64,000 bytes answered, 70,000 refused), and a tool call may be 128 KiB. A larger call to a daimon tool is not run, and
  the model is told to send less. thoth's own tools take the whole 128 KiB.
- **The window renders at buffer scale 1** — on a scaled output the compositor upscales it, so at scale 2 (Hyprland,
  verified live) the text and the 12×19 arrow are soft rather than small. `wl_surface.set_buffer_scale` (or
  fractional scaling) would draw both crisp at the output's density; a feature if it earns a slot, not a repair.
- **The AGNOS console is short of a terminal** — US keys only; no mouse, paste or clipboard; ASCII cells; bold, dim and underline do not show; and a kernel log line can land on the frame until the next repaint.
  Threads are serial there, so a wait does not pump the surface: the spinner moves when a frame arrives, Esc is read at the next frame, and a stall before the first byte holds the TUI to its deadline. A full repaint costs about
  0.3 s at 128x64 under QEMU. The kernel took most of these at 1.57.18, and the filter comes out in batch 22. Iron is unmeasured.
- **A `pre_tool` hook does not run on AGNOS** — thoth has no route to agnsh yet ([No slot yet](#no-slot-yet)), so it is announced on every surface and the tool proceeds. That is the 0.44.2 ruling: a blanket deny would stop thoth
  on the target it is built for. `shell` and `[verify]` are unadvertised there too.
- **The stall deadline needs a poll** — `[hoosh].timeout_ms` counts a stream's frames at sandhi's idle turn, and whether that runs on AGNOS now is batch 22's to prove; until 0.56.2 a keep-alive
  comment restarted it there and hoosh's own 300 s ended the wait. A stall keeps what had arrived, marked as broken off. sandhi measures a stream's read deadline from
  the last read, so a callback slower than the deadline (a line REPL's terminal paused that long) ends the stream with a timeout; the TUI and the window have had that since 0.54.0.
- **What a stop cannot reach** — Esc stops a command only where a wait loop hands control back. A Windows
  capture is one blocking wait inside `lib/process_win.cyr` (it still ends at its deadline; the lane is closed
  anyway), and line mode's streaming `/run` gives the child the terminal. A stop walks away from a network call and cannot
  cancel it: a call stuck before its first byte keeps its worker and socket until `[hoosh].timeout_ms`, and with
  `0` until thoth exits ([ADR-0023](../adr/0023-the-network-waits-on-a-worker.md)).
- **`/git` walks the repository on the main heap** — the probe moved to a child and this listing did not: it prints as it goes, so a 100k-file
  repository costs about 48 MB of heap per `/git`, and a tree bomb about 260 MB, sit's walk budget. The operator asks for each one, and every other reader of git state runs in the child.
- **The TUI prints `session_start`'s report to the primary screen** — main.cyr fires the hook
  (`:242`) before `tui_loop` raises the alt screen (`:244`), so a hook that printed is visible
  only after exit. Harmless; the window shows the same report as a card.
- **`/reload` does not rebind `[history]` / `[session]` / `[toolpin]` `file`** — a restart, named on
  `/reload`'s own "restart to change" line and in the config example. By design: a store bound
  mid-session would either lose or double what it holds.
- **Resumed summary cards are an honest subset** — the store keeps at most `MSG_TOOL_MAX` (8) calls
  per reply and no total (a summary cannot say "8 of 23"); the grounding verdict and the edit diff
  are not persisted. Omit-until-present; a bigger store is a patch if a reply ever needs it.
- **The question modal is keyboard-driven** (clicks under it are dropped); no drag / right button /
  double-click semantics; a click that arrives while the drawn frame is stale (a key or a resize in
  the same batch) is dropped rather than resolved against old geometry. Cuts of F8 if they earn one.
- **A pre-0.48.0 thoth reading a 0.48.0 store loads each `RSN` frame as a "user" record** — shown as
  the operator's words, re-sent to the model, a `SESS_HIST_MAX` slot each, cemented by that binary's
  first save. Downgrade only; a magic bump would be worse (an old thoth loads nothing from a
  `THOTH-SESSION-3` file and truncates it). The 0.48.0 loader skips unknown frames, so the NEXT
  frame is safe.
- **The project map** — a root with more than 256 entries maps to a one-line notice, not a partial
  map (`dir_list_into` errors past its caps, never a short read); the dirs-first order probes every
  child (the `d_type` floor row); every agentic round re-sends the map's bytes (the same bytes each
  round, which is what prefix caching wants).
- **Tool pins** — the ceiling is a same-uid editor, or a deleted store where daimon has no pin to take (stated in ADR-0022 and the
  config example); two sessions writing at once are last-writer-wins, whether trusting or pinning a
  first sight; schema key order is part of the hash (a reordering server reads as changed — withheld, never
  allowed; canonicalise if a real one appears); the mode claim holds on POSIX only (AGNOS's create
  mode and Windows's ACL — the floor rows).
- **Memory double read — the last case** — a `~/.thoth/` reached by the root walk from below that
  holds fact files but **no `MEMORY.md`** and no `config.cyml` gives no bytes to recognise, so it is
  returned as the project root AND as the global layer: every fact injected twice. Kept over the
  other failure (a dropped global layer is silent; the double read is only waste); `$PWD` alone
  must never make the claim. Closes if the memory layer ever writes an index on first use.
- **Streaming usage needs hoosh >= 2.8.0** — every streaming request carries `stream_options.include_usage`, which hoosh
  answers from 2.8.0 on (from the provider's own counts); against an older hoosh a stream feeds no
  token/cost row and `[budget]` cannot be enforced on that path (`[hoosh].stream = false` is the way round there).
  A provider that reports no usage (most local OpenAI-compatible servers, unless they honour the option) still
  leaves the row unfed.
- **Input-history hardening** — a fresh `[history].file` is created `0600` on POSIX and opened
  with `O_NOFOLLOW`, so a symlinked file is refused rather than followed; a pre-existing looser file is
  still never re-tightened (the `chmod` floor row: never assert a mode thoth cannot enforce). The
  tool-pin store takes the same bit.
- **macOS** — builds, runs and passes its native suite at the pin; the T2 TUI does not run there:
  `term_raw` returns -1 (the darshana row), so thoth takes the line tier. When the BSD peer lands,
  `src/term.cyr`'s macOS branch collapses into the forwarder and nothing above it changes.
- **Windows lane** — blocked outside thoth's authored source, on nine **vendored** `VENDOR_GAP` names in t-ron and sit, and not
  safe to ship past them until its read jail is written (the waiting table). `scripts/build.sh` keeps the permanent **architectural** names as a tripwire; none surfaces.
  The PE capture inherits thoth's environment, so `[hooks]` reports "could not run" there and a
  `pre_tool` denies. `TTY_SIGMASK_WINCH` stays off **every** list on
  purpose — a new raw `tty_*` call in thoth source turns the lane red, the regression tripwire.
- **The `shell` deny/allow filter is a coarse pre-filter and says so** — a real sandbox is F12
  (kavach), a feature, not a repair.

## Out of scope (for v1.0)

The deliberate non-goals — these keep future contributors from forking the spine or diluting the
identity by accident.

- **Any OS-specific reimplementation, bundling, or substitute** for a domain AGNOS already owns —
  inference (hoosh), MCP protocol (bote), MCP security (t-ron), orchestration / tool host
  (daimon), or archetype (avatara). No "offline" / "embedded" forks that dodge the spine.
- **A bundled local inference path** to escape hoosh, a **hand-rolled MCP client** to escape bote,
  or an **ad-hoc auth shim** to escape t-ron. These are the precise failure modes the identity ADR
  exists to prevent.
- **A swappable-backend abstraction** that lets the spine be replaced with arbitrary alternative
  implementations — the capability seam binds to the **same contract** (native vs.
  reached-as-client), not to competing backends. thoth drives the AGNOS spine; it does not abstract
  it away.
- **Off-AGNOS feature parity.** Parity is an AGNOS-only promise; elsewhere thoth runs a faithful,
  capability-gated baseline.
- **Silent degradation** of any capability, especially security. Missing capabilities fail closed
  and are announced — never faked.
- **A separate per-OS agent UX or "AGNOS edition" fork.** One driver, one UX, many substrates.
- **A speculative spine dependency.** A spine crate joins the build only when a seam consumes it, as a
  vendored bundle in `src/vendor/` re-synced as its own patch; hoosh and daimon are *running services*
  reached over the stdlib `sandhi` transport, never `cyrius.cyml` deps. The **off-AGNOS reach
  transport** — the native-vs-remote binding distinction — is deferred to a later ADR once that work
  is real.
