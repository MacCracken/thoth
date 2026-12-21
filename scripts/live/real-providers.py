#!/usr/bin/env python3
"""real-providers — thoth's agentic turn against the real model APIs, through a private hoosh.
  real-providers.py [--thoth BIN] [--hoosh BIN] [--daimon BIN] [--only a,b] [MODEL ...]
Costs money: a few cents for the default models. Keys come from AGNOS_KEY_FILE (default ~/.ssh/.api_keys, a shell file that sets
OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY). A shell sources it and becomes hoosh, so a key is only ever in that process's
environment: this script never reads one, and none reaches a command line, a log or thoth. The labs live under /var/tmp and go at the end;
--keep leaves them. Scenarios run side by side, each with its own HOME and project. Exit 1 when any failed.
A provider that refuses for its own reasons (no credit, a retired model) is named as such, not counted as thoth's failure.
"""
import argparse, concurrent.futures as cf, json, os, shutil, signal, socket, subprocess, sys, tempfile, time, urllib.request

PROVIDERS = (("OpenAi", "OPENAI_API_KEY", '"gpt-*", "o3*", "o4*"'), ("Anthropic", "ANTHROPIC_API_KEY", '"claude-*"'), ("Google", "GEMINI_API_KEY", '"gemini-*"'))
DEFAULT_MODELS = ["claude-haiku-5-5", "gpt-5.4-mini", "gpt-4.1-mini", "gemini-3.5-flash"]
THEIRS = ("credits are depleted", "exceeded your current quota", "insufficient_quota", "was retired", "HTTP 429", "HTTP 402", "HTTP 529")


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close()
    return p


class Lab:
    def __init__(self, root, thoth, hoosh_url, model, name, extra=""):
        self.dir = os.path.join(root, model, name); self.home = self.dir + "/home"; self.proj = self.dir + "/proj"; self.thoth = thoth; self.model = model
        os.makedirs(self.home + "/.thoth"); os.makedirs(self.proj + "/src")
        self.put(self.home + "/.thoth/p.toml", '[agent."thoth"]\nallow = ["*"]\n')
        head, _, tail = extra.partition("--\n")          # keys of [hoosh] first, then whole tables
        self.put(self.home + "/.thoth/config.cyml", '[hoosh]\nurl = "%s"\nmodel = "%s"\ntimeout_ms = 90000\n%s\n[tron]\npolicy = "%s/.thoth/p.toml"\n[edit]\nenabled = true\n[shell]\nenabled = true\n%s' % (hoosh_url, model, head, self.home, tail))
        self.put(self.proj + "/README.md", "# demo\nThe build word is heliotrope.\n")
        self.put(self.proj + "/src/a.py", "def add(a, b):\n    return a - b\n"); self.put(self.proj + "/src/b.py", "SECRET_NUMBER = 7341\n")

    def put(self, path, text):
        with open(path, "w", encoding="utf-8") as f: f.write(text)

    def get(self, rel):
        try:
            with open(os.path.join(self.proj, rel), encoding="utf-8", errors="replace") as f: return f.read()
        except OSError: return ""

    def log(self):
        try:
            with open(self.dir + "/log", encoding="utf-8", errors="replace") as f: return f.read()
        except OSError: return ""

    def run(self, args, stdin=None):
        kw = {"stdin": subprocess.DEVNULL} if stdin is None else {"input": stdin}
        env = {"HOME": self.home, "PWD": self.proj, "PATH": "/usr/bin:/bin", "TERM": "dumb", "LANG": "C.UTF-8"}
        r = subprocess.run([self.thoth] + args, cwd=self.proj, env=env, capture_output=True, text=True, errors="replace", timeout=170, **kw)
        self.put(self.dir + "/out", r.stdout); self.put(self.dir + "/err", r.stderr)
        return r


