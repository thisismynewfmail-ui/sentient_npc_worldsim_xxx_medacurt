"""Generator v2 (sentient/hollow/hive_gen2.py): every size and doctrine built, checked and walked (layout.md 21.2).

    python tests/test_hive_gen2.py            the matrix: 3 sizes x 5 doctrines x 2 seeds of the first plan (~50 s on two
                                              cores), and three of the layout variants, other ones every day
    python tests/test_hive_gen2.py --quick    one doctrine per size (small choir, medium harvest, large transport; ~12 s)
                                              and one layout variant of the day
    python tests/test_hive_gen2.py --variants all   the nightly matrix: every layout variant x 3 sizes x harvest and labor
    python tests/test_hive_gen2.py --jobs=1   in one process (the matrix ~95 s); --jobs=N: N worker processes (default 2)
        --variants 3,7 | none    these variants in every size | none        --sizes small,large    those sizes alone
        --only-variants          without the first plan's matrix            --day N                the sample of day N

Every plan is proved twice over, as the stamp leaves it (stamp.compile_hive2 writes a device's own blocks only for the
devices in the hive's record): "today" - the parts of the live kinds (kindspec.live: v1's 14 and those of the 33 whose
package is done); every other planned placement an empty bay, listed in plan["reserved"] - and "full": every built device's
parts, whether its kind is live or not (the factory as it will be once every kind is).  For each:

  a  determinism: two builds identical (grid, meta, tiles, plan); a build well under 1.5 s on an idle machine, measured
     against a fixed piece of work done beside it (a machine busy with other suites slows both alike)
  b  header gen 2, w 60, d 60, skirt 6, seed, doctrine, size; all but grid/tiles/columns JSON-friendly
  c  extent: every defined cell inside EXTENT_BOX, plan["extent"] the tight box, y in [-39, 20], every room in its deck's
     band, outside the core and skirt nothing defined above -8 (the land covers the halls: siting's contract)
  d  static: ids real, tiles on blocks that take them, every anchor its block and its tile, ids unique, capacity, counts
     equal to the doctrine x size table for every kind, slots, fixtures 0, footprints, slot cells, panel reach (7 m),
     consoles, alcoves, stations, display stands as v1, no device standing on another's part; each new kind on a deck and
     in a hall its KindSpec row names (a growth shell takes any of T.ALCOVE_KINDS)
  e  lining: every open cell below the surface has six defined neighbours (the land's own caves never open into a hall)
  f  the walk (nav's moves and walkcheck's): every stand, walk-in anchor, walker, pen, vault, gullet, dock, gate, pad,
     stair end, post, patrol point, spawn point, growth slot, rest niche, console's stand and the nexus: a standing cell,
     reached from the gate with the key, with a way back; no trapped cell, no hop, both walkers agree
  g  every reached cell below the surface in a named room or on stairs
  h  rails: no edge with a fall of 2 or more unrailed, nobody standing on bars, no duck spot
  i  keys and doors: nothing inside the walls without the key; from deck 3 with the seal-doors locked never the surface,
     with them forced the gate; every pen holds its captive (nav and walkcheck)
  j  light: the browser's flood leaves no walked cell under 5 (4 above ground)
  k  logistics geometry: belts in flow order into their gullets with air over them, a vault beside deck 1's gullet,
     tanks clear of walkers, tube vertices out of every walked cell's headroom, growth alcoves carved and empty
  l  the walk per deck, printed
  m  integration K-1: the Somnarium's rows 2 / 3 / 5 (labour +1), caps 2 / 4 / 6 and no growth slot of its own; a large
     labour hive's sixth row stand reached, with a way back
  n  PD-1 (the coordinator's decision): every plan - every size, every doctrine, both seeds - builds every one of the 33
     new kinds at least once (size and doctrine change the counts, never which kinds exist), and the table says so for
     every size x doctrine

Seed 77 differs from seed 1234 only in dressing (the lining's flesh, the gallery's taste, the spawn shuffle): its grid is
checked to be seed 1234's but for flesh/carapace/bone (so every walk proof holds for it) and its own points walked.

The layout variants (hive2/variants.py: which hall stands where on the lower decks, in which of its forms) are other plans of
the same factory.  Each is proved as the first plan is - a to m, today and full, by two builds of one seed and one of a
seed whose own hive it is - and held against the first plan of its size and doctrine (o):

  o  the same factory: the same rooms, kinds of room and decks, every hall of its size (a quarter turn apart), every
     placement seen from its own front exactly as in the first plan - nothing mirrored, nothing left behind -, the same
     mains, tanks, seal-doors and stations; nobody has much farther to walk; every two decks parted by a solid cell; from
     the column the eye runs down each spoke into its hall; the Long Throat a closed way three wide wherever it winds, its
     vault high enough for the racks of its rails; the Crown entered by its seal-door alone; the land over it as siting
     reckons.  And of the table: the pinned seeds (1234, 77, 7, 3) are the first plan, some other seeds are what they were
     when hives of the game were first founded, every wish in it is a form some hall has, turn.py turns every field of a
     record that holds a place
"""
import collections
import copy
import json
import math
import os
import sys
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import hivewalk as HW                                         # noqa: E402
from sentient.ai import nav                                   # noqa: E402
from sentient.hollow import DOCTRINES                         # noqa: E402
from sentient.hollow import hive_gen2 as G2                   # noqa: E402
from sentient.hollow import kindspec as KS                    # noqa: E402
from sentient.hollow.hive2 import table as T                  # noqa: E402
from sentient.hollow.hive2 import build as HB                 # noqa: E402
from sentient.hollow.hive2 import common as HC                # noqa: E402
from sentient.hollow.hive2 import variants as VR              # noqa: E402
from sentient.hollow.hive2.graph import RoomIndex             # noqa: E402
from sentient.hollow.hive2.grid import UNDEF, AIR             # noqa: E402
from sentient.sim import display_cfg as DC                    # noqa: E402
from sentient.world import blocks as B                        # noqa: E402

FAILS = collections.Counter()
EXAMPLES = {}
SEEDS = (1234, 77)
OLD_COUNTED = ("frame", "cocoon", "loom", "organ", "cradle", "dynamo", "stand", "memory", "echo", "skinvat", "nexus", "maw",
               "vine")
DRESS = {B.HOLLOW_FLESH, B.HOLLOW_CARAPACE, B.HOLLOW_BONE}
FIXTURES = ("tally", "censer", "carillon")
CPU = time.process_time        # budgets in the process's own CPU time: another job on the same cores is no slowness of ours
BUILD_SHARE = 84               # a full build in under 1.5 s on an idle machine (layout.md 21.2 a), as times fixed_work()


def fail(key, what):
    FAILS[key] += 1
    EXAMPLES.setdefault(key, what)


def check(cond, key, what=""):
    if not cond:
        fail(key, what)
    return cond


def configs(plan):
    """(name, world, grid) for "today" and "full"."""
    out = []
    today = G2.overlay(plan)
    full = G2.overlay(plan, present=lambda s: not s["id"].startswith("grow:"), standins=True, tanks=True)
    for name, cells in (("today", today), ("full", full)):
        g = G2.materialize(plan, cells)
        out.append((name, HW.World(g, plan["columns"], plan["y_max"]), g, cells))
    return out


# ---------------------------------------------------------------------------------------------------------- a, b, c
def check_header(plan, tag, seed, doctrine, size):
    check(plan["gen"] == 2 and plan["w"] == 60 and plan["d"] == 60 and plan["skirt"] == 6 and plan["seed"] == seed
          and plan["doctrine"] == doctrine and plan["size"] == size, "header fields wrong", tag)
    rest = {k: v for k, v in plan.items() if k not in ("grid", "tiles", "columns")}
    try:
        json.dumps(rest)
        json.dumps(list(plan["tiles"].values()))
    except (TypeError, ValueError) as e:
        fail("not JSON-friendly", "%s %s" % (tag, e))


def check_extent(plan, tag):
    g = plan["grid"]
    ex = G2.EXTENT_BOX[plan["size"]]
    xs, zs = [], []
    nz, ny = g.nz, g.ny
    for i in range(g.nx):
        for k in range(nz):
            base = (i * nz + k) * ny
            col = g.ids[base:base + ny]
            if col.count(UNDEF) == ny:
                continue
            x, z = i + g.x0, k + g.z0
            xs.append(x)
            zs.append(z)
            if not (-6 <= x <= 65 and -6 <= z <= 65):
                hi = max(j for j in range(ny) if col[j] != UNDEF) + g.y0
                lo_def = [j + g.y0 for j in range(ny) if col[j] != UNDEF and j + g.y0 < 0]
                if lo_def:
                    check(max(lo_def) <= -8, "a defined cell above -8 outside the core and skirt (the land's cover)",
                          "%s %s top %d" % (tag, (x, z), max(lo_def)))
                check(hi < 0, "a defined cell above ground outside the core and skirt", "%s %s" % (tag, (x, z)))
            for j in range(0, HB.Y_MIN2 - g.y0):
                check(col[j] == UNDEF, "a defined cell below -39", "%s %s" % (tag, (x, j + g.y0, z)))
    tight = [min(xs), min(zs), max(xs), max(zs)]
    check(plan["extent"] == tight, "plan extent is not the tight box of its cells", "%s %s %s" % (tag, plan["extent"], tight))
    check(ex[0] <= tight[0] and ex[1] <= tight[1] and tight[2] <= ex[2] and tight[3] <= ex[3], "a cell outside EXTENT_BOX",
          "%s %s %s" % (tag, tight, ex))
    bands = {d["id"]: d["band"] for d in plan["decks"]}
    for name, r in plan["rooms"].items():
        b = r["box"]
        if r["deck"]:
            lo, hi = bands[r["deck"]]
            check(lo - 2 <= b[1] - 1 and b[4] + 1 <= hi + 2 or r["kind"] in ("stair", "shaft"),
                  "a room outside its deck's band", "%s %s %s" % (tag, name, b))
    return tight


