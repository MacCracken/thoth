# thoth — Current State

> What is true now, rewritten in place at each release. What changed is in the [CHANGELOG](../../CHANGELOG.md).

## Version

**0.63.5**, 2026-12-31. On aethersafha the window goes when thoth does. The release has the program for AGNOS, `thoth-agnos`, beside the one for Linux. Pre-1.0. All seven seams are wired: hoosh, daimon and mneme over HTTP; bote, t-ron, avatara and sit vendored. A running turn can be typed into, steered and stopped,
a command can run in the background, a change is seen before it is approved (in an editor too), and an editor's sessions are kept, listed and reopened, each with its own model and persona, and with what it holds and has cost shown there. The window runs on Linux and on AGNOS.

## Platforms

| Platform | What works | Last checked |
|---|---|---|
| x86_64 Linux | everything; this is what ships | 2026-12-22 |
| aarch64 Linux | everything | 2026-12-22: suites, the TUI, the line REPL and the window (over setu) on a Raspberry Pi; suites under qemu |
| macOS arm64 | the line tier, its signals, hooks and background jobs included; no TUI, no window | 2026-12-22 |
| AGNOS x86_64 | the line tier, the TUI, the window (on aethersafha 0.19.9) and `thoth acp`, under QEMU on 1.58.2, the window on 1.59.2; no shell, so no jobs and no hooks; not yet on iron | 2026-12-23, the window 2026-12-31 |
| Windows | nothing yet: it does not link. With nine names stubbed, a command runs; an edit stops at reading the file | 2026-12-21 |

The suites hold 10,727 assertions. How each platform is checked is in the [verification pass](../guides/verification-pass.md).

## Toolchain and dependencies

- **cyrius 6.7.24.** Of its compiler tables, `string_data` is the tightest, at 46 %.
- **Vendored:** agnosai-guard 2.8.7 · anuenue 1.5.2 · avatara 2.17.0 · bote-core 3.8.15 · cylander 0.4.0 · darshana 1.7.0 · kashi 1.3.0 · libro 2.11.3 ·
  sankoch-zlib 2.10.2 · setu 0.13.0 · sit-read 1.13.5 · t-ron 2.2.5 · takhti 0.1.0 · vyakarana 2.10.0. cylander, setu, sit-read and takhti are the newest tags; of the others newer ones are out (looked up on 2026-12-31). sankoch stays, because 2.10.3 is pinned to cyrius 6.8, and libro at the one t-ron is built with.
- **Servers, at least:** hoosh 2.5.2 (2.6.1 for tools on local models, 2.8.1 for the live catalog, usage and output ceilings, 2.12.5 for OpenAI's models
  from GPT-5.2 up, 2.13.0 to ask Claude for its prompt cache, 2.13.1 to show the
  thinking of models other than Claude, 2.13.2 for tools and thinking on Gemini, 2.14.2 for OpenAI's reasoning models with tools, a DeepSeek or MiMo model with tools through OpenRouter or the `Anthropic` kind,
  `reasoning` on Ollama, and to be told that a reply broke off) · daimon 1.4.0
  (2.1.0 for resources and prompts) · mneme 1.1.1.

## Known gaps

The [roadmap](roadmap.md) has the detail.

- **Prompt caching** is not yet checked on the real Claude API: only against a stand-in that keeps to its published rules.
- **Tools beside thinking** on DeepSeek, and on OpenAI and Ollama with hoosh 2.14.2, are not yet checked on the real thing, only against stand-ins that refuse as the documentation says.
- **A question with tools that is too long by itself** is asked up to three times, and what was said before it is not sent after that. `/compact` puts it in the summary.
- **Some damaged lists in a config** still lose a pattern without a word.
- **Two thoths in one project** share their checkpoints, and `/rewind` in one can write the other's file.
- **A one-shot run that a signal ends** runs no `session_end` hook. In the TUI a terminal that takes no output (Ctrl-S) holds a SIGTERM back, and on AGNOS a SIGTERM does nothing: the kernel gives it no default action.
- **Windows** stops on nine names in the vendored t-ron and sit, none reached by thoth.
- **macOS** has no termios peer for the TUI, and no window: cylander has none there.
- **A maximized window on AGNOS** is drawn smaller than its frame on a machine with no graphics memory, where a shared buffer holds 2 MiB.
- **AGNOS's line REPL has no stop:** its console sends no SIGINT. Its TUI has the keys.
- **Waiting on others:** [the table](roadmap.md#waiting-on-upstream-or-the-floor-repairs-owned-elsewhere--re-vendor-as-their-own-patch).
- **cyrius 6.8** waits for 6.8.1, and [what the move takes](roadmap.md#the-move-to-cyrius-681) is on the roadmap.
- **Before v1.0:** an external security sign-off, and SemVer or CalVer.

## In progress

Nothing. F13 has one part left, the editor's own buffers and terminals, which the protocol's next version removes. What is left of F8, the AGNOS window, waits on setu, on agnos and on a run on iron. Every step on [the bar for daily use](roadmap.md#the-bar-for-daily-use) is built; what is left is its trial.
