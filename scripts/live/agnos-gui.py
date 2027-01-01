#!/usr/bin/env python3
"""agnos-gui — thoth's window on AGNOS, on the real aethersafha desktop, from QEMU's keyboard and mouse (0.63.0, F8).

  agnos-gui.py AGNOS_REPO KERNEL THOTH_ELF HOOSH_ELF DAIMON_ELF AGNSH_ELF     (AETHERSAFHA_BIN and PUKA_BIN name the desktop)

The same image as agnos-tui.py, booted twice at once, half of the steps in each. The shell starts aethersafha, which starts `/bin/thoth gui`, and every key goes through the kernel's
USB path, the compositor and setu to the window. A step reads QEMU's screendump, which is what the compositor put on the screen, and
finds text in it by its glyphs. scripts/live/setu-drive.py is the same window under a compositor that misbehaves.
Exit: 0 when every step passed, 1 otherwise, 2 when the kernel never started. Results and PNGs are in WORK/talk and WORK/move.
"""
import fcntl, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agnosguest as vm                                              # noqa: E402
import glyphs                                                        # noqa: E402
from agnosguest import DESKTOP, say, serial, step, wait_for          # noqa: E402

WORK = os.environ.get("THOTH_GUI_WORK", "/var/tmp/thoth-agnos-gui")
HINT = "F2: files"
SLOW = 3                                                              # times every limit below: a step that passes never waits for its limit, and a busy machine needs it
g = None


def look():
    g.hmp(f"screendump {vm.WORK}/now.ppm")
    return glyphs.Frame.ppm(open(vm.WORK + "/now.ppm", "rb").read())


def until(text, timeout=20, absent=False):
    """Three looks at least: on a busy machine one takes longer than some of the timeouts here."""
    t0, n = time.time(), 0
    while n < 3 or time.time() - t0 < timeout * SLOW:
        n += 1
        if (look().find(text) is None) == absent: return True
        time.sleep(0.05)
    return False


def placed(ok, timeout=15):
    """1 once the hint stands where ok() says: a new size takes the desktop a second or three, and the hint of the old one is there until then."""
    t0 = time.time()
    while time.time() - t0 < timeout * SLOW:
        p = look().find(HINT)
        if p and ok(p): return True
    return False


def other(what, was, timeout=20):
    """What what() gives once that is not `was` any more, or after the timeout."""
    t0 = time.time()
    now = what()
    while now == was and time.time() - t0 < timeout * SLOW: now = what()
    return now


def goto(x, y):
    """The pointer to (x, y), by way of the corner. QEMU adds a move to one the guest has not taken yet, and the corner's then swallows it: so each waits for the arrow."""
    for dx, dy, at in ((-4000, -4000, (0, 0)), (x, y, (x, y))):
        g.mouse(dx, dy)
        t0 = time.time()
        while not arrow(*at) and time.time() - t0 < 20 * SLOW: time.sleep(0.05)


def arrow(x, y):
    """Whether the pointer is an arrow that points at (x, y). Since aethersafha 0.21.0 it is smooth and in the colours of the theme: looked at is what its body
    covers whole, in the ink, and its rim beside that, in the ground. Up to 0.20.0 it was white with a black edge."""
    f = look()
    def at(dx, dy): return f.px[(y + dy) * f.w + x + dx]
    if all(at(dx, dy) == 0xE7E9EF for dy in range(3, 12) for dx in range(dy + 1)) and all(at(dy + 2, dy) == 0x0B0C0E for dy in range(4, 8)): return True
    return all(at(1 + c, 3 + r) == 0xFFFFFF for r in range(2, 7) for c in range(1, r - 1)) and all(at(0, dy) == 0 for dy in range(5, 10))


def ended(since):
    """Whether the desktop says that thoth ended with 0. With anything else it leaves the window where it is and puts a notice up (aethersafha 0.19.9 on)."""
    return wait_for("a program has ended: thoth -- Exit 0", 20 * SLOW, since)


def strip(at):
    """The pixels of the tree's row around `at`, the marker's side: they change when the row is chosen."""
    f = look()
    return [list(f.px[(at[1] + y) * f.w + at[0] - 24:(at[1] + y) * f.w + at[0] + 24]) for y in range(16)]


