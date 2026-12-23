#!/usr/bin/env python3
"""stubhoosh — a scripted stand-in for the hoosh gateway, for live runs of the TUI and the window (never a spine fork:
it answers ONLY the prompts below, so a live check exercises thoth's own surfaces with no model and no key).

  stubhoosh.py PORT

OpenAI-shaped /v1/chat/completions — SSE when the request says "stream": true, else one JSON body — plus
GET /v1/models (one model: stub-model) and GET /v1/health. The LAST user message picks the reply:
  run: <cmd>     one `shell` tool call running <cmd>; once a tool result follows it, the reply is "done"
  slowrun: <cmd> the same tool call, sent after a 2 s pause (a turn to resize the terminal in)
  curly          the same tool call with curly quotes and a dash in its command (the kit cannot type them)
  read: <path>   one `read_file` tool call on <path>; once a result follows it, the reply is "done"
  think: <x>     reasoning_content, then content "answer about <x>"
  slow: <x>      60 short content deltas 0.5 s apart (a stream to stop, or to close the window on)
  call: <tool>   one tool call of that name with no arguments, then "done" once its result comes back (the result is logged)
  round: <json>  one round of tool calls, [["edit", {"path": "a.txt", ...}], ...], then "done" once their results come back (all are logged)
  loop: <n> <path> n rounds, each one `read_file` call on <path>, then "done": a long turn
  slowcall: <tool> the same as call:, sent after a 2 s pause (a turn to type ahead into)
  stall: <n>     one content delta, then only `: keep-alive` comments for n seconds: hoosh with a provider gone quiet. With an absolute path in
                 place of n, until that file is there, or for a minute
  hush: <n>      one content delta, then nothing at all for n seconds: a provider gone quiet, for a run with a real hoosh in front
  md             a markdown reply (heading, bold, inline code, a list, a fenced block, a table, a quote)
  cut: <x>       content "partial answer about <x>", then finish_reason "length" (the output ceiling)
  thinkcut: <x>  reasoning_content only, then finish_reason "length" with no content (cut while thinking)
  broke: <x>     content "partial answer about <x>", then the provider's error (ERROR below), as hoosh passes one on: a frame with a top-level
                 `error` and finish_reason "error", an ordinary "stop" behind it, and no usage. Unstreamed, an HTTP 502
  thinkbroke: <x> the same after reasoning_content only
  callbroke: <json> the same after a whole round of calls, written as round: has them
  died: <x>      content "partial answer about <x>", and the connection closes: no finish reason, no [DONE], no usage
  ended: <x>     content "answer about <x>" and an ordinary "stop", and then the connection is reset: no [DONE], no usage
  thought: <x>   reasoning_content only, then an ordinary "stop": a model that thought and said nothing
  refuse         no content, finish_reason "content_filter" (a provider's safety refusal, as hoosh 2.8.0 maps it)
  big: <n>       about n bytes of numbered 64-byte lines ending in a line "END-OF-REPLY", in small deltas
  bigchunked: <n> the same, sent with Transfer-Encoding: chunked (what a real gateway does)
  bigthink: <n>  about n bytes of the same lines as reasoning_content, then content "answer after thinking"
  uncounted      "hello from stub", with no usage: a gateway that does not say what a reply used
  uncounted round: <json> the same as round:, with no usage for the calls and one for the "done" after them
  anything else  "hello from stub"
Each request is logged to stdout: path, stream, message count, the chosen reply, and what a strict provider would refuse in it: `REFUSE <why>` for a call
with no result, a result with no call, an id used twice, over 256 messages (hoosh's limit) or over 1 MB (thoth's, and hoosh's before 2.13.2). STUB_WINDOW is a window in tokens: a request
over it, at three bytes a token, is refused as Anthropic would, and GET /v1/models says STUB_SAYS_WINDOW, or nothing. STUB_WATCH, a comma-separated list, adds a
`WATCH word 0|1` line for each word: whether that request carried it. STUB_COUNTS makes the usage in the replies real, four bytes to a token, with what a
request that asks for the cache has in common with the one before it as cached tokens; without it every reply says 10 and 5.
STUB_THINK is a comma-separated list of models whose provider wants their thinking back, as DeepSeek's does: a request of one of them that has tools is
refused unless every message of the assistant's has a reasoning_content that is not blank, each reply of theirs has a thought ("thought 7."),
and what came back is logged as `THOUGHTS <json list>`. Every other model's provider refuses the field, as Mistral's does.
STUB_STRICT is a JSON object of models whose provider has rules of its own: {"m": {"window": tokens, "no_cache": true}}, a window as STUB_WINDOW is and
whether it refuses cache_control. Their refusals come as hoosh hands on a provider's: an error in the stream, and unstreamed a 502.
STUB_CATALOG names a JSON file, read at each request while it is there: {"data": [...], "providers": [...], "wait": seconds, "status": code}, what
GET /v1/models/catalog and /v1/health/providers say. Every chat request is also logged as `SIZE <bytes>` and `AS <model> | <the first 200 characters of its system message>`, and every GET as `GET <path>`.
"""
import http.server
import json
import os
import socket
import socketserver
import struct
import sys
import time

