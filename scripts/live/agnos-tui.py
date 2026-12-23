#!/usr/bin/env python3
"""agnos-tui — rung 3: thoth's TUI on AGNOS, driven from the keyboard, through the real agnsh.

  agnos-tui.py AGNOS_REPO KERNEL THOTH_ELF HOOSH_ELF DAIMON_ELF AGNSH_ELF

tests/agnos/tuihost.cyr starts hoosh and daimon and hands the console to the real shell. Everything from there is QEMU's sendkey:
real scancodes through the kernel's keyboard path, to agnsh's prompt, then to thoth. While the TUI is up its frames go to the console
and not to the serial log, so a step reads QEMU's screendump: the framebuffer, cut into cells and matched against the console's own
font. That is what was drawn, glyphs and cursor included. The PNGs and the text land in WORK. Outside the TUI the serial log carries
what every program wrote. When the shell exits, the launcher plays a terminal emulator on a #97 channel. The model is
scripts/live/stubhoosh.py on the host, behind a real hoosh in the guest.
Exit: 0 when every step passed, 1 otherwise, 2 when the kernel never started. Results are in WORK/report.txt.
"""
import os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agnosguest as vm                                              # noqa: E402
from agnosguest import DESKTOP, say, serial, step, wait_for          # noqa: E402

WORK = os.environ.get("THOTH_TUI_WORK", "/var/tmp/thoth-agnos-tui")


