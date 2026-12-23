#!/usr/bin/env python3
"""acp-drive.py — a hostile editor for `thoth acp`: real pipes, a real process, stubhoosh behind it.

Usage: acp-drive.py /abs/path/to/thoth [NAME-FILTER]
Env:   THOTH_ACP_LAB      where the throwaway HOME and projects go (default: a /var/tmp/thoth-acp-drive.XXXXXXXX of this run's own). One named here is kept;
                          the other is removed when every step passed, and is named at the end when one failed
       THOTH_ACP_PORT     the stub gateway's port, and the next one is the daimon's (default: two free ones)
       THOTH_ACP_DAIMON   a daimon binary: also drives a tool that comes from the spine
       THOTH_ACP_SCHEMA   ACP's published schema.json: every frame is then validated against it as well (read as data, by the checker here)

Every byte thoth writes to stdout is held to the protocol: one strict JSON-RPC object a line, valid UTF-8, each update and request in the
shape ACP v1 gives it. thoth is launched from a directory that is not the session's, so a file that only the session's directory holds proves
the cwd was honoured. Exit: 0 when every step passed, 1 otherwise.
"""
import json, os, re, select, signal, subprocess, sys, time

if len(sys.argv) < 2:
    sys.exit(__doc__)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lab import free_port, make, tidy

BIN = sys.argv[1]
FILTER = sys.argv[2] if len(sys.argv) > 2 else ''
LAB = ''                                                 # lab() makes it
PORT = int(os.environ.get('THOTH_ACP_PORT') or free_port())
DAIMON = os.environ.get('THOTH_ACP_DAIMON', '')
DPORT = PORT + 1 if os.environ.get('THOTH_ACP_PORT') else free_port()

results = []
def check(name, ok, detail=''):
    results.append((name, bool(ok)))
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  -- ' + str(detail)[:400]), flush=True)

UPDATES = {'agent_message_chunk', 'agent_thought_chunk', 'user_message_chunk', 'tool_call', 'tool_call_update', 'plan',
           'available_commands_update', 'current_mode_update', 'config_option_update', 'session_info_update', 'usage_update'}
KINDS = {'read', 'edit', 'delete', 'move', 'search', 'execute', 'think', 'fetch', 'switch_mode', 'other'}
STATUS = {'pending', 'in_progress', 'completed', 'failed'}
STOPS = {'end_turn', 'max_tokens', 'max_turn_requests', 'refusal', 'cancelled'}
OPTKINDS = {'allow_once', 'allow_always', 'reject_once', 'reject_always'}

class Bad(Exception):
    pass

# A JSON Schema reader, for the subset ACP's schema uses. `x-*`, `format`, `description`, `title` and `default` carry no constraint here.
SCHEMA = None
if os.environ.get('THOTH_ACP_SCHEMA'):
    SCHEMA = json.load(open(os.environ['THOTH_ACP_SCHEMA']))

def jtype(v):
    if v is None: return 'null'
    if isinstance(v, bool): return 'boolean'
    if isinstance(v, int): return 'integer'
    if isinstance(v, float): return 'number'
    if isinstance(v, str): return 'string'
    if isinstance(v, list): return 'array'
    return 'object'

def schema_err(s, v, path='$'):
    """Why `v` does not satisfy schema `s`, or None."""
    if s is True or s == {}:
        return None
    if s is False:
        return path + ': nothing is allowed here'
    if '$ref' in s:
        e = schema_err(SCHEMA['$defs'][s['$ref'].split('/')[-1]], v, path)
        if e:
            return e
    if 'type' in s:
        ts = s['type'] if isinstance(s['type'], list) else [s['type']]
        t = jtype(v)
        if t not in ts and not (t == 'integer' and 'number' in ts):
            return '%s: is %s, wants %s' % (path, t, ts)
    if 'const' in s and v != s['const']:
        return '%s: is %r, wants %r' % (path, v, s['const'])
    if 'enum' in s and v not in s['enum']:
        return '%s: %r is not one of %r' % (path, v, s['enum'])
    if 'minimum' in s and isinstance(v, (int, float)) and v < s['minimum']:
        return path + ': under the minimum'
    if 'maximum' in s and isinstance(v, (int, float)) and v > s['maximum']:
        return path + ': over the maximum'
    if 'not' in s and schema_err(s['not'], v, path) is None:
        return path + ': matches a forbidden shape'
    for sub in s.get('allOf', []):
        e = schema_err(sub, v, path)
        if e:
            return e
    if 'anyOf' in s:
        es = [schema_err(sub, v, path) for sub in s['anyOf']]
        if all(es):
            return min(es, key=len)
    if 'oneOf' in s:
        es = [schema_err(sub, v, path) for sub in s['oneOf']]
        n = len([e for e in es if e is None])
        if n != 1:
            return '%s: matches %d of oneOf: %s' % (path, n, min([e for e in es if e] or ['-'], key=len))
    if isinstance(v, dict):
        for k in s.get('required', []):
            if k not in v:
                return '%s: lacks %s' % (path, k)
        props = s.get('properties', {})
        for k, x in v.items():
            if k in props:
                e = schema_err(props[k], x, path + '.' + k)
                if e:
                    return e
            elif 'additionalProperties' in s:
                e = schema_err(s['additionalProperties'], x, path + '.' + k)
                if e:
                    return e
    if isinstance(v, list) and 'items' in s:
        for i, x in enumerate(v):
            e = schema_err(s['items'], x, '%s[%d]' % (path, i))
            if e:
                return e
    return None

def schema_check(def_name, v):
    if SCHEMA is None:
        return
    e = schema_err({'$ref': '#/$defs/' + def_name}, v)
    if e:
        raise Bad('%s: %s' % (def_name, e))
    Client.schema_ok += 1

RESULT_DEF = {'initialize': 'InitializeResponse', 'session/new': 'NewSessionResponse', 'session/prompt': 'PromptResponse',
              'session/load': 'LoadSessionResponse', 'session/resume': 'ResumeSessionResponse', 'session/list': 'ListSessionsResponse',
              'session/set_config_option': 'SetSessionConfigOptionResponse'}
ISO = __import__('re').compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$')

def shape_block(c):
    if not isinstance(c, dict) or c.get('type') != 'text' or not isinstance(c.get('text'), str):
        raise Bad('content block: %r' % (c,))

def shape_tool_content(c):
    """One item of a tool call's content: text, or (0.62.1) a diff of a whole file."""
    if c.get('type') == 'diff':
        if not isinstance(c.get('path'), str) or not c['path'].startswith('/') or not isinstance(c.get('newText'), str):
            raise Bad('diff: %r' % (c,))
        if c.get('oldText') is not None and not isinstance(c['oldText'], str):
            raise Bad('diff oldText: %r' % (c,))
        return
    if c.get('type') != 'content':
        raise Bad('tool content: %r' % (c,))
    shape_block(c.get('content'))

def choices_of(o):
    """A select's values, whether its choices are flat or grouped (0.62.4)."""
    opts = o['options']
    grouped = [('group' in x) for x in opts]
    if any(grouped) and not all(grouped):
        raise Bad('choices half grouped: %r' % (o['id'],))
    if any(grouped) and (len({x['group'] for x in opts}) != len(opts) or any(not x['options'] for x in opts)):
        raise Bad('groups: %r' % ([x['group'] for x in opts],))
    return [v['value'] for x in opts for v in (x['options'] if 'group' in x else [x])]

def shape_options(opts):
    """What every message that carries the options must hold: all of them, each showing where it stands among its own choices."""
    if [o['id'] for o in opts] != ['model', 'persona']:
        raise Bad('options: %r' % ([o['id'] for o in opts],))
    for o in opts:
        vals = choices_of(o)
        if o['type'] != 'select' or o['currentValue'] not in vals or len(set(vals)) != len(vals):
            raise Bad('option %s: %r among %d' % (o['id'], o['currentValue'], len(vals)))

def shape_update(u, sessions):
    if u.get('sessionId') not in sessions:
        raise Bad('update for a session nobody opened: %r' % (u.get('sessionId'),))
    up = u.get('update')
    if not isinstance(up, dict) or up.get('sessionUpdate') not in UPDATES:
        raise Bad('update variant: %r' % (up,))
    v = up['sessionUpdate']
    if v in ('agent_message_chunk', 'agent_thought_chunk', 'user_message_chunk'):
        shape_block(up.get('content'))
    if v == 'available_commands_update':
        cmds = up.get('availableCommands')
        if not isinstance(cmds, list) or not cmds or any(not isinstance(x.get('name'), str) or x['name'].startswith('/') or not isinstance(x.get('description'), str) for x in cmds):
            raise Bad('available_commands_update: %r' % (up,))
        for x in cmds:
            if 'input' in x and not isinstance((x['input'] or {}).get('hint'), str):
                raise Bad('command input: %r' % (x,))
    if v == 'config_option_update':
        shape_options(up['configOptions'])
    if v == 'session_info_update':
        if 'title' in up and not isinstance(up['title'], str):
            raise Bad('session_info_update title: %r' % (up,))
        if 'updatedAt' in up and not (isinstance(up['updatedAt'], str) and ISO.match(up['updatedAt'])):
            raise Bad('session_info_update updatedAt: %r' % (up,))
    if v == 'usage_update':
        n = (up.get('used'), up.get('size'))
        if any(type(x) is not int for x in n) or not 0 <= n[0] <= n[1] or n[1] < 1024:
            raise Bad('usage_update: %r' % (up,))
        if up.get('cost') is not None and (type(up['cost'].get('amount')) not in (int, float) or up['cost']['amount'] < 0 or up['cost'].get('currency') != 'USD'):
            raise Bad('usage_update cost: %r' % (up,))
    if v in ('tool_call', 'tool_call_update'):
        if not isinstance(up.get('toolCallId'), str) or not up['toolCallId']:
            raise Bad('toolCallId: %r' % (up,))
        if v == 'tool_call' and not isinstance(up.get('title'), str):
            raise Bad('tool_call title: %r' % (up,))
        if 'kind' in up and up['kind'] not in KINDS:
            raise Bad('kind: %r' % (up,))
        if 'status' in up and up['status'] not in STATUS:
            raise Bad('status: %r' % (up,))
        for loc in up.get('locations', []):
            if not isinstance(loc.get('path'), str) or not loc['path'].startswith('/'):
                raise Bad('location: %r' % (loc,))
        for c in up.get('content') or []:
            shape_tool_content(c)

