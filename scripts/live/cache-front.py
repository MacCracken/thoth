#!/usr/bin/env python3
"""cache-front — does the front of thoth's requests hold still? thoth and a real hoosh, in front of a stand-in for Anthropic that keeps a
prompt cache by its published rules, a character to a token: a cached front is found only at a breakpoint or up to 20 blocks before one, a
request may have four breakpoints, and nothing under 512 tokens is kept.

  cache-front.py [--thoth BIN] [--hoosh BIN]

No key, no cost, no network. Each conversation has its own HOME and project under /var/tmp, removed at the end. Exit 1 when a check failed.
The model does as the last question says: `read: <path>`, `make: <path>` (a new file, so another project map), `wide: <n> <path>` (n calls in one
round), and otherwise it answers. thoth asks for whole replies here: before 2.13.4, hoosh streams from Anthropic over TLS alone. The models named deep-* are of
another provider, one that thinks, streams, and refuses a call that comes back without the thinking before it: asked for that, thoth moves the front once.
"""
import argparse, concurrent.futures as cf, http.server, json, os, shutil, socket, socketserver, subprocess, sys, tempfile, threading, time, urllib.request

FAILS = []


def check(ok, what):
    print(("  ok   " if ok else "  FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


class Provider(http.server.BaseHTTPRequestHandler):
    """One conversation's provider: the model name picks its log and its cache."""
    protocol_version = "HTTP/1.0"
    seen = {}                       # model -> [{"total", "read", "write", "marks", "why"}]
    kept = {}                       # model -> the fronts written so far
    lock = threading.Lock()

    def log_message(self, *a):
        pass

    def do_GET(self):
        self.send_error(404)

    @staticmethod
    def blocks(doc):
        """The prompt as it is read: tools, system, messages; each block with whether a breakpoint is on it."""
        parts = [dict(t) for t in doc.get("tools", [])]
        system = doc.get("system", [])
        parts += [{"type": "text", "text": system}] if isinstance(system, str) else system
        for m in doc["messages"]:
            c = m["content"]
            parts += [dict(p, role=m["role"]) for p in ([{"type": "text", "text": c}] if isinstance(c, str) else c)]
        out = []
        for p in parts:
            p = dict(p)
            mark = p.pop("cache_control", None)
            if mark and p.get("type") == "text" and not p["text"].strip():
                raise ValueError("cache_control cannot be set for empty text blocks")
            out.append((json.dumps(p, sort_keys=True), bool(mark)))
        marks = sum(m for _, m in out) + bool(doc.get("cache_control"))
        if marks > 4:
            raise ValueError("A maximum of 4 blocks with cache_control may be provided. Found %d." % marks)
        if doc["messages"][0]["role"] != "user":
            raise ValueError("messages: first message must use the \"user\" role")
        if doc.get("cache_control"):
            out[-1] = (out[-1][0], True)
        return out, marks

    def do_POST(self):
        doc = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
        model = doc["model"]
        if model.startswith("deep-"):
            return self.deep(doc, model)
        with self.lock:
            log, kept = Provider.seen.setdefault(model, []), Provider.kept.setdefault(model, set())
            try:
                blocks, marks = self.blocks(doc)
            except ValueError as e:
                log.append({"why": str(e)})
                return self.answer(400, {"type": "error", "error": {"type": "invalid_request_error", "message": str(e)}})
            ends, text = [], ""
            for b, _ in blocks:
                text += b
                ends.append(len(text))
            read = 0
            for i, (_, mark) in enumerate(blocks):
                if mark:
                    for j in range(i, max(-1, i - 20), -1):
                        if text[:ends[j]] in kept:
                            read = max(read, ends[j])
                            break
            upto = max([ends[i] for i, (_, m) in enumerate(blocks) if m] or [0])
            kept.update(text[:ends[i]] for i, (_, m) in enumerate(blocks) if m and ends[i] >= 512)
            write = max(0, upto - read)
            log.append({"total": len(text), "read": read, "write": write, "marks": marks, "why": ""})
        usage = {"input_tokens": len(text) - read - write, "cache_creation_input_tokens": write, "cache_read_input_tokens": read, "output_tokens": 7}
        n = len(log)
        last = doc["messages"][-1]
        ask = last["content"] if isinstance(last["content"], str) else "".join(p.get("text", "") for p in last["content"])
        calls = []
        if ask.startswith("read: "):
            calls = [("read_file", {"path": ask[6:].strip()})]
        elif ask.startswith("make: "):
            calls = [("create_file", {"path": ask[6:].strip(), "content": "made\n"})]
        elif ask.startswith("wide: "):
            k, path = ask[6:].split()
            calls = [("read_file", {"path": path})] * int(k)
        if calls:
            content = [{"type": "tool_use", "id": "toolu_%d_%d" % (n, k), "name": c[0], "input": c[1]} for k, c in enumerate(calls)]
        else:
            content = [{"type": "text", "text": "answer number %d" % n}]
        self.answer(200, {"content": content, "stop_reason": "tool_use" if calls else "end_turn", "usage": usage})

    def deep(self, doc, model):
        """The other provider: what each request repeats of the one before it, and a refusal of a call without its thinking (Moonshot's rule)."""
        with self.lock:
            log = Provider.seen.setdefault(model, [])
            lacks = [m for m in doc["messages"] if m.get("tool_calls") and not (m.get("reasoning_content") or "").strip()]
            if lacks:
                log.append({"why": "thinking"})
                return self.answer(400, {"error": {"message": "thinking is enabled but reasoning_content is missing in assistant tool call message", "type": "invalid_request_error"}})
            text = json.dumps(doc["messages"], ensure_ascii=False)[:-1]
            was = next((q["text"] for q in log[::-1] if "text" in q), "")
            log.append({"why": "", "text": text, "total": len(text), "read": len(os.path.commonprefix([was, text])), "held": text.startswith(was),
                        "bare": sum(m["role"] == "assistant" and not m.get("reasoning_content") for m in doc["messages"])})
            n = len(log)
        ask = doc["messages"][-1]
        ask = ask["content"] if ask["role"] == "user" else ""
        deltas = [{"reasoning_content": "thought %d. " % n + "I weigh it. " * 40}]
        if ask.startswith("read: "):
            deltas += [{"tool_calls": [{"index": 0, "id": "call_%d" % n, "type": "function", "function": {"name": "read_file", "arguments": json.dumps({"path": ask[6:].strip()})}}]}]
        else:
            deltas += [{"content": "answer number %d" % n}]
        out = [{"choices": [{"index": 0, "delta": d, "finish_reason": None}]} for d in deltas]
        out += [{"choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls" if len(deltas[1]) and "tool_calls" in deltas[1] else "stop"}]}]
        raw = "".join("data: %s\n\n" % json.dumps(dict(o, id="x", object="chat.completion.chunk", model=model)) for o in out).encode() + b"data: [DONE]\n\n"
        self.answer(200, raw, "text/event-stream")

    def answer(self, code, obj, kind="application/json"):
        raw = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