def reply(r):
    for line in r.stdout.splitlines():
        try: d = json.loads(line)
        except ValueError: continue
        if isinstance(d, dict) and d.get("type", d.get("event")) == "response": return d.get("text", "")
    return ""


def cached(log):
    """The share of the input, in percent, that the provider read from its cache, after the first request."""
    q = [dict(p.split("=", 1) for p in line.split() if "=" in p) for line in log.splitlines() if "event=usage" in line][1:]
    return 100 * sum(int(x["cached"]) for x in q) // max(1, sum(int(x["input"]) for x in q))


WORDS = ("heron", "basalt", "quince", "lantern", "sorrel", "gannet", "ochre", "thimble")
BOTH = "What is the build word in README.md and the value of SECRET_NUMBER in the src folder? Use your tools. Answer with both."
# name: (config, what to run, whether it worked)
SCENARIOS = {
    "plain": ("", lambda l: l.run(["--json", "Reply with exactly the word: pong"]), lambda l, r: "pong" in r.stdout.lower() and '"tokens"' in r.stdout),
    "loop": ("", lambda l: l.run(["--events", BOTH]), lambda l, r: "heliotrope" in reply(r) and "7341" in reply(r)),
    "blocking": ("stream = false", lambda l: l.run([BOTH]), lambda l, r: "heliotrope" in r.stdout and "7341" in r.stdout),
    "reasoning": ('reasoning = "high"', lambda l: l.run(["--events", BOTH]), lambda l, r: "heliotrope" in reply(r) and "7341" in reply(r)),
    "reasoning-max": ('reasoning = "max"', lambda l: l.run(["--json", "Reply with exactly the word: pong"]), lambda l, r: "pong" in r.stdout.lower()),
    "edit": ("", lambda l: l.run(["add in src/a.py is wrong. Fix it with the edit tool, then prove it with python3 through the shell tool."]), lambda l, r: "a + b" in l.get("src/a.py")),
    # a turn's work stays (0.58.0): the second turn knows the file, another model does too, and a turn of more than the window holds ends in its answer
    "follow-up": ("", lambda l: (l.put(l.proj + "/src/p.py", "def area(w, h):\n    return w + h\n"), l.put(l.proj + "/src/q.py", "def is_even(n):\n    return n % 2 == 1\n"),
                                 l.run(["--tier=simple"], "Read src/p.py and src/q.py. Each has one bug. Fix only the one in src/p.py for now, and say what the other is.\nNow fix the other one.\n/quit\n"))[2],
                  lambda l, r: "w * h" in l.get("src/p.py") and ("== 0" in l.get("src/q.py") or "not n % 2" in l.get("src/q.py")) and "read_file" not in r.stdout.split("Now fix the other one")[-1]),
    "switch": ("", lambda l: l.run(["--tier=simple"], "Read src/b.py with your tool. Reply only: ok\n/model %s\nWhat number was in that file? Answer from what you have, with no tool.\n/quit\n" % ("gpt-5.4-mini" if l.model.startswith("claude") else "claude-haiku-5-5")),
               lambda l, r: "7341" in r.stdout.split("/chat/completions")[-1]),
    "long-turn": ("context_tokens = 16000\nmax_iters = 40", lambda l: ([l.put(l.proj + "/src/part%d.txt" % k, "filler line, of no interest to anyone at all\n" * (90 + 11 * k) + "CODE: %s\n" % w + "filler line, of no interest to anyone at all\n" * (170 - 11 * k)) for k, w in enumerate(WORDS, 1)],
                  l.run(["--logs", l.dir + "/log", "Each of src/part1.txt to src/part8.txt has a line CODE: <word> somewhere in it. Read each file whole with read_file, one file a round. Then list the eight words in order."]))[1],
                  # thoth's part is that the turn ends in an answer with nothing refused. Whether a small model reads again for all eight is its own
                  lambda l, r: r.returncode == 0 and sum(w in r.stdout for w in WORDS) >= 2 and "context_fit" in l.log() and "context_refused" not in l.log()),
    # the front of the requests holds still (0.59.0), so the provider has read most of each before: its own count, from thoth's log
    "cache": ("", lambda l: l.run(["--tier=simple", "--logs", l.dir + "/log"], "Read README.md with your tool. Reply only: ok\nRead src/a.py with your tool. Reply only: ok\nCreate src/new.py holding the line X = 1, with create_file. Reply only: ok\nRead src/b.py with your tool and tell me the number.\n/context\n/quit\n"),
              lambda l, r: "7341" in r.stdout and cached(l.log()) >= 50),
    "long-file": ("", lambda l: (l.put(l.proj + "/src/table.py", "".join("ROW_%d = %d  # one row of a long table, padded out\n" % (k, k * 7919 % 100003) for k in range(1, 4001))), l.run(["--events", "What is the value of the assignment on line 3210 of src/table.py? Answer with the number."]))[1], lambda l, r: str(3210 * 7919 % 100003) in reply(r)),
    "rename": ("", lambda l: (l.put(l.proj + "/src/c.py", "".join("def f%d(old_name):\n    return old_name + %d\n\n" % (k, k) for k in range(12))), l.run(["Rename old_name to new_name everywhere in src/c.py with the edit tool."]))[1], lambda l, r: "old_name" not in l.get("src/c.py") and l.get("src/c.py").count("new_name") == 24),
    "big-file": ("max_tokens = 16000", lambda l: l.run(["Create src/t.py holding a dict SQUARES of every integer from 0 to 499 to its square, one literal entry a line, written out, no loop. One create_file call."]), lambda l, r: l.get("src/t.py").count("\n") > 480),
    "cut-call": ("max_tokens = 700", lambda l: l.run(["Create src/n.txt with the numbers 1 to 3000, one a line, written out in full, with create_file."]), lambda l, r: "HTTP 400" not in r.stderr and "HTTP error" not in r.stderr),
    "session": ("", lambda l: l.run(["--tier=simple"], "Remember this word: marigold. Reply ok.\nRead src/b.py with your tool and tell me the number.\nWhat word did I ask you to remember, and what was the number?\n/quit\n"), lambda l, r: "marigold" in r.stdout.split("What word did I ask")[-1] and "7341" in r.stdout),
    "compact": ("", lambda l: l.run(["--tier=simple"], "The codename is BLUE HERON. Reply ok.\nThe database port is 5544. Reply ok.\nThe owner is Ada. Reply ok.\nThe city is Porto. Reply ok.\n/compact 2\nWhat are the codename and the database port? One line.\n/quit\n"), lambda l, r: "HERON" in r.stdout.split("What are the codename")[-1].upper() and "5544" in r.stdout.split("What are the codename")[-1]),
    "delegate": ("--\n[subagent]\nenabled = true\n", lambda l: l.run(["--events", "Use the delegate tool to have a child find the value of SECRET_NUMBER in the src folder, then tell me the number."]), lambda l, r: '"delegate"' in r.stdout and "7341" in reply(r)),
    "accents": ("", lambda l: l.run(["--tier=simple"], "Create the file src/\u00e9t\u00e9.txt containing exactly: caf\u00e9 na\u00efve \u20ac5\n/quit\n"), lambda l, r: "caf\u00e9 na\u00efve \u20ac5" in l.get("src/\u00e9t\u00e9.txt")),
    "mcp": ("--\n[daimon]\nurl = \"@DAIMON@\"\n", lambda l: l.run(["--events", "Call the libro_verify tool once and say in one sentence what it returned."]), lambda l, r: '"libro_verify"' in r.stdout and reply(r) != ""),
}


