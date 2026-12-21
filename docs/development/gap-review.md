# thoth — agentic-harness gap review

> **What this file is:** the candidate gaps between thoth and the current agentic-coding
> harness landscape that thoth has **not committed to**. Nothing here is scheduled and
> nothing here is a promise.
>
> **What this file is NOT:** the plan. [`roadmap.md`](roadmap.md) is the plan, and it
> **supersedes this file**. Anything scheduled, declared, or carried as a known limitation
> there has been removed from here — deliberately, so there is exactly one place to look
> for "what is thoth going to do" and exactly one for "what has thoth not decided about".
> Shipped work is in [`../../CHANGELOG.md`](../../CHANGELOG.md) and is not narrated here.

**[`gap-review.html`](gap-review.html) is this file's rendered twin**, not an older draft — same
content on the house design system, for handing to someone. It drifted a release behind at 0.43.0
(it still claimed three untrusted-prose inlets and omitted the subagent strength) and was
re-synced at 0.43.2. **Edit both, or neither**: two copies of one document is exactly how that
drift happened.

## How this was produced, and how much to trust it

The first survey ran three parallel researchers against current sources, then checked each candidate gap against thoth's own source before calling it missing.

**The 2026-12-20 pass did it again, on 0.56.1.** Three readers took the field (Claude Code and Codex; fourteen others; the protocols, standards and attacks), two took thoth's own source, and one took the siblings. What they found wrong in thoth was then run against the
real binary with a scripted gateway before it was written down. The worst of the defects were repaired in 0.56.2, and the rest are batch 21 on the roadmap. The gaps are 10 to 24 below. Claims about other products rest on their own pages, linked where they carry weight, and move fast.

Confidence is marked throughout: **confirmed-missing** (looked, not there), **partial** (thoth
has some of it), **conflict** (thoth or its spine already owns the domain). Where thoth is
*ahead* of the field that is said too — this is a gap review, not a case for rewriting things
that work.

---

## Where the field is, December 2026

