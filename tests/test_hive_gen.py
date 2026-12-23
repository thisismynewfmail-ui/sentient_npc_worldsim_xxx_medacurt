"""The Hollow's hive blueprint (sentient/hollow/hive_gen.py): every doctrine and size is built, checked and walked.

    python tests/test_hive_gen.py            (under a minute)

  * deterministic (the same seed, the same hive) and fast (well under a second); JSON-friendly apart from the three
    dicts keyed by cells;
  * inside its bounds (x, z within the skirt, y -21..20), every block id real, every tile on a block that takes it;
  * every device anchor holds its block and an hdev tile matching its record; device ids unique; capacity = the slots of
    the devices that keep a captive;
  * every carved cell lined on all six sides: an open cell below the surface never touches a cell the blueprint leaves to
    the land, so no cave can open into a hall;
  * from outside the gate, with the hive's key, every device's stand, every pen door, rest niche, the nexus, the pad,
    the vaults, the gullet, the dynamo's walkers, the ramp's top and bottom, the patrol points and the spawn points can
    be reached, and from each of them the way back out - by the game's own navigation (sentient/ai/nav.py: node_ok,
    headroom, column_clear and PathSearch's moves, including hops and drops), checked again with real PathSearch runs,
    and by tests/walkcheck.py; nowhere in the compound can be walked into and not out of;
  * without the key nothing inside the walls can be reached; nobody climbs or hops onto a wall or a roof (everything
    reachable is at floor level, on a stair or on a catwalk);
  * every pen shuts its captive in: from inside, with its door locked, nothing outside the pen is reachable;
  * display stands have their room (three clear blocks over the plate, nothing at body height round them) and a clean,
    neutral cfg;
  * the conveyor runs cell to cell in flow order into the gullet, a vault beside it, air over every belt;
  * no walked cell is dark: block light flooded from the hive's own emitters as the browser does (mesher_worker.js).

How the two walkers differ: walkcheck (shared with the building tests) moves only to the four neighbours, climbs only
stairs facing the move with two clear blocks over the climber, drops at most two and checks no headroom over a lower
step; nav.py also moves diagonally on the level, hops up a one-block ledge onto a plain cube, drops up to three blocks,
and needs three clear blocks (1.75 + the rise) over every step up or down.  The hive is built to pass both: the test
reports any cell one of them reaches and the other doesn't (but a display stand's plate: nav steps onto it, walkcheck,
older than the stand, counts it a wall).
"""
import collections
import heapq
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from sentient.ai import nav                                   # noqa: E402
from sentient.hollow import DOCTRINES                         # noqa: E402
from sentient.hollow import hive_gen as HG                    # noqa: E402
from sentient.hollow import kindspec as KS                    # noqa: E402
from sentient.sim import display_cfg as DC                    # noqa: E402
from sentient.world import blocks as B                        # noqa: E402

FAILS = collections.Counter()
EXAMPLES = {}
STONE, DIRT = B.bid("stone"), B.bid("dirt")
BOX = (-10, 69)            # the walkers' bounds in x and z: the hive, its skirt and a little of the land beyond


def fail(key, what):
    FAILS[key] += 1
    EXAMPLES.setdefault(key, what)


def check(cond, key, what=""):
    if not cond:
        fail(key, what)
    return cond


class World:
    """The hive as the stamp would leave it on flat land: columns first, then blocks; whatever the blueprint leaves to
    the land is ground at y <= 0 and air above.  Answers nav.py's world.get / get_meta."""

    def __init__(self, hive, doors_shut=()):
        self.blocks = hive["blocks"]
        self.cols = hive["columns"]
        self.shut = set(doors_shut)          # door cells to treat as bars (a pen's door, for the shut-in test)

    def cell(self, x, y, z):
        if (x, y, z) in self.shut:
            return (B.HOLLOW_BARS, 0)
        v = self.blocks.get((x, y, z))
        if v is not None:
            return v
        c = self.cols.get((x, z))
        if c is not None:
            fill_to, clear_from, top = c
            if fill_to - 6 <= y <= fill_to:
                return (top if y == fill_to else DIRT, 0)
            if clear_from <= y <= HG.Y_MAX:
                return (0, 0)
        return (STONE, 0) if y <= 0 else (0, 0)

    def get(self, x, y, z):
        return self.cell(x, y, z)[0]

    def get_meta(self, x, y, z):
        return self.cell(x, y, z)[1]


