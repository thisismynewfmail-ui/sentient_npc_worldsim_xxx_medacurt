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

Two generations (hive.get("gen", 1)): v1 hives (hive_gen.build_hive, frozen) compile cell by cell (`compile_hive`, as it
always was); v2 hives (hive_gen2.build_hive2, the three-deck factory) compile their dense grid into per-column runs
(`compile_hive2`, applied by slice assignment) and write a device's own blocks only for the devices in the hive's record.
Chunks already loaded when a v2 hive is founded go into a queue (`queue_loaded`) stamped nearest the player first, within a
budget each tick (`step_queue`) - off the critical path.
"""
import array
import bisect
import copy
import math
import sys
import time

from ..core import errors
from ..world import blocks as B
from ..world.chunk import Chunk, CS, H
from ..build.blueprint import rotate_xz, rotate_meta

DIRT = B.bid("dirt")
COARSE = B.bid("coarse_dirt")
_VEIN = B.bid("hollow_vein")
BLIGHT_R = 14                 # beyond the skirt: trees and plants die this far out round a hive
# (hive["apron"], on the tall land of generation 4: site.choose takes a rise of nine blocks over the compound, and a bank of
# five before the gate is a wall - nobody in or out on foot.  The dead ring is graded: one up or down for every two out,
# and past the sixth one for one, eleven at its edge)
_PLANTISH = set()
for _b in B.BLOCKS:
    _t = _b["tags"]
    if "leaves" in _t or "foliage" in _t or "cover" in _t or "plant" in _t or _b["name"].startswith("log_") or \
            _b["shape"] in ("cross", "crop", "vine") and _b["name"] != "hollow_vein" and _b["name"] != "hollow_spines":
        _PLANTISH.add(_b["id"])
_GRASSY = {B.bid(n) for n in ("grass", "podzol", "mycelium", "dry_grass", "moss_block") if n in B.BY_NAME}


class ChunkWrites:
    """What one chunk receives from one hive: column shaping, raw cells, runs of cells (v2), tiles, the blight ring and a
    spawn box."""
    __slots__ = ("hid", "cols", "cells", "tiles", "blight", "box", "displays", "runs", "apron")

    def __init__(self, hid, box):
        self.hid = hid
        self.cols = []        # (lx, lz, fill_to_y, clear_from_y, top_bid)
        self.cells = []       # (index, bid, meta) - written after the runs
        self.tiles = []       # (index, tile)
        self.blight = []      # (lx, lz, floor_y)
        self.box = box        # (x0, z0, x1, z1): spawn records inside are dropped
        self.displays = []    # world cells of display stands (registered after an in-place stamp)
        self.runs = []        # (index, ids: array("H"), meta: bytes): a column's cells y0..y0+n-1, sorted by index (v2)
        self.apron = []       # (lx, lz, highest, lowest y of the ground): the land beyond the skirt graded up and down to it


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


# v2: per-block meta rotation tables (None: the block's meta never turns)
_UNDEF = 0xFFFF
_LE = sys.byteorder == "little"
assert B.NUM_BLOCKS < 0xFF00
_ROT_TAB = {}


def _rot_tables(rot):
    t = _ROT_TAB.get(rot)
    if t is None:
        t = [None] * B.NUM_BLOCKS
        for b in range(1, B.NUM_BLOCKS):
            tab = bytes(world_meta(b, m, rot) & 255 for m in range(256))
            if tab != bytes(range(256)):
                t[b] = tab
        _ROT_TAB[rot] = t
    return t


def _blight_and_columns(hive, plan, to_world, cw):
    w, d, sk = plan["w"], plan["d"], plan.get("skirt", 6)
    for (x, z), (fill_to, clear_from, top) in plan["columns"].items():
        X, Y0, Z = to_world(x, 0, z)
        cw(X, Z).cols.append((X & 15, Z & 15, Y0 + int(fill_to), Y0 + int(clear_from), int(top)))
    wx0, _, wz0 = to_world(-sk, 0, -sk)
    wx1, _, wz1 = to_world(w - 1 + sk, 0, d - 1 + sk)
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
            if hive.get("apron"):
                k = int(math.hypot(dx, dz) + 0.5)
                k = (k + 1) // 2 if k <= 6 else k - 3
                cw(X, Z).apron.append((X & 15, Z & 15, oy + k, oy - k))


def present_ids(hive):
    """The plan ids of the devices in a hive's record (its device ids are "<hid>:<plan id>")."""
    hid = str(hive["id"]) + ":"
    return {k[len(hid):] if k.startswith(hid) else k for k in (hive.get("devices") or {})}


