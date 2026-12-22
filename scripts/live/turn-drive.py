#!/usr/bin/env python3
"""turn-drive — a running turn within reach (0.60.0, gap 13): the real TUI and line REPL, in a pty, against scripts/live/stubhoosh.py.

  turn-drive.py [--line] [THOTH]   THOTH defaults to build/thoth; nothing here needs a key or a gateway. --line runs only what the line tier
                                   has (repl, script, think, closed, jobs): macOS's lane

What it checks, each through the screen and the requests the stub received:
  queue     a line typed and entered while a tool runs is queued, and reaches the model after the tool's result, in the same turn
  stop      Esc during a stream stops it and gives the queue back to the input, unsent
  after     what is queued behind a turn that calls no tool runs when it ends, in order, a command among it
  ctrlc     Ctrl-C stops a turn in the TUI, and at the prompt asks before it leaves
  broke     a reply the provider's error cut off, before or after a call or a thought, and one that was only a thought, are named in the TUI
  repl      in the line REPL: Ctrl-C stops a stream and a command, refuses at an approval prompt, and twice at the prompt leaves
  script    the same endings one-shot, with --json and with --events: exit 1, the reason, and none of the part as an answer; and those of a gateway that
            closes the stream or goes silent in it. One that is reset after the finish reason is a whole answer
  think     a provider that wants the model's thinking back gets it: in the TUI, through /model to one that refuses it and back, in the line REPL, a
            resumed session, unstreamed, a delegated child, and one-shot; and a turn that the refusal did end is picked up by `continue`
  closed    a config of one's own that may not be read is named, at a /reload and at a start, and no turn runs without it
  jobs      a command started in the background is read later, waited for, stopped, and stopped with the session; a timeout asked for holds
A lab is made under /var/tmp/thoth-turn-drive (its own HOME and project), and removed when every check passed. Exit 1 when one failed.
"""
import json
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
LAB = "/var/tmp/thoth-turn-drive"
ANSI = re.compile(r"\x1b\[[0-9;?<>=]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[@-_]")
failed = []
PORT = [0]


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


def drive(name, steps, tier=None, size="120x32"):
    """Run thoth under ptydrive with `steps`; returns (plain text of the screen stream, the steps' JSON lines)."""
    sp = os.path.join(LAB, name + ".steps")
    lp = os.path.join(LAB, name + ".log")
    marked = []
    for st in steps:                    # every wait after a line reads only what that line printed
        if st.startswith("send "):
            marked.append("mark")
        marked.append(st)
    with open(sp, "w") as f:
        f.write("\n".join(marked) + "\n")
    cmd = [sys.executable, "-I", os.path.join(HERE, "ptydrive.py"), "--home", os.path.join(LAB, "home"), "--cwd", os.path.join(LAB, "proj"),
           "--size", size, "--log", lp, "--script", sp, "--", THOTH] + (["--tier", tier] if tier else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    raw = open(lp, "rb").read().decode("utf-8", "replace")
    return ANSI.sub("", raw).replace("\r", ""), r.stdout


def requests(since):
    """The stub's request lines after byte `since` of its log."""
    with open(os.path.join(LAB, "stub.log")) as f:
        f.seek(since)
        return f.read()


def thoughts(req):
    """What thinking each request of a model that wants it brought back."""
    return [json.loads(l.split(" ", 1)[1]) for l in req.splitlines() if l.startswith("THOUGHTS ")]


def config(model, extra=""):
    with open(os.path.join(LAB, "home", ".thoth", "config.cyml"), "w") as f:
        f.write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "%s"\n%s\n[shell]\nenabled = true\n' % (PORT[0], model, extra))


def stub_mark():
    return os.path.getsize(os.path.join(LAB, "stub.log"))


def sleeps(arg):
    """Processes running exactly `sleep ARG`: a test's own, never another program's."""
    if not os.path.isdir("/proc"):                     # macOS
        out = subprocess.run(["ps", "-axo", "command="], capture_output=True, text=True).stdout
        return sum(1 for l in out.splitlines() if l.strip() == "sleep " + arg)
    n = 0
    for pid in os.listdir("/proc"):
        if pid.isdigit():
            try:
                if open("/proc/%s/cmdline" % pid, "rb").read() == b"sleep\0" + arg.encode() + b"\0":
                    n += 1
            except OSError:
                pass
    return n


def main():
    if not os.access(THOTH, os.X_OK):
        print("turn-drive: no thoth at " + THOTH)
        return 2
    shutil.rmtree(LAB, ignore_errors=True)
    os.makedirs(os.path.join(LAB, "home", ".thoth"))
    os.makedirs(os.path.join(LAB, "proj"))
    subprocess.run(["git", "init", "-q"], cwd=os.path.join(LAB, "proj"))
    port = PORT[0] = free_port()
    config("stub-model")
    stub = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "stubhoosh.py"), str(port)], env=dict(os.environ, STUB_THINK="deep-model"),
                            stdout=open(os.path.join(LAB, "stub.log"), "w"), stderr=subprocess.STDOUT)
    try:
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", port), 0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        run_all()
    finally:
        stub.terminate()
        stub.wait()
    print("turn-drive: %d failed" % len(failed))
    if not failed:
        shutil.rmtree(LAB, ignore_errors=True)
    else:
        print("turn-drive: the lab is kept at " + LAB)
    return 1 if failed else 0


