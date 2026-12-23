#!/usr/bin/env python3
"""turn-drive — a running turn within reach (0.60.0, gap 13): the real TUI and line REPL, in a pty, against scripts/live/stubhoosh.py.

  turn-drive.py [--line] [THOTH]   THOTH defaults to build/thoth; nothing here needs a key or a gateway. --line runs only what the line tier
                                   has (repl, script, hook, spent, think, refused, closed, jobs, ending): macOS's lane

What it checks, each through the screen and the requests the stub received:
  queue     a line typed and entered while a tool runs is queued, and reaches the model after the tool's result, in the same turn
  stop      Esc during a stream stops it and gives the queue back to the input, unsent
  after     what is queued behind a turn that calls no tool runs when it ends, in order, a command among it
  ctrlc     Ctrl-C stops a turn in the TUI, and at the prompt asks before it leaves
  size      a new size at the prompt redraws the TUI without a key
  broke     a reply the provider's error cut off, before or after a call or a thought, and one that was only a thought, are named in the TUI
  hook      the session_start hook, at the TUI: the greeting is up while it runs, its report lands under it, a line entered meanwhile goes after it,
            Esc and SIGTERM stop it, the gateway is asked after it, and one that it starts is found. In the line REPL: under the banner, and Ctrl-C stops it. One-shot: one that fails says so
  probe     a gateway that is slow to answer: a line entered before it does leaves no greeting that checks for ever, and its answer moves no search
            that is open and covers no model picker; and an Esc right behind the Enter that approves a command, or sends a line, stops it
  repl      in the line REPL: Ctrl-C stops a stream and a command, refuses at an approval prompt, and twice at the prompt leaves. After a /run that took the
            terminal and died it answers. From a pipe or a file, with a stdout or none, each line is run and the end of them ends it
  script    the same endings one-shot, with --json and with --events: exit 1, the reason, and none of the part as an answer; and those of a gateway that
            closes the stream or goes silent in it. One that is reset after the finish reason is a whole answer
  spent     tokens and cost in --json and --events, the TUI's bar and /context, when a reply came with no count, a delegate's too
  think     a provider that wants the model's thinking back gets it: in the TUI, through /model to one that refuses it and back, in the line REPL, a
            resumed session, unstreamed, a delegated child, and one-shot; and a turn that the refusal did end is picked up by `continue`
  refused   with no tools, a provider that takes neither the cache field nor a conversation past its window is asked again, and answers: in the TUI, the
            line REPL and unstreamed; a question too long by itself is asked once
  closed    a config of one's own that may not be read, or that lost a comma in its deny list, is named, at a /reload and at a start, and no turn runs
            without it; a project's is named too, and what can be read of its deny list holds
  jobs      a command started in the background is read later, waited for, stopped, and stopped with the session; a timeout asked for holds
  ending    SIGTERM, SIGHUP and a terminal that closes, at the prompt, in a stream, a tool, a question and a /run, in both front ends: what was said
            is saved, the session_end hook runs to its end, nothing thoth started is left, and the exit status names the signal. Also as a job in the
            background, stopped and continued, with an output nobody reads, with no descriptor left for the TUI's event loop, and at a pipe where a
            file or the config is expected
A lab is made (its own HOME and project), /var/tmp/thoth-turn-drive.XXXXXXXX or the directory $THOTH_TURN_LAB names. The first is removed when every check
passed; one that is kept is named at the end, and goes with the next run. Exit 1 when a check failed.
A step waits for what it needs: a word on the screen, a file, a process of this run's own (NAP). What has to happen while a hook, a tool or a gateway is
busy holds it until a file is there (lab.py), so that a busy machine makes a check slow, not false.
"""
import json
import os
import pty
import re
import shutil
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lab import free_port, make, missed, slow_gateway, tidy                                # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
ARGS = [a for a in sys.argv[1:] if a != "--line"]
LINE = "--line" in sys.argv[1:]
THOTH = os.path.abspath(ARGS[0]) if ARGS else os.path.join(REPO, "build", "thoth")
LAB = ""                                               # main() makes it
ANSI = re.compile(r"\x1b\[[0-9;?<>=]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[@-_]")
failed = []
late = []                                              # the steps that did not come to what they waited for
PORT = [0]


def held(name):
    """A command that ends once the file `name` is in the project: the step `write NAME \\n` lets it go on."""
    return "sh %s/hold %s" % (LAB, name)


def check(name, ok, why=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else ("  -- " + why if why else "")))
    if not ok:
        failed.append(name)


def drive(name, steps, tier=None, size="120x32", prog=None):
    """Run thoth (or `prog`) under ptydrive with `steps`; returns (plain text of the screen stream, the steps' JSON lines)."""
    sp = os.path.join(LAB, name + ".steps")
    lp = os.path.join(LAB, name + ".log")
    marked = []
    for st in steps:                    # every wait after a line reads only what that line printed
        if st.startswith("send "):
            marked.append("mark")
        marked.append(st)
    if os.path.exists(lp):                                 # an earlier step script's: read in place of this one's, it passes what was never seen
        os.remove(lp)
    with open(sp, "w") as f:
        f.write("\n".join(marked) + "\n")
    cmd = [sys.executable, "-I", os.path.join(HERE, "ptydrive.py"), "--home", os.path.join(LAB, "home"), "--cwd", os.path.join(LAB, "proj"),
           "--size", size, "--log", lp, "--script", sp, "--"] + (prog or [THOTH] + (["--tier", tier] if tier else []))
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    late.extend("%s: %s" % (name, st) for st in missed(r.stdout))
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


def soon(ok, secs=10):
    """Wait until `ok()`, and say whether it came to that."""
    end = time.time() + secs
    while not ok():
        if time.time() > end:
            return False
        time.sleep(0.05)
    return True


def at_gateway(kind):
    """From here on, the step `there asked 10` waits until the stub has begun its reply to a prompt of that kind."""
    since, asked = stub_mark(), os.path.join(LAB, "proj", "asked")
    if os.path.exists(asked):
        os.remove(asked)

    def watch():
        if soon(lambda: "reply " + kind in requests(since), 60):
            open(asked, "w").close()
    threading.Thread(target=watch, daemon=True).start()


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
    global LAB
    if not os.access(THOTH, os.X_OK):
        print("turn-drive: no thoth at " + THOTH)
        return 2
    LAB = make("turn-drive", "THOTH_TURN_LAB")
    os.makedirs(os.path.join(LAB, "home", ".thoth"))
    os.makedirs(os.path.join(LAB, "proj"))
    subprocess.run(["git", "init", "-q"], cwd=os.path.join(LAB, "proj"))
    port = PORT[0] = free_port()
    config("stub-model")
    stub = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "stubhoosh.py"), str(port)], env=dict(os.environ, STUB_THINK="deep-model", STUB_STRICT=STRICT),
                            stdout=open(os.path.join(LAB, "stub.log"), "w"), stderr=subprocess.STDOUT)
    try:
        soon(lambda: stub_mark() > 0, 20)
        run_all()
        check("every step came to what it waited for", not late, "; ".join(late[:5]))
    finally:
        stub.terminate()
        stub.wait()
    tidy(LAB, "THOTH_TURN_LAB", not failed)
    print("turn-drive: %d failed" % len(failed))
    return 1 if failed else 0


