"""lab — what the live drivers share, so that two runs on one machine do not meet, and none of them has to win a race against a sleep.

  make(name, var)     the run's own directory: the one the environment variable VAR names, or a new /var/tmp/thoth-NAME.XXXXXXXX. Those of earlier runs, kept
                      after a failed check, are removed first; one whose run still goes is not. `hold` in it is a script for a hook or a tool to wait in:
                      `sh LAB/hold FILE [WORD]` ends when FILE has a line, or one with WORD, and after 50 seconds, so that nothing hangs
  tidy(lab, var, ok)  at the end: removes the lab of a run that failed nowhere, or says where it is kept. One that VAR named is always kept
  free_port()         a port of 127.0.0.1 that nobody has
  slow_gateway(go)    a gateway that answers once the file `go` is there
  missed(out)         the steps of a ptydrive run that did not come to what they waited for, from what it printed
"""
import fcntl
import glob
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
import time

BASE = "/var/tmp"
HOLD = """i=0
until grep -qse "$2" "$1" || [ $i -ge 500 ]; do sleep 0.1; i=$((i + 1)); done
"""
_held = []                                                  # the locks, for as long as this process lives


def _lock(path):
    """Whether this process now has the lock of the lab at `path`: nobody does whose run is over."""
    try:
        f = open(os.path.join(path, ".run"), "a")
    except OSError:
        return False
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return False
    _held.append(f)
    return True


def make(name, var):
    path = os.environ.get(var, "")
    if path:
        path = os.path.abspath(path)
        if os.path.isdir(path) and os.listdir(path):
            if not os.path.exists(os.path.join(path, ".run")): sys.exit("%s: %s has files in it that are no lab's" % (var, path))
            if not _lock(path): sys.exit("%s: another run is using %s" % (var, path))
            shutil.rmtree(path)
        os.makedirs(path, exist_ok=True)
        _lock(path)
    else:
        for old in glob.glob("%s/thoth-%s.*" % (BASE, name)):
            if os.path.exists(os.path.join(old, ".run")) and _lock(old): shutil.rmtree(old, ignore_errors=True)
        path = tempfile.mkdtemp(prefix="thoth-%s." % name, dir=BASE)
        _held.append(open(path + "/.new", "w"))
        fcntl.flock(_held[-1], fcntl.LOCK_EX)               # before it has the name another run looks for
        os.rename(path + "/.new", path + "/.run")
    with open(os.path.join(path, "hold"), "w") as f: f.write(HOLD)
    return path


def tidy(path, var, ok):
    if ok and not os.environ.get(var): shutil.rmtree(path, ignore_errors=True)
    else: print("the lab is kept at " + path)


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def missed(out):
    rows = [json.loads(l) for l in out.splitlines() if l.startswith("{")]
    return [r["step"] for r in rows if r.get("ok") is False]


def slow_gateway(go, later=False):
    """It answers a GET once the file `go` is there, and with `later` each GET after the first at once. (its port, the socket to close)"""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(8)

    def answer(c, wait):
        c.recv(65536)
        while wait and s.fileno() >= 0 and not os.path.exists(go): time.sleep(0.02)
        body = b'{"object":"list","data":[{"id":"stub-model"}]}'
        try:
            c.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: %d\r\n\r\n" % len(body) + body)
        except OSError:                                     # who asked has gone
            pass
        c.close()

    def serve():
        first = True
        while True:
            try:
                c, _ = s.accept()
            except OSError:
                return
            threading.Thread(target=answer, args=(c, first or not later), daemon=True).start()
            first = False
    threading.Thread(target=serve, daemon=True).start()
    return s.getsockname()[1], s
