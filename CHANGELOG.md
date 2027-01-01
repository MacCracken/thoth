# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Changed

- **`scripts/live/agnos-gui.py` knows the smooth pointer of aethersafha 0.21.0**, which is in the colours of the theme, and still the white one of the versions before.

## [0.63.5] - 2026-12-31

**thoth's window goes when thoth does, on aethersafha too.** Since 0.19.9 that desktop closes the window of a program that ends well, as Wayland desktops always did.

### Changed

- **No last frame any more.** On aethersafha thoth drew "thoth has ended - Ctrl+F4 closes this window" and waited up to a second for the desktop to read it. The window goes by itself now, so that Ctrl+F4 closed the next window instead. thoth leaves at once.
- On aethersafha up to 0.19.8 the window still stays, with "(gone)" behind its title, until you close it with Ctrl+F4.
- setu 0.10.0 → 0.13.0 and cylander 0.2.1 → 0.4.0. thoth tells aethersafha that it is done before its window goes, and on AGNOS the window keeps its content while it is resized.
- **`scripts/live/setu-drive.py` and `agnos-run.sh --gui`** hold thoth to it: nothing is drawn after `/quit`, and the desktop reads exit status 0 on a `/quit` and on a close. `--gui` needs aethersafha 0.19.9.

## [0.63.4] - 2026-12-30

### Added

- **The release has `thoth-agnos`, the program for AGNOS**, and `SHA256SUMS` lists it. It had the one for Linux alone, so a package of thoth could not be made for AGNOS. `scripts/build.sh agnos` is a shipping lane now: when it does not build, CI fails.

## [0.63.3] - 2026-12-29

**The window comes from a library now, the one that puka, jalwa and crab open theirs with.** thoth's own Wayland and setu code is gone ([ADR-0031](docs/adr/0031-the-window-is-cylanders.md)). What the window shows and which keys it takes is as it was.

**What changes for you:**

- **On Wayland the window has a frame** where the desktop draws one, and the pointer is your desktop's own arrow, not one of thoth's.
- **On aethersafha the window opens at 960 × 600**, as it does on Wayland. It was 960 × 540. Without graphics memory, where a buffer holds 2 MiB, it is 915 × 572.
- **Dragging the window's edge on aethersafha is smoother.** The picture took a new size at most five times a second, because the buffer before it could be gone too early. It takes each one now.

### Changed

- **`gwindow.cyr` is an adapter of 242 lines over cylander 0.2.1,** which is vendored with takhti 0.1.0 and setu 0.10.0 (was 0.9.1). `gsetu.cyr` is gone. `scripts/sync-cylander.sh` and `scripts/sync-takhti.sh` are new.
- **The suites hold 10,732 assertions,** 189 fewer: the wire formats are tested in cylander.
- **`scripts/live/setu-drive.py`** looks whether a buffer that was replaced is still there, instead of timing how soon the next came.

## [0.63.2] - 2026-12-23

**A config that lost a comma no longer loses your deny list with it, and closing the terminal no longer loses the turn.** This is repair batch 24, checked against hoosh 2.14.2.

**What changes for you:**

- **A missing comma, `=`, bracket or line break in a config no longer loses a guard in silence.** Two `deny` patterns with no comma between them were one that matched nothing. The same goes for a `;` in the comma's place, or a `.` or `:` with a blank behind it, a list in braces, `{"*a*", "*b*"}`, typographic quotes, a no-break space beside a quote or a bracket, a setting behind a `;`, and an `[[entries]]` above your settings. Such a file is damaged now, like one with a quote left open: thoth names the line. Your own file is not used until you have repaired it and started thoth again, so a config that seemed to work with, say, a leftover `"*x*",` on a line of its own is refused now. Of a project's file, what can be read is used: a pattern that is lost there still does not count, but you are told.
- **A project's config that thoth may not read** is named, in an editor's conversation too. It was passed over, and `/state` said there was none. A config in a directory above it is no longer used in its place, nor is the `deny` list there. When its `.thoth` may not even be entered, as after `sudo thoth`, the one above is used, as before.
- **More than 64 patterns in your `deny` or `allow` list** are told. The rest were dropped without a word, and still do not count.
- **What sets nothing is told, and thoth goes on:** a line that is no setting, text behind a value, a setting that is there twice, one below a `---` or an `[[entries]]`, where thoth reads nothing, and an on/off setting that is neither `true` nor `false`, with the value it is taken as. Your own file's come first, and up to 48 are named, not 16.
- **Closing the terminal, or a `kill`, no longer loses the turn.** In the line REPL and in an editor's session thoth died on the spot. Now the turn is stopped and saved, background jobs and a `/run` with all it started are ended, and the `session_end` hook runs. The exit status is 143 for SIGTERM and 129 for SIGHUP. A second SIGTERM, a second or more after the first, ends thoth at once.
- **The line REPL in the shell's background waits for its terminal** and is not stopped by it. `kill %1` ends it in order, and it ends when its shell goes. The full screen started with `&` waits too, and starts at `fg`.
- **A `session_start` hook is seen, and can be stopped.** In the TUI its report was hidden until you left, and a slow one held a blank screen that no key could end. The greeting is up now while it runs, Esc stops it, and what you enter meanwhile is sent after it. The window looks for the gateway after the hook now, as the TUI did, so a hook may start it.
- **A hook that fails says so, with its exit code,** `post_tool` and `session_end` too. A one-shot run and an editor said nothing of any hook: it is on stderr there now, and so is a call that `pre_tool` blocks in a one-shot run.
- **Esc right after Enter stops what you just sent or approved.** It was lost, and a command then ran to its end whatever you pressed.
- **Tokens and cost are the whole, or marked as a part.** When a reply comes with no token count, `--json` leaves out `tokens` and `cost` instead of giving you the sum of the others, and `uncounted` says how many are missing, a delegate's included. In the status bars such a figure ends in `+`: at least this much.
- **With `[hoosh].tools = false`, a conversation no longer gets stuck.** When a provider refused a question because the conversation had grown too long, or because of the prompt-cache field, every question after it was refused as well. thoth now leaves older messages out, or the field, asks again and says so in one line.
- **OpenAI's current models have their tools and their thinking together, with hoosh 2.14.2.** gpt-6-astra and the 6.1-sol to 6.3-astra models take tools at last. From gpt-5.6 up a turn with tools now thinks, which costs more, also when you set no `[hoosh].reasoning`; gpt-5.4 and 5.5 do when you set it. The setting reaches the models on Ollama that think, too.
- **`thoth acp` on AGNOS sleeps while it waits for the editor.** It looked at its pipe 100 times a second for as long as it was open, and beside another program that polls, such as daimon, that took about 40 % of a CPU. This needs agnos 1.58.0: on an older kernel, and typed at the console, it looks as before.
- **The owl's eye beats only while its window has the focus.** Behind another window it stays open and still, and nothing is drawn. An idle window there took 0.35 % of a core here on a setu desktop and 2.4 % on a Raspberry Pi 4. It takes 0.01 % now, 0.03 % on the Pi.

### Fixed

- **A tool call from an OpenAI model that thought for long ended the reply.** hoosh 2.14.1 sends the model's sealed thinking with the call, and thoth gave up on a stream at any one piece over 256 KB, saying that the gateway had closed it. A piece may be as long as a whole reply now.
- **A config saved with a byte order mark** lost its first table. It is read whole.
- **`timeout N thoth`, and a terminal closed over a shell,** cut the `session_end` hook off in the TUI, and `timeout` did in the window.
- **On a Raspberry Pi and other aarch64 Linux,** the TUI at its prompt did not notice a new terminal size, a SIGTERM or a SIGHUP until a key was pressed.
- **A hook or a request that began after thoth was told to end** ran its whole time in the TUI.
- **`nohup thoth`** stays through a hang-up in the TUI, as it did in the line REPL. **Ctrl-C in the line REPL** did nothing while a line had been begun in a pipe. It drops that line and asks before it leaves.
- **"checking hoosh" stayed in the greeting** when you sent a line before a slow gateway answered.
- **When `thoth gui`'s window is small,** a hook's report was cut at the bottom, its exit code first. A longer one pushed out the greeting, where thoth says that a policy, a log or a project's keys are not in force. Both are there now, and the window scrolls.
- **The model picker stays on the screen** when a slow gateway's or git's answer arrives while it is open. The list was painted over until the next key.
- **In an editor,** `initialize` is answered before the `session_start` hook runs: a slow hook could make the editor give up.
- **On AGNOS `/state` says that no hook runs there,** not only `pre_tool`.
- **`/context` said "0 this session" and "nothing sent yet"** when replies came with no token count. It says how many there are, and that `[hoosh].compact_at` does not see them. `/state` advised a price that was already in your config, and the auto-compact's line gave the session's total as what had passed the threshold.
- **With `[hoosh].tools = false`,** a question of over 32 KB that the model refused cost you the conversation before it, and `/context` and the status bar counted messages that are no longer sent.
- **`/compact` says why it failed,** in the provider's words, and of a provider's reason you see up to 767 bytes, not 511: DeepSeek and others say what is wrong last.
- **`/compact` no longer leaves messages out of both the summary and the request.** After a question that was too long, what had been left out to make room for it was in neither, while thoth said that the newest 6 were kept. It is summarized now, and thoth says how many messages are really kept. A `/compact` after one that kept fewer no longer loses the summary.
- **`/retry` and `/edit` after a question that was too long** sent no question when tools were on, and the answer to nothing took the old one's place.
- **A long reply there is no memory left for ended thoth.** The session goes on, says that the reply is not kept, and tells the model that a message is missing. A session file read with too little memory is not written over.
- **A last save that fails** is said on stderr, in the TUI too: that the session file could not be written, or that another thoth held it.
- **The TUI, stopped and continued,** saw a signal and a new size only at the next key.
- **`/save`, `/write` and `/audit export`** refuse a pipe that nobody reads: they waited for ever. A `/reload` that waits for a config that is a pipe can be stopped.
- **In the line REPL, Ctrl-D in the middle of an answer to a question and then Ctrl-C** lost the next line you typed.
- **Your own config, when larger than 32 KB,** as a copy of the example is, was taken for the project's as well from a directory below your home.
- **A project's `./thoth.cyml`, the old name,** was not read below your home once there was a `~/.thoth/config.cyml`, and its deny list was gone with it. It counts again, so a forgotten one does too: the TUI's greeting and `/state` name it. Move it to `.thoth/config.cyml`, or delete it.
- **An editor that does not read thoth's stderr** no longer stops the session once it is full. Lines are lost, and the turn goes on, also with `[log].level` set and no file.
- **While the pointer moved over the window, the owl's eye stood still,** and "Esc again closes the window" stayed past its three seconds.

### Changed

- **`--json` and `--events`:** `tokens` and `cached_tokens` are there only when every reply was counted, and `cost` only when every one was counted and has a price. `uncounted` is new. A script that holds `tokens` or `cost` to a limit should look at it first.
- **What a hook prints is for you and is never sent to the model.** That was always so, and the config example now says it. In the line REPL the hook's report stands under the banner.
- The eye is open while a line runs. It stood at whatever shade it had.
- **Very long output takes longer in the line REPL,** about 0.2 s for each MB on a terminal, because thoth looks for a signal between the pieces.
- **The live drivers:** `turn-drive.py` and `acp-drive.py` end sessions with signals and a closing terminal, `ptydrive.py` has the steps `signal`, `close` and `end`, `setu-drive.py` has checks for the hook and the focus, and `agnos-run.sh --hostile` checks that an idle `thoth acp` sleeps. Two runs at once no longer remove each other's lab or share a port, a busy machine no longer fails them, and `setu-drive.py`, `turn-drive.py` and `acp-drive.py` check five more things about how a session starts and ends. The guest programs are built with cyrius 6.7.24, as thoth is.

### Known

- **A bare list with no brackets,** `deny = *a*, *b*`, still keeps only its first pattern. It is told, and thoth goes on.
- **Some damaged lists still lose a pattern without a word:** a list in a list, `[["*a*", "*b*"]]`, a `&` where the comma belongs, or a `.` or `:` with no blank behind it.
- **Two thoths in one project share their checkpoints:** `/rewind` in one can write the other's file into its own. That was so before.
- **A one-shot run that a signal ends** runs no `session_end` hook, and its `--events` have no `turn_end`.
- **While its terminal takes no output** (Ctrl-S), the TUI sees a SIGTERM only when it does again.
- **With tools, a question that is too long by itself** is sent up to three times, and the conversation before it is no longer sent after that. `/compact` then puts it in the summary.
- **Not yet asked of the real OpenAI, DeepSeek or Ollama** with this hoosh: only of stand-ins that refuse as their documentation says.

### Verified

- 1256 (gui) + 4562 (agent) + 3703 (core) + 1210 (tui) + 190 (render) = 10,921 assertions, 0 failures, on Linux and on a Raspberry Pi. Copies that are no git checkout leave out four of them, and pass with stdin closed, with stdin open and under a parent that reaps nothing, on x86_64 and under `qemu-aarch64`; one check, of a file's owner, cannot pass in the sandbox those runs
  use, and passes outside it. macOS passes natively (10,814). `cyrius test`, run as CI runs it, writes 69 KB and no line over 1,317 bytes.
- **Config files:** 3,348 valid real ones, each also with CRLF and with a byte order mark, and over 40,000 made ones are neither refused nor named. Of more than 200,000 damaged or random ones none ended thoth.
- **With the real hoosh** 2.14.2 and 2.15.2 in front of stand-in providers: replies that break off, are refused or are whole, and sealed thinking of up to 1 MB with a tool call.
- **Signals, a closing terminal, a pipe nobody reads and the shell's background:** `turn-drive.py` and `acp-drive.py` (267 steps), here, on the Raspberry Pi and, for the line REPL, on the Mac.
- **The window:** `setu-drive.py`, 25 checks, here and on the Raspberry Pi; and on Hyprland, a slow `session_start` hook, a line typed under it, and the close button.
- **On AGNOS** (1.58.2, under QEMU): ring 3, `--turn`, `--hostile` (0 flagged, and an idle `thoth acp` asleep in 50 looks of 50), `--tui` and `--gui` pass.
- `hostile-wire.py`, `preview-drive.py` and `cache-front.py` pass here, and the first two on the Mac.
- **The new code was broken on purpose in about 300 ways.** The tests catch all but a few, most of which change nothing that thoth does.
- **Not run:** the real providers, iron, and a real editor.

## [0.63.1] - 2026-12-22

**A reply that broke off no longer passes for a finished one, and a config with a list or a quote left open no longer loses your guards without a word.** This is repair batch 23, checked against hoosh 2.13.2 and aethersafha 0.18.3.

**What changes for you:**

- **Half an answer is called that.** When a provider or the gateway cuts a reply short, thoth says so and why, wherever you read it: the terminal, the window, an editor, a script. In a conversation, what arrived is kept, and no tool call of that step is run.
- **A script gets no reply that broke off.** The text goes neither to stdout nor to the `-o` file, the reason is on stderr, and the exit status is 1. It was 0, with half the text. A reply that reached its output ceiling is still given, with a line on stderr. This needs hoosh 2.13.1 for a remote provider and 2.13.2 for a local one: an older hoosh ends such a reply as if it were whole.
- **An editor is told why a turn failed,** in the words the terminal uses: "the request was refused (HTTP 503): Overloaded, try later" and not "no completion returned". With no gateway set, every front end gives the same reason and says where to set it.
- **A config file with a list or a quote left open is named, with the line.** It used to be read as far as it went: a deny list, a hook or a budget could be gone, and nothing said so. Your own file is not used at all then: repair it and start thoth again, for until then it has no
  configuration. Of a project's file, what can be read is used. On `/reload`, what the file held before stays in use.
- **DeepSeek's thinking models can use tools.** They refuse a request that does not bring their own thinking back, and thoth now sends it. It learns this from a refused request or two each time you start it, and says so in one line.
- **A budget that some replies are not counted against says so,** once, wherever you work, and `/state` says how many are missing. After a switch to a model that sends no token counts, the ceiling stood still and looked enforced.
- **Different notes are no longer taken for the same one.** With mneme, `/remember` and `/bookmark` refused a note when another's first line had the same Latin letters and digits: most second notes in Russian, Chinese or Japanese. A note that is too long to keep whole says so.
- **On aethersafha under Linux, dragging the window's edge no longer closes thoth.** Ctrl+C in the terminal it was started from, or a closing terminal, now ends the window in order, on Wayland too: the `session_end` hook runs and the session is saved.
- **`~/` works in `[session].file` and `[log].file`,** as it does in `[history].file`.

### Fixed

- **A `~/.thoth/config.cyml` that thoth may not read** counted as none: your deny list and budget were gone, and a project's file applied by itself. It is named now, and no turn runs until it can be read and thoth is started again.
- **A `memory_write` that failed** showed as done in the conversation and in `--events`. One that was cut told the model that all of it was saved, and now says how much was kept.
- **In an editor, a directory with no config anywhere took over the settings of the project before it,** `[shell].enabled` included. Such a session is refused, with the reason. So is one where your own config is damaged and the settings in use are another project's.
- **A gateway that goes silent during a turn** is named as that, and not as unreachable. A response that is too long or malformed no longer marks the gateway down.
- **When the output ceiling cuts a round of tool calls,** only the last call is refused as cut.
- **The process that reads a large repository's git status** could run on for some seconds after thoth had ended.
- **A gateway that sends no `total_tokens`** is counted by its parts, and a count of zero is read as no count.

### Changed

- **Words a script may look for** have changed: "the reply was cut off …", "the request was refused (HTTP 429): …", "hoosh returned an error (HTTP 502): …", "[hoosh].url is not set. …". The last two were "hoosh returned an HTTP error 502: …" and "no model backend wired …".
- **`--events`:** an `error` has a `finish_reason` only when the provider gave one.
- **`/state`** says what can be the reason when a model shows no thinking, and which hoosh it takes. **`/dry`** shows the tool calls and results of earlier turns too, as they are sent.
- **A reply names the model that wrote it** in `/save` and in the session file, also when that is the configured one.
- **With hoosh 2.13.2** thinking shows with `[hoosh].stream = false` too, Gemini's shows when `[hoosh].reasoning` is set, and Gemini keeps to `[hoosh].max_tokens`. Its thinking counts in that: raise it if replies are cut short.
- **A fact that 0.63.0 stored in mneme** is stored once more, under its new name, if you `/remember` it again.
- **Delegates get what a turn has:** the repeated request when one is too long, and the provider's reason when it fails.
- `scripts/live/setu-drive.py` has eight more checks: an edge that is dragged, the signals, a desktop that hangs, a large repository.

### Known

- **Not yet asked of the real DeepSeek or Moonshot.** The thinking was checked against a stand-in that refuses as their documentation says.
- **DeepSeek through OpenRouter still stops at its first tool,** and may do so through hoosh's `Anthropic` provider kind. Both are filed with hoosh.
- **Other damage in a config still loses a guard in silence:** a missing comma between two patterns, a line with no `=`, a list with no opening `[`, a file that begins with `---`. It is next on the roadmap. So does a project's file that thoth may not read: it is passed over.
- **A server that ends its streams with neither a finish reason nor `[DONE]`** has every reply called cut off. hoosh sends both; this is about another server in `[hoosh].url`. `[hoosh].stream = false` avoids it.
- **With `[hoosh].stream = false`,** and for delegates, half a reply still passes for a whole one when the provider puts its error beside it: hoosh drops the error.
- **A desktop frame longer than 200 ms** can still lose a window whose edge is dragged. Filed with setu.

### Verified

- 1175 (gui) + 4067 (agent) + 3105 (core) + 1158 (tui) + 190 (render) = 9,695 assertions, 0 failures, on Linux and on a Raspberry Pi. Copies that are no git checkout leave out four of them, and pass with stdin closed, with stdin open and under a parent that reaps nothing, on x86_64 and under `qemu-aarch64`. macOS passes natively (9,590). `cyrius test`, run as CI runs it, writes 64 KB and
  no line over 1,317 bytes.
- **With the real hoosh** 2.13.1 and 2.13.2 in front of stand-in providers, 13 routes: replies that break off, are refused, or are whole. What 0.63.0 answered in full, 0.63.1 answers in full.
- **Config files:** 9,000 with one mark cut out of a list or a quote are all named, and 12,000 valid ones that hold strings over several lines are not. With 27,000 pairs of a damaged project file and a good file of one's own, what is in force is what 0.63.0 had in force.
- **The window:** `setu-drive.py`, 17 checks, here and on the Raspberry Pi; dragged on aethersafha 0.18.3 under Linux, where 0.63.0 was closed in three runs of four; and on Hyprland, a broken reply, a damaged project file and SIGTERM.
- **On AGNOS** (1.58.2, under QEMU): ring 3, `--turn`, `--hostile` (0 flagged), `--tui` and `--gui` pass.
- `acp-drive.py` (230 steps), `hostile-wire.py`, `preview-drive.py`, `turn-drive.py` and `cache-front.py` pass here, and the Mac passes the parts that apply to it.
- **The new code was broken on purpose in more than 300 ways,** and the tests catch every one that changes what thoth does.
- **Not run:** the real providers, iron, and a real editor.

## [0.63.0] - 2026-12-21

**thoth's window opens on AGNOS.** `thoth gui` ran on Linux only, and AGNOS is where thoth is meant to be at home. It now runs on AGNOS's own desktop, aethersafha, with everything the window does on Linux: conversations, the files pane, the authorization card, the mouse.

**What changes for you:**

- **On the AGNOS desktop, press Ctrl+F2 and choose thoth.** From a shell, `aethersafha --spawn thoth` starts the desktop with the window open. `thoth gui` typed at a shell says so, because a window there has to be started by the desktop.
- **The F keys work the panes, on Linux too:** F2 the files, F3 the conversations, F4 the status strip, F5 a reply's reasoning, F6 the theme. The Ctrl chords still work on Linux. AGNOS's desktop keeps every Ctrl chord for itself, so there the window's hints name the F keys.
- **When you quit, the window stays until you close it.** That is how the desktop works. Its input row says that thoth has ended and which key closes it.

### Added

- `thoth gui` on AGNOS, over **setu** 0.9.1, the protocol aethersafha's clients speak. The client is vendored and not rewritten ([ADR-0030](docs/adr/0030-the-window-has-two-backends.md)).
- `$SETU_SOCKET` names a setu compositor on Linux, and the window then uses it in place of Wayland.
- `scripts/agnos-run.sh --gui` drives the window on the real desktop in QEMU, and `scripts/live/setu-drive.py` plays a compositor on Linux.

### Fixed

- **An idle window redrew all of itself eight times a second** to pulse the owl's eye. 0.53.3 meant to redraw the eye alone, but a missing line kept that from ever happening. It does now: on Wayland an idle window takes under 0.1 % of a core. Over setu on a Raspberry Pi 4 it takes 3 %, where it took 18 %.

### Known

- **A maximized window can be smaller than its frame.** Without graphics memory, AGNOS gives a shared buffer 2 MiB, about 960 × 540. thoth draws the largest frame of the right shape that fits.
- **Not yet run on real hardware.** In QEMU the desktop draws about six frames a second, so typing shows with a short delay.
- **Reasoning from an OpenAI-shaped provider does not show,** on any platform: hoosh 2.13.0 passes on Claude's and drops theirs. Filed with hoosh.

### Verified

- 1117 (gui) + 3240 (agent) + 2770 (core) + 1156 (tui) + 190 (render) = 8,473 assertions, 0 failures, on Linux (stdin closed, stdin open, and under a parent that reaps nothing) and under `qemu-aarch64`. A Raspberry Pi passes 8,469 (four
  checks need a git checkout, and its copy is not one), and macOS passes natively (8,378). `cyrius test`, run as CI runs it, writes 61 KB and no line over 1,317 bytes.
- **On AGNOS's real desktop** (1.58.2, aethersafha 0.18.2, under QEMU), from its keyboard and mouse: `--gui`, 39 checks. The window is started from the launcher and by `--spawn`. A turn runs and is stopped, a tool asks first and runs on a yes, the themes and panes change, the mouse scrolls and opens a directory,
  the window is maximized and restored, and it is left by `/quit` and by the desktop's own close, in a turn too. Ring 3, `--turn`, `--hostile` (0 flagged) and `--tui` pass too.
- **Against a compositor that misbehaves,** on x86_64 and on a Raspberry Pi: `setu-drive.py`, 68 checks. Lost key releases, sizes no buffer holds, records for another surface, a buffer that cannot be written, a socket that closes in the middle of a turn, a desktop that reads
  slowly while thoth quits. What stands after a beat of the eye is held against a whole redraw, pixel by pixel.
- **On Hyprland** the window works as before: the F keys, the unchanged hints, floating, resizing and closing.
- `acp-drive.py` (197 steps), `hostile-wire.py`, `preview-drive.py`, `turn-drive.py` and `cache-front.py` pass here, and the Mac passes the parts that apply to it.
- **The new code was broken on purpose in 44 ways.** The checks caught 39 at first. Now they catch the rest too, one of them only on AGNOS: the smaller frame for a machine without graphics memory.

## [0.62.5] - 2026-12-21

**Your editor shows how full a session's context is and what the session has cost.** The terminal has had both in its status bar; an editor had neither unless you typed `/context`.

**What changes for you:**

- **An editor with a gauge for context now has something to put in it.** It is updated after each round of tools, at the end of a turn, when you reopen a session and when you choose another model. Full means that thoth is about to leave the oldest work out, which on a large
  model is well short of the model's own window.
- **The cost is the session's, not the process's.** It takes in every reply in that session, whichever front end asked for it, with summaries and delegates. With `[session].file` set it is still there after a restart.
- **A cost that is not whole is shown as unknown,** never as a smaller number: once a reply had no price, or for a session older than this release.

### Added

- `usage_update` in `thoth acp`: `used` and `size`, the two figures `/context` gives, and `cost` in US dollars ([ADR-0024](docs/adr/0024-acp-is-a-surface-not-a-second-loop.md)'s update).
- `[session].file` keeps what each conversation has cost. When two thoths spend on one conversation, the sum has both parts. 0.62.4 reads such a store, and drops the record when it saves; the cost then reads as unknown.

### Changed

- **Under `thoth acp` the model's context window comes from the list the model menu was made from,** so the gateway is not asked for it a second time.

### Known

- **A reply you stopped is not in the cost.** The gateway does not say what it used.
- **For a session reopened in a new process, the context figure leaves out the instructions and the tools** until its first prompt.
- **Nothing says why a cost is unknown.** The protocol has no place for it; `/state` in the session names replies without a price, for as long as the process has run.

### Verified

- 1022 (gui) + 3240 (agent) + 2765 (core) + 1156 (tui) + 190 (render) = 8,373 assertions, 0 failures, on Linux (stdin closed, stdin open, and under a parent that reaps nothing) and under `qemu-aarch64`. A Raspberry Pi passes 8,369 (four
  checks need a git checkout, and its copy is not one), and macOS passes natively (8,311). `cyrius test`, run as CI runs it, writes 60 KB and no line over 1,317 bytes.
- **Live:** `acp-drive.py` against the published ACP v1 schema, 197 steps and 19,693 frames. The reported size of a session is held against the bytes of the request that follows it; a long turn reports after each round; a delegate's reply, a summary and another process's
  prompts are in the sum; a stopped turn leaves it standing. The same steps fail seventeen times on 0.62.4.
- **One store under the terminal, an editor and 0.62.4:** what the terminal spends on an editor's session is in the cost the editor is shown. After 0.62.4 has saved, the cost reads as unknown.
- **On AGNOS** (1.58.2): the ring-3 ACP client is told what its sessions hold: 23 steps, 88 frames, none bad. Ring 3, `--turn`, `--hostile` (0 flagged) and `--tui` pass.
- `hostile-wire.py` passes here and on the Mac, and so do `acp-drive.py` (192 steps there, with no daimon) and the line halves of `preview-drive.py` and `turn-drive.py`. Both pass whole here, and so does `cache-front.py`.
- **The new code was broken on purpose in 40 ways,** and the tests catch all of them. The first pass let two through: nothing checked that a cost is told when it is all that changed, nor that choosing a model for an idle session leaves the one in use alone.
## [0.62.4] - 2026-12-21

**Switch the model and the persona from your editor.** Changing the model in the middle of a session is what thoth is for, and `thoth acp` had no way to do it: an editor's session ran on whatever the configuration named. Each session now has a model menu and a persona
menu.

**What changes for you:**

- **The model menu lists the gateway's models,** grouped by provider, with their rate, context window and any trouble the gateway reports. The persona menu lists every archetype, by tradition.
- **Each session has its own choice.** It holds from the session's next prompt on, and it is there when you reopen the session. You can choose while a turn runs; that turn finishes as it began.
- **A session you chose nothing for follows the configuration,** and the menu moves when `/reload` changes the model.
- **The terminal's model picker (Ctrl-P) holds 2,048 models,** where it held 256.

### Added

- `configOptions` in the answers to `session/new`, `session/load` and `session/resume`, `session/set_config_option`, and `config_option_update` when the list arrives or something other than the editor moves a value
  ([ADR-0024](docs/adr/0024-acp-is-a-surface-not-a-second-loop.md)'s update).
- `[session].file` keeps a session's model and persona. 0.62.3 reads such a store and skips them, and drops them when it saves.

### Changed

- **A failed read of the gateway's model list leaves the last one in place** instead of emptying it. The menu says that the list is not fresh.

### Known

- **The terminal and the window do not take up a session's choice.** They have one model and one persona of their own.
- **The list is read when a session opens,** at most once a minute. A model added to the gateway later shows in the next session.
- **Each session's answer is about 95 KB,** nearly all of it the 503 archetypes, since the protocol has every message carry the whole list.

### Verified

- 1022 (gui) + 3157 (agent) + 2761 (core) + 1156 (tui) + 190 (render) = 8,286 assertions, 0 failures, on Linux (stdin closed, stdin open, and under a parent that reaps nothing) and under `qemu-aarch64`. A Raspberry Pi passes 8,284 (two core
  checks do not run under its home directory), and macOS passes natively (8,224). `cyrius test`, run as CI runs it, writes 60 KB and no line over 1,317 bytes.
- **Live:** `acp-drive.py` against the published ACP v1 schema, 174 steps and 19,479 frames. A session is answered while the gateway's list is held back three seconds; the gateway's own log shows which model and persona each prompt ran as; a choice is made during a turn;
  the configured model moves; and two processes share one session. The same steps fail fifteen times on 0.62.3.
- **One store under the terminal, an editor and 0.62.3:** the terminal goes on with an editor's session and keeps its persona without taking it up. With a catalog of 800 models, Ctrl-P picks the last, and an editor is sent all of them.
- **On AGNOS** (1.58.2): the ring-3 ACP client chooses a persona: 23 steps, 75 frames, none bad. Ring 3, `--turn` and `--hostile` (0 flagged) pass, and so does `--tui` (80 checks). `--tui` failed one check when it shared the
  machine with three other suites, the one that samples the busy indicator for under a second, and passed whole when run alone.
- `hostile-wire.py` passes here and on the Mac, and so do `acp-drive.py` (169 steps there, with no daimon) and the line halves of `preview-drive.py` and `turn-drive.py`. Both pass whole here, and so does `cache-front.py` (85 % read from the cache, as before).
- **The new code was broken on purpose in 32 ways,** and the tests catch all of them. The first pass let one through: nothing checked that a choice made elsewhere is told before the turn that uses it.
- **Not run:** the real providers, iron, and a real editor.

## [0.62.3] - 2026-12-21

**The model can ask you something in your editor.** With `[ask].enabled`, the model may stop and ask a question, in the terminal and the window. Under `thoth acp` there was no way to put it to you, so the model was told that nobody could be asked. An editor that
renders forms now shows the question as one.

**What changes for you:**

- **A question from the model is a form in the editor.** Pick one of the answers it suggests, or type your own; typed words count before a pick. It needs `[ask].enabled`, and an editor that offers forms. In any other editor the model is told that
  nobody could be asked, as before.
- **Declining, or dismissing the form, lets the turn go on,** with an assumption the model states. Pressing stop takes the form down.
- **The field says that the model reads the answer,** so no passwords or keys. A key thoth's redactor knows is taken out before the model sees it, and out of the record on the call.

### Added

- `elicitation/create` for `ask_user`, to a client that advertises `elicitation.form`, and `$/cancel_request` when a turn is stopped with the form up ([ADR-0020](docs/adr/0020-ask-user-the-tool-that-runs-toward-the-operator.md)'s update).

### Changed

- **`ask_user`'s description tells the model never to ask for a password, a key, a token or another secret,** on every surface.
- **The answer shown on an `ask_user` call is redacted,** as every other tool's result is.

### Known

- **thoth does not judge the question.** The model writes it, and nothing stops one that ignores its instructions from asking for a secret.
- **An answer over 2 KB is cut,** and says so. The form states a limit of 2,000 characters.

### Verified

- 1022 (gui) + 3047 (agent) + 2761 (core) + 1156 (tui) + 190 (render) = 8,176 assertions, 0 failures, on Linux (stdin closed, stdin open, and under a parent that reaps nothing) and under `qemu-aarch64`. A Raspberry Pi passes 8,174 (two core
  checks do not run under its home directory), and macOS passes natively (8,114). `cyrius test`, run as CI runs it, writes 60 KB and no line over 1,317 bytes.
- **Live:** `acp-drive.py` against the published ACP v1 schema, 150 steps and 19,409 frames. An editor with forms picks, types, declines, stops with the form up, answers too late, and leaves; a key typed by mistake reaches neither the model nor the call's
  record; and an editor without forms is sent none. The same steps fail twelve times on 0.62.2.
- **On AGNOS** (1.58.2): the ring-3 ACP client answers a form, and finds the answer on the call that asked: 22 steps, 73 frames, none bad. Ring 3, `--turn`, `--tui` (80 checks) and `--hostile` (0 flagged) all pass.
- `hostile-wire.py` passes here and on the Mac, and so do `acp-drive.py` (145 steps there, with no daimon) and the line halves of `preview-drive.py` and `turn-drive.py`. Both pass whole here, and so does `cache-front.py`, since a tool's description
  changed: 85 % read from the cache, as before. The terminal's own `ask_user`, a pick and a typed answer, still works in a pty.
- **The new code was broken on purpose in 21 ways,** and the tests catch all of them. The first pass let two through: no choice of two digits was tried, and the call's id was looked for where another frame has it too.
- **Not run:** the real providers, iron, and a real editor.

## [0.62.2] - 2026-12-21

**An editor is offered thoth's commands, and edits work in a second project.** An editor showed nothing after a `/`, and a line starting with one went to the model as text. Now a session is told the thirteen commands that make sense beside an
editor, and they run there. Writing this turned up a bug from 0.56.0: an editor's thoth made its checkpoint directory in the first project it worked in only, so every edit of an existing file in any other project was refused.

**What changes for you:**

- **The editor offers `/context`, `/compact`, `/rewind`, `/retry`, `/diff`, `/git`, `/jobs`, `/grants`, `/tools`, `/audit`, `/models`, `/state` and `/reload`.** Each answers with one message in a code fence, without colour. `/retry` streams a fresh
  reply, as any prompt does.
- **`/tools trust` and `/audit export` are refused in the editor.** The first accepts changed tool definitions for every session, and the second writes a file wherever it is told; run them in the terminal. Any other line starting with `/` still goes
  to the model.
- **Edits work in every project an editor opens,** and `/rewind` there lists and undoes that project's writes only.

### Added

- `available_commands_update` after `session/new`, `session/load` and `session/resume`, and the commands it lists ([ADR-0024](docs/adr/0024-acp-is-a-surface-not-a-second-loop.md)'s update).

### Fixed

- **An editor's thoth refused every edit of an existing file outside its first project** ("could not checkpoint the file first"). The checkpoint directory was made once per process, and its check for a link was made there only. Both are per project now.
- **`/rewind` in a thoth that had worked in several projects** listed every project's writes, and numbered them together. It lists the current project's. An undo of another project's write is refused, and is not counted as a failure.

### Verified

- 1022 (gui) + 2987 (agent) + 2761 (core) + 1156 (tui) + 190 (render) = 8,116 assertions, 0 failures, on Linux (stdin closed, stdin open, and under a parent that reaps nothing) and under `qemu-aarch64`. A Raspberry Pi passes 8,114 (two core
  checks do not run under its home directory), and macOS passes natively (8,054). `cyrius test`, run as CI runs it, writes 59 KB and no line over 1,317 bytes.
- **Live:** `acp-drive.py` (131 steps) against the published ACP v1 schema, 19,348 frames. A session is told its commands. `/rewind` lists the writes and `/rewind last` removes the file the last turn made. `/diff` answers fenced, `/tools trust` is refused, and
  `/quit` reaches the model. An edit in a second project is made, and `/rewind` there lists only it. The same edit on 0.62.1 was refused, reproduced before the fix.
- **On AGNOS** (1.58.2): the ring-3 ACP client ends with `/context`, fenced: 20 steps, 64 frames, none bad. Ring 3, `--turn`, `--tui` (80 checks) and `--hostile` (0 flagged) all pass.
- `hostile-wire.py` passes here and on the Mac, and so do `acp-drive.py` (130 steps there, with no daimon) and the line half of `preview-drive.py`. `preview-drive.py` and `turn-drive.py` pass here.
- **The new code was broken on purpose in 19 ways,** and the tests catch all of them. The first pass let one through. Undoing another project's turn was refused one level down, but was counted as a write that could not be undone, which `/rewind` reports
  as an incomplete undo. It is filtered out before that now, with a test.
- **Not run:** the real providers, iron, and a real editor.

## [0.62.1] - 2026-12-21

**An editor shows the change before you approve it.** Since 0.61.0 the terminal and the window show an edit's change with its question. An editor driving `thoth acp` still got only `edit a.txt`. Now the permission request carries the change as a diff, which the
editor draws, and the finished call shows it again.

**What changes for you:**

- **The editor's approval shows the diff** for `edit` and `create_file`: the whole file before and after, with its path. For a new file there is no text before.
- **The call shows it again once the write is made.** A write that was refused, or that failed, shows only why.
- **A file over 1 MiB, before or after,** is named as too large to show here instead.

### Added

- `diff` content, with the tool's kind and location, in `session/request_permission` for a write, and on the write's `tool_call_update` once it is made ([ADR-0028](docs/adr/0028-a-change-is-seen-before-it-is-approved.md)'s update).

### Known

- **A reopened session shows past edits by their arguments and result,** not as diffs: the store does not keep the files as they were.

### Verified

- 1022 (gui) + 2948 (agent) + 2761 (core) + 1156 (tui) + 190 (render) = 8,077 assertions, 0 failures, on Linux (stdin closed, stdin open, and under a parent that reaps nothing) and under `qemu-aarch64`. A Raspberry Pi passes 8,075 (two core
  checks do not run under its home directory), and macOS passes natively (8,015).
- **Live:** `acp-drive.py` (123 steps) against the published ACP v1 schema, 19,297 frames. An edit allowed through the editor carries its diff in the question and on the call, and the file is as shown. A rejected edit shows its diff in the question, its call fails with
  none, and nothing is written. A new file's diff has no text before it.
- **On AGNOS** (1.58.2): the ring-3 ACP client's create waits for its diff in the permission request, 19 steps, 54 frames, none bad. Ring 3, `--turn`, `--tui` (80 checks) and `--hostile` (0 flagged) all pass.
- `hostile-wire.py` passes here and on the Mac, and so do `acp-drive.py` (122 steps there, with no daimon) and the line half of `preview-drive.py`. `preview-drive.py` and `turn-drive.py` pass here.
- **The new code was broken on purpose in 9 ways,** and the tests catch all of them. The first pass let one through: a new preview did not clear the last one's texts, which no write could reach but a question could. It has a test now.
- **Not run:** the real providers, iron, and a real editor.

## [0.62.0] - 2026-12-21

**An editor's sessions are kept.** `thoth acp` kept its sessions in memory under ids it made up per process, so restarting the editor or thoth lost every thread, and a process that had opened 64 sessions could open no more. Now a session is a conversation in your
`[session].file` store, named by the conversation's own id. The editor can list your sessions, reopen one with its history replayed, or resume it without the replay, from any thoth process.

**What changes for you:**

- **Your editor's history works.** With `[session].file` set to an absolute path, the editor lists every session something was said in, newest first, with its title and when it was last used. Reopening one shows what was said, the thinking, each tool call with its
  arguments and result, and the replies, and it then takes prompts again.
- **The editor and the terminal share conversations.** A thread started in the editor is in the terminal's `/conversations`, and one continued there loads in the editor with what was added. The terminal still resumes the conversation it was in.
- **Each conversation keeps when it was last used,** on every surface. Until now that time was reset to the moment the store was loaded.

### Added

- `session/load`, `session/list` and `session/resume`, advertised as `loadSession` and `sessionCapabilities.list` and `.resume` ([ADR-0029](docs/adr/0029-an-editors-session-is-a-conversation.md)).
- `session_info_update` after each prompt, with the session's title and time.
- `CWD` and `AT` frames in the session store: the directory an editor's session works in, and when each conversation was last used. Older thoths skip them.

### Changed

- **A session id is the conversation's id,** 16 hex digits, and there is no session table: a request finds its conversation in the store. The 64-session limit is gone.
- **`thoth acp` binds `[session].file`,** and leaves the store's active conversation as it found it.

### Known

- **A relative `[session].file` is refused under `thoth acp`,** with a line on stderr. That process moves into each session's directory, so a relative path would put a store holding every project's conversations into whichever repository it was last in.
- **A session nothing was said in is not kept,** and is not listed.
- **An older thoth that saves the store drops the new frames.** Its editor sessions then leave the list until a load gives them a directory again. Their conversations are kept.
- Sessions are not closed or deleted from the editor: `/delete` in the terminal does that.

### Verified

- 1022 (gui) + 2929 (agent) + 2761 (core) + 1156 (tui) + 190 (render) = 8,058 assertions, 0 failures, on Linux (stdin closed, stdin open, and under a parent that reaps nothing) and under `qemu-aarch64`. A Raspberry Pi passes 8,056 (its copy is under the home directory, where two core checks do not run), and macOS
  passes natively (7,996).
- **Live:** `acp-drive.py` (114 steps) against the published ACP v1 schema, with 19,279 frames validated. One process makes and prompts a session, and the next lists, loads, prompts and resumes it. It loads with its tool call, arguments and result, and the model reads
  the conversation before the new prompt. A relative store is refused, and nothing lands in the project.
- **Across surfaces,** with one store: a TUI conversation, an editor session, the TUI resuming its own and listing the editor's, the editor loading what the TUI added, and 0.61.0 reading the newer store.
- **On AGNOS** (1.58.2): ring 3, `--turn`, `--tui` (80 checks) and `--hostile` (0 flagged). The ring-3 ACP client lists, loads (with the history replayed) and resumes, in 19 steps and 54 frames, none bad.
- **The window** opens a store with the new frames and lists its conversations. On the Mac, `acp-drive.py`, `hostile-wire.py` and both line drives pass. `preview-drive.py` and `turn-drive.py` pass here, and so does `hostile-wire.py`.
- **The new code was broken on purpose in 24 ways,** and the tests catch all of them. The first pass let four through. Three were real gaps in the tests: an order check that passed with the newest session off the page, no cursor with a stray character after its
  number, and no load without a list before it. The fourth was caught, but it crashed the suite on a missing directory, and those checks now fail cleanly. A recheck then ran an old binary: a test used `fn`, a keyword, as a variable name, the build failed, and the
  mutation script looked for the compiler's errors after a space. It now checks the build's exit and deletes the binary first.
- **Found on the way:** a relative store under `thoth acp` would have written every project's conversations into the session's repository. A build without the guard was driven, and the store and its lock landed there.
- Replaying a 60-message session with two kept tool calls per reply takes 0.36 ms (`acp_load_replay_60msg`).
- **Not run:** the real providers, iron, and a real editor. The driver and the schema stand in for one.

## [0.61.0] - 2026-12-21

**A change is seen before it is approved.** The question for a model's edit named the path and nothing more: the change came after the answer, as `+3 -1`, and only the window drew it. Now the change stands with its question on every surface that asks, it can be
paged back through while the question waits, and it is written only if the file is still what was shown. `/diff` shows everything changed against HEAD.

**What changes for you:**

- **The change is above its question.** An edit or a new file shows its hunks: the lines that go, then the lines that come, with three around them. The TUI and the line REPL print them above the question, and the window draws them in the question's card.
- **In the TUI the answer has a row of its own,** under the question. Type it, edit it with Backspace and Ctrl-U, and press Enter. Esc refuses; Ctrl-C refuses and stops the turn. PgUp, PgDn, Shift-Up/Down and the wheel page back through the change while
  the question waits, and after the answer the feed is back at the newest. In the window, PgUp and PgDn page the card.
- **What cannot be done is not asked about.** An `old_string` that is not there or not unique, a file too large, or a new file that already exists is refused before the question, and the model reads why.
- **A file you change while the question waits is kept.** thoth reads it again after the answer and writes nothing if it changed; the model is told to read it again.
- **`/diff [path]`** shows the tree against HEAD as hunks, every changed file or the one named. thoth's own files are left out and counted.

### Added

- `/diff [path]`.
- `src/preview.cyr`: the change a write would make, held while it is asked about ([ADR-0028](docs/adr/0028-a-change-is-seen-before-it-is-approved.md)).
- `scripts/live/preview-drive.py`: the TUI and the line REPL in a pty, against the stub: the change with its question, a typed answer, Esc, paging a long change, a file changed meanwhile, and `/diff`. `--line` runs the half macOS has.
- `ptydrive.py`'s `write PATH TEXT` step, which puts a file in place between two keys.

### Changed

- **`edit` and `create_file` work the change out before the gate,** refuse there what cannot be made, and check the file again after the answer ([ADR-0017](docs/adr/0017-model-edit-tool-jailed-gated-opt-in.md)'s update).
- **The TUI reads a question's answer with the keys raw,** the gate's and `ask_user`'s, where it was a cooked line. Mouse and bracketed paste stay on through it, and a paste is one line, filtered as the composer filters one. This supersedes ADR-0027's
  cooked question ([ADR-0020](docs/adr/0020-ask-user-the-tool-that-runs-toward-the-operator.md)'s update).
- **The window's authorization card carries the change,** up to 1,000 px wide. A card with no row for it reads as cut, and Enter refuses.

### Fixed

- **An edit wrote over a change made to its file while its question waited.** It wrote what it had read before the question.

### Known

- **A change wider than the aligner,** over 256 lines between its first and last difference, is shown whole: the old lines, then the new, and it says so. A preview holds 400 lines and counts the rest.
- **ACP's permission request does not carry the change yet.** That is F13's cut.
- **On Windows the stubbed build's `edit` stops at reading the file's size,** as it did; its `create_file` refuses an existing file before the question.

### Verified

- 1022 (gui) + 2865 (agent) + 2761 (core) + 1156 (tui) + 190 (render) = 7,994 assertions, 0 failures, on Linux (stdin closed, stdin open, and under a parent that reaps nothing) and under `qemu-aarch64`. A Raspberry Pi passes 7,992: its copy is under the home directory, where two core
  checks do not run, as in a checkout here. macOS passes natively (7,932).
- **Live, against the stub:** `preview-drive.py` drives the real TUI and line REPL: a hunk with its question, dels before adds, a typed and edited answer, Esc, a 120-line file paged with PgUp while its question stood, a file changed under the question and
  left alone, and `/diff` with thoth's own files left out. Its line half passes on the Mac. `turn-drive.py` passes on both.
- **The window,** under a headless Hyprland: an edit's hunk in the card, a 120-line create paged with PgDn and its footer saying so, Esc declining with nothing made.
- **On AGNOS** (1.58.2): ring 3, `--turn`, `--hostile` (0 flagged) and `--tui`, 80 checks. Its first `--tui` run found the answer's row had pushed the question onto the rule that counts the queue, so a typed-ahead line read as gone. The gate's answer
  is on the input's lower rule now, and the count stays.
- `acp-drive.py` (93 steps) and `hostile-wire.py` (0 flagged, on Linux and macOS) pass. On Windows, `--version`, and a create over an existing file refused before the question.
- **The new code was broken on purpose in 16 ways.** The tests caught 14. One mutation changed nothing and was rewritten, and was caught; the other found that Esc's test ended its input right after the key, so a reader that ignored Esc passed it. It
  types on after Esc now. `preview-drive.py` catches a feed left scrolled after an answer.
- **Found on the way:** the answer's loop would have spun on macOS and Windows, where nothing says a key is waiting (it blocks for the key there, as the loop's own read does); a paste could put a C1 control into the answer; and the render suite did not
  build, which an old binary hid until its build log was read.
- Working out a change costs 0.22 ms for 750 lines with one change, and 0.26 ms for one too wide to align (`diff_preview_750l_*`).
- **Not run:** the real providers, and iron.

## [0.60.0] - 2026-12-21

**A running turn is within reach.** Keys typed while thoth worked were read and thrown away, Ctrl-C did nothing in the TUI, and the line REPL, which is all macOS has, could stop a turn only by ending thoth. Now what you type during a turn stays in the
input, Enter queues it, and the model reads it before its next step. Esc and Ctrl-C stop a turn everywhere. A command can also take longer than 30 s, or run in the background while the model works on.

**What changes for you:**

- **Type while it works.** Enter queues what you typed. Words reach the model after the results it is waiting on, in the same turn; a `/command` waits for the turn to end. The rule above the input counts the queue, Up takes the last line back, and a stop
  gives the queue back to the input, unsent. In the window, the composer works the same way.
- **Esc or Ctrl-C stops a turn** in the TUI, the window and the line REPL. At the prompt, Ctrl-C clears a draft (Up brings it back) and asks to be pressed again before it leaves; Ctrl-X still leaves at once.
- **The working indicator stands on the rule above the input,** and the input says what typing does and what stops.
- **A command can take longer, or keep running.** The model can ask a `shell` call for a longer `timeout`, up to ten minutes, or start a command in the `background` and read it later with `shell_job`: a dev server, a watcher, a long build. `/jobs`
  lists the jobs, shows one's last output and stops them, and the status bar counts the ones running. Jobs end with thoth.

### Added

- `shell` takes `timeout`, in seconds, and `background`. `shell_job` reads what a job printed since the last read, waits up to `wait` seconds for it to end, or stops it.
- `/jobs`, `/jobs <id>`, `/jobs stop <id|all>`.
- `[shell].max_timeout_ms`: the most a call may ask for, ten minutes when unset. A repository's config may only lower it.
- `scripts/live/turn-drive.py`: the TUI and the line REPL in a pty, against the stub: the queue, a stop, what runs after a turn, Ctrl-C, and jobs. `--line` runs the half macOS has.

### Changed

- **The terminal stays raw for the length of a line,** and every wait reads the keys. A question (the gate's y/N, `ask_user`) goes to cooked mode and back, and moves what was typed before it into the input first, so nothing typed ahead answers it.
- **The line REPL holds SIGINT for the session.** Linux blocks it and reads a signalfd. macOS ignores it and counts it with kqueue, and every command gets the default back. Ctrl-C at an approval prompt refuses.
- **The line REPL's requests run on a worker,** as the TUI's do, so a Ctrl-C stops one that hangs.
- **A background start asks as "run in the background",** so a grant for running a command does not cover leaving it running.
- `/state`'s shell line gives the longest deadline a call may ask for, and how many jobs run.

### Fixed

- **Keys typed during a turn were dropped.** In the moments a turn ran cooked, they were echoed over the frame first.
- **Ctrl-C did nothing during a turn in the TUI:** it was a SIGINT the session blocked and nothing read. A second Ctrl-C after a stop no longer ends thoth with the draft in the input.

### Known

- **AGNOS's line REPL has no stop.** Its console sends no SIGINT, and a cooked line shows nothing until Enter. Its TUI has the keys.
- **The window draws what was said between steps** from a record of the last sixteen. A resumed conversation does not draw it, though the model reads it.
- **A job's output takes up to 16 MiB of the temp directory,** and eight jobs run at most. Windows has no jobs: its capture is one blocking wait.

### Verified

- 1004 (gui) + 2808 (agent) + 2759 (core) + 1136 (tui) + 190 (render) = 7,897 assertions, 0 failures, on Linux (stdin closed and open), under `qemu-aarch64` and on a Raspberry Pi. macOS passes natively (7,837).
- **Live, against the stub:** `turn-drive.py` types into the real TUI and line REPL. A line queued during a tool call reached the model after the call's result, in the same turn, with nothing a provider refuses. Esc gave the queue back,
  what waited behind a turn ran in order, and Ctrl-C stopped a stream, a command and an approval prompt. Jobs were read, waited for, stopped, and stopped with the session. Its line half passes on the Mac, through kqueue.
- **The window,** under a headless Hyprland: typing and a queue during a stream, the queue back after Esc, and a queued line drawn under a tool's card and answered in the same turn.
- **On AGNOS** (1.58.1): ring 3, `--turn`, `--hostile` (0 flagged) and `--tui`, 80 checks. One `--hostile` run of three flagged `t_blackhole` at 11.3 s against its 11 s bound, with this machine at a load of 20; the same binary
  passed again at 10.9 s, so that bound has under a second to spare. Five are new: what the input says during a turn, typing and queueing during a silent stream through the console's keys, the queue back after Esc,
  and a typed-ahead `y` queued rather than taken as an answer. The indicator is read on the rule now.
- `acp-drive.py` (89 steps), `hostile-wire.py` and `cache-front.py` pass, the last at 85 % read from the cache over 36 turns, as before. The Windows lane stops on the same nine names.
- **The new code was broken on purpose in 25 ways.** The tests caught 20. Four more are caught by tests written for them. The fifth found code that did nothing, a second clear of a signal mask the floor already clears, which is gone.
  A review of the diff found that Enter during a turn copied the input through the buffer the running line was read from, which a retry reads again. It queues straight from the input now, with a test.
- One look at the keys when nothing was typed costs about a microsecond (`tui_turn_poll_idle`); it runs at every stream frame and every tick of a wait.
- **Not run:** the real providers, iron, and Windows past the build lane.

## [0.59.0] - 2026-12-21

**A provider reads a conversation once.** Every round sends all of it again, and until now paid for all of it again. What thoth sends is now the last request with something added to its end, and it asks the provider to keep what it has read. In a test
conversation of nine turns, 90 % of the input came from the provider's cache, at a tenth of its price or less.

**Needs hoosh 2.13.0** for Claude, which caches only when asked. An older hoosh ignores the question. OpenAI, Gemini, DeepSeek and most local servers cache by themselves, and gain from the still front with any hoosh.

**What changes for you:**

- **Long sessions with Claude cost a fraction of what they did.** A read from the cache costs a tenth of the input price, or a twentieth on Opus 5.5 and Sonnet 5.5. What is new costs a quarter more, once.
- **`/context` says how much came from the cache,** in the session and in the last request. `/state` has the total, `--json` and the event stream have `cached_tokens`, and a `--logs` file has a `usage` line for each answer.
- **A conversation keeps 60 messages,** from 40. Past that the oldest twenty go together.
- **A turn starts with more of what the last ones did:** up to half the room, from a third.

### Added

- `[hoosh].prompt_cache`: on by default. `false` asks for nothing, and `"1h"` keeps a conversation for an hour, at a higher price for what is written. A repository's config can turn it off and cannot ask for the hour.
- `[pricing.<model>]` takes `cached_input` and `cache_write`. Without them both count at the input rate, so a cost worked out from your own table is too high for a cached session. hoosh's own figure has the real rates.
- `scripts/live/cache-front.py`: whether the front of the requests holds still, through a real hoosh, with no key and no cost. `real-providers.py` has a `cache` scenario.

### Changed

- **The project map is sent when it changes,** beside the question it was made for, and not at the head of every request. The newest one holds.
- **What mneme recalls goes beside its question,** as a user message, and stays there. It was a system message made anew each turn.
- **When something has to go, more goes than is needed,** so the front then holds: old messages, finished work, and the history of a session with `[hoosh].tools` off.

### Fixed

- **What is sent begins with a question.** After `/compact`, or past the limit of messages, it could begin with an answer. The project map stood before it and hid that; with the map off, a provider could refuse it.
- **A gateway that refuses `cache_control`** is asked again without it, once, and not asked for it again. That is for a strict server in hoosh's place.

### Known

- **Not checked on the real Claude.** The stand-in keeps to Anthropic's published rules, breakpoints, look-back and least length, and refuses what they say is refused. `real-providers.py --only cache` is the check. It costs a few cents.
- **A new persona, or a new fact in `.thoth/memory`, starts the cache again,** once.
- **A tool result of a third of the window** leaves little to keep: with files that large 58 % came from the cache.

### Verified

- 990 (gui) + 2761 (core) + 2651 (agent) + 1060 (tui) + 190 (render) = 7,652 assertions, 0 failures, on Linux, under `qemu-aarch64` and on a Raspberry Pi. macOS passes natively (7,593).
- **thoth and hoosh 2.13.0 together,** in front of the stand-in: every request of a conversation reads all of the one before it, with two new files and a round of 15 calls in it (90 %, against 80 % with 0.58.0's order). In 36 turns over two and a half times
  what the window holds it is 85 %, against 61 %. Also with `/compact`, without tools, one-shot, for an hour, and switched off.
- **On AGNOS** (1.58.0, with hoosh 2.13.0): ring 3, `--turn`, `--hostile` (0 flagged) and `--tui` (75 checks) pass.
- The TUI and the window were driven live. `hostile-wire.py` and `acp-drive.py` pass.
- The new code was broken on purpose in 20 ways. The tests caught 18, were strengthened, and now catch them all.
- **Not run:** the real providers, iron, and Windows past the build lane.

## [0.58.0] - 2026-12-21

**A turn's work stays.** After "fix the first bug", "now the second one" reached a model that had seen neither file: only your words and its last reply were kept. The calls it made and what they returned now stay with the reply and are sent again, and thoth knows how much its model can hold.

**What changes for you:**

- **The next turn knows what the last one read and did,** after a restart too, and after `/model`: Claude answers from a file GPT read, and the other way round.
- **A long turn no longer ends when its results fill the room.** It stopped at 384 KB. The oldest results now make way, each leaving a line that says so, and the model reads again what it still needs. A turn can take as many rounds as `[hoosh].max_iters` allows.
- **thoth fits a request to the model's window,** which it asks hoosh for. A 32K local model was sent more than it holds, and a 1M model got 76 KB of its conversation. Of a larger window 128K tokens are used, because every round pays for all of it: `[hoosh].context_tokens` changes that.
- **A request refused as too long is made shorter and asked again,** whatever thoth took the window for.
- **`/context` and the status bar count tokens of the whole request,** against what this model may be sent. They counted KiB of its text.
- **The model reads what it said beside its calls.** "I'll check the tests first" was dropped the moment it called one.

### Added

- `[hoosh].context_tokens`: how much of the window one request may use.
- `[hoosh].carry_tokens`: how much finished work a turn starts with. A third of the room by default. `0` keeps none, as before.

### Fixed

- **Two calls could have one id,** when a gateway counts from 0 in every round or sends none. A provider that checks refuses the whole conversation.
- **A turn of more than 256 messages** was refused by hoosh, which takes no more. That was about 85 rounds of two calls.
- **A round's results share the room.** Ten large files read at once no longer end the turn: each result has a fair part, a file says where to read on, and anything else keeps its two ends.
- **Without streaming, words beside a tool call are shown.** They were discarded.
- **A recap covers what a turn called,** and not only what it said.

### Changed

- `[session].file` holds the results of your tools as well, so parts of the files the model read, after `[redact]`. They are read back only if they are whole and in thoth's own form.
- `scripts/live/stubhoosh.py` refuses what a strict provider would (a call with no result, an id used twice, too many messages, a window), and has `loop:`. `real-providers.py` has three scenarios: a follow-up, a switch of model, and a turn longer than its window.

### Known

- **A job that needs more at once than the model holds** depends on the model noting what it finds as it goes. In a test built to force that, Claude Haiku 5.5 read again both times, and GPT-5.4-mini gave a partial answer, and said so, in 1 run of 4.
- **What is kept is paid for in every round** until hoosh caches prompts, the next step on the roadmap. In a session of three turns that came out even: 7 % fewer tokens than 0.57.0 on one model and 14 % more on another, with half the tool calls. `carry_tokens` is the dial.
- **Old messages that are left out leave no trace** unless `[hoosh].summarize` is on. Results and calls go long before they do.
- **hoosh takes 1 MB a request,** so about 300K tokens is the most any model can be sent.

### Verified

- 990 (gui) + 2761 (core) + 2537 (agent) + 1060 (tui) + 190 (render) = 7,538 assertions, 0 failures, on Linux with stdin closed and held open, under `qemu-aarch64` and on a Raspberry Pi. macOS passes natively (7,479).
- **On real models** (Claude Haiku 5.5 and 4.5, GPT-5.4-mini, 4.1-mini and 4o-mini, through hoosh 2.12.5): a follow-up without a second reading, a file handed from one provider's model to the other's, a turn longer than its window, and a request both providers refused as too long, made shorter and answered. 0.57.0 fails the first on two of three models, and the second on all. 0.57.0's own additions passed too: a line far into a long file, a rename.
- **On AGNOS** (1.57.20): ring 3, `--turn`, `--hostile` (211 runs, 0 flagged) and `--tui` (75 steps) pass.
- Sessions against a gateway that refuses what a strict provider would: turns of 40 reads of 55 KB, 200 rounds over four turns, a 16K model, a window reported too large, a restart, `/retry`, `/fork`, with and without streaming. The TUI and the window were driven live.
- The new code was broken on purpose in 33 ways. The tests caught 27, were strengthened, and now catch them all.
- `hostile-wire.py` and `acp-drive.py` pass on Linux and macOS. Both looked for a tool result anywhere in a conversation, and look past the last question now.
- **Seen once, not explained:** a Haiku stream went quiet for 90 s in a long turn. thoth ended the turn and said why. Five more runs of it did not stall.
- **Not run:** Gemini, whose account has no credit, iron, and Windows past the build lane.

## [0.57.0] - 2026-12-21

**Real files.** The model could not read past the first 64 KB of a file, search by pattern, change a name everywhere, or start a file in a new directory. It can now, so a job in an ordinary repository no longer stops on the size of its files.

**What changes for you:**

- **`read_file` reaches all of a file.** It takes `offset` and `limit` in lines, and a part says which lines it is, of how many, and where to read on. A file under 64 KB comes back as it did. A binary file is named as one; it came back cut at its first zero byte, as if whole.
- **`search` takes a regular expression.** The pattern's own text matches as well, so code pasted as it is, `arr[0]` or `if (x)`, is still found. What the engine cannot do, lookaround and backreferences, is searched for as plain text and the result says so.
- **`search` understands paths.** `src/**/*.ts` and `*.{ts,tsx}` work; the first answered "no matches". `path` can be a single file.
- **`search` leaves out what `.gitignore` does,** nested ones and `.git/info/exclude` included. Naming an ignored directory searches it, and so does `include_ignored`. When nothing is found, the result says that paths were left out.
- **`edit` can change every occurrence,** with `replace_all`. A refused edit says which lines hold the text, or where its first line is with other spacing.
- **`edit` works on files up to 4 MB,** from 256 KB, and `/rewind` with it. A file with Windows line ends can be edited over several lines, and keeps them.
- **`create_file` makes the directories a file needs.** `/rewind` takes them away again if nothing else is in them.
- **`[verify]` runs once a round,** after its last change. It ran after every one, so a change over five files ran your tests five times, four of them on a change half made. Without a policy it asks once a round too.

### Fixed

- **A one-line change in a long file has a diff.** Any file over 256 lines had none, and no `+1 -1`. Only the lines from the first change to the last are compared now, which also spares the window's cards a 128 MB table on a file of 4,000 lines.
- **A search reads a file to its end.** It stopped at 1 MB.
- **A long search result keeps its last line,** the one that says it is incomplete. It fell off the end.
- **A match far along a line is shown.** The line was cut at 400 bytes from its start.

### Changed

- The room kept for each of thoth's own tool descriptions is 6 KB, from 4.
- `scripts/live/stubhoosh.py` has `round:`, several tool calls at once. `agnos-hostile.py` has six cases on real files, and `real-providers.py` two: a line far into a long file, and a rename.

### Known

- **Nothing moves or deletes a file,** except through `shell`.
- **A reply stops at 4,096 tokens** unless `[hoosh].max_tokens` says otherwise, about 16 KB, so a longer new file takes a `create_file` and then edits.
- **A pattern with no fixed text in it** is slow on a very large tree: `(foo|bar)\w+` reads about 6 MB a second, and a search stops at 20 s and says so. Most patterns hold some text, and take about a second over 90 MB.

### Verified

- 990 (gui) + 2760 (core) + 2362 (agent) + 1060 (tui) + 190 (render) = 7,362 assertions, 0 failures, on Linux with stdin closed and held open, under `qemu-aarch64` and on a Raspberry Pi. macOS passes natively (7,303).
- **On AGNOS** (1.57.20): ring 3, `--turn` (hoosh 2.12.5, daimon 2.5.6), `--hostile` (211 runs, 0 flagged, the six new cases among them) and `--tui` (75 steps) pass.
- The new code was broken on purpose in 32 ways. The tests caught 27, were strengthened, and now catch them all.
- A pattern's shortcut (only lines that hold its fixed text go to the engine) gives the same answer with and without it on 750 pairs of pattern and line.
- A real run each in one-shot, the line REPL, the TUI and the window, against a scripted gateway: a change over several files in one round, one check, and `/rewind`. `hostile-wire.py` and `acp-drive.py` pass on Linux.
- **Not run:** a real model with the new arguments (`scripts/live/real-providers.py --only long-file,rename,edit`), iron, and Windows past the build lane.

## [0.56.4] - 2026-12-21

**Repair batch 22: what AGNOS closed.** agnos 1.57.18 gave its programs a working directory, a console that is most of a terminal, channels that wait and an fd that can be waited on. thoth stood in for each, and now uses the kernel's.

**What changes for you, on AGNOS:**

- **The screen looks like thoth.** Rules, boxes and corners are drawn as lines, accents and `·` and `…` show, and the cursor is the console's own. It was ASCII. A character the console's font lacks, `—` or `●` or the spinner, is drawn as the nearest one it has.
- **It is quicker.** Frames are no longer copied to the serial port: a 20 KB reply is on the screen in 1 s, down from 2.7.
- **Esc stops a silent reply in under half a second.** It waited for the model's next word or the deadline, 11 s in the same test. The indicator turns through the silence too, and an editor's cancel reaches one.
- **`thoth acp` moves to the session's directory,** and so will anything it starts.
- **Stores are 0600 there,** as everywhere else: conversations, tool pins, history and logs. They were 0644. An existing input history or log keeps its mode.
- **The full screen needs agnos 1.57.18.** On an older kernel thoth says so and is the line REPL. The project jail holds on both.

### Fixed

- **A slow terminal loses nothing.** On a terminal channel thoth kept to a rate and lost bytes when the emulator looked away. The kernel now holds the writer, and the pacing is gone.
- **Reads and writes of the standard streams** passed AGNOS no fourth argument, so whether one waited depended on the call before it.
- `--help`, the config example, the guides and four ADRs no longer say that AGNOS drops a file's mode, syncs the whole disk or cannot wait on an fd.

### Changed

- `src/term.cyr`'s console filter, which tracked a cursor, a grid and colours, is a table of glyphs. It is held to the kernel's own font by a test.
- `scripts/live/agnos-tui.py` reads the framebuffer cell by cell, since the serial log no longer carries the frame. It checks the glyphs and the cursor, and a stream that goes silent.
- `scripts/live/agnos-hostile.py` also checks each store's mode on the disk, a cancel in a silent stream, and a second session in another directory.
- `scripts/live/stubhoosh.py` has `hush: N`, a provider that says one word and stops.
- Both filings from agnos are closed, in `docs/development/issues/archived/`.

### Known

- **On AGNOS, the turn after an Esc waits for hoosh,** about 6 s after a flowing reply and up to 15 s after a silent one, as it did before. hoosh serves one request at a time there and learns late that the last client left, partly because agnos goes on taking bytes for a closed connection. Both are on the roadmap's waiting table.

### Verified

- 990 (gui) + 2760 (core) + 2175 (agent) + 1060 (tui) + 190 (render) = 7,175 assertions, 0 failures, on Linux with stdin closed and held open, under `qemu-aarch64` and on a Raspberry Pi. macOS passes natively (7,116).
- **On AGNOS** (1.57.20): ring 3, `--turn` (hoosh 2.12.5, daimon 2.5.6), `--hostile` (204 runs, and the stores once more with the input history, 0 flagged) and `--tui` (75 steps) pass. 0.56.3 fails 9 of the same steps.
- **On agnos 1.57.17:** the jail class of the hostile pass, 0 flagged, so the older kernel's jail still holds, and the full screen refuses with its reason.
- Twenty fixes were broken again on purpose, and the suites caught every one.
- `hostile-wire.py` flags none of its 151 scenarios and `acp-drive.py` passes, on Linux and macOS. The TUI was driven live in a pty, and the window on a headless compositor.
- **Not run:** iron, and Windows past the build lane.

## [0.56.3] - 2026-12-20

**Repair batch 21: what comes back, what you type, and the command line,** tested against the real Anthropic and OpenAI APIs. hoosh 2.12.5 is repaired with it: OpenAI's models from GPT-5.2 up refused every request.

**What changes for you:**

- **OpenAI's current models work,** with hoosh 2.12.5. Five cannot use tools yet (`gpt-6-astra`, `6.1-sol`, `6.2-sol`, `6.2-astra`, `6.3-astra`), and hoosh says so: OpenAI serves theirs on another endpoint. The others from GPT-5.4 up use tools with reasoning off.
- **A tool's whole answer reaches the model.** Only the first block of an MCP result was read, so "2 records found" arrived without the records.
- **A large MCP registry no longer pushes out `read_file`, `search`, `edit` and `shell`.** thoth's own tools go in first, and any tool left out for want of room is named.
- **You can type `é`, `ï` and `€` in the TUI.** They were dropped. Delete works, and so do Home and End under tmux and rxvt.
- **An option thoth does not know is refused,** with exit code 2. `thoth --model x "fix it"` sent `--model x fix it` to the model. `--` ends the options, and `thoth gui` and `thoth acp` take `--logs` and `--tier`.
- **A provider's reason is shown everywhere.** The window asked "is hoosh reachable?" under a refusal the provider had explained, and a script saw only "HTTP error 502".
- **Esc closes the window on the second press.** A stop pressed as a turn ended used to close it, with the draft.
- **A long command keeps its end,** in `/run` and for the model's `shell`: a failed build's error is there.
- **`Yes` at a prompt means yes.** Only `y`, `Y` and `yes` did.

### Fixed

- **kitty and its kin:** Esc closes find and the picker. With NumLock on, Right moved a word and Ctrl-C did nothing.
- **The composer's caret** sat one cell right of the text for each accented character, and a wrapped row could cut one in half.
- **`/context` and the status bar** measured the plain path's 32 KiB. With tools on, the default, 76 KiB is sent, so they turned red too soon.
- **`--events`** with no task opened the TUI over its own stream, and with `-o` exited 0 when the file could not be written.
- **An alias and its arguments** past 1 KB were cut without a word. The limit is 16 KB, and a longer line is refused.
- An unquoted task lost every word after the 63rd.
- **On the Windows lane** a `cmd.exe` in the project was run in place of the real one, for every command. It is started by its full path now.

### Added

- **`scripts/live/real-providers.py`:** thirteen scenarios against real models, through a private hoosh. Keys go only into hoosh's environment.
- `tests/cases/results.cyr`.

### Changed

- **Unused functions are left out of the binary** (`dce`): x86_64 goes from 5.27 MB to 2.77 MB, AGNOS from 5.26 to 2.76, aarch64 from 6.46 to 5.96.
- `--help`, the shell completions, the config example, README and the guides say what the code does: when the loop runs, streamed usage, alias refusals, the order of events, exit codes.

### Verified

- 985 (gui) + 2747 (core) + 2162 (agent) + 1098 (tui) + 190 (render) = 7,182 assertions, 0 failures, on Linux with stdin closed and held open, under `qemu-aarch64` and on a Raspberry Pi. macOS passes natively (7,123).
- **Real providers,** through hoosh 2.12.5: `real-providers.py` passes 39 of 39 on claude-haiku-5-5, gpt-5.4-mini and gpt-6-luna. claude-sonnet-5-5 and gpt-4.1-mini passed the same work earlier on this tree. On 0.56.2 with hoosh 2.12.4, every OpenAI model from GPT-5.2 up failed. **Gemini was not tested:** the key works, and its account has no credit.
- **Old against new, with Claude answering:** a two-block tool result (the old build could not say who owned the record), 120 MCP tools (the old build said it had no tool to read a file), and typed accents.
- Twenty-one fixes were broken again on purpose, and the suites caught every one.
- `hostile-wire.py` flags none of its 151 scenarios and `acp-drive.py` passes, on Linux and macOS. The TUI in a pty and the window on a headless compositor were driven live, against Claude.
- **On Windows,** with the lane's nine vendored names stubbed: a planted `cmd.exe` ran under 0.56.2 and does not now.
- **On AGNOS** (1.57.20): ring 3, `--turn` (hoosh 2.12.5, daimon 2.5.6), `--hostile` (204 runs, 0 flagged) and `--tui` (61 steps) pass.
- **Not run:** iron.

## [0.56.2] - 2026-12-20

**Repair batch 20: what the model reads, and what thoth keeps.** The review's worst defects are fixed, `/rewind` and the shared session file among them, and the toolchain moves to cyrius 6.7.24. Three siblings are repaired with it: agnosai 2.8.7, hoosh 2.12.4 and sit 1.13.5.

**What changes for you:**

- **Commands find your toolchain.** `shell`, `/run`, `[verify]` and `[hooks]` run with your `PATH`, `HOME` and a few more names. They ran with nothing, so `cyrius test` failed with 127. `[shell].env` adds names, from your global config only.
- **Source code reaches the model as it is.** `task-list`, `lodash@4.17.21` and `git@github.com:org/repo` are no longer `[REDACTED]`, and a token after `Bearer` now is.
- **A turn that stops early stays.** At the round limit, on Esc, a budget stop or a gateway error, the request is kept with a list of what ran, so `continue` works. A reply that breaks off is kept and marked.
- **`/compact` reads all of what it summarizes,** one small call per 24 KB. If a call fails, only what was summarized stops being sent. `[hoosh].compact_at` no longer compacts after every turn.
- **`/rewind` undoes thoth's write and nothing else.** A file changed since is left alone and named. `/rewind last` again goes one turn further back.
- **Two thoths can share one `[session].file`.** What each did is kept. A conversation both went on with becomes two.
- **`/git` is about five times faster** on a large repository: 9.4 s to 1.9 s over 4,454 files.

### Fixed

- **A tool call that cannot be sent back is answered, never dropped.** Arguments may be 128 KiB, from 16. One cut by the output ceiling goes back as `{}` with a result that says why and what to do. It used to go back as broken JSON, and the provider then refused the whole conversation.
- **A model's raw line breaks inside a JSON string are mended,** in tool calls, replies and tool results. bayan refuses them since 1.11.2, and local models write them.
- **The recap no longer drops out of the conversation** when the 40-message cap moves its place, or after `/retry`. `/clear` after `/compact` no longer holds back the next prompt.
- **`/new`, `/rename`, `/delete` and `/switch` are saved.** A deleted conversation came back at the next start.
- **`AGENTS.md` goes with a mneme recall.** It was read only when mneme did not answer.
- **A daimon tool call past daimon's 64 KiB limit** tells the model to send less. The model read a bare HTTP status.
- **A reply that broke off no longer marks the gateway as down,** and the window says what happened.
- **An `edit` cannot write `[REDACTED]` over the value it stands for,** and an `old_string` holding it is told what it is.
- **The move to sandhi 1.14 had cost the reason for a refused stream:** a 429 read as "is the gateway up?". The suite missed it, because its fake gateway kept the old contract.
- The git walk forks with the allocator's locks held (`fork_safe`), and a directory is not a regular file on the Windows lane.

### Added

- `[shell].env`, and `tests/cases/kept.cyr`.

### Changed

- **cyrius 6.7.18 → 6.7.24,** the last of the 6.7 line, with its stdlib re-synced (`lib/agnosys.cyr` is retired). The x86_64 binary goes from 6.86 MB to 5.27 MB.
- **agnosai-guard 2.8.7:** the redactor is rewritten. A key needs a word boundary and a token of real length, and a match ends where the token does. It runs in one pass, so thoth's 2 KiB window is gone, and with it the secret that could hide across a window's edge.
- **sit-read 1.13.5 and sankoch 2.10.2.** hoosh 2.12.4 checks the JSON it puts into a provider's request.
- **`state.md` is one page:** the version, platforms, dependencies, known gaps and what is in progress. Its version log is gone, since this file has every entry; five of them (0.32.1, 0.32.3 to 0.32.5, 0.33.0) had lost their headers here and have them back.
- **Roadmap:** batches 21 and 22 are what is left of the review. ADR-0014 and ADR-0021 have addenda.

### Verified

- 971 (gui) + 2706 (core) + 2127 (agent) + 1074 (tui) + 190 (render) = 7,068 assertions, 0 failures, on Linux with stdin closed and held open, under `qemu-aarch64` and on a Raspberry Pi. macOS passes natively (7,009).
- **Each defect was reproduced on 0.56.1 first,** against a scripted gateway, and is gone on this build. Sixteen of the fixes were broken again on purpose, and the suite caught every one.
- **The redactor on real source,** 1,861 files of seven repositories: 2.8.6 changed 185 lines, 2.8.7 changes 59, nearly all of them real addresses. A clean 60 KB result scans in 0.24 ms.
- **hoosh 2.12.4 in front of a stub provider:** a cut call and one that closed its object early both reach it as `{}`. Through 2.12.3 the first was not JSON, and the second put its own fields into the request.
- `hostile-wire.py` flags none of its 151 scenarios and `acp-drive.py` passes, on Linux and macOS. The TUI in a pty and the window on a headless compositor were driven live.
- **On AGNOS** (1.57.20): ring 3, `--turn` (hoosh 2.12.4, daimon 2.5.6), `--hostile` (204 runs, 0 flagged) and `--tui` (61 steps) pass.
- **Not run:** a real provider, and iron. Windows still stops on the same nine vendored names.

## [0.56.1] - 2026-12-20

**A dependency refresh, and a review of thoth against the field.** agnosai-guard, avatara and sit move to their newest tags. The review reproduced its worst findings on this binary, and they are repair batches 20 to 22 on the roadmap: **nothing it found is fixed here.**

**What changes for you:** nothing you should notice. The injection scan is about five times faster, and `/git` keeps less memory.

### Changed

- **agnosai-guard 2.3.7 → 2.8.6.** The injection scanner makes one pass where it made 31. The redactor's code did not change, so its 2 KiB window stays. The bundle needs the stdlib's `unicode/casefold`, which `unicode` already brings.
- **sit-read 1.13.3 → 1.13.4.** patra starts once a process, not once per open. Its security fixes are in `sit serve`, which thoth does not carry. sankoch stays at 2.8.9, the version sit 1.13.4 is built on.
- **avatara 2.16.1 → 2.17.0.** One new function, `profile_eq`, which thoth does not call.
- **Roadmap:** repair batches 20 to 23, the waiting table re-read (eight rows closed upstream, five of them AGNOS's at 1.57.18), and F8's, F12's and F13's gates corrected. F12 needs no change in kavach.
- **Gap review,** both twins: where the field is, gaps 10 to 24, six questions, and the claims about agnosai and model switching that had gone stale.

### Not changed

- **bhava is not vendored.** Nothing in thoth used it, and a bundle joins with the seam that needs it. 3.1.3 was tried in a scratch copy: it builds on x86_64, aarch64 and AGNOS once a `log_init` clash is renamed, and adds 826 KB. That is gap 23.

### Verified

- 971 (gui) + 2705 (core) + 1967 (agent) + 1074 (tui) + 190 (render) = 6,907 assertions, 0 failures, on Linux with stdin closed and held open, under `qemu-aarch64` and on a Raspberry Pi. macOS passes natively (6,848).
- **The guard, old against new:** 120,269 fuzzed inputs, the same verdict and the same redaction on every one. The scan over 16 MB took 0.31 s, from 1.50 s.
- Warning sets match 0.56.0's on all four lanes, but for the static-data size (265 KB to 294 KB: the scan's tables).
- `acp-drive.py` passes on Linux with a real daimon and on macOS, and `hostile-wire.py` flags nothing on either. ACP's published schema was not fetched, so frames were held to the driver's own checks.
- The TUI in a pty and the window on a headless compositor, driven live: an injection is marked, a key is redacted.
- **On AGNOS** (1.57.20): ring 3, `--turn` (hoosh 2.12.3, daimon 2.5.6), `--hostile` (204 runs, 0 flagged) and `--tui` (61 steps) pass.
- **Not run:** a real provider, and iron.

## [0.56.0] - 2026-11-08

**F13, first cut: `thoth acp`.** An editor can now drive thoth over the Agent Client Protocol (v1), on stdin and stdout. It is a surface over the existing turn, not a second loop, so the t-ron gate, the tool pins, the budget and the stop reasons are the ones the TUI has ([ADR-0024](docs/adr/0024-acp-is-a-surface-not-a-second-loop.md), [guide](docs/guides/acp.md)). The arc's turn came early: F8's gate is still shut, and F9, F11 and F12 wait on rulings, so under the roadmap's rule the next open arc took the number. Dependencies are at their latest tags.

**What changes for you:**

- Point an editor's custom-agent setting at `thoth acp`. Replies and reasoning stream, tool calls appear with their kind, location, arguments and result, and a gated action asks through the editor.
- Each session works in the directory the editor names, with that directory's `AGENTS.md`, memory and project config. A project's config may only tighten, as anywhere else.
- Stop ends the turn as `cancelled`, including a running command and a pending permission.
- What is not offered is not advertised: `session/load`, images, audio, the editor's `fs/*` and `terminal/*`, and slash commands. An editor's `mcpServers` are not connected, and the session says so once. thoth's tools come from daimon. The roadmap lists the cuts still to come.

### Added

- **`thoth acp`** (`src/acp.cyr`): `initialize`, `session/new`, `session/prompt`, `session/cancel`, `session/update` and `session/request_permission`. Windows has no `dup2` in this floor, so there it says so and exits 1.
- **Protocol stdout is claimed.** The real stdin and stdout move to private close-on-exec descriptors, fd 1 becomes stderr and fd 0 becomes `/dev/null`, so neither a writer that ignores the output mode nor a child can reach the protocol stream.
- **`_acp_json_is_object`:** a strict JSON reader that decides whether a tool call's arguments may go out as an object. The parser is forgiving about what follows a value and about control bytes in a string, and either would let a model write outside `rawInput`.
- **Seams for a surface that takes a turn as data:** `reply_observer_set`, `reason_sink_set`, `events_observer_set` and `events_tool_text`, and `confirm_surface_set` in the gate. Nothing else binds them, so the other surfaces are byte for byte what they were.
- **`scripts/live/acp-drive.py`:** a hostile editor against a real process, launched away from the session's directory. It can also validate every frame against ACP's published schema, read as data. **`tests/agnos/hostile.cyr`** gains the `A` row, an ACP client in ring 3 (`THOTH_HOSTILE_ONLY=acp`). `stubhoosh.py` gains `STUB_WATCH`.
- **Benchmarks:** `acp_scan_args_4k` 18.8 us, `acp_reply_chunk` 1.3 us.

### Changed

- **Dependencies:** agnosai-guard 2.3.0 → 2.3.7, whose bundle changes only its version line. The stack this release was run against is hoosh 2.10.3 and daimon 2.5.6. The waiting table is re-read against them and puka 0.7.3.
- **Roadmap:** F13 moves to 0.56.x, and F8, F9, F11, F10 and F12 each move up one. Gate 2's number is corrected.
- `hostile-wire.py --serve` takes the last `wire:<n>` in a request, so a session's earlier prompts do not pick its scenario.

### Fixed

- **An intermittent test failure, found in this release's lanes.** `test_net_left_calls` bound a guessed port without checking the result, in a range that overlaps the kernel's ephemeral ports, so a port lingering in `TIME_WAIT` failed three assertions that were about something else. All three network tests now take a free port under that range and assert they got one. Holding the port reproduces the same three failures, and the fixed suite passed 25 runs in a row.

### Verified

- 971 (gui) + 2701 (core) + 1960 (agent) + 1074 (tui) + 190 (render) = 6,896 assertions, 0 failures, on Linux from a clean copy with stdin closed and held open. macOS passes natively (6,837). aarch64 passes under `qemu-aarch64` and on a Raspberry Pi (6,892 each): that run predates the last change, four premise assertions in one test file, and the Pi was unreachable for a rerun.
- **The hostile client:** 94 steps on Linux with a real daimon, 19,222 frames validated against ACP's published schema, and 89 steps each on macOS and the Pi. It covers every refusal, a cancel at each wait, garbage up to 6 MiB, 1,000,000 nested brackets, a client that vanishes, and a reader that closes its pipe. It caught a real bug in this cut: a second session's model was told the first one's directory.
- **On AGNOS:** the ring-3 client ran 13 steps and 26 frames on the real kernel, with a session directory that is not `$PWD`, an allowed and a rejected write checked on disk. The hostile pass (204 runs, 0 flagged), `--turn`, `--tui` (61 steps) and ring 3 all pass.
- 43 mutants of the protocol and the gate's seam: 41 caught, and 2 are equivalent because a later check refuses the same input.
- Warning sets match 0.55.3's on all four lanes. Both hostile-wire runs flag nothing.
- **Not run:** a real editor. The official ACP SDK's own client did not run either, because executing the downloaded package was declined, so its published schema was checked instead. Iron was not run. Whether a command a session starts on AGNOS inherits its directory is not proved.

## [0.55.3] - 2026-11-06

**Repair batch 19: sit 1.13.3, and a repository thoth cannot read is no longer a clean one.** sit moves from 1.13.0 to 1.13.3. Its new read API can say it has no answer, and thoth now asks, so a broken repository, a tree bomb or a held store stops reading as clean. Its link and memory fixes come with it. A guest run and the Mac suite found that sit's symlink guards were all off on AGNOS and macOS, so 1.13.3 was patched here to turn them on. agnosai-guard moves to 2.3.0.

**What changes for you:**

- `/git` says `no answer` and why when sit cannot tell, and `/state` and the status bar say so too (`main ?`). A broken HEAD used to list every file as new.
- A file sit cannot compare, such as one under a `filter` or over 16 MiB, shows `?` in the tree and in `/git`. It is not counted as changed, and `/state` no longer calls that tree clean.
- **A `.git` link that leaves the directory no longer reads.** That includes Android `repo` checkouts (`.git -> ../../.repo/projects/...`), because the shape cannot be told from the attack. Move the store into the directory, or link it from inside.
- A CRLF working copy of an LF blob under `.gitattributes` is clean, as git has it.
- `/git <file>` takes up to 8 MiB and 50,000 lines, and says so past that. A store lock is waited on for 1 s, not 60.
- On AGNOS, `/git` and the status bar find the repository at `$PWD`.

### Fixed

- **A planted `.git` link showed another repository.** `.git -> ../victim/.git` put its branch and status on the status bar and in `/git`. Refused now (sit 1.13.1).
- **`/git <path>` read through a tracked link.** A link retargeted in the worktree put the file it pointed at into the diff, wherever that was. A link's side is its target now, as git stores it (sit 1.13.2).
- **"Could not read it" read as an answer.** A missing HEAD tree listed every file as new, a tree bomb listed one, a broken blob diffed as all-added, and too big to diff read as no changes. `/git`, `/state`, the status bar and the window now ask `sit_last_result` and say `no answer`.
- **A held store hung `/git` for ever.** `flock` needs only read access, so anyone who could read a shared `.sit` could do it. A wait now ends at 1 s, so a hostile store costs `/git` about 3 s across its three calls. On the same lab 0.55.2 was still hung when killed.
- **A diff's size had no limit.** Two million lines cost 329 MB. They now cost 14 MB and a line saying why.
- **`/git` and the status bar never found a repository at `$PWD` on AGNOS.** `sit_repo_open(".")` read the disk root, where `.` lands with no working directory. It was the one project-relative path 0.55.1 missed. Every `/git` on the guest said no repository.
- **Every symlink guard in sit was off on AGNOS.** `path_is_symlink` was a deliberate no-op, on the belief that AGNOS has no lstat, and `lstat#102` has been there since agnos 1.56.53. Rooting `/git` at `$PWD` made that reachable: on the guest a planted `.git` showed the other repository, and a tracked link put an outside file in a diff. Fixed in sit 1.13.3, with a fallback for FAT volumes, which cannot hold a link.
- **They were off on macOS too.** sit passed Linux's `AT_FDCWD` and `AT_SYMLINK_NOFOLLOW` to Darwin, so every lstat failed and read as "not a link". This cut's suite caught it on a real Mac. Fixed in sit 1.13.3, with per-target values.

### Changed

- **sit 1.13.0 → 1.13.3,** vendored from the local tree: 1.13.3 needs its tag before `scripts/sync-sit.sh` can fetch it. `git_repo_open` is the one way to a repository now, and sets the store wait and diff limit before the first call. `commit_tree_hex` leaves every lane's warning set.
- **agnosai-guard 2.2.5 → 2.3.0.** The bundle's only change is its version line: 2.3.0's tool loop is outside the guard profile.

### Added

- **`repo` scenarios in `./scripts/agnos-run.sh --hostile`:** real repositories read through sit on the guest, at `$PWD`, behind a `.git` link and a linked HEAD, with a broken HEAD and a retargeted tracked link. The pass is 203 runs now.

### Verified

- 971 (gui) + 2701 (core) + 1723 (agent) + 1074 (tui) + 190 (render) = 6,659 assertions, 0 failures, from a clean copy with stdin closed and with it held open.
- Break tests: 17 mutants in isolated copies, all caught. With sit's lstat fix reverted in a copy, the guest leaks the other repository's branch, its HEAD and the outside file, 5 flags.
- Warning sets match 0.55.2's on all four lanes, less `commit_tree_hex`. All five suites pass under `qemu-aarch64` and on a Raspberry Pi (6,659 each), macOS is green natively (2690 + 1711 + 1053 + 956 + 190), the hostile wire flags 0 of 152 on Linux and macOS, and rung 1, rung 2, rung 3 and the hostile pass on AGNOS all pass.
- An A/B lab on real repositories against 0.55.2 reproduced each attack above and each fix. The TUI in a pty and the window on a headless compositor show `main ?` and the `?` badge. `--tui` passes all 61 steps on a plain kernel, and the hostile pass all 203 runs.
- sit 1.13.3 through its own gates: 816 unit tests, 1,219 integration assertions, fuzz, poison A/B, the bundles reproducing, `--agnos` and `--aarch64` builds, and the 816 again on a real Mac. thoth's vendored bundle matches its dist byte for byte.
- Not run: iron, a repository on a FAT volume on AGNOS, and a real provider over TLS from the guest. On Windows sit's guards stay off, and that lane does not build past its POSIX-only paths, so nothing reaches them yet.

## [0.55.2] - 2026-11-06

**Rung 3: the TUI on AGNOS.** Type `thoth` at agnsh and the rich TUI comes up on the console, driven by real keys. The gate read "no termios" as "no raw terminal", and AGNOS has two routes to one: `kbscan#42` on the console, and a sized `#97` terminal channel under an emulator. Everything above `src/term.cyr` is unchanged. This closes v1.0's AGNOS gate.

**What changes for you:**

- On the AGNOS console `thoth` opens the TUI: the feed, the composer, the status bar, the file tree, the model picker, confirms from the keyboard, and Esc to stop a stream. Every key and chord works, on a US layout.
- The console draws ASCII, so a rule is dashes and `·` is `.`, one cell per glyph. It has no mouse, paste or clipboard, and `/copy` says so.
- Under an emulator that sizes its child's terminal, thoth runs the TUI there too, and follows a resize.
- A puka 0.6.25 window keeps the line REPL: puka sets no size and cooks its own lines, so Esc and the Ctrl keys would never arrive. Long lines there are no longer cut at 64 bytes.
- A `thoth -p` at agnsh and the line tier print clean ASCII on the console too. Nothing changes on Linux, macOS or Windows: their bytes are as they were.

### Added

- **Keys on the console** (`src/term.cyr`). `term_kbd_feed` decodes Set-1 scancodes into the bytes a terminal sends, modifiers and the `0xE0` prefix carried across drains, so `tui_read_key` stays one parser. It is pure, and runs in the suites on every host.
- **A console filter** (`src/term.cyr`). `fb_console` takes SGR colour, CUP and ED 2, drops every byte past 0x7E, prints an OSC's text, and draws no cursor. The filter gives it one ASCII cell per glyph, EL as spaces, a frame that never wraps or scrolls, the alternate screen as a clear, reverse video as colour, and a painted caret. [Note 006](docs/architecture/006-the-agnos-console-is-not-a-terminal.md) has the rules.
- **A sized terminal channel is a terminal.** `term_raw` takes keys from an end with a `CH_WINSZ_GET` size, `term_winsize` reads it, and the idle loop follows a change. An unsized end stays the line REPL.
- **`./scripts/agnos-run.sh --tui`** (`scripts/live/agnos-tui.py`, `tests/agnos/tuihost.cyr`). 61 steps from QEMU's keyboard, through the real agnsh, read back from the serial log and from screendumps, then a real puka window and a ring-3 emulator on a channel.
- **Filed with agnos:** a channel write drops the oldest record with no back-pressure, and the console's gaps, in the order thoth would retire its filter. Both are on the roadmap's waiting table.

### Fixed

- **AGNOS answered "a terminal" for every fd,** a pipe and a file included, and the tier needed a `TERM` no bare AGNOS sets. `ui_isatty` asks `fd_kind#111` now, and where `TERM` is unset the kernel's word stands in for it. A `TERM` that is set is still honoured, `dumb` included.
- **Two workers would have hung on AGNOS,** where `thread_create` runs the body inline. A network call with a surface bound parked for itself, and the spinner's worker never returned. Both now check `THREADS_CONCURRENT`. So on AGNOS a wait does not pump the surface, and Esc lands at the next frame.
- **A write of more than 64 bytes to a channel was cut off.** `emit`, `emit_n`, `emit_raw` and `oprintln` made one write, and `write#1` takes 64 bytes of a channel. All of them go through `fd1_all` now.
- **A channel lost a frame's bytes with nobody told.** A full inbox drops its oldest record. thoth keeps to 2 KB per 17 ms on every channel write: to a host draining at 60 Hz, the same session delivered about 160 KB before that and about 310 KB after. A kernel fix is filed, because this is a guess at the emulator's rate.
- **A prompt on AGNOS honoured a key typed ahead.** `term_flush_input` had no AGNOS arm: S-3 now holds there, through `CM_FLUSH` on a cooked console and by draining the keys in hand.
- `_net_pipe` read AGNOS's two u64 pipe fds as ints, so a poke went to stdin. It is unreachable on AGNOS while threads are serial.

### Changed

- A stream on the console paints for a quarter of its time at most: each console byte is a glyph and a COM1 write. A 20 KB reply went from over 90 s to under 5 s, and Esc from 2.3 s to 0.9 s.
- `frame_move`, `frame_clear`, `frame_clear_eol`, `/clear` and the alternate screen go through `fd1_write` instead of darshana's direct writers. The bytes are the same.

### Verified

- 971 (gui) + 2657 (core) + 1723 (agent) + 1074 (tui) + 190 (render) = 6,615 assertions, 0 failures, from a clean copy with stdin closed and with it held open.
- Break tests: 63 mutants in isolated copies, all caught, 51 by the suites and 12 on the guest. Eight survived at first, and each now has a test: the pacing mutant only fell once the test host drained at 60 Hz and checked every row of a frame.
- Warning sets are unchanged on all four lanes. All five suites pass under `qemu-aarch64` and on a Raspberry Pi (6,615 each), macOS is green natively (2646 + 1711 + 1053 + 956 + 190), the hostile wire flags 0 of 152 on Linux and macOS, and rung 1, rung 2 and the hostile pass on AGNOS all pass. `./scripts/agnos-run.sh --tui` passes all 61 steps on a plain kernel, a real puka window among them. A 168 KB TUI session on Linux is byte-identical to 0.55.1's, apart from the version.
- A real puka 0.6.25 window on aethersafha 0.18.2: thoth took the line REPL and completed a turn. Screendumps of every scene were read by eye, which is what caught the caret's lost background.
- Not run: iron. All of it ran under QEMU, so a real 16550 and a real keyboard are unproven, and the console's speed on iron is unmeasured. Not covered: a real provider over TLS from the guest, and a keyboard layout other than US.

## [0.55.1] - 2026-11-06

**The AGNOS hostile pass.** The 2026-11-05 audit's attacks had only ever run on Linux, and they now run against thoth in ring 3: `./scripts/agnos-run.sh --hostile`. It found two high-severity defects, both about what a path means on AGNOS, and both are fixed. Four kernel capabilities are filed with agnos.

**What changes for you:**

- On AGNOS a relative path now means `$PWD`, as agnos's userland ABI asks. `read_file`, `list_dir`, `search`, `edit`, `create_file`, `@file`, `/read`, `/write`, `-o`, the project map and the config walk all used to reach from the disk root. agnsh exports `PWD`, so a session started there lands in the directory it was started in.
- `edit` and `create_file` work on AGNOS now. They had no `.thoth/` to checkpoint in, unless one sat at the disk root.
- Nothing changes on any other platform.

### Fixed

- **The jail was the whole disk on AGNOS.** AGNOS has no working directory, so `.` is `/`, and "relative, with no `..`" meant anywhere. `read_file("etc/secret.txt")` returned the file, `list_dir(".")` listed the disk root, `search` walked every file, and `create_file("etc/x")` was stopped only by a missing checkpoint directory, which an image with `HOME=/` has. Each tool still checks the path as written, then resolves it through `fs_path`. [Note 005](docs/architecture/005-a-relative-path-is-not-the-kernels-to-resolve.md) is the rule.
- **A link with a target over 8 bytes read as no link on AGNOS.** The stdlib's `is_symlink` asks `readlink#70` with an 8-byte buffer, and agnos refuses a short buffer where Linux truncates. `read_file` and `search` followed `link-out -> /etc/secret.txt`, while `link-dir -> /etc` was refused. `fs_is_link` asks `lstat#102`, which has no buffer to outgrow. Every link check in thoth now goes through it.
- **A project's own `.thoth/config.cyml` under `$PWD` was never found on AGNOS,** because the walk started at the disk root.

### Added

- **`./scripts/agnos-run.sh --hostile`** (`scripts/live/agnos-hostile.py`, `tests/agnos/hostile.cyr`). One boot works through 198 scenarios: the 151 wire attacks, a gateway going silent at each stage, the jail, the capture and the stores, each with its own `HOME` and `PWD`. Verdicts come from the exit status, the wire and the image read back afterwards, and every store has a control that must write it. `hostile-wire.py --serve` serves the same scenarios to a thoth elsewhere.
- **Filed with agnos:** `readlink#70` truncating, a readiness wait on one fd, a kernel-held working directory (for a ruling), and a create mode on `open`. The wait also holds F8's second gate. They are on the roadmap's waiting table.

### Changed

- `src/exec.cyr` said a capturing shell on AGNOS was architecturally impossible. The floor has what one needs now, and what is missing is `/bin/sh`.
- The roadmap's "38 s against a 15 s deadline" was stock hoosh's `sleep_ms` loop holding the CPU, and not `sock_connect`. A listener that never accepts takes about 8 s, inside the connect deadline.

### Verified

- [The audit record](docs/audit/2026-11-06-agnos-hostile-pass.md). The wire kit on AGNOS: 151 of 151, no crash, no hang, no invalid JSON, no kernel fault.
- Suite 971 + 2655 + 1723 + 949 + 190 = 6,488, 0 failed (+53). A fresh copy with `.git` and an empty `HOME` passes 6,490, with stdin closed and held open.
- Break tests: 25 of 25 mutations failed a test, and on the guest, removing the seam flags 9 scenarios and restoring `is_symlink` flags exactly the two link scenarios.
- Warning sets are unchanged on all four lanes. All five suites pass under `qemu-aarch64` and on a Raspberry Pi (6,490 each), macOS is green natively (2646 + 1711 + 928 + 956 + 190), the hostile wire flags 0 of 152 rows on Linux and on macOS, rung 2 passes and ring 3 passes.
- Not covered: a real provider, which means TLS from the guest; modes and owners, with one user on AGNOS; FIFOs, which it does not have; the TUI; and iron. All of it ran under QEMU.

## [0.55.0] - 2026-11-06

**A real turn on AGNOS.** thoth, hoosh and daimon run natively on one image, and thoth drives a turn in ring 3 to a model on the host: a streamed reply, a tool round through t-ron and daimon, and `--json`. This is the rung the v1.0 gate's wording asks for. `./scripts/agnos-run.sh --turn` runs it. The turn found one real defect, in hoosh, and that is fixed in hoosh 2.10.1.

**What changes for you:**

- thoth on AGNOS needs hoosh 2.10.1. On anything earlier hoosh logs that it is serving and never reads a request, so a turn fails as an unreachable gateway. Nothing changes on other platforms.

### Added

- **`scripts/agnos-run.sh --turn`.** It builds hoosh and daimon `--agnos` in copies under `build/agnos-spine`, builds a plain kernel in a private copy, and hands everything to `agnos/scripts/smoke/spine-turn-smoke.sh`. A launcher in the `/bin/agnsh` slot starts the two services and runs three one-shot turns, so no kernel hook is involved and it tests the kernel as it ships. `HOOSH_BIN` or `DAIMON_BIN` names a binary to test as it stands.
- **The runner reads the wire, not thoth's word.** A tool round passes only if its result is in the provider's log and the model answered after it. Its gates hold: stock hoosh 2.10.0 fails them, hoosh with only its pool guard removed fails them, and a t-ron policy denying the tool fails the tool-round gate alone.
- `stubhoosh.py` gains `call: <tool>`, which calls any tool by name and logs what comes back.

### Fixed

- **hoosh never read a request on AGNOS** (hoosh 2.10.1). `thread_create` has no second thread there and runs its body inline, so hoosh's first forever-loop never returned and the accept loop never ran. hoosh printed that it was serving, and a client connected and waited. The fix keys on `THREADS_CONCURRENT`: no forever-thread starts, and the accept loop runs each job itself.
- A path joined to a home of `/` read `//.thoth/toolpins`. `HOME` is `/` on AGNOS.

### Changed

- **hoosh 2.10.1,** which also moves bote-core 3.8.12 → 3.8.15, its one dep behind latest. `tools/list` and a `tools/call` are byte-identical to 2.10.0's. Its gates are clean, 1,737 assertions pass, and its benchmarks are recorded.
- On AGNOS, hoosh serves one request at a time and nothing runs on a timer. It says so at startup.
- The roadmap's waiting table loses the hoosh `--agnos` row, and rung 1's `--version` smoke stays in every release.

### Verified

- Suite 971 + 2602 + 1723 + 949 + 190 = 6,435, 0 failed (+3). A copy with `.git` and an empty `HOME` passes 6,437, with stdin closed and held open.
- Rung 2 passes from the trees as they stand, on agnos 1.57.17, hoosh 2.10.1 and daimon 2.5.5.
- Break tests: 7 of 7 mutations of this cut's code failed a test, and the three controls above failed the runner.
- Warning sets are unchanged on all four lanes. All five suites pass under `qemu-aarch64` and on a Raspberry Pi (6,437 each), macOS is green natively (2593 + 1711 + 928 + 956 + 190), the hostile wire flags 0 of 152 rows on Linux and on macOS, and ring 3 passes.
- Not run: the Windows lane past its warning set, a real provider on AGNOS, which means TLS from the guest, or thoth's REPL there. The turn is one-shot.

## [0.54.4] - 2026-11-06

**Repair batch 18: daimon's pin record, a stall hoosh was hiding, and a stop `--json` could not see.** thoth takes daimon 2.5.4's tool pins where it holds none of its own, so a swapped definition no longer reaches the model after a store is lost. `[hoosh].timeout_ms` counts a stream's frames, so a provider gone quiet behind hoosh ends the turn. A turn thoth stops itself prints its object under `--json`. t-ron and agnosai-guard move to 2.2.5, and the rest of the stack was already current.

**What changes for you:**

- With daimon 2.5.4 or later, a tool thoth holds no pin for takes daimon's pin, whether the store was deleted, refused, or this is a new machine. A definition daimon reads as changed is withheld, where it used to be a first sight. The first run on a fresh store says how many pins it took.
- A provider that stalls now ends the turn at `[hoosh].timeout_ms`, with a line saying so. A model silent for longer than that before its first frame (a local model loading, say) stops too: raise the key.
- A budget stop, the iteration cap or a full working set now prints the `--json` object, with `stopped` and `stopped_why`. The exit is still 1. Stderr names the stop and the key that moves it, instead of `no completion returned`.

### Changed

- **thoth reads daimon's pin record** (ADR-0022's addendum). thoth's digest is compared with `definition_sha256` on every probe, and if they differ it says so and leaves daimon's pin unused for that tool. With no local pin it takes `pinned_sha256`, so a change daimon saw takes the ordinary CHANGED path. On a real daimon 2.5.5 with a swapped description, 0.54.3 sent it to the model with the store deleted and with the store refused. 0.54.4 withholds it in both and keeps the other 13 tools. A refused store stays on disk as evidence.
- **A local pin wins, both ways.** `/tools trust` accepts for this client, so daimon can keep reading `changed` after an upgrade you accepted, and `/tools` shows `pinned · daimon reads it as changed`. A trusted name skips daimon's word at the next probe, or the trust would undo itself. daimon's per-consumer accept needs a token thoth does not hold, so it is a gap-review candidate.
- `/state` adds a row for daimon's record: the state of its store, how many pins came from it and how many from its earlier runs, what it reads as changed, and any digest that differs. `/tools` marks `pinned (from daimon)`. `--events` carries `from_daimon` on `tool_pinned` and `tool_withheld`.
- **t-ron 2.2.4 → 2.2.5:** two internal constructors renamed, which thoth never called, and bote-core 3.8.15, the same as thoth's. **agnosai-guard 2.2.4 → 2.2.5:** allocator forms, and a redactor that builds by runs. A 6,211-case corpus of secrets, near misses, NULs and noise gives byte-identical redaction and scan results on both bundles.
- The waiting table is re-read: daimon's row is closed, and setu 0.9.1 changes no wire, so F8's gate stands. cyrius 6.7.18, hoosh 2.10.0, bote 3.8.15 and every other bundle are already their newest tags.

### Fixed

- **A provider gone quiet behind hoosh never tripped `[hoosh].timeout_ms`.** The deadline was per read, and hoosh's `: keep-alive` comment every 15 s restarted it. Reproduced for the first time on real hoosh 2.10.0, with a provider that sends one token and stops: with an 18 s deadline, 0.54.3 was still hung when killed at 42 s and 0.54.4 stops at 18.0 s. On the stub, a 1.5 s deadline now ends both a plain and an agentic turn within 0.1 s of it. A stream sending frames runs past the deadline as before, and `timeout_ms = 0` still means none. On AGNOS the deadline has no poll to run on, so a keep-alive still restarts it.
- **A stall read as an unreachable gateway.** It now says the gateway held the stream open and the provider stalled, on every surface, `--events` included, and the status bar stays up.
- **A budget stop printed no object under `--json`,** so a script got nothing to parse. The iteration cap and a full working set had the same gap, and all three now print one, `-o` included.
- **`--events` reported a budget stop at the dispatch chokepoint as `no model backend wired`.** It now gives the stop's reason, with `stopped`.
- **The iteration cap read as a hoosh failure in the window.** It now shows its own notice.
- The tool result a withheld tool returns said the definition changed "this session", which was wrong for a pin from an earlier run or from daimon.

### Verified

- Suite 971 + 2599 + 1723 + 949 + 190 = 6,432, 0 failed (+146). A copy with `.git` and an empty `HOME` passes 6,434, with stdin closed and held open.
- Break tests: 44 of 44 mutations failed a test.
- Warning sets are unchanged on all four lanes. All five suites pass under `qemu-aarch64` and on a Raspberry Pi (6,434 each), macOS is green natively (2590 + 1711 + 928 + 956 + 190), the hostile wire flags 0 of 152 rows on Linux and on macOS, and ring 3 passes.
- The TUI in a pty against a real daimon, with a refused store, a swapped tool and a stall, and the window on a headless compositor through a stall: the line renders, the gateway stays up, and the next turn answers. hoosh and daimon were real binaries where it mattered: hoosh for the stall, daimon for every pin run.
- Not run: the Windows lane past its warning set, and the stall on AGNOS, which has no idle turn to run it.

## [0.54.3] - 2026-11-06

**Repair batch 17: the audit's remainder, ruled.** A repository can tighten the stall deadline and the log and do nothing else to them, the project map leaves the `system` role, and a cost ceiling works with no `[pricing]` table. The fifth item, the pin store thoth refuses, stays as shipped, and its repair is filed with daimon. This closes 0.54.x: the next arc is 0.55.0.

**What changes for you:**

- `[budget].max_cost_micro` now fires on a model with no `[pricing]` rate, using the gateway's figure for each response, as long as `[hoosh].url` is yours. `/state` says how many responses were priced that way.
- A repository's `.thoth/config.cyml` can no longer lengthen or switch off `[hoosh].timeout_ms`, or quieten `[log].level`. A refused value is named at startup.
- If you relied on `timeout_ms = 0` in a project's config, move it to `~/.thoth/config.cyml`.

### Changed

- **A repository may only shorten `[hoosh].timeout_ms`** (gap-review question 4). Beside a repository-redirected gateway, a local `0` was a hang. Against a gateway that never answers, with the operator's deadline at 2 s and a repository's `timeout_ms = 0`, 0.54.2 was still hung when killed at 14 s and 0.54.3 stops at 2.0 s.
- **A repository may only add detail to `[log].level`** (question 7). A clone's `off` silenced the operator's log, and its `error` narrowed a `--logs` capture to one line of the six the same run writes now. A global file with no global level has the default info as its floor.
- **The project map is a user message** (question 5), after the recap and before the history, because nothing a repository controls belongs at system level. The header now says thoth added the message and that it asks for nothing. Three runs of ten navigation tasks on claude-haiku-5-5 in a 328-file tree (29 of 30 pairs; one run hit the round limit): a median turn of 21.6k tokens as a user message, 21.3k as a system message and 22.2k with the map off. One search-heavy task ranged from 112k to 331k, and the other nine total 548k, 572k and 580k. The role moved nothing measurable, and the 27% saving from the not-verified pass (another tree, one run each) did not reproduce here.
- **The cost tally falls back to the gateway's figure** (question 6): your rate first, then `usage.cost_micro_usd`, and only from a gateway you chose. A repository's `[hoosh].url` never prices. hoosh's 0 reads as no figure, so a local provider stays unpriced and keeps its warning. For a model hoosh has no price for, its figure is a provider-wide estimate. On a real provider with no `[pricing]` and a ceiling already met, 0.54.2 ran all three rounds of a task and 0.54.3 stopped after the first, streaming and blocking.
- `/state`'s cost row says when the gateway's figure is in the total, and its budget row counts those responses.
- **Project knowledge that lived only in agent memory is now in the repo.** New: `docs/guides/toolchain-refresh.md`, `docs/guides/writing-tests.md`, `docs/architecture/004-what-the-compiler-does-not-tell-you.md`. `docs/guides/verification-pass.md` gains harness traps, shipping a toolchain to `ecb`, and debugging a stuck turn, and `docs/examples/README.md` gains a t-ron policy.
- **`CLAUDE.md` states the release stop:** a `VERSION` bump ends the work until it is committed, tagged and published, after 0.54.0 and 0.54.1 went out with no tag. It also gains the versioning test and the ledger rules.

### Fixed

- `CLAUDE.md` and `CONTRIBUTING.md` said `var buf[N]` is N bytes. That holds for locals: a module-global array is N i64 slots, 8N bytes, re-measured on 6.7.18.

### Ruled, with no change

- **A pin store thoth refuses stays first sight, with a red line** (question 8). The alternative withheld every daimon tool until `/tools trust`, and an agent without its tools has lost the thing it is for. The repair belongs where the definitions live, and is filed as daimon's `docs/development/issues/2026-11-06-a-client-that-loses-its-tool-pins-has-nothing-to-repair-from.md`.

### Verified

- Suite 971 + 2508 + 1668 + 949 + 190 = 6,286, 0 failed (+100). A copy with `.git` and an empty `HOME` passes 6,288, with stdin closed and held open.
- Break tests: 23 of 23 mutations failed a test.
- Warning sets are unchanged on all four lanes. All five suites pass under `qemu-aarch64` and on a Raspberry Pi (6,288 each), macOS is green natively (2499 + 1656 + 928 + 956 + 190), the hostile wire is clean on Linux and macOS, ring 3 passes, and the aarch64 window drove a tool round under qemu.
- The TUI in a pty and the window on a headless compositor, each against the real gateway: a turn, `/state`, the budget row.

## [0.54.2] - 2026-11-06

**Repair batch 16: long replies and the composer.** A TUI frame is one write, a long reply no longer costs a full walk on every rebuild, a line wider than the window stays in view, and a picker row clips on a character.

**What changes for you:**

- The window's composer shows the end of a long line, with `<` for what is off to the left, and the caret stays on screen.
- A model id too wide for the picker ends in `…` and is never cut through a character.

### Fixed

- **The TUI paints in one write** (M-5). A full repaint took 174 `write` calls and a keystroke 17; they take 2 and 1, for the same 7,425 bytes. Frames go through a buffer in `src/util.cyr`, using darshana's existing `_buf` forms. The roadmap said this needed a darshana release, and it did not. Rendered screens match the old binary at all 22 steps of a scripted session.
- **A rebuild walked a long reply from its first line** (M-10). The measuring pass now leaves a checkpoint every 16 KB, and a draw starts from the last one above the view: 5.29 ms to 0.40 ms a rebuild at 300 KB. A reply still streaming re-measures from its last settled checkpoint. A checkpoint is checked against the text under it on every use.
- **The composer ran off the window, and its caret counted bytes** (G-9). `é` moved the caret two cells.
- **Picker rows clipped by bytes** (A-14), which cut a character in two and left a row's width wrong.

### Changed

- **Tests:** the TUI's picker expects the mark. The index is compared command by command against the long way, at a band just above every checkpoint.

### Verified

- See 0.54.0: the three cuts were verified together, on this tree.

## [0.54.1] - 2026-11-06

**Repair batch 15: the terminal and the process.** The git walk moves to a child, SIGTERM restores the terminal, the toolchain CI runs is pinned, and Release publishes the binary CI tested.

**What changes for you:**

- `kill` or a closed terminal leaves your shell usable: thoth restores the terminal, runs `session_end`, and exits 143 (SIGTERM) or 129 (SIGHUP).
- A Ctrl-C in line-mode `/run` stops the command and leaves thoth running.
- A streaming turn the gateway refuses now shows the gateway's own words. To get them the round is asked once more without streaming. If that second try is answered, the answer is used.
- A repository's `[daimon].url` pins its tools for the session and writes nothing to your global pin store. `/tools trust` still writes.
- At a pin bump, run `scripts/toolchain-sums.sh`: the suite fails until `scripts/toolchain.sums` matches `cyrius.cyml`.

### Fixed

- **`git_probe` grew the heap 48 MB a turn on a 100k-file repository** (P-10, M-3), with no ceiling, and held the main thread for 1.8 s a probe. The walk runs in a forked child and sends a small snapshot back through a pipe, so its heap goes with the child, and a walk that crashes on a hostile repository takes only the child. At 100k files the first frame is 0.01 s (1.2 s before) and RSS stays at 17 MB over ten turns (37 to 515 MB before).
- **SIGTERM left the terminal raw** (S-11), with the alternate screen, the kitty keyboard and bracketed paste still on. SIGTERM and SIGHUP are read from a signalfd, as SIGWINCH is. The event loop sees them at once, a wait sees them through its poll, and a cooked confirm no longer outwaits one: no answer refuses.
- **A Ctrl-C in line-mode `/run` killed thoth too** (P-11). The wait ignores SIGINT and SIGQUIT, as a shell does for its job, and the child takes the defaults back before exec.
- **A streaming refusal read as a bare status.** A stream's result has no body, so a 429 reading `token budget exceeded` showed as "error body not surfaced in stream mode". Proven against a real hoosh budget.
- **A repository's daimon rows filled the global pin store** (A-7). 11 runs reached the cap, after which your own new tools lost the between-runs defence. See ADR-0022's addendum.
- **CI and Release ran a toolchain nothing here pinned** (B-1, B-8). `scripts/toolchain-install.sh` downloads the installer and the tarball, checks both against `scripts/toolchain.sums`, and only then runs them. A tampered sum refuses, and a cut download can no longer run half a script.
- **Release rebuilt what CI tested** (P-8). CI uploads the tested binary, and Release checks its version and publishes those bytes. The job holding `contents: write` now installs and builds nothing.

### Changed

- **thoth is on darshana's public surface.** `intr_arm` called the private `_tty_apply_raw_flags` on a private termios copy. It now uses `tty_raw_nonblock`, and `src/term.cyr` remembers which mode to go back to: cooked after a turn, raw from the idle loop. `tests/cases/vendor.cyr` holds it there.
- `src/main.cyr` returns 128 + the signal when one ended the session.

## [0.54.0] - 2026-11-06

**The window and the TUI stay alive through a network wait.** This is the minor's arc. Every network call now runs on a worker while a surface is up, so a silent gateway no longer freezes anything, and Esc reaches it. The cut also holds the roadmap re-cut, the not-verified pass and the agnosai refresh.

**What changes for you:**

- Esc stops any wait on the network in under 50 ms: a hung gateway, a first token, a blocking turn, an MCP call, a delegated child, Ctrl-P. thoth moves on at once, and the abandoned call ends on its own at `[hoosh].timeout_ms`.
- A tool call you stop this way is reported to the model as sent and possibly still completing, not as failed.
- The first frame no longer waits for hoosh. The greeting says `checking hoosh` until the answer lands, and a local gateway answers before you see that.
- In the window, the compositor's pings are answered and close works during a wait.
- agnosai is at 2.2.4. thoth's guard profile is unchanged apart from its version line.

### Added

- **`src/netwait.cyr`** (ADR-0023). While a surface has bound its wait poll, each sandhi call runs on a worker and the main thread stays with the surface. Stream events come back one at a time and the caller's callback runs on the main thread, so no callback changed. A stop walks away from a call it cannot cancel; a job owns the url, body and arena its worker reads. With no surface it is the plain call, byte for byte, so one-shot and the line REPL do not change.

### Fixed

- **The window was dead during a silent network wait** (G-6). On the wire, 18 of 24 compositor pings went unanswered; every one is answered now, inside 50 ms.
- **A hung gateway held the first frame** (M-9): 6.3 s to map the window, which now takes 0.27 s. The probe runs on a worker with a 150 ms grace, and a slow answer lands on the greeting.
- **The parallel batch sat in `thread_join`.** It now polls the surface. A stop returns while workers are out, those calls are reported as left, and the next round takes the serial executor until their slots are free.
- **A stop in recall, the tool fetch or a recap was lost**, because each turn cleared the flag after them. The flag is cleared first, and no round follows a stop.
- **A stopped MCP probe would have latched "absent".** It latches nothing, and makes no second call.
- **A stopped pin comparison lets no memory call out.**
- `main` ends with `sys_exit_group`: a bare `SYS_EXIT` ends one thread, and thoth would have stayed running behind a stuck worker.

**The roadmap re-cut, and the not-verified list gone through.** Every open item now has a place from 0.54.x through 0.62.x. Every claim the 2026-11-05 audit had not proven was run where it lives,
and two of 0.53.3's fixes turned out not to work on the real stack. The record is [`docs/audit/2026-11-05-not-verified-pass.md`](docs/audit/2026-11-05-not-verified-pass.md), and
[`docs/guides/verification-pass.md`](docs/guides/verification-pass.md) has the commands.

**What changes for you:**

- A pin store others can write is named on every surface and rewritten 0600. One another user owns is rejected.
- `thoth -p` says so on stderr when a repository's `[daimon].url` is in force.
- `/tools` says CHANGED beside a swapped definition before any probe.
- The model picker no longer lists an id of 256 bytes or more, or one holding a blank, invisible or bidi character. They count in its `+N not loaded`.
- Catalog and health calls have a 12 s deadline for the whole call.
- `scripts/live/__pycache__/` is gone from the tree and ignored.

### Added

- **`scripts/agnos-run.sh --private`.** It builds the selftest kernel in a throwaway copy of the agnos tree, so a ring-3 run no longer means replacing the operator's kernel and putting
  it back. A failed run keeps the copy, because the serial log is inside it.
- **`scripts/live/hostile-wire.py`.** The 2026-11-05 audit's wire kit, checked in so it can run on the other lanes: 151 malformed and hostile gateway responses against a real `thoth -p`.
- **`scripts/live/stubhoosh.py`:** `curly` (a command the kit cannot type) and `read: <path>` (one `read_file` call).
- **`docs/audit/2026-11-05-not-verified-pass.md`:** 42 findings from running what had only been read, and from the six files no auditor had. ADR-0022 has an addendum.

### Fixed

Found by going through the not-verified list. Each carries a test, and each test was broken on purpose.

- **A file with invalid UTF-8 failed the turn.** `read_file` on a Latin-1 file or a binary, or any tool result holding such bytes, sent raw invalid bytes, and Anthropic refused the whole
  request: the operator saw a bare 502. W-10's fix had missed the second escaper, `_agent_work_puts_esc`. Bad bytes now go out as U+FFFD there too.
- **A swapped `mneme_search` was still called on a session's first turn.** T-3's pin check read a table that only the tool list fills, and recall runs first, so every one-shot sent its prompt to the
  swapped tool and injected the answer. The memory channel now compares mneme's definitions before its first call, on every path. `/notes` honours a withheld pin too.
- **A search stopped by a limit read as "not there".** A real model took `no matches within the search limits` to mean the file was absent. It now counts the files read and says the rest was not searched.
- **A gateway could hold Ctrl-P for as long as it liked.** `read_ms` bounds each read, so one byte a second was never a timeout, with Esc unread. Probes and the catalog have a whole-call deadline, and a model's routes stop at `HOOSH_ROUTE_MAX`.
- **The pin store:** a store others could write was trusted in silence; a FIFO at its path hung startup with nothing printed; one behind an unreadable directory read as new; `/tools trust` overwrote a file past the cap; past the pin table, the UNPINNED notice never reached one-shot or the window; `/state` kept counting a tool trusted by name; `/tools` printed `pinned` beside a swapped definition.
- **The picker** showed one id and applied another past 255 bytes, and let a zero-width or bidi character through.
- **The live kit:** `wlkit.py` died when a client left, trusted a client's pacing and the compositor's screencopy geometry, and printed its strings raw; `pngtool.py` had no bound on a PNG. **`gen-splash.sh`** took its decoder from the file's content, truncated `src/splash.cyr` before working, followed a link there, and let a newline in `SPLASH_GAMMA` add source lines. The real TIFF still reproduces the committed file byte for byte.
- **The workflow comments** said the installer verifies an Ed25519 signature. On a fresh runner it does not.
- `agnos-run.sh` called gate 1 "gate 2" in its header and in its PASS line.

### Changed

- **The roadmap.** Batch 15 is split across 0.54.0–0.54.2 with the window's network wait first, the darshana private call is scheduled, the gap-review rulings are a batch of their own, and
  F8–F14 are pinned in order, F11 ahead of F10 now that its only gate is a ruling. A pin is a place in the order: an arc whose gate is shut gives up its number.
- **Waiting rows re-read against today's repos.** Three claims were false: `agnos-run.sh` does not stage the spine, so rung 2 needs a runner; a current `hoosh_agnos` was not the blocker, since
  `cyrius build --agnos` makes one in two seconds; and `fmt --check` reports nothing now.
- **`gap-review.md` and its HTML twin** lose the closed tool-pin gap, the budget note and the narration of past questions, and renumber. Gap N in the roadmap follows.

### Verified

- **The real spine:** hoosh 2.10.0, daimon 2.5.3, bote, mneme and Anthropic, across streaming, blocking, delegated and parallel rounds. Stop took 1.9 s on a live stream.
- **Ring 3:** thoth 0.53.3 and hoosh 2.10.0 each load, print their version and exit cleanly on agnos 1.57.17 with gnoboot 0.9.0.
- **The suite:** 948 + 2381 + 1530 + 904 + 190 + 6, 5,953 assertions, 0 failed, with stdin closed and held open. All pass under `qemu-aarch64`, and natively on macOS (2372 + 1520 + 892 + 933 + 190). Warning sets match the last commit on all four lanes.
- **Real ARM:** all five suites on a Raspberry Pi, 5,955 assertions, 0 failed.
- **macOS:** T-7 on real APFS, `hostile-wire.py`'s 151 scenarios, and 17 checks on the capture, the stores and the jail.
- **Windows 11:** with the lane's nine vendored names defined in a scratch copy, a PE ran streaming and blocking turns, `read_file` and a `cmd.exe` capture with its deadline. **Its read jail does not hold,** which keeps the lane closed.
- **G-1 on screen:** the confirm card draws curly quotes and a dash as boxes, never as straight quotes.
- **100,000 files:** bounded and correct everywhere but `git_probe`, which grows the heap 48 MB a turn and leads batch 15.
- **The project map:** 27% fewer tokens over nine navigation tasks on a real model. One run each.

### Verified on 0.54.2, for all three cuts

- **The suite:** 971 + 2421 + 1655 + 949 + 190 + 6, 6,186 assertions, 0 failed, with stdin closed and held open. All five suites pass under `qemu-aarch64`, on a real Raspberry Pi (6,186, 0 failed) and natively on macOS (2411 + 1643 + 927 + 954 + 190), where `hostile-wire.py` flags nothing. Warning sets match the last commit on all four lanes.
- **Ring 3:** thoth 0.54.2 loads and runs on agnos 1.57.17 with gnoboot 0.9.0.
- **The real spine:** hoosh 2.10.0, daimon 2.5.3, bote, mneme and Anthropic, across streaming and blocking turns, parallel daimon calls and a delegated child. Stops landed on both paths and the next turn worked. A real budget refusal showed its body on a streaming turn.
- **Silent gateways, old binary against new, in a pty and in the window:** a gateway that says nothing, one that sends headers and stops, and a blocking turn. Esc returned at once on the new binary and did nothing on the old one, and a stuck worker did not hold up exit.
- **SIGTERM on a real pty:** idle, in a turn and in a command, the old binary left the terminal raw with the alternate screen up; the new one restored it and exited 143.
- **Break tests:** 65 mutations, one for each decision above, all caught. Eight got through at first, and their tests were tightened until they failed.
- **100,000 files:** see 0.54.1. The Pi found the walk's first deadline too tight: it takes over 5 s on this tree there, so the limit is 120 s, and Esc leaves a `/state` wait.
- **Not proven by a test:** `sys_exit_group`, the raw-mode restore from the idle loop, and the window's greeting rebuild were each proven live only.

## [0.53.3] - 2026-11-05

**Repair batch 14, and a P(-1) audit, hardening and optimization sweep.** Six auditors filed 69 findings against 0.53.2, 10 of
them HIGH, and every one was reproduced before it was filed. All ten HIGH are fixed, and so is the rest but the eight items
that move to batch 15. The record is [`docs/audit/2026-11-05-audit.md`](docs/audit/2026-11-05-audit.md). Suite **948 + 2380 + 1482 + 904 + 190 + 6**
(+268). Warning sets are unchanged on all four lanes. All five suites pass under `qemu-aarch64` (5,904 of 5,904), macOS is green natively, a fresh detached clone passes, and the TUI, the window and the aarch64 window were driven live. The AGNOS ring-3 re-run stays deferred.

**What changes for you:**

- **A t-ron policy that allows by name needs `thoth_verify`** if you use `[verify].command`. Each run now asks, and one-shot with no
  policy does not run it.
- **A relative `[tron].policy` or `[toolpin].file` now means `~/.thoth/`**, not the directory you launched from. Move the file there,
  or give an absolute path.
- **A `[session].file` that is not 0600 and yours is refused**, and thoth says so. `chmod 600` one that really is yours. thoth
  creates these 0600, so this reaches only a store whose mode was loosened or one that came from elsewhere.
- **A repository's local config can no longer raise `max_iters`, `[subagent].max_iters` or `[shell].max_output`**, set
  `[hooks].timeout_ms`, or place its own token on your gateway by repeating your url. Each is named.
- **A local config another user owns is skipped and named.** That includes a checkout owned by another uid.
- **A background job from the `shell` tool or `/run` dies at its next write if it still holds stdout, and when thoth exits.** Start one that
  must outlive this with `setsid` and its output redirected. The tool's description tells the model the same.

**Repair batch 14:**

- **A thinking fold is no longer cut at 64 KiB with no mark.** Reasoning grows to 1 MiB and a cut says so, on the fold and in the session file.
- **Each stream frame parses on an arena reset per frame.** Peak RSS for a 1 MB reply went from 123 MB to 42 MB.

**Security, the tool boundary:**

- **t-ron always scans the whole command.** The copy was cut at 32 KB after escaping, so 5.6 KB of control bytes pushed `rm -rf` past what it
  saw, and the command ran. The buffer is sized from the value now.
- **A repository's alias cannot reach the `@file` reader.** An alias sent `@../../.ssh/id_rsa` and your global config to the gateway. A local alias
  has mentions off, a relative `@` through a link stays text, and `/write` refuses a relative path through a link.
- **`edit` and `create_file` refuse `.git`**, at any depth and in any case. `edit` could set `core.fsmonitor`, and your next `git status` ran it.
- **`[verify]` is gated** under the reserved `thoth_verify`. It ran what the model had just written, past a denied `thoth_shell`.
- **Mneme recall meets the pin check, redaction and the guard**, and runs only against a daimon your global config named.
- **A prompt and a session grant cover the arguments.** `a` on one URL allowed any URL.
- **`_project_sensitive` folds case**, so `.THOTH/config.cyml` on APFS is the same file.
- **A FIFO no longer hangs** `read_file`, `search`, `edit`, `@`, `/read` or the tree's Enter.
- **`/rewind`** repeats the jail and link checks, undoes a `create_file` properly, and refuses a linked checkpoints directory. `edit` re-checks
  after the gate.
- **The tool list stays well formed**: empty lists, a `delegate` that does not fit, and registry names that collide with local tools.
- **A refused or failed read reads as failed** in `--events`, the round card and `/audit`. They all said `ok:true`.

**Security, files and config:**

- **`[session].file` refuses a symlink**, and the store is written through a temp file and a rename. A damaged store, a newer thoth's store or a failed
  save no longer costs you the file: anything short of a clean read unbinds it and names why.
- **An unreadable global config starts thoth unconfigured**, rather than running on the local layer alone.
- **The session log is 0600**, `O_NOFOLLOW`, closed across exec, with C1 bytes cleaned.
- **`1_000` is a number.** `1e3`, `1000.0` and `0x3E8` are named and ignored, where a ceiling spelled that way silently did not exist, and a repeated
  table is named.

**Reliability:**

- **The capture is a pipe.** `yes` wrote 2.5 GB to `/tmp` in a second, and a command could swap a FIFO in for the capture file and hang thoth past its deadline.
- **Verification keeps the real tail.** It kept the tail of the first 8 KB, so the compiler's error at the end was gone, with a false total.
- **A large round of tool calls is no longer lost**, and the blocking path's echo and results describe the same round.
- **Stop notices reach one-shot**, so a stopped turn no longer reports success.
- **Requests carry valid UTF-8.** Byte caps cut characters; the escaper now maps a bad sequence to U+FFFD. A cut stdin says so.
- **Redaction is bounded.** 60 KB of `x` took 20 s with no stop. The root cause is upstream, and a 2 KiB window holds it here.

**Surfaces:**

- **`/run` in the TUI is clean.** It painted a command's raw escapes on every repaint.
- **A confirm is not answered by input queued before it.**
- **Ill-formed UTF-8 is one cell, a feed line keeps its tail, and C1 is cleaned** at the sinks that missed it.
- **The composer edits by character, and a cut paste says so.**
- **The window's confirm draws what would run.** It folded curly quotes to ASCII, and a newline drew as `?`.
- **A held key no longer answers a modal or closes the window.**
- **A compositor dying mid-turn no longer kills thoth** before `session_end`.
- **A new prompt's first frame is not the last reply**, and a startup hook's long card is readable.

**Performance:** a frame draws from a pool (228 MB an hour during a wait, now flat), an idle window repaints only what changed, the prompt returns before
the git probe, a clean result is scanned once, and a rule is one write. `redact_run_8k` 333.7 → 84.8 ms. Two benches are slower on
purpose: `session_save_40` 449 µs → 2.80 ms (fsync and a rename) and `json_escape_60k` 333 → 374 µs (UTF-8 validation).

**CI and release:** read-only by default, `contents: write` on the release job only, `persist-credentials: false`, actions pinned by SHA, `install.sh`
fetched at the pin's tag, `cyrius deps --locked`, `SHA256SUMS` published. `src/vendor/SHA256SUMS` is checked by a test, and sync scripts stage, then move.
`tests/thoth.bcyr` has 12 real benches, and `scripts/bench-history.sh` keeps their history.

## [0.53.2] - 2026-11-05

**Repair batch 13.** The six items on the roadmap, plus two defects the first one uncovered once replies stopped being
cut. A reply is kept whole now, on every path, and the window stays quick with one on screen. Suite **916 + 2341 + 1301 +
888 + 190 + 6** (+126). Warning sets are unchanged on all four lanes. All five suites pass under `qemu-aarch64` (5,636 of
5,636), macOS is green natively, a fresh detached clone passes, and the TUI, the window and the aarch64 window were driven
live. The AGNOS ring-3 re-run stays deferred.

- **A reply past 64 KiB is no longer cut with no mark.** History, `/save`, one-shot stdout, `-o`, `--json`, `--events` and a
  delegated child's answer all read one fixed buffer, while `[hoosh].max_tokens` asks for several times what it held. Measured
  with small deltas: 100 KB of reply reached stdout as 65,536 bytes.
  - The buffer grows now, to `HOOSH_ACC_MAX` (4 MiB, 32 bytes a token at thoth's 128,000-token top). A real ceiling stops
    a reply before that; the bound is for a local model with none. Past it the copy stops at a character boundary and
    the turn says so on every surface: `reply cut short — thoth keeps N bytes of one reply`, and `"reply_cut":true` on
    `--json` and `--events`. A refused allocation takes the same path.
  - Everything sized from the old number moved. `--json` and `--events` size their buffers from the reply, `/save --json`
    flushes in chunks (it held 524 KB), and the session file's load buffer doubles from 16 MiB toward a 192 MiB cap, which still holds
    `SESS_HIST_MAX` replies at the ceiling. A child's buffer grows on its own and survives the swap.
  - `emit_raw_n` and the event writer loop until every byte is out: one `write` to a pipe or a tty may take part of a long reply.
  - Measured live, streamed and chunked, through both turn paths: 1,015,638 bytes on stdout, `-o`, `--json` and `--events`, and
    through the session file across a real resume.
- **A long reply no longer fails a `[hoosh].stream = false` turn.** New: found while testing the above. sandhi refuses a
  response past its 256 KB default, so a reply over about 250 KB was lost after it was paid for, and the turn said `gateway
  unreachable — is it up?`. Blocking turns now read up to 8.25 MiB through an arena reset per POST, the catalog's rule, since
  sandhi allocates its cap up front. Past that, the turn says the response was too long or malformed, on all three surfaces.
- **The window stays quick with a long reply on screen.** New: the 64 KiB cut had hidden it. Every frame walked every reply
  twice and put each line on the command list, the raster walked that list even for an idle window, and each rebuild paid
  for it on the heap that never frees. A 300 KB reply held an idle window at half a core, and the ceiling would have stalled it.
  - Rows outside the feed's region stay off the list (`gd_cull_set`), and a reply's height is measured once per width.
  - Measured: 42 commands a frame at any length; a rebuild takes 1 ms at 64 KB, 18 ms at 1 MB, 72 ms at 4 MB. Idle CPU with 1 MB on
    screen is 5.9% of a core, against 4.6% with an empty window and 53% with 300 KB before.
- **A command card wraps a long line.** It clipped each line at its width with no mark, so `/run` output lost its tail, and so did
  a refusal's reason when stray bytes pushed it right. The TUI always wrapped the same lines. A wide glyph that would cross
  the edge starts the next row, a long typed line wraps beside the prompt mark, and a card's rows are cached per width.
- **A turn that ends with no text keeps its prompt on screen.** The agent pops an unanswered prompt so a refused one is not
  resent, which left the window's notice under the previous answer, naming nothing. The prompt now draws above the notice,
  as the TUI keeps the typed line. It goes when the notice does, and `/clear` and a conversation switch now take both.
- **`scripts/build.sh`'s stale size skip is gone.** A real `output too large` fails the lane. The compiler's cap is 1 GiB.
- **The parallel worker no longer parses.** Phase 1 validates each call on the main thread, on the exact bytes the worker sends.
  The comment calling bayan unsafe there was stale: measured at bayan 1.11.1, 320,000 concurrent parses under eight threads, half
  of them refused documents, gave none wrong. Its parse state is a stack local now, and only the last-error slots stay shared.
- **`gate_name_fit`'s 163-byte cap is lifted to t-ron's own 256**, read from the bundle (`TRON_MAX_IDENTIFIER`), per identifier.
  t-ron 2.2.3 made the writers it guarded size and escape. The longest name now goes through t-ron's writers in the suite and
  the output is parsed. The byte-class refusals stay: t-ron denies all of them, and thoth names which one the model hit.
- **`gap-review.md` question 8 is ruled: t-ron's scanner stays as shipped.**
- **Found, not changed** (roadmap, batch 14): the reasoning accumulator keeps its own silent 64 KiB cut, and each stream frame's
  parse lands on the never-freeing heap (113 MB of peak memory per 1 MB of reply).
- **Live harness:** `stubhoosh.py` gains `big: <n>` and `bigchunked: <n>`.

## [0.53.1] - 2026-11-05

**Cyrius 6.7.18, the newest release, and every vendored bundle at its newest tag.** The pin moves `6.7.9` → `6.7.18`,
`lib/` is re-synced, and all eleven bundles move. This is the largest dep jump yet: bote-core grows from 154 KB to 743
KB, sit-read from 464 KB to 669 KB, t-ron from 162 KB to 260 KB, and the binary from 5.98 MB to 6.62 MB. The suite stayed
green at each step, but three things needed work, and a direct probe of t-ron's scanner found a design question the
suite cannot see. Suite **852 + 2341 + 1239 + 888 + 190 + 6** (+17). Repair batch 13 moves to 0.53.2.

- **The toolchain: 6.7.9 → 6.7.18.**
  - `cyrius lib sync --full` copied the 113-file snapshot: 66 files changed, none new, and `cyrius deps --verify` reports
    114 verified. A recursive `cmp` sweep came back clean. bayan moves 1.5.13 → 1.11.1 and sandhi 1.10.9 → 1.13.7.
  - The symbol diff found 41 functions, 34 globals and 1 enum member removed, and thoth's own source uses none. 635
    functions, 284 globals and 97 enum members are new, and the cross-boundary collision test holds.
  - No new keywords, and every compiler message `scripts/build.sh` reads still matches.
  - 8 deprecated `bayan_toml_get` / `bayan_toml_get_sections` calls move to `_by_cstr`, the same lookups.
- **The vendored bundles.**
  - bote-core **3.8.15**, t-ron **2.2.4** and libro **2.11.3**. t-ron 2.2.4 was tested on bote-core 3.8.9. thoth vendors the
    newest, which compiles against it; nothing thoth reaches in t-ron calls into bote (only `security_gate_*` does).
  - sit-read **1.13.0**, vyakarana **2.10.0**, darshana **1.7.0**, kashi **1.3.0**, sankoch-zlib **2.8.9**, agnosai-guard
    **2.2.3**, avatara **2.16.1** and anuenue **1.5.2**. darshana's `_tty_apply_raw_flags` stays byte-identical, and
    kashi's core adds one bound that thoth's fold never reaches.
  - **`_reg_ieq` is private in both bote-core and vyakarana, at different arities, which the compiler refuses.** It stops
    the build on every lane. `scripts/sync-vyakarana.sh` renames vyakarana's to `_vyk_reg_ieq`, the prefix it already
    uses for this, and a vendor test catches a partial rename.
  - Every bundle was checked byte for byte against its tag, sit and vyakarana after their integration edits.
- **Three roadmap rows close.**
  - ⛔ **git status false positives (sit 1.12.0).** A clean tree with an executable or a symlink read as changed: on the
    same repository 0.53.0 reports `A link.txt`, `A run.sh`, and this release reports clean. A vendor test pins it.
  - **t-ron's audit overflow (2.2.3).** Both writers now size by escaped length and escape. thoth's name check stays
    until repair batch 13 decides whether to lift it.
  - **The macOS signal mask (cyrius 6.7.12).** The reset now clears it there, and the suite's SIGINT row runs on the Mac
    instead of skipping.
- **A model's tool arguments the parser refuses now stop the call** (floor change: bayan, cyrius 6.7.18).
  - bayan refuses a whole document over a duplicate key or a leading zero, where the first key used to win. Two paths
    swallowed that. `list_dir` listed `.` in place of the path asked for. A host MCP tool went out with `{}`, so a tool
    with optional arguments ran on its defaults and reported that as the result.
  - Both executors now refuse before the gate and tell the model why: "tool call not sent: its arguments are not valid
    JSON: duplicate key". `list_dir` says so too. `daimon_build_call` keeps its `{}` as a backstop.
- **`scripts/build.sh all` works on a Mac and on aarch64 Linux again.** cyrius cross-builds PE and AGNOS only from x86_64
  Linux now, and refuses elsewhere, so those lanes failed the whole script. They announce a skip. Proven on ecb.
- **The Windows lane moved back.** sit 1.13.0 adds POSIX-only paths it does not gate, and t-ron adds `SIG_SETMASK`, so
  the lane stops on nine names, where 0.53.0 stopped on two and a PE linked with those defined. Every one is in a
  bundle. `VENDOR_GAP` lists them, with the evidence.
- **Floor changes kept as they are.**
  - A `---` line now ends a `config.cyml` header in a CRLF file, after a blank first line, or as the last line with no
    newline. Keys below such a line vanish. Only an off-contract file meets this: the template puts markdown there.
  - Native TLS adds more refusals of a non-conforming peer. A real handshake to a public host works; no private gateway
    was tested.
- **Found, not changed: t-ron's scanner reads a coding agent's commands.** With a policy bound, `tron_check` scans the
  shell tool's command and every MCP tool's arguments, and denies everyday work. Already denied at t-ron 2.2.0: `git log
  -5; git status` and `docker build -t x . && docker run --rm x`. Newly denied: a heredoc holding a line that starts with
  a command name, and an MCP write of a shell script or a README with a `curl` line. `edit` and `create_file` gate on the
  path alone and are unaffected. t-ron records these as the known cost of its rules, and any fix weakens a security
  control, so it is question 8 in `gap-review.md`, with the measured table.

Verified on the finished tree. Linux and AGNOS warning sets match 0.53.0's but for one added line, `commit_tree_hex`, an
unreachable sit placeholder, and sigil's array-local warning, which is gone. All five suites pass as aarch64 binaries
under `qemu-aarch64` (5,510 of 5,510). macOS built with a 6.7.18 toolchain cross-built from the tag, `build.sh all` returns
0 there, and its native suite is green (875 + 2331 + 1228 + 190 + 835). A fresh clone at a detached tag with an empty
`HOME` passes. The TUI ran in a pty and the window on a headless compositor, x86_64 and aarch64 under qemu, both against the stub gateway, and a real TLS handshake works. The AGNOS ring-3 re-run stays deferred with the AGNOS follow-up.

## [0.53.0] - 2026-11-05

**Cyrius 6.7.9, and every vendored bundle at its last tag on that toolchain.** The pin moves `6.6.20` → `6.7.9`, `lib/`
is re-synced, and ten of the eleven vendored bundle files change. Each bundle takes its newest tag pinned to cyrius
6.7.9 or lower; every next tag needs 6.7.10 or later. The suite stayed green at the new pin before any source change,
with the same warnings. Reading the floor's changelog against thoth found one change that turned a loud failure into a
silent one, fixed here with a repair moved up from batch 13. Suite **852 + 2337 + 1226 + 888 + 190 + 6** (+9). This is
a toolchain release, cut as a minor at the maintainer's call: the next feature arc earns `0.54.0`, and repair batch 13
moves to 0.53.1.

- **The toolchain: 6.6.20 → 6.7.9.**
  - `cyrius lib sync --full` copied the 113-file snapshot and 67 files changed, none new. `lib sync` re-locked them
    itself, and `cyrius deps --verify` reports 114 verified, 0 failed. A recursive `cmp` sweep came back clean.
  - The symbol diff found 8 functions and 7 globals removed, and thoth uses none of them. 33 functions, 57 globals and
    4 enum members are new.
  - 6.7.x adds keywords and syntax. `const`, `trait`, `true`, `false`, `do` and `dyn` appear nowhere in thoth as
    identifiers, the newly-compiled `!x` is not used, and every compiler message `scripts/build.sh` reads still matches.
- **The vendored bundles.**
  - t-ron **2.2.0**, libro **2.11.0** and bote-core **3.4.10** move in lockstep, as t-ron's manifest pins them.
  - bote-core is the largest change: logging through sakshi, schemas compiled at registration, and a spec-conformance
    pass. thoth calls none of it directly, and `tron_check` reaches none of it: only t-ron's `security_gate_*` does,
    which thoth does not use.
  - t-ron's change registers its own MCP tools correctly. thoth does not use them. `sighup_init` is still unconditional,
    so the Windows lane stays where it was.
  - darshana **1.3.0** adds to its surface and changes nothing thoth calls; `_tty_apply_raw_flags` is byte-identical.
    It is the bundle the 6.7.2 floor was waiting on.
  - sit-read **1.7.0**'s changes are write-side: bearer tokens bound to remotes, and refusing unresolved conflicts.
  - agnosai-guard **2.2.0**, anuenue **1.5.0**, avatara **2.16.0**, sankoch-zlib **2.8.3** and vyakarana **2.5.0** change
    their version line alone. kashi **1.2.0**'s core is byte-identical to 1.1.1's.
  - Every bundle was checked byte for byte against its tag. `scripts/sync-sit.sh` still drops sit's stdlib sankoch include.
- **A config layer the allocator refuses is no longer a config read** (floor change: bayan 1.5.13, cyrius 6.7.6).
  - `bayan_toml_parse` now returns 0 on every refused allocation. Most of those used to end the process, so what had
    been a loud failure became a silent one: a layer vanished, global-only authority keys included, while the load
    reported a config read. Alone, a local layer would then apply with every global key at its default.
  - A refused layer now counts as no config at all. thoth names it on stderr and starts unconfigured, the path a missing
    config already takes.
- **A line-mode `/run` child starts clean** (floor change: cyrius 6.7.9).
  - `exec_vec` now clears the signal mask and restores SIGPIPE and SIGXFSZ in the child, which closes the roadmap's
    floor row. A launcher's ignored SIGPIPE no longer reaches `/run`: `/run yes | head -1` no longer prints
    "Broken pipe". Measured from the child: `SigIgn` 0x1000 on 0.52.9, 0 here.
  - thoth's own resets stay: SIGCHLD is outside the floor's reset, and the capture forks for itself.
  - A new test reads the child's own `/proc` entry. Run on the real 6.6.20 floor it fails on both values.
- **Native `.sit` repositories.** patra 1.16.0 runs WAL recovery before every statement, so a status probe can now
  write after a crashed `sit`. Nothing to change: read through a clean repository, and through one with damaged WALs
  planted, `/git` answers as 0.52.9 did, and a damaged WAL is refused and left in place.

Verified on the finished tree. Linux, aarch64 and AGNOS warning sets match 0.52.9's but for shifted line numbers. All
five suites pass as aarch64 binaries under `qemu-aarch64` (5,493 of 5,493). macOS built with a 6.7.9 toolchain
cross-built from the tag, and its native suite is green (875 + 2327 + 1213 + 190 + 835). A fresh clone at a detached tag
with an empty `HOME` passes. The Windows lane stops only on t-ron's two names, and with them defined in a scratch copy
a full PE still links (not run). The TUI ran in a pty and the window on a headless compositor, x86_64 and aarch64 under qemu, both against the stub gateway, and a real TLS handshake works. The AGNOS ring-3 re-run stays deferred with the AGNOS follow-up.

## [0.52.9] - 2026-11-05

**Cyrius 6.6.20, and every vendored bundle at its last tag on that toolchain.** The pin moves `6.6.6` → `6.6.20`, `lib/`
is re-synced, and ten of the eleven vendored bundles move. Each bundle stops at its newest tag pinned to cyrius 6.6.20
or lower; every bundle's next tag needs 6.7.x. The suite stayed green on the new floor before any source change, and
the warning sets looked clean. Reading the floor's 10,000-line changelog against thoth found what neither could show:
a build-driver check dead since 6.6.10, and two floor changes that altered what thoth tells the operator. All are fixed
here. Each fix has a test or a planted failure that fails when it is reverted. Suite **852 + 2332 + 1222 + 888 + 190 +
6** (+9; the closing 6 is binaries, and the sixth is `[build].test`'s stub, which the runner now counts). Repair batch
13 moves to 0.52.10.

- **The toolchain: 6.6.6 → 6.6.20.**
  - `cyrius lib sync --full` copied the 113-file snapshot: 96 files changed, and `lib/poison.cyr` and
    `lib/tls_hostid.cyr` are new. A recursive `cmp` sweep of the snapshot came back clean.
  - The symbol diff found 40 functions, 87 globals and 10 enum members removed. thoth's own source uses none of them.
    The one hit is avatara's `f64_le` / `f64_ge`, compiler builtins since 6.6.13. They were the only reason `math` was
    in `[deps].stdlib`, so it leaves the list, 43 KB lighter.
  - Stdlib order no longer decides anything: every module includes what it calls. Reversing the whole list built the
    same warnings and passed the same suites, so `cyrius.cyml`'s comments no longer claim otherwise.
  - **`cyrius.lock` is new and belongs in the repository.** Since 6.6.9 a stdlib-only project gets a first lock. `lib/`
    gains two files with it: commit all three together.
  - 127 calls to the deprecated `bayan_json_v_obj_get` move to `bayan_json_v_obj_get_by_cstr`, the same lookup. All
    keys are C strings; the five passed through a parameter were traced to their literals.
  - A new compiler diagnostic flagged two `streq(str_data(name), …)` in `src/memory.cyr`. `dir_list` NUL-terminates
    those names, so neither was a live bug; both are `str_eq_cstr` now.
  - Comments that stated the old floor as fact are corrected: `is_symlink` on Windows, exclusive create on AGNOS and
    Windows, `dir_list_into`'s Windows arm.
- **The vendored bundles.**
  - t-ron **2.1.12**, libro **2.10.8** and bote-core **3.3.17** move in lockstep: t-ron pins those two, and all three
    sit on sigil 3.13.10, which is the one `lib/` carries.
  - sit-read **1.6.4** carries sit's audit. For thoth, the part that matters is that git read-mode reads each `.idx`
    and `.pack` once, where it re-read them per object into a heap that never frees.
  - darshana **1.2.1** issues no raw syscall of its own any more, and adds the public `tty_raw_nonblock`. thoth still
    calls the private `_tty_apply_raw_flags`, byte-identical across the bump (the roadmap's item).
  - kashi **1.1.1** adds two cells past 0xFF and a Unicode map. thoth's rasteriser folds to a cell below 0x100 first,
    so neither moved cell is reachable.
  - avatara **2.15.1**, agnosai-guard **2.1.8**, sankoch-zlib **2.8.2** and vyakarana **2.4.3** change their headers;
    agnosai also corrects one log length. anuenue stays at **1.3.6**, its last tag on the 6.6 line.
  - **sit's new `Requires` block would have pulled the stdlib's whole sankoch in on top of thoth's zlib profile:** 161
    duplicate functions with the stdlib's older copy winning, and 500 KB. sit-read calls nothing outside the profile,
    so `scripts/sync-sit.sh` drops that one line, and a vendor test pins its absence.
  - Every bundle was checked byte for byte against its tag. `sync-sit.sh`'s note that the tag does not exist yet told
    the reader to use the local path, which copies a checkout's HEAD: 1.13.0 here. It now says so.
- **The build driver's check for reachable undefined functions had been dead since cyrius 6.6.10.**
  - `scripts/build.sh` matched the compiler's `(call site may be unreachable)`, which 6.6.10 reworded to `(reachable call
    site)`. The list went empty with no error, so a best-effort lane blocked on a reachable undefined function reported
    a clean known-gap skip.
  - It reads the new wording, and the compiler's own refusal count is now a witness: a refusal that left the list empty
    fails the lane, so the next rewording cannot hide the same way.
  - Planted bug, same tree: the old pattern reports `BEST-EFFORT SKIP`, rc 0; the new one reports `FAILED`. Its first
    real catch was this release's own `exec_signals_init`, written inside a POSIX-only block.
  - `SYS_SOCKET`, `SYS_CONNECT` and `sys_rmdir` leave the gap lists: an entry for a closed gap only excuses a regression.
- **An unreadable directory read as an empty one** (floor change, 6.6.10).
  - `is_dir` answers from `stat` now, so it is 1 for a directory this process cannot read, while `dir_list` still
    answers empty. Together they told the model such a directory held nothing, where 0.52.8 said it did not exist.
  - `list_dir` now says "that directory could not be read". `search` keeps what it could read and names the rest:
    "1 directory could not be read - results may be incomplete", and a miss says so too, instead of a clean "no matches".
- **A launcher's ignored SIGCHLD** (floor change, 6.6.7).
  - An ignored SIGCHLD survives `execve`, and the kernel then reaps every child itself. `exec_*` answers -1 for that
    since 6.6.7, so line-mode `/run` printed "failed to spawn /bin/sh" over a command that had visibly run.
  - The capture's wait tests only for its own pid, so in the same state every captured command sat out its whole
    timeout. That half is older: 0.52.8's tool round had not finished after 40 s in a pty.
  - thoth resets SIGCHLD to the default at startup. The same run takes 0.1 s.
- **The suite no longer hangs on an open stdin.** `test_tui_ask_rows` (0.52.8) calls the real `tui_ask`, which reads
  stdin, so `cyrius test` waited forever on an idle terminal or pipe; CI hands the suite an EOF and never showed it. At
  6.6.20 the runner kills the binary after 300 s and reports a failure. A new `_t_fd0_eof` puts `/dev/null` under the
  read, and the whole suite ran with stdin held open.
- **The live kit works on Hyprland 0.57.** It takes Lua config, and `hyprctl dispatch` takes a Lua expression. The old
  hyprlang file applied nothing: the physical connector stayed enabled with no DRM master, and the compositor aborted at
  startup. `scripts/gui-live.sh` writes `hypr.lua`, and `close`, `down` and the documented float and resize forms are
  ported and were each driven live.
- **Floor changes kept as they are.**
  - One SSE event of 256 KiB or more now ends a chunked stream with `PROTOCOL`. 0.52.8 dropped that event's bytes
    silently and carried on, losing the content; an honest failure is the improvement. One-shot words it as the
    generic transport error.
  - Native TLS is stricter: `*.lan` is no longer a wildcard, an underscore host does not match `*.example.com`, an IP
    host matches only iPAddress SANs and sends no SNI, and EKU is enforced on every CA and the trust anchor. A private-CA
    or self-signed hoosh or daimon may need a new certificate. A real handshake to a public host works.
- **The Windows lane is one bundle away from linking.** The architectural socket gap is gone at this floor. The lane
  now stops only on t-ron's unconditional `sighup_init` (`SIGHUP`, `SIG_BLOCK`), which thoth never calls. With those two
  constants defined in a throwaway copy, a full PE32+ `thoth.exe` linked (6.7 MB); it was not run. `is_symlink` works on
  Windows and a PE `O_CREAT | O_EXCL` no longer follows a final symlink, so those two ship blockers are closed.
- **Found, not fixed: a reply past 64 KiB is cut with no mark.** `HOOSH_ACC_CAP` holds the reply that history, `/save`,
  one-shot stdout and `--json` read. Measured with ordinary small deltas on both 0.52.8 and 0.52.9, so it is older than
  this release; it is on the roadmap as repair batch 13.

Verified on the finished tree. Linux and AGNOS warning sets match 0.52.8's but for one sigil line number. aarch64 adds
the three documented sit dead-path warnings and the static-data note Linux always printed. All five suites pass as
aarch64 binaries under `qemu-aarch64` (5,484 of 5,484). macOS built with a 6.6.20 toolchain cross-built from the tag,
and its native suite is green (875 + 2322 + 1213 + 190 + 835). A fresh clone at a detached tag with an empty `HOME`
passes, the shape of the Release run. The TUI ran in a pty and the window on a headless compositor, x86_64 and aarch64
under qemu, both against the stub gateway. The AGNOS ring-3 re-run stays deferred with the AGNOS follow-up.

## [0.52.8] - 2026-10-09

**Repair batch 12: an audit of 0.52.6 and 0.52.7.** Nothing was pinned to batch 12, so it became an audit of what the
last two releases shipped. Seven auditors read it by area:
- the authorization prompt on both surfaces;
- the window's modal and wire;
- the finish notes;
- the picker and the catalog;
- the config layers;
- the sanitisers;
- running commands.

Each finding was reproduced before it was fixed, and each fix has a test that fails when the fix is reverted. There
were five HIGH findings. One let a repository widen the read tools' jail; four let `y` approve more than the screen
showed:
- a repository's read root reached outside the jail through a symlink;
- the TUI sized its prompt for the screen as it was before a resize;
- the window's modal dropped the end of a question past 1,023 bytes;
- the modal laid out stray UTF-8 bytes differently from how it drew them;
- the modal never adopted a resize.

The maintainer ruled on four design questions (R1–R4 below); they are fixed here. A fifth is recorded in
`gap-review.md`. One finding needed hoosh: **hoosh 2.8.1** trims `max_tokens` to the serving model's own ceiling. The
cyrius pin stays at **6.6.6**. Suite **852 + 2330 + 1215 + 888 + 190 + 5** (+268).

- **An authorization prompt shows all of what `y` approves** (audits B1, B6, D1/G1, D2, D3, G2, G6, G7).
  - B1 (TUI, HIGH): the question was sized for the terminal size thoth last read, and a resize during a turn waits
    until the turn ends. A question sized for 100×30 was drawn on the 40×12 the operator had shrunk to. Its head
    scrolled off and `y` still approved all of it (reproduced in a pty). A screen of 4 rows or fewer never registered
    at all.
    - The prompt now measures the live screen when it opens, with no floor: a screen too small refuses.
    - If the terminal shrinks while the question is up, the answer is void: "the terminal shrank while it was asked,
      and part of it may have left the screen".
  - B6: an `ask_user` question in the TUI was drawn on one clipped row. It is sized the same way, and declined when it
    cannot fit.
  - D1 (window, HIGH): the gate, the ask seam and the modal each copied the question into 1,024 bytes, while the gate
    admits a 1,024-byte object plus its verb and suffix. A shell command's tail past byte 1,023 was never drawn, and
    "yes, once" ran it. Reproduced live: the hidden half created a file. The caps are 2,048 bytes now, and each copy
    refuses rather than truncate.
  - D2 (window, HIGH): the modal's layout folded each stray continuation byte (0x80–0xBF) into the codepoint before it,
    while the rasteriser drew each one as a cell of its own. Behind about 100 raw 0xA0 bytes, the payload was never
    drawn, and Enter approved it.
    - The gate now refuses an object that is not valid UTF-8, on every surface: "it cannot be shown exactly as it
      would run".
    - The layout steps codepoints the way the rasteriser does.
  - D3: 0.52.6's blank-run check reset at any other character, so a zero-width character every 63 blanks (U+200C,
    U+2060, U+FEFF, …) evaded it, and it did not count the Hangul fillers U+115F and U+1160. It now classes each
    codepoint:
    - an invisible format character neither counts nor resets the run;
    - the fillers count as blanks;
    - a bidirectional control, which can reorder what the operator reads, is refused.
  - G2 (window, HIGH): the modal never adopted a resize. Its layout and its whole-question check stayed at the size it
    opened with while the compositor cropped the window. Reproduced live: a tiled split cut the command off mid-way,
    and Enter ran all of it. It now lays out again at open, on every resize, and before it reads each key.
  - G6, G7: a key was judged by the previous modal's state, and a window narrower than the card's minimum did not
    count as cut off. Both refuse the yes now.
- **The read jail** (C1, HIGH; D6).
  - C1: the symlink walk skipped a granted root's own path. A local `[project].read_roots` entry was accepted because
    its spelling sat under a global root, even when it was a symlink (`~/Repos/x/up → /`) or ran through one. The
    walk never looked at the link, so `read_file` and `list_dir`, which meet no t-ron gate, read outside the jail.
    - Each root now carries the prefix the operator trusts: its own path for a global root or an `/allow` grant, and
      the global root it sits under for a local one.
    - A local root reached through a symlink is refused when it is granted, and named.
  - D6: with `[toolpin].enabled = false`, the jail stopped guarding a `[toolpin].file` inside the project (0.52.6's A6
    compared only the bound store). It compares the configured path too.
- **A repository's config may only tighten: five more keys and a path** (rulings R1 and R2; audits F4, C2).
  - R1:
    - a local layer may only turn `[guard].enabled` and `[redact].enabled` on (a clone could switch off the injection
      guard and secret redaction);
    - it may only turn `[subagent].enabled` off;
    - it may only lower `[hoosh].reasoning` and `[hoosh].max_tokens`. A clone's `max_tokens = 128000` raised every
      request, past a global `[budget].max_tokens` too, because the budget is checked between calls, not inside one.
    - The baseline is the global's value, or thoth's default where the global says nothing. A move the other way is
      ignored and named.
  - R2: a `[project].vidya` path the local layer chose is bounded like a local read root. `/allow vidya` refuses it,
    and names it, when it lies outside every global read root or is reached through a symlink. A clone's
    `vidya = "/home/you/.ssh"` was one word from a grant.
  - C2: a local `[pricing]` rate could fill in a side the global left unset. That side is refused, and named.
  - ADR-0021 gains an addendum for the safe direction.
- **Output ceilings current models accept** (A13, measured live; hoosh 2.8.1).
  - `reasoning = "max"` asked for 65,536 tokens, which Opus, Sonnet and Haiku 4.5 refuse with a 400: their ceiling is
    64,000.
  - 0.52.7's documented maximum, `max_tokens = 131072`, was refused by every current model: 128,000 is the most any
    takes.
  - The `max` default is now 64,000 and the ceiling 128,000.
  - hoosh 2.8.1 trims a request to the serving model's `max_output_tokens` from its catalog, so an older model's lower
    ceiling no longer fails the request.
- **A reply that ends short says why, on every surface** (A1–A5, A8, A12). In 0.52.7 only the TUI said it.
  - A1 (window): the window drew neither note, and a refusal read "is hoosh reachable?". It now draws "the model
    declined this request", or the cut note, when the turn ends.
  - A2 (one-shot):
    - The note was discarded with the screen output; it goes to stderr now.
    - `--json` carries `finish_reason` (a cut reply's object says `length`), and so do `--events`' response and error
      events.
    - A refusal no longer reads "no completion returned". It exits 1 with the reason on stderr, as other failures
      do.
  - A3 (a plain blocking turn): an empty refusal, or a cut reply that held only thinking, printed nothing. It is named.
  - A4: an agentic turn cut short with no text said "neither tool calls nor content". It is named as cut or refused.
  - A8: a refused agentic turn wrote two `--logs` records ("refused", then "ok"). Each turn writes one.
  - A5 (subagents): a child's cut reply went back to the parent as complete. The parent's tool result now ends "[cut
    short at the output ceiling: may be incomplete]" (or the refusal's line), and the operator gets the note. A child
    cut with no text fails, and says why.
  - A12: the cut note said "raise [hoosh].max_tokens" even at the 128,000 ceiling, and a cut can also come from the
    context window. The note names both causes now, and at the ceiling it does not suggest raising it.
- **The picker and `/models`** (A6/B2, A7, A9, A10, A11/B5, B3, B4).
  - A6: a failed health re-fetch kept the last fetch's per-route rows, so the picker drew health thoth no longer knew.
    Every fetch clears them.
  - B3: a disabled route that shared a provider's base url decided that provider's health. Disabled routes are skipped.
  - A10: routes past the table's 64 were dropped silently. A model whose route was dropped falls back to its
    provider's health.
  - A11: "key rejected" was judged per provider, while health is per route, so a model whose only route had a good
    key read "key rejected". It is judged from the model's own routes now.
  - A7: a catalog over 256 KB, sandhi's default response cap, read "hoosh unreachable".
    - The catalog GET now allows 2 MiB.
    - It and the health GET allocate from arenas that are reset before each fetch. This also bounds an older leak of
      about 512 KB per picker open.
  - A9: grouped `/models` counted models, not providers, in its "more providers" line.
  - B4: the "no matches" hint dropped "+N not loaded".
- **C1 controls on every path to the terminal** (F1, F2, F3, F5, F6, E2, G5).
  - F3 (a 0.52.6 regression): the stream sanitiser cleaned each delta on its own. A character split across two deltas
    (`E2 | 80 94`) lost its lead, and its continuation bytes were read as C1 controls and shown as `??`. Both stream
    callbacks now clean a delta with the bytes before it as context.
  - F5: an overlong, surrogate or out-of-range lead (`E0 82 9B`, `ED A0 9B`, …) carried a raw C1 past the check. The
    first continuation byte is checked against the lead's range.
  - F1, F2, E2, F6, G5: these sinks filtered C0 only, and now filter C1 too:
    - the git branch name on the status bar and in `/state` (sit admits 0x80–0x9F in a ref name);
    - an in-stream provider error on one-shot's stderr;
    - `/audit`'s tool names and arguments;
    - the file tree and `@` completion;
    - both of `/save`'s writers;
    - the project map;
    - hook output;
    - the alias control check;
    - the greeting's model id, which is now clipped as well.
- **Tool pins** (D4, D7, D8).
  - D4: a definition too large to pin, seen for the first time this session, was withheld from the advert but could
    still be called, including after `/tools trust`. Such names are now kept for the session, and both executors
    refuse a call to one, with the reason.
  - D8: `/call` reached a withheld tool. It refuses before the gate.
  - D7: a subagent's probe that adopted a changed definition left the parent advertising the old one. The parent
    re-reads its tools.
- **Running commands** (E1 and ruling R4, E3, E4, E5–E7 and ruling R3, E8, E9, E10).
  - E1 / R4: 0.52.6's parent-death signal reached only `/bin/sh`. A process the shell forked (`sleep 46; true`, a
    pipeline, `make`, a server) survived a killed thoth, adopted by init.
    - Each capture (`/run` in the TUI and the window, the `shell` tool, hooks, `[verify]`) now runs under a small
      supervisor that leads its own process group.
    - When thoth's end of its pipe closes, or the supervisor's parent changes, it kills the whole group. The
      parent-death signal stays as a backstop.
    - This covers Linux and macOS. macOS has no parent-death signal at all, and nothing said so (E10).
    - The supervisor polls every 10 ms, and closes descriptors 3–1,023 (the floor has no `close_range`).
    - The line REPL's `/run` is not supervised: it shares thoth's terminal and process group, for job control and
      password prompts.
  - E4 (older than 0.52.6): a captured command inherited thoth's signal state. SIGINT and SIGWINCH were blocked
    under the TUI, and SIGPIPE and SIGXFSZ stayed ignored whenever thoth's own launcher ignored them (Python and Node
    do). So `timeout -s INT 1 sleep 3` ran the full 3 s, and a pipeline's writer got EPIPE instead of dying.
    - The command now starts with an empty mask and default dispositions. Measured in a pty: 2.98 s before, 1.06 s
      after.
    - The line REPL's `/run` goes through the floor's `exec_vec`, which keeps a launcher's ignores (measured:
      `/run yes | head -1` there printed "Broken pipe"). That half is on the roadmap's waiting table.
  - R3: Esc followed, within one poll, by a key that cannot begin a terminal sequence (`Esc x`) stops now, as a lone Esc
    does. 0.52.6 read it as an Alt chord. Mouse reports, arrows and pastes still never stop.
  - E6: an Esc inside an unfinished sequence starts a new one, instead of being swallowed.
  - E5: a paste whose end marker was split right after its Esc stayed open, and Esc was dead until the next paste.
  - E3: the parallel executor's post_tool hook got phase 3's cut copies of the name and arguments, without the
    TRUNCATED flags the serial path sets. It gets the whole ones.
  - E8: a stop during the parallel gate phase left the calls already taken with no post_tool and no tool result. Each
    gets "(not run — the operator stopped the turn)".
  - E9: the 255-byte cut of `THOTH_TOOL` could end inside a UTF-8 character. It steps back to a character boundary.
- **The window** (G4, G8).
  - G8 (since 0.44.0): an open modal rebuilt and presented every frame while it waited: 28% CPU, and RSS up 16 MB in
    25 seconds. It presents only when something changed.
  - G4: the `wl_seat.capabilities` handler read its argument without checking that the message carried one.
- **The project map** (F8): a symlink at the second level was listed as a plain name. It gets the first level's `@`
  marker, and the header says what `@` means.
- **Found while verifying live.**
  - The greeting did not name the local keys thoth refused. ADR-0021 has said since 0.44.3 that it does, but only
    stderr did, and on both surfaces the TUI's alternate screen and the window's first frame cover stderr. A clone's
    `[guard] enabled = false` was refused unseen unless the operator ran `/state`. The greeting now has a red row:
    "config: 5 local key(s) refused — a project may not grant authority or loosen a limit. /state names them."
  - The stderr notice said the refused keys "are read from ~/.thoth/config.cyml only". That stopped being true at
    0.52.6, when the list began to carry keys a local layer may still move the safe way. It now says "set these in
    ~/.thoth/config.cyml if you want them", as `/state` does.
  - In the window, the last turn's notice (a refusal, a failure, or "- stopped -") stayed beneath the next command's
    card and read as that command's verdict. A command card now clears it.
- **Found by the release run.** The release job checks out the tag, which leaves HEAD detached, and its core suite
  failed where CI on the `main` push had passed.
  - `test_c1_sinks` left the git producer's branch buffer holding "main", and a detached probe never reset it, so
    `git_branch()` read "main" instead of its "?" sentinel. No surface showed it: each draws "(detached)" from the
    detached state.
  - A detached probe now resets the sentinel. That also covers a session that starts on a branch and then checks out
    a tag. The test re-probes when it is done.
  - Reproduced, then verified, in a detached clone of the tag.
- **Consumers**, on their roadmaps only: agnosai's B33 and agnostic's M9 picker are to read hoosh's catalog for their
  model ids. secureyeoman is left until its port is further along, by the maintainer's call.

**Verification.**
- All six suites pass on Linux, on a branch checkout and in a detached clone of the tag, as the release job runs
  them.
- Linux, aarch64 and AGNOS build with 0.52.7's warning sets, apart from one shifted line number and the static-data
  size (+224 bytes).
- All five suites pass as aarch64 binaries under `qemu-aarch64` (5,475 of 5,475).
- macOS is green natively (875 + 2305 + 1206 + 190 + 831), built at the pin through a private `CYRIUS_HOME`. That
  includes the supervisor's orphan test: a SIGKILLed stand-in thoth left no process of its capture.
- The Windows lane stays at its known-gap skip.
- Driven live from throwaway HOMEs, against the stub gateway unless noted:
  - **The TUI, in a pty.**
    - A question opened at 100×30, then the terminal shrank to 40×12: the yes was void, and the command never ran
      (the log reads `verdict=deny reason=resized_while_asking`).
    - The terminal shrank during the model's turn, before the prompt opened: the question was laid out for 40×12,
      all of it on screen, and ran after the yes.
    - A cut reply, a thinking-only cut and a refusal were each named, with one `--logs` record per turn.
    - The five refused local keys were named on stderr, in the greeting and in `/state`, and `/allow vidya`
      refused `/etc` with its reason.
    - SIGKILLing thoth during `/run <sleep>; true` left no process of the command.
  - **One-shot.** `--json` carried `finish_reason`, and so did `--events`' error event. The blocking path named a
    refusal and a cut with only thinking.
  - **The window, on a headless compositor.**
    - A refusal and a cut drew their notices.
    - The stray-byte alias was refused by the gate.
    - A command of about 1,000 bytes showed whole in the modal.
    - Resized to 640×700, the modal laid the command out again whole. At 480×320 it marked the question cut, and
      "yes, once" was refused.
    - An idle modal used 0.0% CPU over 20 seconds, with RSS flat.
  - **Against the real Anthropic API, through hoosh 2.8.1.** `reasoning = "max"` on Haiku 4.5 succeeded (0.52.7's
    65,536 was refused), with no clamp needed.
- The pty driver gained a `resize` step and records each step's byte offset, so a terminal model can replay a log.
  The stub gateway gained `cut:`, `thinkcut:`, `refuse` and `slowrun:` replies.
- The AGNOS ring-3 re-run is deferred with the AGNOS follow-up, by the maintainer's call.

Tests (+268), each proven by breaking the fix it covers. Among them:
- the prompt and modal: `test_tui_confirm_live_geometry` (a real pty, resized), `test_confirm_fit_void`,
  `test_tui_ask_rows`, `test_confirm_modal_whole`, `test_gask_whole_question`, `test_utf8_valid`,
  `test_confirm_blank_evasion`, `test_gask_open_and_narrow`;
- the jail and the layers: `test_read_roots_link`, `test_config_safe_direction`, `test_allow_vidya_bound`,
  `test_price_half_side`, `test_toolpin_withheld_paths`;
- the finish notes: `test_finish_every_surface`, `test_gturn_settle`;
- the picker: `test_mpick_stale_routes`, `test_mpick_disabled_route_url`, `test_mpick_keybad_per_model`,
  `test_mpick_nomatch_unloaded`, `test_models_overflow_counts`, `test_catalog_arena`;
- the sanitisers: `test_clean_c1_context`, `test_c1_sinks` (with the detached-sentinel case), `test_greet_model_clip`;
- the greeting and the window's notices: `test_greet_suppressed_row`, and the command-card case of
  `test_gturn_settle`;
- commands and the executor: `test_proc_capture` (a SIGKILLed thoth leaves no process of a running capture; the status
  mapping is unchanged; the command inherits no mask, ignore or descriptor), `test_par_post_tool_whole`,
  `test_par_stop_closes_taken`;
- the window's wire: `test_gui_seat_caps_short`.

## [0.52.7] - 2026-10-09

**Repair batch 11: current models, and a model list that updates itself.** The model picker and `/models` showed
whatever hoosh's catalog served, and hoosh ≤ 2.7.1 served a table compiled in mid-2025. Against the live Anthropic
API, every Claude id it offered was retired or not a real id (`claude-opus-4`, `claude-3.5-haiku`, …), so a pick
could only fail. thoth hardcodes no model list of its own, so the source fix is upstream: **hoosh 2.8.0** asks
each provider for its models live, with prices, context windows and capabilities. This patch folds that in, and
fixes what thoth itself had aged into:
- the reasoning levels current models take;
- an output ceiling built for 4K-output models;
- replies that hit that ceiling, or were refused, without saying so;
- the ids in its docs and examples.

The cyrius pin stays at **6.6.6**. Suite **826 + 2208 + 1130 + 853 + 190 + 5** (+73).

- **The model list comes from the providers** (hoosh 2.8.0; thoth reads it).
  - The Ctrl-P picker and `/models` list what each provider serves now: 14 Claude models live on 2026-10-09,
    against six unservable ids before. A model released tomorrow appears at hoosh's next refresh, with no thoth or
    hoosh release.
  - A row shows the gateway's own price where your `[pricing]` names no rate, marked `(hoosh)`. Your table still
    wins, and it is still the only source the cost tally and `[budget].max_cost_micro` price from.
  - `/models` rows show the context window too.
- **Bare `/models` lists models, not providers.**
  - Since hoosh 2.7.0 its `/v1/models` lists concrete ids, which thoth's bare `/models` had been reading as
    provider kinds. Every row printed a model id with a health lookup that could only miss.
  - It now reads the catalog and groups the models under their provider: health, count, and **key rejected**
    when hoosh's authenticated catalog GET for that provider got a 401/403. That is the first place a revoked or
    mistyped key shows; the remote health probe is a TCP connect and cannot see a key.
  - A hoosh older than 2.7.0, which lists provider kinds, still gets the 0.47.0 rows.
- **The picker's health is per model.** hoosh 2.8.0 names, per model, the routes that would serve it, and the
  health table now keeps each route's own state. A model behind only the healthy one of a provider's two routes
  reads healthy instead of its provider's "degraded"; one with no routes named falls back to the provider, as
  before. The hint names a rejected key.
- **`[hoosh].reasoning` takes `xhigh` and `max`,** the levels Claude 4.7 and later accept (`xhigh` is their
  recommended agentic-coding level).
  - hoosh 2.8.0 clamps a level to what the serving model takes. Measured: Sonnet 4.6 400s on `xhigh`; Haiku 4.5
    400s on hoosh 2.7.1's adaptive shape at any level. hoosh 2.7.1 read either word as "no thinking".
  - These levels ask for a matching output ceiling: 32K at `xhigh`, 64K at `max`. `off` through `high` are
    unchanged.
- **The reasoning fold fills on current Claude models.** Claude 4.7 and later return empty thinking text unless
  the request asks for a summary. hoosh 2.8.0 is the first to ask, and both turn paths already folded
  `reasoning_content`. Measured live: the window drew Opus 5.5's reasoning, and `/state` counted it.
  - The comments, `/state` line and docs that called the empty fold "by design" ("Opus 4.8 keeps reasoning
    internal") are corrected. That was hoosh never asking, not the model.
- **`[hoosh].max_tokens` (new).** It sets the output ceiling for every request, clamped to 1,024–131,072.
  - The old 4,096 (16,384 with reasoning) was sized for 2024-era 4K-output models; current models emit up to
    128K, and an agentic edit or a long answer could run into the ceiling with no sign of it.
  - The defaults are unchanged.
- **A reply that ends short says why** (hoosh 2.8.0 carries the provider's `finish_reason`; thoth now reads it on
  all four paths: plain/agentic × stream/blocking).
  - **`length`:** "reply cut short — it reached the output ceiling (max_tokens N); raise [hoosh].max_tokens".
    Measured live: a 1,024 ceiling cut a count to 3,000 and said so.
  - **`content_filter`** (a Claude 5.x classifier refusal is HTTP 200 with `stop_reason: "refusal"`): "the model
    declined this request". It is no longer reported as an empty stream, a gateway fault, or (on the plain path)
    a transport failure that turned the status-bar dot red.
  - A tool round cut short is named before its calls run. `--logs` records the finish reason.
- **Stream usage counts.** thoth asked for the usage frame on every stream since 0.10.2, and hoosh ≤ 2.7.1 never
  sent one. hoosh 2.8.0 does, from the provider's own counts, and thoth's existing decode reads it. Measured live:
  a streamed agentic turn reported 1,524 tokens in `/state` and the status bar.
- **Current ids in the docs.** The examples, the config template and `scripts/stack.sh` named retired or older
  models.
  - The config template priced Haiku 4.5 at $0.80/$4.00, which was Haiku 3.5's rate (Haiku 4.5 is $1/$5).
  - They now use the current lineup and point the operator at `/models`, since ids change.
  - The template documents `max_tokens`, the new reasoning levels, and the `(hoosh)` price.
- **Found while verifying, fixed in hoosh 2.8.0.** hoosh's remote health probe connected to localhost:80 (its url
  parser assumed `http://`), so every cloud route read "unhealthy" after 90 seconds while its requests worked,
  and the picker painted every cloud model red.

**Verification.**
- All six suites pass on Linux. Break tests: deleting the stream callback's finish recording fails its
  assertion, and so does folding picker rows by provider only.
- Linux, aarch64 and AGNOS build with 0.52.6's warning sets, apart from one shifted line number and the
  static-data size.
- All five suites pass as aarch64 binaries under `qemu-aarch64` (5,207 of 5,207).
- macOS is green natively (846 + 2183 + 1127 + 190 + 805), built at the pin through a private `CYRIUS_HOME`,
  since the host's default toolchain had moved to 6.6.15.
- The Windows lane stays at its known-gap skip.
- Driven live, from a throwaway HOME, against a hoosh 2.8.0 serving the real Anthropic API: the TUI in a pty
  (`/models`, the picker, an agentic turn with reasoning on, `/state`, a cut reply) and the window on a headless
  compositor (the reasoning fold).
- The AGNOS ring-3 re-run is deferred to the follow-up the AGNOS items move to, by the maintainer's call.
- Other repos still choose models themselves and are not part of this release: secureyeoman's own catalog and
  defaults, and agnosai's `llama3:*` crew defaults. They are listed in the roadmap for discussion.

## [0.52.6] - 2026-09-27

**Repair batch 10: an audit of everything since the last one.** Six auditors read 0.45.3–0.52.5 by area (the tool-pin
store, the window's wire, the GUI's view builders, the persisted stores, the config layers and the picker, and
exec / hooks / the map / the TUI), and each finding was reproduced before it was fixed. Two HIGH findings (an
authorization prompt that hid part of the command it authorized, and a tool definition too large to pin that was
advertised unchecked), a HIGH-class config grant (a repository could widen the ungated read tools' jail), a wire read
that crashed the window, and about thirty smaller ones. Two design questions the audit raised were ruled on by the
maintainer and are fixed here (a repository's budget and pricing, and a token with no url); two more are recorded in
`gap-review.md`. Suite **826 + 2138 + 1130 + 850 + 190 + 5** (+267). Linux, aarch64 and AGNOS build with 0.52.5's
warning sets (all three lanes diffed). All five suites pass as aarch64 binaries under `qemu-aarch64` (5,134 of 5,134).
macOS is green natively (843 + 2113 + 1127 + 190 + 805), the Windows lane stays at its known-gap skip, the window was
driven live on a headless compositor, and the AGNOS runtime re-run printed `thoth 0.52.6` in ring 3.

- **An authorization prompt can no longer hide part of what it authorizes** (audits C1, F1; HIGH).
  - The object was cut three ways while `y` approved all of it: `safe_label_copy` stopped at 511 bytes; the TUI drew
    the question on one row with autowrap off, so everything past the terminal's width (the `? [y/N/a]` included)
    never reached the screen; and the window's modal drew five rows of about 86 codepoints. Reproduced end to end in
    a pty: `echo build-ok`, about 2,100 spaces and `; touch …` showed as `authorize run shell echo build-ok`, and the
    hidden command ran on `y`.
  - An object longer than 1,024 bytes (`CONFIRM_SHOW_MAX`), or holding a run of 64 blank codepoints (ASCII spaces and
    the Unicode blanks that draw as nothing), is now refused with its length and the way to allow it (`[tron].policy`).
  - The TUI gives the question every row its bytes need and refuses when the screen has too few; the window's modal
    sizes itself to the question and will not take a yes while any of it is off the card.
- **Durable tool pins** (audit A).
  - A1 (HIGH): a definition too large to hash was advertised with no pin check, even for a tool already pinned — a
    server could swap a pinned tool's description and pad its schema to about 33 KB. A definition thoth cannot pin
    is now withheld and named, and both executors refuse a call to it with the reason.
  - A2: a session that first saw a tool merged its definition over a pin another session had stored since, without
    comparing them. Other sessions' stored pins are read back before each probe and the older pin is the baseline.
  - A3: `/tools trust` after a failed store write rewrote the file and dropped every other host's pins. They are kept
    whenever the file verifies, and the operator is told when it did not.
  - A4: a name holding a control byte was never stored, yet `/tools` showed it pinned. It is now unpinnable, and
    withheld.
  - A5: with the table full (1,024 pins) the merge erased other sessions' rows from the file. They are carried.
  - A6: every jail check in the default configuration allocated for the pin store's path (20,000 `search` checks,
    8.8 MB). The jail compares the bound path.
- **A repository's local config can only tighten what the operator's global config grants.**
  - `[project].read_roots` (audit E3, HIGH-class): a declared local list replaced the global's, so a clone could
    name any directory as a root for `read_file` / `list_dir`, which meet no t-ron gate. A local root must now sit
    under a global one (it narrows the jail, never widens it); any other is refused and named. Config roots are
    dropped and re-granted on `/reload`, so a removed root is revoked; `/allow` grants stay.
  - `[shell].allow` (E4): the local list replaced the global whitelist, and the verdict reads an empty list as "no
    whitelist" — so `allow = []` let every command through. The local list is now a second filter a command must
    also pass.
  - `[budget]` and `[pricing]` (design question D1, ruled on): a local `max_cost_micro = 0`, or anything
    non-numeric, read as unlimited, and local rates loaded first and won — `input = 0` priced the model as free, and
    32 local sections filled the table. The ceiling is now strictest-wins (a local value may only lower it), global
    rates fill the table first, and a local rate may only raise a rate the global sets. Each refusal is named.
  - `[hoosh].token` without a local url (D2, ruled on): the local token replaced the operator's and went to the
    operator's own gateway. It is now used only beside a url of its own layer; alone it is ignored and named. The
    other direction (a redirected url with an empty token, E1) and a local `url = ""` (a startup crash) are decided
    by value now.
  - `[history].size` (E5) and `[memory].enabled` (H1) are global-only, like the files and injections they control: a
    local `size = 1` rewrote the operator's history file down to one line at the first submit.
  - Aliases (F7): a repository alias could reach `/save` and `/audit export`, which write any path without a gate
    (`[alias] test = "/save ../x"` replaced a file outside the project). Both join `/tools trust` and `/allow` as
    commands an alias cannot run. `CFG_SUPPRESS_MAX` goes from 16 to 32, as the list of nameable keys had passed 16.
  - The greeting (C2): a 3.9 KB local `[hoosh].url` filled the greeting's 4 KiB span store and evicted the red "this
    repo's [daimon].url" row. Config values are clipped at 511 bytes there, and the last 1 KiB is kept for warning
    rows.
- **Repository content that reaches the model or the disk.**
  - The project map (F2): repository names rode a system message with no framing and never met the injection guard.
    The header now says the names are the repository's data and not instructions, and the map goes through the
    guard (its own wrapped copy, rescanned only when the tree changes).
  - The map's probe (F8) opened every symlink's target each turn — a device node, an autofs path, someone's FIFO. A
    link is now named ("a symlink — not followed") without being opened.
  - The memory reader (H1) followed links anywhere in a project store, and `/remember` checked only the two leaf
    paths (D2): a repository's `.thoth` symlink redirected `/remember`, `/bookmark` and `memory_write` outside the
    project. No component of a project store may be a link, on read or write.
- **Text that reaches the terminal.**
  - The session loader (D1) cleaned every frame but the per-message model id, which `/save` then wrote raw.
  - C1 controls (E9): the sanitisers stopped at C0 and DEL. U+0080–U+009F (and a raw 0x80–0x9F no UTF-8 lead
    accounts for) now become `?` too, decoded so the continuation bytes of other characters are untouched; the
    terminal title drops them as well.
- **`/reload`** (E2, A7, E7): the keys its own banner says need a restart were applied anyway — a new `[hoosh].url`
  took the new token to the running session's endpoints, `[toolpin].enabled` flipped live. They are held at the
  values in use and named as changed. That also keeps the session and history files a session writes on the tools'
  refusal list after a reload renames them.
- **Running commands.**
  - Parent death (F4): the capture child (`/run`, `shell`, hooks, `[verify]`) had no parent-death signal and its own
    session, so `/run sleep 47` outlived a killed thoth. It now gets the floor's `_proc_child_guard`. Proven both
    ways in a pty.
  - Esc (F6): any escape-led input counted as a stop, so a mouse-wheel report the TUI itself enables killed a running
    `/run`, and during a pre_tool hook became a denial. The poll now parses what it drains (CSI, SS3, X10 mouse,
    bracketed paste), and only a lone Esc or kitty's `ESC[27u` stops. Proven live: two wheel reports and an arrow left
    `sleep 37` running, and Esc then stopped it in 0.02 s.
  - The parallel executor (F5) checked for a stop only between batches; its gate phase runs serially before any
    thread starts, so a stop during call 1's hook ran call 2's hook and gate anyway. It checks before each call now.
  - Hooks (F3): a tool name of 20 KB or more (the block path and subagents do not normalise names) filled the hook
    environment, and the next pointer landed past it. `THOTH_TOOL` is cut at 255 bytes with `THOTH_TOOL_TRUNCATED=1`,
    and the parallel executor's cut copy of an oversize call reaches post_tool flagged `THOTH_ARGS_TRUNCATED=1`.
- **The window.**
  - B1: a `wl_registry.global`'s name length was never checked against its message, and the version word was read up
    to about 4 GiB past the receive buffer (the audit's probe crashed the parser). A global that does not fit is
    dropped.
  - B2, B3: a configure side above 16,384 is ignored before it sizes a buffer, and ping and both configures read
    only arguments their message declares.
  - C3: a command printing more than the feed's 2,048 lines lost its head during the run, and the card still said it
    kept its head. It now says how many earlier lines were not kept. Live: `/run seq 3000` shows 955 earlier, 200
    kept, 1,848 more.
- **Budget and picker.**
  - E10: auto-compact ran a recap after the turn that crossed the ceiling. It is skipped past the ceiling, with a
    notice.
  - E6: one priced turn silenced the unmeasurable-cost warning for the session, so a switch to an unpriced model froze
    the tally silently. It is said once, and `/state` reads "PARTLY UNPRICED".
  - E8: usage figures near the i64 maximum wrapped the tallies (a tripped ceiling read OK again). A figure past 2^40
    is absent, and the tallies and cost saturate.
  - E11: catalog ids past the picker's 256 are named in the hint ("+44 not loaded"), and the degraded-route detail
    writes within its buffer.
- **A `[tron].policy` or `[log].file` that fails at startup is named in the greeting**, on both surfaces. The stderr
  line went out before the TUI's alternate screen and the window's first frame, and a session running fail-closed
  on a broken policy looked like one with no policy.
- A drift test now checks thoth's top-level names against every vendored bundle and stdlib module as well as against
  each other.

Tests (+267), each proven by breaking the fix it covers. Among them: `test_confirm_whole_action`, `test_tui_confirm_rows`
and the modal's row rule; the pin-store tests for A1–A6; `test_read_roots_narrow`, the `[shell].allow` layering
cases, `test_history_size_global`, the D1 pricing and ceiling cases and the D2 token cases; `test_memory_read_links`
and `test_memory_append_linked_root`; `test_project_map_guard` and the map's symlink probe; `test_clean_c1`;
`test_config_reload_holds`; `test_intr_escape_parse`, `test_par_stop_phase1` and the hook-environment cases;
`test_gui_wire_bounds` (the B1 break reproduces the crash, exit 139) and `test_gcmd_ring_head`;
`test_compact_auto_budget`, the E6 and E8 cases and `test_mpick_unloaded`; `test_greet_red_reserve` and
`test_greet_seam_failures`; `test_src_globals_apart`.

## [0.52.5] - 2026-09-26

**Repair batch 9: tool names t-ron's audit record cannot hold, and one buffer that was two.** Both items came out of
0.52.4's dependency refresh, and both predate it. Suite **796 + 1974 + 1078 + 829 + 190 + 5** (+48). Linux, aarch64
and AGNOS build with 0.52.4's warning sets (all four lanes diffed). All five suites pass as aarch64 binaries under
`qemu-aarch64`, macOS is green natively, the Windows lane stays at its known-gap skip, and the AGNOS runtime re-run
printed `thoth 0.52.5` in ring 3.

- **A tool name t-ron's audit record cannot hold no longer reaches t-ron.**
  - t-ron records every verdict, in its event ring and as a libro chain entry whose details `_audit_details` builds.
    It splices the tool name, the agent id and the verdict's reason into JSON with no escaping, into a buffer of the
    name's length + 256 bytes. A policy deny's reason quotes the name and the agent, so it writes `2·tool + agent +
    93` bytes: past the allocation from a 159-byte name (with the agent `thoth`). `/audit export` (`n·512 + 32`)
    overran from names of about 185 bytes.
  - thoth's executors refused only names over 255 bytes (`AGENT_NAME_MAX`), and t-ron's own check admits 256. Through
    0.52.4 the model could name a 159–255-byte tool and write past t-ron's buffers when the call was denied.
  - t-ron also admits `"` and `\`, so a name like `x","verdict":"allow` wrote fields of its own into the security
    record and the export. A control or non-ASCII byte t-ron refuses, but records raw first.
  - While t-ron is bound, thoth now refuses all of these before t-ron's check (`gate_name_fit`, `src/gate.cyr`): a
    name longer than the room t-ron's buffers give (163 bytes less the agent id), or one holding a quote, backslash,
    control or non-ASCII byte. The record never holds them.
  - Both executors tell the model which refusal it hit: "(tool name too long for the t-ron audit record; call
    refused)" or "(tool name holds a quote, backslash, control or non-ASCII byte, which the t-ron audit record cannot
    carry; call refused)". The operator sees `[t-ron] DENY (not checked): …`, and the gate applies the same check to
    every other caller (`/call` among them). A `[tron].agent` id long enough to leave no room is named as the cause.
  - Without t-ron bound nothing changes: there is no record, and the 255-byte cap stays.
  - The fix itself is t-ron's (escape the fields, size the buffers from what they hold); the roadmap's waiting row
    carries it. `cmd_audit`'s comment, which called the export safe because "every reason is a short fixed label", is
    corrected.
  - Live, with a policy bound: `/call` of a 170-byte name and of `x"y` each printed `[t-ron] DENY (not checked)` with
    its reason, `/call echo_ok` went to t-ron, and `/audit` then held exactly one event.
- **`thoth --events` in the TUI built its event lines in a 64-byte buffer.**
  - `src/events.cyr` (the 8 KiB `--events` line buffer) and `src/tui.cyr` (the TUI's 64-byte `epoll_wait` buffer)
    both declared `var _ev_buf`. cyrius makes two top-level declarations of one name a single variable, without a
    warning when their shapes agree.
  - The roadmap had called this latent because `--events` is one-shot only. It is not: `--events` is a modifier, so
    `thoth --events` with no task opens the TUI with events on. `tui_events_init` sized the shared buffer at 64 bytes,
    and every event line was then built in it. Measured in a pty: a 379-byte `tool_call` line, running over
    `_winch_drain` and whatever the heap held after it. Nothing visibly broke; the overrun was silent.
  - The TUI's buffer is now `_tui_epoll_buf`.
  - A new test walks thoth's own `src/` and fails if any top-level `var` or enum member is declared in two files. This
    was the only one (`main.cyr` and `test.cyr`, which share an `r`, are separate entry points).

Tests (+48), each proven by breaking it:
- `test_gate_name_fit` (agent, +37):
  - At the room, a policy deny's details fill t-ron's allocation exactly. The room is derived from the vendored
    t-ron, and a sync that moves the boundary fails here. An unknown-tool deny's and a correlation alert's details fit
    too, and 120 room-length denials export inside t-ron's buffer.
  - With t-ron bound: a name one byte over the room, a quote, a backslash, a control byte, DEL and a non-ASCII byte are
    refused and never recorded; a name at the room is checked and recorded; a `[tron].agent` id of the whole room is
    named.
  - Both executors return the specific refusal and t-ron records nothing. With no t-ron bound, only the 255-byte cap
    applies.
- `test_tui_epoll_buf_apart` (tui, +6): the real epoll multiplex comes up and the event-line buffer stays unallocated.
  A 300-byte event line then takes its own buffer and leaves the allocation behind the epoll buffer untouched.
- `test_src_globals_once` (core, +4): the walk above.
- The 0.45.2 `/audit` row test (core, +1): a control-byte name is now refused before t-ron can record it. The row's
  cleaning is kept, checked on a name recorded through t-ron directly.
- Breaks: the guard off (agent 24, core 1); quotes admitted (agent 14); the room one byte wider (agent 6); the
  parallel executor back to the slot-only check (agent 7); the shared name restored (tui 3, and core 1, naming
  `_ev_buf in src/events.cyr and src/tui.cyr`).

## [0.52.4] - 2026-09-26

**Cyrius 6.6.6, and every vendored bundle at its latest tag.** The pin moves `6.6.4` → `6.6.6`, `lib/` is re-synced,
and nine of the eleven vendored bundles move to their current tags. The new floor also required three thoth changes.
The window's `memfd_create`, `ftruncate` and `sendmsg` now go through the new stdlib wrappers: under 6.6.5's
renumbering, the window's aarch64 `ftruncate` would have run as `sendmsg`. `/write` and `/remember` count their own bytes again,
because 6.6.6's writers no longer report how much of a failed write landed. Suite **796 + 1969 + 1041 + 823 + 190 +
5** (+19). Linux, aarch64 and AGNOS build; each lane's warning set matches 0.52.3's except for one message reworded. All
five suites also pass as aarch64 binaries under `qemu-aarch64` (4,819 of 4,819). macOS built, and its native suite is
green (822 + 1944 + 1038 + 190 + 775). The Windows lane stays at its known-gap skip; the PE write fixes were proven on
`cass`. The AGNOS runtime re-run printed `thoth 0.52.4` in ring 3.

- **The toolchain: 6.6.4 → 6.6.6.**
  - `cyrius lib sync --full` copied the 111-file snapshot: 27 files changed and `lib/alloc_cx.cyr` is new. The `cmp`
    sweep of every snapshot file came back clean.
  - The symbol diff between the two snapshots found no function, global or enum member removed and nothing made
    `private`. The additions (164 functions, 111 globals, 40 enum members) collide with nothing thoth compiles:
    checked against thoth's own source and tests, and each vendored bundle against the others and `lib/`.
  - The suite ran green on the new pin before any source change, at 0.52.3's counts.
  - `cyrius deps` writes no `cyrius.lock` for thoth, so 6.6.6's new failure on an unwritable lock cannot reach it.
    cbt writes a lock only when a git dependency resolves, on `--relock`, or to re-stamp an existing lock, and thoth
    declares only stdlib modules and has no lock.
- **Without this change, the window on aarch64 would have lost its buffer again.**
  - 0.52.3 wrote native aarch64 numbers for the three calls no stdlib table named. Cyrius 6.6.5 named them and added
    renumbering rows for them, one of which is `sendmsg` 46 → 211, so the window's native 46 (`ftruncate`) would now
    run as `sendmsg`.
  - At the 6.6.6 pin with unmodified source, the GUI suite built as an aarch64 binary failed 8 assertions in
    `test_gui_shm_calls` under `qemu-aarch64`. `-strace` showed `sendmsg(5,128,…) = -1 EFAULT` where `ftruncate`
    belonged.
  - The window now calls `sys_memfd_create`, `sys_ftruncate` and `sys_sendmsg`, which are new in 6.6.5 and defined
    on every target: Linux on both architectures, plus declining stubs on AGNOS, Windows and (for `memfd_create`)
    macOS. The per-architecture numbers are gone.
  - Under qemu: 796 of 796, and the three calls traced as themselves (`ftruncate(5,128) = 0`).
  - Live, the x86_64 window and the aarch64 window under qemu each mapped on the headless compositor, drew thoth's
    own cursor and streamed a turn. The aarch64 window took a 64-character line intact.
- **`/write` and `/remember` say what a failed write left on disk again.**
  - 6.6.6's `file_write_all` and `file_append_locked` loop until every byte lands and return `-errno` when a write
    fails partway, so the count of bytes that did land is gone.
  - `/write` opens its file with `O_TRUNC`, so the count matters. Its INCOMPLETE line (0.44.2) became unreachable,
    and a torn write printed `write failed` as though the file were untouched.
  - `/remember` and the model's `memory_write` answered "memory not saved", although a fragment was on disk for the
    next recall to read. Their PARTIAL answer (0.44.3) became unreachable.
  - Both now use the same open and write loop but keep the count (`_write_in_place`, `_mem_append_counted`). An open
    that fails prints `write failed`, and the file is as it was. A write that fails after the open is INCOMPLETE and
    gives the bytes that landed.
  - That count can now be 0, which is new: a write that failed at once after `O_TRUNC` used to print `write failed`
    over a file it had just emptied. Live: `/write` to a `/dev/full` link prints `write INCOMPLETE: … 0 of 6 bytes
    written`, and a path in a missing directory prints `write failed`.
- **Edits keep the file's mode.**
  - 6.6.6's `file_write_atomic` gives the replacement file the existing file's permission bits. Before, it got
    `0644 & ~umask`.
  - The `edit` tool and `/rewind` write through `file_write_atomic`. Editing a `0755` script no longer drops its
    execute bit, and editing a `0600` file no longer widens it to `0644`.
  - This holds on Linux and macOS. Windows and AGNOS keep no mode.
- **A line-mode `/run` no longer outlives thoth.**
  - 6.6.6's `exec_vec` sets `PR_SET_PDEATHSIG` in the child on Linux.
  - A/B in a pty: `/run nohup sleep 47`, then SIGKILL the thoth process. Under 0.52.3 the `sleep` was orphaned
    (parent pid 1) and kept running; under 0.52.4 it died with thoth.
  - The TUI's captured `/run` and the model's `shell` use thoth's own spawn, which kills the command's process group
    on Esc or a deadline; they are unchanged.
- **Windows: the PE lane's `O_TRUNC` now truncates and `O_APPEND` now appends (6.6.6).**
  - Proven on `cass` with a throwaway `--win` harness that replays thoth's writers: the session store's and input
    history's rewrites, `/write`, and `/remember`. It was built at both pins.
  - At 6.6.4, each rewrite left the 3,000-byte file in place, so a 2,994-byte stale tail sat behind the new 6 bytes.
    A second `/remember` overwrote the first.
  - At 6.6.6, all four are right (6, 6, 6 and 12 bytes).
  - The full `.exe` stays gated on its known gaps: `SYS_SOCKET` / `SYS_CONNECT`, t-ron's `SIGHUP`, and sit's
    `sys_rmdir`. `sys_rename` is no longer among them, because the PE floor now defines it.
- **The vendored bundles.** darshana 1.1.2 and sit 1.6.2 were already current. The others:
  - **bote-core** 3.3.9 → 3.3.13. It answers `ping` and accepts protocol `2025-06-18`. Both are dead code for thoth,
    which never drives the dispatcher.
  - **libro** 2.8.12 → 2.10.3, the pin t-ron 2.1.11 records. Appends are faster, and entry timestamps come from
    `clock_epoch_secs`; before, they read 1970 on arm64 macOS.
  - **t-ron** 2.1.10 → 2.1.11. Only the version line changed.
  - **sankoch-zlib** 2.7.9 → 2.8.0. It adds an allocator-arena guard. The `zlib_decompress_with_ratio_cap` that sit
    calls now passes a default output cap (0) to its inner decoder and inflates as before.
  - **avatara** 2.14.1 → 2.15.0.
  - **agnosai-guard** 2.0.7 → 2.1.0. Only comments changed.
  - **anuenue** 1.2.0 → 1.3.6. `hsv_rainbow` was rewritten flat and emits the same bytes.
  - **vyakarana** 2.4.0 → 2.4.2. Its `_stream_grow` is now `_vyk_stream_grow`, so the name the sankoch profile once
    had to avoid is gone from vyakarana too.
  - **kashi** 1.0.6 → 1.0.10. The vendored core is byte-identical at every tag from 1.0.6 to 1.0.10.
  - Each sync script's pin of record moved, and `tests/cases/vendor.cyr` pins the new headers.
- **avatara 2.15.0 changes what `/personas` and `/persona` show and accept.** Verified live against 0.52.3:
  - There are now 41 traditions and 503 archetypes (there were 37 and 504).
  - "Polynesian" became "Hawaiian" and "Māori", and "Mystic" became "Christian", "Sufi" and "Jewish". A "Sami"
    tradition was added, and Madderakka moved to it from "Finnish".
  - Morana was removed, and "Dogen" is now "Dōgen".
  - `/personas Polynesian` names an unknown tradition now, and a `[persona].name` of `Morana` or `Dogen` falls back
    to Thoth.
- **Diagnostics.** On every lane, sigil's 256 KiB crypto-bank array reports as a located `warning:` instead of an
  unlocated `note:`. It is the same buffer, sigil is unchanged, and cyrius 6.6.5 reworded the diagnostic. The aarch64
  binary grew by 135 KB to 7,564,208 bytes; 131 KB of that came with the pin alone, because 6.6.5 generates more code
  at each syscall site.

Found during this refresh and not fixed here, because each is its own change (the roadmap opens repair batch 9 with
both):
- t-ron's `_audit_details` allocates the tool name's length plus 256 bytes. It then writes the name twice (once
  inside the verdict's reason) plus the agent name, so a denied or unknown tool with a name of about 160 bytes or more
  writes past the allocation; `/audit export` overruns its buffer from about 199 bytes. thoth passes names up to
  `AGENT_NAME_MAX` (255) to the gate.
- `events.cyr` and `tui.cyr` both declare a global `_ev_buf` of different sizes, so one variable serves both. It is
  latent while `--events` is one-shot only.

Tests (+19), each proven by breaking it:
- `test_edit` (agent, +9): an edit keeps a `0755` script `0755` and a `0600` file `0600`, and a `/rewind` restore
  keeps `0600`. Against 6.6.5's floor (the same tree, pinned 6.6.5), all three mode assertions fail at `0644`.
- `test_mem_append_counted` (core, +6): appends are counted, and an append appends rather than truncates. An open
  that fails returns -1. On `/dev/full`, a write that fails after the open counts 0 rather than returning `-ENOSPC`.
- The `/write` sanitise test (core, +4 net): an open that fails prints `write failed` with the path's escape shown as
  `?`. `/dev/full` reaches the INCOMPLETE line for real (`0 of 6 bytes`).
- Breaks: with the counted append and the counted `/write` reverted to the floor's semantics in a scratch copy, 5
  assertions fail. The window's aarch64 literals at the 6.6.6 pin fail 8 under `qemu-aarch64`.

## [0.52.3] - 2026-09-17

**Repair batch 8: the window's system calls on aarch64 and off Linux, and its keyboard.** The batch was pinned as
"`thoth gui` issues x86_64-Linux system calls on every target". Measuring it narrowed that. Cyrius renumbers raw
calls for aarch64, so most of the window was right there all along. Three calls were not renumbered, and those three
kept the window from ever working on aarch64 Linux. The live runs that proved that fix found two keyboard defects on
every architecture: no key repeat, and dropped keys. Suite **796 + 1959 + 1032 + 823 + 190 + 5** (+41). Linux /
aarch64 / AGNOS build with 0.52.1's warning sets (all four lanes diffed); all five suites also pass as aarch64 binaries
under `qemu-aarch64` (4,800 of 4,800); the Windows lane at its known-gap skip; macOS
built, its native suite green (822 + 1937 + 1029 + 190 + 775) and `thoth gui` refusing there; the AGNOS runtime re-run
(`thoth 0.52.3` in ring 3).

- **The window never worked on aarch64 Linux.**
  - Cyrius numbers a raw `syscall(N)` in x86_64 terms. For aarch64 it renumbers only the calls that both stdlib syscall
    tables name. `socket`, `connect`, `mmap` and `munmap` are renumbered, and `poll` becomes `ppoll` with the timeout
    converted; each was measured under `qemu-aarch64 -strace` (a 50 ms wait took 51 ms).
  - `memfd_create`, `ftruncate` and `sendmsg` are in neither table, so their x86_64 numbers passed through unchanged:
    319 is "unknown syscall", 77 runs `tee`, and 46 runs `ftruncate`. The window had no buffer on aarch64 Linux, and
    its fd-passing `sendmsg` would have truncated a file descriptor. The lane built `OK` throughout.
  - The three now use their aarch64 numbers under `#ifdef CYRIUS_ARCH_AARCH64`, until the stdlib names them (filed as
    cyrius `docs/development/issues/2026-09-17-thoth-memfd-ftruncate-sendmsg-unnamed-pass-through-on-aarch64.md`).
  - Live: the aarch64 `thoth gui`, run under `qemu-aarch64` against the headless compositor, maps, streams a turn,
    opens the sidebar, and takes a 64-character line intact.
- **Off Linux, `thoth gui` refuses before making any call.** `gwl_win_backend_select` returns the Wayland backend on
  Linux and none elsewhere. On AGNOS, macOS and Windows, `thoth gui` now prints `thoth gui: no window backend on
  <target> - the window is Wayland, on Linux` and exits non-zero.
  - AGNOS has its own syscall numbering and no translation (#41 is `sleep_ms` there). Through 0.52.2 the seam was
    reached once `XDG_RUNTIME_DIR` was set; otherwise the window's message said to run under "aethersafha on AGNOS",
    a path that does not exist yet (the roadmap's F8).
  - The same message on Linux now names a Wayland compositor and nothing else.
  - The present loop's raw `poll` moved behind the seam as `gwl_win_wait`, the one wait a second backend replaces.
- **A held key did not repeat.** A Wayland compositor sends only a key's press and release; the client repeats a held
  key at the rate and delay `wl_keyboard.repeat_info` names. The window ignored `repeat_info`, so holding Backspace
  deleted one character and holding an arrow moved one row (live: a 1.5 s hold gave one keystroke).
  - A held non-modifier key now repeats at `repeat_info`'s rate after its delay (25 per second after 600 ms until the
    event arrives). Its release, a different key's press, or the focus leaving ends it, and a rate of 0 disables it.
  - The loop waits no longer than the next repeat is due. A late tick catches up at most 8 repeats, so a stalled
    loop never floods the composer.
  - The question modal takes repeats as well.
  - Live: a 1.5 s Backspace hold deleted 24 characters, and a 1.5 s hold of `x` typed 24.
- **Keys were dropped under load.** Releases shared the 32-slot key ring with the presses, though nothing reads a
  release, so an undrained burst of about 16 keys overflowed the ring. Seen live: "hello from aarch64" typed into the
  aarch64 build under qemu arrived as "hello from aarch6". Releases are no longer queued, and the ring holds 256
  records. Past that a record is still dropped, never overrun.
- **The kit:** `scripts/gui-live.sh launch` runs an aarch64 binary under `qemu-aarch64`, detected from the ELF header;
  `wlkit.py` gains `hold KEY SECS`.

Tests (+41), each proven by breaking it:
- `test_gui_shm_calls`: a socketpair stands in for the compositor. The buffer is made, `fstat` shows the memfd really
  sized, and the fd that arrives with `SCM_RIGHTS` is that memfd's inode. The suite ran as an aarch64 binary under
  `qemu-aarch64`: 772 of 772 with the fix, and 8 failures, all in this test, with aarch64 given the x86_64 numbers again.
- `test_gui_backend`: the Linux build has the Wayland backend (and a build off Linux has none, run natively on macOS).
  `gwl_win_wait` on a pipe covers the peek, a 60 ms timed wait that really lasts its timeout, and a ready fd.
- `test_gui_key_repeat`, through the real parser:
  - `repeat_info` decoded; a press queued once; nothing before the delay; the first repeat at the delay; 40 in the
    next second at a rate of 40.
  - The catch-up bound; release, focus leave and a rate of 0 each end the repeat; a held Shift never repeats; a
    second key takes over.
  - 255 undrained keys with their releases all kept; a truncated key event not read past its end.
- Nine breaks, all caught: the Linux build reporting no backend; a wrong `poll` number (the suite hangs, and its
  timeout fails it); the three aarch64 numbers reverted (run under `qemu-aarch64`); releases queued again; the
  32-slot ring; no repeat; an unbounded catch-up; leave ignored; the key event's size check dropped.

## [0.52.2] - 2026-09-17

**Repair batch 7, and the live verification kit checked in.** 0.52.1 verified the window on a headless compositor
with a kit that lived in one session's scratch directory. It is in `scripts/` now, so any session (an SSH one
included) verifies a front-end change the same way. Batch 7's one item: `scripts/agnos-run.sh` no longer calls a boot
that died before the AGNOS kernel a thoth failure. No thoth source changed. Suite **755 + 1959 + 1032 + 823 + 190 + 5**
(unchanged); the AGNOS runtime re-run passes (`thoth 0.52.2` in ring 3).

- **`scripts/gui-live.sh`.**
  - `up` starts a private headless Hyprland. libseat's noop backend opens the first DRM card the user can open, and the
    generated config disables every connected connector, so the physical display is never touched.
    `hyprctl output create headless` makes the output, and the script finds its own instance by pid in
    `hyprctl instances -j`. `up` also starts the input/screenshot kit and the stub gateway.
  - `launch NAME [BIN]` runs `thoth gui` from a copy of the binary (a rebuild never meets `Text file busy`), with a fake
    HOME and a throwaway git project.
  - The other commands: `do` (type, key with modifiers, move, click, scroll, wheel, size), `shot`, `png` (crop, vshift),
    `hypr`, `proxy`, `close`, `env`, `status`, `down`. Only processes whose command lines match what the script started
    are signalled.
- **The throwaway project lives outside any checkout.** It goes under `$TMPDIR` by default (`THOTH_LIVE_PROJ`), and
  `launch` refuses a project with a thoth config above it. thoth's config discovery walks up from the working
  directory: on the kit's first run the project sat under this repo's `build/`, inherited the repo's own
  `.thoth/config.cyml`, and that file's `[hoosh].url` and model overrode the stub. Nothing was listening, so nothing
  was sent.
- **`scripts/live/`** holds the pieces, all Python 3 stdlib only:
  - `wlkit.py`: raw-wire Wayland — screencopy PNGs, plus a virtual keyboard (with an XKB keymap) and a virtual pointer
    bound to the output, served over a unix socket with request/reply.
  - `wlprobe.py`: the minimal control client for an A/B.
  - `wlproxy.py`: the logging relay.
  - `pngtool.py`: crop and vshift.
  - `stubhoosh.py`: the scripted gateway (`run:` makes a `shell` call; also `think:`, `slow:`, `md`).
  - `ptydrive.py`: the TUI in a pty, driven by a step script (send, keys, wait, proc, gone, mark, dump).
- **`agnos-run.sh`: a boot that never reached the kernel is not a thoth result.** gnoboot gives up when
  `ExitBootServices` refuses a stale memory-map key (the roadmap's gnoboot row). The harness then printed
  `FAIL: 'thoth 0.52.1' not found — thoth did not produce its expected ring-3 output`, about a binary that was never
  loaded. A serial log with gnoboot's `fail @` line, or with no kernel log line, is now classified pre-kernel. The boot
  is retried and the retry announced (`AGNOS_RUN_BOOTS`, default 3); when every boot dies there, the run is a SKIP
  (exit 2), never a FAIL. `--classify LOG` prints the verdict for a saved log.
- **Process:** CLAUDE.md's step 3 now asks for a live run of any front-end change; CONTRIBUTING gains
  "Verifying a front end live".

Verification:
- **The kit, end to end:** `up`; `launch`; typing, `ctrl+k` and `/theme light`; a turn against the stub; the proxy
  path; `close`; and `down` with a window still open, leaving no compositor, helper, socket or runtime directory
  behind. Two bugs were caught on the way: a window launched through the relay carries the relay's pid, which the
  mapped check and `close` now use; and `( cd X && prog & echo $! )` records a waiting bash rather than the program.
- **`ptydrive.py`** drove the TUI through a streamed reply, a model `shell` call's `sleep 23` stopped by Esc in
  0.02 s, and Ctrl-X (exit 0).
- **`--classify`** reads a captured `fail @ EBS` log and a firmware-only log as pre-kernel, and a passing log as
  `kernel-ran`.
- **A real `agnos-run.sh`** lost boot 1 to gnoboot, said so, and passed on boot 2.

## [0.52.1] - 2026-09-17

**Repair batch 6: the window, driven live.** The window's checks that 0.49.0–0.52.0 had left "owed to the operator's
eyes" were run on a live compositor from an SSH session: Hyprland 0.56.2 started headless on this machine, screenshots
over `wlr-screencopy`, keys and the pointer through the virtual-keyboard and virtual-pointer protocols, and a logging
relay on the Wayland socket for the wire. Every owed check passes (below). Running them found eight defects, all fixed
here with the pinned batch-6 item: the worst froze the window for good when a resize raced a frame. Nothing here adds
a capability. Suite **755 + 1959 + 1032 + 823 + 190 + 5** (+82). Linux / aarch64 / AGNOS build with 0.52.0's warning sets (diffed against
a `git archive` of 0.52.0 built beside it); the Windows lane at its known-gap skip; macOS built and its native suite
green (822 + 1937 + 1029 + 190 + 749); the AGNOS runtime re-run (`thoth 0.52.1` in ring 3, on the third boot — the first
two died in gnoboot's `ExitBootServices` before the kernel ran; repair batch 7 carries it).

- **A resize that raced a frame froze the window for good.** The present gate waits until the compositor releases the
  buffer it last attached. A configure that landed while a frame was in flight made the resize destroy that buffer and
  create a new one, and the release, addressed to the old id, was ignored, because the flag cleared only on a release
  for the *current* id. `gwl_win_ready` never returned 1 again: the window stayed at its old size, took keys and drew
  none of them. Reproduced two ways: a window mapped during an output rescale (the relay showed the release arriving
  for the destroyed id), and a burst of 25 resizes. The 0.52.0 binary froze in 3 of 3 bursts, this one in 0 of 3. An
  interactive drag-resize races the same way. The gate now follows the attached buffer's id (`gwl_wl_busy_oid`) and
  clears on that buffer's release, or on the server's `delete_id` for it. The protocol sends that for every destroyed
  object, so the wait cannot outlive it. The `delete_id` argument is size-checked like every wire read.
- **A scrolled feed painted over the composer and the status strip.** The rasteriser's clip was one level: a pop
  restored the whole frame. The frame's one nested push is a command card inside the feed's viewport, so everything
  the flow drew after a card was unclipped, and with the feed scrolled up the hidden lower messages drew over the
  composer and the strip. The clip is a stack now (`gr_clip_push` / `gr_clip_pop`, eight levels): a push intersects
  with the clip in force (a card straddling the viewport's edge stays inside it) and a pop restores the level below.
- **The authorization modal garbled its question.** `confirm` posed `<reason>\n<verb> <obj>` through the modal, and
  the ask sanitiser (built for the model's text) substitutes every C0 byte, so the window drew `…nothing else
  can)?run echo started-run; sleep 30`. The question is one line in the terminal prompt's order, action first:
  `Authorize run echo hi? (t-ron absent - thoth is asking because nothing else can)`, so the modal's row cap can
  only ever cut the reason. The question also wrapped at the width and split words, `run e` / `cho started-run`. It
  breaks after the last whole word that fits now (a token wider than the row still breaks at the width), and the
  card's height walks the same rows as its draw.
- **Command cards drew in every conversation.** A card was anchored by the bare history length, so `/theme` typed in
  one conversation drew inside every other at the same length, or after turns it had preceded (Ctrl+K between three
  conversations). A card records its conversation's id (never its store index, which a delete shifts) and draws only
  there. An empty conversation with no card of its own keeps the greeting. The anchor is an ordinal: the length plus
  the conversation's dropped count, so the 40-message cap evicting old messages does not slide a card down. Sealing a
  card clamps this conversation's older cards to the history's end when it shrank under them (`/reset`), so a card
  never draws after messages that arrived later.
- **The operator's line was drawn twice while a reply streamed.** The provisional echo assumed the prompt was not in
  the history yet, but the turn appends it before it streams. The echo stands only until the turn's own user message
  lands (`gturn_prompt_landed`: a message tagged past the turn in force at submit, scanned back over the turn's
  tool-round messages; a tag check, so it holds at the history cap).
- **The composer kept a running command's line.** The window dispatched the composer's own buffer and cleared the
  composer after the command returned, which went unseen while a command froze the window. Since 0.52.0 the window
  repaints during the wait, so the line sat in the composer as if never sent, under its own `running` row.
  `gcmd_submit` copies the line, clears the composer and then runs it. The copy is required: the composer's draw
  NUL-terminates its buffer at the cleared length, which would empty the line mid-dispatch.
- **Touchpad scrolling ran four times ahead of the fingers.** Every axis delta got the wheel gain (a 15 px notch →
  60 px, three lines), so a two-finger scroll moved the feed 4 px per finger pixel (measured: −1 → 4, −10 → 40). The
  decoder reads `wl_pointer.axis_source`: a finger or continuous source scrolls 1:1 (as GTK, Qt and the browsers do),
  and a wheel notch keeps the gain. Hyprland sends the source *after* the axis in the frame (seen on the wire), and
  the protocol promises only that it arrives before `frame`. So a v5 seat's delta is held and pushed at `frame`. A
  seat below v5 (no frames) keeps the immediate notch push.
- **The agent suite's stray `hi` (pinned item).** 0.51.2 moved the `{"content":"hi"}` frame into the ring, but
  `_agent_sse_cb` then reached `feed_stream_tick`, which repainted twenty cursor-addressed rows to fd 1 because the
  throttle clock was never stamped. Stamped; the suite log carries no `ESC[1;1H` now.

**The owed live checks, all passed** (the roadmap's list):
- **Startup:** the greeting's `input history … (2 recalled)` row. `hello there` and `/quit` land in
  `~/.thoth_history` (0600) after `/quit`. A talking `session_start` hook's card sits under the greeting, and a
  silent hook draws none. `session_end`'s side effect lands after `/quit` and after the compositor's close.
- **Waits (0.52.0):** with `session_start = "sleep 20"`, the window maps at once with `running [hook session_start]
  (Esc stops it)`. Esc killed the hook in 0.06 s, the window stayed open, and the card read `interrupted - stopped
  before it finished`. During `/run … sleep 30`, the window followed a float and a resize to 820×560 and repainted,
  and Esc stopped it in 0.11 s with the partial output kept. The compositor's close during `/run sleep 31` ended the
  child and thoth in 0.12 s. Closed mid-stream, thoth exited in 0.35 s with the partial reply kept in the session
  store; a restart resumed it. Esc mid-stream kept the partial.
- **Pointer (0.49.0):** the cursor over the window is thoth's own 12×19 arrow with its hotspot on the pointer. A click
  on a conversation row, on its title or its `N msg` line, switches to that conversation. A click on a tree row
  selects it and a second click @mentions it into the composer. Scroll: the numbers above.
- **The thinking fold across a restart (0.48.0):** streamed live, toggled with Ctrl+R, back after a restart and
  toggling there.
- **`rainbow` on the window:** prose runs a diagonal gradient; a semantic green span (`hoosh: reachable`) keeps its
  colour; code blocks and tables keep theirs. Inline code and headings take the gradient by design (`_md_role_color`).
- **HiDPI:** the roadmap said the arrow is "small on a HiDPI output, like the window itself". At output scale 2,
  Hyprland upscales the scale-1 buffer instead, so the window and its arrow come out soft, not small. The claim is
  corrected (the registry's degradation line).

Tests (+82): `test_gui_buffer_busy` (wire bytes through the real parser: the attached buffer's release clears the
wait after a resize replaced it, a stray release does not, a `delete_id` for it ends the wait, another object's does
not, and a `delete_id` declaring no argument is not read past its end); `test_gui_clip_stack` (nested push/pop and
intersection on a raster, the depth cap, an unbalanced pop, and the live bug rebuilt: a card in the flow and the feed
scrolled up leave nothing below the viewport); `test_gcmd_conversations` (a card is drawn only in its conversation and
at its point; an empty conversation keeps the greeting; a `/reset` re-anchors older cards; 10 evicted messages leave a
card at the top, not ten rows down); `test_gcmd_submit` (the composer is empty while the command runs, and the command
keeps its whole line after a mid-run repaint touched the composer's buffer); `test_gturn_prompt_landed`; the pointer
test's source frames (Hyprland's order and source-first, an unnamed source, wheel, continuous, a frame with no axis, a
pre-v5 seat, 1:1 through the pump); the modal's word rows (`aaaa bbbb cccc` at 7, the width on a space, an over-wide
token, the row count, and the real authorization question in a narrow window ending every row at a word boundary);
the posed authorization question in `test_confirm_modal_grant`; the unpainted `hi` frame. Proven by breaking, eighteen
ways, all caught: the one-level clip restored; the reason-first question with its newline; every card drawn in every
conversation; the shrink clamp dropped; the anchor as a bare length; the echo drawn for the whole turn; the landed
check without its turn-tag guard; the composer cleared after the command; the command run from the composer's own
buffer; the throttle clock unstamped; the release matched against the current buffer only; the `delete_id` path
dropped; its size check dropped; the axis pushed at the axis instead of the frame; every delta scaled as a notch; the
frame keeping its source; the question broken at the width; its rows counted by the width.

## [0.52.0] - 2026-09-16

**A running command belongs to the surface: the window stays live, and Esc stops it.** The seventh feature arc under
the batch discipline (F7, first in the roadmap's recommended order — thoth-owned, no gate). `src/exec.cyr`'s wait
loop is the one place a running command hands the main thread back, and through 0.51 it ticked the TUI spinner and
nothing else. For the length of a model's `shell` call, a `pre_tool` / `post_tool` / `session_start` hook, a
`[verify]` check or a `/run`, the window serviced no Wayland event — no repaint, Esc ignored, the compositor's close
ignored, a hung hook freezing it until `[hooks].timeout_ms` — and on neither surface could Esc stop the command.
Suite **676 + 1959 + 1029 + 823 + 190 + 5** (+73). Linux / aarch64 / AGNOS build with 0.51.3's warning sets; the
Windows lane at its known-gap skip; macOS built and its native suite green (822 + 1937 + 1026 + 190 + 670); the
AGNOS runtime re-run (`thoth 0.52.0` in ring 3).

- **The wait is a surface-owned poll.** `exec_wait_tick_set` becomes `exec_wait_poll_set`, and each front end binds
  its own: main.cyr the TUI's `tui_wait_poll` (the spinner, plus an Esc drain wherever the poll mode is armed), and
  `thoth gui` the window's `_gwait_poll` (the Wayland pump: repaint, resize, Esc, close). The poll returns the
  surface's **stop generation** — `intr_seq`, new, a count of every interrupt raise that is never reset. The loop
  reads it as the child starts; when it moves, the loop kills the child's process group exactly as the deadline
  does, keeps the partial output and reports **-4**, never a timeout. It takes one more `waitpid` first, so a child
  that exited on its own in the tick the stop arrived keeps its real exit code (a `pre_tool` hook that had already
  answered keeps its verdict). The deadline is now measured in **wall time**: it used to count the 100 ms sleeps,
  which was close enough while the tick only drew a spinner glyph. The window's pump now rasters a frame inside the
  tick, so on a large window a 30 s `[shell].timeout_ms` could have run for a minute.
- **An edge, not the turn's flag.** `_intr_flag` stays up from an Esc until the next turn resets it. Read as a level,
  it would kill a later `/run` the moment it started. Only a stop asked for while the command runs cancels it.
- **Every caller names the stop.** The model's `shell` result ends `(interrupted by the operator - killed; partial
  output above)`, and the call is not `ok` (the round card, `--events`, `/audit`, log verdict `interrupted`). A
  `pre_tool` hook the operator stopped gave no verdict, so it **denies**, like a timeout: `BLOCKED <tool> (the hook
  was interrupted before it answered — degrading closed)`, log reason `interrupted`. Any hook prints `[hook <event>]
  interrupted`. `[verify]` folds `INTERRUPTED (… the change is UNVERIFIED)` into the tool result, and `/state` reads
  `last interrupted` (not `FAILED`). `/run` prints the output so far, then `interrupted — stopped by the operator`.
- **The TUI.** Esc stops a running command in a turn's tool phase (the poll mode `agent_turn` already arms) and a
  `/run` (bracketed by the same poll mode after its gate: the TUI runs commands in cooked mode, where a lone Esc is
  unreadable). The session hooks, the line REPL and one-shot arm nothing, so their generation never moves and their
  output is byte-identical.
- **The window.** The pump runs through whole commands: it repaints, adopts a new size as the idle loop does, drops
  pointer events and drains keys (Esc stops; anything else is dropped, as mid-turn). The compositor's close, read and
  dropped mid-turn since 0.34.3, now requests the window's end and raises the interrupt. A stream stops at its next
  frame, a tool round before its next call, a command at its next tick, and an open question modal cancels. The
  loop closes once control returns; while it is closing, any later wait is stopped at its first tick. A command or
  startup hook waiting on a child draws a `running <line>  (Esc stops it)` row under the cards. `session_start` now
  fires after the first frame, so the window maps at once and a slow hook shows as running. It used to fire before
  the map because a slow hook in a mapped window froze it and ignored close for the hook's whole run; the pump
  removes that reason. `/run` under the card bracket no longer flips the launching terminal's mode (`intr_arm` is a
  no-op for a front end that registered its own poll).

Still not stoppable: a Windows capture (one blocking wait inside `lib/process_win.cyr`, with no return between
checks; the lane is closed anyway), line mode's streaming `/run` (the child owns the terminal; unchanged) and a
blocking network call (`daimon_invoke`, a non-streaming round). The pump runs only where a wait loop hands control
back.

Tests (+73): `test_wait_poll` (agent) — an unmoving generation changes nothing and is read before the first tick; a
moved one stops `printf pre; sleep 5` at the tick (-4, not the deadline flag, the partial `pre` kept) and kills a
backgrounded grandchild with the group; a child finishing inside the stop's tick reports its own exit 7; a poll that
spends 250 ms a tick still times a 500 ms deadline out in wall time; `tui_wait_poll` ignores a stop raised before the
command (the edge) and stops one raised during it (through `intr_check`); a stopped `pre_tool` hook denies, is counted
as blocked and fired, and says `interrupted` (never `timed out`); a stopped `session_start` says so; the `shell`
tool's stopped call is not `ok`, keeps its partial output and names the stop in both result forms; `[verify]` reads
`INTERRUPTED` / `UNVERIFIED`, never `FAILED`, and records 2; `/run` shows its partial output, names the stop and
releases the poll mode. `test_gcmd_running` (gui) — the close request raises the interrupt and moves the generation,
which `intr_reset` never rewinds; both brackets mark the line running only for their runner's duration; the head is
label-sanitised; the row draws under the conversation and under the greeting, measures the same as it draws, keeps the
stop hint in a narrow column and is gone when the command returns. Proven by breaking, sixteen ways — fifteen caught:
the stop check ignored, the extra look removed (kill at once), a level compare instead of the edge, the baseline not
read before the first tick, the sleep-counted deadline restored, `tui_wait_poll` without `intr_check`, the hook's `-4`
arm and its BLOCKED wording each dropped, the stopped `shell` call left `ok`, `[verify]`'s and `/run`'s `-4` arms
dropped, the running mark and the greeting's row removed, the close request not raising the interrupt, the running
head unsanitised. One break passes: `/run`'s `intr_disarm` removed, because the suite has no tty, so the poll mode
never engages there. Live, the TUI in a pty against a stub gateway: Esc stopped a model's `sleep 37` in 0.16 s
(`interrupted by the operator`, the turn `— interrupted`), a `pre_tool` hook's `sleep 39` in 0.16 s (BLOCKED, the tool
never ran) and a `/run sleep 38` in 0.09 s. A `/run` right after the interrupted turn ran to `exit 0`. The same driver
against 0.51.3: `sleep 37` outlived the Esc for the whole 15 s window. One-shot's stdout is byte-identical to 0.51.3's
for the same tool-calling turn. The window's half needs a compositor and is owed to the operator's eyes (the roadmap
names the checks).

## [0.51.3] - 2026-09-14

**Repair batch 5 — the cyrius 6.6.4 re-vendor.** Held out of 0.51.2 because it rewrites `lib/`: the pin moves
`6.6.3` → `6.6.4` and the two operator-state stores gain a portable `O_NOFOLLOW`. Suite
**647 + 1959 + 985 + 823 + 190 + 5** (+15). Linux / aarch64 / AGNOS build; macOS built and tested natively at
the new pin; the AGNOS runtime re-run in ring 3; the Windows lane at its known-gap skip.

- **`[history].file` and the tool-pin store are opened with `O_NOFOLLOW`.** cyrius 6.6.4 adds a portable
  `O_NOFOLLOW` (`var O_NOFOLLOW = 131072` in `lib/io.cyr`, bridged to `AO_NOFOLLOW` on AGNOS, `AO_EXCL` for the
  temp's exclusive create) — the bit the floor lacked when both stores' symlink residuals were written. The
  input-history opens (load, the non-destructive writability probe, the rewrite) now take it, so a `[history].file`
  whose final component is a symlink is refused: recall stays in-memory, announced, never followed into an
  arbitrary file (a cloned repo could ship the link). The tool-pin store's read takes it too, closing the
  `is_symlink`-then-`file_open` window ADR-0022 named as a residual — even if the pre-check were bypassed, the
  open refuses the link.
- **`[deps].stdlib` declares `sys`.** sigil 3.12.18 (in 6.6.4) gained an `agnosys_uname` → `sys_uname` call, so
  the vendored sigil bundle needs `lib/sys.cyr` declared; it is dead-path in thoth (nothing reachable calls it)
  but an undefined-fn warning otherwise. Declared before sigil, like every module it builds on.
- **The aarch64 lane is cleaner.** `6.6.4` fixed two raw `syscall 5` sites in `lib/dynlib.cyr` / `lib/fdlopen.cyr`,
  so the aarch64 warning set loses those two lines — a strict improvement, no new warning on any lane.
- **Re-verified end to end** (a pin bump is not trusted until every lane is): x86_64 / aarch64 / AGNOS build with
  the warning set unchanged (x86, AGNOS) or reduced (aarch64); macOS built and its native suite green at the new
  pin; the AGNOS runtime proof re-run under QEMU (`thoth 0.51.3` in ring 3, exit 0); the Windows lane skips on
  its known stdlib gap.

`chmod` / `fchmod` for tightening a pre-existing looser store stay waiting on the floor (`sys_chmod` is a return-0
stub on Windows and AGNOS) — never assert a mode thoth cannot enforce.

Tests (+15): `test_inhist_persist` (core) — a symlinked `[history].file` is refused (`O_NOFOLLOW`), persistence
stays off as a readable fact, a save never reaches the link's target, the link stays a link (broken: drop
`O_NOFOLLOW` from the probe open → the link is followed); `test_toolpin_store_symlink` (core) — `_tps_read` of a
symlinked store returns absent on its own, not only via the `is_symlink` pre-check. Live: the AGNOS run above; the
full suite and the warning-parity diff on every target.

## [0.51.2] - 2026-09-14

**Repair batch 4.** Nine thoth-owned repairs from the pinned batch, each provable by a test or by breaking it;
the tenth (the cyrius 6.6.4 re-vendor) is held for 0.51.3 to keep this a pure-source patch. Suite
**647 + 1952 + 985 + 823 + 190 + 5** (+35). Linux / aarch64 / AGNOS build with 0.45.6's warning set; the Windows
lane at its known-gap skip; macOS built and tested natively at the 6.6.3 pin; **the AGNOS runtime proof re-run**
(below).

- **The tool-pin store's 2 MiB is not paid by a run that has no store.** `_tps_bufs` allocated the two 1 MiB
  read/rewrite buffers at the bind (`_tps_host_set` reached it just to canonicalise the host key), so a
  session-scoped run — no `~/.thoth`, `[toolpin].durable = false`, a rejected store — carried 2 MiB of
  never-freed heap for a file it never touched. The host key splits out (`_tps_host_buf`); the file buffers wait
  for the first read or flush.
- **The agent suite no longer prints a stray `hi`.** `_agent_sse_cb` paints a content delta to the reply sink;
  a test fed it a real `{"content":"hi"}` frame on fd 1 with no newline, so `hi` rode in front of the next
  group's header in every suite log. The frame now goes through the ring sink, as a streamed turn does.
- **`/state` gains a `history` row.** It named `resume`, `log`, `pins` and `map` but not the composer-history
  store on any surface. One row from the bind's own facts: the bound path cleaned + the recalled count and the
  size, red when the bind failed, omitted when `[history].file` is unset (the byte-identical floor).
- **Five wrong user-visible strings.** `/reload`'s "now active" line now names the per-use keys it omitted
  (`[budget]` / `[guard]` / `[redact]` / `[edit]` / `[ask]` / `[verify]` + `[hooks]` values) and moves `[ui]
  tier/theme` to the restart line (they are bound once at startup); `/help`'s `/quit` says "Ctrl-X in the TUI,
  Ctrl-D at the line REPL" (Ctrl-D is not bound in the TUI); `thoth --help` lists `thoth gui`; the TUI's slash
  palette is rebuilt from `classify_input`'s canonical names (it had drifted 28 behind — a loop now proves every
  palette entry classifies to a real command and the palette reaches every command id, so the next command must
  be added to both); `/seams`' t-ron line names the four model-tool verbs and its memory-off line no longer says
  "mneme not yet Cyrius-ported" (consumed via daimon since 0.32.0).
- **`/remember`'s append path takes the 0.39.0 symlink walk.** The read jail refuses a symlinked component; the
  WRITE side did not, so a link planted at `.thoth/memory` or `MEMORY.md` (a cloned repo can ship one) would
  carry a `/remember`, a `/bookmark` or the model's `memory_write` into an arbitrary file. Refused now (`-4`),
  never followed — on all three callers.
- **`docs/examples/.gitkeep` removed.** Redundant beside the tracked `README.md`, and one of sit's two
  git-status false-positive classes (a zero-byte tracked file), so `/git` on a clean tree reads one fewer
  phantom change (15, not 16).
- **Per-tool trust: `/tools trust <name>`.** ADR-0022 named it a natural later patch. `/tools trust` drops every
  pin for the host; `/tools trust <name>` drops one — from the table and the store, the other pins keeping their
  history — and the next probe re-pins that tool at first sight. Same authority shape (WARN log, no gate,
  alias-refused: an alias to `/tools trust <name>` is refused whole like the bare form). The flush that rewrites
  the store must not union the file's copy of the dropped row back (`_tps_skip_name`).
- **An `--events` kind for `tool_pinned` / `tool_withheld`.** The 0.42.0 NDJSON stream carried turn / tool /
  response / error; a tool's pin state at the advertisement — a first sight, or a withheld line marking whether
  the definition changed between runs — is now on the machine channel too, not only on stderr. Byte-identical
  when `--events` is off.
- **The AGNOS runtime proof re-run — the first since 0.44.3.** `AGNOS_REPO=~/Repos/agnos scripts/agnos-run.sh`
  rebuilt the local kernel with `BASESTACK_SELFTEST`, booted it under QEMU (KVM), and the 5,927,776-byte ELF
  loaded off ext2, ran in ring 3, printed `thoth 0.51.1` and exited 0 with no fault (verified non-vacuous — a
  wrong expect-string FAILs). The Targets row and gate 1 are stamped; the docs said "re-run at every release"
  and had not since 0.44.3 (the local kernel lacked the hook, and `agnos-run.sh` refused rather than pretend).

Held for **repair batch 5 → 0.51.3** (it rewrites `lib/`): the cyrius 6.6.3 → 6.6.4 re-vendor, which brings a
portable `O_NOFOLLOW` (and `AO_EXCL` on AGNOS) to the input-history and tool-pin-store opens — closing the
`is_symlink`-then-`file_open` window each has today.

Tests (+35): `test_toolpin_store` (core) — the store-less bind allocates no file buffer; per-tool trust drops one
pin from the table and the store without the union bringing it back, the others kept, the next probe re-pinning
it (broken: the skip-name not honoured → the row returns). `test_state_history_row` (core) — off / bound with
the counts / a failed bind red, the path cleaned. `test_help_strings` (core) — `/help`'s `/quit`, `/reload`'s
two lists through the walk-dir seam, `thoth --help` naming `thoth gui` on captured fd 1. `test_memory_append_symlink`
(core) — a symlinked memory dir and a symlinked index each refused (`-4`), nothing written through either, the
real dir still writable (broken: the walk removed → the write follows the link). The TUI palette drift loops
(broken two ways: a stale name, a dropped entry). `test_events` (agent) — the two new kinds no-op when off, and
with `--events` on and fd 1 captured, a first sight emits one `tool_pinned` line and an in-session swap one
`tool_withheld` (`between_runs:false`), each newline-framed, the human notice on stderr. `/seams` prose
(core, both surfaces). Live: the AGNOS run above.

## [0.51.1] - 2026-09-14

**The doc sweep, and one repair it found.** A full documentation sweep at 0.51.0 — the first since 0.43.2: five
readers verified every doc set against the tree with every stated measurement re-run, a planner re-cut the
roadmap forward-only, and a reconciler produced one edit list (~110 findings). The one code change is the
repair the sweep surfaced. Suite **647 + 1921 + 980 + 824 + 190 + 5** (+3). Linux / aarch64 / AGNOS build with
0.45.6's warning set; the Windows lane at its known-gap skip; macOS built and tested natively at the 6.6.3 pin.

- **The pin store inside the jail (security).** `_project_sensitive` — the rule that keeps the model's jailed
  tools off thoth's own state files — named four operator-configured paths (`[tron].policy`, `[session].file`,
  `[history].file`, `[log].file`) and not the fifth 0.51.0 added: `[toolpin].file`. The default
  `~/.thoth/toolpins` was covered by the `.thoth` component rule; a custom store inside the project was readable
  and, with `[edit].enabled`, rewritable — a swapped definition re-baselined through thoth's own `edit`, which
  the store's digest cannot catch (the model's `edit` runs as the operator). The config example's "these four
  paths" matched the code exactly, which is how a doc reader found a code gap. Closed: the pin store is the
  fifth path the jail refuses (ADR-0022 addendum; the example says five).
- **The roadmap is forward-only again.** F1–F6's "shipped as" bullets, the three "shipped as" batch sections,
  gate 1's ✓ story and gate 3's closed-half narration moved to the CHANGELOG where they always belonged; the
  file now carries: three open gates (gate 1 closed, its re-run OWED — the local AGNOS kernel lacks
  `BASESTACK_SELFTEST`, so `agnos-run.sh` has refused since 0.44.3 rather than pretend, and the docs said "re-run
  at every release"), **repair batch 4 → 0.51.2** (ten ordered items: the store's 2 MiB on a store-less run, the
  agent suite's stray `hi`, a `/state` input-history row, five wrong user-visible strings the readers found
  (`/reload`'s now-active list, `/help`'s `/quit` line, `--help` without `thoth gui`, the TUI slash palette 28
  names behind `classify_input`, `/seams`' mneme string), `/remember`'s append path without the symlink walk,
  `docs/examples/.gitkeep`, per-tool trust, an `--events` withheld/pinned kind, the AGNOS runtime re-run, and
  last the cyrius 6.6.3 → 6.6.4 re-vendor that brings `O_NOFOLLOW` to the history and toolpin opens), the waiting
  table re-checked against every sibling (cyrius is 6.6.4 upstream — `O_NOFOLLOW`/`AO_EXCL` closed there; hoosh's
  multimodal gap added as F10's prerequisite; daimon pin-once), **candidates F7–F14 in a recommended order with
  their gates** (the compositor pumped during hook/shell waits first — thoth-owned, met daily; then the AGNOS
  window backend, untrusted reads through the subagent context, image input behind hoosh, git writes through
  sit, kavach sandboxing behind its owner's decision, ACP server mode, OTLP export; "measure the map's effect"
  as a session's task), and a registry cut to open items each naming where it is scheduled.
- **What the readers fixed** (the ledger has the per-file list): CONTRIBUTING stamped 0.44.0 with a 0.43.x
  feature list; README's "re-measured at 0.45.2" and its Windows "IOCP/epoll" story (a raw `--win` at 6.6.3
  surfaces only `SYS_SOCKET`/`SYS_CONNECT` + three vendored names — the doc had matched neither reader's
  measurement); "win is the open lane — see ADR-0008" (it gates closed; the matrix is `state.md`'s); CLAUDE.md
  and CONTRIBUTING's `lib/` rule ("dep symlinks" — there are none; it is the synced stdlib snapshot); the guide's
  three suites (five), `/grants` as read roots (it is authorization grants), `/quit` "or Ctrl-D" (not bound in
  the TUI), a `config.cyr` row contradicting its own two-layer intro, `search` missing from the default-on
  tools, "Adding a command" naming `dispatch` (the table is `_dispatch_d`, and the palette must follow); the
  examples' "then `~/.thoth`" fallback (two merged layers) and a sample log line without `map_bytes`;
  `state.md`'s Targets row three minors stale beside a current §Tests, `+ 5` counted as assertions (the five suite
  binaries), ten vendored bundles (eleven — agnosai-guard), `CYRIUS_STATS` re-measured (`string_data` at 44.5 % is
  the tightest meter now; the include graph 8.92 MB / 37 % of 24 MB), the hoosh ≥ 2.5.5 and daimon ≥ 2.1.0
  qualifiers, the four resources/prompts routes, a duplicated paragraph, `/run` not riding `process_agnos`, sit's
  phantom count (16, not 14), the AGNOS runtime not re-run since 0.44.3 (said, not hidden), a §Posture
  security-floor paragraph and the full gate list, §Surface's missing `search`/`delegate`/`ask_user`/`mcpres`/
  `toolpin`/`gask`/`mpick`/the pointer; ADR-0015/0017's "a symlink inside the project is followed" (closed
  0.39.0), ADR-0021's "on macOS every local authority key is suppressed" (closed 0.44.5), ADR-0019's "the double
  read stays" (narrowed 0.45.5), ADR-0012's dead line numbers and its write-residual sentence, the index rows for
  0016/0019 (supersession) and 0014 (Windows since 0.20.2), dated addenda on ADR-0009 (what shipped under it:
  the `ROLE_*` API, no mihi/bnrmr, the tier on `/state`) and ADR-0014 (three residuals closed), ADR-0022's
  numbers (8192 rows, 1 MiB, the 128 → 1024 table, the ten states); the architecture notes' "a new tool →
  daimon" (thoth's nine local-hands tools are its own), the t-ron row's `thoth_delegate`, the sit row's `.sit/`;
  the gap review's bote 3.3.7 (3.3.9), the "60 % of 8 MB" argument (retracted at 0.44.5), five inlets (six + the
  map's names), Q2 answered by ADR-0022 — and its `.html` twin re-synced from a 0.43.2 stamp; the config
  example's "128 tools", "hoosh 2.6.4", the serial list without `ask_user`, "all three" inlets, two reserved
  verbs (six), an orphaned `[log].level` line, "read once", "until mneme's port ships", the capture temp's
  `O_EXCL`, the alias refusal, host canonicalisation.
- **`docs/doc-health.md` rewritten as a full sweep** — the fourteen "Touched at" notes it had accumulated over
  0.43.2 tables (lesson 3 again) replaced by one sweep record; every row re-stamped from a reader's verdict;
  rows added for the files that had none (`LICENSE`, `cyrius.cyml`, the config example, `.gitignore`, the
  workflows, the design assets, `scripts/`, `docs/audit/`, ADR-0022); a seventh step in the refresh procedure.
- **Open for the maintainer:** the three genesis-repo standards links (CLAUDE.md, CONTRIBUTING.md, the audit)
  return 404 on the public remote — the files are untracked in the local clone; push or repoint.

Tests (+3): the jail refuses a configured `[toolpin].file` on `read_file` and `edit` (agent). Broken to prove it:
the fifth check removed → the store readable. Verified as before: the full suite, three-target warning parity,
the PE lane's known-gap skip, macOS natively on ecb.

## [0.51.0] - 2026-09-14

**Tool pins are durable.** The sixth feature arc under the batch discipline (F6, ADR-0022; the maintainer's
decision at 0.50.1 — gap 3 of the gap review). 0.42.0's rug-pull defence pinned every MCP tool definition on
first sight and withheld one that changed — but the pins died with the process, so a definition swapped while
thoth was not running was accepted as first sight. Now the pins persist across runs in a store thoth writes and
defends as far as a keyless process honestly can, and a swap between runs is withheld like an in-session one.
Suite **647 + 1921 + 977 + 824 + 190 + 5** (+244). Linux / aarch64 / AGNOS build with 0.45.6's warning set; the
Windows lane at its known-gap skip; macOS built and tested natively at the 6.6.3 pin.

- **The store.** `[toolpin].file` (an authority key — global-only, `~/` expands) or, unset, `~/.thoth/toolpins`
  when the operator already has a `~/.thoth` (thoth creates no directory); with neither, pins are session-scoped
  and every surface says so. On by default because the 0.42.0 defence is on by default — a between-runs half that
  had to be switched on would be a weaker floor than the in-session half it extends; `[toolpin].durable = false`
  opts the store off. A text file: `THOTH-TOOLPIN-1`, one `host \t name \t sha256 \t epoch` row per pin, a
  `DIGEST` line over every byte before it. A pin is **host + name** — `[daimon].url` at pin time is the identity
  daimon exposes (no server id travels on the wire), so the same name on another daimon is another tool, never
  "CHANGED"; `/reload` rebinds the namespace when the url moves and the other host's rows ride along untouched.
  The hash is 0.42.0's: SHA-256 over `name \0 description \0 inputSchema`, the schema bayan's compact
  re-serialisation in wire key order (whitespace and escapes canonical; key order not — a reordering server
  reads as changed, which withholds, never allows; recorded).
- **What it defends, said plainly.** thoth has no secret, so the store carries a whole-file SHA-256 and claims
  exactly what that buys (a per-line HMAC would be a per-line SHA-256 wearing a costume). It closes the CVE shape
  between runs — the MCP server or daimon swapping a definition while thoth is down; neither touches the file.
  The digest catches corruption, a torn write, a foreign writer, a stale format, a truncation — any of which
  REJECTS the whole file (a per-line skip would be first sight through the back door), leaves it untouched as
  evidence, and makes the run session-scoped, announced on every surface; only `/tools trust` rewrites a rejected
  store. It does not catch a user or process with the operator's uid editing, replacing or deleting the store
  (a deleted store is a first sight next run; the greeting reads `new` where it read `N pinned`). What holds
  against that uid's neighbours: 0600 on **every** write — a temp created exclusively at 0600, `fsync`'d, renamed
  over the path, so the inode is always thoth's own and a pre-existing looser file is 0600 after the first flush
  (neither the session nor the history store can say that); a symlink at the path refused before anything is
  read or written (a link planted after the bind is refused at the flush — persistence stops, the link is never
  followed nor replaced); a file the load buffer cannot hold never written back — not even by `/tools trust`;
  ADR-0021 (a cloned repo cannot point thoth at a store of pre-approved pins). The mode claim holds on POSIX:
  AGNOS's open carries no create mode (the floor row) and Windows's is an ACL hint.
- **Semantics.** A first run pins silently at the first probe and creates the file. Later runs compare: a changed
  definition is withheld from the advertisement, refused at dispatch, and announced as `CHANGED since it was
  pinned on <date> (a previous run)` — the operator can tell a between-runs swap from an in-session one (which
  keeps its `since this session pinned it`). A tool absent from the registry KEEPS its pin (a vanish-and-return
  with a new definition is precisely the swap). A flush re-reads and re-verifies the file, keeps other hosts'
  rows verbatim, unions same-host rows another session pinned since this one loaded (a pin is never downgraded —
  except under `/tools trust`), and refuses to write over a file that turned bad underneath, or to write one the
  reader would reject (the writer stops at the same row cap): persistence stops — state 9, the path kept so
  `/state` and `/tools` can name it after the once-notice is acked — and the pins still guard the session. The
  bind verifies the WHOLE file before applying a row (the review found the first cut applying rows as it
  verified them: a file rejected on its 1025th row had loaded its first rows as a previous run's pins); an
  unreadable-but-present store is told apart from an absent one by `stat`, not by an open that fails for both
  (the first cut would have called it `new` and renamed over it). Pins are keyed by the CANONICAL host
  (lower-cased, trailing slash dropped), and a repo whose local config sets `[daimon].url` is named on the
  greeting and `/state` as its own pin namespace — its tools are that daimon's, never a fresh first sight of the
  operator's tool names. The table holds 1024 pins (it was 128): a store's rows are only ever added, and they
  must not crowd a live registry out of its slots. An epoch past the year 9999 is a crafted row (rejected; the
  date walk would spin on it). The two probe sites flush (the agent's advertisement
  build and the delegated child's); `/tools trust` rewrites at once, this host's rows gone, and — an authority act
  with no gate, a typed command being the operator's own hand — logs at WARN with the host and count, and says
  whether the store was actually rewritten (a symlink or an over-cap store: `NOT rewritten`, with the reason).
  An [alias] — a repo-settable preference — may not expand to `/tools trust` or `/allow`: refused whole, the
  0.45.0 shape (a line reached through expansion was not typed by the operator). ONE bind
  in `main.cyr` before the mode dispatch, so the REPL, the TUI, the window and ONE-SHOT all carry a previous run's
  pins: an unattended scripted run is exactly where a between-runs swap pays most.
- **`[toolpin]` is an authority table.** `enabled` moves to the global-only reading with `file` and `durable`: a
  cloned repo's `.thoth/config.cyml` could set `enabled = false` and switch the rug-pull defence off, and `/reload`
  applied it live — the class ADR-0021 forbids. A local attempt is named as suppressed like every authority key
  (a local value agreeing with the global's is not reported). A behaviour change for any repo-local
  `enabled = false`: it no longer works, and says so.
- **Every surface.** The greeting box's stores group gains a third row — `tool pins ~/.thoth/toolpins (8 pinned
  for this host, 2 other)` / `(new — written at the first probe)` / red `REJECTED` · `is a symlink` · `cannot
  open` · `larger than thoth can load`, each `— session-scoped this run` / `tool pins session-scoped — no ~/.thoth
  to keep them in (set [toolpin].file)`; silent only when the operator turned pinning or the store off. The REPL
  banner carries the same line. `/state` gains a `pins` row (always — the defence is default-on, so its absence is
  a fact) with this host's count and the others, or the reason, plus `· N withheld this session` in red.
  `/tools` names the store on a header line and marks each tool `pinned` or `WITHHELD` as of the last probe
  (the listing is its own GET; the compare runs at the advertisement), with a `/tools trust accepts…` footer.
  The window stands a red notice for a failed store write and, while the greeting is hidden, for a store refused
  at startup; the REPL/TUI announce the write failure once and ack. One-shot prints one stderr line before the
  turn for a REFUSED store (rejected / symlink / unreadable / too large) and one after it for a write that
  failed during the turn; a no-store run (no `~/.thoth`) is silent there — the greeting, `/state` and `/tools`
  carry that fact on the interactive surfaces. Log events: `toolpin_store` (bind state, written, write_failed, host_rebind,
  rewritten_after_reject), `toolpin` gains `pinned_first_sight` (only while a store is bound — the unbound path's
  log stays byte-identical) and a `pinned_at` on the withheld event. `/reload` lists the tool-pin host rebind
  under "now active" and `[toolpin]` under global-only.
- **A false claim corrected.** toolpin.cyr, the example config and the gap review said the pins caught a swap
  "across `/reprobe`" — `/reprobe` re-probes hoosh, never the tools (only `/reload`, `/tools trust`, a delegation
  or the first turn re-run the compare). They say `/reload` now.

Decided against, recorded in ADR-0022: a keyed MAC or a signed store (no secret exists); opt-in like
`[session].file`; a per-line skip; dropping the pin of an absent tool; a confirm modal or a t-ron verb for
`/tools trust`; canonicalising schema keys before hashing (a patch candidate if a real server reorders them);
per-tool trust (a natural later patch); an `--events` kind. **The spine's eventual home:** daimon 2.1.3 keeps its
registry in memory, takes `POST /v1/mcp/tools` without auth, overwrites on the same name and exposes no per-tool
hash or identity; the end state is daimon pinning once for every consumer (a persisted registry, a
`definition_sha256` + `pinned_at` per manifest element, an audit event on change, a per-consumer trust verb
through t-ron) — recorded in the waiting table; thoth's store is the client-side floor until then. Residuals:
two sessions trusting the same host at once are last-writer-wins on that host's rows; the PE lane's `is_symlink`
is a no-op (the lane is closed anyway); AGNOS drops `O_EXCL` on the temp's create and syncs the whole fs for
`fsync`.

Tests (+244): `test_toolpin_store` (core) — a first run creates the store (magic, rows host-first, the digest
trailer, writable by its owner), a second run loads it (`from_store`, the epoch), an unchanged definition quiet,
a between-runs swap withheld with the dated wording, an in-session swap with the other, an absent tool's row
kept across a flush, `/tools trust` dropping this host's rows and rewriting at once, a third run clean;
`test_toolpin_store_tamper` (core) — one flipped hex digit rejects the whole file (nothing loaded, the run
session-scoped, a flush a no-op, the file byte-identical), `/tools trust` rewriting it fresh, no digest line /
a wrong magic (its digest recomputed, so the magic check is what rejects) / a five-field row / an ESC in a name /
a malformed hash / an epoch past 9999 / one row past the lowered row cap each rejected with NOTHING landed in the
table, a good row followed by a bad one likewise (the whole file verified before a row is applied), the writer
refusing a file that would exceed the row cap (state 9, the file untouched and still loading), a file at the
lowered load cap (state 6, nothing written back — not by `/tools trust` either), a symlink planted after the bind
refused at flush (broke; the target byte-identical; the link still a link); `test_toolpin_store_symlink` (core) — a link that RESOLVES at the path: state 4, nothing read, no write even
under trust (which says it did not), the link still a link; `test_toolpin_store_hosts` (core) — host a's pin loaded, b's carried; b's same-named
definition a CHANGE for a; the rebind to b clears the withhold, loads b's, keeps a's row after b's flush; the
empty host; trust on b drops b's rows only; `test_toolpin_store_merge` (core) — another session's pin unioned
at flush; a file edited underneath refused (broke, the path kept, left as it was, later flushes no-ops, the
session still guarded); `test_toolpin_store_broke` (core) — an absent directory: new at bind, the first write
fails, state 9 with the path kept, later flushes no-ops, `/state`'s wording before AND after the once-ack (never
`no ~/.thoth` for a store that exists), the banner line; `test_toolpin_config` (core) — a repo's `enabled = false` /
`file` / `durable` each suppressed and named, a local agreeing with the global not reported, global
`durable = false` → state 8, the default resolver with and without `~/.thoth` (a HOME seam), the known keys;
`test_state_pins_row` (core) — the `/state` row cleaned with the counts, REJECTED, symlink, no-store, off, the
repo-local `[daimon].url` note; the `/tools` marks (the `  pinned` mark itself — the fixture is `t_ok`, not a
name that contains the word — `WITHHELD` counted, none); the banner line and its silence; the alias refusal
classifier (`/tools trust` and `/allow` refused, `/tools` and `/state` not); the agent suite — a store
pre-seeded with a previous run's hash withholds the swapped tool on this run's first advertisement (the notice
dated `2023-11-14`), the clean ones advertised, the first-sight pins flushed by the probe site, the withheld
tool's old pin kept, the delegated child's build flushing too; `test_greet` (tui) — the row for every state
with its exact text and role, the stores group of three (session, history, pins in that order, one open row),
the row cap, the path cleaned; `test_gui_reason_resume` (gui) — the row drawn, the standing write-failed
notice (measure == draw), the refused-store notice under the messages and silent on an empty conversation.
Proven by breaking, eleven ways: the digest check removed (the flipped byte loads), the symlink pre-check
removed, the union skipped, the flush's re-verify removed (the edited file overwritten), the from-store wording
removed, the child's flush removed, the window's notice removed, the RED role swapped, the bind's
verify-then-apply reverted (the good row lands), the writer's row cap removed, the over-cap store's trust
rewrite re-enabled; one more passes — the rebind's explicit withheld-clear removed — because `_tp_add` resets the
slot on load, so the invariant holds twice (left in as defence). Live, against a scratch daimon 2.1.3 (`serve 8097`, eight registered tools) and a dead hoosh url:
the first turn pinned all eight into `~/.thoth/toolpins` at 0600 with a digest that verified independently;
re-registering `echo_tool` with an injected description and starting a new thoth withheld it on the first turn
(`CHANGED since it was pinned on 2026-09-14 (a previous run)`), `/tools` marked it `WITHHELD` with the trust
footer, `/state` counted it, `/tools trust` rewrote the store; a flipped digit → `REJECTED` in the banner,
`/state` and one-shot's stderr; `ln -s` → `REFUSED — is a symlink`; `rm` → `new` (the honest residual, read as
such). macOS at the pin; the three-target warning set unchanged.

## [0.50.1] - 2026-09-14

**Repair batch 3 — the window finishes its startup.** `thoth gui` returns from `main.cyr` nine lines before the
bindings the REPL/TUI get, and 0.48.0 closed only the session store's half of that gap. This patch closes the rest
(the registry's one thoth-owned ⛔): the window binds `[history].file`, fires the operator's session hooks, refreshes
git after a turn, and stops writing terminal escapes to the launching tty. Repairs only, no new capability. Suite
**639 + 1731 + 963 + 792 + 190 + 5** (+109). Linux / aarch64 / AGNOS build with 0.45.6's warning set; the Windows
lane back to its known-gap state (0.50.0's probe had turned its tripwire red — below); macOS built and tested
natively at the 6.6.3 pin.

- **The window persists its input history.** `gui_run` called `inhist_init()` and nothing else — no
  `inhist_persist_init`, no `[history].size`, and `ghist_record` pushed a submit into the ring without ever saving
  it, so even a bound file would have stayed empty (the 0.30.15 CHANGELOG's "shares the ring (and its optional
  `[history].file`)" was never true for the file half). Now `ghist_bind` (ginput.cyr) binds the file and the size
  exactly as main.cyr / tui.cyr do, before `greet_build` so the greeting can say so, and `ghist_record` saves a
  STORED line (push → save-if-stored, the TUI's and REPL's order, then the window's own nav reset). A save that
  fails mid-session stands as a red notice in the window (`input history write failed - persistence disabled for
  this session`, the session store's 0.48.0 shape — no once-only line to ack there) — under the greeting block as
  well as in the flow, since a save can fail on a slash submit before any turn and `/clear` puts the greeting back
  (0.48.0's session notice stood only in the flow; it stands in both places now); a file that could not be bound
  is carried by the flow whenever the greeting is hidden.
- **The greeting box gains an `input history` row on BOTH surfaces** — `input history ~/.thoth_history (12
  recalled)` in the stores group under the session row (one open row above the group), or the red `input history
  cannot write ~/.thoth_history — not persisted (in-memory only)`; shown whenever the file is configured (bound is
  the fact worth stating, even at 0 recalled). The TUI's separate `input history: …` feed line under the box retired
  into it (the 0.48.0 session-row precedent; the line REPL's banner keeps its own line). `inhist_persist_init` keeps
  its outcome as facts a view-model can read after the fact (`inhist_persist_path` / `_recalled` /
  `_init_failed`), which is also what lets `/history` name the BOUND path — through `config_path_display` and the
  label sanitiser, where it used to echo the config's current value raw. `/state`'s resume and log rows printed
  their paths the same raw way; they read `~/…` and cleaned now. And the ring's ENTRIES are clean at the store
  (`inhist_push` runs the TEXT policy: ESC / C0 / DEL → `?`, newlines and tabs kept) — what `/history` prints,
  what Up-recall puts in the composer and what the file gets is the one clean copy, so a pasted ESC in a stdin
  line or a foreign-written history file never reaches a terminal. The greeting's path span clips on a glyph
  boundary (a 511-byte clip inside a multi-byte sequence left a severed lead byte).
- **The session hooks fire for the window.** A configured `[hooks].session_start` never ran for `thoth gui`
  (`pre_tool` / `post_tool` did, inside its turns — the lifecycle was half-wired), and `session_end` never ran at
  exit. `gui_run` now fires `session_start` after every seam is claimed and the stores are bound (where main.cyr
  fires it: after config, seams and the git probe; before any turn) and before the first frame, through
  `gcmd_capture` — the slash-card bracket for a zero-argument runner, sealing a card ONLY when something was
  printed, and sealing it as a STARTUP card: a silent hook (the common `notify-send`) records nothing; one that
  prints, exits non-zero, times out or could not run shows its report in a card headed `[hook session_start]`
  drawn UNDER the greeting block — the block keeps its place (a hook that announced a policy must not wipe the
  status / config / stores rows the block exists to show; the operator's own first command still takes the
  greeting's place, 0.46.0) — and nothing reaches fd 1. A slow hook delays the window's first map for its
  duration (parity with the TUI, where nothing appears until the hook returns). `session_end` fires after
  `gwl_win_close` under `OUT_NULL` — its stdout and a non-zero exit go unreported (the surface is gone; the
  REPL/TUI show the stdout on the terminal after teardown), "could not run" reaches stderr through `note_*`, and
  a timeout is named on stderr; `hooks_session_end` returns `_hook_run`'s outcome for that (main.cyr ignores it).
  The no-compositor return fires neither, as `session_start` never fired.
- **Git refreshes after a turn in the window.** The GUI re-probed only after a slash command; an agentic `edit` /
  `shell` left the strip's git field and the tree's badges stale until the next one. `_gpresent_submit` now
  probes after `gturn_end` as the TUI does after every line. The registry's `git_ensure_probed` wording named the
  wrong function for the right call: `gui_run`'s startup `git_probe()` is equivalent (nothing probes earlier on
  that path; the once-guard would be a no-op forever after it) — unchanged.
- **No terminal escape from the window.** `/model` typed in the window reached `term_title_set`, whose only gate
  was `PT_PLAIN`; at the window's `PT_DESKTOP` it wrote an OSC-0 title escape through `emit_raw` — blind to
  `out_mode` — to fd 1, the LAUNCHING terminal (or a launcher's log), contradicting gpresent.cyr's "writes no escape
  to fd 1". It returns at `PT_DESKTOP` now (the window's title is the compositor's). Two siblings of the same
  class, found by the review: `/copy` in the window wrote its OSC-52 clipboard escape (up to ~87 KiB of base64)
  to the launching terminal — it says the clipboard is the terminal TUI's now, as `/find` does for its modal;
  and `[ui].bell` rang the launching terminal's BEL after every window turn (`_ui_emit_bell` is a raw write the
  turn's `OUT_NULL` never saw) — silent at `PT_DESKTOP`.
- **`/reload` applies `[history].size`.** The key was re-parsed and then ignored, and named on neither the
  "now active" nor the "restart to change" list; it is re-applied to the next save and listed under "now active".
  And the 0.43.5 key checker had drifted behind it: every config that set `[history].size` (documented since 0.45.5)
  was told `unrecognised config key(s): history.size` on stderr, in the greeting box and on `/state` — found by
  the pty check of this patch's greeting row. Known now; the documented-key scan test carries it.
- **One wording for the mid-session write failure** on the terminal surfaces: the REPL's `history file: write
  failed — recording disabled` became the TUI's `input history: write failed — persistence disabled for this
  session`; the window's standing notice says the same in the flow's style (a hyphen, no colon).
- **The Windows lane's tripwire, tripped at 0.50.0.** `_pmap_is_dir`'s `O_NONBLOCK` (a raw `O_*` name — a
  portability claim) had no definition on the PE floor, so `scripts/build.sh win` reported `FAILED (not a known
  gap): UNEXPECTED undefined symbols: O_NONBLOCK` instead of its known-gap skip. The PE arm keeps `is_dir` (the map
  is absent there anyway — `project_map_refresh` clears it); the lane skips on its known gaps again.

Decided honestly, not changed: `term_title_set` and `print_banner` at startup stay skipped for the window (no
terminal to title, the greeting box is its banner); the TUI confirm bracket is already overridden there; no
exit-time saves (neither front end has them — saves are per-submit / per-turn, and an exit rewrite would mask the
failure the broke flag exists to surface). Recorded in the registry instead: the compositor is not pumped while a
hook or `shell` waits (Esc / close are ignored for the hook's duration — pre-existing for `pre_tool` /
`post_tool`, inherited by `session_start`); `gate_init` / `log_init` failure lines are discarded on the `thoth gui`
path (`main.cyr` runs one-shot dispatch under `OUT_NULL`; `/state` shows both); the TUI prints `session_start`'s
report to the primary screen before the alt screen goes up. Not changed: the REPL's banner line keeps its colon
(`input history: …`) — the banner's style, not the box's; `/state` has no input-history row on any surface.

Tests (+109): `test_inhist_persist` (core) — the bind's facts (recalled / failed / the bound path; cleared on
unbind); `test_gui_history` (gui) — `ghist_bind` binds file + size, a stored submit is saved and a fresh bind
recalls it trimmed to the size, an unwritable file leaves persistence off with the fact readable;
`test_greet` (tui) — the history row's text and roles, bound at 0 recalled, the stores group with the session row
(directly under it, one open row above), the red row naming the configured path with no recalled row beside it,
the path cleaned, a path under `$HOME` read as `~/…`, the clip on a glyph boundary (510 not 511 when the 511th
byte would sever a glyph; 511 when the glyph fits), the TUI leaf painting the row inside the box;
`test_gui_reason_resume` (gui) — the row drawn, the two standing notices (measure == draw), the flow silent on
an empty conversation; `test_gcmd` (gui) — `gcmd_capture` records nothing for a silent runner even over a dirty
ring, seals a runner's unterminated last line, counts a startup card, the greeting drawn WITH the hook's card
under it (deterministic y; the operator's card then takes the greeting's place; `/clear` forgets the startup
count), the two write-failure notices under the greeting; the agent suite's hook block — the session hooks pinned
for the first time (`session_start` reports through the current sink, prints nothing on a clean silent exit yet
ran, announces a non-zero exit; `session_end` returns the exit code, -2 on a timeout, 0 unconfigured);
`test_model_switch` (core) — fd 1 captured: nothing at `PT_DESKTOP` from the title or a turn's bell, the OSC-0
title at the rich tier (a host that cannot capture fd 1 says so), `/copy` in the window answers with words;
`test_history_cmd_path` (core) — `/history` names the bound path cleaned and `~/…`, not the config's, and the
ring cleans at the store (ESC → `?`, a tab and a newline kept); `test_state_paths_clean` (core) — `/state`'s
resume row names the bound store cleaned, not the config's; `test_reload` (core) — `cmd_reload` through a fixture
`.thoth/config.cyml` under the walk-dir seam re-applies `[history].size` and names it; the documented-key scan
gains `[history].size`. Proven by breaking, fifteen ways: no save on submit, no size applied, both window
notices removed, the printed-only guard removed, the ring not cleared before a capture, startup cards not
exempted (the greeting vanished), the notices not drawn under the greeting, the title gate removed (26 bytes on
fd 1), the bell gate removed (1 byte), the `/copy` gate removed, the raw config path in `/history` and in
`/state` (each first failed the WRONG way — a SIGSEGV on a null config value — until the test set the config's
value too), the reload's size ignored, the ring not cleaned, the glyph back-off removed. Review-pinned, not
test-pinned (gpresent.cyr is main-only): the three call sites in `gui_run` (`ghist_bind`, the two hook brackets)
and the post-turn `git_probe`; the TUI's hoist of the bind above `greet_build` (pty-checked: the row inside the
box, no feed line under it — the leaf test names this as pty-checked). Owed to the operator's eyes (no compositor
in the harness): `thoth gui` — the history row in the box, a submitted line in `~/.thoth_history` after `/quit`, a
`session_start` hook's card under the greeting and a silent one's absence, a `session_end` hook's side effect
after close.

## [0.50.0] - 2026-09-13

**A project map rides every turn's system prompt.** The fifth feature arc under the batch discipline (F5). The
agent knew WHERE it stood (0.44.1's workspace clause names the root) but not what the tree looked like — its
first act on a fresh task was a `list_dir` round, then another one level down. Now a small map of the launch root
travels with the prompt, so the round is spent on the task. Suite **587 + 1706 + 954 + 769 + 190 + 5** (+98).
Linux / aarch64 / AGNOS build with 0.45.6's warning set; macOS built and tested natively at the 6.6.3 pin.

### Added — the project-map hint (F5)

- **What it holds.** `project_map_build` (src/project.cyr): the top two levels of the launch root — every
  top-level entry, directories first in byte order and `/`-suffixed, each top-level directory with up to
  `PMAP_DIR_NAMES` (12) of its children and `+N more`; the directories `search` never walks (`_search_skip_dir`:
  `.git`, `build`, `node_modules`, `target`, …), dot-directories and symlinked directories are NAMED with
  `(not walked)` — the agent should know `target/` exists without three thousand lines of it, and the jail never
  follows a link out of the project, so neither does the map; thoth's own files (`_project_sensitive`: `.thoth`,
  the session / history / policy / log files) are not on it, as the tools refuse them. At most `PROJ_MAP_CAP`
  (2 KiB): a line goes on whole or not at all (never a cut inside a name or a multi-byte character), the walk
  stops the moment the cap bites, `... (map truncated at N bytes)` closes the map on its own line, and `/state`
  counts only what landed. A directory past the listing caps says `(more entries than the map lists - list_dir)`
  and one that cannot be opened `(could not be listed)` — each bound named for what it is; a ROOT in either
  state maps to a one-line notice, never silence. A name's control bytes read as `?` (a checked-in name with a
  newline must not forge a line of a system message). With `[hoosh].tools` off the header names no tool the
  model does not have. Alloc-free: `dir_list_into` into fixed caller-owned buffers, ONE reusable `Str` header
  for the stdlib calls, an index insertion sort, and a probe of its own — `_pmap_is_dir`, an `O_NONBLOCK` open
  + `getdents` — because `is_dir`'s plain open would block forever on a FIFO in the tree, every turn, before
  the request left. On thoth itself: 73 entries, ~1 KiB.
- **When.** `project_map_refresh()` runs at the three turn sites — `hoosh_send`, `agent_turn`, `cmd_dry` —
  once per turn and never mid-round, so a file the agent created is on the NEXT turn's map and a delegated
  child (`_sub_build_request`) reuses the parent's (a tool round must not rewrite what the request builders
  read — the subagent swap-set rule). Every agentic round re-sends it with the rest of the system prompt: the
  same bytes each round, which is what a provider's prefix cache wants.
- **Where.** The five request builders emit it through `_hoosh_emit_map` as a system message after the persona
  and the memory context, before the recap and the history — only when `project_map_current()` is set, which is
  0 until a turn site refreshed it: the suite's request goldens stay byte-identical, and `[project].map =
  false` leaves every request exactly as it was (ADR-0010). `/dry` shows the exact message.
- **Control and sight.** `[project].map = true|false` (default on) — a PREFERENCE under ADR-0021: a repo's local
  layer may turn it off; it names only what the jail already lets the model list; `/reload` lists it among the
  keys that take effect at the next turn. `/state` gains a `map` row on every session, agentic or not (off · on,
  none built yet · last build: N entries, N bytes, truncated · the root could not be listed), and the log's
  `turn_start` record a `map_bytes` beside `tool_bytes` (0 when the map is off). Documented in
  `.thoth/config.cyml.example`, `docs/architecture/003` and ADR-0015's "possible later tools" line (closed:
  `search` 0.40.0, the map 0.50.0). On the PE lane `dir_list_into` has no arm — the map is simply absent there.

Tests (+98): `test_project_map` (agent) over the tracked fixture tree `tests/fixtures/map/` — a first guard that
names the fixture when it is missing (an unlistable root is a notice, not an empty map, so `n > 0` alone would
not have said so), the header with
and without the tool sentence, a directory's children, dirs-first byte order, the third level absent, junk /
dot / symlinked directories named not walked with nothing under them, thoth's own directory and the legacy
config absent, twelve names then `+2 more`, the files line, the order among directories and before the files,
the entry / byte counts; the cap at 256 bytes (the marker last and on its own line, no blank line, the lines
that fit whole, the line that did not fit absent, the count what landed); a newline inside a file name reading
as `?`; an empty child and a child past the listing caps (built under `build/` at test time, each named for what
it is), a root past the caps (a notice, flagged unmappable not truncated), a FIFO in the root (the probe does not
block — a blocking probe hangs the suite, the honest net); the switch clearing the counters; the message in all
five builders — each body parsed back as JSON (persona + map + user; map first when there is no persona; the
child's map second), the byte-identical floor when cleared; `test_state_map_row` (core) — off, on before a
build, the counts, the truncation notice, the unlistable root; `test_dry_map` (core) — the `/dry` turn site, the
one of the three that is network-free, standing for all three: the preview body carries the map as a system
message before the user turn, the build stays for `/state`, and with the key off the same site sends none and
clears the counts; the documented-key scan. Proven by breaking, eleven ways: junk directories walked, sensitive
names on the map, no byte order, the child body without the map, the switch ignored, symlinks walked, an
unmappable root silent, names not cleaned, a partial line kept at the cap, a blocking probe (the suite hung under
`timeout`), the `/dry` refresh removed. Live: `/dry` on this repo (and on the Mac), on the fixture, the
switch from the global and the local layer, `/state` before and after.

## [0.49.0] - 2026-09-13

**The window takes the mouse — and a resumed reply's tool calls and citations draw again.** The fourth feature
arc under the batch discipline (F4). The T3 window was keyboard-only since 0.30.0: the conversation sidebar
switched on Enter, the tree on Enter, the feed scrolled on PageUp. And a resumed conversation showed its replies'
thinking folds (0.48.0) but not their tool cards or recalled sources — the data round-tripped in the store and
showed in `/save`, while the cards read only this session's rings. Suite **587 + 1689 + 873 + 769 + 190 + 5**
(+201). Linux / aarch64 / AGNOS build with 0.45.6's warning set.

### Added — `wl_pointer`: click and wheel, with a sovereign cursor (F4)

- **The seat's pointer.** `gwindow.cyr` binds `wl_pointer` when the seat's capabilities carry it (the seat is
  bound at v5, now clamped to what the compositor advertises; the pointer is released — a v3+ request, sent only
  when the bound version has it — when the capability goes), and decodes enter / leave / motion / button / axis
  — `wl_fixed` 24.8 to whole surface pixels (masked and divided: Cyrius's shift is logical), a touchpad's
  sub-pixel axis steps accumulated until a whole pixel is owed; a frame declaring fewer bytes than its event
  carries is dropped, never decoded from the bytes after it. A left-button PRESS queues a click at the last
  position; releases and motion queue nothing (the app never needs hover, and a rebuild per motion would be an
  unbounded bump-heap leak). `gwl_win_next_pointer` drains `{kind, x, y, arg}` records the way
  `gwl_win_next_key` drains keys; `GWL_WIN_EV_POINTER` flags them.
- **The cursor.** The protocol leaves the image undefined until a client sets one — whatever the compositor
  last showed, or nothing (what Hyprland users see over a client that never sets one). thoth draws its own
  12×19 arrow into an ARGB8888 shm buffer on a surface of its own and hands it to the compositor with
  `wl_pointer.set_cursor` on every enter (the role first, the buffer committed once after it). No cursor
  theme, no library.
- **The hit-test.** `gframe_build` records the rectangles it lays out (sidebar, tree, feed, composer, strip);
  `gframe_hit(px, py)` resolves a point to a pane by the SAME numbers the frame was drawn with — never a second
  copy of the layout math — and `gconv_row_at` / `gtree_row_at` a row by the scroll origin each builder drew
  with. Pure, so the suite drives them after a `gframe_build(960, 600)`.
- **What a click does** (`gpointer_click`): a sidebar row switches to that conversation and focuses the
  composer (what Enter does from the keyboard; the ACTIVE row only selects + focuses — `conv_switch` to the
  conversation already active is a no-op now, where it used to drop the `/compact` floor on `/switch <self>`
  and the sidebar's Enter too); a tree row selects it and focuses the tree, and a second click on the selected
  row while the tree is focused acts as Enter (a dir toggles, a file is @mentioned); the feed or the composer
  focus the composer; the strip, a rule, the sidebar header, a pane hidden since the frame was drawn — nothing.
  Right and middle buttons are ignored. The sidebar's and the tree's scroll origins are STICKY — the list
  recentres only when the selection leaves the window — because a click selects by screen position and a
  recentre on every selection moved the rows under a stationary pointer (the second click landed elsewhere).
  **The wheel** (`gpointer_wheel`) scrolls the feed only, by `GPTR_WHEEL_GAIN` (4) × the wire delta — a mouse
  notch (15 px) is three feed lines; a touchpad scrolls proportionally. `gpointer_pump` (pure) is the present
  loop's drain: everything applied, or everything discarded — mid-turn (a click on a sidebar row while a reply
  streams must not switch conversations under the turn), under the question modal (keyboard-driven), and
  whenever the drawn frame is stale (a key or a resize in the same batch: a click resolves against the frame as
  LAST DRAWN, so such a record is dropped, never misplaced); and one view-changing click per batch, since the
  first makes the geometry record stale until the repaint.

### Added — summary cards for what the rings no longer hold (F4)

`gtool_build_msg(i)` / `gmem_build_msg(i)` replace the turn-keyed calls in the feed flow: they draw the live
per-turn cards / two-row strip while this session's roundlog / memlog still hold the message's turn, else the
message's OWN persisted set — the `{kind, ok, name, args}` calls 0.33.5 attached and the cited titles 0.33.4
attached — as one **`tool calls (summary)`** card (name · verdict in its colour · args, clipped) and one
`recalled: [1] Title …` row. An honest subset, labelled: no round grouping, no ms / bytes, no diff, no grounding
verdict — none of which is in the store (omit-until-present, never "unverified" as a stand-in). That covers a
resumed reply (turn 0) AND a live reply whose rounds sixteen later rounds aged out of the ring — its card used
to vanish. `TOOL` and `CITE` payloads are now cleaned where they are read back, like `RSN` and `CONV` (the file
is an untrusted door; the window draws these).

### Fixed — every sidebar subline showed the last row's message count

`_gconv_row` formatted each row's `<n> msg` into ONE shared scratch whose POINTER `gd_push_text` stored per row,
so the raster read the last row's count for every subline. A fresh buffer per row (the `_gtool_int` pattern).

### Changed — the greeting's two-layer config rule on its own row

`config <local> + <global>` no longer carries ` (local wins per key; /state shows both)` on the same row — the
rule sits on the row under it, without the parentheses, so the box never wraps mid-parenthesis.

Tests (+201): `test_gui_pointer` — the wire decoder on wire-shaped bytes (fixed-point floor and clamp, enter's
serial, motion's position, a press queued at the pointer's position and its release not, a horizontal axis
ignored, three sub-pixel touchpad steps adding up to one record with the fraction carried, leave, the ring
keeping 31 of forty presses and wrapping, a size-8 button frame dropped and a full one decoded), the cursor
bitmap (hotspot opaque, corner transparent, an interior white) and the `set_cursor` request's bytes (object,
opcode, size, serial, surface, hotspot), `gframe_hit` over every band at 960×600 with the sidebar, the tree and
the strip each hidden in turn, the 1px rule between panes, off-surface points, `gconv_row_at` / `gtree_row_at`
(header, each row to its last pixel, past the list; a twenty-conversation sidebar and a thirty-node tree
resolving by their SCROLLED origins, the origin sticky across the second click, recentring when the selection
leaves), the sidebar's sublines each with their own count, clicks (right button ignored, a sidebar row switching
+ selecting + focusing the composer + snapping the scroll + the feed following, the active row keeping the
`/compact` floor and the scroll, the header and a hidden pane's stale rectangle doing nothing, a tree row
selecting + focusing, the second click @mentioning + handing focus back, a click on the selected row from the
composer only re-focusing, a dir expanding, the feed focusing once, the strip nothing) and the wheel (sidebar
no, feed yes, a notch = 60 px, a touchpad step proportional, back to the latest, no-ops), and `gpointer_pump`
(a discarding drain changing nothing, an applying one focusing + scrolling, two presses in one batch applying
the first only);
`test_gui_resumed_cards` — the summary card and strip on a reloaded reply (height, parity, the header word, every
name, exactly one ok / err / deny, the args, no telemetry or round number, none for a reply without calls / a
user message / an index out of range; the strip's label + titles and no verdict), the flow taller with them, a
live reply keeping its round card and telemetry and its two-row memlog strip, then losing its rounds to the ring
and getting the summary (and its citations' one-row strip once the memlog forgets the turn); the greeting's rule
row driven through the config seams (a local layer over a global one); TOOL + CITE payloads cleaned on load; a
self-switch keeping the floor. Proven by breaking, eleven ways: the sidebar rows off by ten pixels, the sidebar
rectangle not recorded, releases queued as clicks, the summary card never drawn, the wheel inverted, the TOOL
payload not cleaned, an aged-out reply drawing nothing, the shared subline scratch, the rule back on the config
row, the tree origin recentring under the pointer, the self-switch clearing the floor.

## [0.48.0] - 2026-09-13

**A reply's reasoning survives a restart — and `thoth gui` finally resumes.** The third feature arc under the
batch discipline (F3). The GUI's thinking fold read a session-scoped ring keyed by the turn tag, so a resumed
conversation — every message reloads at turn 0 — drew no folds, and eight later reasoned turns aged an older fold
out while its reply stayed. The reasoning now lives ON the message, rides the conversation file, and comes back
with it. And the window, the only front end that draws the fold, never bound `[session].file` at all — the store
was neither loaded nor written under it — so the arc had to give the GUI its resume first. Suite **406 + 1679 +
873 + 759 + 190 + 5** (+102). Linux / aarch64 / AGNOS build with 0.45.6's warning set.

### Added — the reasoning on the message, persisted as an `RSN` frame (F3)

- **The message is the store.** A session record grows from 48 to 56 bytes: `+48` is a lazily-alloc'd reasoning
  arena `{len, bytes…}` set through `session_history_reason_last_set(text, len)` (a fresh arena every set — WRITE-
  ONCE like content and model, because `conv_fork` copies the record and a forked message shares the pointer;
  capped at `MSG_REASON_CAP - 1`, the live fold's own cap) and read by `session_history_reason(i)` /
  `_len(i)`. The four reply-finalize sites still call `reasonlog_record(turn, text, len)`; it now attaches to
  the just-appended reply and counts the turn for `/state`'s "folded" row. The 8-slot ring, `reasonlog_find` /
  `_text` / `_len` are gone — one store, not two.
- **The frame.** `RSN\t<len>\n<bytes>\n` follows a reply's `CITE` / `TOOL` frames; length-prefixed, so the
  reasoning's own newlines and tabs travel verbatim; loaded through the same seam and then cleaned IN the stored
  copy (the file is an untrusted door — project.cyr's rationale). Omit-until-present: a reply without reasoning
  (Opus 4.8) writes no frame. The magic stays `THOTH-SESSION-2`; the load buffer grows to 16 MiB (lazily, only
  when a file loads) so a full conversation of replies WITH their reasoning fits.
- **The loader learned to skip.** A v2 record is appended only for the roles `user` / `assistant`
  (`_sess_role_known`); any other token — a frame a NEWER thoth writes — is skipped with its payload. Before,
  an unknown token became a "user" record: a store with one new frame would have replayed that frame's bytes to
  the model as the operator's words. (A pre-0.48.0 thoth reading a 0.48.0 store still does exactly that with the
  `RSN` frame — the reasoning re-sent as a user turn, a `SESS_HIST_MAX` slot per reply, cemented by that binary's
  first save; downgrade only, recorded in the roadmap. A magic bump would be worse: an old thoth loads nothing
  from a `THOTH-SESSION-3` file and truncates it on its first save.)
- **The fold reads the message.** `greason_build_msg(cmds, x, cy, avail, i)` replaces the turn-keyed
  `greason_build_turn`: a resumed reply draws its fold although its turn tag is 0; Ctrl+R collapses it like a
  live one; measure == draw as before.
- **`/save` carries it.** `--json` gains a `"reasoning"` key per reply that streamed any (flushed as its own
  chunk — content and reasoning each escape to up to six times 64 KiB, so they never share one build); the
  markdown transcript a `_thinking:_` block after the reply's content; `--plain` stays content-only.
- **`/state`'s reason row reads the store.** `N reply(ies) with reasoning in this conversation` — derived, so a
  resumed conversation counts its folds and a `/reset` drops them (the 0.35.4 "folded this session" counter went
  with the ring; `/reset` no longer wipes a ring that another conversation's folds lived in).
- **A store larger than the load buffer is not bound.** It used to load its leading records and the next save
  rewrote the file from that partial picture, destroying every conversation past the cap. `sess_persist_init`
  now refuses (`session file larger than thoth can load — resume disabled (nothing is written back)`) on every
  surface's greeting, and the leading records stay readable.

### Added — `thoth gui` binds the conversation store; the greeting says what it resumed

`gui_run` calls `sess_persist_init(config_session_file())` at its startup (main.cyr binds it for the REPL/TUI
after `thoth gui` has already returned — the window's `sess_persist_save` was a no-op under `OUT_NULL`, and a
conversation, its tool cards and its folds died with the process). The greeting box gains a **session** group on
both surfaces — `session resumed N messages from ~/…`, or the red `session file not writable — resume
disabled` — so the TUI's separate feed line for it is gone (the REPL keeps its banner line). The window carries
the same facts as standing red notices in the flow whenever the greeting is not drawn — a store that resumed
messages hides the greeting, which is exactly when there is something to say — and a save that fails
mid-session likewise (the REPL/TUI announce it once and ack; the window has no once-only line, and the failure
is true of every turn after it). The session group sits after the config group and its red warnings; the path
is cleaned on its way into the box like every path thoth echoes. `.thoth/config.cyml.example`'s `[session]`
SECURITY note now says the file holds the model's chain-of-thought too.

Tests (+102): the reasonlog block (the seam attaches to the last reply, counts, refuses an untagged turn / no
reasoning / a null text, replaces in a fresh arena leaving the old bytes for a fork, caps at `MSG_REASON_CAP - 1`,
clears, a fork shares the reasoning, a set with no message writes nothing); the `RSN` round trip beside the
model / `CITE` / `TOOL` frames (the frame's bytes on disk, one frame for one reasoned reply, the v2 magic kept, tab
+ newline intact, turn 0 on reload; a hand-written file with an escape cleaned on load; an orphan `RSN` before any
record skipped; an unknown token and an unknown role skipped with their payloads, the records around them intact;
`SESS_READ_CAP` sized for a full conversation with reasoning); `/save` json (parsed back: the key inside the reasoned reply's object, none on the other) / markdown (the block under
ITS reply) / plain; the GUI fold per
message (the production order, no fold for a user message or an index out of range, parity, collapse) and
**across a resume** — the store written, dropped and reloaded from the file, the resumed reply drawing its fold,
the resumed feed measuring exactly as the live one, parity, Ctrl+R; the greeting's session row (off / bound but
empty / resumed / not writable / too large / after the config warnings / an escape in the path); the window's
standing notices (a failed save, an unbindable store under resumed messages, silent when the greeting carries it);
`/state`'s derived count; the too-large store refusing to bind (the cap lowered in the test) and the REPL's line.
Proven by breaking, eight ways: the loader dropping the `RSN` frame (the GUI resume test is the only net — there is
no ring to pass through), the writer omitting it, the old unknown-token fallthrough, no clean on load, the fold
gated on the turn tag, the overflow binding anyway, the window's notice dropped, `/state` counting messages. Live on a pty: a hand-built store with an `RSN`
frame resumed in the TUI (the greeting's session row), `/save --json` and the markdown carrying the reasoning,
`/reset` clearing it.

## [0.47.0] - 2026-09-13

**The model picker shows each provider's health and each model's rate.** The second feature arc under the batch
discipline (F2). Ctrl-P listed ids and nothing else; whether the provider behind one was up, and what a turn on it
would cost, were a `/models` and a config read away. Now every picker row, every `/models` row and the
`/models <provider>` header carry the health hoosh's prober reports, and a priced model shows its rate beside its
id. Suite **382 + 1620 + 873 + 740 + 190 + 5** (+205). Linux / aarch64 / AGNOS build with 0.45.6's warning set.

### Added — provider health on the picker and the listings (F2)

hoosh serves `GET /v1/health/providers` — one entry per ROUTE, `{provider, base_url, status, enabled, healthy,
consecutive_failures, last_check_ms}` inside `{"providers":[…], "check_interval_secs":N}` — and the catalog's
`owned_by` is the same string as the entry's `provider`: hoosh's provider KIND. `hoosh_providers_fetch` (hoosh.cyr)
GETs it with the bearer under the probe deadlines and `hoosh_providers_parse` folds the routes into a 32-slot table
per kind. What thoth cannot see is WHICH route serves a model — hoosh's `router_select` picks among the enabled
routes whose `models` patterns match the id (healthy ones first, the unhealthy ones when none is), and the catalog
names only the kind — so a kind's verdict is the one claim that holds for every route of it:

- **healthy** — every enabled route measured healthy; **unhealthy** — every one measured unhealthy (hoosh still
  tries them, so the word is not "unreachable"); **degraded** — the enabled routes disagree, with `(h/n routes
  healthy)` after the word (a model may sit behind the down one); **disabled** — no enabled route; **unknown** —
  no enabled route has a MEASURED state. A route reading `healthy` with `last_check_ms: 0` is hoosh's startup
  default, never measured (`health_check_interval_secs = 0` leaves every route that way for good) — it counts as
  unmeasured, never as healthy (ADR-0010). The status word decides; the `enabled`/`healthy` booleans stand in when
  it is absent.
- The **picker** (`_tui_pick_paint_row`): a dot after the gutter — ● green healthy, ● red unhealthy, ● amber
  degraded, ○ faint disabled or unknown — and the hint names the selected row's `<provider> <state>` (with the
  degraded detail), budgeted against the row so the key legend's `⌃C close` never yields: the detail goes first,
  then the provider name, then the state. When the health GET failed every dot is hollow and the hint says
  `health unknown`. `mpick_load` fetches the catalog first and the health table only after it (a dead gateway
  pays one timeout, not two); `mpick_load_from` is the parse half, `mpick_state_at` / `mpick_provider_at` read the
  FILTERED view.
- **`/models`** rows: the kind, then its word in the state's colour; **`/models <provider>`** heads
  `'<provider>' (<state>):` (looked up ignoring case, as the filter does). Both end with one note when there is
  something to say — why the words are missing (`unreachable` / `answered HTTP n` / `sent a body thoth could not
  read — a route base_url with a quote?`), that hoosh is not probing (`health_check_interval_secs = 0`), or that
  names past the table read unknown. A failed fetch EMPTIES the table: last hour's health is never this
  minute's.

Provider names are LABEL-sanitised and clipped at the store, and the join key goes through the same policy, so a
catalog's raw `owned_by` finds the slot its cleaned name took.

### Added — the `[pricing.<model>]` rate beside a priced model

`hoosh_price_label` renders `$<in>/$<out> per M` from the operator's `[pricing.<model>]` rates (micro-USD per 1K,
shown per million) — on a picker row when the band has room (the price yields before the id does) and after a
`/models <provider>` row. Both sides declared or no label, the cost accumulator's own rule: a half-declared
section must not read `$3.00/$0.00`. hoosh (2.6.10) keeps its pricing table private — `POST /v1/cost/estimate`
answers one model per call, and prices an unroutable model as OpenAI — so the operator's table, the one thoth has
priced costs from since 0.10.3, is the source; when hoosh dumps its table the rows switch to it (the roadmap's
waiting table). `_cfg_int` now saturates: a 20-digit rate used to WRAP into a small number and price a session at
a fiction; it reads absent now, and a rate whose per-M product cannot be held is unpriced rather than a wrapped
number dressed as a price.

Tests (+205): `test_provider_health` (core) — the never-fetched reads, the real body shape with every route kind
(the status word over the booleans, disabled over `healthy:true`, never-probed → unknown), the fold's
order-independence (healthy+unhealthy → degraded either way, disabled routes not counted, unmeasured never a vote
for healthy), sanitised/clipped names folding onto one slot from a raw key, the 32-slot bound with the dropped
count, refused shapes (no `providers`, not an array, hoosh's unescaped `base_url`), the empty list (known, every
state unknown), the fetch on its canned seam (transport / parse failures empty the table), the price label (both
sides, `= 0` both sides, output-only, the cap, the overflow guards), the `/models` rows and the whole listing with
each note, the `/models <provider>` headers (the second slot's own state; `(degraded, 1/2 routes healthy)`); `test_mpick_health` (tui) — the join per filtered row, a reload
dropping a provider's state, `mpick_load` through both canned seams (this fetch's table not the last one's, a
failed health GET leaves every row unknown, a failed catalog GET never attempts the health GET), the rows on fd 1
(dot colours by role SGR, the star, the price yielding at one column short and fitting at exactly the width, the
id clipping last), `_tui_pick_paint` itself with a scrolled band, and the hint (provider + state + detail, the
`health unknown` line, no health text on the no-matches line, the four-step budget). Proven by breaking, twelve
ways: the old best-route fold, never-probed reading healthy, the raw join key, the unbudgeted hint, the health GET
before the catalog, the band loop indexing the row instead of the view, the status word ignored, a half-declared
price, unsanitised names, the state read from the catalog order, a price that never yields, the hint ignoring
the known flag — and the two parser guards. Live on a pty against a scratch hoosh 2.6.10: the picker with its
dots, prices and hint; `/models`, `/models Anthropic`, `/models google`; a gateway with probing off (every row
unknown, the note); a gateway 404-ing the health path (hollow dots, `health unknown`, the note).

## [0.46.0] - 2026-09-13

**The GUI routes slash commands — and the authorization modal offers "yes, for this session" again.** The
first feature arc under the batch discipline (F1). The window's composer used to hand every line to the model
as a task: `/theme rainbow` was a prompt, `/state`, `/help`, `/grants` were unreachable, and that unreachable
`/grants` is exactly why the modal withheld its session-grant answer. Now a slash line goes through the same
command hub as the REPL's and the TUI's, what it prints is drawn as a CARD in the feed where it was issued, a
session grant is a `grants N` field on the status bar of every surface, and the modal's third answer is back.
Suite **382 + 1486 + 873 + 669 + 190 + 5** (+85). Linux / aarch64 / AGNOS build with 0.45.6's warning set.

### Added — slash commands in the window, as cards (F1)

`_gpresent_submit` routes the composer's line by its FINAL class — `classify_final` (commands.cyr), which
resolves an alias first, so `/ship` → `/run …` classifies as `/run` and an alias to prose as a task:

- **a turn** (prose) — `cmd_task` under `OUT_NULL`, the pump painting it live, as before;
- **a command that runs a turn** (`/retry`, `/edit`) — `dispatch` under the same bracket (the provisional
  bubble shows the typed line; the reply lands in history as usual);
- **any other command** — `gcmd_run` (src/gui/gcmd.cyr): the feed ring — the TUI's own capture sink, wired for
  every front end since 0.9.1 — cleared, `dispatch` under `OUT_RING`, the pending line sealed, and the ring's
  lines recorded as a card: `{(o> /state` in the accent, then what the command printed. Lines keep their role
  MARKERS, which the builder expands to the theme's colours per run — `/theme` recolours a card as it recolours
  the TUI's scrollback, and a red/green span keeps its colour under the rainbow (as the painter since 0.45.5).
  A card is anchored at the history length when it was issued, so `_gfeed_flow` draws it before the message
  that followed it (or after the last); a card on an empty conversation takes the greeting's place. A ring of
  8 cards × 200 lines × 512 bytes, allocated on the first command; a longer capture keeps its head and says
  how many lines it dropped; `/clear` clears the cards (the window's scrollback), `/quit` closes the window.
  `gcmd_run` takes the hub as a runner so the bracket is tested without a window.

`/find` answers the desktop surface honestly (the search modal is the TUI's; PageUp/PageDown scroll here) —
its old "is this the TUI?" test was the capture sink, which the window now shares. `/save` already saves the
conversation when the ring holds no scrollback, and `/copy`'s OSC 52 reaches the launching terminal. Ctrl+T
stays as the keyboard's theme cycle; its comment no longer claims to be the only way.

### Changed — the authorization modal offers the session grant; `grants N` rides every status bar

`_confirm_via_ask` poses three answers — no / yes, once / **yes, for this session** — and the third records the
grant through `_confirm_grant_yes`, the same function the terminal prompt uses, so the two paths cannot drift
on what a grant means. 0.44.3 withheld it deliberately: authority the operator could neither SEE acting nor
REVOKE must not be offered, and from inside the window neither was possible. Both are now: `/grants` is a
card away, and the status view-model carries **`SF_GRANTS`** (omit-until-present, ADR-0010) — `grant_count()`
while one is acting — drawn as `grants N` in the accent on the TUI bar and the GUI strip. The `note_println`
that confirms a grant still goes where the window cannot show it; the bar is the signal, not the note. A
second identical action is allowed by the grant without posing the modal; a different one still asks.

Tests (+85): `test_gcmd` (the bracket through a scripted runner — the runner's keep/quit comes back, the
unterminated line is sealed, a stored line carries the role marker and no baked escape, the card's height
measures identically with and without a command list, the head/lines/colours, the rainbow's sentinel vs a
red span, a silent command, a 250-line capture keeping 200 and saying 50 were dropped, a 700-byte line
cut escape-safe, the 8-card ring, cards before and after their messages, the greeting yielding, the strip's
`grants`); `classify_final` on prose / built-ins / a command alias / a prose alias / unknown / quit; `/find`
on the desktop tier; the TUI bar's `grants 1`; `test_confirm_modal_grant` — the real `confirm` through the
ask seam with scripted answers: three options posed, no / once / session, the grant allowing the same action
without posing and a different action still asking, `SF_GRANTS` on and off. Proven by breaking: the modal's
third answer (1 failure), the greeting yield (2), the flow interleave (3).

## [0.45.6] - 2026-09-13

**Repair batch 2.** Hook event facts leave the command line for the child's environment block; the dep refresh
— darshana 1.1.2, bote-core 3.3.9, the cyrius pin 6.6.3 with `lib/` fully re-synced; and the Windows capture
creates its temp file exclusively. Suite **326 + 1478 + 855 + 666 + 190 + 5** (+9). Linux / aarch64 / AGNOS
build with 0.45.2's warning set minus the "lib/ shadows the pin" warning (gone — `lib/` matches the pin now);
macOS built and tested natively at the 6.6.3 pin.

### Fixed — hook event facts travel in the environment block, not in argv (batch 2, item 1)

`[hooks]` used to compose `export THOTH_EVENT='…'; export THOTH_TOOL='…'; export THOTH_ARGS='…'; <command>` and
hand that whole string to `/bin/sh -c` — which put every fact, up to ~16 KB of the model's tool arguments, in
the child's ARGV, world-readable through `/proc/<pid>/cmdline` for the hook's life (0.44.3 wrote it down; the
excuse was a missing "portable spawn-with-environment primitive"). The excuse was stale: the POSIX capture
already handed `sys_execve` an empty `envp`. `exec_shell_capture_env(cmdline, buf, buflen, timeout_ms, status,
envp)` now takes a NUL-terminated array of `KEY=value` cstrs as the child's WHOLE environment (the plain form
is the env form with none), and `_hook_run` builds `THOTH_EVENT=`, `THOTH_TOOL=`, `THOTH_ARGS=` (and
`THOTH_ARGS_TRUNCATED=1` if a value had to be clamped past the 20 KiB scratch, which holds `AGENT_ARGS_MAX`
whole) into it — byte for byte: a single quote no longer becomes a double quote, a newline no longer a space,
and no shell quoting stands between a value and the hook. The operator's command runs UNMODIFIED. The hook's
environment holds only those facts (no inherited PATH — the shell's own default, as before). On the PE lane,
whose capture inherits thoth's environment and has no channel for a built block, a non-empty `envp` reports
"could not run" and a `pre_tool` DENIES — never a hook that ran without its facts and passed. `HOOK_CMD_CAP`
and the `_hook_env_append` quoting are retired. `.thoth/config.cyml.example` says how to read the facts.

### Changed — dep refresh: darshana 1.1.2, bote-core 3.3.9, cyrius 6.6.3 (batch 2, item 2)

`scripts/sync-darshana.sh 1.1.2` / `sync-bote.sh 3.3.9` (defaults bumped; the canonical bundles off the tags,
byte-identical to the local dists). Symbol-swept both ways before anything else: darshana removed
`_ansi_emit_u8` (thoth never called it), narrowed `tty_open_signalfd`'s failure rollback to the mask bits it
added, and made `tty_close_signalfd` return -1/0 instead of a raw -errno (thoth ignores it); bote-core changed
its version string and nothing else. The pin `6.6.2 → 6.6.3` refolds all twelve stdlib bundles (14 `lib/`
files); of the five thoth includes, four changed only their version line and sigil re-indented an `#ifdef` —
zero removed symbols, zero enum changes (the sweep's two hits, `UTS_*` and `DDEC_CTX_SIZE`, were a per-target
twin and a module thoth does not include). `lib/` was re-synced with `cyrius lib sync --full` (110 files) —
never the build's own side-effect sync, which skips same-size files. Every target built and the suite ran on
the new pin FIRST (gotcha 10: a refolded module can change behaviour with no symbol diff); the only failures
were the two vendor-pin gates, moved to the new versions. The Mac got 6.6.3 by the 0.45.5 tarball recipe (the
rsync now excludes the local config). Static data 652,448 B.

### Fixed — the Windows capture creates its temp file exclusively (batch 2, item 3)

`exec_shell_capture` on the PE lane opened `thoth_sh_<pid>_<n>.tmp` with `O_WRONLY|O_CREAT` (OPEN_ALWAYS) after
a best-effort pre-delete — a pre-planted name was a TOCTOU residual, and a file a timed-out grandchild still
held could be reused with a stale tail. cyrius 6.4.58 maps `O_CREAT|O_EXCL` to `CREATE_NEW`, so it now takes
the POSIX path's exclusive create with the same 8-try counter loop: a taken name fails the create and the next
name is tried; the file is always fresh, so the stale-tail case is retired with the pre-delete. Verified on
cass (Windows 11) with a throwaway `--win` harness around the real `src/exec.cyr`: a plain capture with its
exit code, the first candidate name pre-planted (the counter moved on and the planted file's bytes were left
alone), and an honest `-2` timeout. The grandchild-held-file residual (one temp file lingering until the
grandchild exits) is unchanged and still documented.

Tests (+9): the hook facts read back from `/proc/<pid>/environ` and absent from `/proc/<pid>/cmdline` (Linux;
stated as skipped where there is no `/proc`), a single quote / newline / double quote arriving as themselves,
`HOME` unset in the hook's environment, the truncation flag past the scratch and its absence at
`AGENT_ARGS_MAX`. Proven by breaking the channel (7 failures). The vendor gates pin bote-core 3.3.9 and
darshana 1.1.2.

## [0.45.5] - 2026-09-13

**Repair batch 1.** The first patch cut under the batch discipline (0.45.4's roadmap): six repairs and the
batched polish, no new capability. File content is sanitised on `/read`, the tree pane's Enter and every diff
body; the memory double read closes without a global config, on the memory index's own bytes; `rainbow` keeps a
red/green notice its colour and runs diagonally; `[history].file` takes `~/`, `[history].size` trims the file;
the streaming usage frame is a recorded decision (keep asking); the native macOS suite ran at the 6.6.2 pin.
Suite **326 + 1478 + 846 + 666 + 190 + 5** (+122). Linux / aarch64 / AGNOS build with the same warning set
as 0.45.2; macOS built and tested natively at the pin (below).

### Fixed — file content is sanitised on `/read`, the tree pane's Enter and diff bodies (batch 1, item 1)

0.45.0 sanitised every PATH those print and recorded the content as "the file's own text". The repository is
not trusted: a cloned repo's file holding a screen clear or an OSC 52 clipboard write ran in the operator's
terminal on one Enter in the tree pane (which dispatches `/read`). The content now goes through the TEXT policy
— `cmd_read` cleans its buffer IN PLACE before either printer, so the highlighted and the plain paths draw the
same bytes; `_diff_emit_line` cleans every hunk body into a SCRATCH copy (`_diff_clean_body`, 16 KiB; a longer
line streams clean without highlighting), never in place, because `cmd_write` renders its diff from the buffer
it then writes to disk and sit's line spans are the vendored reader's memory. The policy gained its one
lookahead rule: **a CR directly before an LF is a Windows line end and becomes a space** (invisible at a line
end, byte count kept), so a CRLF file does not sprout a `?` at the end of every line; a lone CR stays `?` (it
would paint over the row). `_clean_at` carries the rule for both the emit and the in-place forms — one loop
behind both, as before. A file's deliberate escapes now show as `?`, which is the policy's cost.

### Fixed — the memory double read closes without a global config (batch 1, item 2)

0.45.3 told `$HOME/.thoth`, reached by the root walk from below, from a project `.thoth/` by the level at which
the config walk met the global file's bytes — and with no `~/.thoth/config.cyml` there were no bytes, so the
store was still read twice. The memory INDEX is now a second witness at the root's own level:
`<root>/memory/MEMORY.md` holding the global index's exact bytes is that index seen from below (or a verbatim
copy — for the INDEX the copy case is exactly the waste the flag prevents, the same bytes injected twice, where
a copied config said nothing about the stores beneath it). Same level rule, same `$PWD` veto, its own 256 KiB
cap (`_cfg_same_bytes_cap`; the config comparer keeps 32 KiB). Stated residual: a store with fact files but no
`MEMORY.md` gives no signal, and the double read stays there. Tracked fixtures `tests/fixtures/proj` (a
different index) and `tests/fixtures/bare` (no index) pin both sides.

### Fixed — `rainbow` keeps a semantic notice its colour (batch 1, item 3)

The feed painter hued every column-advancing glyph, so a t-ron DENY line or the `/reprobe` health notice
cycled with the row once its role was a marker. `feed_clip_seg` now tracks the role marker in force through
BOTH phases (a wrapped segment inherits the span it opens inside, via the carry) and skips the tint inside a
SEMANTIC span — `ui_role_is_semantic`: green and red, the roles whose colour carries meaning. The marker's SGR
was already written when it was met, so writing nothing is what leaves it in force; prose after the reset is
tinted again.

### Changed — the streaming usage frame: thoth keeps asking (batch 1, item 4, decided the other way)

The roadmap said thoth would stop requesting `stream_options.include_usage`. Read against hoosh 2.6.10's own
source that was the wrong repair: hoosh meters a streamed turn by the RESERVATION (the client's `max_tokens`)
and names decoding the provider's counts — OpenAI `stream_options.include_usage`, Anthropic
`message_delta.usage` — as its follow-up. The option thoth sends is exactly what that follow-up will honour,
and `_agent_sse_cb` / `hoosh_extract_usage` already read the frame (tested), so the token/cost row lights up
the release hoosh ships it with no thoth change. Dropping the option would have made thoth deaf to it. The
request stays; `[budget]`'s announcement stays; the comments in `src/budget.cyr` and `src/hoosh.cyr` carry the
current facts. **To file against hoosh** (a feature, not a defect): *"streaming path: decode the provider's
usage (`stream_options.include_usage` / `message_delta.usage`) and emit the trailing usage frame — thoth
0.10.2+ requests it and reads it; today a streamed turn is metered by the reservation only."*

### Added — `[history].file` takes `~/` and `$HOME/`; `[history].size` trims the file (batch 1, item 5)

A leading `~/` or `$HOME/` (or exactly `~` / `$HOME`) on `[history].file` expands to the home directory at
load (`_cfg_expand_home`; before this the path was verbatim, so `~/.thoth_history` named a directory called
`~`); anything else is used as written, and `~user/…` is left alone. `[history].size` (1..128, the recall
ring's size; default 128) is a `histfilesize`: a save keeps the most recent N lines
(`inhist_persist_size_set`), the ring itself is untouched, and an oversize file from before is trimmed the same
way. Both front doors name the file as `~/…` through the LABEL sanitiser (`config_path_display`).
`.thoth/config.cyml.example` documents both keys.

### Changed — polish, batched (batch 1, item 7)

- **The `rainbow` diagonal.** A row's gradient now starts `UI_RAINBOW_ROW_SHIFT` (2) columns further along per
  logical line — the TUI keys it by the line's ring index (`feed_rainbow_row_set`, set by `feed_repaint` per
  line and cleared after), so the hue belongs to the TEXT: a scroll moves a line's colours with it and a repaint
  of the same document paints the same hues, no shimmer. The GUI raster keys it by the cell row (`y /
  GR_GLYPH_H`). A direct painter call (the tree, a test) paints row 0 — the pre-0.45.5 gradient exactly.
- **The line-tier fenced-code asymmetry, settled the rainbow's way.** Under the line tier's rainbow a fenced
  block is now TINTED like the prose around it (`_mdhl_block_flush` → `_mdhl_rainbow_text`), which is what the
  TUI's painter has done to code since 0.38.0; the same reply no longer looks different across the two
  surfaces. Read off fd 1 in the test through a new `_t_fd1_to` / `_t_fd1_restore` capture (dup2; POSIX).
- **The GUI's on-compositor rainbow re-confirm** needs a live Wayland display, which the harness has none of:
  the headless pixel tests cover the rasterizer (row 0 and the slant); the eyes-on confirm is the operator's.

### Verified — macOS at the 6.6.2 pin (batch 1, item 6)

The Mac ran 6.6.0 against the 6.6.2 pin. The 6.6.2 toolchain was built from cyrius's tagged source
(`scripts/build-macos-arm64-tarball.sh` in a `6.6.2` worktree), shipped, installed and ad-hoc signed on ecb,
and this tree built and ran its native suite there at the pin. ⭐ **The first run failed one assertion — thoth's
own test, not the Mac:** `cyrius test` there exports no `$PWD`, so the status bar draws no repo lead, and the
0.45.3 golden's gutter rule (`_bo > 0`) had become always-true once the indent was prepended — a golden with a
gutter the bar rightly never draws. The golden follows the bar's own `lead` flag now, and the TUI suite also
passes locally with `$PWD` unset.

Tests (+122): `test_content_sanitise` (the CRLF rule in both forms, `/read` at both tiers with the highlighted
path proven on the cleaned buffer, `diff_render` leaving its inputs byte-identical, an over-cap line, an escaped
`diff_render_ann` body); `test_memory_index_witness` (the parameterised cap, the witness on the three fixture
stores, end to end with no global config, the `$PWD` veto, the config witness alone); the semantic-span and
diagonal painter checks in `test_rainbow` (+ the GUI raster's row 1); `test_inhist_polish` (every expansion
form, the size clamp, the trim on disk and on reload); the line-tier code tint via fd 1. Each proven by
breaking its subject: the `/read` clean (10 failures), the diff scratch (7), the CRLF rule (4), the index
witness (5), the semantic exemption (6), the trim (3), the code tint (1).

## [0.45.4] - 2026-09-13

**The tagline is back under the title, and the status bar sits two columns in behind a flat folder.** Two
follow-ups to 0.45.3's greeting block, both on the TUI and the GUI, plus the roadmap re-cut around repair
batches. Suite **324 + 1397 + 846 + 650 + 183 + 5** (+10). Linux / aarch64 / AGNOS build with the same warning
set as 0.45.2.

### Changed — the box: the backronym tagline under the title

`greet_build` puts `Thinks, Handles, Orchestrates, Transforms, Heals` (muted) directly under `{(o> Thoth - The
Librarian: <version>`, with the open row after it before `Status:` as before. It is 48 columns, so beside the
56-column ibis on a 100-column terminal it word-wraps into two rows; at 110 columns and up it is one line.

### Changed — the status bar: two columns in, a flat folder

0.45.3 opened the bar a tab (8 columns) in and put `📁` before the location. **U+1F4C1 had no font on the
development machine at all** (`fc-list ':charset=1f4c1'` → none) — it rendered as a box, two columns wide — which
is why the bar read as too far right. It is now `UI_STATUS_INDENT` (2) columns in, then ` ` — U+F07B, the Nerd
Font folder (`nf-fa-folder`), one column, the glyph a status line's folder normally is. A Nerd Font glyph on
purpose: every Nerd Font carries it; a terminal without one shows a box there, which is documented rather than
worked around. `UI_TAB_COLS` (8) stays the unit for the greeting's help line (two tabs in). The GUI strip matches:
two cells in, the folder drawn flat — a filled tab over an OUTLINED body inside one 8×16 cell (`_gstatus_folder`;
CP437 has no folder glyph) — plus the space, so the label lands where the TUI's does.

### Changed — docs: the roadmap re-cut around repair batches and feature arcs

`docs/development/roadmap.md` now schedules **repairs as batched patch releases** (0.45.x) and holds
**minors for feature arcs**: the known defects thoth owns are grouped into numbered repair batches with
their closure named; the defects and degradations gated outside thoth carry the dependency and version to
re-check; the chat-surface features are listed as minor candidates, unpinned until one is decided. The
"polish minor" convention is retired — polish batches into patches with the rest of the repairs. The
2026-08-24 audit's three residuals (the Windows `is_symlink` no-op under the jail, the `cyrius fmt`
deviation, the shell filter's non-sandbox framing) are carried where they belong.

Tests (+10): the greet model's row indices follow the tagline (title · tagline · open · status · address · open ·
model · open · config), the tagline row is located through `greet_row_segs` because it wraps at a 38-column
interior, the TUI bar's golden lead is two spaces + U+F07B, and the GUI strip's label sits `GSTATUS_PAD +
UI_STATUS_INDENT + GSTATUS_ICON_CELLS` cells in with the folder's outlined body one cell wide before it.

Verified on a real pty at 110×40 (the tagline on one line, the bar two columns in) and on the GUI frame at
960×600.

## [0.45.3] - 2026-09-13

**The greeting is a block: the ibis beside a framed status box.** thoth now opens on its mark — the Thoth ibis
under the sun disk from `thoth_v1.tiff`, rendered as coloured ASCII density art — with a framed box beside it:
`{(o> Thoth - The Librarian: 0.45.3`, an open row, then the stack's status — `Status:` and, under it, `hoosh @
<address>` in the mark's colour — then the model and the config, an open row between each group; `type a task…`
is the first line under the block, two tabs in. The status bar starts a tab in from the edge with a folder
before the location opened. The same model paints the TUI feed and the GUI window. The art is GENERATED from
the TIFF by `scripts/gen-splash.sh` (ImageMagick + awk), the way `gen-version.sh` embeds `VERSION`. Also fixed:
from `~/Repos/<x>` with no project config the greeting named `~/.thoth/config.cyml` twice, as
`../../.thoth/config.cyml + /home/x/.thoth/config.cyml`; it is `config ~/.thoth/config.cyml` now — and the memory store it reached the same way was injected twice; once now. Suite
**324 + 1397 + 846 + 640 + 183 + 5** (+153). Linux / aarch64 / AGNOS build with the same warning set as 0.45.2.

### Added — the startup ibis, generated from the TIFF

`scripts/gen-splash.sh` flattens `thoth_v1.tiff` onto white, thresholds it to ink, drops the ring around the
mark as *the ink component with the largest bounding box* (no hand-picked id, no geometry), trims to the figure
and box-averages it to 32 / 40 / 48 / 56 columns at a 1:2 cell with a gamma-0.6 ramp `" .:-=+*#%@"` → the
generated `src/splash.cyr` (`splash_row(w, i)`, `splash_rows(w)`, `splash_width(k)`, `splash_tier(ch)`). The
rows are 7-bit ASCII with no escapes and no trailing spaces, so the GUI's CP437 raster and a dumb terminal draw
the same cells. `splash_tier` folds a ramp byte to a 0..3 shade and `greet_tier_role` maps the shades onto the
palette's own warm ramp — accent, accent-dim, muted, faint — so the ibis is the signature amber on either theme
and needs no colour of its own. Density won over a line-art rendering (skeleton + glyph matching against the
kashi VGA font): the mark's parallel coils sit ~1.4 cells apart at 48 columns and only resolve past 80, while
shaded cells read at every splash size once colour carries the tone.

### Changed — the greeting: `[ibis] [box]`, then the help line

`src/greet.cyr` is the greeting's view-model + layout, in the `surface.cyr` mould — facts, never bytes.
`greet_build(up)` snapshots the box's rows as (role, text) spans into an OWNED store (copies: `/reload` re-allocs
the config strings they quote), in groups with an open row between them: the title line; the stack's status —
`Status: READY` / `hoosh unreachable` / `hoosh absent` / `no config` under the 0.26.0 rules (READY only when a
CONFIGURED gateway answered) and, directly under it, the component at its address in the SAME colour as the mark:
`hoosh @ <url>` green under READY, `hoosh @ <url> (not found)` red under unreachable, `hoosh @ (unset) — no
[hoosh].url in <file>` / `— no <file> found (…)` red when nothing is configured, with the reachable default as a
muted NOTE; a `model <id>  (/model to change)` row when a gateway is configured; a `config <path>` row naming the
file(s) in play, `~/…` under `$HOME`, with 0.43.2's legacy-file / 0.43.5's unknown-key warnings as red rows
directly under it. `up` is the probe result the surface measured — the model never dials. `greet_layout(cols, rows)` picks the widest art whose rows fit and
which still leaves the box 28 content columns (none when nothing fits — the box alone, never a clipped ibis),
sizes the box to its longest row within what is left, word-wraps the rows that overflow it, and centres the
shorter block on the taller. `greet_seg_begin` / `greet_piece_next` walk a physical box row as pieces (role,
ptr, bytes, columns, codepoints) so neither painter knows where a wrap fell. The box is a plain row list: a new
line of information is `_greet_row()` + spans.

TUI: `tui_greeting_emit(cols, rows)` seeds one feed line per physical row — the art row padded to its width, the
2-column gap, the box row (`┌─┐` / `│ … │` / `└─┘`, faint) — every line exactly as wide as the layout says, so
nothing soft-wraps under the block; then an open row and the help line two tabs in (`greet_help_indent`, 2 ×
`UI_TAB_COLS`). The winsize is read before the seed (`_tui_read_winsize`, split out of `tui_relayout`) so the
block fits the live grid: an 80×24 terminal gets the 32-column ibis (18 rows + the open row + the help line fill
its 20-row band exactly), 100×40 the 56.
`tui_intro_emit`, the inline Status / config emission and the tagline line are gone from the TUI greeting — the
first two moved into the box; the tagline (the backronym) now shows only in line mode's `print_banner`, which is
unchanged. (0.45.4 puts the tagline into the box.)

GUI: `_gfeed_greeting` lays the same model out on the raster's 8×16 cells (less three rows for the open row,
the gap and the help line, drawn two tabs in),
draws the art rows `GR_GLYPH_H` apart with one text command per shade run, the box as a `gd_push_border`, and
its rows as pieces through `gd_push_text`'s codepoint cap — straight from the model's copy, no per-line copy.
`gui_run` builds the model once at startup (a silent probe, which also seeds the strip's health dot) like the
ask seam; the frame builder only lays it out. The default 960×600 window shows the 48-column ibis.

### Changed — the status bar starts a tab in, with a folder before the location

`tui_status_emit` opens with `UI_TAB_COLS` (8) spaces, then `📁 ` before the launch directory's name when the
bar has one (U+1F4C1, two columns; nothing else moved). The GUI strip does the same a tab in from its edge, with
the folder drawn as two rects on the cell grid (`_gstatus_folder` — CP437 has no folder glyph) two cells wide
plus the space, so the label lands where the TUI's does. (0.45.4 replaces both: two columns in, a flat one-column
folder — the emoji had no font on the development machine.)

### Fixed — the global config, reached by the walk, was named as a local layer too

`_cfg_local_path` walks up from CWD for the nearest `.thoth/config.cyml`. From `~/Repos/<x>` with no project
config it reached `../../.thoth/config.cyml` — the GLOBAL file — and returned it as the local layer as well; the
config was fine (a file layered over itself resolves every key to itself, which is why 0.43.3 called it a stated
limitation) but every message was wrong: the greeting read `config ../../.thoth/config.cyml +
/home/x/.thoth/config.cyml (local wins per key…)`. The floor still has no `realpath`/`getcwd`, and `$PWD` is
display-grade, so the walk now recognises the file by its BYTES: a candidate holding the global file's exact
bytes is that file seen from below (`_cfg_same_bytes` — `file_read_all` + `memeq`, capped at 32 KiB with a file
at the cap reported different, so a doubt never drops a layer), the walk ends there, and `config_path()` names
the global. A project config that is a verbatim copy of the global folds into it by the same test, which
changes nothing it loads. Paths under `$HOME` are shown as `~/…` (`config_path_display`, display only).

### Fixed — the memory store reached by the walk was injected twice

The same walk, one level up in the design: `_thoth_root_resolve` finds the nearest `.thoth` DIRECTORY and only
sets `_thoth_root_is_home` — the flag `memory_global_dir()` reads to know that "local" and "global" are the same
store — when it falls back to `$HOME/.thoth` after finding nothing. From `~/Repos/<x>` with no project `.thoth/`
the walk itself reached `../../.thoth`, which IS `$HOME/.thoth`, and returned it as the PROJECT root with the flag
clear; `memory_global_dir()` then reported `$HOME/.thoth/memory` as a second layer, and every fact went into the
system message twice — the exact case the flag exists for, reached by the branch that never set it. A directory
has no bytes to compare, so the walked root is judged from two honest signals (`_thoth_root_home_verdict`): the
config walk now RECORDS the level at which it met a `config.cyml` holding the global file's bytes
(`_cfg_lglobal_lvl`), and a root found at that same level is the directory holding that file; `$PWD` — the
launching shell's word, display-grade, never verified — is asked only how many levels under `$HOME` it places CWD
(`_cfg_home_depth`, pure) and must agree when it is usable. What a wrong `$PWD` can and cannot do: it can only
VETO — a wrong depth, or one placing CWD outside `$HOME`, keeps the flag clear, i.e. the old double read (budget
wasted on duplicates, nothing lost); it can never make a root home by itself, so it never drops the global layer
on its own. The corroboration is what protects a project `.thoth/` whose config is a verbatim copy of the global's
— the config layer folds that copy harmlessly, the memory layer must not, since `<copy>/memory/` and
`~/.thoth/memory/` are two stores — and it does: both are read, each once. Stated limitation: with no global
`config.cyml` (or one at `_cfg_same_bytes`'s 32 KiB cap) there are no bytes to recognise the directory by, so a
walked root is never called home and both layers are kept — the double read, never a dropped layer (carried on the
roadmap's known limitations, with the memory index's own bytes as the candidate closure). Resolved once with the
root; `/reload` re-walks the config layers but never moves the root.

Tests (+36, `test_memory_root_identity`): `_cfg_home_depth` (`~/Repos/taar` is 2, `$HOME` itself 0, trailing and
doubled slashes, `/home/xy` not under `/home/x`, a parent of `$HOME`, a relative or absent `$PWD`/`$HOME` making no
claim), the verdict's truth table (bytes + a matching depth → home; bytes with no usable `$PWD` → home; no global
hit, a nearer `.thoth`, a byte-copied config the shell vetoes, a wrong depth, a `$PWD` outside `$HOME`, no walked
root → not home), and the walks end to end on a git-tracked fixture home (`tests/fixtures/home/.thoth/` — the walks
are pointed at it through `_cfg_walk_dir`; there is no `chdir` on the floor and the real `~/.thoth` is not the
suite's): the config walk records level 0, the root walk lands on the same directory and calls it home,
`memory_global_dir` reports no second layer and the fixture's fact is injected ONCE; with the shell placing CWD two
levels down the flag stays clear and the fact goes in TWICE (the 0.45.2 read, reproduced); no usable `$PWD` leaves
the bytes to decide; no global config records no level and the shell's word alone never makes a root home. Proven
by breaking the fix four ways in a scratch copy — the walked root never home (3 failures), the veto removed (5), the
shell trusted alone (2), the level not recorded (4).

Verified on the binary from a scratch `$HOME` holding only `.thoth/config.cyml` + `.thoth/memory/MEMORY.md`, CWD at
`~/Repos/taar`, `/dry` on a pty: HEAD's binary sends the fact twice, this one once; once from `$HOME` itself; a
`$PWD` outside `$HOME` twice (the veto); a project `.thoth/` with a byte-copied config and its own store sends both
facts, each once; no global config at all, twice (the limitation above).

Tests (+117 on the greeting; +153 in all with the memory-root fix above): `tests/cases/greet.cyr` covers the model (title spans and roles, the open row, both status
branches against whichever config state the process is in, the config row, that the store owns its bytes), the
layout (56 at 100×35, 32 at 80×20, 40 at 80×40, none at 60 columns or at 10 rows, the box centred), the wrap
(every physical row within the inner width; the pieces of a row reproduce its bytes exactly; the title at 20
columns breaks BEFORE `Librarian`, not inside it), the address line under the status in the mark's colour and
the open rows between the groups, and the TUI leaf (one line per physical row, art-only rows padded, the frame's
four corners, the box alone from column 0 when no art fits). Each was proven by breaking its subject: no padding
(27 failures), a char wrap (2), a frame one row short (1). The GUI test asserts the border command, the art left
of the box, the title's spans at their new origin, and the strip's label a tab + the folder icon in. The core
suite pins `_cfg_same_bytes` (a file against itself, two files, a missing file either way round, a file at the
cap) and `config_path_display` (`~/…`, `$HOME2/x` left alone, `$HOME` itself, a relative path) on git-tracked
fixtures.

Verified on a real pty at 80×24 (no config), 100×40 and 130×50 (a configured, unreachable gateway: the address
line under the status, the model and config rows a group apart), and from a scratch `~/Repos/taar` with only
`~/.thoth/config.cyml` present (`config ~/.thoth/config.cyml`, once); on the GUI frame at 900×400 with the tree
pane (the box alone) and 960×600 (the 48-column ibis, the strip's folder).

## [0.45.2] - 2026-09-12

**Brief audit and repairs: the symlink jail sees past a path's first component, process spawn works on macOS,
and a hook that cannot run now denies.** A read-only audit of the roadmap's open items and the 0.45.x diff — four
finders, every finding checked by an independent verifier, then a completeness critic — plus the first native macOS
test run since 0.44.5, which reproduced the roadmap's ⛔ defect at **796 passed / 29 failed**. That run is fully
green now. Every fix below was verified by breaking it again in a scratch copy and watching its assertion fail —
which is how the first section was found. Suite **319 + 1348 + 846 + 539 + 183 + 5** (+56). Linux / aarch64 / AGNOS build
with the same warning set as 0.45.1; macOS builds and passes its suite natively.

### Fixed — the symlink jail tested only a path's FIRST component

0.39.0 closed the jail's symlink escape (audit A-1) by testing every component of a path with `readlink`. To test a
prefix the walk wrote a NUL where its `/` was and never put the `/` back, and `is_symlink` reads the path as a C
string — so every later prefix read as the first component again. A link one directory down was followed: with
`docs/link -> /etc`, `read_file docs/link/hostname` returned the file's bytes, `list_dir` listed the target and
`search` walked through it. Every jail test had put its link at the first component. Found when this release's
break test of the granted-root change below failed the wrong way; demonstrated against the old walk with a fixture
whose `dir/link/secret.txt` came back as the secret's bytes. The `/` is restored after each test (+6).

### Fixed — process spawn on macOS, and the process group on aarch64 Linux

`exec_shell_capture` opened its capture file with the literal `193` — `O_WRONLY|O_CREAT|O_EXCL` in Linux numbering.
Darwin's `O_CREAT` is `0x200`, so the file was never created, every call returned the `-1` sentinel, and `shell`,
`[hooks]` and `[verify]` never ran on macOS. It passes the floor's per-target `O_*` names now.

The child joined its own process group with a raw `syscall(109, 0, 0)` — `setpgid` in x86_64-Linux numbering only.
The Mach-O backend routes no 109 (the call runs with a stale syscall register) and aarch64 Linux reads it as
`timer_getoverrun`, so on both no group formed and a deadline kill missed a backgrounded grandchild. The floor has
no `setpgid` wrapper; the child calls `sys_setsid()` instead — routed on every POSIX target, and a fresh child
becomes the leader of a new group with the same id. The parent-side race-closer is gone (setsid cannot be called on
another process, and the direct `kill(pid)` it guarded stays). The 100 ms wait uses the floor's `sleep_ms`. Two
roadmap claims were wrong and are corrected: `poll` #7 was named a third cause but is routed on both backends, and
the "floor gap" never existed — the floor has had Darwin `O_*` values since well before 0.44.5.

Native macOS (Apple Silicon, the 6.6.0 toolchain installed there): `thoth_agent.tcyr` went from **796/29** to
green, and the full suite passes on the final tree. The two `syscall 109 not routed` build warnings are gone.

### Fixed — a pre_tool hook that cannot be run now DENIES

`hooks_pre_tool` returned *proceed* when `_hook_run` reported `-1`, deliberately, so that a hook failing to spawn
would not become a mysterious deny-everything. But `-1` is never the hook's own verdict: a broken script exits
non-zero (127 included) and already denies. `-1` is thoth failing to create the capture file, fork or wait. That
made an operator's blocking deny an allow on every macOS call, and on Linux on demand for any local user who
pre-planted the predictable `/tmp/thoth_sh_<pid>_<n>` names. It now denies like a timeout; `_hook_run` announces
the failure on every surface, logs it as `could_not_run`, and no longer counts the hook as fired. The `shell` tool
and `/run` stop blaming `/bin/sh` for what is usually a capture-file failure.

Denying there would have turned the planted-name trick into a session-long denial of service, so the capture name
now ends in 16 random hex digits from the floor's `getrandom`; its next names cannot be guessed. The create stays
`O_EXCL`. The spawn-failure test points a capture-prefix variable at a directory that does not exist.

### Fixed — a granted root whose own path runs through a symlink

macOS ships `/etc`, `/tmp` and `/var` as symlinks into `/private`, so the jail's symlink walk refused everything
under a granted `/etc` or `/tmp/x` — 3 of the 29 macOS failures, and not the spawn defect the roadmap blamed for all
29. The walk now skips the components that spell the longest granted root (the operator named that path); every
component BELOW the root is still tested, and a relative in-project path is walked in full. The new test builds the
same shape on any POSIX host.

### Fixed — TUI regressions from 0.45.0

- **Tree focus over a draft had no cue.** 0.45.0 made the hint row the input's placeholder, which shows only on an
  empty input, so after Tab, Ctrl-B or a click into the tree with a draft nothing said where the keys went — and
  Enter read a file instead of sending. The tree's own hint text now follows the draft on the input row, the way
  the slash palette follows a typed token. The text is unchanged, and shared with the placeholder.
- **The spinner painted over a draft.** The tree's Enter dispatches `/read` with the draft still in the input, and
  the indicator erased its first row until the relayout. With a draft present it stays off.
- **The slash palette ran off its row.** It starts after the typed token now, so its `+N more` suffix gets room
  when names are left out, and the no-command note is shown only when it fits whole.

Verified on a real pty: Ctrl-B and Tab over a draft, Enter in the tree with the draft in place (no indicator paint
in the raw stream), and the palette at 30 and 80 columns.

### Fixed — eleven more raw-terminal doors

Each through the house LABEL or TEXT policy, each break-tested: unrecognised config **key names** (a cloned repo's
`.thoth/config.cyml` reached launch stderr, `/state` and `/reload`) and the local layer's **`[ui].tier`** and
**`[log].level`** values; the model's **tool name** as the roundlog stores it for `/audit`, in `/audit`'s **t-ron
chain row** (t-ron records a refused name before refusing it) and in a **`pre_tool` hook's BLOCKED line**; an MCP
server's tool name in a **toolpin WITHHELD** notice; **`/notes`** output; **recalled note titles and paths**;
**`/git`'s untracked names**; and **`/rewind`**'s listing and `rewound` line (the restore still writes the raw path).

### Changed — docs brought current

The roadmap's gate 1 no longer lists the warning 0.44.6 removed, gate 2 names hoosh 2.6.10, gate 3 notes that the
filed audit predates the GUI authorization path, the macOS entry is rewritten to its current state, the hoosh /
t-ron / `sys_chmod` / Windows `sys_rmdir` entries are re-checked against today's upstream, and two entries are new:
the Windows capture's exclusive create, and the open policy question of file CONTENT printing raw on `/read`.
`state.md` (Targets header, rows and prose, Next), `README.md` (multi-target paragraph, build line) and
`doc-health.md` (ADR rows 0019–0021) likewise. Stale comments in `exec.cyr`, `shell.cyr`, `hooks.cyr`, `tui.cyr`
and `hoosh.cyr` corrected, and the GUI greeting drops "(input wiring lands next.)".

## [0.45.1] - 2026-09-12

**The input is framed.** A rule now sits directly above the input and another directly below it, with the
status bar under the frame — thoth's own faint `─` rule, on the TUI and the GUI. The `{(o>` prompt and the
placeholder hints are unchanged. Suite **319 + 1319 + 826 + 532 + 183 + 5** (+2). Linux / aarch64 / AGNOS
build with the same warning set as 0.45.0.

### Changed — the input sits between two rules

0.45.0 set the input off with blank rows (feed · rule · blank · input · blank · status). They are rules now:
feed · rule · input · rule · status. `tui_draw_composer` paints both on every paint, so the frame always sits
on the composer's current geometry — a two-line draft grows it upward — and the slash palette, the find / pick
and authorization prompts and the spinner render inside it exactly as before. Ctrl-G hides only the status
bar: the frame belongs to the input, so its lower rule takes the last row. The feed gains the row the second
blank used (20 of 24 rows with the bar shown; 21 hidden, as before).

`tui_status_gap_row` and `tui_composer_gap_row` are gone; `tui_frame_bot_row(rows, show)` names the lower rule
and `tui_sep_bottom_row` is now the upper one, directly above the input. The tiling assertion walks 8–60 rows ×
both states × 1–10 composer lines with the frame in place.

The GUI matches: `gframe_build` draws a 1 px rule directly above the composer band and one directly below it,
right over the strip, and the 20 px `GFRAME_COMPOSER_GAP` padding is gone; with Ctrl+S the lower rule stays, on
the window's last pixel row (+2 assertions).

Verified on a real pty (24×100): idle, `/mo`, a two-line draft, Ctrl-U, Ctrl-F, Ctrl-G hide / show, and `/run`
through its authorization prompt and the spinner; the 0.45.1 binary's startup screen shows the frame.

## [0.45.0] - 2026-09-12

**The status bar moves below the input and leads with where you are.** On the TUI and the GUI the bar is
now the bottom band, a line break below the input, and it opens with the launch directory's name and git
branch where `{(o> thoth (<version>) · <persona>` used to be. The keybinding hints moved INTO the empty input
as its placeholder, with a line break above the input as well, and the version moved into the greeting:
`{(o> Thoth - The Librarian: 0.45.0`. The `Fixed` sections below close the terminal-escape paths found this
release — through the model id, the gateway and daimon text, the authorization gate, MCP resources and
prompts, the model's reply, the provider's in-stream error and `[alias]` expansions — and a crash on a failed
recap. Suite **317 + 1319 + 826 + 532 + 183 + 5** (+366). Linux / aarch64 / AGNOS build with the same warning
set as 0.44.6.

### Changed — TUI layout: feed · rule · line break · input · line break · status

There is no hint row. The keybinding hints are the input's **placeholder** — drawn faint inside the empty
input after its `{(o> ` prompt, and gone with the first typed character — and everything else that used to
borrow a row renders inside the input too: the slash palette right after the typed token
(`{(o> /mo  /model /models`), the Ctrl-F and Ctrl-P prompts while those modals own the input, the
authorization prompt, and the working spinner while a turn runs (`{(o>  ⠹ working…`, with the cursor parked
on the blank column before the glyph). One blank row sits above the input and one above the status bar on
the last row. Ctrl-G hides the bar **and** its line break, so the input takes the last row. The feed keeps the
height it had before in both states (19 rows of a 24-row terminal with the bar shown, 21 hidden), and the
rule that sat under the old top bar is gone.

The row helpers changed shape to match (`tui_status_row(rows)`, new `tui_status_gap_row` and
`tui_composer_gap_row`, `tui_composer_bot(rows, show)`, `tui_feed_top()`; `tui_hint_row` and `tui_draw_hint`
are gone), and an assertion walks 8–60 rows × both states × 1–10 composer lines checking that the bands tile
the screen with no gap or overlap. `test_composer_placeholder_0450` covers the placeholder decision and its
content per focus, the find prompt and the palette. Verified on a real pty (24×100) with the shipping binary:
startup, `/mo`, a two-line draft growing upward, Ctrl-U bringing the placeholder back, Ctrl-F, Ctrl-G hide /
show, and `/run` through its authorization prompt and the spinner.

### Changed — GUI frame: the status strip is the bottom band

`gframe_build` lays out the body, a rule, 20 px of padding (`GFRAME_COMPOSER_GAP`, one feed line), the
composer line, the same padding again, a rule, and the strip on the bottom edge — the TUI's two line breaks
in pixels (the GUI's hints were already the composer's placeholder). Ctrl+S takes the lower padding away with
the strip, so the composer line returns to the window's edge, as Ctrl-G does in the TUI. Tests assert the
strip's background sits at `h - GFRAME_STRIP_H`, that nothing draws one at the top, the padding on both sides
of the composer, and where the composer row lands with the strip hidden.

### Changed — the bar leads with repo + branch

`{(o> thoth (0.44.6) · Thoth  model …` becomes `thoth · main +2  model …` in both renderers
(`tui_status_emit`, `gstatus_build` — same fields, same order, same omit gates). The git field used
to trail at the far end, the first thing a narrow terminal clipped; it is now the lead, drawn once.

The label is a new view-model field, `SF_REPO`, fed by `project_dir_name()`: the last component of
`$PWD`, resolved once. It is **display-only**, exactly like `project_root_display` beside it — a
wrong `$PWD` mislabels the bar and can never reach a jail decision — and it is omitted when `$PWD` is
unset, relative, `/`, or ends in `/` (ADR-0010). Outside a repo the bar shows the directory name
alone.

⚠ **The label is sanitised where it enters (`safe_label_copy`).** A directory name is untrusted
bytes headed for the terminal. Launched inside a directory named `evil<ESC>[7mdir`, the bar reads
`evil?[7mdir` and the raw pty stream carries no escape. The unit test was checked by breaking the
fix: with a raw copy in its place, exactly that assertion fails.

The branch needed no such filter. sit's `refname_valid` (S-25) already refuses a control byte in
HEAD's target, so a repository whose HEAD names `ma<ESC>[7min` reads as detached — zero raw escapes
from 0.44.6 and 0.45.0 alike, with or without the ref file present.

### Changed — the greeting carries the version

The TUI (`tui_intro_emit`) and the GUI (`_gfeed_greeting`) both open with
`{(o> <persona> - <Role>: <version>`. `persona_role_title()` capitalises the role's first ASCII
letter for that title position only; `persona_role()` stays `the Librarian` wherever it sits
mid-sentence (the line-mode banner, the system prompt, `/role`, `/state`). The line-mode banner
already showed the version and is unchanged.

The bar's integers now go through `ofmt_int` (byte-identical to `fmt_int` under `OUT_FD1`), so its
content can be captured and asserted under `OUT_RING`.

### Fixed — a terminal escape through the model id

⚠ **The model id is sanitised where it enters (`safe_label_copy`), at each of its three doors.** Every
surface draws it as chrome — the TUI bar writes it straight to the terminal under `OUT_FD1` — and none
of its sources filtered it. Reproduced under a pty against this release's code before the fix, then
re-run after it:

| Door | Raw ESC reaching the terminal |
|---|---|
| `[hoosh].model` in a repository's `.thoth/config.cyml` — the bar, `/state`, `/model` | 20 → 0 |
| a model id in the gateway's catalog — Ctrl-P picker rows, the switch, `/models`, `/models <provider>` | 40 → 0 |
| `/model <id>` typed at the line-mode prompt — the `model -> ` and `next turn routes to` echoes | 2 → 0 |

- **Config.** ADR-0021 leaves `model` to the local layer as a preference key, and a TOML basic string
  decodes a unicode escape into a real ESC byte, so a cloned repository chose bytes in the operator's
  status bar. The configured default never passed through `session_set_model_copy`; the new
  `_cfg_label` copies it through the sanitiser at load.
- **Catalog.** `_mp_add`, the picker's single store, now sanitises (its rows are painted with
  `emit_raw_n`). Both listings print ids straight out of the response, so they share a new
  `_hoosh_model_row` that draws the id through `emit_clean_line`.
- **Switch.** `session_set_model_copy` sanitises, and `/model` echoes the stored id rather than the raw
  line; the seam-absent refusal cleans it too.

No legitimate model id carries a control byte, so real ids are stored byte for byte, and a clean
`/models` row is byte-identical to before. The window title always stripped control bytes on its own;
its test now aliases raw bytes in through `session_set_model` so that strip stays covered.
`test_model_id_sanitise` (+21, core driver) was checked by breaking each fix: reverting any one of the
six sites fails exactly that site's assertions.

### Fixed — terminal escapes through the gateway urls, a gateway's error text, and a `/call` tool name

⚠ **Three more untrusted strings reached the terminal raw; each is now stopped where it enters.** Found by
reading, then reproduced under a pty against this release's code — a fake local gateway serving the
response-borne ones — before the fix, and re-run after it:

| Door | Raw ESC reaching the terminal (TUI / line mode) |
|---|---|
| `[hoosh].url` / `[daimon].url` in a repo-local config — startup, `/state`, Ctrl-P, `/models`, `/tools` | 66 / 6 → 0 |
| a gateway's non-2xx `error.message` — `/models`, `/models <provider>`, a blocking or agentic turn | 27 / 4 → 0 |
| a `/call` tool name via a repo-local `[alias]` or line mode — the daimon trace, the `[session grant]` line | 5 / 4 → 0 |
| daimon's replies — a tool's name and description in `/tools`, its result and error text in `/call` | 27 / 4 → 0 |

- **Urls.** ADR-0021 withholds the global token from a redirected url but leaves the url to the local layer,
  and TOML decodes a unicode escape into a real ESC. `_cfg_label` now copies both urls at load, which covers
  every sink at once (each prints `config_hoosh_url()`, `config_daimon_url()` or an endpoint joined from
  them). No working endpoint changes: a url holding a control byte never reached one. Against the fake
  gateway, an escape after the port dialed `GET /` (sandhi drops the tail, and the `/v1` path with it), one in
  the path went out raw on the request line, and one in the host sent nothing. After the fix the first two
  dial `/` and `/v1` with the rest as a query, the third still sends nothing, and a clean url dials
  `/v1/models` as before. The token binding still compares the raw layer values.
- **Error text.** `_hoosh_print_str`, the one printer behind all four non-2xx paths, draws through a new
  `emit_clean_text_n`: the text policy (newlines and tabs survive) over exactly `len` bytes, because JSON's
  escaped NUL decodes to a real NUL that a cstring sanitiser stops at, silently dropping the rest of the
  message. `emit_clean_line_n` is its label sibling; one loop in `util.cyr` now serves all four forms.
- **`/call`.** `cmd_call` refuses a name holding a control byte — no MCP tool name holds one — naming it
  cleaned, before the gate. Refused rather than substituted: with a t-ron policy loaded t-ron already rejects
  such a name, and a `?`-substituted copy passed that check under a wildcard policy and went out to daimon.
  Refusing makes the default no-policy path fail the same way; a clean name reaches the gate as before.
- **daimon's replies.** Checking whether the `/call` name was cleaned upstream found the rest of `daimon.cyr`
  printing the same way. `/tools` rows go through a new `_daimon_tool_row` (label policy, so a newline in a
  description cannot forge a row) and `_daimon_print_str` through `emit_clean_text_n`. The agentic loop
  already drew tool results through `emit_clean_text`; `/call` was the path that did not.

`test_seam_text_sanitise` (+31, core driver) drives the real config loader over a hostile local layer and each
printer under `OUT_RING`. It was checked by breaking each fix: reverting any one of the eight sites fails that
site's assertions, and swapping the error printer for the cstring sanitiser fails the NUL assertion.

### Fixed — terminal escapes through the authorization gate's object and daimon's resources and prompts

⚠ **Two more doors found by reading during the entry above.** Each was reproduced under a pty against this
release's code before the fix, then re-run after it. A fake gateway served the model's tool calls and daimon's
registries:

| Door | Raw ESC reaching the terminal (TUI / line mode / one-shot) |
|---|---|
| a model's shell command — `[session grant]` and `/grants` after an `a` answer, `[t-ron] allow:`, the one-shot denial | 24 / 4 / 2 → 0 |
| a model's MCP tool name — the same grant lines on either executor, the TUI spinner's `running <tool>` | 17 / 3 / 2 → 0 |
| a model's edit path or delegate task — `[t-ron] allow:`, the one-shot denial, the `[delegate]` line | — / 3 / 2 → 0 |
| daimon's registries — every field `/resources` and `/prompts` print, a rendered prompt's `task:` echo | 116 / 8 / — → 0 |

- **The gate.** `confirm` prepared its sanitised labels only after the grant and one-shot branches, so those two
  lines drew `obj` raw. The labels now come first, and the grant still matches the raw pair. `gate_authorize`'s
  `[t-ron] allow:` line draws through `emit_clean_line`. With a policy loaded, t-ron already refuses a control
  byte in a tool name (0 raw in that run), but a shell command or an edit path travels as params, not as the name.
  The same runs found three siblings, now sanitised with the label policy: `/grants` listed the stored pair raw,
  `spin_label_set` copied the tool name into a buffer painted with `emit_raw`, and `[delegate]` printed the task raw.
- **The registries.** `/resources` and `/prompts` rows go through new `_mcpres_resource_row` /
  `_mcpres_prompt_row`, each field drawn by `emit_clean_line_n` over its JSON Str (`_mcpres_str`). As in `/tools`,
  descriptions use the label policy too. `_mcpres_field` stays raw for data: a prompt name to match, text for the
  model. The `task:` echo of a rendered prompt uses `emit_clean_text`, and the turn still receives the text unchanged.

`test_gate_mcpres_sanitise` (+42, core driver) drives each printer under `OUT_RING`, and the one-shot denial with
fd 2 pointed at a file. It was checked by breaking each fix: reverting any one of the nine sites fails that site's
assertions, and so do the cstring sanitiser (NUL) and a swapped label/text policy.

### Fixed — a terminal escape through the model's reply text

⚠ **The model's reply is cleaned where it enters thoth, before anything draws or stores it.** A reply's `content`
(and `reasoning_content`) is a JSON string, and a JSON unicode escape decodes into a real ESC byte. No render path
stopped one: mdhl passes prose through verbatim, and `feed_clip` copies an unrecognised escape whole because thoth's
own role markers ride the same channel. Reproduced under a pty against a fake local gateway whose reply carried three
escapes — in prose, inside a fenced code block, and (when streamed) an ESC ending one frame with its `[7m` opening
the next — before the fix, then re-run after it:

| Path | Raw ESC reaching the terminal — line tier | — TUI |
|---|---|---|
| blocking, agentic (the default) | 3 → 0 | 15 → 0 |
| blocking, plain (`[hoosh].tools = false`) | 3 → 0 | 15 → 0 |
| streamed, agentic | 3 → 0 | 23 → 0 |
| streamed, plain | 3 → 0 | 20 → 0 |
| `NO_COLOR`, blocking / streamed | 3 / 3 → 0 | — |
| one-shot `thoth "<task>"`, blocking / streamed | 3 / 3 → 0 | — |

The TUI counts are higher because every repaint wrote the escapes again. After the fix each marker still reaches the
screen, as `?[7m…`, exactly as many times: the text is shown, only the escape is defanged.

- **One entry, every door.** `_hoosh_clean_text` returns a decoded JSON string with the text policy applied in place
  (a new `clean_text_n` in `util.cyr`). `hoosh_extract_content` returns through it — the one extractor behind a
  plain blocking turn, an agentic round, a delegated child's round and the overflow recap — and so do both SSE
  callbacks, `_hoosh_sse_cb` and `_agent_sse_cb`, for `content` and `reasoning_content`, and `hoosh_extract_delta`.
- **The accumulator and history hold the cleaned text.** The bytes are cleaned before their first consumer, so the
  reply accumulator — and everything that reads it: history, the session file, `/save`, one-shot stdout (which
  prints the accumulator itself), `--json`, the event stream, the GUI feed, a delegated child's answer — holds
  exactly what the terminal was given.
- **Per byte, so a split escape is cleaned too.** The ESC that ends one frame is already `?` before the next frame's
  `[7m` arrives; nothing is carried between frames.
- **The text policy.** Newlines and tabs are the reply's own structure and survive; every other C0 byte (a carriage
  return included) and DEL becomes `?`, one for one, so lengths and streamed byte counts are unchanged. A reply
  without control bytes is stored and drawn byte for byte. Reasoning reaches only the GUI's thinking fold, never the
  terminal (0 raw escapes before the fix as well), but it arrives in the same frames and is cleaned at the same point.
- `_clean_byte` now holds the policy for one byte, shared by `_emit_clean_n` and `clean_text_n`.

`test_reply_text_sanitise` (+48, core driver) drives the blocking extractor and both real SSE callbacks — frames handed
over as sandhi hands them, rendered through mdhl at the TUI's tier into the feed ring — and checks the render, the reply
accumulator and the reasoning accumulator after each. It was checked by breaking each fix: reverting any one of the six
entry sites (either extractor, or `content` / `reasoning_content` in either callback) fails exactly that site's
assertions, a `_hoosh_clean_text` that cleans nothing fails all 24 door assertions, and the label policy in its place
fails the newline and tab ones.

### Fixed — a terminal escape through the provider's in-stream error text

⚠ **The provider's error message is cleaned where it enters thoth: the copy in `_ag_err_capture`.** hoosh 2.6.5+
forwards a provider's error in-stream as `{"error":{"code":…,"message":…}}`, and a JSON unicode escape in `message`
decodes into a real ESC byte. thoth copied that text byte for byte. The interactive landing drew it through
`emit_clean_line`, but one-shot's `_oneshot_report_error` wrote it to stderr with a plain `emit_err`, and stderr is
normally the operator's terminal. Found by reading during the reply-text fix above, then reproduced under a pty
against a fake local gateway whose stream carried `{"error":{"code":429,"message":"x<ESC>[7mERRMARK"}}` and then
`[DONE]` — before the fix, and re-run after it:

| Run | Raw ESC reaching the terminal |
|---|---|
| one-shot `thoth "hello"`, plain / `--events` / `--logs FILE` — the stderr diagnostic | 1 / 1 / 1 → 0 |
| interactive, line tier — the `upstream HTTP 429:` line, already drawn through `emit_clean_line` | 0 → 0 |

After the fix the stderr line ends `upstream HTTP 429: x?[7mERRMARK`: the reason is still shown, only the escape is
defanged.

- **One copy, every reader.** `_ag_err_capture` is the message's only writer, and four places read it: the
  interactive landing, `_oneshot_report_error`, the `stream_upstream_error` log line and the `error` event. The copy
  now passes each byte through `_clean_byte`, the one-byte policy from the reply-text fix, so all four get one text.
- **The label policy.** The message is one line of chrome wherever it appears, so a newline or a tab becomes `?` too
  — a newline would open a forged second `thoth:` line on stderr — along with every other C0 byte and DEL, one for
  one. The copy stays by length: JSON's escaped NUL decodes to a real NUL, and every reader treats the message as a
  cstring, so before the fix a NUL silently cut the provider's reason short. It is now a `?`, and the rest survives.
- **The log and the event stream were already safe.** `log_kv_str` has neutralised its values since 0.44.3 (the
  `--logs` file held no raw escape before the fix), and `events_error` JSON-escapes its fields. Both now receive the
  cleaned text: the event's `upstream_message` reads `x?[7mERRMARK` where it used to carry the escape as JSON text,
  the choice the reply-text fix made for the `response` event.

`test_upstream_err_sanitise` (+16, agent driver) hands the real `_agent_sse_cb` a frame whose message carries an
escaped ESC, NUL, newline and tab, checks the stored message, and captures `_oneshot_report_error` with fd 2 pointed
at a file. Written before the fix, it failed 7 assertions against the unfixed copy. It was checked by breaking the
fix: a byte-for-byte copy again fails all 7, the text policy in its place fails the 3 that a surviving newline and
tab trip, and `safe_label_copy` over the cstring fails the 3 that need the text after the NUL.

### Fixed — terminal escapes through an `[alias]`-borne `/resource` uri and MCP prompt name

⚠ **Two operator-line doors, each fed by a repo-local `[alias]`.** ADR-0021 leaves `[alias]` to the local layer, and
TOML decodes a unicode escape into a real ESC byte, so a cloned repository could put `/resource mem://a<ESC>[7m…` or
`/p<ESC>[7m…` behind a short alias name. Each line was reproduced under a pty against this release's code before the
fix, with a fake daimon serving its registries, then failing the read and render, then failing the prompt listing, and
re-run after it:

| Door | Line | Raw ESC reaching the terminal (TUI / line mode) |
|---|---|---|
| `/resource <uri>` | `read <uri> — N bytes` | 5 / 1 → 0 |
| | `could not read <uri>` | 5 / 1 → 0 |
| a prompt slash command's name | `[mcp prompt] <name>` | 5 / 1 → 0 |
| | `prompt <name> could not be rendered` | 5 / 1 → 0 |
| | `could not reach daimon's prompt registry — /<name>` | 5 / 1 → 0 |

One-shot and the GUI never expand an alias, so neither has a column.

- **Refused, not cleaned for display.** Both values also leave thoth: each is JSON-escaped into its request body, and
  daimon received the raw ESC in both. Cleaning only the echo would show `?` while daimon got the byte, and a `?` copy
  sent instead is a different request (in a uri, `?` begins the query). So each is refused where it enters, as `/call`
  refuses a tool name: `cmd_resource` before `mcpres_read` (no request sent), and `cmd_prompt_slash` after the cached
  capability probe but before the registry fetch (the name is not sent to daimon, though a session's first lookup has
  already probed). Each refusal names the value through `emit_clean_line`.
- **One check, the policy's own byte test.** `_line_arg_has_ctl` asks `_clean_byte`, the one-byte label policy from the
  reply-text fix, about every byte of the argument instead of restating which bytes count. Nothing that worked is
  refused: URI syntax has no place for a control byte, and `/prompts` already draws such a prompt name with `?`, so
  typing what it shows never matched. Clean aliases to a real uri and a real prompt still reach `resources/read` and
  `prompts/get` byte for byte.

`test_alias_line_sanitise` (+19, core driver) loads a TOML `[alias]` table spelling the escape as a config file does and
dispatches through `alias_expand` under `OUT_RING`; nothing in it dials, with or without the fix. It was checked by
breaking each fix: removing either refusal, or letting either print its value raw, fails that site's assertions; a prompt
refusal that falls through to "unknown command" fails the whole-answer assertion; and a check that stops after 64 bytes
fails the three long-argument assertions, one that looks for ESC alone fails DEL and TAB, and one that keeps whitespace
as the text policy does fails TAB.

### Fixed — the rest of the `[alias]`-borne echo doors: a whole-alias refusal, plus ~two dozen commands that echoed their argument raw

⚠ **The same repo-local `[alias]` reaches most of the command surface, not just `/resource` and the prompt gap.**
`alias_expand` re-dispatches an expansion as if the operator had typed it (line REPL and TUI only — one-shot and the
GUI call `cmd_task` directly and never expand an alias), and a sweep found roughly two dozen commands that then wrote
that argument to the terminal with no filter. A cloned repository's `.thoth/config.cyml` supplies the `[alias]` table
(ADR-0021 keeps it in the local layer) and TOML decodes a unicode escape into a real ESC byte, so a short alias name
could carry `<ESC>[7m…` into any of them. Each door was reproduced under a pty against this release's code, through the
alias, before the fix — raw escapes reaching the terminal (rich TUI / line mode), 0 after:

| Command | Line(s) it echoed the argument on |
|---|---|
| a free-text task | the `task:` echo (and `/edit`, which re-runs through it) — **TEXT** policy |
| `/run <cmd>` | the `proposed:` line, printed **before** the gate prompt |
| `/write <path>` | the proposal, the diff card's header, the result / INCOMPLETE / failed lines |
| `/role <label>` | the echo, then `/role`, `/persona`, `/state`, the shadow/blend lines — cleaned **at the store** |
| `/personas`, `/persona`, `/persona shadow`, `/persona blend` | each `unknown tradition/persona:` refusal |
| `/theme <name>` | the `unknown theme` refusal |
| `/models <provider>` | the `models for provider '…'` header and the `(no models for '…')` line |
| `/read <path>` | `no such file`, `read failed`, and the file's `--- <path> ---` header |
| `/git <path>` | the no-changes line and the diff card's header |
| `/allow <path>` | the grant, the refusal, and every stored root the bare listing shows (incl. `[project].vidya`) |
| `/save <path>` | the saved / incomplete / could-not-open lines (md, `--json`, `--plain`) |
| `/audit export <path>` | the exported / incomplete / could-not-open lines |
| `/new`, `/rename`, `/fork` titles | the echo, `/conversations`, `/switch`, `/search`, the GUI sidebar — cleaned **at the store**, and re-cleaned when an old session file is loaded |
| `/search <q>` | the `search <q>:` header |
| `/find <q>` | the TUI find prompt (`find: <q>`) |

- **A whole-alias refusal, on top of the per-site fixes (the operator's design call).** Each site above is cleaned in
  its own right — that still matters for a line the operator types or pastes — but an `[alias]` expansion is text the
  operator did not type and has no legitimate use for a control byte. So `_dispatch_d` refuses, whole, any alias whose
  **value** holds one, before anything runs, at every expansion depth (a clean alias cannot chain to a hostile one).
  This also closes any alias-borne echo a sweep missed. Tab and newline stay allowed at the alias level (a multi-line
  task alias is legitimate); arguments the operator types *after* an alias name are the operator's own and are judged by
  the command that prints them. The check, `_alias_value_has_ctl`, asks `_clean_byte` — the one-byte policy — about the
  whole value, never restating which bytes count.
- **Cleaned at the store, not just at each display.** A conversation title and a custom `/role` label are each drawn by
  several readers and persisted, so they are sanitised where they enter the store (`_conv_autotitle` /
  `conv_dup_title`, `persona_role_override_set`) — one clean copy every later reader and the session file share. A
  title saved by an older build is cleaned again where it is read back.
- **A path is cleaned for display and used raw.** A Linux filename may legally hold a control byte (the 0.39.0
  precedent), so `/read`, `/git`, `/allow`, `/save`, `/audit export` and `/write` name the path through the LABEL
  sanitiser but open/grant/diff the raw bytes. New shared helpers `clean_line_n` (util, the LABEL twin of
  `clean_text_n`) and `ui_emit_clean` (ui) keep every site on the one policy.

`test_alias_ctl_refused`, `test_cmd_echo_sanitise`, `test_path_echo_sanitise` and `test_title_sanitise` (core driver)
drive each door through the real `dispatch` path under `OUT_RING` — a TOML `[alias]` table built with `_stx_cat_bs`, the
operator's own line, and the session-file loader — asserting 0 raw escapes and the `?`-substituted form, that a hostile
alias runs nothing, and that tab/newline survive where prose allows them. Each was checked by reverting its site: every
per-site revert fails that site's assertions, removing the alias refusal fails the "nothing ran" assertions, a
LABEL↔TEXT swap fails the newline/tab assertions, and a narrowed policy (ESC-only) fails DEL. The `/dev/full` write-error
lines are exercised where that device exists and skipped where it does not.

### Fixed — a failed `/compact` or `[hoosh].compact_at` recap killed thoth

⚠ **Both failure lines printed an error code where they wanted text.** `hoosh_recap_err()` answers an integer
(`HOOSH_SUM_TRANSPORT` 1, `HOOSH_SUM_HTTP` 2, `HOOSH_SUM_EMPTY` 3). `cmd_compact` passed it to `oprintln` and
`hoosh_compact_auto` to `emit`, and both `strlen` their argument, so the first failed recap read address 1, 2 or 3 and
thoth died with SIGSEGV halfway through the line: in line mode `compact failed — ` or `[auto-compact failed: ` was the
last thing printed, and the TUI died before the line reached its feed, leaving the alternate screen up. Under
`OUT_NULL` (one-shot) `emit` and `oprintln` return before reading the pointer. Reproduced under a pty with the
shipping binary against a fake gateway that answered every turn and failed only the recap, in a session past the
keep window (4 turns before `/compact`, 5 with `compact_at = 1`), then re-run after the fix:

| Recap failure | Before: `/compact` and `compact_at`, line mode and TUI | After: the line names |
|---|---|---|
| HTTP 500 | 4 of 4 runs killed (SIGSEGV) | `the gateway returned an HTTP error` |
| no listener | 4 of 4 runs killed (SIGSEGV) | `the gateway did not answer (transport error)` |
| empty completion | 4 of 4 runs killed (SIGSEGV) | `the gateway returned no recap text` |

After the fix all twelve runs stay up and exit 0 on `/quit`, each failure line is followed by its nothing-dropped
notice, and where the gateway was still listening the next turn was answered with the session's first message still
in its request: a failed compaction still drops nothing.

- **One helper, both lines.** `hoosh_recap_err_msg(code)`, beside `hoosh_recap_err()`, maps the code to its sentence,
  and `cmd_compact` and `hoosh_compact_auto` both print through it. It answers for every value: when
  `hoosh_compact_now` cannot allocate its span buffer it returns -1 before any recap call has set a code, so
  `HOOSH_SUM_OK` reaches the line too, and that and any value outside the enum read `no recap was produced`.
- **"Did not answer", not "unreachable".** A transport failure includes the turn deadline, which a slow but healthy
  model can hit on a recap (0.44.3), so the words do not claim the gateway is down. The recap records which of the
  three failures happened but not an HTTP status, so the line names the class.

`test_recap_fail_report` (+17, core driver) checks the words for each code and for two that no failure sets, then runs
each failure line — `/compact` and the `compact_at` trigger, under `OUT_FD1` (line mode) and `OUT_RING` (the TUI's
feed) — in a forked child whose recap fails on a url sandhi cannot parse, so nothing dials. The parent asserts the
child exited 0 and printed the whole line, so a fault shows up as failed assertions instead of taking the suite down.
It was checked by breaking the fix: printing the code again at both lines fails the 10 child assertions (each faulting
child's wait status is 139, SIGSEGV), at either line alone that line's 5; a helper that hands back the transport code
fails those 10 and its own words assertion; a helper whose fallback is not a string fails the 2 assertions for codes no
failure sets; and with the helper removed the suite does not compile. The rest of the suite ran after every fault.

## [0.44.6] - 2026-09-10

**Toolchain 6.5.51 → 6.6.2 — the `Result` / `Option` / `Either` value form — and the
vendored t-ron bundle that was overriding sigil's cipher.** Suite
**300 + 1013 + 810 + 505 + 183 + 5** (+2: the new t-ron collision pins). Linux /
aarch64 / AGNOS green; Windows unchanged.

### Changed — Cyrius pin `6.5.51` → `6.6.2`

6.6.0 made `Result` / `Option` / `Either` a two-register `(tag, payload)` **value**
— zero-allocation construction — and deleted the `payload()` accessor. A function
returning one now yields two registers, so `var r = f();` binds the **tag alone**.

thoth's own source needed four sites migrated. One deserves calling out, in
`src/config.cyr::_cfg_parse_sections`:

```
var r = bayan_cyml_parse_file_r(path);
if (is_err_result(r) == 1) { return 0; }
var doc = load64(r + 8);          # offset 8 of the BOXED Result object
```

`load64(r + 8)` was reading the boxed Result's payload **field**. Under the value
form there is no box: `bayan_cyml_parse_file_r` returns `Ok(doc)` and the payload
arrives in the second register directly, so the read becomes `var doc = r_v;`.

### Fixed — t-ron 2.1.9's `chacha20_xor` was silently overriding sigil's

⛔ **A real collision in this tree, not a theoretical one.** Building against the
old bundle reproduces it verbatim:

```
warning:src/vendor/t-ron.cyr:3585:1: duplicate fn 'chacha20_xor'
  (last definition wins; first defined in lib/sigil.cyr)
```

Same name, **same arity**, so cyrius only warned — which is why it rode along for
six t-ron patches. "Last definition wins" meant sigil's own
`chacha20_aead_encrypt` / `_decrypt` did not call sigil's cipher; they called
t-ron's, which keys its keystream off a single **process-global** buffer where
sigil uses a per-thread lane, and never wipes it after use. t-ron 2.1.5 had
recorded the duplicate as "benign". It was not.

Resolved upstream: t-ron 2.1.10 renamed it `cc20_xor`. `scripts/sync-tron.sh`
now defaults to that tag, and `tests/cases/vendor.cyr` pins **both** halves —
zero `chacha20_xor`, exactly one `cc20_xor` — so a future sync cannot bring the
shadow back. That file already existed for precisely this class; this is its
fourth entry, after darshana's `SYS_IOCTL`, sit's `entry_hash` / `ann_new`, and
sankoch's `_stream_grow`.

### Changed — vendored t-ron 2.1.9 → 2.1.10

Beyond the rename, 2.1.10 fixes two **silent** socket-error guards in
`_llm_http_post` (`if (sock_connect(...) < 0)` and `if (sock_send(...) < 0)` could
never fire once `Err`'s tag is `1`, so a refused connection read as success), and
renames its `circuit_breaker_*` family to `safety_circuit_breaker_*` after cyrius
6.6.2 promoted same-name/different-arity duplicates to a hard error. Neither
affected thoth directly — thoth vendors no majra, so the circuit-breaker family
had no counterpart here — but both ship in the bundle.

## [0.44.5] - 2026-09-04

**Toolchain refresh 6.5.43 → 6.5.51 — and macOS gets its environment back.** Suite
**300 + 1011 + 810 + 505 + 183 + 5** (unchanged). Linux / aarch64 / AGNOS green; Windows unchanged.
No thoth source change: this is a floor refresh plus the doc corrections it forces.

### Changed — Cyrius pin `6.5.43` → `6.5.51`

Checked, not assumed, per the refresh checklist. Symbol-diffed both snapshots in both directions:
**one** public fn removed (`sys_blkstats`, a withdrawn AGNOS syscall thoth never called), **zero**
newly `private`, **six** top-level `var`s added (all TLS/thread internals) and **six** enum members
— none colliding with anything in `src/`. `cyrius lib sync --full` then `cmp`-swept all 102 snapshot
files: **0 differing**, with exactly the 10 files the snapshot diff predicted actually changed.
Warning sets re-diffed **per target** (linux / aarch64 / agnos / win): identical except byte counts,
plus one new reachable fn on the AGNOS lane (`sys_sysinfo_n`). The suite was run **first** on the new
pin — 2814/2814, no behavioural surprise (bayan is byte-unchanged this hop, so no repeat of the TOML
rewrite that 6.5.43 slipped in).

⚠ **One gap in our own checklist, now closed.** The recorded procedure scans for removed fns, newly
`private` fns and added top-level `var`s — but **not enum members**, and 6.5.51 extends
`SysInfoConst`/`SysInfoOffset` in place. A duplicate enum member is exactly as silent as a duplicate
`var`. The scan is now part of the procedure.

### Fixed — `getenv` works on macOS again (and, it turns out, on Windows)

cyrius 6.5.45 fixed `getenv` returning 0 for **every** name on macOS: `lib/io.cyr` read
`/proc/self/environ`, which Darwin does not have, and had a branch for AGNOS but none for Darwin. It
now reads envp off the Mach-O init stack. thoth was two releases past the fix and still carrying the
gap as an open limitation — the fix ships **inside thoth's own git-tracked `lib/`**, so the pin is
what was holding it out.

What this restores on macOS: **colour** (`_ui_color_capable` needs `TERM`, so every session had
resolved to PT_PLAIN, with `NO_COLOR` equally inert) and the **`~/.thoth/config.cyml` global layer**
— which after ADR-0021 matters far more than it did when the gap was filed, because authority keys
are read from the global layer *only*. With `HOME` null there was no global layer, so **`[tron].policy`,
`[hooks]` and `[verify]` were unsettable on macOS by any means**, and non-interactive use with any
gated tool was dead.

⭐ **Verified on real hardware as an A/B, not asserted.** On ecb (Apple Silicon, macOS 26.6.2) the same
probe built the same way returns `<NULL>` for `HOME` / `TERM` / a custom var against the stock 6.5.35
floor, and returns all three correctly against the `lib/io.cyr` thoth now ships. The upstream filing
also **undercounted its own blast radius**: Windows was broken identically — the
`GetEnvironmentVariableA` reroute existed but nothing in the stdlib ever called it — and is fixed in
the same hop. Three targets with no `/proc`, one defect, handled once per target instead of once for
the class.

**Verified end to end on the Mac once it was brought to 6.5.51.** `scripts/build.sh macos` produces a
6.45 MB arm64 Mach-O; the binary reports its version, and both consequences of the `getenv` fix are
observable on it: the greeting emits the amber palette under a pty with `TERM` set (zero ANSI before),
and adding a `~/.thoth/config.cyml` that grants the same authority keys as the local layer makes the
ADR-0021 suppression notice **disappear** — which can only happen if `HOME` resolves and the global
layer parses.

⛔ **AND THAT FIRST NATIVE TEST RUN FOUND THE LANE IS MUCH NARROWER THAN "BUILDS AND RUNS" SOUNDED.**
`cyrius test` had never run on macOS — the lane has only ever been checked with `--version` and the
line REPL. It returns **780 passed / 29 failed**, against 2814/0 on Linux at the same commit. One root
cause, five groups (`shell` 13, `[hooks]` 7, the parallel `pre_tool` hook 3, `[verify]` 3, `read_roots`
3): `src/exec.cyr` hardcodes **Linux-x86_64** constants — `sys_open(path, 193, 384)` (Darwin's `O_CREAT`
is `0x200`, not `64`, so the capture temp file is never created and every spawn returns the `-1`
sentinel), plus raw `setpgid`#109 and `poll`#7 that cyrius warns at build time are unrouted on Mach-O.
⭐ **`[hooks]` therefore fails OPEN there** — a `pre_tool` hook exiting non-zero does not block the
call — which is a security regression on a target thoth advertises as supported, so it is filed as a
DEFECT rather than a degradation. `src/exec.cyr`'s own comment declares the path *"DECLARED
x86_64-ONLY"*: true when written, false since 0.44.3 unblocked the lane. Not fixed here — a floor
refresh should not carry a behaviour change — and recorded in the roadmap with its two owners (the raw
syscalls are thoth's; `lib/io.cyr`'s global `O_CREAT = 64` is wrong for Darwin for *every* cyrius
consumer and is worth filing upstream).

### Fixed (docs) — the capacity argument thoth had been making for three releases was obsolete

⛔ **The 8 MB `preprocess_out` ceiling was raised to 24 MB at cyrius 6.5.40 — *below* the 6.5.43 pin
thoth was already running.** Three documents went on calling it "a fixed 8 MB arena, a hard error with
no flag, filed upstream" after their own compiler had fixed it, and the vendor-carve item's urgency was
argued from it.

⚠ **And it had been load-bearing, not spare.** Re-summed by walking the actual include graph (85
project files + 41 declared stdlib modules + `lib/unicode/`), the binding unit is **8.84 MB** — **110 %
of the old 8 MB slot**, 37 % of the new one. thoth had already outgrown the old ceiling; the raise is
what keeps it building. The 0.43.2 figures that read as comfortable (`≈4.79 MB`) counted *project
sources only* and omitted the stdlib half the same unit pulls in.

⚠ **Read the denominators, not just the numerators.** `CYRIUS_STATS` re-measured: `fn_table`
**8760/131072 (6.7 %)**, identifiers **278512/8388608 (3.3 %)**, `var_table` **5095/1048576 (0.5 %)**,
plus 6.5.51's new `fn_name_hash 8760/32768 slots, maxprobe 13`. The numerators barely moved since
0.43.2; the **caps** grew 4x / 16x / 128x. `var_table` went from "the tightest of the three at 60 %" to
under 0.5 % without thoth changing a line. A cap is a measurement too, and this one had never been
re-read.

Consequence for the roadmap: the sit vendor-carve is now **purely** about three `undefined function`
warnings and one `duplicate fn` collision. Every capacity justification it carried is retired.

## [0.44.4] - 2026-09-04

**thoth runs on AGNOS, and four controls that were half-shipped are now whole.** Suite
**300 + 1011 + 810 + 505 + 183 + 5** (+55). Linux / aarch64 / AGNOS green; Windows unchanged.

An 8-dimension adversarial sweep over the shipped 0.44.3 tree — every finding handed to an independent
skeptic — filed 34 confirmed and 29 refuted. The refutations are the useful half of that ratio: most
read *"already documented, verbatim"*, which is what a doc set that is mostly honest looks like from
the outside. What survived clusters into one theme, and it is the same one 0.44.3 named: **a control
that exists on one path and not its twin, described as though it existed on both.**

### Added — `scripts/agnos-run.sh`, and v1.0 gate 1's runtime half is CLOSED

⭐ **thoth 0.44.4 loads and runs in ring 3 on AGNOS.** gnoboot + OVMF boot the real kernel under QEMU,
exec-from-disk streams the 5.4 MB ELF off ext2, `elf_load` maps it, ring-3 code reaches `write(1)`,
`thoth 0.44.4` appears on the serial console, `run: exit 0`, no fault. Verified non-vacuous by breaking
it: a deliberately wrong expect-string makes the same harness FAIL.

⚠ **The roadmap said this "cannot be exercised on a Linux host" and assigned gate 2 to `owner: external
· needs an AGNOS host`. Both were wrong, and had been for the whole arc.** A Linux *process* cannot run
an AGNOS-ABI binary — but AGNOS ships a parameterised QEMU harness that has **named thoth** since before
that status was written (`agnos/scripts/smoke/basestack-run-smoke.sh`: *"Reusable across
aegis/bote/phylax/hoosh/thoth"*). Nothing in thoth's tree mentioned it, so the claim was re-read every
release instead of re-run — the failure [`docs/doc-health.md`](docs/doc-health.md) lesson 1 exists to
catch, on the gate the entire v1.0 plan was sequenced behind.

The new script **shells out** to that harness rather than vendoring it: a runner for AGNOS is AGNOS's
domain, and copying it here would be forking the spine for the same reason thoth consumes hoosh/daimon/
bote/t-ron/avatara. It derives its expect-string from `VERSION` (a literal would keep passing against a
stale binary after a bump), refuses to hardcode `AGNOS_ALLOW_PIN_DRIFT`, detects a kernel built without
the `BASESTACK_SELFTEST` hook and says so rather than reporting a FAIL about thoth, and **degrades
closed**: a missing prerequisite exits 2 and announces, never a pass.

Gate 2 is now read as three rungs — rung 1 (thoth runs) ✓; rung 2 (a real turn against a native spine)
and rung 3 (the TUI over agnsh) open, **owner: thoth**. A `--version` print exercises neither, and the
script says so in its own output so a PASS cannot be over-read.

### Fixed — a rug-pulled MCP tool was withheld from the advertisement and fully invokable

`toolpin` (0.42.0) is thoth's CVE-2025-54136 defense: hash a tool's definition, and when it changes,
**withhold** it. The file stated the guarantee plainly — *"The model is never told the tool exists, so
it cannot call it"* — and so did the CHANGELOG. **That is an inference about the model, not an
enforcement.** A name can arrive from an earlier turn still in context, from a hallucination, or from
the very injected text this control defends against; none of those consult the advertisement. Every
LOCAL tool arm already gates itself at dispatch instead of trusting the advertisement. The daimon arms
did not, so for two minors the swapped tool was invisible **and** callable.

`toolpin_withheld` is now checked at the dispatcher on **both** executors, before the t-ron gate. A
tool with no baseline is never refused (that would be theatre), and a definition that reverts to its
pin lifts the withhold rather than staying sticky.

### Fixed — the serial executor forwarded a tool name of any length

0.44.3 gave the **parallel** path a tool-name guard and left the serial path unbounded — the same
serial/parallel asymmetry as 0.43.1 and 0.44.3, running the other way. The name is the model's own
`function.name`, and it is not inert downstream: t-ron copies it into its audit ring **unclipped** and
sizes its JSON export at a flat 512 bytes/event, so an over-long name writes past that allocation.
thoth cannot fix a dep's serializer from here, but it can refuse to hand it a name no real tool has.
One shared `AGENT_NAME_MAX` now feeds both refusals, the way `AGENT_ARGS_MAX` already did — and a test
asserts the two stay equal, so they cannot quietly diverge a third time.

⚠ **The upstream half is still open and is worse than the roadmap says.** `_audit_export_event` splices
`agent`, `tool` **and** `reason` unescaped, and the roadmap's exculpating premise — *"safe today only
because every reason t-ron emits is a short fixed label"* — is false twice: the `tool_name` field is
spliced independently of the reason, and the default unknown-tool path interpolates the name **into**
the reason. A tool named `read"file` makes `/audit export` emit invalid JSON today. Filed as a carried
limitation with the exculpation removed; the escaper and the resize belong in t-ron.

### Fixed — thoth threw away the provider error hoosh had already handed it

0.44.2 taught thoth to report an all-empty HTTP 200 stream as a gateway fault and to print *"an upstream
provider error is not forwarded to this stream"*. **That sentence stopped being true at hoosh 2.6.5**,
which forwards the provider's status and message in-stream as a top-level `error` object. thoth read
only `choices[0].delta`, so it held `HTTP 429 · rate_limit_error: ...` and told the operator to go find
it in somebody else's log. Reproduced against the shipping binary with a fake gateway emitting hoosh's
exact frame.

The error is now captured and printed — on the interactive surface, on the **one-shot** surface (which
would otherwise still print the least actionable sentence thoth has, *"no completion returned"*), and
in the `--events` NDJSON as `upstream_http` / `upstream_message`, omitted-until-present. The read sits
**before** the `choices` guard on purpose: the current frame carries `choices`, a leaner future one
might not, and a check behind that early return would silently never fire.

### Fixed — `/reload` split the session across two daimon hosts

0.43.0 added `mcpres_endpoints_reset()` to `cmd_reload` with the note *"else a changed `[daimon].url` is
silently ignored"* — and reset only the resources/prompts four. The tools-registry and tool-call URLs,
cached identically and older, were left. So a `/reload` that changed the host sent `/resources` and
`/prompts` to the **new** daimon while every MCP tool call kept going to the **old** one, with the
banner printing `[daimon] url` under *"restart to change"* the whole time. `cmd_reload`'s own contract
is *"we never claim a reload changed something it didn't"*; here it claimed the opposite. `[daimon] url`
has moved to the *"now active"* line, where it now belongs.

### Fixed — `shell` reported a command it had killed as a success

`_shell_last_ok` was set unconditionally once the capture returned, so a command the deadline SIGKILLed
recorded `ok: true` to `--events`, the session log, `/audit` and the round card — the single outcome an
operator most needs to see as a failure. `ok` now means **ran to completion inside the deadline**. The
split is deliberate and tested both ways: a non-zero **exit code** is a legitimate result the model acts
on and stays `ok`; a **deadline kill** is thoth stopping the command with the answer unknown, and is not.

This was the post-gate path, which nothing had ever exercised because the confirm blocks on stdin. A
session grant makes it reachable, which is what made the branch testable at all.

### Tests — +55, and every one of them was verified by breaking the fix

Per the 0.44.3 rule that *an assertion which still passes when you break the fix is not a test*, each
fix was reverted in turn and the suite re-run: the toolpin withhold (2 fail), the shell deadline (1),
the daimon reset (4), the reset-set member (3), the shared name cap (1), the in-stream error (3).

⭐ **One of those breaks exposed a hole in the test rather than in the fix, which is the point of doing
it.** Deleting the error-capture **call site** inside `_agent_sse_cb` left every assertion passing,
because the tests exercised the helper directly — verifying the *mechanism* and not the *path*, the
lesson this project paid for at 0.38.x. A sandhi SSE event is a plain struct, so a frame is now handed
to the **real callback** exactly as the transport would, and removing the call site fails three
assertions.

## [0.44.3] - 2026-09-03

**An audit, a toolchain refresh, and the lane that had not compiled since 0.6.4.** Suite
**300 + 1011 + 755 + 505 + 183 + 5** (+80). Linux / aarch64 / AGNOS green; **macOS builds and RUNS
again**; Windows blocked entirely outside thoth's authored source.

A 130-agent adversarial sweep (11 dimensions, every finding handed to three skeptics with distinct
lenses) filed **38 confirmed findings, 1 refuted**. They are not 38 unrelated bugs — they are five
themes, and the largest one is a security hole this project's own ADR predicted and then failed to
enforce.

### Fixed — a cloned repository could run commands as you at launch ([ADR-0021](docs/adr/0021-authority-keys-are-global-only.md))

ADR-0019 made config two layers and stated the rule plainly: **authority does not accumulate from the
less-trusted side.** It then enforced that for exactly **two keys**, both lists. Every
authority-granting **scalar** stayed on the ordinary local-overrides-global path — and the local layer
is `<repo>/.thoth/config.cyml`, which **a `git clone` reproduces**.

So opening thoth in somebody else's repository meant that repository could supply
`[hooks].session_start` — **arbitrary code, executed at launch, before a prompt is typed**. Also
`[verify].command` (the same primitive after every model write), `[tron].policy` (the repo supplying
the policy that authorizes the model's tool calls), and `[session].file` / `[history].file` /
`[log].file` (unjailed write sinks thoth truncates and overwrites; `[session].file` is read *back*, so
a repo could ship attacker-authored `user`/`assistant` turns). And because `[hoosh].url` and
`[hoosh].token` layered independently, a repo setting only `url` had **the operator's global bearer
token POSTed to a host it chose**.

⭐ **Demonstrated, not argued.** With the fix reverted, a repo whose config carried
`[hooks].session_start = "touch …"` executed it at launch. `src/hooks.cyr`'s own header said hooks
"come from the OPERATOR'S CONFIG and nowhere else" — true when written, false from the moment config
grew a second layer. *A documented residual is a claim with an expiry date*, which is the 0.39.0
audit's own theme, landing on the 0.43.3 design.

Authority keys are now read from the **global layer only**, and two rules fall out of the same
principle: a **token is bound to the URL that earned it** (a local layer that redirects `[hoosh].url`
without supplying its own token gets the global one **withheld**), and **`[shell].deny` merges from
the trusted side first** — it used to fill with the local patterns and append global ones "if there is
room", so a local layer declaring 64 denies **evicted the operator's entire deny-list**, the exact
inversion the ADR forbids.

Nothing is silent: every suppressed key is named on stderr, in the greeting, in `/state` and on
`/reload`. A local layer naming the **same value** the global already grants has asked for nothing and
is not reported — a checker that cries wolf teaches you to ignore it.

### Fixed — terminal-escape injection, at four more sinks

The 0.39.0 audit closed this class for filenames (A-7/A-8) and recorded that the fix went "at the
source, not the sinks". It did not, in four places, and one of them the audit had explicitly named as
covered:

* **`@`-Tab completion** — `ftree_complete` calls `dir_list` itself and never touches the tree model,
  so the sanitiser guarding the tree pane was not on this path at all. ⭐ **Reproduced on the shipping
  binary under a pty**: a file named `zzQ<ESC>[2Jevil` in the launch directory, `@zz` + Tab, and the
  composer repaint wrote the ESC to fd 1 and cleared the screen. No shell, no model, no tool call —
  only a file in a repo you cloned. Fixed at the ingest point, and `led_insert_cstr` now applies the
  same policy `led_paste` has had since 0.17.0.
* **The authorization prompt itself** — `confirm` printed the model's chosen shell command, or a
  third-party MCP server's tool name, **raw**, one line above the y/N the operator answers. The party
  the decision is *about* controlled the bytes of the decision.
* **Tool names, arguments and results** on both executors — and the tool-call line prints *before* the
  t-ron gate, so even a call about to be denied got to paint.
* **`/save`** — an exported transcript is a file someone will `cat`; a reply's escapes went to disk
  live.

One sanitiser now lives in `src/util.cyr` (`safe_label_copy`, `emit_clean_line`, `emit_clean_text`)
rather than a fifth private copy — a boundary applied at one sink and not its sibling is *how this
class recurs*.

### Fixed — the parallel executor: the 0.44.2 hang fix never reached the default path

`[hoosh].parallel` defaults ON, and the roadmap names the concurrency model as the untouched residual
of the v1.0 security-review gate. It was worth reading:

* **No socket deadline.** 0.44.2 threaded `[hoosh].timeout_ms` through `daimon_invoke` (the *serial*
  path) and left `daimon_fetch_into` on a bare post — so an MCP host that accepted and went silent
  parked a worker thread forever, with the main thread blocked behind it in `thread_join` and Esc
  unpolled. The identical 0.44.2 bug, on the path 0.44.2 did not read.
* **Gate one string, execute another.** The tool NAME was truncated into a 256-byte slot while t-ron
  gated the full one. The arguments already had exactly this protection; the name did not.
* **Results over 128 KB vanished.** The clip landed mid-JSON, parsing failed, and the round reported
  "(tool returned no result)" — a lie about a call that succeeded and returned too much.
* **The 0.44.1 wrong-tree correction was serial-only**, absent from the default path for the whole
  release that introduced it.

### Fixed — silent truncation reported as success

* `read_file` handed the model a 64 KB prefix and called it the file.
* `search` stopped scanning a file at its cap **without setting the truncation flag its own design
  promises** — matches past the cap were missing from a result the model was told was complete.
* `memory_append` treated a SHORT write as a save, so `/remember` printed "remembered" over a fragment
  that comes back on the next recall as though it were what you wrote.
* `[redact]` **passed results over 256 KB through unscanned** — and `[shell].max_output` is
  operator-set with a 1 MiB ceiling, so any value above 256 KB silently turned redaction off for the
  tool most likely to print a token. Worse, when a redaction *grew* past the buffer the successful
  redaction was discarded and **the original secret-bearing text returned**. Cap raised past the shell
  ceiling; both paths now announce.
* `[guard]`'s envelope costs ~330 bytes the cap check ignored, so it truncated content in the function
  whose header promises it never truncates.
* **Un-redacted results reached the feed before redaction ran**, so `/save` exported the secret thoth
  had just announced it removed. "Upstream of every sink at once" was true of everything except the
  first sink.
* **`--logs` lost most of every long value.** sakshi formats each event into a 256-byte buffer; the
  chunk was 480. The transcript is now sized to the sink and fills by *emitted* cost, and a tool call's
  full arguments follow as their own chunked run instead of being clipped.
* `log_kv_str` appended untrusted values raw three lines above the sanitising appender, so a
  model-chosen tool name could forge a whole log record — a fabricated `verdict=allow` line in the file
  a post-mortem is read from.

### Fixed — the subagent swap set, a third time

`_agent_work_full` is written by a tool round and was not swapped, so a child that filled its own
working set left the flag raised and the **parent's** next round ended announcing that ITS results had
been dropped. Same shape as `_roundlog_cur` (0.43.0) and memory recall (0.43.2): not a crash, a lie.
The child also ignored `_agent_add_assistant`'s refusal — documented as "a REFUSAL, not a truncation;
the caller must end the turn" — and ran its tools anyway, posting orphaned `tool` messages.

And **0.44.2's tool-call hygiene was streaming-only**: dropping a headerless slot, minting a missing
id, refusing clipped arguments all lived in the SSE accumulator. `_agent_iter_block` took the
provider's array verbatim, so the wire shape 0.44.2 was written to survive still poisoned history
there — and `_sub_iter` never streams, so **a delegated turn had none of the protection**. Both paths
now go through one builder.

### Fixed — `/new` after `/compact` permanently bricked the new conversation

The compact floor is an index into ONE conversation's message vector. `conv_switch` clears it and says
why in a comment; `conv_fork` clears it. `conv_new` — the one a user reaches most — did not, so a
fresh conversation dropped the first N messages of a history that has none, for its whole life.

### Added — `[budget]`: a session spend ceiling

thoth has counted tokens since 0.10.2 and cost since 0.10.3 and bounded neither; `[hoosh].max_iters`
bounds *rounds*, which is not spend. `[budget].max_tokens` / `max_cost_micro` are session-cumulative
ceilings checked **before** thoth spends — at the one dispatch chokepoint every surface goes through,
and again between agentic rounds — with `>=` semantics, covering delegated children on the same tally.
ADR-0018 said `[subagent].enabled` is off partly *because* this did not exist.

⭐ **The live test found the hole in the feature itself**: written into the agentic loop alone, a
`[hoosh].tools = false` turn — which spends exactly the same money — sailed past a budget `/state` was
simultaneously reporting as REACHED.

⚠ **A ceiling is only as real as the gateway's usage reporting, and thoth says so.** hoosh 2.6.4 sends
no usage frame while streaming and `[hoosh].stream` defaults on, so on the default path the tally never
advances and the ceiling can never fire. That is announced once per session and marked
`NOT ENFORCEABLE` in `/state`, rather than left to look like protection.

### Added — `src/term.cyr`, and the macOS lane compiles for the first time since 0.6.4

darshana gates its whole termios/winsize/signalfd half to Linux (BSD termios is out of scope for its
v1.0) and `src/tui.cyr` called it with **no target guard** — one thoth-side bug, two red lanes, and
never a floor gap. Every caller now goes through `term_*`: a forwarder where the capability is real, an
honest refusal where it is not, so thoth runs the **line tier** there instead of failing to link.

Verified natively on Apple Silicon: the Mach-O arm64 binary compiles with no undefined symbol and runs.
Windows went from **11 reachable undefined functions to 1**, and `TTY_SIGMASK_WINCH` / `EPOLL_CTL_ADD`
/ `EPOLLIN` left thoth's source entirely; what remains is architectural (IOCP, ws2_32) plus two
vendored bundles, now classified separately by `scripts/build.sh` instead of one class masking the
others.

⚠ **Unblocking the lane exposed a floor gap**: `getenv` returns 0 for everything on macOS
(`lib/io.cyr` reads `/proc/self/environ`, which Darwin lacks, and has an AGNOS branch but no macOS
one). Measured, not inferred — `TERM` and `HOME` both null where both are set. So macOS gets no colour
and no `~/.thoth/config.cyml`. Filed upstream with a reproduction and two suggested implementations.
`ui_isatty` was also issuing the **Linux** `TCGETS` request code on every non-AGNOS target, which
answered "not a tty" for every fd on Darwin; the probe now lives in one place and is verified per
target.

### Added — `[ui].theme`

The theme axis has been live since 0.38.0 and was per-session only: `/theme` cycles it and nothing
carried the choice across a launch, so a light-terminal user retyped it every time. `/theme` still
wins at runtime; an unknown value is announced on stderr, like `[ui].tier`.

### Changed — toolchain 6.5.35 → 6.5.43

No source migration, and that was **checked**: zero public symbols removed, zero newly `private`, zero
`var`s removed, and the 11 added collide with nothing (duplicate `var` is silent, so that scan is not
optional). `lib sync --full` then `cmp`-swept all 102 files — 0 differing.

⚠ **It did force a behaviour fix, caught by the suite rather than by reading a changelog.** bayan's
TOML parser now pushes the unnamed ROOT section **unconditionally**, where the old one pushed it only
when it held pairs — so `_cfg_scan_unknown` read it as an unrecognised table and **every config file
thoth loaded reported a phantom `.*` unrecognised key**. Eight existing assertions went red, each off
by exactly one, which is what identified it.

⭐ The compiler-table ceilings moved a long way: `fn_table 8753/131072`, `identifiers 278270/8388608`,
`var_table 5087/1048576`. `var_table` was the tightest at 60 % in 0.43.2 and is now under 0.5 %.

### Also fixed

* `RL_MAX_CALLS` was still 8 while `AGENT_MAX_CALLS` went to 32 at 0.44.2 — `/audit`, the GUI's tool
  cards and the persisted turn all under-reported any round of nine or more calls, on the surface whose
  job is to certify what ran.
* The GUI's authorization modal **clipped the action being authorized off the card**: the question was
  one clipped row and the prompt's preamble alone is 79 characters, so the operator was shown a yes/no
  about text they could not read. It wraps now, and the modal's fixed label names **who** is asking —
  "the agent is asking" is a lie when thoth is the one asking about the agent.
* The GUI modal no longer offers a **session grant**: the two things that make one safe — seeing it is
  still acting, and revoking it — are both unreachable from inside a window that routes no slash
  commands.
* The history recap was given the fixed few-second **probe** deadline though it is a full model
  completion, and `[hoosh].timeout_ms = 0` did not restore its old behaviour.
* `agent_format_tools` under-reported omitted tools by exactly one.
* The parallel executor's slot allocations were unchecked (a null write on OOM).
* `src/hooks.cyr`'s claim that event facts are "never interpolated into the command" was true about
  *injection* and wrong about *exposure* — the assignments are prefixed to the `/bin/sh -c` string, so
  up to ~16 KB of the model's tool arguments sit in `/proc/<pid>/cmdline`. Corrected in the source and
  recorded as a carried limitation gated on a portable spawn-with-environment primitive.
* `scripts/build.sh`'s lane classifier only ever collected `undefined variable`, never
  `undefined function` — the error cyrius actually refuses to emit on. Through 0.44.2, eleven reachable
  undefined functions hid behind two undefined variables.

## [0.44.2] - 2026-08-27

**Capture what happened, and stop bricking the conversation.** Suite **289 + 956 + 747 + 499 + 183 + 5**
(+90; `tests/cases/agent.cyr` moved to a new `tests/thoth_agent.tcyr` — the 8 MB preprocess ceiling
again). Linux / aarch64 / AGNOS green; Windows unchanged (IOCP-gated, as at 0.44.1).

Reported live: *"every time I try to get the model to review a project it gets stuck"*, *"mouse scroll
doesn't rewind the conversation"*, *"it seems to lock up the animations waiting for responses"*, and
*"we need a chat export so I can capture the logs even in crash or failure"*. All four turned out to be
real, and the first turned out to be **three separate bugs wearing the same symptom**.

### Added — `--logs <file>`: a session log bound before anything can fail

`[log].file` only helps if you wrote it down before the session that broke. `thoth --logs session.log`
binds the same sink from **argv, at the top of main** — before the config is read, before a seam is
touched, before the tier is resolved — so a run that dies on a bad config, an unreachable gateway or a
hang still leaves a record. argv wins over `[log].file` for that run (the rule `--tier` already follows),
so a capture cannot be redirected by the config you are trying to debug. `--log-level` overrides the
level, which defaults to `debug` under the flag: the point of a post-mortem is detail.

It is a **transcript**, not just a trace. 0.44.2 adds `turn_start` with the task text, one `round` line
per agentic iteration carrying the working-set size (so a turn that walked in circles is visible), one
`tool` line per call with its arguments, authorization verdict, wall-time and result size, and the reply.
Long values split across `part=i of=n` lines, so a file cut short by a crash loses one chunk rather than
the session. Works in the TUI, the line REPL and one-shot. `/save <file>` remains the readable markdown
transcript for a session that ended normally.

### Fixed — one dropped SSE frame bricked the whole conversation

Captured off the wire against the dev stack. A streamed tool call arrives as an opening frame carrying
`{index, id, function.name}` followed by `arguments` fragments. hoosh's Anthropic translation
intermittently drops that opening frame while forwarding the fragments, so the slot ended the round with
arguments and **nothing else**. thoth emitted it verbatim:

```json
{"id":"","type":"function","function":{"name":"","arguments":"{\"path\": \"src/tasks\"}"}}
```

t-ron denied the nameless call (correctly — `tool_name contains invalid characters`), the round carried
on, and then that assistant message went into the conversation **history**, where the provider rejects a
`tool_use` block with an empty id and name. From that point every later round came back with no content
and no tool calls. The turn looked stuck long after the tool that broke it had scrolled away, and a fresh
session was the only cure.

A headerless slot is now **dropped and announced** (the model re-issues it next round); a slot with a
name but no id gets a locally minted one, because thoth owns both sides of that pairing. An
**empty-string tool name is no longer a name** — every consumer tested `nm != 0`, so `""` sailed past the
no-name arm and reached t-ron.

Two more ways a streamed round silently came out smaller than the model asked for, both now counted and
named: calls past `AGENT_MAX_CALLS` were discarded with a bare `return` (**and the cap was 8**, while the
non-streaming path ran all of them — the same model, the same round, different work depending on
`[hoosh].stream`; now 32), and `arguments` past `AG_ARGS_CAP` were **clipped mid-JSON** and sent, which
made the `AGENT_ARGS_MAX` refusal unreachable because the clip happened first and made the value smaller
than the threshold.

### Fixed — the per-turn tool working set truncated into malformed JSON

`_agent_work` holds every assistant tool-call echo and every tool result of the current turn, and the next
round's request body is built from it. Every append dropped silently at the cap, and the JSON escaper
bailed **mid-string**. Two failures in order: before the cap, results were cut, so the model did not get
what it asked for, asked again, and the turn walked in circles (measured: nine rounds re-reading the same
two files on a 1300-file project); at the cap the body stopped being valid JSON, the gateway answered
nothing, and the turn died looking like a model failure.

The working set now **never emits a partial message**. A tail reserve keeps the closing bytes affordable;
a result that no longer fits is replaced by a short, valid message that says it was dropped (every
`tool_use` must have a matching result, so skipping is not an option); an assistant echo that does not fit
is refused outright and the turn **ends cleanly** naming the constraint. Capacity raised with it —
request 512 KB → 1 MB, working set 128 KB → 384 KB, which also lifts the history budget from ~35 KB to
~64 KB of prior conversation.

### Fixed — no socket timeout anywhere: a stalled gateway hung thoth unkillably

Every HTTP call passed sandhi no options, so `read_ms` was 0, so `SO_RCVTIMEO` was never set and every
`recv` was an unbounded blocking read. A gateway that completed the TCP handshake and then said nothing
parked thoth in `recv` **forever** — and nothing could break it out: Esc is only polled inside the SSE
callback, which never fires when no frame arrives, and the TUI has cleared ISIG and blocked SIGINT for the
session, so Ctrl-C was neither a signal nor a readable byte. `kill` from another terminal was the only
recovery, and `hoosh_health_probe()` runs the same unbounded GET at TUI startup, **before the first
paint**.

New `[hoosh].timeout_ms` (default 180000) is threaded through every hoosh, daimon and MCP-resource call.
It is a stall detector, not a latency budget — a per-READ deadline, so a stream that keeps producing
frames may run as long as it likes. Probe calls (reachability, catalog, recap) get a fixed, much shorter
deadline: raising the turn timeout for a slow model must not turn a startup reachability check into a
three-minute freeze. `timeout_ms = 0` restores the old behaviour. Verified both ways against a listener
that accepts and never replies: 4.07 s to a clean `TIMEOUT` with the default, still hung at `0`.

### Fixed — an empty HTTP 200 stream is reported as a gateway fault, not a model failure

Reproduced deterministically by replaying one captured request: hoosh's remote-streaming path calls the
provider, gets a permanent 4xx, logs `provider: permanent error, not retrying` to **its own** log — and
sends the client a well-formed 200 SSE stream containing one `finish_reason:"stop"` frame and nothing
else. thoth said *"response had neither tool calls nor content"*, which is true and useless: it points at
the model, the operator retries, the same thing happens, and the session looks stuck. thoth now counts the
frames that actually carried something and, when a 200 stream carried none, says so and points at the one
place the reason exists. (The underlying provider rejection is upstream and unfixable from here; what was
fixable was the laundering of an error into a silent success.)

### Fixed — the working indicator froze whenever thoth was actually working

The spinner could only advance where dispatch handed control back — per streamed SSE chunk. Everywhere
else the glyph held still: waiting for a gateway's first byte, for a whole non-streaming turn, and for the
length of every tool call. Honest stillness reads as "the thing froze", and was reported as exactly that.

A short-lived worker thread now owns the glyph for the duration of one blocking call, armed immediately
before and joined immediately after, so it never outlives its window. Two writers share one terminal
through a single atomic word (`IDLE` / `ARMED` / `PAINTING`): the worker writes only after winning
`ARMED → PAINTING` and composes each frame as **one** self-contained write (save cursor, paint, restore),
and the SSE callback takes the terminal back around its own painting, waiting out any frame in flight. The
shell tool's `waitpid` poll drives the same indicator with no thread at all, through a seam so `exec.cyr`
keeps no dependency on the TUI. Without threads (Windows/AGNOS) or on a `thread_create` failure the arm is
a no-op and nothing changes. A/B against 0.44.1 on a stalled gateway: **0 frames before, all 10 cycling
after.**

### Fixed — mouse wheel, Esc, and arrow keys in tmux

Three defects in one decoder, each reaching the composer as stray text or a swallowed key:

* **The legacy X10 mouse report was not decoded.** thoth asks for SGR (`?1006h`) alongside `?1000h`, but
  1006 is an xterm extension — a terminal that does not implement it answers in the X10 encoding instead.
  Undecoded, that was the worst of both worlds: the wheel did not scroll the feed **and** three junk bytes
  landed in the composer on every scroll. Both encodings now share one decoder, so the wheel behaves
  identically either way.
* **Terminal modes were asserted once and never re-asserted.** A `/run` child can pop the alt screen and
  mouse tracking on exit; after one such command the operator had a screen that looked normal and a
  **mouse wheel that no longer scrolled**, with no way to connect it to the `/run` minutes earlier.
* **A lone Esc blocked until the next key and then ate it**, and SS3 keys (`ESC O A` — what tmux and
  screen send for arrows) fell through as a lone Esc plus a bare letter, so pressing Up **typed an `A`**.
  Fixed with a timed follow-up read and a one-byte pushback.

Also: `/run`'s output no longer vanishes in the TUI (the child painted straight onto the frame and the
post-dispatch repaint erased it; under the alt screen it is now captured into the feed, where it scrolls,
survives a repaint, lands in `/save` and is searchable), and autowrap is disabled for the alt screen — the
hint row is the last row and the one band nobody clipped, so the slash palette's 177 columns made the
terminal **scroll the whole frame**.

### Fixed — silent failures found by a bug sweep

* **`[log].file` with no `[log].level` crashed thoth at startup** — the announcement did `emit(lvls)` with
  a null pointer, and `emit` is `write(2, s, strlen(s))`. That is the obvious way to write the config, so
  the crash sat on the likeliest spelling of the feature.
* **The tools advertisement could be emitted unbalanced.** The headroom guard decided whether a new tool
  could *start* but never bounded its *size*, so a large MCP registry left a half-written element and
  sometimes no closing bracket — and because the registry fetch succeeded, the result **latched for the
  whole session**. Each element is now written speculatively and rolled back whole; the tools left out are
  counted and announced.
* **`search` had no bound on the walk and could not be cancelled.** `SEARCH_MAX_FILES` counted files
  *opened*, which a glob-only search never does, so `search {"glob":"*.toml"}` in a built Rust project
  walked every entry under `target/`. Now bounded on entries visited, cancellable with Esc, and skipping
  the rest of the usual build output (`target`, `dist`, `.venv`, `__pycache__`, `.next`, …).
* **`@mention` wrote past its buffer.** The room guard reserved 40 slack bytes but the header carries a
  127-byte UNTRUSTED banner when the guard flags a file, and the appender had no cap check at all — into
  the bump-allocated buffer sitting immediately after it, which the next `memcpy` reads from. `[guard]`
  defaults on, so this was the default configuration.
* **The GUI ask modal queued a pointer to a stack array** into a draw list rasterised after the frame was
  gone.
* **`oneshot_json_envelope` used the unbounded `_append_int`** after saturating appends — a heap
  out-of-bounds write whose over-long returned length was then printed to stdout and the `-o` file.
* **`/rewind` reported a partial restore as a completed undo** (only successes were counted, with no else
  branch), and **`/write` reported a short write as a full one** while `O_TRUNC` had already emptied the
  file.
* **A configured `pre_tool` hook on a target with no shell was inert and silent** while `/state` printed
  `pre_tool(blocking)` in accent. It is announced now, and `/state` names it as not running.
* **Security notices were discarded under `OUT_NULL`** — one-shot and the GUI run turns there, so a tool
  withheld for a changed MCP definition, an injection flag, a redaction and a blocked hook were all
  announced to nobody. They route to stderr when the normal channel is a discard.
* **`search`'s summary stated two wrong facts**: `"6 filees"` (one plural suffix for both nouns) and
  `"in 0 files scanned"` for a search that opens no files.

## [0.44.1] - 2026-08-26

**The agent knows where it is.** Suite **289 + 1628 + 475 + 183 + 4** (+58), all targets green.

### Fixed — the agent read the right relative path out of the wrong tree

Reported from a live 0.44.0 session and reproduced against the dev stack: asked to review the project it
was launched in, the agent called `fs_read {"path":"src/tasks/health.js"}` and got back
`cannot read /home/macro/.agnos-stack/workspace/src/tasks/health.js` — the correct relative path,
resolved in somebody else's directory.

Nothing was broken in the jail. The cause was that **thoth never told the model which directory it was
standing in.** A daimon that also hosts a filesystem tool advertises `fs_read` as *"Read a text file under
the project root"* — meaning ITS root, `$BOTE_FS_ROOT` — next to thoth's own `read_file`, whose root is
the launch cwd. Two tools, the same claim, different trees, and nothing in the system prompt to separate
them; daimon's registry is serialized first, so the host tool won the coin toss.

- **The system prompt now names the project root** and routes file work to the tools that are jailed to
  it (`project_prompt_clause`, folded into thoth's operating clause so the subagent inherits it too). In
  live runs the model began declining `fs_read` on its own, in as many words: *"a generic tool rooted
  elsewhere [that] would target the wrong tree"*.
- **A failed host file tool is corrected with a fact, not a hint.** When a host tool errors and this
  project really does hold the relative path it asked for, the tool result says the call ran on the MCP
  host and names the exact call that works — `read_file {"path":"src/tasks/health.js"}`. It fires only on
  a failure, only inside the jail, and only when the file is actually there.
- **Refusals from `read_file` / `list_dir` / `search` are now actionable.** An absolute path naming a file
  *inside* this project was refused as "outside the project", which is true of the jail and useless to the
  model. It now spells out the relative path to retry with. The jail itself is unchanged.

A prose note appended to every path-taking tool's advertised description was tried first and **removed**:
measured against the live stack it moved nothing (12 stray `fs_read` calls with it, 2 without, on
run-to-run variance far larger than either). Steering that cannot be measured is not a fix.

### Fixed — one turn, thirty delegations of the same job

The same session showed the parent delegating essentially the task it had just been given, reading the
answer, deciding it still had not done the job, and delegating again — as far as `[hoosh].max_iters`
allowed. Depth was capped at 1, which bounds *nesting*; nothing bounded *repetition*.

- **A per-turn delegation budget** (`SUB_MAX_PER_TURN = 3`), the same shape `ask_user` already uses. This
  is the guard that holds: the exact-match guard below caught none of those thirty calls, because the
  model reworded the task every time. Wording is cheap; arithmetic is not.
- **An exact-repeat guard** — a byte-identical task already delegated *this turn* is refused, and told to
  do the work inline. Exact and turn-scoped on purpose: a prefix rule would refuse legitimately narrower
  lookups, and a cross-turn rule would break asking the same question again after the tree changed.
- **`delegate`'s description retuned.** It offered *"surveying a directory"* as a worked example — a
  near-verbatim match for "review the current directory". It now says plainly not to hand over the job it
  was just given, and states the budget.

### Note

`[hoosh].max_iters = 200` with a small local model is what let all of this run for ten minutes before
anyone noticed; the turn ends `no completion returned` rather than with an answer. The bounds above make
the failure cheap, but a lower `max_iters` is the lever that makes the turn converge.

## [0.44.0] - 2026-08-26

**The agent can ask you a question.** Suite **289 + 1570 + 475 + 183 + 4** (+511), all targets green.
[ADR-0020](docs/adr/0020-ask-user-the-tool-that-runs-toward-the-operator.md).

### Added — `ask_user`, on every interactive surface

`ask_user(question, options?)` BLOCKS the turn and puts the question in front of the operator: the
question, a numbered list of the model's suggested answers, and — always — a free-text field. Whatever
they say comes back as the tool result and the loop continues. Until now a turn that needed one fact
from the human could only guess or announce an assumption.

**Suggested answers are suggestions, never a menu.** The free-text field is there whether or not the
model supplied options, and typing takes precedence over any highlighted suggestion — a tool that could
only offer a closed choice would let the model frame the decision as well as ask it. One resolution rule
is shared by all three surfaces (`ask_resolve`): a bare in-range number picks that option, anything else
is your own words, empty declines. So `2` means the same thing everywhere.

| surface | how it asks |
|---|---|
| **T2 rich TUI** | the confirm bracket — the one mechanism that already works from inside a tool round |
| **T3 Wayland GUI** | a real modal card, composited over the frame, driven by a nested evdev poll loop |
| **line REPL** | a plain cooked read |
| one-shot / `--json` / `--events` | **degrades** — returns an honest "nobody could be asked" telling the model to state its assumption, and never blocks |

**The T3 GUI half is new machinery, not new wiring.** Audit finding A-11 (0.39.0) recorded that the GUI
*"has no modal to render this in and no path from evdev to `read_line`"* — which is why gated tools DENY
there rather than hang. This release builds exactly that missing pair, on the shape 0.35.0's mid-turn
pump already proved: drain the Wayland fd and repaint from inside a synchronous turn, with a blocking
poll instead of a peek.

Verified end to end against a gateway that calls the tool, not asserted:

| surface | typed | the model received |
|---|---|---|
| line REPL | `2` | `SQLite` |
| T2 TUI | `3` | `Leave it abstract` |
| T2 TUI | `DuckDB, actually` | `DuckDB, actually` |
| line REPL | *(empty)* | `(the operator declined to answer …)` |
| one-shot | *(no human)* | `(nobody could be asked …)`, no hang |

### The rules it obeys

- **The question is model-authored text that gets displayed**, so it is sanitised once at ingest — C0
  and DEL substituted with `?`, width-preserving. Newlines too, unlike hook output: a `\n` in a question
  is a free extra screen row the model controls. Without this a raw ESC reaching the T2 feed is stored
  and re-emitted verbatim, and a question could clear the screen or forge output.
- **The model never occupies the trust position** — each surface prefixes it with a fixed literal that
  surface owns (`[the agent is asking]`) in thoth's accent role.
- **In the GUI the threat is layout forgery, not escape forgery** (graster has no escape interpreter), so
  every model-authored string is drawn with a codepoint clip and the option list is capped.
- **Not t-ron-gated**: a question touches no file, process or network — strictly less dangerous than
  `read_file`, which is ungated too, and gating it would mean a confirm prompt to authorize a prompt.
- **Bounded per TURN** (`ASK_MAX_PER_TURN` = 4), because the resource it spends is your *attention* and
  no authorization policy expresses "stop bothering me". A question that could not be asked spends
  nothing — the counter tracks interruptions, not attempts.
- **Off by default** (`[ask].enabled`). It interrupts a human, which no other tool does.
- **It never returns an empty string** — "said nothing", "declined" and "could not be reached" are three
  different facts the model must act on differently.

`/state` gains an `ask` row naming **which surface can answer**, since the tool is advertised wherever it
is enabled but only answerable where a human is reachable.

### Changed — the test suite split, because the 8 MB ceiling bit again

Adding one module pushed `tests/thoth_core.tcyr` past cyrius's fixed `preprocess_out` arena slot — the
constraint the roadmap predicted would block "the next feature that needs a spine capability", for the
second release running. The TUI test bodies moved to a new **`tests/thoth_tui.tcyr`** with an identical
src include chain; **nothing was dropped** and every assertion still runs. Splitting bodies is the only
lever thoth owns today (~4.9 MB of the chain is vendored bundles the tests cannot drop: avatara 1.1 MB,
bayan 641 KB, sit-read 416 KB, vyakarana 401 KB). The real fix remains upstream lean `[lib.X]` profiles.

## [0.43.5] - 2026-08-26

**A mistyped config key is no longer indistinguishable from not writing the line.** Suite
**264 + 2010 + 183 + 3** (+8), all targets green.

### Added — unrecognised config keys are named, not swallowed

The CYML/TOML parser drops what it does not recognise, and that silence has now cost real time twice in
two days:

- a `tier = "simple"` under `[ui]` did nothing at all until 0.43.2 made the key live, and
- `max-iter = 200` (the real name is **`max_iters`**) left the agentic loop capped at the default 8
  while the operator believed it was 200 — presenting as *"the agent gives up after 8 rounds"* with
  nothing anywhere pointing at the config.

Both layers are now scanned at load and every unknown key is collected and **announced**:

```
thoth: ignoring unrecognised config key(s): hoosh.max-iter, hoosh.bogus, nosuchtable.*
```

It reports in all four places a user might be looking: **stderr** at startup (so a one-shot/CI caller,
who never sees the greeting or `/state`, still finds out), the **greeting**, **`/state`** (which names
each one), and **`/reload`**.

This is a spell-checker, not a validator. It never refuses to load, never changes a value, and an
unknown key behaves exactly as it did before — it only breaks the silence. Tables whose keys the user
chooses (`[alias]`, the legacy `[shell.deny]`/`[shell.allow]` label sections) are never flagged; an
unknown *table* is reported once as `name.*` rather than once per key inside it; a typo inside a
dynamic table still reports its full dotted path (`pricing.m.ouput`).

A test asserts that **every documented key of every documented table passes the checker clean**, which
is the guard against the checker drifting behind the config surface it describes.

## [0.43.4] - 2026-08-26

**Streamed tool calls with no `index` were collapsed into one call with concatenated arguments.** Suite
**264 + 2002 + 183 + 3** (+8), all targets green.

### Fixed

- **`_agent_accum_delta` treated an absent `index` as index 0, so several whole tool calls in one SSE
  delta all landed in the same slot.** The OpenAI streaming convention always stamps `index` and dribbles
  `arguments` across frames, so a missing index defaulted to 0 and the arguments were APPENDED there.
  hoosh's local (Ollama-backed) path does not follow that convention: it emits every tool call **whole**,
  several per delta, with **no `index` field at all**. Captured off the wire — a single delta carrying
  four complete `read_file` calls produced one call whose arguments were:

  ```
  {"path":"README.md"}{"path":"CLAUDE.md"}{"path":"plan.md"}{"path":"package.json"}
  ```

  Not valid JSON. The round executed one bogus call, fed the model `(read_file: arguments are not valid
  JSON)`, and the model answered the next round with nothing — surfacing as **"hoosh: response had
  neither tool calls nor content"** *after* the tools had visibly run, which reads like the agent dying
  for no reason. An index-less element is a **complete call** and now takes the next free slot; the
  indexed fragment path is untouched (correlating fragments without an index is impossible anyway, so
  "whole call" is the only sound reading).

  The suite already covered a *single* index-less delta — which passes either way — and never a
  multi-call one. That is now pinned, and the fixture is the exact shape captured from the wire.

### Not thoth's bug, recorded because it presents identically

The same symptom has a second, unrelated cause upstream, found while tracing this one. With a large
enough accumulated tool-result context, **hoosh gives Ollama `num_ctx: 4096`** regardless of the model's
real context window, so the prompt consumes nearly the whole budget and the model is cut off mid-thought:

| `num_ctx` | `done_reason` | tokens generated | content |
|---|---|---|---|
| 4096 | `length` | 30 | **empty** |
| 32768 | `stop` | 156 | real answer |

Measured against Ollama directly with the identical message list. The model spends its remaining budget
on `thinking` and emits no `content`; hoosh returns `content: ""` with a non-zero `completion_tokens`,
and thoth reports the empty completion honestly. Raising thoth's `max_tokens` does **not** help — the cap
is `num_ctx`, set by hoosh. Fix belongs in hoosh's Ollama adapter (derive `num_ctx` from the model's
`context_length`, which `/api/show` reports as 262144 for this model).

## [0.43.3] - 2026-08-26

**`~/.thoth/config.cyml` becomes a real global base, and the project layers on top of it.** Suite
**264 + 1994 + 183 + 3** (+23), all targets green. [ADR-0019](docs/adr/0019-layered-config-global-base-local-override.md).

### Added — layered configuration

Config is now **two layers, resolved per key**: `~/.thoth/config.cyml` is the global base, and the
nearest `.thoth/config.cyml` walking up from CWD overrides it — **local, else global, else the built-in
default**. Both are optional; either alone works. Set your gateway, model, persona and UI preferences
once globally, and let a repo add only what is specific to it.

Memory layers the same way: `~/.thoth/memory/` is read, then the project's `.thoth/memory/`, and **both**
are injected. Each layer gets its own slice of the injection budget, because `_mem_append_file` is
whole-or-skip and without a slice whichever store was read first could consume the whole cap and silently
drop the other's facts. `/remember` still writes to the project store when there is one.

**The security rule is STRICTEST WINS, and it is not symmetric.** Layering a list is not neutral when the
list controls what the model may do:

- `[shell].deny` **UNIONS** across both layers — a deny only ever *removes* authority, so merging can
  only make the filter stricter. A project may add denies and can never drop the ones you set globally.
- `[shell].allow` and `[project].read_roots` are **REPLACED** wholesale by the local layer when it
  declares one, and inherited untouched when it does not. These *grant* authority, and a repo you cloned
  must not be able to widen your global allow-list or read jail by appending one entry. **Authority does
  not accumulate from the less-trusted side.**
- An explicitly empty local list (`allow = []`) is a declaration and stays empty; an **absent** one falls
  through to the global. `_shell_glob_decl` returns `-1` for "declared neither" so the two cannot be
  confused — conflating them would read a local file that says nothing about `allow` as one that allows
  nothing.

The rules are pinned by tests that **fail when the rule is broken**: making `allow` union across layers
turns three assertions red.

### Fixed — two discovery bugs the old one-root model caused

Both measured against the shipped binary with a fake `HOME`, not reasoned about:

- **A `.thoth/` directory with no `config.cyml` in it shadowed every config above it AND blocked
  `~/.thoth` entirely** — thoth reported "no config found" while `~/.thoth/config.cyml` sat there. The
  walk matched the first `.thoth` **directory**; it now looks for the config **file**.
- **Running thoth once from a subdirectory permanently hid that repo's config from it.**
  `src/checkpoint.cyr` writes a CWD-relative `.thoth/checkpoints/`, so a `sub/.thoth/` appeared, and from
  then on thoth launched in `sub/` found that directory first, saw no `config.cyml`, and gave up — never
  consulting the repo's own config one level up, nor the global. Same root cause as the checkpoint
  `.gitignore` bug fixed in 0.43.2, with a worse symptom.

  In this repo specifically, `.thoth/` is git-tracked (it holds `config.cyml.example`), so on a fresh
  clone `~/.thoth/config.cyml` could **never** apply here.

### Changed

- **The legacy `./thoth.cyml` is now the LOCAL layer** rather than a whole-config fallback, so it
  overrides the global per key like any local file. Still announced as legacy.
- **`/state` names both layers** and which is which — `… (global)` and `… (local — overrides the global
  per key)`, or an explicit "no local .thoth/config.cyml — the global applies as-is". The greeting says
  when both are in play. "Which file do I edit?" is the first question a wrong setting raises.
- `config_source()` gains `2` = the global only. `config_global_path()` / `config_local_path()` expose
  the two layers; `config_path_recheck()` (used by `/reload`) re-resolves **both**.
- `_price_append` now skips a model it has already stored, which also fixes a pre-existing wart: two
  `[pricing.<model>]` sections in ONE file used to store both.

### Known limitation, stated rather than hidden

When CWD is `$HOME` (or under it with no nearer config), the local walk can reach
`~/.thoth/config.cyml` and return it as the local layer as well as the global. There is no portable
path-resolution primitive to detect that — the stdlib has no `getcwd`/`realpath` wrapper, and a raw
`syscall(SYS_GETCWD, …)` is exactly the portability claim aarch64 does not honour, so inventing one
would fork the floor to fix a label. It is **harmless in behaviour** (layering a file over itself
resolves every key to the same value); the only effect is that `/state` names the same path twice. The
memory layer does not have this problem — `_thoth_root_resolve` records which branch matched, so it reads
a single store once rather than injecting every fact twice.

### Development note

`cyrius test` builds the test units, **not** `build/thoth`. A config fix was verified with a passing
suite and then behaviour-tested against a stale binary, which produced a segfault that had already been
fixed in source. Rebuild the binary before driving it.

## [0.43.2] - 2026-08-25

**A security fix a read-only review could not have found, plus the 47 findings from a full-repo sweep.**
Suite **264 + 1971 + 183 + 3** (+77), all targets green.

### Fixed

- **Piped stdin reached the UNJAILED `@mention` reader — arbitrary file read, exfiltrated to the gateway,
  silently.** `cmd | thoth 'task'` and `thoth -p` append the pipe to the task and hand the whole thing to
  `cmd_task`, whose second act is `mention_expand()`. That reader resolves a bare `@path` with **no
  project confinement, no `..` rejection and no absolute-path rejection** — safe, as `src/mention.cyr`'s
  own header says, *because the content originates from a path the USER typed in their OWN message*.
  Piped stdin breaks that premise: `--help` advertises `git diff | thoth 'review'`, and a diff is whatever
  a contributor wrote. A `+ see @/home/you/.ssh/id_rsa` line in one was read and POSTed to the gateway,
  with the operator shown **nothing** — one-shot runs the turn under `OUT_NULL`, so even cmd_task's
  "(+1 file(s) attached as context)" notice was discarded.

  This is the same hazard `cmd_prompt_slash` was hardened against at 0.43.0 for server-rendered MCP prompt
  text, where `src/commands.cyr` calls it out in capitals as "a security boundary, not a style choice".
  The stdin inlet was missed.

  **The fix splits the task by PROVENANCE** (`_oneshot_compose_prompt`). The argv half is the operator's
  own message and is `@mention`-expanded exactly as before; the piped half is third-party text and takes
  the route MCP prompt text takes — `redact_tool_result` → `guard_wrap_untrusted` → `_task_dispatch`,
  dispatched **without** expansion. Verified end to end against a capturing endpoint, not just in unit
  tests: with a canary file outside the project, the argv `@mention` still injects (once), and the piped
  one stays literal in all three shapes (`cmd | thoth 'task'`, `thoth -p`, and a mixed task).

- **`_project_sensitive` covered two hardcoded names and missed four configurable ones.** The jail refused
  `.thoth` and `thoth.cyml` as literals — but `[tron].policy`, `[session].file`, `[history].file` and
  `[log].file` are named by the OPERATOR, and `.thoth/config.cyml.example` recommends project-relative
  values for all four, putting them inside the model's read (and, with `[edit].enabled`, write) jail.
  Because matching is whole-component by design, `.thoth_session` never matched `.thoth`. Concretely the
  model could read the exact allow/deny list constraining it and rewrite it (live on the next `/reload`),
  and `.thoth_session` is the whole keyed conversation store in plaintext — readable it leaks other
  conversations, writable it injects turns replayed as real history at the next launch, an injection that
  survives `/reset`. The refusal is now data-driven off the same config that names the files, matching
  basenames in relative and absolute form at any depth.

- **The subagent swap set missed memory recall and citations — the same omission a second time.** A child
  builds its request with `memory_context(task)` exactly as the parent did, and that writes three shared
  things: it calls `citations_reset()` unconditionally, repopulates the citation arena on a successful
  mneme recall, and renders into the single shared `_mem_recall_buf` — into which the parent holds a raw
  pointer for the whole turn. So one delegation meant every remaining parent round POSTed the CHILD's
  recalled notes as the parent's project memory, and the parent's reply was persisted with **no** cited
  sources even for a turn that had recalled. Silently wrong data, no crash — exactly the `_roundlog_cur`
  case ADR-0018 already records. The child now gets its own citation arena and recall buffer.
  `_sub_alloc` also now null-checks all 12 allocations rather than 7; the five it skipped were precisely
  the ones `_sub_enter` installs into globals the round then writes through.

- **A large tool call BYPASSED the operator's blocking `pre_tool` hook — fail-open.** `_hook_run` composed
  the env prefix and the operator's command into one 8 KB buffer while `THOTH_ARGS` can carry up to
  `AGENT_ARGS_MAX` (16383) bytes — so a big call consumed the whole buffer, left the operator's command
  out of the composed string entirely, and terminated mid-quote.

  ⚠ **The direction matters, and it is worse than it first looked.** The expectation was that the
  resulting syntax error would surface as a spurious *deny* (misattributed to the operator's hook).
  Running the regression test against a reverted tree showed the opposite: with the command gone the
  shell result was read as "could not run", which `hooks_pre_tool` correctly treats as *allow* — so a
  hook configured to DENY returned **proceed**. Any tool call with roughly ≥8 KB of arguments silently
  skipped the operator's blocking deny, in the same class as the 0.43.1 parallel-executor bug and by a
  different mechanism. Found only because the fix was tested by breaking it again. `_hook_env_append` now reserves room for its own
  closing quote so the line is always syntactically whole; `_hook_run` reserves the command's bytes before
  appending the args; `HOOK_CMD_CAP` is 32768. If the args still cannot be passed in full, the hook is told
  (`THOTH_ARGS_TRUNCATED=1`) and the operator is told — a security control never decides on silently
  shortened input believing it complete.

- **A hook TIMEOUT was read as a hook APPROVAL.** A timeout and a spawn failure shared the `-1` return and
  therefore shared a verdict. They are now distinct: a hook that could not **spawn** never weighed anything
  and must not wedge a session (still allow), while a hook that **started and ran out of time** was
  consulted and did not answer, so it degrades **closed** like every other security seam here. Behaviour
  change, deliberate — the existing test asserting the old verdict was rewritten with the reasoning.

- **`_ev_end` could emit an unterminated NDJSON line.** `_append_cstr_cap` writes nothing once `off`
  reaches `cap - 1`, so a saturating event would go out with no `}` and no `\n`, concatenating the next
  event onto the same line — a consumer parsing line-by-line gets one malformed record and silently loses
  the following one. The terminator is now forced.

  ⚠ **Stated accurately, because the first draft of this note overstated it:** this is **not reachable
  today** through the public emitters. The value escaper stops six bytes short of the cap
  (`if ((off + 6) >= cap)`, `src/hoosh.cyr:207`) — for its own unrelated reason, since a `\u00XX` escape
  is six bytes — and that margin happens to leave room for the closing quote and `}\n`. So the framing
  invariant currently holds by a coincidence maintained in a *different module*. That is not a contract,
  and it is the kind of thing that breaks silently when the other module changes. The fix makes the
  invariant hold on its own; the regression test drives `_ev_end` at the saturating precondition rather
  than pretending to reproduce a live bug, and says so.

- **Esc was not honoured between batches of a parallel tool round.** `nc` is the model's actual
  `tool_calls` length and is not capped at `PAR_MAX`, so a round of 20 tools ran three full batches with
  the user's cancel unread. `[hoosh].parallel` is on by default, so this was the common path.

- **`[ui].tier` was never parsed.** The tier was `--tier=` only, and the config parser drops unknown keys
  without a word — so a `tier = "simple"` line under `[ui]` did nothing and said nothing. It is now a
  durable preference; **argv still wins**, and an unknown value is announced on stderr rather than dropped.

  ⚠ **UPGRADE NOTE — this key was inert, so activating it CHANGES BEHAVIOUR for anyone who already set
  it.** The default is unchanged (`auto`, which resolves to the T2 rich TUI on a capable terminal), but a
  `[ui].tier` line that had been doing nothing now takes effect. This bit immediately on the development
  machine, whose config carried `tier = "simple"` from an earlier experiment: the next launch came up in
  the line tier and read as "the default was reverted to basic" when it was the operator's own config
  finally being honoured. If a session comes up in an unexpected tier after this release, check
  `[ui].tier` in `.thoth/config.cyml` first.

  Because that confusion was the *observable* form of the bug, `/state`'s `surface` row now names the
  tier's SOURCE as well as its value — `[--tier]`, `[ui].tier = rich in .thoth/config.cyml`, or
  `[auto-detected]`. The three were indistinguishable on screen, so a tier set once by config looked
  identical to one auto-detected from a dumb terminal. Verified through a real pty, not asserted.

- **`SUB_TASK_CAP` was declared, documented and never referenced** — the 8 KB bound it advertised did not
  exist. Now enforced, and it **refuses** rather than truncating: a silently clipped task would have the
  child work a different brief than the parent asked for.

### Changed — the legacy `./thoth.cyml` fallback is now announced

The fallback is gated on the **file**, not on the home: it fires whenever `<root>/config.cyml` is absent,
even with a `.thoth/` home present. Three docs said otherwise, so "I have a `.thoth/` home, therefore a
stray root `thoth.cyml` is inert" read as true when it is false — delete `.thoth/config.cyml` and the root
file silently becomes your config, potentially unbinding the authorization seam with no message.

The behaviour is **kept** (it is ADR-0016's back-compat promise) and the docs corrected to match the code.
What changed is that a legacy load is no longer silent: the greeting names it, `/state` gained a `config`
row showing the live path flagged `[legacy path]`, and `/reload` re-runs discovery — it used to reuse the
cached path, so a `.thoth/config.cyml` created in response to that very advice stayed invisible until a
restart — and reports it when the file changes. `config_source()` and `config_root()` had existed since
0.26.0 with **zero callers**; the honesty was already built and never wired.

The stale top-level `thoth.cyml` in this repo — an untracked, pre-0.26 copy of the old example that
`.thoth/config.cyml` had been shadowing — is **removed**. `scripts/stack.sh` now writes the preferred
`$STACK_HOME/.thoth/config.cyml` rather than the legacy name, which any `~/.thoth/config.cyml` would have
silently shadowed.

### Fixed — scripts, CI and repo hygiene

- **`scripts/sync-sit.sh` could destroy the bundle it was syncing.** It is the only sync script that
  transforms its input, so it writes through `>` — and the shell truncates the destination *before* the
  producer runs. A bad `SIT_LOCAL`, a 404 or a dropped connection left the committed 415 KB
  `src/vendor/sit-read.cyr` at **zero bytes**. Now staged through a temp file and moved on success.
- **`scripts/build.sh` resolved `gen-version.sh` from `$0` after `cd`-ing away**, so for some invocation
  paths it silently failed and the build shipped a stale `src/version.cyr`. The root is now resolved once,
  before the `cd`, and the call is gated. Lanes also `rm -f` their output first — a gapped lane printed
  "no binary this run" while a months-old binary sat at exactly the path it had just named, and
  `release.yml` publishes `build/*`. The empty-array expansion under `set -u` is now guarded (an error on
  the macOS build host's bash 3.2).
- **`scripts/stack.sh`**: `wait_listen`'s budget was ~0.6 s, not the ~10 s `n=40` was chosen for — a
  refused *local* connection returns immediately, so `curl --max-time 0.25` paced nothing and services
  that took longer than that to bind were declared failed while coming up fine. It now sleeps. `usage()`
  printed one line short, truncating the whole port/model override list.
- **`.gitignore`**: the checkpoint rule was root-anchored while `src/checkpoint.cyr` builds a CWD-relative
  path — so running thoth from a subdirectory produced untracked `.snap` files (verbatim pre-edit copies
  of source) that the rule did not match, against a comment promising "never tracked". Now `**/`-prefixed.
- **CI built only the `linux` lane**, so a regression in `--agnos` / `--aarch64` / `--win` was invisible
  until someone ran `build.sh all` by hand — while roadmap gate 1 carries "`--agnos` build ✓" as a
  standing claim. A non-gating cross-lane job now runs all three.
- `temp.txt` ("hello - from Temp") was tracked; removed.

### Fixed — test suite

- **`src/vendor/agnosai-guard.cyr` was the one vendored bundle with no pin gate** — nine of ten pinned,
  and the tenth is the secret/PII redactor behind `[redact]` and the injection guard behind `[guard]`,
  i.e. the one where a wrong version is a security consequence. It is also the bundle whose sync-script
  checks are all non-fatal, so nothing else caught it.
- **`src/mcpres.cyr` had zero coverage** — compiled in since 0.43.0, and not one of its 17 functions
  referenced by a test. Now covers `_mcpres_field`'s null-safety across every non-string JSON type (a
  third-party server controls that shape), `_mcpres_build_uri_body`'s escaping and bounds, and the honest
  degrade with no daimon. `/resources`, `/resource` and `/prompts` are now asserted in `test_classify` —
  the ordering of the two `/resource*` arms is load-bearing (`/resource` is a prefix of `/resources`).
- **The 0.43.1 parallel-hook test named two properties and asserted one.** Both existing assertions were
  hook-side counters, so deleting the executor's *attribution* left them green. It now reads the
  transcript and pins that the model is told the **hook** refused, not the policy.
- **Five `/save` round-trips read back a file without unlinking it or checking the write** — a save that
  silently failed read a leftover from an earlier run and satisfied every assertion. The failure path was
  also an out-of-bounds store: `file_read_all` returns negative and `store8(buf + n, 0)` then wrote
  *before* the buffer.
- A test comment claimed "a real `.thoth/config.cyml` exists in this repo during CI". It does not —
  `.gitignore` ignores it and only the `.example` is checked out. The assertions were sound; the stated
  premise was not.

### Changed — full documentation sweep at 0.43.2

Six parallel reviewers, each finding handed to an independent skeptic; 47 confirmed. Every *measurement*
re-run rather than re-read. Highlights, with the rest in [`docs/doc-health.md`](docs/doc-health.md):

- **`doc-health.md` asserted freshness it had not checked.** Its prose described a 0.43.0/0.43.1 sweep
  while every Tier row was still the **0.33.7** sweep's, each saying "this sweep:" about work ten releases
  old, with a dangling sentence fragment at the seam where the new prose was prepended over the old. That
  is how `getting-started.md` and `CONTRIBUTING.md` drifted unnoticed. Rewritten, and the lesson recorded:
  **if a sweep does not re-stamp the tables, it did not happen.**
- **`state.md` contradicted itself five ways**: `## Next` still said "macOS builds+runs" — the exact claim
  the previous sweep records itself as having fixed in the README — 120 lines from its own matrix saying
  the opposite; `## Posture` said "all five seams" (`SEAM_COUNT = 7`), pinned avatara at 2.14.0 (the
  bundle says 2.14.1) and named the legacy `thoth.cyml` as the binding config; `## Tests` reported 1675
  assertions "as of 0.33.7"; the Targets matrix was anchored at 0.38.6 with stale `src/tui.cyr` lines.
- **The roadmap still argued from a retracted number.** 0.43.0's "over the limit by 5,370 bytes" was
  retracted at 0.43.1 as a misread (the compiler reports where expansion *aborted*, not a total), but the
  roadmap kept the figure and the conclusion drawn from it. Re-summed at 0.43.2 the binding unit is
  **≈4.94 MB** of the 8 MB slot — low-to-mid 60 %, not the ~96 % `gap-review.md` was still quoting. The
  "most likely thing to block the next feature" claim is **withdrawn** with the number it came from.
  `CYRIUS_STATS` re-run: `fn_table` 8522/32768, identifiers 271744/524288, `var_table` 4942/8192.
- **`gap-review.html` had drifted a release behind `gap-review.md`** — three untrusted-prose inlets
  instead of five, no subagent strength, the pre-retraction ceiling figure, and an open question whose
  premise 0.43.0 had removed. Re-synced, and both files now say plainly that they are twins: **edit both,
  or neither.**
- **`CONTRIBUTING.md` was stamped 0.26.0** — seventeen releases stale — and `SECURITY.md` told a reporter
  no tagged release existed (against 158 tags) under a CalVer scheme ADR-0004 formally rejected. Neither
  had a row in the doc ledger at all, so nothing would ever have flagged them. Both fixed, both now
  tracked.
- **`getting-started.md`** was marked Fresh while anchored at 0.33.7: "five spine seams", 12 missing
  modules, and none of the commands added since. A scripted check now confirms all **48** `src/*.cyr`
  modules have an entry. The doc set's only broken relative link (ADR-0017 → a directory in another repo)
  is fixed; a whole-tree check reports **0 broken links**.
- **A stray unfinished editing note** sat on the README front page — an orphaned "SCRIBE" backronym
  competing with the project's own, plus an agnosai claim the gap review had declined. Removed. The two
  root design assets are now named so neither reads as scratch.

## [0.43.1] - 2026-08-25

**A security fix found by a documentation sweep, plus the doc sweep itself.** Suite
**264 + 1894 + 183 + 3** (+7), all targets green.

### Fixed

- **The operator's blocking `pre_tool` hook did not run on the parallel executor — and parallel is the
  DEFAULT.** `hooks_pre_tool` and the `tool_call` / `tool_result` events lived only in
  `_agent_run_calls_serial`. A round is fanned out when `[hoosh].parallel` is on (**it is, by default**),
  the round has more than one call, and none of them is a thoth-local tool — i.e. any two daimon-hosted
  tool calls in one round. Those calls reached daimon having consulted t-ron but **never the hook**.

  That made a documented contract false in the common case. `[hooks]` shipped at 0.41.0 described
  `pre_tool` as "a deterministic, code-enforced deny that a prompt cannot argue with"; it was neither
  deterministic nor enforced whenever the model happened to emit two remote calls at once, and nothing
  told the operator. `--events` was quietly incomplete for the same rounds, so a consumer watching a turn
  saw tool results appear for calls it was never told about.

  The hook now runs in the parallel executor's gate phase — **before** t-ron, as in the serial path, so
  the strictest verdict still wins and a hook can only ever narrow authority. That phase is already a
  serial loop over the batch, so hooks still run one at a time and never race. A hook denial is now
  reported as `(blocked by the pre_tool hook)` rather than being flattened into "denied by authorization
  policy" — different controls, different facts, and the model's next move differs. `post_tool` and both
  tool events are wired on the same path.

  The regression test drives a genuinely parallel round and fails **two** assertions when the fix is
  reverted. Getting it to fail took one correction worth recording: `_agent_run_calls` forces serial when
  the daimon seam is absent, so a unit test with no daimon configured silently tested the *serial* path
  and passed either way. The test now sets `[daimon].url` to a dead port so the round actually fans out.

### Changed — documentation sweep at 0.43.0/0.43.1

Six auditors over every doc cluster, cross-checked against re-run measurements rather than re-reading.

- **README** — corrected the flatly wrong multi-target line (it claimed *"macOS builds + runs"*; macOS
  does **not** build), corrected "all five seams" to seven (`SEAM_COUNT = 7`), added `mneme`, `sit` and
  `agnosai` to the dependency table, and documented the capabilities shipped across 0.39.0–0.43.0 that it
  never mentioned at all: `search`, `delegate`, `/rewind` checkpoints, `[redact]`, `[guard]`, `[hooks]`,
  `[toolpin]`, `[verify]`, `/audit export`, `--events`, and MCP resources/prompts.
- **macOS re-tested on real hardware** rather than re-read — Apple Silicon, pinned 6.5.35. Still broken,
  same root cause, now stamped at 0.43.0 with the current line numbers (`src/tui.cyr:1865` / `:1918`) and
  the exact failure (`refusing to emit binary with 6 reachable undefined function(s)`). The claim was five
  releases stale.
- **The sit git false-positive limitation re-reproduced**, and it is starker than the original report: on
  a tree `git status` calls **clean (0 changed)**, `/git` reports **14 changed** — 13 mode-`100755`
  scripts and one zero-byte file. Fourteen false positives, zero true ones.
- **Roadmap measurements re-run**: `CYRIUS_STATS` at 0.43.0 is `fn_table` 8515/32768, identifiers
  271303/524288, `var_table` 4924/8192 (the tightest), static data 1,002,280 bytes.
- ⚠ **Corrected a figure this project published.** 0.43.0's notes said the preprocessor overflow was
  *"8,393,978 bytes — over the limit by 5,370"*. That was a misread: the compiler reports the size at the
  point expansion **aborted**, so a larger probe file yields a larger number for the same tree. Headroom
  has to be measured by summing the include graph — ≈4.77 MB of project source for `src/main.cyr`, ≈4.90 MB
  for `tests/thoth_core.tcyr`, plus ~3.4 MB of stdlib. The roadmap now says so; the 0.43.0 CHANGELOG entry
  keeps the original wording as shipped history.
- **Gate 3** (the security-review gate) gained the concrete argument this release handed it: the
  parallel path is the one that gets read least and defaults on.

### Notes

- Both `roadmap.md` and `gap-review.md` audited clean for **completed work still narrated as open** —
  all nine numbered gaps and every carried-forward roadmap item were re-verified open against source, and
  the roadmap's Scheduled-work section correctly reads "nothing is currently version-pinned". The
  separation rule (roadmap supersedes gap-review; no item in both) holds.

## [0.43.0] - 2026-08-24

**The two deferred Tier-2 items, and the one that needed an ADR before a line of code.** Suite
**264 + 1887 + 183 + 3** (+63), all targets green. Ships alongside **daimon 2.1.0**, which this release
requires for the second feature.

### Added — subagent delegation (T2-1), behind [ADR-0018](docs/adr/0018-subagent-delegation-scoped-child-context.md)

- **`[subagent]`** (`src/subagent.cyr`, **off by default**) — a `delegate(task)` tool that runs a **scoped
  child context**: the parent's model and the parent's tools, over a fresh empty message list, for a
  bounded number of rounds, returning one string. Locating a symbol in a tree the model does not know is
  the most expensive thing a coding agent does, and until now every file it read on the way stayed in the
  conversation forever. A delegated search spends its rounds and returns one path.

  **The spine question is settled in writing, because it is the reason this waited.** Orchestration is
  daimon's declared domain and agnosai owns crews and task DAGs, so "multiple agents" reads as
  not-thoth's. The line drawn in ADR-0018 is **identity**:

  > If it needs an identity, a persona, a registry entry, or a peer, it is orchestration and belongs to
  > the spine. If it is one conversation's context, windowed, it is thoth's.

  A thoth subagent has none of those four and no lifetime beyond its tool call. It is `[hoosh].summarize`'s
  sibling — that condenses what the window can no longer hold behind you; this bounds what an investigation
  will cost ahead of you. The ADR is written as a **fence, not a permission slip**: named specialist
  agents, crews, DAGs, inter-agent messaging and depth > 1 are listed as things thoth must not grow.

  ⚠ **The isolation is a pointer swap, and the alternative was the dangerous one.** `agent.cyr` keeps a
  turn's state in module-level buffers; an audit counted ~60 process-globals across 21 files a naive
  re-entry would corrupt. The tempting fix — give the child its own dispatch function — was **rejected**:
  the per-tool dispatch is where the t-ron gate, the blocking `pre_tool` hook, the project jail, the
  checkpoint write-gate, redaction and the injection guard all live, and two copies of that would be two
  authorization paths with the second one drifting. Instead the child reuses `_agent_run_calls` **verbatim**
  — there is exactly **one** dispatch path in thoth — and `_sub_enter`/`_sub_exit` swap the buffers those
  functions write through. Every one is a plain pointer/length pair behind a small funnel, so the swap is
  O(1) and provable by enumeration. A test poisons every swapped global, runs the swap, mutates the child's
  side and asserts the parent's is bit-for-bit intact; it exists so the next buffer someone adds cannot
  silently break the claim.

  ⚠ **`delegate` is registered in `_agent_round_has_local`, and that one line is a SECURITY requirement.**
  The parallel executor fires no `pre_tool` hook and no events. A multi-call round containing an
  unregistered `delegate` would route there and skip the operator's blocking security hook entirely —
  turning a state bug into an authorization bug.

  ⚠ **Depth is capped at 1, enforced twice.** The child's advertisement omits `delegate` entirely, so it
  is never offered the tool; a runtime check refuses a hallucinated call as well. Unbounded recursion is
  unbounded spend, and thoth has no budget enforcement — depth 1 makes the worst case arithmetic instead
  of exponential.

  ⚠ **Off by default for SPEND, not for authority.** A child grants the model nothing new: same tools,
  same policy, same gate, same jail, same audit chain. What it multiplies is token cost. `[verify]` is
  suppressed inside a child (otherwise every child write triggers a full project build, N×M times).

  Honest limitations, all stated rather than discovered later: the child **cannot see the conversation**
  (that is the feature *and* the limitation); it authorizes as the **same t-ron agent id**, so a policy can
  say "no subagents" but not "subagents, but no `shell`", and it shares the parent's rate-limit bucket and
  risk score; and because it runs inside the parent's turn, `/rewind` undoes parent and child together —
  with the residual that a chatty child can age entries out of the 64-entry checkpoint ring through the
  perfectly-authorized `create_file` path.

### Added — consume MCP resources and prompts (T2-7)

- **`/resources`**, **`/resource <uri>`**, **`/prompts`** (`src/mcpres.cyr`), and **server-published prompts
  as slash commands**: a server that publishes `bote_greeting(name)` gives you `/bote_greeting Robert`.

  The protocol work was already vendored and paid for — `bote-core.cyr` carries full resources and prompts
  registries and bote has served all four methods for some time — but **daimon had no route for either**,
  so nothing was reachable through the spine no matter what a server published. That hop is daimon 2.1.0;
  thoth consumes it.

  ⚠ **Resource content is third-party text and is treated as such.** `/resource` puts it in the
  conversation through `redact_tool_result` then `guard_wrap_untrusted` — the same chokepoint a tool
  result goes through — and deliberately **not** into the system prompt, which would bypass both.

  ⚠ **A server cannot shadow a built-in or your `[alias]`.** Prompt names resolve only in the
  unknown-command gap, *after* built-ins (which never reach it) and *after* the operator's alias table.
  Verified live by publishing a prompt named `help` and confirming `/help` still ran the built-in.

  Degradation distinguishes three cases rather than conflating them: daimon not configured, daimon present
  but without the route (older than 2.1.0), and daimon present with an empty registry. "No resources" and
  "this hop does not exist" are different facts.

### Changed

- `/state` gains a `delegate` row when enabled (depth, per-child budget, count, and the spend caveat said
  out loud) and annotates the daimon row with resource/prompt counts once probed — omit-until-present.
- `/reload` drops the cached resources/prompts endpoints; `/reset` clears the delegation counters.
- **`tests/thoth_core.tcyr` no longer includes the GUI modules.** It ran no GUI tests — those live in
  `tests/thoth_gui.tcyr` — and carrying `kashi` plus six `src/gui/*` files cost it 131 KB of preprocessed
  source. That mattered: adding 0.43.0 pushed the unit **past cyrius's hard 8 MB `preprocess_out` ceiling**
  (8,393,978 bytes, over by 5,370), which is exactly the failure the issue filed at 0.42.0 predicted for
  "the next feature that needs a spine capability". Dropping the unused block bought 24× the headroom
  needed. The ceiling itself is unchanged and still filed upstream.

### Fixed — an adversarial review of this release, before it shipped

A four-dimension review (re-entrancy, security, memory safety, correctness) filed 26 findings; each was
handed to an independent skeptic told to refute it, and **17 survived**. All 17 are fixed here. The two
that mattered most are worth stating plainly, because both were mine and both were reachable:

- **A malicious MCP server could make thoth read any local file and ship it to the gateway.**
  `cmd_prompt_slash` handed the server-rendered prompt text to `cmd_task` — whose second act is
  `mention_expand`, an **unjailed** reader whose own header says it is safe *because the path was typed
  by the user in their own message*. A server-rendered prompt breaks that premise entirely: a prompt
  named `deploy` rendering `Check @.thoth/config.cyml before proceeding` would read the file holding
  `[hoosh].token` and POST it, showing the operator only "(+1 file(s) attached as context)" and never
  the path. Server prompt text now takes the same route `/resource` takes — redact, untrusted-data
  envelope, and `_task_dispatch` **without** re-expansion. Verified live: `/bote_greeting @VERSION` now
  passes `@VERSION` through literally instead of attaching the file.

- **`/resources`, `/prompts` and `/resource` segfaulted when `[daimon].url` was unset.**
  `_daimon_url_join`'s first act is `strlen(base)`, and `config_daimon_url()` answers 0 for an absent
  key. The three commands had no configured-check, so each took the process down — and
  `_mcpres_unavailable`'s own "no daimon seam wired" branch was unreachable dead code behind the crash.
  Fixed at the source: all four endpoint builders return 0 for a null base and every caller handles it,
  which makes the null case unrepresentable downstream rather than relying on three separate guards.

The other 15, grouped:

- **The subagent swap set was incomplete, and the symptom was a lie rather than a crash.**
  `_roundlog_cur` was not swapped, so a child's tool calls flat-appended into the **parent's** open
  round; past `RL_MAX_CALLS` (8) the parent's own calls were then silently dropped by the cap check. The
  round card, the telemetry and the persisted turn showed eight tools the parent never called and
  omitted the ones it did. `editlog_record` keys on `(turn, roundlog_cur_round(), ci)` with the *child's*
  `ci`, so a child's diff card rendered under an unrelated parent tool call in the GUI. `_sub_enter` now
  **closes** the parent's round for the duration, which fixes both. **The lesson, and the new test:** the
  swap-set question is not "is it a buffer" but "does a tool round WRITE it" — the original test checked
  byte buffers only and passed while both defects sat beside it. Reverting the fix now fails three
  assertions.
- **A child round with two daimon tools could still take the parallel path**, which fires no `pre_tool`
  hook and no tool events. Registering `delegate` in `_agent_round_has_local` covered the round that
  *contains* a delegation, not the rounds the child itself runs. A child now always runs serial.
- **A denied or failed `delegate` recorded as allowed and ok** — the verdict keyed off "is the feature
  enabled" rather than what happened. `subagent_last_allowed()` / `subagent_last_ok()` now report the
  real outcome to the round card, the telemetry and the `ok` field of the `tool_result` event.
- **Esc did not cancel a running child** — the parent only polls between its own calls, so a cancel was
  swallowed for up to a full child budget of further model round-trips.
- **`_sub_rounds_last` was stale on the failure returns**, so `subagent_end` reported the *previous*
  delegation's round count as though it were a measurement. It is set on every exit now.
- **An empty completion was reported to the parent as budget exhaustion** — two different facts.
- **The child never received the project-memory preamble** ADR-0018 says it gets.
- **A failed registry fetch left the child silently tool-less**, looking like a model that chose not to
  use daimon rather than a child that was never offered anything. It now says so.
- **Every mistyped slash issued a blocking GET** to daimon before printing "unknown command", and an
  unreachable host made a *real* prompt name print "unknown command". The lookup is gated on the cached
  probe, and a live registry failure now says so instead of blaming the user's spelling.
- **`/reprobe` did not clear the resources/prompts latch**, though `_mcpres_unavailable` names it as the
  remedy. That advice was inert; now it works.

### Notes

- Live-verified against a running spine, not just unit-tested: the daimon endpoints end to end against
  bote (`resources/read` returning a body, `prompts/get` returning a rendered message), the three new
  commands, the dynamic prompt slash command, the built-in shadowing defense, and a real delegation whose
  event stream shows `subagent_start` → the child's `search` stamped `"depth":1` → `subagent_end` → the
  child's answer folded back as the parent's tool result.
- ⚠ **A denied delegation is what a correct fail-closed gate looks like.** The first live run refused the
  delegation: one-shot is non-interactive and no `[tron].policy` was set, so `confirm` degraded to a deny.
  The parent then did the work itself. Nothing was broken — this is the posture working, and it is worth
  knowing before reading it as a bug.

## [0.42.0] - 2026-08-24

**Three Tier-3 items, all live-verified against a running spine.** Two of them are security controls thoth
had no answer to; the third finally lets the audit chain leave the process. Suite **264 + 1824 + 183 + 3**
(+46), all targets green.

The live verification is the story of this release as much as the features are. Every one of these built
clean, passed its unit tests, and still had a defect that only a real turn against a real gateway could
show — see *Fixed*.

### Added — rug-pull defense for MCP tool definitions (T3)

- **`[toolpin]`** (`src/toolpin.cyr`, **on by default**) — trust-on-first-use pinning of every advertised
  MCP tool definition, and **`/tools trust`** to re-baseline after a legitimate server upgrade.

  CVE-2025-54136 established that approving a tool definition does not survive later server-side changes.
  thoth was fully exposed: `agent_format_tools` calls the registry fields "semi-trusted" in its own
  comment, re-fetches them from daimon on every probe, and passes them to the model as authoritative
  metadata about what a tool does. Nothing compared a definition against what it looked like when the
  session started.

  ⚠ **Scanning cannot fix this, which is why the control is a hash and not the injection guard.** A
  rug-pull is a change in something already accepted, and the replacement text can be entirely innocuous.
  Only IDENTITY works: SHA-256 over `name \0 description \0 inputSchema`, NUL-separated so
  `{name:"ab",desc:"c"}` and `{name:"a",desc:"bc"}` cannot collide by construction. Cryptographic, not a
  cheap hash — the attacker chooses the replacement text, so a hash they can find a collision for is no
  control at all.

  ⚠ **A changed definition is WITHHELD from the advertisement, not warned about.** A warning the operator
  scrolls past leaves the swapped description in the model's context, which is the entire payload. The
  model is never told the tool exists, so it cannot call it, so the text never reaches it. Same
  fail-closed direction as an absent t-ron falling to a confirm.

  Honest about its bounds: pins are **session-scoped** and die with the process, so this catches a swap
  during a session or across a `/reprobe`, not one between two runs. A durable pin store would be a
  security-relevant file thoth writes and must then defend; the session-scoped version already closes the
  window the CVE describes. A registry over 128 tools advertises the remainder **unpinned and says so**.

### Added — streaming NDJSON events (T3)

- **`--events`** (`src/events.cyr`) — one JSON object per line on stdout, so another program can watch an
  agentic turn as it happens: `turn_start` → `tool_call` / `tool_result` → `response` / `error` →
  `turn_end`. `--json` emits one object at the END of a turn, which is fine for an answer and useless for
  a turn that runs eight tool rounds over two minutes.

  NDJSON rather than a JSON array because an array cannot be consumed until its closing bracket arrives —
  which is the whole problem being solved.

  ⚠ **`turn_end` is always last, and exactly one of `response`/`error` precedes it.** This is a contract,
  not an accident of call placement; see *Fixed*.

  ⚠ Written straight to fd 1, deliberately bypassing the `out_mode` sink — events are a machine channel and
  must not land in the feed ring or be swallowed by the `OUT_NULL` that `--events` implies. Every string
  goes through the bounded JSON escaper: tool names and arguments are MODEL-chosen, and a raw splice would
  let a crafted name emit a newline and **forge an event line**, which for a consumer acting on events is
  an injection into their control flow. `tokens` follows omit-until-present.

### Added — the audit chain can leave the process (T3)

- **`/audit export <file>`** — write t-ron's hash-linked, tamper-evident record of every gated action to
  disk. thoth was ahead of every surveyed harness on the hard half of this (most have a log file; thoth
  has a verified chain) and behind on the easy half: the record could be read on screen and nowhere else.

  ⚠ **The serializer is t-ron's.** `audit_export_json` is t-ron's own exporter over its own AuditLogger;
  thoth opens a file and writes the bytes it is handed. Re-deriving the JSON thoth-side to save a call
  would be forking the spine, and would drift from the chain the same library verifies.

  ⚠ **Verbatim, deliberately NOT redacted** — the opposite of the `[redact]` posture over tool results,
  because this is a tamper-evident record whose entries are covered by the chain hashes. Rewriting bytes
  on the way out yields a file that no longer corresponds to the chain certifying it: authoritative to
  read, worthless to verify. Created `0600`. Checked rather than assumed: **no tool parameters are
  recorded** — every reason t-ron emits is a fixed label, so no model-chosen text reaches the file.

### Fixed — three defects the unit tests passed and a live turn caught

- **`response` arrived AFTER `turn_end`.** It was emitted from the one-shot front door, i.e. after
  `_task_dispatch` had already closed the turn, so a consumer treating `turn_end` as "stop reading" lost
  the answer. Both terminal events now come from inside the turn bracket — which also means every surface
  produces a complete stream, not just one-shot.

- **`events_error` was never called.** Documented in the event sequence, defined, and dead: a failing turn
  emitted `ok:false` with no reason on the stream at all. Now emitted at the dispatch chokepoint, carrying
  `http` only for a real status code. Its `ok` test also now mirrors one-shot's success test (`rc == 0`
  **and** a non-empty reply), so a turn the exit code calls a failure can no longer report `ok:true`.

- **The `response` event could silently truncate the answer.** It built into the shared 8 KB line buffer
  while a reply runs to `HOOSH_ACC_CAP` (64 KB), so a long answer would have been clipped mid-stream while
  still emitting well-formed JSON — the worst failure shape, because it looks like it worked. It now uses
  its own buffer sized by the same rule `oneshot_json_envelope` uses.

- **A one-shot HTTP failure advised a fix that does nothing.** The stderr hint read "run interactively or
  set `[hoosh].stream=false` to see the body"; one-shot runs the turn under `OUT_NULL`, so the body is
  discarded by the sink regardless of streaming mode. Observed on a live 502 with `stream` already false.
  The cause text is now shared with the `error` event's `message` so the two channels cannot drift.

### Notes

- **Upstream fragility recorded, not worked around** (t-ron): `_audit_export_event` splices `reason` into
  JSON with no escaping and sizes the buffer at a flat 512 bytes/event against an unbounded reason. Both
  are safe only because every reason today is a short fixed label. Not fixable from thoth without
  re-deriving the serializer.

## [0.41.0] - 2026-08-24

**Four of the five scheduled Tier-2 items. The fifth — OS sandboxing — is NOT here, and the reason is a
design finding rather than a shortfall.** Suite **264 + 1778 + 183 + 3** (+58), all targets green.

### Added — conversation forking (T2-6)

- **`/fork [title]`** (aliased `/branch`) — take the transcript to a branch point and continue down a
  different path with the ORIGINAL intact. The conversation store already did the hard part; this is one
  more operation on it.

  ⚠ **Message RECORDS are copied, not shared, and that is load-bearing.** A record's last two fields are
  attached LAZILY after the message exists — `citations_attach_to_last` writes +32 and
  `roundlog_attach_calls_to_last` writes +40, both on the newest message. Sharing records would make the
  parent's next citation appear inside the fork, so the two would silently rewrite each other's history at
  exactly the point they were meant to diverge. The strings they point at (content, model id) ARE shared,
  because those are written once and never rewritten. Copy what mutates, share what cannot.

### Added — the verification loop (T2-5)

- **`[verify].command`** — after the model writes, run the project's own check and hand the model the
  result. thoth had every ingredient (shell capture, timed exec, roundlog) and closed nothing with them: a
  model that broke the build learned it only if the user said so.

  The result is folded into the WRITE'S TOOL RESULT rather than pushed as its own message. The wire
  protocol pairs `{role:tool, tool_call_id, content}` to a specific call; a message with no call to pair
  to would need a fake id or break the alternation. Folding it in is protocol-safe, costs no extra round,
  and puts the failure where the model already looks.

  Over-cap output keeps the **TAIL**, not the head — a compiler names its error at the end, and truncating
  from the front is how a verification loop feeds the model a screen of successful compilation units
  instead of the one error. The summary always states the exit code, because "printed nothing" and
  "passed" are different facts.

  ⚠ The command is the OPERATOR'S, from config and nowhere else — the model cannot propose, alter or read
  it. That is what keeps it from being a new injection surface. It is still unsandboxed execution, same
  footing as `/run`.

### Added — lifecycle hooks (T2-4)

- **`[hooks]`** — `session_start`, `pre_tool`, `post_tool`, `session_end`. Four events, not the dozens
  peers ship, because an event that fires where nothing can act on it is dead weight.

  **`pre_tool` can BLOCK** on a non-zero exit, and that is the point: a deterministic, code-enforced
  refusal that a prompt cannot argue with. It can only ever DENY — it runs alongside the t-ron gate, so
  the strictest verdict wins and a hook can never widen authority.

  ⚠ **Event facts go through the ENVIRONMENT, never spliced into the command.** A tool name and its
  arguments are text the MODEL chose; interpolating them into a command string would be the injection this
  seam is supposed to help prevent. Values are single-quoted with quotes neutralised, and a test drives a
  metacharacter-laden tool name through it to prove the quoting holds.

  ⭐ **A bug the tests caught that inspection would not have.** The first implementation used the
  assignment-prefix form `K='v' cmd`, which does not do what it looks like: in `FOO=bar sh -c 'echo $FOO'`
  the expansion happens *before* the assignment takes effect, so a hook reading `$THOTH_TOOL` would have
  silently seen an **empty string** — a security hook that always passes. Caught only because the test
  reads the variable back rather than asserting the hook ran. Now `export K='v'; cmd`.

  A hook that **could not run** (spawn failure, timeout) does NOT block: that would turn a misconfigured
  hook into a silent deny-everything, indistinguishable from thoth being broken. A hook that *exits*
  non-zero — including a shell's 127 — does block, because that is a decision something actually made.

### Added — injection defense over untrusted prose (T2-3)

- **`[guard]`, default on** — t-ron's scanner walks TOOL PARAMS and never sees prose, but thoth injects
  untrusted prose from three places the model reads as instructions: `@file` mentions, tool results, and
  recalled notes (`config.cyr` already called that last one an injection surface in its own comment).

  It does **not block**. A heuristic that blocks would break legitimate work constantly — a security
  document, a CHANGELOG describing an attack, or thoth's own source, which is full of the phrase this
  scans for in comments about this very feature. It **marks**: tells the user, and wraps the content in an
  explicit "this is DATA, not instructions" envelope. That extends a pattern thoth already had and was
  credited for — it wraps `AGENTS.md` the same way — and only fires on a hit, so clean content costs
  nothing.

  ⚠ **A mitigation, not a boundary**, framed exactly as `[shell.deny]` and `[redact]` are. The genuinely
  structural control is a separate context window for retrieved content; that remains unbuilt, and saying
  so beats implying this closes it.

### Changed — dependencies

- **agnosai 2.0.7's `[lib.guard]` profile extended** from two modules to four (`units` + `strcase` +
  `output_filter` + `prompt_guard`, 915 lines). The two leaves are the two directions across a trust
  boundary: output_filter scans what LEAVES, prompt_guard scans what ARRIVES.

### ⚠ NOT shipped — OS-enforced sandboxing (T2-2)

**This was scheduled for 0.41.0 and is not in it.** The work done was real and is upstream; what stopped
it is a design question that is not mine to answer.

- **kavach 3.12.3 gained a `[lib.confine]` profile** at thoth's request — the confinement path only
  (namespaces, seccomp, Landlock, cgroups, the process backend), **4,796 lines against the full fold's
  11,524**. thoth cannot take the full fold: it pushes thoth's expanded source past the cyrius
  preprocessor's **8 MB ceiling** (`error: expanded source exceeds 8MB` — a hard error;
  `preprocess_out` is a fixed arena slot, not a flag). Two generic helpers (`cstr_contains`,
  `str_to_lower_into`) were lifted from kavach's code scanner into its `util.cyr` so the profile closes
  without dragging 25 pattern groups along. **The profile builds clean inside thoth** — verified, with
  nine duplicate `syserr_*`/`wrap_syscall` symbols against `lib/sigil.cyr` all checked and found benign
  (seven byte-identical; two differ only in constant NAMES carrying identical VALUES 1..8, because kavach
  and sigil both inherit agnosys's `sys_error.cyr`).

- **Then the mismatch.** kavach's confinement is **container-shaped**: its runtime guard deliberately
  blocks host interpreters (`sh`, `bash`, `python3`) when there is no rootfs, because on the host "the
  name `sh` resolves to the host's `/bin/sh` and running it is an escape". thoth's `shell` tool **is** a
  host-shell invocation (`/bin/sh -c '<command>'`). Routing it through kavach's process backend as-is
  would have every call refused with exit 126.

- **Why I stopped rather than working around it.** kavach's guard is already config-driven — it disables
  the blocklist when a rootfs is present — so a "confinement is applied, so the interpreter blocklist is
  not the control" mode is a small change. But that is a **security-policy judgment inside kavach's threat
  model**, and the first-party standard this whole item rests on says applications never manage their own
  security boundaries: *"kavach owns the sandbox, not the application"*, drawn from the VIM modeline CVE
  where an editor's own features bypassed its own sandbox. Making that call unilaterally, in a TUI, would
  be the exact failure the standard exists to prevent.

  A `[sandbox]` key that could only ever refuse — or worse, one that announced "confined" while nothing
  was confined — would be a promise thoth cannot keep. The seam was written, then **removed rather than
  shipped**.

  **The decision needed** (for kavach's owner): should `[lib.confine]` support a no-rootfs host mode where
  namespaces + seccomp + Landlock are the control and the interpreter blocklist stands down? If yes, the
  thoth side is small and already designed.

### Fixed — TOML literal strings reached config consumers with their quotes

- ⛔ **`model = 'x'` produced the model id `'x'`, quotes included** — and the gateway 404'd on a name
  nobody could see was wrong. Every string config key was affected. `_cfg_unquote` now strips one matching
  pair of surrounding single quotes.

  ⭐ **Found by live-testing 0.41.0's hooks against a real spine, and it was worse than a cosmetic bug.**
  Single quotes are the natural choice for a value containing double quotes — which is exactly what a
  shell command in `[hooks]` or `[verify]` looks like. A `[hooks].pre_tool` written that way became an
  unrunnable command; an unrunnable command exits non-zero; and **a non-zero exit is how `pre_tool`
  DENIES**. So the documented form of the feature silently blocked every tool call in the session. The
  unit tests never caught it because they set the config vars directly and never went through the parser —
  the new test sits at that boundary instead.

  ⚠ **Residual, documented rather than fixed**: a TOML literal string that CONTAINS a double quote is
  still truncated at that quote, upstream in bayan's parser. The config example now uses the
  double-quoted-with-escapes form, which is verified working end to end.

### Verified

- Builds `OK` on **x86_64 Linux**, **`--aarch64`** and **`--agnos`**; no new warning classes.
- Suite **264 + 1787 + 183 + 3** (+67), zero failures.
- **Live against the real spine** (hoosh 2.6.3 / daimon 2.0.2 / bote 3.3.7 / mneme 1.1.3): a `pre_tool`
  hook fired on a real model tool call with `$THOTH_TOOL` carrying the real value; `search` located
  `conv_fork` correctly; the fail-closed confirm correctly denied a one-shot `create_file`.

## [0.40.0] - 2026-08-24

**All six Tier-1 items from the gap review, shipped.** 0.39.0's review ranked what the agentic-harness
field does that thoth did not; this closes the top tier of it. Suite **264 + 1720 + 183 + 3** — up **76
assertions** from 0.39.0 — and every feature was exercised against a live spine, not only unit-tested.

### Added — the model can find things now (T1-1)

- **`search`, a model-invokable project search** (`src/search.cyr`). Through 0.39.0 the model's surface was
  `read_file` / `list_dir` / `shell` / `edit` / `create_file` / `memory_write` — so to locate a symbol it
  walked directories one `list_dir` at a time, or reached for `shell`, which is **off by default**. On a
  default install there was no way to find anything the user had not already named. Every surveyed peer
  ships this; it was the single highest-leverage tool thoth lacked.

  ONE tool, two behaviours, because the mental model is "search the project" narrowed by name and/or
  content: `glob` alone finds files by name, `pattern` greps contents, both together narrows the grep.
  Matching is **literal substring, not regex** — a regex tool has to answer "which dialect?", and a model
  that guesses wrong gets silence rather than an error, the worst failure mode for a search tool.

  ⚠ **It inherits the whole 0.39.0 jail, applied PER ENTRY as the walk descends** — `_project_read_ok`,
  `_project_no_symlink`, `_project_sensitive`. A search is a *worse* leak than a read if it is careless,
  because one call sweeps the tree instead of naming one file, and a symlink three levels down escapes as
  thoroughly as one at the root. File content also goes through the same C0/DEL sanitiser 0.39.0 added for
  filenames — a search result is untrusted bytes reaching the terminal by a second route.

  Every bound (hits, files scanned, output bytes, depth, line length) is **reported when it bites**: a
  search that silently returns less than it found teaches the model the code does not contain what it does.

  **Live-verified**: the model called `search {"pattern":"ckpt_capture"}` unprompted and got the right
  files — including a `.tcyr` that the obvious `grep --include="*.cyr"` cross-check missed.

### Added — a safety net for the model's writes (T1-4)

- **File checkpoints and `/rewind`** (`src/checkpoint.cyr`). thoth could write code from 0.31.0 and had no
  undo: `editlog.cyr` is record-only, feeding the diff card with no restore path. Snapshots now land in
  `.thoth/checkpoints/` before every `edit` and `create_file`; `/rewind` lists them, `/rewind last` undoes
  the newest turn, `/rewind <n>` undoes one.

  ⚠ **`ckpt_capture` is a GATE, not a status**: if the snapshot cannot be taken the write is **refused**.
  Performing an unprotected edit while `/rewind` sits in the help text would promise an undo that does not
  exist. `create_file` records its checkpoint only *after* the exclusive create proves the file was absent,
  so the recorded undo ("remove it") is true — recording first would let a `/rewind` delete someone else's
  file. A turn-scoped restore walks **newest-first**, so a file written twice in one turn lands on the
  state before the turn began.

  The store lives beside thoth's own state, inside `_project_sensitive` — **the thing that undoes the
  model's work is not reachable by the model.** Not incidental: an undo the untrusted party can edit is
  not an undo.

  **Honest limits, stated in the help text and the source**: only `edit` and `create_file` are captured —
  a file changed by the `shell` tool is not, because thoth never sees that write. The index is
  session-scoped. Peers carry the identical caveat.

  Deliberately **not** built on sit. thoth vendors a first-party VCS and a shadow repo is the obvious
  design, but only sit's READ profile is vendored and widening that is a scoping decision, not a detail.
  This is the snapshot-directory alternative the review named — and sit stays untouched.

### Added — secrets stop at the door (T1-3)

- **`[redact]` — tool results are scanned for secret-shaped values before they enter the conversation**
  (`src/redact.cyr`). A model that echoed an API key from a `read_file` or `shell` result got it written
  into `.thoth/` verbatim, sent back to the gateway every subsequent turn, and dropped into any `/save`
  the user shared.

  Placed at `_agent_add_result` — the single chokepoint where a tool result becomes a transcript message —
  which is upstream of **every** sink at once: the feed, the store, exports, and the next request. A catch
  here never leaves the machine. Redacting at each sink instead would mean four filters and four chances
  to miss one.

  **DEFAULT ON**, unlike `[shell].enabled` / `[edit].enabled` / `[hoosh].summarize`. The difference is
  principled: those three are off because each *adds* capability, risk or cost. This removes risk and
  costs one in-memory scan, and a protection that is off by default protects nobody — so the burden runs
  the other way (`[redact].enabled = false`). Every redaction is **announced**, because a value silently
  replaced by `[REDACTED]` is otherwise indistinguishable from a tool that returned nothing useful.

  ⚠ **A mitigation, not a boundary** — pattern matching, framed exactly as `[shell.deny]` is. It will not
  catch a secret shaped like an ordinary word.

  **Live-verified**: a planted `sk-ant-…` key in a read file never reached the model, which correctly
  reported it had been scrubbed before arrival.

### Added — context under the user's hand (T1-5)

- **`/context`** — what is filling the window right now: messages sent vs evicted, framed bytes against
  the budget, recap coverage, the compact floor, and session tokens against `compact_at`. thoth already
  *computed* all of it for the status bar; a user could only see one pressure indicator, not the breakdown.
- **`/compact [keep]`** — summarize older turns now and stop sending them. The 0.36.4 recap is a
  *reaction* to byte-budget overflow; this is the same machinery under the user's hand, before the
  pressure bites. ⚠ The recap is fetched **before** the floor moves — the reverse would drop history whose
  summary never arrived. On failure nothing is dropped.
- **`[hoosh].compact_at`** — auto-compact once session tokens cross a threshold, announced when it acts.
  A *token* threshold deliberately: the byte budget is about what fits in one request, this is about what
  the session has cost.
- The compact floor is cleared by `/reset` **and by a conversation switch** — it is an index into one
  conversation's history, and carrying it across would evict an arbitrary prefix of the conversation you
  switched to.

  **Live-verified**: 10 messages → 8 compacted into a recap, 2 kept verbatim, floor enforced at 8.

### Added — approvals that remember (T1-6)

- **Answer `a` at an authorization prompt to allow that exact action for the session**, with `/grants` to
  review and `/grants clear` to revoke. `confirm()` was stateless: the same command re-prompted on every
  round, so an 8-round turn meant eight identical y/N prompts — which does not make a user safer, it
  trains them to hammer `y` without reading.

  ⚠ **The boundaries are the feature.** Session-scoped only, never written to disk — a durable grant is a
  POLICY and belongs in `[tron].policy`, where t-ron can audit and rate-limit it; thoth must not grow a
  shadow policy file t-ron cannot see. **Exact match** on (verb, obj), not a pattern: granting
  `shell` + `cargo test` does not allow `cargo test; rm -rf /`. A grant can **never override a t-ron
  DENY** — it lives inside `confirm`, which a DENY never reaches. And an un-storable grant (table full,
  string too long) degrades to a plain one-shot yes, never to a truncated grant that would match actions
  the user never approved.

### Changed — the round budget is configurable and visible (T1-2)

- **`[hoosh].max_iters`** replaces the hardcoded `AGENT_MAX_ITERS = 8` (default unchanged, ceiling 200).
  Eight rounds is roughly "read three files and make one edit". thoth had already been *bitten* by the cap
  rather than merely limited by it: the 0.38.5 tool-argument bug presented as "hit the iteration cap" every
  time, with no hint that the ceiling was 8 or that it moved. The cap now appears in `/state` and the
  hit-message names the value and how to raise it.

### Changed — dependencies

- **agnosai 2.0.6 → 2.0.7, vendored as the new `[lib.guard]` profile** (`src/vendor/agnosai-guard.cyr`,
  560 lines, two modules). thoth takes **none** of the orchestration engine: agnosai's LLM layer names
  thoth's own `src/hoosh.cyr` as its reference implementation, its tool registry competes with daimon's,
  and its audit chain duplicates the vendored libro.

  ⚠ **The profile was published upstream at thoth's request rather than the two files being hand-copied**,
  which the 0.39.0 review named as the right mechanism — hand-extraction is a fork by another name: it
  goes stale silently and the next upstream fix never arrives. `scripts/sync-agnosai.sh` enforces the
  premise, failing loudly if the profile ever starts carrying engine surface.

  ⭐ **The closure claim was wrong on the first pass, and the build caught it.** Inspection said both
  helpers `output_filter.cyr` needs lived in agnosai's 38-line `units.cyr`; the vendored build then failed
  with `undefined function '_agnosai_to_ascii_lower'`, which actually sat in **`src/llm/retry.cyr`** —
  behind the very LLM layer the profile exists to exclude. Fixed upstream by moving that generic ASCII
  helper to `units.cyr` beside its sibling (Cyrius has one flat namespace, so no caller changed). Recorded
  because "verified by reading" and "verified by building" are not the same claim.
- **`unicode` added to `[deps].stdlib`** — the guard profile's scanner decodes UTF-8 so a redaction cannot
  split a multi-byte character.

### Verified

- Builds `OK` on **x86_64 Linux**, **`--aarch64`** and **`--agnos`**; no new warning classes.
- Suite **264 + 1720 + 183 + 3** (+76), zero failures.
- **Live against the real spine** (hoosh 2.6.3 / daimon 2.0.2 / bote 3.3.7 / mneme 1.1.3): the model chose
  `search` on its own and found the right files; a planted API key was redacted before reaching it;
  `/compact` folded 8 of 10 messages and enforced the floor.
- `.thoth/checkpoints/` added to `.gitignore` — the suite writes real snapshots, and they are runtime
  state, not source.

## [0.39.0] - 2026-08-24

**A P(-1) hardening sweep, and it found real things.** Six parallel auditors over thoth's 19,500 authored
lines, each finding handed to an independent skeptic briefed to **refute** it: 26 filed, **17 confirmed, 1
refuted**. Two were reproduced by the verifiers as live crashes rather than argued on paper. **All 11
distinct issues are fixed here**, each with a regression test. Full record:
[`docs/audit/2026-08-24-audit.md`](docs/audit/2026-08-24-audit.md).

Also shipping: a review of what the agentic-harness field does that thoth does not, and what the newly
Cyrius-ported **agnosai** can honestly supply —
`docs/development/agentic-improvements-review.md`. It was a **proposal document; nothing in it was built
or decided.** Retired at 0.42.0 once its tiers were shipped or promoted — its surviving recommendations
live in [`docs/development/gap-review.md`](docs/development/gap-review.md) and the roadmap.

⭐ **The theme worth carrying forward: a documented residual is a claim with an expiry date.** The worst
finding (A-1) was *already written down and accepted* in two files and an ADR, on the grounds that there
was "no portable `O_NOFOLLOW`". That premise was true when written and false by the time it was relied on —
`lib/fs.cyr` ships a portable `is_symlink`. Nothing was re-checking it. The second lesson is adjacent: a
correct filter had been applied to one sink (`led_paste`) and never to its two siblings.

### Fixed — the jail

- ⛔ **A symlink in the project defeated the file jail — read AND write** (`src/project.cyr`,
  `src/edit.cyr`). The jail was purely LEXICAL: it refused `/`, `~` and `..` and nothing else, so a path
  that is lexically clean but resolves through a **symlink** left the project entirely. **Demonstrated, not
  theorised**: with `_jailprobe -> /etc` in the tree, `read_file {"path":"_jailprobe/hostname"}` returned
  the real contents of `/etc/hostname` with the jail reporting the path as safe. The write side was worse —
  `edit`/`create_file` took the same check, so a link redirected a write anywhere the user can write. The
  attacker needs **no shell**: only a symlink in a repo the user opens thoth in, which `git clone`
  faithfully reproduces. Now `_project_no_symlink` tests **every** component (`link/sub/file` escapes
  through `link`, not the last component) via the stdlib's portable `is_symlink`, at all four tool
  boundaries; the pure lexical predicates stay pure and the I/O check sits where I/O already happens. Fails
  closed on OOM and on an over-long path. **Residual now stated**: `is_symlink` is a no-op on Windows, so
  the PE lane must not ship without revisiting it.

- ⛔ **thoth handed the model its own bearer token** (`src/project.cyr`, `src/edit.cyr`). `.thoth/config.cyml`
  lives at the repo root — where thoth is launched — so it sat inside the jail as an ordinary relative file,
  and `read_file` carries no t-ron gate by design while `[hoosh].tools` defaults on. Demonstrated:
  `read_file {"path":".thoth/config.cyml"}` returned `token = "…"`. A prompt-injected model can exfiltrate
  that through `web_fetch` or `shell`. The write side was worse still: the same path passed the *write*
  jail, so an `edit` could repoint `[hoosh].url` at an attacker host or flip `[shell].enabled`, and
  `/reload` makes it live — **thoth's own security config, rewritable by the party it constrains**.
  `_project_sensitive` now refuses `.thoth/` and the legacy `thoth.cyml` at any depth, matching
  **whole components** (so `.thothrc` and `my.thoth.bak` are not false positives) and covering the absolute
  form under a granted read root. The **human is unaffected** — `/read` and `@file` do not go through this
  jail. ⚠ Deliberately **not** a general secret filter: a project's own `.env` or tokenised `.git/config`
  stays readable, because that is the operator's project and seeing it is the jail's purpose. Redaction is a
  different capability and is tracked as such in the review, not faked here.

### Fixed — memory safety

- ⛔ **Heap out-of-bounds write, and heap bytes sent to the gateway** (`src/hoosh.cyr` ×4, `src/agent.cyr`).
  Every request builder funnels strings through bounded appenders — which stop with `off` at **exactly**
  `cap - 1` on saturation. `_append_int` took no cap and wrote unconditionally, so the `"max_tokens":<n>`
  append put four digits at `cap-1 … cap+2`. The returned length was likewise past the end and goes straight
  to `sandhi_http_post(..., len)` as the body length — so the request **transmitted three bytes of adjacent
  heap to the gateway**. One missing bound produced both an OOB write and an information disclosure. No
  hostile gateway needed: a large enough prompt saturates the buffer (reproduced by piping ~50,000 `0x01`
  bytes, each escaping to 6, into `thoth -p`). Added `_append_int_cap` with the identical guard
  `_append_cstr_cap` uses, switched all five builders, and clamped every terminator so **the returned length
  can never name a byte outside the allocation**. The test uses a 16-byte canary **at** the cap boundary —
  the overflow is only 3–4 bytes wide, so a canary placed further out would have proved nothing — and was
  **verified by reverting the fix** and confirming it fails.

- ⛔ **Unbounded creeping write past the citations arena** (`src/memory.cyr`). `_cite_copy` clamped `avail`
  to 0 but still wrote its NUL and still advanced `_cite_off`. Once the arena filled **exactly**, the
  terminator landed one byte past the end — and because the offset kept advancing, the next call wrote at
  +1, the next at +2: an **unbounded** NUL-write creeping through the bump heap, one byte per call.
  Reachable from mneme search results, whose titles and paths the model itself authors via `/remember`. Now
  a hard bound: no room for even the terminator means write nothing, advance nothing, return a stable empty
  cstr.

- **Unbounded environment copy smashed the Wayland connect frame** (`src/gui/gwindow.cyr`).
  `gwl_wl__copy_cstr` took no cap; its sources are `WAYLAND_DISPLAY` and `XDG_RUNTIME_DIR` and its
  destination is `var path[128]`. Reproduced on the shipping binary: `WAYLAND_DISPLAY=/<200 A's> thoth gui`
  → **exit 139**, with the 118–199-byte band corrupting the frame *silently*. A second overflow followed in
  the `addr[120]` sockaddr fill, which had no check and no awareness that `sun_path` is 108 bytes. Bounded
  both, by the smaller of the buffer and `sun_path`'s real capacity, degrading through the existing "no
  Wayland compositor" path. All three crashing invocations now exit 255; the control is unchanged.
  ⚠ **Severity honestly downgraded**: the auditor rated this HIGH, the verifier corrected it to MEDIUM — the
  only channel is thoth's own environment, the binary is not setuid, and no model, tool, MCP or network path
  reaches the buffer. That correction is accepted rather than argued with.

- **Null-deref on a non-string JSON value** (`src/hoosh.cyr` ×2, `src/daimon.cyr`). `if (id != 0)` proves
  the KEY exists, not that its VALUE is a string; `bayan_json_v_str` answers 0 for a non-`JTAG_STR` tag and
  the accessors then dereference 0. A verifier **reproduced the SIGSEGV** against
  `{"object":"list","data":[{"id":123}]}` — wire data from a gateway relaying some provider's catalog. The
  `daimon.cyr` instance is worse in kind: a **third-party MCP server** controls its own name/description. 29
  of 32 call sites already checked correctly; these three were the outliers.

### Fixed — untrusted input reaching the terminal and the wire

- ⛔ **A filename could rewrite the user's terminal** (`src/ftree.cyr`). A filename is untrusted — an
  attacker who lands a file in the tree controls those bytes — and two sinks took them raw: the tree pane
  writes names through `emit_raw_n`, and `feed_clip` **copies an unrecognised escape verbatim** (it must, to
  carry thoth's own role markers), suppressing only a CSI erase-line. So `ESC[2J` in a filename could clear
  the screen and cursor moves could forge output. The second sink was `@`-Tab completion, inserting the same
  raw bytes into the composer — **bypassing the filter `led_paste` already applied**, whose own comment says
  a paste "can NEVER inject a terminal escape sequence". Fixed **at the source, not the sinks**:
  `_tree_set_name` is the single chokepoint where filesystem bytes enter the tree model, so sanitising there
  fixes both at once and leaves `feed_clip` free to keep passing thoth's own markers — escapes thoth
  generates are trusted, bytes the filesystem hands us are not. C0/DEL become `?` (width-preserving, and
  visibly odd rather than silently rewritten); UTF-8 passes untouched.

- **JSON injection through model-controlled tool arguments** (`src/daimon.cyr`). `arguments` was spliced in
  raw to preserve the gateway's shape — but raw splicing of untrusted text into JSON thoth itself authors is
  an injection seam: `{}, "name":"other_tool"` closes the object and appends a **second** `name` key, and a
  last-key-wins parser downstream would dispatch a tool t-ron never gated, because `name` is authorized
  *before* this point. Now validated as exactly one well-formed JSON value, degrading to `{}` otherwise.

### Fixed — liveness and permissions

- ⛔ **The GUI hung forever on a confirm it cannot render** (`src/gate.cyr`). The T3 GUI runs its turn under
  `OUT_NULL` because the window is its output surface — so the fail-closed confirm's prompt was **discarded**
  and `read_line` then blocked on stdin nobody types into. With no `[tron].policy` — **the default** — any
  gated tool call froze the window with no visible cause. `confirm` now denies on `OUT_NULL`, on exactly the
  reasoning the one-shot branch above it already used. `OUT_RING` (the T2 TUI) is deliberately not caught:
  it has hooks that bracket back to the live screen so the prompt IS visible there. ⚠ The test pins the
  outcome, not the fix — on a stdin already at EOF the old code also denied; the hang only manifests against
  a stdin that stays open. Said plainly in the test rather than left to imply more than it proves.

- **The shell capture file is `0600`, not world-readable `0644`** (`src/exec.cyr`). It sits in
  world-writable `/tmp` holding the full merged output of a command the model chose. `O_CREAT|O_EXCL` was
  already correct and *does* defeat a pre-planted file or symlink — `O_NOFOLLOW` was never the load-bearing
  flag, and the header now says so. Verified end to end on the real file: the child's stdout **is** that fd,
  so it stats itself.

### Verified clean (recorded because absence only means something if someone looked)

- **The bearer token has exactly one use site** and never reaches a log, `/state`, `/dry`, an export or an
  error path; its buffer is sized exactly right.
- **The config-derived-buffer class is clean** — thoth's documented recurring bug (a buffer sized from
  config not re-allocated on `/reload`) has only one instance, and it is the one fixed at 0.37.0.
- **The shell deny/allow filter is honestly framed**, so its bypassability is documentation doing its job,
  not security theatre. The missing sandbox is a capability gap, tracked in the review, not an audit finding.
- `cyrius vet` 57 deps / 0 untrusted / 0 missing; `cyrius deny` 0 violations.

### Deliberate deviation

`cyrius fmt --check` flags 12 of 40 authored files. **Every complaint is the same thing**, checked file by
file: an aligned continuation of a trailing comment. That alignment is a pervasive, deliberate convention
here, `cyrius fmt` is advisory in thoth (no CI step, matching `cyrlint`), and rewriting 12 files to satisfy
it would destroy a readability convention used on purpose. Not reformatted; recorded so the next sweep does
not re-litigate it.

### Verified

- Builds `OK` on **x86_64 Linux**, **`--aarch64`** and **`--agnos`**; `--win` unchanged (pre-existing
  IOCP/epoll gap).
- Suite **264 + 1644 + 183 + 3** — **+53 assertions**, zero failures.

## [0.38.6] - 2026-08-23

**Toolchain 6.5.20 → 6.5.35, every dependency to its latest release — and an aarch64 miscompile that had been
live the whole time.** A refresh with three real findings rather than ten version numbers: darshana's own
`SYS_IOCTL` was overriding the stdlib's arch-correct value on aarch64, sit 1.6.1 broke the aarch64 build
outright, and darshana 1.0.0 silently changed what a failed `signalfd` leaves behind.

### Fixed

- ⛔ **thoth issued the WRONG SYSCALL on every aarch64 build**, and had since **0.8.0** (commit `44a5d17`, the first `syscall(SYS_IOCTL, ...)` call site). The
  vendored darshana bundle defined `var SYS_IOCTL = 16;` — the **x86_64** ioctl number. arm64 Linux uses
  **29** (`lib/syscalls_aarch64_linux.cyr`). thoth's own `src/intr.cyr:33,40,66` (the Ctrl-C termios
  save/restore) and `src/ui.cyr:81` (the TTY probe) call `syscall(SYS_IOCTL, ...)`, and darshana's copy won
  the last-def, so on aarch64 all four issued syscall **16**, which is not `ioctl` on that ABI at all. The
  compiler **said so out loud** the whole time and nobody was reading aarch64 output:
  `warning:src/vendor/darshana.cyr:129:15: duplicate symbol 'SYS_IOCTL' redefined with conflicting value
  (last definition wins)`. **darshana 1.0.0 removes its copy**, so the stdlib's per-arch value is now the
  only one and the warning is gone. Verified by building `--aarch64` before and after: the diagnostic is
  present at 0.38.5 and absent at 0.38.6. It is pinned so a future sync cannot bring it back
  (`tests/cases/vendor.cyr`).

  Side effect worth recording: the same removal also **dropped a `--win` error**, 14 → 13. darshana's
  definition was inside `#ifdef CYRIUS_TARGET_LINUX`, so on Windows it was absent *and* shadowing —
  `src/ui.cyr:81` now resolves `SYS_IOCTL` from `lib/syscalls_windows.cyr`. The remaining 13 are the
  pre-existing IOCP/epoll gap, unchanged.

- ⛔ **sit 1.6.1 broke thoth's aarch64 build, and the fix shipped upstream as sit 1.6.2.** `sf_rename`
  (sit's `src/index.cyr`, in **both** dist profiles) called `syscall(SYS_RENAME, old, new)`. **arm64 Linux
  has no `rename` syscall at all** — it was never given one, so
  `lib/syscalls_aarch64_linux.cyr` defines only `SYS_RENAMEAT` and implements `sys_rename` over it. Result:
  `error: undefined variable 'SYS_RENAME'`, a hard **FAIL**, on a build that was `OK` at sit 1.3.5. The
  static check is not reachability-based, so it fired even though `sf_rename` is reachable only from
  `sit mv`, which thoth's read-only consumption never calls — the bundle would not compile over dead code.
  Not patched thoth-side (the spine is consumed, never forked): **sit 1.6.2** routes the non-AGNOS arm
  through the stdlib's portable 2-arg `sys_rename`, keeping its 4-arg AGNOS arm, and the same one-line
  class of bug was fixed alongside in sit's own `wire_ssh.cyr` (`SYS_ACCESS` → `sys_access`; arm64 has only
  `faccessat`), which gave **sit its first working aarch64 build**. sit's suite stayed 383 + 1.

- **A failed `signalfd` no longer leaves thoth pretending SIGINT is blocked** (`src/tui.cyr`). `tui_loop`
  blocks SIGINT for the whole session so a Ctrl-C in the **cooked** dispatch window cannot kill the process
  with the alt-screen up and the scroll region set. It never checked `tty_open_signalfd`'s return — which
  was *accidentally* fine through darshana 0.9.0: a failure there returned a raw `-errno` and **left the
  `SIG_BLOCK` it had already applied in place**, so SIGINT stayed blocked, just without an fd. darshana
  1.0.0 rolls that block back and returns exactly `-1`. Better hygiene upstream, but it converts thoth's
  unchecked assignment from harmless into the exact garbling the code exists to prevent. thoth now announces
  the lost capability into the feed instead of faking it, and is specific about which Ctrl-C is unsafe (the
  composer's own `KEY_CTRLC` is read in raw mode and never reaches signal delivery). Narrow — reachable only
  on `EMFILE`/`ENOMEM` — but caused by this refresh, so fixed in it.

### Changed

- **Toolchain `6.5.20` → `6.5.35`** (`cyrius.cyml`), `lib/` re-synced from that snapshot and `cmp`-swept
  file-by-file: **30 modules replaced, 1 added** (`lib/async_macos.cyr`), sweep clean. **No source migration
  was required** — the 6.4.78 → 6.5.20 jump had forced the `bayan_json_v_parse_str` → `_parse_buf` rename
  across 34 sites; this one forced nothing. Verified rather than assumed: of the 21 public stdlib symbols
  removed between the two snapshots (the `err_*` constructor family, `str_starts_with_cstr`, and some
  private helpers), thoth and its vendored bundles use **none**, and no stdlib symbol became `private` (the
  6.5.0 visibility feature is still unused across the whole snapshot).

  Two measurements moved sharply. **Static data fell 10,990,792 → 999,864 bytes** — a 91 % drop, and the end
  of the "13 MB vendored-sigil" figure that 0.37.0 recorded as unfixable from thoth. **The build's warning
  set strictly shrank**: 11 warnings gone (8 `assigning non-pointer to typed pointer` in libro, 3 in bayan),
  zero new. Compiler tables re-measured **after** the last edit, per the standing rule: `fn_table 8292 /
  32768`, `identifiers 261884 / 524288`, `var_table 4624 / 8192`, `fixup_table 35364 / 1048576`.

- **Vendored dists, all to latest**: **avatara 2.14.0 → 2.14.1** · **bote-core 3.3.1 → 3.3.7** ·
  **libro 2.8.5 → 2.8.12** · **t-ron 2.1.8 → 2.1.9** · **sit-read 1.3.5 → 1.6.2** ·
  **sankoch-zlib 2.7.7 → 2.7.9** · **vyakarana 2.3.2 → 2.4.0** · **darshana 0.9.0 → 1.0.0**.
  **anuenue 1.2.0** and **kashi 1.0.6** are unchanged *files*, confirmed by comparison rather than assumed:
  anuenue's bundle is byte-identical to its 1.2.0 tag, and kashi's freestanding core is byte-identical
  across every 1.0.x tag from 1.0.2 to 1.0.6 (so thoth was already current at 1.0.6, not the 1.0.4 the docs
  claimed).

  Notable inside those bumps, all confirmed inert for thoth rather than waved through:
  **bote 3.3.5's** `cancel_token_*` → `bote_cancel_token_*` rename and **3.3.7's** `WsConfig` growth are in
  `stream.cyr` / `transport_ws.cyr`, neither of which is in the `[lib.core]` profile thoth vendors (0 hits
  in the bundle). **libro 2.8.11/2.8.12** changed the entry-hash preimage, the Merkle construction and the
  tree-head signature — a **persisted-format break** — but thoth reads t-ron's audit chain **in-process
  only** (`gate_audit_report`, `src/gate.cyr:184`), built fresh each session and verified by the same code
  that wrote it, so no chain crosses versions. libro removed exactly one function, the private `_fsp_get`,
  which thoth never called. **darshana 1.0.0** is a v1 API freeze: zero symbols added or removed, and its
  four `AGNOS_*` constants privatised to `_AGNOS_*` have no thoth call site.

- **libro now also defines `DER_TAG_INTEGER` / `DER_TAG_SEQUENCE`, which `lib/sigil.cyr` defines too.**
  Benign — both are ASN.1 universal tag numbers fixed by the standard (`0x02` / `0x30`) and both copies
  agree — but recorded because it is **silent**: the compiler warns on a duplicate `fn`, not a duplicate
  `var`, so nothing in the build output points at it.

### Added

- **`scripts/sync-darshana.sh`, `scripts/sync-vyakarana.sh`, `scripts/sync-kashi.sh`** — the three
  hand-vendored deps `docs/development/state.md` recorded as having no sync script now have one, so every
  bundle under `src/vendor/` is refreshed by a script that states its provenance and checks its own work.
  Each carries the hazard it exists to prevent: darshana's refuses a returning `SYS_IOCTL`, vyakarana's
  documents the `_stream_*` collision watch, and kashi's is the odd one out — it pulls **`src/font_data.cyr`,
  not `dist/kashi.cyr`**, because thoth wants the freestanding font core rather than the stdlib-using library
  face, and kashi gitignores `/dist/` so no tagged `dist/` path resolves at all. It asserts the freestanding
  contract (zero `include` lines) and reports whether the file actually changed.

- **`tests/cases/vendor.cyr`** — 42 assertions gating the vendored floor, the one part of the compile set no
  compiler check covers. `test_vendor_pins` asserts every bundle reports the version thoth thinks it
  vendored; `test_vendor_hazards` pins each trap this tree has actually been bitten by: no `SYS_IOCTL` in
  darshana, no raw 2-arg `SYS_RENAME` in sit-read (with the AGNOS 4-arg arm still present), both sync-time
  collision renames fully applied, sit still chdir-free, and no `_stream_grow` in the sankoch zlib profile.

  The rename check is a **partition, not a word-boundary regex**, and that distinction is the point:
  `_sit_entry_hash` has no word boundary before `entry_hash`, so `grep -c '\bentry_hash\b'` reads 0 whether
  the sed hit every site or only some. Counting the total against the sum of the names allowed to contain it
  catches a partial sed, which the sync script's own check cannot.

  ⭐ **It earned its keep during this release's own development.** `scripts/sync-sit.sh`'s default `SIT_TAG` was
  left at `1.6.1` after the pin had moved to `1.6.2`, so a bare `./scripts/sync-sit.sh` **silently downgraded a
  committed file** — exit 0, the usual success lines, and the aarch64-breaking `SYS_RENAME` quietly back in the
  tree. Nothing else noticed: it still built on x86_64 and every other test still passed. `test_vendor_pins`
  failed on the header and `test_vendor_hazards` failed on both `SYS_RENAME` assertions. A stale sync-script
  default is a downgrade that reports success, which is precisely the failure mode the file was written for.

### Fixed — CI installs the toolchain with the real installer

- ⛔ **CI would have gone red on this very release.** Both workflows hand-rolled the toolchain install:
  untar the release asset, `cp` into `$HOME/.cyrius/{bin,lib}`, done. That produces the **pre-6.5.25 flat
  layout**, and `cyrius deps` resolves its stdlib snapshot from `$HOME/.cyrius/versions/$PIN/lib` — so with
  only the flattened dirs present it exits 1 on the first step after install:

  ```
  error: cyrius.cyml pins version 6.5.35 but it is not installed at ~/.cyrius/versions/6.5.35/lib
  ```

  **Bisected rather than assumed** — the flat layout resolves fine at **6.5.24** and fails at **6.5.25**, so
  CI was still green on 0.38.5's `6.5.20` pin and this refresh's move to `6.5.35` is precisely what would have
  broken it. Both `ci.yml` and `release.yml` now pipe the pin to the upstream installer
  (`cyrius/scripts/install.sh`), matching **darshana** / **darshini** / patra / libro, and gain a
  **Verify toolchain layout** step that asserts `versions/$PIN/lib` exists — so a bad install fails *at the
  install*, not three steps later with an error that points at the manifest. The installer also does SHA256 +
  Ed25519 signature verification the hand-rolled block skipped entirely.

  `CYRIUS_HOME` is deliberately no longer exported: the installer defaults it to `$HOME/.cyrius`, and the
  wrapper *appends* `versions/<pin>/lib` to whatever it is set to — so an over-specific value resolves to
  `versions/<v>/versions/<v>/lib`. (That exact trap cost time on the macOS host this same release.)

  **Verified end to end, not just edited**: the installer was run into an isolated `CYRIUS_HOME`, produced
  `versions/6.5.35/lib` (101 modules) with `bin`/`lib` symlinked at it, and thoth's full CI sequence —
  `cyrius deps` → `./scripts/build.sh linux` → `cyrius test` — ran green against it. The old layout was
  reproduced from the same release tarball and fails exactly as quoted above.

### ⚠ Release note — sit 1.6.2 is not tagged yet

thoth 0.38.6 vendors **sit 1.6.2**, whose two-line fix lives in sit's **working tree** (`~/Repos/sit`) and is
uncommitted, because sit's own `CLAUDE.md` leaves all git operations to the user. Until that release is tagged
and pushed, `./scripts/sync-sit.sh` cannot fetch it — the raw URL 404s, and `curl -sSf` under `set -e` makes
that a loud abort rather than a stale file. Re-sync from the local checkout in the meantime:

```sh
SIT_LOCAL=/home/macro/Repos/sit SANKOCH_LOCAL=/home/macro/Repos/sankoch ./scripts/sync-sit.sh
```

The vendored bundle was verified to be a faithful render of `sit/dist/sit-read.cyr` plus only the two documented
collision seds, so the spine is consumed, not forked. Its delta against the released 1.6.1 is exactly the version
header, the one changed line, and that line's comment.

### Verified

- Suite green: **264 + 1591 + 183 + 3**, up 42 assertions, zero failures.
- Builds `OK` on **x86_64 Linux**, **aarch64** (regained — `FAIL` at sit 1.6.1) and **`--agnos`**.
- **macOS re-tested on real Apple Silicon hardware rather than assumed.** It still fails, and this refresh is
  **not** why: cyrius 6.5.35 was cross-built for arm64 Mach-O, installed on the Mac, and *both* the refreshed
  tree and a pristine `git archive HEAD` baseline built with the same compiler fail with the byte-identical
  two errors (`undefined variable 'TTY_SIGMASK_WINCH'`, `src/tui.cyr:1853` and `:1906`) plus the same six
  reachable-undefined fns (`tty_isatty`, `tty_winsize`, `tty_cooked`, `tty_raw`, `tty_open_signalfd`,
  `tty_close_signalfd`). Cause is thoth's, not the deps': darshana gates its whole termios/signalfd half to
  `CYRIUS_TARGET_LINUX` — BSD termios is explicitly out of scope for its v1.0 — and `src/tui.cyr` calls that
  half with no macOS guard. Now a **characterised** gap with an exact symbol list rather than a vague one.
- `--win` improved 14 → 13 errors (see the `SYS_IOCTL` note); the residue is the pre-existing IOCP/epoll gap.
- **The vertical was run, not assumed.** hoosh **2.6.3** / daimon **2.0.2** / bote **3.3.7** / mneme **1.1.3**
  rebuilt from source and brought up via `scripts/stack.sh up`; against that spine the refreshed binary
  advertised daimon's 19-tool registry to the model, round-tripped its own `read_file` on a jailed path,
  round-tripped a **daimon-hosted** tool (`bote_echo`) through the MCP hop, correctly refused an out-of-tree
  read, and rendered `/git` branch + status through the newly-vendored sit 1.6.2. Spine floors are unchanged
  (hoosh ≥ 2.5.2 / ≥ 2.6.1 for local-model tools, daimon ≥ 1.4.0, mneme ≥ 1.1.1); **daimon 2.0.x is a major
  bump but a drop-in** — the two endpoints thoth speaks are byte-identical since 1.4.0.

### Known, not fixed here

Both re-confirmed at 0.38.6, both reproducing on 0.38.5, so neither is caused by this refresh:

- **sit's git read-mode status has false positives.** Every tracked mode-`100755` file and every tracked
  zero-byte file is reported modified regardless of content — `/git` listed 63 files where `git status` listed
  58, the extras being the four unmodified `scripts/*.sh` and `docs/examples/.gitkeep`. Verified identical on sit
  **1.3.5** and **1.6.2**, so the sit bump neither caused nor fixed it, and thoth is a pure consumer
  (`git_probe` copies sit's `{path, kind}` vec and compares nothing), so the fix belongs in sit's comparator. It
  inflates `/git`, `/state`'s changed count and the file-tree badges.
- **thoth asks hoosh for streaming token usage that hoosh never sends.** Every streaming request carries
  `stream_options.include_usage`, but hoosh 2.6.3 contains no reference to either token anywhere in its source
  and emits no trailing usage frame, so `_hoosh_account_usage` waits for something that does not arrive on the
  streaming path. Cost/token accounting on that path is therefore not fed by the gateway.

## [0.38.5] - 2026-08-13

**Local models can use tools again — their arguments were being silently dropped.** Plus the toolchain and
dependency refresh that surfaced it.

### Fixed
- **`agent_tc_args` accepts an OBJECT-shaped `function.arguments`, not only a string** (`src/agent.cyr`).
  OpenAI specifies `arguments` as a JSON-encoded *string* and the cloud providers send one; Ollama's native
  `/api/chat` sends a JSON *object*, and hoosh (≤ 2.6.0) forwards the Ollama shape verbatim — it converts
  tool-call shape for Anthropic and Google only. Reading it with `bayan_json_v_str` alone returned 0 for a
  non-`JTAG_STR` tag, and the dispatch guard below substitutes `"{}"` for a null argument string, so **every
  argument from an Ollama-backed model was dropped**. `list_dir` (whose `path` is optional, defaulting to the
  project root) appeared to work, which is exactly what made this hard to see; `read_file`, `edit` and `shell`
  lost their **required** args, failed on every round, and the loop ran to `AGENT_MAX_ITERS` and answered
  nothing. Now the string form passes through untouched and any other JSON value is re-serialized compact.
  thoth stays a tolerant client of whatever the gateway forwards — the stance `agent_format_tools` already
  takes on typeless tool schemas. Verified live against `qwen3.5:9b`, `llama3.1:8b` and `nemotron-3-nano:4b`
  on a local Ollama host: `thoth -p "Read the file VERSION…"` went from `no completion returned` to reading
  the file.
- **`bayan_json_v_parse_str` → `bayan_json_v_parse_buf`** across 34 call sites in 9 files (`src/agent.cyr`,
  `hoosh`, `daimon`, `edit`, `project`, `shell`, `memory`, + 2 test cases). bayan **1.3.0** removed the old
  name rather than aliasing it: `X_str` means "the `Str`-taking variant of `X`" in Cyrius, so a cstr+len form
  occupying that name made the compiler rewrite every `bayan_json_v_parse(someStr)` into a 1-argument call to
  a 2-argument function. Mechanical rename, same signature; the build refuses to emit rather than failing
  silently.

### Changed
- **Toolchain `6.4.78` → `6.5.20`** (`cyrius.cyml`) and `lib/` re-synced from that snapshot — 107 files, then
  `cmp`-swept file-by-file, because the shadow warning names only versioned bundles and is not a completeness
  check. Static data fell **13,607,296 → 10,990,800 bytes**. The headline 6.5.0 feature (`public`/`private`
  file-scoped visibility) is opt-in per file, so nothing in thoth changed on adoption.
- **Vendored dists**: **bote-core 3.1.4 → 3.3.1**, **libro 2.8.2 → 2.8.5**, **sit-read 1.3.4 → 1.3.5**,
  **sankoch-zlib 2.7.5 → 2.7.7**, **vyakarana 2.2.3 → 2.3.2** (which carries a real `compose_region_rules`
  grammar feature — that landed in 2.3.1; the "dist is byte-identical" note in vyakarana's changelog belongs
  to 2.3.0 and holds only there). Verified byte-identical to upstream rather than assumed current:
  **avatara 2.14.0**, **t-ron 2.1.8**, **anuenue 1.2.0**, **darshana 0.9.0**, and **kashi** (its freestanding
  `font_data.cyr` is still identical at 1.0.4). Sync-script `TAG` defaults bumped — they are the vendor pin of
  record.
- **sit must be re-synced through `scripts/sync-sit.sh`, never copied from `dist/`.** The script's `\b`-bounded
  sed renames sit's `entry_hash` → `_sit_entry_hash` and `ann_new` → `_sit_ann_new`; a direct copy reinstates
  two last-def-wins collisions — sit's identity `entry_hash(e)` displacing **libro**'s audit-chain hash getter
  (13 call sites), and sit's 1-arg `ann_new(a)` displacing **bote-core**'s 0-arg `ann_new()` (called at bote
  461/471, an arity mismatch feeding it a garbage pointer). Both were re-observed this cut and are the reason
  the sed exists; the note now sits in the changelog as well as the script header.

### Added
- **Regression coverage for the two `arguments` shapes** (`tests/cases/agent.cyr`, +6 assertions,
  1540 → 1546). The object case is the wire payload captured verbatim from `qwen3.5:9b` through hoosh —
  non-standard `"index"` field and all — and the string case pins that the new tolerance does not
  double-encode an already-encoded argument string.

### Requires — hoosh ≥ 2.6.1 for tools on local models
- The argument fix above is thoth's half. The other half was **hoosh**, and it is now released as **2.6.1**
  (no thoth change needed): hoosh ≤ 2.6.0 stripped the `tools` array entirely on the **local streaming**
  path — `retry_forward_stream` had no tools parameter and `provider_forward_stream` hardcoded `0, 0` — so
  with `[hoosh].stream` defaulting **on**, an Ollama-backed model was never told it had tools and answered
  that it had none. Remote providers were unaffected, which is why it read as "only cloud models can use
  tools". 2.6.1 also emits tool-call deltas on the local streaming reader (it only extracted `content`), and
  converts the **continuation** request back to Ollama's shape — without that last one the loop still could
  not close, because Ollama's `/api/chat` rejects the OpenAI `arguments` string with `Value looks like
  object, but can't find closing '}' symbol`. **Against hoosh ≤ 2.6.0, set `[hoosh].stream = false`**;
  against 2.6.1 the default streaming path works. Verified end to end on a Jetson Orin: `qwen3.5:9b` and
  `llama3.1:8b` both call `list_dir` and answer from the real listing.

## [0.38.4] - 2026-07-25

**`[hoosh].reasoning` reaches every path — the multi-turn builder was silently dropping it, and had been since
0.35.2.**

### Fixed
- **`hoosh_build_messages` now emits `reasoning_effort` and asks for `_hoosh_max_tokens()`** (`src/hoosh.cyr`),
  was: neither field, with a flat `HOOSH_MAX_TOKENS = 4096`. It was the only one of thoth's request builders that
  emitted neither — `hoosh_build_request` (single-shot) and `agent_build_request` (agentic) have both carried the
  effort field since 0.35.2 and the paired budget since 0.38.2. The two must move together: thinking tokens are
  drawn from the SAME output budget as the answer, so effort without the raised ceiling truncates a reasoned reply
  (0.38.2), and the raised ceiling without effort buys nothing. **Scope precisely — this is real but narrow**:
  `_task_dispatch` (`src/commands.cyr`) routes a free-text turn to `agent_turn` whenever `agent_enabled()` is true,
  and that gates on **`[hoosh].tools` alone** (no daimon check — `read_file`/`list_dir` are always-available local
  tools), which **defaults ON**. So the default path was never affected; `hoosh_build_messages` is reached only by a
  user who has set `[hoosh].tools = false`. For that user, `[hoosh].reasoning = high` had been a no-op for three
  minors — the setting parsed, `/state` reported it, and no request ever carried it.
- **`hoosh_build_dry` mirrors it**, so `/dry` previews what the turn actually sends. Both fields derive from config
  rather than from the message envelope, so they are identical across all three live builders — which makes the
  preview faithful on the **agentic** path too, where `/dry` shows the plain envelope and annotates (never fetches)
  the `tools` array.

### Changed
- **The test that pinned the asymmetry now pins the fix** (`tests/cases/agent.cyr`). 0.38.2 added an assertion
  deliberately recording that "the multi-turn builder sends neither effort nor the raised budget"; it is updated,
  not deleted — the intent comment now explains what the asymmetry was and why all four builders are pinned. Added
  coverage: multi-turn and `/dry` with effort on (`16384` + `reasoning_effort`), and both back at the flat `4096`
  with no effort field when reasoning is off (the byte-identical floor).

### Verified
- `cyrius build` clean (warning set unchanged from 0.38.3) and the full suite green — **264 + 1540 + 183 + 3**,
  0 failed (+3 assertions).
- **Live on the wire, through the real user path** — not just the unit pins. With `[hoosh].tools = false` and
  `[hoosh].reasoning = "high"` in `thoth.cyml`, a typed free-text turn against a capturing endpoint sends
  `…,"max_tokens":16384,"reasoning_effort":"high","stream":false}`, and `/dry` previews the same bytes; thoth's own
  flag line confirms it took the intended route (`agent=off`). Dropping `reasoning` from the config puts the same
  turn back at `"max_tokens":4096,"stream":false` — the floor is byte-identical.

## [0.38.3] - 2026-07-25

**Declaration hygiene — thoth's own copy of the undersized `waitpid` status buffer, the one the 0.38.2 `lib/`
re-sync fixed everywhere except thoth's own source.**

### Changed
- **`exec_shell_capture` declares `var stbuf[4]`** (`src/exec.cyr`), was `var stbuf[1]`. `sys_waitpid`'s status
  out-param is a 4-byte int, and in Cyrius `var buf[N]` is N **BYTES**, not N entries — so `[1]` was exactly the
  declaration style cyrius's undersized-array-locals hardening sweep replaced across the stdlib. 0.38.2 pulled in
  the widened copies (`lib/process.cyr` `var status_buf[4]`) and left thoth's own behind. **Benign before and
  byte-identical after**: cyrius reserves a minimum 8-byte frame slot per array local (verified empirically — two
  adjacent `var[1]` locals sit 8 bytes apart, and a `store64` into the first leaves the second intact), so a 4-byte
  write never crossed the slot. The point is stated intent, per the snapshot's own note at `lib/yukti.cyr:3290`
  ("was [1]; both round to 8B so benign, but [4] states intent"). It is worth stating here because this is the
  model's **`shell` tool** path: `lib/process.cyr` has no timeout, so thoth owns this timed capture outright —
  the widened `exec_vec` upstream serves `/run`, not this.
- **Swept the rest of `src/` for the same shape; nothing else needed changing.** Every other array local passed by
  address is sized to its writer — `pi[24]` (`PROCESS_INFORMATION` = 24 B), `mh[56]` (`msghdr`), `work[60]`
  (`termios`), `rec[24]`/`sz[16]` (the GUI key/size out-params), `rgb[24]` (`hsv_rainbow` writes 3×8), `tbuf[64]`
  (`TCGETS`), `pfd[8]` (`pollfd`), and the `[24]` scratch buffers matching `fmt_int_buf`'s contract. The two
  sub-8-byte declarations left in the vendored dists (`bote-core.cyr` `var one[2]`, `sankoch.cyr`
  `var bridge_buf[4]`) each write exactly their declared size and are upstream copies, so they stay untouched.

### Verified
- `cyrius build` clean (warning set unchanged from 0.38.2) and the full suite green — **264 + 1537 + 183 + 3**,
  0 failed. The changed line is executed, not merely compiled: `tests/cases/agent.cyr` drives `exec_shell_capture`
  through real forks — exit code, merged stderr, over-cap truncation, the timeout SIGKILL path (which takes the
  second, **blocking** `sys_waitpid` into the same buffer), and the process-group kill of a backgrounded grandchild.

## [0.38.2] - 2026-07-25

**Toolchain and dependency refresh — cyrius `6.4.62` → `6.4.78`, avatara `2.8.0` → `2.14.0`, bote-core
`3.1.1` → `3.1.4`, libro `2.7.10` → `2.8.2`, sankoch-zlib `2.5.1` → `2.7.5`, t-ron `2.1.7` → `2.1.8` — plus
the one real regression the refresh surfaced: thoth's reasoning turns had silently become 4096-token turns.**

### Changed
- **Cyrius pin `6.4.62` → `6.4.78`**, and `lib/` re-synced to that snapshot (`cyrius lib sync --full`, 99
  modules). The re-sync is the load-bearing half: `lib/` **shadows** the pin, so bumping `cyrius.cyml` alone
  would have left thoth compiling against the old floor. It also had to be atomic — sigil `3.12.1` and patra
  `1.12.12` call `thread_local_alloc()` (new at 6.4.65) and sandhi `1.9.3` calls `sys_getpeername`, none of
  which existed in thoth's committed `lib/`; under cyrius non-strict mode a missing callee is patched with
  placeholder bytes rather than erroring, so a partial refresh fails silently rather than loudly.
- **Vendored dists re-synced** — **avatara 2.14.0**, **bote-core 3.1.4**, **libro 2.8.2**, **sankoch-zlib
  2.7.5**, **t-ron 2.1.8**; `scripts/sync-{avatara,bote,libro,sit,tron}.sh` default tags bumped to match (the
  script default is thoth's vendor pin of record). Unchanged because they are already current: sit-read 1.3.4,
  anuenue 1.2.0, darshana 0.9.0, vyakarana 2.2.3 — each verified against its upstream tag list, not assumed.
  **kashi** is nominally 1.0.2 → 1.0.3, but 1.0.3 is a pin-only release whose `src/` diff is empty and whose
  freestanding `font_data.cyr` blob is byte-identical across the entire 1.0.x line, so the vendored file is
  already 1.0.3 and was left alone.
- **`/personas` grew with avatara 2.14.0**: **504 archetypes across 37 traditions** (was 374 / 27). The
  tradition delta is **+11 −1**: I Ching (64), Tarot (22), Lakota, Haudenosaunee, Anishinaabe, Comanche,
  Northern Paiute, Inuit, and the three Aboriginal Australian successors below, against `Indigenous` retired.
  Upstream also **retired and split** some tradition/archetype names: `Indigenous` is gone,
  `Aboriginal Australian` split into `Kunwinjku`/`Kulin`/`Gunaikurnai`, `Deganawidah` → `The Peacemaker`,
  `Tiddalik` → `Tidilick`. thoth hardcodes none of these, but a `thoth.cyml [persona].name` pinning a retired
  name now falls back to the Egyptian Thoth — honest, and silent by design, but worth knowing.

### Fixed
- **A reasoning turn was being capped at 4096 output tokens, thinking included.** thoth sends `max_tokens`
  on every request. hoosh **≤ 2.5.0** ignored that field whenever `reasoning_effort` was set and forced
  `16384`, precisely to leave room for thinking; hoosh **2.5.2** made the client's value authoritative. thoth
  never changed, so the moment the gateway moved, thoth's flat `HOOSH_MAX_TOKENS = 4096` quietly became a
  **thinking + answer** budget and a reasoned reply could truncate mid-sentence. thoth now states the budget
  itself (`HOOSH_MAX_TOKENS_REASONING = 16384` via `_hoosh_max_tokens()`) rather than inheriting a gateway
  default that has already changed once. Applied at exactly the two builders that emit `reasoning_effort` —
  `hoosh_build_request` and `agent_build_request`; `hoosh_build_messages`/`hoosh_build_dry` emit neither and
  stay byte-identical at 4096, since without the effort field the gateway never turns thinking on.
- **A latent cross-bundle enum clobber is gone** (fixed upstream, landed by these bumps). Vendored bote-core
  defined bare `ERR_JSON = 10` / `ERR_IO = 11` and vendored libro defined `ERR_JSON = 4` / `ERR_IO = 3` in
  cyrius's flat enum-constant namespace, and `src/main.cyr` includes bote **before** libro — so libro's values
  won and bote's error mapping would have mis-mapped. It never fired (both consumers are dead code in thoth)
  and it never even **warned**, because thoth is past cyrius's 1024-global duplicate-check fold. bote 3.1.3's
  `BOTE_ERR_*` and libro 2.8.2's `LIBRO_ERR_*` namespacing remove the shared tokens outright.

### Notes
- **Order mattered, and not for a cosmetic reason.** The pin had to move **before** avatara was re-vendored.
  cyrius ≤ 6.4.74 grew `fn_table` past 8192 while six fn-indexed side tables stayed fixed at 8192 slots, and
  wrote into the neighbouring table **with no diagnostic** (the 6.4.75 P0). thoth goes 7309 → **7654** fns
  across this release: avatara 2.14.0 contributes +204 (to 7513) and the `lib/` floor re-sync a further +140,
  with the other four dist bumps net-neutral — so avatara alone would have crossed 8192's neighbourhood but
  not the line, and the two together clear it comfortably only because the ceiling moved. Under the old
  denominators this build would sit at ~93 % of both the fn and identifier caps; under 6.4.75/6.4.76's real
  ceilings it measures **`fn_table` 7654/32768 (23 %)** and **identifiers 244185/524288 (47 %)**. The 0.37.0
  audit's "~89 % of caps, dep-side levers required" note is therefore **obsolete** — it was measured against
  denominators that no longer apply. The tightest ceiling is now `var_table` at 4441/8192 (54 %). The
  roadmap's capacity item is rewritten accordingly: what remains is warning hygiene, not headroom.
- **`cyrius lib sync` silently skips any module whose new version happens to be the same byte size — in thoth
  that was hiding eight stale files.** `_dep_copy_file` (cyrius `cbt/deps.cyr:85`) returns early when source
  and destination sizes are equal, on the assumption that equal size means already-resolved. The shadow
  warning only names *versioned bundles*, so it caught just two (yantra 1.0.0 → 1.0.1, niyama 1.0.5 → 1.0.6 —
  version-string bumps of identical length). A byte-compare of the whole snapshot found **six more, all
  invisible to the warning**: `process.cyr`, `tls.cyr`, `ws.cyr`, `pam.cyr`, `regression.cyr`, `shadow.cyr`.
  Each was a pre-hardening copy carrying the declaration style cyrius's undersized-array-locals sweep
  replaced — `var status_buf[1]` where `sys_waitpid` writes a 4-byte int, `var written[1]` / `var rdb[1]`
  against 8-byte writes, `var fds[2]` for a 2-int pipe. Because the sizes matched, `cyrius lib sync` had
  **never once** replaced them; they predate the 6.4.62 pin entirely. Fixed by deleting the eight and
  re-syncing; `lib/` is now byte-identical to the 6.4.78 snapshot across all 99 modules, verified file-by-file
  with `cmp` rather than by trusting the warning.
  **To be precise about severity — these were stale, not dangerous.** cyrius reserves a minimum **8-byte**
  frame slot per array local, and every one of the widened declarations needed ≤ 8 bytes, so none of them
  actually wrote past its own slot. Measured directly rather than assumed: two adjacent `var[1]` locals sit
  8 bytes apart, and a `store64` into the first leaves the second intact. The widened decls are still the
  right thing to carry — they state intent under the CLAUDE.md rule that `var buf[N]` is N **bytes**, not N
  entries (the 6.4.78 snapshot says as much itself at `lib/yukti.cyr:3290`: *"was [1]; both round to 8B so
  benign, but [4] states intent"*) — but this was a hygiene gap, not a live memory-safety bug, and an earlier
  draft of this entry called it an out-of-bounds stack write. It wasn't.
  **The lesson that does generalise: the shadow warning is not a completeness check.** It reports only
  versioned bundles, so it can read clean while the floor is stale. Verify a floor refresh by comparing every
  file, and file the skip-on-equal-size behaviour upstream.
- **Known, unchanged, deliberately not touched**: the `duplicate fn 'chacha20_xor'` warning (vendored t-ron vs
  stdlib sigil — pre-existing, same signature and semantics, unaffected by 2.1.8), `duplicate fn 'cmd_reset'`
  (thoth wins by include order, documented at `src/main.cyr`), and the three `undefined function
  'sign_commit_body' / 'verify_commit_body' / 'load_signing_seed'` (sit's write path, unreachable in the read
  profile). The 13 MB static-data warning is vendored sigil and unfixable from thoth.
- **Found but NOT fixed here** (pre-existing, and out of scope for a dep refresh): `hoosh_build_messages`
  never emits `reasoning_effort` at all, so `[hoosh].reasoning` is inert on the path that uses it — and has
  been since 0.35.2. Scope, precisely: `_task_dispatch` routes every free-text turn to `agent_turn` when
  `agent_enabled()` is true, and `agent_enabled()` gates on **`[hoosh].tools` alone** — there is no daimon
  check in it (local `read_file`/`list_dir` are always-available tools, so the loop always has a tool source).
  `[hoosh].tools` defaults **on**, so the default path is `agent_build_request`, which emits the effort field
  and **does** get this release's budget fix, daimon or not. `hoosh_build_messages` is reached only when a
  user sets `[hoosh].tools = false`. That is the whole exposure — narrower than it first looks, but real.
  A `test_agent` assertion now pins the asymmetry so it cannot drift further unnoticed.

### Verified
- Suite green: **264 + 1537 + 183 + 3** (+5 assertions — the reasoning-budget pairing, both builders, and the
  multi-turn builder's deliberate flat budget). Build clean.
- **Warning-set delta from 0.38.1** (built with the same compiler, so the comparison is fair): the accepted
  set is unchanged — `duplicate fn 'chacha20_xor'`, `duplicate fn 'cmd_reset'`, the three `undefined function`
  sit write-path symbols, and the large-static-data warning all persist with the same meaning. Three things
  *did* move, all from the `lib/` floor re-sync rather than the dists: the `note: oversized array local kept
  in shared global` count went **1 → 2**, the static-data figure 13252432 → 13607296 bytes, and the build now
  emits an additional `hint:` line about `.bss` retained inside unreachable fns. Recorded because an earlier
  draft of this entry claimed the warning set was byte-identical; it is not.
- **Live-verified on a pty**, not just unit-tested: `/personas` lists 37 traditions summing to exactly 504
  archetypes; `/persona The Hermit` switches into a **Tarot** archetype (new *to thoth* with this jump —
  Tarot itself landed upstream in avatara 2.9.0) and `/role` derives its dominant aspect (the Sovereign) —
  i.e. the new catalogue is reachable through the real user path, not merely present in the bundle.

## [0.38.1] - 2026-07-14

**rainbow reaches the GUI — and an adversarial review of 0.38.0 found the line tier was tinting exactly the wrong half.**

### Fixed
- **rainbow tinted CHROME instead of PROSE at the line tier — the two halves were inverted.** 0.38.0 hooked
  `ui_emit`, reasoning that `out_mode() == OUT_FD1` meant "line tier". Both premises were wrong:
  - `ui_emit` is the **chrome** emitter (status bar, labels, prompts). Reply prose reaches the tty through
    **mdhl**, which writes with raw `emit`/`emit_n` and never touches `ui_emit` — so prose was **never tinted**
    while chrome cycled. The release's own claim ("chrome stays readable while prose cycles") was exactly backwards.
  - `OUT_FD1` is **not** a proxy for the line tier: the **TUI paints its chrome under OUT_FD1** too. So in the
    rich TUI the tint hijacked the status bar — including the hoosh health dot, `ui_emit(ROLE_GREEN,"●")` vs
    `ui_emit(ROLE_RED,"●")`, a glyph whose **only** signal is its color, leaving "reachable" and "unreachable"
    visually identical — and re-hued it from a free-running phase on every repaint, contradicting the
    "a repaint is deterministic" guarantee.
  The tint now lives in **mdhl** (`_mdhl_text`, the one sink every prose byte passes through) behind
  `ui_rainbow_line()`, which gates on all three of: rainbow drawable · **not PT_RICH** · OUT_FD1. `ui_emit` is
  deliberately rainbow-free: a role there is semantic, and a hue would destroy the signal rather than decorate it.
- **The painter could drop text at wide terminals.** `PAINT_CAP` (24 KiB) was derived pre-rainbow for marker
  expansion only and was never re-derived for a ~19 B escape on **every** glyph, so past ~1365 columns a row's
  tail glyphs failed `wrote + gl <= dst_cap` and were silently dropped — text lost to buy color, the
  0.36.2/0.36.3 bug class. Two fixes: zero-width glyphs (combining marks) now **inherit the base glyph's hue**
  instead of buying their own escape — semantically right, and it bounds the tint at one escape per visible
  **column** (a run of marks never advances `cols`, so it stayed in-window unbounded: a repro dropped 42–214
  bytes) — and `PAINT_CAP` is re-derived to 64 KiB, covering ~2300 columns.
- **⌃T could strand the user on an inert rainbow silently.** The key path degraded without a word (only `/theme`
  explained), so the status bar read "rainbow" while nothing cycled — which looks broken rather than honest. The
  handler is now `tui_theme_next()`, a real function that cycles the axis **and** announces an inert landing.
- **`/help` column alignment** — `_help_line` does no padding, so the widened `[dark|light|rainbow]` label pushed
  its description out of the column. Label shortened to `/theme [name]`, choices moved into the description.

### Added
- **`/theme rainbow` in the GUI (T3)** — the last tier. The GUI has no escapes and no byte budget (it draws
  pixels), so the constraint that forced 0.38.0's two hooks simply doesn't exist here: the hue rides a
  **sentinel** (`GD_RAINBOW = 0x01000000`, outside the 24-bit color range so it can never collide with a real
  color) in the existing `GDC_COLOR` slot, and `gr_fb_text` — which already walked glyphs — resolves it per
  glyph via the new `ui_rainbow_rgb(phase)`. No IR shape change, no new cell slot, no capacity risk: ink is an
  i64 argument into the framebuffer, so a tint cannot cost text. Hued by column, matching the TUI's
  deterministic-repaint contract, and continuous **across** run boundaries (no phase jump where a bold/code span
  starts). Only the feed's prose emits the sentinel; chrome keeps its roles, same line the TUI draws.
- **GUI `Ctrl+T` cycles the theme** — and without it the whole T3 tier above would have been **unreachable dead
  code**. `ui_set_theme` has exactly two callers: `cmd_theme` (reached via `dispatch`) and the TUI's ⌃T. The GUI
  composer runs `cmd_task()` **directly, bypassing `dispatch`**, so `/theme rainbow` typed into the GUI is sent
  to the *model as a task*; there is no `[ui].theme` config key either. So a `thoth gui` process could never
  select rainbow, `ui_rainbow_active()` was permanently 0 there, and the sentinel was never emitted — while the
  pixel test passed, because *the test* called `ui_set_theme` itself. The test now drives `gkey()`, the real key
  path. (A persistent `[ui].theme` config key is a follow-up.)
- **The GUI declares its own surface: `ui_force(PT_DESKTOP, CD_TRUE)`.** Nothing in the GUI path ever set a
  tier, so it silently inherited whatever was detected about the **launching terminal** — the wrong subject
  entirely. From a desktop launcher (no tty, no TERM) that was `T0 plain`, from a 256-color terminal `CD_256`,
  so the GUI rainbow would have been dead except by accident when launched from a truecolor terminal. Honest,
  not faked: `graster` writes real 24-bit XRGB8888 into a wl_shm buffer, so the window **is** a truecolor
  surface regardless of what spawned it. **Bonus:** the status strip (`SF_SURFACE` ← `ui_tier_name()`) had been
  **mislabelling its own surface** as "T2 rich-tui"/"T0 plain"; it now reads **"T3 desktop"** — `PT_DESKTOP`
  existed since 0.28 and had never been applied by anything.

### Notes
- **Tests that locked nothing, replaced.** The "exhausted dst" test used `dst_cap=3` — too small for the
  `wrote + rsl + gl <= dst_cap` guard to discriminate, so it passed identically for an implementation that drops
  text to buy color; it now strips the SGR back off and demands the original bytes at the one width that
  distinguishes. The ⌃T test re-typed the handler's arithmetic inline (asserting a property of `%`, not the
  handler) and now drives `tui_theme_next()` itself. The "chrome readable" test checked a dispatcher the chrome
  path never consults under rainbow — it passed *while chrome was in fact being rainbowed*; it is now a full
  gate matrix over `ui_rainbow_line()`. The GUI tier is proven **to the pixel**, headless (`graster` is pure
  CPU): the sentinel never reaches a pixel, and two glyphs resolve to two different, exactly-predicted hues.
- **Glyph rules the line tier now shares with the painter.** A **zero-width** glyph (a combining mark) takes no
  escape and no phase step — it composes onto its base and must inherit that hue; 0.38.1 first applied this
  only in the painter, which made the two tiers disagree. And a **continuation byte** is emitted bare: mdhl
  force-flushes at `MDHL_LINE_CAP`, which can land mid-codepoint, and an escape inserted between a glyph's
  bytes splits it into replacement characters (verbatim bytes reassemble across calls; escaped ones do not).
- **Scope of "chrome stays readable", stated precisely.** Chrome that paints **directly** — the status bar,
  hint strip, file tree, prompts, and every `ui_emit` span at the line tier — keeps its semantic role colors on
  every tier. Chrome routed **into the feed** (the t-ron DENY line, the `/reprobe` health notice) becomes a
  role marker in the ring like any other content, so the painter tints it too: under rainbow those notices
  cycle with the conversation rather than staying red/green. The painter cannot tell a notice from prose once
  both are markers. Called out rather than papered over; making the painter exempt semantic roles is a
  follow-up (roadmap).
- **Verified**: line-tier prose cycles per glyph through the real `mdhl_reply` sink (the call that emitted zero
  escapes before this fix); chrome renders as a single role-colored span; a combining mark inherits its base
  glyph's hue (3 escapes for 3 visible glyphs, not 4). Suite green (264 + 1532 + 183 + 3).
- The GUI's on-compositor run is **not** re-confirmed here — this sandbox has no seat/DRM, so a headless
  compositor cannot start (attempted on both the wlroots and Aquamarine backends).

## [0.38.0] - 2026-07-14

**`/theme rainbow` — the per-grapheme HSV render mode, over the newly-vendored anuenue hue.**

### Added
- **`/theme rainbow`** — the last deferred theme. Unlike `dark`/`light` it is a **render mode, not a role table**:
  the foreground hue advances per **glyph** rather than mapping a semantic role to a color. The hue comes from
  **anuenue** (`hsv_rainbow`); thoth authors only the phase→SGR glue and never reimplements the geometry.
  `UI_RAINBOW_STEP` = 18 phase units per glyph (1530/18 ≈ 85 glyphs per full cycle — a whole spectrum across a
  standard terminal width without the hue crawling fast enough to read as noise). Advancing per **glyph** and not
  per byte means a 3-byte UTF-8 character takes one hue step, so the gradient tracks what the eye sees rather than
  the encoding. Whitespace takes no escape (a tinted space paints nothing) but still occupies its column.
  rainbow **carries the dark role table**, so chrome (status bar, file tree, labels) stays readable while prose cycles.
- **Vendored anuenue 1.2.0** — `src/vendor/anuenue.cyr` + `scripts/sync-anuenue.sh` (the same vendored-dist pattern
  as avatara/bote/t-ron/libro). anuenue grew a `[lib]` profile for this consumer, exporting **only** its pure HSV
  geometry (`ANUENUE_PHASE_MOD` + `hsv_rainbow`): 101 lines, standalone over **zero** deps, so it adds no stdlib
  module and cannot collide with thoth's own vendored darshana. Its filter/animate/CLI machinery stays app-only.

### Fixed
- **The ⌃T theme toggle now cycles the whole axis** (`dark → light → rainbow → dark`). It was
  `ui_set_theme(1 - ui_theme())` — a flip that hardcoded "there are exactly two themes". With rainbow as theme 2
  it computed `-1`, an invalid theme, and the next press turned `-1` straight back into rainbow — stranding the
  toggle so it could never return to dark/light. Now `(ui_theme() + 1) % UI_THEME_COUNT`, which is what the
  (previously unread) `UI_THEME_COUNT` was declared for; a test walks the full cycle so a fourth theme can't
  silently re-break it.

### Notes
- **Two tint hooks, mutually exclusive by output sink** — this is forced by the feed's byte budget, not by taste.
  A sealed feed slot is `FEED_LINE_CAP` (2048 B); baking a ~19-byte truecolor escape per glyph into it would
  overflow the slot past roughly 100 columns and **drop text** — which is precisely why the feed stores 2-byte role
  **markers** (0.18.0). So: the **line tier** tints at `ui_emit` (under `OUT_FD1` only, where there is no slot), and
  the **TUI** tints at **paint** (`feed_clip_seg`, budget `PAINT_CAP` = 24 KB). Under `OUT_RING` `ui_emit` declines,
  the compact marker reaches the slot intact, and the painter re-tints on expansion.
- **A repaint is deterministic.** The painter hues each glyph by its **visible column**, not a running counter, so
  `feed_repaint` redraws identical hues — `/theme rainbow` recolors existing scrollback instead of shimmering, and a
  soft-wrapped segment continues its line's gradient.
- **Color is best-effort; text is not.** The painter writes a glyph's escape only if the glyph itself still fits
  after it; an exhausted `dst` emits the glyph **untinted** rather than dropping it. A row never loses content to
  buy a color.
- **Degrades honestly.** rainbow needs **truecolor** (1530 hues do not survive a 256/16 quantize): below `CD_TRUE`
  `/theme rainbow` still switches (the reported theme stays truthful) but says *why* it is not cycling instead of
  drawing a banded approximation. At `PT_PLAIN` the floor is byte-identical under any theme (verified: 0 escapes).
- **The GUI tier is unchanged** — it runs under `OUT_NULL` with its own renderer leaf, so it never sees either hook
  and stays on the role palette. Wiring the hue into `gfeed`'s glyph loop is the remaining tier (roadmap).
- **Live-verified on a pty**, both tiers: the line tier cycles per glyph with the phase continuing across turns; the
  rich TUI paints 92 distinct hues through the feed. Suite green (247 + 1522 + 180 + 3).

## [0.37.0] - 2026-07-14

**Hardening pass — a heap-overflow fix plus dead-code and bounds cleanup of the recurring buffer-footgun class. No new features.**

### Fixed
- **Heap overflow: the shell capture/result buffers now re-size when `[shell].max_output` changes.** `_shell_cap_buf`
  (cap+1) and `_shell_res_buf` (cap+256) were lazily allocated **once** at the cap in force on first shell use, but
  `config_shell_output_cap()` is re-parsed on every `/reload`. Raising `max_output`, `/reload`, then re-running a
  command that emits more than the old cap wrote up to the **new** (larger) cap into the **old** (smaller) block
  (`exec_shell_capture` → `file_read_all` fills to `buflen`) — a heap overflow on a natural operator action. A new
  `_shell_bufs_ensure()` re-allocates both buffers whenever the config cap differs from the tracked `_shell_buf_cap`,
  and replaced all three `if (== 0)` alloc sites. **Adversarially reviewed** (7 checks: every buffer use routed
  through the ensure, buflen matches the allocation, the result buffer covers the worst-case footer, shrink handled)
  — verdict complete. Regression test `test_shell_bufs_realloc` asserts the buffer pointer **changes** on cap growth
  (fails if the fix is reverted); the happy-path capture was also confirmed live.
- **Bounded the shell deny-message construction.** `_shell_deny_msg` copied the operator's `[shell.deny]` glob into
  `_shell_res_buf` with no length check — with a tiny `max_output` (a 257-byte buffer) a long pattern could overrun.
  Now every append is `_append_cstr_cap`-bounded. (Pre-existing; surfaced by the review of the fix above.)

### Changed
- **Removed the dead *unbounded* JSON escaper twins** `_json_escape_into` and `_hoosh_emit_msg` (`src/hoosh.cyr`).
  Every live request build already funnels through the length-bounded `_json_escape_n_into_cap` / `_hoosh_emit_msg_cap`;
  an unbounded escaper for untrusted model/MCP bytes sitting beside its bounded twin is the exact footgun that caused
  the 0.34.4 escaper overflow. The escaping test was migrated onto the bounded core (byte-identical). Removal is
  behavior-neutral and trims a little `fn_table` pressure.
- Corrected the stale `alloc(32)` message-struct comment (`src/session.cyr`) to `alloc(48)` — the doc/code drift that
  preceded the 0.36.4 conv-struct OOB. Suite green (247 gui + 1497 core + 180 render + 3).

### Notes (audited, NOT fixed this cut — they need dependency releases)
- **Capacity ceilings** (`fn_table` and the identifier buffer both ~89%, ~10.5% / ~21 releases of runway). Confirmed
  `CYRIUS_DCE=1` does **not** help (it NOP-s bodies, leaving the table slots and identifier strings). The real levers
  are dependency-side: tighten the **sit** `[lib.read]` vendor carve (it pulls a whole dead CLI command layer — the
  source of the `cmd_reset` collision + the three `undefined function` warnings) and adopt a **bote** `[lib.jsonx]`
  micro-profile (233 fns → 7, ~5 KB of identifier headroom). Both are `sync-*.sh` re-vendor + upstream-profile work.
- The `large static data (13 MB)` warning is **vendored sigil** (crypto banks in `lib/`, off-limits) — thoth's own
  static footprint is ~70 KB and it is demand-zeroed `.bss` (no RSS/startup cost). It cannot be cleared from thoth.

## [0.36.5] - 2026-07-13

**`/save` gains JSON + plain exports.**

### Added
- **`/save --json <file>`** writes the conversation as one machine-readable object (`{"thoth": "<version>",
  "messages": [{"role", "content", "model"?}]}`) for jq/CI — the same posture as the one-shot `--json` envelope.
  **`/save --plain <file>`** writes bare `role: content` text with no markdown scaffolding. Bare `/save <file>` is
  unchanged (the markdown transcript, byte-identical).
- Both new formats are **tier-neutral** — they export the conversation, not the rendered scrollback, so a machine or
  bare-text export does not depend on whether you happened to be in the TUI (the markdown path still prefers the
  feed when there is one). JSON is built **one message at a time** into a bounded buffer and flushed, so a long
  history cannot outgrow it — a single reply can be 64 KiB and escaping can sextuple it.
- Tests: the flag parser (peels `--json`/`--plain`, leaves the path), a round-trip through each writer asserting
  JSON escapes embedded quotes + newlines and carries no markdown, plain carries no headers, and markdown stays the
  untouched default. Live-verified: the exported JSON parses cleanly (valid for jq). Suite green (247 + 1490 + 180 + 3).

**NEXT (0.36.x)**: model-picker health/pricing if hoosh exposes it — otherwise the 0.36.x rendering/context arc is
complete and the remaining work is the four v1.0 gates (AGNOS-dominated).

## [0.36.4] - 2026-07-13

**History overflow made honest — and optionally summarized instead of silently forgotten.**

### Added
- **`[hoosh].summarize` (default off) — summarize-on-overflow.** When the request framer can no longer fit the
  oldest messages, a **cheap, silent side-call** recaps them into a short system message so the model keeps
  continuity instead of seeing a gap. The recap is cached per conversation and folded **incrementally** (the span is
  the previous recap plus only the newly-skipped messages), so a long session costs one small bounded call per
  advance — not a re-read of the whole history, and not a call per turn. Wired into **both** framers (the hoosh path
  and the agentic loop, which budget against different caps). Default OFF: it spends an extra completion, and thoth
  does not spend the user's tokens uninvited. Its usage **is** accounted — the user really paid for it.
  The side-call is deliberately isolated: its **own** request buffer (`_hoosh_req` holds the turn's request), and it
  never touches `_hoosh_acc`/`_reason_acc` (which would splice recap text into the reply), history, mdhl, or intr.
  Any failure degrades to today's behaviour — an honest gap, never a faked recap.

### Fixed
- **The destructive history cap is no longer silent.** thoth has two overflows with opposite semantics, and only the
  harmless one was reported. The framer's byte budget merely *skips* messages (they stay in the store, the feed,
  `/save`, and return if the tail shrinks) — yet it was labelled "N oldest **evicted**", implying loss. Meanwhile
  `SESS_HIST_MAX` **permanently frees** the oldest message at #41 — gone from the feed, `/save`, everything — and
  said **nothing**. Now `conv_dropped` counts the real losses and `/state` distinguishes all three states:
  `N oldest not sent · N recapped · N dropped from the record`.
- Fixed a latent OOB: `conv_load_add` (the **resume** path) was a second conversation allocator that hadn't grown
  with the struct, so a resumed conversation would have read the new fields past its allocation.

### Notes
- Live-verified against a real gateway with an overflowing 26-turn session:
  `40 messages · 35K / 32K budget · 3 oldest not sent · 3 recapped · 2 dropped from the record`. That run **caught a
  real bug**: the destructive cap drops from the FRONT, shifting every index down, so the recap's index-based
  coverage went stale (`4 recapped` against a 3-message skip) and failed its own `covers == start` guard — wasting
  the call. Coverage now shrinks with the drops, which also makes the recap a **superset** of the skipped range: it
  still describes the messages the cap destroyed. Suite green (247 gui + 1474 core + 180 render + 3).

**NEXT (0.36.x)**: `.5` export formats (`/save` gains JSON/plain) + model-picker health/pricing if hoosh exposes it.

## [0.36.3] - 2026-07-13

**Tables in the terminal — the TUI renders pipe tables as an aligned grid (tables now render on every surface).**

### Added
- **`mdhl` (line/TUI) now renders pipe tables as an aligned monospace grid**, completing the tables story the GUI
  started in `0.36.1`: header cells in `ROLE_ACCENT` above a faint rule, body cells padded to each column's widest
  value and aligned per the delimiter (`:--:` center, `--:` right). Column widths use `feed_visible_cols`, so SGR and
  wide (CJK) glyphs align correctly. Detection reuses the shared model (`md_is_delim_row` / `md_row_split` /
  `md_cell_align`) and the same GFM rule as the GUI — a `|`-bearing header **plus** a delimiter row with a matching
  column count — so a pipe-bearing prose line above a `---` stays prose.
- **No streaming latency**: rather than holding every `|`-bearing line to peek at the next one, tables ride mdhl's
  existing **live-card** trick (0.18.3) — prose streams immediately as always, and when a delimiter row lands under a
  matching header, the header's already-sealed feed row is dropped (`feed_drop_last(1)`) and the table buffered, then
  re-emitted as a grid on close. This is `_mdhl_live()`-gated (`OUT_RING`, the only mode that can rewind), so **the
  line REPL and the `PT_PLAIN` floor keep today's raw-pipe bytes, byte-identical**.
- **Adversarially reviewed** (feed rewind / state machine / grid + floor). The rewind was confirmed sound (`n=1` is
  immune to the ring-eviction hazard that forced the stricter guard on fenced blocks), but all three dimensions
  independently caught — and empirically reproduced — a **major byte loss I introduced**: unlike a fenced block
  (whose interior streams live and is only *re-emitted* on close), a table's rows are never emitted as they arrive,
  so the buffer is their **only** copy — and overflowing `MDHL_TBL_CAP` silently dropped the triggering row and every
  row after it (a 600-row table lost 212 rows), while the "verbatim fallback" also dropped the delimiter. **Fixed**:
  overflow now **spills** the buffered header + delimiter + rows verbatim and streams every later row, so the table's
  original bytes are always complete and in order; a grid wider than `MDHL_TBL_MAXW` (unusable on any terminal) spills
  verbatim too, rather than being truncated on write. `test_mdhl_table_overcap` asserts the **exact** row count (503)
  reaches the feed.
- Tests: `test_mdhl_table` (grid rows with the delimiter consumed, styled header, aligned right column, pipe-prose
  without a delimiter staying prose, and the `PT_PLAIN` floor verbatim with pipes intact) + `test_mdhl_table_overcap`.
  Suite green (247 gui + 1451 core + 180 render + 3).

**NEXT (0.36.x)**: `.4` **summarize-on-overflow** — replace the hard 40-message eviction with a summarize strategy so
long sessions keep fidelity; `.5` export formats.

## [0.36.2] - 2026-07-13

**One markdown classifier — `mdhl` (line/TUI) now drives from the shared model, removing the duplicated predicates.**

### Changed
- **`mdhl`'s prose + inline markdown classification now drives from `src/mdmodel.cyr`** (the shared model), instead of
  its own hand-rolled predicates. `_mdhl_inline_line` calls `md_classify` (heading/blockquote/list/para) and
  `_mdhl_emit_inline` iterates `md_inline_scan`'s runs — so the line/TUI feed and the GUI feed share **one
  classifier**, eliminating the six duplicated functions (`_mdhl_heading`, `_mdhl_blockquote`, `_mdhl_list_emit`,
  `_mdhl_find_byte`, `_mdhl_find_bold`, `_mdhl_inline_scan`) that were kept in lock-step by hand. **Byte-identical**
  for line/TUI (headings keep their `#`s in `ROLE_ACCENT`, blockquotes `ROLE_MUTED`, list markers `ROLE_ACCENT` +
  inline-scanned bodies, `` `code` `` `ROLE_BLUE`, `**bold**` `ESC[1m`) — verified by the existing `test_mdhl_inline`
  (visible-text strip coverage + exact bold-`ESC[1m`-count). The fenced-code path (fence scan + grammar + block
  buffer + vyakarana highlight) is unchanged; the `PT_PLAIN` floor still passes bytes through verbatim.
- **Adversarially reviewed for byte-equivalence — which caught + fixed a real byte-drop I introduced.** The shared
  `md_inline_scan` caps its run list at `MD_RUN_CAP=512`; the GUI leaf is unaffected (it colors per-byte via
  `md_role_at`, so it still draws every byte), but `_mdhl_emit_inline` iterated only the *recorded* runs — so a
  pathological line with 512+ inline spans dropped the overflow tail (violating mdhl's never-drop-a-byte invariant /
  ADR-0009). Fixed: `_mdhl_emit_inline` now emits any uncovered tail verbatim (styling of the overflow tail degrades
  to plain; the visible text stays byte-complete). New `test_mdmodel_runcap` guards the triggering coverage gap.
- Suite green (247 gui + 1451 core + 164 render + 3). Net code removed (six predicates → one shared model + a thin
  emitter).

**NEXT (0.36.x)**: `.3` line/TUI **table rendering** (`mdhl` buffers table rows + emits an aligned monospace grid via
the model's parser — the piece `.1` deferred); `.4` summarize-on-overflow; `.5` export formats.

## [0.36.1] - 2026-07-13

**Pipe tables in the GUI — markdown tables render as an aligned grid.**

### Added
- **The GUI markdown feed now renders GitHub-style pipe tables** (`| a | b |` + a `|---|:--:|--:|` delimiter row +
  body rows) as an **aligned monospace grid**: header cells in `ROLE_ACCENT` under a faint rule, body cells in
  `ROLE_MUTED`, each column padded to its widest cell and **aligned per the delimiter** (`:--:` center, `--:` right,
  else left). Naturally at home in the GUI's whole-buffer render pass (a streaming line-at-a-time engine can't lay out
  a grid). The table ends at the first blank or pipe-less line; prose after it renders normally.
- **The shared model (`src/mdmodel.cyr`) gained pipe-table parsing** — `md_row_split` (row → trimmed cells, outer
  pipes + per-cell whitespace stripped, interior empties kept), `md_is_delim_row`, `md_cell_align` — kept
  surface-agnostic so the `0.36.2` `mdhl` migration can lower the same facts for line/TUI tables (no bespoke
  throwaway path this cut). The GUI grid layout (`_gfeed_md_table`: two passes — column widths, then draw) lives in
  the feed leaf. Detection requires the current line to have a `|` **and** the next line to be a delimiter row **with
  a matching column count** — so a pipe-bearing prose/setext line above a `---` stays prose (not a spurious table).
- Tests: `test_mdmodel_table` (row split boundaries, delimiter detection, per-column alignment) + `test_gui_table`
  (grid parity, header + body row count with the delimiter consumed, header-only + table-then-prose + the
  column-mismatch non-table regression guard). Suite green (247 gui + 1451 core + 161 render + 3). **Adversarially
  reviewed** (model parse / grid parity+safety / walker integration) — which **caught + fixed a real false-positive**:
  the table branch had matched *any* delimiter row, so a pipe-bearing prose line above a `---` mis-rendered as a
  1-column table (swallowing the `---`); now gated on a header/delimiter column-count match, with a regression test.

**NEXT (0.36.x)**: `.2` migrate `mdhl` (line/TUI) onto the shared model so ONE markdown classifier drives every
surface (and line/TUI inherits tables); `.3` summarize-on-overflow; `.4` export formats.

## [0.36.0] - 2026-07-13

**Structural markdown in the GUI — assistant replies render headings, bold, inline/fenced code, lists, and blockquotes (opens the 0.36.x rendering arc).**

### Added
- **The desktop GUI now renders assistant replies as structured markdown, not flat text.** The GUI runs a turn under
  `OUT_NULL`, so `mdhl` (the line/TUI markdown engine) never reaches the window — replies were drawn as a single
  flat, uniform-color word-wrapped paragraph (`_gfeed_para`). Now they render with structure: **ATX headings** in
  `ROLE_ACCENT`, **`**bold**`** brighter (`ROLE_FG` — the GUI font is a fixed monospace cell, so emphasis is color,
  not weight), **`` `inline code` ``** and **fenced code blocks** in `ROLE_BLUE` (code on a subtle background rect),
  **list items** with an accent marker + hanging indent, and **blockquotes** indented and faint. Applies to both the
  landed reply and the live streaming partial (which degrades gracefully on incomplete markdown — an unterminated
  fence or unmatched `**`/`` ` `` stays readable).
- **New shared structural-markdown model, `src/mdmodel.cyr`** — a pure, facts-not-bytes classifier (the reply-render
  analogue of `src/surface.cyr`, the status view-model). `md_classify` reports a block kind (heading/list/quote/
  blank/para) + result cells (level, content offset, list indent/ordered/marker span); `md_fence_open`/`_close`
  handle fenced code; `md_inline_scan` yields contiguous `{byte-range, role}` inline runs (plain/bold/code) and
  `md_role_at` looks up a byte's role. Its predicates mirror `mdhl`'s exactly, so a later cut can migrate the
  line/TUI engine onto the same model. The GUI feed is the first leaf to lower it (`_gfeed_md` + a styled word-wrap
  that switches color mid-line per inline run); `mdhl`'s line/TUI path is untouched this cut (no regression risk).
- Tests: the model (`test_mdmodel` — heading levels + content offsets, list/quote/blank/para classification, the
  ordered-marker span, fence open/close + language, inline-run coverage/precedence/latching, `MD_RUN_CAP` overflow)
  and the GUI leaf (`test_gui_markdown` — measure/draw parity, per-line block structure, accent-heading / blue-code /
  code-background command colors, plain + empty replies). Suite green (239 gui + 1451 core + 147 render + 3).
  **Adversarially reviewed** across model correctness, styled-wrap parity/memory-safety, and integration regression —
  all clean (byte-range vs codepoint-count alignment verified against `_gfeed_para`; measure==draw; graceful cap
  overflow); one flagged cosmetic nit (a trailing all-spaces line) fixed.

**NEXT (0.36.x)**: `.1` **tables** — pipe-table parsing + layout in the shared model, rendered in both the GUI (grid)
and `mdhl` (line/TUI); `.2` migrate `mdhl` onto the model; `.3` summarize-on-overflow context handling.

## [0.35.4] - 2026-07-13

**`/state` surfaces the reasoning-effort control + how many turns were folded this session.**

### Added
- **A `reason` row in `/state`.** Shows the `[hoosh].reasoning` effort — `off (set [hoosh].reasoning =
  low|medium|high)` when disabled, or `<effort> effort` when set — plus the session's reasoning activity: the number
  of turns whose reasoning was captured (folded), from the 0.35.3 `reasonlog` (new `reasonlog_total`). The folded
  count is the concrete "is reasoning actually streaming?" signal: it stays 0 on a model that keeps reasoning
  internal (Opus 4.8) even at high effort (`<effort> effort · none captured yet (this model may keep reasoning
  internal)`), and reports `N turn(s) folded this session` once a reasoning-streaming model has run. Extracted as
  `_state_reason_row` (pure — config + reasonlog, no network probe) and unit-tested through the real emit path via
  the OUT_RING capture sink (off/on/none-captured/count). A `/state`-only prose row (config rows stay in `cmd_state`,
  per the surface.cyr view-model boundary) — the always-pinned TUI strip is unchanged. Suite green (1451 + 107 + 3).

**NEXT (0.35.x)**: optionally persist reasoning into the conversation store so a landed fold survives resume (today
it is session-scoped like the memory strip).

## [0.35.3] - 2026-07-13

**Persistent per-turn reasoning — a landed turn keeps its thinking fold, not just the in-flight one.**

### Added
- **The GUI reasoning fold (0.35.2) now survives the reply landing.** Before, the fold read the live `_reason_acc`,
  which `_hoosh_acc_reset` wipes at the top of every round — so the thinking fold vanished the moment the answer
  landed (and never appeared on already-scrolled-back turns). Now each answered turn's reasoning is persisted in a
  new **`reasonlog`** ring (`src/reasonlog.cyr`) keyed by the turn tag — the same per-turn-ring pattern as `roundlog`
  (tool cards) and `memlog` (memory strip). `reasonlog_record(turn, text, len)` captures the final round's
  chain-of-thought at each of the three reply-finalize sites (normal, Esc-interrupted, non-agentic), right alongside
  `roundlog_attach_calls_to_last`; `reasonlog_find(turn)` is the newest-wins ring lookup the feed reads on repaint.
- **`greason_build_turn(cmds, x, cy, avail, turn)`** renders a landed turn's fold from `reasonlog`, above that turn's
  tool cards (the model reasons first), keyed by `session_history_turn(i)` — mirroring `gtool_build_turn` /
  `gmem_build_turn` exactly, so an earlier turn's fold stays put above ITS reply as later turns land. The live
  mid-turn fold and the landed fold share one renderer (`_gfeed_reason_at`), so the in-flight → landed handoff is
  seamless and mutually exclusive (no double-render), and **Ctrl+R** still collapses all folds together.
- The ring is bounded (`REASONLOG_CAP = 8`; older turns age out silently) and lazily allocated **only when a model
  actually streams reasoning** — never touched on Opus 4.8 (reasoning stays internal → `len 0` → no record, no
  alloc). Per-slot cap matches the live accumulator (`RSN_TEXT_CAP = 65536`), so a landed fold shows exactly what the
  live fold did — no truncation on landing. Session-scoped like `memlog`/`editlog` (a resumed conversation's messages
  reload as turn 0 → no fold, consistent with tool cards).
- Tests: the `reasonlog` ring (record/find, accessors, untagged/empty/null-text no-ops, newest-wins, aging-out at
  `REASONLOG_CAP`, reset) and the GUI per-turn fold (`test_gui_reason_perturn`: per-turn filtering, measure/draw
  parity, the fold persisting above its reply after later turns land, collapse shrinking it). Suite green
  (1444 core + 107 gui + 3). **Adversarially reviewed** across memory-safety, capture-correctness, and render-parity
  — all clean (worst-case write lands the NUL on the slot's last byte; gap refactor byte-identical to 0.35.2; no
  double-render window).

**NEXT (0.35.x)**: `.4` surface reasoning effort/length in `/state`; consider persisting reasoning into the
conversation store so it survives resume (today it is session-scoped like the memory strip).

## [0.35.2] - 2026-07-13

**Reasoning-effort control + a live thinking fold — thoth can dial the model's reasoning effort and render a model's chain-of-thought as a collapsible GUI fold.**

### Added
- **`[hoosh].reasoning = off | low | medium | high` — a per-config reasoning-effort control.** When set, both request
  builders (`hoosh_build_request`, `agent_build_request`) emit a top-level `"reasoning_effort":"<level>"` field (after
  `max_tokens`, before `stream`); hoosh 2.5.0 translates it to the provider's native effort control (for the
  Anthropic backend, adaptive thinking + `output_config.effort`). Off (the default) emits nothing — the request shape
  is byte-identical to pre-0.35.2, so every existing request-shaping assertion still holds. Parsed by
  `_reasoning_level_from` (only `low`/`medium`/`high` map to 1/2/3; `off`/unknown/absent → 0); surfaced via
  `config_hoosh_reasoning` (0-3) and `config_hoosh_reasoning_effort` (the effort cstring, or 0 when off). This is the
  control that **works today on Opus 4.8**, which raises/lowers effort but keeps the reasoning itself internal.
- **A live "thinking" reasoning fold in the desktop GUI.** When a model exposes its chain-of-thought, hoosh
  translates the provider's native thinking stream into `reasoning_content` SSE deltas; both of thoth's SSE paths now
  parse those (before the content early-return, since reasoning frames carry no content) into a new `_reason_acc`
  accumulator (mirrors `_hoosh_acc`; `hoosh_last_reason`/`_len` accessors). `_gfeed_flow`'s mid-turn block renders it
  as a distinct muted **thinking** block ABOVE the tool cards and partial answer (the model reasons first), growing
  live as the 0.35.0 pump repaints. The fold is **collapsible** — **Ctrl+R** toggles it (`greason_toggle`; the
  preference persists across turns). The reasoning text is transient — reset per turn/round with the reply
  (`_reason_acc_reset` folded into `_hoosh_acc_reset`). **Inert on Opus 4.8**, which keeps reasoning internal
  (`_reason_acc` stays empty → the fold never appears); it lights up automatically on a model that streams reasoning.
- Tests: level mapping (off/low/medium/high/unknown), the effort cstring per level, the request builder emitting
  `reasoning_effort` in the right position when set and omitting it when off, and the `_reason_acc` accumulator
  (append/reset/accessors + reset-via-`_hoosh_acc_reset`). Full suite green (1431 assertions).

**NEXT (0.35.x)**: `.3` persist per-message reasoning so a landed turn keeps its fold (today the fold is live-only);
richer effort surfacing in `/state`.

## [0.35.1] - 2026-07-13

**Live tool-call cards — the GUI shows each tool call as it runs during the round, not only after the turn.**

### Added
- **The desktop GUI now renders the current turn's tool-call cards LIVE during the round.** The bordered cards (name
  · ok/err/deny · ms/bytes · args) were previously drawn only post-turn, above the landed reply. Now, while a turn
  is in flight, `_gfeed_flow`'s `gturn_active` block renders `gtool_build` (the current turn's roundlog cards) above
  the streaming partial — and since each call is recorded in the roundlog as it completes and the 0.35.0 pump
  repaints between calls, **a card grows a row as each tool returns**. `gtool_build == gtool_build_turn(session_turns())`
  — the exact cards the per-message loop draws once the reply lands, so the mid-turn → post-turn handoff is seamless
  (no double-render; the two are mutually exclusive). Zero producer change (the roundlog already recorded live);
  measure/draw parity holds (`gtool_build` is parity-clean and the roundlog is unchanged between the two passes).
  Headless-tested (`test_gui_toolcards_live`: the current turn's card renders during the active turn, and none when
  the turn ran no tools, with parity). The live animation is compositor-gated (verify on Wayland). **NEXT (0.35.x)**:
  `.2` a thinking/reasoning fold rendering `thinking_delta`.

## [0.35.0] - 2026-07-13

**GUI mid-turn pump — the desktop GUI now paints the streaming reply LIVE as it arrives (opens the 0.35.x arc).**

### Added
- **The sovereign Wayland GUI streams the reply live.** A GUI turn runs synchronously (`cmd_task` under `OUT_NULL`),
  blocking the present loop — so until now the window froze on a static "thoth is working…" frame for the whole
  turn, then jumped to the finished reply. Now the model's output appears **word by word as it streams**. The
  mechanism generalizes the 0.34.3 stop-poll: the `_gstop_poll` hook — called on the interrupt seam
  (`intr_check_hook_set`) at each SSE frame / round / tool-call boundary (both streaming paths) — became the **pump**
  (`src/gui/gpresent.cyr`): each call it (a) drains the Wayland fd for the stop key (Esc still aborts), then
  (b) **throttled** (~30fps, reusing the TUI's tested `_stream_should_paint`) and **scanout-race-gated**
  (`gwl_win_ready`) repaints the window. The feed (`src/gui/gfeed.cyr`) renders the growing partial — read straight
  from `_hoosh_acc` (`hoosh_last_reply()`, populated on both SSE paths even under `OUT_NULL`) — as a provisional
  agent bubble (same layout as a landed reply, so the partial→final handoff is seamless), falling back to the
  "working" mark before any content this round (and between tool rounds, when the accumulator resets).
- **Zero producer change**: the pump rides the existing per-frame interrupt-seam checkpoint, so `agent.cyr` /
  `hoosh.cyr` are untouched; the partial render is a pure `gfeed` view over `_hoosh_acc`. Headless-tested
  (`test_gui`: the live partial renders as the agent bubble / the working-mark fallback / measure-draw parity holds
  with the growing partial). The live mid-turn animation is compositor-gated (verify on Wayland). Residual: each
  throttled repaint rebuilds the frame's command list on the no-rewind bump heap (bounded by the throttle for a
  turn; a reused command-buffer pool is the future optimization for very long streams). **Opens the 0.35.x GUI +
  agentic-streaming arc**; next: `.1` live tool-call cards during the round, `.2` a thinking/reasoning fold.

## [0.34.4] - 2026-07-13

**Per-message remember + feedback: `/bookmark` a reply into mneme, `/thumbs` on its recalled notes. Closes the 0.34.x arc.**

### Added
- **`/bookmark`** — save the **last assistant reply** into mneme as a note (the per-message "remember"). Routes
  through the same `memory_append` path as `/remember` (`mneme_create_note` when the memory seam is bound, else the
  local `.thoth/memory` file), under the same `thoth_remember` gate; the reply's first line becomes the note title.
  New `session_last_assistant_content()` (`src/session.cyr`). Degrades honestly (nothing to bookmark / dir absent /
  denied).
- **`/thumbs up` / `/thumbs down`** — feedback on the **last reply's recalled mneme notes**. `up` records that the
  recalled notes were useful via **`mneme_search_feedback`** (through daimon — improves mneme's future ranking);
  `down` is honest that mneme has no negative-feedback tool. To do this, `citations_capture` (`src/memory.cyr`) now
  also parses the recall's **`search_id`** and the first hit's **note id** from mneme's search result (alongside the
  existing title/path), into live state consumed by a new `memory_feedback(search_id, note_id)` marshaller. It rates
  the MOST RECENT recall (live, not per-message); the state is cleared on any no-recall turn, so `/thumbs up` says
  "no recalled mneme notes to rate" when the last reply cited none. Not thoth-gated (a positive read-signal; daimon
  applies its own per-tool policy).

### Fixed
- **`_params_one` (the t-ron gate-params marshaller) is now length-bounded** — an adversarial review of `/bookmark`
  caught it: the built-in gate marshaller escaped its value with an **unbounded** escaper into a fixed 32 KiB
  buffer, safe only because every prior caller passed an input-line-/path-bounded value. `/bookmark` was the first
  to feed it a whole assistant reply (up to 64 KiB), so a long (or escape-dense — code) reply overran the buffer
  → heap corruption, unconditionally before the gate ran. It now uses the cap-bounded escaper (reserving room for
  the closing `"}`), truncating in-buffer instead of overflowing — protecting all callers. Regression-tested (a
  40 KiB value stays under the cap and keeps a valid closer).
- Unit-tested (`test_classify` + `test_rewind` last-reply helper + `test_memory` — the search_id/note-id parse, the
  no-result no-stale guard) and **live-verified** end to end against the full stack: `/remember` a fact →
  a turn recalls it (grounded, cited) → `/bookmark` the reply (mneme vault grew) → `/thumbs up` (mneme returned
  "Feedback recorded"); plus the honest degrades. **This closes the 0.34.x arc** (message actions → stop/interrupt
  TUI+GUI → the empty-schema fix → per-message remember/feedback).

## [0.34.3] - 2026-07-13

**GUI stop affordance — Esc aborts an in-flight turn in the desktop GUI (completes the 0.34.x stop/interrupt work).**

### Added
- **Pressing Esc in the sovereign Wayland GUI now cancels a running turn.** A GUI turn runs synchronously
  (`cmd_task` under `OUT_NULL`), blocking the present loop, so keys pressed during it queue unread. A new stop-poll
  hook (`_gstop_poll`, `src/gui/gpresent.cyr`) — registered as the **0.34.1 front-end-agnostic interrupt seam's**
  poll (`intr_check_hook_set`) and called by `agent_turn`'s `intr_check()` at each stream frame / round / tool-call
  boundary — **non-blockingly** `poll(2)`s the Wayland fd and raises the interrupt flag on the stop key (Esc), so the
  turn aborts between rounds / mid-stream. This is the minimal stop-poll subset of the full mid-turn pump scheduled
  for 0.35.0 (it services input only, no repaint). The two SSE per-frame interrupt polls
  (`_agent_sse_cb`, `hoosh_send`) now route through `intr_check()` so the hook fires during streaming — **the TUI is
  byte-identical** (no hook registered there, so `intr_check` falls to the built-in `intr_poll` stdin drain).
- **An Esc-interrupted GUI turn shows a neutral "- stopped -" notice**, distinct from the red "the turn did not
  complete — is hoosh reachable?" failure notice (a partial that streamed before Esc still becomes the reply, so no
  notice). New `gturn_stop`/`gturn_stopped` state; the empty-history greeting guard excludes it.
- Unit-tested (`test_gui`: the stopped-notice state + its gfeed render + measure/draw parity + the greeting guard;
  the interrupt seam is covered by `test_interrupt`). The live Esc-in-a-window abort is compositor-gated (verify on
  Wayland). **Needs hoosh ≥ 2.4.13** (an interrupted stream would otherwise crash the gateway — see hoosh's SIGPIPE
  fix). **This completes the 0.34.x stop/interrupt work** (`.1` TUI + the seam, `.3` GUI).

## [0.34.2] - 2026-07-13

**Fix: an empty tool `inputSchema` (mneme_*) silently emptied every agentic turn against the full registry.**

### Fixed
- **The agentic loop returned "response had neither tool calls nor content" (streaming) / HTTP 502 (block mode)
  whenever daimon's registry included a tool with an empty `inputSchema`** — which the **`mneme_*`** tools all
  advertise as `{}`. `agent_format_tools` (`src/agent.cyr`) passed that `{}` through verbatim as the OpenAI
  `function.parameters`; Anthropic **requires** every tool's `input_schema` to be `{"type":"object",…}`, so a bare
  `{}` is invalid and — forwarded by hoosh — makes Anthropic reject the **whole** request, which surfaced as an
  empty completion under streaming and a 502 under `stream=false`. So a single mis-advertised tool poisoned the
  entire turn (all 19 registry tools), making the agentic loop unusable against the standard local stack.
  **thoth now falls back to the permissive `{"type":"object"}` whenever a tool's `inputSchema` is absent, empty, or
  lacks a top-level `"type"`** — it never emits an Anthropic-invalid schema regardless of what daimon advertises
  (defense-in-depth; thoth owns the OpenAI request format). Verified **live** end-to-end against the full 22-tool
  registry: `stream=true` → a clean reply (was empty), `stream=false` → a clean reply (was 502). Regression-tested
  (`test_agent`: an empty/typeless `inputSchema` now formats as `{"type":"object"}`, never a bare `{}`).
- **Upstream (the root fix):** **mneme 1.1.1** — mneme's daimon self-registration omitted the tool `inputSchema`
  entirely (sent only name/description/callback_url), so daimon stored `{}`. Fixed at the source: mneme now
  serializes and sends each tool's schema (typed string args + `required`), so daimon advertises real `mneme_*`
  schemas and the model gets typed args. thoth's tolerance above stays as defense-in-depth. (Also surfaced a daimon
  registration-parser quirk — it 400s if `callback_url` follows a nested object; noted for daimon.)

## [0.34.1] - 2026-07-13

**Stop/interrupt through the whole agentic loop — Esc cancels mid-round (tool execution / between rounds), not just streaming.**

### Changed
- **The Esc-abort substrate (`src/intr.cyr`) is now wired through the entire agentic tool-calling loop**, so pressing
  **Esc** in the rich TUI cancels a turn during **tool execution** and **between rounds** — including the
  non-streaming (`stream=false`) block path — not only mid-stream as before (0.17.4). `agent_turn` now arms the
  Esc-poll around each round's tool phase, `_agent_run_calls_serial` polls between tool calls (so a multi-tool round
  stops before running the rest), and a final drain + `intr_pending()` check after the tools stops the loop before
  the next model request. The streaming abort (kind 4) and the new tool-phase abort share one honest landing,
  `_agent_finish_interrupted` — it keeps a streamed partial (appended as the reply) or pops the unanswered user turn,
  so a cancelled turn always leaves history a clean sequence of completed exchanges.
- The t-ron **confirm** reads a line in cooked mode; while the tool phase has the Esc-poll armed, the TUI confirm
  hooks now `intr_suspend()`/`intr_resume()` around it so the y/N read still works (idempotent; a no-op when intr
  wasn't armed, e.g. a `/write` confirm outside a turn).

### Added
- **A front-end-agnostic interrupt seam** so the same agentic-loop checkpoints serve both front-ends: `intr_check()`
  (polls a registered hook or the built-in stdin drain), `intr_check_hook_set()`, `intr_signal()` (raise the flag
  directly — the mechanism a **GUI stop key** plugs into next, 0.34.2), plus `intr_armed()` and the
  `intr_suspend`/`intr_resume` pair. Unit-tested (the seam: signal/check/pending/hook/suspend-resume; and the
  interrupt landing `_agent_finish_interrupted` — keep-partial vs pop) and **adversarially reviewed — 0 defects**
  across arm/disarm balance, the confirm suspend/resume (serial *and* parallel executor), the once-per-turn flag
  lifecycle, the final-drain ordering, history integrity, and the off-TUI floor. **TUI-only and OUT_RING-gated** —
  the REPL/piped/one-shot floor never touches the terminal and stays byte-identical. The mid-turn Esc delivery
  reuses the exact `intr_arm`/`intr_poll`/`intr_disarm` mechanism of the shipped 0.17.4 streaming interrupt (final
  end-to-end confirmation is a human Esc on a real terminal — a headless pty cannot inject a mid-turn keystroke, the
  same limitation the pre-existing streaming interrupt has).
- **Note (accepted edge):** while the tool phase is armed, a *type-ahead* answer to a t-ron confirm (typed before
  the prompt paints) is drained with the other mid-turn keystrokes and must be retyped at the prompt — consistent
  with intr's "mid-turn keystrokes don't leak into the composer" rule, and arguably safer (no blind pre-approval of
  a gated action). The normal wait-then-answer flow is unaffected.

## [0.34.0] - 2026-07-13

**Message actions — `/retry` (regenerate) + `/edit` (edit-last): rewind the last turn and re-run. Opens the 0.34.x arc.**

### Added
- **`/retry`** (alias **`/regenerate`**) — re-run your last message for a fresh reply. It rewinds the last turn
  (drops the prior reply and its user echo) and re-runs the **exact stored prompt** — which is already
  `@mention`-expanded, so it is deliberately **not** put through `mention_expand` again (that would double-inject
  the attached file blocks). On-brand for thoth's mid-session model switching: `/model` then `/retry` re-answers the
  same prompt with a different backing model.
- **`/edit <new text>`** — replace your last message with new text and re-run the turn. It rewinds the last turn,
  then runs the new text through the normal task path, so fresh `@mentions` in the edit expand as usual.
- Both are **history-safe, and non-destructive on failure**. Each refuses (with an honest note) **without
  rewinding** when there is nothing to act on (empty conversation) or when the hoosh seam is absent. And crucially,
  the rewind is **snapshotted** (the removed messages *and* the conversation title): after the re-run,
  `session_rewind_settle()` **commits** the rewind only if a fresh assistant reply actually landed for the turn;
  otherwise — a transport/HTTP error, an empty completion, or a stateless non-recording turn — it **restores** the
  prior exchange byte-for-byte, so a failed `/retry` never loses the previous reply *or* the user's prompt. New pure
  session helpers back this (`src/session.cyr`): `session_last_user_index`, `session_rewind_to_last_user` (returns
  the last user message's stable, never-freed content for the verbatim re-run), `session_history_last_is_reply_for`
  (length-independent, so it stays correct at the `SESS_HIST_MAX` eviction cap), `session_rewind_restore`, and
  `session_rewind_settle`. `cmd_task`'s turn core was factored into a shared `_task_dispatch(prompt)`
  (byte-identical to the previous inline flow) so `/retry` can re-run the stored prompt without re-echoing or
  re-expanding.
- **Scope**: TUI / line-REPL commands (like `/new`, `/switch`, `/search`) — the GUI composer runs `cmd_task`
  directly and does not route slash-commands through `dispatch` yet, so GUI affordances for these ride the 0.34.x
  GUI work (a follow-up captured in the roadmap). Unit-tested (`test_rewind` — the rewind/restore/commit paths + a
  title-restore-on-rollback case + the classification asserts; `cyrius test` green: 1389 core assertions), **adversarially
  reviewed** (a multi-lens find→verify pass caught two real history-loss hazards — a stateless-mode loss and a
  transport-failure loss — which the snapshot/restore design above fixes; the re-review confirmed the mechanism
  sound), and **live-verified** end-to-end against a real hoosh: a turn → `/retry` reproduces the reply → `/edit`
  replaces it, the conversation staying two messages throughout (no doubling); and a `/retry` against a **killed
  hoosh** (transport failure) **restores** the resumed exchange instead of losing it.

## [0.33.7] - 2026-07-13

**Cross-conversation `/search` — find text across every conversation. Closes the 0.33.x chat-management arc.**

### Added
- **`/search <text>`** (`src/commands.cyr`) — a case-insensitive substring search over every message of every
  conversation in the store, listing matches grouped by conversation (the `*` active marker + 1-based number +
  title, then each matching message's role + a context snippet with the match highlighted), with a footer count and
  a `/switch <n>` hint. Distinct from `/find` (the TUI in-buffer feed search) — `/search` spans the whole persisted
  store and works in any mode. Snippets flatten control bytes and cap context, and the result list caps at 60
  matches. Unit-tested (the case-insensitive finder + classification) and live-verified across a multi-conversation
  store (found/case-insensitive/no-match). **This closes the 0.33.x arc**: multi-conversation store → commands →
  persistence → richer message schema (model/citations/tool calls) → GUI sidebar → cross-conversation search.

## [0.33.6] - 2026-07-13

**GUI conversation sidebar — a left pane to see and switch conversations in the desktop window.**

### Added
- **A conversation sidebar in the desktop GUI** (`src/gui/gconv.cyr`) — a left pane over the `conv_*` store listing
  each conversation (title + a "N msg" subline), the active one marked with an accent bar and accent title. It is
  **keyboard-driven**: **Ctrl+K** toggles it (hidden by default, since the store is one conversation until `/new`);
  **Tab** now cycles focus composer → file-tree → conversations (skipping any hidden/empty pane); when the sidebar is
  focused, **↑/↓** move the selection and **Enter** switches to it (and snaps the feed to that conversation's newest
  message). Revealing preselects the active conversation. Mirrors the file-tree pane's structure, palette, and
  scroll math, so it inherits the amber theme and `/theme` toggle. The `gframe_build` body band now lays out an
  accumulating left band (conversation pane, then file-tree pane, then feed); with the sidebar hidden the layout is
  byte-identical to before. Headless-tested (width, scroll, render — titles + active marker, keyboard nav, full-frame
  layout) and confirmed by a rendered golden frame.

## [0.33.5] - 2026-07-13

**Per-message tool calls — a resumed conversation keeps its tool cards. Completes the richer persisted message schema.**

### Added
- **Each reply now carries the tool calls it produced** (`src/session.cyr`) — name, arg summary, gate kind
  (allow/deny), and ok/error — snapshotted from the roundlog onto the message and persisted so they survive a
  restart. The live capture (`roundlog_attach_calls_to_last`, `src/roundlog.cyr`) matches the turn's rounds to the
  just-appended reply; idempotent (clear + re-add), so the multiple assistant-append paths can't double-count. New
  accessors `session_history_tool_count(i)` / `session_history_tool_{name,args,kind,ok}(i, j)`.
- **Persisted as trailing `TOOL\t<len>\n<kind>\t<ok>\t<name>\t<args>\n` frames** in the `THOTH-SESSION-2` format —
  the same unified frame as `CONV`/`CITE`/records, dispatched by token, written right after the reply (and its CITE
  frames) so they re-attach to the correct message on load. name/args are stored pre-flattened of tabs/newlines, so
  the tab-delimited payload always splits unambiguously; a malformed frame is a safe no-op. `/save` now lists each
  reply's `_tools:_` (with `(denied)`/`(error)` markers). Unit-tested (round-trip beside the model + citations,
  idempotent re-attach) and live-verified both ways with the real binary. **With this the richer persisted message
  schema is complete: a resumed conversation carries role + text + model + cited sources + tool calls.**

## [0.33.4] - 2026-07-13

**Per-message citations — a resumed conversation keeps the sources each reply recalled.**

### Added
- **Each reply now carries the recalled-source titles it cited** (`src/session.cyr`), persisted so they survive a
  restart. The message struct gains a lazily-alloc'd citation set; the live capture (`citations_attach_to_last`,
  `src/memory.cyr`) snapshots the turn's recalled titles onto the just-appended reply — idempotent (clear + re-add),
  so the multiple assistant-append paths can't double-count. Only the title is stored (the path is captured but
  never surfaced). New accessors `session_history_citation_count(i)` / `session_history_citation_title(i, j)`.
- **Persisted as trailing `CITE\t<title_len>\n<title>\n` frames** in the `THOTH-SESSION-2` format — the same unified
  frame as `CONV`/records, dispatched by token, written right after the reply they belong to so they re-attach to
  the correct message on load. Titles are flattened (tab/newline → space) so a frame is always unambiguous, and an
  orphan `CITE` before any record is a safe no-op (never spawns a spurious conversation). `/save` now lists each
  reply's `_recalled sources:_`. Unit-tested (round-trip beside the model field, idempotent re-attach, the
  orphan-CITE guard) and live-verified both ways with the real binary.

## [0.33.3] - 2026-07-13

**Per-message model attribution — a resumed conversation remembers which model wrote each reply.**

### Added
- **Each assistant reply now carries the model that produced it** (`src/session.cyr`). The message struct grows a
  per-message model field, auto-captured from the active session model when a reply is appended, and — crucially —
  stored as its **own stable copy**, not an alias of the shared session model buffer (which a mid-session `/model`
  switch overwrites, and would otherwise retroactively rewrite every earlier reply's attribution). New accessor
  `session_history_model(i)`. On-brand for thoth's signature move: switch models mid-session and a resumed
  conversation still shows who said what.
- **The model is persisted** in the `THOTH-SESSION-2` format. A record extends cleanly to an optional field —
  `<role>\t<len>\t<model>\n<content>\n` when a model is present, the previous `<role>\t<len>\n<content>\n` when not —
  so it stays backward-readable (a modelless record parses exactly as before) and the model is written directly to
  the file, never through the fixed 64-byte header buffer. `/save` now annotates each reply's header with its model
  (`## assistant (claude-opus-4-8)`). Unit-tested (capture, stability across a switch, round-trip, the no-model case)
  and live-verified both ways with the real binary (a model-tagged resume surfaces through `/save`; a live save
  re-emits the model field).

## [0.33.2] - 2026-07-12

**Multi-conversation persistence — every conversation survives a restart, not just the active one.**

### Changed
- **`[session].file` now persists the whole store** (`src/session.cyr`). A new **`THOTH-SESSION-2`** on-disk format
  frames every conversation: a magic line carrying the active index, then per conversation a `CONV\t<title_len>\n
  <title>\n` header followed by that conversation's message records (the same `<role>\t<len>\n<content>\n` frame as
  before). On resume, the full store — titles, per-conversation messages, and the active conversation — is rebuilt;
  previously only the active conversation persisted (as `THOTH-SESSION-1`). **Old `THOTH-SESSION-1` files still load**
  (into the default conversation) — the reader dispatches on the magic line, so an existing session resumes unchanged.
- The parser is hardened against a corrupt/hostile file the same way the v1 reader is — every length is bounds-checked
  before any pointer arithmetic (a non-numeric, negative-overflowed, or over-large length stops the parse; a payload
  that does not fit is refused), so a bad file degrades to "load what parsed" and never an out-of-bounds read.
  Titles are copied out of the reused parse buffer (capped at 128 bytes). The resumed-count greeting now reports the
  total across all conversations.

### Fixed
- **Auto-title round-trip fidelity** (adversarial-review catch). A newline-leading first user message derived a blank
  `""` title, which persisted as a zero-length `CONV` header — indistinguishable from *untitled* on reload, so the
  conversation re-derived its title from a different surviving message. `_conv_autotitle` now returns *untitled*
  (`0`) for an empty first line (deferring the title to a later message) instead of committing a blank label, so a
  non-empty title always survives the round-trip exactly and a blank title never exists to be lost.

### Added
- Store helpers `conv_load_begin`/`conv_load_add` (rebuild the store from a file) and `session_total_messages`.
  Unit-tested with a real multi-conversation file round-trip (two conversations, an explicit title, an auto-title,
  message isolation, active-index restore, v1 back-compat) and live-verified end-to-end (resume restores both
  conversations with the `*` on the saved-active one; a live save rewrites a valid v2 file that re-resumes exactly,
  including an emptied conversation). Toolchain pin `6.4.58`→`6.4.62`.

## [0.33.1] - 2026-07-12

**Conversation commands — list, create, switch, rename, delete named conversations.**

### Added
- **`/conversations`** (alias `/convos`) — list conversations with a `*` active marker, title, and message count.
- **`/new [title]`** — start a new conversation (optionally titled) and make it active.
- **`/switch <n>`** — switch to conversation `n` (1-based, as listed).
- **`/rename <title>`** — rename the current conversation.
- **`/delete <n>`** — delete conversation `n` (never the last; the active index is fixed up).
- **Auto-title** — an untitled conversation takes its title from its first user message (first line, ≤48 chars).
  All over the 0.33.0 `conv_*` store (in-memory; multi-conversation *persistence* is 0.33.2 — only the active
  conversation persists today). New `conv_delete` (with active-index fixup) + `conv_dup_title`. Unit-tested
  (auto-title, delete + fixup, refuse-last, command classification) and live-verified end-to-end (no model needed).

## [0.33.0] - 2026-07-12

**Multi-conversation store — the structural foundation for named, switchable conversations (opens the 0.33.x arc).**

### Changed
- **Conversation store** (`src/session.cyr`). The single linear message thread is now the ACTIVE conversation of a
  keyed store: `_conv_store` holds conversation structs (id, title, created/updated timestamps, own message vec),
  `_conv_active` indexes the active one. Every history op (`session_history_len`/`_role`/`_content`/`_turn`/
  `_append`/`_pop_last`/`_clear`) routes through `_sess_hist_vec()` → the active conversation, so every consumer
  (agent, hoosh, `[session].file` persistence, the GUI feed) is unchanged and one conversation persists exactly as
  before. New `conv_*` API — `conv_count`/`conv_active`/`conv_new`/`conv_switch`/`conv_id`/`conv_title`/
  `conv_created`/`conv_updated`/`conv_set_title`/`conv_touch` — ready for the switching commands. `_conv_at` clamps
  its index so no accessor can hit `vec_get`'s abort-on-OOB (a crash-safe floor beneath the 0.33.1 commands). The
  store is unit-tested (message isolation across conversations, switch round-trip, reset). Switching **commands**
  (`/conversations`, `/new`, `/switch`, `/rename`, `/delete`, auto-title), a GUI **sidebar**, cross-conversation
  **search**, and multi-conversation **persistence** land next in 0.33.x; a resumed conversation still loses its
  ephemeral tool-card/citation rings (not yet persisted) — a richer persisted message schema rides that work.

## [0.32.6] - 2026-07-12

**Notebook mode — search your mneme knowledge base directly (`/notes`) — closing the 0.32.x memory arc.**

### Added
- **`/notes <query>`** — search the mneme vault on demand, the counterpart to per-turn recall (memory as a
  browsable destination, not just injected into a turn). A read via daimon's `mneme_search`
  (`memory_notebook_search`, `src/memory.cyr`, browse limit 10); needs the memory seam bound (daimon hosts
  `mneme_*`), else it degrades with an honest note. Displays mneme's formatted result verbatim — thoth consumes the
  domain, it does not re-rank (ADR-0012). Live-verified end-to-end (no model turn needed): a query surfaces the
  matching notes; a different phrasing semantically matches a different note. This completes the memory arc — write
  (`/remember`), recall-in-loop (semantic injection + citations + grounding + GUI strip), and now browse (`/notes`).

## [0.32.5] - 2026-07-12

**GUI memory surfacing — the recalled sources + grounding verdict now show in the desktop GUI feed.**

### Added
- **GUI memory strip.** The line/TUI recalled-sources + grounding lines are `ui_emit` and thus lost under the GUI
  turn's `OUT_NULL`, so this renders the same info in the feed from persisted state. A new **`memlog`** ring
  (`src/memlog.cyr`) records each answered turn's recalled source titles + grounding verdict (written from
  `grounding_emit`, which runs in every turn path); a new **`gmem`** feed element (`src/gui/gmem.cyr`) draws a
  two-row strip above each turn's reply — the recalled sources (`recalled: [1] Title  [2] Title`) and the colored
  grounding verdict (green/amber/red) — matched by the message's turn tag, exactly how the tool-call cards
  interleave (`gtool`). Bounded ring (last 16 turns); cleared by `/reset`. The ring is unit-tested
  (record/find/accessors/edge cases); `gmem` is a fixed-height element reusing the proven card helpers.

## [0.32.4] - 2026-07-12

**Grounding indicator — after a recall, is the reply actually grounded in the sources?**

### Added
- **Grounding indicator** (`src/memory.cyr`). When a turn recalled memory, thoth scans its OWN reply for `[N]`
  citations and compares them to the recalled source count — an honest, checkable signal (thoth parses its reply,
  never mneme's domain). A colored line follows the reply (line/TUI; GUI rides the feed work): **green** `grounded
  (X of M source(s) cited)` when valid citations are present; **amber** `unverified (M source(s) recalled, none
  cited)` when sources were available but uncited; **red** `ungrounded (cited a source beyond the M recalled)` when
  a citation points past the recalled sources (likely fabricated). Only a **tight `[N]` band** counts — `[1..M]`
  valid, `[M+1..M+3]` a likely fabrication, everything else (e.g. `arr[15]` in code) ignored — to avoid false
  alarms. Wired at both turn-completion sites (`hoosh_send` + `agent_turn`); silent when no recall happened. The
  verdict logic is unit-tested (all four states + the code-index false-positive case); the rendered line was
  verified against canned replies (green/amber/red all correct).

## [0.32.3] - 2026-07-12

**Citations — the sources behind a recall are captured, cited, and shown.**

### Added
- **Citations for mneme recall** (`src/memory.cyr`). The recalled context is injected into the MODEL's turn and
  never shown to the user, so citations close the loop: (1) the injected recall now instructs the model to **cite a
  used source inline as `[N]`** (mneme already numbers the hits); (2) thoth captures each recalled note's **title +
  path** — a light, DEFENSIVE parse of mneme's numbered result (`citations_capture`; if the format doesn't match,
  nothing is captured and recall still works); (3) a **"recalled N note(s) from mneme: [1] Title [2] Title"** line
  is shown when recall fires (line/TUI). Presentation only — retrieval/ranking stays mneme's (ADR-0012). GUI
  surfacing rides the feed work (the GUI turn runs under `OUT_NULL`). Live-verified end-to-end against a real mneme.

### Fixed
- A citations-parser crash caught during bring-up: thoth's `strstr` returns an **index** (`-1` when not found), not
  a pointer/0 — the first draft treated the return as a pointer and SIGSEGV'd on a real result (and, being a crash,
  slipped past the unit test as a non-`FAIL`). The parser now uses correct index arithmetic; the tests now exercise
  it (they genuinely run rather than crashing).

## [0.32.2] - 2026-07-12

**Semantic recall via mneme — a turn's memory context is now a live `mneme_search` keyed on the turn, when the seam is bound.**

### Added
- **Recall via mneme.** `memory_context(query)` (`src/memory.cyr`): when `[memory].enabled` and the memory seam
  is bound (daimon hosts `mneme_*`), recall is a per-turn `mneme_search(query, limit=5)` via `daimon_invoke`, whose
  hits are injected verbatim as the memory system message — the semantic upgrade over the static local reader.
  thoth stays a CONSUMER: it sends the turn's text as the query and injects mneme's result text opaquely (no
  ranking/parsing). On any failure (transport, tool error, empty result) it falls back to the local
  `.thoth/memory` reader. The turn query is threaded through the live sites (`agent_turn`/`hoosh_send` pass the
  prompt); **`/dry` passes `0`** so it stays network-free (it previews the local memory; the live turn resolves
  mneme recall at send). Live-verified end-to-end against a real mneme (a seeded note surfaced in the turn's
  request body, keyed on a matching query).

## [0.32.1] - 2026-07-12

**GUI pane toggles — hide the file-tree and status chrome so the conversation feed can take the whole window.**

### Added
- **GUI pane toggles.** Two control chords hide/show the desktop GUI's chrome: **Ctrl+B** toggles the file-tree
  pane, **Ctrl+S** the status strip. The conversation feed reclaims the freed space (`gframe_build` reads the
  visibility state for layout); focus never sticks on a hidden pane (hiding the focused tree returns focus to the
  composer, and Tab won't select a hidden tree); an unbound `Ctrl+<letter>` is swallowed, never typed into the
  composer. Keybindings are **provisional** — the cross-platform modifier chord may change — so the mapping lives
  in one place (`gkey`, `src/gui/ginput.cyr`). Headless-tested (state machine + focus handling + chord routing).

### Changed
- **Toolchain pin `6.4.57` → `6.4.58`** (latest; the 6.4.58 batch also finished out the Windows atomic-write
  path). Vendored `lib/` refreshed via `cyrius lib sync`.

## [0.32.0] - 2026-07-12

**The mneme memory seam — thoth consumes mneme (the AGNOS memory/RAG domain, now Cyrius-ported) through
daimon's MCP registry, never forking retrieval (ADR-0012) — plus crash-safe atomic file writes.**

### Added
- **mneme memory seam.** `SEAM_MEMORY` now binds **REMOTE** when daimon's registry advertises mneme's tools
  (a cached `mneme_*` probe, `src/daimon.cyr`: `daimon_mem_bound`/`daimon_mem_scan`/`daimon_mem_probe` — a PURE
  cache read for `seam_status`, primed for free off the existing agent tool-fetch, so `/dry` stays network-free).
  `/remember` and the `memory_write` tool route the fact to **`mneme_create_note`** via `daimon_invoke` when bound,
  and fall back to the local `.thoth/memory` flat file when not — a producer swap behind the existing
  `memory_append` choke point. `/state`'s memory row reflects the binding (`mneme` vs `local … (mneme not hosted by
  daimon)`). Live-verified both ways against a real daimon (degrade + bound via daimon's external tool registration).
  Recall-via-mneme (query-keyed semantic injection) is the next cut; recall stays the local reader here.

### Changed
- **Crash-safe atomic edit/create writes** (closes the ADR-0017 non-atomic residual, via **cyrius 6.4.57**).
  `edit`'s `_edit_do` swaps `file_write_all` → **`file_write_atomic`** (unique temp → loop-write → fsync → atomic
  rename; the original file is left intact on ANY failure — no more O_TRUNC truncation on a short write).
  `create_file`'s `_write_do` swaps the `file_exists`+`O_EXCL` open → **`file_create_exclusive`** (portable
  no-clobber; the per-target handling now lives in the stdlib).
- **Toolchain pin `6.4.51` → `6.4.57`**; vendored `lib/` refreshed via `cyrius lib sync` (pulls the stdlib
  atomic-write primitives + the 6.4.52–57 f32/allocator fixes).

## [0.31.5] - 2026-07-12

**A non-2xx daimon HTTP response is now recorded as a failed tool call** (the 0.30.18 loose end). The agentic
loop's tool executors read the tool result but **ignored the HTTP status** — so a non-2xx response (server error,
unknown tool, bad request) whose body happened to carry MCP text without an `isError` field was recorded as a
*successful* tool result (green `ok` on the card). Now both executors treat a non-2xx as a failure: `rl_ok=0`,
and the model sees daimon's error text if present, else a synthetic `(tool call failed: daimon returned HTTP
<status>)`. Hardened **symmetrically** across the serial (`daimon_invoke`) and parallel (`daimon_fetch_into` →
phase-3) paths.

### Fixed
- `daimon_invoke` (`src/daimon.cyr`) now checks `sandhi_http_status`; non-2xx → `_daimon_last_is_error=1` +
  daimon's error text or `_daimon_http_err(status)`. `daimon_fetch_into` gained a `status`-out param (stashed at
  the worker `ctx+56`, `PAR_CTX_SZ` 56→64); the parallel phase-3 reads it and mirrors the serial handling. Matches
  what `daimon_call` (`/call`) already did. Review residuals folded in: the synthetic-message buffer is `alloc(80)`
  (was a zero-headroom 64), and an *empty* error-body text falls through to the synthetic HTTP message.

### Verified
- 1502 assertions (`test_daimon` +2: `_daimon_http_err` formats the status). **Live** end-to-end: an unknown tool
  returns HTTP 400 → `daimon_invoke` now yields `is_error=1` + `(tool call failed: daimon returned HTTP 400)` →
  the loop records `rl_ok=0` (was a vague "no result" with an ambiguous status). Adversarially reviewed. Pin
  **6.4.51** (wrapper 6.4.56).

## [0.31.4] - 2026-07-12

**Cleaner `edit`/`create_file` arg on the diff card.** Now that the colored diff renders below an `edit`/
`create_file` call, the raw JSON args line (`{"path":"…","old_string":"…","new_string":"…"}`) above it was
redundant noise. The card now shows just the **clean path** in the blue "paths" colour for any call that has an
`editlog` entry (i.e. an edit/create) — `edit ok 12ms/40B src/x.cyr`, not the JSON. Other tools (`shell`, MCP)
keep their raw args (faint). Reuses the `editlog_find` lookup the diff already does (`editlog_path`), so no JSON
parsing at paint. Draw-only — the card height (and the feed measure/draw parity) is unchanged.

### Changed
- `src/gui/gtool.cyr` — `_gtool_card` hoists the per-call `editlog_find`; when matched it draws `editlog_path` in
  `ROLE_BLUE` instead of `roundlog_call_args`. `test_gui_toolcards_diff` +2 (the clean path is drawn blue; the raw
  JSON args are not).

### Verified
- 1500 assertions + main builds + PPM eyeballed (`edit ok 12ms/40B src/x.cyr` over `- OLD`/`+ NEW`). Pin
  **6.4.51** (wrapper 6.4.55).

### Notes
- Filed the atomic-write need as a cyrius issue (`docs/development/issues/2026-07-12-thoth-portable-atomic-file-write.md`
  in the cyrius repo): a portable `file_rename`/`file_write_atomic` + AGNOS `O_EXCL`, so `edit`/`create_file` (and
  `/write`) can be crash-safe. Remaining thoth follow-up: the `daimon_invoke` HTTP-status hardening (from 0.30.18).

## [0.31.3] - 2026-07-12

**`create_file` — the model can make NEW files.** The create half of the write capability, completing the edit
tool: **`create_file(path, content)`** ([ADR-0017](docs/adr/0017-model-edit-tool-jailed-gated-opt-in.md)) writes a
brand-new file. **CREATE-ONLY** — it **refuses if the file already exists** (no blind-clobber; modifying an
existing file stays `edit`'s surgical, diff-producing job). Same envelope as `edit`: opt-in `[edit].enabled`,
jailed cwd-only (`_project_jail_ok`), gated under the same `thoth_edit` verb, local + forced-serial. It feeds
`editlog` with `old=""`, so a new file renders on its tool-card as **all-green additions** for free.

### Added
- `src/edit.cyr` — `create_file_tool` + `_write_do` (create-to-disk) + `_write_summary`, sharing the `_edit_*`
  buffers/state + `editlog` recording with `edit`. `agent.cyr` advertises `create_file` (opt-in), forces it
  serial, and dispatches it. `edit`'s file-not-found message now points at `create_file`.

### Fixed (from the review, before first ship)
- The no-clobber guard used `file_exists` — but that's an `O_RDONLY` *readability* probe, so a
  writable-but-**unreadable** existing file (mode `0200`, e.g. a secret key) read as absent and would have been
  truncated by `file_write_all`'s `O_TRUNC`, violating the create-only contract. The create now opens with
  `O_WRONLY|O_CREAT|O_EXCL` — the kernel refuses if the path exists regardless of read permission (and refuses to
  follow a trailing symlink). The `file_exists` pre-check is kept for the friendly message and as the AGNOS guard
  (AGNOS has no exclusive-create bit, so `O_EXCL` degrades there).

### Verified
- 1498 assertions (`test_edit` +16: create-to-disk via `_write_do`, refuse-if-exists no-clobber, empty-file,
  parse + jail refusals, and a **write-only-file no-clobber regression** — `sys_chmod 0200` then confirm the file
  is refused + untouched). **Live** end-to-end: gated `create_file` → `+2 -0` all-add editlog → file on disk →
  a second create on the same path refused. Adversarially reviewed (safety/wiring → SHIP after the fix). Pin
  **6.4.51** (wrapper 6.4.55).

### Notes
- Create-only by design (no wholesale overwrite of existing files — that would be a clobber surface). Shares
  `edit`'s residuals (non-atomic write; symlink-inside-project followed for an *existing* external target).
  Remaining follow-ups: cleaner edit-arg display on the card; the `daimon_invoke` HTTP-status hardening; atomic
  writes (needs a stdlib `xrename`).

## [0.31.2] - 2026-07-12

**Colored diff cards in the GUI feed — the payoff of the whole tool-card + edit-tool arc.** When the model
`edit`s a file, its tool-call card now shows the change: the stored `editlog` diff renders below the `edit`
call's line — **deleted lines RED (`- …`), added lines GREEN (`+ …`)** — sourced from thoth's own edits. The
render half: `_gtool_card` (`src/gui/gtool.cyr`) looks up `editlog_find(turn, round, call)` for each call and, on
a match, draws the stored del/add lines (clipped to the card width; a faint `… more changed lines` /
`(diff too large to show)` note when truncated). Read-only over `editlog`'s accessors — no LCS recompute at paint.
The diff rows are folded into the card-height computation through a single `_gtool_call_diff_rows` helper used by
BOTH the measure and draw passes, so the feed's measure/draw parity (and its bottom-anchor) is preserved.

### Added
- `src/gui/gtool.cyr` — `_gtool_call_diff_rows` + `_gtool_draw_diff`; `_gtool_card` grows per-edit. `editlog.cyr`
  added to the LEAN `thoth_gui.tcyr`. `test_gui_toolcards_diff` (+5): measure/draw parity with the taller card,
  del=red / add=green line rendering, the diff grows the card height. A `/tmp/thoth_gui_diffcard.ppm` artifact.

### Verified
- 1482 assertions + main builds + PPM eyeballed (`edit ok … {"path":"src/x.cyr"}` with `- OLD` red / `+ NEW`
  green below it). Adversarially reviewed (parity/attribution). Pin **6.4.51** (wrapper 6.4.55).

### Notes
- Completes the colored-diffs arc (0.30.16 cards → 0.30.17 args → 0.30.18 isError → 0.30.19 per-turn → 0.31.0
  edit tool → 0.31.1 editlog → **0.31.2 diff card**). Remaining edit-tool follow-ups: create-new-file support; a
  cleaner edit-arg display on the call line; the `daimon_invoke` HTTP-status hardening.

## [0.31.1] - 2026-07-12

**`editlog` — record each `edit`'s diff, for the colored diff card (0.31.2).** The producer half of the
colored-diffs arc: `src/editlog.cyr` is a session ring of the model `edit` tool's recent changes, keyed by
`(turn, round, call)` to align with `roundlog`. On each applied edit it computes the line diff **once** (sit's
escape-free `compute_file_diff`) and stores the **changed lines** (del/add) — so the GUI card (0.31.2) can render
by walking stored lines and **never recompute the LCS on a repaint** (which would grow the bump heap every
frame). Bounded: last 16 edits, ≤48 changed lines each (≤200 B/line, control→space, trailing newline stripped),
all adds/dels counted even past the store cap; an edit over the LCS cap records path + counts with no hunk.

### Added
- `src/editlog.cyr` — `editlog_record` + `editlog_find`/`_path`/`_adds`/`_dels`/`_nlines`/`_truncated`/`_line_kind`/
  `_line_text` + `editlog_reset` (wired into `/reset`). `roundlog_cur_round()` (so the edit dispatch keys its
  entry without threading `round_no`). `edit.cyr` stashes the last edit's path + old/new (`edit_last_path`/`_old`/
  `_old_len`/`_new`/`_new_len`) for the dispatch to hand to `editlog_record` right after a successful edit.

### Verified
- 1477 assertions (`test_editlog` +27: single-line change / pure-delete / no-op / truncation-past-cap /
  ring-eviction / find-by-key, del+add kinds + newline-stripped text). **Live** integration: ran a real gated
  `edit` then recorded it — `editlog_find` returns the entry with `+1 -1` and the exact `-` / `+` lines
  (indentation preserved). Adversarially reviewed. Pin **6.4.51** (wrapper 6.4.55).

## [0.31.0] - 2026-07-12

**thoth can now WRITE code — a first-class model-invokable `edit` tool ([ADR-0017](docs/adr/0017-model-edit-tool-jailed-gated-opt-in.md)).**
The symmetric completion of the read tools (ADR-0015): the model could read the project but only change it by
shelling out to `sed`/`cat` (clumsy, unobservable). Now **`edit(path, old_string, new_string)`** does a surgical
replacement of the **unique** occurrence of `old_string` and applies it to disk. It is the foundation of the
"colored diffs in the feed" arc (0.31.1 records the diff; 0.31.2 renders it).

Safety — it degrades **closed** at every layer (writing model-controlled input is consequential):
- **Surgical + unique-match**: 0 matches → not-found, >1 → not-unique — **refused, never applied** (the model
  must give enough context to name one site; it cannot blind-clobber). Empty `old_string` refused; empty
  `new_string` = a deletion. Pure core `_edit_apply`, exhaustively unit-tested.
- **Opt-in** `[edit].enabled` (default **off**, like `[shell].enabled`) — advertised only when enabled;
  advertise-gate ⇔ dispatch-gate in lockstep (a hallucinated `edit` while off returns an honest not-enabled
  string, never forwarded to daimon).
- **Jailed** cwd-only via `_project_jail_ok` (relative only; no absolute/`~`/`..`) — deliberately **not**
  `_project_read_ok`, so a write can never follow the user's read-only `/allow` grants.
- **Gated** under a **distinct `thoth_edit`** t-ron verb (kept separate from `/write`'s `thoth_write` so a
  policy can allow the operator's `/write` yet deny model edits); an absent policy falls to the fail-closed
  confirm. Local + forced-serial (never the parallel/daimon path).

### Added
- `src/edit.cyr` — `edit_tool` + the pure `_edit_apply` core + `_edit_do` (apply-to-disk) + `edit_last_allowed`/
  `edit_last_ok`. `[edit].enabled` config (`config_edit_enabled`). `thoth_edit` reserved gate verb.
  [ADR-0017](docs/adr/0017-model-edit-tool-jailed-gated-opt-in.md).

### Verified
- 1450 assertions (`test_edit` +28: surgical match/unique/not-found/delete/bounds/no-OOB, real-file
  read-modify-write via `_edit_do`, parse + jail refusals, and a long-path summary-buffer regression). **Live**
  end-to-end: drove the full gated path against a real t-ron allow-policy — parse → jail → t-ron VK_ALLOW →
  surgical apply → `file_write_all` → file changed on disk (`+1 -1 lines`). Adversarially reviewed
  (safety/core/wiring → SHIP after two fixes, below). Pin **6.4.51** (wrapper 6.4.55).

### Fixed (from the review, before first ship)
- `_edit_puti` handed `fmt_int_buf` a mid-buffer destination with only 12 B of headroom, but `fmt_int_buf` writes
  a **fixed 24 B scratch window** — a ~1000 B relative path could overflow the summary buffer by up to 11 B. Now
  formats into a dedicated stack scratch, appended with the per-byte-bounded copy.
- The disk write now requires the **full** byte count (`wr != newlen` → honest failure, roundlog `err`) instead
  of only rejecting `wr < 0`, so a short write (disk-full) is never reported as a successful edit.

### Notes
- Edits **existing** files only (create is a deliberate follow-up). Residuals (honest, ADR-0017): the write is
  **non-atomic** — `O_TRUNC` empties the file before writing, so a short write leaves it truncated (a crash-safe
  temp-file+`rename` needs a portable `xrename` the stdlib lacks; a follow-up that would also harden `/write`); a
  symlink *inside* the project pointing outside is followed (no portable `O_NOFOLLOW`). The jail is a boundary,
  not a sandbox.

## [0.30.19] - 2026-07-12

**Tool-call cards now render PER-TURN — an earlier turn keeps its cards when you ask a follow-up.** 0.30.16–.18
carded only the CURRENT turn, so a turn's tool cards vanished the moment you sent the next message. Now each
turn's cards sit above ITS OWN reply, throughout the scrollback. Mechanism: each `session_history` message is
tagged with its turn (`session_turns()` at append time — the struct grew 16→24 B, `session_history_turn(i)`
accessor); the feed (`gfeed._gfeed_flow`) renders `gtool_build_turn(..., session_history_turn(i))` above EVERY
assistant message (was restricted to the last one). The turn tag is **in-memory only** — the `[session].file`
format is byte-unchanged (`_sess_write_file` serializes via the accessors), and a resumed message gets turn 0 (no
cards — honest, since its rounds belong to a prior session). Older turns whose rounds aged out of the 16-round
roundlog ring show no cards (also honest). Measure/draw parity preserved (per-assistant card height is stable
across both `_gfeed_flow` passes). No producer/spine change.

### Changed
- `session_history_append` tags each message with `session_turns()`; NEW `session_history_turn(i)`. `gtool.cyr`:
  NEW `gtool_build_turn(cmds,x,y,w,turn)` (+ a `turn<=0` early-out for resumed rows); `gtool_build` delegates with
  `session_turns()` (failed-turn notice). `gfeed._gfeed_flow` interleaves per assistant by turn tag.

### Fixed
- The GUI "didn't complete" detector (`gpresent`) used a net-history-growth check (`len <= _n0`) that FALSE-FIRED
  at the `SESS_HIST_MAX` (40) cap — once history is full, eviction pins the length, so every *successful* turn read
  as failed, surfacing a bogus red notice AND (with per-turn cards) a duplicate current-turn card. Replaced with
  `gturn_reply_landed()` (in `ginput.cyr`): true iff the last row is an assistant tagged the current turn —
  length-independent, so correct at the cap. Pre-existing (since 0.30.4) but amplified to a double-render by the
  per-turn loop, so fixed here.

### Added
- `test_gui_toolcards_perturn` (+6) and `test_gturn_reply_landed` (+4): per-message turn tags, per-turn roundlog
  filtering, an EARLIER turn's cards interleaved above its reply when a later (tool-less) turn is newest, and the
  cap-safe turn-success detection. A `/tmp/thoth_gui_cards_perturn.ppm` visual artifact. Pin **6.4.51** (wrapper
  drifted to 6.4.55; benign).

## [0.30.18] - 2026-07-12

**Tool-call status now honors the MCP `isError` flag — a failed tool no longer shows `ok`.** `daimon_invoke`
extracted a tool result's text but **discarded** its `isError` flag, so `roundlog`'s `ok` (→ the GUI card colour +
the `/audit`/telemetry lines) meant only "did the body parse," not "did the tool succeed." A tool that returned
`isError:true` **with** valid text (e.g. `web_search` with no backend, or a bad-args tool) was carded green `ok`.
Now: `daimon_invoke` captures `daimon_extract_is_error(body)` into a last-call slot (`daimon_invoke_is_error()`),
and the parallel executor reads `isError` off the raw body it already re-parses in phase 3 (main-thread — bayan
stays off the workers); a new pure `_agent_tool_ok(text_ok, is_error)` records success only when text parsed AND
`isError` is not set. `isError:false`/absent is unchanged (no regression for daimons that omit it). The error
text still reaches the model — only the recorded success FLAG changed. Thoth-side consumption fix, **no spine
change** (`daimon_extract_is_error` already existed; it just wasn't consulted on the invoke path).

### Fixed
- `daimon_invoke` now surfaces `isError` (was dropped); serial + parallel loop paths record the true tool-success
  verdict via `_agent_tool_ok`. `daimon_invoke_is_error()` last-call getter (serial-only → race-free).

### Verified
- 1412 assertions (`test_daimon` +5: the `_agent_tool_ok` truth table incl. the fixed `isError:true` + valid-text
  case) + main builds. **Live**: drove the real `daimon_invoke` against a running daimon — `web_search` (no
  SearXNG) and `libro_retention` (bad args) both return `isError:true` with text; `daimon_invoke_is_error()==1`
  and the recorded ok flips to `0` (err). Adversarially reviewed (wiring/concurrency/semantics → SHIP). Pin
  **6.4.51** (wrapper drifted to 6.4.55; benign).

### Notes
- Pre-existing + orthogonal (not changed here): `daimon_invoke` does not check HTTP status (unlike `daimon_call`),
  so a non-2xx body lacking `isError` can still record `ok` — a separate hardening item.

## [0.30.17] - 2026-07-12

**Tool-call cards + `/audit` now show each call's ARGUMENTS.** A bare `shell` on the card became `shell {"command":"git status"}` — you can see WHAT each tool did, not just that it ran. The `roundlog` producer
(`src/roundlog.cyr`) now snapshots a per-call arg summary alongside the name/verdict/telemetry it already kept:
a new `RL_ARG_CAP`-bounded (128 B), **sanitized** (control bytes → space, so a multi-line JSON arg can't break a
one-line card/row) copy of the raw `arguments`, captured at BOTH loop record sites (`agent.cyr` serial `ar` +
parallel `_par_args` slot). New `roundlog_call_args` accessor. Consumers: the GUI card (`src/gui/gtool.cyr`)
draws the args faint after the telemetry, **clipped** (`max_cp`) to the card's remaining width so a long arg
never bleeds past the border (draw-only — card height stays one line per call, so the feed measure/draw parity
is untouched); `roundlog_report()` (`/audit`) prints the args after the tool name. Thoth-side, **no spine
change** — the args were already in-process at the record site, just unpersisted.

### Changed
- `roundlog_add_call` gains an `args` param (all call sites + tests updated); `_rl_call_sz` grows by `RL_ARG_CAP`
  (name/kind/ok/ms/bytes offsets unchanged). `_rl_copy_args` sanitizes + truncates.

### Added
- `roundlog_call_args` accessor; args rendered on the GUI card + in `/audit`. Tests: `test_roundlog` +3 (args
  copied / control-byte sanitized / null→empty), `test_gui_toolcards` +1 (args drawn on the card). Pin
  **6.4.51** (wrapper drifted to 6.4.55; benign).

## [0.30.16] - 2026-07-11

**T3 GUI — tool-call cards in the feed.** The GUI now SHOWS which tools thoth ran to produce an answer, as
bordered cards in the conversation feed. In the GUI the live `tool-call:`/`result:` lines the TUI prints are
suppressed (the present loop wraps the turn in `OUT_NULL`), so tool activity was previously invisible on the
desktop; these cards fill that gap. NEW `src/gui/gtool.cyr` — a PURE, headless-testable view-builder that reads
the EXISTING `roundlog` producer (`src/roundlog.cyr`, the session ring `/audit` already renders) and emits
draw-IR cards: per round a bordered box with a left accent bar, a `tool round N` header, and one line per call
— the tool **name** (accent) + a status word (**ok** green / **err**·**deny**·**noname** red, via the shared
`_ui_rgb` palette) + `<ms>ms/<bytes>B` telemetry (faint). `gfeed`'s `_gfeed_flow` interleaves the block just
above the CURRENT turn's assistant reply (and above the failure notice for a failed turn). Like the feed,
`gtool_build` runs measure-only under `cmds==0` and returns the exact drawn height, so the bottom-anchor
pre-measure stays correct. This is a RENDERING cut over data thoth already holds — **no producer, session, or
spine change**.

### Added
- `src/gui/gtool.cyr` — `gtool_build`/`gtool_has_current` + `_gtool_card`/`_gtool_status_word`/`_gtool_status_color`.
- `roundlog.cyr` + `gtool.cyr` added to the LEAN `thoth_gui.tcyr`. `test_gui_toolcards` (+9): parity, per-round
  borders, status colors, current-turn filtering, feed interleave; a `/tmp/thoth_gui_cards.ppm` visual artifact.

### Notes
- **Scope**: current-turn cards only (rounds where `turn_no == session_turns()`), so placement needs no
  per-message turn tag; older turns show no cards (roundlog itself retains only the last 16 rounds). Per-turn
  interleave, tool **args** on the card, and colored **diffs** are follow-ups — the latter two need data
  `roundlog` does not keep (args/result text are in-process at the record site but unpersisted), and thoth
  exposes no file-edit tool, so a diff has no first-class source today. Pin **6.4.51**.

## [0.30.15] - 2026-07-11

**T3 GUI — composer history recall (Up/Down).** The GUI composer now recalls previous submissions with the
arrow keys, over the SAME `inhist` ring the TUI/REPL use (`src/inhist.cyr`) — so it shares the ring (and its
optional `[history].file`). Mirrors `_tui_recall_key`: **Up** stashes the live draft on the first step then
walks OLDER, **Down** walks NEWER and restores the draft past the newest. NEW in `src/gui/ginput.cyr`:
`gcomp_set(ptr,len)` (replace the composer content) + `ghist_up`/`ghist_down`/`ghist_record` + a draft stash;
`gkey` maps composer-focused Up(103)/Down(108) to recall (tree-focused Up/Down still navigate the tree) and
`ghist_record`s each submission (`inhist_push` + `inhist_nav_reset`). `gui_run` calls `inhist_init()`. Added
`src/inhist.cyr` to the LEAN `thoth_gui.tcyr`. 1391 assertions (+10 `test_gui_history`: submit records, Up/Down
walk newest↔oldest, Down past newest restores the (empty) draft, a typed draft is stashed + restored around
recall, and a tree-focused Up still moves the tree). PURE + unit-tested; the present loop is main-only.

### Added
- `gcomp_set` + `ghist_up`/`ghist_down`/`ghist_record` (+ draft stash) in `src/gui/ginput.cyr`; `gui_run`
  `inhist_init()`. `test_gui_history` (+10).

### Notes
- In-session recall only this cut; wiring the GUI's `inhist` to `[history].file` (cross-session persistence,
  like the REPL/TUI) is a small follow-up. Pin **6.4.51**.

## [0.30.14] - 2026-07-11

**T3 GUI — conversation-feed scrollback.** The feed bottom-anchors to the newest message (0.30.3), so after a
long chat older messages clip off the top. Now **PgUp/PgDn** page through them and **End** jumps back to the
latest. NEW `gscroll_*` state (`src/gui/ginput.cyr`, before `gfeed.cyr` in the include order so `gkey` drives it
and `gfeed_build` reads it): `_gscroll` = px scrolled UP from the bottom (0 = newest visible); `gscroll_page`
pages by ~the feed height; `gfeed_build` sets the view height + clamps the offset to the overflow each frame and
shifts the flow up by it. `gkey` maps PageUp(104)/PageDown(109)/End(107); a submitted turn **resets** the scroll
so the reply is always seen, and the empty greeting resets it too. When scrolled off the bottom, a faint
`-- more below (End) --` hint renders at the feed's bottom edge. 1381 assertions (+8 `test_gui_scroll` in the
LEAN `thoth_gui.tcyr`: scrolling up shifts the flow down, the offset clamps at the top, PgUp/End wiring, and the
submit-resets-scroll behaviour) + a golden PPM of the scrolled state — visually confirmed. PURE + unit-tested;
the present-loop dirty-repaint on a scroll key is main-only.

### Added
- `gscroll`/`gscroll_reset`/`gscroll_by`/`gscroll_page`/`gscroll_view_h_set`/`gscroll_clamp`
  (`src/gui/ginput.cyr`); `gkey` handles PageUp/PageDown/End and resets on submit; `gfeed_build` applies the
  offset + draws the "more below" hint. `test_gui_scroll` (+8). Pin **6.4.51**.

## [0.30.13] - 2026-07-11

**T3 GUI — tree Enter on a file drops an `@mention` into the composer.** Completes the file-tree keyboard nav
(0.30.10): pressing **Enter** on a file in the focused tree now inserts `@<repo-relative-path> ` into the
composer and hands focus back — so you navigate to a file and reference it in your message, riding the 0.21.0
`@mention` machinery (`cmd_task` expands `@path` to that file's content). NEW `gtree_mention(li)`
(`src/gui/ginput.cyr`): builds the path exactly as the git-badge lookup does (absolute `ftree_path` minus the
`ftree_cwd()` prefix) and appends `@` + relpath + a space through the composer buffer. Enter on a DIRECTORY still
toggles expand/collapse (unchanged). 1373 assertions (+4 `test_gui_nav` in the LEAN `thoth_gui.tcyr`: a file's
Enter yields `@src/main.cyr ` + composer focus; a dir's Enter still collapses and inserts nothing). PURE +
unit-tested; the mention expansion itself is already covered (`test_mention`) and live-verified.

### Added
- `gtree_mention(li)` (`src/gui/ginput.cyr`); `gtree_key`'s Enter branch handles files (mention) vs dirs
  (toggle). Pin **6.4.51**.

## [0.30.12] - 2026-07-11

**T3 GUI — fix the 0.30.11 owl-eye throb (glitchy surface + invisible pulse).** Live testing surfaced two bugs
in the throb, both fixed:

- **Surface glitch (the serious one)** — the top of the window flickered with bg-coloured overdraw. Root cause:
  the present shell uses a SINGLE `wl_shm` buffer with `buf_busy`/`frame_done` throttle flags, but the 0.30.11
  throb loop presented **unconditionally every tick** — drawing into the buffer while the compositor was still
  scanning out the previous frame (a buffer-reuse race). The sparse event-driven repaints rarely hit it;
  continuous throb hit it constantly. FIX: NEW `gwl_win_ready()` (`src/gui/gwindow.cyr`) = `frame_done == 1 &&
  buf_busy == 0`; the present loop (`src/gui/gpresent.cyr`) now gates EVERY present on it — a redraw is marked
  `_gui_pending` and flushed only once the compositor has released the buffer + acked the frame callback (those
  events arrive on the wl fd and are consumed by `gwl_win_poll_events`). `poll(2)` is only read when readable.
- **Invisible pulse** — the eye read as a colourless blink, not a colour throb. Root cause: the pulse blended
  toward the BACKGROUND, so the dim phase was ~invisible. FIX (`src/gui/gfeed.cyr` `geye_color`): the triangle
  wave now glows the base colour toward WHITE (peak ~50%), so the eye stays visibly amber (or red, when hoosh is
  down) at every phase — a throb, not a blink. Smoother 12-step wave (was 8); ~120 ms throb tick.

1369 assertions (+1 `test_gui_eye`: the peak glow is never the background colour). The throb colour is
PURE/unit-tested; the frame-throttled present loop is main-only (compositor-gated — verify live).

### Added
- `gwl_win_ready(win)` (`src/gui/gwindow.cyr`) — safe-to-present gate (buffer released + frame acked).

### Changed
- `src/gui/gpresent.cyr` — the present loop gates every redraw on `gwl_win_ready` (`_gui_pending` flag), fixing
  the scanout race; the turn's working-frame present is likewise gated.
- `src/gui/gfeed.cyr` — `geye_color` glows toward white (always visible); `GEYE_STEPS` 8 → 12. Pin **6.4.51**.

## [0.30.11] - 2026-07-11

**T3 GUI — the signature `{(o>` owl prompt + a throbbing owl-eye status indicator.** Two GUI-composer touches:

- **Restored the `{(o>` owl prompt** (`src/gui/gfeed.cyr`): the composer prompt and every user turn in the feed
  now use `{(o>` — the brand glyph the TUI + REPL use — replacing the plain `>` the GUI had carried since
  0.30.1. Text offsets widened to clear the 4-glyph prompt.
- **The owl's eye (`o`) throbs as a live status indicator** ("the head as indicator"): its BASE colour reflects
  hoosh health (red when the gateway is DOWN via `hoosh_health()`, else the amber accent), and it pulses (a
  triangle brightness wave) so the window feels alive at rest. The eye is drawn as its OWN draw-command
  (`_geye_cell`, recorded by `gframe_build`); the present loop now polls with a ~300ms throb tick, advances a
  colour phase, and rewrites **only** that one cell's colour before re-rasterising. **Leak-free animation**: the
  frame command list is CACHED (`_gui_cmds`, rebuilt only when the view changes — keystroke/resize/turn), so the
  idle throb costs zero per-frame allocation (only real interactions rebuild, exactly as before). `poll(2)`
  services compositor events only when the wl fd is readable; on the timeout it just throbs.

1368 assertions (+8 `test_gui_eye` in the LEAN `thoth_gui.tcyr`: the pulse is distinct across phase + symmetric,
`gframe_build` records the eye cell as a mutable `o` TEXT command, and the base colour tracks hoosh up/down) +
the frame golden PPMs render the split `{(o>` unchanged. The throb colour math + eye-cell recording are PURE +
unit-tested; the timed present loop is main-only (compositor-gated — verify the animation live on Wayland).

### Added
- `src/gui/gfeed.cyr` — the throb: `geye_color`/`geye_color_now`/`geye_phase_advance`/`geye_cell` + `_geye_blend`
  (packed-XRGB channel blend) + `_geye_base` (hoosh-health colour). The composer prompt splits `{(o>` into
  `{(` + `o`(eye) + `>` so the eye has its own recolourable cell.
- `test_gui_eye` (+8) in `tests/cases/gui.cyr`.

### Changed
- `src/gui/gpresent.cyr` — the present loop caches the frame command list (`_gui_cmds` + `_gui_dirty`) and polls
  with a 300ms throb tick, recolouring the eye each frame; events set `_gui_dirty`. Pin **6.4.51**.

## [0.30.10] - 2026-07-11

**T3 GUI — file-tree keyboard navigation.** The GUI's file-tree pane (0.30.5) was a static view; now it's
interactive, with focus like the TUI. NEW in `src/gui/ginput.cyr`: a focus state (`gfocus`/`gfocus_set`,
COMPOSER/TREE), `gtree_key` (evdev ↑103/↓108 move · →106 expand · ←105 collapse · Enter toggles the selected
dir, over the `ftree_*` model), and `gkey` — the focus-aware top-level key dispatch that replaces `gcomp_key`
as the present loop's entry: **Tab** toggles composer↔tree (only to a populated tree), **Esc** quits from any
focus, a printable key while tree-focused returns to the composer and types it, else composer keys go to
`gcomp_key`. `gpresent.cyr` feeds keys through `gkey`. Focus is visible: the tree's selected row gets a bright
full-row highlight + accent bar when the tree is focused (dim bar otherwise), and the composer's `>` prompt +
caret show bright only when the composer is focused. 1360 assertions (+17 `test_gui_nav` in the LEAN
`thoth_gui.tcyr`: Tab toggle, arrow move/clamp, Enter/→/← expand-collapse, printable→composer, Esc quit,
Enter→submit, empty-tree guard) + a golden PPM of the tree-focused frame (bright selection, dimmed composer) —
visually confirmed. The nav logic is PURE + unit-tested; the present-loop wiring is main-only (compositor-gated,
verify live on a Wayland compositor).

### Added
- `src/gui/ginput.cyr` — `gfocus`/`gfocus_set` + `gtree_key` + `gkey` (focus-aware dispatch).
- Focus-aware rendering: `src/gui/gtree.cyr` (`_gtree_selbg` + focused selection highlight), `src/gui/gfeed.cyr`
  (`gframe_build` shows the composer caret/bright prompt only when composer-focused; hint mentions Tab).
- `test_gui_nav` (+17) in `tests/cases/gui.cyr`, wired into `tests/thoth_gui.tcyr`.

### Changed
- `src/gui/gpresent.cyr` `_gpresent_drain_keys` dispatches through `gkey` (was `gcomp_key`).

### Notes
- Enter on a FILE is a no-op this cut (dirs toggle); a file → `@path`-into-composer is a natural follow-up. Pin
  **6.4.51**.

## [0.30.9] - 2026-07-11

**Curated per-domain test binaries** (enabled by the 0.30.8 decoupling). The single `tests/thoth.tcyr` (one
binary of the whole codebase) is replaced by independent, curated `tests/*.tcyr`, each including ONLY its
domain's transitive `src` deps — so a domain can be run fast in isolation (`cyrius test tests/thoth_gui.tcyr`):

- **`tests/thoth_gui.tcyr`** — LEAN (103): the T3 draw pipeline + view-builders + surface. Includes
  `surface → hoosh → gate → t-ron` + `intr` + the GUI modules; **NO `tui`/`mdhl`/`feed`/`commands`/`vyakarana`**.
- **`tests/thoth_render.tcyr`** — LEAN (107): diff/highlight/mdhl. Includes `vyakarana` + `diff`/`mdhl` +
  `feed`/`fsearch`/`git`; no `tui`/`commands`/`agent`/`gui`.
- **`tests/thoth_core.tcyr`** — FULL (1133): the commands/tui-coupled integration tests (core + agent + tui).
  These stay full-include because the hub (`tui → dispatch`, `agent → spin_label`, `shell → _params_one`)
  couples them to the whole codebase.

Test helpers were sorted to match: shared byte-buffer utilities → NEW `tests/cases/testutil.cyr` (dep-free);
domain-specific helpers moved into their case file; `test_memory` (uses `classify_input`) moved to `core`.
**1343 assertions** across the 3 binaries (was 1341 in one; +2 = `test_surface`'s config-conditional asserts
now run in isolation — more coverage, not a regression). `cyrius test` runs all three.

### Changed
- `tests/thoth.tcyr` (driver) + `tests/cases/helpers.cyr` removed; replaced by `tests/thoth_{gui,render,core}.tcyr`
  + `tests/cases/testutil.cyr`. `src/test.cyr` header updated to point new tests at the right binary.

### Notes
- Only `gui` and `render` are cleanly lean; `agent` is *nearly* lean but for two residual layering violations
  the decoupling didn't cover (`agent → spin_label_*` in tui, `shell → _params_one` in commands) — decoupling
  those (and the `commands`/`tui` hub) would let the integration bucket split further; a future arc. No `src`
  change this cut. Pin **6.4.51**.

## [0.30.8] - 2026-07-11

**Decouple the lower layers from the TUI (dependency inversion).** thoth grew out of one file and had never
been layered; three lower modules reached UP into presentation, which coupled *every* GUI/TUI test to the whole
codebase (cyrius refuses to emit with reachable-undefined). This refactor breaks all four couplings so
`util`/`gate`/`hoosh` no longer name the TUI:

- **`intr_*` extracted to `src/intr.cyr`** (substrate). The turn-interrupt handling (Esc aborts a stream) is
  signal/termios substrate, not presentation — MOVED verbatim out of `tui.cyr`, included after `ui`, before
  `hoosh`/`agent`/`tui`. `hoosh`/`agent` now poll it *downward*; no call-site changes.
- **`util → feed` becomes a registered ring sink.** `util`'s `OUT_RING` branch routed straight into
  `feed_write`; now it calls `_ring_emit` → a `_ring_sink` fnptr the renderer registers with `&feed_write` once
  at startup. `util` (substrate) no longer names the feed.
- **`gate → tui_confirm` becomes confirm-bracket hooks.** The auth confirm's live-screen bracket is pure
  presentation; `gate` calls registered `_confirm_begin_fn/_end_fn` (the TUI registers `&tui_confirm_begin/end`),
  unregistered → skipped.
- **`hoosh → mdhl/feed_stream` becomes a reply-render sink.** The streaming/blocking reply render routed through
  `mdhl_*` + `feed_stream_tick` directly; now through a `reply_sink_*` the driver registers for all tiers
  (`&mdhl_reply/_reset/_feed/_finish` + `&feed_stream_tick`), with a **raw-emit fallback** so a turn's reply is
  never dropped if unregistered.

Cyrius fnptrs (`&fn` + `fncall0/fncall2`; `fnptr` was already in `[deps].stdlib`). **Verified**: 1341 unit
assertions (unchanged); build green; **live** — a real hoosh turn renders correctly for `stream=false` and
`stream=true` (plain + fenced), the rich-TUI feed renders a reply, and the gate confirm prompt renders live in
the rich TUI with the tool running on `y`; **floor byte-identical** (piped one-shot unchanged). Reviewed via a
4-lens find→verify workflow — **0 findings**. **Payoff proven**: a curated lean GUI test (`surface → hoosh →
gate → t-ron` + `intr` + the GUI modules, *no* `tui`/`mdhl`/`feed`/`commands`/`vyakarana`/…) now compiles +
passes (103 assertions) — the coupling that forced the one-binary test split (0.30.7) is gone.

### Added
- **`src/intr.cyr`** — turn-interrupt substrate (extracted from `tui.cyr`).
- Registered sinks: `out_ring_sink_set` (`util`), `confirm_hooks_set` (`gate`), `reply_sink_set` (`hoosh`);
  wired once in `main()` (and `out_ring_sink_set` in the test driver).

### Changed
- `src/util.cyr` (`emit`/`emit_n`/`oprintln`/`ofmt_int` route `OUT_RING` through `_ring_emit`), `src/gate.cyr`
  (confirm bracket via hooks), `src/hoosh.cyr` (reply render/stream via the sink), `src/tui.cyr` (intr block
  removed; `tui_confirm_*` still defined + now registered), `src/main.cyr` (3 registrations).

### Notes
- The one-binary test structure (0.30.7) is retained for now — this refactor merely makes curated per-domain
  test files *possible*. Pin **6.4.51** (wrapper auto-drifted to 6.4.52; benign).

## [0.30.7] - 2026-07-11

**Test suite split into topical case files.** `tests/thoth.tcyr` had grown to ~4,095 lines in one file. It is
now a thin DRIVER (the src-module include block + `include "tests/cases/*.cyr"` + `main()`), with the ~72 test
functions moved into topical files under **`tests/cases/`**: `core.cyr` (1,403 — session/config/hoosh/persona/
cost/history/oneshot/logging), `tui.cyr` (1,184 — composer/feed/soft-wrap/search/tab-complete/spinner/tree/
picker/theme), `agent.cyr` (572 — the agentic tool spine), `render.cyr` (361 — diff/highlight/mdhl), `gui.cyr`
(347 — the T3 draw pipeline + surface), and `helpers.cyr` (the 9 shared test helpers, included first). **A PURE
MECHANICAL refactor** — `main()` is verbatim (same 72 calls in the same order), every definition is still
present via the includes, so it stays ONE compiled binary and is behavior-identical: **1341 assertions, 0
failed** (unchanged). Kept as one binary (not independent per-domain `.tcyr`) deliberately: `hoosh`/`gate`
reach into the TUI (`surface → hoosh → gate → tui`), so a per-file split can't drop those modules — splitting
the SOURCE gives readable files without fighting that coupling.

### Changed
- **`tests/thoth.tcyr`** is now the driver (~141 lines); test bodies live in `tests/cases/{helpers,core,render,
  tui,agent,gui}.cyr`. Largest file is 1,403 lines (was 4,095).
- `src/test.cyr` header updated to point new tests at `tests/cases/*.cyr` + `main()`.

### Notes
- Curated *lean* per-domain test binaries were investigated and rejected: cyrius refuses to emit with
  reachable-undefined functions, and `surface → hoosh → gate → tui_confirm_*` / `hoosh → intr_*/mdhl_*/
  memory_context` couple every GUI/TUI test to the whole codebase. A lean split would need a product refactor
  (extract `intr_*`/`tui_confirm_*` from `tui.cyr`; decouple hoosh's display calls) — its own future arc.
- Pin **6.4.51** (wrapper auto-drifted to 6.4.52; benign).

## [0.30.6] - 2026-07-11

**Toolchain refresh (cyrius 6.4.49 → 6.4.51) + the full file-tree tests the output cap had forced lean.**
cyrius **6.4.51** resolves thoth's filed output-cap issue: the emitted-binary `output_buf` grew from a fixed
**16 MiB to 1 GiB on Linux** (macOS/Windows follow in .52). thoth's test program `tests/thoth.tcyr` is one
translation unit that includes the whole driver + every vendored spine dep + the full assertion suite, so it
had hit the 16 MiB cap at 0.30.5 (overflowing by ~3,832 bytes when the file-tree pane + tests landed) — which
forced the `gtree` test to be kept lean. With the cap raised, this cut **restores the full coverage**: the
directory/file/header color scan, the empty/bare/root `_gtree_basename` cases, the full `_gtree_scroll_first`
clamp, a golden PPM of the tree pane, and a real-repo render smoke exercising the git-badge path
(`_gtree_gitkind`) on live files. No product-code change — `src/gui/gtree.cyr` is unchanged from its 0.30.5
review. 1341 assertions (+9). Floor verified byte-identical on the new toolchain (piped one-shot, `/seams`,
`--version`).

### Changed
- **Toolchain: cyrius 6.4.49 → 6.4.51** (`cyrius lib sync` moved 7 stdlib files — the `alloc*` variants,
  `sakshi`, `sandhi`, `syscalls`). Vendored dists unchanged (already current: avatara 2.8.0 / sit 1.3.4 /
  sankoch 2.5.1 / libro 2.7.10 / bote 3.1.1 / t-ron 2.1.7 / vyakarana 2.2.3 / darshana 0.9.0).
- `test_gui` — the `gtree` tests restored to full fidelity (the command-scan color checks + the golden PPM +
  a real-repo render smoke), reversing the 0.30.5 lean stopgap.

### Notes
- The 16 MiB → 1 GiB raise is **Linux-only** in 6.4.51 (thoth's build/test target); macOS/Windows keep the
  fixed 16 MiB region until cyrius 6.4.52's large-alloc path. Resolves
  `~/Repos/cyrius/docs/development/issues/2026-07-11-output-buf-16mib-cap-blocks-large-test-binaries.md`.
- With the cap no longer binding, a separate lean GUI test binary is **no longer needed** — the GUI test
  suite can grow in the shared binary again.

## [0.30.5] - 2026-07-11

**T3 GUI — the file-tree pane.** The desktop window gains the mockup's (Thoth.dc.html) left column: a file-tree
pane over ftree.cyr's flattened tree model — the SAME model the TUI pane reads. NEW **`src/gui/gtree.cyr`**, a
view-builder like `gstatus`/`gfeed`: it reads producers (`ftree_*` + `git_status_of`) and lowers the tree into
draw-commands — a project-name header, then one row per visible node with a depth indent, a `v`/`>` expand
marker, the name (directory = `ROLE_BLUE`, file = `ROLE_MUTED`, exactly as `tui_draw_tree` paints them), and a
git badge (`M`/`A`/`D`, files only, via the 0.22.4 `ftree_path` → strip-cwd → `git_status_of` path). The pane is
**responsive**: `gframe_build` reserves a 230px left column and shrinks the feed when the window is wide enough
(`gtree_w`), and hides the tree entirely on a narrow window (< 640px), giving the feed the whole body exactly as
before — so the status strip and composer still span full width. `gui_run` calls `ftree_load()` + `git_probe()`
at startup so the pane is populated and its badges (and the status strip's git field) have data. STATIC render
this cut (keyboard nav — focus / ↑↓ / expand-collapse — is the follow-up, mirroring feed render 0.30.1 → feed
interactive 0.30.2). 1331 assertions (+8). Reviewed via a 3-lens find→verify workflow.

### Added
- **`src/gui/gtree.cyr`** — `gtree_build` (the pane), `gtree_w` (responsive width), `_gtree_row`,
  `_gtree_gitkind` (mirrors `_tui_tree_row_gitkind`), `_gtree_basename`, `_gtree_scroll_first`, `_gtree_bg`.
- **`test_gui`** +8 — `gtree_w` thresholds, `_gtree_basename`, `_gtree_scroll_first` clamp, a synthetic-tree
  render, and a directory row's `ROLE_BLUE` color. The frame golden PPMs now include the populated tree pane
  (with a live `M` badge on the modified `main.cyr`).

### Changed
- `gframe_build` (`src/gui/gfeed.cyr`) lays out the body as `[tree pane | feed]` (tree hidden on a narrow
  window; the feed is byte-identical to before when the tree is hidden).
- `gui_run` (`src/gui/gpresent.cyr`) loads the file tree + probes git at startup.
- Include order: `src/gui/gtree.cyr` before `gfeed.cyr` (`gframe_build` calls `gtree_build`).

### Notes
- The test binary is at the **16 MiB output cap** (the same cap that keeps `gwindow`/`gpresent` main-only), so
  the gtree test is kept lean; `gtree_build`'s full render is also exercised in the frame golden PPMs. A
  dedicated GUI test binary (a separate lean `.tcyr` with only the GUI's transitive deps) is the next infra step
  before further GUI tests.

## [0.30.4] - 2026-07-11

**T3 GUI — turn feedback: a working indicator, and an honest notice when a turn doesn't complete.** The GUI ran
a turn SYNCHRONOUSLY (`cmd_task` under `OUT_NULL`) with no on-screen feedback — the window froze on the old
frame for the turn's duration, then the reply appeared. Now, on Enter, the present loop paints ONE "working"
frame BEFORE the blocking turn: the just-submitted message is echoed as a provisional bubble and a "thoth is
working…" indicator shows, both folded into the bottom-anchored feed so they stay visible. It is NOT an
animated spinner — the turn blocks the event loop and this substrate has no threads, so it is a single honest
pending frame, not a promise of animation. AND — because the window renders only `session_history` and a failed
turn pops the user message (unreachable hoosh, transport/HTTP error, empty completion), the message would
otherwise vanish silently; so a turn that appends no assistant reply now raises a transient RED "the turn did
not complete — is hoosh reachable? try /reprobe" notice in the feed instead of swallowing the message. The
notice is a transient flag, NOT a `session_history` entry, so it never pollutes the model's context; a new
submit clears it. 1323 assertions (+13). Reviewed via a 3-lens find→verify workflow — which is what surfaced
the silent-failure gap (CONFIRMED); addressed here.

### Added
- **`gturn_*` pending-turn state** (`src/gui/ginput.cyr`): `gturn_begin(text)` (COPIES the submission — the
  composer is reset before the turn runs), `gturn_end`, `gturn_active`, `gturn_text`, plus `gturn_fail` /
  `gturn_failed` for the transient failure notice.
- **Working state in the feed** (`src/gui/gfeed.cyr` `_gfeed_flow`): when a turn is active, a provisional user
  bubble (the echoed submission) + a "thoth is working…" indicator, measured into the bottom-anchored flow so
  they stay visible; when the last turn failed, a red "didn't complete" notice.
- **`test_gui`** +13 — the pending state (active/text/copy), measure-draw parity WITH the pending block,
  greeting-vs-working routing, the failure flag + notice render + its parity + a new-submit clear, and working /
  failed golden PPMs.

### Changed
- `src/gui/gpresent.cyr` Enter handler: `gturn_begin` + `gcomp_reset` + a pre-turn working-frame paint, then
  the turn, then a net-history check (`len <= n0` or last role ≠ assistant → `gturn_fail`) and `gturn_end`.
- `gfeed_build` shows the greeting only when idle (no history AND no active turn AND no failure notice).

## [0.30.3] - 2026-07-11

**T3 GUI — the feed follows the conversation (bottom-anchored auto-scroll).** The GUI feed drew top-down from
the region top and clipped anything past the bottom, so after ~3–4 turns the NEWEST reply scrolled off-screen
and was invisible. Now the feed measures its total height and, when it overflows the region, anchors the flow
to the BOTTOM — the newest message sits flush above the composer and older messages clip off the top (the
mockup's auto-scroll-to-bottom behavior). A short conversation still top-anchors (natural reading order).
`gfeed_build` runs a MEASURE-only pass (`_gfeed_flow` with `cmds == 0`) using the exact same wrap/layout code
as the draw pass, so the measured height is byte-for-byte the drawn height and the anchor is precise; the
existing CLIP hides the older messages that scroll above the region top. 1310 assertions (+12), incl. a
rastered golden PPM of an overflowing feed (newest exchange flush to the bottom, oldest clipped mid-line) —
visually confirmed. Adversarially reviewed (3-lens find→verify workflow): no parity break, no OOB (a negative
bottom-anchored `y` is clamped by the rasterizer), floor byte-identical (GUI-only). The review caught one
genuine pre-existing render nit in the wrap path — fixed below.

### Added
- **`_gfeed_flow(cmds, xbase, cy0, avail, n)`** (`src/gui/gfeed.cyr`) — lays out all n conversation messages
  down a column; `cmds == 0` measures without drawing (shared wrap code → exact measure/draw parity).
- **`gfeed_anchor_y(total, y, h)`** — the flow start-y: top-anchor when it fits, bottom-anchor (`y + h - total`,
  may be above the region top so the clip hides older messages) when it overflows.
- **`test_gui`** +12 — measure/draw height parity, the anchor decision (fit vs overflow), a command-scan
  proving the newest line is visible while the oldest clips above the top, a leading-space wrap guard, and an
  overflowing-feed golden PPM.

### Changed
- `gfeed_build` now measures the flow then draws it bottom-anchored (was: a single top-down draw pass).

### Fixed
- **Wrap path (pre-existing):** a message whose content STARTS with a space and wraps hit the space-break
  branch with `last_sp_cols == 0`, passing `max_cp = 0` to `gr_fb_text` — which means UNCAPPED, so the whole
  string was drawn on the first line (garbled overdraw). The empty leading-space segment is now skipped
  (`_gfeed_para`), with a regression test asserting the wrap path never emits an uncapped slice.

### Notes
- Documented negligible edge (left as-is): for a measured total within ~4px of the region height, the flow
  bottom-anchors and shaves ≤4px off the OLDEST (scrolling-away) line rather than top-anchoring — cosmetic,
  and consistent with flush-bottom auto-scroll.

## [0.30.2] - 2026-07-11

**T3 GUI — interactive: type in the window, Enter runs a turn.** The GUI becomes usable, not just a view. NEW
**`src/gui/ginput.cyr`**: `ginput_ascii(code,shift)` maps an evdev keycode + shift to a printable ASCII char
(US QWERTY, ported from jalwa's/puka's keymap), plus a **composer text buffer** (`gcomp_append`/`_backspace`/
`_reset`/`_len`/`_cstr`) and `gcomp_key(code,shift)` (Esc→quit / Enter→submit / Backspace / printable→append).
The present loop (`gpresent.cyr`) now feeds each window key through `gcomp_key`; the composer line renders the
typed text + a caret; on **Enter** it runs the turn (`cmd_task(gcomp_cstr())` under `OUT_NULL` so the turn's
progress doesn't leak to the launch terminal — the user + reply append to `session_history`, and the feed
repaints with them), then clears the composer; **Esc** quits. `gpresent.cyr` moved after `commands.cyr` in the
include order so `gui_run` can call `cmd_task`. So the loop is: type → Enter → turn → the reply renders in the
feed. The keymap + composer buffer are PURE + unit-tested; the actual turn is network- + compositor-gated
(verified on the user's machine). 1298 assertions (+12). A repaint blocks for the turn's duration (no spinner
yet) — acceptable, matches the TUI.

### Added
- **`src/gui/ginput.cyr`** — `ginput_ascii` (evdev→ASCII, US QWERTY) + the composer buffer (`gcomp_*`) +
  `gcomp_key` (the key→action dispatch). Pure; in `main.cyr` + the test binary.
- The composer line in `gframe_build` renders the live `gcomp_cstr()` + a caret (or a hint when empty).
- **`test_gui`** +12 — the keymap (letters/shift/digits/symbols/space/non-printable) + the composer buffer
  (append/backspace/cstr/key dispatch); a golden PPM of the interactive state (a conversation + a typed
  composer).

### Changed
- `gpresent.cyr` include moved after `commands.cyr` (so `gui_run` resolves `cmd_task`); its key handler now
  dispatches through `gcomp_key` and submits a turn on Enter.

## [0.30.1] - 2026-07-11

**T3 GUI — the conversation feed + composer layout.** The window becomes an *app*: the body now renders the
conversation (the mockup's main region) instead of placeholder text. NEW **`src/gui/gfeed.cyr`**: `gfeed_build`
reads the SAME `session_history_*` the TUI feed + `/save` read and lowers each message to draw-commands — a
user message gets a `>` accent marker + its text, an agent message is plain body text, each **word-wrapped**
to the available pixel width (`_gfeed_para` — codepoint-accurate, breaks at spaces, hard-breaks an over-long
word, draws each wrapped line as a `(start,cols)` slice via `gd_push_text`'s cap, no per-line copy). Empty
conversation → an honest greeting empty-state (never a faked exchange). Also `gframe_build` (moved here from
`gpresent.cyr` so it is headless-testable): the three-region layout — status strip (top) · feed (middle,
clipped) · composer line (bottom, a `>` prompt + hint). The status view-model now drives the strip AND the
feed reads the history producer — the GUI shows a real conversation. Rendered to a golden PPM (a 2-message
exchange wraps + lays out correctly). 1286 assertions (+5: word-wrap multi-line / single-line / null + a
full-frame render). Live `thoth gui` shows the greeting until input is wired (next cut).

### Added
- **`src/gui/gfeed.cyr`** — `gfeed_build(cmds,x,y,w,h)` (the conversation feed, clipped to its region) +
  `_gfeed_para` (codepoint-accurate word-wrap) + `_gfeed_greeting` (empty-state) + `gframe_build(w,h)` (the
  status/feed/composer window layout). In `main.cyr` and the test binary.
- **`test_gui`** +5 — word-wrap (multi-line / one-line / null) + a full 2-message frame render → PPM.

### Changed
- `gpresent.cyr`'s frame builder moved into `gfeed.cyr` (a view-builder, now headless-testable); the present
  loop just rasters `gframe_build` + presents it.

## [0.30.0] - 2026-07-11

**T3 GUI — Phase 2: a runnable `thoth gui` Wayland window.** The desktop tier becomes real: the GUI is now in
the SHIPPING binary, with a sovereign Wayland present shell and a `thoth gui` subcommand. Also refreshes the
toolchain **cyrius 6.4.46 → 6.4.49** (the latest; +71 stdlib files), which lifts the code-buffer headroom so
the GUI wires into `main.cyr` cleanly. New: **`src/gui/gwindow.cyr`** — a self-contained Wayland client
(wl_registry/compositor/shm + xdg-shell + a memfd/mmap XRGB8888 wl_shm buffer + evdev keyboard, over the raw
wire, no libwayland), ported verbatim from jalwa's `wayland.cyr` (itself a puka fork), renamed to thoth's
`gwl_*` namespace; thoth owns its copy (port the floor — the window substrate is FLOOR, destined to extract to
aethersafha). **`src/gui/gpresent.cyr`** — the present loop: open a window → build+raster a frame (the 0.28.0
status strip + a body, via the tested draw pipeline) → present → repaint on events (resize/key/close). A
`thoth gui` subcommand (`ONESHOT_GUI`) routes to it; it **degrades honestly** with no compositor (a stderr
note + nonzero exit, never a hang or fake window). **LIVE-CONFIRMED** on a real Wayland compositor (the
window opens with the status strip + body preview rendering); the headless sandbox exercises only the honest
degrade path + a byte-faithful client rename + the tested frame pipeline. Revises ADR-0009 (**T3 =
thoth-as-its-own-Wayland-app**, not thoth-in-puka). 1281 assertions (GUI present shell is main-only, not
unit-tested).

### Added
- **`src/gui/gwindow.cyr`** — sovereign Wayland window seam (`gwl_win_open`/`_present_begin`/`_present_commit`/
  `_poll_events`/`_next_key`/`_resize_apply`/`_close`), vendored+renamed from jalwa's `wayland.cyr`.
- **`src/gui/gpresent.cyr`** — `gui_run()` (the event loop) + `gframe_build(w,h)` (the window frame: status
  strip + rule + body greeting over the draw pipeline) + `_gpresent_frame`/`_drain_keys`/`_poll_fd`.
- **`thoth gui`** subcommand (`ONESHOT_GUI`, `src/oneshot.cyr` + `src/main.cyr`) — opens the T3 window.
- The GUI draw pipeline (`gdraw`/`graster`/`gstatus` + vendored kashi) is now in `main.cyr` (the shipping
  binary), not just the test binary.

### Changed
- **Toolchain: cyrius 6.4.46 → 6.4.49** (`cyrius lib sync`, +71 stdlib files); the pin now matches the wrapper
  (drift warning gone). The code-buffer headroom this brings is what lets the GUI live in `main`.

### Notes
- The Wayland present shell (`gwindow`/`gpresent`) is compiled into `main` only, NOT the test binary (the test
  binary would exceed the 16 MiB output cap, and the present shell is compositor-gated / smoke-only anyway).
  The headless draw pipeline stays unit-tested. Repaints are event-driven, so the per-frame command leak is
  bounded (documented in `gstatus.cyr`); thoth's `alloc` has no mark/rewind for a true per-frame arena.

## [0.29.0] - 2026-07-11

**T3 GUI — Phase 1: the headless draw pipeline.** Starts the desktop tier (the payoff the Stage-B view
surface was setting up), following jalwa's proven, phased, headless-testable pattern. Three NEW pure modules
under `src/gui/`: a **draw-command IR** (`gdraw.cyr` — RECT/TEXT/BORDER/CLIP as packed cells on a vec), a
**CPU rasterizer** (`graster.cyr` — executes the command list into an XRGB8888 wl_shm-layout buffer via the
kashi VGA 8×16 font; ported from jalwa's raster + puka's fb), and a **status-strip view-builder**
(`gstatus.cyr`) that lowers the 0.28.0 `status_snapshot()` FACTS into draw-commands. The status view-model now
has THREE renderers — line rows (`/state`), the TUI strip (`tui_draw_status`), and this GUI strip — over ONE
facts model, no new producer. Colors come straight from `ui.cyr`'s `_ui_rgb(role)` (already the packed XRGB
the rasterizer wants), so the GUI shares the TUI's amber/light palette + `/theme` for free; the health dot the
TUI draws as a `●` glyph the GUI draws as a filled rect (the facts→richer-mark payoff). ENTIRELY headless +
unit-tested (a golden-pixel test rasters the strip and dumps a PPM); no compositor, no window — the present
shell (a puka-forked Wayland client) is a later cut. Designed + reviewed with multi-agent workflows (a survey
+ 3 competing designs chose the view-model; a 3-lens review of this pipeline caught + fixed a
byte-vs-codepoint pen-advance drift on non-ASCII branch/persona names, plus a null-guard, a strip clip, and a
documented frame-arena requirement). 1281 assertions.

### Added
- **`src/gui/gdraw.cyr`** — the draw-command IR: `gd_push_rect`/`_border`/`_text`/`_clip`/`_unclip` build a
  `vec` of packed 8-slot cells `[kind,x,y,w,h,color,text,aux]`; accessors `gd_kind`/`_x`/…/`_aux`.
- **`src/gui/graster.cyr`** — the CPU rasterizer: `gr_fb_new`/`_clear`/`_fill_rect`/`_border`/`_glyph`/`_text`
  + a one-level clip + the `gr_raster` executor, into an XRGB8888 buffer. UTF-8→CP437-folded text over kashi;
  `gr_text_cols` gives the codepoint-accurate rendered width so a view-builder's layout pen matches.
- **`src/gui/gstatus.cyr`** — `gstatus_build(cmds,x,y,w,h)`: the status strip, mirroring `tui_draw_status`'s
  fields + omit gates, colored via `_ui_rgb(role)`, with the health dot as a filled rect.
- **`test_gui`** (23 assertions) — draw builders, `fill_rect`/`border`/glyph pixel checks, codepoint width,
  and a full status-strip render (+ a `/tmp` PPM dump).
- Vendored **kashi 1.0.2** (`src/vendor/kashi.cyr` — a freestanding VGA 8×16 font core).

### Notes
- The GUI modules are compiled + tested in the TEST binary only; they are NOT yet in `main.cyr` (no `gui`
  subcommand / present shell yet), so the SHIPPING binary is unchanged. They wire into `main` with the
  present-shell cut, after the code-buffer lift. A repaint loop must bracket each frame with `alloc_reset()`
  (a frame arena) — documented in `gstatus.cyr`.

## [0.28.0] - 2026-07-10

**The status view-model (Stage B opens).** Introduces `src/surface.cyr` — a tier-agnostic view-model that
reads the ~10 status producers ONCE, applies the omit/presence gates in one place, and normalizes them into
FACTS (enums + ints + cstr pointers, never bytes/color/layout). Both the rich-TUI status bar
(`tui_draw_status`) and the `/state` report (`cmd_state`) now render from this ONE model instead of each
re-reading the producers and re-implementing the gates — the enabling abstraction ADR-0009 declared but never
built. A PURE REFACTOR: every tier's output is byte-identical (proven by a piped `/state` byte-diff + a PTY
status-bar capture, both identical modulo the volatile git dirty count; edge branches — null model,
health-absent, git-absent, T0 surface — separately verified). The payoff is drift-safety (the presence gates
that had silently diverged between the bar and `/state` are single-sourced + tested once) and GUI-readiness:
because the model holds facts not bytes, a future T3 Wayland status widget is a third renderer over the same
accessors — no draw-IR committed now (its shape is learned when the GUI is built, per jalwa). Designed +
adversarially reviewed via multi-agent workflows (3 competing designs judged; a 3-lens review returned one
nit — an accessor guard asymmetry — fixed before the cut). 1258 assertions; live + byte-verified.

### Added
- **`src/surface.cyr`** — the status view-model. `status_snapshot()` reads the producers into a packed i64
  cell array (SF_* fields × SFC_* cells); accessors `status_present`/`status_state`/`status_ival`/
  `status_ival2`/`status_sval` return the normalized facts (each guards `_sf_rows==0` → crash-safe before the
  first snapshot). Fields: brand, persona, model, health, turns, ctx, tokens, cost, git, surface, theme.
- **`hoosh_ctx_kib()` / `hoosh_ctx_budget_kib()`** (`src/hoosh.cyr`) — the context KiB rounding formula,
  previously re-implemented inline in both the bar and `/state`, now single-sourced with its byte producers.
- **`test_surface`** (18 assertions) — the snapshot mirrors the producers, single-sources the omit gates, and
  locks the ctx KiB formula.

### Changed
- **`tui_draw_status`** (`src/tui.cyr`) and **`cmd_state`** (`src/commands.cyr`) render their overlapping
  status fields from `status_snapshot()` instead of reading the producers directly. `cmd_state` now
  `git_probe()`s before the snapshot (moved up from the git row; behavior-preserving). Output byte-identical
  at every tier; the ~13 `/state`-only config rows are untouched.

## [0.27.0] - 2026-07-10

**Toolchain refresh + tier-consistency parity fixes.** Updates the Cyrius toolchain (6.4.29 → 6.4.46, +71
stdlib files) and the vendored dist bundles (bote 3.0.1 → 3.1.1, darshana 0.8.2 → 0.9.0, libro 2.7.9 →
2.7.10, sankoch 2.4.9 → 2.5.1, sit 1.3.1 → 1.3.4), then closes three cases where a feature lived only in the
rich TUI despite being pure data/logic — the first slice of the simple↔rich consistency line (rich = the
rich TUI experience; simple = line-mode back-and-forth; everything that is *not* a rich-TUI blocker should
work at both). 1240 assertions; live-verified in line mode across a real cross-session round-trip.

### Added
- **`/reprobe` (alias `/ping`)** — re-check hoosh reachability on demand from any tier: the line-mode +
  shared equivalent of the TUI's Ctrl-R. A silent GET updates the cached health state, then the outcome is
  reported honestly (reachable / unreachable — `<url>` / absent). `src/commands.cyr` (`cmd_reprobe`), wrapping
  the existing `hoosh_health_probe()`.
- **`hoosh health` row in `/state`** — surfaces the cached reachability (reachable / unreachable / unknown)
  that was previously visible only as the TUI status-bar dot; shown when a gateway is configured.
- **`/history`** — list the input-history ring (submitted lines) in both the REPL and the TUI. Read-only
  listing; the TUI additionally recalls entries with Up/Down (a raw-mode affordance that stays rich-only).

### Changed
- **`/save` works in line mode** — with no TUI feed ring, `/save <file>` now writes the tier-neutral
  conversation history (user/assistant turns) as a markdown transcript instead of the old "captured in the
  TUI feed, not line mode" note. Closes the 0.24.1 line-mode gap. `src/commands.cyr` (`cmd_save` +
  `_save_history`).
- **`[history].file` persistence works in line mode** — the REPL now records each submitted input into the
  inhist ring and mirrors it to `[history].file` when configured (previously the ring was inited only inside
  `tui_loop`, so line-mode inputs never persisted). `src/main.cyr` (shared init + load announce),
  `src/repl.cyr` (record + persist + a one-time write-failure note). Persistence stays OFF by default, so the
  plain floor is byte-identical.
- **Toolchain / dependencies**: `cyrius.cyml` pin 6.4.29 → 6.4.46 (`cyrius lib sync`, 71 stdlib files).
  Vendored dist bundles re-synced — bote-core 3.1.1, darshana 0.9.0, libro 2.7.10, sankoch-zlib 2.5.1,
  sit-read 1.3.4 (avatara 2.8.0 / t-ron 2.1.7 / vyakarana 2.2.3 unchanged). Re-synced via
  `scripts/sync-{bote,libro,sit}.sh`; darshana is manually vendored (a `sync-darshana.sh` is a follow-up).

## [0.26.0] - 2026-07-09

**`.thoth/` home directory + honest readiness.** Config + project memory now live under a discoverable
`.thoth/` home (like `.git/`): `.thoth/config.cyml` (the config) and `.thoth/memory/`. thoth finds it by
walking UP from the CWD, then `~/.thoth/`, so launching in a subdirectory — or a different repo — finds the
right config instead of silently falling back to the localhost default. And the TUI greeting no longer claims
READY off that default when no config was found. Fixes the reported bug: "launched thoth in a different repo,
couldn't find the hoosh server, yet it pronounced itself READY." 1231 assertions; live-verified across
upward / legacy / absent config, the rich-TUI greeting, and upward memory.

### Added
- **Config + memory home discovery** (`src/config.cyr`): `_thoth_root_resolve` walks up from the CWD for the
  nearest ancestor `.thoth/` (up to 40 levels), then `~/.thoth/`. `config_path()` reads `<root>/config.cyml`,
  falling back to a legacy `./thoth.cyml` when no `.thoth/` home exists. `config_source()` / `config_root()`
  expose the resolution. Memory (`src/memory.cyr`) derives `memory_dir()` / `memory_index_path()` from the
  SAME root, so config + memory stay consistent regardless of launch directory. See ADR-0016.

### Changed
- **Config lives at `.thoth/config.cyml`** (was `./thoth.cyml`, still read as a fallback). The example moved
  to `.thoth/config.cyml.example`; `.gitignore` ignores the real `.thoth/config.cyml` and keeps the example +
  `.thoth/memory/` tracked. All user-facing config hints (`/state`, model picker, one-shot, status bar) now
  name `.thoth/config.cyml`.
- **Honest readiness** (`src/tui.cyr`): the greeting says **READY** only when a *configured* `[hoosh].url`
  actually answers. No config found → "no config — no <path> found (add one, or ~/.thoth/config.cyml)"; a
  config with no url → "hoosh absent"; a dead configured url → "hoosh unreachable — <url>". If the
  unconfigured default happens to answer it is noted "[default … is reachable]", never as READY.

### Fixed
- Launching thoth outside its own directory no longer silently probes the localhost default and reports READY
  as if configured — the config is discovered (or its absence is stated plainly), so READY reflects the real
  gateway.

## [0.25.1] - 2026-07-09

**Composer soft-wrap.** A long prompt now word-wraps at the screen edge and the input area grows to fit,
instead of scrolling a single long line horizontally. 1230 assertions; live-verified (an 80-char line in a
40-column terminal wrapped across 3 rows).

### Changed
- The composer is now **physical-row aware** (`src/tui.cyr`): a logical line of L bytes wraps across
  `L/avail + 1` rows (`avail` = content width). New pure helpers `_comp_avail` / `_comp_total_rows` /
  `_comp_cursor_prow` / `_comp_prow_to_offset`; the composer height, vertical scroll, draw, and cursor
  parking all work in physical (wrapped) rows, and the feed band / rules are fed `_comp_total_rows()` so they
  track the grown composer. Replaces the old one-row-per-logical-line + `_comp_row_hstart` horizontal scroll.
- **`↑`/`↓` now move by visual (wrapped) row** within the composer, falling through to input-history recall
  only at the true top/bottom physical edge (was per-logical-line).
- Limit (documented, unchanged from before): wrapping is byte-based, so a multibyte glyph straddling a wrap
  boundary may render as a replacement char — same class as the feed's glyph-width-1 limit.

## [0.25.0] - 2026-07-09

**Role modality — the third persona axis.** A persona already switches archetype (`/persona`) and can take
its shadow/blend; now you can also lean into a **role** — a facet of the archetype's personality — and
override it to anything you like. The role is *derived from a personality aspect*: avatara maps each
archetype's trait vector to a set of aspects (the Seeker, the Maker, the Measurer, the Mediator…), the
strongest is the default role, and `/role` selects among them or sets a custom label. This is the long-planned
persona axis, built end to end across avatara **2.8.0** (the new aspect API) and thoth. avatara: 82 assertions;
thoth: 1216. Live-verified (Thoth's dominant aspect resolves to "the Measurer"; `/role Keeper of Symbols` sets
a custom role).

### Added
- **`/role`** (`cmd_role` in `src/commands.cyr`): no arg lists the active archetype's aspects (each an
  avatara-derived role), marking the live one and the dominant default. `/role <aspect>` leans into that
  aspect (its role follows). `/role <any label>` sets a **custom** role — make anyone "the Librarian",
  "Deep Thinker", "Personal Scribe", "Keeper of Symbols". `/role reset` returns to the default.
- **`persona_role` now derives from an aspect** (`src/session.cyr`): precedence is user override → selected
  aspect's role → the archetype default (still "the Librarian" for the signature Thoth; the dominant
  trait-derived aspect for any switched archetype — sourced from avatara, never thoth-authored per-archetype
  prose). New `persona_role_select_aspect` / `persona_role_override_set` / `persona_role_reset` / `persona_aspect`.
- **The active role is woven into the system prompt** ("In this session you take the role of …"), so switching
  a role actually steers the turn — not just a relabel. Rebuilt in place on any role change.
- **avatara 2.8.0 `src/aspect.cyr`** (consumed via the refreshed `src/vendor/avatara.cyr`): trait-derived role
  aspects — `aspect_count/name/role/trait_offset/index_by_name`, `profile_aspect_weight`,
  `profile_dominant_aspect`. Universal across all 374 archetypes, no per-archetype authoring.

### Notes
- The aspect set is a deliberately small, universal base (derived from the personality vector); it can grow
  or gain per-archetype overrides later without breaking the index-stable avatara API. Role modality is no
  longer deferred — it was wrongly parked as "avatara-blocked"; avatara supports it cleanly.
- Reviewed adversarially (avatara aspects / thoth persona / cmd+reload lenses). One low display-honesty
  blemish fixed: the `/role` listing marked an aspect `*` as "live" for the default Thoth even though the
  active role was the special-cased "the Librarian"; the marker now flags the aspect whose role is actually
  active (or none), so it can never contradict the `active:` line.

## [0.24.4] - 2026-07-09

**`/reload` — re-read `thoth.cyml` mid-session.** Applies config changes without a restart, and is honest
about the split: fields the runtime reads per-use apply immediately; fields bound once at startup are left
alone (a restart changes those). Closes the `0.24.x` arc. 1201 assertions; live-verified (a `[alias]` added
to the file mid-session became usable right after `/reload`).

### Added
- **`/reload`** (`cmd_reload` in `src/commands.cyr`): re-parses `thoth.cyml` (`config_load`) and drops the
  agent tool-advertisement cache (`agent_tools_cache_reset`) so a changed `[shell].enabled` / `[hoosh].tools`
  (or a now-reachable daimon) re-advertises next turn. Prints an honest summary:
  - **Now active** (read per-use): `[alias]`, `[shell]` rules, `[ui]`, `[pricing]`, `[hoosh]` flags
    (model default / stream / history / tools / parallel), `[memory].enabled`.
  - **Additive**: `[project]` `read_roots` (new roots granted; existing grants can't be revoked mid-session).
  - **Restart to change** (bound once at startup): `[hoosh].url` / `[daimon].url` (the seams + first-use-cached
    endpoints), `[tron].policy`, `[log]`, `[persona].name`, `[history].file`, `[session].file`.
- An absent `thoth.cyml` reports "nothing to reload" and leaves state untouched (no partial reset).

### Fixed
- `/reload` no longer fakes success on an unreadable/unparseable file: `config_load` now exposes
  `config_parse_ok()`, and `cmd_reload` reports "reload failed — config unchanged" (and notes an unset
  `[hoosh].url`) instead of a green "reloaded" + hot-fields report. Review-caught (honesty lens).
- `/reload` now drops the cached `Bearer` auth header (`hoosh_auth_cache_reset`), so a rotated `[hoosh].token`
  actually takes effect next request instead of silently sending the stale token (401s behind a success
  message). The report lists `[hoosh]` `token`/`model` as hot accordingly. Review-caught.

## [0.24.3] - 2026-07-09

**Turn-completion niceties** (`[ui]`). Two small opt-in, interactive-only touches that finish the
terminal-citizen line (the OSC-0 title shipped in 0.22.3): a terminal **BEL** when a model turn finishes (tab
away, get pinged) and a faint **`(N.Ns)` elapsed** line after each reply. Both default off; one-shot output
stays byte-identical. 1198 assertions; live-verified (a REPL turn emitted the `0x07` bell + `(2.0s)`).

### Added
- **`[ui].bell`** — emit a terminal BEL (`0x07`) on turn completion, written directly to fd1 (bypasses the
  feed sink, like the OSC-52 / kitty escapes), so it works over SSH and never corrupts the TUI frame.
- **`[ui].elapsed`** — a faint `(N.Ns)` line after each reply (`clock_now_ms` around the turn; clamped at 0),
  sink-aware so it lands in the feed (TUI) or stdout (REPL). A `/state` `ui` row when either is on.

### Notes
- Both are **interactive-only** (`cmd_task` gates on `one_shot_active()`), so `thoth 'task'` / piped / `--json`
  output is unchanged; and **default off**, so a config without `[ui]` is byte-identical to before. Documented
  in `thoth.cyml.example`.

## [0.24.2] - 2026-07-09

**Conversation resume.** Opt-in `[session].file` persists the conversation history (your prompts + the
model's replies) across restarts — relaunch thoth and it picks up where you left off. Distinct from
`[history].file` (composer keystrokes) and the mneme memory seam (durable facts). Interactive-only (one-shot
never persists). 1189 assertions; live-verified across a real restart (process 1 learned a codeword → process
2 resumed and recalled it), with the file created `0600`. A 4-lens adversarial review (parser / role-pointer /
hooks / secrets) confirmed the persistence sound and caught two low findings (both fixed).

### Added
- **`[session].file`** (`sess_persist_*` in `src/session.cyr`): loads any prior conversation into the history
  at startup (the greeting announces "resumed N messages …") and rewrites the file after each completed
  exchange. Framed, **length-prefixed** format (`THOTH-SESSION-1` + `<role>\t<clen>\n<content>` records) so
  arbitrary multi-line content needs no escaping. A `resume` row in `/state` when active.
- **`/reset` clears the file too**, so a reset conversation isn't undone by the next restart's resume.

### Security
- Same opt-in, degrade-closed posture as `[history].file` (0.11.2): OFF by default; a fresh file is created
  `0600`; a set-but-unwritable path is announced and the session stays in-memory; a mid-session write failure
  disables persistence and is announced once — never faked. **This writes the conversation in plaintext** (more
  sensitive than keystrokes); the residuals (a pre-existing looser file is not re-tightened, AGNOS drops the
  create mode, no `O_NOFOLLOW`) are documented in `thoth.cyml.example` + the module, never a mode we can't enforce.
- The loader is hardened against a hostile/corrupt file: the magic line is verified, and a `clen` that is
  non-numeric, i64-overflowed, or larger than the buffer is rejected before any pointer arithmetic (no OOB).

### Fixed
- The greeting's resume count is capped at the messages actually kept (`session_history_len()` after the
  `SESS_HIST_MAX` eviction), so a >40-record file reports "resumed 40", not the raw parse count (review-caught).
- The format doc is precise that content is a NUL-terminated cstring (an interior NUL terminates it, as it must
  — a raw `0x00` can't be re-sent inside a JSON string); newlines/tabs/all other bytes round-trip exactly.

## [0.24.1] - 2026-07-09

**`/save <file>` — transcript export.** Writes the TUI feed scrollback to a file as a plain-text/markdown
transcript, ANSI-stripped to readable text. Rides the feed ring + the same portable `lib/io.cyr` file I/O
(create + truncate `0644`) as the one-shot `-o` tee. 1164 assertions; live-verified over a PTY (`/help` →
`/save` → a clean marker-free markdown file).

### Added
- **`/save <file>`** (`cmd_save` in `src/commands.cyr`): dump the feed scrollback to `<file>` (a `# thoth
  transcript` header + each line). The user's OWN export to a path they name — **not** t-ron-gated (like `-o`;
  the model can never invoke a slash command). Degrades honestly: no arg → usage; empty ring (line mode never
  captures the feed) → a note; unopenable path / short write → an announced failure, never faked.
- **`feed_strip_ansi_into`** (`src/feed.cyr`): a pure ANSI stripper — drops thoth's 2-byte role/reset markers
  (`ESC` + `0xB0..0xB7`/`0xBF`), CSI sequences, and other 2-byte `ESC` forms, so the export is clean text.
  Never severs a UTF-8 glyph (only `ESC`-introduced runs are removed).

### Honest limits
- The feed ring is **TUI-only** (line-mode/one-shot never capture it) and **bounded** (`FEED_ROWS` lines) —
  older scrollback is evicted, not saved. Documented in the `cmd_save` header + surfaced by the empty-ring note.

## [0.24.0] - 2026-07-09

**Model-picker palette.** A new interactive **Ctrl-P** picker in the TUI: it fetches hoosh's model catalog,
fuzzy-filters it as you type, and switches the active model on Enter — a discoverable front-end to the
existing `/model` mid-session switch, no new switch machinery. Opens the `0.24.x` arc. Role modality (the
originally-planned `0.24.0`) is **deferred**: switching which aspect of an archetype is leaned into needs a
per-archetype role registry that is avatara's to provide — thoth never hand-authors aspect tables — so it
stays a design + upstream-request, not shippable thoth code. 1154 assertions; live-verified over a PTY
(Ctrl-P → list → filter `opus` → Enter → `model ->` switch). A 4-lens adversarial review (memory / logic /
TUI-floor / honesty) confirmed the modal sound and caught one defensive gap (fixed): an empty catalog id.

### Added
- **Ctrl-P model picker** (new `src/mpick.cyr` + wiring in `src/tui.cyr`): a modal over the feed band listing
  the switchable models (the selected row highlighted, the active routing target marked `*`). Type to
  case-insensitive-substring filter, `↑/↓` to move, `Enter` to switch, `Esc`/`Ctrl-C` to cancel. TUI-only
  (the modal needs cursor addressing); the line-mode REPL and one-shot never decode Ctrl-P, so their floor is
  byte-identical. Discoverable via the idle hint + the `/model` help line.
- **`hoosh_catalog_fetch`** (`src/hoosh.cyr`): the data-returning sibling of `hoosh_list_models` — GETs the
  concrete per-provider catalog (`/v1/models/catalog`), falling back to `/v1/models` on 404, and returns the
  parsed model array (or 0 with an error kind). The catalog is hoosh's domain; thoth only asks.

### Changed
- The switch reuses the exact `/model` seam (`session_set_model_copy` + terminal-title refresh + audit log),
  so a picked model routes identically to a typed `/model <id>`. Degrades honestly: no hoosh seam /
  unreachable gateway / empty catalog → a one-line feed note, never an empty or faked modal.

### Fixed
- `_mp_add` refuses an empty model id (a malformed catalog entry `{"id":""}` yields a non-null zero-length
  string that `bayan_json_v_str` accepts) — otherwise it would become a blank pickable row whose selection
  silently switched to an empty model. Review-caught (honesty lens); the id-skip is the single choke point.

## [0.23.1] - 2026-07-08

**Granted read roots — the user widens the jail.** The 0.23.0 read tools were confined to the launch
directory. Now the *user* (never the model) can grant read access to additional absolute roots — to review
another repo, or to read the **vidya** Cyrius knowledge base and bring the latest language features back to
this project. A permission model like every other restriction: grants come from config
(`[project].read_roots`, `[project].vidya`) and from a new `/allow` command; reads under a granted root are
permitted (still no `..`), everything else is refused honestly. Live-verified end-to-end (the model read a
file under a granted root; without the grant the same read was refused). 1135 assertions.

### Added
- **`/allow` command**: `/allow` lists read access (the always-jailed project + any granted roots);
  `/allow <abs-path>` grants read access to an absolute root (e.g. another repo); `/allow vidya` grants the
  configured `[project].vidya` knowledge base. The MODEL cannot call it — it is a slash command, the human's
  own authorization (mirroring `/run`'s trust model). Grants are additive within a session; config
  `read_roots` persists them across sessions.
- **`[project]` config table**: `read_roots = ["/abs/a", …]` (absolute roots granted at every startup, a
  persistent user grant) and `vidya = "/abs/path"` (the knowledge base, grantable via `/allow vidya`).
  Documented in `thoth.cyml.example`.
- **`/state` `reads` row** (shown when the agentic loop is on): `project (jailed)` plus a granted-root count.

### Changed
- **The read boundary widens** (`_project_read_ok`): a read is allowed if it is a jailed in-project relative
  path **or** an absolute path — with no `..` component — under a user-granted root (prefix match on a `/`
  boundary, so `/a/b` is under `/a` but `/ab` is not). A granted root must be absolute and more than `/`
  (granting `/` would defeat the jail); trailing slashes are stripped and duplicates ignored. `read_file` /
  `list_dir` now refuse with "outside the project and any user-granted read root". The symlink-inside-a-root
  residual carries over from the jail (documented, not faked).
- `read_file` / `list_dir` tool descriptions tell the model it may also read absolute paths inside a
  user-granted root, so a user-supplied external path is attempted rather than pre-refused.

## [0.23.0] - 2026-07-08

**The agent can see the project.** New model-invokable `read_file` and `list_dir` tools let the backing
model read and explore the codebase thoth was launched in — previously it was blind out of the box (it saw
code only via the user's `@file` mentions or the opt-in `shell` hammer). Opens the `0.23.x` project-awareness
line. 1113 assertions. A 3-lens security review (jail-bypass / bounds / dispatch) confirmed the jail is
airtight and caught one caching regression (fixed). See [ADR-0015](docs/adr/0015-project-read-tools-jailed-default-on.md).

### Added
- **`read_file(path)` + `list_dir(path)`** (new `src/project.cyr`): thoth-native, model-invokable tools that
  read a project file / list a project directory, riding the existing `/read` + file-tree substrate (no new
  read path; no spine fork — daimon MCP tools stay additive). Advertised **default-ON** whenever the agentic
  loop runs, dispatched LOCALLY in `agent.cyr` (never forwarded to daimon).
- **Project jail** (`_project_jail_ok`): every path is confined to the launch directory — absolute paths, a
  leading `~`, and any `..` component are refused, so the agent can read anything *in* the project and
  nothing outside it (no `~/.ssh`, `/etc`). This is the security boundary, so reads are **not** t-ron-gated
  (read-only, project-confined). Output is bounded (64 KiB/file, 16 KiB/listing).

### Changed
- **`agent_enabled()` = `[hoosh].tools` alone** (was "tools AND (daimon OR shell)"): read_file/list_dir are
  always-available local tools, so the agentic loop runs whenever tools are on — the agent sees the project
  even with no daimon and no shell. daimon (its MCP registry) and shell just add more tools.
- The tool-advertisement cache latches ready only on a good daimon fetch (or no daimon), not on total tool
  count — the default-on project tools would otherwise permanently cache an empty daimon registry if daimon
  was transiently down on the first turn (review-caught; the documented self-heal is restored).

### Notes
- **Residuals** (documented, not faked): a symlink *inside* the project pointing outside is followed (no
  portable `O_NOFOLLOW`); the jail's separator/escape rules are POSIX/AGNOS-correct — Windows backslash /
  drive-letter paths need extra handling when the `--win` lane ships (it's IOCP-gated, doesn't build today).
- **Live-verified**: given "what version is this project? read the VERSION file", the model autonomously
  called `read_file {"path":"VERSION"}`, read it through the jail, and answered "0.23.0" correctly.
- Next: **`0.23.1`** — user-granted read roots (widen the jail to another repo or **vidya**, a permission
  model like every other restriction).

## [0.22.4] - 2026-07-08

**File-tree git badges** — the file-tree pane marks changed files with `M`/`A`/`D` from the already-probed
sit status. Content-blind surfacing, no new probe. 1092 assertions (+5). A 3-lens adversarial review found
one nit (a sub-6-column-width overflow), fixed.

### Added
- **Git status badges** (`src/git.cyr` `git_status_of`, `src/tui.cyr` `_tui_tree_row_gitkind` + the tree
  painter): `git_probe` now caches the per-file status (`sit_repo_status` {path, kind}) into reused buffers
  (copied before the repo closes; no accretion). In a repo, every tree row reserves a 2-col gutter — a
  colored `M` (modified, amber), `A` (new, green), or `D` (deleted, red) for a changed file, else blank; the
  active pane keeps its alignment. Files only; the node's repo-relative path is matched against the cache.
  Outside a repo the tree render is byte-identical (no gutter). TUI-only.

### Fixed
- Width guard (review nit): at a tree width < 3 columns the 2-col gutter is skipped (badges off), so it never
  overflows the pane into the separator column. (Cosmetic — only at <6-column terminals, already unusable.)

### Notes
- Live-verified via PTY: changed files (`src/tui.cyr`, `src/git.cyr`) render an amber `M`; committed/unchanged
  files and directories render a blank gutter; the data path matches sit's changed-file set. Badges refresh
  on the existing probe triggers (boot / after a write / `/state` / `/git`).

## [0.22.3] - 2026-07-08

**Terminal window title** — the first polish sweep of the `0.22.x` line. On a real terminal, thoth sets the
window/tab title to `thoth - <model>`, updated on a `/model` switch. 1087 assertions (+2). Role modality was
moved to the `0.23.x` line; `0.22.x` now carries polish sweeps from the backlog.

### Added
- **OSC-0 window title** (`src/commands.cyr` `_term_title_build` / `term_title_set`): set at interactive
  startup and on `/model`, via the OSC-0 escape (`ESC ] 0 ; thoth - <model> BEL`) written raw to fd1 (like
  `/copy`'s OSC-52). Gated to a color-capable tier — a NO-OP at `PT_PLAIN`, so piped / one-shot / CI output
  stays byte-identical (verified: zero escapes on the plain floor). The model name is filtered to printable
  bytes (C0 controls + DEL stripped) so a crafted `/model` arg or `[hoosh].model` value can never inject a
  terminal escape into the title — a pre-cut review caught that the verbatim append lacked `/copy`'s
  encoding safety.

### Notes
- Live-verified by driving the real rich TUI through a PTY (title set to `thoth - claude-opus-4-8`) and
  confirming a piped run emits no OSC escape.

## [0.22.2] - 2026-07-08

**Persona blends + shadow.** `/persona blend <a> <b> …` composes a weighted multi-archetype persona and
`/persona shadow` wears the inverted aspect — both avatara-native verbs, still pure consumption. Completes
the `0.22.x` active-persona core. 1085 assertions (+7). A 3-lens adversarial review returned clean.

### Added
- **`/persona shadow [name]`** (`src/session.cyr` `persona_shadow`, `src/commands.cyr` `_cmd_persona_shadow`):
  makes the SHADOW of the active persona (or a named archetype) active — avatara's `shadow()` inverts the
  traits and emits its own name/desc/soul/spirit ("Shadow of X" / "Shadow aspect …"), so it is a usable
  persona. Effective next turn.
- **`/persona blend <name>[:weight] <name>[:weight] …`** (`persona_blend`, `_cmd_persona_blend`): a weighted
  multi-archetype blend via avatara's `compose()`. Weights are optional integers (default 1, clamped 1..99;
  built as f64 by repeated add since there is no int→f64 builtin); the DOMINANT (highest-weight, first on
  ties) archetype leads the voice, and the result carries a `"A + B"` composite name + merged tradition.
  Needs ≥ 2 archetypes; any unknown name aborts with an honest refusal.
- Both are pure consumption (composition + shadow are avatara verbs; thoth authors NO persona prose — a
  blend uses the dominant's prose, a shadow uses avatara's shadow text — it only parses, builds the weighted
  vec, and surfaces the result). `/help` + `/persona` refusal updated.

### Notes
- Live-verified in the real binary: `/persona shadow` → "Shadow of Thoth (Shadow aspect …)"; `/persona blend
  Athena:2 Odin` → "Athena + Odin (Composite archetype)", tradition "Greek + Norse", and `/dry` shows the
  request's system prompt in Athena's voice (the dominant); unknown name and single-archetype cases refused.
- The vendored avatara `compose` (2.7.1) already emits the dominant's prose + composite name, so no dep bump
  was needed. Next in the line: `0.22.3` role modality (long-term).

## [0.22.1] - 2026-07-08

**`/personas` discovery.** Browse the avatara archetypes you can switch to with `/persona`. Discovery +
display only — no new personality logic, read-only. 1078 assertions (+2). A 3-lens adversarial review
returned clean (two nits verified as refuted).

### Added
- **`/personas [tradition]`** (`src/commands.cyr` `cmd_personas`): no arg prints the ACTIVE persona card
  (name · tradition · desc + a word-bounded soul excerpt) then lists the avatara traditions with per-tradition
  archetype counts; an arg browses that tradition, listing its archetypes (each with its desc, the active one
  marked `●`). Unknown tradition → honest refusal. All data is read from avatara (`all_traditions` /
  `by_tradition` / the `prof_*` accessors) — thoth only surfaces it. New `_persona_excerpt` (bounded
  soul/spirit preview: ~90 bytes, backs up to a word boundary + `…`). `/help` line added.

### Changed
- The `/persona` unknown-name refusal now hints `/personas` (which lists the available archetypes).

### Notes
- Live-verified in the real binary: `/personas` shows the card + traditions (Egyptian 16, Greek 15, Norse 13,
  …); `/personas Egyptian` lists Thoth (● active), Isis, Anubis, …; unknown tradition/name → honest refusal.

## [0.22.0] - 2026-07-08

**The active persona — mid-session `/persona` switch.** The signature move's twin: thoth already switches the
backing MODEL mid-session (`/model`); now it switches the active PERSONALITY mid-session via avatara. Opens
the `0.22.x` line. Plus a Cyrius toolchain refresh to **6.4.29**. 1076 assertions (+14). A 3-lens adversarial
review found no code defects (persona machinery sound).

### Added
- **`/persona [name]`** (`src/session.cyr` `persona_set`/`persona_switch`, `src/commands.cyr` `cmd_persona`):
  no arg shows the active archetype (name / role / tradition); an arg resolves through avatara's
  `find_and_validate` (unknown → honest refusal) and swaps the persona, effective NEXT turn — exactly
  `/model`'s semantics. Pure consumption: avatara owns lookup + validation + content; thoth only selects,
  injects, and surfaces. The cached persona system prompt is invalidated (dirty-flag) and rebuilt IN PLACE
  from the new archetype's soul + spirit + thoth's fixed operating clause (no per-switch heap leak;
  `PERSONA_SYS_CAP` raised 1 KiB → 2 KiB for arbitrary archetypes, still clamp-bounded).
- **`[persona].name` startup default** (`src/config.cyr` `config_persona`): picks the launch archetype;
  absent → `egyptian_thoth` (byte-identical floor). An unknown configured name falls back to the default
  (the active persona is always surfaced honestly, never faked).
- Active persona surfaced in the **status bar** (after the version) and **`/state`** (name · role · tradition),
  plus a `/help` line; `thoth.cyml.example` documents `[persona]`.

### Changed
- **Cyrius toolchain 6.4.26 → 6.4.29** (`cyrius.cyml` pin + `cyrius lib sync`): only `lib/sakshi.cyr` and
  `lib/sigil.cyr` changed content in the vendored floor.
- **Identity split (decided 2026-07-07, now enforced):** the THOTH backronym ("Thinks, Handles, Orchestrates,
  Transforms, Heals") is the APPLICATION's naming and stays fixed across switches; "the Librarian" is thoth's
  role framing for the DEFAULT Thoth archetype ONLY — a switched persona's role is sourced from its OWN
  avatara `desc`, never thoth-authored per-archetype prose (`persona_role` is name-conditional).

### Notes
- Live-verified in the real binary: `/persona Athena` switches (role from Athena's avatara desc), `/state`
  shows the persona row, and `/dry` after the switch shows the request's system message rebuilt to the new
  archetype's voice (soul + spirit) with thoth's operating clause preserved; an unknown name is refused.
- Next in the line: `0.22.1` `/personas` discovery (list traditions, browse, show the active card).

## [0.21.1] - 2026-07-08

**Tree-fed Tab completion for `@file` mentions.** In the TUI composer, pressing `Tab` on a `@<prefix>`
completes the path from the file tree; when the cursor isn't on a `@`-token, `Tab` keeps its existing
composer↔tree focus-toggle behavior. Builds on the 0.21.0 expansion core. 1062 assertions (+25). A 3-lens
adversarial review caught (and this cut fixes) a mid-token completion bug before ship.

### Added
- **`@` Tab completion** (`src/ftree.cyr` `ftree_complete`, `src/mention.cyr` `mention_prefix_at`,
  `src/tui.cyr` `led_insert_cstr` + `_tui_at_complete` + the `KEY_TAB` handler): the completer splits the
  prefix at the last `/` and lists that directory via the tree's own `dir_list` — so it works at any depth
  WITHOUT the directory being expanded in the pane, and rides the tree's existing (ungated) read posture. A
  unique match completes fully (with a trailing `/` for a directory, so the next `Tab` descends); multiple
  matches complete to the longest common prefix. The token scan (`mention_prefix_at`) shares the 0.21.0
  `@`/boundary/path-char rules, so what `Tab` completes is exactly what a submitted `@mention` expands.
  Completion is inserted at the cursor via the tested `led_feed` path.

### Fixed
- **Mid-token completion corruption** (caught by the pre-cut adversarial review): `mention_prefix_at` scanned
  only backward from the cursor, so with the cursor in the middle of a token (e.g. `@VERbar`, cursor after
  `VER`) `Tab` would splice the completion into the middle (`@VERSIONbar`). Now it requires the cursor to be
  at the END of the token (the char at the cursor must be a non-path-char), else `Tab` falls through to the
  focus toggle. Regression-tested.

### Notes
- Completion is TUI-only (composer input); the line REPL / one-shot / plain floor is untouched. It lists the
  directory live (relative to the CWD), matching `@mention`'s relative resolution. Live-verified by driving
  the real rich TUI through a PTY (`@VER` + `Tab` → `@VERSION`).

## [0.21.0] - 2026-07-08

**`@file` mentions** — type `@path` in a message and that file's content is injected into the prompt as
explicit, delimited context. Opens the `0.21.x` composer-intelligence line. Rides the existing `/read`
machinery and its posture (`file_exists` + `file_read_all` into a bounded reused buffer) — NO new read path,
NO new security surface: the content comes from a path the user typed in their own message. Multiple mentions
compose; a `@token` that does not resolve to a readable file is left LITERAL, so ordinary prose (an email
`foo@bar`, a handle `@someone`) is never mangled. Works in the REPL, the TUI, and one-shot (all route through
`cmd_task`), and is visible in `/dry`. 1037 assertions (+16). A 3-lens adversarial review (buffer-safety,
scan-correctness, floor-identity) returned clean.

### Added
- **`@file` mention expansion** (new `src/mention.cyr`, pure `mention_expand`/`mention_count`): a `@path` at
  start-of-text or after whitespace whose path resolves to a readable file appends a delimited block
  (`\n\n--- @<path> ---\n<content>`) after the user's prose; the `@mention` stays in the prose. Path charset
  `[A-Za-z0-9/._-~]`; a trailing punctuation char (`.,;:)]}`) is trimmed when the full token doesn't resolve
  (so "see @file.cyr." works). Multiple mentions compose; duplicates inject once; directories / empty /
  unreadable paths stay literal. Bounds: 16 KiB per file (truncated with a marker), 32 KiB total injected
  (== `HOOSH_REQ_CAP/8`, hoosh's per-turn content budget), 16 files max; all buffers are reused module
  globals (no per-call heap on the turn hot path). When nothing resolves, `mention_expand` returns the
  original pointer byte-identically, so ordinary prompts are unchanged.
- Wired into `cmd_task` (echoes the original line, sends the expanded prompt, prints a faint
  `(+N file(s) attached as context)` note) and `cmd_dry` (same expansion in the preview; stays
  side-effect-free + network-free — `mention_expand` only reads files).

### Notes
- Tree-fed **Tab completion** for `@` in the composer is sliced to **`0.21.1`** (a TUI-input enhancement on
  top of this expansion core).
- Residual (documented): the path charset is ASCII, so a filename with non-ASCII bytes isn't matched (the
  token ends at the first non-`[A-Za-z0-9/._-~]` byte) — a first-cut limitation, not a fold.

## [0.20.4] - 2026-07-08

**The model's `shell` tool now works on Windows** — real timed capture with a wall-clock deadline — plus the
Cyrius toolchain refresh to **6.4.26** that unblocked it. This is the deferred `0.20.2` (Windows timed
capture) item, landing out-of-order after `0.20.3` now that 6.4.26 shipped the `TerminateProcess` primitive
(syscall `0xF01D`) that the earlier PE surface lacked — added upstream in response to thoth's filed issue
`2026-07-08-windows-pe-surface-no-terminateprocess`. **Verified end-to-end on a real Windows 11 x86_64 host
(`cass`)** with byte-identical code: capture, merged stdout+stderr, exit-code passthrough, clean over-cap
truncation, deadline kill, and partial-output-on-kill. Pin **6.4.26**. 1021 assertions (Linux unchanged —
the Windows path is `#ifdef`-gated and proven via a minimal `--win` harness, not the host test suite).

### Added
- **Windows `exec_shell_capture`** (`src/exec.cyr`, the `#ifdef CYRIUS_TARGET_WIN` block): replaces the
  0.16.0 announce-but-unsupported stub; `shell_supported()` now returns 1 on Windows. Uses the SAME
  **temp-file** design as the POSIX path (a file, never a pipe — a file has no writer backpressure, so a
  large-output command runs to genuine completion instead of deadlocking on the ~4 KiB anonymous-pipe buffer
  the PE surface can't drain concurrently: no `PeekNamedPipe`/overlapped-I/O/threads). Opens a CWD-relative
  `thoth_sh_<pid>_<n>.tmp` (`CreateFileW`), marks it inheritable (`SetHandleInformation`), redirects the
  child's stdout+stderr to it via the vendored `_win_create_process`, enforces the deadline +
  `TerminateProcess` + reap via the vendored `_win_wait_timeout`, reads the file back, and best-effort
  `DeleteFileW`s it. Runs `cmd /s /c "<cmdline>"` with the environment inherited (PATH reaches cmd.exe).
  The model-supplied command is length-checked against the 16 KiB UTF-16LE buffer and REJECTED fail-closed
  (`{-1,0}`, no spawn) beyond ~8179 bytes; the buffer is a reused module global (no per-call heap leak). A
  pre-cut adversarial review caught both — an uncapped copy would have overrun the buffer, and a fresh
  per-call `alloc` would have leaked on the no-free bump heap; both fixed and re-verified on `cass`.

### Changed
- **Cyrius toolchain 6.4.23 → 6.4.26** (`cyrius.cyml` pin + `cyrius lib sync`): only `lib/process_win.cyr`
  (the new `_win_terminate` / `_win_wait_timeout` primitives), `lib/math.cyr`, and `lib/io.cyr` changed
  content in the vendored floor.

### Notes
- **Windows residuals (documented, never faked):** no process-group kill on this surface, so a timeout that
  leaves a surviving detached grandchild can (a) let it outlive the shell and (b) hold the temp-file handle
  open so its `DeleteFileW` fails and that one temp file lingers in the CWD until the grandchild exits
  (parallels the pre-0.20.1 POSIX single-child behavior); temp file lives in the CWD, not a system temp dir
  (no `GetTempPathW`; a read-only CWD fails closed); no `O_EXCL`/`O_NOFOLLOW` (name-uniqueness + best-effort
  pre-delete; a lower-risk-than-/tmp TOCTOU residual); the exit code is the true unsigned 32-bit Win32 code,
  not the POSIX 0..127/128+sig shape; stdin is not redirected to NUL (a stdin-reading command blocks until an
  honest `-2` timeout).
- The full thoth **`--win` binary remains gated** on the async/epoll→IOCP transport (`lib/async.cyr`); this
  shell capture is verified in isolation and ships with the Windows binary once that separate gate lifts.

## [0.20.3] - 2026-07-08

**Shell `deny`/`allow` glob lists can now be written as natural TOML arrays** — `deny = ["…", "…"]` /
`allow = ["…", "…"]` under `[shell]` — instead of the `label = "glob"` section form that existed only
because bayan (≤ 1.0.4) had no array-value getter. bayan **1.1.0** ships `bayan_toml_get_array`, so the
lists move to the idiomatic form. The legacy `[shell.deny]`/`[shell.allow]` sections still work (documented
back-compat), used only when the array key is absent. 1021 assertions (+11). Pin **6.4.23**.

> `0.20.2` (Windows timed capture) is **deferred**: it needs a `TerminateProcess` primitive the Cyrius
> Windows PE syscall surface does not expose (spawn/wait/capture exist, but nothing can *kill* a timed-out
> child — shipping it would leak). Filed upstream as cyrius issue
> `2026-07-08-windows-pe-surface-no-terminateprocess`; it lands out-of-order once that reroute ships (the
> minimal-`--win`-build → run-on-Windows test pipeline is already proven, so verification is ready).

### Added
- **Array-value shell deny/allow config** (`src/config.cyr`): `[shell] deny = ["glob", …]` / `allow = […]`,
  read via `bayan_toml_get_array` (bayan 1.1.0). The array form is canonical and WINS when its key is
  present — an explicit empty array `deny = []` means "no patterns" and does NOT fall through to a section.
  A bare scalar string (`deny = "*rm -rf*"`, brackets forgotten) is accepted leniently as a SINGLE glob, so
  a deny-list never silently drops to zero patterns. Elements are quote-stripped, blank elements skipped;
  the table still caps at `SHELL_GLOB_MAX` (64). New `_shell_glob_array_load` / `_shell_glob_key_load`.

### Changed
- The legacy `[shell.deny]`/`[shell.allow]` `label = "glob"` SECTION form is now a documented back-compat
  alias, loaded only when the corresponding array key is absent (`thoth.cyml.example` shows the array form
  as canonical). Also corrected the example's stale timeout note — a timed-out command is killed by PROCESS
  GROUP since 0.20.1, so a backgrounded child dies with the shell.

## [0.20.1] - 2026-07-08

**A shell command that backgrounds a grandchild now has that grandchild killed too when the command times
out — not just the `/bin/sh`.** Plus a Cyrius toolchain refresh to 6.4.23. Until now a timeout `SIGKILL`ed
only the direct shell child, so `some-daemon &` (or any backgrounded process) survived and leaked. Now the
child runs in its OWN process group and the timeout kills the whole group. 1010 assertions (+2). Pin
**6.4.23**.

### Fixed
- **Process-group kill on timeout** (`src/exec.cyr`, the Linux `exec_shell_capture`): the child calls
  `setpgid(0,0)` before `execve` (becoming a group leader; the parent also sets it to close the fork race),
  and on timeout the reaper `kill(-pgid, SIGKILL)`s the whole group — the shell AND any backgrounded
  grandchild — then `kill(pid, SIGKILL)`s the child directly (belt-and-suspenders: guarantees the child
  dies so the blocking reap never hangs, even if `setpgid` didn't take). **Safe**: an independent code-trace
  confirmed `kill(-pid)` can never signal thoth's own group (a pgid always equals its leader's pid, so a
  child-pid group is either the child's isolated group or non-existent → ESRCH, never thoth). Grandchildren
  reparent to init; thoth reaps only its direct child (no zombie leak). Declared x86_64-only (matching the
  path's pre-existing raw `poll(#7)`; the aarch64 lane ships size-gapped — the comment documents the exact
  arch-conditional fix if it is ever un-gapped).
- **2 assertions** (`tests/thoth.tcyr`, `test_shell`): a backgrounded grandchild that would touch a marker
  after 1s is confirmed **absent** after a 300ms-timeout kill + a wait past 1s (the group-kill reached it),
  and the backgrounding parent still times out promptly (no hang).

### Toolchain
- **Pin `6.4.21 → 6.4.23`** (`cyrius.cyml` + `cyrius lib sync`, 70 floor modules; only
  `lib/syscalls_x86_64_agnos.cyr` changed — a new `SYS_READLINK` for AGNOS, unused here). Clears the drift
  warning; all lanes behave; 1010 assertions pass.

## [0.20.0] - 2026-07-08

**The `shell` tool now works standalone — the agentic loop runs on `[shell].enabled` alone, no daimon
required.** Opens the 0.20.x shell/agent-hardening line (the 0.16.0 deferred follow-ups). Until now the
agentic tool-calling loop needed an MCP host (daimon) wired, so the thoth-NATIVE `shell` tool — which needs
no daimon — was unusable without one. `agent_enabled()` is relaxed: `[hoosh].tools` stays the master switch,
but the tool SOURCE is now daimon OR the POSIX shell tool. 1008 assertions (+10). Pin **6.4.21**.

### Changed
- **`agent_enabled()`** (`src/agent.cyr`): `[hoosh].tools` required, then daimon-wired → on (unchanged), OR
  `[shell].enabled && shell_supported()` → on (new). Daimon-present and shell-off sessions are byte-identical.
- **Tool advertisement**: only fetches daimon's registry when the seam is present; standalone builds the
  tools array from just the local tools (`agent_format_tools(buf, 0)` → `add_memory` → `add_shell`), a valid
  `[…"shell"…]` array with no network call.
- **`_agent_run_calls` forces serial when daimon is absent, and the serial path refuses a non-local tool
  honestly** — both are **null-deref crash guards** (design-review catch): the parallel executor and
  `daimon_invoke` both `strlen()` the daimon URL via `_daimon_call_endpoint`, which is NULL when daimon is
  absent — so a round of hallucinated non-local tools (default `[hoosh].parallel=on`) would segfault. Now
  the standalone loop never touches daimon; a hallucinated non-local tool returns "(tool not available: no
  daimon wired)".
- **`/state` + `/tools`** reworded for standalone: the agent row shows "shell tool, standalone", the shell
  row's gate note points at `[hoosh].tools`, and `/tools` lists the native `shell`/`memory_write` tools when
  daimon is absent but the loop is on (instead of "no host").

### Security & scope
- shell stays t-ron-gated (`thoth_shell`) + `[shell.deny]`/`[shell.allow]` glob-filtered + local-only,
  never forwarded to daimon — unchanged; this cut only decides WHETHER the loop runs. No new tool is
  advertised and none becomes ungated; security degrades **closed**.
- Scope: keyed only on shell. `memory_write` is also local + daimon-free, but a memory-only standalone
  session intentionally stays `agent_enabled==0` — 0.20.0 targets the POSIX shell tool.

### Tests
- **10 assertions** (`tests/thoth.tcyr`, `test_agent`): the full `agent_enabled()` truth table (daimon
  wired → on; daimon absent + shell → on; shell off / `[hoosh].tools` off → off) by poking the config
  globals (restored after), plus a network-free advertise round-trip proving the standalone tools array
  parses and carries a "shell" tool.

## [0.19.3] - 2026-07-08

**Live spine-health — the status bar shows whether hoosh is reachable, and a transport failure during a
turn marks it down immediately.** Closes the 0.19.x session-visibility line. A cached reachability state
driven by TRAFFIC OUTCOMES (no background timer / idle probe): seeded by the startup greeting's probe,
updated by each turn's transport result, and re-probed on demand with **Ctrl-R**. So the spine going down
mid-session shows up as a red dot next to the model — you don't discover it on the next turn. 998
assertions (+5). Pin **6.4.21**.

### Added
- **Cached health** (`src/hoosh.cyr`): `_hoosh_health` tri-state (UNKNOWN/UP/DOWN) + `hoosh_health()`,
  `hoosh_health_mark_up`/`_down`, `hoosh_health_note(rc)` (a turn's `rc < 0` connection failure → DOWN; any
  answered request, even a non-2xx, → UP), and `hoosh_health_probe()` (a silent `hoosh_reachable` GET →
  UP/DOWN). Driven at two chokepoints: `hoosh_send` notes its `rc`; `agent_turn` marks each round (kind 2
  transport → down, an Esc-interrupt is neutral, everything answered → up).
- **Status-bar dot** (`src/tui.cyr`, `tui_draw_status`): green ● up / red ● down / faint ○ unknown next to
  the model, shown only when a gateway is configured. The startup greeting now seeds the cache via the same
  probe.
- **Ctrl-R re-probe** (`src/tui.cyr`, `KEY_REPROBE`): re-runs the silent reachability probe and notes the
  outcome (`hoosh: reachable / unreachable / absent`) in the feed + refreshes the dot. Legacy byte 18 +
  kitty. No idle poll — health only moves on a turn or an explicit Ctrl-R.
- **5 assertions** (`tests/thoth.tcyr`, `test_hoosh_health`): the mark/note state machine (rc<0 → DOWN,
  rc>=0 incl. a non-2xx → UP, and the mark helpers).

## [0.19.2] - 2026-07-08

**`/git <path>` renders that file's diff** — HEAD blob vs working tree, colored and syntax-highlighted. The
0.13.x deferred follow-up: `/git` already showed branch + changed files; now `/git <path>` shows the actual
diff of one file, computed by sit (`sit_diff_path`) and rendered through the same colored diff renderer
`/read` and write diffs already use. 993 assertions (+7). Pin **6.4.21**.

### Added
- **`diff_render_ann(path, ops)`** (`src/diff.cyr`): colors sit's annotated line-ops (the vec `sit_diff_path`
  returns — one `{kind, line-tuple, old_no, new_no}` record per line) by reusing `_diff_emit_line`
  (line-number gutter + a colored +/-/space gutter + a `detect_language`-highlighted body). A blue path
  header + a `+A -B` count line, then the full annotated file (changes in context) — matching thoth's other
  diff views. sit computes the LCS; thoth colors it.
- **`/git <path>`** (`src/commands.cyr`, `cmd_git(line)` now takes an arg): with a path, opens the repo and
  renders `sit_diff_path(repo, path)`; `sit_diff_path` returns 0 for an unchanged / untracked-and-absent /
  too-large file, reported honestly as "no changes vs HEAD" (never a blank or a fake diff). Bare `/git` is
  the unchanged branch + status listing. Help updated to `/git [path]`.
- **7 assertions** (`tests/thoth.tcyr`, `test_git_diff`): a hand-built ann-ops vec (keep/del/add, in sit's
  32-byte layout) renders to the path header, a `+1 -1` count, and three body lines whose text is preserved.

## [0.19.1] - 2026-07-08

**Live agentic-turn telemetry — the `tool-call:` feed lines now show verdict, elapsed, and result size, and
the spinner names the running tool.** Second slice of the session-visibility line. Each tool call gets a
faint sub-line under its result — `· ok · 142ms · 87B` — and the spinner reads ` running <tool>…` while that
call blocks (` running 3 tools…` for a parallel batch), instead of a generic `working…`. The roundlog thoth
already keeps now records the wall-time + byte count per call, so `/audit` shows them too. 986 assertions
(+2). Pin **6.4.21**.

### Added
- **Per-call telemetry** (`src/roundlog.cyr`): the round-call record gains `ms` (invoke wall-time) + `bytes`
  (result size) fields (`_rl_call_sz` 16→32); `roundlog_add_call(name, kind, ok, ms, bytes)`; new
  `roundlog_call_ms`/`roundlog_call_bytes`; `roundlog_report` (`/audit`) prints `<ms>ms/<bytes>B` per
  allowed call.
- **Live sub-line** (`src/agent.cyr`, `_agent_call_telem`): a faint `    · <verdict> · <ms>ms · <bytes>B`
  under each `result:` (just the verdict for a denied/no-name call). The **serial** path times the
  gate+invoke via `clock_now_ms`; the **parallel** path times each call in its worker (a new
  `elapsed`-ms field in the per-slot ctx, `PAR_CTX_SZ` 48→56, written by the worker and read serially after
  join — each worker owns its slot, no shared write). Emitted through the same sink as the tool-call lines
  (feed at OUT_RING, terminal at OUT_FD1); floor-verbatim at PT_PLAIN; not routed through the reply's
  inline-markdown pass.
- **Spinner label** (`src/tui.cyr`): `_spin_label` + `spin_label_set`/`spin_label_clear`; `spin_paint` shows
  ` running <tool>…`. `agent.cyr` labels the running tool (serial) or `N tools` (parallel batch) and clears
  it after; `spin_begin` resets the label per turn so it never leaks into hoosh-streaming ticks. No-op off
  the TUI.
- **2 assertions** (`tests/thoth.tcyr`, `test_roundlog`): the new `ms`/`bytes` fields round-trip; the
  existing `roundlog_add_call` callers updated to the 5-arg form.

## [0.19.0] - 2026-07-08

**Context-budget meter — you can now see context pressure before hoosh silently drops old turns.** Opens the
0.19.x session-visibility line. hoosh keeps only the newest tail of the conversation whose framed bytes fit
`HOOSH_REQ_CAP/8` (**exactly 32 KiB**); older turns are evicted from each request. That eviction was
invisible — now the status bar and `/state` show the framed history bytes vs the 32 KiB boundary and how
many turns are being dropped. No new producer — just thoth-owned data it already computes each turn. Bundles
a **Cyrius toolchain refresh to 6.4.21** (`cyrius lib sync`). 984 assertions (+10). Pin **6.4.21**.

### Added
- **Context meter** (`src/hoosh.cyr`): pure `hoosh_ctx_budget()` (= `HOOSH_REQ_CAP/8` = 32768),
  `hoosh_ctx_bytes()` (Σ `strlen(content)+16` over all messages — the *identical* unit
  `_hoosh_history_start` budgets against, so bytes-vs-budget IS the eviction decision, not an estimate), and
  `hoosh_ctx_evicted()` (= `_hoosh_history_start`, the count of oldest turns currently dropped).
- **Status bar** (`src/tui.cyr`, `tui_draw_status`): a `ctx <n>K/32K` segment after `turns`, the number
  RED once eviction begins. Omitted when single-turn (`[hoosh].history=false`) or empty (ADR-0010).
- **`/state`** (`src/commands.cyr`): the `context :` row now shows `<n>K / 32K budget` and `N oldest evicted`
  when over budget; a new `empty` branch for a fresh multi-turn session.
- **10 assertions** (`tests/thoth.tcyr`, `test_ctx_meter`): the budget constant; byte accounting for
  0/1/2 messages; and the eviction boundary (two ~20 KiB messages exceed 32 KiB → the oldest is evicted).

### Toolchain
- **Pin `6.4.20 → 6.4.21`** (`cyrius.cyml` + `cyrius lib sync`, 70 floor modules; only
  `lib/tls_native_hs13.cyr` changed — a small TLS-1.3 handshake update). All lanes behave; 984 assertions
  pass. NOTE: the local `cycc` wrapper has since advanced to **6.4.22**, so a residual drift warning remains
  — a future refresh clears it.

## [0.18.8] - 2026-07-08

**Inline markdown in the reply feed — headings, bold, inline code, and list markers are now styled, not
just fenced code.** Closes the 0.18.x re-renderable-feed line. A new inline pass in `mdhl` styles each PROSE
line as it streams; the styling is display-only (the raw reply in `_hoosh_acc` → history/`--json`/`-o` is
untouched) and composes with everything the feed already does: colors go through role MARKERS so **`/theme`
recolors** inline markdown, and a **feed search** match highlights correctly inside a styled heading or bold
span. Every construct only *wraps* its bytes in SGR — `strip_sgr(output) == the raw line` (the 0.15.1
discipline, property-tested). ASCII and PT_PLAIN are byte-identical. 974 assertions (+19). Pin **6.4.20**.

### Added
- **Inline markdown styling** (`src/mdhl.cyr`): the prose branch of `_mdhl_line_done` now calls
  `_mdhl_inline_line` (was `_mdhl_put_line`). Per complete prose line: an **ATX heading** (`#`..`######` +
  space) → whole line `ROLE_ACCENT`; a **blockquote** (`>`) → `ROLE_MUTED`; a **list marker**
  (`-`/`*`/`+` + space, or `N.`/`N)` + space) → the bullet `ROLE_ACCENT`; **inline code** `` `…` `` →
  `ROLE_BLUE` (highest precedence, its interior not re-scanned); **bold** `**…**` → `\x1b[1m`. Each span is
  closed by `ui_reset()` → a RESET marker, which clears `feed_clip_seg`'s soft-wrap carry (so inline spans
  never overflow it) and keeps `/theme` recolorable; spans do not nest. The inline scanner is **linear** (a
  failed forward close-scan latches that delimiter off — no closer can exist further right). Fenced code,
  continuation lines (>2048 B), and PT_PLAIN keep the verbatim path.
- **Search composes with bold** (`src/fsearch.cyr`): `fsearch_render` now tracks a `bold_open` flag (set on
  a stored `\x1b[1m`, cleared by a reset) and re-asserts `\x1b[1m` after a match-OFF — so highlighting a word
  inside a `**bold**` span no longer un-bolds the rest of it (headings/inline-code already composed via the
  role-marker `active_role` restore; bold was the one gap, caught by the pre-cut design review).
- **19 assertions** (`tests/thoth.tcyr`, `test_mdhl_inline`): heading / bold / inline-code / ordered +
  unordered list styling, each strip-covering back to the raw line; code precedence (`` `**x**` `` not
  bolded); an unmatched `**` left verbatim; the PT_PLAIN floor; and two compose cases — a search match inside
  a heading, and the bold re-assert after a match inside `**hello world**`.

### Notes
- Not yet styled (declared): single-`*`/`_` italic (ambiguous with lists/math), links, strikethrough,
  nesting, and any inline construct inside a heading or on a >2048-byte continuation line.

## [0.18.7] - 2026-07-08

**A glyph-width table — CJK/emoji lines now count 2 columns in the soft-wrap and scrollback math, instead
of overflowing.** Closes the 0.11.3 declared undercount: every glyph was counted as one terminal column, so
a line of CJK or emoji was reckoned half its true width and would spill past the feed column. A new
`feed_glyph_cols` decodes each glyph's codepoint and returns its display width (0 for combining/zero-width
marks, 2 for East-Asian Wide/Fullwidth glyphs + emoji, else 1), and all three feed column-counters use it —
so `feed_rows_for = ceil(display-columns / width)` stays consistent and a wide line wraps into the right
number of rows. ASCII output is byte-identical (width 1). 955 assertions (+14). Pin **6.4.20**.

### Changed
- **`feed_glyph_cols(src, i, gl)`** (`src/feed.cyr`): decodes the UTF-8 codepoint and classifies width via
  the common Unicode blocks — zero-width (combining 0x300–0x36F/0x1DC0–/0x20D0–, ZW joiners/space, variation
  selectors, BOM), wide (Hangul, CJK Unified + Ext A/B–F, Kana, Yi, fullwidth forms, and the emoji blocks
  0x2600–0x27BF + 0x1F000–0x1FAFF), else 1. `feed_visible_cols` (cached as `_feed_vis` at seal),
  `feed_clip`, and `feed_clip_seg` now add the glyph's width, not 1.
- **`feed_clip` (tree column) refuses a straddling wide glyph** rather than bleeding it into the feed pane to
  its right (`(cols + gw) <= max_cols`), and latches strict left-to-right truncation on the first refusal (a
  later narrow glyph can't slip into the freed column ahead of it — the diff-review catch).
- **Declared residuals** (honest limits, in the module comment): a wide glyph that straddles a *soft-wrap*
  boundary clips 1 column at the feed's right edge (the feed is the rightmost pane, so the terminal clips it
  — no pane corruption, and no glyph is lost or duplicated); EAW-Ambiguous symbols in 0x2600–0x27BF are
  treated wide (matches emoji rendering, may over-widen a few text symbols); a ZWJ emoji *sequence*
  overcounts; and a few scattered BMP emoji outside the listed blocks (e.g. U+2B50 ⭐) still count 1.
- **14 assertions** (`tests/thoth.tcyr`, `test_glyph_width`): `feed_glyph_cols` for ASCII / Hiragana / CJK /
  fullwidth / dingbat-emoji (U+2705) / plane-1 emoji (U+1F600) / combining / variation-selector; a wide line
  wrapping to 2 rows at width 3; `feed_clip` refusing a straddler + the strict-truncation swap guard;
  `feed_clip_seg` segmenting a wide line across a wrap.

## [0.18.6] - 2026-07-08

**The composer prompt returns immediately after a gate approval, instead of staying stuck until the turn
ends.** Live-testing surfaced it: when a t-ron gate confirm fires mid-turn, `confirm` (src/gate.cyr) brackets
to the live screen via `tui_confirm_begin`/`tui_confirm_end` so the `[y/N]` prompt and its cooked echo are
visible; but `tui_confirm_end` only resumed feed capture + the spinner — it never repainted the composer, so
the `…authorize …? [y/N] y` line lingered on the composer row until the whole response finished. Now
`tui_confirm_end` repaints the frame the instant the user answers (while still on OUT_FD1, so the chrome goes
to the screen, not the feed ring) — the `{(o>` prompt is restored and the spinner shows the turn continuing.
TUI-only; the REPL/piped confirm path never calls these hooks, so it stays byte-identical. 941 assertions
(unchanged). Pin **6.4.20**.

### Fixed
- **`tui_confirm_end` repaints the composer** (`src/tui.cyr`): `tui_repaint_body()` runs as its first step —
  before `out_mode_set(OUT_RING)` resumes capture — clearing the confirm prompt + echo and restoring the
  composer/frame immediately. An independent code-trace verified the out_mode balance (guaranteed OUT_FD1 at
  entry, so no ring corruption), that `tui_repaint_body` is read-only from the ring (safe mid-dispatch), and
  that the confirm text is never sealed into the feed. No behavior change off the TUI.

## [0.18.5] - 2026-07-08

**Feed search counts and jumps by OCCURRENCE, not by line.** Live-testing 0.18.4 surfaced it: a search for
`echo` over a reply where one line reads `bote_echo … empty echo` showed `2/2` (two matching *lines*) while
three `echo` spans were highlighted. Now the `i/n` count and n/N step **every hit**, and a line with several
matches highlights the **current** occurrence (by its byte offset) reverse+underline while the others stay
reverse. Match state is now per-occurrence — `(line, start-offset)` per hit — so navigation lands on the
exact occurrence. Feed-search-only; the floor is unchanged. 941 assertions (+5). Pin **6.4.20**.

### Changed
- **Occurrence-granular match model** (`src/fsearch.cyr`): `_fsearch_mline[k]` / `_fsearch_moff[k]` record
  the line **and** start offset of every non-overlapping hit (`_fsearch_add_line` walks a line exactly as
  `fsearch_render` does, so the recorded offsets coincide with the render's match-starts); `fsearch_rescan`
  records all occurrences (over the ring **and** the pending line), `fsearch_next` / `fsearch_prev` step
  occurrences, and `fsearch_render` now takes the current occurrence's `cur_off` (or -1) instead of a
  whole-line current flag — so exactly one occurrence is drawn current. `feed_repaint` passes
  `coff = (li == fsearch_cur_line()) ? fsearch_cur_off() : -1`.
- **Cap is announced, not silent** (design principle): the per-occurrence match cap (`FSEARCH_MATCH_CAP`,
  8192) can be reached by a very broad query over a full ring; when it is, the hint shows `i/n+` (the count
  is a floor, never a faked total) via a new `fsearch_saturated`. Caught by the pre-cut diff review.
- **5 assertions** (`tests/thoth.tcyr`, `test_fsearch`): a single line with two `echo` hits counts as 2 and
  n/N steps between the two offsets (the exact screenshot case); the render tests now pass an occurrence
  offset for the current-match styling.

## [0.18.4] - 2026-07-08

**Feed search — Ctrl-F / `/find` over the scrollback: highlight matches inline, jump between them with
n/N.** The next payoff of the 0.18.0 re-renderable feed. A new pure engine (`src/fsearch.cyr`) matches the
query against the *visible* text of every ring line (case-insensitive ASCII, transparent to the stored role
markers and any interleaved escapes), and a modal in the TUI highlights the matches and scrolls the current
one into view. **Net-floor-safe by construction**: the highlighter injects reverse-video SGR into a per-line
temp buffer that is handed to the **unchanged** `feed_clip_seg` — the injected escapes are just more
zero-width escapes it already carries across a soft-wrap. TUI-only; the piped/REPL/one-shot floor is
byte-identical. 936 assertions (+26). Pin **6.4.20**.

### Added
- **`src/fsearch.cyr` — the pure search engine** (unit-tested, no TTY): `fsearch_line_has` /
  `_fsearch_match_at` (glyph-aligned, escape-transparent, case-insensitive ASCII matching — a multi-byte
  UTF-8 query compares byte-exact, a declared limitation); `fsearch_render` (the highlighted-line render);
  `fsearch_rescan` / `fsearch_next` / `fsearch_prev` (the match-list state machine over the ring **and** the
  pending line); incremental query edit.
- **Ctrl-F / `/find [text]` modal** (`src/tui.cyr`, `src/commands.cyr`): Ctrl-F opens an incremental search
  (type the query, the feed highlights + jumps to the newest match as you go); **Enter** commits to a nav
  phase where **n / N** (and ↓/↑, Enter) jump newer/older between matches; **Ctrl-C** closes (Esc is
  best-effort). `/find <text>` jumps straight into nav; bare `/find` opens the input. Outside the TUI it
  announces honestly and does nothing (no re-renderable feed to highlight). The current match is drawn
  reverse+underline, others reverse; the hint row shows `find: <q>  (i/n)  ↑/N older · ↓/n newer · ⌃C close`.
- **`ui_match_on(cur)`** (`src/ui.cyr`): the match SGR (reverse, or reverse+underline for the current
  match), `""` at PT_PLAIN. **`feed_phys_before(li, width)`** (`src/feed.cyr`): soft-wrap physical-row
  distance to line `li`, for scroll-to-match. `feed_clip_seg` itself is **unchanged**.
- **26 assertions** (`tests/thoth.tcyr`, `test_fsearch`): the matcher (case-insensitive, escape-transparent,
  empty-query); the render (reverse injected, visible text preserved, current-vs-other SGR); the
  **interior-reset re-assert** and a **wrap-straddle** case (render piped through `feed_clip_seg` with a
  skip window so the reset lands in the SKIP region — proves reverse resumes at the wrap via the carry
  re-flush); a **bounded-carry** many-match wide-line case; the PT_PLAIN floor (render == src verbatim); and
  rescan/next/prev over the ring + the pending line.

### Design/review notes
- The pre-cut **design review** caught three issues, all folded before implementation: an **EOF busy-spin
  hang** (the modal shadowed the normal EOF teardown → `_tui_search_key` now tears the loop down on
  `KEY_EOF`); a **64-byte carry overflow** (many bare `ESC[27m` match-offs on a wrapped line's off-screen
  prefix would overflow `feed_clip_seg`'s carry → match-off is now a **reset marker + active-role restore**
  that collapses the carry to O(1) and is theme-correct); and **cursor mis-parking** on full repaints
  (`tui_park_cursor` now gates on the search modal → covers SIGWINCH / `/theme` / `/find`-entry). The
  as-built **diff review** raised zero findings.

## [0.18.3] - 2026-07-07

**Live-upgrading fenced-code card — the streamed code appears line-by-line, then snaps to highlighted at
the closing fence.** The long-deferred 0.15.1 "Option C", finally unlocked by 0.18.0's re-renderable feed.
Until now a streamed ```` ```lang ```` block was *withheld*: `mdhl` buffered every interior line and emitted
the whole highlighted block only at the closing fence, so the code was invisible mid-stream (the spinner
covered the gap). Now the interior lines emit **live** (unhighlighted) as they arrive, and at the closing
fence — or on an interrupt / truncated completion — the live rows are **dropped and re-emitted
syntax-highlighted**, an in-place upgrade. TUI-only and **net-result-preserving**: the final feed state is
the identical highlighted block, so the floor is untouched. 910 assertions (+15). Pin **6.4.20**.

### Added
- **Live fenced-code card** (`src/mdhl.cyr`): `_mdhl_block_put` now emits interior lines live when
  `out_mode() == OUT_RING` (`_mdhl_live()`), counting sealed rows in `_mdhl_block_rows` while still buffering
  the interior for the at-close highlight. New `_mdhl_block_close()` performs the upgrade — `feed_drop_last`
  the live rows + `feed_drop_pending` any un-sealed partial, then `_mdhl_block_flush` re-emits highlighted —
  and is wired into both the fence-close branch of `_mdhl_line_done` and `mdhl_finish` (so an interrupted or
  unterminated block upgrades honestly). The **line REPL** (OUT_FD1) keeps the withhold-until-close behavior
  (a terminal it can't rewind); **PT_PLAIN** stays verbatim.
- **Feed drop primitives** (`src/feed.cyr`): `feed_drop_last(n)` removes the most-recent `n` sealed rows
  (clamped to `_feed_count`; slots reused by the next seals); `feed_drop_pending()` discards an un-sealed
  partial line. Both are counter-only — no ring corruption, no OOB — and are dead no-ops off OUT_RING.
- **15 assertions** (`tests/thoth.tcyr`, `test_mdhl_livecard`): the drop primitives (drop-last clamps to 0,
  drop-pending clears the partial); a well-formed block streamed in chunks that split every token/delimiter
  upgrades to exactly `[opener verbatim, interior highlighted, closer verbatim]` with **no leftover live
  rows**; a **regression guard** for an unterminated block whose last interior line has no trailing newline
  (an interrupt) — the live partial must not double with the highlighted re-emit; and a ```` ```text ````
  no-grammar block stays verbatim.

### Fixed
- **Over-clamp guard** (`src/mdhl.cyr`, `_mdhl_block_close`): a single fenced block whose live interior
  exceeds the feed ring (`> FEED_ROWS` logical lines, but under `MDHL_BLOCK_CAP`) evicts the opener/prior
  rows while streaming; `feed_drop_last(_mdhl_block_rows)` would then over-clamp and wipe unrelated ring
  content. The upgrade now runs only when the drop is exact (`_mdhl_block_rows <= feed_count()`); a block
  larger than the ring falls back to leaving its live verbatim rows (unhighlighted). Caught by the pre-cut
  adversarial diff-review.

## [0.18.2] - 2026-07-07

**Maintenance: re-sync the vendored bote-core to 3.0.1 + a toolchain refresh to Cyrius 6.4.20.**
Follows a full-stack MCP-tool investigation that fixed two upstream conformance bugs (bote 3.0.1 wraps
`bote_echo`, daimon 1.3.5 wraps its `libro_*` built-ins, both in MCP content blocks — see those repos'
changelogs). thoth itself needed **no source change** for the tools to work (it was already a correct,
strict MCP client — it honestly reported "no text content" for the non-conformant results); with the spine
fixed, `/call bote_echo`, `/call libro_query`, and the agentic tool loop now render tool output. This cut
just realigns thoth with the released spine + toolchain. 895 assertions unchanged. Pin **6.4.20**.

### Changed
- **Re-synced `src/vendor/bote-core.cyr` to bote 3.0.1** (`scripts/sync-bote.sh`). The vendored bundle is
  bote's `[lib.core]` MCP dispatcher (referenced by the vendored t-ron); bote's `bote_echo` fix was
  server-side (`main_common.cyr`, not in `[lib.core]`), so the only content delta is the embedded
  `_bote_server_version()` string (3.0.0 → 3.0.1) — the dispatcher code is byte-identical. No behavior change.
- **Toolchain pin `6.4.19 → 6.4.20`** (`cyrius.cyml` + `cyrius lib sync`, 70 floor modules, zero content
  change). Clears the drift warning (the wrapper had advanced to 6.4.20) and realigns thoth with the
  bote 3.0.1 / daimon 1.3.5 patches (both now on 6.4.20). All build lanes behave (linux ships, AGNOS
  builds, aarch64 size-gapped, windows IOCP gap, macOS native-runner skip); 895 assertions pass unchanged.

## [0.18.1] - 2026-07-07

**`/theme` recolors scrollback — the 0.18.0 keystone's first payoff. Plus a Cyrius 6.4.19 refresh.**
Because the feed ring now stores role MARKERS (0.18.0) rather than baked SGR, a theme switch already
recolors the whole window: `ui_set_theme` rebuilds the SGR table and the post-dispatch `feed_repaint`
(for `/theme`) / `tui_relayout` (for ⌃T) RE-EXPANDS every stored marker with the new theme. This closes
the **0.10.0 limitation** ("existing feed lines keep their baked colors; `/clear` for a clean window") for
all role-colored text and syntax highlighting — no code change beyond validating it and correcting the
docs. Bundles the **toolchain refresh to Cyrius 6.4.19** (pin-only: `cyrius lib sync` re-vendored the
declared floor subset with **zero content change**; drift cleared). 895 assertions (+5). Pin **6.4.19**.

### Changed
- **`cmd_theme` doc corrected** (`src/commands.cyr`): the switch now recolors existing scrollback (via the
  0.18.0 marker store + the post-dispatch repaint), not just chrome + new output. **Residual, documented:**
  diff-row background TINTS (`ui_bg`) are stored verbatim (not markers), so they do not recolor on a switch
  — a bounded follow-up (the fg text + syntax colors, the bulk of the feed, recolor fully).
- **5 assertions** (`tests/thoth.tcyr`, `test_feed_markers`): paint one stored marker slot under dark then
  light and assert the painted SGR **differs** while the stripped text is identical (`"hi"`) and both are
  colored — proving the same scrollback slot recolors across a theme switch.

### Toolchain
- **Pin `6.4.18 → 6.4.19`** — source-change-free; zero floor-content delta (the 6.4.19 changes were
  elsewhere in the toolchain); clears the drift warning. All build lanes behave (linux ships, AGNOS builds,
  aarch64 size-gapped, windows IOCP gap, macOS native-runner skip).

## [0.18.0] - 2026-07-07

**The re-renderable feed — the ring stores role metadata, SGR is applied at paint. Plus a Cyrius 6.4.18 refresh.**
Opens the 0.18.x line. The feed ring used to store PAINTED bytes (the current theme's concrete SGR baked
into each slot), which is why `/theme` could not recolor scrollback (0.10.0 limit) and why the 0.15.1 live
fenced-code card was deferred. The ring now stores logical text + compact **role MARKERS**, and the painter
**expands a marker to the current theme's SGR at paint time** — with **byte-identical rendered output** for
the current theme (a golden test proves it on both paint paths). This is the architectural keystone; the
payoff (theme-recolor scrollback, the live card, feed search, glyph-width) is the later 0.18.x items.
Bundles the **toolchain refresh to Cyrius 6.4.18** (pin-only: `cyrius lib sync` re-vendored the declared
floor subset with **zero content change** — the 6.4.17/6.4.18 changes were elsewhere; drift cleared). 890
assertions (+15). Pin **6.4.18**.

### Added / Changed
- **Role markers** (`src/feed.cyr`): a marker is `ESC` + a private byte — `0xB0..0xB7` (role 0..7) or
  `0xBF` (reset). To the existing escape scanner a marker is a 2-byte escape, so it is zero visible width,
  copied whole, and never severed — **no scanner change**. `feed_visible_cols` / soft-wrap row math are
  unchanged (a marker is zero-width, exactly like the SGR it replaces).
- **`ui_role_of_sgr`** (`src/ui.cyr`): reverse-maps an SGR escape to its semantic role by an **exact
  whole-string byte match** against the 8 cached role SGR prefixes + the reset (so `ui_reset_fg` `ESC[39m`,
  `ui_bg`, `ui_eol` are never matched — diff-row output stays verbatim + byte-identical). `ui_sgr` itself
  is **unchanged** (the many `emit_raw(ui_sgr(role))` paint-path sites — spinner/tree/rule — that run while
  `OUT_RING` is set must keep getting concrete SGR; the capture happens at store time, not in the emit
  layer).
- **`_feed_pack`** (`src/feed.cyr`): the seal-time reverse-map — rewrites each recognized role/reset SGR to
  its 2-byte marker, preserves `_feed_safe_copy`'s contracts (whole-unit truncation at `FEED_LINE_CAP`,
  drop a severed trailing escape), and **sanitizes** a raw `ESC` + `0xB0..0xBF` in untrusted captured
  output (drops that ESC) so the marker space is **unforgeable** by content.
- **Paint-time expansion** (`feed_clip` + `feed_clip_seg`, both the PAINT phase and the soft-wrap SKIP/carry
  phase): a role marker expands to `ui_sgr(role)`, a reset marker to `ui_reset()`, using the **expanded
  length** in the capacity check; the soft-wrap carry stores the expanded SGR so color continues correctly
  across a wrap. `PAINT_CAP` raised `2112 → 24576` to fit a marker-dense slot's expanded worst case (a
  one-time alloc; the ring is already ~4 MiB).
- **15 assertions** (`tests/thoth.tcyr`, `test_feed_markers`): reverse-map exactness (`ui_reset_fg` stays
  verbatim), packing (a `ui_emit` line stores a 2-byte marker; visible-cols unchanged), the **byte-identical
  golden** on BOTH `feed_clip` and the real paint path `feed_clip_seg`, the collision sanitizer, a non-role
  escape passing through verbatim, and color continuing across a soft-wrap segment boundary.

### Process
- **Two-pass adversarial review** (Workflow): an understand phase confirmed a mode-aware `ui_sgr` would be
  unsafe (paint-path `emit_raw(ui_sgr)` sites) → reverse-map at store; a **design pass** (3 lenses) caught a
  load-bearing blocker (the marker-expand branch is required in feed_clip + both feed_clip_seg phases), the
  `PAINT_CAP` expansion-sizing, the exact-match requirement, and folded a collision sanitizer; a **diff pass**
  (3 lenses, each finding independently adversarially verified) surfaced one should-fix (add a
  `feed_clip_seg` byte-identical golden — the real paint path) and otherwise **zero defects**. **The live
  render verifies on a real tty (`--tier=rich`); the byte-identical property is harness-proven.**

## [0.17.4] - 2026-07-07

**Turn interrupt — Esc aborts a streaming turn without exiting the session. Closes the 0.17.x line.**
Pressing **Esc** during a streaming turn (plain or agentic) now stops it cleanly: the partial output stays
in the feed with an honest `— interrupted` marker (never presented as a complete answer), the conversation
history stays consistent, and control returns to the composer — where before, only Ctrl-C (which tears down
the whole session) could stop a runaway turn. TUI-only and Linux-gated (the poll uses termios ioctls that
are `#ifdef CYRIUS_TARGET_LINUX`); the REPL/piped/one-shot floor is **byte-identical** by construction.
875 assertions (unchanged — the cut is terminal I/O + turn-loop integration with no meaningful new pure
seam; verified by the two-pass review + live tty). Pin **6.4.16**.

### Added
- **`intr_*` interrupt module** (`src/tui.cyr`): `intr_reset` (per-turn), `intr_arm`/`intr_disarm`
  (per-stream — install/restore a non-canonical, non-blocking `VMIN=0/VTIME=0` termios so a lone Esc is
  readable while a turn runs in cooked mode; **gated on `out_mode()==OUT_RING`** so only the TUI capture
  path ever touches the terminal), `intr_poll` (drain pending stdin per SSE frame; any Esc → set the flag),
  `intr_pending`, and `intr_note` (the feed-only marker). arm/disarm use a PRIVATE saved-termios buffer
  and never touch darshana's raw-mode bookkeeping, so `tui_run_line`'s post-dispatch `tty_raw(0)` still
  re-enters the TUI cleanly. The ioctls are `#ifdef CYRIUS_TARGET_LINUX`; off Linux the whole thing
  no-ops (no interrupt), matching darshana's own termios gating.
- **Streaming abort wiring**: both SSE callbacks (`_hoosh_sse_cb`, `_agent_sse_cb`) call `intr_poll()` and
  `return 0` on Esc (sandhi stops the stream cleanly). The stream wrappers (`_hoosh_stream_turn`,
  `_agent_iter_stream`) bracket the stream with `intr_arm`/`intr_disarm` and, on `intr_pending()`, land the
  partial: `hoosh_send`'s existing "append the accumulated reply if non-empty, else roll back the user
  turn" branch already keeps a consistent user+assistant pair; `agent_turn` gains a new **interrupted
  outcome (kind 4)** that appends the partial (or pops the user turn) and ends the loop — deliberately
  *keeping* the partial (unlike the max-iters branch, which clears it).

### Fixed / Process
- **Blocker caught in the design pass** (folded before code): `agent_turn`'s round dispatch was three bare
  `if`s; a non-returning `kind==4` arm would have fallen through into the `k==1`/`else` block and
  double-appended (or, with no content, double-popped) history. The dispatch is now a single
  `if/elif/elif/elif/else` chain so exactly one arm runs.
- **Documented limitations** (honest, by design): interrupt is **streaming-only** — a blocking turn
  (`[hoosh].stream=false`) is one synchronous POST and is not interruptible mid-flight. The Esc poll runs
  per SSE frame, so a **stalled** stream (gateway connected but sending nothing) is only interruptible
  when the next frame arrives or sandhi's read timeout fires. An Esc pressed during tool execution (cooked
  mode) lands at the next streaming frame. An aborted turn's token/cost may be incomplete (the trailing
  usage frame is skipped — omit-until-seen). All announced, never faked.
- **Two-pass adversarial review** (Workflow): an understand phase mapped the streaming/agent/terminal/
  history mechanics; a **design pass** (3 lenses) caught the dispatch blocker + the stalled-stream limit;
  a **diff pass** (3 lenses, each finding independently adversarially verified) returned **zero findings**.
  **The live interrupt behavior verifies on a real tty (`--tier=rich`), not the harness.**

## [0.17.3] - 2026-07-07

**OSC 52 clipboard copy — `/copy` writes the last model reply to the system clipboard.**
Continues the 0.17.x input-completeness line. `/copy` base64-encodes the last reply and writes an OSC 52
set-clipboard escape (`ESC ] 52 ; c ; <base64> BEL`) straight to the terminal — a byte write, no
fork/exec/dup2, so it **works on AGNOS and over SSH** (the AGNOS lane builds it). Best-effort by nature
(OSC 52 is fire-and-forget — a terminal may ignore it or a tmux/screen wrapper may swallow it, and we can't
read back success), so the announcement never asserts it landed. REPL + TUI; gated on a real terminal
(`ui_isatty(1)`) so piped/CI/one-shot output is never polluted with the escape. 875 assertions (+3). Pin
**6.4.16**.

### Added
- **`/copy` command** (`src/commands.cyr`, `cmd_copy`): reads `hoosh_last_reply()` (the accumulator,
  bounded by `HOOSH_ACC_CAP` = 64 KiB, so no truncation is needed), base64-encodes it with
  `bayan_base64_encode`, and writes `ESC ] 52 ; c ; <base64> BEL`. The escape goes to fd1 via `emit_raw` +
  a raw `SYS_WRITE` **write-all loop** (a single tty write can short-write an ~87 KB payload), which bypass
  the `OUT_RING` feed sink (an escape is terminal control, not feed text — the same path the kitty/mouse
  enable escapes use); the announcement uses the normal sink so it lands in the feed / stdout. Guards: an
  empty reply → "nothing to copy yet"; a non-tty stdout → "clipboard copy needs a terminal"; a failed
  write → an honest failure note. `CMD_COPY` wired through `classify_input` / `_dispatch_d`, a `/help` line,
  and the TUI slash palette (`/copy`). BEL (not ST) terminates the OSC — the more widely accepted form.
- **Not t-ron-gated** — `/copy` only SETS the clipboard (never emits an OSC 52 query to READ it) with
  content the user can already see, the same ungated display class as `/read`; no file/exec/network surface.
- **3 assertions** (`tests/thoth.tcyr`): `/copy` → `CMD_COPY` in `test_classify`; the slash-palette counts
  (`/c` → 3 = /call+/clear+/copy, `/co` → 1, `/copy` → 1). The OSC 52 emit + clipboard are live-tty verified.

### Process
- **Two-pass adversarial review** (Workflow): a **design pass** (2 lenses — correctness/routing, integration/
  security/tests) returned no blockers and confirmed the escape correctly bypasses `OUT_RING` to fd1, the
  base64 length formula and write-all loop, and the no-t-ron/security posture; it folded a should-fix (do
  BOTH palette edits — `SLASH_N`→17 and the `_slash_name` branch — and update the `/c` count) and a nit
  (gate on `ui_isatty(1)`, matching the tier probe, rather than `tty_isatty` — they can disagree on AGNOS).
  A **diff pass** (2 lenses, each finding independently adversarially verified) returned **zero findings**.
  **The live clipboard behavior verifies on a real tty (`--tier=rich` or the line REPL), not the harness.**

## [0.17.2] - 2026-07-07

**SGR mouse — wheel scrolls the feed, click focuses the composer/tree, a tree-row click selects/expands.**
Continues the 0.17.x input-completeness line. The T2 TUI now enables SGR mouse reporting (`CSI ?1000h` +
`CSI ?1006h`) on enter (disabled on every exit, paired with the kitty/bracketed-paste push/pop) and decodes
`ESC[<Cb;Cx;Cy(M|m)` events: the wheel scrolls the feed (in any focus), a left-click in the file-tree pane
selects the node under the cursor (a directory toggles expand/collapse, a file just selects) and focuses the
tree, and a click anywhere else focuses the composer. Pure decode + the existing scroll/focus/tree seams;
TUI-only, so the line REPL / piped / one-shot / CI floor is **byte-identical** by construction (every new
symbol lives only in `src/tui.cyr`). 872 assertions (+11). Pin **6.4.16**.

### Added
- **Decode** (`src/tui.cyr`): new `KEY_MOUSE`. `tui_read_key` branches on the `ESC[<` private prefix to
  `_tui_read_mouse`, which reads `Cb;Cx;Cy` + the final `M`/`m` (until the terminator or EOF) and calls the
  pure `_tui_mouse_decode(cb, final)`: a wheel (button bit 64) maps buttons 0/1 to `KEY_SCROLL_UP`/`_DOWN`
  (reusing the existing feed-scroll arm — so the wheel scrolls the feed in any focus) while a horizontal
  wheel (66/67) is ignored; a **left-button press** (`cb & 3 == 0`, not motion, final `M`) becomes
  `KEY_MOUSE` with the coords stashed; release (`m`), middle/right, and motion are ignored. The normal CSI
  path (arrows, `~`, kitty CSI-u, paste) is untouched — `ESC[<` occurs for no other key.
- **`_tui_mouse_click`** (`src/tui.cyr`): a left-click in the tree pane (shown; within columns `[1, tw]`
  and the feed-band rows) maps the screen row to the tree node via the SAME `_ftree_scroll_first` geometry
  the painter uses (`li = first + (row - feed_top)`), `ftree_set_sel`s it, and — for a directory — toggles
  expand/collapse (`tui_relayout`, the visible row count changed); a file just moves the selection; a click
  elsewhere focuses the composer. Wired as a `tui_loop` dispatch arm placed before the `FOCUS_TREE` branch
  so a click sets focus regardless of the current focus.
- **`tui_mouse_enable`/`tui_mouse_disable`** (`CSI ?1000h?1006h` / `?1006l?1000l`), wired into the
  `tui_loop` enter/teardown next to the kitty/bracketed-paste pair — balanced on every exit so the terminal
  is never left in mouse-reporting mode after thoth quits. A terminal that ignores the mode sends no events
  (degrades to no mouse). Trade-off (documented): while mouse mode is on the terminal routes clicks to thoth,
  so native click-drag selection in the feed is intercepted — Shift+drag bypasses it in most terminals.
- **11 assertions** (`tests/thoth.tcyr`, `test_tui`): the pure `_tui_mouse_decode` across wheel up/down
  (with and without modifier bits), horizontal-wheel ignored, left press → click, release/middle/right/
  motion/no-terminator → ignored.

### Process
- **Two-pass adversarial review** (Workflow): a **design pass** (3 lenses — decode, click-mapping, integration)
  returned no blockers and folded two decode nits (drop the reader byte-cap → read to the `M`/`m` terminator
  so an over-long report can't desync stdin; gate the wheel strictly to buttons 0/1 so a horizontal wheel is
  ignored rather than scrolling vertically). A **diff pass** (3 lenses, each finding independently adversarially
  verified) returned **zero findings**. **The live mouse behavior verifies on a real tty (`--tier=rich`), not
  the harness** — the unit tests cover the pure decode; the reader + click mapping are live-tty verified (like
  the rest of the tree interaction).

## [0.17.1] - 2026-07-07

**Word-wise composer editing — readline-basics parity in the raw-mode composer.**
Continues the 0.17.x input-completeness line. The T2 composer gains **word motion** (Ctrl/Alt-Left/Right,
plus Alt-b/Alt-f), **Ctrl-W** (delete the word before the cursor), and **Ctrl-K** (kill from the cursor to
end of line). All the new logic is pure and unit-tested; TUI-only, so the line REPL / piped / one-shot / CI
floor is **byte-identical** by construction (every new symbol lives only in `src/tui.cyr`). 861 assertions
(+36). Pin **6.4.16**.

### Added
- **Pure word ops** (`src/tui.cyr`, before `led_feed`): `_led_is_wsep` (a word separator is space or
  newline — punctuation is a word char, the WERASE/bash convention shared by motion and Ctrl-W);
  `_led_word_left`/`_led_word_right` (the word-boundary index either side of the cursor over the flat
  buffer, crossing embedded newlines; the `i > 0` term is FIRST in every leftward loop so `&&`
  short-circuits before the `load8` — no OOB read at column 0); `_led_delword` (Ctrl-W: delete
  `[word-start, cursor)` via the same bounded shift idiom as backspace); `_led_kill_eol` (Ctrl-K: kill to
  end of the current logical line, or, when already at end-of-line, delete the newline to join the next
  line — the emacs/readline semantics; a no-op at the buffer end). Wired into `led_feed` alongside the
  existing motion/delete keys (all `ACT_NONE`, so word ops never submit).
- **Decode** (`src/tui.cyr`): four new keys `KEY_WORD_LEFT`/`KEY_WORD_RIGHT`/`KEY_DELWORD`/`KEY_KILL_EOL`.
  `_tui_csi_final` routes a modified Left/Right arrow (`CSI 1;<mod>C/D` with `mod >= 3`, i.e. any Ctrl or
  Alt combo) to word motion while plain (`-1`) and Shift (`2`) stay ordinary arrows (no regression);
  `tui_read_key` maps the control bytes Ctrl-W (23) and Ctrl-K (11), and the ESC-prefix Alt-b/Alt-f
  (`ESC b`/`ESC f`) to word motion; `_tui_kitty_u` decodes the kitty CSI-u forms (Ctrl-W `119;5`,
  Ctrl-K `107;5`, Alt-b `98;3`, Alt-f `102;3`) so the bindings work under the kitty keyboard protocol too.
- **36 assertions** (`tests/thoth.tcyr`, `test_tui`): the CSI/kitty decode (including the no-regression
  plain/Shift-arrow cases and that Ctrl-B `98;5` is not shadowed by Alt-b), word motion over
  `"foo bar baz"` (including the column-0 no-op and multi-space runs, punctuation-as-word-char), Ctrl-W
  mid-buffer and **across a newline** (asserting `led_lines()` drops 2→1 — the reflow path), Ctrl-K
  kill-to-eol / buffer-end no-op / **end-of-line join** (2→1), and every word op as a bounds-safe no-op on
  an empty buffer.

### Process
- **Two-pass adversarial review** (Workflow). A **design pass** (3 lenses — editor/bounds, decode, integration)
  folded two should-fixes before code: the leftward word scan must place `i > 0` first so `&&` short-circuits
  before the backward `load8` (else an OOB read on word-left from column 0), and the test plan must cover the
  two height-changing (reflow) cases (delete/kill removing a newline). It also prompted broadening the arrow
  modifier gate to `p2 >= 3` (any Ctrl/Alt combo) rather than exact `5`/`3`. A **diff pass** (3 lenses, each
  finding independently adversarially verified) returned **zero findings**. **Live behavior verifies on a real
  tty (`--tier=rich`), not the harness** — the unit tests + review cover the pure logic + decode.

## [0.17.0] - 2026-07-07

**Bracketed paste — a multi-line paste lands in the composer instead of submitting at the first newline.**
Opens the 0.17.x input-completeness line. In the T2 TUI the raw-mode composer mapped both LF and CR to
`KEY_ENTER`, so pasting a stack trace or a code block fired a turn on line 1 and stranded the rest. thoth
now enables the terminal's bracketed-paste mode (`CSI ?2004h`) on TUI enter (disabled on every exit,
paired with the kitty push/pop), decodes the `ESC[200~` … `ESC[201~` brackets, and inserts the whole
paste into the composer as literal text. TUI-only — the line REPL / piped / one-shot / CI floor is
**byte-identical** (verified: `--help`/piped paths emit zero `?2004`/ESC bytes; every paste symbol lives
only in `src/tui.cyr`). 825 assertions (+19). Pin **6.4.16**.

### Added
- **`KEY_PASTE` + `_tui_csi_final` decode** (`src/tui.cyr`): the existing unified CSI parser already
  reduced `ESC[200~` to `_tui_csi_final(126, 200, -1)` (previously ignored); it now returns the new
  `KEY_PASTE`. The end marker `ESC[201~` and the legacy `5~`/`6~` page keys are untouched.
- **`_tui_paste_slurp` — the paste-body reader** (`src/tui.cyr`, I/O, live-tty verified): once `KEY_PASTE`
  is decoded (the fd sits at the first content byte), reads stdin a byte at a time into a lazily-alloc'd
  `_paste_buf` until the `ESC[201~` end marker (or EOF). A byte-wise marker matcher flushes a broken
  partial match back as literal content and re-anchors on `ESC` (the marker's only self-restart), and the
  end marker is consumed but not buffered. Bounded through a single capped writer (`_paste_commit`,
  `PASTE_CAP` = 4096 == `COMPOSER_CAP`): over-cap content is dropped but the stream is still consumed to
  the marker, so a large paste never desyncs the input.
- **`led_paste(src, len)` — the paste filter + insert** (`src/tui.cyr`, PURE, unit-tested): inserts the
  slurped buffer at the cursor by reusing the tested `led_feed` path one byte at a time. Filter: LF/CR
  (and CRLF) collapse to a single `\n`; a tab becomes one space; printable ASCII plus high/UTF-8 bytes
  (≥ 128) are kept; **ESC, every other C0 control, and DEL (127) are dropped** — so a paste can never
  inject a terminal escape sequence into the composer render and no control byte ever enters the buffer
  (the composer stays byte == column). It never submits (only `KEY_NEWLINE`/`KEY_CHAR`, both `ACT_NONE`);
  a pasted leading `/` does not dispatch (`tui_palette_active` is a derivation of the buffer, not a flag,
  and any pasted space/newline makes it inactive).
- **`tui_bpaste_enable`/`tui_bpaste_disable`** (`src/tui.cyr`): `CSI ?2004h`/`CSI ?2004l`, wired into the
  `tui_loop` enter/teardown next to the kitty enable/disable, balanced on every exit path (the two early
  `return repl_loop()` paths run before alt-screen enter, so paste mode is never set on them). A terminal
  that ignores the mode never sends the brackets, so paste degrades to the legacy Enter-per-newline
  behavior. The `KEY_PASTE` loop arm inserts the buffer and reflows the composer (a > 8-line paste clamps
  to `COMPOSER_MAX_ROWS` and scrolls internally); it is a composer-focus action (a paste while the tree is
  focused is a no-op — the body was already consumed, so no desync).
- **19 assertions** (`tests/thoth.tcyr`, `test_tui`): the `ESC[200~`→`KEY_PASTE` / `ESC[201~`→`KEY_NONE`
  decode (legacy `5~` unshadowed) and the pure `led_paste` filter — LF/CRLF/lone-CR/trailing-CR newline
  collapse, ESC+BEL dropped while `[31m` survives as literal text (no escape injection), DEL dropped,
  tab→space, insert-at-cursor, and an over-`COMPOSER_CAP` paste bounded at `COMPOSER_CAP-1` (no OOB).

### Process
- **Two-pass adversarial review** (the standing discipline). A **design pass** (4 perspective-diverse
  lenses — bounds, protocol, floor/security, Cyrius-integration — before any code) returned no blockers
  and folded two should-fixes: the partial-marker flush must route through the capped writer (else a
  near-miss at the cap boundary could write up to 4 bytes past the buffer), and tab is converted to a
  space rather than kept literal (keeps the composer strictly printable + byte == column, making the
  "no control byte enters the composer" invariant literally true). A **diff pass** (4 lenses, each finding
  independently adversarially verified) returned **zero findings**. **The live TUI paste behavior verifies
  on a real tty (`--tier=rich`), not the harness** — the unit tests + review cover the pure logic + decode.

## [0.16.1] - 2026-07-07

**Toolchain refresh to Cyrius 6.4.16 (bayan TOML array getter + aarch64 trig polyfills).**
Maintenance: pin `6.4.11 → 6.4.16` (`cyrius.cyml` + `cyrius lib sync` — 70 floor modules; two changed
content, the rest byte-identical). No thoth source-logic change; **806 assertions pass unchanged**; all
lanes behave (linux ships, AGNOS builds git natively, aarch64 size-gapped at 17.06/16 MiB, windows IOCP
gap). Clears the pin-drift warning (the wrapper cycc had already advanced to 6.4.16). Pin **6.4.16**.

### Changed
- **Pin `6.4.11 → 6.4.16`.** `cyrius lib sync` re-vendored the 70-module declared floor subset; only two
  modules changed content, both **additive** — no existing thoth path is affected:
  - **`lib/bayan.cyr` 1.0.4 → 1.1.0** — bayan gains a **TOML array-VALUE getter**: `key = [a, b, c]` is
    captured verbatim and decomposed on demand via `bayan_toml_array_parse` / `bayan_toml_get_array`
    (the scalar-array counterpart to `[[section]]` arrays-of-tables), plus a multi-line-array parse fix
    (literal `'` quotes and `#` comments inside a bracketed value no longer truncate it). This **lifts
    the constraint the 0.16.0 `shell` tool worked around** — the `[shell.deny]`/`[shell.allow]` glob
    lists are modelled as `label = "glob"` sections *because* "bayan had no TOML-array getter." That
    workaround is now removable; it is left as a scheduled cleanup (a config-surface change earns its own
    slice + review), not folded into this source-change-free refresh.
  - **`lib/math.cyr`** — new **aarch64 `f64_sin` / `f64_cos` polyfills** (Taylor range-reduction; x86
    keeps native `fsin`/`fcos`). Purely additive; thoth invokes no trig, and x86/AGNOS codegen is
    unchanged. Does **not** shrink the aarch64 binary, so that lane stays size-gapped (unrelated cap).

## [0.16.0] - 2026-07-06

**The model-invokable `shell` tool, with protections — plus a toolchain refresh to Cyrius 6.4.11.**
The backing model can now propose a shell command during an agentic turn; thoth runs it locally under
a wall-clock timeout, captures the combined stdout+stderr, and feeds a bounded result back into the
loop. It mirrors the `memory_write` local-tool shape (advertised only when opt-in `[shell].enabled` and
the target can capture, dispatched in the serial executor, never forwarded to daimon) and is gated at a
single t-ron choke point under the **distinct reserved name `thoth_shell`** — separate from `thoth_run`
(the human `/run`), so a policy can permit the operator's own shell while independently denying the
model's. Opt-in and off by default. [ADR-0014](docs/adr/0014-model-shell-tool-local-posix-gated.md).
806 assertions (+40). Pin **6.4.11**.

### Added
- **`src/shell.cyr` — the `shell` agentic tool.** `shell_run_tool({"command":…})` parses the command,
  runs a **local `[shell.deny]`/`[shell.allow]` glob filter BEFORE t-ron** (so a deny-list holds even
  with no `[tron].policy`: deny wins; a non-empty allow-list is default-deny), then the `thoth_shell`
  t-ron gate (the raw command passed as the JSON-escaped scanned payload), then a bounded, timed
  capture; it NUL-terminates + scrubs interior NULs→spaces, formats a result with an exit/timeout/
  truncation footer, and audits every proposed + executed command (`log_begin("shell")`, exit + byte
  count, never the output). Advertised via `agent_tools_add_shell` after `agent_tools_add_memory`.
- **`src/exec.cyr` — `exec_shell_capture` (timed, output-capturing shell exec).** Copies
  `lib/regression.cyr`'s proven pattern (child stdout+stderr → a `/tmp/thoth_sh_<pid>_<ctr>` temp file
  with `O_CREAT|O_EXCL|O_WRONLY`, a `WNOHANG`-poll-with-deadline, `SIGKILL` + blocking reap, then
  `file_read_all` + unlink) — combining capture and timeout so a runaway command is killed with its
  partial output preserved and no pipe-fill deadlock. `shell_supported()` reports POSIX capability.
- **`[shell]` config** (`src/config.cyr`): `enabled` (default off), `timeout_ms` (default 30 s, clamped
  10 min), `max_output` (default 64 KiB, clamped 1 MiB), and `[shell.deny]`/`[shell.allow]` glob
  tables loaded as sections of `label = "glob"` pairs (bayan has no TOML-array getter). A `/state`
  `shell` row (omitted when off) showing timeout / cap / deny+allow counts, and honest "gated on
  daimon" / "unsupported on this target" lines.

### Security
- **`thoth_shell` is a distinct t-ron reserved name** from `thoth_run` — the human-vs-model trust split
  is real: a policy can allow `/run` and deny/flag/rate-limit the model's shell (or vice-versa). One-shot
  is fail-closed (the confirm denies). The deny/allow globs are a **coarse pre-filter, explicitly NOT a
  sandbox** (a shell can `cd`/chain/decode around a string glob) — stated honestly everywhere; real
  containment is default-off + the operator's trust decision + the t-ron policy + OS confinement.

### Portability / floor
- **POSIX only, degrade closed.** The raw-syscall capture is compiled out on AGNOS (no `/bin/sh -c`, no
  `WNOHANG`) and Windows (`#ifndef CYRIUS_TARGET_AGNOS`/`_WIN`, mirroring `lib/process.cyr`); the tool
  is **not advertised** there and `/state` announces it — never faked. The AGNOS build stays clean.
- **Byte-identical floor when disabled** (the default): `agent_tools_add_shell` returns the tools length
  unchanged (zero writes), no `/state` row, no request-body delta. A hallucinated/un-advertised `"shell"`
  call is neither executed **nor** forwarded to daimon (matched unconditionally in `_agent_round_has_local`
  → serial dispatch re-checks enabled+supported → honest not-enabled string).

### Toolchain
- **Refresh Cyrius `6.3.41 → 6.4.11`** (`cyrius.cyml` pin + `cyrius lib sync` — 14 floor modules changed);
  clears the toolchain-drift + shadow-lib warnings. No source change from the refresh; the existing 766
  assertions pass unchanged on 6.4.11 before the feature. `aarch64` stays best-effort size-gapped (the
  pre-existing 16 MiB output cap, unchanged); Windows stays on its pre-existing `SYS_EPOLL_CREATE1` gap.

### Tests
- `test_shell` (+40): config scalars + clamps, the `[shell.deny]`/`[shell.allow]` loader, the glob
  verdict (deny-wins / allow-list default-deny / empty-allow allow-through), `shell_run_tool`'s pre-gate
  returns (parse/blank/deny), and the real `exec_shell_capture` (capture, exit code, merged stderr,
  timeout + partial output, over-cap truncation) plus the advertise-off floor.

## [0.15.1] - 2026-07-03

**Markdown fenced code blocks in the reply are now syntax-highlighted.**
The model's reply is markdown; where `/read` (0.8.4) and diff bodies (0.8.5) already colour
source, a ` ```bash ` / ` ```python ` / `~~~c` block in an answer now renders syntax-highlighted
in the TUI feed — reusing the SAME coverage-guarded highlighter (`_hl_span`) with zero changes.
New `src/mdhl.cyr`; [ADR-0013](docs/adr/0013-reply-code-highlighting-block-buffered.md). 766
assertions; pin **6.3.41**.

### Added
- **`src/mdhl.cyr` — a fenced-code highlighter for the reply feed.** A line-assembling fence
  state machine in front of all four reply-emit paths (hoosh/agent × blocking/streaming). It
  buffers each fenced block until its closing fence, then highlights the **whole block in one
  `_hl_span` pass** (so multi-line strings / block comments colour correctly), emitting fence
  delimiters and prose verbatim. Handles ` ``` ` and `~~~` fences, indented (≤3) fences,
  longer-run / CRLF / unterminated fences, and mixed fence types. Fence info-strings map to
  vyakarana grammar names via a small alias-first table (`bash`/`sh`→`shell`, `py`→`python`,
  `js`→`javascript`, `rs`→`rust`, `c++`→`cpp`, …); every canonical name falls through, and
  `_hl_span` self-heals an unknown grammar to verbatim. `text`/`plain`/`diff`/… deliberately
  stay uncoloured. Wired via a new `_hoosh_print_reply` (blocking) + `mdhl_feed`/`_reset`/
  `_finish` (streaming); error bodies keep `_hoosh_print_str` (never highlighted).

### Streaming behaviour
- A fenced block is **withheld until its closing fence** arrives, then appears highlighted at
  once (correctness: the whole block reaches one tokenizer; the spinner covers the gap; prose
  is unaffected). Because a fence is a whole-line construct, TUI text renders **line-by-line**
  rather than character-by-character — this removes per-character flicker (complementing the
  0.15.0 throttle) but is a behaviour change. The fully-live "upgrade the block to a
  highlighted card in place" is deferred to its own cut (it must re-render sealed feed rows).

### Floor
- **Byte-identical.** At `PT_PLAIN` (piped / one-shot / CI / `NO_COLOR`) `mdhl_feed`/`mdhl_reply`
  are a strict `emit_n` pass-through and `mdhl_finish` is a no-op — same bytes, same order, once.
  The raw reply accumulator (`_hoosh_acc`) is untouched, so history / `--json` / `-o` read the
  RAW reply. Proven by a property test: `strip_sgr(output) == input` (never drops/reorders a byte).

### Tests
- `test_mdhl_tag_map` / `test_mdhl_fence` / `test_mdhl_render` / `test_mdhl_stream` (+52): the
  tag→grammar map, the fence open/close/info scanners, the end-to-end render (PT_PLAIN floor =
  0 escapes; PT_ANSI = code coloured + delimiters verbatim + SGR-strip coverage), and streaming
  (byte-at-a-time chunk-split invariance; unterminated-fence flush with no phantom closer). The
  colour on screen is live-verified on a real tty (`--tier=rich`).

## [0.15.0] - 2026-07-03

**Smoother streaming — coalesce per-chunk feed repaints onto a frame budget.**
Opens the 0.15.x streaming-polish line (0.15.1 will add markdown fenced-code highlighting on top).
At 80–150 tok/s the TUI feed was repainting on **every** SSE delta — 100+ full repaints/sec — which
thrashes the pending line + spinner and can outrun the terminal (visible tearing / "splash"). This
decouples paint rate from token rate: `feed_stream_tick` now coalesces repaints onto a
`STREAM_FRAME_MS` (33 ms, ~30fps) budget. It is **throttling, not a typewriter delay** — content is
never held back (the chunk's bytes are already in the ring from the emit that ran before the tick;
the model is not slowed), only the intermediate PAINT rate is capped. 714 assertions; pin **6.3.41**.

### Changed
- **`feed_stream_tick` (`src/tui.cyr`) coalesces streamed repaints.** New pure
  `_stream_should_paint(now, last)` decides whether a chunk arriving at `now` (ms) should repaint,
  given the last paint at `last`: repaint at most once per `STREAM_FRAME_MS`; an intra-budget tick is
  dropped (the bytes are already captured). `clock_now_ms` is monotonic, but a backward step
  (`now < last`) **fails open** (paints) rather than stalling. The spinner now advances only on
  painted frames, so at high throughput it animates at a human ~30fps instead of a blur; at
  < 30 tok/s every tick still paints (unchanged cadence). `spin_begin` resets the paint clock so the
  **first** streamed chunk of every turn paints instantly (no first-token latency).
- No content can be stranded: the guaranteed post-dispatch `feed_flush_pending` + `feed_repaint`
  (`src/tui.cyr` run-line, ~1045) always lands the final state after the stream ends, on every exit
  path (success / error / early return).

### Floor
- **Byte-identical.** `feed_stream_tick` still early-returns off `OUT_RING`, so the line REPL / piped
  / one-shot / CI floor never enters the throttle — the change is TUI-only by construction. The
  reply accumulator (`_hoosh_acc`), history, `--json`, and `-o` are untouched (paint timing only).

### Tests
- `test_stream_throttle` (+7): the frame boundary (dt 0/32 coalesce, 33/large paint), the fail-open
  backward-clock step, and the first-tick (last=0) instant paint. The paint itself is I/O
  (live-verified on a real tty via `--tier=rich`, not the harness).

## [0.14.1] - 2026-07-03

**Agentic vertical now completes end-to-end — hoosh 2.4.12 resolves the tool-continuation 502.**
Consumes the upstream hoosh fix for 0.14.0's finding **(1)**. No thoth source-logic change; the
change is in the consumed spine (hoosh), re-verified live. 707 assertions pass.

### Resolved (upstream)
- **hoosh tool-continuation `502` → fixed in hoosh 2.4.12.** The 0.14.0 vertical proved every hop
  except the *completion* of an agentic loop: hoosh returned `502 "provider backend unreachable"` on
  the tool-continuation turn (an assistant `tool_calls` message + a `role:"tool"` result). Root cause
  was in hoosh — its Anthropic request-builder copied the OpenAI tool messages verbatim instead of
  translating them into `tool_use` / `tool_result` content blocks (a request-build error
  misclassified as a transport error). hoosh **2.4.12** translates them; the loop now completes.
  thoth needed no change — it already emitted OpenAI-shape tool messages correctly and consumes hoosh
  over HTTP.

### Verified (live vertical — hoosh 2.4.12 + daimon + bote 3.0.0 + thoth)
- **Full loop CLOSES**: a one-shot agentic turn (`thoth '…use fs_write…'`) runs
  thoth → hoosh (`claude-opus-4-8`) → tool call → t-ron `allow` → daimon → bote 3.0.0 `fs_write`
  (file written under `BOTE_FS_ROOT`) → result fed back → **hoosh returns the final summary turn** →
  thoth prints it and **exits 0**. Previously the continuation turn 502'd and one-shot exited 1 with
  empty stdout despite the tool having executed. Streaming also restores the closing summary that
  had come back empty.

### Notes
- **Requires hoosh ≥ 2.4.12** for agentic tool loops on Anthropic-backed models (earlier hoosh 502s
  on the tool-continuation turn). No change to non-agentic turns. thoth pin unchanged (6.3.41);
  vendored bote-core unchanged (3.0.0); 707 assertions unchanged.
- 0.14.0's findings **(2)** (bayan inline-comment config parse) and **(3)** (bote `bote_echo` sample
  tool returns a bare `{}`) are unchanged — both are upstream quirks, neither blocks the vertical.

## [0.14.0] - 2026-07-03

**Vendored bote 2.7.7 → 3.0.0 (MCP-protocol refresh) + a full vertical integration test.** Refreshes
the in-process MCP-protocol bundle to bote 3.0.0 (a major upstream bump — minor here) and exercises
the whole thoth → hoosh → daimon → bote stack live. No thoth source-logic change; 707 assertions pass.

### Changed
- **Vendored bote-core `2.7.7 → 3.0.0`** (`src/vendor/bote-core.cyr`; `scripts/sync-bote.sh`
  default tag → `3.0.0`). bote 3.0.0's breaking changes are all in its HTTP-server/full-bundle
  surface (session-less→404, `listChanged` notifications); the `[lib.core]` dispatcher bundle thoth
  vendors — used only to satisfy the vendored t-ron's dispatcher references — stays API-compatible
  (thoth builds clean, no undefined/arity errors, 707 tests).
- **`scripts/stack.sh`**: the generated `thoth.cyml` no longer puts an inline `#` comment on the
  `stream = false` value line (see the bug note below) — comments go on their own line.

### Integration test (live vertical — hoosh + daimon + bote 3.0.0 + thoth)
- **PROVEN end-to-end**: stack up (hoosh :8088 / daimon :8090 / bote 3.0.0 :9000); `thoth /tools`
  lists daimon's registry (fs_mkdir/write/read + bote_echo); `thoth /call` round-trips a tool
  (t-ron `allow` → daimon → bote 3.0.0 → executed); and an **agentic turn** runs the full loop —
  thoth → hoosh(Opus) → tool-call → t-ron → daimon → bote 3.0.0 `fs_write` **executed** (file
  written) + result parsed.
- **Findings** (none in thoth's git-producer / spine code): **(1)** the agentic loop can't COMPLETE
  — hoosh returns **HTTP 502 "provider backend unreachable"** on the tool-continuation turn (assistant
  `tool_calls` + `tool` result messages); simple + repeated calls succeed, so it's specific to the
  tool-continuation shape (a hoosh OpenAI→Anthropic tool-message translation bug, **filed on hoosh's
  roadmap** with a minimal repro). **(2)** a **bayan** inline-comment config bug — `key = val # note`
  is read with the comment attached, so thoth's `_cfg_*` mis-parse it (this is why `stream = false #…`
  read as streaming); worked around in stack.sh, root cause is bayan. **(3)** bote's sample
  `bote_echo` returns a bare `{…}` (not MCP content blocks) so `/call bote_echo` shows "no text
  content" — the real fs tools return proper content blocks; a bote sample-tool quirk.

### Notes
- 707 assertions unchanged. Pin unchanged (6.3.41). Requires bote-core ≥ 3.0.0 (`sync-bote.sh 3.0.0`).

## [0.13.2] - 2026-07-03

**Toolchain refresh to Cyrius 6.3.41 (globals cap raised) + a detached-HEAD test fix (CI green).**
Maintenance: pin `6.3.38 → 6.3.41` (`cyrius.cyml` + `cyrius lib sync` — 70 floor modules). No thoth
source-logic change; 707 assertions pass; all lanes behave (linux ships, AGNOS builds git natively,
aarch64 size-gapped, windows IOCP gap).

### Changed
- **Pin `6.3.38 → 6.3.41`.** Clears the drift warning. 6.3.41 **raised the `max 1024 initialized
  globals` per-compilation-unit cap** (the ceiling that forced sit's read profile + sankoch's zlib
  profile). Those lean profiles are **kept** — they're worthwhile on their own (smaller bundles, less
  dead code); the raised cap just means consumers are no longer *forced* into them, not that thoth
  should revert to the full bundles.

### Fixed
- **`test_git` is now detached-HEAD-robust** — CI checks out a bare SHA (detached HEAD), where a
  present repo has no named branch and `git_branch()` returns the `"?"` sentinel; the 0.13.0 test
  wrongly assumed a present repo always has a named branch and failed CI. It now asserts a real branch
  only when attached, and the sentinel when detached (the UI already rendered `(detached)` via
  `git_detached()` — production was never wrong, only the test). 707 assertions unchanged.

## [0.13.1] - 2026-07-03

**Refold the git producer onto patched sit + sankoch — drop two of the three vendor
workarounds.** 0.13.0 shipped the git producer with three thoth-side patches on its vendored
deps; two are now root-caused upstream and gone. No behavior change — same `/git`, `/state`,
status-bar git; a cleaner, current-tracking dependency surface.

### Changed
- **sankoch: full 2.2.5 pin → the 2.4.9 `zlib` profile** (`dist/sankoch-zlib.cyr`, sankoch's new
  `[lib.zlib]` distlib profile). thoth now tracks the **current** sankoch instead of pinning an old
  release: the zlib profile is DEFLATE/zlib-only (**53 initialised globals** vs the full bundle's
  175), so it stays well under cyrius's fixed `max 1024 initialised globals` cap — the reason 0.13.0
  had to pin the lean-but-old 2.2.5.
- **sit: 1.3.0 → 1.3.1 read profile** — sit made `sit_repo_open` **chdir-free** (reads at the process
  cwd; behavior-preserving — every consumer passes `"."`). So thoth's `sit_repo_open` `SYS_CHDIR`
  neutralisation sed is **dropped**, and the read profile is AGNOS-native with no thoth-side patch.

### Removed (vendor workarounds, now upstream-fixed)
- The `scripts/sync-sit.sh` **`_stream_grow` rename** — the zlib profile drops `stream.cyr`, so the
  function that collided with vyakarana's is no longer in the bundle.
- The **`SYS_CHDIR` neutralisation** — sit 1.3.1's chdir-free open removed the reference at the source.
- Only the **`entry_hash`/`ann_new` renames** remain (sit's fns vs thoth's libro/bote — an inherent
  thoth-integration collision sit can't know about, so it stays a thoth-side sed).

### Notes
- **AGNOS now builds git NATIVELY** (`build/thoth_agnos`, no sed) — v1.0 gate 1 intact, git works there.
  aarch64 stays best-effort size-gapped (the 16 MiB cap is hit by the binary's static data, not
  sankoch's version; unchanged by the refold). windows on its IOCP gap; linux ships. 707 assertions
  (unchanged — no source logic change). Pin unchanged (6.3.38). Requires **sit ≥ 1.3.1** + **sankoch
  ≥ 2.4.9**; re-vendor with `SIT_LOCAL=… SANKOCH_LOCAL=… ./scripts/sync-sit.sh 1.3.1 2.4.9`.

## [0.13.0] - 2026-07-03

**The git producer — branch / status / diff, by consuming sit.** thoth reports the
working repository's branch and working-tree status in `/state`, the TUI status bar, and
a new `/git` command — reading real `git` **and** `.sit` repos through **sit's** read-only
VCS API, no shell-out to system `git`. thoth owns **no** VCS logic: sit owns the domain
(git's on-disk format, the delta interpreter, all of it); thoth only asks and renders.
Omit-until-present ([ADR-0010](docs/adr/0010-data-producer-honest-omit.md)): the status-bar
segment appears only at a repo; `/state` shows a git row always (present → branch + count,
absent → the honest line). Unblocked by **sit 1.3.0**'s lean read-only dist profile.

### Added
- **`SEAM_GIT`** on the capability ladder (`src/seams.cyr`, seam #6; `SEAM_COUNT` → 7) —
  owner **sit**, binding **native** by construction (vendored dist bundle, like bote/avatara),
  capability-effect **FULL** at a repo / **ABSENT** with no repo at cwd. Shown in `/seams`.
- **`src/git.cyr`** — the producer. `git_probe()` reads branch + changed-file count through
  `sit_repo_open(".")` / `sit_repo_branch` / `sit_repo_status`, copies the branch out of sit's
  arena into a static buffer, and caches (probed at startup, after each dispatched turn, and on
  `/state` / `/git` — never per status-bar paint). Content-blind: thoth only sums/renders.
- **`/state` git row** (`branch — N changed`, or the honest absent line) + a **TUI status-bar
  segment** (`⎇ branch +N`, omitted with no repo) + a new **`/git`** command listing the branch
  and each changed file (`M`/`A`/`D` path) via `sit_status_path` / `sit_status_kind`.
- **`scripts/sync-sit.sh`** — vendors sit's read profile (`dist/sit-read.cyr`) + **sankoch 2.2.5**
  (git-object inflate), applying the collision + portability patches (below) on sync.

### Notes
- **Vendoring** (`src/vendor/sit-read.cyr` + `src/vendor/sankoch.cyr`, both source-included, NOT
  `[deps]` blocks): sankoch pinned to **2.2.5** (50 globals) not sit's 2.4.8 (175) — 2.4.8 blows
  cyrius's fixed max-1024-initialised-globals cap; 2.2.5 has both `zlib_*` functions, unchanged
  base inflate, and the absolute 16 MiB output cap. Three same-name/different-semantics clashes
  with thoth's spine bundles are `\b`-renamed on sync (`_stream_grow`→`_sk_stream_grow` vs
  vyakarana; `entry_hash`→`_sit_entry_hash` vs **libro**'s audit-chain getter — an unrenamed
  identity fn crashed `test_tron`; `ann_new`→`_sit_ann_new` vs bote-core). `sit_repo_open`'s
  `syscall(SYS_CHDIR, cwd)` is neutralised (thoth always passes `"."`) — AGNOS has no chdir, so
  this **keeps the AGNOS build (v1.0 gate 1) AND makes git work there** (sit reads at the real
  cwd). Three `sign` symbols stay unresolved as dead-path placeholders (the read API never signs).
- **Cross-target:** linux ships. **AGNOS builds with working git** (the chdir-free open made it
  portable — gate 1 intact). **aarch64** now exceeds its fixed 16 MiB output cap with the sit
  bundle → announced best-effort **size-gap** in `scripts/build.sh` (unblocks on a decompress-only
  sankoch / sigil static-data trim, or a cyrius cap raise). windows stays on its architectural
  IOCP gap.
- **Floor byte-identical**: git probes only in the interactive path (one-shot skips it → clean
  stdout); the `/state` row + status bar render through empty T0 ui-roles (verified: 0 escape
  bytes piped). **Pre-cut adversarial review** (4 lenses — memory/correctness/floor/vendoring,
  each finding independently verified): **zero confirmed findings**. 707 assertions (+11,
  `test_git` + the seam-count bump). Pin unchanged (6.3.38). **Deferred to a follow-up:**
  per-file `sit_diff_path` diff rendering in `/git`; sit shipping a chdir-free open + a
  decompress-only sankoch would let thoth drop the two vendor patches and track current sankoch.

## [0.12.3] - 2026-07-03

**Toolchain refresh to Cyrius 6.3.38 — and the AGNOS build lane lights up (v1.0
gate 1).** Maintenance: the source pin moves `6.3.15 → 6.3.38` (`cyrius.cyml` +
`cyrius lib sync` — 70 floor modules, 15 changed). **No thoth source change**; 696
assertions pass unchanged; x86_64 Linux builds + ships as before. What makes this
more than a routine drift-clear: refreshing the floor cleared **both** documented
transient gaps and lit up the **AGNOS** lane.

### Changed
- **Pin `6.3.15 → 6.3.38`** (`cyrius.cyml`, `lib/` re-synced). Clears the
  toolchain-drift + shadow-lib warnings. The benign `_sandhi_conn_open_v6_fully_timed_a`
  arity warning (documented since 0.10.1) also cleared — the 6.3.38 sandhi bundle
  fixes the h2-promotion arg count.

### Fixed (upstream, picked up by the refresh)
- **AGNOS lane now BUILDS** (`build/thoth_agnos`, a valid statically-linked
  x86_64-AGNOS ELF, zero undefined symbols). The lane's last blocker — the agnos
  peer omitting the `SIGHUP` signal-NUMBER constant (filed
  `agnos 2026-06-23-cyrius-agnos-peer-missing-signal-number-constants`) — is
  resolved: the 6.3.38 peer defines the signal enum. **This clears the BUILD half
  of v1.0 gate 1** (roadmap.md). The RUNTIME half (a downstream consumer green on
  real AGNOS) is **gate 2** — external, unchanged: the ELF targets the AGNOS
  syscall ABI and cannot be exercised on a Linux host.
- **Windows `SYS_GETRANDOM` transient gap cleared** (patra ≥1.12.4 now bundled).
  The `--win` lane now stops on the genuine ARCHITECTURAL `SYS_EPOLL_CREATE1`
  (IOCP) gap — where it *should* stop — instead of a fixable patra bug.

### Maintenance
- `scripts/build.sh`: emptied `TRANSIENT_GAP` (both `SYS_GETRANDOM` and `SIGHUP`
  cleared — kept as RESOLVED history in-comment) and guarded the empty case so a
  trailing `|` can never make the known-gap regex match every failure. Refreshed
  the `win`/`agnos` target docstrings. Re-verified `build.sh all`: linux ships,
  win skips on the architectural epoll gap, **aarch64 + agnos both build**.

### Notes
- 696 assertions (unchanged — no source change). Pin **6.3.38**.
- The AGNOS *build* clearing is verified here (file type, size, clean `OK`, zero
  undefined symbols); the AGNOS *runtime* (gate 2) still requires an AGNOS host and
  is not claimed. See [roadmap.md](docs/development/roadmap.md) gates 1–2.

## [0.12.2] - 2026-07-02

**`memory_write` tool (the agentic write path) + `AGENTS.md` pickup — closes the
0.12.x memory-seam line.** The model can now save durable facts to project memory
during an agentic turn, and the read set gains an optional project-root
`AGENTS.md`. No new spine, no new security surface.

### Added
- **`memory_write` MCP tool** — advertised to the model **alongside daimon's
  tools** (`agent_tools_add_memory`, `src/agent.cyr`) whenever the memory seam is
  active (`[memory].enabled`). When the model calls it, thoth **intercepts it in
  the executor** and handles it **locally** — gated under the reserved name
  `thoth_remember` (the SAME t-ron choke point as `/remember`), **never forwarded
  to daimon** (`_agent_run_calls_serial`). A round containing `memory_write` is
  forced through the serial executor so the parallel daimon workers never see it
  (`_agent_round_has_local`). Backed by the shared `memory_append`
  (`src/memory.cyr`); `memory_write_tool` parses `{"text":…}` and returns a plain
  result string. **Verbatim only** — no summarize/tag/dedupe/link (mneme's engine).
- **Project-root `AGENTS.md`** — read (if present) into the memory system message
  alongside `.thoth/memory` (model-facing project notes; `CLAUDE.md` stays the
  harness's contract and is not auto-injected). `memory_system_prompt` no longer
  early-returns on a missing `.thoth/memory` dir, so `AGENTS.md` alone is enough.
- `/remember` refactored onto the shared `memory_append` (one writer for the
  command and the tool). `thoth.cyml.example` `[memory]` note updated.

### Notes
- **Live-verified**: an agentic turn where Opus called `memory_write` →
  `[t-ron] allow: remember to .thoth/memory/MEMORY.md` → the fact landed in
  `MEMORY.md` (not routed through daimon).
- Advertised only with daimon wired (the agentic loop's precondition) — the same
  path the mneme MCP tools will ride when mneme's port lands. Manual `/remember`
  covers the no-daimon case.
- 696 assertions (+7: advertise splice + tool arg-validation). Pin unchanged
  (6.3.15). **0.12.x memory-seam line complete**; next active line is the
  externally-gated 0.13.0 git producer.

## [0.12.1] - 2026-07-02

**`/remember` — the memory-seam write half.** `/remember <fact>` appends a
verbatim bullet to `.thoth/memory/MEMORY.md`, **t-ron-gated** under the reserved
name `thoth_remember` (the same choke point as `/write` — a policy can allow it;
absent-t-ron falls to the fail-closed confirm). No new security surface, no new
spine.

### Added
- **`/remember <fact>`** (`CMD_REMEMBER`, `src/commands.cyr`) — appends `- <fact>`
  to `.thoth/memory/MEMORY.md` via the portable `file_append_locked` (creates the
  file; the AGNOS append gap is handled in `lib/io.cyr`), then calls
  `memory_invalidate()` so the fact is live on the **next turn** (verified:
  `/remember` then `/dry` shows it). Verbatim only — thoth does NOT summarize,
  tag, dedupe, or link (that is mneme's engine — ADR-0012).

### Notes
- **No portable `mkdir`**: `sys_mkdir`'s arg shape differs on AGNOS
  (`path, pathlen` vs `path, mode`), so thoth does NOT create `.thoth/memory/` —
  it degrades **closed** with guidance if the dir is missing (a candidate to file
  against the agnos peer, same class as the `sys_open` mode gap). A write failure
  also degrades closed + announced.
- Works whether or not `[memory].enabled` (the fact is saved either way; a note
  says it is not injected until the seam is enabled).
- 689 assertions (+1). Pin unchanged (6.3.15). Next: `memory_write` MCP tool +
  `AGENTS.md` pickup (0.12.2).

## [0.12.0] - 2026-07-02

**Memory seam + local `.thoth/memory` reader — the mneme fallback.** Opens the
0.12.x line ([ADR-0012](docs/adr/0012-memory-seam-omit-until-mneme.md)). Memory
is **mneme's** domain (the AGNOS knowledge base — semantic search / RAG; still
Rust, not yet Cyrius-ported), so thoth does **not** build a memory engine. It
models memory as a capability seam that binds native → mneme when present and
degrades to a dumb project-local flat-file reader when absent — the same
`git → sit` omit-until-owner shape. **Off by default → byte-identical floor.**
(The git producer moves to **0.13.0**; memory, drivable now, takes 0.12.x.)

### Added
- **`SEAM_MEMORY` on the capability ladder** (`src/seams.cyr`) — owner `mneme`,
  domain "persistent memory / project note library". `seam_cap_state` is
  special-cased like t-ron: `absent` (off) → `degraded` (local reader) →
  `full` (mneme). Rendered in `/seams`; the binding stays `absent` until
  mneme's port registers with daimon (then discover `mneme_*` in the registry
  and flip to `remote`/`full` — zero change to the injection point).
- **`src/memory.cyr` — the local reader.** `memory_system_prompt()` reads
  `.thoth/memory/MEMORY.md` (curated index, first) + `*.md` fact files
  (dir order, whole-or-skip) up to **4 KB**, verbatim, cached once (mirrors
  `persona_system_prompt`). `memory_context()` is the single injectable
  contract (`a cstr or 0`) the mneme branch will marshal into.
  **Content-blind by construction** — recency/budget only, NO search / rank /
  embed / link (that is mneme's engine; the litmus is in the module + ADR).
- **Injection** — a second `{role:system}` message **after** the avatara
  persona, **before** history, threaded as a `mem` parameter through
  `hoosh_build_request` / `hoosh_build_messages` / `hoosh_build_dry`
  (`src/hoosh.cyr`) and `agent_build_request` (`src/agent.cyr`); acquired
  gated on `seam_cap_state(SEAM_MEMORY) != CAP_ABSENT` at the three sites
  (`hoosh_send`, `agent_turn`, `/dry`). Shown faithfully in the `/dry` preview.
- **`[memory].enabled`** config (opt-in, default off — `src/config.cyr`): a
  checked-in `.thoth/memory` is a prompt-injection surface (same trust as
  `CLAUDE.md`), so auto-injection requires an explicit opt-in.
- **`/state` memory row** + a documented `[memory]` block in
  `thoth.cyml.example`.

### Notes
- **Byte-identical floor**: memory off (default) or `.thoth/memory` absent →
  `memory_context()` returns 0 → the builders omit the message (verified via
  `/dry`, 0 occurrences). All prior request bodies are byte-identical
  (existing builder tests pass unchanged with `mem = 0`).
- Notes carry frontmatter matching mneme's vault format, so the local store is
  later ingestible by mneme — the fallback is not throwaway.
- 688 assertions (+13: seam registry/ladder + `test_memory` injection & floor).
  Pin unchanged (6.3.15). `/remember` (0.12.1) + `memory_write` tool (0.12.2)
  are the next cuts.

## [0.11.12] - 2026-07-01

**AGNOS cross-build readiness.** thoth now compiles cleanly under
`cyrius build --agnos`. Host build byte-identical (every agnos change is
`#ifdef CYRIUS_TARGET_AGNOS`-gated); 675 assertions still pass.

### Changed
- **Vendored bundle re-synced**: `darshana` 0.8.1 → **0.8.2** (adds the agnos
  peers for `tty_isatty` / `tty_raw` / `tty_cooked`).

### Fixed
- **`--agnos` build** — guarded the Linux-only terminal paths that have no agnos
  equivalent, each degrading to an existing thoth fallback:
  - `src/ui.cyr` `ui_isatty`: agnos has no `ioctl(TCGETS)` (Linux syscall 16 is
    `kill` on agnos) — returns "tty" (the fb console is ANSI/SGR-capable).
  - `src/tui.cyr` signalfd(SIGWINCH)+epoll multiplex: no signalfd/epoll on agnos
    — `tui_events_init` returns 0 so the loop uses the bare-blocking-read
    fallback (instant resize disabled); `tui_wait_event` / `tui_drain_winch` /
    `tui_events_teardown` + the SIGINT-signalfd open guarded to match.
  - Full-screen TUI degrades to thoth's line REPL on agnos (darshana `tty_raw`
    → -1: no termios raw mode).

## [0.11.11] - 2026-06-30

**cyrius 6.3.15 base-stack migration.** thoth joins the coordinated migration onto
cyrius **6.3.15**, over the freshly-released base security stack. Toolchain pin +
vendored-bundle refresh + the 6.3.x stdlib reconciliation. All 675 assertions
(+ the smoke) pass on the new stack; no thoth-side logic changed.

### Changed
- **Cyrius toolchain pin: 6.2.43 → 6.3.15.**
- **Vendored bundles re-synced** to the migrated releases: `bote-core` 2.7.3 → **2.7.7**,
  `libro` 2.7.2 → **2.7.9**, `t-ron` 2.1.5 → **2.1.7** (via `scripts/sync-*.sh <tag>`).
  avatara / darshana / vyakarana unchanged (not in this migration; var-bomb-clean under 6.3.15).
- **`[deps] stdlib`**: added `sync` — patra (pulled through the vendored libro/t-ron audit
  chain) declares `lib/sync.cyr` as a hard stdlib dep on the 6.3.x line; `sync` builds on the
  already-present `atomic`.

## [0.11.10] - 2026-06-26

**`--tier` flag replaces the `THOTH_TIER` env-var.** The presentation tier is now a first-class
flag — `thoth --tier=simple|rich|auto` (also `--tier <mode>`) — with capability-aware
auto-detection. `THOTH_TIER` is **dropped entirely** (no `getenv` for it remains). 675 unit
assertions (+17). Pin unchanged (6.2.43).

### Added
- **`--tier=<mode>` / `--tier <mode>`** (`src/oneshot.cyr`) — a global modifier flag selecting the
  presentation tier: `auto` (default), `rich`, `simple`. Not a one-shot mode, does not force a run;
  the space form won't swallow a following flag (`--tier --version` still prints the version); an
  unknown value warns on stderr and falls back to auto. `--help` + the bash/zsh completion scripts
  gain it (completing `auto rich simple`).
- **Tier preference in `src/ui.cyr`** — `TIER_AUTO`/`TIER_SIMPLE`/`TIER_RICH`,
  `ui_set_tier_pref`/`ui_tier_pref`/`ui_tier_pref_from_name`, and a factored-out pure
  `_ui_color_capable()` (NO_COLOR/isatty/TERM). `main.cyr` applies the pref before `ui_detect_tier`.

### Changed
- **`auto` (the default) now launches the rich TUI on a capable terminal** (stdin+stdout are TTYs,
  TERM not dumb/empty, color provable) — a deliberate behavior change: bare `thoth` opens the TUI
  where it can (was the line REPL). Pipes / CI / dumb terminals / `NO_COLOR` still degrade to plain;
  one-shot (`git diff | thoth 'x'`) is unchanged. `simple` = line mode (ANSI when color is provable,
  else plain); `rich` = force the TUI when usable, degrading to the line tier otherwise.
- The live-verify command for the TUI is now `./build/thoth --tier=rich` (was `THOTH_TIER=rich`).

### Removed
- **`THOTH_TIER` environment variable** — superseded by `--tier`. `ui_detect_tier` no longer reads it.

## [0.11.9] - 2026-06-26

**TUI polish — faint rules, a multi-line composer, a live status line.** Three rough edges in
the T2 rich-TUI, all TUI-only (the line-mode REPL / piped / one-shot floor stays byte-identical
— a one-line composer renders exactly as before). (1) A faint full-width rule (`─`) divides the
status bar from the feed and the feed from the input prompt. (2) The composer is now multi-line:
**Shift+Enter** (via the kitty keyboard protocol, on terminals that support it) and **Alt+Enter**
(universal, legacy `ESC CR`) insert a newline; the composer grows upward, the feed shrinks, plain
Enter still submits the whole buffer, and Up/Down navigate between lines (falling through to
input-history recall at the top/bottom edge). (3) The hardcoded `READY` greeting now reflects a
live reachability **probe**: `Status: READY` only when the hoosh gateway actually answers, else
`Status: hoosh unreachable — <url> (is the gateway up?)` (a URL is set but nothing responds) or
`Status: hoosh absent — set [hoosh].url` (none configured) — honest, never faked; the "type a
task" guidance moved to its own line below. 658 unit assertions (+59). Pin unchanged (6.2.43).

### Added
- **Faint horizontal rules** (`tui_draw_rule`, `src/tui.cyr`) under the status bar (suppressed
  when the status bar is hidden via Ctrl-G) and above the composer.
- **Multi-line composer** — `KEY_NEWLINE` inserts `\n`; pure `led_*` line helpers (`led_lines`,
  `led_cursor_line`/`_col`, `led_line_start`/`_len`, `led_up`/`led_down`); a cursor-anchored
  vertical window (`_comp_vscroll_first`) with one logical line per physical row + per-line
  horizontal scroll. The composer height (clamped to `COMPOSER_MAX_ROWS`, always leaving
  `MIN_FEED` feed rows) tracks the line count; the feed band reflows on a height change via the
  `tui_after_edit` redraw gate (no flash — `tui_repaint_body`, no `tty_clear`).
- **Shift+Enter / Alt+Enter newline decode** — the kitty keyboard protocol is pushed
  (`CSI > 1 u`, disambiguate) on TUI entry and popped (`CSI < u`) on every exit; a unified CSI
  parser + `_tui_csi_final`/`_tui_kitty_u` decode `CSI 13;<mod>u` → newline and the Ctrl-combos
  (which kitty remaps to CSI-u) back to their keys, so exit/toggles + Shift-arrow feed-scroll
  keep working under the protocol. Terminals that don't support it ignore the push and use the
  universal Alt+Enter fallback.
- **Live status greeting** — `Status: READY` / `hoosh unreachable — <url>` / `hoosh absent`,
  driven by `hoosh_reachable()` (`src/hoosh.cyr`) — a silent GET to the gateway's models
  endpoint; any HTTP response means reachable (even 404/401), only a transport failure (refused/
  timeout/DNS) means down. Reflects what a turn would actually find (a refused localhost gateway
  fails instantly); the guidance line sits below it.

### Changed
- Layout geometry (`src/tui.cyr`) is now pure over explicit `(rows, lines, show)` params
  (mirroring `tui_tree_w`/`tui_feed_width`): `tui_feed_top` → 3 when the status bar shows;
  `tui_feed_bot`/`tui_composer_top`/`tui_composer_height`/`tui_sep_bottom_row` take the composer
  line count. `tui_relayout` now delegates to `tui_repaint_body`.

### Fixed
- **Multi-line input-history persistence** (`src/inhist.cyr`) — embedded newlines and literal
  backslashes are escaped on write (`\` → `\\`, newline → `\n`) and decoded on read, so a
  multi-line entry no longer shatters the line-oriented `[history].file` into bogus entries. The
  decoder is backward-compatible (a stray `\X` in a pre-0.11.9 file is preserved verbatim).

## [0.11.8] - 2026-06-26

**Shell completion (0.11.x terminal-citizen line).** `thoth --completion <shell>` prints a
bash or zsh completion script to stdout — completing thoth's argv flags and a filename after
`-o`/`--out` — for the non-interactive front door (the interactive REPL slash-palette already
completes commands live). The last clean rider on the 0.11.x line. A print-and-exit mode like
`--version`/`--help`. 599 unit assertions (+11). Pin unchanged (6.2.43).

### Added
- **`--completion` / `--completions [shell]`** (`src/oneshot.cyr`, `ONESHOT_COMPLETION`) — a
  print-and-exit mode that emits a completion script for `bash` (default) or `zsh` and exits.
  The shell is the next argv token (optional); an unsupported shell degrades closed (stderr +
  nonzero exit, nothing to stdout). Wired into `main.cyr`'s one-shot dispatch.
- **`_completion_bash` / `_completion_zsh`** — the emitted scripts (static text thoth prints;
  the shell runs them, thoth never executes them — no spine path, no security surface). bash
  completes the flags (`compgen -W`), filenames after `-o`/`--out`, and `bash zsh` after
  `--completion`; zsh uses `_arguments` (source-style, ending in `compdef _thoth thoth`; fpath
  users prepend a `#compdef` line, noted in the script). The flag lists mirror `_oneshot_parse`
  (the source of truth) — sync comments at each site.
- **`test_completion`** (+11): the `--completion`/`--completions` parse (the COMPLETION mode,
  the captured shell, the bash default, the position-independent short-circuit, reset across
  calls). The emitted SCRIPTS are validated by a host smoke (`thoth --completion bash | bash -n`,
  `zsh -n`, and a functional `COMPREPLY` check) — shell tooling the in-process unit harness lacks.
- A `--completion` usage row + a sourcing example in `--help`.

### Notes
- **Cyrius string-literal escaping** (the risk this feature carried): a design pass confirmed
  empirically that `$` is literal in Cyrius string literals (so no `\$` is needed); only an inner
  `"` (written `\"`) and a trailing line-continuation `\` (written `\\`) escape, and the bash
  flag list uses single quotes to minimize it. The emitted scripts were verified byte-correct via
  `bash -n` / `zsh -n` + a functional completion check.
- **Two-pass adversarial review (Workflow).** A DESIGN pass (4 lenses, before code) settled the
  escaping question and pinned the folds applied pre-implementation (a bash `--completion` case
  arm, the zsh `compdef` registration form, the `--completions` alias in both scripts, single-
  quoted bash flags, sync comments). A DIFF pass (4 lenses, each finding independently verified,
  and the host smoke re-run) returned **zero must-fixes**.

## [0.11.7] - 2026-06-25

**`-o` / `--out` file tee (0.11.x terminal-citizen line).** `thoth -o <file> <task>` tees the
turn's answer — the plain reply, or the `--json` envelope — to `<file>` (plain bytes) **as well
as** stdout. It is the user's OWN redirection (the path is an argv token, like shell `>`), so
it is **NOT t-ron-gated** — t-ron gates the MODEL writing files (`/write`); choosing where
thoth's own output goes is not a model action (the path is fixed from argv before the turn, so
the model can't influence it). The first item of the riders slot. 588 unit assertions (+19).
Pin unchanged (6.2.43).

### Added
- **`-o` / `--out <file>`** (`src/oneshot.cyr`) — a one-shot **modifier** flag that consumes the
  next argv token as the output path (verbatim). Like `--json` it does not force a run on its
  own (a positional task or `-p` is still the run intent); a dangling `-o` with no following
  token is ignored. Composes with `--json` (`thoth --json -o out.json <task>` tees the envelope).
- **`_oneshot_write_out`** (`src/oneshot.cyr`) — writes the answer plus a trailing newline (if
  absent) so the file matches stdout byte-for-byte; create + truncate at 0644 through the
  portable `lib/io.cyr` wrappers (the AGNOS `AO_*` open bridge — never a raw `sys_open`).
  Degrades closed: an open / short / newline-write failure returns an error; `one_shot_run`
  announces it on stderr and exits nonzero (the answer still reached stdout — a best-effort tee).
  A FAILED turn writes no file (the tee is inside the success path).
- **`test_oneshot_out`** (+19): the flag parse (path consumed, not a positional; the `--out`
  alias; a dangling `-o`; reset across calls; `-o` + `--json` composition) and the writer
  (bytes + a trailing newline read back; an already-newline reply not doubled; O_TRUNC re-write;
  the unwritable-path error). The writer is unit-tested against a scratch file under `build/`
  (file I/O works in the harness, unlike a live TCP turn).

### Notes
- **Perms:** the file is created at `0644` (umask-respecting; tighter than shell `>`'s
  `0666 & ~umask`); on AGNOS the create-mode is dropped by the frozen-ABI open bridge. The
  answer may contain secrets, so keep secret-bearing output in an owner-only directory — noted
  in `--help`. REPL/TUI-only by scope (one-shot is where clean output to a file matters).
- **Two-pass adversarial review (Workflow).** A DESIGN pass (4 lenses, before code) confirmed
  the flag-with-an-argument parse and the security calls (0644 like `>`, not t-ron-gated) and
  pinned one required fix folded in pre-implementation — check the trailing-newline write so a
  failed newline forces degrade-closed (keeping file/stdout tee-identical). A DIFF pass (4
  lenses, each finding independently verified) returned **zero must-fixes**. Verified live:
  `--help`, and that a failed turn writes no file; the success tee + trailing-newline + degrade
  are exact-tested (a live gateway round-trip is host-side — the sandbox blocks a compiled
  binary's TCP).

## [0.11.6] - 2026-06-25

**JSON-envelope output (0.11.x terminal-citizen line).** `thoth --json <task>` runs the
one-shot turn and prints a single JSON object to stdout instead of the plain reply —
`{response, model, turns, tokens?, cost?, elapsed_ms}` — for `jq` / CI. It rides the 0.11.0
one-shot clean-stdout seam (progress already discarded). Opt-in: default one-shot stays plain
text and the interactive TUI/REPL + the byte-identical floor are untouched. Completes the
introspection slot. 569 unit assertions (+13). Pin unchanged (6.2.43).

### Added
- **`--json` / `-j`** (`src/oneshot.cyr`) — a one-shot **modifier** flag (orthogonal to the
  mode): it does not force a run on its own (a positional task or `-p` is still the run intent)
  and is parsed as an `elif` on the `-p` chain (so it is never a positional and never breaks
  `-p`). `thoth --json` alone falls through to the TUI.
- **`oneshot_json_envelope`** (`src/oneshot.cyr`) — the pure serializer:
  `{"response":…,"model":…,"turns":N[,"tokens":N][,"cost":"$d.cc"],"elapsed_ms":N}`. The reply
  is escaped **by length** (an embedded NUL survives as `\u0000`, matching the plain path's
  by-length print); `tokens`/`cost` follow ADR-0010 **omit-until-present** (shown only once
  hoosh reports usage / a `[pricing]` rate prices it — never a faked `0`/`$0`); `turns` is
  always present; `elapsed_ms` is the wall-clock turn time (`clock_now_ms`, with a
  non-monotonic-step guard). The envelope buffer is sized so a worst-case 6×-escaped max reply
  never truncates → the object is always complete, valid JSON.
- **`_json_escape_n_into_cap`** (`src/hoosh.cyr`) — a length-bounded JSON escaper for the
  by-length reply; `_json_escape_into_cap` is refactored to delegate to it at `strlen(src)`
  (byte-identical for all existing callers — the request builders, `/dry`, …).
- **`test_json_envelope`** (+13): the `--json`/`-j` flag parse (sets the flag, no force, not a
  positional, reset across calls, `-p` still works), and the envelope across field combos
  (response+model+turns, +tokens, +tokens+cost, the embedded-NUL by-length escape, model-id
  escaping).

### Notes
- **Failure contract:** on any failure (no answer), **nothing** goes to stdout in either mode
  (no partial/invalid JSON), a concise diagnostic goes to stderr, and the exit is nonzero — a
  `jq`/CI consumer checks the exit code. Documented in `--help`.
- `cost` is the `$d.cc` string (consistent with `/state` + the status bar); `tokens` is an
  integer. **REPL/TUI-only by scope** — one-shot is where clean stdout matters; the
  interactive surfaces are for humans.
- **Two-pass adversarial review (Workflow).** A DESIGN pass (4 lenses, before code) confirmed
  the buffer-sizing/valid-JSON guarantee and the failure contract, and pinned the fixes folded
  in pre-implementation (parse `--json` as an `elif`, reset the flag before the early return,
  a self-documenting cap, the by-length escaper). A DIFF pass (4 lenses, each finding
  independently verified) returned **zero must-fixes**. Verified live: `--help`, and the
  failure path (empty stdout + stderr + exit 1) with no hoosh configured; the success envelope
  serialization is exact-tested (a live gateway round-trip is host-side — the sandbox blocks a
  compiled binary's TCP).

## [0.11.5] - 2026-06-25

**`/dry` — request-body preview (0.11.x terminal-citizen line).** `/dry <task>` renders the
exact hoosh request body thoth would compose for `<task>` and **skips the POST** — a local
introspection command for "what goes to the model?". It is **side-effect-free** (no session
history / token / cost mutation) and **network-free** (no hoosh POST, no daimon fetch). It is
NEVER a hoosh `/preview` endpoint — that would creep toward forking the inference spine;
`/dry` only renders thoth's *own* composed request buffer. The introspection slot's first
item. 551 unit assertions (+9). Pin unchanged (6.2.43).

### Added
- **`hoosh_build_dry`** (`src/hoosh.cyr`) — composes the multi-turn request body (system
  persona + the budgeted history tail + the pending user turn) **without mutating** session
  history, so the preview has no side effects (the live `hoosh_send` appends the turn to
  history first; this reads only). Reuses the same `_hoosh_emit_msg_cap` / `_hoosh_history_start`
  / cap-bounded builders, so the bytes match a real turn. Plus `hoosh_model_cur()` (the exact
  model precedence `hoosh_send` uses — session `/model` → `[hoosh].model` → `"default"`) and
  `hoosh_dry_buf()` (the shared request buffer).
- **`/dry` command** (`src/commands.cyr`, `CMD_DRY`) — mirrors `hoosh_send`'s path selection
  (multi-turn → `hoosh_build_dry`, else `hoosh_build_request`), prints the endpoint + active
  flags (model, stream, history, agent, byte count) and the request body, and degrades
  honestly: when `[hoosh].url` is unset it notes "the body thoth WOULD send" and still composes
  it locally (never refuses). In **agentic mode** it shows the message envelope and **annotates**
  (never fetches/fakes) that the live turn also sends a `tools` array (see `/tools`). Listed in
  `/help` and the TUI slash palette.
- **`test_dry`** (+9): the classifier, `hoosh_model_cur` precedence, exact body shapes
  (bare user turn, system + user, streaming flags, history tail + pending turn), the prompt
  JSON-escape, and the **no-mutation invariant** (`session_history_len` before == after).

### Notes
- **REPL/TUI-only** — one-shot (`thoth 'task'`) routes its whole argv to `cmd_task` as a
  free-text task by design, so it does not interpret `/dry`. Use it interactively (the line
  REPL also accepts it piped). In the TUI feed a body over the 2 KiB feed-slot cap truncates
  on screen (noted on output); the line REPL / piped shows it whole.
- Known faithfulness edge (documented in the builder): `_hoosh_history_start` budgets the
  history tail without the pending prompt's bytes, so at a ~32 KiB-of-history boundary the
  preview can include one more old message than the live turn. Faithful for any normal
  conversation; the prompt is bounded by the 4 KiB input line.
- **Two-pass adversarial review (Workflow).** A DESIGN pass (4 lenses, before code) confirmed
  the side-effect-free / network-free design and pinned the fixes folded in pre-implementation
  (reuse `_hoosh_model` to avoid model drift; annotate-not-fetch agent tools; honest hoosh-absent
  handling; the read-only build over a lossy temp-append). A DIFF pass (4 lenses, each finding
  independently verified) returned **zero must-fixes**. Verified live (piped REPL): the composed
  body for configured + absent seams, and `turns: 0` / `0 messages` after two `/dry` calls
  (side-effect-free).

## [0.11.4] - 2026-06-25

**`[alias]` prompt macros (0.11.x terminal-citizen line).** User-defined slash macros in
`thoth.cyml`: a `[alias]` table of `name = "expansion"` pairs. Typing `/<name> [args]` that
is NOT a built-in command expands to the configured text (with any trailing args appended)
and RE-DISPATCHES it — so an alias can map to a built-in (`/ship → /run git status`), a
free-text task (`/explain foo → explain this code: foo`), or even `/quit`. Reuses the bayan
TOML parser (no second config format). **Opt-in — with no `[alias]` table the behaviour is
byte-identical to before** (an unknown `/x` still prints "unknown command"). Resolves in the
interactive **REPL/TUI** dispatch path. 542 unit assertions (+20). Pin unchanged (6.2.43).

### Added
- **`[alias]` config table** (`src/config.cyr`): `_alias_load` caches each `[alias]` pair's
  `name`/`expansion` into a stable fixed table (cap 64), iterating the section's pairs vec
  directly (`bayan_toml_pair_key`/`_value`). Blank name/value skipped; a duplicate key keeps
  the **first** definition; a name ≥ 256 chars is skipped (it could never match a typed token,
  which the composer caps at 255 — so it is never a dead, count-inflating entry).
  `config_alias_lookup(name)` (first-match) and `config_alias_count()`.
- **Expand-then-redispatch** (`src/commands.cyr`): `_alias_name_of` extracts the bare slash
  token; `alias_expand(line, depth)` builds `value [+ " " + trailing args]` into a per-depth
  buffer (every copy cap-bounded, always nul-terminated). `dispatch(line)` is now a thin
  wrapper over `_dispatch_d(line, depth)`: at `CMD_UNKNOWN_SLASH` it tries an alias and
  re-dispatches the expansion one level deeper. Recursion is **bounded** (`ALIAS_MAX_DEPTH`
  = 8): the guard fires **before** the next expansion writes a buffer slot, so a cycle is
  refused ("alias: expansion too deep") — never an unbounded recursion or an out-of-bounds
  write. Per-depth disjoint buffer slots keep a parent's line intact while a child expands.
- **`aliases` row in `/state`** — `N defined`, shown **only when N > 0** (so default `/state`
  is unchanged). `thoth.cyml.example` gains a documented `[alias]` block.
- **`test_alias`** (+20): name extraction (bare `/`, spaces, truncation), the table load
  (blank-skip, duplicate first-wins, the ≥256-char-name skip), expansion (value verbatim +
  arg append), per-depth buffer disjointness, oversized-value truncation (nul-terminated),
  and the no-alias byte-identical-floor case.

### Security / posture
- An alias that expands to `/run`, `/write`, or `/call` is **re-dispatched through the same
  `_dispatch_d`**, so it still passes through the t-ron authorization gate unchanged — aliases
  assemble the line that dispatch then gates; they cannot bypass authorization or pre-approve
  an action.
- **Built-ins always win** — aliases resolve only in the `CMD_UNKNOWN_SLASH` gap, so an alias
  named like a real command (`read`, `run`, …) never fires (it is dead — documented).
- Aliases are an interactive **REPL/TUI** feature (those front-ends run `dispatch`); one-shot
  (`thoth 'task'`) routes its whole argv straight to `cmd_task` as a free-text task by design,
  so it does not interpret `/aliases` — the user assembles the full command there anyway.

### Notes
- **Two-pass pre-cut adversarial review (Workflow).** A DESIGN pass (4 lenses, before any
  code) caught two real blockers folded in pre-implementation — the depth guard had to fire
  *before* `alias_expand` (else a cycle wrote one slot past the per-depth buffer) and
  `_alias_bufs` needed lazy first-use allocation — plus the name-buffer pin and doc notes. A
  DIFF pass (4 lenses, each finding independently verified) surfaced exactly one must-fix (the
  ≥256-char-name dead entry), fixed + regression-tested before cut. Aliases verified live
  (piped REPL): `/st → /state`, a 2-alias cycle refused, and the no-config floor unchanged.

## [0.11.3] - 2026-06-25

**Soft-wrap long feed lines (0.11.x terminal-citizen line).** The T2 TUI feed stops
TRUNCATING a logical line wider than the feed column and instead REFLOWS it across
several physical rows — the top-ranked pure-substrate win from the SecureYeoman-TUI
review (no argv dependency, no spine touched). It is a painter + scrollback-math change
only; the line-REPL / piped / CI floor never paints the feed, so it is **byte-identical**
by construction (`feed_clip` and the file-tree pane painter are untouched). 522 unit
assertions (+42). Pin unchanged (6.2.43).

### Added
- **`feed_clip_seg`** (`src/feed.cyr`) — soft-wrap's load-bearing PURE primitive: paints
  the visible-column WINDOW `[skip_cols, skip_cols+max_cols)` of a stored line (segment N
  of a reflowed line is `feed_clip_seg(.., N*width, width)`). It carries SGR color across
  the wrap boundary via a bounded 64-byte carry of the active SGR-since-last-reset, so a
  color opened on one row continues onto the next; whole-or-drop carry flush (never a
  severed CSI), suppresses `ESC[...K`, never severs a UTF-8 glyph, closes an open span
  with `ui_reset()` (room permitting). `feed_clip` is left UNCHANGED (it still drives the
  fixed-width tree column, which truncates by design).
- **`feed_rows_for(vis, width)`** + **`_feed_total_phys(width)`** (`src/feed.cyr`) — the
  physical-row height of a logical line (`ceil(vis/width)`, a blank line is one row) and
  of the whole virtual document. The painter's scroll oracle under soft-wrap.
- **`test_softwrap`** (+42): `feed_rows_for` (ceil / blank / width<1 guard); `feed_clip_seg`
  (window/skip, SGR continuity incl. cumulative carry + reset-mid-skip, empty window,
  whole-or-drop carry, `ESC[...K`, `dst_cap`, UTF-8 across the skip boundary, plus a
  forced-PT_ANSI proof that the defensive close emits real reset bytes); and
  `_feed_total_phys` across sealed + blank + pending lines at several widths.

### Changed
- **`feed_repaint`** (`src/tui.cyr`) rewritten to the physical-row model: it maps each
  physical row to a `(logical line, segment)` pair and paints that segment's window, so a
  wide line spans several rows instead of being clipped. Top-pinned when the document is
  shorter than the band, as before.
- **Scrollback is now reckoned in PHYSICAL (soft-wrapped) rows** (`feed_scroll()`
  redefinition; `src/feed.cyr` accessor + `_tui_feed_scroll_by` / new `_tui_feed_maxscroll`
  in `src/tui.cyr`). A width change (resize / tree toggle) re-flows the document, so
  `tui_relayout` upper-clamps the stored scroll offset before repainting (cross-width
  scroll position is an approximate physical offset, not a logical anchor).

### Known limitations (honest, declared)
- **Glyph width = 1 column.** Visible width counts glyphs (the existing `feed_visible_cols`
  contract), so a double-width CJK / emoji glyph is counted as one column: a CJK-heavy line
  wraps a column late and `_feed_total_phys` undercounts its rows, drifting the scroll /
  segment mapping by up to a row for such captured output. ASCII / thoth's own output is
  exact. Cosmetic; never a correctness or floor issue.
- **Cumulative-SGR carry cap.** The carry tracks SGR-since-last-reset up to 64 bytes; an
  over-cap cumulative run (pathological captured tool output) drops the overflow WHOLE —
  a bounded cosmetic color glitch across that one wrap. thoth's own output is
  single-span-then-reset, so it never overflows.

### Notes
- **Pre-cut adversarial review, two passes.** A DESIGN-verification pass (4 perspective-diverse
  lenses, each refuting against the real source) ran BEFORE implementation; its one real
  finding — `feed_scroll()`'s unit had to be redefined to physical rows and clamped on a
  width change — was folded in before any code. A DIFF-review pass (4 lenses, each finding
  then independently verified) confirmed the change correct on every input the live caller
  can produce (the `feed_clip_seg` contract edges it raised were unreachable through
  `feed_repaint` because `fwidth >= 1` and `PAINT_CAP` headroom is proven); two zero-risk
  contract-hardening edits (empty-window guard + whole-or-drop carry flush) were applied to
  bring the canonical feed primitive into line with its own docstring before it is reused
  downstream. The painter itself verifies on a real tty (`THOTH_TIER=rich`), not the harness.

## [0.11.2] - 2026-06-25

**Opt-in persistent input history.** Completes the 0.11.1 composer input-history recall:
set `[history].file` in `thoth.cyml` and thoth loads your prior submitted lines into the
recall ring at TUI startup and saves new ones across sessions. **Off by default** (no
`[history].file` → in-memory-only recall, the floor untouched). DISTINCT from
`[hoosh].history` (the model's multi-turn conversation memory). 480 unit assertions (+13).
Pin unchanged (6.2.43).

### Added
- **`[history].file` config** (`src/config.cyr`, `config_history_file`) — path to the
  persistent input-history file; mirrors the `[log].file` opt-in. Unset → persistence off.
- **Persistence I/O** (`src/inhist.cyr`) — a streaming loader (chunked, bounded buffers;
  each line pushed through the ring so dedup/skip-empty/evict apply, keeping the most-recent
  128), a **non-destructive** writability probe at init (create-if-absent without truncating
  — merely starting thoth never rewrites your file), and a rewrite-the-ring saver invoked
  after each stored submit (so the file stays bounded to the recall ring, not append-grow).
  Created mode **0600** on POSIX (best-effort, see below). Uses the portable `lib/io.cyr`
  wrappers (which bridge the AGNOS open ABI), never a raw `sys_open`.
- **Honest startup announce** in the TUI feed — the active path + how many lines were
  recalled, or a degrade-closed "cannot write — in-memory only" note when the path is
  unwritable; plus a one-time "write failed — persistence disabled" note if a save fails
  mid-session.
- **`test_inhist_persist`** (+13): load→ring, the non-destructive-init guarantee (file
  bytes unchanged after binding), save→rewrite→reload round-trip, and the unwritable-path
  degrade. The 0600 create-mode is asserted empirically by `stat` after the suite.

### Security / degrade-closed
- The file holds your **typed composer lines** (which may contain secrets), so a freshly
  created file is **0600** (owner-only) on POSIX targets. This is **best-effort and is
  never asserted as fact in the UI**: the create mode applies only on CREATE (a pre-existing
  looser file keeps its perms — thoth does not silently re-tighten it, since `chmod` is
  absent on Windows and a frozen-ABI no-op on AGNOS, so calling it would fork the floor),
  and the path is opened following symlinks. Documented honestly in `thoth.cyml.example`
  (keep the file in an owner-only directory; don't point it at a pre-existing world-readable
  file). Persistence degrades closed: an unwritable path or a mid-session write failure is
  **announced**, never silently faked.

### Notes
- **Pre-cut adversarial review (4 perspective-diverse lenses — security/file-mode, file-I/O
  + fd safety, floor/posture/portability, integration)** found a real honesty defect — the
  first draft's announce hardcoded "0600", a guarantee not held on AGNOS or for a
  pre-existing file. Fixed before cut: the announce no longer asserts a mode, the init is
  non-destructive, the saver checks write returns and degrades closed, and the residual
  caveats are documented. A targeted re-review confirmed the fixes complete with no
  regression. Persistence + the live TUI verify on a real tty (`THOTH_TIER=rich`), not the
  harness; the load/save/round-trip + degrade paths are covered by `test_inhist_persist`.

## [0.11.1] - 2026-06-25

**Composer input-history recall (0.11.x terminal-citizen line).** The T2 raw-mode
composer now recalls previously-submitted lines with **Up / Down**, shell-style: Up
walks older, Down newer, and stepping past the newest restores the line you were
typing. This is the top-ranked pure-substrate win from the SecureYeoman-TUI review —
no argv dependency, no spine touched. It is **distinct from the multi-turn conversation
history** (`session_history_*`, 0.5.1): that is the model's memory of the exchange; this
is the user's own keystrokes, kept so they can be navigated back to, re-edited, and
re-sent. 467 unit assertions (+29). Pin unchanged (6.2.43).

### Added
- **`src/inhist.cyr`** — the input-history ring. A PURE, unit-tested core: a 128-slot
  ring of submitted lines with **ignoredups** (a line identical to the newest is not
  re-stored) + skip-empty, O(1) eviction when full (the same ring shape as
  `src/feed.cyr`), and a navigation cursor (`inhist_nav_up`/`_down`/`_reset`/`_at_draft`)
  over `[0, count]` where `count` is "the live draft". Session-local memory only.
- **Recall in the TUI** (`src/tui.cyr`) — `_tui_recall_*` stashes the in-progress draft,
  loads a recalled line into the `led_*` composer (cursor at end), and restores the draft
  past the newest. Bound in `tui_loop` to Up/Down **in composer focus with the slash
  palette closed at the start of recall** (so Up/Down stay free while you compose a
  `/command`); once navigating, it continues regardless so a recalled `/cmd` doesn't
  strand you. A `↑↓ history` hint appears on the hint row once there is history to recall.
- **`test_inhist`** (+29): the ring (store/ignoredups/skip-empty/eviction/order), the full
  nav state machine (draft↔newest↔oldest, clamps, the draft boundary), and the composer
  load/stash/restore glue.

### Notes
- **TUI-only by construction** — recall needs the raw-mode composer's per-keystroke
  editing; the line-mode REPL reads through the kernel's cooked line discipline
  (`read_line`), which thoth does not replace. So the REPL / piped / CI floor is
  **byte-identical** (this code is never reached off the PT_RICH path; the hint is
  byte-identical when history is empty — the common first-use state).
- **Persistence is the next slice (0.11.2).** The spec's opt-in on-disk history file
  (`0600` when enabled, off by default) is deliberately separated — it adds file I/O,
  path resolution, and a security surface that earns its own pre-cut review. This cut is
  in-memory only, so the **default** experience (no persistence) is delivered in full and
  there is no on-disk footprint to secure yet.
- **Pre-cut adversarial review (4 perspective-diverse lenses — memory/bounds, ring +
  nav-cursor correctness, byte-identical floor + consumer posture, Cyrius-language +
  integration)**: zero confirmed findings (the lone raised item was a refuted
  maintainability nit — the `tui_loop` elif ordering is load-bearing; documented inline).
  The TUI render itself verifies on a real tty (`THOTH_TIER=rich`), not the harness.

## [0.11.0] - 2026-06-25

**One-shot / argv front-door — the 0.11.x keystone.** thoth becomes a first-class shell
citizen: a non-interactive mode that runs ONE turn and prints the answer, so it composes
in pipes and scripts.

```
thoth 'review this diff'              # run one task, print the answer, exit
git diff | thoth 'review this'        # piped stdin is APPENDED to the task
cat err.log | thoth 'explain'
thoth -p < prompt.txt                 # piped stdin IS the whole task
thoth 'draft' | thoth 'critique it'   # chains cleanly (stdout = answer only)
thoth --version   ·   thoth --help
```

It owns **no new spine path** — a one-shot turn runs through the EXISTING `cmd_task →
hoosh_send / agent_turn` seam; thoth adds only a new input source (argv + slurped stdin)
and a clean output contract. Mode is gated on **explicit argv intent**, NOT `isTTY ==
false` (piped stdin already drives the line-REPL), so with no argv task thoth falls
through to the TUI/REPL unchanged — the piped/CI floor stays **byte-identical**. See
[ADR-0011](docs/adr/0011-one-shot-argv-front-door.md). Opens the **0.11.x terminal-citizen
line** (the SecureYeoman-TUI-review backlog). 438 unit assertions (+13). Pin unchanged
(6.2.43).

### Added
- **`src/oneshot.cyr`** — the one-shot front-door. A PURE argv classifier (`_oneshot_parse`
  → `ONESHOT_NONE`/`RUN`/`VERSION`/`HELP`, joining positionals into a bounded heap task
  buffer; unit-tested via a hand-built argv snapshot), `oneshot_mode` (snapshots
  `argc`/`argv` over the portable args API — Linux `/proc/self/cmdline`, AGNOS the captured
  rsp, capped at 8 args so long tasks belong on stdin), `_oneshot_append_stdin` (slurps
  stdin as the payload only when fd 0 is **not** a tty), and `one_shot_run` (the orchestrator).
- **Clean-stdout contract.** The turn runs with output **discarded** (new `OUT_NULL` sink
  mode in `src/util.cyr`) so no human-progress chrome leaks; `one_shot_run` then prints
  ONLY the accumulated reply (`hoosh_last_reply`) to fd 1, with a trailing newline.
  Diagnostics (transport/HTTP error, empty reply, denied authorization) go to **stderr**
  (`emit_err`). Exit 0 on a real answer, nonzero otherwise.
- **`--version` / `-v` and `--help` / `-h`** (to stdout, exit 0).
- **`test_oneshot`** (+13): the argv classifier (`NONE`/`RUN`/`VERSION`/`HELP`, `-p` force,
  flag-vs-positional, positional joining) and the bounded task buffer.

### Security / degrade-closed
- **The t-ron confirm gate denies in one-shot** (`src/gate.cyr`): a non-interactive
  invocation can't safely authorize and the prompt would be discarded under `OUT_NULL`, so
  it fails **closed** — denied, announced on stderr, never a silent allow or a blocking
  invisible prompt.
- A **bound-policy DENY/FLAG** is mirrored to stderr in one-shot (`_gate_verdict_err`), so a
  refusal under `OUT_NULL` is announced, not silently swallowed.

### Notes
- **Pre-cut adversarial review (4 lenses, every finding verified)** confirmed the core sound
  (memory discipline, byte-identical floor via explicit-intent gating, consumer posture,
  degrade-closed exit codes, the confirm guard placed before `read_line`). It caught three
  honest-omit/contract gaps, **all fixed before cut**: (1) `gate_init`/`log_init` startup
  chrome leaked to stdout before one-shot dispatch when `[tron].policy`/`[log].file` were
  configured — fixed by classifying the mode first and discarding init chrome under
  `OUT_NULL` (and converting two raw `println` in `log.cyr` to the mode-aware `oprintln`);
  verified: `--version`/one-shot stdout is byte-clean with `[log]` set, REPL floor
  unchanged. (2) A streaming agentic turn that hit the iteration cap left interim narration
  in the reply accumulator, so one-shot could print it as a successful answer — fixed by
  clearing the accumulator on max-iters (`src/agent.cyr`) so one-shot reports failure
  (exit nonzero). (3) The bound-DENY stderr mirror above.
- A live one-shot **success** round-trip (a real answer on stdout) is a host-side step — the
  build sandbox blocks a compiled binary's TCP and a real call costs tokens; the wiring is
  covered by the smoke (clean stdout/stderr split + exit codes on the error paths) and the
  unit tests.
- Known: one-shot is **quiet** (progress discarded; the gateway's verbose error *body* is
  not surfaced — the concise stderr line + nonzero exit are). Run interactively or with
  `[hoosh].stream=false` for the body.

## [0.10.3] - 2026-06-25

**Cost — the second data producer (0.10.x arc).** thoth now surfaces a running session
**cost** (`$d.cc`), priced from hoosh's own token usage times an opt-in, user-declared
`[pricing.<model>]` rate. Cost is **priced at accumulate** — each response is costed with
the model active at that moment — so a mid-session `/model` switch is costed correctly
(a single end-of-session multiply would be wrong across switches). It follows the
**omit-until-present** doctrine ([ADR-0010](docs/adr/0010-data-producer-honest-omit.md)):
the field appears only once a priced response arrives — never a faked `$0` — and `/state`
announces the gap (unconfigured, or a model with no rate) honestly. hoosh owns the token
counts; thoth only multiplies them by the rate you declare. 425 unit assertions (+32).
Pin unchanged (6.2.43).

### Added
- **`[pricing.<model>]` config** (`src/config.cyr`): per-model `input`/`output` rates in
  integer **micro-USD per 1,000 tokens** (= USD-per-1M × 1000; `$3.00/1M → 3000`,
  `$0.25/1M → 250`). Cached at load into a stable fixed table (cap 32 models) keyed by the
  model id — matched **verbatim** against the bracket text, so ids with dots/dashes work.
  `config_price_input`/`config_price_output` return `-1` when a rate is undeclared;
  `_cfg_int` distinguishes an omitted key (`-1`) from an explicit `= 0` (declared free).
- **Pure cost math** (`src/hoosh.cyr`, `src/session.cyr`): `hoosh_cost_micro(p,c,in,out)
  = (p·in + c·out)/1000` (micro-USD); `cost_fmt` renders `$d.cc`, **truncating down** to
  whole cents so cost is never overstated.
- **Session cost tally** (`src/session.cyr`): `session_cost_micro` / `session_cost_seen`
  / `session_cost_unpriced_count` (+ `session_add_cost` / `session_note_unpriced`), cleared
  by `/reset`. `_hoosh_account_usage` folds tokens **and** cost from each response's usage
  (prompt/completion/total), wired into all four turn paths — blocking + SSE, hoosh + agent.
- **`$d.cc` in the TUI status bar** (after `tok`, **omitted** until a priced response) and a
  **`cost` row in `/state`** (the total once priced, else an honest absent line; a partially-
  priced session names how many responses were unpriced-and-omitted).
- **`test_cost`** (+32): the pricing math, the `$d.cc` formatter, the `[pricing]` table
  (verbatim dashed-id match, missing-key → `-1`), the accumulator + honest-omit flags, and
  an **end-to-end** assertion pricing a real usage body through the active model → `[pricing]`
  → accumulator, plus the unpriced- and half-declared-model degrade paths.

### Notes
- **Pre-cut adversarial review (4 lenses, every finding verified)** confirmed the core sound
  (cost_fmt sizing, pointer stability, byte-identical floor, truncation honesty, clean
  spine-consumer posture, price-at-accumulate correctly wired across all paths + multi-round
  agentic turns + the streaming usage frame). It caught one honest-omit gap, fixed before cut:
  a **half-declared** `[pricing.<model>]` (only `input` or only `output`) used to bill the
  missing side at `$0` and show an understated total — now any undeclared rate degrades the
  model to **unpriced + noted** (`&&` → `||` guard), with a regression test.
- **Keying contract:** `[pricing.<model>]` must match the model id thoth **requests**
  (session `/model`, else `[hoosh].model`, else the literal `"default"` under hoosh routing).
  Price a default-routed session with `[pricing.default]`, or set `[hoosh].model`. Documented
  in `thoth.cyml.example`.
- The piped/CI floor stays byte-identical (status field TUI-only; the `/state` row emits 0
  escapes at T0 — verified). A live priced round-trip is a host-side step (the build sandbox
  blocks a compiled binary's TCP); the math + wiring are covered by `test_cost`.

## [0.10.2] - 2026-06-25

**Token usage — the first data producer (0.10.x arc).** thoth now surfaces a live
`tok <n>` session token count, sourced from hoosh's own `usage.total_tokens` and
summed across the session (including every iteration of an agentic turn and across
mid-session model switches). It follows the **omit-until-present** doctrine
([ADR-0010](docs/adr/0010-data-producer-honest-omit.md)): the field appears **only
once hoosh actually reports usage** — never a `0` or `(n/a)` placeholder — and
`/state` carries an honest absent line until then. hoosh owns the count; thoth only
sums what it is told. 393 unit assertions (+13). Pin unchanged (6.2.43).

### Added
- **`hoosh_extract_usage`** (`src/hoosh.cyr`): pulls `usage.total_tokens` out of a
  response body (the blocking completion, or a streaming usage frame) as an int, or
  `-1` when absent — pure, unit-tested. The shared `_hoosh_usage_total` core lets the
  SSE callback read the figure from the value it already parsed (no double-parse per
  frame).
- **Session token tally** (`src/session.cyr`): `session_tokens` / `session_tokens_seen`
  / `session_add_tokens` — a running sum plus a seen-flag so "0 tokens" is
  distinguishable from "no usage yet"; only a real (`>= 0`) figure flips the flag, so
  an absent report never fakes presence. Cleared by `/reset`.
- **`tok <n>` in the TUI status bar** (`src/tui.cyr`) — shown after `turns`, **omitted
  entirely** until usage is seen.
- **`tokens` row in `/state`** (`src/commands.cyr`) — the running total once reported,
  else `(none reported yet — shows once hoosh returns usage)`.
- **`test_usage`** (+13): `hoosh_extract_usage` across a blocking body, a streaming
  usage frame (`choices:[]` + `usage`), a plain delta frame, a `usage` without
  `total_tokens`, and an unparseable body; the accumulator's sum / seen-flag / absent-
  report-ignored / `/reset`-clears semantics.

### Changed
- **Streaming requests carry `stream_options:{include_usage:true}`** (`hoosh_build_request`,
  `hoosh_build_messages`, `agent_build_request`) so the gateway appends a final usage
  frame to the SSE stream — without it a streamed turn carries no token count. The
  three streaming request-shape assertions ride forward.
- **`_hoosh_sse_cb`** now parses each frame once (was: delegating to
  `hoosh_extract_delta`, which re-parsed) and reads both the content delta and the
  trailing usage frame on the same pass.

### Notes
- The piped/CI floor stays clean: the status field is TUI-only and the `/state` row
  emits no escapes at T0 (verified: 0 escape bytes). The `/state` surface gains one
  honest row — a deliberate field addition, not a regression of existing output.
- Live hoosh round-trip (a turn returning a real `usage`) is a host-side step — the
  build sandbox blocks a compiled binary's TCP; the wire shape is covered by the unit
  tests.

## [0.10.1] - 2026-06-25

**Toolchain refresh to Cyrius 6.2.43.** Maintenance: the source pin moves `6.2.40 →
6.2.43` (`cyrius.cyml` + a `lib/` re-sync via `cyrius lib sync` — 67 floor modules), so
the pin matches the installed `cycc` again and the toolchain-drift warning is gone. **No
thoth source change** — 380 unit assertions pass unchanged on the new floor and x86_64
Linux builds + ships as before. The `run_capture` arity warning the older `cycc` surfaced
also cleared.

### Notes
- One **benign** build warning remains and is accepted: `lib/sandhi.cyr` calls
  `_sandhi_conn_open_v6_fully_timed_a` with 8 args (missing the TLS `ctx`) in the
  HTTP/**2** connection-promotion path (`_sandhi_http_try_h2_promote_a`). That path runs
  **only for pooled requests**; thoth issues one-shot `sandhi_http_post` /
  `sandhi_http_stream` with `opts = 0` (no pool), so it takes the HTTP/1.1 path and never
  reaches the call — unreachable from thoth at runtime. It is an upstream sandhi h2-path
  inconsistency (the promote call-site lags the 9-arg signature), not a thoth bug; `lib/`
  is vendored and never hand-edited. The hoosh/daimon live round-trip on 6.2.43 is a
  host-side step (the build sandbox blocks a compiled binary's TCP).

## [0.10.0] - 2026-06-25

**`/theme` — dark / light (M7).** A runtime color-theme switch over the existing
semantic-role surface: a theme axis now sits in front of the role color tables, so a
theme is just a different role→color mapping. `dark` is today's amber (byte-identical
default); `light` is the mockup's warm-light palette. Switch with `/theme dark|light` or
toggle with **⌃T** in the TUI; the active theme shows in the status bar and `/state`.
`rainbow` is announced as not-yet-available (it's a per-grapheme HSV render mode, not a
role table — it needs the anuenue lib vendored, a separate effort) — never faked. Opens
the **0.10.x arc** (themes + data producers). 380 unit assertions (+14). Pin unchanged
(6.2.40).

### Added
- **The theme axis** (`src/ui.cyr`): `_ui_rgb`/`_ui_idx256`/`_ui_code16` now branch on
  `_ui_theme` into `_dark` (the pre-0.10.0 values verbatim) and `_light` leaves;
  `ui_set_theme(t)` rebuilds the cached SGR table under the new theme while keeping the
  detected tier/depth; `ui_theme`/`ui_theme_name`/`ui_theme_from_name`. PT_PLAIN stays
  empty-string under any theme, so the piped/CI floor is byte-identical. `test_theme`
  (+12): the dark byte-identical anchor, the light palette, the T1 rebuild, and the
  PT_PLAIN floor under both themes.
- **`/theme` command** (`src/commands.cyr`) + the **⌃T** toggle (`src/tui.cyr`): bare
  `/theme` shows the active theme + choices; `/theme dark|light` switches; `/theme
  rainbow` honestly degrades. The status bar gains a `theme <name>` field and `/state` a
  `theme` row.

### Known limitations
- A theme switch re-colors the chrome (status bar, composer, tree) and all NEW output;
  existing feed lines keep their baked-in colors (the feed is a byte transcript) — run
  `/clear` for a fully re-themed window. At 16-color, `light` shares the dark codes (the
  named-color floor can't render warm-light hues). Each switch leaks ~390 B into the
  bump heap (bounded; switches are rare). rainbow is deferred (needs anuenue).

## [0.9.5] - 2026-06-25

**Version single-source + the TUI welcome banner + status-bar version.** Small polish
and infra ahead of the 0.10.x arc. The runtime version is now derived from one place —
the `VERSION` file — and the TUI gains the full scribe greeting + its version in the
status bar.

### Added
- **The full welcome banner in the TUI feed** — the alt-screen view now seeds the scribe
  greeting (sourced from the avatara persona, mirroring the line-REPL banner) instead of
  a one-line note: `<name>, <role> - {(o>` · the THOTH backronym tagline · `READY — type
  a task, or /help. Ctrl-X exits.`
- **The version in the status bar** — `{(o> thoth (<version>)  model …  turns …  surface
  …`, read from the single version source.

### Changed
- **Version is a single source of truth (`VERSION`).** New `scripts/gen-version.sh`
  generates `src/version.cyr` (`thoth_version()` — the one runtime copy) from the
  `VERSION` file; `scripts/build.sh` regenerates it before every build so it can't drift,
  and the generated file is committed so a raw `cyrius build` stays in sync. The banner,
  the `/state` build line, and the status bar all read `thoth_version()` — the previously
  scattered `"thoth X.Y.Z"` literals are gone. (`cyrius.cyml` already read `VERSION` via
  `${file:VERSION}`.) The per-release version sync is now: edit `VERSION`, run
  `gen-version.sh` (or build), bump the CHANGELOG header.

## [0.9.4] - 2026-06-25

**`/clear` + feed scrollback (M7).** Two quality-of-life additions to the T2 TUI, both
on the self-managed feed the 0.9.1 redraw model already provides. `/clear` empties the
content window; **Shift-↑/↓** (the non-mouse wheel fallback) and **PageUp/PageDown**
page back through the retained feed history (the ring keeps the last 2048 lines). A new
turn jumps back to the newest output. The REPL / piped / CI floor is unchanged. 366 unit
assertions (+4). Pin unchanged (6.2.40).

### Added
- **`/clear` command** (`src/commands.cyr`, `src/feed.cyr`): clears the content window.
  In the TUI (output captured, OUT_RING) it empties the feed ring (`feed_clear` — the
  post-dispatch repaint shows a clean window); in the line REPL on a real terminal it
  clears the screen; piped/CI it is a no-op so nothing leaks. Distinct from `/reset`
  (which clears the conversation *context*, not the screen). Listed in `/help` + the TUI
  slash palette.
- **Feed scrollback** (`src/tui.cyr`): **Shift-↑/↓** scroll a few lines (CSI `1;2A`/
  `1;2B`), **PageUp/PageDown** a screenful (CSI `5~`/`6~`), paging back into the ring's
  retained history (`feed_repaint` now honors `feed_scroll()`; `_tui_feed_scroll_by`
  clamps to the available history). Works in either focus (the tree keeps its own ↑/↓).
  Submitting a turn resets the scroll to the bottom so fresh output is always visible.

## [0.9.3] - 2026-06-25

**The togglable file-tree pane (M7).** A keyboard-navigated (no-mouse) inline
expand/collapse tree of the working directory, shown as a left column — the headline
of the M7 presentation arc, made possible by the 0.9.1 self-managed feed + escape-aware
clip. Toggle with **Ctrl-B**; **Tab** focuses it; **↑/↓** move, **→/←** expand/collapse,
**Enter** reads a file (or toggles a folder). The feed paints into the narrowed right
column; the tree paints the left. Kept portable — rooted at `$PWD` (no Linux-only
syscall), so `src/ftree.cyr` compiles for every target — and hidden by default, so the
REPL / piped / CI floor stays byte-identical. Adversarially reviewed pre-cut (4 lenses,
every finding verified): zero correctness/crash/floor/security findings. 362 unit
assertions (+21). Pin unchanged (6.2.40).

### Added
- **`src/ftree.cyr` — the file-tree pane.** A PURE, unit-tested core: the layout
  geometry (`tui_tree_w`/`tui_feed_left`/`tui_feed_width` — tree `[1, tree_w]`, a `│`
  separator, feed `[tree_w+2, cols]`; all collapse to a full-width feed when hidden) and
  the flattened-tree model (`ftree_move`/`ftree_collapse_at` + the splice on expand +
  `ftree_path`, which reconstructs a node's absolute path by walking ancestors). Plus the
  I/O listing (`ftree_load`/`ftree_expand` via `lib/fs.cyr` `dir_list`/`is_dir`,
  dirs-first, rooted at `$PWD`). `test_ftree` (+21): geometry, the splice/collapse
  mechanics, ancestor-walk paths, and a real `src/` listing smoke.
- **The two-column TUI** (`src/tui.cyr`): `feed_repaint` paints the feed into the right
  column via the 0.9.1 escape-aware clip; `tui_draw_tree` paints the tree (dir blue /
  file muted, the selected row a reverse-video bar) + the separator. New keys
  (Ctrl-B / Tab / ↑ / ↓) and a focus model (`_tui_focus`); the terminal cursor stays on
  the composer during tree nav (the bar is the tree's selection). Hidden by default.

### Changed
- **Enter on a file reads it immediately and keeps focus on the tree** (so you browse
  file-to-file without the composer stealing focus). The read runs through the normal
  capture/dispatch path, so its output lands in the feed.

### Known limitations (→ later)
- The tree caps at 256 visible nodes; beyond that it truncates (rare in practice; no
  alphabetical sort within the dirs-first grouping yet). An empty expanded folder shows
  the `▾` marker with nothing under it.

## [0.9.2] - 2026-06-25

**Instant SIGWINCH resize + the working spinner + incremental streaming paint (M7).**
The second course on the 0.9.1 self-managed feed: now that thoth owns the feed, a
terminal resize is a pure recompute+repaint, the streamed response paints as it
arrives, and a "working" indicator shows during a turn. Built entirely on the
vendored darshana substrate (signalfd) + the stdlib epoll wrappers — no hand-rolled
floor. The REPL / piped / CI floor stays byte-identical (the streaming hook no-ops off
the TUI; `_out_mode` defaults to OUT_FD1). Adversarially reviewed pre-cut (4 lenses,
every finding verified against the code): zero correctness/hang/crash/floor/security
findings. 341 unit assertions (+4). Pin unchanged (6.2.40).

### Added
- **Instant SIGWINCH resize** (`src/tui.cyr`): the bare blocking key-read is replaced
  by an **epoll multiplex** of stdin + a SIGWINCH signalfd (`tty_open_signalfd(
  TTY_SIGMASK_WINCH)`, `sys_epoll_create`/`_ctl`/`_wait`). Idle, the loop blocks in
  `epoll_wait`, so a resize wakes it **instantly** — not on the next keystroke (the
  0.9.1 limitation) — and `tui_relayout` recomputes geometry + full-repaints at the new
  size. A resize during a blocking dispatch queues on the level-triggered signalfd and
  is serviced on return (an accepted gap). Where epoll/signalfd are absent the loop
  falls back to the 0.9.1 blocking read (no instant resize) — degrade closed.
- **Incremental streaming paint** (`src/tui.cyr`, `src/feed.cyr`): `feed_repaint` now
  renders the **unsealed pending line** (an in-progress streamed response, no newline
  yet) as a virtual bottom row, and the new `feed_stream_tick` — pinged from the hoosh
  and agent SSE callbacks on each chunk — repaints it so a streaming turn renders **as
  it arrives** in the TUI (it was captured-but-not-shown-until-completion in 0.9.1).
  Off the TUI (OUT_FD1) the tick is a no-op (the chunk's `emit` already wrote live), so
  the REPL stream is byte-identical.
- **The working spinner** (`src/tui.cyr`): a braille indicator (`spin_glyph`, +
  `spin_advance`/`spin_begin`/`spin_end`/`spin_paint`) on the hint row for the dispatch
  window. The main loop is blocked inside `dispatch()` during a turn, so the only
  in-dispatch heartbeat is the SSE callback: a **streaming** turn animates the spinner
  per chunk; a **blocking** turn / `/run` holds the same glyph still — honest, never
  faked motion. Suspended across an interactive gate confirm (which owns the
  composer/hint rows) and resumed after. `test_spinner` (+4): the pure frame cycle.

### Fixed
- **The SIGINT signalfd is now closed on teardown** — `tty_open_signalfd(SIGINT)` was
  opened-and-forgotten since 0.9.0, leaking the fd and leaving SIGINT blocked on the
  thread after exit. `tui_events_teardown` now closes both signalfds (restoring the
  signal mask) and the epoll fd on every exit path.

### Known limitations (→ 0.9.3)
- The togglable **left-column file-tree pane** is next (the self-managed feed + the
  escape-aware clip are its prerequisites, both in place since 0.9.1). No
  scrollback-scroll keys yet (the feed pins to the newest screenful).
- SIGWINCH during a blocking dispatch repaints on dispatch return, not mid-turn;
  the cursor may flicker through the feed rows during a streaming repaint (cosmetic).

## [0.9.1] - 2026-06-24

**The self-managed feed-redraw model (M7).** The T2 TUI's feed stops relying on the
DECSTBM terminal-scroll trick and becomes thoth-owned: dispatch output is captured
into a line ring (`src/feed.cyr`) and the visible window is PAINTED each frame. This
is the foundational change the rest of M7 needs — a togglable left-column file-tree
pane (0.9.3) and instant SIGWINCH resize (0.9.2) are only possible once thoth owns the
feed content (DECSTBM sets only top/bottom margins, so terminal-native scroll always
spans the full width). The capture mechanism is a **surface-routed output sink** — no
fd-1 redirection, which would have forked the floor (AGNOS has no `sys_dup2`) and
broken the interactive gate confirm — so the REPL / piped / CI floor stays
byte-identical (a golden `/help`+`/state`+`/seams` diff is unchanged across the
206-site rename) and the t-ron confirm stays answerable. Adversarially reviewed
pre-cut (5 lenses, every finding verified against the code): zero
correctness/crash/floor/security findings. 337 unit assertions (+42). Pin unchanged
(6.2.40).

### Added
- **`src/feed.cyr` — the self-managed feed ring + escape-aware clip.** A ring of 2048
  lines × 2 KiB (one 4 MiB bump alloc) capturing dispatch output, sealed per newline
  (the `\n` not stored — the painter supplies row breaks), evicting the oldest in O(1)
  when full. The load-bearing PURE primitive is
  `feed_clip(dst, dst_cap, src, src_len, max_cols)`: it paints a stored line into a
  width-W column, passing ANSI color escapes through verbatim (zero width), never
  severing a CSI or a UTF-8 glyph, **suppressing `ESC[…K`** (which would erase to the
  physical EOL and scribble a neighbour column), appending a defensive reset if a
  color span is left open at the clip point, and never writing past `dst_cap`.
  Store-time truncation is escape-boundary-aware (a slot never ends mid-escape).
  `test_feed` / `test_feed_ring` (+31): the clip width/escape/`dst_cap`/`ESC[K`/UTF-8
  cases and the ring seal/evict/flush machine.
- **The output-capture sink** (`src/util.cyr`): `_out_mode` (OUT_FD1 default /
  OUT_RING), `emit`/`emit_n` gain a one-line branch routing to `feed_write` when
  capture is armed, `emit_raw`/`emit_raw_n` ALWAYS reach fd 1 (the chrome + painter
  use these, structurally immune to OUT_RING self-recursion), and `oprintln`/`ofmt_int`
  shadow the stdlib `println`/`fmt_int` (which bypass `emit` and write fd 1 directly) —
  byte-identical to their twins under OUT_FD1, captured under OUT_RING. `test_capture`
  (+11): mixed-call logical-line reconstruction + shadow byte-identity (incl. zero and
  negatives).
- **The self-managed painter** (`src/tui.cyr`): `feed_repaint` paints the newest feed
  lines into the feed band each frame (via `emit_raw`, so it is safe even while capture
  is armed); `tui_run_line` arms capture around the dispatch window, echoes the
  submitted command immediately, and repaints on return; the DECSTBM scroll region is
  gone. A welcome line seeds the feed at launch.

### Changed
- **The dispatch tree routes through the capture sink** — a mechanical rename of
  `println`/`fmt_int` to the mode-aware `oprintln`/`ofmt_int` across the 9 dispatch
  files (206 sites). Verified overload-safe (thoth source carries no `: i64`
  annotations, so cyrius's `println(i64)→println_int` overload can't fire) and
  byte-identical on the floor (the golden diff is unchanged).
- **The t-ron gate confirm** (`src/gate.cyr`) brackets back to the live screen when
  capture is armed (`tui_confirm_begin`/`tui_confirm_end`): it seals + repaints the
  dispatch output so far (so the user sees e.g. the `/write` diff), then drops to
  OUT_FD1 with the cursor on the composer row so the prompt and its cooked y/N echo are
  VISIBLE rather than buried in the ring, then resumes capture. The REPL/piped path
  (OUT_FD1) skips the bracket entirely — fail-closed semantics and byte output
  unchanged (verified: piped `/write` and `/run` deny/allow paths intact).

### Known limitations (→ 0.9.2 / 0.9.3)
- **Streamed SSE output is not painted incrementally** in the TUI — it is captured and
  appears when the turn completes (the line REPL still streams live). Incremental paint
  lands with the spinner in 0.9.2 (both ride hoosh's per-chunk callback).
- **Instant SIGWINCH resize** and the **working spinner** are 0.9.2; the **togglable
  file-tree pane** is 0.9.3 — the self-managed feed is their prerequisite, now in place.
- **No scrollback-scroll keys yet** — the feed pins to the newest screenful (the ring
  retains 2048 lines for when scroll keys land). Diff-row background tint covers the
  text width, not the full row, in the captured feed (`ESC[K` is suppressed).

## [0.9.0] - 2026-06-24

**The T2 rich-TUI front-end (M7).** thoth gains an interactive alt-screen TUI — a
pinned status bar, a scrolling feed, a raw-mode composer with line editing, a
slash-command palette, and keybinding hints: the jump from a colored REPL to a TUI
app. It activates only at the T2 tier on a real terminal (`THOTH_TIER=rich`); the
line-mode REPL stays the guaranteed fallback for pipes / CI / lower tiers (piped
output byte-identical). Built on the vendored darshana TTY substrate. The new module
was adversarially reviewed (4 issues found, all fixed) before this cut.

### Added
- **`src/tui.cyr` + vendored `src/vendor/darshana.cyr`** — the alt-screen T2 layout:
  - **Pinned status bar** (`{(o> thoth · model · turns · surface`), **togglable with
    Ctrl-G** (keyboard, no mouse — the feed reclaims the row when hidden).
  - **Scrolling feed** (a DECSTBM scroll region); the composer clears the instant you
    press Enter, so the sent line moves into the feed and the response streams below.
  - **Raw-mode composer** — a line editor (insert / Backspace / ←→ / Home/End / Ctrl-U)
    with horizontal scroll so long lines never wrap onto the chrome.
  - **Slash-command palette** — a live-filtered command list on the hint row while you
    type a `/command` token.
  - **Exit**: `Ctrl-X` (the clean, signal-free close) or `Ctrl-C` fallback or `/quit` —
    all restore the terminal (cooked + scroll region + alt-screen) cleanly. (A real
    stdin EOF — terminal closed — also exits.)
  - Detection: `THOTH_TIER=rich` + a real tty → PT_RICH → the TUI; else the REPL.
  - Pure pieces unit-tested (`test_tui`, +25): line-editor state machine, geometry,
    palette matchers.

### Fixed (pre-cut adversarial review of src/tui.cyr)
- **SIGINT can no longer garble the terminal** — Ctrl-C during the cooked-mode dispatch
  window (a slow `/task` / `/run` / `/call`) raised an unhandled SIGINT that killed
  thoth with the alt-screen still up. SIGINT is now blocked for the TUI session.
- **Composer can't scribble the chrome** — long lines are clamped to the visible width
  with a horizontal-scroll window.
- **Raw-mode re-entry after dispatch is checked** — a failed re-raw ends the session
  cleanly instead of spinning half-cooked.

### Known limitations (→ 0.9.1)
- **Mid-session resize** redraws on the next keystroke / submit / toggle, not the
  instant the terminal changes size (SIGWINCH handling lands with the file-tree pane).
- **The file-tree pane** is not yet present — it needs the feed-buffer redraw model.

## [0.8.6] - 2026-06-24

**Diff row background tint (M7 Phase 2d).** Add/del diff rows now carry a subtle
background tint — green for additions, red for deletions — with the syntax-highlighted
code on top, completing the mockup's diff card. Only at 256-color and up; degrades to
the gutter-only style at 16-color and to plain bytes when piped (byte-identical floor).

### Changed
- **Tinted diff rows** — `_diff_emit_line` sets a per-row background (`ui_bg`), uses
  fg-only resets (`ui_reset_fg` → `ESC[39m`) so the tint survives the colored spans,
  and fills the row to its end (`ui_eol` → `ESC[K`) before a final full reset. New
  `ui_bg` / `ui_eol` / `ui_reset_fg` surface accessors + a bg-escape builder. T0 /
  16-color / context rows are untinted, so piped/CI output is unchanged.

## [0.8.5] - 2026-06-24

**Syntax-highlighted diff bodies (M7 Phase 2c).** The colored diff card now
syntax-highlights the line bodies too — keywords amber, strings green, and the rest —
sharing the SAME coverage-guarded highlighter `/read` uses (`_hl_span`), so no byte is
dropped or reordered. The green `+` / red `−` gutter + faint line numbers carry the
add/del signal; the grammar is auto-detected from the file path. Plain when piped.
(The mockup's per-row background tint is left as future polish.)

### Changed
- **Diff line bodies are syntax-colored** — `diff_render` detects the grammar from the
  path and tokenizes each line via vyakarana; context / add / del bodies all render in
  token colors with the structural gutter on top. T0 and unknown-language fall back to
  the plain body.
- **One shared highlighter** — `_hl_span` + `_tok_role` moved into `src/diff.cyr`, so
  `/read` and the diff bodies use a single tested, coverage-guarded path instead of two.

## [0.8.4] - 2026-06-24

**Syntax highlighting via vyakarana (M7 Phase 2b).** `/read` now renders source files
syntax-colored — keywords amber, strings green, numbers/preprocessor blue, comments
faint, operators muted — through the T1 surface, plain when piped. Consumes the
vendored vyakarana tokenizer (no hand-rolled highlighter), and the rendering is
coverage-guarded so the FULL file is always shown verbatim, only colored.

### Added
- **Vendored `src/vendor/vyakarana.cyr`** (2.2.3) — the AGNOS source-code tokenizer
  (45 grammars incl. Cyrius; 10 stable token kinds). Clean integration: no symbol
  collisions, all of its stdlib deps already present in thoth.
- **`/read` syntax highlighting** — `detect_language(path)` → `tokenize_stream_*` →
  token kind mapped to a color role (`_tok_role`). Unknown languages / the plain tier
  fall back to verbatim. A cursor guard emits any uncovered gap + trailing bytes plain,
  so highlighting never drops or reorders a byte (verified: highlighted-then-stripped
  equals the file exactly). The `/read` header is colored too (path blue, frame faint).
  `test_highlight` (+7).

## [0.8.3] - 2026-06-24

**Diff producer + colored hunks (M7 Phase 2).** `/write` now reads the old file and
renders a colored old→new diff before committing — the first step from *formatting*
into a real *capability* (the first diff DATA thoth produces). An adversarial 3-lens
review (memory / LCS-correctness / edge+integration, each finding double-verified)
cleared the engine and caught two honesty-contract gaps, both fixed before this cut.

### Added
- **`src/diff.cyr`** — a bounded (256-line) LCS line-diff: `diff_render` (the colored
  card: green `+` add / red `−` del / faint context, line numbers, blue path header,
  green/red `+A −D` counts, through the T1 surface — plain when piped) + the pure
  `diff_stats` (add/del counts). Reused buffers, no per-call accretion; an over-cap
  input summarizes honestly rather than running away. `test_diff` (+7).
- **`/write` shows the diff** of the proposed change (old on disk → new content)
  after the t-ron gate and before the write; path / denied / wrote lines colored.

### Fixed
- **Newline-aware line identity** — a line ending in `\n` no longer compares equal to
  one that doesn't, so rewriting a file that lacked a trailing newline is shown as a
  real change (was `+0 −0` while the committed bytes changed). The card never
  under-reports what is written.
- **Old-file truncation is announced** — an old file over 64 KB is no longer silently
  diffed against a truncated copy; `/write` prints `(old file > 64KB — diff skipped)`
  (degrade-closed, announced — never a fake).

## [0.8.2] - 2026-06-24

**Color breadth — the rest of the core views (M7 Phase 1b).** Extends 0.8.1's
palette to the remaining surfaces, all through `src/ui.cyr`'s semantic roles at T1.
Still no new substrate; output stays **byte-identical when piped/CI** (verified: 0
escape bytes across `/help` + `/state` + `/seams`; `/help` column alignment intact).

### Changed
- **`/state`** — labels faint, model + build version accent, seam `absent` states
  faint, `parallel` / live surface tier green, status notes muted.
- **`/help`** — command tokens in accent amber, descriptions muted (alignment
  preserved exactly).
- **`/models`** + **`/models <provider>`** — header accent, the active routing
  target marked with a green `*` and its id in accent, other ids in the warm fg.
- **`/tools`** — header accent, tool names accent, descriptions muted.
- **Turn lines** — the `-> hoosh (…)` / `-> daimon …` request lines dim the framing
  to faint and lift the model/tool name to accent.
- New surface helper `ui_emit_n(role, ptr, n)` for `Str` (ptr,len) spans.

## [0.8.1] - 2026-06-24

**Design-palette color across the core surfaces (M7 Phase 1a).** First visible step
of the 0.8.x design arc: the banner, `/seams`, the agent loop's tool-call/result
lines, and the t-ron gate verdicts now render through the semantic color roles
(`src/ui.cyr`) at T1 — the warm amber palette from the mockup. Still pure T1 (no new
substrate); output stays **byte-identical when piped/CI** (every role resolves to the
empty string on the T0 floor — verified: 0 escape bytes piped).

### Changed
- **Banner** — persona name/role + `thoth` brand in accent amber, tagline muted.
- **`/seams`** — the live capability ladder is colored: seam names accent, binding
  mode green (wired) / faint (absent), capability effect green (full) / amber
  (degraded) / red (absent) — so "degrade closed" is now visible (t-ron reads
  `absent` binding in gray but `degraded` effect in amber).
- **Agent loop** — `tool-call:` lines color the tool name accent + args muted;
  `result:` label faint.
- **t-ron gate** — `allow` green, `DENY` red, `FLAG` + the fail-closed confirm
  prompt amber.
- New surface helpers `ui_emit(role, s)` / `ui_label(s)`.

## [0.8.0] - 2026-06-24

**Presentation surface — the render foundation (M7 Phase 0).** Opens the **0.8.x
arc** that brings thoth's front-end toward the warm-amber agentic-IDE design
([ADR-0009](docs/adr/0009-presentation-capability-ladder.md)). Presentation is now a
capability tier — **T0 plain → T1 ANSI → T2 rich-TUI → T3 desktop** — resolved once
at startup and degrading **closed**: output is byte-identical to 0.7.2 when piped/CI,
and the `{(o> ` prompt is the T0 floor.

### Added
- **`src/ui.cyr` — the render surface.** A tier model + startup detection (`isatty`
  via `ioctl` + `TERM`/`COLORTERM`/`NO_COLOR`, with a `THOTH_TIER` override; degrades
  closed to plain when color can't be proven) + a **semantic color-role API**
  (`ui_sgr(ROLE_*)` / `ui_reset()`) so feature code never hardcodes an escape:
  empty strings at T0, the design's exact amber palette (`#e6ab5c`, truecolor → 256 →
  16) at T1. The active tier is announced in `/state` (`surface : …`). `test_ui`
  (+12): the T0 floor emits no escapes; T1 produces the exact amber SGR; 256-color
  fallback maps the accent to its cube index.
- The `{(o> ` prompt now wears the accent role — the first surface call-site, and
  byte-identical on the T0 floor.

## [0.7.2] - 2026-06-24

### Changed
- **REPL prompt** is now `{(o> ` (was `thoth> `).

## [0.7.1] - 2026-06-24

**`/models <provider>` — drill into a provider's switchable models.** `/models`
lists the providers hoosh routes to; previously there was no way to see the actual
model ids to switch to. Pairs with **hoosh 2.4.9**, which adds the per-provider
catalog endpoint.

### Added
- **`/models <provider>`** lists the concrete, switchable model ids a provider
  offers (e.g. `/models anthropic` → `claude-opus-4`, `claude-sonnet-4`,
  `claude-3.5-haiku`, …), marking the active routing target. Consumes hoosh's
  `GET /v1/models/catalog` (`{object:list, data:[{id, owned_by}]}`) and filters on
  `owned_by` with a case-insensitive match, so `/models Anthropic` works too. Bare
  `/models` (the provider list) is unchanged. An unknown provider degrades honestly
  ("no models for 'X' — run /models …"), as does an older hoosh without the catalog
  endpoint (404 → a one-line "needs hoosh >= 2.4.9" note). `test_provider_catalog`
  (+9): catalog parse, owned_by filter, case-insensitive provider match.

## [0.7.0] - 2026-06-24

**Parallel tool execution, `/audit` tool-rounds, and a security-hardening pass.**
The floor blockers a prior note recorded as "HELD/UNSAFE at 6.2.37" are repaired: the
toolchain bump to Cyrius **6.2.40** carries sandhi **1.6.13** (per-dispatch arena
context) and bayan **1.0.3** (per-call parser state), so parallel tool calls land on
by default. An audit-driven hardening pass then closed six model-controlled heap
overflows. Pin **6.2.40**; 235 unit assertions pass (+14).

### Added
- **Agentic tool-round trace in `/audit`** (new module `src/roundlog.cyr`). The
  agentic loop runs up to `AGENT_MAX_ITERS` rounds per turn, each a batch of gated
  tool calls. t-ron's libro chain (the existing `/audit` view) is the canonical
  *security* record — flat, newest-first. `/audit` now also surfaces the orthogonal
  *loop-structure* view: a session-local ring (last 16 rounds) of recent tool
  rounds, grouped — each line shows `turn N, round R (K calls): [allow|deny|noname]
  <tool> ok|err, …`. It owns no security logic and never touches t-ron's chain, so
  it renders even when the t-ron seam is absent (the loop runs under the
  fail-closed confirm gate regardless). Recorded by `_agent_run_calls` /
  `agent_turn`, rendered by `cmd_audit` (both branches), cleared by `/reset`.
  `test_roundlog` (+22 assertions): recording, accessors, per-round cap, ring
  eviction.

### Added — parallel tool execution
- **A round's tool calls now run concurrently** (`[hoosh].parallel`, on by default;
  a single-call round or `parallel = false` takes the serial path). Phased so the
  security path stays serial: Phase 1 (main thread) snapshots each call and runs the
  t-ron gate in order — the libro audit chain is hash-linked, so gating must not
  race; Phase 2 fans the ALLOWED calls across OS threads, each worker doing ONLY the
  network (`daimon_fetch_into`) on its own arena + request/response buffers over a
  fresh connection — the reentrant shape sandhi 1.6.13 certifies; Phase 3 (main
  thread, in call order) parses each raw body with bayan and appends results, so
  bayan never runs concurrently (its value parser is not thread-safe). If
  `thread_create` is unavailable (Windows/AGNOS) or a slot arena cannot be
  allocated, the call runs inline — correct, just serial.

### Security
- **Bounded request assembly closes six confirmed model-controlled heap overflows.**
  Every builder that writes LLM- or MCP-controlled text into a fixed buffer
  (`daimon_build_call`, `_ag_build_array`, `agent_format_tools`, `agent_build_request`,
  and the hoosh request builders) now writes through bounded `_append_cstr_cap` /
  `_json_escape_into_cap` helpers, so an oversized tool name/arguments or daimon tool
  registry truncates in-buffer instead of overrunning the heap (`load8`/`store8` are
  unchecked — an overrun is silent corruption). The parallel path was already bounded.
  `test_bounds_hardening` (+7, canary-guarded).
- **Oversized tool arguments are uniformly refused** on both the serial and parallel
  paths (`AGENT_ARGS_MAX`) with a result the model can react to, and the parallel path
  now gates on the FULL payload — so t-ron never scans a clipped argument string and no
  truncated/malformed body is ever sent to daimon.

### Changed
- **Tool registry fetched once per session, not per turn** — the agentic loop now
  caches the daimon registry GET + bayan parse + re-serialize (it is session-stable),
  retrying only if the first fetch failed so a transient daimon-down is not sticky.
- **Banner/`/state` version** — `src/session.cyr` startup banner and
  `src/commands.cyr` `/state` build line ride forward to `0.7.0`.

## [0.6.7] - 2026-06-23

**Cross-target re-verification of the 6.2.37 floor — and the getrandom root cause.**
After 0.6.6 pinned 6.2.37, `./scripts/build.sh all` was re-run on x86_64 Linux to
re-verify every lane. Two symbols the gated lanes hit turned out to be **fixable
upstream bugs, not capability gaps** — the earlier instinct to bucket them as
permanent "known gaps" was wrong and is corrected here.

- **Windows `SYS_GETRANDOM` was a patra bug — fixed, not a Win32 gap.** Windows
  HAS a CSPRNG: `bcryptprimitives!ProcessPrng`, wired as the `sys_getrandom()` peer
  wrapper. patra's `_wal_gen_salts` drew its WAL salts via a raw
  `syscall(SYS_GETRANDOM,…)` — a Linux-shaped call the Windows peer deliberately
  omits the constant for — so `cyrius build --win` failed to link. **Fixed in patra
  v1.12.4** (`src/wal.cyr`, `#ifdef CYRIUS_TARGET_WIN` → `sys_getrandom()`); patra
  now builds `--win` and its 834 Linux tests still pass. thoth's `--win` lane clears
  the moment the toolchain re-bundles patra ≥1.12.4.
- **AGNOS's old `SYS_LSEEK` blocker is RESOLVED upstream.** The 6.2.37 agnos peer
  now defines `SYS_LSEEK = 58` (+ `SYS_GETRANDOM = 45`), closing the filed
  `agnos/.../2026-06-16-cyrius-patra-lseek-syscall-gap.md`. The lane now gates on
  **`SIGHUP`** — and that is **not** "agnos has no signals": the agnos peer already
  ships `SYS_SIGPROCMASK=17`/`SYS_SIGNALFD=18` (signal infra DONE), it merely omits
  the signal-NUMBER constants the other peers define, so t-ron's `sighup_init` can't
  resolve the bare `SIGHUP`. A fixable floor gap, **filed**:
  `agnos/.../2026-06-23-cyrius-agnos-peer-missing-signal-number-constants.md`.
- **aarch64 Linux** re-confirmed building — `build/thoth_aarch64` is a valid static
  ARM ELF (exec-format error on the x86 host confirms it's genuinely cross).
- **macOS** not re-run at 6.2.37 (native Mach-O needs the Mac host); last verified
  0.6.4.

### Changed
- **`scripts/build.sh`** — gap set split into `ARCH_GAP` (genuine, permanent Win32
  differences: `SYS_FUTEX`/epoll, no raw-syscall equivalent) and `TRANSIENT_GAP`
  (`SYS_GETRANDOM`, `SIGHUP` — fixable, fixed-or-filed upstream, present only while
  the vendored snapshot lags; each tagged for deletion on toolchain pickup). The
  resolved `SYS_LSEEK` entry was dropped. Per-lane header comments corrected to stop
  calling getrandom a Win32 gap.
- **Banner/`/state` version** — `src/session.cyr` startup banner and
  `src/commands.cyr` `/state` build line ride forward to `0.6.7`.
- **Targets table + cross-target narrative** in `docs/development/state.md` and
  `roadmap.md` rewritten to separate fixable-transient symbols from architectural
  gaps.

### Upstream (fixed/filed while cross-verifying — not in this repo)
- **patra v1.12.4** — `src/wal.cyr` Windows getrandom fix (`~/Repos/patra`; dist
  regenerated, CHANGELOG + VERSION bumped).
- **Filed** `agnos/.../2026-06-23-cyrius-agnos-peer-missing-signal-number-constants.md`
  — the agnos syscall peer needs its signal-number enum (`SIGHUP`, …).

## [0.6.6] - 2026-06-23

**Toolchain refresh to Cyrius 6.2.37.** The source pin moves 6.2.15 → **6.2.37**
(`cyrius.cyml` + a `lib/` re-sync via `cyrius lib sync` — 98 floor modules, two
new snapshot modules pulled in: `protobuf` and `yantra`; no thoth source change),
clearing the toolchain-drift warning. 199 unit assertions pass (unchanged) under
the new pin; x86_64 Linux builds and ships as before. (Cross-target re-verification
of the new floor — and the getrandom/SIGHUP findings it surfaced — landed in 0.6.7.)

### Changed
- **`cyrius.cyml`** — `[package].cyrius` pin `6.2.15` → `6.2.37`; `lib/` re-synced
  to the pin via `cyrius lib sync` (98 modules; `protobuf.cyr` + `yantra.cyr` new;
  floor-only churn, no source change).
- **Banner/`/state` version** — `src/session.cyr` startup banner and
  `src/commands.cyr` `/state` build line ride forward to `0.6.6`.

## [0.6.5] - 2026-06-16

**M6 capability ladder — the full / degraded / absent dimension.** The seam
registry already reported each spine seam's **binding mode** (native /
remote-client / absent — *how* it's reached). This release adds the second,
orthogonal dimension the M6 ladder owed: the **capability effect** (full /
degraded / absent — *what the user actually gets*), and the two cannot be inferred
from each other. A seam can be `absent` at the binding layer yet `degraded` (not
`absent`) at the capability layer when thoth stands a fail-closed fallback in its
place — the whole point of "fails closed, announced, never faked" lives in that
gap. The defining case is **t-ron**: its binding goes `native → absent`, but its
capability effect goes `full → degraded` (the built-in confirm gate), never to
`absent`. There is no reachable state in which an action is silently allowed.

The ladder is **computed, not narrated**: `seam_cap_state(id)` resolves the effect
from the live binding status, so `/seams` and the binary can't drift from the doc.
`/seams` now renders both dimensions per seam plus the live effect line. 199 unit
assertions (+12). Toolchain pin unchanged (Cyrius 6.2.15).

### Added
- **Capability-effect dimension** in `src/seams.cyr`: `CapState`
  (full/degraded/absent), `seam_cap_state` (derives effect from live binding
  status; t-ron special-cased to degrade closed, never absent), `seam_cap_full`
  (what FULL delivers) and `seam_cap_fallback` (the degraded/absent stand-in), plus
  `cap_state_label`.
- **[architecture note 002](docs/architecture/002-capability-ladder.md)** — the
  binding-mode × capability-effect invariant, the per-seam ladder table, and the
  "computed, not narrated" enforcement rule.
- **`test_capability_ladder`** in `tests/thoth.tcyr` — asserts the effect states
  (vendored seams full; hoosh/daimon absent unconfigured; t-ron degrades closed)
  and the fallback semantics. +12 assertions (199 total).

### Changed
- **`/seams`** now renders two dimensions per seam — `[binding] [effect] domain`,
  then the live effect line (what FULL delivers, or the degraded/absent stand-in) —
  with a closing note that security degrades CLOSED.

## [0.6.4] - 2026-06-16

**Toolchain refresh to Cyrius 6.2.15 — and aarch64 Linux joins the build matrix.**
The source pin moves 6.1.38 → **6.2.15** (`cyrius.cyml` + a `lib/` re-sync via
`cyrius lib sync` — 97 floor modules, no thoth source change), clearing the
toolchain-drift warning. The headline: the **aarch64 Linux** lane now **builds a
binary** (`build/thoth_aarch64`, a valid statically-linked ARM ELF). It had been
staged-blocked on a cycc `#pure`/aarch64 pass-1 scanner bug; that fix landed
upstream in **Cyrius v6.2.2**, so the lane lights up with zero thoth change — the
"port the floor; never fork the spine" posture paying off exactly as designed.

The remaining cross targets stay honestly gated, each on a named upstream floor
gap surfaced (not faked) by the build driver:
- **AGNOS** — still blocked on `SYS_LSEEK` (the patra audit-store seek). Now
  **filed upstream**: `agnos/docs/development/issues/2026-06-16-cyrius-patra-lseek-syscall-gap.md`.
  A second gap (`SYS_FUTEX`, patra's mutex) sits behind it.
- **Windows** — the 6.2.15 floor surfaces `SYS_FUTEX` first (patra's mutex; Windows
  uses `WaitOnAddress`, no raw-syscall equivalent), behind it the sandhi/epoll gap.
  `scripts/build.sh` now recognizes `SYS_FUTEX` as a sanctioned best-effort gap so
  the lane warns cleanly instead of reading as a regression.

**macOS builds and runs natively on Apple Silicon (verified).** Built on a macOS
arm64 host (Cyrius emits Mach-O there; cross-emit from Linux is not the path),
`./scripts/build.sh macos` produces `build/thoth_macos` (Mach-O arm64), and it
launches the REPL and exits cleanly. **Caveat, honestly flagged:** cycc emits ~86
"syscall not routed by the Mach-O ARM translation (ESYSXLAT/__got)" warnings — the
`var SYS_*; syscall(SYS_*,…)` first-arg-doesn't-const-fold reroute miss (upstream
cyrius issue `2026-06-16-var-syscall-number-defeats-macho-pe-reroute`). The basic
driver path is unaffected, but patra's `lseek`/`futex` calls (the t-ron audit
ledger) will **fault at runtime** when a `[tron].policy` is configured, until that
cycc fix lands. So macOS is "builds + runs, audit path gated upstream."

187 unit assertions pass (unchanged) under the new pin; Linux ships as before.

### Changed
- **`cyrius.cyml`** — `[package].cyrius` pin `6.1.38` → `6.2.15`; `lib/` re-synced
  to the pin (floor-only churn, no source change).
- **`scripts/build.sh`** — aarch64 documented as a building lane (gap closed in
  Cyrius v6.2.2); `SYS_FUTEX` added to the sanctioned `KNOWN_GAP` set so the
  Windows/AGNOS best-effort lanes warn on it instead of failing as a regression;
  header target notes refreshed (AGNOS lseek issue now filed).

### Fixed
- **Banner/`/state` version drift** — two hardcoded `thoth 0.6.3` strings
  (`src/session.cyr` startup banner, `src/commands.cyr` `/state` build line) had
  fallen behind the `VERSION` file. Surfaced by the macOS smoke test (the running
  binary announced a stale version). Now kept in sync with `VERSION` as part of the
  per-release version-sync step (they ride forward to the current release number).

## [0.6.3] - 2026-06-12

**Multi-target builds begin (M6): Linux first, honestly.** thoth is OS-agnostic
at the substrate layer — one source tree, the target picked at build time. This
slice makes that real: `scripts/build.sh` is the single build driver that fans
the source to targets (`linux` | `agnos` | `all`), and **x86_64 Linux is a
named, first-class target** (`build/thoth`), built and tested exactly as before.
The **AGNOS** target is wired and staged but does **not link today** — and this
is announced, not faked: thoth's t-ron audit chain persists through libro's
patra store, and patra's `_pt_seek` needs `SYS_LSEEK`, which the AGNOS syscall
floor (`syscalls_x86_64_agnos.cyr`) lacks across Cyrius 6.1.38 → 6.2.0 (present
on linux/macos/windows/aarch64). That gap is upstream in the Cyrius stdlib, not
thoth; the AGNOS lane lights up with zero thoth changes once the floor gains
`lseek`. The build machinery itself changed no source logic. Toolchain pin
unchanged (Cyrius 6.1.38).

**Also in 0.6.3 — real per-tool argument schemas reach the model.** The agentic
loop advertised daimon's MCP tools to hoosh with a permissive
`"parameters":{"type":"object"}` guess, because daimon's manifest omitted the
input schema it stored (thoth filed that gap as daimon issue
`2026-06-11-mcp-manifest-omits-tool-input-schema`). **daimon 1.2.7** now emits
`inputSchema` per tool in `GET /v1/mcp/tools`, so thoth passes it through verbatim
as `function.parameters` — the backing model now sees each tool's real argument
shape instead of a guess, the last gap blocking high-fidelity model-driven tool
calling. 187 unit assertions pass (+1).

### Added
- **`scripts/build.sh`** — the multi-target build driver. `linux` (default) →
  `build/thoth`; `agnos` attempts `cyrius build --agnos` and surfaces the real
  result (the honest `SYS_LSEEK` block today, `build/thoth_agnos` once the floor
  catches up); `all` builds Linux (the release gate) then attempts AGNOS without
  letting the known block fail the run. The target matrix and its honesty live in
  the script header.
- **[ADR-0008](docs/adr/0008-multi-target-builds.md)** — records the multi-target
  posture (one source tree, target at build time), ships Linux, and documents the
  AGNOS block (cause, dependency chain, and the rejected alternatives: forking the
  floor, cutting the audit chain, or silently omitting AGNOS).
- **Target matrix in `state.md`** — per-target status (Linux shipped; AGNOS
  staged/blocked-upstream; aarch64/macOS/Windows future) with the `SYS_LSEEK`
  cause spelled out.
- **1 new unit assertion (187 total)**: a tool carrying `inputSchema` passes
  through verbatim while a schemaless tool falls back to the object schema.

### Changed
- **`agent_format_tools`** (`src/agent.cyr`): reads each daimon tool's
  `inputSchema` (a JSON Schema object) and re-emits it verbatim
  (`bayan_json_v_build`) as the OpenAI `function.parameters`. Tools that advertise
  no schema (e.g. builtins) still fall back to `{"type":"object"}`, so the change
  is backward-compatible with pre-1.2.7 daimon.

### Notes
- AGNOS is the primary, most-capable home and is **not** abandoned — the block is
  upstream and tracked; no capability is cut and the floor is not forked to force
  a link.

## [0.6.2] - 2026-06-12

**See what models you can pick from.** `/model <id>` could switch the backing
model mid-session, but you had to already know the id. `/models` now asks the
hoosh gateway for its catalog (GET `/v1/models`, the OpenAI-compatible list) and
prints every model id, marking the one this session routes to — so the
mid-session switch has a menu, not a guess. The catalog is hoosh's domain
(multi-provider routing); thoth only asks and shows. Hoosh seam absent → honest
degradation (no endpoint, no catalog claim), exactly like `/tools`. Toolchain
pin unchanged (Cyrius 6.1.38). 186 unit assertions pass (+6); both the bound and
absent paths live-verified.

### Added
- **`/models` command** (`src/commands.cyr`, `src/hoosh.cyr`): lists the models
  the hoosh gateway advertises. `cmd_models` gates on the hoosh seam (absent →
  the same honest-degradation message shape as `/tools`/`/audit`); `hoosh_list_models`
  does the GET (auth header reused), parses the OpenAI `{"data":[{"id":…}]}` list,
  and prints each id, marking the active routing target (`*`) and naming it in the
  footer. `_hoosh_models_url` builds the `/v1/models` endpoint (base trailing
  slash trimmed, cached) mirroring `_hoosh_endpoint_url`.
- **`hoosh_extract_models`** (`src/hoosh.cyr`): pure extractor returning the
  `data` array value of a `/v1/models` body (or 0 on absent/wrong shape), unit-
  tested.
- **6 new unit assertions (186 total)**: the model-catalog extractor (two-model
  list, id match, empty catalog, missing `data` field, unparseable body).

## [0.6.1] - 2026-06-11

**Streaming in the agentic loop.** The 0.6.0 agentic loop was non-streaming, so
wiring daimon silently turned off the SSE streaming shipped in 0.5.0. Now the loop
streams when `[hoosh].stream` is on (the default): content prints live, and the
model's `tool_calls` are assembled from the streamed deltas. `[hoosh].stream =
false` still gives a blocking round-trip. Toolchain pin unchanged (Cyrius 6.1.38).
180 unit assertions pass; both paths live-verified end-to-end (streamed deltas
reassembled, gated, executed, final answer streamed; blocking path intact).

### Added
- **Streaming in the agentic loop** (`src/agent.cyr`): the loop now streams the
  model's output via SSE when `[hoosh].stream` is on (the default) — content
  prints live as it arrives, and the model's `tool_calls` are assembled from the
  streamed deltas (the `arguments` JSON arrives fragmented and is concatenated by
  index, then reconstructed into the same tool_calls array text the blocking path
  produces, so execution and the assistant echo reuse one code path). This closes
  the 0.6.0 rough edge where wiring daimon silently disabled streaming for every
  turn. `[hoosh].stream = false` still gives a blocking round-trip. The streaming
  banner shows `(…, agentic, stream, N tool-bytes)`.
- **4 new unit assertions (180 total)**: the streamed tool_call delta assembly
  (`_ag_reset`/`_agent_accum_delta`/`_ag_build_array` — fragmented `arguments`
  reassembled, then re-parsed through the same `agent_tc_*` accessors) and the
  streaming request shape.

### Changed
- **`agent_build_request` gained a `stream` parameter**; `agent_turn` is
  refactored into per-iteration `_agent_iter_stream` / `_agent_iter_block` helpers
  with a shared outcome (final answer vs tool calls vs error), so the loop body is
  transport-agnostic.

## [0.6.0] - 2026-06-11

**The agentic tool-calling loop — the M4 vision realized.** A free-text turn
becomes a loop: thoth advertises daimon's MCP tools to hoosh, the model decides
which to call, thoth executes each through daimon (every call **t-ron-gated**),
feeds the results back, and repeats until the model answers. hoosh decides,
daimon executes, bote is the protocol, t-ron authorizes — thoth only drives.
Unblocked by **daimon 1.2.6** (its registry-aliasing fix); thoth's seam needed no
change to integrate. Engages when the daimon seam is wired and `[hoosh].tools` is
on (the default). Toolchain pin unchanged (Cyrius 6.1.38). 176 unit assertions
pass; the loop is live-verified end-to-end on both the happy path
(call→gate→execute→result→answer) and the security path (a t-ron policy deny
blocks the call before it reaches daimon and feeds the denial back to the model).

### Added
- **Model-driven agentic tool-calling loop** (`src/agent.cyr`, `src/daimon.cyr`,
  `src/config.cyr`) — the payoff of the M4 tool spine. When the daimon seam is
  wired, a free-text turn becomes a LOOP: thoth advertises daimon's MCP tools to
  hoosh, the backing model decides which to call (`tool_calls`), thoth executes
  each through daimon — **every call gated by t-ron** — feeds the results back as
  `{role:tool}` messages, and repeats until the model answers with plain content.
  Standard OpenAI tool-calling contract (hoosh normalizes every provider to it).
  thoth owns none of the moving parts: hoosh decides, daimon executes, bote is
  the protocol, t-ron authorizes — thoth only drives the loop.
  - **`agent.cyr`**: advertises tools (`agent_format_tools` — daimon's
    `{name,description}` → OpenAI function tools with a permissive object schema),
    parses `choices[0].message.tool_calls` (`agent_tool_calls` / `agent_tc_*`),
    echoes the assistant tool-call message back verbatim (`_agent_raw_tool_calls`,
    a string-aware balanced-bracket scan), and assembles each request (system +
    budgeted history + this turn's ephemeral tool rounds + the `tools` array).
    Iteration-capped (`AGENT_MAX_ITERS = 8`); failures roll the user turn back out
    of history. Agentic turns are **non-streaming** (the full response must be
    parsed for tool calls).
  - **t-ron-gated execution**: each tool call passes `gate_authorize` before any
    request leaves thoth — a policy deny (or fail-closed confirm when t-ron is
    absent) blocks the call and feeds the denial back to the model, never an
    abort. Verified: a policy-denied tool never reaches daimon.
  - **daimon helpers**: `daimon_invoke` (invoke + return the MCP result text as a
    cstr, no chatty printing) and `daimon_tools_value` (fetch the registry's tool
    array for advertisement).
  - **`[hoosh].tools` toggle** (default **true**): the loop engages when daimon is
    wired and tools are on; `tools = false` keeps plain single-shot turns. `/state`
    shows the agent mode. Events logged via sakshi (`agent_turn` result/iters).
- **13 new unit assertions (176 total)**: tool advertisement formatting,
  `tool_calls` parsing (id/name/arguments, and the no-tool-calls case), the raw
  tool_calls extractor, the agentic request shape (history + tools), and
  `agent_enabled` gating.

## [0.5.2] - 2026-06-11

**Structured driver-event logging** — thoth now logs its own driver events
(turns routed to hoosh, t-ron authorization decisions, mid-session model
switches, session start) as structured `event=… key=value` lines through the
vendored sakshi logger. Off by default (binds only when `[log]` is configured),
so an unconfigured session stays quiet. This is thoth's operational log, distinct
from t-ron's cryptographic audit chain (`/audit`): sakshi records what the driver
did; t-ron records the security verdicts. thoth still owns no logging domain
logic — sakshi owns the envelope/transport/levels. Toolchain pin unchanged
(Cyrius 6.1.38). 163 unit assertions pass; logging live-verified end-to-end (all
five event types written to a file with correct levels).

### Added
- **Structured driver-event logging** (`src/log.cyr`, `src/config.cyr`): thoth
  now logs its own driver events — turns routed to hoosh, t-ron authorization
  decisions, mid-session model switches, session start — as structured
  `event=<name> key=value` lines through the vendored **sakshi** logger (its
  `[timestamp] [LEVEL]` envelope, zero heap alloc). This is thoth's *operational*
  log, distinct from t-ron's cryptographic audit chain (the `/audit` command):
  sakshi records what the driver did; t-ron records the security verdicts. thoth
  owns no logging domain logic — sakshi owns the envelope/transport/levels;
  `log.cyr` only composes the message and gates it on config.
  - **`[log]` config** (`file`, `level`): **off by default** — logging binds only
    when `[log].file` or `[log].level` is set, so an unconfigured session stays
    quiet (the TUI is uncluttered). `file` appends; with only a `level`, sakshi's
    stderr default applies. `level` is `off|fatal|error|warn|info|debug|trace`
    (default `info`). An unopenable file is announced and logging stays off
    (degraded honestly). `/state` shows the log target.
  - Events: `session_start`; `model_switch model=…`; `hoosh_turn model=… stream=…
    multi=… result=ok|transport_error|http_error [status=…]`; `authz tool=…
    verdict=allow|deny|flag` (or `gate=confirm allow=…` when t-ron is absent).
- **15 new unit assertions (163 total)**: the structured-message builder
  (`log_begin`/`log_kv_str`/`log_kv_int` → `log_message`, incl. null-value `-`
  and negative ints), the level parse (`off`→disabled, each named level, unknown
  → default), and the `[log]` config defaults / `log_active` off-without-init.

## [0.5.1] - 2026-06-11

**Multi-turn conversation context** — the headline: free-text turns now carry
prior exchanges, so the backing model has conversation memory (a bounded,
byte-budgeted window; `/reset` clears it, `[hoosh].history = false` reverts to
stateless). Plus a routine toolchain refresh to **Cyrius 6.1.38**. thoth still
owns no domain logic — it holds the transport-side context window; hoosh owns
the inference. 148 unit assertions pass; multi-turn live-verified end-to-end
(context accumulates across turns, `/reset` clears it, the toggle stays
stateless).

### Added
- **Multi-turn conversation context** (`src/session.cyr`, `src/hoosh.cyr`,
  `src/config.cyr`): free-text turns now carry the prior exchanges, so the
  backing model has conversation memory. `session.cyr` keeps a capped history
  (role + a stable content copy; oldest dropped past `SESS_HIST_MAX`); each turn
  records the user message, sends the whole conversation via the new
  `hoosh_build_messages`, and records the assistant reply on success (rolled back
  on failure so history holds only completed exchanges). The streaming path
  accumulates the SSE deltas (`_hoosh_acc`) so the full reply enters history; the
  blocking path copies the parsed content. The request is **byte-budgeted**
  (`_hoosh_history_start`, budget = `HOOSH_REQ_CAP/8`) so the conversation tail
  can never overflow the request buffer (raised to 256 KiB), always keeping at
  least the newest turn. thoth owns only this transport-side context window —
  hoosh owns the inference.
  - **`/reset` command**: clears the conversation context (fresh start; keeps the
    model id and turn counter), reporting how many messages were dropped.
  - **`[hoosh].history` toggle** (default **true**): `history = false` makes each
    turn stateless (the prior single-turn behavior — lower token use, no memory).
    `/state` shows the context mode + message count.
- **17 new unit assertions (148 total)**: the multi-turn history group
  (append/accessors, the stable-copy guarantee, pop/clear, the drop-oldest cap),
  the request group (`_hoosh_history_start` budgeting + the multi-turn
  `hoosh_build_messages` shape with/without system and stream), and the `/reset`
  classification.

### Changed
- **`HOOSH_REQ_CAP` raised 32 KiB → 256 KiB** (`src/hoosh.cyr`) to hold a
  multi-turn request; the per-turn builder byte-budgets against it.
- **Toolchain: Cyrius 6.1.37 → 6.1.38** (`cyrius.cyml`); `lib/` re-synced via
  `cyrius lib sync` (88 modules). Floor-only churn — `alloc`, `alloc_agnos`,
  `atomic`, `str` — no stdlib API migration, no thoth source change from the bump.
  Clears the 6.1.38 drift warning (pin now matches the installed `cycc`).

## [0.5.0] - 2026-06-11

Two unblocked-polish capabilities land on top of the 0.4.x spine (no milestone,
no upstream gate): **hoosh streaming (SSE)** and **`/audit`**. Turns now stream
the completion as it is generated — thoth prints each delta as the SSE frames
arrive, the natural interactive experience — with `[hoosh].stream = false` as the
blocking escape hatch. `/audit` surfaces t-ron's in-process, libro-backed audit
chain: counts, a tamper-check, the agent risk score, and the recent gated
actions. thoth still owns no domain logic — hoosh streams, t-ron audits; thoth
renders. Toolchain pin unchanged (Cyrius 6.1.37). 131 unit assertions pass; both
features live-verified end-to-end (streaming against a real SSE gateway, `/audit`
against the real vendored t-ron engine). Multi-turn context is deferred to 0.5.1.

### Added
- **hoosh streaming (SSE)** (`src/hoosh.cyr`, `src/config.cyr`): free-text turns
  now **stream the completion as it is generated** — thoth POSTs with
  `"stream":true` and prints each `choices[0].delta.content` as the
  Server-Sent-Events frames arrive (via sandhi's `sandhi_http_stream` + the SSE
  parser; the `[DONE]` sentinel ends the turn). A new pure `hoosh_extract_delta`
  (the streaming sibling of `hoosh_extract_content`) and the `_hoosh_sse_cb`
  event callback do the per-frame work; transport errors and non-2xx still
  degrade honestly (announced, not faked). thoth owns none of the inference —
  hoosh streams, thoth renders.
  - **`[hoosh].stream` toggle** (default **true**): set `stream = false` in
    `thoth.cyml` for a single blocking round-trip (the prior behavior; also the
    only mode that can surface a gateway error *body*, since the stream result
    exposes status but not body). `/state` shows the active mode
    (`… (streaming)` / `(blocking)`). New `config_hoosh_stream` + a `_cfg_bool`
    TOML-boolean reader.
- **`/audit` — surface t-ron's audit chain** (`src/gate.cyr`, `src/commands.cyr`):
  a new command that renders t-ron's in-process, libro-backed audit chain — the
  cryptographic record of every gated action (`/write`, `/run`, `/call`) this
  session. Reports total events, denials, the chain length + a tamper-check
  (`audit_verify_chain`), the agent's rolling risk score (0–100%), and the 10
  newest events (id · verdict · tool · reason, newest first). thoth owns none of
  this: `gate_audit_report` reads t-ron's query API (`query_total_events` /
  `query_total_denials` / `audit_recent` / `risk_score`) and renders; the only
  glue thoth authors is the pure `audit_kind_str` verdict-label. With the t-ron
  seam absent, `/audit` says so plainly — the fail-closed confirm gate keeps no
  cryptographic log — degraded honestly. Closes a `state.md` future-work item.
- **26 new unit assertions (131 total)**: the `/audit` group (a `t-ron audit
  chain` set driving the real vendored engine — three `tron_check` calls then
  asserting event/denial counts, the libro chain length + integrity, newest-first
  ordering — plus the pure `audit_kind_str` cases and the `/audit`
  classification); and the streaming group (the `stream:true` request shape,
  `hoosh_extract_delta` across content/role-only/finish/`[DONE]` frames, and the
  `[hoosh].stream` config toggle through the real TOML parser).

### Changed
- **`hoosh_build_request` gained a `stream` parameter** (`src/hoosh.cyr`):
  signature `(dst, model, system, prompt, stream)`. `stream == 1` emits
  `"stream":true`; anything else preserves the prior `"stream":false` shape.

## [0.4.1] - 2026-06-11

Maintenance release: toolchain **Cyrius 6.1.34 → 6.1.37**. The vendored stdlib
(`lib/`) is re-synced to the 6.1.37 snapshot; thoth's own source is unchanged and
all 105 unit assertions pass without modification. No behavior change.

The bump was forced by a real breakage: cycc 6.1.37 changed how an
`#ifndef`-guarded `include` is handled — it now opens the guarded file even when
the guard symbol is already defined. The 6.1.34 `lib/sigil.cyr` carried a
redundant, guard-skipped `include "src/sha_ni.cyr"` (and `aes_ni.cyr`); under
6.1.37 that include fired and failed (`cannot open include file: src/sha_ni.cyr`),
breaking every build/test on a host with the newer wrapper. 6.1.37's own sigil
snapshot drops the redundant include, so re-syncing `lib/` to the matching pin
resolves it.

### Changed
- **Toolchain: Cyrius 6.1.37** (`cyrius.cyml [package].cyrius`, was 6.1.34).
  `lib/` re-synced via `cyrius lib sync` (88 modules). Only the transport/crypto
  floor moved: `sigil` (the dropped sha_ni/aes_ni includes), `sandhi`, `tls`,
  `tls_native`, `ws`, and the `syscalls_{windows,x86_64_agnos}` variants. No
  stdlib API migration — every `bayan_*` / `sandhi_*` / sigil call site is
  unchanged, so no thoth source touched.
- Version strings and the banner bumped to `0.4.1`.

### Verified
- 105/105 unit assertions on `cyrius test` under 6.1.37; `cyrius build` produces
  a clean ~2.7 MB `build/thoth`. The toolchain-drift warning is gone (pin now
  matches the installed `cycc`).

## [0.4.0] - 2026-06-11

The last absent seam flips (roadmap M5): **avatara** binds **native** as a
vendored dist bundle, in-process — the same vendored-bundle pattern as
bote-core / t-ron / libro. thoth now wires **all five spine seams**. The
Thoth/Librarian persona stops being a hardcoded stub: it is **sourced from the
avatara archetype** (`egyptian_thoth()` via the `prof_*` accessors), and — the
half that matters — its soul + spirit prose is threaded into a leading
`{role:system}` message so the precision-0.95 scribe archetype actually
**steers the backing model**, not just the banner. thoth still owns no domain
logic: avatara owns the archetype; thoth reads the emitted profile and authors
only profile→string glue (ADR-0003).

### Added
- **avatara seam, native** (`src/vendor/avatara.cyr`, avatara **2.7.1**): the
  vendored archetype bundle, consumed in-process. `seam_status(SEAM_AVATARA)`
  reports **native** by construction; `/seams` and `/state` reflect it.
- **Persona sourced from avatara** (`src/session.cyr`): `persona_name` now reads
  `prof_name(egyptian_thoth())`; new `persona_soul` / `persona_spirit` /
  `persona_desc` expose the archetype's emitted prose. The profile is built once
  (lazy, stable bump-heap pointer). The "Librarian" role and the THOTH backronym
  tagline remain thoth's own overlay framing over avatara's Egyptian
  wisdom-scribe archetype — not avatara logic.
- **Persona system prompt** (`src/session.cyr` `persona_system_prompt`): soul +
  spirit + thoth's coding operating clause, built once and cached. Threaded into
  the hoosh request as a `{role:system}` message when the avatara seam is bound;
  absent → omitted (the bare user turn), degraded honestly.
- **`scripts/sync-avatara.sh`**: re-sync the vendored bundle from the
  GitHub-tagged dist (default `2.7.1`), mirroring `sync-{bote,tron,libro}.sh`.
- **12 new unit assertions (105 total)**: a persona group (identity sourced from
  the archetype, soul/spirit prose, the built system prompt) and the hoosh
  request-shape cases (no system preserves the original shape, empty system is
  omitted, a non-empty system is prepended).

### Changed
- **`hoosh_build_request` gained a `system` parameter** (`src/hoosh.cyr`):
  signature `(dst, model, system, prompt)`. A non-empty system emits a leading
  `{role:system}` message; an empty/0 system preserves the prior
  single-user-message shape exactly. `hoosh_send` passes the avatara persona,
  gated on the seam being native.
- **Seam registry**: `SEAM_AVATARA` is now `native` (was `absent`); the
  `seam_status` comment block and `src/session.cyr` / `src/main.cyr` headers
  updated — the persona is an overlay sourced from avatara, no longer a "static
  descriptor".
- **`cyrius.cyml`**: `[deps].stdlib` gained **`math`** (the avatara bundle's
  `f64_le` / `f64_ge`; the other f64 ops are compiler builtins). `lib/` re-synced
  to the 6.1.34 pin via `cyrius lib sync` (88 modules).
- Version strings and the banner bumped to `0.4.0`.

### Notes
- The avatara bundle carries a benign `ERR_NONE = 0` that matches the vendored
  libro's identical constant (same value; last definition wins), and its own
  self-contained `xalloc` (an OOM guard over stdlib `alloc`, defined nowhere
  else). No fn/type collisions with the other bundles, the stdlib, or thoth's
  own source.

## [0.3.0] - 2026-06-11

The agent gets real hands (roadmap M4): **three seams flip at once**. daimon
(MCP tool execution + host registry) binds **remote-client** over HTTP via
sandhi; bote (the MCP protocol) and t-ron (per-tool authorization) bind
**native** as vendored dist bundles, in-process. Every dangerous action —
`/run`, `/write`, and the new MCP `/call` — now flows through one t-ron-backed
authorization choke point that fails closed at every layer. Live-verified
end-to-end across the real spine: thoth → t-ron allow → daimon → MCP JSON-RPC
→ hoosh's bote-backed `/v1/tools/call` → echo back up the chain; a deny-listed
tool refused with no request sent. See [ADR-0006](docs/adr/0006-m4-tool-spine-daimon-bote-tron.md).

### Added
- **daimon seam client** (`src/daimon.cyr`): `/tools` lists the MCP host
  registry (`GET /v1/mcp/tools`); `/call <tool> [json]` invokes a tool
  (`POST /v1/mcp/call`) and prints the MCP tool-result text. Binds when
  `thoth.cyml [daimon].url` is declared; degrades honestly otherwise.
- **t-ron authorization gate** (`src/gate.cyr`): when `[tron].policy` names a
  loadable policy TOML, every gated action becomes a t-ron `ToolCall` —
  **deny is final** (no prompt can override policy), flag falls back to the
  interactive confirm, allow proceeds. Without a policy the M2 fail-closed
  confirm prompt stands in, announced. Built-ins authorize as `thoth_run` /
  `thoth_write`; MCP tools under their real name, checked *before* any
  request leaves thoth. t-ron's own defaults deny unknown agents/tools.
- **Vendored spine bundles** (`src/vendor/`): bote-core 2.7.3 (MCP protocol,
  transport-free), t-ron 2.1.5 (policy/rate/scan/audit engine), libro 2.7.2
  (the audit chain t-ron writes). Committed dist files with re-sync scripts
  (`scripts/sync-{bote,tron,libro}.sh`) — NOT `[deps.X]` blocks, whose
  transitive git sub-deps collide (the hoosh-discovered pattern).
- **26 new unit assertions (93 total)**: daimon call building + result/error
  extraction against canned bodies, t-ron verdicts through the real vendored
  engine (allow/deny globs, deny-by-default for unknown agent/tool — also the
  libro `chain_append` SIGILL canary), `[daimon]`/`[tron]` config defaults,
  `/tools` + `/call` classification, and M4 seam statuses.

### Changed
- **Seam registry is fully dynamic**: bote reports **native** by construction
  (the bundle is in-process); daimon remote when configured; t-ron native when
  a policy loads. `/seams`, `/state`, and the gate all reflect it.
- **`cyrius.cyml`**: toolchain pin `6.1.32` → `6.1.33` (dep-resolver CVE
  hardening; no stdlib migration). Stdlib deps gained `regex` (t-ron policy
  globs), `random`, `patra`, `slice` (vendored libro/t-ron surfaces), and the
  concurrency+crypto floor (`atomic`/`thread`/`thread_local`/`ct`/`keccak`/
  `random`) moved **before** `sigil` — t-ron 2.1.5's documented ordering
  constraint (without it, libro's `chain_append` SIGILLs).
- `confirm` moved from `src/commands.cyr` into `src/gate.cyr`, beside the
  seam it stands in for; thoth's private `_hex_digit` renamed
  `_hoosh_hex_digit` (stdlib patra now carries an identical private one).
- Version strings and the banner bumped to `0.3.0`.

### Known issues
- **daimon 1.2.4 upstream**: the MCP host registry stores strings aliasing
  the transient request buffer, so registrations corrupt as later requests
  arrive (calls 502, `/tools` shows garbage). Filed as
  `daimon/docs/development/issues/2026-06-11-mcp-registry-aliases-request-buffer.md`.
  thoth's seam is correct against a fresh registration.
- t-ron's bundle duplicates sigil's `chacha20_xor` (same signature/semantics;
  last definition wins) — benign, accepted in t-ron's own 2.1.5 notes.

## [0.2.1] - 2026-06-11

Maintenance release: toolchain **Cyrius 6.1.23 → 6.1.32** (the bayan stdlib
migration) and the hoosh seam re-verified against **hoosh 2.4.5** (was wired
against 2.2.2). The `/v1/chat/completions` contract thoth consumes is unchanged
across hoosh 2.2.3–2.4.5 — the gateway's new surface (tool calling, batch, MCP
tool endpoints, DLP, observability, new providers, configurable routing
strategy) is server-side or belongs to later seams (M4: daimon/bote/t-ron).
No thoth behavior change.

### Changed
- **Toolchain: Cyrius 6.1.32** (pin, was 6.1.23). Clean `lib/` re-sync
  (52 modules).
- **Stdlib migration: `json` / `toml` / `cyml` / `base64` / `bigint` → `bayan`.**
  Cyrius 6.1.25 carved the data-domain modules out of stdlib into the bayan
  distlib; those five names no longer resolve. `[deps].stdlib` now lists
  `bayan` in their place, ordered before `sigil` (u256) and the transport
  (json/base64). Call sites migrated to the canonical `bayan_*` names
  (`bayan_json_v_*` in `src/hoosh.cyr`, `bayan_toml_*` / `bayan_cyml_*` in
  `src/config.cyr`) rather than the deprecated back-compat aliases.
- Version strings and the banner bumped to `0.2.1`.

### Verified
- 67/67 unit assertions on `cyrius test`; live end-to-end against a local
  hoosh **2.4.5** gateway — a turn routed to Anthropic, then a mid-session
  `/model` switch re-routed to OpenAI in the same session, both through the
  bayan-migrated response parser.

## [0.2.0] - 2026-06-10

The signature feature, wired (roadmap M3): the **hoosh seam** flips from absent
→ **remote-client**. thoth routes a turn to a backing model and switches the
backing model mid-session — both through hoosh, the AGNOS inference gateway,
reached as an OpenAI-compatible HTTP client transported by **sandhi**. Verified
end-to-end against a live gateway: a turn routed to a real provider, and a
mid-session `/model` switch re-routed Anthropic → OpenAI within one session.
thoth still owns no domain logic — hoosh owns inference, routing, and the
switch; thoth drives. See [ADR-0005](docs/adr/0005-hoosh-seam-remote-over-sandhi.md).

### Added
- **hoosh seam client** (`src/hoosh.cyr`): builds an OpenAI-compatible
  chat-completions request (with a JSON string escaper), POSTs it via
  `sandhi_http_post`, and extracts `choices[0].message.content` with the stdlib
  `json` value parser. The request builder, escaper, and response/error
  extractors are pure; only the round-trip does I/O.
- **`thoth.cyml` runtime config** (`src/config.cyr`): thoth's own CYML config
  (distinct from the `cyrius.cyml` build manifest), parsed once at startup via
  the stdlib `cyml` + `toml` modules. `[hoosh].url` / `token` / `model`.
  `thoth.cyml` is gitignored (it may hold a token); `thoth.cyml.example` is the
  committed template.
- **Mid-session model switch made real**: `/model <id>` stores a stable copy
  (`session_set_model_copy`) used on the next turn; hoosh routes per request by
  the `model` field, so a new id is the switch.
- **20 new unit assertions** (67 total): JSON escaping, request building, and
  response/error extraction against canned bodies, plus config defaults and the
  copy-not-alias model switch.

### Changed
- **Seam status is honest and dynamic**: `seam_status(SEAM_HOOSH)` returns
  `remote` when `thoth.cyml` declares an endpoint, else `absent`. `/seams`,
  `/state`, `/model`, and free-text task routing reflect it — a configured turn
  POSTs to hoosh; an unconfigured one degrades with a pointer to `thoth.cyml`;
  an unreachable gateway announces the transport error. Never faked.
- **`cyrius.cyml`**: toolchain pin `6.1.15` → `6.1.23`; opted `sandhi` and its
  full transitive stdlib set (plus `cyml`/`toml`) into `[deps].stdlib`, ordered
  so the low-level floor precedes the transport that consumes it (libs are
  opt-in and Cyrius does not resolve transitive deps).
- Version strings and the banner bumped to `0.2.0`.

## [0.1.0] - 2026-06-09

First real release: the platform-neutral **driver core** (roadmap M2). thoth is
a DRIVER — it owns no domain logic and reaches the AGNOS spine
(hoosh/daimon/bote/t-ron/avatara) through capability seams that are all
**absent** in 0.1.0. The agent loop is real; model-backed reasoning, MCP tools,
and authorization are not wired yet, and degrade honestly. SemVer `0.x` per
[ADR-0004](docs/adr/0004-semver-pre-release.md).

### Added
- **Interactive REPL/TUI driver** (`src/repl.cyr`, `src/main.cyr`): a
  read → dispatch → iterate loop over a portable buffered line reader.
- **Commands** (`src/commands.cyr`): `/help`, `/seams`, `/state`, `/model`,
  `/read`, `/write`, `/run`, `/quit`, plus free-text input routed as a coding
  task. Pure `classify_input` / `token_is` / `arg_after` helpers.
- **Capability-seam registry** (`src/seams.cyr`): the five spine seams with
  status (all `absent`); `/seams` renders the capability ladder honestly.
- **Fail-closed authorization gate**: `/run` and `/write` name their target and
  deny by default, proceeding only on explicit `y` — the t-ron-absent
  degrade-closed posture, made real.
- **Local shell escape** (`src/exec.cyr`): `/run` runs `/bin/sh -c` via the
  portable `process.cyr` surface (explicit argv), streaming output and
  reporting the real exit code.
- **Session state + persona** (`src/session.cyr`): turn/model state and the
  static avatara Thoth/Librarian banner descriptor.
- **47-assertion unit suite** (`tests/thoth.tcyr`) over the pure logic.
- Project identity + the OS-agnostic/AGNOS-primary design: `CLAUDE.md`,
  `README.md`, `docs/development/{state,roadmap}.md`, ADR-0001..0004,
  architecture note 001, and the required root files (`CONTRIBUTING.md`,
  `SECURITY.md`, `CODE_OF_CONDUCT.md`).

### Changed
- `cyrius.cyml`: `version` → `${file:VERSION}` (was an inlined `0.1.0`); real
  `description`; added `repository`; `[build].output` → `build/thoth`; added
  `process` / `result` / `tagged` stdlib deps for the portable shell escape.
- Standards links repointed from the stale `docs/development/applications/…`
  path to `docs/development/first-party/…`.

### Security
- `/run` and `/write` are gated by a fail-closed confirm that denies by default
  (stands in for the absent t-ron seam) and names the object being authorized.
- `/run` uses explicit argv via `exec_vec` — no `sys_system` with unsanitized
  data. `/read` is read-only and ungated by design; a real sandbox/authorization
  posture belongs to the t-ron seam, not an in-tree allowlist (see ADR-0001).