def shades():
    """How many colours the owl's eye shows in two seconds and a half: 1 while it is still. None when the hint, 22 letters to its right, is not there."""
    at = look().find(HINT)
    if at is None: return None
    seen, t0, ground = [], None, None
    while t0 is None or time.time() - t0 < 2.5:
        if t0: g.hmp(f"screendump {vm.WORK}/now.ppm")                 # the first is the one the hint stands in
        t0 = t0 or time.time()
        raw = open(vm.WORK + "/now.ppm", "rb").read()                # the eye's cell alone: a whole Frame of this screen takes a second
        w, h = map(int, raw.split(None, 3)[1:3])
        rows = [len(raw) - w * h * 3 + ((at[1] + y) * w + at[0] - 176) * 3 for y in range(16)]
        ends = raw[rows[0] - 3:rows[0]], raw[rows[-1] - 3:rows[-1]]    # beside the cell, the composer's ground. Another colour is the console, which
        ground = ground or ends                                        # shows over the whole desktop for a moment when that logs its frame times
        if ends == ground: seen.append(max(raw[r + x:r + x + 3] for r in rows for x in range(0, 24, 3)))
    return len(set(seen)) if len(seen) > 5 else 0


def clear():
    g.key("backspace 2500", 2.8)


def desktop():
    m = len(serial())
    t0 = time.time()
    g.typ("aethersafha --spawn thoth\n")
    step("the window comes up on aethersafha", until(HINT, 150), serial()[m:][-300:])
    say(f"  typed to drawn: {time.time() - t0:.1f} s")
    time.sleep(2)
    return look()


def leave():
    """The desktop quits, the shell is back, and nothing on the machine fell over."""
    m = len(serial())
    g.key("ctrl-q", 2)                                               # the Leave panel asks; once more quits
    g.key("ctrl-q", 3)
    step("the desktop quits under a live window, and the shell is back", wait_for("[ASSIST] >", 40 * SLOW, m), serial()[m:][-300:])
    m = len(serial())
    g.typ("thoth --version\n")
    step("...and starts a program", wait_for("thoth 0.", 20 * SLOW, m))
    log = serial().decode("latin1").lower()
    step("no fault, no panic", not any(w in log for w in ("page fault", "panic", "general protection", "killed pid", "ring-3 fault")))


def talk():
    say("## from the shell")
    m = len(serial())
    g.typ("thoth gui\n")
    step("thoth gui says who starts the window, and how", wait_for("Ctrl+F2, then thoth", 40 * SLOW, m) and wait_for("aethersafha --spawn thoth", 2 * SLOW, m), serial()[m:][-300:])
    wait_for("[ASSIST] >", 15 * SLOW, m + 20)
    time.sleep(1)

    say("## the desktop")
    first = desktop()
    g.shot("01-first")
    step("the greeting is whole", first.find("Thinks, Handles") is not None and first.find("READY") is not None)
    say(f"  screen {first.w}x{first.h}")

    say("## keys")
    g.typ("Hello, AGNOS! it's 1+1=2?")
    step("letters, Shift and punctuation arrive", until("Hello, AGNOS! it's 1+1=2?", 20))
    clear()
    step("a held Backspace repeats on thoth's own clock", until(HINT, 3))
    g.typ("hello\n")
    step("a turn is answered", until("hello from stub", 40))
    seen = []
    for name in ("light", "rainbow", "dark"):
        g.key("f6")
        if until(name, 20): seen.append(name)
    step("F6 goes round the themes, a key this desktop lets through", seen == ["light", "rainbow", "dark"], seen)
    g.key("f2")
    step("F2 takes the files pane away", until("etc", 20, absent=True))
    g.key("f2")
    step("...and brings it back", until("etc", 20))
    g.key("f3")
    step("F3 opens the conversations", until("CONVERSATIONS", 20) or until("conversations", 1))
    g.shot("02-conversations")
    g.key("f3")
    g.typ("slow: x\n")
    step("a turn under way says Esc stops it", until("Esc: stop", 15))
    g.typ("next words")
    step("...and the composer is live through it", until("next words", 20))
    time.sleep(1)
    g.key("esc")
    step("Esc stops it", until("Esc: stop", 12, absent=True) and until("next words", 3))
    clear()

    say("## the authorization card")
    n = vm.provider().count("TOOLRESULT")
    g.typ("slowcall: libro_verify")
    g.key("ret 9000", 0.5)                                            # held for nine seconds, past the card's arrival
    step("a tool asks first", until("needs your authorization", 25))
    time.sleep(1)
    g.shot("03-card")
    time.sleep(7)
    step("the Enter still held from the line does not answer it", look().find("needs your authorization") is not None and vm.provider().count("TOOLRESULT") == n)
    g.typ("y\n")
    step("yes runs it, and the provider gets its result", until("needs your authorization", 10, absent=True) and until("done", 30) and vm.provider().count("TOOLRESULT") > n)
    g.shot("04-answered")

    leave()


