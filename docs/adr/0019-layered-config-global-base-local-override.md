# ADR-0019 — Layered config: `~/.thoth/` is the base, the project layers on top

**Status:** Accepted (0.43.3) · **Supersedes the discovery half of** [ADR-0016](0016-thoth-home-dir-config-memory-discovery.md)
· ⚠ **Superseded in part by** [ADR-0021](0021-authority-keys-are-global-only.md) (0.44.3)

> ⚠ **Read ADR-0021 before relying on the security rule below.** This ADR states the right
> principle — *authority does not accumulate from the less-trusted side* — and enforced it for
> exactly two LIST keys. Every authority-granting SCALAR was left on the ordinary
> local-overrides-global path, and a `git clone` reproduces the local layer: a repository's
> `[hooks].session_start` was arbitrary code executed at launch. ADR-0021 extends the rule to the
> scalars and, in doing so, retracts this ADR's example of "a project t-ron policy" as something
> the local layer may set.

> **Update (2026-12-22, 0.63.2):** a layer is read whole, or it is named. Where a list item or a setting would be lost, the file counts as
> damaged: a string or an array that never closes (0.63.1), a missing comma, `=`, `[` or line break, a list in braces, typographic quotes, a no-break space beside a quote or a
> bracket, a `---` or an `[[entries]]` above every setting, a NUL byte. The user's own file then leaves thoth unconfigured (a `/reload`
> keeps what was loaded). A repository's applies as far as it can be read, so that its denies still tighten. A repository's file that may
> not be read is its layer all the same: the walk ends at it and names it, where it was passed over, its denies with it. A `.thoth` that
> may not even be entered may hold no config at all (`sudo thoth` leaves its checkpoints in one): a project's config above it is used, and
> thoth says on every surface that the one in it could not be read. So with a `config.cyml` that links into such a directory. The global
> file, met from below, is known by its directory, whatever its size: by its bytes, one of over 32 KB, as a copy of the example is, was
> taken for the repository's as well. Text that sets nothing, a setting set twice, one below a `---` or an `[[entries]]` that has others
> above it, and an on/off setting that is neither true nor false are told among the unrecognised keys. What the parser reads as it was meant is not mentioned, valid TOML or not.

## Context

ADR-0016 gave thoth a discoverable `.thoth/` home and fixed the real bug it set out to fix: launching
thoth in a different repo silently found no config. It resolved **one** home — the nearest `.thoth/`
directory walking up from CWD, else `~/.thoth/` — and read **one** config file from it.

Two years of ordinary use later, the "one home wins" model is the thing that hurts:

1. **A global config could not coexist with a project one.** `~/.thoth/config.cyml` was documented in
   the committed template as "a global user default", but any project with its own `.thoth/` shadowed it
   entirely. A user who set their gateway URL, model and persona once globally lost all of it the moment
   a repo carried a config that set anything at all. Every other tool with a dotfile home — git, ssh,
   cargo, and the agentic harnesses thoth is measured against — treats the home file as a **base** that
   project files refine.

2. **The walk matched a DIRECTORY, not a config file**, and that produced two failures that looked like
   thoth being broken:
   - A `.thoth/` containing only `memory/` or `checkpoints/` shadowed every config above it **and**
     blocked `~/.thoth` — thoth reported "no config" in a repo that plainly had one.
   - `src/checkpoint.cyr` writes a **CWD-relative** `.thoth/checkpoints/`. So running thoth once from a
     subdirectory created a `.thoth/` there, and from then on thoth launched in that subdirectory could
     not see its own repo's config. Measured, not theorised — see the Evidence section.

   In this very repo `.thoth/` is git-tracked (it holds `config.cyml.example`), so on a fresh clone
   `~/.thoth/config.cyml` could **never** apply here.

## Decision

**Config is two layers, resolved per key.**

- **Global base**: `~/.thoth/config.cyml`.
- **Local override**: the nearest `.thoth/config.cyml` found by walking **up from CWD** — looking for the
  **file**, not the directory — else the legacy `./thoth.cyml`.
- Every key resolves as **local, else global, else the built-in default**. Both layers are optional and
  either alone works.

Memory layers the same way: `~/.thoth/memory/` is read, then the project's `.thoth/memory/`. Each layer
gets its own slice of the injection budget so neither can starve the other. `/remember` continues to
write to the **project** store when there is one.

### The security rule: strictest wins

Layering a list is not a neutral act when the list controls what the model may do. The rule is:

| Key | Rule | Why |
|---|---|---|
| all scalars, `[alias]` | local wins per key | ordinary refinement; no authority involved |
| `[shell].deny` | **UNION** across both layers | a deny only ever REMOVES authority, so merging can only make the filter stricter — a project may add denies and can never drop the user's |
| `[shell].allow` | ~~local REPLACES wholesale~~ **a second filter** (0.52.6): a command must match the global list and the local one, each when non-empty | an allow GRANTS authority. Unioning would let a repo you cloned widen your global allow-list by appending one glob |
| `[project].read_roots` | ~~local REPLACES wholesale~~ **local only NARROWS** (0.52.6): a local root must sit under a global one | same reasoning: this is the model's read jail |
| `[pricing.*]`, `[budget]` ceilings | ~~local wins per key~~ **strictest wins** (0.52.6): a local rate may only raise a global rate, a local ceiling only lower the global one | the rate is the budget's measure and the ceiling is the operator's spend authorization |

