"""Generator v2: the Hollow's three-deck factory (docs/factory-design/design/layout.md; the parts in sentient/hollow/hive2/).

    build_hive2(seed, doctrine="harvest", size="medium", grown=(), blocks=True) -> plan     (pure: the same arguments, the
                                                                                         same plan)
    build_meta_and_cover(seed, doctrine, size) -> {"meta", "cover", "extent", "half"}     (for siting, in a worker)
    variant_of(seed) -> the layout variant a hive of this seed is (variants.py; `variant=` of the two builds overrides it)
    overlay(plan, present, standins=False) -> {cell: (bid, meta)}                         (devices' parts)

v1 (hive_gen.py) is frozen: a hive record without "gen" (or gen 1) keeps v1's plan; new hives are gen 2.  A v2 plan keeps
v1's local frame (the core x, z 0..59, the gate north, the surface deck y 0, skirt 6) and adds three decks below - floors
at -15 / -26 / -37 (feet -14 / -25 / -36), nothing below -39 - joined by the Vital Column (an open core with a landing
ring on every deck) and two stair towers, the surface joined to deck 1 by the Maw's ramp (turned) and the Masks' Stair.

The blueprint is dense (`grid`: hive2.grid.Grid) and holds the structure only; a device's own blocks (its anchor, sockets,
foot bars, panes, roots) are its spec's `parts`, written over the grid by the stamp for the devices in the hive's record
alone (stamp.compile_hive2).  Every placement of the layout's tables is in the plan: built ones in `devices`, unbuilt slots
of a hall's cap in `alcoves` (growth slots), so a placement of a kind no hive builds yet - `reserved`: its registry row is
not live (kindspec.live) - or a growth slot is an empty, lined, walkable bay.  The heavy parts (grid, tiles, columns) are
dropped once compiled.
"""
import collections
import math
import time

from ..world import blocks as B
from . import DOCTRINES
from . import hive_gen as V1
from . import kindspec as KS
from .hive2 import table as T
from .hive2 import build as HB
from .hive2 import deck1, deck2, deck3, spots, people, graph, tubes, walk, ways, yard
from .hive2.grid import UNDEF, AIR
from .hive2.variants import variant_of

SIZES = T.SIZES
KIND_SHAPE = T.KIND_SHAPE
DECKS2 = HB.DECKS2
Y_MIN2, Y_MAX2 = HB.Y_MIN2, HB.Y_MAX2
# every defined cell of a plan lies in this box (x0, z0, x1, z1) - its extent (measured) with a margin of one.  (A small
# hive's reaches z -19 since it builds all 33 new kinds - the Wrights' Studio and its Mind's-Eye Lathe on deck 3: PD-1.)
EXTENT_BOX = {"small": (-20, -20, 79, 74), "medium": (-29, -22, 88, 82), "large": (-34, -22, 88, 82)}
GATE = {"doors": [[x, 1, 1] for x in V1.GATE_X], "outside": [29, 1, -1], "inside": [29, 1, 3]}


def half_of(size):
    """The largest offset of a size's extent box from the core's centre (30, 30): what siting spaces hives by before the
    plan is built (layout.md 18.1; the plan's own "half" is at most this)."""
    x0, z0, x1, z1 = EXTENT_BOX.get(size, EXTENT_BOX["medium"])
    return max(30 - x0, x1 + 1 - 30, 30 - z0, z1 + 1 - 30)


# ------------------------------------------------------------------------------------------------------- devices' parts
def part_block(name, standins=False):
    """A part's block id, or None when the registry does not have it (standins: a stand-in of the same shape - walk
    proofs of the whole factory only, never stamped)."""
    bid = HB.block_of(name)
    if bid is None and standins:
        if name.startswith("hdev_"):
            bid = HB.block_of(HB.STANDIN[T.KIND_SHAPE.get(name[5:], "cube")])
        elif name in HB.STANDIN:
            bid = HB.block_of(HB.STANDIN[name])
    return bid


def specs_of(plan):
    """Every placement of a plan: its built devices and its growth slots' specs."""
    out = [d for d in plan.get("devices") or () if d.get("parts")]
    out += [al["spec"] for al in plan.get("alcoves") or () if al.get("spec")]
    return out


