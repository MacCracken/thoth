# Going through the not-verified list

How to prove a claim where it lives: on a real provider, on iron, on another OS, at scale. Each section is a run that was done and can be repeated, and the
results are in `state.md`'s Targets section. Rerun a section when its lane or the spine moves. What a run finds joins the next cut, with a test.

The hosts are `ecb` (an Apple Silicon Mac), `cass` (Windows 11 x64) and `pi` (a Raspberry Pi on aarch64 Linux). All three are SSH hosts.

## Before any row

Build the binary under test on the tree under test:

```bash
cyrius build src/main.cyr build/thoth
```

Copy the tree to another host like this, so a local config never leaves the machine:

```bash
rsync -a --delete --exclude /build --exclude /.thoth/config.cyml ./ ecb:thoth-verify/
```

- **Anchor both excludes.** `--exclude /.thoth/config.cyml` keeps your local config home and `--exclude /build` skips the build output. Without the leading slash they also drop the tracked
  fixtures `tests/fixtures/home/.thoth/config.cyml` and `tests/fixtures/map/build/`, and about a dozen rows then fail with no fault in the code.
- **A tree with no `.git` runs a few assertions fewer.** Copy `.git` too, with `HOME` set to an empty directory, for a run comparable to the release's.
- **An empty `HOME` hides the toolchain from `cyrius test`,** and a copy of tracked files has no `build/`, where the tests write. Set `CYRIUS_HOME=$HOME/.cyrius` first and `mkdir build` in the copy, or the failures are the harness's.
- **Hold stdin both ways for a final suite run:** closed with `</dev/null`, and open through a FIFO. Then once more under a parent that reaps nothing but its own child, as a CI runner's init does late: a
  dozen lines of Python that call `prctl(36, 1)` (PR_SET_CHILD_SUBREAPER), fork the suite and `waitpid` for it alone. A process-group check that a zombie passes fails there and nowhere else. Never use `nohup … &`: it makes the shell
  ignore SIGINT, and a test then fails on the harness.
- **A failed build leaves the last binary where it was,** and running it reports the last tree's numbers. Check the build's exit, or build to a name that does not exist yet, before trusting a count.
- **Under a sandboxing agent,** a compiled binary's local TCP needs the sandbox off.
- **A project under your real home walks up into your real `~/.thoth`,** whatever `HOME` says, and takes it as a local layer. Keep a lab outside `~`: `/var/tmp` is on disk here.
- **Wait for a stub to answer before driving thoth at it.** `curl -s http://127.0.0.1:PORT/v1/health` is enough. A cold Python on the Mac has
  lost that race.
- **Keep the old binary** in scratch and A/B every live claim against it. `/proc/PID/io`'s `syscw` counts write calls where there is no strace. Tell builds apart by hash, not size: cyrius binaries page-align, and three different builds once had the same size.
- **A wrapper can hide a signal bug.** `timeout(1)` gives its child a clean ignored-signal mask: an ignored SIGPIPE in the shell is gone under it, and an ignored-SIGCHLD regression read as
  cleared under `exec timeout 20 thoth`. An agent's Bash tool hands every child an ignored SIGPIPE. Run a signal repro without the wrapper, against a control binary.
- **Hold stdin open with a FIFO, not `sleep N |`.** A stray `sleep` breaks `ptydrive.py`'s `gone sleep`. Kill strays by pid, never with `pkill -f` or `pkill -x`.
- **A config file with `---` fences reads as no config at all,** so an A/B on it shows nothing.
- **Two copies of one suite share files in `/tmp`,** by fixed names, and running them at once fails a few checks at random, or crashes one. Different suites can run side by side. For copies of the same one, give each its own `/tmp`: `bwrap --dev-bind / / --tmpfs /tmp build/t`. `root's are accepted` fails under it, because the sandbox shows root's files as nobody's.
- **Two copies of a live driver can run at once.** Each takes free ports and makes a lab of its own, `/var/tmp/thoth-<driver>.XXXXXXXX`. A clean run removes it. A failed one prints `the lab is kept at …`, and the next run of that driver removes it, so look at it first. To choose the place, and keep the lab whatever the result, set `THOTH_TURN_LAB`, `THOTH_PREVIEW_LAB`, `THOTH_SETU_LAB` or `THOTH_ACP_LAB`; a second run is refused there while the first goes.

