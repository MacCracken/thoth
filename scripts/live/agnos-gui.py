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
g = None


def look():
    g.hmp(f"screendump {vm.WORK}/now.ppm")
    return glyphs.Frame.ppm(open(vm.WORK + "/now.ppm", "rb").read())


def until(text, timeout=20, absent=False):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if (look().find(text) is None) == absent: return True
        time.sleep(0.05)
    return False


def placed(ok, timeout=15):
    """1 once the hint stands where ok() says: a new size takes the desktop a second or three, and the hint of the old one is there until then."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        p = look().find(HINT)
        if p and ok(p): return True
    return False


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
    g.key("ctrl-q", 3)
    step("the desktop quits under a live window, and the shell is back", wait_for("[ASSIST] >", 40, m), serial()[m:][-300:])
    m = len(serial())
    g.typ("thoth --version\n")
    step("...and starts a program", wait_for("thoth 0.", 20, m))
    log = serial().decode("latin1").lower()
    step("no fault, no panic", not any(w in log for w in ("page fault", "panic", "general protection", "killed pid", "ring-3 fault")))


def talk():
    say("## from the shell")
    m = len(serial())
    g.typ("thoth gui\n")
    step("thoth gui says who starts the window, and how", wait_for("Ctrl+F2, then thoth", 40, m) and wait_for("aethersafha --spawn thoth", 2, m), serial()[m:][-300:])
    wait_for("[ASSIST] >", 15, m + 20)
    time.sleep(1)

    say("## the desktop")
    first = desktop()
    g.shot("01-first")
    step("the greeting is whole", first.find("Thinks, Handles") is not None and first.find("READY") is not None)
    say(f"  screen {first.w}x{first.h}")

    say("## keys")
    g.typ("Hello, AGNOS! it's 1+1=2?")
    step("letters, Shift and punctuation arrive", until("Hello, AGNOS! it's 1+1=2?", 10))
    clear()
    step("a held Backspace repeats on thoth's own clock", until(HINT, 3))
    g.typ("hello\n")
    step("a turn is answered", until("hello from stub", 40))
    seen = []
    for name in ("light", "rainbow", "dark"):
        g.key("f6")
        if until(name, 5): seen.append(name)
    step("F6 goes round the themes, a key this desktop lets through", seen == ["light", "rainbow", "dark"], seen)
    g.key("f2")
    step("F2 takes the files pane away", until("etc", 5, absent=True))
    g.key("f2")
    step("...and brings it back", until("etc", 5))
    g.key("f3")
    step("F3 opens the conversations", until("CONVERSATIONS", 5) or until("conversations", 1))
    g.shot("02-conversations")
    g.key("f3")
    g.typ("slow: x\n")
    step("a turn under way says Esc stops it", until("Esc: stop", 15))
    g.typ("next words")
    step("...and the composer is live through it", until("next words", 6))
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
    g.mouse(-4000, -4000, 1.5)
    g.mouse(at[0] + 200, at[1] - 200, 1.5)
    g.wheel("up")
    time.sleep(0.6)
    f = look()
    b = f.find("END-OF-REPLY")
    step("a notch up scrolls the feed: its end leaves the window", b is None or b[1] == a[1] + 60, (a, b))
    g.wheel("down")
    time.sleep(0.6)
    step("a notch down brings it back", look().find("END-OF-REPLY") == a)
    row = look().find("etc")
    g.mouse(-4000, -4000, 1.5)
    g.mouse(row[0] + 60, row[1] + 8, 1.5)
    g.shot("05-pointer")
    g.click()
    time.sleep(0.5)
    g.click()
    g.mouse(300, 0, 0.5)                                             # off the row: the pointer is drawn over the text
    step("a directory clicked twice opens", until("hoosh.cyml", 6))
    g.shot("06-opened")

    say("## sizes")
    g.key("ctrl-f5", 1.5)
    step("maximized, the window is laid out again", placed(lambda p: p != at), (at, look().find(HINT)))
    g.shot("07-maximized")
    g.typ("still typing")
    step("...and takes keys", until("still typing", 6))
    clear()
    g.key("ctrl-f5", 1.5)
    step("...and back", placed(lambda p: p == at), (at, look().find(HINT)))

    say("## leaving")
    g.typ("/quit\n")
    step("/quit leaves a frame that says thoth has ended", until("thoth has ended", 20))
    time.sleep(1)
    g.shot("08-ended")
    g.key("ctrl-f4", 1)
    step("Ctrl+F4 closes what is left", until("thoth has ended", 6, absent=True))
    for n in range(3):
        m = len(serial())
        g.key("ctrl-f2", 1)
        g.key("down"); g.key("down"); g.key("ret")
        if not step(f"started from the launcher ({n + 1})", wait_for("launching from the launcher:\nthoth", 5, m) and until(HINT, 60), serial()[m:][-200:]): break
        if n == 2: break
        if n == 1:
            g.typ("slow: y\n")
            until("Esc: stop", 15)
        g.key("ctrl-f4", 1)
        step("...and closed by the desktop" + (", in a turn" if n == 1 else ""), until("{(", 8, absent=True))

    say("## a second window")
    m = len(serial())
    g.key("ctrl-f2", 1)
    g.key("ret")
    step("puka opens over it", wait_for("terminal up", 60, m), serial()[m:][-200:])
    time.sleep(1)
    g.typ("zqzq")
    time.sleep(1)
    g.shot("09-two-windows")
    g.key("ctrl-tab", 1)
    g.typ("mine")
    step("Ctrl+Tab gives thoth the keys back", until("mine", 8))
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