class Client:
    schema_ok = 0
    def __init__(self, env, cwd):
        self.p = subprocess.Popen([BIN, 'acp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=cwd)
        self.buf = b''
        self.err = b''
        self.frames = []
        self.sessions = set()
        self.next = 1000
        self.violations = []
        self.sent = {}
        self.forms = False
        self.deaf = False                                                # True: stderr is not read
        os.set_blocking(self.p.stdout.fileno(), False)
        os.set_blocking(self.p.stderr.fileno(), False)

    def raw(self, b):
        try:
            self.p.stdin.write(b)
            self.p.stdin.flush()
            return True
        except (BrokenPipeError, OSError):
            return False

    def send(self, o):
        if 'id' in o and 'method' in o:
            self.sent[o['id']] = o['method']
        return self.raw(json.dumps(o, ensure_ascii=False).encode('utf8') + b'\n')

    def pump(self, secs):
        end = time.time() + secs
        got = 0
        while True:
            t = end - time.time()
            if t < 0:
                t = 0
            r, _, _ = select.select([self.p.stdout] + [self.p.stderr] * (not self.deaf), [], [], t)
            if self.p.stderr in r:
                try:
                    d = os.read(self.p.stderr.fileno(), 65536)
                    self.err += d
                except BlockingIOError:
                    pass
            if self.p.stdout in r:
                try:
                    d = os.read(self.p.stdout.fileno(), 1 << 20)
                except BlockingIOError:
                    d = b''
                if d == b'':
                    if t == 0:
                        return got
                    time.sleep(0.01)
                self.buf += d
                while b'\n' in self.buf:
                    line, self.buf = self.buf.split(b'\n', 1)
                    self.take(line)
                    got += 1
            if t == 0:
                return got

    def take(self, line):
        try:
            m = json.loads(line.decode('utf8', 'strict'), parse_constant=lambda x: (_ for _ in ()).throw(Bad(x)))
            if not isinstance(m, dict) or m.get('jsonrpc') != '2.0':
                raise Bad('not JSON-RPC 2.0')
            if m.get('method') == 'session/update':
                if 'id' in m:
                    raise Bad('an update with an id')
                shape_update(m['params'], self.sessions)
                schema_check('SessionNotification', m['params'])
            elif m.get('method') == 'session/request_permission':
                pp = m['params']
                if pp['sessionId'] not in self.sessions:
                    raise Bad('permission for an unknown session')
                if not isinstance(pp['toolCall'].get('toolCallId'), str):
                    raise Bad('permission toolCall')
                for c in pp['toolCall'].get('content') or []:
                    shape_tool_content(c)
                if not pp['options'] or any(o['kind'] not in OPTKINDS or not o['name'] or not o['optionId'] for o in pp['options']):
                    raise Bad('permission options')
                schema_check('RequestPermissionRequest', m['params'])
            elif m.get('method') == 'elicitation/create' and self.forms:      # 0.62.3: only to a client that said it renders forms
                pp = m['params']
                if pp['sessionId'] not in self.sessions or pp['mode'] != 'form' or not isinstance(pp['message'], str) or not pp['message']:
                    raise Bad('elicitation: %r' % (pp,))
                props = pp['requestedSchema']['properties']
                if pp['requestedSchema']['type'] != 'object' or set(props) - {'choice', 'answer'} or props['answer']['type'] != 'string':
                    raise Bad('elicitation schema: %r' % (pp['requestedSchema'],))
                schema_check('CreateElicitationRequest', pp)
            elif m.get('method') == '$/cancel_request' and self.forms:
                if 'id' in m or not isinstance(m['params'].get('requestId'), int):
                    raise Bad('cancel_request: %r' % (m,))
                schema_check('CancelRequestNotification', m['params'])
            elif 'method' in m:
                raise Bad('a method thoth should not send: %s' % m['method'])
            elif 'result' not in m and 'error' not in m:
                raise Bad('neither result nor error')
            elif 'error' in m:
                schema_check('Error', m['error'])
            elif self.sent.get(m.get('id')) in RESULT_DEF:
                schema_check(RESULT_DEF[self.sent[m['id']]], m['result'])
                if 'configOptions' in m['result']:
                    shape_options(m['result']['configOptions'])      # 0.62.4
                if self.sent[m['id']] == 'session/new' and isinstance(m['result'].get('sessionId'), str):
                    self.sessions.add(m['result']['sessionId'])      # 0.62.2: its command list follows the answer, in the same read
        except (ValueError, KeyError, TypeError, Bad) as e:
            self.violations.append((repr(e), line[:300]))
            return
        self.frames.append(m)

    def wait(self, pred, secs=20, start=0):
        end = time.time() + secs
        i = start
        while time.time() < end:
            while i < len(self.frames):
                f = self.frames[i]
                i += 1
                if pred(f):
                    return f
            self.pump(0.02)
            if self.p.poll() is not None:
                self.pump(0.05)
        while i < len(self.frames):
            f = self.frames[i]
            i += 1
            if pred(f):
                return f
        return None

    def request(self, method, params, secs=20):
        self.next += 1
        rid = self.next
        self.send({'jsonrpc': '2.0', 'id': rid, 'method': method, 'params': params})
        return self.wait(lambda f: f.get('id') == rid and 'method' not in f, secs)

    def new_session(self, cwd):
        self.frames_mark = len(self.frames)
        r = self.request('session/new', {'cwd': cwd, 'mcpServers': []})
        sid = r['result']['sessionId']
        self.sessions.add(sid)
        return sid

    def prompt_async(self, sid, text):
        self.next += 1
        self.send({'jsonrpc': '2.0', 'id': self.next, 'method': 'session/prompt',
                   'params': {'sessionId': sid, 'prompt': [{'type': 'text', 'text': text}]}})
        return self.next

    def turn(self, sid, text, answer=None, secs=30, form=None):
        """Run one prompt. `answer` picks the reply to a permission request: an optionId, 'cancelled', or a raw result. `form` is the result
        sent to a question's form, and the forms are then in self.asked. Returns (response, updates, permission requests)."""
        self.asked = []
        mark = len(self.frames)
        rid = self.prompt_async(sid, text)
        perms = []
        end = time.time() + secs
        i = mark
        resp = None
        while time.time() < end and resp is None:
            while i < len(self.frames):
                f = self.frames[i]
                i += 1
                if f.get('method') == 'session/request_permission':
                    perms.append(f)
                    if answer == 'cancelled':
                        self.send({'jsonrpc': '2.0', 'id': f['id'], 'result': {'outcome': {'outcome': 'cancelled'}}})
                    elif isinstance(answer, dict):
                        self.send({'jsonrpc': '2.0', 'id': f['id'], **answer})
                    elif answer:
                        self.send({'jsonrpc': '2.0', 'id': f['id'], 'result': {'outcome': {'outcome': 'selected', 'optionId': answer}}})
                elif f.get('method') == 'elicitation/create':
                    self.asked.append(f)
                    if form is not None:
                        self.send({'jsonrpc': '2.0', 'id': f['id'], 'result': form})
                elif f.get('id') == rid and 'method' not in f:
                    resp = f
            if resp is None:
                self.pump(0.02)
        updates = [f['params']['update'] for f in self.frames[mark:] if f.get('method') == 'session/update']
        return resp, updates, perms

    def alive(self):
        return self.p.poll() is None

    def close(self):
        try:
            self.p.stdin.close()
        except OSError:
            pass
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            self.p.kill()
            self.p.wait()
            return None
        self.pump(0.05)
        return self.p.returncode

def watched(word):
    """Whether the stub saw `word` in the last request, as STUB_WATCH reports it."""
    last = None
    for line in open(LAB + '/stub.log', errors='replace'):
        if line.startswith('WATCH ' + word + ' '):
            last = line.split()[-1]
    return last == '1'

def thoughts():
    """What thinking each request of a model that wants it back has brought (stubhoosh's STUB_THINK), and how many requests were refused."""
    log = open(LAB + '/stub.log', errors='replace').read()
    return [json.loads(l[9:]) for l in log.splitlines() if l.startswith('THOUGHTS ')], log.count('REFUSE ')

def text_of(updates, kind='agent_message_chunk'):
    return ''.join(u['content']['text'] for u in updates if u['sessionUpdate'] == kind)

def stop_of(r):
    return r and r.get('result', {}).get('stopReason')

def lab():
    global LAB
    LAB = make('acp-drive', 'THOTH_ACP_LAB')
    for d in ('home/.thoth', 'launch', 'one/sub', 'two'):
        os.makedirs(os.path.join(LAB, d))
    daimon = ''
    if DAIMON:
        daimon = '[daimon]\nurl = "http://127.0.0.1:%d"\n' % DPORT
    open(LAB + '/home/.thoth/config.cyml', 'w').write('''[hoosh]
url = "http://127.0.0.1:%d"
model = "stub-model"
stream = true
timeout_ms = 20000
[shell]
enabled = true
[edit]
enabled = true
[memory]
enabled = true
%s---
''' % (PORT, daimon))
    open(LAB + '/one/only-in-one.txt', 'w').write('the-text-of-one\n')
    open(LAB + '/one/editme.txt', 'w').write('line\nbefore\n')
    open(LAB + '/two/editme2.txt', 'w').write('second\n')
    open(LAB + '/two/only-in-two.txt', 'w').write('the-text-of-two\n')
    open(LAB + '/one/AGENTS.md', 'w').write('agents-note-of-one\n')
    open(LAB + '/outside.txt', 'w').write('the-text-outside\n')
    os.makedirs(LAB + '/three/.thoth')
    open(LAB + '/three/.thoth/config.cyml', 'w').write('[shell]\nenabled = false\n')
    return dict(HOME=LAB + '/home', PATH='/usr/bin:/bin', PWD=LAB + '/launch')

def selected(name):
    return FILTER == '' or FILTER in name

def main():
    env = lab()
    stublog = open(LAB + '/stub.log', 'w')
    stubenv = dict(os.environ, STUB_THINK='deep-model', STUB_CATALOG=LAB + '/catalog.json', STUB_WATCH='agents-note-of-one,' + LAB + '/one,' + LAB + '/two')
    stub = subprocess.Popen([sys.executable, '-I', HERE + '/stubhoosh.py', str(PORT)], stdout=stublog, stderr=subprocess.STDOUT, env=stubenv)
    daimonp = None
    if DAIMON:
        os.makedirs(LAB + '/d', exist_ok=True)
        daimonp = subprocess.Popen([DAIMON, 'serve', str(DPORT), '--data-dir', LAB + '/d'], stdout=open(LAB + '/daimon.log', 'w'), stderr=subprocess.STDOUT, env=env)
    import socket
    t0 = time.time()
    for port in [PORT] + [DPORT] * bool(DAIMON):
        while time.time() - t0 < 20:              # a cold Python on a small host loses a fixed sleep
            try:
                socket.create_connection(('127.0.0.1', port), 1).close()
                break
            except OSError:
                time.sleep(0.1)
    try:
        run(env)
    finally:
        stub.kill()
        if daimonp:
            daimonp.kill()
    if SCHEMA is not None:
        check('frames were validated against the published schema', Client.schema_ok > 100, Client.schema_ok)
        print('schema-checked frames:', Client.schema_ok)
    bad = [n for n, ok in results if not ok]
    tidy(LAB, 'THOTH_ACP_LAB', not bad)
    print('%d steps, %d failed' % (len(results), len(bad)))
    return 1 if bad else 0

def run(env):
    one = LAB + '/one'
    two = LAB + '/two'
    nap = str(70000 + os.getpid() % 20000)                                 # a `sleep` that is this run's own

    def running():
        return subprocess.run(['pgrep', '-xf', 'sleep ' + nap], capture_output=True).stdout != b''

    def begun(c):
        """Wait until that sleep runs."""
        t = time.time()
        while not running() and time.time() - t < 10:
            c.pump(0.05)
        return running()

    # --- the handshake and a session -----------------------------------------------------------------------------------------------
    c = Client(env, LAB + '/launch')
    r = c.request('session/new', {'cwd': one, 'mcpServers': []})
    check('a session before initialize is refused', r and r.get('error', {}).get('code') == -32600, r)
    r = c.request('initialize', {'protocolVersion': 1, 'clientCapabilities': {'fs': {'readTextFile': False, 'writeTextFile': False}}, 'clientInfo': {'name': 'drive', 'version': '1'}})
    res = (r or {}).get('result', {})
    check('initialize answers version 1', res.get('protocolVersion') == 1, r)
    check('...and names the agent', res.get('agentInfo', {}).get('name') == 'thoth' and res.get('agentInfo', {}).get('version'), r)
    caps = res.get('agentCapabilities', {})
    check('...and offers to load, list and resume sessions (0.62.0)', caps.get('loadSession') is True and caps.get('sessionCapabilities') == {'list': {}, 'resume': {}}, r)
    check('...and promises only what it has', caps.get('promptCapabilities', {}).get('image') is False and 'close' not in caps.get('sessionCapabilities', {}), r)
    check('...and asks no auth', res.get('authMethods') == [], r)
    r = c.request('session/new', {'cwd': 'relative/dir', 'mcpServers': []})
    check('a relative cwd is invalid params', r and r.get('error', {}).get('code') == -32602, r)
    sid = c.new_session(one)
    check('session/new gives an id', isinstance(sid, str) and len(sid) == 16 and all(ch in '0123456789abcdef' for ch in sid), sid)

    # --- a plain turn --------------------------------------------------------------------------------------------------------------
    rsp, up, _ = c.turn(sid, 'hello')
    check('a prompt streams the reply', text_of(up).count('hello from stub') == 1, up)
    check("the model gets the session's AGENTS.md, not the launch directory's", watched('agents-note-of-one'))
    check("...and is told the session's directory", watched(one))
    check('...and ends end_turn', stop_of(rsp) == 'end_turn', rsp)
    rsp, up, _ = c.turn(sid, 'think: fish')
    check('reasoning is a thought chunk', len(text_of(up, 'agent_thought_chunk')) > 0, up)
    check('...and the answer a message chunk', 'answer about fish' in text_of(up), up)
    rsp, up, _ = c.turn(sid, 'cut: long')
    check('a reply cut at the ceiling is max_tokens', stop_of(rsp) == 'max_tokens', rsp)
    rsp, up, _ = c.turn(sid, 'refuse')
    check("a provider's refusal is refusal", stop_of(rsp) == 'refusal', rsp)
    # 0.63.1: a turn that failed says why. An editor has the error's message and nothing else.
    def why_of(r):
        e = (r or {}).get('error', {})
        return e.get('message') if e.get('code') == -32603 else None
    cut = 'the reply was cut off by the provider (HTTP 529): Overloaded, try later'
    rsp, up, _ = c.turn(sid, 'broke: tides')
    check("a reply the provider's error cut off is an error that says so", why_of(rsp) == cut and 'partial answer about tides' in text_of(up), rsp)
    rsp, up, _ = c.turn(sid, '/retry')
    check('...and /retry of it fails in the same words', why_of(rsp) == cut, rsp)
    closed = 'the reply was cut off: the gateway closed the stream before its end'
    rsp, up, _ = c.turn(sid, 'died: tides')
    check('a reply the gateway closed the stream on', why_of(rsp) == closed, rsp)
    rsp, up, _ = c.turn(sid, '/retry')
    check('...and /retry of that', why_of(rsp) == closed, rsp)
    rsp, up, _ = c.turn(sid, 'ended: tides')
    check('a line reset behind the finish reason is a whole reply', stop_of(rsp) == 'end_turn' and text_of(up) == 'answer about tides', (rsp, text_of(up)))
    rsp, up, _ = c.turn(sid, 'callbroke: [["read_file", {"path": "only-in-one.txt"}]]')
    check('...and so is one cut behind a whole call, which is not run', why_of(rsp) == cut and not [u for u in up if u['sessionUpdate'].startswith('tool_call')], (rsp, up))
    rsp, up, _ = c.turn(sid, 'thinkbroke: moons')
    check('an error behind a thought is told with its status and reason', why_of(rsp) == 'the provider stopped before an answer (HTTP 529): Overloaded, try later', rsp)
    rsp, up, _ = c.turn(sid, 'thought: stars')
    check('a thought alone is told as one', why_of(rsp) == 'the model thought and gave no answer', rsp)
    rsp, up, _ = c.turn(sid, 'md')
    check('markdown reaches the editor as written, unpainted', '# ' in text_of(up) and '\x1b' not in text_of(up), up)
    rsp, up, _ = c.turn(sid, 'big: 300000', secs=60)
    t = text_of(up)
    check('a 300 KB reply arrives whole', 'END-OF-REPLY' in t and len(t) > 290000, len(t))
    check('...and ends end_turn', stop_of(rsp) == 'end_turn', rsp)

    # --- tools and the session's directory -----------------------------------------------------------------------------------------
    rsp, up, perms = c.turn(sid, 'read: only-in-one.txt')
    calls = [u for u in up if u['sessionUpdate'] == 'tool_call']
    done = [u for u in up if u['sessionUpdate'] == 'tool_call_update']
    check('a read is a tool_call of kind read', len(calls) == 1 and calls[0]['kind'] == 'read' and calls[0]['status'] == 'in_progress', up)
    check('...with an absolute location in the session', calls and calls[0].get('locations') == [{'path': one + '/only-in-one.txt'}], calls)
    check('...and its arguments as an object', calls and calls[0].get('rawInput') == {'path': 'only-in-one.txt'}, calls)
    check('...which is answered by id', done and done[0]['toolCallId'] == calls[0]['toolCallId'] and done[0]['status'] == 'completed', done)
    check("...with the text only the session's directory holds", done and 'the-text-of-one' in json.dumps(done[0].get('content')), done)
    check('...and asked nothing', perms == [], perms)
    rsp, up, perms = c.turn(sid, 'read: ' + LAB + '/outside.txt')
    done = [u for u in up if u['sessionUpdate'] == 'tool_call_update']
    check('a read outside the project does not return the file', done and 'the-text-outside' not in json.dumps(done[0].get('content', '')), done)

    # --- permission ----------------------------------------------------------------------------------------------------------------
    rsp, up, perms = c.turn(sid, 'run: touch marker-once', answer='once')
    check('a shell call asks through the editor', len(perms) == 1, perms)
    check('...naming the command', perms and 'touch marker-once' in perms[0]['params']['toolCall'].get('title', ''), perms)
    check('...about the call just shown', perms and [u for u in up if u['sessionUpdate'] == 'tool_call'][0]['toolCallId'] == perms[0]['params']['toolCall']['toolCallId'], perms)
    check('...offering all three', perms and {o['kind'] for o in perms[0]['params']['options']} == {'allow_once', 'allow_always', 'reject_once'}, perms)
    check("allow once ran it, in the session's directory", os.path.exists(one + '/marker-once'))
    check('...not in the directory thoth was launched from', not os.path.exists(LAB + '/launch/marker-once'))
    check('...and ended well', stop_of(rsp) == 'end_turn', rsp)
    rsp, up, perms = c.turn(sid, 'run: touch marker-once', answer='once')
    check('allow once does not stick: the same command asks again', len(perms) == 1, perms)
    rsp, up, perms = c.turn(sid, 'run: touch marker-reject', answer='reject')
    check('reject does not run it', not os.path.exists(one + '/marker-reject') and len(perms) == 1, perms)
    check('...and the call says failed', [u for u in up if u['sessionUpdate'] == 'tool_call_update'][0]['status'] == 'failed', up)
    rsp, up, perms = c.turn(sid, 'run: touch marker-cancelled', answer='cancelled')
    check('a cancelled answer does not run it', not os.path.exists(one + '/marker-cancelled'), perms)
    rsp, up, perms = c.turn(sid, 'run: touch marker-unknown', answer='no-such-option')
    check('an option never offered does not run it', not os.path.exists(one + '/marker-unknown'), perms)
    rsp, up, perms = c.turn(sid, 'run: touch marker-err', answer={'error': {'code': -32000, 'message': 'no'}})
    check('an error answer does not run it', not os.path.exists(one + '/marker-err'), perms)
    rsp, up, perms = c.turn(sid, 'run: touch marker-shape', answer={'result': {'outcome': 'selected', 'optionId': 'once'}})
    check('an answer of the wrong shape does not run it', not os.path.exists(one + '/marker-shape'), perms)
    rsp, up, perms = c.turn(sid, 'run: touch marker-session', answer='session')
    check('allow for the session runs it', os.path.exists(one + '/marker-session') and len(perms) == 1, perms)
    os.unlink(one + '/marker-session')
    rsp, up, perms = c.turn(sid, 'run: touch marker-session')
    check('...and that exact command does not ask again', os.path.exists(one + '/marker-session') and perms == [], perms)
    rsp, up, perms = c.turn(sid, 'run: touch marker-session2', answer='reject')
    check('...but another command does', len(perms) == 1 and not os.path.exists(one + '/marker-session2'), perms)

    # --- a child cannot reach the protocol -----------------------------------------------------------------------------------------
    rsp, up, perms = c.turn(sid, 'run: cat; echo child-finished; echo child-stderr 1>&2', answer='once')
    check('a command that reads stdin ends, and eats no protocol byte', stop_of(rsp) == 'end_turn' and 'child-finished' in json.dumps(up), up)

    # --- cancelling ----------------------------------------------------------------------------------------------------------------
    mark = len(c.frames)
    rid = c.prompt_async(sid, 'slow: x')
    f = c.wait(lambda f: f.get('method') == 'session/update' and f['params']['update']['sessionUpdate'] == 'agent_message_chunk', 15, mark)
    check('a slow reply starts', f is not None)
    t0 = time.time()
    c.send({'jsonrpc': '2.0', 'method': 'session/cancel', 'params': {'sessionId': sid}})
    r = c.wait(lambda f: f.get('id') == rid and 'method' not in f, 10)
    check('session/cancel ends it cancelled', stop_of(r) == 'cancelled', r)
    check('...promptly', time.time() - t0 < 3, time.time() - t0)
    rsp, up, _ = c.turn(sid, 'hello')
    check('and the next prompt runs as usual', 'hello from stub' in text_of(up) and stop_of(rsp) == 'end_turn', rsp)

    mark = len(c.frames)
    rid = c.prompt_async(sid, 'run: sleep ' + nap)
    p = c.wait(lambda f: f.get('method') == 'session/request_permission', 15, mark)
    c.send({'jsonrpc': '2.0', 'id': p['id'], 'result': {'outcome': {'outcome': 'selected', 'optionId': 'once'}}})
    up = begun(c)
    t0 = time.time()
    c.send({'jsonrpc': '2.0', 'method': 'session/cancel', 'params': {'sessionId': sid}})
    r = c.wait(lambda f: f.get('id') == rid and 'method' not in f, 15)
    check('session/cancel stops a running command', up and stop_of(r) == 'cancelled' and not running(), (up, r))
    check('...without waiting it out', time.time() - t0 < 6, time.time() - t0)

    mark = len(c.frames)
    rid = c.prompt_async(sid, 'run: touch marker-pending')
    p = c.wait(lambda f: f.get('method') == 'session/request_permission', 15, mark)
    c.send({'jsonrpc': '2.0', 'method': 'session/cancel', 'params': {'sessionId': sid}})
    r = c.wait(lambda f: f.get('id') == rid and 'method' not in f, 10)
    check('a cancel during a pending permission ends the turn, with no answer needed', stop_of(r) == 'cancelled', r)
    c.send({'jsonrpc': '2.0', 'id': p['id'], 'result': {'outcome': {'outcome': 'selected', 'optionId': 'once'}}})
    c.pump(0.4)
    check('...and a late allow does nothing', not os.path.exists(one + '/marker-pending'))

    # --- other requests while a turn runs ------------------------------------------------------------------------------------------
    mark = len(c.frames)
    rid = c.prompt_async(sid, 'slow: x')
    c.wait(lambda f: f.get('method') == 'session/update', 15, mark)
    c.send({'jsonrpc': '2.0', 'id': 5151, 'method': 'session/new', 'params': {'cwd': two, 'mcpServers': []}})
    e = c.wait(lambda f: f.get('id') == 5151, 5)
    check('a request during a turn is refused under its own id', e and e.get('error', {}).get('code') == -32603, e)
    c.send({'jsonrpc': '2.0', 'id': 5152, 'method': 'session/prompt', 'params': {'sessionId': sid, 'prompt': [{'type': 'text', 'text': 'x'}]}})
    e = c.wait(lambda f: f.get('id') == 5152, 5)
    check('...a second prompt too', e and 'error' in e, e)
    c.send({'jsonrpc': '2.0', 'method': 'session/cancel', 'params': {'sessionId': 'somebody-else'}})
    c.pump(0.8)
    check('a cancel for another session is not this one', not [f for f in c.frames if f.get('id') == rid], rid)
    c.send({'jsonrpc': '2.0', 'method': 'session/cancel', 'params': {'sessionId': sid}})
    r = c.wait(lambda f: f.get('id') == rid and 'method' not in f, 10)
    check('...and the running prompt keeps its own id', stop_of(r) == 'cancelled', r)

    # --- two sessions --------------------------------------------------------------------------------------------------------------
    sid2 = c.new_session(two)
    check('a second session is another id', sid2 != sid, sid2)
    rsp, up, _ = c.turn(sid2, 'read: only-in-two.txt')
    d = [u for u in up if u['sessionUpdate'] == 'tool_call_update']
    check('the second session works in its own directory', d and 'the-text-of-two' in json.dumps(d[0].get('content')), d)
    check("...without the first one's AGENTS.md", not watched('agents-note-of-one'))
    check('...and is told its own directory', watched(two) and not watched(one))
    check('...and its updates carry its id', all(f['params']['sessionId'] == sid2 for f in c.frames[-3:] if f.get('method') == 'session/update'))
    rsp, up, _ = c.turn(sid, 'read: only-in-one.txt')
    d = [u for u in up if u['sessionUpdate'] == 'tool_call_update']
    check('the first is back in its own', d and 'the-text-of-one' in json.dumps(d[0].get('content')), d)

    # --- a project's own config follows its session ------------------------------------------------------------------------------------
    sid3 = c.new_session(LAB + '/three')
    rsp, up, perms = c.turn(sid3, 'run: touch marker-three', answer='once')
    check("a session's project config applies: its shell is off", perms == [] and not os.path.exists(LAB + '/three/marker-three'), (perms, up))
    rsp, up, perms = c.turn(sid, 'run: touch marker-back', answer='once')
    check('...and only there: another session is as it was', len(perms) == 1 and os.path.exists(one + '/marker-back'), perms)

    # --- links ---------------------------------------------------------------------------------------------------------------------
    c.next += 1
    rid = c.next
    c.send({'jsonrpc': '2.0', 'id': rid, 'method': 'session/prompt', 'params': {'sessionId': sid, 'prompt': [
        {'type': 'text', 'text': 'what is in this'}, {'type': 'resource_link', 'uri': 'file://' + one + '/only-in-one.txt', 'name': 'x'}]}})
    r = c.wait(lambda f: f.get('id') == rid, 20)
    check('a resource_link prompt runs', stop_of(r) == 'end_turn', r)
    c.next += 1
    rid = c.next
    c.send({'jsonrpc': '2.0', 'id': rid, 'method': 'session/prompt', 'params': {'sessionId': sid, 'prompt': [{'type': 'image', 'data': 'AAAA', 'mimeType': 'image/png'}]}})
    r = c.wait(lambda f: f.get('id') == rid, 10)
    check('an image block is refused', r and r.get('error', {}).get('code') == -32602, r)

    # --- a write's change, with its question and on its call (0.62.1) ----------------------------------------------------------------
    def edit_round(old, new):
        return 'round: [["edit", {"path": "editme.txt", "old_string": "%s", "new_string": "%s"}]]' % (old, new)
    rsp, up, perms = c.turn(sid, edit_round('before', 'after'), answer='once')
    tc = perms[0]['params']['toolCall'] if perms else {}
    diffs = [x for x in tc.get('content', []) if x.get('type') == 'diff']
    check('an edit is asked about with its change', len(diffs) == 1 and tc.get('kind') == 'edit' and tc.get('locations') == [{'path': one + '/editme.txt'}], tc)
    check('...the whole file before and after', diffs and diffs[0].get('path') == one + '/editme.txt' and diffs[0].get('oldText') == 'line\nbefore\n' and diffs[0].get('newText') == 'line\nafter\n', diffs)
    done = [u for u in up if u['sessionUpdate'] == 'tool_call_update']
    dd = [x for x in (done[0].get('content') or []) if x.get('type') == 'diff'] if done else []
    check('...and the call, made, carries it', done and done[0]['status'] == 'completed' and dd and dd[0].get('newText') == 'line\nafter\n', done)
    check('...and the file is as shown', open(one + '/editme.txt').read() == 'line\nafter\n')
    rsp, up, perms = c.turn(sid, edit_round('after', 'never'), answer='reject')
    done = [u for u in up if u['sessionUpdate'] == 'tool_call_update']
    check('a refused edit is shown in its question', perms and [x for x in perms[0]['params']['toolCall'].get('content', []) if x.get('type') == 'diff'], perms)
    check('...and on no call', done and done[0]['status'] == 'failed' and not [x for x in (done[0].get('content') or []) if x.get('type') == 'diff'], done)
    check('...and nothing is written', open(one + '/editme.txt').read() == 'line\nafter\n')
    rsp, up, perms = c.turn(sid, 'round: [["create_file", {"path": "made.txt", "content": "new\\n"}]]', answer='once')
    cd = [x for x in perms[0]['params']['toolCall'].get('content', []) if x.get('type') == 'diff'] if perms else []
    check('a new file is a change from nothing', cd and cd[0].get('oldText') is None and cd[0].get('newText') == 'new\n', cd)
    check('...made', open(one + '/made.txt').read() == 'new\n' if os.path.exists(one + '/made.txt') else False)

    # --- the slash commands an editor is offered (0.62.2) -----------------------------------------------------------------------------
    cu = [f['params']['update'] for f in c.frames if f.get('method') == 'session/update' and f['params']['update']['sessionUpdate'] == 'available_commands_update' and f['params']['sessionId'] == sid]
    names = [x['name'] for x in cu[0]['availableCommands']] if cu else []
    check('a session is told its commands', {'rewind', 'diff', 'retry', 'context', 'compact'} <= set(names) and 'quit' not in names, names)
    def fenced(up):
        t = text_of(up)
        return t.startswith('```') and t.rstrip().endswith('```'), t
    rsp, up, _ = c.turn(sid, '/rewind')
    ok, t = fenced(up)
    check('/rewind lists the writes, fenced', ok and 'editme.txt' in t and 'made.txt' in t and stop_of(rsp) == 'end_turn', t[:400])
    rsp, up, _ = c.turn(sid, '/rewind last')
    check('/rewind last undoes the last turn that wrote: the new file goes', not os.path.exists(one + '/made.txt'), text_of(up)[:300])
    rsp, up, _ = c.turn(sid, '/diff')
    ok, t = fenced(up)
    check('/diff answers, fenced, here with no repository to compare', ok and 'no git' in t, t[:300])
    rsp, up, _ = c.turn(sid, '/tools trust x')
    check('/tools trust is the terminal\'s', 'Run it in the terminal' in text_of(up), text_of(up)[:300])
    m0 = len(open(LAB + '/stub.log', errors='replace').read())
    rsp, up, _ = c.turn(sid, '/quit')
    check('a command not offered goes to the model', 'POST' in open(LAB + '/stub.log', errors='replace').read()[m0:] and 'hello from stub' in text_of(up), text_of(up)[:200])
    s2b = c.new_session(two)
    rsp, up, perms = c.turn(s2b, 'round: [["edit", {"path": "editme2.txt", "old_string": "second", "new_string": "SECOND"}]]', answer='once')
    done = [u for u in up if u['sessionUpdate'] == 'tool_call_update']
    check('an edit in a second project is made (0.62.1 refused it: no checkpoint directory there)', done and done[0]['status'] == 'completed' and open(two + '/editme2.txt').read() == 'SECOND\n', done)
    rsp, up, _ = c.turn(s2b, '/rewind')
    t = text_of(up)
    check('...and /rewind there lists that project\'s writes only', 'editme2.txt' in t and 'editme.txt' not in t.replace('editme2.txt', ''), t[:400])

    # --- garbage -------------------------------------------------------------------------------------------------------------------
    def ping(name):
        r = c.request('session/close', {'sessionId': 'x'}, secs=20)
        check(name, r and r.get('error', {}).get('code') == -32601, r)
    junk = [
        ('garbage', b'not json at all\n'),
        ('nul bytes', b'\x00\x00\x00\x00{"id":1}\x00\n'),
        ('invalid utf-8', b'{"id":"\xff\xfe","method":"x"}\n'),
        ('a lone brace', b'{\n'),
        ('deep arrays', b'[' * 1000000 + b'\n'),
        ('deep objects', b'{"a":' * 500000 + b'\n'),
        ('an oversized line', b'x' * (6 * 1024 * 1024) + b'\n'),
        ('an oversized string', b'{"id":9,"method":"' + b'a' * (5 * 1024 * 1024) + b'"}\n'),
        ('many empty lines', b'\n' * 100000),
        ('crlf', b'{"id":123,"method":"nope"}\r\n'),
    ]
    for name, blob in junk:
        c.raw(blob)
        ping('alive after ' + name)
    check('the process survived the garbage', c.alive(), c.err[-400:])

    # --- the wire, over everything above ---------------------------------------------------------------------------------------------
    check('every line on stdout was strict JSON-RPC, in shape', c.violations == [], c.violations[:3])
    check('stdout has no partial frame left', c.buf == b'', c.buf[:200])
    rc = c.close()
    check('closing stdin ends the process cleanly', rc == 0, (rc, c.err[-300:]))
    check('nothing of the conversation went to stderr', b'hello from stub' not in c.err, c.err[-300:])

    # --- the client going away -------------------------------------------------------------------------------------------------------
    c = Client(env, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    mark = len(c.frames)
    rid = c.prompt_async(s, 'slow: x')
    c.wait(lambda f: f.get('method') == 'session/update', 15, mark)
    t0 = time.time()
    c.p.stdin.close()
    try:
        c.p.wait(10)
        ok = True
    except subprocess.TimeoutExpired:
        c.p.kill()
        ok = False
    check('stdin closing mid-turn ends the turn and the process', ok and time.time() - t0 < 5 and c.p.returncode == 0, (ok, c.p.returncode))

    c = Client(env, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    mark = len(c.frames)
    rid = c.prompt_async(s, 'run: touch marker-gone')
    c.wait(lambda f: f.get('method') == 'session/request_permission', 15, mark)
    c.p.stdin.close()
    try:
        c.p.wait(10)
        ok = True
    except subprocess.TimeoutExpired:
        c.p.kill()
        ok = False
    check('the client dying at a permission prompt denies', ok and not os.path.exists(one + '/marker-gone'), ok)

    c = Client(env, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    c.prompt_async(s, 'big: 2000000')
    c.p.stdout.close()
    try:
        c.p.wait(15)
        ok = True
    except subprocess.TimeoutExpired:
        c.p.kill()
        ok = False
    check('a reader that goes away is not a death by SIGPIPE', ok and c.p.returncode == 0, c.p.returncode)

    # --- a launch with nothing configured -------------------------------------------------------------------------------------------
    e2 = dict(HOME=LAB + '/launch', PATH='/usr/bin:/bin', PWD=LAB + '/launch')
    c = Client(e2, LAB + '/launch')
    r = c.request('initialize', {'protocolVersion': 1})
    check('with no config it still speaks', r and r.get('result', {}).get('protocolVersion') == 1, (r, c.err[-300:]))
    s = c.new_session(one)
    rsp, up, _ = c.turn(s, 'hello', secs=30)
    check('...and a turn with no gateway is an error, not silence', rsp and ('error' in rsp), rsp)
    check('...still clean JSON-RPC', c.violations == [], c.violations[:3])
    check('...and exits cleanly', c.close() == 0)

    # --- a config file that is damaged (0.63.1) ---------------------------------------------------------------------------------------
    for d in ('home8/.thoth', 'plain', 'guarded/.thoth', 'layered/.thoth', 'alone/.thoth', 'home9'):
        os.makedirs(LAB + '/' + d, exist_ok=True)
    mine = LAB + '/home8/.thoth/config.cyml'
    good = '[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\n[shell]\nenabled = true\n' % PORT
    bad = good + '[hooks]\npre_tool = "exit 1\n'
    told = '~/.thoth/config.cyml, line 7: the " is never closed'
    def put(path, text):
        open(path, 'w').write(text)
    def enter(c, cwd):
        return c.request('session/new', {'cwd': cwd, 'mcpServers': []})
    put(LAB + '/guarded/.thoth/config.cyml', '[shell]\ndeny = ["*marker-guarded*"]\n')
    put(LAB + '/layered/.thoth/config.cyml', '[shell]\ndeny = ["*marker-layered*"]\n')
    e8 = dict(HOME=LAB + '/home8', PATH='/usr/bin:/bin', PWD=LAB + '/launch')
    # thoth started on it
    put(mine, bad)
    c = Client(e8, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    c.pump(0.2)
    off = told + '; thoth is unconfigured until it is repaired and thoth is started again'
    check('a config damaged at the start is on stderr with its line', c.err.decode() == 'thoth: ' + off + '\n', c.err)
    s = c.new_session(LAB + '/plain')
    for n in ('a prompt says so in the conversation', '...the next one too'):
        rsp, up, _ = c.turn(s, 'hello')
        check(n, text_of(up) == '(' + off + '.)\n\n' and 'error' in rsp, (rsp, text_of(up)))
    check('...and a project with a config of its own is refused for it', why_of(enter(c, LAB + '/guarded')) == off, c.frames[-1])
    put(mine, good)
    s = c.new_session(LAB + '/guarded')
    for n in ('repaired, a prompt says that thoth has to be started again', '...the next one too'):
        rsp, up, _ = c.turn(s, 'hello')
        check(n, text_of(up) == '(thoth was started without its config; start thoth again to use it.)\n\n' and 'error' in rsp, (rsp, text_of(up)))
    check('...all in clean JSON-RPC', c.violations == [] and c.close() == 0, c.violations[:3])
    # damaged while thoth runs
    c = Client(e8, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    plain = c.new_session(LAB + '/plain')
    put(mine, bad)
    check("a project's own guards are not dropped for the damage: it is refused, with the file and the line", why_of(enter(c, LAB + '/guarded')) == told, c.frames[-1])
    check('...which stderr has, with what stays', c.err.decode() == 'thoth: ' + told + '; the config loaded before stays in use\n', c.err)
    rsp, up, _ = c.turn(plain, 'hello')
    check('...while the session that was open goes on, and says it once', stop_of(rsp) == 'end_turn' and text_of(up).startswith('(' + told + '; the config loaded before stays in use.)\n\nhello from stub'), text_of(up))
    put(mine, good)
    s = c.new_session(LAB + '/guarded')
    rsp, up, _ = c.turn(s, 'run: touch marker-guarded', answer='once')
    check('repaired, it opens, and its guards hold', stop_of(rsp) == 'end_turn' and not os.path.exists(LAB + '/guarded/marker-guarded'), text_of(up))
    layered = c.new_session(LAB + '/layered')
    put(mine, bad)
    check("another project's settings do not go into a new directory", why_of(enter(c, LAB + '/plain')) == told, c.frames[-1])
    rsp, up, _ = c.turn(layered, 'run: touch marker-layered', answer='once')
    check('...and the project they belong to goes on with them', stop_of(rsp) == 'end_turn' and not os.path.exists(LAB + '/layered/marker-layered'), rsp)
    check('...all in clean JSON-RPC', c.violations == [] and c.close() == 0, c.violations[:3])
    # no global file at all
    put(LAB + '/alone/.thoth/config.cyml', good)
    c = Client(dict(e8, HOME=LAB + '/home9', PWD=LAB + '/alone'), LAB + '/alone')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(LAB + '/alone')
    r = why_of(enter(c, LAB + '/plain')) or ''
    check("a directory with no config at all does not get another project's", r.startswith("there is no config file for this directory, and the settings in use are another project's"), r)
    rsp, up, _ = c.turn(s, 'hello')
    check('...which is still in use where it belongs', stop_of(rsp) == 'end_turn' and text_of(up) == 'hello from stub', (rsp, text_of(up)))
    put(LAB + '/guarded/.thoth/config.cyml', '[shell]\ndeny = ["*marker-guarded*"\n[ui]\nbell = true\n')
    check('...and a project whose own file is the damaged one is refused by that name', why_of(enter(c, LAB + '/guarded')) == '.thoth/config.cyml, line 2: the [ is never closed', c.frames[-1])
    # 0.63.2: a comma lost in a deny list, a file that may not be read, and a line that sets nothing
    put(LAB + '/guarded/.thoth/config.cyml', '[shell]\ndeny = ["*marker-guarded*" "*b*"]\n')
    check('...also when it only lacks a comma', why_of(enter(c, LAB + '/guarded')) == '.thoth/config.cyml, line 2: a comma is missing in the list', c.frames[-1])
    if os.geteuid() != 0:
        os.chmod(LAB + '/guarded/.thoth/config.cyml', 0)
        check('...or may not be read', why_of(enter(c, LAB + '/guarded')) == '.thoth/config.cyml could not be read', c.frames[-1])
        os.chmod(LAB + '/guarded/.thoth/config.cyml', 0o600)
    check('...in clean JSON-RPC, to the end', c.violations == [] and c.close() == 0, c.violations[:3])
    if os.geteuid() != 0:                    # a `.thoth` that may not be entered, below a project's config
        os.makedirs(LAB + '/layered/sub/.thoth')
        os.chmod(LAB + '/layered/sub/.thoth', 0)
        put(mine, good)
        c = Client(e8, LAB + '/launch')
        c.request('initialize', {'protocolVersion': 1})
        s = c.new_session(LAB + '/layered/sub')
        rsp, up, _ = c.turn(s, 'run: touch marker-layered', answer='once')
        shut = '.thoth/config.cyml could not be read; the next config found is used'
        check("a closed .thoth is told of in the conversation, and the project's config above it holds", stop_of(rsp) == 'end_turn' and text_of(up).startswith('(' + shut + '.)\n\n') and not os.path.exists(LAB + '/layered/sub/marker-layered'), text_of(up))
        rsp, up, _ = c.turn(s, 'hello')
        check('...once', text_of(up) == 'hello from stub', text_of(up))
        check('...and on stderr', c.err.decode() == 'thoth: ' + shut + '\n', c.err)
        check('...in clean JSON-RPC, to the end', c.violations == [] and c.close() == 0, c.violations[:3])
        os.chmod(LAB + '/layered/sub/.thoth', 0o700)
    told = '~/.thoth/config.cyml, line 6: a comma is missing in the list'
    put(mine, good + 'deny = ["*a*" "*b*"]\n')
    c = Client(e8, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(LAB + '/plain')
    rsp, up, _ = c.turn(s, 'run: touch marker-plain', answer='once')
    check("a comma lost in one's own deny list: no turn, and the line in the conversation", 'error' in rsp and told in text_of(up) and not os.path.exists(LAB + '/plain/marker-plain'), (rsp, text_of(up)))
    check('...in clean JSON-RPC, to the end', c.violations == [] and c.close() == 0, c.violations[:3])
    put(mine, good.replace('[shell]', 'remember the model\n[shell]') + 'enabled = yes\n')
    c = Client(e8, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    c.pump(0.2)
    check('what sets nothing is on stderr, with its line', c.err.decode() == 'thoth: ignoring unrecognised config key(s): ~/.thoth/config.cyml, line 4 (not a setting), '
          'shell.enabled (set twice; only the last is read), shell.enabled (neither true nor false; taken as false)\n', c.err)
    s = c.new_session(LAB + '/plain')
    rsp, up, _ = c.turn(s, 'hello')
    check('...and the conversation goes on without a word of it', stop_of(rsp) == 'end_turn' and text_of(up) == 'hello from stub', (rsp, text_of(up)))
    check('...in clean JSON-RPC, to the end', c.violations == [] and c.close() == 0, c.violations[:3])
    put(mine, good)

    # --- a gateway that does not stream ---------------------------------------------------------------------------------------------
    os.makedirs(LAB + '/home2/.thoth', exist_ok=True)
    open(LAB + '/home2/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\nstream = false\ntimeout_ms = 20000\n---\n' % PORT)
    c = Client(dict(HOME=LAB + '/home2', PATH='/usr/bin:/bin', PWD=LAB + '/launch'), LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    rsp, up, _ = c.turn(s, 'hello')
    check('a blocking reply arrives once', text_of(up).count('hello from stub') == 1, up)
    check('...and ends end_turn', stop_of(rsp) == 'end_turn', rsp)
    rsp, up, _ = c.turn(s, 'broke: tides')
    check('...and a gateway that answers with an error gives its status and reason', why_of(rsp) == 'hoosh returned an error (HTTP 502): Overloaded, try later', rsp)
    c.close()
    open(LAB + '/home2/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\ntimeout_ms = 3000\n---\n' % PORT)
    c = Client(dict(HOME=LAB + '/home2', PATH='/usr/bin:/bin', PWD=LAB + '/launch'), LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    rsp, up, _ = c.turn(s, 'stall: 12')
    check('a provider gone quiet is told as that', 'the provider has stalled' in (why_of(rsp) or ''), rsp)
    rsp, up, _ = c.turn(s, 'hush: 10')
    check('...and a gateway gone quiet as that', why_of(rsp) == 'the reply was cut off: the gateway went silent', rsp)
    c.close()

    # --- a provider that wants the model's thinking back (0.63.1) ---------------------------------------------------------------------
    open(LAB + '/home2/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "deep-model"\ntimeout_ms = 20000\n---\n' % PORT)
    c = Client(dict(HOME=LAB + '/home2', PATH='/usr/bin:/bin', PWD=LAB + '/launch'), LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    had, refused = thoughts()
    rsp, up, _ = c.turn(s, 'read: only-in-one.txt')
    got, no = thoughts()
    check('a turn its provider refuses for want of the thinking ends well', stop_of(rsp) == 'end_turn' and 'done' in text_of(up), (rsp, text_of(up)))
    check('...having been refused once', no - refused == 2 and len(got) - len(had) == 2 and got[-1] and got[-1][0].startswith('thought'), (no - refused, got[len(had):]))
    check('...and the editor is told of no error', 'HTTP' not in text_of(up) and 'passed back' not in text_of(up), text_of(up))
    first = got[-1]
    c.request('session/set_config_option', {'sessionId': s, 'configId': 'model', 'value': 'stub-model'})
    rsp, up, _ = c.turn(s, 'hello')
    check('another model is sent none of it', stop_of(rsp) == 'end_turn' and thoughts() == (got, no), rsp)
    c.request('session/set_config_option', {'sessionId': s, 'configId': 'model', 'value': 'deep-model'})
    rsp, up, _ = c.turn(s, 'hello')
    got, again = thoughts()
    check('...and the first has its own again, and a word for the other\'s', stop_of(rsp) == 'end_turn' and again == no and got[-1][:1] == first and got[-1][1].startswith('thought') and got[-1][2:] == ['(not kept)'], got[-1])
    check('...all in clean JSON-RPC', c.violations == [], c.violations[:3])
    c.close()

    # --- sessions that outlast the process (0.62.0) ---------------------------------------------------------------------------------
    os.makedirs(LAB + '/home3/.thoth', exist_ok=True)
    store = LAB + '/home3/.thoth/sessions'
    open(LAB + '/home3/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\nstream = true\ntimeout_ms = 20000\n[session]\nfile = "%s"\n---\n' % (PORT, store))
    env3 = dict(HOME=LAB + '/home3', PATH='/usr/bin:/bin', PWD=LAB + '/launch')
    c = Client(env3, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    mark = len(c.frames)
    rsp, up, _ = c.turn(s, 'hello')
    info = [u for u in up if u['sessionUpdate'] == 'session_info_update']
    check('a prompt ends by naming the session and when it was used', info and info[-1].get('title') == 'hello' and ISO.match(info[-1].get('updatedAt', '')), info)
    rsp, up, _ = c.turn(s, 'read: only-in-one.txt')
    check('premise: a turn with a tool', stop_of(rsp) == 'end_turn', rsp)
    r = c.request('session/list', {})
    lst = (r or {}).get('result', {}).get('sessions', [])
    mine = [x for x in lst if x.get('sessionId') == s]
    check('session/list lists it', len(mine) == 1 and mine[0].get('cwd') == one and mine[0].get('title') == 'hello' and ISO.match(mine[0].get('updatedAt', '')), r)
    r = c.request('session/list', {'cwd': two})
    check('...and not under another directory', r and s not in json.dumps(r['result']), r)
    s2 = c.new_session(two)
    r = c.request('session/list', {'cwd': two})
    check('a session nothing was said in is not listed', r and s2 not in json.dumps(r['result']), r)
    check('...in clean JSON-RPC', c.violations == [], c.violations[:3])
    check('...and it exits cleanly', c.close() == 0)
    check('the store is the operator\'s own file', os.path.exists(store) and (os.stat(store).st_mode & 0o777) == 0o600, oct(os.stat(store).st_mode) if os.path.exists(store) else 'missing')
    c = Client(env3, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    r = c.request('session/list', {'cwd': one})
    check('another process lists the session', r and s in json.dumps(r['result']), r)
    c.sessions.add(s)
    mark = len(c.frames)
    r = c.request('session/load', {'sessionId': s, 'cwd': one, 'mcpServers': []}, secs=20)
    ups = [f['params']['update'] for f in c.frames[mark:] if f.get('method') == 'session/update']
    kinds = [u['sessionUpdate'] for u in ups]
    hist = [f for f in c.frames[mark:] if f.get('method') == 'session/update' and f['params']['update']['sessionUpdate'] not in ('available_commands_update', 'config_option_update', 'usage_update')]
    check('...and loads it: the answer comes after the history', r and set(r.get('result', {'none': 0})) <= {'configOptions'} and c.frames.index(r) > max([c.frames.index(f) for f in hist] or [0]), (r, kinds))
    users = [u['content']['text'] for u in ups if u['sessionUpdate'] == 'user_message_chunk']
    check('...what the operator said, in order', users == ['hello', 'read: only-in-one.txt'], users)
    check('...and what the model said', text_of(ups).count('hello from stub') >= 1, kinds)
    calls = [u for u in ups if u['sessionUpdate'] == 'tool_call']
    check('...and the tool it called, ended, with its arguments', calls and calls[0].get('kind') == 'read' and calls[0].get('status') == 'completed' and calls[0].get('rawInput') == {'path': 'only-in-one.txt'}, calls)
    check('...and what it gave back', calls and 'the-text-of-one' in json.dumps(calls[0].get('content')), calls)
    rsp, up, _ = c.turn(s, 'hello')
    check('a loaded session takes a prompt', stop_of(rsp) == 'end_turn', rsp)
    sent = __import__('re').findall(r'msgs (\d+) reply', open(LAB + '/stub.log', errors='replace').read())
    check('...and the model reads the conversation before it', sent and int(sent[-1]) > 3, sent[-3:])
    mark = len(c.frames)
    r = c.request('session/resume', {'sessionId': s, 'cwd': two}, secs=20)
    check('session/resume answers with no history', r and set(r.get('result', {'none': 0})) <= {'configOptions'} and not [f for f in c.frames[mark:] if f.get('method') == 'session/update' and f['params']['update']['sessionUpdate'] not in ('available_commands_update', 'config_option_update', 'usage_update')], r)
    r = c.request('session/load', {'sessionId': '0000000000000000', 'cwd': one, 'mcpServers': []})
    check('loading a session nobody made is -32002', r and r.get('error', {}).get('code') == -32002, r)
    r = c.request('session/list', {'cursor': 'not-ours'})
    check('a cursor thoth did not give is invalid params', r and r.get('error', {}).get('code') == -32602, r)
    check('...all in clean JSON-RPC', c.violations == [], c.violations[:3])
    check('...and it exits cleanly', c.close() == 0)
    # a relative store would follow the process from project to project
    os.makedirs(LAB + '/home4/.thoth', exist_ok=True)
    open(LAB + '/home4/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\n[session]\nfile = "rel-sessions"\n---\n' % PORT)
    c = Client(dict(HOME=LAB + '/home4', PATH='/usr/bin:/bin', PWD=LAB + '/launch'), LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s4 = c.new_session(two)
    rsp, up, _ = c.turn(s4, 'hello')
    c.close()
    check('a relative [session].file is refused, and said to be', b'relative [session].file is not used' in c.err, c.err[-300:])
    check('...so no store lands in a project', not os.path.exists(two + '/rel-sessions') and not os.path.exists(LAB + '/launch/rel-sessions'))

    # --- the model's question, as a form (0.62.3) --------------------------------------------------------------------------------------
    os.makedirs(LAB + '/home5/.thoth', exist_ok=True)
    open(LAB + '/home5/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\n[ask]\nenabled = true\n---\n' % PORT)
    env5 = dict(HOME=LAB + '/home5', PATH='/usr/bin:/bin', PWD=LAB + '/launch')
    FORMS = {'protocolVersion': 1, 'clientCapabilities': {'elicitation': {'form': {}}}}
    ASK = 'round: [["ask_user", {"question": "Which way?", "options": ["left", "right"]}]]'
    FREE = 'round: [["ask_user", {"question": "What name?"}]]'
    def told():
        """What the model read as the last tool result."""
        got = [l for l in open(LAB + '/stub.log', errors='replace') if l.startswith('TOOLRESULT')]
        return got[-1] if got else ''
    def shown(up):
        done = [u for u in up if u['sessionUpdate'] == 'tool_call_update']
        return (done[-1]['status'], json.dumps(done[-1].get('content'))) if done else (None, '')
    c = Client(env5, LAB + '/launch')
    c.forms = True
    c.request('initialize', FORMS)
    s = c.new_session(one)
    rsp, up, perms = c.turn(s, ASK, form={'action': 'accept', 'content': {'choice': '2'}})
    pp = c.asked[0]['params'] if c.asked else {}
    calls = [u for u in up if u['sessionUpdate'] == 'tool_call']
    check("the model's question reaches the editor as one form", len(c.asked) == 1 and pp.get('message') == 'Which way?' and perms == [], c.asked)
    check('...tied to the call that asked', calls and pp.get('toolCallId') == calls[0]['toolCallId'], (pp.get('toolCallId'), calls))
    check('...with its options to pick from, and a free answer', [o['title'] for o in pp.get('requestedSchema', {}).get('properties', {}).get('choice', {}).get('oneOf', [])] == ['left', 'right'] and 'answer' in pp['requestedSchema']['properties'], pp)
    check('...and the choice goes back to the model as its words', 'right' in told() and 'left' not in told(), told())
    check('...and is shown on the call', shown(up)[0] == 'completed' and 'right' in shown(up)[1], shown(up))
    rsp, up, _ = c.turn(s, FREE, form={'action': 'accept', 'content': {'answer': 'Ptah, not Thoth'}})
    check('a typed answer goes back as typed', 'Ptah, not Thoth' in told() and stop_of(rsp) == 'end_turn', told())
    secret = 'AKIA' + 'IOSFODNN7' + 'EXAMPLE'
    rsp, up, _ = c.turn(s, FREE, form={'action': 'accept', 'content': {'answer': 'use ' + secret + ' for it'}})
    check('a key typed by mistake does not reach the model', secret not in told() and 'use ' in told(), told())
    check("...nor the editor's record of the call", secret not in shown(up)[1] and 'use ' in shown(up)[1], shown(up))
    rsp, up, _ = c.turn(s, ASK, form={'action': 'decline'})
    check('a question declined is said to be, and the turn goes on', 'declined to answer' in told() and shown(up)[0] == 'failed' and stop_of(rsp) == 'end_turn', (told(), shown(up)))
    mark = len(c.frames)
    rid = c.prompt_async(s, FREE)
    q = c.wait(lambda f: f.get('method') == 'elicitation/create', 15, mark)
    c.send({'jsonrpc': '2.0', 'method': 'session/cancel', 'params': {'sessionId': s}})
    r = c.wait(lambda f: f.get('id') == rid and 'method' not in f, 10, mark)
    check('a stop with the form up ends the turn', q and stop_of(r) == 'cancelled', r)
    downs = [f for f in c.frames[mark:] if f.get('method') == '$/cancel_request']
    check('...and tells the editor to take that form down', q and len(downs) == 1 and downs[0]['params'].get('requestId') == q['id'], downs)
    c.send({'jsonrpc': '2.0', 'id': q['id'] if q else 0, 'result': {'action': 'accept', 'content': {'answer': 'too late'}}})
    rsp, up, _ = c.turn(s, FREE, form={'action': 'accept', 'content': {'answer': 'in time'}})
    check('...and an answer that comes after it answers nothing', 'in time' in told() and 'too late' not in told(), told())
    check('...all in clean JSON-RPC', c.violations == [], c.violations[:3])
    mark = len(c.frames)
    c.prompt_async(s, FREE)
    c.wait(lambda f: f.get('method') == 'elicitation/create', 15, mark)
    check('an editor that leaves with the form up ends the process cleanly', c.close() == 0, c.err[-300:])
    c = Client(env5, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1, 'clientCapabilities': {'elicitation': {'form': None, 'url': {}}}})
    s = c.new_session(one)
    rsp, up, _ = c.turn(s, FREE, secs=15)
    check('an editor without forms is sent none, and the model is told nobody could be asked', 'nobody could be asked' in told() and stop_of(rsp) == 'end_turn' and c.violations == [], (told(), c.violations[:2]))
    c.close()

    # --- the model and the persona, chosen in the editor (0.62.4) ----------------------------------------------------------------------
    os.makedirs(LAB + '/home6/.thoth', exist_ok=True)
    def config6(model):
        open(LAB + '/home6/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "%s"\n[shell]\nenabled = true\n[session]\nfile = "%s/home6/store"\n---\n' % (PORT, model, LAB))
    def catalog(**kw):
        json.dump(dict({'data': [{'id': 'claude-x', 'object': 'model', 'owned_by': 'anthropic', 'context_window': 1000000},
                                 {'id': 'llama3', 'object': 'model', 'owned_by': 'ollama'}, {'id': 'claude-y', 'object': 'model', 'owned_by': 'anthropic'}],
                        'providers': [{'provider': 'anthropic', 'status': 'healthy', 'last_check_ms': 5}, {'provider': 'ollama', 'status': 'unhealthy', 'last_check_ms': 5}]}, **kw),
                  open(LAB + '/catalog.json', 'w'))
    def runs(n=1):
        """What the last n requests to the gateway ran as: (model, the start of the system message)."""
        got = [l[3:].rstrip('\n').split(' | ', 1) for l in open(LAB + '/stub.log', errors='replace') if l.startswith('AS ')]
        return got[-n:]
    def options(m):
        """The options a message carries, by id."""
        if m is None:
            return {}
        held = m.get('result', {}).get('configOptions') or m.get('params', {}).get('update', {}).get('configOptions') or []
        return {o['id']: o for o in held}
    def at(m):
        return tuple(options(m).get(k, {}).get('currentValue') for k in ('model', 'persona'))
    def choose(c, s, k, v):
        return c.request('session/set_config_option', {'sessionId': s, 'configId': k, 'value': v})
    def updates(frames):
        return [f for f in frames if f.get('method') == 'session/update' and f['params']['update']['sessionUpdate'] == 'config_option_update']
    env6 = dict(HOME=LAB + '/home6', PATH='/usr/bin:/bin', PWD=LAB + '/launch')
    config6('stub-model')
    catalog(wait=3)
    c = Client(env6, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    t0 = time.time()
    r = c.request('session/new', {'cwd': one, 'mcpServers': []})
    took = time.time() - t0
    s = r['result']['sessionId']
    check('a new session offers the model and the persona', at(r) == ('stub-model', 'Thoth'), at(r))
    check('...without waiting for a slow gateway', took < 2.5, took)
    u = c.wait(lambda f: updates([f]) != [], 10)
    groups = [g.get('name') for g in options(u).get('model', {}).get('options', [])]
    check("...and the gateway's list follows, by provider", groups == ['Configured', 'anthropic', 'ollama'], groups)
    check('...with every archetype thoth has', len(choices_of(options(u)['persona'])) > 400 if u else False)
    catalog()
    c.turn(s, 'hello')
    thoths = runs()
    check('a prompt goes to the configured model', thoths and thoths[0][0] == 'stub-model', thoths)
    r = choose(c, s, 'model', 'claude-x')
    check('a model is chosen', at(r) == ('claude-x', 'Thoth'), at(r))
    r = choose(c, s, 'persona', 'Anubis')
    check('...and a persona', at(r) == ('claude-x', 'Anubis'), at(r))
    mark = len(c.frames)
    c.turn(s, 'hello')
    check('...and the next prompt goes to that model, as that persona', runs() and thoths and runs()[0][0] == 'claude-x' and runs()[0][1] != thoths[0][1], runs())
    check('...with nothing said again to the editor that chose', updates(c.frames[mark:]) == [])
    s2 = c.new_session(two)
    c.turn(s2, 'hello')
    check('another session keeps its own', runs() == thoths, runs())
    mark = len(c.frames)
    rid = c.prompt_async(s, 'run: true')
    q = c.wait(lambda f: f.get('method') == 'session/request_permission', 15, mark)
    r = choose(c, s, 'model', 'llama3')
    early = c.wait(lambda f: f.get('id') == rid and 'method' not in f, 0, mark) is None
    c.send({'jsonrpc': '2.0', 'id': q['id'] if q else 0, 'result': {'outcome': {'outcome': 'selected', 'optionId': 'once'}}})
    r2 = c.wait(lambda f: f.get('id') == rid and 'method' not in f, 15, mark)
    check('a model chosen while a turn runs is answered while it runs', early and at(r) == ('llama3', 'Anubis') and stop_of(r2) == 'end_turn', (early, at(r), r2))
    check('...which goes on with the one it began with', [m for m, _ in runs(2)] == ['claude-x', 'claude-x'], runs(2))
    c.turn(s, 'hello')
    check('...and the next has the new one', runs()[0][0] == 'llama3', runs())
    refused = [choose(c, s, *kv).get('error', {}).get('code') for kv in (('model', 'nowhere'), ('persona', 'Nobody'), ('mode', 'code'), ('model', True))]
    check('what was not offered is refused', refused == [-32602] * 4, refused)
    check('...a session nobody opened too', choose(c, '0123456789abcdef', 'model', 'llama3').get('error', {}).get('code') is not None)
    config6('new-house')
    rsp, up, _ = c.turn(s2, '/reload')
    told6 = [x for x in up if x['sessionUpdate'] == 'config_option_update']
    check('a configured model that moved is told to a session that follows it', len(told6) == 1 and told6[0]['configOptions'][0]['currentValue'] == 'new-house', [x['configOptions'][0]['currentValue'] for x in told6])
    c.turn(s2, 'hello')
    check('...and runs with it', runs()[0][0] == 'new-house', runs())
    # a second editor on the same store
    d = Client(env6, LAB + '/launch')
    d.request('initialize', {'protocolVersion': 1})
    d.sessions |= {s, s2}
    r = d.request('session/resume', {'sessionId': s, 'cwd': one})
    check('a session opened in another process has its model and persona', at(r) == ('llama3', 'Anubis'), at(r))
    d.turn(s, 'hello')
    check('...and runs with them', runs()[0][0] == 'llama3' and runs()[0][1] != thoths[0][1], runs())
    choose(d, s, 'persona', 'Ptah')
    c.request('session/list', {})
    mark = len(c.frames)
    c.turn(s, 'hello')
    got = updates(c.frames[mark:])
    check('a persona chosen there reaches the editor here, before the turn that runs with it', len(got) == 1 and at(got[0]) == ('llama3', 'Ptah') and c.frames[mark] is got[0], [at(x) for x in got])
    check('...all in clean JSON-RPC', c.violations == [] and d.violations == [], (c.violations + d.violations)[:3])
    check('...and both end cleanly', c.close() == 0 and d.close() == 0, (c.err[-200:], d.err[-200:]))
    catalog(status=503)
    c = Client(env6, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    u = c.wait(lambda f: updates([f]) != [], 10)
    check('a gateway whose list cannot be read leaves the configured model, and says why', choices_of(options(u)['model']) == ['new-house'] and 'could not be read' in options(u)['model'].get('description', '') if u else False, u and options(u)['model'])
    check('...in clean JSON-RPC', c.close() == 0 and c.violations == [], c.violations[:3])
    os.unlink(LAB + '/catalog.json')

    # --- what a session holds, and what it has cost (0.62.5) ----------------------------------------------------------------------------
    # The stub says 10 tokens in and 5 out for every reply, so at these rates each one costs two cents.
    os.makedirs(LAB + '/home7/.thoth', exist_ok=True)
    open(LAB + '/home7/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "claude-x"\n[subagent]\nenabled = true\n[session]\nfile = "%s/home7/store"\n'
                                                       '[pricing.claude-x]\ninput = 1000000\noutput = 2000000\n---\n' % (PORT, LAB))
    env7 = dict(HOME=LAB + '/home7', PATH='/usr/bin:/bin', PWD=LAB + '/launch')
    json.dump({'data': [{'id': 'claude-x', 'object': 'model', 'owned_by': 'anthropic', 'context_window': 1000000}, {'id': 'small', 'object': 'model', 'owned_by': 'ollama', 'context_window': 32768}],
               'providers': []}, open(LAB + '/catalog.json', 'w'))
    def usages(got):
        return [u for u in (f if 'sessionUpdate' in f else f.get('params', {}).get('update', {}) for f in got) if u.get('sessionUpdate') == 'usage_update']
    def cents(u):
        return None if not u or not u.get('cost') else round(u['cost']['amount'] * 100, 4)
    def sizes():
        return [int(l.split()[1]) for l in open(LAB + '/stub.log', errors='replace') if l.startswith('SIZE ')]
    def opened(c, method, s, cwd):
        mark = len(c.frames)
        c.sessions.add(s)
        c.request(method, {'sessionId': s, 'cwd': cwd, 'mcpServers': []})
        c.wait(lambda f: usages([f]) != [], 5, mark)
        return usages(c.frames[mark:])
    c = Client(env7, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    c.wait(lambda f: updates([f]) != [], 10)
    check('a session with nothing in it reports no use', usages(c.frames) == [], usages(c.frames))
    mark = len(c.frames)
    rsp, up, _ = c.turn(s, 'hello')
    got = usages(up)
    check('a prompt is followed by what the session holds and has cost, once', len(got) == 1 and cents(got[0]) == 2 and got[0]['size'] == 128000 and got[0]['used'] > 500, got)
    check('...before its answer', c.frames[-1] is rsp, c.frames[-1])
    first = got[0]['used'] if got else 0
    rsp, up, _ = c.turn(s, 'loop: 3 ' + one + '/only-in-one.txt')
    got = usages(up)
    kinds = [u['sessionUpdate'] for u in up]
    check('each round of a long turn reports as it goes', [cents(u) for u in got] == [4, 6, 8, 10], [cents(u) for u in got])
    check('...in between its tool calls', len(got) == 4 and kinds.index('usage_update') < len(kinds) - 1 - kinds[::-1].index('tool_call'), kinds)
    check('...and what it holds grows with them', [u['used'] for u in got] == sorted(u['used'] for u in got) and got and got[0]['used'] > first, [u['used'] for u in got])
    said = got[-1]['used'] if got else 0
    c.turn(s, 'hello')
    sent = sizes()[-1] // 3                                  # three bytes to a token, until a gateway's counts say otherwise
    check('...by the size of the request that follows', said and abs(said - sent) < sent * 0.05, (said, sent))
    rsp, up, _ = c.turn(s, 'round: [["delegate", {"task": "hello"}]]', answer='once')
    got = usages(up)
    check("a delegate's part is in the cost", got and cents(got[-1]) == 18, (got, [u.get('title') for u in up]))
    s2 = c.new_session(two)
    rsp, up, _ = c.turn(s2, 'hello')
    check("another session's cost is its own", [cents(u) for u in usages(up)] == [2], usages(up))
    mark = len(c.frames)
    rid = c.prompt_async(s2, 'slow: x')
    c.wait(lambda f: f.get('method') == 'session/update' and f['params']['update']['sessionUpdate'] == 'agent_message_chunk', 10, mark)
    c.send({'jsonrpc': '2.0', 'method': 'session/cancel', 'params': {'sessionId': s2}})
    r = c.wait(lambda f: f.get('id') == rid and 'method' not in f, 10, mark)
    got = usages(c.frames[mark:])
    check('a stopped turn leaves the cost standing', stop_of(r) == 'cancelled' and all(cents(u) == 2 for u in got), (r, got))
    # a second editor on the same store
    d = Client(env7, LAB + '/launch')
    d.request('initialize', {'protocolVersion': 1})
    got = opened(d, 'session/load', s, one)
    check('a session opened in another process says what it holds and has cost', len(got) == 1 and cents(got[0]) == 18 and got[0]['used'] > 0, got)
    d.turn(s, 'hello')
    c.request('session/list', {})
    rsp, up, _ = c.turn(s, 'hello')
    check('...and what each of the two spends is in the sum', cents((usages(up) or [None])[-1]) == 22, usages(up))
    # another model
    mark = len(c.frames)
    r = choose(c, s, 'model', 'small')
    c.wait(lambda f: usages([f]) != [], 5, mark)
    got = usages(c.frames[mark:])
    check('a smaller model is a smaller size, as soon as it is chosen', len(got) == 1 and got[0]['size'] == 24576 and cents(got[0]) == 22, got)
    rsp, up, _ = c.turn(s, 'hello')
    got = usages(up)
    check('...and one with no price leaves a cost nobody knows, said as that', got and 'cost' in got[-1] and got[-1]['cost'] is None, got)
    choose(c, s, 'model', 'claude-x')
    rsp, up, _ = c.turn(s, 'hello')
    check('...which a priced one does not mend', all(u.get('cost') is None for u in usages(up)) and usages(up), usages(up))
    s4 = c.new_session(two)
    c.turn(s4, 'hello')
    rsp, up, _ = c.turn(s4, 'uncounted')
    got = usages(up)
    check('...nor does anyone know it after an answer that came with no counts', len(got) == 1 and 'cost' in got[0] and got[0]['cost'] is None, got)
    rsp, up, _ = c.turn(s4, '/context')
    check('...and /context says its tokens lack one', ' this session — 1 uncounted response(s) omitted' in text_of(up), text_of(up)[-400:])
    # 0.63.1: a round that came with no counts is a part of the cost nobody knows, wherever in the turn it was
    s5 = c.new_session(one)
    rsp, up, _ = c.turn(s5, 'uncounted round: [["read_file", {"path": "only-in-one.txt"}]]')
    got = usages(up)
    check('...nor after a round of tools with none, though the reply behind it had them', stop_of(rsp) == 'end_turn' and got and 'cost' in got[-1] and got[-1]['cost'] is None, got)
    s6 = c.new_session(one)
    rsp, up, _ = c.turn(s6, 'round: [["delegate", {"task": "uncounted round: [[\\"read_file\\", {\\"path\\": \\"only-in-one.txt\\"}]]"}]]', answer='once')
    got = usages(up)
    check("...nor when it was a delegate's", stop_of(rsp) == 'end_turn' and got and 'cost' in got[-1] and got[-1]['cost'] is None, got)
    s7 = c.new_session(one)
    c.turn(s7, 'hello')
    c.turn(s7, 'thinkbroke: moons')
    rsp, up, _ = c.turn(s7, 'hello')
    got = usages(up)
    check('...nor after a thought that broke off', got and 'cost' in got[-1] and got[-1]['cost'] is None, got)
    s3 = c.new_session(one)
    for _ in range(3):
        rsp, up, _ = c.turn(s3, 'some words ' * 300)
    before = (usages(up) or [{}])[-1].get('used', 0)
    rsp, up, _ = c.turn(s3, '/compact 2')
    got = usages(up)
    check('/compact is seen in what the session holds, and what the summary cost', len(got) == 1 and got[0]['used'] < before - 1500 and cents(got[0]) == 8, (before, got, text_of(up)[:200]))
    got = opened(d, 'session/resume', s3, one)
    check('...which another process reads at once', [cents(u) for u in got] == [8], got)
    check('...all in clean JSON-RPC', c.violations == [] and d.violations == [], (c.violations + d.violations)[:3])
    check('...and both end cleanly', c.close() == 0 and d.close() == 0, (c.err[-200:], d.err[-200:]))
    # a store from a thoth that kept no cost
    raw = open(LAB + '/home7/store', 'rb').read()
    kept = len(re.findall(rb'\nCST\t\d+\n\d+\t\d+\t\d+\n', raw))
    open(LAB + '/home7/store', 'wb').write(re.sub(rb'\nCST\t\d+\n\d+\t\d+\t\d+\n', b'\n', raw))
    c = Client(env7, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    got = opened(c, 'session/resume', s2, two)
    check('the store keeps each conversation its cost', kept == 7, kept)
    check('...and one it was not kept for has a cost nobody knows', len(got) == 1 and 'cost' in got[0] and got[0]['cost'] is None, got)
    check('...in clean JSON-RPC, to the end', c.close() == 0 and c.violations == [], c.violations[:3])
    os.unlink(LAB + '/catalog.json')

    # --- told to end (0.63.2) -------------------------------------------------------------------------------------------------------------
    os.makedirs(LAB + '/home8/.thoth', exist_ok=True)
    env8 = dict(HOME=LAB + '/home8', PATH='/usr/bin:/bin', PWD=LAB + '/launch')
    ended, store = LAB + '/ended', LAB + '/home8/store'
    open(LAB + '/home8/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\n[shell]\nenabled = true\n[session]\nfile = "%s"\n'
                                                       '[hooks]\nsession_end = "sleep 0.5; echo >> %s"\n' % (PORT, store, ended))

    def told(name, sig, prompt, until, again=None):
        """`prompt` runs until a frame satisfies `until`; then the signal, and once more after `again` seconds."""
        for f in (ended, store):
            if os.path.exists(f):
                os.unlink(f)
        c = Client(env8, LAB + '/launch')
        c.request('initialize', {'protocolVersion': 1})
        s = c.new_session(one)
        c.turn(s, 'the first words')
        mark = len(c.frames)
        rid = c.prompt_async(s, prompt) if prompt else None
        if prompt:
            c.wait(until, 10, mark)
            c.pump(0.3)
        t = time.time()
        c.p.send_signal(sig)
        if again is not None:
            time.sleep(again)
            c.p.send_signal(sig)
        while c.alive() and time.time() - t < 10:                         # the reply takes 30 s, and the command never ends
            c.pump(0.02)
        took = time.time() - t
        c.pump(0.05)
        rc = c.close()
        kept = open(store, 'rb').read().decode('utf8', 'replace') if os.path.exists(store) else ''
        check('%s, %s: exits %d, its hook run to the end' % (sig.name, name, 128 + sig), rc == 128 + sig and took < 8 and os.path.exists(ended), (rc, took, os.path.exists(ended)))
        if prompt:
            got = [f for f in c.frames if f.get('id') == rid and 'method' not in f]
            check('...the prompt answered as cancelled, and kept', len(got) == 1 and stop_of(got[0]) == 'cancelled' and prompt in kept, (got, len(kept)))
        check('...in clean JSON-RPC, and nothing left running', c.violations == [] and not running(), c.violations[:3])

    said = lambda f: f.get('params', {}).get('update', {}).get('sessionUpdate') == 'agent_message_chunk'
    asks = lambda f: f.get('method') == 'session/request_permission'
    told('at rest', signal.SIGTERM, None, None)
    told('at rest', signal.SIGHUP, None, None)
    told('in a reply', signal.SIGTERM, 'slow: tides', said)
    told('in a reply, twice as `timeout` sends it', signal.SIGTERM, 'slow: tides', said, 0.0005)
    told('with a question in front of the operator', signal.SIGHUP, 'run: sleep ' + nap, asks)
    # an editor that hangs: it reads nothing more, and closes nothing
    os.unlink(ended)
    c = Client(env8, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    c.prompt_async(s, 'big: 400000')
    time.sleep(1.5)
    c.p.send_signal(signal.SIGTERM)
    try:
        rc = c.p.wait(10)
    except subprocess.TimeoutExpired:
        rc = None
    check('SIGTERM while the editor reads nothing: exits 143, its hook run', rc == 143 and os.path.exists(ended), (rc, os.path.exists(ended)))
    c.close()
    # and in a command: the question is answered first
    c = Client(env8, LAB + '/launch')
    c.request('initialize', {'protocolVersion': 1})
    s = c.new_session(one)
    rid = c.prompt_async(s, 'run: sleep %s; true' % nap)
    q = c.wait(asks, 10)
    c.send({'jsonrpc': '2.0', 'id': q['id'], 'result': {'outcome': {'outcome': 'selected', 'optionId': 'once'}}})
    up = begun(c)
    t = time.time()
    c.p.send_signal(signal.SIGTERM)
    while c.alive() and time.time() - t < 10:
        c.pump(0.02)
    got = c.wait(lambda f: f.get('id') == rid and 'method' not in f, 1)
    check('SIGTERM in a command: it is stopped with all it started, and the prompt cancelled', up and not running() and stop_of(got) == 'cancelled' and c.close() == 143, (up, running(), got))

    # At rest thoth looks for a signal every 200 ms. It is sent right behind an answer, so that a longer wait would be seen whole; the best of five, as a busy
    # machine can make any of them late.
    open(LAB + '/home8/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\n' % PORT)
    best = 9
    for _ in range(5):
        c = Client(env8, LAB + '/launch')
        c.request('initialize', {'protocolVersion': 1})
        t = time.time()
        c.p.send_signal(signal.SIGTERM)
        while c.alive() and time.time() - t < 5:
            time.sleep(0.002)
        best = min(best, time.time() - t)
        c.close()
        if best < 0.5:
            break
    check('SIGTERM at rest is seen in a fifth of a second', best < 0.5, best)

    # --- the session_start hook: a client that starts an agent waits for its first answer, and gives up on one that does not come (0.63.2) ---
    ran = LAB + '/ran'
    def hooked(cmd):
        open(LAB + '/home8/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\n[hooks]\ntimeout_ms = 60000\nsession_start = "%s"\n' % (PORT, cmd))
        return Client(env8, LAB + '/launch')
    c = hooked('sh %s/hold %s/go; echo x >> %s; echo no database; exit 3' % (LAB, LAB, ran))
    r = c.request('initialize', {'protocolVersion': 1})
    check('initialize is answered before a slow session_start hook is over', (r or {}).get('result', {}).get('protocolVersion') == 1 and not os.path.exists(ran), r)
    c.next += 1
    rid = c.next
    c.send({'jsonrpc': '2.0', 'id': rid, 'method': 'session/new', 'params': {'cwd': one, 'mcpServers': []}})
    early = c.wait(lambda f: f.get('id') == rid, 0.7)
    open(LAB + '/go', 'w').write('\n')
    s = (c.wait(lambda f: f.get('id') == rid, 20) or {}).get('result', {}).get('sessionId')
    rsp, up, _ = c.turn(s, 'hello')
    check('...which is over before anything else is done', early is None and stop_of(rsp) == 'end_turn' and os.path.exists(ran), (early, rsp))
    c.request('initialize', {'protocolVersion': 1})
    c.new_session(one)
    check('...and runs once, whatever a client asks again', open(ran).read() == 'x\n', open(ran).read())
    check('...and says on stderr that it failed, and why', b'[hook session_start] no database' in c.err and b'[hook session_start] exited 3 (continuing)' in c.err, c.err[-300:])
    check('...in clean JSON-RPC', c.close() == 0 and c.violations == [], c.violations[:3])
    c = hooked('sleep %s' % nap)
    c.request('initialize', {'protocolVersion': 1})
    up = begun(c)
    t = time.time()
    c.p.send_signal(signal.SIGTERM)
    while c.alive() and time.time() - t < 8:
        c.pump(0.02)
    check('SIGTERM while it runs stops it, and thoth', up and not running() and c.close() == 143, (up, running(), time.time() - t))

    # --- a client that never reads stderr, and a hook that complains at every call: 64 KB of it are soon full (0.63.2) ---
    open(LAB + '/home8/.thoth/config.cyml', 'w').write('[hoosh]\nurl = "http://127.0.0.1:%d"\nmodel = "stub-model"\n[log]\nlevel = "debug"\n'
                                                       '[hooks]\npost_tool = "yes no-lint | head -c 4000; exit 1"\n' % PORT)
    calls = 'round: ' + json.dumps([['read_file', {'path': 'only-in-one.txt'}]] * 8)
    took = []
    for deaf in (False, True):                                             # one that reads it says how long the six take on this machine
        c = Client(env8, LAB + '/launch')
        c.deaf = deaf
        c.request('initialize', {'protocolVersion': 1})
        s = c.new_session(one)
        t = time.time()
        done = 0
        while done < 6 and stop_of(c.turn(s, calls, secs=20)[0]) == 'end_turn':
            done += 1
        took.append(time.time() - t)
        if not deaf:
            c.close()
    check('stderr nobody reads, 190 KB of it, holds no turn up', done == 6 and took[1] < took[0] * 2 + 3, (done, took))
    c.deaf = False
    c.pump(0.2)
    seen = len(c.err)
    c.turn(s, calls)
    check('...and once it is read, it is written again', 0 < seen <= 65536 and c.err[seen:].count(b'[hook post_tool] exited 1') > 0, (seen, len(c.err)))
    check('...in clean JSON-RPC', c.close() == 0 and c.violations == [], c.violations[:3])

    if DAIMON:
        c = Client(env, LAB + '/launch')
        c.request('initialize', {'protocolVersion': 1})
        s = c.new_session(one)
        rsp, up, perms = c.turn(s, 'call: libro_verify', answer='once', secs=30)
        calls = [u for u in up if u['sessionUpdate'] == 'tool_call']
        check('a tool from the real daimon is a tool_call', calls and calls[0].get('name') == 'libro_verify', up)
        check('...which t-ron or the operator gates', len(perms) <= 1, perms)
        check('...and ends', stop_of(rsp) == 'end_turn', rsp)
        check('...in clean JSON-RPC', c.violations == [], c.violations[:3])
        c.close()

if __name__ == '__main__':
    sys.exit(main())