MD = ("# Heading one\n\nSome **bold** text, some `inline code`, and a [link](http://x).\n\n"
      "- item one\n- item two\n\n```python\ndef f(x):\n    return x + 1  # comment\n```\n\n"
      "| col a | col b |\n|---|---|\n| 1 | two |\n\n> a quote\n\nerror: something failed\n")


def bigtext(n):
    lines = ["L%08d %s\n" % (k, "x" * 54) for k in range(max(n, 64) // 64)]
    return "".join(lines) + "END-OF-REPLY\n"


ERROR = {"type": "upstream_error", "code": 529, "message": "Overloaded, try later"}
STRICT = json.loads(os.environ.get("STUB_STRICT", "{}"))
THINK = set(filter(None, os.environ.get("STUB_THINK", "").split(",")))
THOUGHTS = [0]
LOOPS = {}
LAST = [b""]


def usage(body):
    if not os.environ.get("STUB_COUNTS"):
        return {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}
    now = json.dumps([body.get("tools"), body.get("messages")])[:-2].encode()
    same = len(os.path.commonprefix([LAST[0], now])) // 4 if body.get("cache_control") else 0
    LAST[0] = now
    return {"prompt_tokens": len(now) // 4, "completion_tokens": 5, "total_tokens": len(now) // 4 + 5,
            **({"prompt_tokens_details": {"cached_tokens": same, "cache_write_tokens": len(now) // 4 - same}} if body.get("cache_control") else {})}


def refuse(body, size):
    """What a strict provider, or hoosh, would refuse this conversation for; None when nothing."""
    msgs, owed, seen = body.get("messages", []), [], set()
    if len(msgs) > 256:
        return "Too many messages: %d (max 256)" % len(msgs)
    if size > 1048576:
        return "request body over 1 MB: %d" % size
    rules = STRICT.get(body.get("model"), {})
    if rules.get("no_cache") and "cache_control" in json.dumps(body):
        return "cache_control: Extra inputs are not permitted"
    window = rules.get("window") or int(os.environ.get("STUB_WINDOW", "0"))
    if window and size // 3 > window:
        return "prompt is too long: %d tokens > %d maximum" % (size // 3, window)
    wants = body.get("model") in THINK
    for k, m in enumerate(msgs):
        if m.get("role") == "assistant" and wants and body.get("tools") and not str(m.get("reasoning_content") or "").strip():
            return "The `reasoning_content` in the thinking mode must be passed back to the API."
        if "reasoning_content" in m and not wants:
            return "messages.%d.reasoning_content: Extra inputs are not permitted" % k
        if m.get("role") == "tool":
            if m.get("tool_call_id") not in owed:
                return "a result with no call before it: %r" % m.get("tool_call_id")
            owed.remove(m["tool_call_id"])
            continue
        if owed:
            return "calls with no result: %r" % owed
        for c in m.get("tool_calls") or []:
            if c["id"] in seen:
                return "tool_use ids must be unique: %r" % c["id"]
            seen.add(c["id"])
            owed.append(c["id"])
            json.loads(c["function"]["arguments"])
        if m.get("tool_calls") and not body.get("tools"):
            return "calls without tools"
        if m.get("role") != "system" and not m.get("tool_calls") and not str(m.get("content") or "").strip():
            return "a blank message"
    return "calls with no result: %r" % owed if owed else None


def plan(msgs):
    users = [m for m in msgs if m.get("role") == "user" and not str(m.get("content")).startswith("[Earlier rounds of this turn")]
    if not users:
        return "text", None, "done"
    tail = msgs[max(k for k, m in enumerate(msgs) if m is users[-1]):]      # by identity: the same question may have been asked before
    text = users[-1].get("content") or ""
    if isinstance(text, list):
        text = " ".join(p.get("text", "") for p in text if isinstance(p, dict))
    if "loop:" in text:
        n, path = text.split("loop:", 1)[1].split()
        LOOPS[text] = LOOPS.get(text, 0) + 1
        if LOOPS[text] <= int(n):
            return "round", None, [["read_file", {"path": path}]]
        return "text", None, "done after %s rounds" % n
    if any(m.get("role") == "tool" for m in tail):
        for m in tail:
            if m.get("role") == "tool":
                print("TOOLRESULT", str(m.get("content"))[:int(os.environ.get("STUB_RESULT_CHARS", "300"))], flush=True)
        return "text", None, "done"
    if text.strip() == "curly":  # a command the kit cannot type: the confirm card must draw these bytes, not ASCII
        return "tool", None, "echo \u201cquoted\u201d \u2014 done"
    if "thinkbroke:" in text:
        return "broke", "pondering %s when the provider fails" % text.split("thinkbroke:", 1)[1].strip(), ""
    if "callbroke:" in text:
        return "callbroke", None, json.loads(text.split("callbroke:", 1)[1])
    if "broke:" in text:
        return "broke", None, "partial answer about " + text.split("broke:", 1)[1].strip()
    if "died:" in text:
        return "died", None, "partial answer about " + text.split("died:", 1)[1].strip()
    if "ended:" in text:
        return "ended", None, "answer about " + text.split("ended:", 1)[1].strip()
    if "thought:" in text:
        return "text", "pondering %s, and nothing comes of it" % text.split("thought:", 1)[1].strip(), ""
    if "round:" in text:
        return "round", None, json.loads(text.split("round:", 1)[1])
    if "slowcall:" in text:
        return "slowcalltool", None, text.split("slowcall:", 1)[1].strip()
    if "call:" in text:
        return "calltool", None, text.split("call:", 1)[1].strip()
    if "read:" in text:
        return "readtool", None, text.split("read:", 1)[1].strip()
    if "slowrun:" in text:
        return "slowtool", None, text.split("slowrun:", 1)[1].strip()
    if "run:" in text:
        return "tool", None, text.split("run:", 1)[1].strip()
    if "thinkcut:" in text:
        x = text.split("thinkcut:", 1)[1].strip()
        return "cut", "pondering %s at length, and still pondering when the ceiling arrives" % x, ""
    if "cut:" in text:
        return "cut", None, "partial answer about " + text.split("cut:", 1)[1].strip()
    if text.strip() == "refuse":
        return "refuse", None, ""
    if "bigthink:" in text:
        return "bigthink", bigtext(int(text.split("bigthink:", 1)[1].strip())), "answer after thinking"
    if "bigchunked:" in text:
        return "bigchunked", None, bigtext(int(text.split("bigchunked:", 1)[1].strip()))
    if "big:" in text:
        return "big", None, bigtext(int(text.split("big:", 1)[1].strip()))
    if "think:" in text:
        x = text.split("think:", 1)[1].strip()
        return "text", "pondering %s: first consider the premise, then weigh it, then conclude." % x, "answer about " + x
    if "stall:" in text:
        return "stall", None, text.split("stall:", 1)[1].strip()
    if "hush:" in text:
        return "hush", None, text.split("hush:", 1)[1].strip()
    if "slow:" in text:
        return "slow", None, None
    if text.strip() == "md":
        return "text", None, MD
    return "text", None, "hello from stub"


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        print("GET", self.path, flush=True)
        say = os.environ.get("STUB_CATALOG", "")
        if say and os.path.exists(say):
            cat = json.load(open(say))
            if self.path.startswith("/v1/models"):
                time.sleep(cat.get("wait", 0))
                if cat.get("status"):
                    return self._json(cat["status"], {"error": {"message": "the stub was told to"}})
                return self._json(200, {"object": "list", "data": cat["data"]})
            if self.path.startswith("/v1/health/providers"):
                return self._json(200, {"providers": cat.get("providers", []), "check_interval_secs": 30})
        if self.path.startswith("/v1/models"):
            return self._json(200, {"object": "list", "data": [dict({"id": "stub-model", "object": "model", "owned_by": "stub"},
                                                                        **({"context_window": int(os.environ["STUB_SAYS_WINDOW"])} if os.environ.get("STUB_SAYS_WINDOW") else {}))]})
        if self.path.startswith("/v1/health"):
            return self._json(200, {"providers": []})
        return self._json(404, {"error": {"message": "not in the stub"}})

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(n) or b"{}"
        body = json.loads(raw_body)
        why = refuse(body, len(raw_body))
        if why:
            print("REFUSE", why, flush=True)
            if body.get("model") in STRICT and not body.get("stream"):
                return self._json(502, {"error": {"message": "upstream provider returned HTTP 400: " + why, "type": "upstream_error"}})
            if body.get("model") in STRICT:
                said = [{"error": {"type": "upstream_error", "code": 400, "message": why}, "choices": [{"index": 0, "delta": {}, "finish_reason": "error"}]},
                        {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}]
                raw = b"".join(b"data: " + json.dumps(c).encode() + b"\n\n" for c in said) + b"data: [DONE]\n\n"
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                return self.wfile.write(raw)
            return self._json(400, {"error": {"message": why, "type": "invalid_request_error"}})
        msgs = body.get("messages", [])
        stream = bool(body.get("stream"))
        kind, reasoning, arg = plan(msgs)
        if body.get("model") in THINK:
            print("THOUGHTS", json.dumps([m.get("reasoning_content") for m in msgs if m.get("role") == "assistant"]), flush=True)
            if not reasoning:                            # in an unstreamed reply too, as from hoosh 2.13.2
                THOUGHTS[0] += 1
                reasoning = "thought %d." % THOUGHTS[0]
        counts = usage(body)
        said = [m.get("content") for m in msgs if m.get("role") == "user" and isinstance(m.get("content"), str)]
        if (said and said[-1].startswith("uncounted") and (kind == "round" or "round:" not in said[-1])) or kind in ("broke", "callbroke"):
            counts = None
        print("POST", self.path, "stream", stream, "msgs", len(msgs), "reply", kind, flush=True)
        system = next((m.get("content") for m in msgs if m.get("role") == "system" and isinstance(m.get("content"), str)), "")
        print("SIZE", len(raw_body), flush=True)
        print("AS", body.get("model"), "|", system[:200].replace("\n", " "), flush=True)
        for w in filter(None, os.environ.get("STUB_WATCH", "").split(",")):
            print("WATCH", w, 1 if w in json.dumps(body) else 0, flush=True)
        for t in body.get("tools") or []:
            f = t.get("function", {})
            print("TOOL", f.get("name"), "|", f.get("description"), flush=True)
        if kind in ("slowtool", "slowcalltool"):
            time.sleep(2)
            kind = kind[4:]
        broke = kind in ("broke", "callbroke")
        if broke and not stream:
            return self._json(502, {"error": ERROR})
        tool_name, tool_args = "shell", {"command": arg}
        if kind == "readtool":
            kind, tool_name, tool_args = "tool", "read_file", {"path": arg}
        if kind == "calltool":
            kind, tool_name, tool_args = "tool", arg, {}
        calls = [[tool_name, tool_args]]
        if kind in ("round", "callbroke"):
            kind, calls = "tool", arg
        finish_word = {"cut": "length", "refuse": "content_filter"}.get(kind, "stop")
        if not stream:
            if kind == "tool":
                msg = {"role": "assistant", "content": None, "tool_calls": [{"id": "call_%d" % (k + 1), "type": "function",
                       "function": {"name": c[0], "arguments": json.dumps(c[1])}} for k, c in enumerate(calls)]}
                finish = "tool_calls"
            else:
                msg = {"role": "assistant", "content": "slow reply (not streamed)" if kind == "slow" else arg}
                finish = finish_word
            if reasoning:
                msg["reasoning_content"] = reasoning
            return self._json(200, {"id": "c1", "object": "chat.completion", "model": "stub-model",
                                    "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
                                    **({"usage": counts} if counts else {})})
        chunked = kind == "bigchunked"
        if chunked:
            self.protocol_version = "HTTP/1.1"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        if chunked:
            self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()

        def send(raw):
            if chunked:
                raw = b"%x\r\n" % len(raw) + raw + b"\r\n"
            self.wfile.write(raw)

        def event(delta, finish=None):
            if finish and broke:
                failed = {"id": "c1", "object": "chat.completion.chunk", "model": "stub-model", "error": ERROR,
                          "choices": [{"index": 0, "delta": {}, "finish_reason": "error"}]}
                send(b"data: " + json.dumps(failed).encode() + b"\n\n")
                finish = "stop"
            chunk = {"id": "c1", "object": "chat.completion.chunk", "model": "stub-model",
                     "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
            send(b"data: " + json.dumps(chunk).encode() + b"\n\n")
            self.wfile.flush()
        try:
            if kind == "tool":
                if reasoning:
                    event({"role": "assistant", "content": None, "reasoning_content": reasoning})
                for k, c in enumerate(calls):
                    event({"role": "assistant", "tool_calls": [{"index": k, "id": "call_%d" % (k + 1), "type": "function",
                                                                "function": {"name": c[0], "arguments": ""}}]})
                    event({"tool_calls": [{"index": k, "function": {"arguments": json.dumps(c[1])}}]})
                event({}, "tool_calls")
            elif kind == "stall":
                event({"role": "assistant", "content": "stalled "})
                for k in range(120 if arg[:1] == "/" else int(float(arg) * 2)):
                    if arg[:1] == "/" and os.path.exists(arg):
                        break
                    time.sleep(0.5)
                    send(b": keep-alive\n\n")
                    self.wfile.flush()
                event({}, "stop")
            elif kind == "hush":
                event({"role": "assistant", "content": "quiet "})
                time.sleep(float(arg))
                event({}, "stop")
            elif kind == "slow":
                event({"role": "assistant", "content": ""})
                for k in range(60):
                    event({"content": "word%d " % k})
                    time.sleep(0.5)
                event({}, "stop")
            else:
                event({"role": "assistant", "content": ""})
                if reasoning:
                    for k in range(0, len(reasoning), 12):
                        event({"reasoning_content": reasoning[k:k + 12]})
                        if not kind.startswith("big"):
                            time.sleep(0.02)
                for k in range(0, len(arg), 16):
                    event({"content": arg[k:k + 16]})
                    if not kind.startswith("big"):
                        time.sleep(0.02)
                if kind != "died":
                    event({}, finish_word)
            if kind in ("died", "ended"):
                if kind == "ended":
                    time.sleep(0.3)                         # a reset throws away what the client has not read
                    self.connection.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
                    self.connection.close()
                self.close_connection = True
                return
            if counts and (body.get("stream_options") or {}).get("include_usage"):
                send(b"data: " + json.dumps({"id": "c1", "object": "chat.completion.chunk", "model": "stub-model", "choices": [],
                                             "usage": counts}).encode() + b"\n\n")
            send(b"data: [DONE]\n\n")
            if chunked:
                self.wfile.write(b"0\r\n\r\n")
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            print("the client went away mid-stream", flush=True)
        self.close_connection = True


class Server(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    with Server(("127.0.0.1", int(argv[1])), Handler) as s:
        print("stubhoosh: http://127.0.0.1:%s" % argv[1], flush=True)
        s.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