class Server(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close()
    return p


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def talk(root, thoth, url, name, lines, extra="", args=None):
    """One conversation in the line REPL (or one-shot, with `args`). Returns what it printed and what the provider saw."""
    home, proj, model = root + "/" + name + "/home", root + "/" + name + "/proj", name if name.startswith("deep-") else "claude-" + name
    put(home + "/.thoth/p.toml", '[agent."thoth"]\nallow = ["*"]\n')
    put(home + "/.thoth/config.cyml", '[hoosh]\nurl = "%s"\nmodel = "%s"\nstream = %s\n%s\n[tron]\npolicy = "%s/.thoth/p.toml"\n[edit]\nenabled = true\n[memory]\nenabled = true\n'
        % (url, model, "true" if name.startswith("deep-") else "false", extra, home))
    put(proj + "/AGENTS.md", "Always write plainly.\n")
    put(proj + "/a.txt", "".join("line %d of the file a\n" % k for k in range(60)))
    put(proj + "/big.txt", "".join("line %d of a long file, which takes room\n" % k for k in range(230)))
    env = {"HOME": home, "PWD": proj, "PATH": "/usr/bin:/bin", "TERM": "dumb", "LANG": "C.UTF-8"}
    kw = {"stdin": subprocess.DEVNULL} if args else {"input": "\n".join(lines) + "\n/quit\n"}
    r = subprocess.run([thoth] + (args or ["--tier=simple"]), cwd=proj, env=env, capture_output=True, text=True, errors="replace", timeout=100, **kw)
    return r, Provider.seen.get(model, [])


def share(log):
    return 100 * sum(q["read"] for q in log[1:]) // max(1, sum(q["total"] for q in log[1:]))


def main():
    repo = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--thoth", default=repo + "/build/thoth"); ap.add_argument("--hoosh", default=os.path.dirname(repo) + "/hoosh/build/hoosh")
    a = ap.parse_args()
    root = tempfile.mkdtemp(prefix="thoth-cache-", dir="/var/tmp")
    stub = Server(("127.0.0.1", 0), Provider)
    threading.Thread(target=stub.serve_forever, daemon=True).start()
    port = free_port()
    put(root + "/hoosh.cyml", '[server]\nbind = "127.0.0.1"\nport = %d\nhealth_check_interval_secs = 0\n\n[[budgets]]\nname = "default"\ncapacity = 900000000\n\n'
        '[[providers]]\ntype = "anthropic"\nbase_url = "http://127.0.0.1:%d"\npriority = 1\nmodels = ["claude-*"]\ncatalog = "static"\n'
        '[[providers]]\ntype = "openai"\nbase_url = "http://127.0.0.1:%d"\npriority = 1\nmodels = ["deep-*"]\ncatalog = "static"\n\n[[retry]]\nmax_retries = 0\n' % (port, stub.server_address[1], stub.server_address[1]))
    log = open(root + "/hoosh.log", "w")
    gw = subprocess.Popen([os.path.abspath(a.hoosh), "serve", "--config", root + "/hoosh.cyml"], cwd=root, stdin=subprocess.DEVNULL, stdout=log, stderr=log, env={"HOME": root, "PATH": "/usr/bin:/bin"})
    url, thoth = "http://127.0.0.1:%d" % port, os.path.abspath(a.thoth)
    try:
        for _ in range(100):
            try: urllib.request.urlopen(url + "/v1/health", timeout=1).read(); break
            except OSError: time.sleep(0.1)
        else:
            print("cache-front: hoosh did not answer"); return 1
        work = ["read: a.txt", "hello", "make: new1.txt", "read: a.txt", "wide: 15 a.txt", "hello again", "make: src/new2.txt", "read: new1.txt", "thanks", "/context", "/state"]
        jobs = {
            "work": (work, "", None), "off": (work, "prompt_cache = false\n", None), "hour": (work[:3], 'prompt_cache = "1h"\n', None),
            "plain": (["one", "two", "three"], "tools = false\n", None), "once": ([], "", ["--json", "read: a.txt"]),
            "long": (["read: big.txt" if k % 3 else "make: n%d.txt" % k for k in range(36)] + ["/context"], "context_tokens = 60000\n", None),
            "compact": (["read: a.txt", "hello", "read: a.txt", "hello"] + ["/compact 3", "read: a.txt", "and now"], "", None),
            "deep-1": (["hello", "hello again", "read: a.txt", "thanks", "read: a.txt", "read: a.txt", "thanks"], "", None),
            "deep-long": (["read: big.txt"] * 36, "context_tokens = 60000\n", None)}
        with cf.ThreadPoolExecutor(4) as ex:
            got = dict(zip(jobs, ex.map(lambda n: talk(root, thoth, url, n, *jobs[n][:1], extra=jobs[n][1], args=jobs[n][2]), jobs)))
        for name, (r, seen) in got.items():
            why = [q["why"] for q in seen if q["why"]]
            if name.startswith("deep-"):
                # a hoosh before 2.13.2 answers a stream refused by a server on plain HTTP with a 502, and thoth asks once more to read why
                check(r.returncode == 0 and why in (["thinking"], ["thinking"] * 2) and "returned HTTP" not in r.stdout, "%s: refused once, in %d requests %s" % (name, len(seen), why))
                continue
            check(r.returncode == 0 and seen and not why, "%s: %d requests, none refused %s" % (name, len(seen), why[:1] or ""))
        r, seen = got["work"]
        bad = [k for k in range(1, len(seen)) if seen[k]["read"] != seen[k - 1]["total"]]
        check(len(seen) == 15 and not bad, "each request reads all of the one before it from the cache: 2 new files, a round of 15 calls and 9 turns (%d%% read) %s" % (share(seen), bad))
        check(all(q["read"] + q["write"] == q["total"] and q["marks"] == 4 for q in seen[1:]), "...and writes the rest, with the four breakpoints there may be")
        tot, read = sum(q["total"] for q in seen), sum(q["read"] for q in seen)
        row = [l for l in r.stdout.splitlines() if "cache   :" in l]
        check(len(row) == 1 and "of %d input tokens" % tot in row[0] and "(%d of %d in the last request)" % (seen[-1]["read"], seen[-1]["total"]) in row[0], "/context says so: %s" % (row[:1] or ""))
        check("%d of them from the provider's cache" % read in r.stdout, "/state says so")
        _, off = got["off"]
        check(sum(q["read"] + q["write"] + q["marks"] for q in off) == 0 and len(off) == len(seen), "prompt_cache = false asks for nothing")
        _, hour = got["hour"]
        check(hour[1]["read"] == hour[0]["total"], "an hour is asked for and read the same")
        _, plain = got["plain"]
        check([q["marks"] for q in plain] == [0, 4, 4] and plain[2]["read"] == plain[1]["total"], "without tools: from the second question on")
        r, once = got["once"]
        check('"cached_tokens":%d' % once[1]["read"] in r.stdout and once[1]["read"] == once[0]["total"], "one-shot's JSON has the count")
        r, long = got["long"]
        moves = sum(long[k]["read"] < long[k - 1]["total"] for k in range(1, len(long)))
        check(moves > 0 and share(long) >= 80, "36 turns in a window that holds two fifths of them: %d%% read, the front moved %d times in %d requests" % (share(long), moves, len(long)))
        _, comp = got["compact"]
        check(share(comp) > 40, "/compact moves it once, and then it holds (%d%% read)" % share(comp))
        deep = [q for q in got["deep-1"][1] if not q["why"]]
        moved = [k for k in range(1, len(deep)) if not deep[k]["held"]]
        check(moved == [3] and [q["bare"] for q in deep] == [0, 1, 2] + [0] * 7, "a provider that asks for the thinking moves the front once, to put it in every message, and then it holds: %s %s" % (moved, [q["bare"] for q in deep]))
        deep = [q for q in got["deep-long"][1] if not q["why"]]
        moves = sum(not q["held"] for q in deep)
        check(moves > 0 and share(deep) >= 80 and not any(q["bare"] for q in deep), "...also when old thinking has to go for new: %d%% read, the front moved %d times in %d requests" % (share(deep), moves, len(deep)))
    finally:
        gw.terminate(); gw.wait(10); log.close(); stub.shutdown(); shutil.rmtree(root, ignore_errors=True)
    print("%d failed" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