def defined(hive, x, y, z):
    """Does the blueprint say what goes in this cell (a block, or a column's ground or air)?"""
    if (x, y, z) in hive["blocks"]:
        return True
    c = hive["columns"].get((x, z))
    if c is None:
        return False
    fill_to, clear_from, _ = c
    return fill_to - 6 <= y <= fill_to or clear_from <= y <= HG.Y_MAX


# ------------------------------------------------------------------------------------------------ nav.py's moves
def nav_reach(world, start, keys=True, edges=None):
    """Every feet cell reachable from start by PathSearch's own moves (sentient/ai/nav.py: the same node test, rise,
    stairs, hop, drop, headroom, column and door rules; no ladders, scaffolds or water in a hive).  Returns
    {cell: (surface, how)} with how '' / 'hop' / 'drop'; every move made is added to `edges` ({to: [from, ...]}) when
    given."""
    ok0 = nav.node_ok(world, *start)
    if not ok0:
        return {}
    seen = {start: (ok0[0], "")}
    dq = collections.deque([start])
    while dq:
        cur = dq.popleft()
        x, y, z = cur
        s_cur = seen[cur][0]
        for (dx, dz, _base) in nav._DIRS8:
            nx, nz = x + dx, z + dz
            if not (BOX[0] <= nx <= BOX[1] and BOX[0] <= nz <= BOX[1]):
                continue
            diag = dx != 0 and dz != 0
            for ny in (y, y + 1, y - 1, y - 2, y - 3):
                ok = nav.node_ok(world, nx, ny, nz)
                if not ok:
                    continue
                s_n, hr = ok
                rise = s_n - s_cur
                how = ""
                if rise > nav.STEP + 1e-6:
                    if rise <= 1.0 + 1e-6 and not diag:
                        sb = world.get(nx, ny - 1, nz)
                        sm = world.get_meta(nx, ny - 1, nz)
                        if not (sb and B.SHAPE[sb] == "stairs" and (sm & 3) == nav._FACE.get((dx, dz)) and not (sm & 4)):
                            if not sb or B.SHAPE[sb] not in ("cube", "farmland") or B.FURNITURE[sb] or B.CONTAINER[sb] \
                                    or B.IS_STATION[sb]:
                                continue
                            how = "hop"
                    else:
                        continue
                if rise < -3.2:
                    continue
                if rise < -1.2:
                    how = "drop"
                need = nav.DUCK_H if hr < nav.STAND_H else nav.STAND_H
                if rise < -0.1 and not nav.column_clear(world, nx, nz, s_n, s_cur + need - 0.05):
                    continue
                if rise > 0 and nav.headroom(world, x, y, z, s_cur) < rise + need - 0.05:
                    continue
                if diag:
                    ok1 = nav.node_ok(world, x + dx, ny, z) or nav.node_ok(world, x + dx, y, z)
                    ok2 = nav.node_ok(world, x, ny, z + dz) or nav.node_ok(world, x, y, z + dz)
                    if not ok1 or not ok2 or abs(rise) > 0.1:
                        continue
                bf = world.get(nx, ny, nz)
                if bf and B.SHAPE[bf] == "door" and world.get_meta(nx, ny, nz) & B.DOOR_LOCKED and not keys:
                    continue
                nk = (nx, ny, nz)
                if edges is not None:
                    edges.setdefault(nk, []).append(cur)
                if nk not in seen:
                    seen[nk] = (s_n, how)
                    dq.append(nk)
                break
    return seen


def back_reach(edges, goal):
    """Every cell from which `goal` can be reached, over the moves nav_reach recorded."""
    seen = {goal}
    dq = collections.deque([goal])
    while dq:
        c = dq.popleft()
        for p in edges.get(c, ()):
            if p not in seen:
                seen.add(p)
                dq.append(p)
    return seen


class Keys:
    """A PathSearch cost function for one of the hive's own people: no extra cost, and the key to its seal-doors."""

    def __call__(self, x, y, z):
        return 0.0

    def keys(self, x, y, z):
        return True


# ------------------------------------------------------------------------------------------------ walkcheck's moves
class _BP:
    def __init__(self, blocks):
        self.blocks = blocks
        self.anchors = []


