"""Stamping a hive into the world.

A hive's blueprint (hive_gen.build_hive, in local coordinates) is compiled once into per-chunk lists of raw writes in world
coordinates (`compile_hive`) and published by swapping an immutable dict (`Stamper.publish`).  It is then applied:

* to every chunk generated afresh - a World.prepare hook registered FIRST, so the weather lays its snow on the hive and
  not on the land the hive replaced: raw writes into the chunk's arrays (column shaping, then the blueprint's blocks),
  deep-copied tiles, creature spawn records inside the hive dropped, the trees round it blighted, one heightmap pass;
* to chunks already loaded when a hive is founded (`stamp_loaded`, on the game thread): each is cloned, stamped and swapped
  in whole under the world lock (so an HTTP thread serialising it never sees half a hive), its version moved on, its
  navigation cache, payload cache and weather sync forgotten, the display stands in it registered, and the browsers told
  to fetch it again ({"t": "chunks_refresh"});
* never to a chunk read back from disk (c.touched): it was saved with the hive already in it (a site is never chosen over a
  saved chunk - site.choose_site).

The writes are untracked (world.UNTRACKED "hollow"): a chunk stamped this way stays untouched and, unloaded, is generated
and stamped again identically.  Edits inside a hive (a door opened, a vault filled, a wall broken) touch the chunk as any
edit does, and from then on it is saved with the hive in it.
"""
import copy
import math

from ..core import errors
from ..world import blocks as B
from ..world.chunk import Chunk, CS, H
from ..build.blueprint import rotate_xz, rotate_meta

DIRT = B.bid("dirt")
COARSE = B.bid("coarse_dirt")
_VEIN = B.bid("hollow_vein")
BLIGHT_R = 14                 # beyond the skirt: trees and plants die this far out round a hive
_PLANTISH = set()
for _b in B.BLOCKS:
    _t = _b["tags"]
    if "leaves" in _t or "foliage" in _t or "cover" in _t or "plant" in _t or _b["name"].startswith("log_") or \
            _b["shape"] in ("cross", "crop", "vine") and _b["name"] != "hollow_vein" and _b["name"] != "hollow_spines":
        _PLANTISH.add(_b["id"])
_GRASSY = {B.bid(n) for n in ("grass", "podzol", "mycelium", "dry_grass", "moss_block") if n in B.BY_NAME}


class ChunkWrites:
    """What one chunk receives from one hive: column shaping, raw cells, tiles, the blight ring and a spawn box."""
    __slots__ = ("hid", "cols", "cells", "tiles", "blight", "box", "displays")

    def __init__(self, hid, box):
        self.hid = hid
        self.cols = []        # (lx, lz, fill_to_y, clear_from_y, top_bid)
        self.cells = []       # (index, bid, meta)
        self.tiles = []       # (index, tile)
        self.blight = []      # (lx, lz, floor_y)
        self.box = box        # (x0, z0, x1, z1): spawn records inside are dropped
        self.displays = []    # world cells of display stands (registered after an in-place stamp)


def transform(hive, plan):
    """The hive's local -> world mapping: (x, y, z) -> (wx, wy, wz) and facing/meta rotation."""
    w, d = plan["w"], plan["d"]
    rot = int(hive.get("rot", 0)) & 3
    ox = int(hive["x"]) - w // 2
    oz = int(hive["z"]) - d // 2
    oy = int(hive["y"])

    def to_world(x, y, z):
        rx, rz = rotate_xz(x, z, w, d, rot)
        return ox + rx, oy + y, oz + rz
    return to_world, rot


def world_meta(bid, meta, rot):
    if bid == _VEIN:
        return (meta & ~3) | (((meta & 3) + rot) & 3)       # (the vine shape is not rotated by rotate_meta)
    return rotate_meta(bid, meta, rot)


