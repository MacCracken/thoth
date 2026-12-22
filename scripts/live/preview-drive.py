#!/usr/bin/env python3
"""preview-drive — a change seen before it is approved (0.61.0, gap 14): the real TUI and line REPL, in a pty, against scripts/live/stubhoosh.py.

  preview-drive.py [--line] [THOTH]   THOTH defaults to build/thoth; nothing here needs a key or a gateway. --line runs only what the line tier
                                      has (repl, diff): macOS's lane

What it checks, through the screen and the project's files:
  edit      an edit's change stands above its question, what goes before what comes; the answer is typed and edited on its own row; yes writes it
  refuse    Esc refuses, and nothing is written
  scroll    a long new file is paged with PgUp while its question stands; no refuses it; the feed is back at the newest after the answer
  changed   a file changed while its question stood is not written over, whatever the answer
  diff      /diff shows the tree against HEAD as hunks, thoth's own files left out
  repl      the line REPL prints the change before its question, and /diff
A lab is made under /var/tmp/thoth-preview-drive (its own HOME and a git project), and removed when every check passed. Exit 1 when one failed.
"""
import os
import re
import shutil
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ARGS = [a for a in sys.argv[1:] if a != "--line"]
LINE = "--line" in sys.argv[1:]
THOTH = os.path.abspath(ARGS[0]) if ARGS else os.path.join(REPO, "build", "thoth")
LAB = "/var/tmp/thoth-preview-drive"
PROJ = os.path.join(LAB, "proj")
ANSI = re.compile(r"\x1b\[[0-9;?<>=]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[@-_]")
failed = []


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def check(name, ok, why=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else ("  -- " + why if why else "")))
    if not ok:
        failed.append(name)


def drive(name, steps, tier=None, size="100x30"):
    """Run thoth under ptydrive with `steps`. Returns the plain text of the stream, split at each `mark` step: parts[0] is before the first."""
    sp = os.path.join(LAB, name + ".steps")
    lp = os.path.join(LAB, name + ".log")
    with open(sp, "w") as f:
        f.write("\n".join(steps) + "\n")
    cmd = [sys.executable, "-I", os.path.join(HERE, "ptydrive.py"), "--home", os.path.join(LAB, "home"), "--cwd", PROJ,
           "--size", size, "--log", lp, "--script", sp, "--", THOTH] + (["--tier", tier] if tier else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    raw = open(lp, "rb").read()
    cuts = [int(m) for m in re.findall(r'"step": "mark", "at": (\d+)', r.stdout)]
    parts, at = [], 0
    for c in cuts + [len(raw)]:
        parts.append(ANSI.sub("", raw[at:c].decode("utf-8", "replace")).replace("\r", ""))
        at = c
    return parts


def body(path):
    try:
        return open(os.path.join(PROJ, path)).read()
    except OSError:
        return None


def edit_round(old, new, path="a.txt"):
    return 'round: [["edit", {"path": "%s", "old_string": "%s", "new_string": "%s"}]]' % (path, old, new)


def main():
    if not os.access(THOTH, os.X_OK):
        print("preview-drive: no thoth at " + THOTH)
        return 2
    shutil.rmtree(LAB, ignore_errors=True)
    os.makedirs(os.path.join(LAB, "home", ".thoth"))
    os.makedirs(PROJ)
    with open(os.path.join(PROJ, "a.txt"), "w") as f:
        f.write("line one\nhello\nline three\n")
    subprocess.run(["git", "init", "-q"], cwd=PROJ)
    subprocess.run(["git", "add", "a.txt"], cwd=PROJ)
    subprocess.run(["git", "-c", "user.name=v", "-c", "user.email=v@example.invalid", "commit", "-qm", "a"], cwd=PROJ)
    port = free_port()
    with open(os.path.join(LAB, "home", ".thoth", "config.cyml"), "w") as f:
        f.write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\n\n[edit]\nenabled = true\n' % port)
    stub = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "stubhoosh.py"), str(port)],
                            stdout=open(os.path.join(LAB, "stub.log"), "w"), stderr=subprocess.STDOUT)
    try:
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), 0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        if not LINE:
            run_tui()
        run_line()
    finally:
        stub.terminate()
        stub.wait()
    print("preview-drive: %d failed" % len(failed))
    if not failed:
        shutil.rmtree(LAB, ignore_errors=True)
    else:
        print("preview-drive: the lab is kept at " + LAB)
    return 1 if failed else 0