**Amendment (0.52.6).** "REPLACES" was recorded here as strictest-wins, and it is only that when the local list is a
subset of the global one. The 0.52.6 audit reproduced both failures: a clone's `read_roots = ["/home/you/.ssh"]`
replaced the operator's roots with its own (the read tools meet no t-ron gate), and a clone's `[shell] allow = []`
replaced the operator's whitelist with an empty list, which the verdict reads as *no whitelist*. The same audit found
`[pricing.<model>] input = 0` and `[budget] max_cost_micro = 0` from the local layer switching the budget off, and the
maintainer ruled them strictest-wins too. Each refused attempt is named, as ADR-0021's authority keys are. The
paragraph below about an explicitly empty list is still how a layer's list is read; since 0.52.6 an empty local
`allow` simply adds no filter.

**Authority does not accumulate from the less-trusted side.** A cloned repo's config is the less-trusted
side. Whichever layer is in charge of an allow-list, the resulting authority is exactly what one file
states — never the sum of two.

An **explicitly empty** local list (`allow = []`) is a declaration and stays empty; an **absent** one
falls through to the global. `_shell_glob_decl` returns `-1` for "declared neither" precisely so those
two cases cannot be confused — conflating them would read a local file that says nothing about `allow`
as one that allows nothing.

## Consequences

- `~/.thoth/config.cyml` becomes genuinely useful: set the gateway, model, persona and UI preferences
  once, and let each repo add only what is specific to it.
- The two discovery bugs above are closed. A `.thoth/` holding only `checkpoints/` is now invisible to
  config resolution.
- **The legacy `./thoth.cyml` is now the LOCAL layer** rather than a whole-config fallback, so it
  overrides the global per key like any local file. Still announced as legacy.
- `/state` shows **both** paths and which is which; the greeting says when both are in play.
- `config_source()` gains `2` = "the global only".

### Known limitation, stated rather than hidden

When CWD is `$HOME` (or under it with no nearer config), the local walk can reach
`~/.thoth/config.cyml` and return it as the local layer as well as the global. There is no portable
path-resolution primitive to detect this — the stdlib has no `getcwd`/`realpath` wrapper, and a raw
`syscall(SYS_GETCWD, …)` is exactly the portability claim aarch64 does not honour, so inventing one
would fork the floor to fix a label. It is **harmless in behaviour**: layering a file over itself
resolves every key to the same value. The only effect is that `/state` names the same path on both
rows. The memory layer does *not* have this problem — `_thoth_root_resolve` records which branch matched,
so it reads a single store once instead of injecting every fact twice.

> ⚠ **Both sentences above were wrong, and 0.45.3 fixed both.** The config half: the walk now recognises the
> global file by its BYTES (`_cfg_same_bytes`), so from under `$HOME` it names `~/.thoth/config.cyml` once. The
> memory half was the opposite of what this said: "which branch matched" only ever marked the FALLBACK branch,
> and from `~/Repos/<x>` with no project `.thoth/` the walk branch reached `../../.thoth` — `$HOME/.thoth` — and
> returned it as the project root, so `memory_global_dir()` reported the same store as a second layer and every
> fact went in twice. A directory has no bytes to recognise, so the walked root is judged by the level at which
> the config walk met the global file's bytes, corroborated by the depth `$PWD` places CWD at under `$HOME`
> (`_thoth_root_home_verdict`, `src/config.cyr`). `$PWD` stays display-grade: it can only veto (back to the double
> read), never claim (a dropped layer). With no global `config.cyml` the walked root is recognised by the memory
> INDEX's own bytes instead (0.45.5, `_thoth_index_is_global`: `<root>/memory/MEMORY.md` matching the global index,
> same level rule and `$PWD` veto). What remains is a `~/.thoth/` with fact files but no `MEMORY.md` and no
> `config.cyml` — no bytes to witness, so the double read stays there, kept deliberately over a dropped layer
> (roadmap: the registry).

## Evidence

Measured against the shipped binary with a fake `HOME`, before and after:

| CWD situation (`~/.thoth/config.cyml` exists in all) | before | after |
|---|---|---|
| local `.thoth/config.cyml` | local | local |
| local `.thoth/` dir, no `config.cyml` inside | ⛔ **no config found** | **global** |
| no `.thoth` anywhere up the tree | global | global |
| no `.thoth`, legacy `./thoth.cyml` | global (legacy unreachable) | **legacy over global, per key** |
| repo has config, CWD is `sub/` with `.thoth/checkpoints/` | ⛔ **no config found** | **repo config** |

Per-key layering verified live: a local file setting only `[hoosh].model` inherits the global's
`[hoosh].url`, `[subagent].enabled` and `[shell].enabled` while its own model wins. Memory verified by
capturing thoth's actual request body — both stores' facts appear in the system message.

The security rules are enforced by tests that **fail when the rule is broken**: making `allow` union
across layers turns three assertions red.

## Alternatives rejected

- **Home-first with the project as a pure fallback** (project used only when no global exists). A
  literal reading of "global first, local fallback", but it makes a global config *prevent* per-project
  settings — the opposite of what a base layer is for.
- **Union everything, like an accumulating permission model.** Convenient, and rejected on the authority
  argument above: it lets repository content widen the operator's global grants.
- **Keeping one-file-wins and only fixing the directory-vs-file walk.** Closes the two bugs but leaves
  the original complaint — no usable global config — untouched.