def compile_hive(hive, plan):
    """Per-chunk writes {(cx, cz): ChunkWrites} for a hive record and its blueprint."""
    to_world, rot = transform(hive, plan)
    hid = hive["id"]
    w, d, sk = plan["w"], plan["d"], plan.get("skirt", 6)
    out = {}
    wx0, _, wz0 = to_world(-sk, 0, -sk)
    wx1, _, wz1 = to_world(w - 1 + sk, 0, d - 1 + sk)
    box = (min(wx0, wx1) - BLIGHT_R, min(wz0, wz1) - BLIGHT_R, max(wx0, wx1) + BLIGHT_R, max(wz0, wz1) + BLIGHT_R)

    def cw(x, z):
        key = (x >> 4, z >> 4)
        e = out.get(key)
        if e is None:
            e = out[key] = ChunkWrites(hid, box)
        return e

    for (x, z), (fill_to, clear_from, top) in plan["columns"].items():
        X, Y0, Z = to_world(x, 0, z)
        e = cw(X, Z)
        e.cols.append((X & 15, Z & 15, Y0 + int(fill_to), Y0 + int(clear_from), int(top)))
    # the blight ring beyond the skirt (trees and plants die; the grass turns to coarse dirt)
    oy = int(hive["y"])
    cx0, cz0 = min(wx0, wx1), min(wz0, wz1)
    cx1, cz1 = max(wx0, wx1), max(wz0, wz1)
    for X in range(cx0 - BLIGHT_R, cx1 + BLIGHT_R + 1):
        for Z in range(cz0 - BLIGHT_R, cz1 + BLIGHT_R + 1):
            if cx0 <= X <= cx1 and cz0 <= Z <= cz1:
                continue
            dx = max(cx0 - X, 0, X - cx1)
            dz = max(cz0 - Z, 0, Z - cz1)
            if math.hypot(dx, dz) > BLIGHT_R:
                continue
            cw(X, Z).blight.append((X & 15, Z & 15, oy))
    for (x, y, z), (bid, meta) in plan["blocks"].items():
        X, Y, Z = to_world(x, y, z)
        if not (0 <= Y < H):
            continue
        e = cw(X, Z)
        bid = int(bid)
        e.cells.append(((((X & 15) << 4) | (Z & 15)) * H + Y, bid, world_meta(bid, int(meta), rot) if bid else 0))
        if bid == B.DISPLAY_STAND:
            e.displays.append((X, Y, Z))
    for (x, y, z), tile in plan.get("tiles", {}).items():
        X, Y, Z = to_world(x, y, z)
        if not (0 <= Y < H):
            continue
        t = copy.deepcopy(tile)
        if t.get("type") == "hdev":
            if "f" in t:
                t["f"] = (int(t["f"]) + rot) & 3
            dv = str(t.get("dev") or "")
            if not dv.startswith(hid + ":"):
                t["dev"] = "%s:%s" % (hid, dv)          # (the blueprint's local id; the device record's id carries the hive's)
        if t.get("type") == "chest":
            t["plot"] = "hive:" + hid
        if t.get("type") == "display" and isinstance(t.get("cfg"), dict) and rot:
            # a stand's facing turns with the hive (face: degrees from north, clockwise - as rotate_xz turns the land)
            try:
                t["cfg"]["face"] = round((float(t["cfg"].get("face", 180.0)) + 90.0 * rot) % 360.0, 1)
            except (TypeError, ValueError):
                pass
        cw(X, Z).tiles.append(((((X & 15) << 4) | (Z & 15)) * H + Y, t))
    return out


def apply(c, e):
    """Write one hive's share into chunk c's arrays (c is not visible to anyone else yet, or is a private clone)."""
    ids, meta, tiles = c.ids, c.meta, c.tiles
    for lx, lz, fill_to, clear_from, top in e.cols:
        base = ((lx << 4) | lz) * H
        lo = max(1, fill_to - 6)
        for y in range(lo, min(fill_to, H)):
            ids[base + y] = DIRT
            meta[base + y] = 0
        if 1 <= fill_to < H:
            ids[base + fill_to] = top
            meta[base + fill_to] = 0
        for y in range(max(1, clear_from), H):
            if ids[base + y]:
                ids[base + y] = 0
                meta[base + y] = 0
                tiles.pop(base + y, None)
    for lx, lz, floor_y in e.blight:
        base = ((lx << 4) | lz) * H
        for y in range(H - 1, max(0, floor_y - 12), -1):
            b = ids[base + y]
            if not b:
                continue
            if b in _PLANTISH:
                ids[base + y] = 0
                meta[base + y] = 0
                tiles.pop(base + y, None)
                continue
            if b in _GRASSY:
                ids[base + y] = COARSE
                meta[base + y] = 0
            if B.SOLID[b] and b not in _PLANTISH:
                break
    for i, b, m in e.cells:
        ids[i] = b
        meta[i] = m & 255
        if b == 0:
            tiles.pop(i, None)
        else:
            t = tiles.get(i)
            if t is not None and t.get("type") in ("flower", "buried", "chest", "station"):
                tiles.pop(i, None)            # (a block laid over another keeps its tile otherwise: chunk.set)
    for i, t in e.tiles:
        if ids[i]:
            tiles[i] = copy.deepcopy(t)
    x0, z0, x1, z1 = e.box
    if c.spawns:
        c.spawns = [s for s in c.spawns if not (x0 <= s.get("x", -1e9) <= x1 and z0 <= s.get("z", -1e9) <= z1)]
    c.recompute_heightmap()
    c.version += 1
    try:
        c.structures.append("hive:" + e.hid)
    except Exception:
        pass