def run_all():
    if not LINE:
        run_tui()
    run_line()


def run_tui():
    # queue: typed during a tool call, entered, and read by the model after the result
    m = stub_mark()
    text, _ = drive("queue", ["wait Enter send 10", "send run: sleep 3", "wait authorize 10", "keys y\\r", "sleep 1",
                              "keys use the other branch", "keys \\r", "wait 1 queued 3", "mark", "wait hello from stub 15", "sleep 0.5", "keys \\x18"])
    req = requests(m)
    check("queue: the rule counts a queued line", "1 queued" in text)
    sent = re.findall(r"msgs (\d+) reply (\w+)", req)
    check("queue: the turn made two requests", len(sent) == 2, str(sent))
    check("queue: the second carries the result and then the operator's words (3 + call + result + words)",
          len(sent) == 2 and int(sent[1][0]) == int(sent[0][0]) + 3, str(sent))
    check("queue: the model answered the words, in the same turn", len(sent) == 2 and sent[1][1] == "text", str(sent))
    check("queue: nothing a provider refuses", "REFUSE" not in req)
    i = text.rfind("use the other branch")
    check("queue: the words stand in the feed after the tool's result", i > text.rfind("result: (no output; exit 0)") > 0)

    # stop: Esc during a stream, with a line queued and a draft in the input
    text, _ = drive("stop", ["wait Enter send 10", "send slow: x", "wait working 5", "wait type to queue 3", "keys first queued\\r", "keys draft", "sleep 0.3",
                             "keys \\x1b", "wait interrupted 5", "sleep 0.5", "keys \\x18"])
    check("stop: as the turn begins the input says typing queues, before any key", "type to queue a message for the model" in text)
    check("stop: Esc stops the stream", "interrupted" in text)
    check("stop: the queue comes back to the input, before the draft", "first queued" in text and text.rfind("draft") > text.rfind("first queued"))

    # after: what waits behind a turn that calls no tool runs when it ends, in order
    m = stub_mark()
    text, _ = drive("after", ["wait Enter send 10", "send stall: 2", "wait working 5", "keys after words\\r", "keys /state\\r", "keys last words\\r",
                              "wait 3 queued 3", "wait build   : 20", "wait hello from stub 15", "mark", "wait hello from stub 15", "sleep 0.5", "keys \\x18"])
    req = requests(m)
    check("after: the queued words ran as turns", req.count("reply text") >= 2, req[-300:])
    a, b, c = text.find("{(o> after words"), text.find("{(o> /state"), text.find("{(o> last words")
    check("after: in the order they were typed, the command among them", 0 < a < b < c, "%d %d %d" % (a, b, c))

    # ctrlc: Ctrl-C stops a turn in the TUI; at the prompt it asks first
    text, _ = drive("ctrlc", ["wait Enter send 10", "send slow: y", "wait working 5", "keys \\x03", "wait interrupted 5", "sleep 0.3",
                              "keys \\x03", "wait again to exit 3", "sleep 0.3", "keys \\x03", "sleep 1"])
    check("ctrlc: Ctrl-C stops a turn in the TUI", "interrupted" in text)
    check("ctrlc: at the prompt it asks before it leaves", "press Ctrl-C again to exit" in text)


    # broke: what the provider's error leaves, and a thought alone
    m = stub_mark()
    text, _ = drive("broke", ["wait Enter send 10", "send broke: tides", "sleep 0.7", "send thinkbroke: moons", "sleep 0.7", "send thought: stars", "sleep 0.7",
                              'send callbroke: [["list_dir", {"path": "."}]]', "sleep 0.7", "send hello again", "wait hello from stub 10", "sleep 0.3", "keys \\x18"], size="150x40")
    req = requests(m)
    check("broke: half an answer says who cut it off, and why", "the reply was cut off by the provider (HTTP 529): Overloaded, try later. What arrived is kept." in text)
    check("broke: a thought does not hide the reason", "the provider stopped before an answer (HTTP 529): Overloaded, try later" in text)
    check("broke: a thought alone is called one", "the model thought and gave no answer" in text)
    check("broke: a call in a round that broke is not run", "no tool call of this step was run" in text and "TOOLRESULT" not in req)
    check("broke: the conversation goes on, with nothing a provider refuses", "hello from stub" in text and "REFUSE" not in req, req[-300:])


    # think: a model whose provider wants its thinking back, one whose provider refuses it, and back
    m = stub_mark()
    config("deep-model")
    text, _ = drive("think", ["wait Enter send 10", "send round: [[\"list_dir\", {\"path\": \".\"}]]", "wait done 10", "sleep 0.3", "send hello deep", "wait stub 10", "sleep 0.3",
                              "send /model stub-model", "sleep 0.3", "send round: [[\"list_dir\", {\"path\": \".\"}]]", "wait done 10", "sleep 0.3",
                              "send /model deep-model", "sleep 0.3", "send hello again", "wait stub 10", "sleep 0.5", "keys \\x18"], size="150x40")
    config("stub-model")
    req = requests(m)
    got = thoughts(req)
    check("think: the refusal is one line, and no error", text.count(ASKING) >= 1 and "HTTP 4" not in text and "passed back" not in text and "pick it up" not in text, text[-600:])
    check("think: refused once, as a stream and to read why", req.count("REFUSE") == 2, str(re.findall("REFUSE.*", req)))
    check("think: the round that was refused goes again with its own thought, and so does the next turn",
          got[1:3] == [["thought 1."], ["thought 1.", "thought 2."]], str(got))
    check("think: back from another model, each has its own and the other's have a word in their place",
          got[-1:] == [["thought 1.", "thought 2.", "thought 3.", "(not kept)", "(not kept)"]], str(got))