def run_all():
    if not LINE:
        run_tui()
        run_hook_tui()
        run_probe()
    run_line()


def shown(out):
    """The last `dump`: what the screen holds, when a `resize` made the TUI draw all of it."""
    texts = [l["text"] for l in map(json.loads, out.splitlines()) if "text" in l]
    return texts[-1].replace("\r", "") if texts else ""


WHOLE = ["sleep 0.5", "mark", "resize 121x44", "wait surface 10", "sleep 0.5", "dump"]


def hooks(session_start, more=""):
    ran = os.path.join(LAB, "proj", "ran")
    if os.path.exists(ran):
        os.remove(ran)
    config("stub-model", '[hooks]\ntimeout_ms = 60000\nsession_start = "%s"\n%s' % (session_start, more))
    return ran


def run_hook_tui():
    ran = hooks("%s; wc -c < %s/stub.log > log-size; echo x >> ran; echo no database; exit 3" % (held("go-hook"), LAB))
    m = stub_mark()
    text, out = drive("hook", ["wait running the session_start hook 10", "wait [hook session_start] 10", "keys hello while it runs\\r", "wait 1 queued 10", "sleep 0.3",
                               "write go-hook \\n", "wait hello from stub 10"] + WHOLE + ["keys \\x18"], size="120x44")
    raw = open(os.path.join(LAB, "hook.log"), "rb").read().decode("utf-8", "replace")
    before, _, alt = raw.partition("\x1b[?1049h")
    alt = ANSI.sub("", alt)
    check("hook: the greeting is up while the hook runs, and says so", '"ok": false' not in out, out[-600:])
    check("hook: its report is on the TUI's own screen, with the exit code", "no database" in alt and "[hook session_start] exited 3 (continuing)" in alt and "database" not in before, alt[-300:])
    now = shown(out)
    a, b, c = now.find("READY"), now.find("exited 3"), now.find("{(o> hello while it runs")
    check("hook: under the greeting, which has the gateway's answer by then, and over the operator's line", 0 <= a < b < c, "%d %d %d" % (a, b, c))
    check("hook: nothing waits or checks any more", "waiting for" not in now and "checking" not in now, now[:1500])
    check("hook: the line reached the model once", requests(m).count("reply text") == 1, requests(m)[-300:])
    check("hook: it ran once", open(ran).read() == "x\n")
    then = int(open(os.path.join(LAB, "proj", "log-size")).read()) - m
    check("hook: the gateway is asked once it is over, and not before: it may be what starts it", "GET " not in requests(m)[:then] and "GET " in requests(m)[then:], requests(m)[:then])

    hooks("sleep %s; echo late" % NAP)
    m = stub_mark()
    text, out = drive("hook", ["wait [hook session_start] 10", "keys later\\r", "wait 1 queued 10", "keys \\x1b", "wait interrupted 10"] + WHOLE + ["keys \\x18"], size="120x44")
    now = shown(out)
    check("hook: Esc stops it", '"ok": false' not in out and "[hook session_start] interrupted" in now and sleeps(NAP) == 0, out[-600:])
    check("hook: ...and gives the line back, unsent", now.rfind("later") > now.find("interrupted") and "{(o> later\n" not in now[:now.find("interrupted")] and "reply" not in requests(m), now[-600:])
    check("hook: ...and the start goes on", "READY" in now, now[:1500])

    stub, PORT[0] = PORT[0], free_port()
    pid = os.path.join(LAB, "proj", "gw.pid")
    hooks("python3 -I %s %d > gw.log 2>&1 & echo $! > gw.pid; %s stubhoosh" % (os.path.join(HERE, "stubhoosh.py"), PORT[0], held("gw.log")))
    text, out = drive("hook", ["wait READY 20"] + WHOLE + ["keys \\x18"], size="120x44")
    PORT[0] = stub
    check("hook: a gateway that it starts is found", "READY" in shown(out) and "unreachable" not in text, shown(out)[:1500])
    if os.path.exists(pid):
        subprocess.run(["kill", open(pid).read().strip()], stderr=subprocess.DEVNULL)

    ended = os.path.join(LAB, "proj", "ended")
    for name, act, status in (("SIGTERM", "signal TERM", 143), ("a terminal that closes", "close", 129)):
        if os.path.exists(ended):
            os.remove(ended)
        hooks("sleep " + NAP, 'session_end = "echo >> ended"')
        text, out = drive("hook", ["wait [hook session_start] 10", "keys later\\r", "args sleep %s 10" % NAP, "sleep 0.3", act, "end 10"])
        last = json.loads(out.splitlines()[-1])
        check("hook: %s while it runs ends thoth, and the session_end hook has its turn" % name, last["exit"] == status and os.path.exists(ended) and sleeps(NAP) == 0, out[-300:])
    config("stub-model")


def run_probe():
    stub = PORT[0]
    go = os.path.join(LAB, "proj", "go-probe")
    PORT[0], s = slow_gateway(go + "1")
    config("stub-model")
    text, out = drive("probe", ["wait checking hoosh 10", "send /grants", "wait session grants 10", "write go-probe1 \\n", "wait READY 10"] + WHOLE + ["keys \\x18"], size="120x44")
    s.close()
    PORT[0] = stub
    now = shown(out)
    check("probe: a line entered before a slow gateway answers leaves no greeting that checks for ever", "READY" in now and "checking" not in now, now[:1500])
    check("probe: ...and the line and its answer stand under it", 0 < now.find("READY") < now.find("{(o> /grants"), now[:1500])

    PORT[0], s = slow_gateway(go + "2")
    config("stub-model")
    text, out = drive("probe", ["wait checking hoosh 10", "send /help", "wait /rewind 10", "keys \\x06", "keys model\\r", "wait find: model 10", "keys NNN", "sleep 0.3", "mark", "keys N",
                                "wait find: model 10", "sleep 0.3", "dump", "mark", "write go-probe2 \\n", "wait find: model 10"] + WHOLE + ["keys \\x18"], size="120x44")
    s.close()
    at = [re.findall(r"find: model\s+(\d+)/(\d+)", l["text"])[-1:] for l in map(json.loads, out.splitlines()) if "text" in l]
    check("probe: ...and the answer leaves a search at the match it was at", '"ok": false' not in out and len(at) == 2 and at[0] and at[0] == at[1] and at[0][0][0] != at[0][0][1], "%s %s" % (at, out[-300:]))
    PORT[0], s = slow_gateway(go + "3", later=True)
    config("stub-model")
    text, out = drive("probe", ["wait checking hoosh 10", "keys \\x10", "wait > ○ stub-model 10", "mark", "write go-probe3 \\n", "wait READY 10", "sleep 0.3", "dump", "keys \\x1b", "keys \\x18"], size="120x44")
    s.close()
    PORT[0] = stub
    now = shown(out)
    check("probe: ...and an open model picker on the screen", '"ok": false' not in out and 0 <= now.rfind("READY") < now.rfind("> ○ stub-model"), out[-900:])

    config("stub-model")
    text, out = drive("probe", ["wait Enter send 10", "send /run sleep " + NAP, "wait authorize 10", "keys y\\r\\x1b", "wait interrupted 10", "sleep 0.3"] + WHOLE + ["keys \\x18"], size="120x44")
    check("probe: an Esc right behind the Enter that approves a command stops it", "interrupted" in shown(out) and sleeps(NAP) == 0, shown(out)[-1200:])

    PORT[0], s = slow_gateway(go + "4")                 # which nobody writes: it never answers
    config("stub-model")
    text, out = drive("probe", ["wait Enter send 10", "sleep 1", "keys words\\r\\x1b", "wait interrupted 10", "keys \\x18"], size="120x44")
    s.close()
    PORT[0] = stub
    config("stub-model")
    check("probe: ...and one behind the Enter that sends a line stops the request", '"failed": false' in out, out[-400:])


