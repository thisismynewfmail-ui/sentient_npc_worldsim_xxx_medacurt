"""The line between the server and a browser (sentient/net/websocket.py, web/js/net.js): a browser that is slow to draw does not fall behind the world.

    python3 tests/test_link.py            (about 3 s; the browser's half needs Node.js)

  * a client that says nothing gets one message at a time, as ever;
  * one that takes lists gets everything that is waiting as one, in order, nothing lost, nothing twice; never more than a few of them unacknowledged;
  * a browser that draws five pictures a second and takes two messages for each keeps up with a server that sends a hundred;
  * the browser goes through a list, says so, and one message that goes wrong does not take the others with it.
"""
import json
import os
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from sentient.net import websocket as W  # noqa: E402

FAILS = []


def check(ok, what):
    print(("  ok   " if ok else "  FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


class Peer:
    """The other end of a socket: whole frames, one at a time, when it is asked."""

    def __init__(self):
        a, self.s = socket.socketpair()
        self.ws = W.WebSocket(a, a.makefile("rb"))
        self.buf = b""
        self.s.settimeout(0.25)

    def frame(self):
        while True:
            if len(self.buf) >= 2:
                n, k = self.buf[1] & 0x7F, 2
                if n == 126 and len(self.buf) >= 4:
                    n, k = struct.unpack(">H", self.buf[2:4])[0], 4
                elif n == 127 and len(self.buf) >= 10:
                    n, k = struct.unpack(">Q", self.buf[2:10])[0], 10
                elif n > 125:
                    n = 1 << 60
                if len(self.buf) >= k + n:
                    op, p = self.buf[0] & 15, self.buf[k:k + n]
                    self.buf = self.buf[k + n:]
                    return op, p
            try:
                d = self.s.recv(1 << 16)
            except socket.timeout:
                return None
            if not d:
                return None
            self.buf += d

    def all(self):
        out = []
        while True:
            f = self.frame()
            if f is None:
                return out
            out.append(f)


def server():
    p = Peer()
    for i in range(20):
        p.ws.send_json({"i": i})
    got = p.all()
    check(len(got) == 20 and [json.loads(q)["i"] for _, q in got] == list(range(20)), "a client that says nothing gets each message by itself")
    p = Peer()
    p.ws.bundles()
    for i in range(500):
        p.ws.send_json({"i": i})
        if i % 50 == 49:
            time.sleep(0.02)                                        # (ticks)
    first = p.all()
    held = p.ws._queued > 0
    n = sum(len(json.loads(q)) for _, q in first)
    check(len(first) == W.WebSocket.WINDOW and held and n < 500, "one that takes lists has %d of them (%d messages) and no more until it has said that it has been through one" % (len(first), n))
    seen = [m["i"] for _, q in first for m in json.loads(q)]
    p.ws.ack()
    more = p.all()
    seen += [m["i"] for _, q in more for m in json.loads(q)]
    check(len(more) == 1 and seen == list(range(500)), "then everything else as one, in order, nothing lost and nothing twice")
    p.ws._send(W.OP_PING, b"x")
    p.ws.send_json({"i": 500})
    p.ws.close()
    last = p.all()
    check([op for op, _ in last] == [W.OP_PING, W.OP_TEXT, W.OP_CLOSE], "a ping goes by itself; and at the end what was still waiting is sent before it closes")
    # a browser at five pictures a second, two tasks between one and the next: how old is what it shows?
    late = {}
    for lists in (False, True):
        p = Peer()
        p.ws.bundles(lists)
        stop, old = threading.Event(), []

        def talk():
            while not stop.is_set():
                p.ws.send_json({"t": time.time(), "x": "y" * 200})
                time.sleep(0.01)
        th = threading.Thread(target=talk, daemon=True)
        th.start()
        p.s.settimeout(0.01)
        t0 = time.time()
        while time.time() - t0 < 1.8:
            time.sleep(0.2)
            for _ in range(2):
                f = p.frame()
                if f is None:
                    break
                m = json.loads(f[1])
                for q in m if isinstance(m, list) else [m]:
                    old.append(time.time() - q["t"])
                if isinstance(m, list):
                    p.ws.ack()
        stop.set()
        th.join()
        late[lists] = old[-1]
    check(late[True] < 0.75 and late[False] > 1.0, "what a browser at five pictures a second shows is %.2f s old and stays so; message by message it would be %.2f s after the first two" % (late[True], late[False]))


JS = r"""
import { pathToFileURL } from 'node:url';
const sent = []; let sock = null; globalThis.location = { protocol: 'http:', host: 'x' };
globalThis.WebSocket = class { constructor() { sock = this; this.readyState = 1; } send(s) { sent.push(JSON.parse(s)); } close() {} };
const { Link } = await import(pathToFileURL(process.argv[2] + '/js/net.js').href), L = new Link(), got = []; L.on('a', (m) => { if (m.bad) throw new Error('no'); got.push(m.i); }); let errs = 0; console.error = () => errs++;
const p = L.connect(); sock.onopen(); await p; const hi = sent[0];
sock.onmessage({ data: JSON.stringify({ t: 'a', i: 0 }) }); const plain = sent.length;
sock.onmessage({ data: JSON.stringify([{ t: 'a', i: 1 }, { t: 'a', i: 2, bad: 1 }, { t: 'a', i: 3 }, { t: 'pong', c: performance.now() - 20 }]) }); const one = sent.slice(plain);
sock.onmessage({ data: '[{"t":"a","i":' }); const two = sent.slice(plain);
clearInterval(L._ping); console.log(JSON.stringify({ hi, got, one, two: two.length, errs, rtt: L.rtt, n: L.stats.in })); process.exit(0);
"""


def browser():
    f = os.path.join(tempfile.mkdtemp(), "link.mjs")
    with open(f, "w", encoding="utf-8") as h:
        h.write(JS)
    r = subprocess.run(["node", f, os.path.join(ROOT, "web")], capture_output=True, text=True, timeout=30)
    if not check(r.returncode == 0 and r.stdout.strip(), "the browser's half runs %s" % r.stderr[-400:]):
        return
    d = json.loads(r.stdout.strip().splitlines()[-1])
    check(d["hi"] == {"t": "hi", "bundle": 1}, "the first thing it says is that it takes lists")
    check(d["got"] == [0, 1, 3] and d["one"] == [{"t": "ack"}] and d["errs"] >= 1, "it goes through one, past what goes wrong in it, and says so once")
    check(d["two"] == 2, "and says so of one it could not read as well: the line does not stop for it")
    check(15 < d["rtt"] < 500, "the way there and back is still measured (%.0f ms)" % d["rtt"])


if __name__ == "__main__":
    server()
    browser()
    print("ALL PASSED" if not FAILS else "%d FAILED:\n  %s" % (len(FAILS), "\n  ".join(FAILS)))
    sys.exit(1 if FAILS else 0)