def compile_hive2(hive, plan):
    """Per-chunk writes {(cx, cz): ChunkWrites} for a v2 hive (layout.md 17.1): v1's column shaping and blight ring; the
    dense grid as per-column runs (split where the plan leaves the land's own; meta turned with the hive); over them the
    parts of the devices in the hive's record only - every other planned placement stays the empty bay the grid holds - and
    of the tanks the record lists; the tiles (a device's from its spec, the structure's from the plan)."""
    from . import hive_gen2 as G2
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

    _blight_and_columns(hive, plan, to_world, cw)
    g = plan["grid"]
    ids, meta = g.ids, g.meta
    nz, ny, y0 = g.nz, g.ny, g.y0
    oy = int(hive["y"])
    rt = _rot_tables(rot) if rot else None
    ff = b"\xff"
    for i in range(g.nx):
        x = g.x0 + i
        for k in range(nz):
            base = (i * nz + k) * ny
            col = ids[base:base + ny]
            if col.count(_UNDEF) == ny:
                continue
            X, _, Z = to_world(x, 0, g.z0 + k)
            e = cw(X, Z)
            cidx = ((X & 15) << 4 | (Z & 15)) * H
            raw = col.tobytes() if _LE else None
            j = 0
            while j < ny:
                if raw is not None:
                    # (little-endian: a defined id < 0xFF00 never puts 0xFF in its high byte, so the run's first defined
                    # cell is the first non-0xFF byte's, and an 0xFFFF pair is found at an even offset)
                    j0 = (len(raw) - len(raw[2 * j:].lstrip(ff))) // 2
                    if j0 >= ny:
                        break
                    q = raw.find(b"\xff\xff", 2 * j0)
                    j1 = ny if q < 0 else q // 2
                else:
                    j0 = j
                    while j0 < ny and col[j0] == _UNDEF:
                        j0 += 1
                    if j0 >= ny:
                        break
                    j1 = j0
                    while j1 < ny and col[j1] != _UNDEF:
                        j1 += 1
                Y0 = oy + y0 + j0
                lo, hi = max(j0, -oy - y0), min(j1, H - oy - y0)      # (world y outside 0..127: clipped)
                if lo < hi:
                    run_ids = col[lo:hi]
                    run_meta = meta[base + lo:base + hi]
                    if rt is not None:
                        run_meta = bytearray(run_meta)
                        for t in range(hi - lo):
                            tab = rt[run_ids[t]]
                            if tab is not None:
                                run_meta[t] = tab[run_meta[t]]
                    e.runs.append((cidx + Y0 + (lo - j0), run_ids, bytes(run_meta)))
                j = j1
    for e in out.values():
        e.runs.sort(key=lambda r: r[0])
    # the record's devices: their parts over the grid, their tiles
    present = present_ids(hive)
    for spec in G2.specs_of(plan):
        if spec["id"] not in present:
            continue
        for (x, y, z, name, m) in spec["parts"]:
            bid = G2.part_block(name)
            if bid is None:
                continue
            X, Y, Z = to_world(x, y, z)
            if 0 <= Y < H:
                cw(X, Z).cells.append(((((X & 15) << 4) | (Z & 15)) * H + Y, bid, world_meta(bid, int(m), rot) if bid else 0))
        tiles = [((spec["a"][0], spec["a"][1], spec["a"][2]), G2.device_tile(spec))]
        tiles += [((x, y, z), {"type": "hpart", "dev": spec["id"]}) for (x, y, z, name, m) in spec["parts"][1:]
                  if name == G2.HB.SOCKET_NAME and G2.part_block(name) is not None]
        for (x, y, z), t in tiles:
            X, Y, Z = to_world(x, y, z)
            if 0 <= Y < H:
                t = dict(t)
                if t["type"] == "hdev":
                    t["f"] = (int(t["f"]) + rot) & 3
                    t["occ"] = list(t["occ"])
                    t["st"], t["cfg"] = {}, {}
                t["dev"] = "%s:%s" % (hid, t["dev"])
                cw(X, Z).tiles.append(((((X & 15) << 4) | (Z & 15)) * H + Y, t))
    tanks = hive.get("tanks") or ()
    for t in plan.get("tanks") or ():
        if t["id"] not in tanks:
            continue
        for (x, y, z, name, m) in t["parts"]:
            bid = G2.part_block(name)
            X, Y, Z = to_world(x, y, z)
            if bid is not None and 0 <= Y < H:
                cw(X, Z).cells.append(((((X & 15) << 4) | (Z & 15)) * H + Y, bid, world_meta(bid, int(m), rot)))
    # the structure's tiles: chests (vaults, gullets) and display stands
    for (x, y, z), tile in plan.get("tiles", {}).items():
        if tile.get("type") in ("hdev", "hpart"):
            continue
        X, Y, Z = to_world(x, y, z)
        if not (0 <= Y < H):
            continue
        t = copy.deepcopy(tile)
        if t.get("type") == "chest":
            t["plot"] = "hive:" + hid
        if t.get("type") == "display":
            cw(X, Z).displays.append((X, Y, Z))
            if isinstance(t.get("cfg"), dict) and rot:
                try:
                    t["cfg"]["face"] = round((float(t["cfg"].get("face", 180.0)) + 90.0 * rot) % 360.0, 1)
                except (TypeError, ValueError):
                    pass
        cw(X, Z).tiles.append(((((X & 15) << 4) | (Z & 15)) * H + Y, t))
    return out


