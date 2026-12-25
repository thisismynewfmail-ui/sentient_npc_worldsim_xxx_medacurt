"""The horizon: what the browser draws of the land and its towns beyond the chunks it holds (world/farview.py makes it, web/js/far/
draws it, docs/generation4.md "The horizon" tells of both).

    GET /api/far/base               what the world is like as a whole: its size, the grid of heights and biomes it was planned on (a
                                    cell of 16 blocks and more), of which block each biome's ground is made, and its towns: id, x, z,
                                    radius and `v`, which changes when anything in the town has been built or has fallen
    GET /api/far/grid               that grid: its heights, then its biomes, a byte each
    GET /api/far/tile?lv&x&z        a tile of finer land with its trees: 200 and its bytes, or 202 while it is being made
    GET /api/far/town?id            a town's outline, likewise

Tiles and outlines are made by the processes that make the chunks, and only while no chunk is waited for: the ground under one's feet
comes first.  What has been made is put by (persist/larder.py, the save's folder ``horizon``), so it is there at once after the next start; a hidden
town is not told of before it has been found.
"""
import os
import pickle
import threading
from collections import OrderedDict

from ..core import errors
from ..persist.larder import Larder
from ..world import farview, gen as G

KEEP = 420                      # tiles and outlines kept
AT_ONCE = 2                     # made at the same time
QUIET = 3                       # ... while no more chunks than this are waited for
STALE = 40                      # wanted and not begun: the oldest beyond this many are dropped (the browser asks again)