# ---------------------------------------------------------------------------------------------------------- d
def _box_cells(b):
    return [(x, y, z) for x in range(b[0], b[3] + 1) for y in range(b[1], b[4] + 1) for z in range(b[2], b[5] + 1)]


def check_static(plan, tag, today_grid, today_cells):
    g = plan["grid"]
    boxes = [r["box"] for r in plan["rooms"].values()]
    nb = B.NUM_BLOCKS
    bad = [v for v in set(g.ids) if v != UNDEF and not (0 <= v < nb)]
    check(not bad, "a block id outside the registry", "%s %s" % (tag, bad[:3]))
    devs = plan["devices"]
    ids = [d["id"] for d in devs] + [al["id"] for al in plan["alcoves"]]
    check(len(ids) == len(set(ids)), "duplicate device or alcove ids", tag)
    built = collections.Counter(d["kind"] for d in devs)
    check(built == collections.Counter(plan["counts"]), "plan counts disagree with its devices", tag)
    size, doc = plan["size"], plan["doctrine"]
    for k in T.NEW_KINDS + OLD_COUNTED:
        check(built[k] == T.count(k, size, doc), "a kind's count differs from the doctrine x size table",
              "%s %s %d != %d" % (tag, k, built[k], T.count(k, size, doc)))
    check(sum(1 for p in plan["pens"] if p.get("surface")) == T.count("pen_up", size, doc) and
          sum(1 for p in plan["pens"] if not p.get("surface")) == T.count("pen_down", size, doc), "pens not as the table", tag)
    check(len(plan["vaults"]) == T.VAULTS[size], "vaults not as the table", tag)
    for k in T.NEW_KINDS:
        n_slots = built[k] + sum(1 for al in plan["alcoves"] if al["spec"] and al["spec"]["kind"] == k)
        check(n_slots <= T.cap(k, size), "more slots of a kind than its cap", "%s %s" % (tag, k))
    # n  PD-1: every one of the 33 new kinds built in this plan, whatever its size and doctrine
    missing = [k for k in T.NEW_KINDS if built[k] < 1]
    check(len(set(T.NEW_KINDS)) == 33 and not missing, "PD-1: a new kind this plan does not build", "%s %s" % (tag, missing))
    keep = set(T.KEEPING)
    cap = sum(int(d["slots"]) for d in devs if d["kind"] in keep)
    check(cap == plan["capacity"] and cap > 0, "capacity doesn't match the devices", "%s %d %d" % (tag, cap, plan["capacity"]))
    parts_of = {}
    for spec in G2.specs_of(plan):
        for p in spec["parts"]:
            c = tuple(p[:3])
            check(c not in parts_of, "two placements share a part's cell", "%s %s %s %s" % (tag, c, spec["id"], parts_of.get(c)))
            parts_of[c] = spec["id"]
    for t in plan["tanks"]:
        for p in t["parts"]:
            check(tuple(p[:3]) not in parts_of, "a tank on a device's part", "%s %s" % (tag, p))
    for d in devs:
        for key in ("id", "kind", "a", "f", "slots", "stand", "room", "deck"):
            check(key in d, "a device record without %s" % key, "%s %s" % (tag, d.get("id")))
        check(d["room"] in plan["rooms"], "a device in a room the plan doesn't list", "%s %s %s" % (tag, d["id"], d["room"]))
        if d["kind"] in ("pen", "stand"):
            continue
        check(d["slots"] == T.slots(d["kind"]) and (d["slots"] == 0) == (d["kind"] in FIXTURES), "a device's slots",
              "%s %s %s" % (tag, d["id"], d["slots"]))
        check(d["parts"][0][:3] == d["a"] and d["parts"][0][3] == "hdev_" + d["kind"] and d["parts"][0][4] == d["f"],
              "a device's first part is not its anchor", "%s %s" % (tag, d["id"]))
        st = tuple(d["stand"])
        check(st not in parts_of, "a device's stand on a part (its own or another's)", "%s %s %s" % (tag, d["id"], st))
        if d["kind"] in T.NEW_KINDS:
            row = KS.SPECS[d["kind"]]
            check(d["deck"] in row["deck"] and d["hall"] in row["hall"],
                  "a placement on a deck or in a hall its row does not name",
                  "%s %s: deck %s, %s (its row: %s, %s)" % (tag, d["id"], d["deck"], d["hall"], row["deck"], row["hall"]))
        a = d["a"]
        bid = B.HOLLOW_DEVICE.get(d["kind"]) if KS.live(d["kind"]) else None        # (a stub has a block, and no hive builds it)
        t = plan["tiles"].get(tuple(a)) or {}
        check(t.get("type") == "hdev" and t.get("kind") == d["kind"] and t.get("dev") == d["id"] and t.get("f") == d["f"]
              and t.get("occ") == [None] * d["slots"] and t.get("v") == 1 and t.get("pw") == 1.0 and t.get("st") == {}
              and t.get("cfg") == {}, "an hdev tile that doesn't match its device", "%s %s %s" % (tag, d["id"], t))
        if bid is not None:
            check((today_grid.get(*a), today_grid.get_meta(*a)) == (bid, d["f"]),
                  "a device of a live kind without its block",
                  "%s %s" % (tag, d["id"]))
        else:
            check(today_grid.get(*a) in (AIR, None) or tuple(a) not in today_cells,
                  "a placement of a kind no hive builds stamped",
                  "%s %s" % (tag, d["id"]))
        fp = d.get("fp")
        if fp:
            check(fp[0] <= fp[3] and fp[1] <= fp[4] and fp[2] <= fp[5], "a footprint not normalised", "%s %s" % (tag, d["id"]))
            out = [c for c in _box_cells(fp) if not any(b[0] - 1 <= c[0] <= b[3] + 1 and b[1] - 1 <= c[1] <= b[4] + 1 and
                                                         b[2] - 1 <= c[2] <= b[5] + 1 for b in boxes)]
            check(not out, "a footprint outside the hive's rooms", "%s %s %s" % (tag, d["id"], out[:2]))
    reserved_ids = {r["id"] for r in plan["reserved"]}

    for d in devs:
        if d["kind"] in ("pen", "stand"):
            continue
        check((d["id"] in reserved_ids) == (not KS.live(d["kind"])), "plan reserved list wrong",
              "%s %s" % (tag, d["id"]))
    for c in plan["consoles"]:
        dev = next((d for d in G2.specs_of(plan) if d["id"] == c["dev"]), None)
        check(dev is not None, "a console of no placement", "%s %s" % (tag, c))
        if dev is not None and c["cell"] != dev["a"]:
            check(any(p[:3] == c["cell"] and p[3] == HB.SOCKET_NAME for p in dev["parts"]), "a console that is no socket of its device",
                  "%s %s" % (tag, c))
    built_tw = {d["id"] for d in devs if d["kind"] == "throatway"}
    check({s["dev"] for s in plan["stations"]} == built_tw, "stations not the built Throatways", tag)
    for al in plan["alcoves"]:
        if al["spec"]:
            check(al["spec"]["id"] == al["id"] and al["id"].startswith("grow:%s:" % al["spec"]["kind"]),
                  "a growth slot's ids", "%s %s" % (tag, al["id"]))
        else:
            check(al["id"].startswith("grow:alcove:") and al["kinds"], "a growth alcove's id or kinds", "%s %s" % (tag, al["id"]))
            for c in al["cells"]:
                check(g.get(*c) == AIR and g.get(c[0], c[1] + 1, c[2]) == AIR, "a growth alcove not carved", "%s %s %s" % (tag, al["id"], c))
    # display stands (v1's room rule) and their cfg
    w = HW.World(today_grid, plan["columns"], plan["y_max"])
    for d in devs:
        if d["kind"] != "stand":
            continue
        x, y, z = d["a"]
        check(today_grid.get(x, y, z) == B.DISPLAY_STAND, "a display stand record without its block", "%s %s" % (tag, d["id"]))
        for yy in range(y + 1, y + 4):
            check(not nav.block_boxes(w, x, yy, z), "a display stand with less than three clear over it", "%s %s" % (tag, d["a"]))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx or dz:
                    for yy in range(y, y + 4):
                        check(not nav.block_boxes(w, x + dx, yy, z + dz), "a block at body height beside a display stand",
                              "%s %s" % (tag, (x + dx, yy, z + dz)))
        cfg = plan["tiles"][(x, y, z)]["cfg"]
        check(DC.clean_cfg(cfg)[0] == cfg and DC.strain(cfg)[0] < 0.15, "a display cfg that isn't clean and neutral", tag)
    # tiles on blocks that take them (in the full view, every built device present)
    for p_, t in plan["tiles"].items():
        ty = t.get("type")
        v = g.get(*p_)
        if ty == "chest":
            check(v is not None and B.CONTAINER[v] and t.get("inv") == [None] * B.CONTAINER[v] and t.get("plot") == "hive",
                  "a container without an empty hive chest tile", "%s %s" % (tag, p_))
        elif ty == "display":
            check(v == B.DISPLAY_STAND, "a display tile off its stand", "%s %s" % (tag, p_))
        elif ty in ("hdev", "hpart"):
            check(parts_of.get(tuple(p_)) == t.get("dev"), "a device tile off its device's parts", "%s %s" % (tag, p_))
        else:
            fail("a tile of an unknown type", "%s %s %s" % (tag, p_, ty))
    # doors: locked, both halves
    for d in plan["doors"]:
        for (x, y, z) in d["cells"]:
            m = g.get_meta(x, y, z)
            check(g.get(x, y, z) == B.HOLLOW_DOOR and m & B.DOOR_LOCKED, "a door that isn't a locked seal-door", "%s %s" % (tag, d["id"]))