def _apply_runs(c, runs):
    """v2: slice-assign a chunk's runs (C speed), then drop the tiles they cover as v1's cells do (an air cell drops any
    tile, a block a stale flower, buried thing, chest or station) - one pass over the chunk's few tiles."""
    ids, meta, tiles = c.ids, c.meta, c.tiles
    fast = isinstance(ids, array.array) and ids.typecode == "H"
    for i0, run_ids, run_meta in runs:
        n = len(run_ids)
        if fast:
            ids[i0:i0 + n] = run_ids
        else:
            for t in range(n):
                ids[i0 + t] = run_ids[t]
        meta[i0:i0 + n] = run_meta
    if tiles:
        starts = [r[0] for r in runs]
        for i in list(tiles.keys()):
            k = bisect.bisect_right(starts, i) - 1
            if k < 0 or i >= runs[k][0] + len(runs[k][1]):
                continue
            if ids[i] == 0:
                tiles.pop(i, None)
            else:
                t = tiles.get(i)
                if t is not None and t.get("type") in ("flower", "buried", "chest", "station"):
                    tiles.pop(i, None)


def _apply_apron(ids, meta, tiles, cols):
    """The land of the dead ring cut down, or filled up, to its grade: the land only - water, and what anybody has built,
    are left as they are."""
    for lx, lz, hi, lo in cols:
        base = ((lx << 4) | lz) * H
        y = H - 1
        while y > 1 and (not ids[base + y] or not B.SOLID[ids[base + y]] and not B.IS_LIQUID[ids[base + y]]):
            y -= 1
        b = ids[base + y]
        if y <= 1 or B.IS_LIQUID[b] or "natural" not in B.BLOCKS[b]["tags"]:
            continue
        if y > hi:
            for yy in range(hi + 1, min(H, y + 3)):
                if ids[base + yy]:
                    ids[base + yy] = 0
                    meta[base + yy] = 0
                    tiles.pop(base + yy, None)
            for yy in range(hi, max(1, hi - 3), -1):
                if yy == hi or not B.SOLID[ids[base + yy]]:
                    ids[base + yy] = COARSE if yy == hi else DIRT
                    meta[base + yy] = 0
        elif y < lo:
            for yy in range(y, lo):
                ids[base + yy] = DIRT
                meta[base + yy] = 0
            ids[base + lo] = COARSE
            meta[base + lo] = 0
            if ids[base + lo + 1] and not B.SOLID[ids[base + lo + 1]]:
                ids[base + lo + 1] = 0
                meta[base + lo + 1] = 0
                tiles.pop(base + lo + 1, None)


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
    if e.apron and ("hive:" + e.hid) not in (c.structures or ()):      # (once: whatever is built there afterwards stays)
        _apply_apron(ids, meta, tiles, e.apron)
    if e.runs:
        _apply_runs(c, e.runs)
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


