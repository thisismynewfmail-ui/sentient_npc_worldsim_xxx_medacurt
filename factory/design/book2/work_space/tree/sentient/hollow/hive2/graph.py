"""The plan's portal graph (layout.md 19.1): rooms -> segments, portals between segments, room links, zones, sightlines.

Segments: every room's walked cells, split so no segment is long - a room longer than 24 along its long axis into
ceil(L / 24) equal pieces, the Long Throat rings into 16 arcs of 22.5 degrees, the landings into 8 arcs, cells standing
more than one above the room's floor into one segment per level (catwalks, balconies, the mezzanine), each connected run
of stair cells (a flight) its own segment ("flight<n>"), every door its own segment ("door@<door id>": the gate's, the
pens', the seal-doors' - so a walker without the key meets the door on the graph and not only in the search), the surface
into four quadrants; a connector cell outside every room joins the segment the walk reaches it from; the parts of a
piece a door or a wall cuts apart are segments of their own ("<segment>~<n>").  Portals: every move
of the build's walk (nav's own moves) between two segments; the portal's cell is the median of those boundary cells on
the second segment's side (never a device's part).

The rule a cell's segment follows (`seg_rule`: the smallest room holding it, then its piece, arc or level) is what the
router applies at run time (route.py); the cells the walk put elsewhere - flights, doors, connectors - are kept in
`seg_extra` ({segment: [cells]}) so the lookup is exact on every walked cell without a table of them all.
"""
import collections
import math

from ...world import blocks as B
from .. import hive_gen as V1
from .build import AX

SEG_MAX = 24
DOOR_SEG = "door@"                # a door's own segment: "door@gate", "door@pen:1", "door@door:3"
SEES = (("bell_well", "shelf_n"), ("bell_well", "shelf_s"), ("shelf_n", "shelf_s"), ("sanguine", "sanguine_catwalk"),
        ("paddock", "hub"), ("loom_hall", "atelier_hands"), ("courtyard", "paddock"), ("courtyard", "light_shaft"),
        ("yard", "yard_gallery"))


class RoomIndex:
    """room_of(cell): the smallest room whose box holds the cell (feet from the box's floor - 1 to its top), through an
    8 x 8 spatial hash of the boxes."""

    def __init__(self, rooms):
        self.rooms = rooms
        vol = {k: (b[3] - b[0] + 1) * (b[4] - b[1] + 1) * (b[5] - b[2] + 1) for k, r in rooms.items() for b in [r["box"]]}
        self.order = sorted(rooms, key=lambda k: (vol[k], k))
        self.buckets = collections.defaultdict(list)
        for k in self.order:
            b = rooms[k]["box"]
            for bx in range(b[0] >> 3, (b[3] >> 3) + 1):
                for bz in range(b[2] >> 3, (b[5] >> 3) + 1):
                    self.buckets[(bx, bz)].append(k)

    def room_of(self, c):
        x, y, z = c
        for k in self.buckets.get((x >> 3, z >> 3), ()):
            b = self.rooms[k]["box"]
            if b[0] <= x <= b[3] and b[1] - 1 <= y <= b[4] and b[2] <= z <= b[5]:
                return k
        return None


def is_flight(s):
    """A stair flight's segment ("flight<n>": not a room whose name happens to start so, as the Flight Works)."""
    return bool(s) and s.startswith("flight") and s[6:].isdigit()


def is_door(s):
    return bool(s) and s.startswith(DOOR_SEG)


def seg_rule(rix, rooms, c):
    """(room, segment) of a cell by the rule alone (the smallest room's piece, arc or level; above the surface outside
    every room the courtyard's or the outside's quadrant); (None, None) for a cell below it outside every room."""
    r = rix.room_of(c)
    if r is None:
        if c[1] < 1:
            return None, None
        r = "courtyard" if (2 <= c[0] <= 57 and 2 <= c[2] <= 57) else "outside"
    return r, _seg(rooms, r, c)


def door_cells(h):
    """{cell: door id} for every door a walker can meet: the gate's (both halves of its two cells), the pens', the
    seal-doors' (their lower halves: the feet go through them)."""
    out = {}
    for x in V1.GATE_X:
        out[(x, 1, 1)] = "gate"
    for p in h.pens:
        if p.get("door"):
            out[tuple(p["door"])] = p["id"]
    for d in h.doors:
        for c in d["cells"]:
            out[tuple(c)] = d["id"]
    return out


def _on_stairs(world, c):
    b = world.get(c[0], c[1] - 1, c[2])
    return bool(b) and B.SHAPE[b] == "stairs"