def clone(c):
    """A private copy of a loaded chunk (stamped, then swapped in whole)."""
    n = Chunk(c.cx, c.cz)
    n.ids = c.ids[:]                                # (a copy of whatever it is: array("H") - chunk.py - bytearray or list)
    n.meta = bytearray(c.meta)
    n.tiles = copy.deepcopy(c.tiles)
    n.heightmap = bytearray(c.heightmap)
    n.version = c.version
    n.dirty = c.dirty
    n.generated = c.generated
    n.spawns = list(c.spawns or [])
    n.structures = list(c.structures or [])
    n.touched = c.touched
    n.biomes = c.biomes
    return n


class Stamper:
    """The hive stamps of a session: published lists, the prepare hook and the game-thread safety net."""

    def __init__(self, session):
        self.s = session
        self.by_chunk = {}           # (cx, cz) -> [ChunkWrites] (replaced whole, never edited: other threads read it)
        self.hives = {}              # hid -> {(cx, cz): ChunkWrites}
        w = session.world
        prep = getattr(w, "prepare", None)
        if prep is not None:
            prep.insert(0, self._prepare)             # first: before the weather's snow
        session.chunk_hooks.append(self._on_chunk)

    def publish(self, hid, writes):
        hives = dict(self.hives)
        hives[hid] = writes
        by = {}
        for h, wr in hives.items():
            for key, e in wr.items():
                by.setdefault(key, []).append(e)
        self.hives = hives
        self.by_chunk = by                            # (an atomic swap of the reference)

    def forget(self, hid):
        if hid in self.hives:
            hives = dict(self.hives)
            hives.pop(hid, None)
            by = {}
            for h, wr in hives.items():
                for key, e in wr.items():
                    by.setdefault(key, []).append(e)
            self.hives = hives
            self.by_chunk = by

    def chunks_of(self, hid):
        return sorted((self.hives.get(hid) or {}).keys())

    def _prepare(self, c):
        """World.prepare: a chunk just generated (never one read back from disk) gets its hive."""
        if getattr(c, "touched", False):
            return
        lst = self.by_chunk.get((c.cx, c.cz))
        if not lst:
            return
        try:
            for e in lst:
                if ("hive:" + e.hid) in (c.structures or ()):
                    continue
                apply(c, e)
        except Exception:
            errors.report("stamping a hive into a chunk")

    def _on_chunk(self, ch):
        """Game thread, a chunk arrived: a safety net for one that slipped past the prepare hook (generated before the hive's
        lists were published) - stamped in place like a loaded chunk."""
        w = self.s.world
        if w.chunks.get((ch.cx, ch.cz)) is not ch or getattr(ch, "touched", False):
            return
        lst = self.by_chunk.get((ch.cx, ch.cz))
        if not lst:
            return
        if all(("hive:" + e.hid) in (ch.structures or ()) for e in lst):
            return
        self.stamp_loaded([(ch.cx, ch.cz)])

    def stamp_loaded(self, keys):
        """Stamp chunks that are loaded already (the hive was founded beside the player, or the safety net): clone, stamp,
        swap in, forget their caches, register their display stands, tell the browsers.  Returns the keys stamped."""
        w = self.s.world
        done = []
        for key in keys:
            lst = self.by_chunk.get(key)
            if not lst:
                continue
            with w.lock:
                c = w.chunks.get(key)
            if c is None or getattr(c, "touched", False):
                continue
            todo = [e for e in lst if ("hive:" + e.hid) not in (c.structures or ())]
            if not todo:
                continue
            n = clone(c)
            try:
                for e in todo:
                    apply(n, e)
            except Exception:
                errors.report("stamping a hive into a loaded chunk")
                continue
            n.version = c.version + 1 + len(todo)
            with w.lock:
                if w.chunks.get(key) is c:
                    w.chunks[key] = n
                    w.payload_cache.pop(key, None)
                else:
                    continue
            try:
                w.nav_invalidate_chunk(key[0], key[1])
            except Exception:
                pass
            wt = getattr(self.s, "weather", None)
            if wt is not None and isinstance(getattr(wt, "_synced", None), dict):
                wt._synced.pop(key, None)
            ds = getattr(self.s, "displays", None)
            if ds is not None:
                try:
                    ds._on_chunk(n)
                except Exception:
                    errors.report("registering a hive's display stands")
            done.append(key)
        if done:
            try:
                self.s.app.broadcast({"t": "chunks_refresh", "list": [list(k) for k in done]})
            except Exception:
                pass
        return done