# ---------------------------------------------------------------------------------------------------------- e
def check_lining(grid, world, plan, tag, cfg):
    g = grid
    cols = plan["columns"]
    OPAQUE, SHAPE = B.OPAQUE, B.SHAPE
    n = 0
    nz, ny = g.nz, g.ny
    for i in range(g.nx):
        x = g.x0 + i
        for k in range(nz):
            z = g.z0 + k
            base = (i * nz + k) * ny
            for j in range(0, -g.y0):
                v = g.ids[base + j]
                if v == UNDEF or (v and OPAQUE[v] and SHAPE[v] == "cube"):
                    continue
                y = g.y0 + j
                n += 1
                for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                    if g.defined(*q):
                        continue
                    c = cols.get((q[0], q[2]))
                    if c is not None and (c[0] - 6 <= q[1] <= c[0] or c[1] <= q[1]):
                        continue
                    fail("an open cell below the surface next to the land's own (%s)" % cfg, "%s %s -> %s" % (tag, (x, y, z), q))
                    break
    return n


# ---------------------------------------------------------------------------------------------------------- f .. k
def targets(plan, cells, alcove_stands=True):
    """Every cell someone must be able to walk to and from: (what, cell).  A walk-in anchor only where its device is
    present (`cells`: the parts written over the grid)."""
    out = []
    for d in plan["devices"]:
        out.append(("%s stand" % d["kind"], tuple(d["stand"])))
        if d["kind"] in T.WALK_IN2 and (d["kind"] == "pen" or tuple(d["a"]) in cells):
            out.append(("%s anchor" % d["kind"], tuple(d["a"])))
        for c in d.get("walk", ()):
            out.append(("%s walker" % d["kind"], tuple(c)))
    for p in plan["pens"]:
        out.append(("pen outside", tuple(p["outside"])))
        out.append(("pen inside", tuple(p["inside"])))
    for a in plan["anchors"]:
        if a["k"] in ("vault", "gullet", "gate", "pad"):
            out.append((a["k"], tuple(a["s"])))
    for gl in plan["gullets"]:
        out.append(("gullet stand", tuple(gl["s"])))
        out.append(("gullet dock", tuple(gl["dock"])))
    for s in plan["stairs"]:
        out.append(("stair %s top" % s["id"], tuple(s["top"])))
        out.append(("stair %s bottom" % s["id"], tuple(s["bottom"])))
    out.append(("gate inside", tuple(plan["gate"]["inside"])))
    out.append(("pad", tuple(plan["pad"])))
    out.append(("nexus", tuple(plan["nexus"])))
    for r in plan["rest"]:
        out.append(("rest niche", tuple(r)))
    for p in plan["posts"]:
        out.append(("post %s" % p["k"], tuple(p["p"])))
    for dk, pts in enumerate(plan["patrols"]):
        for p in pts:
            out.append(("patrol d%d" % dk, tuple(p)))
    for p in plan["spawn"]:
        out.append(("spawn", tuple(p)))
    for c in plan["consoles"]:
        out.append(("console stand", tuple(c["stand"])))
    if alcove_stands:
        for al in plan["alcoves"]:
            out.append(("growth slot stand", tuple(al["stand"])))
    return out


def deck_of(y):
    return 0 if y >= -3 else 1 if y >= -15 else 2 if y >= -26 else 3


def walk_plan(plan, tag, name, world, grid, cells, full_checks=True):
    g = grid
    allow = HW.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2))
    start = tuple(plan["gate"]["outside"])
    t0 = CPU()
    edges = {}
    R = HW.nav_reach(world, start, allow, keys=True, edges=edges)
    t_nav = CPU() - t0
    if not check(start in R, "the gate's outside isn't a standing cell", tag):
        return {}
    back = HW.back_reach(edges, start)
    t0 = CPU()
    Rw, st = HW.wc_reach(world, start, allow)
    t_wc = CPU() - t0
    for what, c in targets(plan, cells):
        if not check(nav.node_ok(world, *c), "%s: not a standing cell (nav, %s)" % (what, name), "%s %s" % (tag, c)):
            continue
        check(c in R, "%s: unreachable from the gate (nav, %s)" % (what, name), "%s %s" % (tag, c))
        check(c in back, "%s: no way back to the gate (nav, %s)" % (what, name), "%s %s" % (tag, c))
        if world.get(*c) != B.DISPLAY_STAND and st(*c):
            check(c in Rw, "%s: unreachable from the gate (walkcheck, %s)" % (what, name), "%s %s" % (tag, c))
    rix = RoomIndex(plan["rooms"])
    rc, rl = HB.COLUMN[plan["size"]]
    # every slot cell (where a body is held) in its device's footprint, on one of its own seats (a part), or a standing cell
    for d in plan["devices"]:
        fp = d.get("fp")
        seats = {tuple(p[:3]) for p in d.get("parts", ())}
        for c in d.get("sc", ()):
            q = tuple(int(math.floor(v)) for v in c[:3])
            inside = fp and fp[0] <= q[0] <= fp[3] and fp[1] <= q[1] <= fp[4] and fp[2] <= q[2] <= fp[5]
            check(inside or q in seats or nav.node_ok(world, *q),
                  "a slot cell neither in its footprint, a seat nor a standing cell (%s)" % name, "%s %s %s" % (tag, d["id"], q))
    # the panel opens within 7 m of the anchor's centre (devices.open_panel: USE_R + 1): a reached cell that near
    for what, a in [("%s anchor" % d["kind"], d["a"]) for d in plan["devices"] if d["kind"] not in ("pen", "stand")] + \
            [("console", c["cell"]) for c in plan["consoles"]]:
        ac = (a[0] + 0.5, a[1] + 0.5, a[2] + 0.5)
        near = any((a[0] + dx, a[1] + dy, a[2] + dz) in R and
                   math.dist(ac, (a[0] + dx + 0.5, a[1] + dy, a[2] + dz + 0.5)) <= 7.0
                   for dx in range(-7, 8) for dy in range(-7, 8) for dz in range(-7, 8))
        check(near, "%s: no reached cell within the panel's 7 m (%s)" % (what, name), "%s %s" % (tag, a))
    # a present device's footprint (the browser draws into it) holds no walker above its own floor: the walk round a big
    # machine is on the footprint's lowest level (the browser leaves that floor clear), never inside the model's raised
    # parts (a catwalk, a balcony, a tier over it)
    others = {tuple(c) for e in plan["devices"] for c in (e["a"], e["stand"])}     # (devices sharing room by design)
    for d in plan["devices"]:
        fp = d.get("fp")
        if not fp or tuple(d["a"]) not in cells:
            continue
        own = others | {tuple(int(math.floor(v)) for v in c[:3]) for c in d.get("sc", ())}
        wk = [c for c in R if fp[0] <= c[0] <= fp[3] and fp[1] < c[1] <= fp[4] and fp[2] <= c[2] <= fp[5] and c not in own
              and not (rc < math.hypot(c[0] + 0.5 - 30.0, c[2] + 0.5 - 30.0) <= rl)]   # (a model in the core: the landing round it)
        check(not wk, "a walked cell inside a device's footprint, above its floor (%s)" % name,
              "%s %s %d e.g. %s" % (tag, d["id"], len(wk), sorted(wk)[:3]))
    trapped = [c for c in R if c not in back]
    check(not trapped, "cells with no way back to the gate (%s)" % name, "%s %d e.g. %s" % (tag, len(trapped), sorted(trapped)[:3]))
    hops = [c for c, (s, how) in R.items() if how == "hop"]
    check(not hops, "a hop up a ledge (%s)" % name, "%s %d e.g. %s" % (tag, len(hops), sorted(hops)[:3]))
    only_nav = sorted(c for c in R if c not in Rw and world.get(*c) != B.DISPLAY_STAND)
    only_wc = sorted(c for c in Rw if c not in R and nav.node_ok(world, *c))
    check(not only_nav, "cells nav reaches and walkcheck doesn't (%s)" % name, "%s %d e.g. %s" % (tag, len(only_nav), only_nav[:4]))
    check(not only_wc, "cells walkcheck reaches and nav doesn't (%s)" % name, "%s %d e.g. %s" % (tag, len(only_wc), only_wc[:4]))
    # g: named rooms
    for c in R:
        if c[1] >= 1:
            continue
        below = world.get(c[0], c[1] - 1, c[2])
        if below and B.SHAPE[below] == "stairs":
            continue
        r = rix.room_of(c)
        check(r is not None, "a reached cell below ground in no named room (%s)" % name, "%s %s" % (tag, c))
    # h: rails, bars, headroom
    for (x, y, z) in R:
        if y >= 1:
            continue
        hr = nav.node_ok(world, x, y, z)
        check(hr and hr[1] >= nav.STAND_H, "a duck spot (%s)" % name, "%s %s" % (tag, (x, y, z)))
        check(world.get(x, y - 1, z) != B.HOLLOW_BARS, "a reached cell standing on bars (%s)" % name, "%s %s" % (tag, (x, y, z)))
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx_, nz_ = x + dx, z + dz
            f0 = world.get(nx_, y, nz_)
            if f0 and (_collides(f0) or B.SHAPE[f0] == "stairs"):
                continue
            f1 = world.get(nx_, y + 1, nz_)
            if f1 and _collides(f1):
                continue
            if nav.node_ok(world, nx_, y, nz_) or _collides(world.get(nx_, y - 1, nz_)):
                continue
            yl = next((yy for yy in range(y - 1, y - 40, -1) if nav.node_ok(world, nx_, yy, nz_)), None)
            drop = None if yl is None else y - yl
            check(drop is not None and drop <= 1, "an unrailed edge with a fall of 2 or more (%s)" % name,
                  "%s from %s over %s fall %s" % (tag, (x, y, z), (nx_, nz_), drop))
    # i: keys (the gate keeps the keyless out)
    R0 = HW.nav_reach(world, start, allow, keys=False)
    inner = [c for c in R0 if 2 <= c[0] <= 57 and 2 <= c[2] <= 57]
    check(not inner, "the compound can be entered without the key (%s)" % name, "%s %s" % (tag, inner[:3]))
    # k: tubes and tanks
    for t in plan["tubes"]:
        for p in t["pts"]:
            c = (int(math.floor(p[0])), int(math.floor(p[1])), int(math.floor(p[2])))
            hit = [k for k in range(0, 3) if (c[0], c[1] - k, c[2]) in R]
            check(not hit, "a tube's vertex in a walked cell's headroom (%s)" % name, "%s %s %s" % (tag, t["id"], c))
    if name == "full":
        for t in plan["tanks"]:
            b = t["box"]
            w_ = [c for c in R if b[0] <= c[0] <= b[3] and b[1] <= c[1] <= b[4] and b[2] <= c[2] <= b[5]]
            check(not w_, "a walked cell in a tank's box", "%s %s %s" % (tag, t["id"], w_[:2]))
    # j: light
    if full_checks:
        lit = HW.light_map(g, world, (g.x0, g.y0, g.z0), (g.x0 + g.nx - 1, 21, g.z0 + g.nz - 1))
        dark = [(c, lit.get(c, 0)) for c in R if (c[1] < 0 and lit.get(c, 0) < 5) or
                (c[1] >= 0 and 0 <= c[0] < 60 and 0 <= c[2] < 60 and lit.get(c, 0) < 4)]
        check(not dark, "a walked cell left dark (%s)" % name, "%s %d e.g. %s" % (tag, len(dark), sorted(dark)[:3]))
    by = collections.Counter(deck_of(c[1]) for c in R)
    return {"R": R, "back": back, "edges": edges, "nav_s": t_nav, "wc_s": t_wc, "by": by}


