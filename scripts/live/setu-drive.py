#!/usr/bin/env python3
"""setu-drive — thoth's window over setu, on Linux, against a compositor this script plays (0.63.0, F8).

  setu-drive.py [--keep] [THOTH] [CHECK...]     THOTH defaults to build/thoth; no CHECK runs them all, as many at once as there are cores

The real binary runs `thoth gui` with $SETU_SOCKET naming this script's socket and stubhoosh.py for a gateway. The script answers
the handshake, reads each frame out of the shared buffer the client names, finds text in it by its glyphs, and sends what a desktop
sends: keys as HID usages, the pointer, sizes, focus, a close. The real compositor's turn is scripts/live/agnos-gui.py, on AGNOS.
  keys      every printable key, Shift, a held key's repeats, the F keys, a Ctrl whose release was lost, a focus change
  turn      a turn typed and answered, what it cost, a line queued through it, Esc; a wheel notch and a click
  ask       the authorization card: a held Enter does not answer it, a frame that could not be sent is sent again
  size      a new size at rest, in a turn, under the card, and one no buffer can hold
  drag      an edge dragged on a desktop that reads once a frame, as aethersafha does: at rest, in a turn, under the card, and on a slow one
  bad       records no compositor should send
  close     the compositor's close, in a turn too, and no buffer left behind
  death     a compositor that goes away, at rest and in a turn
  leave     /quit's last frame
  int term hup   Ctrl+C in the terminal at rest, a kill in a turn, sent twice as `timeout` does, a terminal that closes under the card; a command starts
            with no signal blocked
  twice     the second Ctrl+C
  stuck     a kill while the session_end hook hangs
  hung      a desktop that stops reading, and a signal then
  walk      the child that walks a large repository, and a SIGKILL then
  idle      what an idle window costs
  start queued quit stop gateway   the session_start hook: its report whole in the first window's size, a line and a /quit entered while it runs, Esc, a gateway
            it starts
  slow      a gateway that is slow to answer: the greeting asks, and then says so
  warned    what the start warns of, in the first window's size with such a hook, while it runs and after it, and in a smaller one
  focus     the owl's eye: it beats with the focus, under a pointer that moves too, and without the focus nothing is drawn
A lab per check is made under /var/tmp/thoth-setu-drive.XXXXXXXX, or in the directory $THOTH_SETU_LAB names. The first goes when every check passed, unless
--keep is given; one that stays, with its PNGs, is named at the end, and goes with the next run.
A check that needs the hook to run waits in it for a file (`lab.py`'s hold), and one that needs a frame waits for that frame: a busy machine makes them slow, not false.
What is timed on purpose has room for that, or is held to what the same machine does beside it.
"""
import concurrent.futures
import glob
import itertools
import os
import random
import re
import select
import signal
import socket
import struct
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import glyphs                                                                              # noqa: E402
import lab as labs                                                                         # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
KEEP = "--keep" in sys.argv[1:]
ARGS = [a for a in sys.argv[1:] if a != "--keep"]
THOTH = os.path.abspath(ARGS[0]) if ARGS else os.path.join(REPO, "build", "thoth")
ROOT = ARGS[3] if ARGS[1:2] == ["-"] else ""                 # the run's lab: main() makes it, and hands it to the process of each check
SID = 7
CREATE, CREATED, CONFIGURE, ATTACH, COMMIT, CLOSE, KEY, MOVE, BTN, FOCUS, SCROLL = 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12
HID = {c: 4 + i for i, c in enumerate("abcdefghijklmnopqrstuvwxyz")}
HID.update({c: 0x1E + i for i, c in enumerate("1234567890")})
HID.update({"\n": 0x28, " ": 0x2C, "-": 0x2D, "=": 0x2E, "[": 0x2F, "]": 0x30, "\\": 0x31, ";": 0x33, "'": 0x34, "`": 0x35, ",": 0x36, ".": 0x37, "/": 0x38})
SHIFTED = dict(zip("!@#$%^&*()_+{}|:\"~<>?", "1234567890-=[]\\;'`,./"))
ESC, BKSP, TAB, F2, F3, F4, F5, F6, HOME, PGUP, END, PGDN, UP, CTRL, SHIFT = 0x29, 0x2A, 0x2B, 0x3B, 0x3C, 0x3D, 0x3E, 0x3F, 0x4A, 0x4B, 0x4D, 0x4E, 0x52, 0xE0, 0xE1
lock = threading.Lock()
failed = []


def soon(ok, secs=10):
    """Wait until `ok()`, and say whether it came to that."""
    end = time.time() + secs
    while not ok():
        if time.time() > end: return False
        time.sleep(0.01)
    return True


def sigs(status):
    """The signals blocked, by a /proc status file. One read as its thread ends has no threads left and names none: that thread is gone."""
    s = open(status).read()
    if "\nThreads:\t0\n" in s: raise ProcessLookupError(status)
    return int(s.split("SigBlk:")[1].split()[0], 16)