def build(h, world, R, edges):
    """Segments, portals, links and per-room floors/segs into h (h.segments, h.portals, h.links), from the build's walk
    R (cell -> (surface, how)) and its moves `edges` ({to: [from, ...]})."""
    rix = RoomIndex(h.rooms)
    rooms = h.rooms
    rm = {}
    room_cell = {}
    rule = {}
    for c in R:
        r, sg = seg_rule(rix, rooms, c)
        room_cell[c] = r
        rm[c] = rule[c] = sg
    adj = collections.defaultdict(list)
    for b_, srcs in edges.items():
        for a_ in srcs:
            adj[a_].append(b_)
            adj[b_].append(a_)
    # flights: connected stair cells over the walk's own moves
    fl = 0
    seen = set()
    for c in sorted(R):
        if c in seen or not _on_stairs(world, c):
            continue
        fl += 1
        comp = [c]
        seen.add(c)
        dq = collections.deque([c])
        while dq:
            q = dq.popleft()
            for n_ in adj[q]:
                if n_ not in seen and _on_stairs(world, n_):
                    seen.add(n_)
                    comp.append(n_)
                    dq.append(n_)
        for q in comp:
            rm[q] = "flight%d" % fl
    # doors: each its own segment
    dmap = door_cells(h)
    for c, did in dmap.items():
        if c in rm:
            rm[c] = DOOR_SEG + did
    # connector cells join the segment the walk reaches them from (never a door's or a flight's)
    dq = collections.deque(sorted(c for c in R if rm[c] is not None and not is_door(rm[c]) and not is_flight(rm[c])))
    while dq:
        c = dq.popleft()
        for q in adj[c]:
            if q in rm and rm[q] is None:
                rm[q] = rm[c]
                room_cell[q] = room_cell.get(c)
                dq.append(q)
    # a door (or a wall) between two parts of one piece of a room cuts it: each part its own segment ("<segment>~<n>",
    # the largest keeps the name) - a walk between them leaves the segment, so the graph must not join them inside it
    by_seg = collections.defaultdict(list)
    for c in sorted(R):
        sg = rm[c]
        if sg is not None and not is_door(sg) and not is_flight(sg):
            by_seg[sg].append(c)
    for sg in sorted(by_seg):
        cells = by_seg[sg]
        cellset = set(cells)
        comps = []
        seen_c = set()
        for c in cells:
            if c in seen_c:
                continue
            comp = [c]
            seen_c.add(c)
            dq = collections.deque([c])
            while dq:
                q = dq.popleft()
                for n_ in adj[q]:
                    if n_ in cellset and n_ not in seen_c:
                        seen_c.add(n_)
                        comp.append(n_)
                        dq.append(n_)
            comps.append(comp)
        if len(comps) > 1:
            comps.sort(key=lambda cs: (-len(cs), min(cs)))
            for k, comp in enumerate(comps[1:], 1):
                for q in comp:
                    rm[q] = "%s~%d" % (sg, k)
    # the cells the rule alone would not find (flights, doors, connectors, cut parts): kept for the run-time lookup
    extra = collections.defaultdict(list)
    for c in sorted(R):
        if rm[c] is not None and rm[c] != rule[c]:
            extra[rm[c]].append(list(c))
    # segments: their rooms, decks, cells and boxes
    segs = {}
    for c, s in rm.items():
        if s is None:
            continue
        e = segs.get(s)
        if e is None:
            r = room_cell.get(c)
            e = segs[s] = {"room": r, "deck": _deck_of(c[1]), "n": 0, "box": [c[0], c[1], c[2], c[0], c[1], c[2]]}
        e["n"] += 1
        b = e["box"]
        b[0], b[1], b[2] = min(b[0], c[0]), min(b[1], c[1]), min(b[2], c[2])
        b[3], b[4], b[5] = max(b[3], c[0]), max(b[4], c[1]), max(b[5], c[2])
    # portals: the walk's moves between two segments
    cells_of = collections.defaultdict(set)
    for b_, srcs in edges.items():
        sb = rm.get(b_)
        for a_ in srcs:
            sa = rm.get(a_)
            if sa and sb and sa != sb:
                cells_of[(sa, sb)].add(b_)
    portals = []
    links = {}
    for (sa, sb) in sorted(cells_of):
        cells = sorted(cells_of[(sa, sb)])
        free = [c for c in cells if c not in h.dcell] or cells
        pc = free[len(free) // 2]
        door = sb[len(DOOR_SEG):] if is_door(sb) else (sa[len(DOOR_SEG):] if is_door(sa) else None)
        kind = "door" if door else ("stair" if is_flight(sa) or is_flight(sb) else "open")
        steps = 0
        if kind == "stair":
            fs = sa if is_flight(sa) else sb
            steps = segs[fs]["box"][4] - segs[fs]["box"][1]
        portals.append({"id": "p%d" % (len(portals) + 1), "kind": kind, "a": sa, "b": sb, "ra": segs[sa]["room"],
                        "rb": segs[sb]["room"], "cell": list(pc), "cells": [list(c) for c in cells], "door": door,
                        "steps": steps, "len": float(len(cells))})
        ra, rb = segs[sa]["room"], segs[sb]["room"]
        if ra and rb and ra != rb and kind != "stair":
            key = tuple(sorted((ra, rb)))
            if key not in links:
                links[key] = [key[0], key[1], list(pc)]
    # capsule portals: station to station (not walked; the Throatway's trips)
    st = [s for s in h.stations]
    seg_at = {}
    for s in st:
        c = tuple(s["stand"])
        seg_at[s["dev"]] = rm.get(c)
    for a in st:
        for b in st:
            if a is b or not seg_at.get(a["dev"]) or not seg_at.get(b["dev"]):
                continue
            portals.append({"id": "p%d" % (len(portals) + 1), "kind": "capsule", "a": seg_at[a["dev"]], "b": seg_at[b["dev"]],
                            "ra": None, "rb": None, "cell": list(b["stand"]), "cells": [list(b["stand"])], "door": None,
                            "steps": 0, "len": round(math.dist(a["dock"], b["dock"]), 2), "from": a["dev"], "to": b["dev"]})
    # rooms: their walked feet levels and segment boxes
    floors = collections.defaultdict(set)
    for c, r in room_cell.items():
        if r in rooms:
            floors[r].add(c[1])
    for name, r in rooms.items():
        r["floors"] = sorted(floors.get(name, ()))
        r["segs"] = sorted([e["box"][0], e["box"][2], e["box"][3], e["box"][5]] for s, e in segs.items() if e["room"] == name)
        r["sees"] = []
    landings = [k for k in rooms if rooms[k]["kind"] == "landing" and k.startswith("landing_")]
    pairs = list(SEES) + [(a, b) for a in landings for b in landings + ["column_core"] if a != b]
    for a, b in pairs:
        if a in rooms and b in rooms:
            if b not in rooms[a]["sees"]:
                rooms[a]["sees"].append(b)
            if a not in rooms[b]["sees"]:
                rooms[b]["sees"].append(a)
    for r in rooms.values():
        r["sees"].sort()
    h.segments = {s: segs[s] for s in sorted(segs)}
    h.portals = portals
    h.links = [links[k] for k in sorted(links)]
    h.seg_of = rm
    h.seg_extra = {k: extra[k] for k in sorted(extra)}
    return rix


def _deck_of(y):
    """The deck a feet level is on (0 the surface): as H.deck_of (layout.md 20.1)."""
    if y >= -3:
        return 0
    if y >= -15:
        return 1
    if y >= -26:
        return 2
    return 3


def _seg(rooms, r, c):
    x, y, z = c
    if r in ("courtyard", "outside"):
        return "%s#%d%d" % (r, int(x >= 30), int(z >= 30))
    if r.startswith("throat_") or r.startswith("landing_"):
        n = 16 if r.startswith("throat_") else 8
        a = math.atan2(z + 0.5 - AX[1], x + 0.5 - AX[0])
        return "%s#a%d" % (r, int(((a + math.pi) / (2 * math.pi)) * n) % n)
    b = rooms[r]["box"]
    lx, lz = b[3] - b[0] + 1, b[5] - b[2] + 1
    piece = 0
    L = max(lx, lz)
    if L > SEG_MAX:
        n = -(-L // SEG_MAX)
        off = (x - b[0]) if lx >= lz else (z - b[2])
        piece = off * n // L
    lev = "" if y <= b[1] + 1 else "^%d" % y
    return "%s#%d%s" % (r, piece, lev)


def zones(h, R):
    """The surface zone (the core's box) and each deck's: the AABB of its walked cells, its band (layout.md 20.1)."""
    out = [{"deck": 0, "box": [0, 0, 59, 59], "y": [-3, 20]}]
    for dk in (1, 2, 3):
        cs = [c for c in R if _deck_of(c[1]) == dk]
        if not cs:
            continue
        band = {1: [-15, -3], 2: [-26, -15], 3: [-38, -26]}[dk]
        out.append({"deck": dk, "box": [min(c[0] for c in cs), min(c[2] for c in cs), max(c[0] for c in cs),
                                        max(c[2] for c in cs)], "y": band})
    return out