def _collides(b):
    return bool(b) and B.SOLID[b] and B.SHAPE[b] not in ("carpet", "layer")


def check_pens(plan, world, grid, tag):
    g = grid
    allow = HW.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2))
    for p in plan["pens"]:
        cells = {tuple(c) for c in p["cells"]}
        Rp = HW.nav_reach(world, tuple(p["inside"]), allow, keys=False)
        out = [c for c in Rp if c not in cells]
        check(cells <= set(Rp), "a pen's own cells not all reachable from inside it", "%s %s" % (tag, p["id"]))
        check(not out, "a captive can walk out of a pen with its door locked (nav)", "%s %s %s" % (tag, p["id"], out[:3]))
        door = tuple(p["door"])
        w2 = HW.World(g, plan["columns"], plan["y_max"], shut=(door, (door[0], door[1] + 1, door[2])))
        Rw, _st = HW.wc_reach(w2, tuple(p["inside"]), allow)
        outw = [c for c in Rw if c not in cells]
        check(not outw, "a captive can walk out of a pen with its door shut (walkcheck)", "%s %s %s" % (tag, p["id"], outw[:3]))


def check_escape(plan, world, grid, tag):
    """From deck 3 without the key: with the seal-doors locked never the surface; with them forced, the gate's inside."""
    g = grid
    allow = HW.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2))
    starts = [tuple(d["stand"]) for d in plan["devices"] if d["kind"] in ("galley", "somnarium", "galvanic", "cocoon")][:2]
    for s in starts:
        R = HW.nav_reach(world, s, allow, keys=False)
        check(R and not any(c[1] >= 1 for c in R), "a keyless walker from deck 3 reaches the surface past locked seal-doors",
              "%s %s" % (tag, s))
    forced = {}
    for d in plan["doors"]:
        if d.get("sap"):
            for (x, y, z) in d["cells"]:
                forced[(x, y, z)] = (AIR, 0)
                forced[(x, y + 1, z)] = (AIR, 0)
    over = dict(world.overlay or {})
    over.update(forced)
    w2 = HW.World(g, plan["columns"], plan["y_max"], overlay=over)
    for s in starts:
        R = HW.nav_reach(w2, s, allow, keys=False)
        check(tuple(plan["gate"]["inside"]) in R, "with the seal-doors forced a walker from deck 3 can't reach the gate",
              "%s %s" % (tag, s))


def check_logistics(plan, tag, grid):
    g = grid
    for ln in plan["belt_lines"]:
        cells = ln["cells"]
        check(len(cells) >= 8, "a short belt line", "%s %s" % (tag, ln["id"]))
        for i, (x, y, z, f) in enumerate(cells):
            check(g.get(x, y, z) == B.HOLLOW_BELT and g.get_meta(x, y, z) == f, "a belt cell without its belt", "%s %s" % (tag, (x, y, z)))
            check(g.get(x, y + 1, z) == AIR, "a belt without air over it", "%s %s" % (tag, (x, y, z)))
            dx, dz = B.DIRS[f]
            nxt = [x + dx, y, z + dz]
            if i + 1 < len(cells):
                check(cells[i + 1][:3] == nxt, "belts not in flow order", "%s %s" % (tag, (x, y, z)))
            else:
                check(nxt == ln["gullet"], "a belt line that doesn't end at its gullet", "%s %s" % (tag, ln["id"]))
        check(g.get(*ln["gullet"]) == B.HOLLOW_GULLET, "no gullet block at a line's gullet", "%s %s" % (tag, ln["id"]))
    check(plan["belts"] == [c for ln in plan["belt_lines"] for c in ln["cells"]], "a['belts'] is not every line's cells", tag)
    g1 = tuple(plan["gullet"])
    check(g.get(*g1) == B.HOLLOW_GULLET, "no gullet block at deck 1's gullet", tag)
    vs = {tuple(v) for v in plan["vaults"]}
    check(any((g1[0] + dx, g1[1], g1[2] + dz) in vs for dx, dz in B.DIRS), "no vault beside deck 1's gullet", tag)
    for v in vs:
        check(g.get(*v) == B.HOLLOW_VAULT, "a vault record without its block", "%s %s" % (tag, v))
    check(len(plan["tanks"]) == 6, "not all six tanks placed", "%s %s" % (tag, [t["kind"] for t in plan["tanks"]]))


def check_compile(plan, tag, rots=(0, 1, 2, 3), slow=1.0):
    """stamp.compile_hive2 at each rotation, applied into fresh chunks: every defined cell of the plan - with the parts of
    the devices in the record (today's kinds) and nothing of the others - lands in the world turned with the hive; the
    budgets of layout.md 17 (compile time, the writes' memory, a chunk's apply time), those of time times `slow` (slowness()).
    Returns the figures."""
    import gc
    import tracemalloc
    from sentient.hollow import stamp as ST
    from sentient.world.chunk import Chunk, H
    present = {d["id"] for d in plan["devices"] if d.get("parts") and KS.live(d["kind"])}
    over = G2.overlay(plan)
    g = plan["grid"]
    figs = []
    for rot in rots:
        hive = {"id": "h9", "x": 1000, "z": 2000, "y": 60, "rot": rot, "devices": {"h9:" + i: {} for i in present}}
        t_c = 1e9
        for _ in range(2):                                    # (the faster of two: a busy machine's hiccup is no budget)
            t0 = CPU()
            writes = ST.compile_hive2(hive, plan)
            t_c = min(t_c, CPU() - t0)
        gc.collect()
        tracemalloc.start()
        writes = ST.compile_hive2(hive, plan)
        mem, _peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        chunks = {}
        worst = (0.0, 0.0, 0)
        for key, e in writes.items():
            dt = t_runs = 1e9
            for _ in range(2):                                # (the faster of two, as above)
                c = Chunk(*key)
                t0 = CPU()
                ST._apply_runs(c, e.runs)
                t_runs = min(t_runs, CPU() - t0)
                c = Chunk(*key)
                t0 = CPU()
                ST.apply(c, e)
                dt = min(dt, CPU() - t0)
            worst = max(worst, (dt, t_runs, sum(len(r[1]) for r in e.runs)))
            chunks[key] = c
        to_world, _r = ST.transform(hive, plan)
        bad = []
        nz, ny = g.nz, g.ny
        for i in range(g.nx):
            for k in range(nz):
                base = (i * nz + k) * ny
                for j in range(ny):
                    v = g.ids[base + j]
                    if v == UNDEF:
                        continue
                    x, y, z = g.x0 + i, g.y0 + j, g.z0 + k
                    bid, m = over.get((x, y, z)) or (v, g.meta[base + j])
                    X, Y, Z = to_world(x, y, z)
                    c = chunks[(X >> 4, Z >> 4)]
                    ix = (((X & 15) << 4) | (Z & 15)) * H + Y
                    if c.ids[ix] != bid or c.meta[ix] != (ST.world_meta(bid, m, rot) & 255 if bid else 0):
                        bad.append((x, y, z))
        check(not bad, "the stamp's cells differ from the plan (rot %d)" % rot, "%s %d e.g. %s" % (tag, len(bad), bad[:3]))
        for d in plan["devices"]:
            if not d.get("parts"):
                continue
            X, Y, Z = to_world(*d["a"])
            t = chunks[(X >> 4, Z >> 4)].tiles.get((((X & 15) << 4) | (Z & 15)) * H + Y)
            if d["id"] in present:
                check(t is not None and t.get("dev") == "h9:" + d["id"] and t.get("f") == (d["f"] + rot) & 3,
                      "a recorded device's tile missing from the stamp", "%s %s rot %d" % (tag, d["id"], rot))
            else:
                check(t is None, "a tile stamped for a device not in the record", "%s %s" % (tag, d["id"]))
        figs.append((rot, t_c, len(writes), sum(len(e.runs) for e in writes.values()), mem, worst))
        check(t_c < 0.35 * slow, "compile_hive2 over its budget (0.35 s)", "%s rot %d %.2f s" % (tag, rot, t_c))
        check(mem < 8e6, "compiled writes over their budget (8 MB)", "%s %.1f MB" % (tag, mem / 1e6))
        check(worst[1] < 0.001 * slow, "a chunk's runs over their budget (1 ms)", "%s %.2f ms" % (tag, worst[1] * 1000))
        check(worst[0] < 0.005 * slow, "applying a chunk's writes over its budget (5 ms)", "%s %.2f ms" % (tag, worst[0] * 1000))
    return figs


class _FakeWorld:
    def __init__(self):
        import threading
        self.chunks = {}
        self.lock = threading.RLock()
        self.payload_cache = {}
        self.prepare = []

    def nav_invalidate_chunk(self, cx, cz):
        pass


