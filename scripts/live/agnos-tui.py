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
import os, re, shutil, socket, subprocess, sys, time

AGNOS, KERNEL, THOTH, HOOSH, DAIMON, AGNSH = sys.argv[1:7]
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
WORK = os.environ.get("THOTH_TUI_WORK", "/var/tmp/thoth-agnos-tui")
SEED = WORK + "/seed"
SER = WORK + "/serial.log"
MON = WORK + "/mon.sock"
BOOT_S = int(os.environ.get("QEMU_TIMEOUT", "240"))
TRIES = 6
report = []
failed = 0


def say(*a):
    line = " ".join(str(x) for x in a)
    print(line, flush=True)
    report.append(line)


def step(name, ok, why=""):
    global failed
    if not ok: failed += 1
    say(("  ok   " if ok else "  FAIL ") + name + ("" if ok or not why else "  -- " + str(why)[:200]))
    return ok


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def put(rel, text):
    p = SEED + rel
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text)


def console_font():
    """{the ink of a cell's 16 rows: its character}, from the font the kernel's console draws from, vendored here too."""
    src = open(REPO + "/src/vendor/kashi.cyr", encoding="utf-8").read()
    font = {}
    for m in re.finditer(r"^    kashi_fset16\((0x[0-9A-F]+), (0x[0-9A-F]+), (0x[0-9A-F]+)\);", src, re.M):
        cell, hi, lo = (int(x, 16) for x in m.groups())
        ch = {0x7F: "\u2302", 0x100: "\u2026", 0x101: "\ufffd"}.get(cell) or bytes([cell]).decode("cp437")
        font.setdefault(hi.to_bytes(8, "big") + lo.to_bytes(8, "big"), " " if ch == "\u00a0" else ch)
    if len(font) < 200: raise SystemExit("the console's font did not parse: nothing can be read")
    return font


class Screen:
    """The framebuffer as text. A cell is 8x16 font pixels, doubled on a screen over 1200 lines, as fb_console has it."""
    font = None
    seen = {}                        # a cell's pixels: (its character, 1 when the cursor is on it)

    def __init__(self, ppm):
        if Screen.font is None: Screen.font = console_font()
        head = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", ppm)
        self.w, self.h = int(head.group(1)), int(head.group(2))
        self.s = 2 if self.h > 1200 else 1
        self.cols, self.lines = self.w // (8 * self.s), self.h // (16 * self.s)
        self.px = memoryview(ppm)[head.end():]
        self.rows = {}
        self.cursor = []
        for r in range(self.lines): self._row(r)

    def _row(self, r):
        stride, s = self.w * 3, self.s
        strip = [bytes(self.px[(r * 16 + y) * s * stride:((r * 16 + y) * s + 1) * stride]) for y in range(16)]
        if not any(any(line) for line in strip): return
        planes = [[line[k::3 * s] for k in range(3)] for line in strip]
        out = []
        for c in range(self.cols):
            a, b = c * 8, c * 8 + 8
            key = b"".join(p[k][a:b] for p in planes for k in range(3))
            if key not in Screen.seen: Screen.seen[key] = self._cell(key)
            ch, cur = Screen.seen[key]
            if cur: self.cursor.append((r + 1, c + 1))
            out.append(ch)
        self.rows[r + 1] = "".join(out)

    def _cell(self, key):
        """The cell's paper is its commonest colour, and the rest is ink. The cursor is the bottom two rows inverted."""
        px = [[key[y * 24 + x] << 16 | key[y * 24 + 8 + x] << 8 | key[y * 24 + 16 + x] for x in range(8)] for y in range(16)]
        def ink(rows, paper): return bytes(sum(1 << (7 - x) for x in range(8) if row[x] != paper) for row in rows)
        flat = [p for row in px for p in row]
        paper = max(set(flat), key=flat.count)
        ch = Screen.font.get(ink(px, paper))
        if ch is not None: return ch, 0
        un = px[:14] + [[p ^ 0xFFFFFF for p in row] for row in px[14:]]
        flat = [p for row in un for p in row]
        paper = max(set(flat), key=flat.count)
        ch = Screen.font.get(ink(un, paper))
        return (ch, 1) if ch is not None else ("\u00bf", 0)          # an inverted question mark: a cell no glyph explains

    def text(self, r):
        return self.rows.get(r, "").rstrip()

    def dump(self):
        return "\n".join(f"{r:3} {self.text(r)}" for r in sorted(self.rows) if self.text(r))