- **Now table stakes:** compaction with a threshold, parallel or background subagents, background shell jobs with a notice when they end, worktree sessions, skills, hooks that can rewrite input and output, tools loaded on demand, steering a turn that is running, headless JSON, ACP, plan mode, folder trust, and switching model mid-session.
- **Fast becoming expected:** an OS sandbox with a reviewer model for what leaves it ([Copilot](https://github.com/github/copilot-cli/blob/main/changelog.md), [Antigravity](https://antigravity.google/docs/cli/sandbox), [Kiro](https://kiro.dev/changelog/cli/)), goal loops, scheduled prompts, remote control, one server behind many clients, and `Agent Plugins 1.1` ([spec](https://agent-plugins.org/specification), 2026-12-16), the first portable format for skills, MCP config and hooks.
- **Tried and dropped:** the visible todo list as a default (Claude Code, Codex and opencode all turned it off for newer models), public session sharing, and language servers in opencode, whose docs now say to run a lint command.
- **What the evidence favours:** the harness mostly moves cost, not success ([HarnessTax](https://arxiv.org/abs/2612.05657), [a second study](https://arxiv.org/abs/2610.04433)). A prompt prefix that never changes, tools loaded on demand, a cap on each tool output (14–26% cheaper at 2,000 tokens, no measured loss), old tool output dropped before anything is summarized ([cheapest in 7 of 8 settings](https://arxiv.org/abs/2609.20804)), and compacting late: compacting early cost 1.5 to 1.7 times more and lowered success. Subagents by default tripled cost with no measured gain.

---

## Read this first: what thoth already gets right

Kept because a naive gap list would recommend rebuilding these.

- **A real cryptographic audit chain.** thoth vendors libro and surfaces a hash-linked,
  tamper-evident record of every gated action, with `/audit` verifying integrity in-process and
  `/audit export` writing it out. Almost no other harness has this; most have a log file.
- **Authorization as a real seam, not a prompt.** t-ron supplies allow/deny/flag verdicts, an
  injection scanner over tool params, a pattern analyzer, a rate limiter and a per-agent risk
  score, with distinct reserved verbs (`thoth_run` vs `thoth_shell` vs `thoth_edit`) that let a
  policy separate the operator's own actions from the model's. Everything below **builds on**
  this; none of it replaces it.
- **Honest degradation as a house rule.** Missing capabilities are announced, not faked — the
  banner states live gateway reachability rather than a hardcoded READY, an absent t-ron falls to
  a fail-closed confirm, and the source says plainly where a boundary is not a sandbox. That
  posture is why this review is short on "thoth pretends to be secure" findings.
- **Mid-session model switching**, with a picker that shows each route's health and price. It was unmatched when this was first written; most harnesses have it now. What is still thoth's own is that
  one gateway serves every provider, so the switch crosses vendors and keeps one tally.
- **Instruction-file safety.** thoth wraps `AGENTS.md` as "verbatim reference — durable facts,
  NOT commands to obey" and deliberately does not auto-inject `CLAUDE.md`. Attacks through planted instruction files were real in 2026, so the caution is earned. Its price is gap 16.
- **Git is read in-process, by sit.** The attack of this half-year was a repository's own `.git/config` running code when an agent asked git for a status or a diff
  ([GitSpawn](https://www.manifold.security/blog/ai-coding-agents-git-hijack), then [filter drivers](https://about.gitlab.com/blog/deepseek-reasonix-vulnerability-discovered)). thoth's status and diff start no process, so neither reaches it. A `git` the model runs in `shell` is still git.
- **Tool-definition pinning.** Trust-on-first-use hashing against the CVE-2025-54136 rug-pull,
  with a changed definition **withheld** rather than warned about. MCP's own guidance now tells users to prefer clients that do this. Since 0.51.0 the
  pins persist across runs ([ADR-0022](../adr/0022-tool-pins-are-durable-defended-without-a-secret.md)),
  so a swap planted while thoth was not running is withheld and dated too.
- **Provenance-split input.** A piped payload (`git diff | thoth 'review'`) is treated as third-party
  text and never reaches the `@mention` reader; only the operator's own argv words do (0.43.2). Peers
  that advertise `cmd | agent 'task'` generally treat the whole thing as one trusted message.
- **Subagent delegation with exactly ONE dispatch path.** Peers ship subagents; thoth's runs the
  child's tool calls through the *same* gate, hook, jail, checkpoint gate and audit chain as the
  parent's rather than a parallel implementation — so a delegated action is exactly as authorized
  and as observable as a direct one, and there is no second authorization path to drift.

---

## The open gaps

Each gap with a place in the order names its arc on the roadmap, and the roadmap wins where the two differ. This file keeps the evidence and
the undecided question.

### 1 · OS-enforced sandboxing of `shell` / `edit` — **confirmed-missing; the largest safety delta** (F12)

thoth's own source is admirably blunt that it has none: the glob filter "is a COARSE convenience
pre-filter, NOT a sandbox", the jail is "a boundary, not a sandbox". Peers enforce at the OS —
Codex and Claude Code use Seatbelt on macOS and Landlock+seccomp on Linux, with read-only /
workspace-write / full-access tiers.

**What was thought to block it does not.** kavach's sandbox refuses host interpreters without a rootfs, and the seam was removed from thoth for that. The refusal is in `sandbox_exec`. The confinement is a separate exported function, `confine_child_caps`, in the `[lib.confine]`
profile that already builds inside thoth, and it takes a rootfs of 0. agnosai has run host `sh` and `python` through it since 2.3.x: it forks, and the child calls kavach before it execs
([its ADR 031](https://github.com/MacCracken/agnosai/blob/main/docs/adr/031-confine-the-process-and-python-tiers-in-agnosais-spawner.md)). kavach still owns the sandbox, and its threat model does not change.

It gives NO_NEW_PRIVS, seccomp, a landlock allow-list, no capabilities, and no network where the kernel has landlock ABI 4 (Linux 6.7). It is Linux only, and exits rather than run unconfined on AGNOS. What is open is which host paths a command may see (question 1).

### 2 · Network egress control — **confirmed-missing** (F12)

Exfiltration is the payoff step of most injection chains. `shell` can curl anywhere and `web_fetch`
reaches any URL. For `shell` it comes with gap 1: the same call denies the network. For daimon's web tools it is daimon's. An allowed host is still a way out: two of this
year's leaks went through one.

### 3 · Structural isolation of untrusted content — **partial; the strongest available control** (F9)

`[guard]` marks untrusted prose with an envelope and does not block, which is the right posture for
a pattern matcher — it is a **mitigation, not a boundary**, and thoth frames it that way.

The strongest control in the field is structural, not lexical: Claude Code runs web-fetch results
through a **separate context window** so retrieved text cannot issue instructions into the main
thread. thoth has **six** untrusted-text inlets now — `@file` mentions,
`read_file`/`list_dir`/`search` results, recalled mneme notes, (0.43.0) **MCP resource content and
server-published MCP prompts**, and **piped stdin** (`git diff | thoth 'review'`, 0.43.2) — and all land
in the main context; since 0.50.0 the project-map hint also carries directory names read from the disk
(cleaned of control bytes, not enveloped).

⚠ **0.43.2 changed the piped-stdin inlet from unhandled to enveloped, and found a real defect doing
it.** That inlet used to go through `cmd_task`, whose second act is the UNJAILED `@mention` reader —
so a `@/home/you/.ssh/id_rsa` line inside a piped diff was read and POSTed to the gateway, with the
operator shown nothing (one-shot runs under `OUT_NULL`). It now takes the same route MCP prompt text
takes: redact → guard envelope → dispatch without expansion. That is the *lexical* mitigation, not
the structural control this gap is about — the bytes still land in the main context.

**The prerequisite has landed, which changes this gap's shape rather than closing it.** 0.43.0's
subagent ([ADR-0018](../adr/0018-subagent-delegation-scoped-child-context.md)) *is* a separate
context window: a child reads whatever it reads into its own message list and returns one string,
which reaches the parent through redact → guard like any tool result. The machinery now exists;
what does not is thoth **routing untrusted reads through it automatically**. That would be a real
design decision, not a wiring job — it makes every `@file` cost a model round, and a laundered
summary is arguably a *more* persuasive injection vector than the raw text, since it arrives as
fluent prose the parent has no reason to distrust. Worth deciding deliberately.

### 4 · Export the audit trail to a wire protocol (OTLP) — **partial** (F14)

`/audit export` (0.42.0) closed the file half. What is still missing is emission to a collector,
where the **OpenTelemetry GenAI semantic conventions** are the standard worth adopting (still marked development at 0.1.0, with nothing for who allowed an action). Low priority
for an interactive TUI; listed so the choice of convention is recorded before anyone invents one.

### 5 · Image / multimodal input — **confirmed-missing** (F10)

thoth has an unusual reason to care: it ships its own Wayland GUI, so it is one of the very few
terminal agents that could *produce* a screenshot as well as consume one.

### 6 · Agent Client Protocol (ACP) server mode — **partial** (F13)

`thoth acp` serves ACP v1 over stdio since 0.56.0: prompts, streaming, tool calls and permissions through
the existing turn ([ADR-0024](../adr/0024-acp-is-a-surface-not-a-second-loop.md)). What remains is on the
roadmap: `session/load`, diffs, slash commands, `ask_user`, config options and usage.

### 7 · Git write operations / worktrees — **confirmed-missing** (F11)

The git producer is deliberately read-only, which is right for the status bar, but the agent can
inspect a diff and never land it. Worth pairing with a decision about whether thoth should drive
sit's write surface at all.

### 8 · MCP 2026-07-28 conformance — **bote's problem, not thoth's**

Vendored bote 3.8.15 serves 2026-07-28, the stateless revision, alongside the older ones; `initialize` still
negotiates 2025-11-25 because the new revision has no `initialize`. thoth's t-ron path does not reach any of it.
What is left is daimon's, as the host thoth actually speaks to.

### 9 · `/tools trust` through daimon's per-consumer accept — **partial**

daimon 2.5.5 records an acceptance per consumer, gated through t-ron, without moving its shared pin. thoth's `/tools trust` stays local, so after an upgrade the operator
accepted here, daimon keeps reading `changed` and `/tools` says so. Taking the accept means holding a token from `daimon consumer add`, which would be the first secret thoth
keeps (ADR-0022 says it has none), and a new key, so it is a minor and not a patch. daimon's token means something on this route and in a manifest only until its caller
identity lands at 2.6.x, which may be the better moment. Nothing is unsafe in the meantime: the local pin is the check either way.

## Found on 2026-12-20

In the order they would change a day's work, apart from 1 to 9, which keep their numbers. None is scheduled.

### 10 · Prompt caching — **confirmed-missing** (hoosh small to medium, thoth small)

Anthropic caches a prefix only when the request marks it, and a cached read costs [a tenth of the input price](https://platform.claude.com/docs/en/build-with-claude/prompt-caching). hoosh 2.12.3 has no `cache_control` anywhere in its source, so an eight-round turn buys the same system prompt, tools, map and history eight times. This is the largest saving open to thoth, and it is the point the studies above agree on.

hoosh's half is the marker and the counts. thoth's is a front that never moves: today mneme recall, a new recap and a changed project map each rewrite it between turns. Within a turn the front is already stable.

### 11 · What a turn leaves behind, and room inside one — **confirmed-missing** (medium to large)

The next turn sees the operator's words and the final reply only. Tool calls, their results and the text beside them are dropped (reproduced: after "fix the first bug", "now the second one" arrives with no trace of the file that was read), so the model reads everything again. A turn that stopped early is kept with a list of what it did; this is about one that finished.

Inside a turn nothing is ever pruned: at 384 KB the turn ends. Nothing knows the model's window either, though hoosh publishes it, so a 32K local model can be sent far more than it holds, and a 1M model gets 76 KB of history. The order the evidence supports: cap each result, drop the oldest results first, summarize last.

### 12 · Read, search and edit — **partial** (small each)

`read_file` returns the first 64 KB with no offset, so the model cannot read most of thoth's own `agent.cyr`. `search` is literal, ignores `.gitignore`, and matches a glob on the file name alone, so `src/**/*.ts` answers "no matches" (reproduced). `edit` makes one replacement a call, `create_file` cannot make a directory, and nothing moves or deletes. `[verify]` runs after every write, so a five-file change runs the suite five times on broken states. A reply's ceiling is 4,096 tokens unless `[hoosh].max_tokens` says otherwise, about 16 KB, so a longer new file takes a `create_file` and then edits.

Worth having: a line range, a regular expression, path globs, `replace_all`, parent directories, and verification once a round.

### 13 · A running turn is out of reach — **confirmed-missing** (small, then medium)

Keys typed during a turn are discarded (reproduced), so nothing can be queued or steered. Ctrl-C does nothing in the TUI, and the hint for Esc is nowhere. The line REPL, which is all macOS has, cannot stop a turn without ending thoth.

A command runs to its end before the model sees a byte, and the model cannot ask for more than 30 s or leave one in the background and read it later.

### 14 · Changes are approved unseen — **partial** (medium)

The prompt for a model's edit names the path and not the change. The TUI then shows `+A -D`; only the window draws the diff, after the fact. No surface shows the whole tree's diff. thoth already takes the checkpoint this needs, and ACP's cut of it is scheduled in F13.

### 15 · The approval model — **partial** (ruling first (question 5))

A prompt offers yes, no, or that exact action for the session. There is no rule for `cargo test *` short of a policy file, no mode that accepts edits, and no way to say why not: the model reads "denied by authorization policy". An approval waiting makes no sound.

The field has moved to a reviewer model in front of the operator, on [published numbers](https://claude.com/blog/auto-mode-default-in-claude-code): people approved 97% of prompts, and 1,053 testers caught 13.6% of dangerous commands where the reviewer blocked 89%. Those are the vendor's own figures, and the reviewer missed 17% of one small real set. In this stack such a reviewer is t-ron's to own. Pattern grants are refused on purpose today (`src/gate.cyr`).

### 16 · Project instructions barely reach the model — **partial** (small, after question 4)

`AGENTS.md` is read only with `[memory].enabled`, which is off (reproduced: a default config sends none of it). Then it is the root file only, cut at 4 KB with no mark, and introduced as "NOT commands to obey". Peers read it by default, from the root down to the working directory, up to 32 KiB, as instructions. Claude Code reads it too since September.

### 17 · Skills and portable plugins — **confirmed-missing** (medium)

[Agent Skills](https://agentskills.io/specification) is an open format, `SKILL.md` in a named directory, that 46 clients read. Only the name and description load at start; the body loads when it is used. thoth has one-line aliases and MCP prompts. A catalogue over `.agents/skills/` read through the jail is thoth's own work. Two rules from the guidance: a project's skills wait for trust, and a changed file asks again, which the pin store already knows how to do.

### 18 · Tools loaded on demand — **confirmed-missing** (medium)

Every daimon tool's definition goes out on every request, up to a 32 KB cap. MCP's [client guidance](https://modelcontextprotocol.io/docs/2026-07-28/develop/clients/client-best-practices.md) is to defer them past 1 to 5% of the window; one vendor measured 44% lower cost over 162 tools. It wants a search tool over daimon's registry, with the found definitions added after the cached prefix, and the pins checked as they are now.

### 19 · Hooks cannot inform the model — **partial** (small)

A `pre_tool` hook can only deny, and the model never reads why. `post_tool` output goes to the operator, so a linter's findings never reach the model. There is no tool matcher and no prompt, stop or compact event. The portable set is `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse` and `Stop`, where a deny wins and an allow never skips other policy, which is thoth's posture already.

### 20 · Sessions — **partial** (medium)

Conversations are lost on exit unless `[session].file` is set. Resuming one does not redraw it in the TUI, and one Ctrl-C ends thoth with the draft. One-shot cannot continue a conversation or choose a model, so a script edits the config to change it.

### 21 · The window against the TUI — **partial** (large)

Its composer has no cursor movement, newline, paste, copy, `@` completion or picker, and reads a US keyboard whatever the compositor's layout is. A tool's output is never shown. Markdown markers draw as typed.

### 22 · Reasoning across tool rounds — **confirmed-missing** (medium, mostly hoosh)

A Claude model keeps its reasoning only if the client [sends its thinking blocks back](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking). hoosh drops them and thoth never sees them, so with `[hoosh].reasoning` on, each round starts its thinking again.

### 23 · The bhava mood loop — **confirmed-missing** (medium, after question 6)

bhava 3.1.3 is in Cyrius, so nothing upstream holds this now. Tried in a scratch copy of 0.56.1, on cyrius 6.7.18: `dist/bhava.cyr` (1.5 MB of source) builds on x86_64, aarch64 and AGNOS once `log_init` is renamed in thoth, because bhava needs the stdlib's `log`, which has one too. It adds 826 KB to the binary, or 224 KB with dead code removed.

The loop is two calls: `bhv_apply_sentiment_feedback` moves a mood that decays over minutes, and `bhv_compose_mood_prompt` writes one of twelve fixed lines. An angry message gave "Be terse and impatient. Cut to the point. Tolerate no fluff.", and a plain bug report stayed calm. Those lines steer the work as well as the voice. The line must go last in the request, or it breaks the prefix gap 10 needs.

There is no working behaviour to copy: SecureYeoman's loop reads the assistant's own reply, and its bhava binding has returned null since the native module went. A `[lib.mood]` profile in bhava would spare the rename and most of the source. agnosai takes the personality half only.

### 24 · Smaller ones — **partial** (small each)

A child task runs on the parent's model, one at a time; a cheaper model for it is worth more than more children. The terminal could be told its state (OSC 9, and [OSC 7501](https://superlogical.com/rex/docs/build/program-status), which Crush, Goose and Antigravity send). cyim-lsp could give diagnostics after an edit, for `.cyr` files only today. There is no plan mode; the studies found planning helps weak models and mostly saves money on strong ones.

### Declined, with reasons recorded

- **A2A (Agent2Agent).** No terminal coding harness implements it; its center of gravity is
  enterprise multi-agent orchestration. Listed only so the decision reads as deliberate rather than
  as an oversight.
- **Prometheus metrics.** Not applicable to an interactive TUI.
- **A todo list shown by default.** Three leading harnesses turned theirs off this year: newer models track steps without one, and it costs context.

---

## Taking from agnosai: what, and what not

agnosai 2.8.6 is a full orchestration **engine**: a `dist/agnosai.cyr` of 57,619 lines and 2.5 MB, over seven git dependencies.

**Neither published seam fits thoth as a whole.** The bundle would be larger than anything thoth vendors. The HTTP service overlaps daimon: its tool registry competes with daimon's, and its
`builtin/mneme.cyr` is a second path to mneme, with different auth and different failure modes.

**The mechanism that does work**, and this is settled, is a lean **`[lib.X]` profile published upstream**, as sit's `[lib.read]` and sankoch's `[lib.zlib]` are. agnosai
published `[lib.guard]` on that basis and thoth consumes it for `[redact]` and `[guard]`. Hand-extracting files would be a fork by another name.

### Still open: one leaf worth taking

| Leaf | Fills |
|---|---|
| `src/orchestrator/output_validation.cyr` | validate a model response against an output schema; build a retry prompt |

It could check a tool call's `arguments` before they reach daimon. It is less than it sounds: JSON that parses, the top-level `type`, and the `required` names. Taking it means a second profile from agnosai, not a copied file.

**Explicitly deferred:** `src/server/ssrf.cyr` + `guarded_fetch.cyr`. Low value today and they would
**actively misfire** — thoth has no model-controlled outbound URL (`web_fetch`/`web_search` are bote
tools hosted by daimon, where the guard belongs and where SSRF rejections are already logged), and
thoth's only outbound URLs are operator-set with a default of `http://127.0.0.1:8088`, which a
private-IP guard would reject. Revisit only if thoth gains a direct fetch; if it does, read
`agnosai/docs/adr/007` first, because the per-redirect re-validation is the non-obvious half.

### Borrow the idea, not the code

- **`RiskLevel` (low/medium/high)** on an action. thoth's gate is binary allow/deny/flag; a risk tier
  is the prerequisite for both a graduated permission posture and an approval queue.
- **Asynchronous approvals** (`orchestrator/approval.cyr`): a pending-decision queue that outlives
  the prompt, so an unattended run can *park* a risky edit instead of denying it. thoth's `confirm()`
  is otherwise strictly better (fail-closed, explicit y/yes only), and session-scoped grants already
  removed the re-prompt-every-round problem.
- **The 18 agent presets** as a ready-made answer to "what specialists would a thoth crew contain" —
  relevant to [ADR-0018](../adr/0018-subagent-delegation-scoped-child-context.md), which shipped at 0.43.0. An agent there can carry a bhava personality since 2.7.0, as fixed sentences only: the profile's
  own words never reach the model.
- **How it confines a child** (its ADR 031): gap 1.

### Refuse, with reasons

Kept verbatim: this list is what stops a future contributor forking the spine by accident.

- **`src/llm/*` — the hoosh client.** Its own header names `thoth/src/hoosh.cyr` as its reference implementation. It streams and calls tools now, so the reason is no longer that it is weaker: one process does not need two clients of one gateway.
- **`src/llm/router.cyr`** — model routing is hoosh's declared domain. Adopting it puts routing
  policy in two places.
- **`src/tools/registry.cyr`** — a second tool registry competing with daimon's.
- **`src/server/routes/mcp.cyr`** — thoth is an MCP *client*; if it ever wants to be a server, bote's
  dispatcher is already vendored.
- **`src/orchestrator/audit.cyr`** — thoth already vendors libro. Two chains in one process is worse
  than one. (Its header's reasoning about why hoosh's GET-only `/v1/audit` cannot be an append target
  is worth reading; thoth should not try either.)
- **`src/sandbox/`** — kavach owns this. thoth calls kavach the way agnosai does, and does not go through agnosai (gap 1).

---

## Open questions for the maintainer

Each of these blocks something above. None has a default answer.

1. **Which host paths may a confined command see?** Gap 1. kavach's confinement needs no change and no rootfs, as agnosai shows. An allow-list of system paths and the project leaves out `$HOME`, where toolchains and their caches live. Does the operator list more, does thoth ship a default set, and is it on by default?
2. **Should untrusted reads be routed through the existing subagent context automatically?** Gap 3, with the two costs it names: a model round per `@file`, and a laundered summary that may persuade better than the raw text.
3. **Should thoth drive sit's write surface at all?** Gap 7, or does the read-only git producer stay the boundary?
4. **Is `AGENTS.md` data or instructions?** Gap 16. thoth calls it reference and leaves it off, which is safer and is why it does little. The field treats it as the operator's instructions once the folder is trusted.
5. **Does thoth offer more than a prompt per action?** Gap 15: pattern grants, a mode that accepts edits, or a reviewer in t-ron. Each trades a prompt nobody reads for a rule somebody wrote.
6. **What should the mood loop read, and is it on by default?** Gap 23: the operator's words, the turn's outcome (`bhv_feedback_from_outcome`), or the model's own reply, which feeds itself. It could steer tone only, or be shown in `/state` and steer nothing.

(Ruled 2026-11-06, not questions: a repository may only shorten `[hoosh].timeout_ms` and only add detail to `[log].level`; the project map is a user message; the tally falls back to the
gateway's figure, only from a gateway the operator chose. All four shipped at 0.54.3. A pin store thoth refuses stays first sight with a red line, because an agent without its tools has
lost the thing it is for. The repair shipped in daimon 2.5.4, and at 0.54.4 such a store takes daimon's pins, so a definition daimon reads as changed is withheld with no local pin.)

(Ruled 2026-11-05, not a question: t-ron's payload scanner stays as shipped. With a `[tron].policy` bound it reads
`thoth_shell`'s command and every MCP tool's arguments, and denies some everyday commands, such as `git log -5; git status`.
`edit` and `create_file` gate on the path alone.)

(Residual recorded at 0.52.6, not a question: the picker folds provider names clipped to 31 bytes and matched
ignoring case into one slot, so two kinds sharing that prefix would share a health row — audit E11; no gateway in
use names kinds that long.)
