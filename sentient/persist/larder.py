"""What was worked out once about a world, and comes out the same whenever it is worked out again, kept beside its save.

The horizon (sim/farland.py: the land and the towns one sees beyond the loaded chunks) takes several processes a minute and more to make - after
every start anew, while somebody was playing already and wanted the processor for themselves.  Nothing of it ever differs as long as the world and
the game that makes it are the same.  So each piece is put by in a folder of the save, under a seal: a digest of the game's own code, of the
world, and of whatever else went into the piece.  Asked for under another seal it is not there; it is made again and takes the old one's place.

    L = Larder(folder, world)            world: anything JSON holds that tells this world from every other
    L.get("town-t4", args)               the bytes, or None
    L.put("town-t4", args, data)         (written by the thread that writes the saves: writer.py)

The folder may be thrown away at any time: it is only a minute's work.  Nothing in it is ever run or trusted: a piece is bytes for the browser.
"""
import hashlib
import json
import os
import re
import sys
import threading

from . import writer

MAGIC = b"kept1"
MOST = 1500                     # pieces in a folder: beyond that the oldest go

_code = None
_code_lock = threading.Lock()


def code_seal():
    """A digest of the game itself (a few hundredths of a second, once)."""
    global _code
    with _code_lock:
        if _code is None:
            h = hashlib.sha1(repr(sys.version_info[:3]).encode())
            root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            for d, ds, fs in os.walk(root):
                ds[:] = sorted(q for q in ds if q != "__pycache__")
                for f in sorted(fs):
                    if f.endswith((".pyc", ".tmp")):
                        continue
                    with open(os.path.join(d, f), "rb") as q:
                        data = q.read()
                    h.update(("%s/%s %d\n" % (os.path.relpath(d, root).replace(os.sep, "/"), f, len(data))).encode())
                    h.update(data)
            _code = h.digest()
        return _code


def digest(what):
    """... of anything JSON holds, the same in every process; None if it holds something else."""
    try:
        return hashlib.sha1(json.dumps(what, sort_keys=True).encode()).digest()
    except (TypeError, ValueError, RuntimeError):
        return None


class Larder:
    def __init__(self, folder, world):
        self.folder = folder
        self.world = world if isinstance(world, bytes) else digest(world)
        self.tidied = False

    def seal(self, args):
        a = digest(args)
        if a is None or self.world is None:
            return None
        return hashlib.sha1(code_seal() + self.world + a).digest()

    def _path(self, name):
        return os.path.join(self.folder, re.sub(r"[^A-Za-z0-9_-]", "_", str(name))[:80] + ".bin")

    def get(self, name, args):
        try:
            s = self.seal(args)
            if s is None:
                return None
            p = self._path(name)
            data = writer.pending(p)
            if data is None:
                with open(p, "rb") as f:
                    data = f.read()
            n = len(MAGIC)
            if data[:n] != MAGIC or data[n:n + 20] != s or data[n + 20:n + 40] != hashlib.sha1(data[n + 40:]).digest():
                return None                                  # (of another game, another world, or not all there)
            return data[n + 40:]
        except OSError:
            return None

    def put(self, name, args, data, seal=None):
        s = seal or self.seal(args)
        if s is None or not data or not os.path.isdir(os.path.dirname(self.folder)):       # (the world itself is gone)
            return
        self._tidy()
        writer.write_bytes(self._path(name), MAGIC + s + hashlib.sha1(data).digest() + data)

    def _tidy(self):
        """Once in a session: no more pieces than MOST (only what this module wrote itself: *.bin in its own folder)."""
        if self.tidied:
            return
        self.tidied = True
        try:
            L = [os.path.join(self.folder, f) for f in os.listdir(self.folder) if f.endswith(".bin")]
            if len(L) > MOST:
                L.sort(key=os.path.getmtime)
                for p in L[:len(L) - MOST * 2 // 3]:
                    os.remove(p)
        except OSError:
            pass