def serial():
    try:
        return open(SER, "rb").read()
    except OSError:
        return b""


KEYS = {" ": "spc", "\n": "ret", "-": "minus", ".": "dot", "/": "slash", ":": "shift-semicolon", "_": "shift-minus", "@": "shift-2", "=": "equal"}


class Guest:
    def __init__(self, qemu):
        self.qemu = qemu
        self.s = None
        for _ in range(100):
            try:
                self.s = socket.socket(socket.AF_UNIX)
                self.s.connect(MON)
                break
            except OSError:
                self.s = None
                time.sleep(0.1)
        if self.s is None: raise SystemExit("no monitor")
        self.s.settimeout(0.3)

    def drain(self):
        """The prompts earlier commands left behind."""
        self.s.settimeout(0.02)
        try:
            while self.s.recv(65536): pass
        except OSError:
            pass
        self.s.settimeout(0.3)

    def hmp(self, cmd):
        """One monitor command, to the prompt that says it is done."""
        self.drain()
        self.s.sendall((cmd + "\n").encode())
        got = b""
        t0 = time.time()
        while time.time() - t0 < 5:
            try:
                got += self.s.recv(65536)
            except OSError:
                continue
            if got.count(b"(qemu) ") and got.rstrip().endswith(b"(qemu)") and b"\n" in got: break

    def key(self, name, settle=0.14):
        self.s.sendall(("sendkey " + name + "\n").encode())
        time.sleep(settle)
        try:
            self.s.recv(65536)
        except OSError:
            pass

    def typ(self, text):
        for ch in text:
            k = KEYS.get(ch, ch)
            if ch.isupper(): k = "shift-" + ch.lower()
            self.key(k)

    def screen(self):
        ppm = WORK + "/now.ppm"
        self.hmp(f"screendump {ppm}")
        return Screen(open(ppm, "rb").read())

    def shot(self, name):
        ppm = f"{WORK}/{name}.ppm"
        self.hmp(f"screendump {ppm}")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ppm, f"{WORK}/{name}.png"], check=False)
        if os.path.exists(ppm): os.unlink(ppm)


def wait_for(marker, timeout, since=0):
    if isinstance(marker, str): marker = marker.encode()
    t0 = time.time()
    while time.time() - t0 < timeout:
        if marker in serial()[since:]: return True
        time.sleep(0.1)
    return False