class _FakeSession:
    def __init__(self, pos):
        import types
        self.world = _FakeWorld()
        self.chunk_hooks = []
        self.sent = []
        self.app = types.SimpleNamespace(broadcast=self.sent.append)
        self.player = types.SimpleNamespace(pos=list(pos))
        self.weather = None
        self.displays = None


def check_queue(plan, tag):
    """The Stamper's queue (off the critical path): loaded chunks a new hive reaches are stamped nearest the player
    first - the one she stands in at once - a few each step within the budget, every one in the end, each as apply()
    leaves it; the browsers told."""
    from sentient.hollow import stamp as ST
    from sentient.world.chunk import Chunk
    present = {d["id"] for d in plan["devices"] if d.get("parts") and KS.live(d["kind"])}
    hive = {"id": "h9", "x": 1000, "z": 2000, "y": 60, "rot": 1, "devices": {"h9:" + i: {} for i in present}}
    writes = ST.compile_hive2(hive, plan)
    sess = _FakeSession((1010.5, 61.0, 2003.5))
    st = ST.Stamper(sess)
    st.publish("h9", writes)
    for key in writes:
        sess.world.chunks[key] = Chunk(*key)
    here = (1010 >> 4, 2003 >> 4)
    st.queue_loaded(list(writes))
    c0 = sess.world.chunks[here]
    check("hive:h9" in (c0.structures or ()), "the chunk the player stands in not stamped at once", tag)
    steps = 0
    while st.queue and steps < 1000:
        t0 = CPU()
        done = st.step_queue()
        took = CPU() - t0
        steps += 1
        check(done, "a queue step that stamps nothing", tag)
        check(took < ST.QUEUE_BUDGET + 0.02, "a queue step far over its budget", "%s %.1f ms" % (tag, took * 1000))
    check(not st.queue and all("hive:h9" in (sess.world.chunks[k].structures or ()) for k in writes),
          "the queue left chunks unstamped", tag)
    for key, e in list(writes.items())[:8]:
        c = Chunk(*key)
        ST.apply(c, e)
        w = sess.world.chunks[key]
        check(w.ids == c.ids and w.meta == c.meta, "a queued chunk differs from apply()", "%s %s" % (tag, key))
    told = {tuple(k) for m in sess.sent if m.get("t") == "chunks_refresh" for k in m.get("list") or ()}
    check(told == set(writes), "the browsers not told of every stamped chunk", tag)
    return steps, len(writes)


def check_k1(plan, tag, info):
    """Integration K-1: the Somnarium's rows are 2 / 3 / 5 (labour +1 in medium and large), caps 2 / 4 / 6 with no growth
    slot of its own (GROW 0) - a bed for every worker of the sleeping shift; the Night Ward's vault unchanged; a large
    labour hive fills its sixth row, whose stand is walked to and from like any other."""
    size, doc = plan["size"], plan["doctrine"]
    want = {"small": 2, "medium": 3, "large": 5}[size] + (1 if doc == "labor" and size != "small" else 0)
    som = sorted((d for d in plan["devices"] if d["kind"] == "somnarium"), key=lambda d: (d["a"][2], d["a"][0]))
    check(len(som) == want and T.count("somnarium", size, doc) == want, "K-1: the Somnarium's rows",
          "%s %d (table %d) != %d" % (tag, len(som), T.count("somnarium", size, doc), want))
    check(T.cap("somnarium", size) == {"small": 2, "medium": 4, "large": 6}[size] and T.GROW["somnarium"] == 0,
          "K-1: the Somnarium's cap", "%s %d" % (tag, T.cap("somnarium", size)))
    empty = sum(1 for al in plan["alcoves"] if al["spec"] and al["spec"]["kind"] == "somnarium")
    check(empty == T.cap("somnarium", size) - want, "K-1: the Night Ward's unbuilt rows (growth slots)", "%s %d" % (tag, empty))
    if len(som) == 6:
        st = tuple(som[-1]["stand"])
        for name in ("today", "full"):
            R, back = info[name].get("R", {}), info[name].get("back", set())
            check(st in R and st in back, "K-1: the Somnarium's sixth row: its stand unreached (%s)" % name,
                  "%s %s" % (tag, st))


def same_but_dressing(a, b):
    """Two grids alike but for flesh / carapace / bone (the seed's dressing): the same walks, the same light."""
    if a.box != b.box:
        return False, "boxes differ"
    if a.meta != b.meta:
        return False, "meta differs"
    if a.ids == b.ids:
        return True, ""
    for i, (u, v) in enumerate(zip(a.ids, b.ids)):
        if u != v and not (u in DRESS and v in DRESS):
            return False, "cell %d: %s vs %s" % (i, B.block_name(u) if u != UNDEF else "-", B.block_name(v) if v != UNDEF else "-")
    return True, ""


def fixed_work():
    """Processor seconds of a fixed piece of plain work, done just before and after what is measured: a machine busy with
    other suites runs everything in up to twice the processor time, this too.  (17.8 ms or less on an idle machine: the
    same work's mean in a run of tests/test_hollow_registry.py among other suites.)"""
    t0 = CPU()
    rows = [{"k": "k%d" % i, "v": float(i), "st": {"a": i, "b": [i, i + 1]}} for i in range(6000)]
    n = 0
    for r in range(4):
        for i, d in enumerate(rows):
            d["v"] = d.get("v", 0.0) * 0.5 + (d["st"]["a"] * 7 + r) % 11
            n += d["v"] > 5.0
        rows.sort(key=lambda d: d["v"])
        n += len(json.dumps(rows[:1500])) + len(copy.deepcopy(rows[:300]))
    return CPU() - t0


def slowness(work):
    """How much slower than idle this machine runs just now, by the fixed work done beside what is measured (1 to 2.2: a
    machine busy beyond that proves nothing about a budget, and one that is idle allows nothing)."""
    return min(2.2, max(1.0, sum(work) / len(work) / 0.0178))


def run_pair(size, doctrine, quick=False):
    """Every check of one size and doctrine (both seeds).  Returns (fails, examples, row)."""
    FAILS.clear()
    EXAMPLES.clear()
    tag = "%s/%s" % (size, doctrine)
    work = [fixed_work()]
    t0 = CPU()
    p = G2.build_hive2(SEEDS[0], doctrine, size, strict=True)
    tb = CPU() - t0
    work.append(fixed_work())
    t0 = CPU()
    p2 = G2.build_hive2(SEEDS[0], doctrine, size)
    tb = min(tb, CPU() - t0)                                  # (the faster of the two builds)
    work.append(fixed_work())
    share = tb * len(work) / max(1e-6, sum(work))
    same = p["grid"].ids == p2["grid"].ids and p["grid"].meta == p2["grid"].meta and p["tiles"] == p2["tiles"]
    m1 = {k: v for k, v in p.items() if k not in ("grid", "tiles", "columns", "stats")}
    m2 = {k: v for k, v in p2.items() if k not in ("grid", "tiles", "columns", "stats")}
    check(same and json.dumps(m1, sort_keys=True) == json.dumps(m2, sort_keys=True), "not deterministic", tag)
    check(share < BUILD_SHARE, "build_hive2 too slow", "%s %.0f times the fixed work (%.2f s)" % (tag, share, tb))
    check_header(p, tag, SEEDS[0], doctrine, size)
    check_extent(p, tag)
    cf = configs(p)
    name0, w0, g0, cells0 = cf[0]
    check_static(p, tag, g0, cells0)
    check_logistics(p, tag, g0)
    info = {}
    for name, world, grid, cells in cf:
        check_lining(grid, world, p, tag, name)
        info[name] = walk_plan(p, tag, name, world, grid, cells)
        check_pens(p, world, grid, tag)
    check_k1(p, tag, info)
    nf, wf, gf, cf_ = cf[1]
    if doctrine in ("harvest", "transport") or quick:
        check_escape(p, wf, gf, tag)
    # seed 77: the same geometry, other dressing; its own points on seed 1234's walks
    q = G2.build_hive2(SEEDS[1], doctrine, size)
    ok, why = same_but_dressing(p["grid"], q["grid"])
    check(ok, "seed 77's geometry differs from seed 1234's (more than dressing)", "%s %s" % (tag, why))
    check(q["seed"] == SEEDS[1] and len(q["devices"]) == len(p["devices"]), "seed 77's header or devices", tag)
    for name in ("today", "full"):
        R, back = info[name].get("R", {}), info[name].get("back", set())
        for c in q["spawn"]:
            check(tuple(c) in R and tuple(c) in back, "seed 77: a spawn point unreached (%s)" % name, "%s %s" % (tag, c))
    if doctrine == "harvest" or quick:
        figs = check_compile(p, tag, rots=(0, 1, 2, 3) if size == "large" else (0, 1), slow=slowness(work + [fixed_work()]))
        qsteps, qn = check_queue(p, tag)
        print("     %-17s the queue stamped %d loaded chunks in %d steps of %.0f ms" % (tag, qn, qsteps, 3.0))
        g = p["grid"]
        print("     %-17s grid %d x %d x %d = %.1f MB; compile %s" % (tag, g.nx, g.nz, g.ny, (len(g.ids) * 2 + len(g.meta)) / 1e6,
              "; ".join("rot %d %.3fs %d chunks %d runs %.1f MB, worst chunk %.2f ms (its runs %.3f ms, %d cells)"
                        % (r, t, n, nr, m / 1e6, w[0] * 1000, w[1] * 1000, w[2]) for (r, t, n, nr, m, w) in figs)))
    by = info["full"].get("by", {})
    new33 = sum(1 for k in T.NEW_KINDS if p["counts"].get(k, 0) >= 1)
    check(q["counts"] == p["counts"], "PD-1: seed 77's plan builds other counts than seed 1234's", tag)
    row = (tag, tb, share, len(p["devices"]), new33, len(p["alcoves"]), p["capacity"], len(info["today"].get("R", ())),
           len(info["full"].get("R", ())), info["full"].get("nav_s", 0), info["full"].get("wc_s", 0),
           [by.get(k, 0) for k in range(4)], p["stats"]["cells"])
    return dict(FAILS), dict(EXAMPLES), row