def overlay(plan, present=None, standins=False, tanks=False):
    """{(x, y, z): (bid, meta)}: the parts of the placements `present` accepts (a function of the spec; default: every built
    device of a live kind; standins: of every kind) - and, with tanks, the tanks' plinths."""
    out = {}
    for spec in specs_of(plan):
        if present is None:
            if spec["id"].startswith("grow:"):
                continue
            if not KS.live(spec["kind"]) and not standins:
                continue
        elif not present(spec):
            continue
        for (x, y, z, name, meta) in spec["parts"]:
            bid = part_block(name, standins)
            if bid is not None:
                out[(x, y, z)] = (bid, meta & 255)
    if tanks:
        for t in plan.get("tanks") or ():
            for (x, y, z, name, meta) in t["parts"]:
                bid = part_block(name, standins)
                if bid is not None:
                    out[(x, y, z)] = (bid, meta & 255)
    return out


def device_tile(spec):
    """The anchor's tile, v1's exact shape."""
    return {"type": "hdev", "kind": spec["kind"], "dev": spec["id"], "v": 1, "f": spec["f"], "occ": [None] * spec["slots"],
            "pw": 1.0, "st": {}, "cfg": {}}


def materialize(plan, cells):
    """A copy of the plan's grid with `cells` ({cell: (bid, meta)}) written over it."""
    g = plan["grid"].copy()
    for (x, y, z), (bid, meta) in cells.items():
        g.set(x, y, z, bid, meta)
    return g


# ------------------------------------------------------------------------------------------------------- the build
def grown_spec(al, kind):
    """The device a dedicated growth shell takes when `kind` grows there (layout.md 13.3): one slot of the kind at the
    shell's anchor - its only part -, facing as the shell faces, standing at its stand.  (_grow builds it at a rebuild from
    the seed and manager.grow_device when the growth completes: one spec, the same either way.)"""
    return {"id": al["id"], "kind": kind, "deck": al["deck"], "a": list(al["a"]), "f": al["f"], "slots": T.slots(kind),
            "stand": list(al["stand"]), "room": al["hall"], "hall": al["hall"], "fp": list(al["fp"]),
            "parts": [list(al["a"]) + ["hdev_" + kind, al["f"]]]}


def _grow(h, grown):
    """Devices grown in growth slots since the hive was founded (hive["grown"]): a slot's own spec becomes a device; a
    dedicated shell takes a one-slot device of the grown kind at its anchor.  A slot named twice grows once."""
    if not grown:
        return
    by = {al["id"]: al for al in h.alcoves}
    for g_ in grown:
        al = by.pop((g_ or {}).get("slot"), None)
        if al is None:
            continue
        if al["spec"] is not None:
            spec = al["spec"]
        else:
            kind = g_.get("kind")
            if kind not in al["kinds"]:
                continue
            spec = grown_spec(al, kind)
            h.dcell[tuple(al["a"])] = al["id"]
            h.specs.append(spec)
        h.alcoves.remove(al)
        spec["grown"] = True
        h.devices.append(spec)