## V-1 — The real spine

Build hoosh, daimon, bote and mneme at their tags in a scratch copy, and point `AGNOS_STACK_HOME`, `HOOSH_DIR`, `DAIMON_DIR`, `BOTE_DIR` and `MNEME_DIR` at it, so your repos and
`~/.agnos-stack` stay as they are. Do not pass daimon `--version`: it has no such flag and starts serving. Stock `hoosh.cyml` caps its default budget pool at 100,000 tokens, which about fifteen turns
exhaust, so raise `[[budgets]]` in the copy.

```bash
scripts/stack.sh up
```

```bash
scripts/stack.sh status
```

Use a real model id from `GET /v1/models/catalog`, and run outside any checkout so a repository's local layer cannot override the config.

| Claim | Drive it | Passes when |
|---|---|---|
| W-6, the blocking path | `[hoosh].stream = false`, a task making two parallel `read_file` calls (haiku goes one at a time; sonnet will do both) | Every round is accepted. A pairing fault is a 400 from the provider |
| W-6, a delegated child | `[hoosh].stream = true`, a task that delegates (children take the blocking path) | The child's rounds are accepted, with normalized calls |
| W-10 | A project holding `printf 'caf\xe9 \xff\xfe end\n' > bad.txt`, and a task that reads it | A reply, not a 400. The request carried U+FFFD |
| T-3 | `/remember` a fact, then ask for it in a new session | Recall arrives redacted and guarded, and only from a global `[daimon].url` |
| T-3, the pin | Re-register `mneme_search` with a changed description (`POST /v1/mcp/tools`), then a new session's first turn | `--logs` shows the withhold and no `authz tool=mneme_search`, and the model does not know the fact |
| The spine moved | `/models`, `/tools`, a streaming turn with usage, a stop | Each still works against the newest hoosh and daimon |

Run `thoth --logs FILE` throughout, so a failure has its record.

```bash
scripts/stack.sh down
```

## V-2 — The project map's effect

In the same bring-up, give a real model the same ten navigation tasks in a project of a few hundred files, once with `[project].map = true`
and once with `false`:

```bash
grep -c list_dir run-map-on.log run-map-off.log
```

Report `list_dir` calls per turn, and the bytes the map added per round. To compare the map's role, run a binary from each side of 0.54.3 on the same tasks. A task's tokens swing widely, so three runs say more than one.

## V-3 — A large repository

Generate the tree on disk, not on tmpfs, and outside your home. `/tmp` is tmpfs on this machine.

```bash
python3 -I -c "
import os,subprocess
r='/var/tmp/thoth-big'
for d in range(1000):
    p=f'{r}/d{d:03}'; os.makedirs(p,exist_ok=True)
    for f in range(100): open(f'{p}/f{f:02}.txt','w').write(f'{d} {f}\n')
subprocess.run(['git','init','-q'],cwd=r); subprocess.run(['git','add','.'],cwd=r)
subprocess.run(['git','-c','user.name=v','-c','user.email=v@example.invalid','commit','-qm','tree'],cwd=r)"
```

Drive thoth in it against `scripts/live/stubhoosh.py`, with `scripts/live/ptydrive.py` for the TUI:

- time to the first frame, and a turn's wall time (the git walk runs in a child, so neither should see it);
- `/tree`, the `search` tool and the project map, each of which must finish, stay bounded and name any cut;
- RSS over ten turns;
- a long session's save on this disk: 200 turns of 4 KB each. The store holds a bounded history, so per-turn time should stay flat.

Remove the tree afterwards.