# ---------------------------------------------------------------------------------------------------------- o  the layout variants
WALK_MORE = 1.5                                   # (provisional)
SIGHT_MIN = 20
VAR_DOCTRINES = ("harvest", "labor")              # (every variant is proved in both; the first plan in all five doctrines)
# seeds of real hives (hash64(world seed, "hive", "h1"...) % 2e9, one for every entry of the table) and the variants they were
# first founded as.  A hive's record holds its seed alone: a change here turns every hive of every save into another factory
# than the one that stands in its chunks
FOUNDED = {492016612: 1, 749463911: 2, 1957536911: 3, 1718353638: 4, 1832805839: 5, 728846762: 6, 1536500139: 7,
           616878994: 8, 638685062: 9, 1467062821: 10, 1440435153: 11, 1420568908: 12, 656059244: 13, 789535947: 14,
           1244413380: 15}
# ... and what each entry said then: an entry changed is, just so, another factory round every hive that was founded with it (its
# text is free only until a player has saved a hive of this generation; then a new layout needs a new generation)
ENTRIES = ("bb5108d1", "e6805827", "3db0aae7", "13573ca7", "c0a48f18", "fa0b295b", "060cd439", "3df8fec0",
           "4a88a6bc", "139b5d5d", "56957b4f", "4eee9835", "39b03f83", "e93e12c0", "5a2e5e68", "77492a19")
_FIRST = {}                                       # (size, doctrine) -> the first plan's facts (first_facts), kept per process


def _back(dx, dz, f):
    """An offset turned back by a facing: what lies in front of a device comes to lie north."""
    for _ in range(-f & 3):
        dx, dz = -dz, dx
    return dx, dz


def own_shape(d):
    """A placement as it is seen from its own anchor with its front to the north: its parts with their turns, its slots,
    paths, footprint and stand as offsets turned back by the way it faces."""
    from sentient.build.blueprint import rotate_meta
    from sentient.hollow import devices as DV
    a, f = d["a"], int(d["f"])

    def cell(c):
        X, Z = _back(c[0] - a[0], c[2] - a[2], f)
        return [round(X, 2), round(c[1] - a[1], 2), round(Z, 2)]

    def point(c):
        X, Z = _back(c[0] - a[0] - 0.5, c[2] - a[2] - 0.5, f)
        return [round(X, 2), round(c[1] - a[1], 2), round(Z, 2)] + list(c[3:])

    def meta(name, m):
        bid = HB.block_of(name)
        return (int(m) - f) & 3 if bid is None else rotate_meta(bid, int(m), -f & 3)
    out = {k: d[k] for k in ("kind", "slots", "deck", "tier", "wall", "sp", "var", "station") if k in d}
    out["stand"] = cell(d["stand"])
    out["parts"] = sorted([cell(p), p[3], meta(p[3], p[4])] for p in d["parts"])
    if d.get("sc"):
        out["sc"] = [cell(c) + [(int(q) - f) & 3 for q in c[3:4]] for c in d["sc"]]
    if d.get("fp"):
        p0, p1 = cell(d["fp"][:3]), cell(d["fp"][3:])
        out["fp"] = [min(u, v) for u, v in zip(p0, p1)] + [max(u, v) for u, v in zip(p0, p1)]
    for keys, fn in ((DV.SPEC_CELL, cell), (DV.SPEC_CELLS, lambda v: [cell(c) for c in v]), (DV.SPEC_POINT, point),
                     (DV.SPEC_MAP, lambda v: {n: cell(c) for n, c in v.items()})):
        for key in keys:
            if d.get(key) is not None and not isinstance(d[key], str):
                out[key] = fn(d[key])
    return json.dumps(out, sort_keys=True)


def shapes(plan):
    """{placement id: own_shape} of everything placed in a plan: built devices and growth slots of a hall's own."""
    return {d["id"].replace("grow:", ""): own_shape(d) for d in G2.specs_of(plan)}


def steps_from_gate(plan, info):
    """{cell: steps} from the gate's outside over the walk's own moves."""
    fwd = collections.defaultdict(list)
    for to, frm in info["edges"].items():
        for c in frm:
            fwd[c].append(to)
    start = tuple(plan["gate"]["outside"])
    dist = {start: 0}
    dq = collections.deque([start])
    while dq:
        c = dq.popleft()
        for q in fwd[c]:
            if q not in dist:
                dist[q] = dist[c] + 1
                dq.append(q)
    return dist


def hall_steps(plan, info):
    """{hall: the mean steps from the gate to its devices' stands} below the surface."""
    dist = steps_from_gate(plan, info)
    by = collections.defaultdict(list)
    for d in plan["devices"]:
        if d["deck"] and tuple(d["stand"]) in dist:
            by[d["hall"]].append(dist[tuple(d["stand"])])
    return {k: sum(v) / len(v) for k, v in by.items()}


def _opaque(v):
    return v is not None and v != AIR and v != UNDEF and B.OPAQUE[v] and B.SHAPE[v] == "cube"


def sights(plan, grid):
    """{(deck, sector): how many cells one looks out from the landing's edge along a spoke, at eye height, to the first
    solid one} (the better of the spoke's two middle rows; a door is no wall)."""
    rl = HB.COLUMN[plan["size"]][1]
    out = {}
    for deck in (2, 3):
        y = HB.FEET[deck] + 1
        for s, (dx, dz) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            best = 0
            for off in (-1, 0):
                n = 0
                while n < 60:
                    r = int(rl) + 1 + n
                    x = 30 + off if dx == 0 else (30 + r if dx > 0 else 29 - r)
                    z = 30 + off if dz == 0 else (30 + r if dz > 0 else 29 - r)
                    v = grid.get(x, y, z)
                    if v is None or _opaque(v):
                        break
                    n += 1
                best = max(best, n)
            out[(deck, s)] = best
    return out


def throat_width(plan, R, deck):
    """The narrowest the Long Throat is anywhere round: the longest unbroken run of walked floor along each bearing (at
    2 degrees, in quarter cells) about where the way is there, the least of them."""
    y = HB.FEET[deck]
    b = plan["rooms"]["throat_d%d" % deck]["box"]
    least = (99.0, None)
    for bearing in range(0, 360, 2):
        a = math.radians(bearing)
        run = best = 0
        for i in range(int(22 / 0.25), int(34 / 0.25)):
            r = i * 0.25
            c = (int(math.floor(30 + r * math.cos(a))), y, int(math.floor(30 + r * math.sin(a))))
            run = run + 1 if c in R and b[0] <= c[0] <= b[3] and b[2] <= c[2] <= b[5] else 0
            best = max(best, run)
        least = min(least, (best * 0.25, bearing))
    return least


def throat_roof(plan, grid, deck):
    """Bearings at which the Long Throat's vault leaves the racks of its two lanes (transport.md 4: 1.05 m to each side of
    the way's middle, up to 6 m over its floor) no room, its winding quarter followed as the lanes follow it (a vein lies
    flat on its wall and is in nobody's way)."""
    h = types.SimpleNamespace(form=lambda key: VR.TABLE[plan["variant"]].form(key, plan["size"]))
    out = []
    for b in range(720):
        a = math.radians(b / 2.0)
        for i in range(-4, 5):
            r = 28.0 + HC.bend(h, deck, b / 2.0) + i * 1.05 / 4
            x, z = int(math.floor(30 + r * math.cos(a))), int(math.floor(30 + r * math.sin(a)))
            if any(grid.get(x, HB.FEET[deck] + j, z) not in (AIR, B.HOLLOW_VEIN) for j in (3, 4, 5)):
                out.append(b / 2.0)
                break
    return out


def not_parted(plan, grid):
    """Columns in which an open cell of one deck lies over an open cell of the next with no solid cell between them (the
    column's core and landings, the stairs and the shafts apart: they join the decks)."""
    rl = HB.COLUMN[plan["size"]][1]
    skip = set()
    for r in plan["rooms"].values():
        if r["kind"] in ("stair", "shaft"):
            b = r["box"]
            skip |= {(x, z) for x in range(b[0] - 1, b[3] + 2) for z in range(b[2] - 1, b[5] + 2)}
    out = []
    g = grid
    for i in range(g.nx):
        for k in range(g.nz):
            x, z = g.x0 + i, g.z0 + k
            if math.hypot(x + 0.5 - 30, z + 0.5 - 30) <= rl + 1.2 or (x, z) in skip:
                continue
            base = (i * g.nz + k) * g.ny - g.y0
            for upper, lower in ((1, 2), (2, 3)):
                up, dn = HB.FEET[upper], HB.DECKS2[lower - 1]["top"]
                hi = next((y for y in (up, up + 1) if g.ids[base + y] != UNDEF and not _opaque(g.ids[base + y])), None)
                lo = next((y for y in (dn, dn - 1, dn - 2) if g.ids[base + y] != UNDEF and not _opaque(g.ids[base + y])), None)
                if hi is not None and lo is not None and not any(_opaque(g.ids[base + y]) for y in range(lo + 1, hi)):
                    out.append((x, z, upper))
    return out


def room_class(name, r):
    """A room's name without what counts connectors and tells which side of the column they lie on."""
    if r["kind"] == "alcove" and (name.startswith("ring_alcove") or name[:3] in ("d1_", "d2_", "d3_")):
        return None
    if name[:3] in ("d1_", "d2_", "d3_", "s_c", "s_a"):
        return None
    return name


