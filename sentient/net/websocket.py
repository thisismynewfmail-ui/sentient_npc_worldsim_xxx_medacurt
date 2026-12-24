"""Minimal RFC 6455 WebSocket server-side implementation (stdlib only).

Sending never blocks the caller: frames go into a per-connection queue that a sender thread writes out
(several at a time), so the game thread - which broadcasts while holding the game lock - can't be held
up by a client that reads slowly or has stopped reading.  A client that falls hopelessly behind is
dropped instead of growing the queue without end.

A browser that is busy drawing takes a message or two out of its socket for every picture, however small they are: one at a
time, twenty ticks a second of them would pile up there without end, and what it shows fall further and further behind the world.
So a client that says it can (`bundles`: {"t": "hi", "bundle": 1}) is sent everything that is waiting as one message, a JSON
list, and says when it has been through it (`ack`); no more than WINDOW of them are ever on their way.
"""
import base64
import collections
import hashlib
import json
import socket
import struct
import threading

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
OP_CONT, OP_TEXT, OP_BIN, OP_CLOSE, OP_PING, OP_PONG = 0x0, 0x1, 0x2, 0x8, 0x9, 0xA
MAX_MESSAGE = 8 * 1024 * 1024


def _finite(v):
    if isinstance(v, float):
        return v if v == v and v not in (float("inf"), float("-inf")) else None
    if isinstance(v, dict):
        return {k: _finite(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_finite(x) for x in v]
    return v


_warned = set()


def dumps(obj):
    """JSON text for the browser.  Python writes a NaN or an infinity as a bare NaN / Infinity, which JSON.parse
    rejects - and the whole message is lost: one bad number in an entity snapshot would freeze every person, animal
    and dropped item on screen.  Such numbers go out as null instead (and the message kind is reported once)."""
    try:
        return json.dumps(obj, separators=(",", ":"), allow_nan=False)
    except ValueError:
        kind = obj.get("t") if isinstance(obj, dict) else type(obj).__name__
        if kind not in _warned:
            _warned.add(kind)
            print("websocket: a message %r carried NaN or infinity; sent as null" % (kind,))
        return json.dumps(_finite(obj), separators=(",", ":"))


def accept_key(key):
    return base64.b64encode(hashlib.sha1((key + GUID).encode("ascii")).digest()).decode("ascii")


def _unmask(payload, mask):
    n = len(payload)
    if n == 0:
        return b""
    m = (mask * (n // 4 + 1))[:n]
    return (int.from_bytes(payload, "big") ^ int.from_bytes(m, "big")).to_bytes(n, "big")


class WebSocket:
    MAX_BACKLOG = 64 * 1024 * 1024      # bytes waiting for a client that has stopped reading before it is dropped
    WINDOW = 4                          # lists on their way to a client that takes them, and not yet acknowledged
    BUNDLE = 2 * 1024 * 1024            # how much of what is waiting goes into one

    def __init__(self, sock, rfile):
        self.sock = sock
        self.rfile = rfile
        self.lock = threading.Condition()
        self.closed = False
        self.closing = False
        self.sent_bytes = 0
        self.recv_bytes = 0
        self._out = collections.deque()  # (opcode, payload), in order
        self._queued = 0
        self._lists = False              # it takes lists
        self._away = 0                   # how many of them it has not acknowledged
        try:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass
        self._sender = threading.Thread(target=self._send_loop, name="ws-send", daemon=True)
        self._sender.start()

    # -- sending -----------------------------------------------------------
    @staticmethod
    def _frame(op, payload):
        n = len(payload)
        head = bytearray([0x80 | op])
        if n < 126:
            head.append(n)
        elif n < 65536:
            head.append(126)
            head += struct.pack(">H", n)
        else:
            head.append(127)
            head += struct.pack(">Q", n)
        return bytes(head) + payload

    def bundles(self, on=True):
        """The client takes lists of messages, and acknowledges each."""
        with self.lock:
            self._lists, self._away = bool(on), 0
            self.lock.notify()

    def ack(self):
        """It has been through one of them."""
        with self.lock:
            self._away = max(0, self._away - 1)
            self.lock.notify()

    def _held(self):
        """Is what is waiting to wait?  (With the lock.)"""
        return self._lists and self._away >= self.WINDOW and not self.closing and bool(self._out) and self._out[0][0] == OP_TEXT

    def _take(self):
        """The next bytes for the socket out of what is waiting, and how much of it that was.  (With the lock.)"""
        out, size = [], 0
        if not self._lists:
            while self._out:
                op, p = self._out.popleft()
                out.append(self._frame(op, p))
                size += len(p)
            return b"".join(out), size
        while self._out:
            op, p = self._out[0]
            if op != OP_TEXT:
                self._out.popleft()
                out.append(self._frame(op, p))
                size += len(p)
                continue
            if self._away >= self.WINDOW and not self.closing:
                break
            some, n = [], 0
            while self._out and self._out[0][0] == OP_TEXT and (not some or n + len(self._out[0][1]) <= self.BUNDLE):
                p = self._out.popleft()[1]
                some.append(p)
                n += len(p)
            out.append(self._frame(OP_TEXT, b"[" + b",".join(some) + b"]"))
            size += n
            self._away += 1
        return b"".join(out), size

    def _send(self, op, payload):
        with self.lock:
            if self.closed or self.closing:
                return False
            if self._queued + len(payload) > self.MAX_BACKLOG:
                self._drop()                    # it isn't reading any more: let it go rather than hold anything up
                return False
            self._out.append((op, payload))
            self._queued += len(payload)
            if op == OP_CLOSE:
                self.closing = True
            self.lock.notify()
        return True

    def _drop(self):
        self.closed = True
        self._out.clear()
        self._queued = 0
        self.lock.notify_all()
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    def _send_loop(self):
        while True:
            with self.lock:
                while (not self._out or self._held()) and not self.closed and not (self.closing and not self._out):
                    self.lock.wait(1.0)
                if self.closed or (not self._out and self.closing):
                    break
                data, size = self._take()
                self._queued -= size
            try:
                self.sock.sendall(data)
                self.sent_bytes += len(data)
            except OSError:
                with self.lock:
                    self._drop()
                break
        if self.closing:
            with self.lock:
                self.closed = True
            try:
                self.sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

    def flush(self, timeout=1.0):
        """Wait (a little) until what was queued has gone out - e.g. the close frame before the socket closes."""
        self._sender.join(timeout) if self.closing else None

    def send_text(self, text):
        return self._send(OP_TEXT, text.encode("utf-8"))

    def send_json(self, obj):
        return self.send_text(dumps(obj))

    def send_binary(self, data):
        return self._send(OP_BIN, bytes(data))

    def close(self, code=1000, reason=""):
        """Queue a close frame; the sender thread sends what is left, then shuts the socket."""
        if self.closed or self.closing:
            return
        if not self._send(OP_CLOSE, struct.pack(">H", code) + reason.encode("utf-8")[:120]):
            with self.lock:
                self._drop()

    # -- receiving -----------------------------------------------------------
    def _read_exact(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.rfile.read(n - len(buf))
            if not chunk:
                raise ConnectionError("socket closed")
            buf += chunk
        return buf

    def recv(self):
        """Return (opcode, payload) of the next complete data message, or (None, None) when closed."""
        frags = []
        first_op = None
        while True:
            try:
                b0, b1 = self._read_exact(2)
            except (ConnectionError, OSError, ValueError):
                self.closed = True
                return None, None
            fin = b0 & 0x80
            op = b0 & 0x0F
            masked = b1 & 0x80
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read_exact(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read_exact(8))[0]
            if n > MAX_MESSAGE:
                self.close(1009, "too big")
                return None, None
            mask = self._read_exact(4) if masked else None
            payload = self._read_exact(n) if n else b""
            if mask:
                payload = _unmask(payload, mask)
            self.recv_bytes += n
            if op == OP_PING:
                self._send(OP_PONG, payload)
                continue
            if op == OP_PONG:
                continue
            if op == OP_CLOSE:
                self.close()
                return None, None
            if op in (OP_TEXT, OP_BIN):
                first_op = op
                frags = [payload]
            elif op == OP_CONT:
                frags.append(payload)
            if fin:
                data = b"".join(frags)
                return first_op, data