QUEUE_BUDGET = 0.003            # seconds of queued stamping per tick (step_queue)


class Stamper:
    """The hive stamps of a session: published lists, the prepare hook, the game-thread safety net and the queue of loaded
    chunks still to stamp."""

    def __init__(self, session):
        self.s = session
        self.by_chunk = {}           # (cx, cz) -> [ChunkWrites] (replaced whole, never edited: other threads read it)
        self.hives = {}              # hid -> {(cx, cz): ChunkWrites}
        self.queue = []              # loaded chunks still to stamp, nearest the player first (queue_loaded / step_queue)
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

    def _stamp_one(self, key):
        """Stamp one loaded chunk (clone, stamp, swap in, forget its caches, register its display stands); True if done."""
        w = self.s.world
        lst = self.by_chunk.get(key)
        if not lst:
            return False
        with w.lock:
            c = w.chunks.get(key)
        if c is None or getattr(c, "touched", False):
            return False
        todo = [e for e in lst if ("hive:" + e.hid) not in (c.structures or ())]
        if not todo:
            return False
        n = clone(c)
        try:
            for e in todo:
                apply(n, e)
        except Exception:
            errors.report("stamping a hive into a loaded chunk")
            return False
        n.version = c.version + 1 + len(todo)
        with w.lock:
            if w.chunks.get(key) is c:
                w.chunks[key] = n
                w.payload_cache.pop(key, None)
            else:
                return False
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
        return True

    def _told(self, done):
        if done:
            try:
                self.s.app.broadcast({"t": "chunks_refresh", "list": [list(k) for k in done]})
            except Exception:
                pass

    def stamp_loaded(self, keys):
        """Stamp chunks that are loaded already (the hive was founded beside the player, or the safety net) at once: clone,
        stamp, swap in, forget their caches, register their display stands, tell the browsers.  Returns the keys stamped."""
        done = [key for key in keys if self._stamp_one(key)]
        self._told(done)
        return done

    def queue_loaded(self, keys):
        """Loaded chunks a new hive reaches, stamped from a queue off the critical path: nearest the player first (the one
        she stands in at once), a few each tick (step_queue)."""
        w = self.s.world
        q = set(self.queue)
        for k in keys:
            k = (int(k[0]), int(k[1]))
            if k not in q and k in w.chunks:
                q.add(k)
        self.queue = list(q)
        self._sort_queue()
        p = getattr(getattr(self.s, "player", None), "pos", None)
        if self.queue and p is not None and self.queue[0] == (int(math.floor(p[0])) >> 4, int(math.floor(p[2])) >> 4):
            key = self.queue.pop(0)
            if self._stamp_one(key):
                self._told([key])

    def _sort_queue(self):
        p = getattr(getattr(self.s, "player", None), "pos", None)
        if p is None:
            self.queue.sort()
            return
        px, pz = p[0] / 16.0 - 0.5, p[2] / 16.0 - 0.5
        self.queue.sort(key=lambda k: ((k[0] - px) ** 2 + (k[1] - pz) ** 2, k))

    def step_queue(self, budget=QUEUE_BUDGET):
        """Stamp queued chunks for up to `budget` seconds (at least one); returns the keys stamped."""
        if not self.queue:
            return []
        self._sort_queue()
        t0 = time.perf_counter()
        done = []
        while self.queue:
            key = self.queue.pop(0)
            if self._stamp_one(key):
                done.append(key)
            if time.perf_counter() - t0 >= budget:
                break
        self._told(done)
        return done