def run_tui():
    # queue: typed during a tool call, entered, and read by the model after the result
    m = stub_mark()
    text, _ = drive("queue", ["wait Enter send 10", "send run: " + held("go-queue"), "wait authorize 10", "keys y\\r", "sleep 1",
                              "keys use the other branch", "keys \\r", "wait 1 queued 10", "mark", "write go-queue \\n", "wait hello from stub 15", "sleep 0.5", "keys \\x18"])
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
    text, _ = drive("stop", ["wait Enter send 10", "send slow: x", "wait working 10", "wait type to queue 10", "keys first queued\\r", "keys draft", "sleep 0.3",
                             "keys \\x1b", "wait interrupted 10", "sleep 0.5", "keys \\x18"])
    check("stop: as the turn begins the input says typing queues, before any key", "type to queue a message for the model" in text)
    check("stop: Esc stops the stream", "interrupted" in text)
    check("stop: the queue comes back to the input, before the draft", "first queued" in text and text.rfind("draft") > text.rfind("first queued"))

    # after: what waits behind a turn that calls no tool runs when it ends, in order
    m = stub_mark()
    text, _ = drive("after", ["wait Enter send 10", "send stall: %s/proj/go-after" % LAB, "wait working 10", "keys after words\\r", "keys /state\\r", "keys last words\\r",
                              "wait 3 queued 10", "write go-after \\n", "wait build   : 20", "wait hello from stub 15", "mark", "wait hello from stub 15", "sleep 0.5", "keys \\x18"])
    req = requests(m)
    check("after: the queued words ran as turns", req.count("reply text") >= 2, req[-300:])
    a, b, c = text.find("{(o> after words"), text.find("{(o> /state"), text.find("{(o> last words")
    check("after: in the order they were typed, the command among them", 0 < a < b < c, "%d %d %d" % (a, b, c))

    # ctrlc: Ctrl-C stops a turn in the TUI; at the prompt it asks first
    text, _ = drive("ctrlc", ["wait Enter send 10", "send slow: y", "wait working 10", "keys \\x03", "wait interrupted 10", "sleep 0.3",
                              "keys \\x03", "wait again to exit 10", "sleep 0.3", "keys \\x03", "sleep 1"])
    check("ctrlc: Ctrl-C stops a turn in the TUI", "interrupted" in text)
    check("ctrlc: at the prompt it asks before it leaves", "press Ctrl-C again to exit" in text)


    # broke: what the provider's error leaves, and a thought alone
    m = stub_mark()
    text, _ = drive("broke", ["wait Enter send 10", "send broke: tides", "wait What arrived is kept. 10", "sleep 0.3", "send thinkbroke: moons", "wait before an answer 10", "sleep 0.3",
                              "send thought: stars", "wait gave no answer 10", "sleep 0.3", 'send callbroke: [["list_dir", {"path": "."}]]', "wait of this step was run 10", "sleep 0.3",
                              "send hello again", "wait hello from stub 10", "sleep 0.3", "keys \\x18"], size="150x40")
    req = requests(m)
    check("broke: half an answer says who cut it off, and why", "the reply was cut off by the provider (HTTP 529): Overloaded, try later. What arrived is kept." in text)
    check("broke: a thought does not hide the reason", "the provider stopped before an answer (HTTP 529): Overloaded, try later" in text)
    check("broke: a thought alone is called one", "the model thought and gave no answer" in text)
    check("broke: a call in a round that broke is not run", "no tool call of this step was run" in text and "TOOLRESULT" not in req)
    check("broke: the conversation goes on, with nothing a provider refuses", "hello from stub" in text and "REFUSE" not in req, req[-300:])


    text, out = drive("size", ["wait Enter send 10", "sleep 0.5", "mark", "resize 100x30", "wait Enter send 10", "keys \\x18"])
    check("size: a new size at rest redraws at once", '"failed": false' in out, out[-300:])

    # ending, in the TUI
    ending("tui: SIGTERM at the prompt, twice at once as `timeout` sends it", ["signal TERM 0.0005 TERM"], 143, state="prompt", tier=None, hook="sleep 1; echo >> ended")
    ending("tui: a second SIGTERM, later, does not wait for the hook", ["signal TERM 2.5 TERM"], -15, tier=None, hook="sleep 10; echo >> ended", cut=True)
    ending("tui: ...nor does one while the hook of a /quit runs", ["keys /quit\\r", "there begun 10", "signal TERM"], -15, tier=None, hook="echo > begun; sleep 10; echo >> ended", cut=True)
    ending("tui: SIGTERM in a stream", ["signal TERM"], 143, state="stream", tier=None)
    ending("tui: SIGTERM in a tool with a slow post_tool behind it", ["signal TERM"], 143, state="tool", tier=None, more='post_tool = "sleep %s"' % NAP)
    ending("tui: SIGTERM in a /run", ["signal TERM"], 143, state="run", tier=None)
    ending("tui: a terminal that closes over a shell", ["close"], None, state="prompt", tier=None, shell=True)
    ending("tui: SIGTERM after it was stopped and continued", ["signal STOP 0.3 CONT 0.3 TERM"], 143, state="prompt", tier=None)
    run_few()
    background(None)
    text, _ = drive("background", ["send %s &" % THOTH, "args %s 10" % THOTH, "sleep 1", "send fg", "wait Enter send 10", "send hello", "wait hello from stub 10", "keys \\x18", "sleep 0.5"],
                    prog=["/bin/bash", "--norc", "--noprofile", "-i"])
    check("ending: tui: brought back from the background, it starts", "hello from stub" in text, text[-300:])
    lost(None)
    config("stub-model")

    # spent: a figure that lacks a reply is marked on the bar
    config("stub-model", RATES)
    text, _ = drive("spent", ["wait Enter send 10", "send hello", "wait $0.15  surface 10", "sleep 0.3", "send uncounted", "wait $0.15+  surface 10", "sleep 0.3",
                              "keys \\x18"], size="150x40")
    config("stub-model")
    check("spent: the bar has the whole while every reply was counted", "  tok 15  $0.15  surface" in text, text[-400:])
    check("spent: ...and at least this much after one that was not", "  tok 15+  $0.15+  surface" in text, text[-400:])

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


    # refused: the same two refusals as below, on the screen
    text, req = refused("refusedt", "", None)
    check("refused: the TUI says why it asks again, once for each, and gives every answer", seen_refused(text) == [1, 1, 0] and req.count("REFUSE") == 2 and req.count("reply text") == ASKED,
          "%s %s" % (seen_refused(text), re.findall("REFUSE.*", req)))


