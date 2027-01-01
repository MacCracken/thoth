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
> **Where we are:** [`state.md`](state.md) has the version and what is in it. The two open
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

The priority now is making thoth good enough at coding to be used for real work. Small jobs are practical today, long ones run to their end, a day of them is affordable, a running turn can be steered and stopped, and a change is seen before it is approved. No step is left to build.
What remains is the trial. Defects found in it go to the [repair batches](#repair-batches), ahead of the arcs.

**Met when** a week's work on one modest repository with good tests is done in thoth. Each time another harness is used instead, write down why: that list orders what comes next.

## Scheduled work

> **The order below is the plan.** Each minor is one arc and its cuts are patches. A pin is a place in the order, not a
> promise that a gate opens: when an arc's turn comes and its gate is still shut, the next open arc takes the number and the
> rest move up. Everything *identified* but not committed lives in [`gap-review.md`](gap-review.md).

| Version | Arc | Gate |
|---|---|---|
| 0.62.x | [**F13 — ACP server mode**](#062x--f13-acp-server-mode): what is left, if it is wanted | none |
| 0.63.x | [**F8 — the AGNOS window**](#063x--f8-the-agnos-window): what is left | setu, agnos, iron |
| 0.64.x | [**F9 — untrusted reads through the subagent context**](#064x--f9-untrusted-reads-through-the-subagent-context) | ruling: gap-review question 2 |
| 0.65.x | [**F11 — git write operations through sit**](#065x--f11-git-write-operations-through-sit) | ruling: question 3 |
| 0.66.x | [**F10 — image input**](#066x--f10-image-input) | none |
| 0.67.x | [**F12 — OS-enforced sandboxing and network egress**](#067x--f12-os-enforced-sandboxing-and-network-egress) | ruling: question 1 |
| 0.68.x | [**F14 — OTLP export**](#068x--f14-otlp-export-of-the-audit-trail), then the v1.0 gates | none |

### Repair batches

**Batch 25**, in order: what is still lost without a word.

1. **Two thoths in one project overwrite each other's checkpoints.** Each numbers its snapshots from 0 (`_ckpt_seq`), so `/rewind` in one writes the other's content into its own file and reports success. Two terminals, or an editor beside one, are enough.
   Create the snapshot exclusively and take the next free number. It also makes the agent suite fail now and then when two run in one directory.
2. **A `deny` list that thoth reads as something else.** `deny = [["*a*", "*b*"]]` is valid TOML and becomes one pattern that matches nothing. `deny = *curl*", "*rm*"]`, both marks before the first pattern gone, is not told either, nor is
   a pattern whose own quotes are not escaped with a lone `{` or `[` between them, nor `[{"*a*"}, {"*b*"}]`, nor a `&`, `^`, `*`, `!`, `$`, `_`, `+`, `~` or `-` in the comma's place, nor a `.` or `:` there with no blank behind it.
   A `.thoth` that is a link into a closed directory is passed over. A 65th pattern is told and still not in force: raise the limit, or refuse the file.
3. **What only the recap held.** `/switch` away and back after `/compact` keeps the recap and no longer sends it, and `/fork` does the same. `/retry` or `/edit` when the recap covers the last exchange clears it, and in a conversation that is too long for the model the question is then asked with nothing of the past: give back the recap as it was before the last fold.
   `[hoosh].compact_at` does nothing while the recap already reaches the newest 8 messages. With `[hoosh].summarize = true`,
   what the 60-message cap drops before a recap has read it is gone.
4. **A question with tools that is too long by itself** is sent up to three times, the last two the same, and thoth says it leaves older work out when there is none left. It also takes the conversation's past out of the requests after it, and only `/compact` brings that back, as a summary.
   Without tools it is asked once more at most, and the past is given back.
5. **`[hoosh].history = false` does nothing with tools:** the earlier questions are sent all the same, where the config says that each turn stands alone.
6. **`/compact` is not asked again when its own request is too long.** Its span is cut at 24 KB whatever the model takes, so with a small window it fails once there is more than that to summarize. It could use the limit thoth has learnt.
7. **A window that resumes a conversation** never says that the policy, the log or a project's keys are not in force. One with no hook cuts a greeting taller than it is at the bottom, where those lines are, and cannot be scrolled.
8. **With a `[session].file` and little memory** (36 to 50 MB of address space) thoth ends with SIGSEGV around the first turns. The cause is not proven; probably a small allocation that is not checked, after the load buffer.
9. **`--events` with too little memory for a long reply** writes no `response` event, and then `turn_end` with `ok: true` and exit 0.

**Batch 26**, in order: endings and small things.

1. **A one-shot run that a signal ends** runs no `session_end` hook, and its `--events` have no `turn_end`.
2. **Waits that see no signal yet.** The TUI stopped from outside, put in the background with `bg`, and a key typed at the shell: it stops again, and `kill %1` does not end it. A line REPL in the background that prints under `stty tostop`: the same.
   A config that is a pipe whose writer comes once: thoth opens it several times and waits at the second. `/save` to a pipe whose reader stops. A script that starts `thoth </dev/tty &` and ends at once: thoth stays until the terminal closes. `thoth <&-` never ends by itself, and an editor that closes stdin during the start hook waits for the hook.
3. **`[hoosh].reasoning` cannot say "none".** Unset sends nothing, so a model that thinks by itself (OpenAI's from gpt-5.6 up, Ollama's) cannot be told not to. hoosh takes `reasoning_effort: "none"`. A level thoth does not know, `"none"` among them, is taken as unset without a word.
4. **In an editor, `/context` and `/state`** give the tokens and the cost of the whole process, all its sessions together, and call them this session's.
5. **Small things in the config's words:** another user's file is still told of at a `/reload` after it is gone, an editor's stderr names a damaged project file twice, and past 48 notes the rest are not named.
6. **A keyboard that goes and comes back on Wayland:** thoth asks a seat for its keyboard once. Hyprland goes on sending to it, and a compositor that ends the object would leave the window with no keys (read, not run).
7. **A line REPL or `thoth acp` that writes to a socket** fills only a quarter of its buffer before it waits, so a reader that pauses gets it more slowly: 154 KB in 0.73 s, 0.23 in 0.63.1. A pipe of one page is much slower.
8. **Ctrl-S in the instant between the look for room and the write** can hold a signal back until Ctrl-Q, in the line REPL too (read, not seen in 105 tries).

### The move to cyrius 6.8.1

thoth stays on 6.7.24 until 6.8.1, the release the stdlibs move to. This is what the move takes, tried with 6.8.0; read it again against 6.8.1.

- **Nothing in thoth's source or its bundles has to change for 6.8.0.** It builds for all four targets with the same warnings, and the suites and the live drives pass. Not tried there: AGNOS, aarch64 and macOS at run time, and speed.
- **To change together:** the pin, `lib/` (its `fatal.cyr` is a new file to add), `cyrius.lock`, and the sums that `scripts/toolchain-sums.sh` writes. Without the last, four checks of the core suite fail, as they should.
- **The bundles:** take each owner's newest tag again, since the stdlibs move with 6.8.1. sankoch 2.10.3 is pinned to 6.8.0 and waits for this, as do bayan 1.11.8 and sakshi 2.7.2 in the stdlib. libro goes with t-ron's pin.
- **What 6.8.1 is to bring on AGNOS:** threads that run and a wait on raw keys (the waiting table). thoth's network worker, its parallel tool calls and its spinner switch on by themselves with `THREADS_CONCURRENT`, so they need a run in QEMU, `--turn`, `--hostile`, `--tui` and `--gui`, before they are trusted. `_tui_wait_keys` has to be changed to use the key wait,
  and still has to look for a new size. Read the wait again there first: 6.7.24's `sys_epoll_set` already takes `EP_KEYS` on 1.58.0 and a timed wait sleeps, and a key ending the wait was not run. A hoosh built with 6.8.1 can then serve more than one request there.
- **`fd_wait_ready` on AGNOS** keeps one epoll instance for the process. Once threads run, two waits at once would share its watches.
- **The rows on cyrius** in the waiting table, `install.sh`'s ten among them: none is fixed in 6.8.0.

### 0.62.x — F13: ACP server mode

`thoth acp` serves everything the arc set out to ([guide](../guides/acp.md), [ADR-0024](../adr/0024-acp-is-a-surface-not-a-second-loop.md)).
What is left. **Gate:** none.

- **The editor's `fs/*` and `terminal/*`**, if at all: the v2 preview (2026-11-20) removes them.

### 0.63.x — F8: the AGNOS window

`thoth gui` runs on AGNOS's desktop through cylander ([ADR-0031](../adr/0031-the-window-is-cylanders.md)). What is left. **Gate:** each waits on its owner.

- **Damage and modifiers**, once setu carries them. An idle window with the focus copies its whole frame eight times a second for the owl's eye, and cylander works out Shift and Ctrl from their own presses.
- **A maximized window without graphics memory** is drawn smaller than its frame: a shared buffer holds 2 MiB there. It needs a larger `shm_create` on agnos, or a scale in setu.
- **On iron.** Everything so far ran under QEMU, where the desktop draws about six frames a second.

### 0.64.x — F9: untrusted reads through the subagent context

Route `@file` / `read_file` / `web_fetch` results through the subagent child context so retrieved text cannot instruct the main thread (gap 3).
The machinery exists, and it is the largest safety delta thoth can deliver alone. **Gate:** gap-review question 2: a model round per `@file`, and a
laundered summary is arguably a more persuasive injection vector than raw text. Ships opt-in (`[guard].isolate`) if at all.

### 0.65.x — F11: git write operations through sit

Stage, commit, branch and worktree from the agent, through sit's write surface behind `thoth_git_write` in t-ron (gap 7). It moves the read-only
boundary. **Gate:** gap-review question 3.

### 0.66.x — F10: image input

A screenshot or an image path as a content part; the GUI can produce one from its own frame (gap 5), which few agents can do. **No gate is left:** from 2.13.2 hoosh
puts an image in each provider's own shape and refuses one for a model that has no vision; the live catalog says which have it. thoth never translates provider shapes itself.

### 0.67.x — F12: OS-enforced sandboxing and network egress

`shell` and `[verify]` confined through kavach (gap 1), the largest safety delta overall. **Gate:** gap-review question 1, which is smaller than it was. kavach's interpreter blocklist sits in `sandbox_exec`;
the confinement itself is an exported function, `confine_child_caps` in `[lib.confine]` (325 KB), and it needs no rootfs. agnosai has run host `sh` and `python` through it since 2.3.x
([its ADR 031](https://github.com/MacCracken/agnosai/blob/main/docs/adr/031-confine-the-process-and-python-tiers-in-agnosais-spawner.md)): the consumer forks, and the child calls it before it execs. The child gets NO_NEW_PRIVS, seccomp, a landlock
allow-list and no capabilities, and its network can be denied, which is gap 2 for `shell`. What is left to rule is which host paths a command may see: a toolchain lives under `$HOME`. Linux only: it exits, closed, on AGNOS.

### 0.68.x — F14: OTLP export of the audit trail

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
A child inherits thoth's directory, but one started with a `PWD=` begins there instead, so its environment must carry the session's or none.

**The window title on the Linux console.** Found by darshana 1.8.1's audit, 2026-12-24, in thoth 0.63.2. That console reads the inside of an OSC as raw bytes, and `_term_title_build` (`src/commands.cyr`) keeps a 0x9B byte that belongs to a valid character, such as `ś`.
There it starts a control sequence: a model name of `ś` and then `2J` would clear the screen. The filter was run and lets the bytes through, and the console was shown to act on them; thoth itself was not run on one. Low: the name comes from the config or the user's own `/model`.
Send no title when `TERM` is `linux`, which has none to set.

**Voice / mic** — mic → speech-to-text and read-back. The read-back half exists: hoosh 2.12.2 serves `POST /v1/audio/speech` and the stdlib's `vani` plays it. No AGNOS domain recognises speech yet. The **bhava** mood loop
no longer waits on a port: it is a candidate, gap 23 in [`gap-review.md`](gap-review.md).

**Evaluation** — one set of real coding tasks, each graded by tests the agent does not see, run in containers with the tokens counted at a relay in front of the provider. It answers two questions. Hold the model still
and it compares thoth with other harnesses: pass rate, cost, rounds, time and damage done. Hold thoth still and it compares models, the stack's own checkpoints against open ones when those arrive. The tasks stay out of every
training set, and no model is trained on another model's output. **It is already started:** the `testing` repository on `ecb`
has the runner, the store, paired statistics, regression gates, checkpoint lineage and arms for thoth, Claude Code, Codex and Pi. What it lacks for this is tasks that work on a whole repository, and thoth's events do not carry a tool
result's text, so its `lookup` and `chain` tasks cannot score thoth. Extend it; do not start another. A pilot of three tasks comes first, to check the grading and learn what a run costs. Nothing it waited for
is left: until thoth could handle real files it would mostly have measured that.

**Context for the chat arcs.** SecureYeoman's chat surface — its TUI *and* the chat pane of its web dashboard — is being handed to thoth: thoth's TUI + native T3 GUI
become the canonical AGNOS-family chat/coding front-end. The rule is the same as the rest of the spine — **CONSUME already-built AGNOS domains (mneme, bhava, an
audio/voice domain), never reinvent them.** SY's enterprise guardrail stack (t-ron is thoth's answer), multi-platform group-chat bridges, and the web-dashboard admin
stay **out of scope**. Data fields follow **omit-until-present** ([ADR-0010](../adr/0010-data-producer-honest-omit.md)).

### Waiting on upstream or the floor (repairs owned elsewhere — re-vendor as their own patch)

Each row carries the version it was last checked against, and every row was re-read on 2026-12-22. A release re-checks the list; a closed item becomes a
re-vendor patch with a line-anchored needle in `tests/cases/vendor.cyr`.

| Owner | What | Checked against | thoth's half |
|---|---|---|---|
| **hoosh** | a stream's token counts are asked for from OpenAI, DeepSeek and a remote Ollama alone (`_sb_add_openai_extras`), so another server may give none, and a reply that is not streamed then says 0 tokens | hoosh **2.15.2** | done: 0 is no count, and `/state` says when a budget has nothing to count, or only a part |
| **sit** | `_status_blob_differs` inflates every tracked blob, 84% of a probe in zlib; `.git/index` stat data would spare it. `sit_repo_close` returns nothing to the heap | sit **1.13.5** | done: the walk runs in a child, and sankoch 2.10.2 took it from 9.4 s to 1.9 s over 4,454 files |
| **puka** | on AGNOS, a line discipline a child cannot step out of, so Esc, the arrows and the Ctrl keys never reach a program. The size of the child's terminal is there since puka 0.7.4, and thoth takes a size to mean keys: in a puka window it opens the TUI, which gets whole lines and none of the keys (seen in QEMU on agnos 1.59.2; `/help` and `/quit` with Enter work) | puka **0.7.6** and the tree after it | open: thoth has no way to tell. `--tier=simple` is the line REPL there, and works |
| **mneme** | `mneme_create_note` answers "Failed to create note" and no reason, so a note it already holds and a disk it cannot write read alike. Left to itself it names a note by the title's `[a-z0-9]`, and every title without one becomes the file `.md` | mneme **1.3.0** | done: thoth names each note by its text, so only the same text is refused, and says that this may be why |
| **cyrius** | `scripts/install.sh`, which thoth's CI and Release run. A first install verifies no signature, and its sum sidecar can name another file (B-1); it compiles `programs/dlopen-helper.c` from the caller's working directory, and under root installs the result where setuid consumers trust it (B-2); it deletes real `bin` and `lib` directories under `CYRIUS_HOME` (B-3); its Starship snippet prints a repository's bytes raw (B-4); a broken install reports success (B-5); activation is not atomic (B-6); a fetch failure falls through to a clone, which 6.7.24 refuses where a verifier or the signed floor applies (B-7); a cut `curl \| sh` exits 0 (B-8); a reinstall can exit 1 (B-9); no network timeouts (B-10). Scripts and repros: [`../audit/2026-11-05-not-verified-pass.md`](../audit/2026-11-05-not-verified-pass.md) | cyrius **6.7.24** | done: `scripts/toolchain-install.sh` runs a checked installer on a checked tarball, and thoth selects no libssl, so B-2 does not reach it. Refresh `scripts/toolchain.sums` at a pin bump |
| **sakshi** | no mode parameter on its output file | sakshi **2.7.2** | `_log_open_safe` creates the file first |
| **bayan** | a damaged file is read without a word. An array that never closes takes in every line below it, and a string that never closes is empty. A line with no `=` is dropped, two items with no comma between them are one, and a header that begins with `---` is empty | bayan **1.11.8** | done: thoth names the line of what is lost, does not use such a file of the user's own, and of a project's uses what can be read |
| **sit + bote profiles** | the sit `[lib.read]` carve (drops the `cmd_reset` duplicate and the `undefined function` warnings — `load_signing_seed`, `sign_commit_body`, `verify_commit_body` — every lane prints; expected output, not a regression) and a bote `[lib.jsonx]` micro-profile (233 fns → 7) — warning hygiene only | neither exists upstream: sit 1.13.5's `[lib.read]` still defines `cmd_reset` and leaves the three unresolved, all unreachable; bote 3.8.15 has `[lib]` and `[lib.core]` only | `sync-*.sh` re-vendor when they do |
| **darshana** | a BSD termios peer → the T2 TUI on macOS (`src/termios.cyr:103` keeps macOS out of scope; thoth's `term_raw` returns -1 there and the line tier is the degradation) | darshana **1.7.0** (vendored 1.7.0) | `src/term.cyr`'s macOS branch collapses into the forwarder when it lands |
| **t-ron / sit** | the Windows lane's blockers, every one in a vendored bundle and none reached by a thoth call: t-ron's `sighup_init` (`SIGHUP`, `SIG_BLOCK`, `SIG_SETMASK`), and POSIX-only paths sit 1.13.5 does not gate (`SYS_GETEUID`, `SYS_FCHMOD`, `SYS_GETCWD`, `O_CLOEXEC`, `O_NONBLOCK`, `sys_fstat`). Through sit 1.7.0 only t-ron's first two stood in the way, and a full PE linked with them defined | t-ron **2.2.5** · sit **1.13.5** | `scripts/build.sh` names them as `VENDOR_GAP`; `TTY_SIGMASK_WINCH` stays off every list as the tripwire. With those names defined a PE ran streaming and blocking turns, `read_file` and a `cmd.exe` capture with its deadline on Windows 11. Before anything ships on PE: a capture that carries an environment block (the PE capture inherits, so `[hooks]` reports "could not run" and a `pre_tool` denies; the floor's `_win_create_process` takes a block, `src/exec.cyr` passes 0), and the jail, which does not hold there: `..\x`, `sub\..\..\x`, `C:\x`, `C:/x`, `\\?\C:\x` and `\\127.0.0.1\C$\x` all read outside the project, and `CON` hangs `read_file` |
| **cyrius (floor)** | a portable `chmod`/`fchmod` (tighten a pre-existing history or pin store to `0600`; `sys_chmod` is a return-0 stub on Windows `syscalls_windows.cyr:688` and AGNOS `syscalls_x86_64_agnos.cyr:1228`; `file_write_atomic` keeps an existing mode on Linux and macOS but never tightens one) | cyrius **6.7.24** | never assert a mode thoth cannot enforce; documented in `.thoth/config.cyml.example` |
| **cyrius (floor)** | `dir_list_into` surfaces no `d_type` (`lib/fs.cyr:361`), so the map's dirs-first order probes every child (`_pmap_is_dir`, up to 256 × 256 opens a turn on a wide tree); an arm that did would make the walk one `getdents` per directory. It records the types now and returns none of them | cyrius **6.7.24** | the per-child probe is `O_NONBLOCK` + `getdents` so a FIFO cannot hang a turn |
| **agnos** | the console has no alternate screen, no relative cursor moves and no scroll regions, and draws CP437 alone | agnos **1.58.2** | done: `src/term.cyr` clears for the frame and swaps the glyphs the font lacks ([note 006](../architecture/006-the-agnos-console-is-not-a-terminal.md)) |
| **cyrius** | threads on AGNOS. The kernel has them from 1.58.0 (`thread_create`#117 to `thread_self`#120), and `lib/thread_agnos.cyr` still runs a thread's body inline, so hoosh serves one request at a time there and thoth reads no key before a reply's first byte. Placed at cyrius 6.8.1. [Filed with cyrius by agnos](https://github.com/MacCracken/agnos/blob/main/docs/development/issues/archived/2026-12-21-ring-3-has-no-threads-so-a-server-answers-one-client-at-a-time.md) | cyrius **6.7.24** | done: the plain path polls from sandhi's idle turn once a reply has begun |
| **cyrius** | a wait on raw keys on AGNOS. `epoll_wait` watches them from agnos 1.58.0 (`EP_KEYS`), and `fd_wait_ready` still answers -9, so the TUI polls about 100 times a second. Placed at cyrius 6.8.1 | cyrius **6.7.24** | done: `_tui_wait_keys` polls |
| **secureyeoman** | its model choice, left until its port is further along, by the maintainer's call: spot fixes are not worth making first. It keeps its own catalog, pricing and context tables (TypeScript `model-registry.ts`, `cost-calculator.ts`, `context-compactor.ts`) plus Rust defaults in `sy-core`, its `HooshDelegate` falls back to `gpt-4o`, and about a dozen internal tasks hardcode `claude-haiku-3-5-20241022`, which is not an Anthropic id. The port should read hoosh's `/v1/models/catalog` the way thoth does. agnosai's B33 and agnostic's M9 model picker carry their halves on their own roadmaps | secureyeoman **0.5.5** | none: its chat surface comes to thoth anyway |

**The Windows lane has no architectural half left to surface:** the raw socket path left `lib/sandhi.cyr` and the
epoll/futex set no longer appears; `scripts/build.sh`'s `ARCH_GAP` pattern keeps the permanent names as a tripwire.

## Carried defects and degradations (the registry)

> Each entry is a real defect thoth has not yet fixed (**⛔**, scheduled in a batch or waiting on its
> owner above) or an honest degradation gated on a primitive thoth does not have. Every entry names
> where it is scheduled. Recorded here so it is not lost in code comments.

**Proofs:** the runs behind this table, and how to repeat them, are in [`../guides/verification-pass.md`](../guides/verification-pass.md).

**Degradations, by design or by the floor:**

- **daimon takes 64 KiB a request** (2.5.6: 64,000 bytes answered, 70,000 refused), and a tool call may be 128 KiB. A larger call to a daimon tool is not run, and
  the model is told to send less. thoth's own tools take the whole 128 KiB.
- **The window renders at buffer scale 1** — on a scaled output the compositor upscales it, so at scale 2 (Hyprland,
  verified live) the text and the 12×19 arrow are soft rather than small. `wl_surface.set_buffer_scale` (or
  fractional scaling) would draw both crisp at the output's density; a feature if it earns a slot, not a repair.
- **The AGNOS console is short of a terminal** — US keys only; no mouse, paste or clipboard; CP437 glyphs; bold, dim and underline do not show; and a kernel log line can land on the frame until the next repaint.
  Threads are serial there, so a wait pumps the surface only while a stream's body is open: a stall before the first byte, or a call that is not a stream, holds the TUI to its deadline. Iron is unmeasured.
- **The full screen needs agnos 1.57.18** — an older console draws ASCII alone, and an older channel drops what its reader is late for. There thoth says so and is the line REPL, whose non-ASCII marks that console does not draw.
- **A `pre_tool` hook does not run on AGNOS** — thoth has no route to agnsh yet ([No slot yet](#no-slot-yet)), so it is announced on every surface and the tool proceeds. That is the 0.44.2 ruling: a blanket deny would stop thoth
  on the target it is built for. `shell` and `[verify]` are unadvertised there too.
- **The stall deadline needs a poll** — `[hoosh].timeout_ms` counts a stream's frames at sandhi's idle turn, which an AGNOS before 1.57.18 cannot run: there a keep-alive
  comment restarts it and hoosh's own 300 s ends the wait. A stall keeps what had arrived, marked as broken off. sandhi measures a stream's read deadline from
  the last read, so a callback slower than the deadline (a line REPL's terminal paused that long) ends the stream with a timeout; the TUI and the window have had that since 0.54.0.
- **What a stop cannot reach** — Esc stops a command only where a wait loop hands control back. A Windows
  capture is one blocking wait inside `lib/process_win.cyr` (it still ends at its deadline; the lane is closed
  anyway), and line mode's streaming `/run` gives the child the terminal, whose Ctrl-C is the child's. AGNOS's line REPL has no stop at all: its console sends no
  SIGINT, and a cooked line shows nothing until Enter; its TUI has the keys. A stop walks away from a network call and cannot
  cancel it: a call stuck before its first byte keeps its worker and socket until `[hoosh].timeout_ms`, and with
  `0` until thoth exits ([ADR-0023](../adr/0023-the-network-waits-on-a-worker.md)).
- **`/git` and `/diff` walk the repository on the main heap** — the probe moved to a child and these listings did not: they print as they go, so a 100k-file
  repository costs about 48 MB of heap per `/git`, and a tree bomb about 260 MB, sit's walk budget. The operator asks for each one, and every other reader of git state runs in the child.
- **`/reload` does not rebind `[history]` / `[session]` / `[toolpin]` `file`** — a restart, named on
  `/reload`'s own "restart to change" line and in the config example. By design: a store bound
  mid-session would either lose or double what it holds.
- **Resumed summary cards are an honest subset** — the store keeps at most `MSG_TOOL_MAX` (8) calls
  per reply and no total (a summary cannot say "8 of 23"); the grounding verdict and the edit diff
  are not persisted. Omit-until-present; a bigger store is a patch if a reply ever needs it.
- **The question modal is keyboard-driven** (clicks under it are dropped); no drag / right button /
  double-click semantics; a click that arrives while the drawn frame is stale (a key or a resize in
  the same batch) is dropped rather than resolved against old geometry. A slot of their own if they earn one.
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
- **Streaming usage needs hoosh >= 2.8.0** — every streaming request carries `stream_options.include_usage`, which hoosh
  answers from 2.8.0 on (from the provider's own counts); against an older hoosh a stream feeds no
  token/cost row and `[budget]` cannot be enforced on that path (`[hoosh].stream = false` is the way round there).
  A reply that broke off has no counts, and some servers give none for a stream, so the row can stay unfed; `[hoosh].stream = false` can help
  there too. `/state` then says NOT ENFORCED or PARTLY COUNTED.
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