def main():
    repo = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--thoth", default=repo + "/build/thoth"); ap.add_argument("--hoosh", default=os.path.dirname(repo) + "/hoosh/build/hoosh")
    ap.add_argument("--daimon", default=""); ap.add_argument("--only", default=""); ap.add_argument("--keep", action="store_true"); ap.add_argument("models", nargs="*")
    a = ap.parse_args()
    names = [n for n in (a.only.split(",") if a.only else SCENARIOS) if n]
    unknown = [n for n in names if n not in SCENARIOS]
    if unknown: ap.error("no such scenario: %s (have: %s)" % (", ".join(unknown), ", ".join(SCENARIOS)))
    if not a.daimon and "mcp" in names: names.remove("mcp")
    keyfile = os.environ.get("AGNOS_KEY_FILE", os.path.expanduser("~/.ssh/.api_keys"))
    root = tempfile.mkdtemp(prefix="thoth-real-", dir="/var/tmp"); procs = []
    hp, dp = free_port(), free_port()
    with open(root + "/hoosh.cyml", "w") as f:
        f.write("[server]\nport = %d\nhealth_check_interval_secs = 0\n\n[[budgets]]\nname = \"default\"\ncapacity = 4000000\n" % hp)
        for kind, key, models in PROVIDERS: f.write('\n[[providers]]\ntype = "%s"\napi_key = "$%s"\npriority = 10\nmodels = [%s]\n' % (kind, key, models))
    keys = " ".join(k for _, k, _ in PROVIDERS)
    try:
        with open(root + "/hoosh.log", "w") as log:
            procs.append(subprocess.Popen(["/bin/sh", "-c", '. "$1" >/dev/null 2>&1; export %s; exec "$2" serve --config "$3"' % keys, "sh", keyfile, a.hoosh, root + "/hoosh.cyml"], cwd=root, stdin=subprocess.DEVNULL, stdout=log, stderr=log, env={"HOME": root, "PATH": "/usr/bin:/bin"}))
        waits = ["http://127.0.0.1:%d/v1/health" % hp]
        if a.daimon:
            with open(root + "/daimon.log", "w") as log:
                procs.append(subprocess.Popen([a.daimon, "serve", str(dp), "--data-dir", root + "/daimon"], cwd=root, stdin=subprocess.DEVNULL, stdout=log, stderr=log, env={"HOME": root, "PATH": "/usr/bin:/bin"}))
            waits.append("http://127.0.0.1:%d/v1/mcp/tools" % dp)
        for url in waits:
            for _ in range(100):
                try: urllib.request.urlopen(url, timeout=1).read(); break
                except OSError: time.sleep(0.1)
            else: print("real-providers: nothing answered at " + url); return 1

        def one(job):
            model, name = job; extra, go, good = SCENARIOS[name]; t0 = time.time()
            lab = Lab(root + "/labs", a.thoth, "http://127.0.0.1:%d" % hp, model, name, extra.replace("@DAIMON@", "http://127.0.0.1:%d" % dp))
            try: r = go(lab)
            except subprocess.TimeoutExpired: return model, name, "FAIL", time.time() - t0, "no end in 170 s"
            said = " ".join((r.stderr + " " + r.stdout[-400:]).split()); dt = time.time() - t0
            theirs = any(t in said for t in THEIRS)
            if good(lab, r) and not (theirs and r.returncode): return model, name, "ok", dt, ""
            return model, name, "theirs" if theirs else "FAIL", dt, "rc=%d %s" % (r.returncode, said[:240])

        failed = 0
        with cf.ThreadPoolExecutor(9) as ex:
            for model, name, verdict, dt, why in ex.map(one, [(m, n) for m in (a.models or DEFAULT_MODELS) for n in names]):
                failed += verdict == "FAIL"; print("%-6s %-22s %-14s %5.1fs %s" % (verdict, model, name, dt, why), flush=True)
        print("%d failed" % failed)
        return 1 if failed else 0
    finally:
        for p in procs:
            p.send_signal(signal.SIGTERM)
            try: p.wait(5)
            except subprocess.TimeoutExpired: p.kill()
        if a.keep: print("kept: " + root)
        else: shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