def _assemble(h, R, blocks, t0):
    g = h.g
    for d in h.devices:
        if d["kind"] == "pen":
            d["deck"] = 0 if d.get("surface") else 1
            d["hall"] = d["room"]
    for p in h.pens:
        p["deck"] = 0 if p.get("surface") else 1
    # tiles: the structure's (chests, display stands) and the built devices' anchors and sockets
    tiles = dict(h.tiles)
    for d in h.devices:
        if not d.get("parts"):
            continue
        tiles[tuple(d["a"])] = device_tile(d)
        for (x, y, z, name, _m) in d["parts"][1:]:
            if name == HB.SOCKET_NAME:
                tiles[(x, y, z)] = {"type": "hpart", "dev": d["id"]}
    doors = [{"id": "gate", "deck": 0, "cells": [[x, 1, 1] for x in V1.GATE_X], "f": B.N, "sap": False, "role": "gate"}]
    doors += [{"id": p["id"], "deck": p["deck"], "cells": [list(p["door"])], "f": next(d["f"] for d in h.devices if d["id"] == p["id"]),
               "sap": False, "role": "pen"} for p in h.pens]           # (cells: each door's lower half; its upper half over it)
    doors += h.doors
    # the extent: every defined cell
    xs, zs = [], []
    nz, ny = g.nz, g.ny
    ids = g.ids
    for i in range(g.nx):
        for k in range(nz):
            base = (i * nz + k) * ny
            if ids[base:base + ny].count(UNDEF) != ny:
                xs.append(i + g.x0)
                zs.append(k + g.z0)
    extent = [min(xs), min(zs), max(xs), max(zs)]
    counts = collections.Counter(d["kind"] for d in h.devices)
    keep = set(T.KEEPING)
    capacity = sum(int(d["slots"]) for d in h.devices if d["kind"] in keep)
    anchors = []
    for d in h.devices:
        a = {"k": d["kind"], "p": d["a"], "s": d["stand"], "f": d["f"], "id": d["id"], "slots": d["slots"], "room": d["room"],
             "deck": d.get("deck", 1)}
        if "walk" in d:
            a["walk"] = d["walk"]
        anchors.append(a)
        if d["kind"] == "dynamo":
            for c in d["walk"]:
                anchors.append({"k": "walker", "p": c, "s": c, "f": d["f"], "dev": d["id"], "deck": d["deck"]})
    anchors += h.anchors
    anchors.append({"k": "ramp_top", "p": list(h.ramp_ends["top"]), "s": list(h.ramp_ends["top"]), "f": B.N, "deck": 0})
    anchors.append({"k": "ramp_bottom", "p": list(h.ramp_ends["bottom"]), "s": list(h.ramp_ends["bottom"]), "f": B.E, "deck": 1})
    anchors += [{"k": "patrol", "p": list(p), "s": list(p), "f": B.N, "deck": 0} for p in h.patrols[0]]
    for dk, pts in enumerate(h.spawn_by_deck):
        anchors += [{"k": "spawn", "p": p, "s": p, "f": B.N, "deck": dk} for p in pts]
    reserved = [{"id": d["id"], "kind": d["kind"], "deck": d["deck"], "hall": d.get("hall"), "a": d["a"], "stand": d["stand"],
                 "fp": d.get("fp")} for d in h.devices if d.get("parts") and not KS.live(d["kind"])]
    rest = [d["a"] for dk in (0, 1, 2, 3) for d in h.devices if d["kind"] == "rest" and d["deck"] == dk]   # (surface first)
    radius = max(math.hypot(c[0] + 0.5 - HB.AX[0], c[2] + 0.5 - HB.AX[1]) for c in R if c[1] < 0)
    plan = {
        "gen": 2, "w": V1.W, "d": V1.D, "skirt": V1.SKIRT, "seed": h.seed, "doctrine": h.doctrine, "size": h.size,
        "variant": h.variant,
        "box": list(g.box), "grid": g if blocks else None, "columns": h.columns(), "tiles": tiles, "y_max": Y_MAX2,
        "extent": extent, "half": max(30 - extent[0], extent[2] + 1 - 30, 30 - extent[1], extent[3] + 1 - 30),
        "radius": round(radius + 4.0, 1),
        "decks": [dict(d) for d in DECKS2], "rooms": h.rooms, "segments": h.segments, "portals": h.portals, "links": h.links,
        "seg_extra": h.seg_extra,
        "doors": doors, "devices": h.devices, "pens": h.pens, "belts": [c for ln in h.belt_lines for c in ln["cells"]],
        "belt_lines": h.belt_lines, "gullet": h.gullet, "gullets": h.gullets, "vaults": h.vaults, "tanks": h.tanks,
        "tubes": h.tubes, "ways": h.ways, "alcoves": h.alcoves, "reserved": reserved, "stations": h.stations, "counts": dict(counts),
        "consoles": h.consoles, "pad": [28, 1, 12], "gate": {k: [list(c) for c in v] if k == "doors" else list(v)
                                                             for k, v in GATE.items()},
        "ramp": {"top": list(h.ramp_ends["top"]), "bottom": list(h.ramp_ends["bottom"])},
        "nexus": next(d["a"] for d in h.devices if d["kind"] == "nexus"),
        "skinvat": next(d["a"] for d in h.devices if d["kind"] == "skinvat"), "rest": rest,
        "rest_by_deck": [[d["a"] for d in h.devices if d["kind"] == "rest" and d["deck"] == dk] for dk in (0, 1, 2, 3)],
        "column": {"axis": list(HB.AX), "core_r": h.rcore, "landing_r": h.rland, "box": h.rooms["column_core"]["box"],
                   "landings": ["landing_d1", "landing_d2", "landing_d3"]},
        "spawn": [p for pts in h.spawn_by_deck for p in pts], "spawn_by_deck": h.spawn_by_deck, "patrol": h.patrols[0],
        "patrols": h.patrols, "posts": h.posts, "zones": h.zones, "capacity": capacity, "gallery_cfg": h.cfg,
        "anchors": anchors, "stairs": h.stairs,
        "stats": {"cells": g.count_defined(), "open": ids.count(AIR), "reach": len(R), "build_s": round(time.time() - t0, 3)},
    }
    return plan


