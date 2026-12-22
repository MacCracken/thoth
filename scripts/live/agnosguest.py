"""agnosguest — AGNOS in QEMU for the live drives: agnos-tui.py on the console, agnos-gui.py on the desktop.

One image: tests/agnos/tuihost.cyr in the shell's place, which starts hoosh and daimon and hands the console to the real agnsh, with
thoth, and the desktop when the runner built it. The keyboard and the mouse are QEMU's. The model is stubhoosh.py on this host.
`prepare` builds the image, `run` boots it and gives a function the Guest; each `step` lands in WORK/report.txt.
"""
import json, os, re, shutil, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
BOOT_S = int(os.environ.get("QEMU_TIMEOUT", "240"))
TRIES = 6
DESKTOP = {"puka": os.environ.get("PUKA_BIN", ""), "aethersafha": os.environ.get("AETHERSAFHA_BIN", "")}
AGNOS = WORK = SEED = SER = MON = QMP = CODE = VARS = ""
PORT = 0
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


KEYS = {" ": "spc", "\n": "ret", "-": "minus", ".": "dot", "/": "slash", ":": "shift-semicolon", "_": "shift-minus", "@": "shift-2", "=": "equal",
        ",": "comma", "'": "apostrophe", "!": "shift-1", "?": "shift-slash", "+": "shift-equal"}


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

    def mouse(self, dx, dy, settle=0.25):
        self.hmp(f"mouse_move {dx} {dy}")
        time.sleep(settle)

    def click(self):
        self.hmp("mouse_button 1")
        time.sleep(0.2)
        self.hmp("mouse_button 0")
        time.sleep(0.25)

    def wheel(self, way):
        """One notch, "up" or "down". The monitor has no word for it: QMP does."""
        with socket.socket(socket.AF_UNIX) as q:
            q.settimeout(2)
            q.connect(QMP)
            f = q.makefile("rw")
            f.readline()
            for m in ({"execute": "qmp_capabilities"}, {"execute": "input-send-event", "arguments": {"events": [
                    {"type": "btn", "data": {"down": d, "button": "wheel-" + way}} for d in (True, False)]}}):
                f.write(json.dumps(m) + "\n")
                f.flush()
                f.readline()
        time.sleep(0.25)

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


def boot(mouse):
    subprocess.run(["cp", VARS, WORK + "/vars.fd"], check=True)
    subprocess.run(["chmod", "+w", WORK + "/vars.fd"], check=True)
    open(SER, "w").close()
    for sock in (MON, QMP):
        if os.path.exists(sock): os.unlink(sock)
    kvm = ["-enable-kvm", "-cpu", "host", "-smp", "2"] if os.access("/dev/kvm", os.W_OK) else ["-cpu", "max"]
    return subprocess.Popen(["qemu-system-x86_64", "-machine", "q35", "-m", "1G", *kvm,
                             "-drive", f"if=pflash,format=raw,readonly=on,file={CODE}", "-drive", f"if=pflash,format=raw,file={WORK}/vars.fd",
                             "-drive", f"file={WORK}/T.img,format=raw,if=none,id=disk0", "-device", "nvme,drive=disk0,serial=AGNOS-R3",
                             "-device", "qemu-xhci,id=xhci", "-device", "usb-kbd,bus=xhci.0", *(["-device", "usb-mouse,bus=xhci.0", "-qmp", f"unix:{QMP},server,nowait"] if mouse else []),
                             "-netdev", "user,id=n0", "-device", "virtio-net-pci,netdev=n0",
                             "-serial", f"file:{SER}", "-display", "none", "-no-reboot", "-monitor", f"unix:{MON},server,nowait"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def prepare(work, argv, config=""):
    """argv: the agnos tree, its kernel, then thoth, hoosh, daimon and agnsh built for it. `config` is added to thoth's own."""
    global WORK, SEED, SER, MON, QMP, PORT, CODE, VARS, AGNOS
    AGNOS, kernel, thoth, hoosh, daimon, agnsh = argv
    WORK = work
    SEED, SER, MON, QMP = WORK + "/seed", WORK + "/serial.log", WORK + "/mon.sock", WORK + "/qmp.sock"
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(SEED + "/bin")
    os.makedirs(SEED + "/d")
    PORT = free_port()
    put("/etc/hoosh.cyml", f'[server]\nbind = "127.0.0.1"\nport = 8088\nstrategy = "priority"\nhealth_check_interval_secs = 0\n\n'
        f'[[providers]]\ntype = "OpenAi"\nbase_url = "http://10.0.2.2:{PORT}"\napi_key = "smoke"\npriority = 1\nmodels = ["stub-model", "stub-other"]\ncatalog = "static"\n')
    put("/.thoth/config.cyml", '[hoosh]\nurl = "http://127.0.0.1:8088"\nmodel = "stub-model"\nstream = true\ntimeout_ms = 15000\n\n'
        '[daimon]\nurl = "http://127.0.0.1:8090"\n' + config)
    put("/log/hoosh", "")
    put("/log/daimon", "")
    for src, dst in ((agnsh, "agnsh0"), (thoth, "thoth"), (hoosh, "hoosh"), (daimon, "daimon")):
        shutil.copy(src, f"{SEED}/bin/{dst}")
    for name in ("puka", "aethersafha"):                             # the desktop, when the runner built it
        if DESKTOP.get(name): shutil.copy(DESKTOP[name], f"{SEED}/bin/{name}")
    r = subprocess.run(["cyrius", "build", "--agnos", "tuihost.cyr", SEED + "/bin/agnsh"], cwd=REPO + "/tests/agnos", capture_output=True)
    if r.returncode != 0:
        sys.exit("the launcher did not build: " + r.stderr.decode(errors="replace")[-400:])
    init = f'''set -u; ROOT="{AGNOS}"; . "$ROOT/scripts/smoke/lib/qemu-dwell.sh"; . "$ROOT/scripts/smoke/lib/ring3-seed.sh"
ring3_seed_init || exit 3
ring3_seed_image "{WORK}/T.img" "{kernel}" "{SEED}" "THOTH-TUI" || exit 3
echo "$R3_OVMF_CODE"; echo "$R3_OVMF_VARS"'''
    r = subprocess.run(["bash", "-c", init], capture_output=True, text=True, env={**os.environ, "SIBLINGS_ROOT": os.path.dirname(os.path.abspath(AGNOS))})
    if r.returncode != 0:
        sys.exit("the image did not build: " + (r.stdout + r.stderr)[-400:])
    CODE, VARS = r.stdout.strip().splitlines()[-2:]


def provider():
    return open(WORK + "/provider.log").read()


def run(steps, mouse=False):
    """Boot, hand `steps` the Guest, and leave: 0 when every step passed, 1 otherwise, 2 when the kernel never started."""
    stub = subprocess.Popen(["python3", "-I", "-u", HERE + "/stubhoosh.py", str(PORT)], stdout=open(WORK + "/provider.log", "w"), stderr=subprocess.STDOUT)
    qemu = None
    rc = 1
    try:
        up = False
        for attempt in range(TRIES):
            qemu = boot(mouse)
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
        if up:
            steps(Guest(qemu))
            rc = 0 if failed == 0 else 1
        else:
            say("the kernel never reached the launcher: nothing was run")
            rc = 2
    finally:
        if qemu is not None:
            qemu.terminate()
            try:
                qemu.wait(timeout=5)
            except subprocess.TimeoutExpired:
                qemu.kill()
        stub.terminate()
        open(WORK + "/report.txt", "w").write("\n".join(report) + "\n")
    return rc