STRICT = json.dumps({"strict-model": {"window": 1500, "no_cache": True}})
ASKED = 7


def refused(name, conf, tier):
    """Seven questions with no tools, to a model with 4500 bytes of room; (the screen, the stub's requests)."""
    config("strict-model", "tools = false\n" + conf)
    m = stub_mark()
    steps = ["wait {(o> 10" if tier else "wait Enter send 10"]
    for k in range(ASKED):
        steps += ["send question %d %s" % (k, "so " * 200), "wait hello from stub 10", "sleep 0.3"]
    text, _ = drive(name, steps + (["keys \\x04", "wait scribe out 10"] if tier else ["sleep 0.3", "keys \\x18"]), tier=tier, size="150x50")
    config("stub-model")
    return text, requests(m)


def seen_refused(text):
    return [min(text.count("[the gateway does not take cache_control: asking again without it]"), 1), min(text.count("leaving older messages out and asking again]"), 1),
            text.count("was refused") + text.count("HTTP 4") + text.count("HTTP 5")]


def run_refused():
    for name, conf, how in (("refused1", "", "the line REPL"), ("refused2", "stream = false\n", "[hoosh].stream = false")):
        text, req = refused(name, conf, "simple")
        check("refused: %s: each refusal is asked again, and every question answered" % how,
              seen_refused(text) == [1, 1, 0] and req.count("REFUSE") == 2 and req.count("reply text") == ASKED and text.count("asking again") == 2,
              "%s %s" % (seen_refused(text), re.findall("REFUSE.*", req)))
    config("strict-model", "tools = false\n")
    m = stub_mark()
    rc, out, err = oneshot("so " * 2000)
    check("refused: a question too long by itself is asked once, and is told so", rc == 1 and not out and "the request was refused (HTTP 400): prompt is too long" in err
          and requests(m).count("REFUSE") == 1, "%d %r %r" % (rc, out[:200], err[-300:]))
    config("stub-model")


ASKING = "this model wants its own thinking back: asking again with it"


def run_think():
    call = 'send round: [["list_dir", {"path": "."}]]'
    store = os.path.join(LAB, "think.session")
    kept = '\n[session]\nfile = "%s"\n' % store
    config("deep-model", kept)
    m = stub_mark()
    text, _ = drive("think1", ["wait {(o> 10", call, "wait done 10", "send hello deep", "wait stub 10", "keys \\x04", "wait scribe out 10"], tier="simple")
    first = thoughts(requests(m))
    check("think: the line REPL", text.count(ASKING) == 1 and "HTTP 4" not in text and len(first) == 3 and "(not kept)" not in str(first), text[-600:] + str(first))
    m = stub_mark()
    text, _ = drive("think2", ["wait {(o> 10", "send hello later", "wait stub 10", "keys \\x04", "wait scribe out 10"], tier="simple")
    got = thoughts(requests(m))
    check("think: a resumed session sends what the one before it had", len(got) == 1 and len(first) == 3 and got[0][:2] == first[2] and "(not kept)" not in str(got), str(first) + str(got))
    # a turn that an older thoth left at the refusal: its rounds are kept, with none of their thinking
    raw = open(store, "rb").read()
    raw, n = re.subn(rb"THK\t\d+\n.*?\n", b"", raw, flags=re.S)
    open(store, "wb").write(raw)
    m = stub_mark()
    text, _ = drive("think3", ["wait {(o> 10", "send continue", "wait stub 10", "keys \\x04", "wait scribe out 10"], tier="simple")
    got = thoughts(requests(m))
    check("think: a store with none of it is picked up", n == 1 and len(got) == 1 and got[0][0] == "(not kept)" and got[0][1].startswith("thought"), "%d %s" % (n, got))
    config("deep-model", "stream = false\n")
    m = stub_mark()
    text, _ = drive("think4", ["wait {(o> 10", call, "wait done 10", "keys \\x04", "wait scribe out 10"], tier="simple")
    req = requests(m)
    got = thoughts(req)
    check("think: with [hoosh].stream = false", req.count("REFUSE") == 1 and len(got) == 2 and got[1][0].startswith("thought") and "HTTP 4" not in text, req[-300:] + str(got))
    config("deep-model", "\n[subagent]\nenabled = true\n")
    m = stub_mark()
    task = json.dumps({"task": 'round: [["list_dir", {"path": "."}]]'})
    text, _ = drive("think5", ["wait {(o> 10", 'send round: [["delegate", %s]]' % task, "wait authorize 10", "keys y\\r", "wait done 10", "keys \\x04", "wait scribe out 10"], tier="simple")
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
    config("stub-model", "timeout_ms = 3000")
    calls = 'callbroke: [["list_dir", {"path": "."}]]'
    cut = "the reply was cut off by the provider (HTTP 529): Overloaded, try later"
    for name, prompt, why in (("part of an answer", "broke: tides", cut), ("a whole call", calls, cut),
                              ("a thought, then the error", "thinkbroke: moons", "the provider stopped before an answer (HTTP 529): Overloaded, try later"),
                              ("a thought alone", "thought: stars", "the model thought and gave no answer"),
                              ("a gateway that closed the stream", "died: tides", "the reply was cut off: the gateway closed the stream before its end"),
                              ("a gateway that went silent", "hush: 10", "the reply was cut off: the gateway went silent")):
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


NAP = str(70000 + os.getpid() % 20000)                 # a `sleep` that is this run's own


def ending(name, act, status, state="prompt", tier="simple", shell=False, hook="echo >> ended", more="", trap=None, secs=8, cut=False):
    """Bring thoth to `state`, do `act` to it, and see how the session ended. `shell`: from an interactive shell; `trap`: a signal it is started with ignored;
    `cut`: the hook does not come to its end. `secs`: longer than thoth and the hook take on a busy machine, and shorter than all that they must not wait for."""
    ended, saved = os.path.join(LAB, "proj", "ended"), os.path.join(LAB, "session")
    for f in (ended, saved, os.path.join(LAB, "proj", "begun")):
        if os.path.exists(f):
            os.remove(f)
    config("stub-model", '[session]\nfile = "%s"\n[hooks]\nsession_end = "%s"\n%s' % (saved, hook, more))
    steps = ["wait %s 10" % ("{(o> " if tier else "Enter send"), "sleep 0.5", "send first words", "wait hello from stub 10", "sleep 0.4"]
    steps += {"prompt": [], "stream": ["send slow: tides", "there asked 10", "sleep 0.7"], "silence": ["send hush: 30", "there asked 10", "sleep 0.7"],
              "ask": ["send run: sleep " + NAP, "wait authorize 10"],
              "tool": ["send run: sleep %s; true" % NAP, "wait authorize 10", "keys y\\r", "args sleep %s 10" % NAP],
              "run": ["send /run sleep %s; true" % NAP, "wait authorize 10", "keys y\\r", "args sleep %s 10" % NAP]}[state]
    if state in ("stream", "silence"):
        at_gateway({"stream": "slow", "silence": "hush"}[state])
    argv = [THOTH] + (["--tier", tier] if tier else [])
    prog = None
    if shell:
        prog = ["/bin/bash", "--norc", "--noprofile", "-i"]
        steps.insert(0, "send " + " ".join(argv))
    elif trap:
        prog = ["/bin/sh", "-c", 'trap "" %s; exec "$@"' % trap, "sh"] + argv
    text, out = drive("ending", steps + ["mark"] + act + ([] if shell else ["end 10"]), tier=tier, prog=prog)
    if shell:
        soon(lambda: os.path.exists(ended))
    lines = [json.loads(l) for l in out.splitlines()]
    took = [l["seconds"] for l in lines if l.get("step", "").startswith("end ")]
    said = open(saved, "rb").read().decode("utf-8", "replace") if os.path.exists(saved) else ""
    want = {"stream": "slow: tides", "silence": "hush: 30", "tool": "run: sleep " + NAP, "ask": "run: sleep " + NAP}.get(state, "first words")
    left = sleeps(NAP)
    ok = os.path.exists(ended) != cut and want in said and left == 0 and (shell or lines[-1]["exit"] == status) and (not took or took[0] < secs)
    check("ending: " + name, ok, "exit %s, hook %s, saved %s, %d left, %s s" % (lines[-1]["exit"], os.path.exists(ended), want in said, left, took))
    return text