class FarLand:
    name = "farland"

    def __init__(self, session):
        self.s = session
        self.lock = threading.Lock()
        self.done = OrderedDict()             # key -> bytes
        self.wanted = OrderedDict()           # key -> what to make it from
        self.making = {}                      # key -> (its name, what it is made from, its seal)
        self.failed = {}
        self.looked = set()                   # what has been looked for among the pieces put by
        try:
            # (how many of a town's people are about has no part in what it looks like, and is not the same at the next start)
            towns = [{k: v for k, v in t.items() if k != "sim_npcs"} for t in session.world.towns]
            self.kept = Larder(os.path.join(session.dir, "horizon"), [session.seed, session.wm.to_features(), towns])
        except Exception:
            errors.report("the horizon's larder")
            self.kept = None

    # ------------------------------------------------------------------ what the world is like as a whole
    def _version(self, t):
        """Changes when the town does: what has been built, what has fallen, how far a site has got."""
        ov = self.s.world.town_overrides.get(t["id"])
        v = 0
        for key, c in (ov or {}).items():
            p = c.get("progress")
            if p is None and isinstance(c.get("plot"), dict):
                p = c["plot"].get("progress")
            v = (v * 31 + hash((key, bool(c.get("demolished")), 9 if p is None else int(p * 3)))) & 0x3fffffff
        return v

    def base(self):
        wm = self.s.wm
        g = wm.grid or {}
        out = {"size": wm.size, "sea": farview.WATER, "G": g.get("G", 0), "cell": g.get("cell") or (wm.size // g["G"] if g.get("G") else 0), "gen": int(getattr(wm, "worldgen", 1) or 1),
               "tile": list(farview.SIZE), "step": list(farview.STEP),
               "towns": [[t["id"], t["x"], t["z"], t["r"], self._version(t)] for t in self.s.known_towns() if t["type"] != "camp"]}
        out["ground"] = {b: [int(q[0]), int(q[1])] for b, q in farview.grounds().items()}
        return out

    # ------------------------------------------------------------------ making
    def ask(self, key, args):
        """The bytes, or None: it is on its way."""
        with self.lock:
            v = self.done.get(key)
            if v is not None:
                self.done.move_to_end(key)
                return v
            new = key not in self.looked
            self.looked.add(key)
        v = self.kept.get(self._name(key), args) if new and self.kept is not None else None
        with self.lock:
            if v is not None:
                self._have(key, v)
                return v
            if key not in self.making:
                self.wanted[key] = args
                self.wanted.move_to_end(key)
                while len(self.wanted) > STALE:
                    self.wanted.popitem(last=False)
        self.pump()
        return None

    @staticmethod
    def _name(key):
        return "town-%s" % key[1] if key[0] == "town" else "-".join(map(str, key))

    def _have(self, key, data):
        self.done[key] = data
        while len(self.done) > KEEP:
            self.looked.discard(self.done.popitem(last=False)[0])       # (asked for again: it is put by)

    def pump(self):
        w = self.s.world
        while True:
            with self.lock:
                if not self.wanted or len(self.making) >= AT_ONCE or len(w.pending) > QUIET or w.pool is None:
                    return
                key, args = self.wanted.popitem(last=True)          # (what was asked for last is what is being looked at)
                seal = None
                try:
                    args = pickle.loads(pickle.dumps(args))         # (as it is now: the world goes on, and what is made is to be what the seal says)
                    seal = self.kept.seal(args) if self.kept is not None else None
                except Exception:
                    pass
                self.making[key] = (self._name(key), args, seal)
            try:
                if w.pool_kind == "process":
                    fut = w.pool.submit(G.worker_far, *args)
                else:
                    fut = w.pool.submit(self._here, args)
            except Exception:
                with self.lock:
                    self.making.pop(key, None)
                return
            fut.add_done_callback(lambda f, k=key: self._made(k, f))

    def _here(self, args):
        w = self.s.world
        with w._gen_lock:
            keep = w.local_ctx.overrides
            try:
                return G.far(w.local_ctx, *args)
            finally:
                w.local_ctx.overrides = keep

    def _made(self, key, fut):
        try:
            data = fut.result()
        except Exception:
            data = b""
            if self.s.world.pool is not None and not fut.cancelled():
                errors.report("the horizon: %s" % (key,))
        name, args, seal = self.making.get(key, (None, None, None))
        if data and seal:
            try:
                self.kept.put(name, args, data, seal)
            except Exception:
                errors.report("the horizon's larder")
        with self.lock:
            self.making.pop(key, None)
            if data:
                self._have(key, data)
            else:
                self.failed[key] = self.failed.get(key, 0) + 1
        self.pump()

    def step(self, dt=0.0):
        if self.wanted and not self.making:
            self.pump()

    # ------------------------------------------------------------------ http
    def http_get(self, path, q):
        if not path.startswith("far/"):
            return None
        what = path[4:]
        if what == "base":
            return 200, self.base(), "json"
        g = self.s.wm.grid
        if what == "grid":
            if not g:
                return 404, {"error": "no grid"}, "json"
            return 200, bytes(bytearray(max(0, min(255, int(v))) for v in g["h"])) + bytes(bytearray(g["b"])), "application/octet-stream"
        try:
            if what == "tile":
                lv, x, z = int(q.get("lv", 0)), int(q["x"]), int(q["z"])
                n = -(-self.s.wm.size // farview.SIZE[lv])
                if not (0 <= x < n and 0 <= z < n) or lv < 0:
                    return 404, {"error": "beyond the world"}, "json"
                key = ("land", lv, x, z)
                size = farview.SIZE[lv]
                ov = {}
                for t in self.s.world.towns:
                    if t["id"] in self.s.world.town_overrides and abs(t["x"] - (x + 0.5) * size) < t["r"] * 1.3 + 46 + size / 2 and abs(t["z"] - (z + 0.5) * size) < t["r"] * 1.3 + 46 + size / 2:
                        ov[t["id"]] = self.s.world.town_overrides[t["id"]]
                if self.failed.get(key, 0) > 1:
                    return 404, {"error": "it cannot be made"}, "json"
                d = self.ask(key, ("land", lv, x, z, ov or None))
            elif what == "town":
                t = self.s.town_by_id.get(q.get("id"))
                if t is None or not self.s.town_known(t):
                    return 404, {"error": "no such town"}, "json"
                key = ("town", t["id"], self._version(t))
                if self.failed.get(key, 0) > 1:
                    return 404, {"error": "it cannot be made"}, "json"
                ov = self.s.world.town_overrides.get(t["id"])
                d = self.ask(key, ("town", t["id"], {t["id"]: ov} if ov else None))
            else:
                return None
        except (KeyError, TypeError, ValueError, IndexError):
            return 400, {"error": "bad request"}, "json"
        if d is None:
            return 202, {"wait": True}, "json"
        return 200, d, "application/octet-stream"
