"""Background save writer.

Saving used to stop the world: every subsystem encoded its JSON with the slow pure-Python
encoder (``json.dump`` into a file) and wrote files while the game lock was held. Now:

* the game thread turns state into text with ``json.dumps`` (the fast C encoder) - this has to
  happen while the lock is held, because the game keeps changing the data;
* the text/bytes are handed to one writer thread that does the disk work, atomically
  (write ``path.tmp`` then ``os.replace``), in the order they were queued.

A path queued twice is only written once, with the newest data. Readers that might race a
pending write (a chunk unloaded and loaded again straight away) ask ``pending(path)`` first.
Call ``flush()`` before reading a whole save back (loading a world, deleting it, quitting).

Use it from new code like this::

    from ..persist import writer
    writer.write_json(path, obj)          # queued, returns at once
    writer.write_bytes(path, data)
    writer.flush()                        # wait until everything queued is on disk
"""
import json
import os
import threading
import time
import traceback

from ..core import errors

_lock = threading.Condition()
_data = {}            # path -> bytes waiting to be written
_order = []           # paths in queue order
_busy = 0             # writes in progress (taken from the queue, not yet replaced)
_thread = None
_held = None          # path -> bytes: a save that is being put together a little at a time (hold); none of it goes to the disk before all of it is there


_warned = set()


def _fallback(o):
    """A value JSON can't hold (a runtime object that slipped into saved state): leave it out - with a warning,
    once per kind - rather than lose the whole file."""
    kind = type(o).__name__
    if kind not in _warned:
        _warned.add(kind)
        print("save: left out a %s that can't be saved (a runtime object in saved data)" % kind)
    if isinstance(o, (set, frozenset, tuple)):
        return list(o)
    return None


def dumps(obj):
    """Compact JSON text with the C encoder (json.dump to a file uses the slow Python one)."""
    return json.dumps(obj, separators=(",", ":"), default=_fallback)


def dumps_steps(obj, much=24000):
    """dumps(obj) a little at a time (yield: here the rest may wait for the next step of the game): the same text, to the letter, some `much` characters of it
    a step.  Tables and lists are gone through entry by entry, two deep - the chronicle of the largest world is four million characters, the weather
    over it half a million.  The text is what the generator returns."""
    since = 0
    pieces = []

    def entries(x):
        return list(x.items()) if isinstance(x, dict) else x

    def one(x, k, v):
        return dumps({k: v})[1:-1] if isinstance(x, dict) else dumps(v)
    if not isinstance(obj, (dict, list)) or not obj:
        return dumps(obj)
    for e in entries(obj):
        k, v = e if isinstance(obj, dict) else (None, e)
        if isinstance(v, (dict, list)) and len(v) > 8:
            inner, name = [], dumps({k: 0})[1:-2] if isinstance(obj, dict) else ""
            L = entries(v)
            for i in range(0, len(L), 16):
                some = L[i:i + 16]
                text = dumps(dict(some) if isinstance(v, dict) else some)[1:-1]
                if text:
                    inner.append(text)
                since += len(text)
                if since > much:
                    since = 0
                    yield
            pieces.append(name + ("{%s}" if isinstance(v, dict) else "[%s]") % ",".join(inner))
        else:
            text = one(obj, k, v)
            pieces.append(text)
            since += len(text)
            if since > much:
                since = 0
                yield
    return ("{%s}" if isinstance(obj, dict) else "[%s]") % ",".join(pieces)


def write_json_steps(path, obj):
    """write_json, a little at a time."""
    write_bytes(path, (yield from dumps_steps(obj)))


def write_bytes(path, data, sync=False):
    if isinstance(data, str):
        data = data.encode("utf-8")
    if sync:
        _write_now(path, data)
        return
    global _thread
    with _lock:
        if _held is not None:
            _held.pop(path, None)
            _held[path] = data
            return
        if path not in _data:
            _order.append(path)
        _data[path] = data
        if _thread is None or not _thread.is_alive():
            _thread = threading.Thread(target=_run, name="save-writer", daemon=True)
            _thread.start()
        _lock.notify_all()


def write_json(path, obj, sync=False):
    write_bytes(path, dumps(obj), sync)


def hold():
    """From now on whatever is written waits here, all of it, until let_go(): the autosave is put together over a second or two while the
    game goes on (Session._autosave), and if the machine goes down in the middle the last whole save is still the one on the disk."""
    global _held
    with _lock:
        if _held is None:
            _held = {}


def let_go():
    global _held
    with _lock:                                   # (at one stroke: whoever asks for one of them finds it here or in the queue)
        held, _held = _held, None
        for path, data in (held or {}).items():
            write_bytes(path, data)


def pending(path):
    """Bytes queued for path that are not on disk yet (or None)."""
    with _lock:
        if _held is not None and path in _held:
            return _held[path]
        return _data.get(path)


def busy():
    with _lock:
        return bool(_data) or _busy > 0 or bool(_held)


def flush(timeout=60.0):
    """Wait until every queued write is on disk."""
    if _held is not None:
        let_go()
    with _lock:
        _lock.wait_for(lambda: not _data and _busy == 0, timeout=timeout)


def _write_now(path, data):
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    for left in (4, 3, 2, 1, 0):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:                   # (Windows: somebody has it open just now - a virus scanner, a thread that reads it)
            if not left:
                raise
            time.sleep(0.05)


def _run():
    global _busy
    while True:
        with _lock:
            _lock.wait_for(lambda: bool(_order), timeout=30.0)
            if not _order:
                continue
            path = _order.pop(0)
            data = _data.get(path)
            _busy += 1
        try:
            if data is not None:
                _write_now(path, data)
        except Exception:
            errors.report("writing " + os.path.basename(str(path)))
        finally:
            with _lock:
                # a newer copy may have been queued while we wrote: keep that one
                if _data.get(path) is data:
                    _data.pop(path, None)
                elif path in _data and path not in _order:
                    _order.append(path)
                _busy -= 1
                _lock.notify_all()