def build(seed, doctrine="harvest", size="medium", grown=(), strict=False, variant=None):
    """The builder after every pass (tests look at it; build_hive2 returns its plan)."""
    h = HB.Hive2(int(seed), doctrine, size, strict=strict, variant=variant_of(seed) if variant is None else variant)
    h.surface_floor()                       # v1
    h.ramp2()                               # the surface's ways down, before any hall (their linings first)
    h.masks_stair()
    h.lock_shaft()
    h.column()                              # the core, the landing rings, rails and grates
    deck1.build(h)                          # each deck: its rooms, structures and devices, then its rails step
    deck2.build(h)
    deck3.build(h)
    yard.build(h)                           # the Marshalling Yard behind the South-East Tower (transport.md 5)
    h.surface()                             # v1's compound (+ the v2 changes)
    spots.place(h)                          # the kinds spread through the factory, the seal-doors, alcoves, tanks
    _grow(h, grown)
    h.seal()                                # the six-face guarantee
    h.lights()
    world = walk.World(h.g, h.columns(), Y_MAX2)
    edges = {}
    R = walk.nav_reach(world, tuple(GATE["outside"]), walk.in_box((h.g.x0 + 1, h.g.x0 + h.g.nx - 2, h.g.z0 + 1,
                                                                  h.g.z0 + h.g.nz - 2)), keys=True, edges=edges)
    h.light_cover(R)                        # (the walk stands: a node in a floor or a wall changes no move)
    rix = graph.build(h, world, R, edges)
    h.spawn_by_deck = people.spawn(h, R, rix)
    h.patrols = people.patrols(h)
    h.posts = people.posts(h, R, rix)
    h.zones = graph.zones(h, R)
    tubes.place(h)
    h.reach = R
    ways.place(h)                           # the Ways: rails, belts, ropes (transport.md); they change no block
    g = h.g
    deep = [(g.x0 + i, g.z0 + k) for i in range(g.nx) for k in range(g.nz)
            if any(g.ids[(i * g.nz + k) * g.ny + j] != UNDEF for j in range(0, Y_MIN2 - g.y0))]
    if deep:
        raise AssertionError("cells below local %d at %s" % (Y_MIN2, deep[:4]))
    h.edges = edges
    h.world = world
    return h


def build_hive2(seed, doctrine="harvest", size="medium", grown=(), blocks=True, strict=False, variant=None):
    """One v2 hive's plan in local coordinates (layout.md 15).  Deterministic: seeded by `seed` alone (the layout variant -
    which hall stands where, in which form -, the lining's flesh, the gallery's taste, the spawn points); the doctrine and
    size choose the halls and how many devices fill them.  grown: hive["grown"] (devices grown in growth slots since).
    blocks=False: the meta alone (no grid).  variant: tests and tools ask for one by its number (a hive never does: its
    record holds the seed alone, and every rebuild must give the plan it was founded with)."""
    if doctrine not in DOCTRINES:
        doctrine = "harvest"
    if size not in SIZES:
        size = "medium"
    t0 = time.time()
    h = build(seed, doctrine, size, grown=grown, strict=strict, variant=variant)
    return _assemble(h, h.reach, blocks, t0)


def cover_map(plan):
    """For every grid column outside the core and skirt that holds a defined cell below the surface: the highest such
    cell's local y (siting checks three natural blocks over it, layout.md 18.4)."""
    g = plan["grid"]
    out = {}
    ny = g.ny
    top = min(ny, -g.y0)                    # indices of local y < 0
    for i in range(g.nx):
        x = g.x0 + i
        for k in range(g.nz):
            z = g.z0 + k
            if -6 <= x <= 65 and -6 <= z <= 65:
                continue
            base = (i * g.nz + k) * ny
            col = g.ids[base:base + top]
            for j in range(top - 1, -1, -1):
                if col[j] != UNDEF:
                    out[(x, z)] = g.y0 + j
                    break
    return out


def build_meta_and_cover(seed, doctrine="harvest", size="medium", grown=(), variant=None):
    """What siting needs (pure, picklable: for a worker): the plan's meta (no grid), the cover map, the extent and the
    largest offset of the extent from the core's centre."""
    plan = build_hive2(seed, doctrine, size, grown=grown, variant=variant)
    cover = cover_map(plan)
    plan["grid"] = None
    return {"meta": plan, "cover": cover, "extent": plan["extent"], "half": plan["half"]}