def walkcheck_reach(hive, start, doors_shut=()):
    from walkcheck import reach
    w = World(hive, doors_shut)
    merged = {}
    for (x, z), (fill_to, clear_from, top) in hive["columns"].items():
        for y in range(fill_to - 6, fill_to + 1):
            merged[(x, y, z)] = (top if y == fill_to else DIRT, 0)
        for y in range(clear_from, HG.Y_MAX + 1):
            merged[(x, y, z)] = (0, 0)
    merged.update(hive["blocks"])
    for c in doors_shut:
        merged[c] = (B.HOLLOW_BARS, 0)
    R, st = reach(_BP(merged), start, STONE)
    return R, st, w


# ------------------------------------------------------------------------------------------------ light
def light_map(world, lo, hi):
    """Block light as the browser floods it (mesher_worker.js): each emitter its own level, one less per step through
    anything that isn't opaque."""
    level = {}
    heap = []
    for (x, y, z), (bid, _) in world.blocks.items():
        if bid and B.LIGHT[bid]:
            level[(x, y, z)] = B.LIGHT[bid]
            heap.append((-B.LIGHT[bid], (x, y, z)))
    heapq.heapify(heap)
    while heap:
        nl, p = heapq.heappop(heap)
        lv = -nl
        if level.get(p, 0) != lv or lv <= 1:
            continue
        x, y, z = p
        for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
            if not (lo[0] <= q[0] <= hi[0] and lo[1] <= q[1] <= hi[1] and lo[2] <= q[2] <= hi[2]):
                continue
            bid = world.get(*q)
            if bid and B.OPAQUE[bid]:
                continue
            if lv - 1 > level.get(q, 0):
                level[q] = lv - 1
                heapq.heappush(heap, (-(lv - 1), q))
    return level