def first_facts(size, doctrine):
    """What the first plan of a size and doctrine is, for its variants to be held against."""
    got = _FIRST.get((size, doctrine))
    if got is None:
        p = G2.build_hive2(SEEDS[0], doctrine, size, variant=0)
        g = G2.materialize(p, G2.overlay(p, present=lambda s: not s["id"].startswith("grow:"), standins=True, tanks=True))
        world = HW.World(g, p["columns"], p["y_max"])
        edges = {}
        HW.nav_reach(world, tuple(p["gate"]["outside"]), HW.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2)),
                     keys=True, edges=edges)
        got = _FIRST[(size, doctrine)] = {
            "shapes": shapes(p), "rooms": p["rooms"], "counts": p["counts"], "steps": hall_steps(p, {"edges": edges}),
            "sights": sights(p, g), "tubes": [(t["id"], t["kind"], t["r"]) for t in p["tubes"]],
            "doors": sorted((d["deck"], d["role"], len(d["cells"])) for d in p["doors"]),
            "tanks": [(t["id"], t["kind"], t["room"]) for t in p["tanks"]],
            "stations": [(s["name"], s["deck"], s["run"]) for s in p["stations"]],
            "belts": [(ln["id"], ln["deck"], len(ln["cells"])) for ln in p["belt_lines"]]}
    return got


def check_variant(plan, v, tag, info, grid):
    """o: a layout variant held against the first plan of its size and doctrine (`info`: its walk, `grid`: every device in)."""
    size, var = plan["size"], VR.TABLE[v]
    first = first_facts(size, plan["doctrine"])
    check(plan["variant"] == v, "a plan that does not say which variant it is", "%s %s" % (tag, plan.get("variant")))
    # the same rooms: names, kinds and decks (a small hive's one gallery may be the other of the two), every hall its size
    north = size == "small" and var.form("gallery", size) == "north"

    def named(rooms):
        return {(room_class(k, r) or "").replace("shelf_n", "shelf_s") if north else room_class(k, r): (r["kind"], r["deck"])
                for k, r in rooms.items() if room_class(k, r)}
    a, b = named(plan["rooms"]), named(first["rooms"])
    check(a == b, "o: rooms, their kinds or decks not the first plan's",
          "%s %s" % (tag, sorted(set(a.items()) ^ set(b.items()))[:6]))
    for k, r in plan["rooms"].items():
        r0 = first["rooms"].get(k)
        if r0 is None or r["kind"] not in ("hall", "quarters", "throat", "mezzanine"):
            continue
        dims = [sorted((q["box"][3] - q["box"][0], q["box"][5] - q["box"][2])) + [q["box"][4] - q["box"][1]] for q in (r, r0)]
        if k == "coil_hall" and var.form("coil", size) == "narrow" and size != "small":
            dims[0] = sorted((dims[0][0] + 5, dims[0][1])) + dims[0][2:]
        check(dims[0][:2] == dims[1][:2] and dims[1][2] - 1 <= dims[0][2] <= dims[1][2],
              "o: a hall not the size it has in the first plan", "%s %s %s, there %s" % (tag, k, dims[0], dims[1]))
        if r["kind"] == "throat":
            check(r["box"] == r0["box"], "o: a Long Throat out of its square", "%s %s %s" % (tag, k, r["box"]))
    # every placement as in the first plan, seen from its own front
    sh, sh0 = shapes(plan), dict(first["shapes"])
    if north:
        # (a small hive's north gallery: the tiers, the grille and the censer the north gallery of a larger one has)
        big = first_facts("medium", plan["doctrine"])["shapes"]
        known = {json.dumps({q: w for q, w in json.loads(x).items() if q != "var"}, sort_keys=True) for k, x in big.items()
                 if k.startswith(("shelfward", "censer"))}
        for k in [q for q in sh if q.startswith(("shelfward", "censer"))]:
            x = json.dumps({q: w for q, w in json.loads(sh[k]).items() if q != "var"}, sort_keys=True)
            check(x in known or sh[k] == sh0.get(k), "o: a placement not what it is in the first plan (the north gallery)",
                  "%s %s %s" % (tag, k, sh[k][:300]))
            sh.pop(k)
        sh0 = {k: x for k, x in sh0.items() if not k.startswith(("shelfward", "censer"))}
    check(set(sh) == set(sh0), "o: placements not the first plan's", "%s %s" % (tag, sorted(set(sh) ^ set(sh0))[:6]))
    for k in sh:
        if k in sh0 and sh[k] != sh0[k]:
            x, y = json.loads(sh[k]), json.loads(sh0[k])
            fail("o: a placement mirrored, bent or parted from what is its own", "%s %s %s" % (
                tag, k, ["%s: %s, there %s" % (q, str(x.get(q))[:160], str(y.get(q))[:160]) for q in sorted(set(x) | set(y))
                         if x.get(q) != y.get(q)][:3]))
    # the same mains, tanks, doors, stations and belts
    for what, got in (("tubes", [(t["id"], t["kind"], t["r"]) for t in plan["tubes"]]),
                      ("doors", sorted((d["deck"], d["role"], len(d["cells"])) for d in plan["doors"])),
                      ("tanks", [(t["id"], t["kind"], t["room"]) for t in plan["tanks"]]),
                      ("stations", [(s["name"], s["deck"], s["run"]) for s in plan["stations"]]),
                      ("belts", [(ln["id"], ln["deck"], len(ln["cells"])) for ln in plan["belt_lines"]])):
        check(got == first[what], "o: the plan's %s not the first plan's" % what,
              "%s %s" % (tag, [q for q in got if q not in first[what]][:3] + [q for q in first[what] if q not in got][:3]))
    # nobody has much farther to walk
    st, st0 = hall_steps(plan, info), dict(first["steps"])
    if north:
        st0["shelf_n"] = st0.get("shelf_s", 0)
    far = {k: (round(q), round(st0.get(k, 0))) for k, q in st.items() if q > st0.get(k, 0) * WALK_MORE + 6}
    check(not far, "o: a hall much farther from the gate than in the first plan", "%s %s" % (tag, far))
    # the decks parted, the sightlines, the Long Throat, the Crown's door
    np_ = not_parted(plan, grid)
    check(not np_, "o: two decks not parted by a solid cell", "%s %d e.g. %s" % (tag, len(np_), np_[:3]))
    se = sights(plan, grid)
    for (deck, s), n in se.items():
        group = (VR.GROUPS2 if deck == 2 else VR.GROUPS3)[(var.d2 if deck == 2 else var.d3)[s]]
        home = (VR.HOME2 if deck == 2 else VR.HOME3).index(next(c for c, q in (VR.GROUPS2 if deck == 2 else VR.GROUPS3).items()
                                                                if q == group))
        check(n >= min(first["sights"][(deck, home)], SIGHT_MIN), "o: a spoke that does not look into its hall",
              "%s deck %d %s: %d cells, the first plan's %d" % (tag, deck, group, n, first["sights"][(deck, home)]))
    widths = []
    for deck in (2, 3):
        w_, at = throat_width(plan, info["R"], deck)
        widths.append(w_)
        check(w_ >= 3.0, "o: a Long Throat narrower than three", "%s deck %d %.2f at %s degrees" % (tag, deck, w_, at))
        low = throat_roof(plan, grid, deck)
        check(not low, "o: a Long Throat too low for its racks", "%s deck %d at %s degrees" % (tag, deck, low[:8]))
    check(plan["half"] <= G2.half_of(size), "o: a plan wider than siting reckons its size", "%s %s" % (tag, plan["half"]))
    return {"sights": se, "widths": widths, "steps": {k: (q, st0.get(k, 0)) for k, q in st.items()}}


def check_crown(plan, world, grid, tag):
    """o: without the key nobody comes from the Long Throat to the Cantor's dais: its seal-door is the only way in."""
    g = grid
    allow = HW.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2))
    p = tuple(plan["patrols"][2][0])
    R = HW.nav_reach(world, p, allow, keys=False)
    nexus = next(d for d in plan["devices"] if d["kind"] == "nexus")
    check(R and tuple(nexus["stand"]) not in R, "o: a way into the Crown past its seal-door", "%s from %s" % (tag, p))


def entry_mark(v):
    """What an entry of the table says, as eight digits."""
    return "%08x" % (VR.hash64(v.d2, v.d3, json.dumps(v.forms, sort_keys=True)) & 0xffffffff)


def check_table():
    """o: the table of variants itself, and what a record of a hive's seed means for good."""
    from sentient.hollow import devices as DV
    from sentient.hollow.hive2 import turn as TU
    check(set(TU.CELL_KEYS) == set(DV.SPEC_CELL) - {"station"} and set(TU.CELLS_KEYS) == set(DV.SPEC_CELLS) and
          set(TU.POINT_KEYS) == set(DV.SPEC_POINT) and set(TU.MAP_KEYS) == set(DV.SPEC_MAP),
          "o: turn.py does not turn the fields of a record that hold places", "")
    check(VR.TABLE[0].plain and not any(v.plain for v in VR.TABLE[1:]), "o: variant 0 is not the first plan, or another is", "")
    seen = set()
    for i, v in enumerate(VR.TABLE):
        check(sorted(v.d2) == sorted(VR.HOME2) and sorted(v.d3) == sorted(VR.HOME3), "o: an arrangement not of the four halls",
              str(i))
        key = (v.d2, v.d3, json.dumps(v.forms, sort_keys=True))
        check(key not in seen, "o: two variants alike", str(i))
        seen.add(key)
        for k, w in v.forms.items():
            if k == "meander":
                ok = set(w) <= {2, 3} and all(b in (VR.NE, VR.NW, VR.SW) for b in w.values())
            elif k == "quads":
                ok = set(w) <= set(VR._Q) and all(q in VR._Q[r].values() for r, q in w.items())
            else:
                ok = w in VR.FORMS.get(k, ())
            check(ok, "o: a wish no hall has a form for", "%d %s=%s" % (i, k, w))
    for s in VR.PINNED:
        check(G2.variant_of(s) == 0, "o: a pinned seed that is not the first plan", str(s))
    check({1234, 77, 7, 3} <= set(VR.PINNED), "o: the suites' own seeds not pinned to the first plan", str(VR.PINNED))
    got = {s: G2.variant_of(s) for s in FOUNDED}
    check(FOUNDED and got == FOUNDED, "o: a seed that has become another factory (saved hives are rebuilt from their seeds)",
          str([(s, FOUNDED[s], got[s]) for s in FOUNDED if got[s] != FOUNDED[s]][:4]))
    marks = tuple(entry_mark(v) for v in VR.TABLE)
    check(marks == ENTRIES, "o: an entry of the table that says something else than when hives were founded with it",
          str([(i, m) for i, m in enumerate(marks) if ENTRIES[i:i + 1] != (m,)][:4]))
    n = collections.Counter(G2.variant_of(s) for s in range(10000, 10000 + 400 * (len(VR.TABLE) - 1)))
    check(0 not in n, "o: a hive a player can find that is the first plan", str(n[0]))
    check(len(n) == len(VR.TABLE) - 1 and min(n.values()) > 300 and max(n.values()) < 500, "o: the variants not dealt evenly", str(n))