## V-4 — aarch64 on iron

```bash
for s in core agent tui gui render; do cyrius build --aarch64 tests/thoth_$s.tcyr build/a64_$s; done
```

```bash
rsync -a --delete --exclude /.thoth/config.cyml --exclude 'build/live' ./ pi:thoth-verify/
```

```bash
ssh pi 'cd thoth-verify && for s in core agent tui gui render; do build/a64_$s </dev/null 2>&1 | tail -2; done'
```

```bash
ssh pi 'rm -rf thoth-verify'
```

The `rsync` above carries `.git`. Run with `HOME` set to an empty directory, and expect the release's counts plus two. The Pi has 1.8 GB of memory and about 4 GB free. Remove
`build/a64_*` here when done.

The Pi drops off the network mid-`rsync`, and a half-synced tree fails with false numbers. Add `--timeout=30` and retry until it exits 0. It also caught test windows and kill deadlines too tight for a slow host, so read a timeout failure there as a finding.

## V-5 — macOS under attack

Use the pinned toolchain through a private `CYRIUS_HOME`. Non-interactive SSH on `ecb` has no cyrius on `PATH`, and the private home leaves its own `~/.cyrius/current` alone:

```bash
ssh ecb 'export CYRIUS_HOME=/tmp/cyrius-pin-6724 PATH=/tmp/cyrius-pin-6724/bin:$PATH; cd thoth-verify && mkdir -p build && cyrius build src/main.cyr build/thoth && python3 -I scripts/live/hostile-wire.py build/thoth'
```

`ecb` cannot reach GitHub, so `cyrius install` and `cyriusly install` both fail there. If `/tmp/cyrius-pin-<version>` is gone, ship the toolchain from this machine:

1. `git -C ~/Repos/cyrius archive <tag>` into scratch, copy `~/.cyrius/versions/<tag>/bin/cycc` to its `build/cycc`, and run `sh scripts/build-macos-arm64-tarball.sh <out>`.
2. `scp` the tarball to `ecb` and unpack its `bin`, `lib` and `VERSION` into `~/.cyrius/versions/<tag>/`. Never touch `current`.
3. Run `xattr -c` and `codesign --force -s -` on every non-`.sh` file in `bin`. The binaries are cross-built unsigned, and macOS kills them on first run with exit 137, which looks like a crash.
4. Build the private home:

   ```bash
   ssh ecb 'V=6.7.24; P=/tmp/cyrius-pin-6724; mkdir -p $P; ln -sfn ~/.cyrius/versions/$V/bin $P/bin; ln -sfn ~/.cyrius/versions $P/versions; echo $V > $P/current'
   ```

The stock wrapper runs `$CYRIUS_HOME/bin/cycc`, not the pinned one. Pointing `CYRIUS_HOME` at `~/.cyrius` runs whatever `current` is, and the errors look like source faults (`expected identifier, got reserved keyword 'f64_le'`). Pointing it at a version directory looks for `versions/<V>/versions/<V>/lib`.

macOS has no signalfd, and signal 10 is SIGBUS there.

A clean run prints the scenario count, no `!!` line, and exits 0. Then, by hand, the attacks the 2026-11-05 audit ran on Linux:

- `yes &` through the `shell` tool: the job dies at its next write;
- a command swapping a FIFO into the capture's place: thoth keeps its deadline;
- a FIFO in the tree, reached by `read_file`, `search`, `edit` and `@`;
- a `[session].file` that is a link, one at 0644, and one owned by someone else;
- a killed thoth, which leaves no process of a running command.

macOS has the line tier only, so the TUI's attacks do not apply there. `/read` is not jailed and is not meant to be: it is the operator's own command, printing to their terminal, and
nothing goes to the model.

## V-6 — Windows past `--version`

The lane stops on nine names in vendored bundles, none of them reached by a thoth call. Build a throwaway PE in a copy of the tree, never in the checkout, with
this block above the first `include` in `src/main.cyr`:

```
#ifdef CYRIUS_TARGET_WIN
enum WinStubNames { SIGHUP = 1; SIG_BLOCK = 0; SIG_SETMASK = 2; SYS_GETEUID = 107; SYS_FCHMOD = 91; SYS_GETCWD = 79; O_CLOEXEC = 524288; O_NONBLOCK = 2048; }
fn sys_fstat(fd, st) { return 0 - 1; }
#endif
```

```bash
cyrius build --win src/main.cyr build/thoth.exe
```

```bash
scp build/thoth.exe cass:thoth-verify.exe
```

`cass` answers in PowerShell 5.1, so send bare PowerShell in single quotes and do not nest `powershell -Command`:

```bash
ssh cass '& .\thoth-verify.exe --version; Write-Output ("exit=" + $LASTEXITCODE)'
```

Reach a stub gateway on this machine through a reverse tunnel, with `-R 18194:127.0.0.1:18194`, and write the drive as a `.ps1` file that is copied over and run with
`powershell -NoProfile -ExecutionPolicy Bypass -File`. Set `HOME` for the run, or the global layer is not found. Drive `--events` with the stub's `read:` and `run:`, with a policy that allows `thoth_shell`, since a
confirm cannot be answered there. Never pass `read: CON`: it hangs the run. A one-shot there cannot read its task from a pipe, so it goes on argv: write each command line into a `.cmd` file, which passes it to the program as written, with `\"` inside the
quoted task. `edit` stops at reading the file's size in this build (`xstat` is not routed), so a write can be driven only as far as `create_file`'s refusals. An unrouted syscall exits `-1073741795`. The roadmap's waiting table says what must land before anything ships on PE. Remove the
executable from `cass` when done.

## V-7 — Six files no auditor read

Done on 2026-11-05: `src/mpick.cyr`, the store half of `src/toolpin.cyr`, `install.sh`, `scripts/live/wlkit.py`, `scripts/live/pngtool.py` and `scripts/gen-splash.sh`. For the next ones, read them as
the audit read the rest: one area, a frozen copy of the tree, and a reproduction before anything is filed. Findings go in a dated file under `docs/audit/`.

## V-8 — A provider gone quiet behind hoosh

Done at 0.54.4, on hoosh 2.10.0. Run a private hoosh with one Ollama route at `scripts/live/silentprovider.py`, which sends one token and stops:

```bash
python3 -I scripts/live/silentprovider.py 18212
```

Its config is `[server]` with a free port and `health_check_interval_secs = 0`, plus `[[providers]]` with `type = "Ollama"`, `base_url = "http://127.0.0.1:18212"`, `models = ["silent*"]` and `catalog = "static"`. `curl -sN` against it shows a data frame, then `: keep-alive` every 15 s. Point a lab `HOME` at it with `timeout_ms = 18000` and run `thoth -p`: the deadline must end it within a second, and an older thoth stays hung until hoosh's own 300 s. `stall: <n>` in `scripts/live/stubhoosh.py` is the same shape with no hoosh, for the paths this does not reach. It sends a comment every 500 ms.

## V-9 — Tool pins against a real daimon

Done at 0.54.4, on daimon 2.5.5. `daimon serve PORT --data-dir DIR`, register a tool with `POST /v1/mcp/tools`, and run `thoth -p` once so it pins. Re-register the same name with a new description, then run with the store deleted, and again with garbage in it. Read the verdict off the wire: `scripts/live/stubhoosh.py` prints a `TOOL name | description` line for every tool a request advertises. The swapped description must not appear, the other tools must, and a refused store must be left as it was. `daimon --version` starts a server: its verb is `daimon version`.

## V-10 — An editor's client

`scripts/live/acp-drive.py` plays a hostile editor against a real `thoth acp`, launched from a directory that is not the session's. It covers the
handshake, permissions and every refusal, cancels at each wait, garbage lines, a client that vanishes, and a reader that closes its pipe. Every line
on stdout has to be one strict JSON-RPC object in its ACP shape.