def steps(g):
    if not wait_for("agnoshi", 60) and not wait_for("$", 10):
        say("no shell prompt")
    time.sleep(2)
    g.key("ret", 1.0)                # the first key after the banner can be lost to the xHCI's start
    say("## the console: thoth, from agnsh's prompt")
    mark = len(serial())

    def scr():
        return g.screen()

    def rows_with(sc, text):
        return [r for r in sorted(sc.rows) if text in sc.text(r)]

    def until(text, timeout=20, absent=False):
        t0 = time.time()
        while time.time() - t0 < timeout:
            found = bool(rows_with(scr(), text))
            if found != absent: return True
            time.sleep(0.05)
        return False

    def composer():
        sc = scr()
        return sc.text(bottom_row - 2)

    def rule():                          # 0.60.0: the working indicator stands on the rule above the input
        return scr().text(bottom_row - 3)

    def until_row(row_fn, text, timeout):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if text in row_fn(): return True
            time.sleep(0.05)
        return False

    def comp_is(text, timeout=6):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if composer().rstrip() == text: return True
            time.sleep(0.05)
        return False

    def keep(name):
        g.shot(name)
        open(f"{WORK}/{name}.txt", "w").write(scr().dump())

    g.typ("thoth\n")
    PLACEHOLDER = "{(o> Ctrl-X exit \u00b7 Ctrl-G status \u00b7 Ctrl-B files \u00b7 Ctrl-P model \u00b7 ^v history \u00b7 Enter send"
    step("the TUI comes up from agnsh", until("{(o> ", 60), scr().dump()[-200:])
    step("the greeting box is drawn", until("Thinks, Handles", 20))
    step("...in lines, with its corners", until("\u250c\u2500\u2500", 5) and until("\u2518", 5))
    step("the status bar names the rich tier", until("T2 rich-tui", 20))
    step("a rule is a line across the screen", until("\u2500" * 100, 5))
    time.sleep(1)
    keep("01-first-frame")
    sc = scr()
    bottom_row = max(sc.rows)
    say("  grid:", sc.cols, "x", sc.lines, "| bottom row", bottom_row, "| composer row", rows_with(sc, "{(o> Ctrl-X"))
    step("the cursor is drawn, once, at the composer", sc.cursor == [(bottom_row - 2, 6)], sc.cursor)

    def no_boxes(name):
        sc = scr()
        bad = [(r, sc.text(r)) for r in rows_with(sc, "\ufffd") + rows_with(sc, "\u00bf")]
        step(name + ": every glyph is one the console has", not bad, bad[:2])

    no_boxes("the greeting")

    say("## typing and the line editor")
    g.typ("helo")
    step("keys land in the composer", comp_is("{(o> helo", 8), composer())
    step("the cursor follows them", scr().cursor == [(bottom_row - 2, 10)], scr().cursor)
    g.key("left")
    g.typ("l")
    step("Left and insert", comp_is("{(o> hello"), composer())
    step("the cursor is on the last letter, which still shows", scr().cursor == [(bottom_row - 2, 10)], scr().cursor)
    g.key("end")
    g.typ("Xy")
    step("Shift reaches the decoder", comp_is("{(o> helloXy"), composer())
    g.key("backspace"); g.key("backspace")
    step("Backspace erases, and EL takes the tail off the screen", comp_is("{(o> hello"), composer())
    keep("02-composer")

    say("## a turn")
    m1 = len(open(WORK + "/provider.log").read())
    g.key("ret")
    step("the reply reaches the feed", until("hello from stub", 30), scr().dump()[-400:])
    step("the composer empties", comp_is(PLACEHOLDER, 5), composer())
    step("the provider saw the request", "/v1/chat/completions" in open(WORK + "/provider.log").read()[m1:] or len(open(WORK + "/provider.log").read()) > m1)
    time.sleep(1)
    keep("03-reply")
    step("the turn counts", until("turns 1", 10))
    no_boxes("a turn")

    say("## recall and the chords")
    g.key("up")
    step("Up recalls the last line", comp_is("{(o> hello"), composer())
    g.key("ctrl-u")
    step("Ctrl-U kills it", comp_is("{(o>") or composer().startswith("{(o> Ctrl-X"), composer())
    g.typ("one")
    g.key("shift-ret")
    g.typ("two")
    step("Shift-Enter makes a second line", comp_is("     two"), scr().dump()[-200:])
    g.key("ctrl-u"); g.key("up"); g.key("ctrl-u"); g.key("backspace")
    g.key("ctrl-a"); g.key("ctrl-k")
    g.key("ctrl-g")
    step("Ctrl-G takes the status bar down", until("T2 rich-tui", 5, absent=True))
    g.key("ctrl-g")
    step("Ctrl-G brings it back", until("T2 rich-tui", 5))
    g.key("ctrl-b")
    time.sleep(1.5)
    keep("04-tree")
    step("Ctrl-B opens the tree on the disk", until("bin", 5))
    g.key("ctrl-b")
    step("Ctrl-B closes it", comp_is(PLACEHOLDER, 8), composer())
    g.key("ctrl-p")
    step("Ctrl-P opens the model picker", until("stub-other", 8), scr().dump()[-300:])
    time.sleep(1)
    keep("05-picker")
    g.key("esc")
    step("Esc closes it", comp_is(PLACEHOLDER, 8), composer())

    say("## a stream, and a long reply")
    t0 = time.time()
    g.typ("big: 20000\n")
    step("a 20 KB reply reaches its end", until("END-OF-REPLY", 90), scr().dump()[-300:])
    say(f"  20 KB, typed to painted: {time.time() - t0:.1f} s, of which about 1.5 s is typing")
    time.sleep(1)
    keep("06-big")
    g.key("pgup")
    time.sleep(1)
    step("PgUp scrolls the feed back", until("END-OF-REPLY", 8, absent=True))
    keep("07-scrolled")
    g.key("pgdn"); g.key("pgdn"); g.key("pgdn"); g.key("pgdn"); g.key("pgdn"); g.key("pgdn"); g.key("pgdn"); g.key("pgdn")
    step("PgDn comes back", until("END-OF-REPLY", 10))
    g.typ("md\n")
    step("a markdown reply draws", until("Heading", 15) or until("heading", 2), scr().dump()[-300:])
    time.sleep(2)
    keep("08-md")
    no_boxes("the markdown")

    say("## Esc stops a stream")
    g.typ("slow: x\n")
    time.sleep(5)
    t0 = time.time()
    g.key("esc")
    step("Esc interrupts", until("interrupted", 5), scr().dump()[-300:])
    say(f"  Esc to the note: {time.time() - t0:.1f} s")
    time.sleep(1)
    keep("09-stopped")
    t0 = time.time()
    g.typ("hello\n")                # hoosh is still on the stream just left, and a turn sent now would sit before its first byte
    step("the next turn is answered", until("turns 5", 40), scr().dump()[-300:])
    say(f"  ...after {time.time() - t0:.1f} s: hoosh serves one request at a time here, and learns late that the last client left")
    g.typ("hush: 60\n")
    step("a stream begins, and goes silent after its first word", until("working", 15), scr().dump()[-300:])
    time.sleep(2)                    # past the first word: what turns the indicator now is the silence's own tick
    faces = set()
    for _ in range(12):
        faces.add(rule())
        time.sleep(0.07)
    step("the indicator turns in the silence, on the rule above the input", len(faces) >= 3, faces)
    step("the input says typing queues, and what stops", "type to queue a message" in composer() and "Esc" in composer(), composer())
    g.typ("next words")              # 0.60.0 (gap 13): keys typed in a turn are the input's, through the console's own key path
    step("typing during a turn shows in the input", comp_is("{(o> next words", 4), composer())
    g.typ("\n")
    step("Enter queues it, and the rule counts it", until_row(rule, "1 queued", 4) and until_row(composer, "takes the queued message back", 3), (rule(), composer()))
    keep("09-queued")
    t0 = time.time()
    g.key("esc")
    time.sleep(0.2)
    left = until("working", 12, absent=True)
    took = time.time() - t0
    step("Esc stops a silent stream, long before the 15 s deadline", left and took < 5, f"{took:.1f} s")
    step("...as a stop, not a stall", len(rows_with(scr(), "interrupted")) >= 2 and not rows_with(scr(), "has stalled"), scr().dump()[-400:])
    say(f"  Esc in the silence, to the composer back: {took:.1f} s")
    keep("09-silent-stopped")
    step("the stop gives the queued line back to the input, unsent", comp_is("{(o> next words", 4), composer())
    g.key("ctrl-u")
    t0 = time.time()
    g.typ("hello\n")
    step("the turn after that is answered", until("turns 7", 40), scr().dump()[-300:])
    say(f"  ...after {time.time() - t0:.1f} s: hoosh sees at its 15 s keep-alive that the last client left")

    say("## a confirm, answered from the keyboard")
    g.typ("slowcall: libro_verify\n")
    g.typ("y\n")                    # typed ahead, into the turn: it is not an answer to a question nobody has seen (S-3)
    step("a y typed ahead is a queued line (0.60.0), not an answer", until_row(rule, "1 queued", 6), rule())
    g.key("up"); g.key("ctrl-u")     # taken back, so the turn goes on as it did
    asked = until("authorize", 25)
    time.sleep(1.5)
    keep("10-confirm")
    step("the gate asks, and a y typed ahead did not answer it", asked and until("authorize", 2), scr().dump()[-500:])
    if asked:
        g.typ("n\n")
        step("a no refuses, and the turn goes on", until("done", 25) or until("denied", 2) or until("refused", 2), scr().dump()[-400:])
    time.sleep(1)
    keep("11-refused")
    n0 = open(WORK + "/provider.log").read().count("TOOLRESULT")
    g.typ("call: libro_verify\n")
    time.sleep(1)
    step("the gate asks again", until("authorize", 25))
    time.sleep(1)
    g.typ("yes")
    typed = until("  > yes", 5)                 # 0.61.0: the answer has a row of its own under the question, read with the keys raw
    g.key("backspace"); g.key("backspace")
    step("the answer echoes and Backspace erases it", typed and until("  > yes", 5, absent=True) and until("  > y", 2), scr().dump()[-300:])
    g.key("ret")
    time.sleep(4)
    step("a yes runs the tool, and the provider gets its result", open(WORK + "/provider.log").read().count("TOOLRESULT") > n0, scr().dump()[-400:])
    time.sleep(1)
    keep("12-confirmed")

    say("## hooks, where there is no shell")
    g.typ("/state\n")
    step("/state says that none of them runs", until("NOT RUNNING: no shell on this target", 15) and bool(rows_with(scr(), "hooks   : session_start pre_tool ")), scr().dump()[-1400:])
    time.sleep(1)
    keep("12b-state")

    say("## leaving")
    m2 = len(serial())
    g.typ("/quit\n")
    step("/quit returns to agnsh", wait_for("[ASSIST] >", 20, m2), serial()[m2:][-200:])
    time.sleep(1)
    keep("13-after-quit")
    step("the frame is gone from the screen", not rows_with(scr(), "T2 rich-tui"), scr().dump()[:300])
    step("no frame was copied to the serial console", b"T2 rich-tui" not in serial()[mark:] and b"END-OF-REPLY" not in serial()[mark:])
    say("  serial bytes while the TUI was up:", m2 - mark)
    m3 = len(serial())
    g.typ("version\n")
    step("the shell takes keys again", wait_for("agnoshi", 12, m3), serial()[m3:][-200:])
    g.typ("thoth\n")
    step("thoth comes up a second time", until("T2 rich-tui", 40))
    time.sleep(2)
    m5 = len(serial())
    g.key("ctrl-x")
    step("Ctrl-X closes it", wait_for("[ASSIST] >", 15, m5), serial()[m5:][-200:])
    time.sleep(1)

    say("## the other tiers, on the same console")
    m7 = len(serial())
    g.typ("thoth -p hello\n")
    step("a one-shot prints on the console", wait_for("hello from stub", 30, m7), serial()[m7:][-200:])
    wait_for("[ASSIST] >", 15, m7 + 20)
    step("and outside the frame its bytes are on the serial console again", b"hello from stub" in serial()[m7:])
    time.sleep(1)
    m8 = len(serial())
    g.typ("thoth --tier=simple\n")
    time.sleep(6)
    step("--tier=simple keeps the line REPL", b"?1049" not in serial()[m8:] and b"\x1b[2J" not in serial()[m8:], serial()[m8:][-300:])
    g.typ("hello\n")
    step("a cooked line takes a turn", wait_for("hello from stub", 30, m8), serial()[m8:][-300:])
    time.sleep(1)
    g.typ("/quit\n")
    wait_for("[ASSIST] >", 15, m8 + 30)
    time.sleep(1)

    if DESKTOP["puka"] and DESKTOP["aethersafha"]:
        say("## a real puka window: an emulator that sets no size and cooks its own lines")

        def turns():
            return open(WORK + "/provider.log").read().count("POST /v1/chat/completions")

        m10 = len(serial())
        g.typ("aethersafha --spawn puka\n")
        step("puka comes up on the compositor", wait_for("terminal up", 150, m10), serial()[m10:][-300:])
        time.sleep(8)
        g.shot("20-puka")
        n1 = turns()
        g.typ("thoth\n")
        time.sleep(12)
        g.shot("21-puka-thoth")
        g.typ("hello\n")
        t0 = time.time()
        while time.time() - t0 < 40 and turns() == n1: time.sleep(0.5)
        step("thoth takes a turn in the window", turns() > n1)
        time.sleep(5)
        g.shot("22-puka-turn")
        g.typ("/quit\n")
        time.sleep(4)
        g.shot("23-puka-quit")
        g.key("ctrl-q", 3)
        wait_for("[ASSIST] >", 30, len(serial()) - 400)
        time.sleep(2)

    say("## a terminal channel: tests/agnos/tuihost.cyr plays the emulator")
    m6 = len(serial())
    g.typ("exit\n")
    step("agnsh exits to the launcher", wait_for("TUIHOST shell exit 0", 30, m6), serial()[m6:][-200:])
    wait_for("TUIHOST DONE", 180, m6)
    emu = serial()[m6:].decode("latin1")
    open(WORK + "/emu.txt", "w").write(emu)
    for line in emu.splitlines():
        m = re.match(r"EMU (\S+) (ok|FAIL)$", line.strip())
        if m:
            step("emulator: " + m.group(1), m.group(2) == "ok")
        elif line.startswith("EMU exit"):
            say("  " + line)
    step("both children ended cleanly", len(re.findall(r"EMU exit 0 ", emu)) == 2, re.findall(r"EMU exit .*", emu))
    step("the launcher finished", "TUIHOST DONE" in emu)
    for line in emu.splitlines():
        if line.startswith("EMU slow"): say("  " + line)


vm.prepare(WORK, sys.argv[1:7], '\n[hooks]\nsession_start = "exit 3"\npre_tool = "exit 3"\n')      # none can run here: it would block every tool
sys.exit(vm.run(steps))