def run_variant(v, size, doctrine):
    """Every proof of a layout variant in one size and doctrine: (fails, examples, row)."""
    FAILS.clear()
    EXAMPLES.clear()
    tag = "%d %s/%s" % (v, size, doctrine)
    t_all = CPU()
    work = [fixed_work()]
    t0 = CPU()
    p = G2.build_hive2(SEEDS[0], doctrine, size, strict=True, variant=v)
    tb = CPU() - t0
    work.append(fixed_work())
    t0 = CPU()
    p2 = G2.build_hive2(SEEDS[0], doctrine, size, variant=v)
    tb = min(tb, CPU() - t0)
    work.append(fixed_work())
    share = tb * len(work) / max(1e-6, sum(work))
    same = p["grid"].ids == p2["grid"].ids and p["grid"].meta == p2["grid"].meta and p["tiles"] == p2["tiles"]
    m1, m2 = ({k: x for k, x in q.items() if k not in ("grid", "tiles", "columns", "stats")} for q in (p, p2))
    check(same and json.dumps(m1, sort_keys=True) == json.dumps(m2, sort_keys=True), "not deterministic", tag)
    check(share < BUILD_SHARE, "build_hive2 too slow", "%s %.0f times the fixed work (%.2f s)" % (tag, share, tb))
    check_header(p, tag, SEEDS[0], doctrine, size)
    check_extent(p, tag)
    cf = configs(p)
    check_static(p, tag, cf[0][2], cf[0][3])
    check_logistics(p, tag, cf[0][2])
    info = {}
    for name, world, grid, cells in cf:
        check_lining(grid, world, p, tag, name)
        info[name] = walk_plan(p, tag, name, world, grid, cells)
        check_pens(p, world, grid, tag)
    check_k1(p, tag, info)
    _nf, wf, gf, _cf = cf[1]
    check_escape(p, wf, gf, tag)
    check_crown(p, wf, gf, tag)
    held = check_variant(p, v, tag, info["full"], gf) if info["full"].get("R") else {}
    check_compile(p, tag, rots=((v + T.SIZES.index(size)) & 3,), slow=slowness([fixed_work(), fixed_work()]))
    # a hive of its own that is this variant (its record holds the seed alone): the same geometry in another dressing
    own = next(s for s in range(1, 100000) if G2.variant_of(s) == v and s not in VR.PINNED)
    q = G2.build_hive2(own, doctrine, size)
    ok, why = same_but_dressing(p["grid"], q["grid"])
    check(q["variant"] == v and ok, "a hive whose seed is a variant's is not that variant (but for its dressing)",
          "%s seed %d %s" % (tag, own, why))
    for name in ("today", "full"):
        R, back = info[name].get("R", {}), info[name].get("back", set())
        for c in q["spawn"]:
            check(tuple(c) in R and tuple(c) in back, "a spawn point unreached (%s)" % name, "%s seed %d %s" % (tag, own, c))
    row = ("%s variant %2d %s/%s %-14s build %.2fs (%.0f)  %3d devices  walked today %5d full %5d  a spoke shows %2d cells or more  "
           "the Long Throat %.1f or wider  a hall at most %.2f as far as in the first plan  (%.1f s)" % (
               "BAD " if FAILS else "ok  ", v, VR.TABLE[v].d2, VR.TABLE[v].d3, "%s/%s" % (size, doctrine), tb, share, len(p["devices"]),
               len(info["today"].get("R", ())), len(info["full"].get("R", ())), min(held.get("sights", {0: 0}).values()),
               min(held.get("widths", [0])), max([a_ / max(1.0, b_) for a_, b_ in held.get("steps", {0: (0, 1)}).values()]),
               CPU() - t_all))
    return dict(FAILS), dict(EXAMPLES), row


def _run(args):
    return run_variant(*args[1:]) if args[0] == "variant" else run_pair(*args)


def option(name, default=None):
    """An option's value: --name=value or --name value."""
    for i, a in enumerate(sys.argv[1:], 1):
        if a.startswith("--%s=" % name):
            return a.split("=", 1)[1]
        if a == "--" + name and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


def of_the_day(day, sizes, quick=False):
    """The layout variants a run without --variants proves: one of all the (variant, size, doctrine)s in a quick run, one of
    every size in the matrix.  Another day takes others, and in so many days as there are plans every one had its turn (the
    nightly matrix, --variants all, proves them all at once)."""
    nv = len(VR.TABLE) - 1
    if nv < 1:
        return []
    if quick:
        plans = [(v, s, d) for d in VAR_DOCTRINES for s in sizes for v in range(1, nv + 1)]
        return [plans[day * 37 % len(plans)]]
    plans = [(v, d) for d in VAR_DOCTRINES for v in range(1, nv + 1)]
    return [(v, s, d) for i, s in enumerate(sizes) for (v, d) in [plans[(day * 7 + i * 11) % len(plans)]]]


def main():
    quick = "--quick" in sys.argv
    jobs = max(1, int(option("jobs", 2)))
    t_start = time.time()
    sizes = [s for s in T.SIZES if s in (option("sizes") or ",".join(T.SIZES)).split(",")]
    pairs = [(s, d) for s in sizes for d in DOCTRINES]
    if quick:
        pairs = [q for q in (("small", "choir"), ("medium", "harvest"), ("large", "transport")) if q[0] in sizes]
    if "--only-variants" in sys.argv:
        pairs = []
    asked, day = option("variants"), int(option("day", time.time() // 86400))
    if asked in (None, ""):
        layouts = of_the_day(day, sizes, quick)
        print("the layout variants of day %d: %s" % (day, ", ".join("%d %s/%s" % q for q in layouts) or "none"))
    else:
        vs = range(1, len(VR.TABLE)) if asked == "all" else [] if asked == "none" else [int(v) for v in asked.split(",") if int(v)]
        layouts = [(v, s, d) for s in sizes for d in VAR_DOCTRINES for v in vs]
    check_table()
    table = dict(FAILS), dict(EXAMPLES)
    args = [(s, d, quick) for (s, d) in pairs] + [("variant",) + q for q in layouts]

    def run_all():
        """Each plan's result as soon as it is there, its row out at once: the matrix of the variants runs for long."""
        if jobs > 1 and len(args) > 1:
            import multiprocessing
            with multiprocessing.get_context("fork").Pool(jobs) as pool:
                for got in pool.imap(_run, args, chunksize=1):
                    yield got
                    sys.stdout.flush()
        else:
            for a in args:
                yield _run(a)
                sys.stdout.flush()
    got = run_all()
    results = (r for _p, r in zip(pairs, got))                 # (the first plan's come first; the rest are its variants')
    fails, examples = collections.Counter(table[0]), dict(table[1])
    for f, ex, row in results:
        fails.update(f)
        for k, v in ex.items():
            examples.setdefault(k, v)
        print("ok   %-17s build %.2fs (%.0f fixed works)  %3d devices (%d of the 33 new kinds)  %2d growth slots  "
              "capacity %3d  walked today "
              "%5d full %5d (nav %.2fs, walkcheck %.2fs)  per deck %s  %d cells" % row)
    for f, ex, row in got:                      # the layout variants
        fails.update(f)
        for k, v in ex.items():
            examples.setdefault(k, v)
        print("\n".join([row] + ["       %s: %s" % (k, ex.get(k)) for k in sorted(f)]))
    FAILS.clear()
    EXAMPLES.clear()
    FAILS.update(fails)
    EXAMPLES.update(examples)
    # n  PD-1 in the table itself: every size x doctrine builds every one of the 33 new kinds at least once
    gaps = [(sz, d, k) for sz in T.SIZES for d in DOCTRINES for k in T.NEW_KINDS if T.count(k, sz, d) < 1]
    check(len(T.NEW_KINDS) == 33 and not gaps, "PD-1: the table leaves a new kind out of a size and doctrine", str(gaps[:4]))
    if not gaps:
        print("ok   PD-1: the table builds every one of the 33 new kinds in every size x doctrine (%d x %d); the plans above "
              "each built all 33" % (len(T.SIZES), len(DOCTRINES)))
    if not table[0]:
        print("ok   the table of %d layout variants; seeds %s are the first plan, %d more what they were founded as" % (
            len(VR.TABLE), ", ".join(map(str, VR.PINNED)), len(FOUNDED)))
    # unknown arguments fall back; blocks=False is the same meta without the grid
    h = G2.build_hive2(9, "nonsense", "huge", blocks=False)
    check(h["doctrine"] == "harvest" and h["size"] == "medium" and h["grid"] is None, "unknown doctrine/size not defaulted", "")
    h2 = G2.build_hive2(9, "harvest", "medium")
    m1 = {k: v for k, v in h.items() if k not in ("grid", "tiles", "columns", "stats")}
    m2 = {k: v for k, v in h2.items() if k not in ("grid", "tiles", "columns", "stats")}
    check(json.dumps(m1, sort_keys=True) == json.dumps(m2, sort_keys=True), "blocks=False meta differs", "")
    print()
    if FAILS:
        for k, n in sorted(FAILS.items()):
            print("FAIL %-78s x%d   e.g. %s" % (k, n, EXAMPLES[k]))
        print("\n%d kinds of failure (%.1f s)" % (len(FAILS), time.time() - t_start))
        return 1
    print("all v2 blueprint checks passed (%d plans of the first plan, %d of its variants, %.1f s)" % (
        len(pairs) * 2, len(layouts), time.time() - t_start))
    return 0


if __name__ == "__main__":
    sys.exit(main())