ASKING = "this model wants its own thinking back: asking again with it"


def run_think():
    call = 'send round: [["list_dir", {"path": "."}]]'
    store = os.path.join(LAB, "think.session")
    kept = '\n[session]\nfile = "%s"\n' % store
    config("deep-model", kept)
    m = stub_mark()
    text, _ = drive("think1", ["wait {(o> 10", call, "wait done 10", "send hello deep", "wait stub 10", "keys \\x04", "wait scribe out 5"], tier="simple")
    first = thoughts(requests(m))
    check("think: the line REPL", text.count(ASKING) == 1 and "HTTP 4" not in text and len(first) == 3 and "(not kept)" not in str(first), text[-600:] + str(first))
    m = stub_mark()
    text, _ = drive("think2", ["wait {(o> 10", "send hello later", "wait stub 10", "keys \\x04", "wait scribe out 5"], tier="simple")
    got = thoughts(requests(m))
    check("think: a resumed session sends what the one before it had", len(got) == 1 and len(first) == 3 and got[0][:2] == first[2] and "(not kept)" not in str(got), str(first) + str(got))
    # a turn that an older thoth left at the refusal: its rounds are kept, with none of their thinking
    raw = open(store, "rb").read()
    raw, n = re.subn(rb"THK\t\d+\n.*?\n", b"", raw, flags=re.S)
    open(store, "wb").write(raw)
    m = stub_mark()
    text, _ = drive("think3", ["wait {(o> 10", "send continue", "wait stub 10", "keys \\x04", "wait scribe out 5"], tier="simple")
    got = thoughts(requests(m))
    check("think: a store with none of it is picked up", n == 1 and len(got) == 1 and got[0][0] == "(not kept)" and got[0][1].startswith("thought"), "%d %s" % (n, got))
    config("deep-model", "stream = false\n")
    m = stub_mark()
    text, _ = drive("think4", ["wait {(o> 10", call, "wait done 10", "keys \\x04", "wait scribe out 5"], tier="simple")
    req = requests(m)
    got = thoughts(req)
    check("think: with [hoosh].stream = false", req.count("REFUSE") == 1 and len(got) == 2 and got[1][0].startswith("thought") and "HTTP 4" not in text, req[-300:] + str(got))
    config("deep-model", "\n[subagent]\nenabled = true\n")
    m = stub_mark()
    task = json.dumps({"task": 'round: [["list_dir", {"path": "."}]]'})
    text, _ = drive("think5", ["wait {(o> 10", 'send round: [["delegate", %s]]' % task, "wait authorize 10", "keys y\\r", "wait done 10", "keys \\x04", "wait scribe out 5"], tier="simple")
    req = requests(m)
    got = thoughts(req)
    check("think: a delegated child, and the turn that waits for it",
          req.count("REFUSE") == 1 and len(got) == 4 and got[2][0].startswith("thought") and got[3][0].startswith("thought") and got[2] != got[3] and "HTTP 4" not in text, req[-300:] + str(got))
    config("deep-model")
    m = stub_mark()
    rc, out, err = oneshot('round: [["list_dir", {"path": "."}]]')
    check("think: one-shot", rc == 0 and out.strip() == "done" and not err, "%d %r %r" % (rc, out[-200:], err[-200:]))
    rc, out, err = oneshot("--events", 'round: [["list_dir", {"path": "."}]]')
    kinds = [json.loads(l)["event"] for l in out.splitlines()]
    check("think: --events tells of no error", rc == 0 and "error" not in kinds and "response" in kinds, str(kinds))
    config("stub-model")