def run_ending():
    for sig, status in (("TERM", 143), ("HUP", 129)):
        for state in ("prompt", "stream", "silence", "ask", "tool", "run"):
            text = ending("SIG%s, %s" % (sig, state), ["signal " + sig], status, state=state)
            if state == "run" and sig == "TERM":
                check("ending: a /run that was ended says so", "interrupted" in text and "thoth was told to end" in text, text[-300:])
    ending("a terminal that closes, at the prompt", ["close"], 129)
    ending("a terminal that closes over a shell", ["close"], None, shell=True)
    ending("a terminal that closes over a shell, with a slow tool", ["close"], None, state="tool", shell=True)
    ending("SIGTERM twice at once, as `timeout` sends it, and a slow hook", ["signal TERM 0.0005 TERM"], 143, hook="sleep 1; echo >> ended")
    ending("a second SIGTERM, later, does not wait for the hook", ["signal TERM 2.5 TERM"], -15, hook="sleep 10; echo >> ended", cut=True)
    ending("...nor does one while the hook of a /quit runs", ["keys /quit\\r", "there begun 10", "signal TERM"], -15, hook="echo > begun; sleep 10; echo >> ended", cut=True)
    ending("...which a SIGHUP does not end", ["keys /quit\\r", "there begun 10", "signal HUP"], 129, hook="echo > begun; sleep 1.5; echo >> ended")
    ending("started with SIGHUP ignored, it stays through one", ["signal HUP", "sleep 0.7", "send more", "wait hello from stub 10", "sleep 0.3", "keys \\x04"], 0, trap="HUP")
    # what a /run started, when thoth is not the terminal's first process: the kernel's hang-up at that one's end does not reach it
    prog = ["/bin/sh", "-c", """sh -c 'echo $$ > pid; exec "$@"' sh "$@"; echo "status $?"; sleep 0.3; pgrep -xf 'sleep %s' > /dev/null && echo 'one left' || echo 'none left'""" % NAP,
            "sh", THOTH, "--tier", "simple"]
    text, _ = drive("ending", ["wait {(o> 10", "sleep 0.5", "send /run sleep %s; true" % NAP, "wait authorize 10", "keys y\\r", "args sleep %s 10" % NAP, "signal @pid TERM", "wait left 10"], prog=prog)
    check("ending: SIGTERM under a script leaves nothing a /run started", "status 143" in text and "none left" in text, text[-300:])
    # a line begun in a pipe: thoth waits for its rest inside one read
    ended = os.path.join(LAB, "proj", "ended")
    os.remove(ended)
    p = subprocess.Popen([THOTH, "--tier", "simple"], cwd=os.path.join(LAB, "proj"), env={"HOME": os.path.join(LAB, "home"), "PATH": os.environ.get("PATH", ""), "TERM": "xterm"},
                         stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    p.stdin.write(b"half a li")
    p.stdin.flush()
    time.sleep(1.5)
    p.terminate()
    try:
        rc = p.wait(10)
    except subprocess.TimeoutExpired:
        rc = None
        p.kill()
        p.wait()
    check("ending: SIGTERM with a line begun in a pipe", rc == 143 and os.path.exists(ended), "exit %s, hook %s" % (rc, os.path.exists(ended)))
    # nobody reads what thoth writes: `thoth < script | less`, left at its first page
    os.remove(ended)
    script = os.path.join(LAB, "script")
    with open(script, "w") as f:
        f.write("/help\n" * 60)
    p = subprocess.Popen([THOTH, "--tier", "simple"], cwd=os.path.join(LAB, "proj"), env={"HOME": os.path.join(LAB, "home"), "PATH": os.environ.get("PATH", ""), "TERM": "xterm"},
                         stdin=open(script), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    there = p.poll() is None
    p.terminate()
    try:
        rc = p.wait(10)
    except subprocess.TimeoutExpired:
        rc = None
        p.kill()
        p.wait()
    p.stdout.close()
    check("ending: SIGTERM while nobody reads the output", there and rc == 143 and os.path.exists(ended), "there %s, exit %s, hook %s" % (there, rc, os.path.exists(ended)))
    # half an answer (Ctrl-D hands it over without its end), Ctrl-C, and the next line is a line again
    text, _ = drive("ending", ["wait {(o> 10", "send run: sleep " + NAP, "wait authorize 10", "keys y\\x04", "sleep 0.3", "keys \\x03", "wait interrupted 10", "sleep 0.3",
                               "send hello", "wait hello from stub 10", "keys \\x04", "wait scribe out 10"], tier="simple")
    check("ending: the line after a half answer and Ctrl-C is answered", "hello from stub" in text, text[-300:])
    background("simple")
    run_fifo()
    lost("simple")
    left_behind()
    config("stub-model")


def run_few():
    """With no descriptor left for the TUI's event loop, it waits for a key in a plain read, and must not hold there what it cannot see. The limit where the
    loop is what fails is one of these; a lower one takes a signal's own descriptor, and with a higher one the loop is there."""
    config("stub-model")
    ends = []
    for n in (5, 6, 7):
        _, out = drive("few", ["wait Enter send 10", "sleep 0.5", "signal TERM", "end 10"], prog=["/bin/sh", "-c", 'ulimit -n %d; exec "$@"' % n, "sh", THOTH])
        ends.append(json.loads(out.splitlines()[-1])["exit"])
    check("ending: tui: SIGTERM with no descriptor left for its event loop", all(e in (-15, 143) for e in ends) and -15 in ends, str(ends))


def background(tier):
    """thoth as a job in the background, where a read of the terminal stops it: `kill %1` ends it in order, and it does not outlive its shell."""
    who = "" if tier else "tui: "
    cmd = " ".join([THOTH] + (["--tier", tier] if tier else []))
    shell = ["/bin/bash", "--norc", "--noprofile", "-i"]
    up = ["wait {(o> 10", "sleep 0.3"] if tier else ["args %s 10" % cmd, "sleep 1"]                # the TUI shows nothing there
    cases = [("started there", ["send %s &" % cmd] + up + ["send echo words", "sleep 0.5"], ["send kill %1"])]
    if tier:
        cases += [("with a question that came up there", ["send " + cmd, "wait {(o> 10", "sleep 0.3", "send slowrun: sleep " + NAP, "sleep 0.5", "keys \\x1a", "sleep 0.3", "send bg", "wait authorize 10", "sleep 0.5"], ["send kill %1"])]
    for name, steps, act in cases:                     # asked for in the shell: one that was missed ends with the terminal
        ended = os.path.join(LAB, "proj", "ended" + str(len(name)) + (tier or ""))
        config("stub-model", '[hooks]\nsession_end = "echo >> %s"' % ended)
        text, _ = drive("background", steps + act + ["send until test -e %s; do sleep 0.1; done; echo it is o''ver" % ended, "wait it is over 10"], prog=shell)
        check("ending: %sin the background, %s" % (who, name), "it is over" in text, text[-300:])

    if tier:                                           # the terminal stays, but on macOS with its last shell: thoth is not left to read what is typed there
        for name, before, after in (("whose shell goes", ["send " + " ".join(shell), "sleep 0.5"], ["send echo words"]), ("whose terminal has no shell left", [], ["send words"])):
            ended = "ended-" + name.split()[1]
            config("stub-model", '[hooks]\nsession_end = "echo >> %s"' % ended)
            text, _ = drive("background", before + ["send %s &" % cmd] + up + ["send echo words", "sleep 0.5", "send exit", "there %s 10" % ended] + after + ["sleep 1.5"], prog=shell)
            check("ending: in the background, " + name, os.path.exists(os.path.join(LAB, "proj", ended)) and "{(o> " in text and "ask: words" not in text, text[-300:])


def run_fifo():
    """A FIFO where thoth writes a file or reads its config: refused, or waited for until Ctrl-C or a signal."""
    pipe, conf, ended = os.path.join(LAB, "proj", "pipe"), os.path.join(LAB, "home", ".thoth", "config.cyml"), os.path.join(LAB, "proj", "ended")
    if os.path.exists(ended):
        os.remove(ended)
    config("stub-model", '[hooks]\nsession_end = "echo >> ended"')
    os.mkfifo(pipe)
    text, out = drive("fifo", ["wait {(o> 10", "send hello", "wait hello from stub 10", "send /save pipe", "wait could not open 10", "send /write pipe words", "wait authorize 10",
                               "keys y\\r", "wait write failed 10", "send /run rm %s; mkfifo %s" % (conf, conf), "wait authorize 10", "keys y\\r", "wait exit 0 10", "send /reload", "sleep 1",
                               "keys \\x03", "wait reload stopped 10", "send /reload", "sleep 1", "signal TERM", "end 10"], tier="simple")
    os.remove(pipe)
    os.remove(conf)
    last = json.loads(out.splitlines()[-1])
    check("ending: /save and /write to a pipe nobody reads", "could not open pipe" in text and "write failed: pipe" in text, text[-300:])
    check("ending: /reload of a pipe nobody writes, Ctrl-C, and SIGTERM", "config unchanged" in text and last["exit"] == 143 and os.path.exists(ended), "%s %s" % (last, text[-300:]))


def lost(tier):
    """The store's directory goes while the last turn runs: a session that ends says that the turn was not kept."""
    store = os.path.join(LAB, "store")
    os.makedirs(store, exist_ok=True)
    config("stub-model", '[session]\nfile = "%s/session"' % store)
    since = stub_mark()

    def gone():
        soon(lambda: "reply slow" in requests(since), 20)
        shutil.rmtree(store, ignore_errors=True)
        open(store + "-gone", "w").close()
    if os.path.exists(store + "-gone"):
        os.remove(store + "-gone")
    w = threading.Thread(target=gone)
    w.start()
    text, _ = drive("lost", ["wait %s 10" % ("{(o> " if tier else "Enter send"), "sleep 0.5", "send first words", "wait hello from stub 10", "sleep 0.4", "send slow: tides", "there ../store-gone 20", "sleep 0.5", "mark",
                             "signal TERM", "end 10"], tier=tier)
    w.join()
    check("ending: %sa last save that fails is said" % ("" if tier else "tui: "), ("session file: write failed" if tier else "the session file could not be written") in text, text[-300:])


def left_behind():
    """Three that no signal, or nothing at all, would end: a long file shown to a terminal nobody reads, a script that runs thoth in the background of a
    shell that goes, and the full screen ended there before its session_start hook, which owes no session_end."""
    proj, shell = os.path.join(LAB, "proj"), ["/bin/bash", "--norc", "--noprofile", "-i"]
    ended = os.path.join(proj, "ended")
    config("stub-model", '[hooks]\nsession_start = "echo >> begun"\nsession_end = "echo >> ended"')
    if os.path.exists(ended):
        os.remove(ended)
    with open(os.path.join(proj, "long.txt"), "w") as f:
        f.write("a line of a long file, and nobody reads it\n" * 3000)
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(proj)
        os.execve(THOTH, [THOTH, "--tier", "simple"], {"HOME": os.path.join(LAB, "home"), "PATH": os.environ.get("PATH", ""), "TERM": "xterm"})
    out = b""
    while b"{(o> " not in out:
        out += os.read(fd, 65536)
    os.write(fd, b"/read long.txt\r")
    time.sleep(1)
    os.kill(pid, 15)
    end = time.time() + 5
    got, st = os.waitpid(pid, os.WNOHANG)
    while got == 0 and time.time() < end:
        time.sleep(0.05)
        got, st = os.waitpid(pid, os.WNOHANG)
    if got == 0:
        os.kill(pid, 9)
        os.waitpid(pid, 0)
    os.close(fd)
    check("ending: SIGTERM while a terminal nobody reads is shown a long file", got == pid and os.waitstatus_to_exitcode(st) == 143 and os.path.exists(ended), "status %s, hook %s" % (st if got else None, os.path.exists(ended)))
    with open(os.path.join(proj, "run.sh"), "w") as f:
        f.write("%s --tier simple\ntrue\n" % THOTH)
    text, _ = drive("left", ["send " + " ".join(shell), "sleep 0.5", "send sh run.sh &", "wait {(o> 10", "sleep 0.5", "send echo words", "sleep 0.5", "send exit", "wait scribe out 10"], prog=shell)
    check("ending: in the background under a script, whose shell goes", "scribe out" in text, text[-300:])
    if not LINE:
        for name in ("begun", "ended"):
            if os.path.exists(os.path.join(proj, name)):
                os.remove(os.path.join(proj, name))
        holds = "send until grep -q '^SigBlk:.*[4-7c-f]...$' /proc/$!/status; do sleep 0.1; done; echo it w''aits"        # SIGTERM is among what it blocks
        text, _ = drive("left", ["send %s &" % THOTH, holds, "wait it waits 10", "sleep 0.5", "send kill %1; wait", "wait Exit 143 10"], prog=shell)
        ran = [name for name in ("begun", "ended") if os.path.exists(os.path.join(proj, name))]
        check("ending: tui: ended in the background before it began, it runs neither hook", "Exit 143" in text and not ran, "%s %s" % (ran, text[-300:]))


def run_hook_line():
    ran = hooks("echo x >> ran; echo no database; exit 3")
    text, _ = drive("hook", ["wait exited 3 10", "sleep 0.3", "send hello", "wait hello from stub 10", "keys \\x04", "wait scribe out 10"], tier="simple")
    a, b, c = text.find("the Librarian"), text.find("[hook session_start] exited 3 (continuing)"), text.find("{(o> ")
    check("hook: in the line REPL its report stands under the banner and over the prompt", 0 <= a < b < c and "no database" in text, "%d %d %d %s" % (a, b, c, text[:600]))
    check("hook: ...and it ran once", open(ran).read() == "x\n")
    hooks("sleep " + NAP)
    text, out = drive("hook", ["args sleep %s 10" % NAP, "keys \\x03", "wait interrupted 10", "send hello", "wait hello from stub 10", "keys \\x04", "end 10"], tier="simple")
    check("hook: ...and Ctrl-C stops it, not thoth", '"failed": false' in out and '"exit": 0' in out and sleeps(NAP) == 0, out[-500:])
    ask = 'round: [["list_dir", {"path": "."}]]'
    hooks("echo no database; exit 3", 'session_end = "echo not saved; exit 4"\npost_tool = "echo lint says no; exit 9"')
    rc, out, err = oneshot(ask)
    check("hook: one-shot, each that fails says so on stderr, and the answer is alone on stdout",
          rc == 0 and out.strip() == "done" and all(w in err for w in ("no database", "[hook session_start] exited 3 (continuing)", "lint says no",
          "[hook post_tool] exited 9 (continuing)", "not saved", "[hook session_end] exited 4")), "%d %r %r" % (rc, out[-200:], err[-600:]))
    hooks("echo all well", 'pre_tool = "echo not here; exit 3"\npost_tool = "echo linted"')
    rc, out, err = oneshot(ask)
    check("hook: ...one that blocks a call says which and why, and one that did its work says nothing",
          "[hook pre_tool] not here" in err and "[hook pre_tool] BLOCKED list_dir (exit 3)" in err and "all well" not in err and "linted" not in err, repr(err[-600:]))
    config("stub-model")


RATES = "\n[pricing.stub-model]\ninput = 10000000\noutput = 10000000\n"                      # every counted reply is 15 tokens and $0.15


def run_spent():
    """What a script is told of a turn's tokens and cost: the whole, or no figure and how many replies it lacks."""
    policy = os.path.join(LAB, "policy.toml")
    with open(policy, "w") as f:
        f.write('[agent."thoth"]\nallow = ["thoth_delegate"]\ndeny = []\n')
    more = RATES + '\n[subagent]\nenabled = true\n\n[tron]\npolicy = "%s"\n' % policy
    config("stub-model", more)
    tools = '[["list_dir", {"path": "."}]]'
    child = lambda t: "round: [[\"delegate\", %s]]" % json.dumps({"task": t})                  # noqa: E731
    for name, prompt, want in (("two replies, both counted", "round: " + tools, (30, "$0.30", None)),
                               ("one of the two not", "uncounted round: " + tools, (None, None, 1)),
                               ("a delegate's, all counted", child("round: " + tools), (60, "$0.60", None)),
                               ("one of a delegate's not", child("uncounted round: " + tools), (None, None, 1)),
                               ("the only reply not", "uncounted", (None, None, 1))):
        rc, out, err = oneshot("--json", prompt)
        d = json.loads(out) if out else {}
        check("spent: %s: --json" % name, rc == 0 and (d.get("tokens"), d.get("cost"), d.get("uncounted")) == want, "%d %r %r" % (rc, out[-300:], err[-200:]))
        rc, out, err = oneshot("--events", prompt)
        d = json.loads(out.splitlines()[-1]) if out else {}
        check("spent: %s: --events" % name, rc == 0 and d.get("event") == "turn_end" and (d.get("tokens"), d.get("uncounted")) == (want[0], want[2]), out[-300:])
    rc, out, err = oneshot("--events", "broke: tides")
    d = json.loads(out.splitlines()[-1]) if out else {}
    check("spent: a reply that broke off is one with no count", rc == 1 and d.get("ok") is False and d.get("uncounted") == 1 and "tokens" not in d, out[-300:])
    config("stub-model", "max_iters = 1\n" + more)
    rc, out, err = oneshot("--json", child("uncounted round: " + tools))
    d = json.loads(out) if out else {}
    check("spent: a turn thoth stopped is held to the same", rc == 1 and d.get("stopped") == "iterations" and d.get("uncounted") == 1 and "tokens" not in d and "cost" not in d, out[-300:])
    # the line REPL: /context, and a threshold that replies with no count cannot reach
    config("stub-model", "compact_at = 50\n" + RATES)
    for word, says in (("hello", "  tokens  : 120 this session — auto-compact at 50\n"),
                       ("uncounted", "  tokens  : none counted this session — 7 uncounted response(s) omitted — auto-compact at 50, which they do not count toward\n")):
        text, _ = drive("spent-" + word, ["wait {(o> 10"] + ["send " + word, "wait hello from stub 10"] * 7 +
                        ["send /context", "wait cache   : 10", "send /state", "wait build   : 20", "keys \\x04", "wait scribe out 10"], tier="simple", size="200x40")
        check("spent: /context after seven of `%s`" % word, says in text, text[-1500:])
        if word == "hello":
            check("spent: the auto-compact names the number it held to the threshold", "[auto-compact: 75 tokens this session, [hoosh].compact_at is 50 " in text, text[-1500:])
        else:
            check("spent: ...none was compacted, and the cache row does not say nothing was sent",
                  "[auto-compact" not in text and "cache   : no reply so far came with a count of its input\n" in text, text[-1500:])
            check("spent: /state does not advise a price that is there", "  cost    : (none yet) — 7 uncounted response(s) omitted\n" in text, text[-1500:])
    config("stub-model")


def run_dropped():
    """closed, 0.63.2: the policy lets every command run, so a deny list is all that holds one back."""
    conf = os.path.join(LAB, "home", ".thoth", "config.cyml")
    was = open(conf).read()
    pol = os.path.join(LAB, "home", ".thoth", "p.toml")
    with open(pol, "w") as f:
        f.write('[agent."thoth"]\nallow = ["*"]\n')
    proj = os.path.join(LAB, "proj", ".thoth", "config.cyml")
    os.makedirs(os.path.dirname(proj), exist_ok=True)

    def own(deny):
        config("stub-model", '[tron]\npolicy = "%s"' % pol)
        with open(conf, "a") as f:
            f.write("deny = [%s]\n" % deny)

    def ran(name):
        rc, out, err = oneshot("run: touch " + name)
        return os.path.exists(os.path.join(LAB, "proj", name)), rc, err

    own('"*zq-one*", "*zq-two*"')
    check("closed: a deny list holds, and what it does not name runs", ran("zq-one")[0] is False and ran("zq-free")[0] is True)
    own('"*zq-one*" "*zq-two*"')
    there, rc, err = ran("zq-one")
    check("closed: with a comma lost in it no turn runs", not there and rc == 1 and "a comma is missing in the list; thoth is unconfigured" in err, "%r %d %r" % (there, rc, err[-300:]))
    own('"*zq-one*"')
    with open(proj, "w") as f:
        f.write('[shell]\ndeny = ["*zq-three*", "*zq-four*" "*zq-five*"]\n')
    there, rc, err = ran("zq-three")
    check("closed: a comma lost in a project's: it is named, and the rest of its list holds",
          not there and rc == 0 and ".thoth/config.cyml, line 2: a comma is missing in the list; only what can be read of it is in use" in err, "%r %d %r" % (there, rc, err[-300:]))
    if os.geteuid() != 0:
        os.chmod(proj, 0)
        there, rc, err = ran("zq-one")
        check("closed: a project's that may not be read is named, and one's own holds", not there and rc == 0 and ".thoth/config.cyml could not be read; ignored" in err, "%r %d %r" % (there, rc, err[-300:]))
        os.chmod(proj, 0o600)
    shutil.rmtree(os.path.dirname(proj))
    with open(conf, "w") as f:
        f.write(was)


def run_piped():
    """The line REPL with no terminal: what a pipe or a file has is run line by line, and the end of it ends thoth, with a place to print or without."""
    config("stub-model")
    lines = os.path.join(LAB, "proj", "lines")
    with open(lines, "w") as f:
        f.write("/help\nhello\n")
    for name, how in (("a pipe", "cat lines | %s"), ("a file", "%s < lines"), ("no stdout", "cat lines | %s >&-"), ("no stdout and no stderr", "%s < lines >&- 2>&-"),
                      ("nothing to read", "%s < /dev/null")):
        before = stub_mark()
        try:
            p = subprocess.run(["/bin/sh", "-c", how % (THOTH + " --tier simple")], cwd=os.path.join(LAB, "proj"), stdin=subprocess.DEVNULL, capture_output=True, text=True,
                               env={"HOME": os.path.join(LAB, "home"), "PATH": os.environ.get("PATH", ""), "TERM": "xterm"}, timeout=20)
            rc, out = p.returncode, p.stdout
        except subprocess.TimeoutExpired as e:
            rc, out = None, (e.stdout or b"").decode("utf-8", "replace")
        asked = requests(before).count("POST ") if "lines" in how else 1
        check("repl: from %s, each line is run and thoth ends" % name, rc == 0 and asked == 1 and (">&-" in how or "null" in how or "hello from stub" in out),
              "%s, %d asked, %r" % (rc, asked, out[-200:]))


def run_line():
    run_script()
    run_piped()
    run_hook_line()
    run_spent()
    run_think()
    run_ending()
    run_refused()

    # repl: the line tier, all macOS has
    at_gateway("slow")
    text, _ = drive("repl", ["wait {(o> 10", "send slow: z", "there asked 10", "sleep 0.7", "keys \\x03", "wait interrupted 10",
                             "send run: sleep " + NAP, "wait authorize 10", "keys y\\r", "args sleep %s 10" % NAP, "keys \\x03", "wait interrupted 10",
                             "send /run sleep " + NAP, "wait authorize 10", "keys \\x03", "wait denied 10", "sleep 0.3",
                             "keys \\x03", "wait again to exit 10", "sleep 0.2", "keys \\x03", "wait scribe out 10"], tier="simple")
    check("repl: Ctrl-C stops a stream and thoth stays", text.count("interrupted") >= 2 and "scribe out" in text)
    check("repl: Ctrl-C stops a running command", "interrupted by the operator - killed" in text)
    check("repl: Ctrl-C at an approval prompt refuses", "denied. nothing ran." in text)
    check("repl: Ctrl-C twice at the prompt leaves", "press Ctrl-C again to exit" in text and "scribe out" in text)
    check("repl: the command it ran is not left", sleeps(NAP) == 0)
    text, _ = drive("repl", ["wait {(o> 10", "send /run exec sh -ic 'kill -9 $$'", "wait authorize 10", "keys y\\r", "wait no exit status 10", "send hello", "wait hello from stub 10",
                             "keys \\x04", "wait scribe out 10"], tier="simple")
    check("repl: a /run that took the terminal for itself and died leaves it to thoth", "hello from stub" in text and "scribe out" in text, text[-300:])

    # closed
    if os.geteuid() != 0:                              # root reads it all the same
        conf = os.path.join(LAB, "home", ".thoth", "config.cyml")
        text, _ = drive("closed", ["wait {(o> 10", "send /run chmod 000 " + conf, "wait authorize 10", "keys y\\r", "wait exit 0 10", "send /reload", "wait stays in use 10",
                                   "send hello", "wait hello from stub 10", "keys \\x04", "wait scribe out 10"], tier="simple")
        check("closed: /reload names it and keeps what was loaded", "reload failed" in text and "config.cyml could not be read" in text and "nothing to reload" not in text)
        rc, out, err = oneshot("hello")
        os.chmod(conf, 0o600)
        check("closed: a start names it, and no turn runs", rc == 1 and not out and "config.cyml could not be read" in err, "%d %r %r" % (rc, out[:200], err[-300:]))
    run_dropped()

    # jobs
    bg = 'round: [["shell", {"command": "echo tick 1; %s; echo tick 4", "background": true}]]' % held("go-job")
    text, _ = drive("jobs", ["wait {(o> 10", "send " + bg, "wait authorize 10", "keys y\\r", "wait done 15",
                             "send /jobs", "wait background jobs 10", "sleep 0.3", "write go-job \\n",
                             'send round: [["shell_job", {"id": 1, "wait": 20}]]', "wait exit 0 after 25",
                             'send round: [["shell", {"command": "sleep %s", "background": true}]]' % NAP, "wait authorize 10", "keys y\\r", "wait done 10",
                             "send /jobs stop 2", "wait stopped job 2 10",
                             'send round: [["shell", {"command": "sleep 3; echo slept", "timeout": 1}]]', "wait authorize 10", "keys y\\r", "wait done 10",
                             'send round: [["shell", {"command": "sleep %s", "background": true}]]' % NAP, "wait authorize 10", "keys y\\r", "wait done 10",
                             "keys \\x04", "wait scribe out 10"], tier="simple")
    check("jobs: a background job's first look has its first output", "tick 1" in text and re.search(r"\(job 1: running for [2-9] s", text) is not None)
    check("jobs: /jobs lists it", re.search(r"\n  1  running  \d+ s", text) is not None)
    check("jobs: a wait reads the rest and its end", "tick 4" in text and "(job 1: exit 0 after" in text)
    check("jobs: /jobs stop ends one", "stopped job 2." in text)
    check("jobs: a timeout asked for holds", "timed out after 1000 ms" in text)
    check("jobs: the session's end stops what runs, and says so", "stopped 1 background job(s) with the session" in text)
    check("jobs: neither of the two that it stopped is left", soon(lambda: sleeps(NAP) == 0))


if __name__ == "__main__":
    sys.exit(main())