```bash
THOTH_ACP_SCHEMA=/path/to/schema.json THOTH_ACP_DAIMON=/path/to/daimon python3 -I scripts/live/acp-drive.py "$PWD/build/thoth"
```

`THOTH_ACP_SCHEMA` is ACP's published `schema.json`, for example from the `@agentclientprotocol/sdk` package under `schema/v1/`. The driver reads it as
data, with its own checker, so nothing from the package runs. `THOTH_ACP_DAIMON` adds a tool from a real daimon. On AGNOS:

```bash
THOTH_HOSTILE_ONLY=acp ./scripts/agnos-run.sh --hostile
```

That is a ring-3 client in `tests/agnos/hostile.cyr`, the `A` row, which keeps stdin open across the conversation: the end of a client's stream ends a turn. It lists, loads
and resumes the session it made.

An edit's diff (0.62.1): the driver allows one edit, rejects another and makes a new file, and holds each permission request and each finished call to the diff it should carry.
Slash commands (0.62.2): the driver checks the list a session is told, runs `/rewind`, `/rewind last` and `/diff`, has `/tools trust` refused and `/quit` go to the model,
and edits a file in a second project, which 0.62.1 refused. On AGNOS the `A` row ends with `/context`.
The model's question (0.62.3): an editor with forms picks, types, declines, stops with the form up, answers too late and leaves; one without forms is sent none. The same steps
fail twelve times on 0.62.2. On AGNOS the `A` row answers a form.
On AGNOS, the `A` row's create waits for the diff in its permission request.
The `session_start` hook (0.63.2): `initialize` is answered while a hook still runs, the hook is over before anything else is done, and SIGTERM stops it. At rest, SIGTERM is seen in a fifth of a second. On AGNOS, `--tui` has hooks
in its config, and `/state` says that none of them runs.
What the agent does while nobody asks it anything (0.63.2): the `A` row looks at its state fifty times. From agnos 1.58.0 it has to be asleep in nine looks of ten. On an older kernel, and in
the row that leaves it at the console, it polls, and may use next to no CPU. The report has a line for each.