def move():
    say("## the mouse")
    at = desktop().find(HINT)
    g.typ("big: 6000\n")
    step("a long reply reaches its end", until("END-OF-REPLY", 60))
    time.sleep(2)
    a = look().find("END-OF-REPLY")
    goto(at[0] + 200, at[1] - 200)
    g.wheel("up")
    b = other(lambda: look().find("END-OF-REPLY"), a)
    step("a notch up scrolls the feed: its end leaves the window", b is None or b[1] == a[1] + 60, (a, b))
    g.wheel("down")
    step("a notch down brings it back", other(lambda: look().find("END-OF-REPLY"), b) == a)
    row = look().find("etc")
    goto(row[0] + 60, row[1] + 8)
    g.shot("05-pointer")
    was = strip(row)
    g.click()
    lit = other(lambda: strip(row), was)                             # a click that comes before the last one's frame is dropped, as it should be
    g.click()
    other(lambda: strip(row), lit)                                   # the desktop sends a click to where the pointer is when it makes its frame
    g.mouse(300, 0, 0.5)                                             # off the row: the pointer is drawn over the text
    step("a directory clicked twice opens", until("hoosh.cyml", 20))
    g.shot("06-opened")

    say("## sizes")
    g.key("ctrl-f5", 1.5)
    step("maximized, the window is laid out again", placed(lambda p: p != at), (at, look().find(HINT)))
    g.shot("07-maximized")
    g.typ("still typing")
    step("...and takes keys", until("still typing", 20))
    clear()
    g.key("ctrl-f5", 1.5)
    step("...and back", placed(lambda p: p == at), (at, look().find(HINT)))

    say("## leaving")
    m = len(serial())
    g.typ("/quit\n")
    step("/quit ends it, with 0", ended(m), serial()[m:][-300:])
    step("...and its window goes with it", until("{(", 6, absent=True))
    g.shot("08-ended")
    for n in range(3):
        m = len(serial())
        g.key("ctrl-f2", 1)
        g.typ("thoth\n")
        if not step(f"started from the launcher ({n + 1})", wait_for("launching from the launcher:\nthoth", 5 * SLOW, m) and until(HINT, 60), serial()[m:][-200:]): break
        if n == 2: break
        if n == 1:
            g.typ("slow: y\n")
            until("Esc: stop", 15)
        m = len(serial())
        g.key("ctrl-f4", 1)
        step("...and closed by the desktop" + (", in a turn" if n == 1 else ""), until("{(", 8, absent=True))
        step("...which ends thoth with 0 as well", ended(m), serial()[m:][-300:])

    say("## a second window")
    m = len(serial())
    g.key("ctrl-f2", 1)
    g.typ("puka\n")
    step("puka opens over it", wait_for("terminal up", 60 * SLOW, m) and until("[ASSIST] >", 60), serial()[m:][-200:])
    time.sleep(1)
    g.typ("zqzq")                                                    # a key before its window is in front goes to thoth, and takes the hint away
    until("zqzq", 20)
    g.shot("09-two-windows")
    n = shades()
    step("...and the owl's eye is still behind it", n == 1, n)
    g.key("ctrl-tab", 1)
    n = shades()
    step("Ctrl+Tab gives thoth the focus back, and the eye beats", (n or 0) > 2, n)
    g.typ("mine")
    step("...and the keys", until("mine", 20))
    g.shot("10-focus-back")
    leave()


def part(name):
    global g
    if not DESKTOP["aethersafha"]: sys.exit("agnos-gui: AETHERSAFHA_BIN names no desktop")
    with open(WORK + "/lock", "w") as lock:                           # the launcher is built in the repository's own directory
        fcntl.flock(lock, fcntl.LOCK_EX)
        vm.prepare(f"{WORK}/{name}", sys.argv[1:7])

    def steps(guest):
        global g
        g = guest
        {"talk": talk, "move": move}[name]()
    return vm.run(steps, mouse=True)


def main():
    if len(sys.argv) == 8: return part(sys.argv[7])
    os.makedirs(WORK, exist_ok=True)
    ps = [subprocess.Popen([sys.executable, "-I", "-u", os.path.abspath(__file__), *sys.argv[1:7], n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for n in ("talk", "move")]
    out = [p.communicate()[0].rstrip() for p in ps]
    print("\n\n".join(out), flush=True)
    open(WORK + "/report.txt", "w").write("\n\n".join(out) + "\n")
    rcs = {p.returncode for p in ps}
    return 1 if rcs - {0, 2} else max(rcs)


sys.exit(main())