# ------------------------------------------------------------------------------------------------ the checks
def check_static(hive, tag):
    blocks, tiles = hive["blocks"], hive["tiles"]
    lo, hi = -HG.SKIRT, HG.W + HG.SKIRT - 1
    for (x, y, z), (bid, meta) in blocks.items():
        check(lo <= x <= hi and lo <= z <= hi and HG.Y_MIN <= y <= HG.Y_MAX, "block out of bounds", "%s %s" % (tag, (x, y, z)))
        check(isinstance(bid, int) and 0 <= bid < B.NUM_BLOCKS, "block id outside the registry", "%s %s %r" % (tag, (x, y, z), bid))
        check(isinstance(meta, int) and 0 <= meta < 256, "meta outside a byte", "%s %s %r" % (tag, (x, y, z), meta))
        if bid and B.SHAPE[bid] == "stairs":
            check(not (meta & 4), "upside-down stairs", "%s %s" % (tag, (x, y, z)))
        if bid and B.SHAPE[bid] == "door":
            check(meta & B.DOOR_LOCKED, "an unlocked seal-door", "%s %s" % (tag, (x, y, z)))
            upper = bool(meta & 16)
            other = blocks.get((x, y - 1, z) if upper else (x, y + 1, z))
            check(other is not None and other[0] == bid and (other[1] & 3) == (meta & 3) and bool(other[1] & 16) != upper
                  and other[1] & B.DOOR_LOCKED, "a door without its other half", "%s %s" % (tag, (x, y, z)))
    for (x, z), (fill_to, clear_from, top) in hive["columns"].items():
        check(lo <= x <= hi and lo <= z <= hi, "column out of bounds", "%s %s" % (tag, (x, z)))
        check(fill_to - 6 >= HG.Y_MIN and clear_from <= HG.Y_MAX and fill_to < clear_from and 0 < top < B.NUM_BLOCKS,
              "a column's terrain shaping out of range", "%s %s" % (tag, (x, z)))
        r = max(-x, x - (HG.W - 1), -z, z - (HG.D - 1), 0)
        want = (-1, 1, B.HOLLOW_DECK) if r == 0 else (-1 - r // 2, 1 + r // 2, B.bid("coarse_dirt"))
        check((fill_to, clear_from, top) == want, "a column's terrace is not graded as specified", "%s %s" % (tag, (x, z)))
    check(len(hive["columns"]) == (HG.W + 2 * HG.SKIRT) ** 2, "a column without terrain shaping", tag)
    # tiles: only on blocks that take them, and the right kind of tile
    for p, t in tiles.items():
        v = blocks.get(p)
        if not check(v is not None and v[0] != 0, "a tile on an air cell", "%s %s" % (tag, p)):
            continue
        bid = v[0]
        if bid in B.DEVICE_KIND:
            check(t.get("type") == "hdev", "a device anchor without an hdev tile", "%s %s" % (tag, p))
        elif bid == B.DISPLAY_STAND:
            check(t.get("type") == "display", "a display stand without its tile", "%s %s" % (tag, p))
        elif B.CONTAINER[bid]:
            check(t.get("type") == "chest" and t.get("inv") == [None] * B.CONTAINER[bid] and "loot" not in t and t.get("plot") == "hive",
                  "a container without an empty hive chest tile", "%s %s" % (tag, p))
        else:
            fail("a tile on a block that takes none", "%s %s %s" % (tag, p, B.block_name(bid)))
    for p, (bid, _) in blocks.items():
        if bid in B.DEVICE_KIND or bid == B.DISPLAY_STAND or (bid and B.CONTAINER[bid]):
            check(p in tiles, "a device, stand or container without a tile", "%s %s %s" % (tag, p, B.block_name(bid)))
    # devices
    ids = [d["id"] for d in hive["devices"]]
    check(len(ids) == len(set(ids)), "duplicate device ids", tag)
    kinds = collections.Counter(d["kind"] for d in hive["devices"])
    for k in B.HOLLOW_DEVICE:                  # (v1's kinds: the factory's 33 belong to generator 2 alone)
        check((kinds[k] > 0) == (1 in KS.SPECS[k]["gen"]),
              "a v1 device kind the hive never builds, or a factory kind in a v1 hive",
              "%s %s %d" % (tag, k, kinds[k]))
    for d in hive["devices"]:
        a = tuple(d["a"])
        for key in ("id", "kind", "a", "f", "slots", "stand", "room"):
            check(key in d, "a device record without %s" % key, "%s %s" % (tag, d.get("id")))
        check(d["room"] in hive["rooms"], "a device in a room the hive doesn't list", "%s %s %s" % (tag, d["id"], d["room"]))
        if d["kind"] in B.HOLLOW_DEVICE:
            check(blocks.get(a) == (B.HOLLOW_DEVICE[d["kind"]], d["f"]), "a device anchor without its block and facing",
                  "%s %s at %s: %s" % (tag, d["id"], a, blocks.get(a)))
            t = tiles.get(a) or {}
            check(t.get("type") == "hdev" and t.get("kind") == d["kind"] and t.get("dev") == d["id"] and t.get("f") == d["f"]
                  and t.get("occ") == [None] * d["slots"] and t.get("v") == 1 and t.get("pw") == 1.0 and t.get("st") == {}
                  and t.get("cfg") == {}, "an hdev tile that doesn't match its device", "%s %s: %s" % (tag, d["id"], t))
        elif d["kind"] == "stand":
            check(blocks.get(a) == (B.DISPLAY_STAND, 0), "a display stand record without its block", "%s %s" % (tag, d["id"]))
        elif d["kind"] == "pen":
            check(any(p["id"] == d["id"] for p in hive["pens"]), "a pen device without its pen", "%s %s" % (tag, d["id"]))
        else:
            fail("a device of an unknown kind", "%s %s" % (tag, d["kind"]))
    cap = sum(d["slots"] for d in hive["devices"] if d["kind"] in HG.CAPTIVE_KINDS)
    check(cap == hive["capacity"] and cap > 0, "capacity doesn't match the devices", "%s %d != %d" % (tag, hive["capacity"], cap))
    # every anchor in the flat list has a place, a standing cell and a facing
    for a in hive["anchors"]:
        check(all(k in a for k in ("k", "p", "s", "f")), "an anchor without k/p/s/f", "%s %s" % (tag, a))
    check(len(hive["spawn"]) >= 30, "fewer than 30 spawn points", "%s %d" % (tag, len(hive["spawn"])))
    check(len(set(map(tuple, hive["spawn"]))) == len(hive["spawn"]), "a spawn point given twice", tag)
    sx = [p[0] for p in hive["spawn"]]
    sz = [p[2] for p in hive["spawn"]]
    check(max(sx) - min(sx) >= 30 and max(sz) - min(sz) >= 30 and len({p[1] for p in hive["spawn"]}) == 2,
          "spawn points not spread out through the hive", tag)
    # the conveyor
    belts = hive["belts"]
    check(len(belts) >= 10, "no conveyor", tag)
    for i, (x, y, z, f) in enumerate(belts):
        check(blocks.get((x, y, z)) == (B.HOLLOW_BELT, f), "a belt cell without its belt block", "%s %s" % (tag, (x, y, z)))
        check(blocks.get((x, y + 1, z), (1, 0))[0] == 0, "a belt without air over it for the items", "%s %s" % (tag, (x, y, z)))
        dx, dz = B.DIRS[f]
        nxt = [x + dx, y, z + dz]
        if i + 1 < len(belts):
            check(belts[i + 1][:3] == nxt, "belts not in flow order", "%s %s -> %s" % (tag, (x, y, z), belts[i + 1]))
        else:
            check(nxt == hive["gullet"], "the conveyor doesn't end at the gullet", "%s %s" % (tag, nxt))
    g = tuple(hive["gullet"])
    check(blocks.get(g, (0, 0))[0] == B.HOLLOW_GULLET, "no gullet block at the gullet", tag)
    vaults = {tuple(v) for v in hive["vaults"]}
    check(len(vaults) >= 4, "fewer than four vaults", tag)
    check(any((g[0] + dx, g[1], g[2] + dz) in vaults for dx, dz in B.DIRS), "no vault beside the gullet", tag)
    for v in vaults:
        check(blocks.get(v, (0, 0))[0] == B.HOLLOW_VAULT, "a vault record without its block", "%s %s" % (tag, v))
    # the devices' own room: the dynamo's wheel, the hanging cradles and vines, the berths' pods, the veins on their walls
    w = World(hive)
    for d in hive["devices"]:
        x, y, z = d["a"]
        if d["kind"] == "dynamo":
            for xx in range(x - 3, x + 4):
                for zz in range(z - 3, z + 4):
                    for yy in range(-14, -7):
                        if (xx, yy, zz) != (x, y, z):
                            check(w.get(xx, yy, zz) == 0, "something in the Lumen Dynamo's wheel", "%s %s" % (tag, (xx, yy, zz)))
            check(len(d.get("walk", ())) == d["slots"], "a dynamo without a walker cell per slot", "%s %s" % (tag, d["id"]))
        elif d["kind"] in ("cradle", "vine"):
            above = w.get(x, y + 1, z)
            check(above and B.SOLID[above] and B.SHAPE[above] == "cube", "a hanging device with nothing to hang from",
                  "%s %s" % (tag, d["id"]))
            sx, sy, sz = d["stand"]
            check((sx, sz) == (x, z), "a hanging device whose stand isn't under it", "%s %s" % (tag, d["id"]))
            for yy in range(sy, y):
                check(not nav.block_boxes(w, x, yy, z), "something under a hanging device", "%s %s" % (tag, (x, yy, z)))
        elif d["kind"] == "berth":
            dx, dz = B.DIRS[d["f"]]
            check(w.get(x + dx, y, z + dz) == 0, "a berth whose pod has no room for its foot end", "%s %s" % (tag, d["id"]))
            check(not nav.node_ok(w, x + dx, -14, z + dz), "a berth's foot end walkable (people would walk through the pod)",
                  "%s %s" % (tag, d["id"]))
    for (x, y, z), (bid, meta) in blocks.items():
        if bid == B.HOLLOW_VEIN:
            dx, dz = B.DIRS[meta & 3]
            wall = w.get(x - dx, y, z - dz)
            check(wall and B.OPAQUE[wall] and B.SHAPE[wall] == "cube", "a vein not facing away from a wall", "%s %s" % (tag, (x, y, z)))
    # pens
    for p in hive["pens"]:
        d = tuple(p["door"])
        b = blocks.get(d)
        check(b is not None and b[0] == B.HOLLOW_DOOR and b[1] & B.DOOR_LOCKED, "a pen without a locked seal-door", "%s %s" % (tag, p["id"]))
        check(len(p["cells"]) >= 4, "a pen with no room in it", "%s %s" % (tag, p["id"]))
    # display stands: the room the stand needs, and a clean, neutral setting
    for d in hive["devices"]:
        if d["kind"] != "stand":
            continue
        x, y, z = d["a"]
        w = World(hive)
        for yy in range(y + 1, y + 4):
            check(not nav.block_boxes(w, x, yy, z), "a display stand with less than three clear blocks over it", "%s %s" % (tag, d["a"]))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx or dz:
                    for yy in range(y, y + 4):
                        check(not nav.block_boxes(w, x + dx, yy, z + dz), "a block at body height beside a display stand",
                              "%s %s" % (tag, (x + dx, yy, z + dz)))
        cfg = hive["tiles"][(x, y, z)]["cfg"]
        # (v1 is frozen: its stands hold the settings it was frozen with - HG.V1_GALLERY_KEYS - each clean; a setting the
        #  display stand gained later, the Shock interval, is left to the stand's own default)
        check(set(cfg) == set(HG.V1_GALLERY_KEYS) and {k: v for k, v in DC.clean_cfg(cfg)[0].items() if k in cfg} == cfg,
              "a display cfg that isn't clean", "%s %s" % (tag, cfg))
        check(cfg["arm"] <= 0.25 and cfg["leg"] <= 0.1 and cfg["tilt"] == 0 and 0 <= cfg["hip"] <= 10 and cfg["scan"],
              "a display cfg that isn't a neutral, scanned pose", "%s %s" % (tag, cfg))
        check(DC.strain(cfg)[0] < 0.15, "a display cfg that strains the body", "%s %s" % (tag, DC.strain(cfg)))


def check_lining(hive, tag):
    """Below the surface every cell that isn't a full opaque block (air, a stair, a door, a pipe, glass, resin...) has
    all six neighbours spelled out by the blueprint: nothing of it touches the land's own caves."""
    blocks = hive["blocks"]
    n = 0
    for (x, y, z), (bid, _) in blocks.items():
        if y > 0:
            continue
        if bid and B.OPAQUE[bid] and B.SHAPE[bid] == "cube":
            continue
        n += 1
        for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
            if not defined(hive, *q):
                fail("an open cell below the surface next to the land's own", "%s %s (next to %s)" % (tag, (x, y, z), q))
                break
    return n


WALK_IN = ("frame", "cocoon", "organ", "echo", "maw", "rest", "nexus")     # anchors people are walked onto (carpets)


def targets(hive, plates=True):
    """Every cell someone must be able to walk to: (what, cell).  (plates: a display stand's own cell, which nav walks
    onto and walkcheck doesn't model.)"""
    out = []
    for d in hive["devices"]:
        out.append(("%s stand" % d["kind"], tuple(d["stand"])))
        if d["kind"] in WALK_IN or (plates and d["kind"] == "stand"):
            out.append(("%s anchor" % d["kind"], tuple(d["a"])))
        for c in d.get("walk", ()):
            out.append(("dynamo walker", tuple(c)))
    for p in hive["pens"]:
        out.append(("pen door outside", tuple(p["outside"])))
        out.append(("pen inside", tuple(p["inside"])))
    for a in hive["anchors"]:
        if a["k"] in ("vault", "gullet", "gate", "pad", "ramp_top", "ramp_bottom", "patrol", "spawn", "walker"):
            out.append((a["k"], tuple(a["s"])))
    out.append(("pad", tuple(hive["pad"])))
    out.append(("ramp top", tuple(hive["ramp"]["top"])))
    out.append(("ramp bottom", tuple(hive["ramp"]["bottom"])))
    out.append(("gate inside", tuple(hive["gate"]["inside"])))
    out.append(("nexus", tuple(hive["nexus"])))
    for r in hive["rest"]:
        out.append(("rest niche", tuple(r)))
    return out


def on_catwalk_or_stair(world, c):
    below = world.get(c[0], c[1] - 1, c[2])
    return bool(below) and (B.SHAPE[below] == "stairs" or below == B.HOLLOW_GRATE)


def check_walk(hive, tag, full=True):
    world = World(hive)
    start = tuple(hive["gate"]["outside"])
    t0 = time.time()
    edges = {}
    R = nav_reach(world, start, keys=True, edges=edges)
    t_nav = time.time() - t0
    if not check(start in R, "the gate's outside cell isn't a standing cell", "%s %s" % (tag, start)):
        return {}
    back = back_reach(edges, start)
    for what, c in targets(hive):
        if not check(nav.node_ok(world, *c), "%s: not a standing cell (nav)" % what, "%s %s" % (tag, c)):
            continue
        check(c in R, "%s: unreachable from the gate (nav)" % what, "%s %s" % (tag, c))
        check(c in back, "%s: no way back out to the gate (nav)" % what, "%s %s" % (tag, c))
    # nowhere in the compound is a trap: whatever can be walked to can be walked out of
    trapped = [c for c in R if 0 <= c[0] < HG.W and 0 <= c[2] < HG.D and c not in back]
    check(not trapped, "cells with no way back out (nav)", "%s %d, e.g. %s" % (tag, len(trapped), trapped[:4]))
    # nobody on a wall or a roof: in the compound, everything reachable is at floor level, on a stair or on a catwalk
    for c, (s, how) in R.items():
        x, y, z = c
        inside = 0 <= x < HG.W and 0 <= z < HG.D
        check(how != "hop", "a hop up a ledge (something climbable)", "%s %s" % (tag, c))
        if inside:
            check(y in (1, -14) or on_catwalk_or_stair(world, c), "reachable off the floor (a wall or a roof)", "%s %s" % (tag, c))
    # without the key the compound is sealed
    R0 = nav_reach(world, start, keys=False)
    inner = [c for c in R0 if 2 <= c[0] <= HG.W - 3 and 2 <= c[2] <= HG.D - 3]
    check(not inner, "the compound can be entered without the key", "%s %s" % (tag, inner[:3]))
    # every pen shuts its captive in
    for p in hive["pens"]:
        cells = {tuple(c) for c in p["cells"]}
        Rp = nav_reach(world, tuple(p["inside"]), keys=False)
        out = [c for c in Rp if c not in cells]
        check(cells <= set(Rp), "a pen's own cells not all reachable from inside it", "%s %s" % (tag, p["id"]))
        check(not out, "a captive can walk out of a pen with its door locked (nav)", "%s %s: %s" % (tag, p["id"], out[:3]))
        door = tuple(p["door"])
        Rw, st, _ = walkcheck_reach(hive, tuple(p["inside"]), doors_shut=(door, (door[0], door[1] + 1, door[2])))
        outw = [c for c in Rw if c not in cells]
        check(not outw, "a captive can walk out of a pen with its door shut (walkcheck)", "%s %s: %s" % (tag, p["id"], outw[:3]))
        check(start not in Rp and start not in Rw, "a pen reaches the gate", "%s %s" % (tag, p["id"]))
    # the same walk by walkcheck's rules
    t0 = time.time()
    Rw, st, _ = walkcheck_reach(hive, start)
    t_wc = time.time() - t0
    for what, c in targets(hive, plates=False):
        if check(st(*c), "%s: not a standing cell (walkcheck)" % what, "%s %s" % (tag, c)):
            check(c in Rw, "%s: unreachable from the gate (walkcheck)" % what, "%s %s" % (tag, c))
    # and back up again from the deepest places, by walkcheck's rules
    deep = [("ramp bottom", tuple(hive["ramp"]["bottom"])), ("nexus", tuple(hive["nexus"]))]
    for kind in ("berth", "cradle", "stand", "echo", "frame", "pen", "loom"):
        d = next((d for d in hive["devices"] if d["kind"] == kind and d["a"][1] < 0), None)
        if d:
            deep.append((kind + " stand", tuple(d["stand"])))
    for what, c in deep:
        Rb, _, _ = walkcheck_reach(hive, c)
        check(start in Rb, "%s: no way back out to the gate (walkcheck)" % what, "%s %s" % (tag, c))
    near = lambda c: -2 <= c[0] <= HG.W + 1 and -2 <= c[2] <= HG.D + 1      # noqa: E731
    # (a display stand's plate is a floor to nav and a wall to walkcheck, which predates it: not a difference in the hive)
    only_nav = sorted(c for c in R if near(c) and c not in Rw and world.get(*c) != B.DISPLAY_STAND)
    only_wc = sorted(c for c in Rw if near(c) and c not in R and nav.node_ok(world, *c))
    check(not only_nav, "cells nav reaches and walkcheck doesn't", "%s %d, e.g. %s" % (tag, len(only_nav), only_nav[:4]))
    check(not only_wc, "cells walkcheck reaches and nav doesn't", "%s %d, e.g. %s" % (tag, len(only_wc), only_wc[:4]))
    # light
    if full:
        lit = light_map(world, (-8, -22, -8), (67, 12, 67))
        dark = []
        low = 99
        for c in R:
            if not (0 <= c[0] < HG.W and 0 <= c[2] < HG.D):
                continue
            lv = lit.get(c, 0)
            need = 5 if c[1] < 0 else 4
            low = min(low, lv)
            if lv < need:
                dark.append((c, lv))
        check(not dark, "a walked cell left dark", "%s %d, e.g. %s" % (tag, len(dark), dark[:4]))
    return {"cells": len(R), "nav_s": t_nav, "wc_s": t_wc}


def check_pathsearch(hive, tag):
    """A few real PathSearch runs from the gate (with the hive's key) to the deepest places."""
    world = World(hive)
    start = tuple(hive["gate"]["outside"])
    goals = [("nexus", hive["nexus"])]
    for kind in ("berth", "cradle", "stand", "echo", "memory", "frame", "pen", "dynamo", "rest", "loom"):
        d = next((d for d in hive["devices"] if d["kind"] == kind), None)
        if d:
            goals.append((kind, d["stand"]))
    out = []
    for what, g in goals:
        ps = nav.PathSearch(world, start, tuple(g), max_nodes=400000, cost_fn=Keys())
        res = ps.run()
        check(res is not None, "PathSearch finds no way from the gate to the %s" % what, "%s %s" % (tag, g))
        if res is not None:
            check(tuple(res[-1][:3]) == tuple(g), "PathSearch ends short of the %s" % what, "%s %s" % (tag, g))
        out.append((what, ps.expanded, len(res) if res else 0))
    return out


def main():
    t_start = time.time()
    seeds = (1234, 77)
    built = 0
    slow = 0.0
    walked = []
    for doctrine in DOCTRINES:
        for size in HG.SIZES:
            for seed in seeds:
                tag = "%s/%s/%d" % (doctrine, size, seed)
                # (the processor's time of the faster of the two builds: a busy machine is no slowness of the generator's)
                t0 = time.process_time()
                h = HG.build_hive(seed, doctrine, size)
                t1 = time.process_time()
                h2 = HG.build_hive(seed, doctrine, size)
                slow = max(slow, min(t1 - t0, time.process_time() - t1))
                built += 1
                check(h == h2, "not deterministic", tag)
                check(h["doctrine"] == doctrine and h["size"] == size and h["seed"] == seed and h["w"] == 60 and h["d"] == 60
                      and h["skirt"] == 6, "header fields wrong", tag)
                rest = {k: v for k, v in h.items() if k not in ("blocks", "columns", "tiles")}
                try:
                    json.dumps(rest)
                    json.dumps(list(h["tiles"].values()))
                except (TypeError, ValueError) as e:
                    fail("not JSON-friendly", "%s %s" % (tag, e))
                check_static(h, tag)
                if seed == seeds[0]:
                    n_open = check_lining(h, tag)
                    info = check_walk(h, tag, full=(size == "medium" or doctrine == "harvest"))
                    walked.append((tag, info, n_open, len(h["devices"]), h["capacity"]))
    print("ok   %d hives built (slowest %.0f ms), each twice: identical" % (built, slow * 1000))
    check(slow < 0.5, "build_hive too slow", "%.3f s" % slow)
    for tag, info, n_open, nd, cap in walked:
        print("     %-22s %4d devices  capacity %3d  %5d walkable cells (nav %.2f s, walkcheck %.2f s)  %5d open cells lined"
              % (tag, nd, cap, info.get("cells", 0), info.get("nav_s", 0), info.get("wc_s", 0), n_open))
    # the same seed gives the same gallery whatever the doctrine; another seed, very likely another taste
    a = HG.build_hive(5, "harvest", "small")["gallery_cfg"]
    b = HG.build_hive(5, "archive", "large")["gallery_cfg"]
    check(a == b, "a hive's gallery taste depends on its size or doctrine", "")
    tastes = {json.dumps(HG.gallery_cfg(s), sort_keys=True) for s in range(12)}
    check(len(tastes) > 6, "every hive keeps the same gallery", "%d" % len(tastes))
    # real PathSearch runs on one hive of each size
    for size in HG.SIZES:
        h = HG.build_hive(1234, "harvest", size)
        t0 = time.time()
        runs = check_pathsearch(h, "harvest/%s" % size)
        print("     PathSearch harvest/%s from the gate (%.1f s): %s" % (size, time.time() - t0,
              ", ".join("%s %d nodes/%d steps" % r for r in runs)))
    # unknown arguments fall back
    h = HG.build_hive(9, "nonsense", "huge")
    check(h["doctrine"] == "harvest" and h["size"] == "medium", "unknown doctrine/size not defaulted", "")

    print()
    if FAILS:
        for k, n in sorted(FAILS.items()):
            print("FAIL %-70s x%d   e.g. %s" % (k, n, EXAMPLES[k]))
        print("\n%d kinds of failure (%.1f s)" % (len(FAILS), time.time() - t_start))
        return 1
    print("all hive blueprint checks passed (%.1f s)" % (time.time() - t_start))
    return 0


if __name__ == "__main__":
    sys.exit(main())