class Lab:
    """One window: its compositor, its gateway, its home and project."""

    def __init__(self, name, config="", fill=None, gate="there"):
        """`gate`: the gateway is `there`, is `slow` and answers when go() says so, or is the `hook`'s to start."""
        self.name, self.dir, self.out = name, os.path.join(ROOT, name), []
        os.makedirs(self.dir + "/home/.thoth")
        os.makedirs(self.dir + "/proj")
        open(self.dir + "/proj/README.md", "w").write("# demo\n")
        subprocess.run(["git", "init", "-q", self.dir + "/proj"], check=True)
        if fill: fill(self.dir + "/proj")
        port = labs.slow_gateway(self.dir + "/proj/go")[0] if gate == "slow" else labs.free_port()
        self.gw_log = open(self.dir + "/gateway.log", "w+")
        self.gw = subprocess.Popen([sys.executable, "-I", "-u", HERE + "/stubhoosh.py", str(port)] if gate == "there" else ["true"], stdout=self.gw_log, stderr=subprocess.STDOUT)
        open(self.dir + "/home/.thoth/config.cyml", "w").write(
            '[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\nstream = true\n%s' % (port, config))
        if gate == "there": soon(lambda: "stubhoosh: " in open(self.dir + "/gateway.log").read(), 20)
        self.srv = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        self.srv.bind(self.dir + "/s")
        self.srv.listen(1)
        self.srv.settimeout(20)
        self.err = open(self.dir + "/stderr", "w+")
        self.p = subprocess.Popen([THOTH, "gui"], cwd=self.dir + "/proj", stdin=subprocess.DEVNULL, stdout=self.err, stderr=self.err,
                                  env={"HOME": self.dir + "/home", "PATH": os.environ["PATH"], "SETU_SOCKET": self.dir + "/s"})
        self.c = self.srv.accept()[0]
        self.frames, self.raw, self.buf, self.flags, self.eof, self.odd, self.shape = 0, None, 0, None, False, [], None
        self.cv = threading.Condition()
        self.deaf = False                                   # a desktop that hangs: it reads nothing while this is set
        self.bare = set()                                   # threads of thoth's a signal could end it through
        threading.Thread(target=self._threads, daemon=True).start()
        self.kept = None                                    # a list while every frame is to be kept
        self.first = None                                   # the first frame's first pixel
        self.beat = 0                                       # seconds between looks at the socket: a desktop that reads once per frame
        self.desk, self.asks = None, []                     # the least and the most seconds a frame of the desktop takes, and the sizes its next one asks for
        self.due, self.shown, self.early, self.gone, self.sizes = None, None, 0, 0, 0
        self.empty = time.time()                            # when nothing waited to be read: what is read next was sent after it
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        while not self.eof:
            if self.deaf: time.sleep(0.02)
            elif self.desk: self._frame()
            elif self._waits(0.05) or self.beat:
                if self.beat and not self._waits(0): time.sleep(self.beat)
                self._take()
                if self.due: self._show()

    def _waits(self, secs):
        t = time.time()
        if select.select([self.c], [], [], secs)[0]: return True
        self.empty = t
        return False

    def _in_time(self):
        """Whether this desktop looked as often as thoth counts on: a buffer is there for GSU_SIZE_MS (src/gui/gsetu.cyr) after its frame was sent. On a busy
        machine this process may come later than that, and what it misses then is no fault of thoth's."""
        return time.time() - self.empty < 0.2

    def _threads(self):
        """Every thread but the first is made with the three signals blocked, or one delivered to it ends the window on the spot. Looked at as they come and go."""
        d = "/proc/%d/task/" % self.p.pid
        while self.p.poll() is None:
            try:
                for t in os.listdir(d):
                    if int(t) != self.p.pid and not sigs("%s%s/status" % (d, t)) & 0x4003 == 0x4003: self.bare.add(t)
            except OSError:
                pass
            time.sleep(0.001)

    def _take(self):
        """One record. A COMMIT leaves in `due` the shape and the buffer it names."""
        try:
            r = self.c.recv(256)
        except OSError:
            r = b""
        if not r:
            self.eof = True
            return
        w = struct.unpack("<%dq" % (len(r) // 8), r)
        if len(r) != 16 + 8 * w[1]: self.odd.append(w)
        if w[0] == CREATE:
            self.flags = w[4]
            self.send(CREATED, SID)
        elif w[0] == ATTACH:
            self.shape = w[3:]
            self.early += self.due not in (None, self.shown) and self.due[4] != self.shape[4] and self._in_time()        # thoth has removed a buffer nobody has read yet
        elif w[0] == COMMIT: self.due = self.shape
        else: self.odd.append(w)

    def _show(self):
        """The buffer the last COMMIT named, read. One that is gone ends a client of aethersafha's on Linux, unless it is the one that is shown."""
        due, self.due = self.due, None
        fw, fh, stride, fmt, buf = due
        try:
            raw = open("/dev/shm/setu-buf-%d" % buf, "rb").read()
        except OSError:
            self.gone += due != self.shown and self._in_time()
            return
        if len(raw) != fw * fh * 4 or stride != fw * 4 or fmt != 1: self.odd.append((due, len(raw)))
        if self.first is None: self.first = raw[:3]
        self.sizes += self.shown is not None and due[:2] != self.shown[:2]
        self.shown = due
        with self.cv:
            self.frames, self.buf, self.raw = self.frames + 1, buf, (fw, fh, raw)
            if self.kept is not None: self.kept.append(self.raw)
            self.cv.notify_all()

    def _frame(self):
        """One frame as aethersafha makes it (0.63.1): the sizes the pointer drew go out, then the records that wait are taken, 64 at most, and
        only the last COMMIT of them is shown. So a COMMIT waits for a frame, and by then thoth can have sent a newer size, in another buffer."""
        t = time.time()
        while self.asks: self.send(CONFIGURE, SID, *self.asks.pop(0), 0)
        n = 0
        while n < 64 and not self.eof and self._waits(0):
            self._take()
            n += 1
        if self.due: self._show()
        time.sleep(max(0, random.uniform(*self.desk or (0, 0)) - (time.time() - t)))

    def send(self, kind, *args): self.raw_send(struct.pack("<%dq" % (2 + len(args)), kind, len(args), *args))

    def raw_send(self, b):
        try:
            self.c.send(b, socket.MSG_DONTWAIT if self.deaf else 0)        # one that hangs does not wait for a thoth that does, either
        except OSError:
            pass

    def press(self, u): self.send(KEY, SID, u, 1)
    def release(self, u): self.send(KEY, SID, u, 0)

    def tap(self, u):
        self.press(u)
        self.release(u)

    def typ(self, text):
        for ch in text:
            low = SHIFTED.get(ch, ch.lower())
            if low != ch: self.press(SHIFT)
            self.tap(HID[low])
            if low != ch: self.release(SHIFT)

    def look(self):
        with self.cv:
            fw, fh, raw = self.raw
        return glyphs.Frame.bgrx(fw, fh, raw)

    def until(self, ok, timeout=10):
        """Wait for a frame, (w, h, pixels), that is `ok`."""
        end = time.time() + timeout
        n = -1
        while True:
            with self.cv:
                if self.frames == n: self.cv.wait(0.1)
                fresh, n, raw = self.frames != n, self.frames, self.raw
            if fresh and raw and ok(raw): return True
            if time.time() > end: return False

    def sees(self, *texts, timeout=10, absent=False):
        """Wait for a frame that shows every text (or, absent, none of them)."""
        def ok(raw):
            f = glyphs.Frame.bgrx(*raw)
            return all((f.find(t) is None) == absent for t in texts)
        return self.until(ok, timeout)

    def still(self, secs=0.5, timeout=10):
        """Wait until the window has looked the same for `secs`, but for its eye."""
        end = time.time() + timeout
        last, since = but_eye(self.raw), time.time()
        while time.time() - since < secs:
            if time.time() > end: return False
            time.sleep(0.02)
            now = but_eye(self.raw)
            if now != last: last, since = now, time.time()
        return True

    def size(self, w, h, timeout=10): return soon(lambda: self.raw[:2] == (w, h), timeout)

    def go(self):
        """What waits in lab.py's hold, or the slow gateway, goes on."""
        open(self.dir + "/proj/go", "w").write("\n")

    def buffers(self): return [f for f in os.listdir("/dev/shm") if re.fullmatch("setu-buf-%d[0-9]{5}" % self.p.pid, f)]

    def shot(self, name): self.look().png("%s/%s.png" % (self.dir, name))
    def posts(self): return open(self.dir + "/gateway.log").read().count("POST /v1/chat")

    def exit(self, timeout=10):
        try:
            return self.p.wait(timeout)
        except subprocess.TimeoutExpired:
            return None

    def step(self, name, ok, why=""):
        with lock:
            self.out.append(("  ok   " if ok else "  FAIL ") + name + ("" if ok or why == "" else "  -- %s" % (why,)))
            if not ok:
                failed.append(self.name + ": " + name)
                try:
                    self.shot("fail-%d" % len(failed))
                except Exception:                                                          # noqa: BLE001
                    pass
        return ok

    def end(self):
        self.step("every record the window sent is whole, and every frame fills its buffer", not self.odd, self.odd[:3])
        self.step("...which was there to be read", not self.gone, self.gone)
        self.step("no thread of thoth's could be ended by a signal", not self.bare, self.bare)
        for p in (self.p, self.gw):
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(5)
                except subprocess.TimeoutExpired:
                    p.kill()
        for f in self.buffers(): (os.rmdir if os.path.isdir("/dev/shm/" + f) else os.unlink)("/dev/shm/" + f)


def but_eye(frame):
    """The frame's pixels, without the column the eye is in."""
    w, h, raw = frame
    b = bytearray(raw)
    for y in range(h): b[(y * w + 30) * 4:(y * w + 38) * 4] = bytes(32)
    return b


def whole(lab, when):
    """The idle beat redraws the eye alone. What stands must be what a whole redraw gives, but for the eye."""
    lab.still()
    a = but_eye(lab.raw)
    lab.typ("x")
    lab.until(lambda f: but_eye(f) != a)
    lab.still()
    b, lab.kept = but_eye(lab.raw), []
    lab.tap(BKSP)
    lab.until(lambda f: but_eye(f) != b)
    kept, lab.kept = lab.kept, None
    c = next((f for f in map(but_eye, kept) if f != b), b)           # the first frame without the x: a whole redraw
    lab.step("a redraw changes nothing but the eye, " + when, a == c and b != c, (len(kept), a == b, b == c))


def ready(lab):
    """The first frames: 960x540 of the background, then the greeting and the composer's hint. Nothing else runs without them."""
    if not lab.sees("F2: files", "Enter: send", timeout=20): raise RuntimeError("the window never came up")
    return True


def keys(lab):
    lab.step("the window comes up, 960 x 540, and asks for key releases too", ready(lab) and lab.raw[:2] == (960, 540) and lab.flags == 1, (lab.raw[:2], lab.flags))
    lab.step("the window opens on its own ground, not on black", lab.first != b"\0\0\0", lab.first)
    lab.shot("01-first")
    for text in ("the quick brown fox jumps over lazy dogs", "THE QUICK BROWN FOX JUMPS OVER LAZY DOGS", "1234567890-=[]\\;'`,./", "!@#$%^&*()_+{}|:\"~<>?"):
        lab.typ(text)
        lab.step("typed: " + text, lab.sees(text))
        lab.press(BKSP)
        gone = lab.sees("ype a message", timeout=15)                # the caret stands on the first letter
        lab.release(BKSP)
        lab.step("...and a held Backspace takes it all back", gone)
    lab.press(HID["x"])
    time.sleep(0.25)                                                 # of the 0.6 that a key waits before it repeats
    lab.release(HID["x"])
    time.sleep(0.8)
    f = lab.look()
    row = glyphs.Frame(f.w, 80, f.px[(f.h - 80) * f.w:])             # the input row, where no other x is
    lab.step("a key held for less than the delay types once", row.find("x") is not None and row.find("xx") is None)
    lab.tap(BKSP)
    lab.press(CTRL)
    lab.typ("still here")
    lab.step("a Ctrl whose release was lost does not swallow what is typed", lab.sees("still here"))
    lab.press(SHIFT)
    lab.send(FOCUS, SID, 0)
    lab.send(FOCUS, SID, 1)
    lab.typ(" lower")
    lab.step("a Shift let go in another window is not held in this one", lab.sees("still here lower"))
    lab.press(HID["z"])
    time.sleep(1)                                                    # ten of them, and in the four seconds a full row takes to look still, a hundred
    lab.send(FOCUS, SID, 0)
    quiet, f = lab.still(0.6), lab.look()
    lab.step("a key held when the focus leaves stops repeating", quiet and f.find("lowerzzzz") is not None and f.find("z" * 40) is None, quiet)
    lab.press(BKSP)
    lab.sees("ype a message", timeout=15)
    lab.release(BKSP)
    lab.step("F2 hides the files pane", lab.sees("README.md") and (lab.tap(F2) or lab.sees("README.md", absent=True)))
    lab.tap(F2)
    lab.step("...and shows it", lab.sees("README.md"))
    lab.tap(F3)
    lab.step("F3 shows the conversations", lab.sees("conversations") or lab.sees("CONVERSATIONS", timeout=1))
    lab.shot("02-conversations")
    lab.tap(F3)
    lab.step("F4 hides the status strip", lab.sees("stub-model") and (lab.tap(F4) or lab.sees("ctx", absent=True)))
    lab.tap(F4)
    ground = lambda f: f[2][(500 * f[0] + 700) * 4:][:3]             # noqa: E731
    bg = ground(lab.raw)
    lab.tap(F6)
    lab.step("F6 changes the theme", lab.until(lambda f: ground(f) != bg))


def turn(lab):
    ready(lab)
    lab.typ("think: rivers\n")
    lab.step("a turn is asked and answered", lab.sees("answer about rivers"))
    lab.step("the fold names the key that works here", lab.sees("thinking (F5 to collapse)"))
    lab.tap(F5)
    lab.step("...and F5 folds it", lab.sees("thinking (F5 to expand)"))
    whole_cost = lab.sees("$0.15") and lab.look().find("$0.15+") is None
    lab.typ("uncounted\n")
    lab.step("a cost that lacks a reply is marked on the strip", whole_cost and lab.sees("$0.15+"))
    lab.typ("slow:\n")
    lab.step("a turn under way says how to stop it, by a key this desktop lets through", lab.sees("Esc: stop") and lab.look().find("Ctrl+C") is None)
    lab.typ("hello after")
    lab.step("...and the composer takes a line through it", lab.sees("hello after"))
    lab.tap(HID["\n"])
    lab.step("...which is queued", lab.sees("queued") or lab.sees("Up: take", timeout=1))
    lab.tap(ESC)
    lab.step("Esc stops it and gives the line back", lab.sees("hello after") and lab.sees("Esc: stop", absent=True))
    lab.shot("03-stopped")
    lab.press(BKSP)
    lab.sees("ype a message", timeout=15)
    lab.release(BKSP)
    lab.typ("big:6000\n")
    lab.sees("END-OF-REPLY")
    lab.sees("Esc: stop", absent=True)
    lab.still()
    row = lambda f, y: f[2][(y * 960 + 300) * 4:(y * 960 + 900) * 4]                       # noqa: E731
    before, up = lab.raw, []

    def moved(f):
        up[:] = [d for d in range(-200, 201, 1) if d and all(row(f, 200 + y + d) == row(before, 200 + y) for y in range(0, 60, 7))]
        return up[:1] == [60]
    lab.send(MOVE, SID, 600, 200)
    lab.send(SCROLL, SID, 1)
    lab.step("one notch up moves the feed down three lines", lab.until(moved), up[:3])
    lab.send(SCROLL, SID, -1)
    lab.step("...and one notch down brings it back", lab.until(lambda f: all(row(f, y) == row(before, y) for y in range(200, 260))))
    at = lab.look().find("README.md")
    lab.send(MOVE, SID, at[0] + 8, at[1] + 8)
    for _ in range(2):
        lab.still()                                                  # a click on a frame that is not up yet is dropped
        lab.send(BTN, SID, 1, 1)
        lab.send(BTN, SID, 1, 0)
    lab.step("a file clicked twice is mentioned", lab.sees("@README.md"))


def ask(lab):
    ready(lab)
    lab.typ("run: touch made")
    lab.press(HID["\n"])
    lab.step("a command asks first", lab.sees("needs your authorization"))
    lab.shot("04-card")
    for _ in range(6):
        lab.press(HID["\n"])
        time.sleep(0.1)
    time.sleep(1.0)
    lab.step("the Enter still held does not answer", lab.look().find("needs your authorization") is not None and not os.path.exists(lab.dir + "/proj/made"))
    lab.release(HID["\n"])
    lab.tap(UP)
    time.sleep(0.3)
    lab.typ("y")
    lab.tap(HID["\n"])
    lab.step("yes, typed and entered, runs it", lab.sees("done") and os.path.exists(lab.dir + "/proj/made"))
    lab.typ("run: touch second")
    lab.sees("touch second")
    lab.still()
    # From here every write to the shared buffer fails, and no new one can be made: a directory stands at each next name.
    base = lab.buf
    os.unlink("/dev/shm/setu-buf-%d" % base)
    traps = ["/dev/shm/setu-buf-%d" % (base + i) for i in range(1, 400)]
    for t in traps: os.mkdir(t)
    time.sleep(0.3)                                         # one that was sent before that is read
    n = lab.frames
    lab.tap(HID["\n"])
    time.sleep(1.5)
    held = lab.frames == n
    for t in traps:
        try:
            os.rmdir(t)
        except OSError:
            pass
    lab.step("a card whose frame could not be sent is sent when it can be", held and lab.sees("needs your authorization", "touch second"), (held, lab.frames - n))
    lab.tap(ESC)
    lab.step("Esc says no", lab.sees("needs your authorization", absent=True) and not os.path.exists(lab.dir + "/proj/second"))
    whole(lab, "after a card")


def size(lab):
    ready(lab)
    lab.send(CONFIGURE, SID, 1280, 800, 0)
    lab.step("a new size is taken, and laid out", lab.size(1280, 800) and lab.sees("F2: files"))
    lab.step("...the input row is at the bottom of it", lab.look().find("F2: files")[1] > 700, lab.look().find("F2: files"))
    lab.shot("05-large")
    lab.send(CONFIGURE, SID, 400, 300, 0)
    lab.step("a smaller one too", lab.size(400, 300))
    lab.send(CONFIGURE, SID, 1280, 800, 0)
    lab.size(1280, 800)
    lab.typ("slow:\n")
    lab.sees("Esc: stop")
    lab.send(CONFIGURE, SID, 1000, 700, 0)
    lab.step("in a turn", lab.size(1000, 700) and lab.sees("Esc: stop"))
    lab.tap(ESC)
    lab.sees("Esc: stop", absent=True)
    lab.typ("run: echo one && echo two && echo three\n")
    lab.sees("needs your authorization")
    lab.send(CONFIGURE, SID, 700, 420, 0)
    lab.step("under the card, whose question is laid out again", lab.size(700, 420) and lab.sees("needs your authorization"))
    lab.tap(ESC)
    lab.sees("needs your authorization", absent=True)
    lab.send(CONFIGURE, SID, 16384, 16384, 0)
    end = time.time() + 20
    while lab.raw[0] < 2000 and time.time() < end: time.sleep(0.05)
    w, h = lab.raw[:2]
    lab.step("a size past 32 MiB is met with the largest of its shape", w == h and 2890 <= w <= 2896, (w, h))
    lab.send(CONFIGURE, SID, 960, 540, 0)
    lab.step("...and the window comes back from it", lab.size(960, 540, 15))
    rss = lambda: int(open("/proc/%d/statm" % lab.p.pid).read().split()[1]) * 4             # noqa: E731
    time.sleep(0.5)
    a = rss()
    for i in range(150):
        lab.send(CONFIGURE, SID, 700 + i * 4, 500 + i, 0)
        time.sleep(0.01)
    lab.size(700 + 149 * 4, 649)
    lab.step("an edge dragged through 150 sizes leaves no pile of buffers", rss() - a < 4096, "%d KiB" % (rss() - a))
    lab.step("...and one shared one", soon(lambda: len(lab.buffers()) == 1), lab.buffers())
    whole(lab, "after the sizes")


def pull(lab, times, w=1000, h=700):
    """An ordinary drag of the corner: 400 px out in 0.8 s, let go, and back. Returns the size it ends at."""
    for k in range(times):
        for i in range(100):
            j = i if k % 2 == 0 else 99 - i
            lab.asks.append((w + 4 * j, h + 2 * j))
            time.sleep(0.008)
        time.sleep(0.3)
    return w + 4 * j, h + 2 * j


def drag(lab):
    ready(lab)
    lab.desk = 0.002, 0.009                                 # what aethersafha took on Linux
    time.sleep(0.5)

    def asked(w, h):                                        # seconds from the ask to a frame of that size
        t = time.time()
        lab.asks.append((w, h))
        return time.time() - t if lab.size(w, h) else 9
    first, back, rest = asked(1600, 900), 9, 9
    for _ in range(5):                                      # the best of five: a busy machine makes some slow, and a wait that is there makes all
        back = min(back, asked(960, 540))
        time.sleep(1)
        rest = min(rest, asked(1600, 900))
        if back < 0.6 and rest < 0.19: break
    lab.step("the first size is taken at once", first < max(0.19, 3 * rest), "%.2f s" % first)
    lab.step("...and one right behind it, with nothing after it, soon", back < 0.6, "%.2f s" % back)
    lab.step("...and one after a rest at once", rest < 0.19, "%.2f s" % rest)

    def dragged(when, times):
        n, e, g = lab.sizes, lab.early, lab.gone
        at = pull(lab, times)
        lab.step("a dragged edge " + when + ": no size's buffer is removed before the desktop has read it", lab.early == e and lab.gone == g,
                 "%d were, %d of them as it looked, of %d sizes" % (lab.early - e, lab.gone - g, lab.sizes - n))
        lab.step("...the picture follows it", lab.sizes - n >= 2 * times, "%d sizes in %d drags" % (lab.sizes - n, times))      # four or five a drag, and one if it only came to its end
        lab.step("...to where it was let go", lab.size(*at), (lab.raw[:2], at))
    dragged("at rest", 4)
    lab.typ("slow:\n")
    lab.sees("Esc: stop")
    dragged("in a turn", 4)
    lab.step("...which goes on", lab.sees("Esc: stop"))
    lab.tap(ESC)
    lab.sees("Esc: stop", absent=True)
    lab.typ("run: echo one\n")
    lab.sees("needs your authorization")
    dragged("under the card", 4)
    lab.step("...which still asks", lab.sees("needs your authorization"))
    lab.tap(ESC)
    lab.sees("needs your authorization", absent=True)
    lab.desk = 0.06, 0.16                                   # the slowest frame that was measured is 0.17, on AGNOS
    dragged("on a slow desktop", 6)
    lab.desk = None
    whole(lab, "after the drags")


def bad(lab):
    ready(lab)
    big = (1 << 63) - 1
    for args in ((0, 0, 0), (-5, 40, 0), (40, -5, 0), (16385, 40, 0), (big, big, 0), (-big, 1, 0)): lab.send(CONFIGURE, SID, *args)
    lab.send(CONFIGURE, 99, 300, 300, 0)
    for u in (-1, 0, 1, 3, 0xE8, 255, 256, 4096, big, -big): lab.press(u)
    for s in (2, -1, big): lab.send(KEY, SID, HID["q"], s)
    lab.send(KEY, 99, HID["w"], 1)
    lab.send(MOVE, SID, big, -big)
    lab.send(MOVE, SID, -big, big)
    for b in (0, -1, 4, 5, big): lab.send(BTN, SID, b, 1)
    for d in (0, big, -big): lab.send(SCROLL, SID, d)
    lab.send(MOVE, 99, 5, 5)
    lab.send(CREATED, 12)
    lab.send(ATTACH, SID, 10, 10, 40, 1, 1)
    lab.send(COMMIT, SID)
    lab.raw_send(b"\x08")
    lab.raw_send(struct.pack("<2q", KEY, 900))
    lab.raw_send(struct.pack("<2q", 77, 0))
    lab.raw_send(struct.pack("<3q", KEY, 3, SID))
    lab.raw_send(os.urandom(64))
    time.sleep(0.5)
    alive = lab.p.poll() is None
    lab.step("none of it ends the window or moves its size", alive and lab.raw[:2] == (960, 540), (lab.p.poll(), lab.raw[:2]))
    lab.typ("fine")
    lab.step("...and the next keys are read", lab.sees("fine"))


def close(lab):
    ready(lab)
    lab.typ("slow:\n")
    lab.sees("Esc: stop")
    t = time.time()
    lab.send(CLOSE, SID)
    lab.step("the desktop's close ends a turn and the window", lab.exit() == 0, (lab.p.poll(), time.time() - t))              # exit() waits 10 s, and the turn takes 30
    lab.step("...with the session_end hook run", os.path.exists(lab.dir + "/proj/ended"))
    lab.step("...and no shared buffer left", not os.path.exists("/dev/shm/setu-buf-%d" % lab.buf))


def death(lab):
    ready(lab)
    lab.typ("slow:\n")
    lab.sees("Esc: stop")
    lab.c.shutdown(socket.SHUT_RDWR)
    lab.c.close()
    lab.step("a compositor that dies in a turn ends the window in order", lab.exit() == 0 and os.path.exists(lab.dir + "/proj/ended"), lab.p.poll())
    lab.step("...and no shared buffer left", not os.path.exists("/dev/shm/setu-buf-%d" % lab.buf))


def told(sig, before, after=lambda lab: None):
    """A signal, as whoever started the window sends it."""
    def check(lab):
        ready(lab)
        lab.typ("hello\n")
        lab.sees("hello from stub")
        before(lab)
        t = time.time()
        lab.p.send_signal(sig)
        after(lab)
        lab.step("%s closes the window, in order" % sig.name, lab.exit() == 128 + sig, (lab.p.poll(), time.time() - t))
        lab.step("...with the frame that says so", lab.look().find("thoth has ended") is not None and lab.look().find("hello from stub") is not None)
        lab.step("...the session_end hook run and the session saved", os.path.exists(lab.dir + "/proj/ended") and b"hello from stub" in open(lab.dir + "/proj/saved", "rb").read())
        lab.step("...and no shared buffer left", not os.path.exists("/dev/shm/setu-buf-%d" % lab.buf))
        lab.step("...and nothing run that was only asked for", not os.path.exists(lab.dir + "/proj/made"))
    return check


def in_a_turn(lab):
    lab.typ("slow:\n")
    lab.sees("Esc: stop")


def under_a_card(lab):
    lab.typ("run: grep -E 'Sig(Blk|Ign)' /proc/self/status > masks\n")
    lab.sees("needs your authorization")
    lab.typ("y\n")
    lab.sees("needs your authorization", absent=True)
    lab.sees("done")
    held = open(lab.dir + "/proj/masks").read().split()[1::2]
    lab.step("a command starts with none of them blocked or ignored", len(held) == 2 and not any(int(h, 16) & 0x4003 for h in held), held)
    lab.typ("run: touch made\n")
    lab.sees("needs your authorization", "touch made")


def shell_ends_later(lab):
    """A yes typed behind the signal; and the second SIGHUP of a terminal that closes, from the end of a shell that took its time."""
    time.sleep(0.05)
    lab.typ("y\n")
    time.sleep(0.3)
    if lab.p.poll() is None: lab.p.send_signal(signal.SIGHUP)


def as_timeout_does(lab):
    """A second SIGTERM on the heels of the first: it must not cut the session_end hook off."""
    time.sleep(0.05)
    if lab.p.poll() is None: lab.p.send_signal(signal.SIGTERM)


def twice(lab):
    ready(lab)
    lab.deaf = True                                         # so that thoth waits, as long as it does, for its last frame to be read
    time.sleep(0.1)
    lab.p.send_signal(signal.SIGINT)
    time.sleep(0.5)
    lab.step("Ctrl+C waits a moment for the desktop to read the last frame", lab.p.poll() is None, lab.p.poll())
    lab.p.send_signal(signal.SIGINT)
    lab.step("...and a second one does not", lab.exit() == -signal.SIGINT, lab.p.poll())                    # one that did would leave with 130
    for f in lab.buffers(): os.unlink("/dev/shm/" + f)      # ended at once, it leaves its buffer
    lab.deaf = False


def stuck(lab):
    ready(lab)
    lab.typ("/quit\n")
    begun = soon(lambda: os.path.exists(lab.dir + "/proj/ending"))
    lab.step("a session_end hook that hangs holds thoth", lab.p.poll() is None and begun)
    t = time.time()
    lab.p.send_signal(signal.SIGTERM)
    lab.step("...and a kill ends it at once", lab.exit() == -signal.SIGTERM, (lab.p.poll(), time.time() - t))


def hung(lab):
    ready(lab)
    lab.deaf = True
    t = time.time()
    while time.time() - t < 15:                             # until its socket is full: each key is a frame, and the eye's beat are more
        lab.typ("x")
        time.sleep(0.02)
    lab.step("a desktop that reads nothing does not end the window", lab.p.poll() is None, lab.p.poll())
    t = time.time()
    lab.p.send_signal(signal.SIGINT)
    lab.step("...and Ctrl+C still does", lab.exit() == 128 + signal.SIGINT, (lab.p.poll(), time.time() - t))
    lab.step("...with its hook run", os.path.exists(lab.dir + "/proj/ended"))
    lab.deaf = False


def big(proj):
    """A repository whose walk takes a second or more: the bytes of every tracked file are inflated, and compared."""
    block = bytes(range(256)) * 4096
    for i in range(400): open("%s/f%03d" % (proj, i), "wb").write(b"%d" % i + block)
    git = ["git", "-C", proj, "-c", "core.compression=1", "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    subprocess.run(git + ["add", "."], check=True)
    subprocess.run(git + ["commit", "-qm", "big"], check=True)


def walk(lab):
    kids = []
    t = time.time()
    while not kids and time.time() - t < 10:
        kids = [k for f in glob.glob("/proc/%d/task/*/children" % lab.p.pid) for k in open(f).read().split()]
    if not lab.step("the repository is walked by a child", kids): return
    time.sleep(0.05)
    lab.step("...which blocks no signal", sigs("/proc/%s/status" % kids[0]) & 0x4003 == 0)
    lab.p.kill()                                            # a SIGTERM leaves thoth a second for its last frame, and by then the walk is over
    lab.exit()

    def gone():
        try:
            return open("/proc/%s/stat" % kids[0]).read().rsplit(")", 1)[1].split()[0] == "Z"
        except OSError:
            return True
    lab.step("...and does not walk on when thoth has been killed", soon(gone, 0.5))


def leave(lab):
    ready(lab)
    lab.typ("hello\n")
    lab.sees("hello from stub")
    lab.send(CONFIGURE, SID, 860, 520, 0)                   # and the size below is asked for before the desktop has surely read this one
    lab.size(860, 520)
    lab.beat = 0.4                                          # aethersafha took 0.17 s a frame in QEMU, and thoth was gone before it looked
    lab.typ("/quit")
    lab.send(CONFIGURE, SID, 800, 500, 0)                   # a new size and the Enter, read in one look: no frame is drawn between them
    lab.press(HID["\n"])
    time.sleep(0.6)
    lab.send(CONFIGURE, SID, 700, 400, 0)                   # one it is too late for, while thoth waits for its last frame to be read
    ran = lambda: int(open("/proc/%d/schedstat" % lab.p.pid).read().split()[0]) / 1e6       # noqa: E731
    a = ran()
    time.sleep(0.3)
    lab.step("a size asked for after the last frame costs nothing", ran() - a < 100, "%.0f ms on a core" % (ran() - a))
    lab.step("/quit ends it", lab.exit() == 0, lab.p.poll())
    lab.sees("thoth has ended")
    f = lab.look()
    lab.step("the frame left on the desktop says so, under the conversation", f.find("thoth has ended") is not None and f.find("Ctrl+F4 closes") is not None and f.find("hello from stub") is not None)
    lab.step("...at the size asked for a moment before", (f.w, f.h) == (800, 500), (f.w, f.h))
    lab.step("...and does not look like it can be typed into", f.find("Enter: send") is None)
    lab.shot("06-ended")


def start(lab):
    lab.step("the greeting is up while the hook runs, and says so", lab.sees("running the session_start hook", "[hook session_start]"))
    time.sleep(0.3)
    lab.step("...with hoosh not asked before it is over", "GET" not in open(lab.dir + "/gateway.log").read())
    lab.go()
    lab.step("its report is whole under the greeting, the exit code last", lab.sees("READY", "no database", "(continuing)", "type a task below") and lab.raw[:2] == (960, 540))
    lab.shot("01-start")
    lab.send(CONFIGURE, SID, 960, 330, 0)
    lab.step("...and in a window too small for both", lab.size(960, 330) and lab.sees("no database", "(continuing)"))
    lab.shot("02-small")


def warned(lab):
    told = "t-ron policy", "log cannot open", "input history cannot write"
    lab.step("what the start warns of is said while the hook runs", lab.sees("[hook session_start]", *told) and lab.raw[:2] == (960, 540))
    lab.go()
    lab.step("...and over its report", lab.sees("(continuing)", *told))
    lab.shot("01-warned")
    lab.send(CONFIGURE, SID, 960, 330, 0)
    lab.step("...which stays in sight in a window too small for both", lab.size(960, 330) and lab.sees("(continuing)"))
    lab.tap(PGUP)
    lab.step("...with the warnings a page up", lab.sees(*told[:2]))
    lab.shot("02-page-up")


def queued(lab):
    lab.sees("[hook session_start]")
    lab.typ("hello\n")
    lab.step("a line entered while the hook runs is queued", lab.sees("take the queued message back") and lab.posts() == 0)
    lab.go()
    lab.step("...and is sent when it is over, with no other key", lab.sees("hello from stub") and lab.posts() == 1, lab.posts())


def quits(lab):
    lab.sees("[hook session_start]")
    lab.typ("/quit\n")
    lab.step("a /quit entered while the hook runs is queued", lab.sees("take the queued message back") and lab.p.poll() is None, lab.p.poll())
    lab.go()
    lab.step("...and ends the window when it is over, in order", lab.exit() == 0 and os.path.exists(lab.dir + "/proj/ended"), lab.p.poll())


def stop(lab):
    lab.sees("[hook session_start]")
    lab.typ("hello\n")
    lab.sees("take the queued message back")
    hook = "/proc/" + open(lab.dir + "/proj/hook.pid").read().strip()
    lab.tap(ESC)
    soon(lambda: not os.path.exists(hook))
    time.sleep(0.1)                                                  # one more, in the second that a stop allows for it: a look at a frame can take longer
    lab.tap(ESC)
    lab.step("Esc stops the hook, and says so", lab.sees("interrupted", "READY"))
    lab.step("...gives the line back unsent", lab.sees("hello") and lab.look().find("take the queued") is None and lab.posts() == 0)
    lab.step("...and is not the first of the two that close the window", lab.p.poll() is None and lab.look().find("Esc again") is None)


def gateway(lab):
    lab.step("a gateway that the hook starts is found", lab.sees("READY", timeout=20))
    lab.typ("hello\n")
    lab.step("...and answers", lab.sees("hello from stub"))
    os.kill(int(open(lab.dir + "/proj/gw.pid").read()), signal.SIGTERM)


def slow(lab):
    lab.step("the greeting says that a gateway that does not answer yet is being asked", lab.sees("checking hoosh"))
    lab.go()
    lab.step("...and is READY when it has, with no key", lab.sees("READY") and lab.look().find("checking hoosh") is None)


def idle(lab):
    ready(lab)
    whole(lab, "at rest")
    time.sleep(1)
    ran = lambda: int(open("/proc/%d/schedstat" % lab.p.pid).read().split()[0]) / 1e6       # noqa: E731  (ms on a core)
    mem = lambda: int(open("/proc/%d/statm" % lab.p.pid).read().split()[1]) * 4             # noqa: E731
    a, m, n, t = ran(), mem(), lab.frames, time.time()
    time.sleep(12)
    dt, k, cost, grew = time.time() - t, lab.frames - n, ran() - a, mem() - m
    lab.step("an idle window presents only its eye's beat", 4 <= k / dt <= 9.5, "%.1f a second" % (k / dt))        # 8, and a little less on a busy machine
    a, n = ran(), lab.frames
    for _ in range(20):
        lab.typ("x")
        time.sleep(0.06)
        lab.tap(BKSP)
        time.sleep(0.06)
    one, full = cost / max(k, 1), (ran() - a) / max(lab.frames - n, 1)
    lab.step("...for much less than a whole redraw, and no memory", one < full / 2 and cost / dt < 150 and grew < 64, "%.2f ms against %.2f ms, %d KiB" % (one, full, grew))
    lab.out.append("  (%.1f frames a second, %.2f%% of a core; a beat %.2f ms, a whole redraw %.2f ms)" % (k / dt, cost / dt / 10, one, full))


def eye(frame):
    """The owl's eye in a frame: its colour, and the colour of the head beside it, which is what an open eye has."""
    w, h, raw = frame
    ink = lambda x: {raw[(y * w + i) * 4:][:3] for y in range(h - 63, h - 47) for i in range(x, x + 8)} - {raw[((h - 63) * w + 4) * 4:][:3]}      # noqa: E731
    return ink(30), ink(14)


def focus(lab):
    ready(lab)
    time.sleep(1)
    cpu = lambda: int(open("/proc/%d/schedstat" % lab.p.pid).read().split()[0]) / 1e6       # noqa: E731  (ms on a core)
    woke = lambda: int(open("/proc/%d/status" % lab.p.pid).read().split("\nvoluntary_ctxt_switches:")[1].split()[0])          # noqa: E731

    def watch(secs, move=False, first=lambda: None):
        """Frames, CPU ms and wakeups a second, and the frames themselves, from `first` on."""
        lab.kept, a, n, t, i = [], (cpu(), woke()), lab.frames, time.time(), 0
        first()
        while time.time() - t < secs:
            if move: lab.send(MOVE, SID, 300 + i % 300, 200)
            i += 1
            time.sleep(0.01)
        dt, b, k = time.time() - t, (cpu(), woke()), lab.frames - n
        kept, lab.kept = lab.kept, None
        return k / dt, (b[0] - a[0]) / dt, (b[1] - a[1]) / dt, kept

    def question(move, before=lambda: None):
        """Whether a first Esc's question stands two seconds later, and four."""
        lab.tap(ESC)
        t = time.time()
        before()
        then = []
        for at in (2, 4):
            while time.time() - t < at:
                if move: lab.send(MOVE, SID, 300, 200)
                time.sleep(0.01)
            then.append(lab.raw)
        return [glyphs.Frame.bgrx(*f).find("Esc again closes the window") is not None for f in then]
    r = watch(1)[0]
    lab.step("a desktop that says nothing of the focus: the eye beats", 4 <= r <= 10, "%.1f a second" % r)
    lab.send(FOCUS, SID, 1)
    rate, busy, _, kept = watch(4)
    lab.step("with the focus the eye beats", 4 <= rate <= 9.5 and len({frozenset(eye(f)[0]) for f in kept}) >= 6, "%.1f a second" % rate)
    r, _, _, kept = watch(4, move=True)
    lab.step("...while the pointer moves over the window too", 4 <= r <= 9.5 and len({frozenset(eye(f)[0]) for f in kept}) >= 6, "%.1f a second" % r)
    lab.press(HID["x"])
    n = len(watch(0.55)[3])                                 # less than the delay before a held key repeats
    time.sleep(0.1)
    r = watch(1)[0]
    lab.release(HID["x"])
    for _ in range(60): lab.tap(BKSP)
    lab.step("...and while a key is held, whose repeats keep their own time", n >= 3 and r >= 12, "%d frames, then %.1f a second" % (n, r))      # the key's own is one of them
    asks = question(True)
    lab.step("...and a first Esc's question is gone after its three seconds", asks == [True, False], asks)
    shut = lambda f: eye(f)[0] != eye(f)[1]                 # noqa: E731
    lab.until(shut)                                         # so that an open one is one that the focus opened
    lab.kept = []
    lab.send(FOCUS, SID, 0)
    lab.until(lambda f: not shut(f))
    time.sleep(0.5)
    kept, lab.kept = lab.kept, None
    lab.step("the focus goes: the eye opens", len(kept) in (1, 2, 3) and not shut(kept[-1]), (len(kept), kept and eye(kept[-1])))
    r, rest, wakes, _ = watch(6)
    lab.step("...and nothing is drawn after that", r == 0, "%.1f a second" % r)
    lab.step("...for next to nothing", wakes < 6 and rest < busy / 5, "%.1f wakeups a second, %.2f ms against %.2f" % (wakes, rest, busy))
    lab.out.append("  (%.3f%% of a core with the focus, %.3f%% without)" % (busy / 10, rest / 10))
    n = lab.frames
    lab.send(CONFIGURE, SID, 1000, 600, 0)
    lab.step("a new size is still taken, with the eye open", lab.size(1000, 600) and lab.sees("F2: files") and eye(lab.raw)[0] == eye(lab.raw)[1] and lab.frames - n <= 2, lab.frames - n)
    lab.send(FOCUS, SID, 1)
    r = watch(1)[0]
    lab.step("the focus comes back: the eye beats", 4 <= r <= 10, "%.1f a second" % r)
    asks = question(False, lambda: lab.send(FOCUS, SID, 0))
    lab.step("a question asked before the focus went is gone in time too", asks == [True, False], asks)
    lab.step("...and nothing is drawn after it", watch(2)[0] == 0)
    lab.tap(TAB)
    time.sleep(0.2)
    r = watch(1)[0]
    lab.step("a key says the focus is here, when the record that said so was lost", 4 <= r <= 10, "%.1f a second" % r)
    lab.tap(TAB)
    lab.typ("slow:\n")
    lab.sees("Esc: stop")
    r, _, _, kept = watch(1.5)
    lab.step("a line that runs has the eye open", len(kept) > 1 and all(eye(f)[0] == eye(f)[1] for f in kept), len(kept))
    lab.send(FOCUS, SID, 0)
    r = watch(3)[0]
    lab.step("...and its reply goes on growing without the focus", r > 1, "%.1f a second" % r)
    lab.tap(ESC)
    lab.sees("Esc: stop", absent=True)
    lab.typ("hello\n")
    lab.send(FOCUS, SID, 0)
    lab.step("a reply that ends without it is drawn", lab.sees("hello from stub"))
    lab.still(1)
    lab.step("...and then nothing", watch(2)[0] == 0)
    t = time.time()
    lab.p.send_signal(signal.SIGTERM)
    lab.step("a kill closes a window at rest, in order", lab.exit() == 128 + signal.SIGTERM and lab.look().find("thoth has ended") is not None, (lab.p.poll(), time.time() - t))


SHELL = '\n[shell]\nenabled = true\n'
SAVED = '\n[session]\nfile = "saved"\n'
PRICED = '\n[pricing.stub-model]\ninput = 10000000\noutput = 10000000\n'                   # $0.15 a reply
HOOK = '\n[hooks]\nsession_end = "touch ended"\n'
HOLDS = '\n[hooks]\ntimeout_ms = 60000\nsession_start = '                                   # until go() says so, or the gateway is up: a hook has 15 s otherwise
FAILS = HOLDS + '"echo $$ > hook.pid; sh %s/hold go; echo no database; exit 3"\n' % ROOT
STARTS = HOLDS + ('"python3 -I -u %s/stubhoosh.py $(tr -dc 0-9: < ~/.thoth/config.cyml | cut -d: -f3 | head -c 5) > ../gateway.log 2>&1 & echo $! > gw.pid; '
                  'sh %s/hold ../gateway.log stubhoosh"\n' % (HERE, ROOT))
CHECKS = {"keys": (keys, ""), "turn": (turn, PRICED), "ask": (ask, SHELL), "size": (size, SHELL), "drag": (drag, SHELL), "bad": (bad, ""), "close": (close, HOOK), "death": (death, HOOK),
          "leave": (leave, ""), "int": (told(signal.SIGINT, lambda lab: None), HOOK + SAVED), "term": (told(signal.SIGTERM, in_a_turn, as_timeout_does), HOOK.replace("touch", "sleep 0.6; touch") + SAVED),
          "hup": (told(signal.SIGHUP, under_a_card, shell_ends_later), HOOK.replace("touch", "sleep 0.6; touch") + SAVED + SHELL), "twice": (twice, ""),
          "start": (start, FAILS), "warned": (warned, FAILS + '\n[tron]\npolicy = "none.cyml"\n[log]\nfile = "/none/log"\n[history]\nfile = "/none/hist"\n'), "queued": (queued, FAILS),
          "quit": (quits, FAILS + 'session_end = "touch ended"\n'), "stop": (stop, FAILS), "gateway": (gateway, STARTS, None, "hook"), "slow": (slow, "", None, "slow"),
          "stuck": (stuck, HOOK.replace("touch ended", "touch ending; sleep 30")), "hung": (hung, HOOK), "walk": (walk, "", big), "idle": (idle, ""), "focus": (focus, "")}


def run(name):
    fn, *how = CHECKS[name]
    lab = None
    try:
        lab = Lab(name, *how)
        fn(lab)
    except Exception as e:                                                                 # noqa: BLE001
        failed.append(name)
        print("  FAIL the check itself: %r" % e)
    finally:                                                         # on Ctrl+C and a kill too: nothing is left running, or in /dev/shm
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        if lab is not None:
            lab.end()
            print("\n".join(lab.out))
    return 1 if failed else 0


def main():
    if not hasattr(socket, "SOCK_SEQPACKET") or not sys.platform.startswith("linux"): sys.exit("setu-drive: Linux only")
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(1))
    if ARGS[1:2] == ["-"]:                                           # one check, for the call below
        signal.signal(signal.SIGINT, lambda *a: None)                # Ctrl+C reaches the whole group: the parent answers it, with one SIGTERM each
        return run(ARGS[2])
    root = labs.make("setu-drive", "THOTH_SETU_LAB")
    names = ARGS[1:] or list(CHECKS)
    ps, slots, over = [], threading.Semaphore(max(3, os.cpu_count() or 1)), threading.Event()      # more at once than there are cores, and their times mean nothing

    def one(n):
        with slots:
            if over.is_set(): return n, "", 1
            p = subprocess.Popen([sys.executable, os.path.abspath(__file__), THOTH, "-", n, root], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            ps.append(p)
            return n, p.communicate()[0], p.returncode
    bad_ones = 0
    with concurrent.futures.ThreadPoolExecutor(len(names)) as ex:
        try:
            quiet = [n for n in names if n != "walk"]                # its repository is 400 MB, and a slow disk that writes it keeps the others from saving
            for n, out, rc in itertools.chain(ex.map(one, quiet), (one(n) for n in names if n == "walk")):
                print(n + "\n" + out.rstrip(), flush=True)
                bad_ones += rc != 0
        finally:
            over.set()
            for p in ps: p.terminate()                               # does nothing to one that has ended
    labs.tidy(root, "THOTH_SETU_LAB", not bad_ones and not KEEP)
    print("setu-drive: %s" % ("every check passed" if not bad_ones else "%d of %d checks failed" % (bad_ones, len(names))))
    return 1 if bad_ones else 0


if __name__ == "__main__":
    sys.exit(main())