def oneshot(*args):
    p = subprocess.run([THOTH] + list(args), cwd=os.path.join(LAB, "proj"), env={"HOME": os.path.join(LAB, "home"), "PATH": os.environ.get("PATH", ""), "TERM": "xterm"},
                       stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout, p.stderr


def run_script():
    config("stub-model", "timeout_ms = 1500")
    calls = 'callbroke: [["list_dir", {"path": "."}]]'
    cut = "the reply was cut off by the provider (HTTP 529): Overloaded, try later"
    for name, prompt, why in (("part of an answer", "broke: tides", cut), ("a whole call", calls, cut),
                              ("a thought, then the error", "thinkbroke: moons", "the provider stopped before an answer (HTTP 529): Overloaded, try later"),
                              ("a thought alone", "thought: stars", "the model thought and gave no answer"),
                              ("a gateway that closed the stream", "died: tides", "the reply was cut off: the gateway closed the stream before its end"),
                              ("a gateway that went silent", "hush: 4", "the reply was cut off: the gateway went silent")):
        rc, out, err = oneshot(prompt)
        check("script: %s: exit 1, the reason, and nothing on stdout" % name, rc == 1 and why in err and "is it up?" not in err and not out, "%d %r %r" % (rc, out[:200], err[-200:]))
        rc, out, err = oneshot("--json", prompt)
        check("script: %s: the same with --json" % name, rc == 1 and why in err and not out, "%d %r %r" % (rc, out[:200], err[-200:]))
        rc, out, err = oneshot("--events", prompt)
        evs = [json.loads(l) for l in out.splitlines()]
        kinds = {e["event"]: e for e in evs}
        check("script: %s: --events has an error with the reason, and ok false" % name,
              rc == 1 and kinds.get("error", {}).get("message") == why and kinds.get("turn_end", {}).get("ok") is False and "response" not in kinds, out[-300:])
    rc, out, err = oneshot("ended: tides")
    check("script: a line reset behind the finish reason is a whole answer", rc == 0 and out.strip() == "answer about tides" and not err, "%d %r %r" % (rc, out[:200], err[-200:]))
    rc, out, err = oneshot("--json", "ended: tides")
    said = json.loads(out) if rc == 0 else {}
    check("script: ...with --json, whose cost nobody counted", said.get("response") == "answer about tides" and "cost" not in said, "%d %r %r" % (rc, out[:200], err[-200:]))
    config("stub-model")


def run_line():
    run_script()
    run_think()

    # repl: the line tier, all macOS has
    text, _ = drive("repl", ["wait {(o> 10", "send slow: z", "sleep 2", "keys \\x03", "wait interrupted 5",
                             "send run: sleep 7", "wait authorize 10", "keys y\\r", "sleep 1", "keys \\x03", "wait interrupted 5",
                             "send /run sleep 7", "wait authorize 5", "keys \\x03", "wait denied 3", "sleep 0.3",
                             "keys \\x03", "wait again to exit 3", "sleep 0.2", "keys \\x03", "wait scribe out 3"], tier="simple")
    check("repl: Ctrl-C stops a stream and thoth stays", text.count("interrupted") >= 2 and "scribe out" in text)
    check("repl: Ctrl-C stops a running command", "interrupted by the operator - killed" in text)
    check("repl: Ctrl-C at an approval prompt refuses", "denied. nothing ran." in text)
    check("repl: Ctrl-C twice at the prompt leaves", "press Ctrl-C again to exit" in text and "scribe out" in text)
    check("repl: no sleep 7 is left", sleeps("7") == 0)

    # closed
    if os.geteuid() != 0:                              # root reads it all the same
        conf = os.path.join(LAB, "home", ".thoth", "config.cyml")
        text, _ = drive("closed", ["wait {(o> 10", "send /run chmod 000 " + conf, "wait authorize 10", "keys y\\r", "sleep 1", "send /reload", "wait stays in use 5",
                                   "send hello", "wait echo 10", "keys \\x04", "wait scribe out 5"], tier="simple")
        check("closed: /reload names it and keeps what was loaded", "reload failed" in text and "config.cyml could not be read" in text and "nothing to reload" not in text)
        rc, out, err = oneshot("hello")
        os.chmod(conf, 0o600)
        check("closed: a start names it, and no turn runs", rc == 1 and not out and "config.cyml could not be read" in err, "%d %r %r" % (rc, out[:200], err[-300:]))

    # jobs
    bg = 'round: [["shell", {"command": "for i in 1 2 3 4; do echo tick $i; sleep 1; done", "background": true}]]'
    text, _ = drive("jobs", ["wait {(o> 10", "send " + bg, "wait authorize 10", "keys y\\r", "wait done 15",
                             "send /jobs", "wait background jobs 5",
                             'send round: [["shell_job", {"id": 1, "wait": 6}]]', "wait exit 0 after 15",
                             'send round: [["shell", {"command": "sleep 4321", "background": true}]]', "wait authorize 10", "keys y\\r", "wait done 10",
                             "send /jobs stop 2", "wait stopped job 2 5",
                             'send round: [["shell", {"command": "sleep 3; echo slept", "timeout": 1}]]', "wait authorize 10", "keys y\\r", "wait done 10",
                             'send round: [["shell", {"command": "sleep 4321", "background": true}]]', "wait authorize 10", "keys y\\r", "wait done 10",
                             "keys \\x04", "wait scribe out 5"], tier="simple")
    check("jobs: a background job's first look has its first output", "tick 1" in text and "(job 1: running for 2 s" in text)
    check("jobs: /jobs lists it", re.search(r"\n  1  running  \d+ s", text) is not None)
    check("jobs: a wait reads the rest and its end", "tick 4" in text and "(job 1: exit 0 after" in text)
    check("jobs: /jobs stop ends one", "stopped job 2." in text)
    check("jobs: a timeout asked for holds", "timed out after 1000 ms" in text)
    check("jobs: the session's end stops what runs, and says so", "stopped 1 background job(s) with the session" in text)
    time.sleep(0.3)
    check("jobs: no sleep 4321 is left", sleeps("4321") == 0)


if __name__ == "__main__":
    sys.exit(main())