Kept sessions (0.62.0): the driver's last section runs two processes on one `[session].file`. The first makes a session and prompts it, and the second lists, loads,
prompts and resumes it, and a relative store is refused. Once a release, check the store across surfaces by hand, with `ptydrive.py` and two binaries. A TUI conversation, then an
editor session, then the TUI again must resume its own conversation and list the editor's. `/switch` to the editor session in the TUI and add to it, and a load in the editor must
show what was added. The last release must read the store, and once it saves, the editor sessions leave the list, with their conversations kept.
The model and the persona (0.62.4): the driver chooses both and reads in the stub's log (`AS <model> | …`) what each request ran as. It holds the gateway's list back for three seconds, chooses during a turn,
moves the configured model under a session, and opens one session in two processes. `STUB_CATALOG` names the file the stub's list comes from. On AGNOS the `A` row chooses a persona.
What a session holds and has cost (0.62.5): the rates make every reply two cents, so the driver knows each sum. It holds the reported size of a session against the bytes of the request that follows (`SIZE` in the stub's log), spends on
one session from two processes, delegates, stops a turn, compacts, and reads a store without the record. `uncounted` is a reply with no usage. In the check across surfaces, the terminal's part must be in the editor's sum, and after the
last release has saved, the cost must read as unknown.

## V-11 — The real providers

A scripted gateway answers what its author expected. The first run of this one, on 2026-12-20, found that every OpenAI model from GPT-5.2 up refused hoosh's requests, on three rules no stub had.
Build hoosh and daimon at their tags, then:

```bash
python3 -I scripts/live/real-providers.py --thoth "$PWD/build/thoth" --hoosh ../hoosh/build/hoosh --daimon ../daimon/build/daimon
```

It costs a few cents. `--only loop,edit` picks scenarios, and models can be named after the options. `theirs` marks a refusal that is the provider's own business, such as an account with no credit. Keys go from `AGNOS_KEY_FILE`
to hoosh's environment and nowhere else. Run it when hoosh moves, a provider adds a model, or a request's shape or a tool's description changes, and A/B a surprise against the last release's binary.

## V-12 — The front of a request

Whether a provider's cache is of any use. No key and no cost: thoth and a real hoosh, in front of a stand-in for Anthropic that caches by its published rules.

```bash
python3 -I scripts/live/cache-front.py --thoth "$PWD/build/thoth" --hoosh ../hoosh/build/hoosh
```

Run it when anything is added to what the model is sent, or hoosh moves. V-11's `cache` scenario asks the real providers for their own count.

## V-13 — A running turn within reach

Whether what is typed during a turn reaches the model, whether every surface can stop one, whether a reply that broke off or was refused says so in the TUI and to a script, whether tokens and cost are told as
the whole only when they are, whether a provider that wants the model's thinking back gets it, whether a turn without tools is asked again when its provider refuses the cache field or the length, whether a background job is read, stopped and ended with the session, whether a session ended by SIGTERM, SIGHUP or a closing terminal is saved, runs its hook and leaves nothing running, also as a job in the background, with an output nobody reads and with no descriptor left for the event loop, whether a `session_start` hook runs under the greeting, before the gateway is asked, can be stopped and is seen to fail, and whether a slow gateway's answer leaves an open search and an open model picker as they were. No key and no cost: the real TUI and line REPL in a pty, against `scripts/live/stubhoosh.py`.

```bash
python3 -I scripts/live/turn-drive.py
```

On the Mac, which has the line tier only, `--line` runs the REPL's signals (kqueue there, a signalfd on Linux) and the jobs:

```bash
ssh ecb 'cd thoth-verify && python3 -I scripts/live/turn-drive.py --line build/thoth'
```

The window by hand, with `scripts/gui-live.sh`: `slow: x`, then type and Enter while it streams (the composer's right end counts the queue), then `esc` (the line comes back before the draft). With `[shell].enabled`, a
`round: [["shell", {"command": "sleep 3"}]]` and a line queued while it runs: the line is drawn under the tool's card and answered in the same turn. On AGNOS, `--tui` types into a silent stream through the console's own keys.

`proc` and `gone` in a step script match any process of that name, and another program's `sleep` passes or blocks them. Wait with `args` on a command line that is the run's own (`args sleep 70123 10`), with `there` on a file, or on what the screen says.

A new check must not have to win a race against a sleep: it holds on an idle machine and fails on a busy one. Let the hook or the tool run `sh LAB/hold FILE` from `scripts/live/lab.py`, and write `FILE` once the check has looked. A step that times out fails the run by itself, under `every step came to what it waited for`. Try it beside three spinning processes a core.

## V-14 — A change seen before it is approved

Whether an edit's change stands with its question on every surface, whether the answer can be typed and the change paged while it waits, and whether a file changed meanwhile is left alone. No key and no cost: the real TUI and line REPL in a pty, against
`scripts/live/stubhoosh.py`.

```bash
python3 -I scripts/live/preview-drive.py
```

On the Mac, `--line` runs the REPL's half, the preview printed before its question and `/diff`:

```bash
ssh ecb 'cd thoth-verify && python3 -I scripts/live/preview-drive.py --line build/thoth'
```

The `changed` scenario uses ptydrive's `write` step, which puts a file in place between two keys. The window by hand, with `scripts/gui-live.sh` and `[edit] enabled = true` in the launched
home: an `edit` round draws its hunk in the question's card; a `create_file` of 120 lines pages with `key pgdn`, and the footer says so. On AGNOS, `--tui` types an answer on its own row and erases it.

## V-15 — The window over setu

Whether the window works on AGNOS's desktop, and whether it stands up to a compositor that does not behave. Two drives, one window.

On Linux a script plays the compositor. It sends what a real one seldom does: a lost release, a size no buffer can hold, records for another surface, a socket that closes in the middle of a turn. It also reads once a frame, as the real one does, while an edge is dragged, sends the window the three signals that close it, and stops reading. It holds a hook open while a line and a `/quit` are entered, and keeps the gateway waiting. Twenty-five checks, as many at once as there are cores, in under a minute:

```bash
python3 -I scripts/live/setu-drive.py
```

An aarch64 build runs under qemu through a one-line wrapper that calls `qemu-aarch64 BINARY "$@"`; name the wrapper instead of the binary.

The `idle` check compares the cost of a beat of the owl's eye with the cost of a whole redraw on the same machine, so it holds on a slow one too. The `focus` check compares the window that has the focus with the same one without it: there, not one frame may come. Both print their figures.

On Wayland, count the frames through the relay: `THOTH_LIVE_PROXY=1 scripts/gui-live.sh launch NAME`, then the lines `C->S obj=8 op=6` in `proxy.log`, one for each. An eye that beats costs the compositor more than it costs thoth, so read Hyprland's own share of a core too, some ten seconds after its start: its banner is dear.

On AGNOS it is the real one. `--gui` boots two machines side by side, each with the aethersafha desktop, and drives them from QEMU's keyboard and mouse, in about two and a half minutes:

```bash
./scripts/agnos-run.sh --gui
```

- **Text is found by its glyphs, one colour at a time** (`scripts/live/glyphs.py`). A string drawn in two colours is never found, such as the prompt with what follows it, or a name and its value in the status strip. Neither is a string with the pointer on it.
- **It needs aethersafha 0.19.9 or newer.** An older one leaves thoth's window on the screen and does not say how thoth ended, and before 0.19.3 one Ctrl+Q was enough to quit. `AETHERSAFHA_BIN` names one to use as it stands.
- **aethersafha prints some lines once per run.** `sent SETU_CLOSE to its client` is one: later closes are seen on the screen only.
- **The desktop draws about six frames a second there,** so wait for what a key does instead of reading the next screen.

## The ring-3 smoke

This is not a table row, because every release runs it. `--private` builds the selftest kernel in a throwaway copy of the agnos tree, so the operator's own `build/agnos` is
never replaced:

```bash
./scripts/agnos-run.sh --private
```

The same copy shape runs any other `--agnos` binary, through `agnos/scripts/smoke/basestack-run-smoke.sh ELF EXPECT NAME`.

agnos refuses to build its kernel when the default toolchain is not its own pin (6.7.18 at 1.57.20), and every lane then ends in a SKIP. Give the run a private home at agnos's pin, and leave `~/.cyrius/current` alone. thoth still builds with its own: the wrapper takes each manifest's pin from the same `versions`.

```bash
P=/var/tmp/cyrius-pin-6718; mkdir -p $P; ln -sfn ~/.cyrius/versions/6.7.18/bin $P/bin; ln -sfn ~/.cyrius/versions $P/versions; echo 6.7.18 > $P/current
```

```bash
CYRIUS_HOME=/var/tmp/cyrius-pin-6718 PATH=/var/tmp/cyrius-pin-6718/bin:$PATH ./scripts/agnos-run.sh --private
```

Rung 2 runs beside it, on the same terms. `--turn` builds hoosh and daimon `--agnos` in copies under `build/agnos-spine`, builds a plain kernel in a private copy, and hands all of it to `agnos/scripts/smoke/spine-turn-smoke.sh`:

```bash
./scripts/agnos-run.sh --turn
```

`HOOSH_BIN` or `DAIMON_BIN` names a binary to use as it stands, which is how to test a candidate. The runner's gates read the guest's console and the provider's log, so a tool round counts only if its result reached the model. A failed run keeps its private copy, with both logs in `build/agnos-private.*/build/spine-turn-smoke-logs/`. `--logs` on a guest writes to the image: read it back with `debugfs` on the ext2 partition, which starts 33 MiB in.

The hostile pass runs the same way, and belongs in every release that touches a file path or the wire:

```bash
./scripts/agnos-run.sh --hostile
```

The TUI has its own lane, and belongs in every release that touches a surface, `src/term.cyr` or a write to fd 1:

```bash
./scripts/agnos-run.sh --tui
```

It boots once and drives thoth from QEMU's keyboard, through the real agnsh: typing, a turn, recall, the chords, the tree and picker, a long reply, Esc in a stream and in a silent one, a confirm, `/quit`, then the other tiers, and a ring-3 emulator on a `#97` channel. A real puka window runs between them. The frame is not on the serial log, so the steps read QEMU's screendump: each cell is matched against the font the kernel draws from, which gives the text, the cursor, and any glyph the console did not have. The PNGs and the text land in `/var/tmp/thoth-agnos-tui`. Look at the PNGs: the text has no colour. On the channel, a frame's rows and a numbered 20 KB reply are checked for losses, the reply against an emulator that looks away for 250 ms at a time.

**An older kernel** is one `git archive` away, and its jail is thoth's own work ([note 005](../architecture/005-a-relative-path-is-not-the-kernels-to-resolve.md)). Run this when `src/util.cyr`'s path seam or a tool's path changes:

```bash
mkdir -p /var/tmp/agnos-1.57.17 && git -C ../agnos archive 1.57.17 | tar -x -C /var/tmp/agnos-1.57.17
```

```bash
AGNOS_REPO=/var/tmp/agnos-1.57.17 SIBLINGS_ROOT="$PWD/.." THOTH_HOSTILE_ONLY=jail ./scripts/agnos-run.sh --hostile
```

The hostile pass boots once and works through the audit's attacks: the 152 wire scenarios, a gateway going silent at each stage, the jail, the capture, the stores and their modes on the disk, an editor's session, and real repositories read through sit. Each run gets its own `HOME` and `PWD` through `tests/agnos/hostile.cyr`, and the verdicts come from the wire, the exit status and the image read back after the run. The report is `/var/tmp/thoth-agnos-hostile/report.txt`. `THOTH_HOSTILE_ONLY=jail` runs one class, about a minute. Every store has a control that must write it: on the first pass the session control wrote nothing, so four "held" session attacks had proved nothing, and sessions now run in the line REPL on a scripted stdin. A scenario added to the kit needs an expectation in `EXPECT`, or a regression only scrolls past.

Run it serially. The harness writes one log per name and overwrites it, so a parallel run can read another's failed boot as its own. To check that a pass means something, give it a wrong expect string and watch it fail.

## A turn that gets stuck or comes back empty

Find out whose bytes are wrong before reading code. This found every "gets stuck" bug so far:

1. **Capture.** Put a logging proxy between thoth and hoosh: a small Python listener that forwards `POST /v1/chat/completions` to `:8088`, writes each request and response to a numbered file, and returns them unchanged. Point a scratch project's `.thoth/config.cyml` at it, so nothing global changes. The files show whether the gateway sent the bad bytes or thoth misread them.
2. **Replay.** Send a captured body with `curl`. This turned a random failure into 3 of 3. Replaying it at the provider directly separates the gateway from the model.
3. **Bisect** the message list, cutting only at complete assistant-and-tool-result groups. A cut inside a group is an invalid conversation and fails for its own reason.
4. **Control for size.** When a failure looks size-shaped, send equal-byte payloads of different token density. 20 KB of `yyyy` and of `word word` passed, and 20 KB of unique hex came back empty, which pointed at the provider's token count rather than the gateway's handling of large bodies.
5. **Flip one thing.** Hold the body constant and change `stream`. That found hoosh's local streaming path dropping `tools`.
6. **Run the real binary on a pty.** `curl` passed while the real path failed, and a one-shot `-p` hides the `tool-call:` and `result:` trace.