def run_tui():
    # edit: the change above the question, the answer on its own row, yes writes it
    p = drive("edit", ["wait Enter send 10", "send " + edit_round("hello", "hello world"), "wait authorize 10", "sleep 0.3", "mark",
                       "keys x", "sleep 0.2", "keys \\x7f", "sleep 0.2", "keys y", "sleep 0.3", "mark", "keys \\r", "wait done 10", "sleep 0.3", "keys \\x18"])
    q = p[0]
    d, a, k = q.find("2 -hello"), q.find("2 +hello world"), q.find("authorize edit a.txt")
    check("edit: the change stands with its question, what goes before what comes", 0 < d < a < k, "%d %d %d" % (d, a, k))
    check("edit: its path and counts head it", "a.txt  +1 -1" in q)
    check("edit: the answer is drawn as it is typed", ">" in p[1] and "y" in p[1])
    check("edit: yes writes the change", body("a.txt") == "line one\nhello world\nline three\n", repr(body("a.txt")))

    # refuse: Esc
    p = drive("refuse", ["wait Enter send 10", "send " + edit_round("line one", "LINE ONE"), "wait authorize 10", "sleep 0.3", "mark",
                         "keys \\x1b", "wait denied 10", "sleep 0.3", "keys \\x18"])
    check("refuse: Esc refuses", "denied by authorization policy" in p[1])
    check("refuse: nothing is written", body("a.txt") == "line one\nhello world\nline three\n", repr(body("a.txt")))

    # scroll: a long new file, paged while its question stands
    content = "\\n".join("row %03d" % i for i in range(1, 121)) + "\\n"
    big = 'round: [["create_file", {"path": "big.txt", "content": "%s"}]]' % content
    p = drive("scroll", ["wait Enter send 10", "send " + big, "wait authorize 10", "sleep 0.4", "mark", "keys \\x1b[5~", "sleep 0.4", "mark",
                         "keys \\x1b[5~", "sleep 0.4", "mark", "keys n\\r", "wait done 10", "sleep 0.5", "keys \\x18"])
    first = set(re.findall(r"row (\d{3})", p[0]))
    paged = sorted(int(x) for x in set(re.findall(r"row (\d{3})", p[1] + p[2])))   # every row streamed past once; these are the ones PgUp repainted
    check("scroll: the change streams in above its question", "120" in first, sorted(first)[-3:])
    check("scroll: PgUp repaints lines above what the question showed, and answers nothing", len(paged) > 5 and paged[0] < 90 and "denied" not in (p[1] + p[2]),
          str(paged[:5]))
    check("scroll: no refuses it, and nothing is made", "denied by authorization policy" in p[3] and body("big.txt") is None)
    check("scroll: after the answer the feed is at the newest", "done" in p[3])

    # changed: the file changes while the question stands
    p = drive("changed", ["wait Enter send 10", "send " + edit_round("line three", "line 3"), "wait authorize 10", "sleep 0.3",
                          "write a.txt line one\\nhello world\\nline three\\nadded by someone else\\n", "sleep 0.2", "mark",
                          "keys y\\r", "wait done 10", "sleep 0.3", "keys \\x18"])
    check("changed: a file changed while its question stood is not written over", "the file changed while" in p[1].replace("\n", " "), p[1][-300:])
    check("changed: the other writer's change stays", body("a.txt") == "line one\nhello world\nline three\nadded by someone else\n", repr(body("a.txt")))

    # diff: the tree against HEAD
    p = drive("diff", ["wait Enter send 10", "mark", "send /diff", "wait against HEAD 5", "sleep 0.5", "keys \\x18"])
    t = p[1]
    i = t.find("against HEAD")
    j = t.find("are left out)", i)
    shown = t[i:j]
    check("diff: /diff lists what changed", "against HEAD, 1 file(s)" in t, t[-400:])
    check("diff: as hunks", "2 -hello" in shown and "2 +hello world" in shown and "+added by someone else" in shown)
    check("diff: thoth's own files are left out, and said to be", i >= 0 and j > i and ".thoth" not in shown, shown[-200:])


def run_line():
    # repl: the change printed before the question
    p = drive("repl", ["wait {(o> 10", "send " + edit_round("line one", "line 1"), "wait authorize 10", "sleep 0.3", "keys y\\r", "wait done 10",
                       "mark", "send /diff", "wait against HEAD 5", "sleep 0.3", "keys \\x04", "wait scribe out 5"], tier="simple")
    q = p[0]
    d, a, k = q.find("1 -line one"), q.find("1 +line 1"), q.find("authorize edit a.txt")
    check("repl: the change is printed before the question, what goes first", 0 < d < a < k, "%d %d %d" % (d, a, k))
    check("repl: yes writes it", (body("a.txt") or "").startswith("line 1\n"), repr(body("a.txt")))
    check("repl: /diff shows the change as hunks", "1 +line 1" in p[1] and "against HEAD" in p[1], p[1][-300:])


if __name__ == "__main__":
    sys.exit(main())