def boot():
    subprocess.run(["cp", VARS, WORK + "/vars.fd"], check=True)
    subprocess.run(["chmod", "+w", WORK + "/vars.fd"], check=True)
    open(SER, "w").close()
    if os.path.exists(MON): os.unlink(MON)
    kvm = ["-enable-kvm", "-cpu", "host", "-smp", "2"] if os.access("/dev/kvm", os.W_OK) else ["-cpu", "max"]
    return subprocess.Popen(["qemu-system-x86_64", "-machine", "q35", "-m", "1G", *kvm,
                             "-drive", f"if=pflash,format=raw,readonly=on,file={CODE}", "-drive", f"if=pflash,format=raw,file={WORK}/vars.fd",
                             "-drive", f"file={WORK}/T.img,format=raw,if=none,id=disk0", "-device", "nvme,drive=disk0,serial=AGNOS-R3",
                             "-device", "qemu-xhci,id=xhci", "-device", "usb-kbd,bus=xhci.0",
                             "-netdev", "user,id=n0", "-device", "virtio-net-pci,netdev=n0",
                             "-serial", f"file:{SER}", "-display", "none", "-no-reboot", "-monitor", f"unix:{MON},server,nowait"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


shutil.rmtree(WORK, ignore_errors=True)
os.makedirs(SEED + "/bin")
os.makedirs(SEED + "/d")
PORT = free_port()
put("/etc/hoosh.cyml", f'[server]\nbind = "127.0.0.1"\nport = 8088\nstrategy = "priority"\nhealth_check_interval_secs = 0\n\n'
    f'[[providers]]\ntype = "OpenAi"\nbase_url = "http://10.0.2.2:{PORT}"\napi_key = "smoke"\npriority = 1\nmodels = ["stub-model", "stub-other"]\ncatalog = "static"\n')
put("/.thoth/config.cyml", '[hoosh]\nurl = "http://127.0.0.1:8088"\nmodel = "stub-model"\nstream = true\ntimeout_ms = 15000\n\n'
    '[daimon]\nurl = "http://127.0.0.1:8090"\n')
put("/log/hoosh", "")
put("/log/daimon", "")
for src, dst in ((AGNSH, "agnsh0"), (THOTH, "thoth"), (HOOSH, "hoosh"), (DAIMON, "daimon")):
    shutil.copy(src, f"{SEED}/bin/{dst}")
PUKA = os.environ.get("PUKA_BIN", "")
AETHERSAFHA = os.environ.get("AETHERSAFHA_BIN", "")
if PUKA and AETHERSAFHA:
    shutil.copy(PUKA, SEED + "/bin/puka")
    shutil.copy(AETHERSAFHA, SEED + "/bin/aethersafha")
r = subprocess.run(["cyrius", "build", "--agnos", "tuihost.cyr", SEED + "/bin/agnsh"], cwd=REPO + "/tests/agnos", capture_output=True)
if r.returncode != 0:
    sys.exit("the launcher did not build: " + r.stderr.decode(errors="replace")[-400:])
init = f'''set -u; ROOT="{AGNOS}"; . "$ROOT/scripts/smoke/lib/qemu-dwell.sh"; . "$ROOT/scripts/smoke/lib/ring3-seed.sh"
ring3_seed_init || exit 3
ring3_seed_image "{WORK}/T.img" "{KERNEL}" "{SEED}" "THOTH-TUI" || exit 3
echo "$R3_OVMF_CODE"; echo "$R3_OVMF_VARS"'''
r = subprocess.run(["bash", "-c", init], capture_output=True, text=True, env={**os.environ, "SIBLINGS_ROOT": os.path.dirname(os.path.abspath(AGNOS))})
if r.returncode != 0:
    sys.exit("the image did not build: " + (r.stdout + r.stderr)[-400:])
CODE, VARS = r.stdout.strip().splitlines()[-2:]

stub = subprocess.Popen(["python3", "-I", "-u", HERE + "/stubhoosh.py", str(PORT)], stdout=open(WORK + "/provider.log", "w"), stderr=subprocess.STDOUT)
qemu = None
rc = 1
try:
    up = False
    for attempt in range(TRIES):
        qemu = boot()
        t0 = time.time()
        while time.time() - t0 < BOOT_S:
            data = serial()
            if b"TUIHOST shell pid" in data:
                up = True
                break
            if re.search(rb"gnoboot: fail @ EBS|BootManagerMenuApp|Please select boot device", data): break
            time.sleep(0.2)
        if up: break
        qemu.terminate()
        qemu.wait(timeout=5)
    if not up:
        say("the kernel never reached the launcher: nothing was run")
        rc = 2
        raise SystemExit
    g = Guest(qemu)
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

    if PUKA and AETHERSAFHA:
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
    rc = 0 if failed == 0 else 1
finally:
    if qemu is not None:
        qemu.terminate()
        try:
            qemu.wait(timeout=5)
        except subprocess.TimeoutExpired:
            qemu.kill()
    stub.terminate()
    open(WORK + "/report.txt", "w").write("\n".join(report) + "\n")
sys.exit(rc)
