# Examples

Concrete, copy-pasteable ways to use thoth. Setup + the command reference are in
[getting-started](../guides/getting-started.md); the full config format is
[`.thoth/config.cyml.example`](../../.thoth/config.cyml.example).

## 1. Point thoth at a gateway

thoth's config lives in a discoverable `.thoth/` home (like `.git/`). Create
`.thoth/config.cyml` at your repo root:

```toml
[hoosh]
url   = "http://127.0.0.1:8088"     # a running hoosh gateway (`hoosh serve 8088`)
# token = "secret"                   # optional bearer; omit for an unauthenticated gateway
# model = "claude-sonnet-5-5"        # optional default model; omit to let hoosh route (/models lists what it serves)

[daimon]
url = "http://127.0.0.1:8090"        # optional — wires daimon's MCP tools + the agentic loop
```

thoth reads two layers: `~/.thoth/config.cyml` is the global base, and the nearest `.thoth/config.cyml`
walking **up** from wherever you launch it overrides it per key — so you can run thoth from any
subdirectory of the repo ([ADR-0019](../adr/0019-layered-config-global-base-local-override.md); `/state`
shows both paths). Without a
`[hoosh].url` the loop still runs and says so honestly — the greeting states the config
source and whether the gateway actually answers (never a faked `READY`).

## 2. An interactive session

```sh
./build/thoth                        # opens the rich TUI on a capable terminal
```

```
{(o> /seams              which spine seams are wired (the capability ladder)
{(o> write a quicksort in Cyrius with a test     → a coding task; the model drives the turn
{(o> /model claude-opus-5-5   switch the backing model mid-session (routes via hoosh; any id /models lists)
{(o> /read src/main.cyr  print a file (read-only, syntax-highlighted)
{(o> @src/config.cyr how does discovery work?    mention a file → its contents become context
{(o> /git                the working repo — branch, status, per-file diff
{(o> /diff               what changed against HEAD, as hunks (/diff src/x.c for one file)
{(o> /jobs               the background jobs the model started (/jobs 2 shows one's output, /jobs stop 2 ends it)
{(o> /quit               exit (also /exit; Ctrl-X in the TUI, Ctrl-D at the line REPL; Ctrl-C twice at an empty prompt)
```

`--tier=simple` forces the line REPL (e.g. over a dumb terminal); `--tier=rich` forces the TUI.

## 3. Shell citizen — one task, then exit

```sh
thoth 'explain what src/gate.cyr does'           # run one task, print the answer, exit
git diff | thoth 'review this diff for bugs'      # piped stdin is appended to the task
thoth -p < prompt.txt                             # force one-shot; the whole task comes from stdin
thoth -o review.md 'review this PR'               # tee the answer to a file as well as stdout
```

A one-shot turn writes only the answer to stdout (diagnostics go to stderr) and exits non-zero
on failure, so it composes cleanly in pipes and scripts. t-ron confirmation denies in one-shot
(no interactive prompt) — configure a `[tron].policy` to allow specific tools non-interactively.

A policy is a small TOML file, keyed by the agent id thoth authorizes as (`[tron].agent`, default `thoth`):

```toml
[agent."thoth"]
allow = ["fs_*", "web_fetch", "web_search", "thoth_run", "thoth_write"]
deny  = ["danger_*"]

[agent."thoth".rate_limit]
calls_per_minute = 120
```

The agent name must be quoted. `allow` and `deny` are globs. Deny wins, and a tool matching neither is refused. MCP tools authorize under
their own names and thoth's actions under reserved ones: `thoth_run`, `thoth_write`, `thoth_shell`, `thoth_edit`, `thoth_verify`,
`thoth_remember`, `thoth_delegate`. Past the lists, t-ron still applies its size guard, rate limit and payload scanner.
`web_fetch` and `web_search` are bote's tools, hosted by daimon. `web_search` needs daimon started with `BOTE_SEARXNG_URL` pointing at a SearXNG instance.

## 4. CI / scripting — structured output

```sh
thoth --json 'summarize the changes' | jq -r .response     # one JSON object per turn
thoth --json 'summarize' | jq '{model, turns, tokens, cost, uncounted}'
source <(thoth --completion bash)                          # tab-complete thoth's flags
```

The `--json` envelope is `{response, model, turns, tokens?, cached_tokens?, cost?, uncounted?, finish_reason?, reply_cut?, elapsed_ms}`.
The marked fields appear only when known, never faked. `tokens`, `cached_tokens` and `cost` are for the whole turn, delegates included, and are left out
when a reply came with no token count: what the others add up to is a part. `uncounted` says how many had none, so a script that holds `tokens`
or `cost` to a limit looks at it first. `cost` is left out as well when a reply had no price. `turn_end` in `--events` has `tokens`, `cached_tokens` and `uncounted`
by the same rule. `finish_reason` is the provider's word (`"length"` means the reply hit its output ceiling, or that the
model's context window was full), and
`reply_cut` says thoth kept only part of a very long one. A turn thoth
stopped itself prints the same object with an empty `response`, plus `stopped` (`budget`, `iterations`
or `work_set`) and `stopped_why`, and still exits 1. Any other failure, a reply that broke off part way
included, prints nothing to stdout, writes no `-o` file and says why on stderr. With `--events` the `error` line says why too, and
has a `finish_reason` only when the provider gave one.

## 4b. Capturing a session that crashes, hangs, or is killed

```sh
thoth --logs session.log                       # interactive, with a full session log
thoth --logs session.log --log-level trace     # more detail
thoth --logs run.log 'review this project'     # one-shot; stdout stays the answer
```

`--logs` binds the log **before the config is read and before any seam is touched**, so a run that
dies on a bad config, an unreachable gateway or a hang still leaves a record. It is a transcript,
not just a trace — the task, one line per agentic round (with the working-set size), one line per
tool call with its arguments, authorization verdict, wall-time and result size, and the reply:

```
event=turn_start turn=1 model=claude-opus-5-5 max_iters=24 tool_bytes=8439 map_bytes=1187
event=task part=1 of=1 text=review this project
event=round turn=1 iter=1 work_bytes=0 mode=stream
event=tool name=read_file verdict=allow ok=1 ms=0 bytes=3145 args={"path": "README.md"}
event=agent_turn iters=4 result=ok
event=reply part=1 of=2 text=...
```

(Each line carries sakshi's `[<ns timestamp>] [<LEVEL>]` prefix, elided above.) Long values split across `part=i of=n` lines, so a file cut short by a crash loses one chunk rather
than the session. It works in every mode — TUI, line REPL and one-shot — and overrides `[log].file`
for that run. For a readable markdown transcript of a session that ended normally, use
`/save <file>` (`--json` / `--plain` variants) from inside the session instead.

## 5. Make it your own

- **Aliases** — add `[alias]` macros to `.thoth/config.cyml` (`ship = "/run git status"`); an
  unknown `/<name>` expands and re-dispatches.
- **Project memory** — `mkdir -p .thoth/memory`, set `[memory].enabled = true`, then `/remember
  <fact>`; curated facts are injected into each turn (opt-in; see
  [ADR-0012](../adr/0012-memory-seam-omit-until-mneme.md)).
- **Persona / role** — `/persona`, `/personas`, and `/role` switch the avatara archetype and its
  trait-derived role mid-session.
