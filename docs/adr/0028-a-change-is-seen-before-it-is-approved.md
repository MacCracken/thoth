# 0028 — A change is seen before it is approved

**Status**: Accepted
**Date**: 2026-12-21

## Context

Through 0.60.0 the question for a model's write said `authorize edit src/x.c?` and nothing more. The change was read after the answer: the TUI printed `+3 -1`, and only the window drew the lines, on the tool's card. An operator approving an edit approved a path.
The question also read a cooked line, so nothing could be done while it waited: a change printed above it could be read only as far as the screen held it, and the alternate screen keeps no scrollback. Nothing showed the whole tree's change either: `/git <path>`
drew one file whole, and only one.

Between the answer and the write, the file could change. A write went from what was read before the question, so an edit made meanwhile by the operator or another program was written over without a word.

The field shows the change in the approval itself. Claude Code's permission dialog for an edit is the diff; Codex asks to apply a patch by showing it. Both have a whole-tree view of what the agent changed.

## Decision

**A write the model asks for is worked out before the question, shown with it, and written only as it was shown.**

- **`edit` and `create_file` work the change out first** (`_edit_prepare`). What cannot be made is refused before anyone is asked: an `old_string` that is not there or not unique, a file too large, a new file that already exists. The call counts as run and failed, as it
  did when the same refusal came after the answer.
- **The change is held as a preview** (`src/preview.cyr`): the changed lines and three around them, a mark where lines are left out between two hunks, and within a run of changes what goes before what comes. It holds 400 lines and counts the rest. A long file is
  trimmed to the change first, so a one-line edit in a file of thousands of lines is a hunk of eight. A change the aligner cannot take (over 256 lines between its first and last difference) is shown whole, the old lines and then the new, and says so.
- **Each surface draws it.** The TUI and the line REPL print it above the question, through the text policy, so a changed line's escape sequence cannot draw a question of its own. The window draws it in the authorization's card, paged with PgUp and PgDn; a card
  with no row for it reads as cut, and Enter refuses, as for a question cut short. ACP's cut is F13's. One-shot runs ask no question, and show nothing.
- **It is written only as it was shown.** After the answer the file is read again and compared with what was read before the question. If it changed, nothing is written and the model reads why. A create keeps its exclusive create as its guard.
- **The TUI reads a question's answer with the keys raw** (`_tui_read_answer`). The answer has a row of its own: the gate's on the input's lower rule, under its question, so the upper rule keeps its count of queued lines; `ask_user`'s on its block's last row.
  Enter answers, Esc refuses, Ctrl-C refuses and stops the line. PgUp, PgDn, Shift-Up/Down and the wheel scroll the feed, which paints above the question and never over it; the answer given, the feed goes back to the newest. A paste is one line, filtered as
  the composer filters one. This supersedes [ADR-0027](0027-a-running-turn-is-within-reach.md)'s "a question still reads a cooked line". On macOS and Windows, where nothing says a key is waiting, the read blocks, as the loop's own does there.
- **`/diff [path]`** shows the tree against HEAD through sit, as the same hunks, every changed file or the one named, 1,500 lines at most. thoth's own files (its checkpoints and config) are left out and counted. `/git <path>` still draws a file whole.

## Consequences

- **Positive** — on every surface that asks, the operator reads what they approve, and can page back through a long change while the question stands.
- **Positive** — an edit made while a question waited is kept; the model is told to read the file again.
- **Positive** — the model learns of an edit that cannot be made without a question being spent on it.
- **Negative** — an edit holds the old and the new body through the question, up to twice 4 MB.
- **Negative** — a wide change is shown whole and a long one cut at 400 lines, named as cut; the window's card is up to 1,000 px wide while it carries one.
- **Neutral** — the preview stays in the TUI's feed after the answer, as the record of what was approved. Working it out costs about 0.2 ms for a 750-line file.

## The rule for new code

**A write the model asks for is worked out before the question and written only if the file is still what was shown.** A new writing tool goes through `_edit_prepare`'s order: refuse what cannot be done, preview, gate, check, write.

## Alternatives considered

- **The change after the answer, as before.** The operator approves a path.
- **Write, and undo it on a no.** A write that is undone is still a write: a watcher, a build or the operator's editor sees it.
- **A pager for the change, apart from the feed.** A second modal over the question. The feed already scrolls and keeps the change as the record.
- **The cooked question, with the diff printed above it.** A change longer than the screen could not be read back: the alternate screen has no scrollback.
- **Lock the file for the question.** Nothing on every platform locks against an editor, and the operator may be the one changing it. Comparing is enough to refuse.

## 0.62.1 update — the editor's cut

An editor is asked through `session/request_permission`, and since 0.62.1 the request carries the change: a `diff` with the whole file before and after (no text before, for a new file), the call's kind and its location. The editor draws the diff
from those. The call's result carries the diff again once the write is made, and a refused or failed write carries only why. A question shows the change only when it names the file the change was worked out for. A file over 1 MiB before
or after is named as too large to show, in the diff's place. The preview record keeps the two texts for this, pointing into the writer's buffers until the preview ends, as its lines do.
