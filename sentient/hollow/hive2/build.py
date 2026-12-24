"""Hive2: generator v2's builder over the dense grid (layout.md 2, 3, 7, 8.1, 9, 11, 14).

The builder subclasses v1's frozen _Hive (hive_gen.py) so the surface compound is v1's own code writing through the dense
adapters; everything below the surface is new.  Order matters as in v1: a carve turns its interior to AIR and never lines
a defined cell, so every volume is carved before the structures and devices inside it, rails after the carves that would
erase them, light after the blocks, spawn points after `reserved` is complete.

Devices are an overlay (the coordination rule of the factory's waves): a placement's own blocks - its anchor, its sockets,
its foot bars, a pane or a root - are listed in its spec's `parts` and kept out of the grid, which holds only the
structure.  The stamp writes a placement's parts only for the devices in the hive's record (stamp.compile_hive2), so a
placement of a kind the game cannot build yet, or a growth slot, is an empty, lined, walkable bay, and a hive's stamp
never changes when a later wave adds a kind.  `dcell` maps every part's cell to its placement: no structure, rail or lamp
is ever written there after the placement.
"""
import collections
import math

from ...world import blocks as B
from .. import CREW
from .. import hive_gen as V1
from . import table as T
from .grid import Grid, BView, OpenView, UNDEF, AIR, DIRS4, disc_cells
from .turn import Turned
from . import variants as VR

CARAPACE, BONE, FLESH, RESIN = B.HOLLOW_CARAPACE, B.HOLLOW_BONE, B.HOLLOW_FLESH, B.HOLLOW_RESIN
DECK, GRATE, GLASS, LAMP, VEIN, CONDUIT = B.HOLLOW_DECK, B.HOLLOW_GRATE, B.HOLLOW_GLASS, B.HOLLOW_LAMP, B.HOLLOW_VEIN, B.HOLLOW_CONDUIT
BARS, SEAL, SPINES, STAIRS, PAD = B.HOLLOW_BARS, B.HOLLOW_DOOR, B.HOLLOW_SPINES, B.HOLLOW_STAIRS, B.HOLLOW_PAD
BELT, GULLET, VAULT = B.HOLLOW_BELT, B.HOLLOW_GULLET, B.HOLLOW_VAULT
NORTH, EAST, SOUTH, WEST = B.N, B.E, B.S, B.W
PIPE_Y, PIPE_X, PIPE_Z = 0, 1, 2              # a pipe's meta: its axis

AX = (30.0, 30.0)                             # the Vital Column's axis: the core's centre, the fixed point of rotate_xz
DECKS2 = (
    {"id": 1, "name": "The Fold", "floor": -15, "feet": -14, "top": -4, "band": [-15, -3]},
    {"id": 2, "name": "The Sanguine Works", "floor": -26, "feet": -25, "top": -16, "band": [-26, -15]},
    {"id": 3, "name": "The Engine Deck", "floor": -37, "feet": -36, "top": -27, "band": [-38, -26]},
)
FEET = {0: 1, 1: -14, 2: -25, 3: -36}         # deck 0 is the surface
TAG = {0: "s", 1: "d1", 2: "d2", 3: "d3"}
Y_MIN2, Y_MAX2 = -39, 20                      # deepest cell -39: world >= 12 at the lowest sited floor (51)
COLUMN = {"small": (3.1, 6.1), "medium": (4.75, 7.75), "large": (4.75, 7.75)}   # the core's radius, the landing's
# the grid's static box per size (x0, x1, z0, z1, y0, y1): every defined cell's extent with a margin
GRID_BOX = {"small": (-23, 82, -21, 77, -40, 20), "medium": (-32, 91, -25, 85, -40, 20),
            "large": (-37, 91, -25, 85, -40, 20)}
SOCKET_NAME = "hollow_socket"                 # the structural seat/plinth block of the factory's kinds (K1)
# stand-ins for blocks the registry does not have yet (walk proofs of the full factory only, never stamped)
STANDIN = {"carpet": "hdev_frame", "stool": "hdev_loom", "chair": "hdev_memory", "cube": "hdev_dynamo", "chain": "hdev_cradle",
           SOCKET_NAME: "hdev_loom"}


def face_to(dx, dz):
    """The facing nearest the direction (dx, dz) (ties go to the x axis)."""
    if abs(dx) >= abs(dz):
        return EAST if dx > 0 else WEST
    return SOUTH if dz > 0 else NORTH


def block_of(name):
    """A block id by name, or None (a kind's block a later wave adds)."""
    d = B.BY_NAME.get(name)
    return d["id"] if d is not None else None


class Hive2(V1._Hive):
    """One v2 hive being built (local coordinates, as v1: the core x, z 0..59, the gate north, the surface deck y 0)."""

    def __init__(self, seed, doctrine, size, strict=False, variant=0):
        V1._Hive.__init__(self, seed, doctrine, size)
        self.variant = int(variant)
        self.var = VR.TABLE[self.variant]     # which hall stands where, in which form (layout.md 10.5)
        self.frames = {}                      # a hall's (or a hall group's) name -> the frame it was built in; none: h
        self.sectors = {}                     # a hall group's name -> its sector's frame (the turn without the shift)
        self.mains = {}                       # a main's name -> the cells (x, z) it runs through, for tubes.place
        self.throats = {}                     # deck -> its Long Throat's spans
        x0, x1, z0, z1, y0, y1 = GRID_BOX[size]
        self.g = Grid(x0, x1, z0, z1, y0, y1)
        self.b = BView(self.g)
        self.open = OpenView(self.g)
        self.strict = strict                  # (tests) a structural write into a device's part raises
        self.rcore, self.rland = COLUMN[size]
        self.rooms = {}                       # name -> {"deck", "kind", "box": [x0, y0, z0, x1, y1, z1]}
        self.specs = []                       # every placement, built or a growth slot, in build order
        self.alcoves = []                     # growth slots (layout.md 13.3)
        self.dcell = {}                       # a part's cell -> its placement's id
        self.counter_grow = {}
        self.doors = []                       # seal-doors (and the gate and pens' doors: plan["doors"])
        self.stairs = []                      # stair portals: the ramp, the Masks' Stair, the towers' flights
        self.belt_lines = []
        self.gullets = []
        self.belts = []
        self.gullet = None
        self.vaults = []
        self.tanks = []
        self.stations = []
        self.consoles = []
        self.stand_spots = []
        self.cfg = V1.gallery_cfg(seed)
        self.n_room = collections.Counter()
        self.counts = {}                      # per-deck builders' counts (table.count / table.cap)

    # ================================================================================================= writing
    def set(self, x, y, z, bid, meta=0):
        """A structural write (never into a device's part once it is placed)."""
        if self.strict and (x, y, z) in self.dcell:
            raise AssertionError("a structural write into %s's part at %r" % (self.dcell[(x, y, z)], (x, y, z)))
        self.g.set(x, y, z, bid, meta)

    def set_undef(self, x, y, z, bid, meta=0):
        if not self.g.defined(x, y, z):
            self.set(x, y, z, bid, meta)

    def is_air(self, x, y, z):
        """AIR in the grid and no device's part (an overlay cell is never free for structure)."""
        return self.g.get(x, y, z) == AIR and (x, y, z) not in self.dcell

    def block(self, x, y, z):
        return self.g.get(x, y, z)

    # --------------------------------------------------------------------------------------- the frames halls are built in
    # (what a hall's builder asks of its frame - turn.Turned's calls, answered by the hive itself: no turn, no shift)
    def at(self, k=0, dx=0, dz=0):
        """The hive in another frame: k quarter turns round the column's axis, then (dx, dz) - the hive itself for none."""
        return Turned(self, k, dx, dz) if (k & 3 or dx or dz) else self

    def place(self, group, *rooms):
        """(the frame a hall group is built in, its sector's frame: the same turn without the hall's own shift) - the hive
        itself twice in the first plan.  `rooms`: the halls that stand in the group's frame (frame() finds them)."""
        k, dx, dz = self.var.place(group, self.size)
        v, s = self.at(k, dx, dz), self.at(k)
        for name in (group,) + rooms:
            self.frames[name] = v
        self.sectors[group] = s
        return v, s

    def frame(self, name):
        """The frame a hall (or a group) was built in."""
        return self.frames.get(name, self)

    def form(self, key, default=None):
        """The form a hall takes in this variant (variants.py); `default` in the first plan."""
        return self.var.form(key, self.size, default)

    def cell(self, x, z):
        return x, z

    def cells(self, *xz):
        return [self.cell(x, z) for (x, z) in xz]

    def shift(self):
        """A frame's shift in its own coordinates."""
        return 0, 0

    def cell3(self, c):
        return list(c[:3])

    def point(self, x, z):
        return x, z

    def own(self, X, Z):
        return X, Z

    def face(self, f):
        return f & 3

    def box6(self, b):
        return list(b)

    def room_box(self, name):
        return self.rooms[name]["box"]

    def chest(self, x, y, z, bid, meta=0):
        """A container of the hive's (a gullet, a vault): its block and its empty tile."""
        self.set(x, y, z, bid, meta)
        self.tiles[(x, y, z)] = {"type": "chest", "inv": [None] * B.CONTAINER[bid], "owner": None, "plot": "hive"}

    def belt(self, lid, deck, cells, gullet):
        """A belt line's record: its cells [x, y, z, facing] in flow order, the gullet it ends at (layout.md 13.1)."""
        self.belt_lines.append({"id": lid, "deck": deck, "cells": cells, "gullet": list(gullet)})

    def gullet_at(self, gid, deck, a, s, dock):
        """A gullet's record, its stand and the goods dock beside it kept clear."""
        self.gullets.append({"id": gid, "deck": deck, "a": list(a), "s": list(s), "dock": list(dock)})
        self.reserve(tuple(s), tuple(dock))

    def console(self, cell, dev, stand):
        self.consoles.append({"cell": list(cell), "dev": dev, "stand": list(stand)})

    def room(self, name, deck, kind, spans=None, bx=None):
        """Record a room (a named volume: halls, corridors, landings, stairs, alcoves...)."""
        if bx is None:
            xs = [k[0] for k in spans]
            zs = [k[1] for k in spans]
            bx = [min(xs), min(v[0] for v in spans.values()), min(zs), max(xs), max(v[1] for v in spans.values()), max(zs)]
        self.rooms[name] = {"deck": deck, "kind": kind, "box": list(bx)}

    def auto_name(self, deck, kind):
        self.n_room[(deck, kind)] += 1
        return "%s_%s%d" % (TAG.get(deck, "x"), kind, self.n_room[(deck, kind)])

    def carve_spans(self, name, spans, deck=None, floor=DECK, ceil=DECK, wall=CARAPACE, rib=5, flesh=0, centre=None,
                    kind="hall", own=None):
        """Carve a volume (layout.md 14.3): every interior cell becomes AIR; every face neighbour the plan leaves
        undefined is lined (floor below, ceiling above, wall beside - ribbed with bone every `rib` along a wall or every
        1/16 turn round `centre`, flesh where the salted noise says); the four horizontal neighbours of every floor-row
        cell are lined too (a stair, grate or slab set in a floor is enclosed).  A lining never replaces a defined cell,
        so volumes that overlap open into each other and volumes that touch share a wall.  Every carve is a named room
        (an unnamed one gets a name of its kind).  `own`: the frame of a hall a variant turned or moved (turn.Turned): its
        ribs are counted in the hall's own coordinates, so they stand between the same devices."""
        g = self.g
        ids, meta = g.ids, g.meta
        idx = g.idx
        if self.variant and deck in (2, 3) and kind not in ("stair", "shaft", "landing"):
            spans = self._footed(spans, DECKS2[deck - 1]["top"])
        for (x, z), (y0, y1) in spans.items():
            for y in range(y0, y1 + 1):
                i = idx(x, y, z)
                if i < 0:
                    raise IndexError("a carve outside the plan's box: %r" % ((x, y, z),))
                ids[i] = AIR
                meta[i] = 0
        cx, cz = centre if centre else (None, None)
        turned = 8 * own.k if own is not None else 0       # (a quarter turn is 8 of the 32 marks round a centre)
        for (x, z), (y0, y1) in spans.items():
            i = idx(x, y0 - 1, z)
            if ids[i] == UNDEF:
                ids[i] = floor
            i = idx(x, y1 + 1, z)
            if ids[i] == UNDEF:
                ids[i] = ceil
            for dx, dz in DIRS4:
                nx, nz = x + dx, z + dz
                for y in range(y0, y1 + 1):
                    i = idx(nx, y, nz)
                    if ids[i] != UNDEF:
                        continue
                    if cx is not None:
                        along = int(round(math.atan2(nz + 0.5 - cz, nx + 0.5 - cx) * 32 / math.tau)) - turned
                        ribbed = rib and along % max(1, rib // 2) == 0
                    elif own is not None:
                        ribbed = rib and own.along(nx, nz, dx) % rib == 0
                    else:
                        ribbed = rib and (nz if dx else nx) % rib == 0
                    m = BONE if ribbed else wall
                    if m == wall and flesh and self._noise(nx, y, nz) < flesh:
                        m = FLESH
                    ids[i] = m
        for (x, z), (y0, y1) in spans.items():
            for dx, dz in DIRS4:
                i = idx(x + dx, y0 - 1, z + dz)
                if ids[i] == UNDEF:
                    ids[i] = wall
        if name is None:
            kind = "corridor" if kind == "hall" else kind
            name = self.auto_name(deck, kind)
        self.room(name, deck, kind, spans)
        return name

    def _footed(self, spans, top):
        """(layout variants) Where the deck above rests a pipe, a grate or resin of its floor on a footing - the very cell a
        vault of full height would open under it - the vault stays one cell lower: two decks are always parted by a solid
        cell, whichever halls stand over one another."""
        ids, idx = self.g.ids, self.g.idx
        return {(x, z): (y0, top - 1) if y1 == top and ids[idx(x, top, z)] not in (UNDEF, AIR) else (y0, y1)
                for (x, z), (y0, y1) in spans.items()}

    def solid_undef(self, x0, y0, z0, x1, y1, z1, bid):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(y0, y1 + 1):
                    self.set_undef(x, y, z, bid)

    def rail(self, x, y, z, high=1):
        """Bars `high` cells tall from feet level y, wherever the cell is open (D3: bars collide 1.0 high - 1 high over a
        drop of 2-3, 2 high over 4 or more)."""
        for k in range(high):
            if self.g.get(x, y + k, z) in (None, AIR) and (x, y + k, z) not in self.dcell:
                self.set(x, y + k, z, BARS)

    # ================================================================================================= stairs
    def run(self, cells, yt, f_up, carve=True):
        """One straight flight: `cells` = [[(x, z), ...] per step] going down from the upper floor (feet yt); step i's
        stairs at yt-1-i facing f_up (the way up), four air over every step (carve=False: inside a hall whose own volume
        gives the headroom), a DECK under every tread."""
        for i, row in enumerate(cells):
            for (x, z) in row:
                if carve:
                    for y in range(yt - i, yt - i + 4):
                        self.set(x, y, z, AIR)
                self.set(x, yt - 1 - i, z, STAIRS, f_up)
                self.set_undef(x, yt - 2 - i, z, DECK)
                self.reserve((x, yt - i, z))

    def switchback(self, name, x0, z0, yt, n_a, n_b, along="z", sign=1, deck_from=None, deck_to=None):
        """A switchback stairwell from feet yt down n_a + n_b (layout.md 3.2): flight A (3 wide, x0..x0+2) descends from
        its top landing (3 deep, before z0); a flat mid landing (3 deep, 7 wide) at the far end; flight B (x0+4..x0+6)
        climbs back toward the start, its bottom landing (3 deep) beside the top one.  One volume: the wall between the
        flights is one shared lining column."""
        def P(a, b):                          # a: across (0..6), b: along from z0
            return (x0 + a, z0 + sign * b) if along == "z" else (z0 + sign * b, x0 + a)

        fA = (NORTH if sign > 0 else SOUTH) if along == "z" else (WEST if sign > 0 else EAST)
        fB = (fA + 2) & 3
        spans = {}
        for b in range(-3, 0):
            for a in range(0, 3):
                spans[P(a, b)] = (yt, yt + 3)
        for i in range(n_a):
            for a in range(0, 3):
                spans[P(a, i)] = (yt - i, yt - i + 3)
        ym = yt - n_a
        for b in range(n_a, n_a + 3):
            for a in range(0, 7):
                spans[P(a, b)] = (ym, ym + 3)
        for j in range(n_b):
            b = n_a - 1 - j
            for a in range(4, 7):
                spans[P(a, b)] = (ym - j, ym - j + 3)
        yb = ym - n_b
        bb = n_a - 1 - n_b
        for b in range(bb - 2, bb + 1):
            for a in range(4, 7):
                spans[P(a, b)] = (yb, yb + 3)
        self.carve_spans(name, spans, deck=deck_from, rib=0, kind="stair")
        for i in range(n_a):
            for a in range(0, 3):
                x, z = P(a, i)
                self.set(x, yt - 1 - i, z, STAIRS, fA)
                self.set_undef(x, yt - 2 - i, z, DECK)
        for j in range(n_b):
            b = n_a - 1 - j
            for a in range(4, 7):
                x, z = P(a, b)
                self.set(x, ym - 1 - j, z, STAIRS, fB)
                self.set_undef(x, ym - 2 - j, z, DECK)
        top, bot = P(1, -1), P(5, bb)
        self.stairs.append({"id": name, "top": [top[0], yt, top[1]], "bottom": [bot[0], yb, bot[1]], "from": deck_from,
                            "to": deck_to, "steps": n_a + n_b})
        return {"top_cells": [P(a, -1) for a in range(3)], "bottom_cells": [P(a, bb) for a in range(4, 7)],
                "top_out": [P(a, -4) for a in range(3)], "bottom_out": [P(a, bb - 3) for a in range(4, 7)]}

    # ================================================================================================= the surface's ways down
    def ramp2(self):
        """The Maw's ramp, turned (layout.md 3.2): six steps south under the hood (v1's first six, so the hood fits), a
        landing (z 36..38, feet -5), nine steps west (x 52..44) to deck 1 (feet -14 at x 43)."""
        spans = {}
        for i in range(6):
            for x in range(53, 56):
                spans[(x, 30 + i)] = (1 - i, 4 - i)
        for x in range(53, 56):
            for z in range(36, 39):
                spans[(x, z)] = (-5, -2)
        for k in range(9):
            for z in range(36, 39):
                spans[(52 - k, z)] = (-5 - k, -2 - k)
        self.carve_spans("ramp", spans, deck=1, rib=0, kind="stair")
        for i in range(6):
            for x in range(53, 56):
                self.set(x, -i, 30 + i, STAIRS, NORTH)
                self.set_undef(x, -i - 1, 30 + i, DECK)
                self.reserve((x, 1 - i, 30 + i))
        for k in range(9):
            for z in range(36, 39):
                self.set(52 - k, -6 - k, z, STAIRS, EAST)
                self.set_undef(52 - k, -7 - k, z, DECK)
                self.reserve((52 - k, -5 - k, z))
        self.rooms["maw"] = {"deck": 0, "kind": "hall", "box": [53, 1, 26, 55, 4, 29]}
        self.ramp_ends = {"top": [54, 1, 30], "bottom": [43, -14, 37]}
        self.stairs.append({"id": "ramp", "top": [54, 1, 30], "bottom": [43, -14, 37], "from": 0, "to": 1, "steps": 15})

    def masks_stair(self):
        """The Masks' Stair: a switchback from a bone hut in the courtyard (x 36..42, z 3..15) to deck 1 (8 + 7 steps),
        its above-ground part enclosed: every exposed top two or more above the courtyard, a doorway west."""
        self.masks = self.switchback("masks_stair", 38, 7, 1, 8, 7, along="z", sign=1, deck_from=0, deck_to=1)
        for x in range(36, 43):
            for z in range(3, 16):
                for y in range(1, 6):
                    if not self.g.defined(x, y, z):
                        edge = x in (36, 42) or z in (3, 15)
                        self.set(x, y, z, BONE if (edge and (x + z) % 4 == 0) else CARAPACE)
                if self.g.get(x, 6, z) in (None, AIR):
                    self.set(x, 6, z, CARAPACE)
        for z in range(4, 7):
            for y in range(1, 5):
                for x in range(36, 38):
                    self.set(x, y, z, AIR)
        self.reserve(*[(x, 1, z) for x in range(36, 41) for z in range(4, 7)])
        self.rooms["masks_hut"] = {"deck": 0, "kind": "stair", "box": [36, 1, 4, 40, 4, 6]}

    def lock_shaft(self):
        """The Surface Lock's shaft: the Spine's mouth beside the hood, 2 x 2 down into the Intake Hall (the courtyard deck
        at y 0 stays solid over it: no shaft opens to the sky)."""
        self.carve_spans("lock_shaft", {(x, z): (-6, -1) for x in (54, 55) for z in (23, 24)}, deck=1, rib=0, kind="shaft")

    # ================================================================================================= the column
    def column(self):
        """The Vital Column (layout.md 3.1): a core open from deck 3's floor to deck 1's dome, a landing ring round it on
        every deck, a 2-high rail round the core and a grated inner edge on every landing."""
        rc, rl = self.rcore, self.rland
        cx, cz = AX
        core = disc_cells(cx, cz, rc)
        core_set = set(core)
        ring = [c for c in disc_cells(cx, cz, rl) if c not in core_set]
        ring_set = set(ring)
        sp = {}
        for (x, z) in core:
            d = math.hypot(x + 0.5 - cx, z + 0.5 - cz) / rl
            sp[(x, z)] = (FEET[3], -6 + int(round(2 * math.sqrt(max(0.0, 1 - d * d)))))
        self.carve_spans("column_core", sp, deck=3, wall=BONE, ceil=FLESH, rib=0, kind="shaft")
        for dk in DECKS2:
            f = dk["feet"]
            spans = {}
            for (x, z) in ring:
                d = math.hypot(x + 0.5 - cx, z + 0.5 - cz) / rl
                t = dk["top"] if dk["id"] != 1 else -7 + int(round(2 * math.sqrt(max(0.0, 1 - d * d))))
                spans[(x, z)] = (f, t)
            self.carve_spans("landing_d%d" % dk["id"], spans, deck=dk["id"], wall=CARAPACE, rib=4, centre=AX, kind="landing")
        for dk in DECKS2:
            f = dk["feet"]
            for (x, z) in core:
                if any((x + dx, z + dz) in ring_set for dx, dz in DIRS4):
                    self.set(x, f, z, BARS)
                    self.set(x, f + 1, z, BARS)
            for (x, z) in ring:
                if any((x + dx, z + dz) in core_set for dx, dz in DIRS4):
                    self.set(x, f - 1, z, GRATE)
                    self.set_undef(x, f - 2, z, DECK)
        self.core_cells, self.ring_cells = core, ring

    # ================================================================================================= the surface
    def quarters2(self):
        """v1's quarters without the Skin Vat (it moves to the Atelier of Faces): rest niches along the long walls."""
        x0, z0, x1, z1 = 44, 4, 56, 22
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    along = z if x in (x0, x1) else x
                    for y in range(1, 6):
                        self.put(x, y, z, BONE if along % 4 == 0 else LAMP if (y == 3 and along % 4 == 2) else CARAPACE)
                    if along % 2 == 1:
                        self.put(x, 7, z, SPINES)
                self.put(x, 6, z, LAMP if (x in (47, 50, 53) and z in (7, 11, 15, 19)) else CARAPACE)
        self.fill(x0, 1, 12, x0, 3, 13, AIR)
        self.rooms["quarters"] = {"deck": 0, "kind": "quarters", "box": [x0 + 1, 1, z0 + 1, x1 - 1, 5, z1 - 1]}
        slots = [(55, z, WEST, (54, 1, z)) for z in range(5, 22)]
        slots += [(45, z, EAST, (46, 1, z)) for z in list(range(5, 11)) + list(range(15, 22))]
        return slots

    def surface(self):
        """The compound as v1 (the wall, the gate, the pad, the pens, the vine's gantry, the quarters, the Maw's hood),
        the Skin Vat moved below; the Masks' hut and the Surface Lock stand in the courtyard (layout.md 7)."""
        self.outer_wall()
        self.pad()
        self.surface_pens()
        self.vine_gantry()
        slots = self.quarters2()
        n = sum(CREW[self.size].values())
        for (x, z, f, st) in slots[:n]:
            self.dev("rest", (x, 1, z), f, st, "quarters", 0)
        self.maw_hood()
        self.maw()
        self.rooms["courtyard"] = {"deck": 0, "kind": "yard", "box": [2, 1, 2, 57, 16, 57]}

    # ================================================================================================= devices
    def device(self, kind, a, f, stand, room, **extra):
        """v1's device() (the surface methods call it: the vine's gantry, the Maw): a placement on the surface."""
        return self.dev(kind, a, f, stand, room, 0 if a[1] >= 0 else 1, **extra)

    def _next_grow(self, kind):
        n = self.counter_grow[kind] = self.counter_grow.get(kind, 0) + 1
        return "grow:%s:%d" % (kind, n)

    def dev(self, kind, a, f, stand, room, deck, sc=None, fp=None, parts=(), built=True, **extra):
        """A device placement (spec v2, layout.md 8.1): built (plan["devices"], id "kind:n") or a growth slot
        (plan["alcoves"], id "grow:kind:n").  The anchor (block hdev_<kind>, meta f) and `parts` ((x, y, z, block name,
        meta): sockets, foot bars, panes, roots...) are the placement's overlay; its anchor, stand, slot cells, footprint
        and paths are reserved (no veins, lamps or spawn points there)."""
        x, y, z = a
        did = self._next(kind) if built else self._next_grow(kind)
        spec = {"id": did, "kind": kind, "deck": deck, "a": [x, y, z], "f": f, "slots": T.slots(kind), "stand": list(stand),
                "room": room, "hall": room}
        if sc is not None:
            spec["sc"] = [list(c) for c in sc]
        if fp is not None:
            x0, y0, z0, x1, y1, z1 = fp
            spec["fp"] = [min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)]
        spec.update(extra)
        cells = [[x, y, z, "hdev_" + kind, f]] + [[int(p[0]), int(p[1]), int(p[2]), p[3], int(p[4])] for p in parts]
        spec["parts"] = cells
        for c in cells:
            k = (c[0], c[1], c[2])
            if self.strict and k in self.dcell and self.dcell[k] != did:
                raise AssertionError("%s's part at %r is %s's already" % (did, k, self.dcell[k]))
            self.dcell[k] = did
        self.reserve(tuple(a), tuple(stand))
        for c in spec.get("sc", ()):
            self.reserve(tuple(c[:3]))
        if "fp" in spec:
            x0, y0, z0, x1, y1, z1 = spec["fp"]
            for xx in range(x0, x1 + 1):
                for yy in range(y0, y1 + 1):
                    for zz in range(z0, z1 + 1):
                        self.reserve((xx, yy, zz))
        for key in ("path", "walk"):
            for c in spec.get(key, ()):
                self.reserve(tuple(c[:3]))
        self.specs.append(spec)
        if built:
            self.devices.append(spec)
        else:
            self.alcoves.append({"id": did, "deck": deck, "hall": room, "kinds": [kind], "spec": spec, "a": [x, y, z], "f": f,
                                 "stand": list(stand), "fp": spec.get("fp"), "cells": [list(c[:3]) for c in cells]})
        return spec

    def foot(self, x, y, z, axis):
        """A bed's foot bar: a pipe in the floor under (x, y, z) (0.69 high: nobody walks through the bed, rule D5) - a
        part for the placement; the DECK under it is structure."""
        self.set_undef(x, y - 2, z, DECK)
        return (x, y - 1, z, "hollow_conduit", axis)

    # ================================================================================================= the seal
    def seal(self):
        """The last structural pass (layout.md 14.4): every cell below the surface that is not an opaque cube (air, a
        stair, a grate, glass, a pipe, bars, a door, a device's part...) gets all six face neighbours defined - an
        undefined one becomes bone - except the core's column fill (local -7..-1 inside the core), which the stamp's
        columns define.  The lining rule then holds by construction."""
        g = self.g
        ids = g.ids
        OPAQUE, SHAPE = B.OPAQUE, B.SHAPE
        nz, ny = g.nz, g.ny
        dcell = self.dcell
        added = 0
        for i in range(g.nx):
            x = g.x0 + i
            for k in range(nz):
                z = g.z0 + k
                base = (i * nz + k) * ny
                for j in range(0, -g.y0):             # local y < 0
                    v = ids[base + j]
                    y = g.y0 + j
                    if v == UNDEF or (v and OPAQUE[v] and SHAPE[v] == "cube" and (x, y, z) not in dcell):
                        continue
                    for (qx, qy, qz) in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1),
                                         (x, y, z - 1)):
                        if qy >= 0 or (qy >= -7 and 0 <= qx < 60 and 0 <= qz < 60):
                            continue
                        q = g.idx(qx, qy, qz)
                        if q >= 0 and ids[q] == UNDEF:
                            ids[q] = BONE
                            added += 1
        return added

    # ================================================================================================= light
    def lights(self):
        """Light (layout.md 11): lumen nodes in every room's floor on a lattice ((x + 7z) % 25 == 0, else the first of
        the four neighbours that takes one), lamps in the ceilings on a 6-grid (4 in a choir hive), veins at shoulder
        height on opaque walls where (x + z) % 5 == 2 (3 in a choir hive) - never in a reserved cell or a device's part."""
        g = self.g
        dcell = self.dcell
        res = self.reserved
        choir = self.doctrine == "choir"
        step = 3 if choir else 5
        cstep = 4 if choir else 6
        # the surface as v1: nodes in the courtyard's deck on a lattice (one in 41 cells), a lamp in the wall behind each
        # pen above ground and in the ceiling over each below, the ramp's walls under the hood, the hood's lip
        for x in range(2, V1.W - 2):
            for z in range(2, V1.D - 2):
                if (x + 9 * z) % 41 == 0:
                    self._floor_lamp(x, 0, z, 2, V1.W - 3, 2, V1.D - 3)
        for p in self.pens:
            x, y, z = p["cells"][len(p["cells"]) // 2]
            if p["surface"]:
                self.put(1, 2, z, LAMP)
            else:
                self.put(x, -10, z, LAMP)
        for i in (0, 3):
            for x in (52, 56):
                self.put(x, 3 - i, 30 + i, LAMP)
        self.put(54, 2, 34, LAMP)
        for name, r in list(self.rooms.items()):
            if not r.get("deck"):
                continue
            x0, y0, z0, x1, y1, z1 = r["box"]
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if (x + 7 * z) % 25 == 0:
                        for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
                            xx, zz = x + dx, z + dz
                            if g.get(xx, y0 - 1, zz) == DECK and g.get(xx, y0, zz) == AIR and (xx, y0, zz) not in res \
                                    and (xx, y0 - 1, zz) not in dcell and (xx, y0, zz) not in dcell:
                                self.set(xx, y0 - 1, zz, LAMP)
                                break
                    if x % cstep == 3 and z % cstep == 3:
                        for yy in range(y1 + 1, y0, -1):
                            c = g.get(x, yy, z)
                            if c is None:
                                break
                            if c in (DECK, FLESH, CARAPACE) and g.get(x, yy - 1, z) == AIR and (x, yy, z) not in dcell \
                                    and (x, yy - 1, z) not in dcell:
                                self.set(x, yy, z, LAMP)
                                break
                            if c != AIR:
                                break
            yv = y0 + 3
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if (x + z) % step != 2 or g.get(x, yv, z) != AIR or (x, yv, z) in res or (x, yv, z) in dcell:
                        continue
                    for f_, (dx, dz) in enumerate(B.DIRS):
                        w = g.get(x - dx, yv, z - dz)
                        if w is not None and w and B.OPAQUE[w] and B.SHAPE[w] == "cube" and w != LAMP \
                                and (x - dx, yv, z - dz) not in dcell:
                            self.set(x, yv, z, VEIN, f_)
                            break

    def light_cover(self, reach):
        """The coverage pass (layout.md 11.4, no flood, deterministic): on every walked feet level (below the surface, and
        in the compound above it), every walkable cell within 5 steps (4-neighbour, along that level's walkable cells) of a
        node - one in the floor under a cell, or at head height beside it (distance 0), or 2..4 above it (k - 1) - else a
        node goes into its floor (DECK -> LAMP) or, failing that, into the opaque wall beside it at shoulder height.
        `reach`: the build's walked cells."""
        g = self.g
        dcell = self.dcell
        by_y = collections.defaultdict(list)
        for c in reach:
            if c[1] < 0 or (0 <= c[0] < V1.W and 0 <= c[2] < V1.D):
                by_y[c[1]].append(c)
        added = 0

        def flood(dist, dq, cs):
            while dq:
                c = dq.popleft()
                for dx, dz in DIRS4:
                    q = (c[0] + dx, c[1], c[2] + dz)
                    if q in cs and dist.get(q, 99) > dist[c] + 1:
                        dist[q] = dist[c] + 1
                        dq.append(q)

        for y in sorted(by_y):
            cells = sorted(by_y[y], key=lambda c: (c[0], c[2]))
            cs = set(cells)
            dist = {}
            for c in cells:
                x, _, z = c
                d0 = None
                if g.get(x, y - 1, z) == LAMP or any(g.get(x + dx, y + 1, z + dz) == LAMP for dx, dz in DIRS4):
                    d0 = 0
                else:
                    for k in range(2, 5):
                        if g.get(x, y + k, z) == LAMP:
                            d0 = k - 1
                            break
                if d0 is not None and dist.get(c, 99) > d0:
                    dist[c] = d0
            flood(dist, collections.deque(sorted(dist, key=lambda c: (dist[c], c))), cs)
            for c in cells:
                if dist.get(c, 99) <= 5:
                    continue
                x, _, z = c
                if g.get(x, y - 1, z) == DECK and (x, y - 1, z) not in dcell:
                    self.set(x, y - 1, z, LAMP)
                else:
                    ok = False
                    for dx, dz in DIRS4:
                        w = g.get(x + dx, y + 1, z + dz)
                        if w is not None and w and B.OPAQUE[w] and B.SHAPE[w] == "cube" and w != LAMP \
                                and (x + dx, y + 1, z + dz) not in dcell:
                            self.set(x + dx, y + 1, z + dz, LAMP)
                            ok = True
                            break
                    if not ok:
                        continue
                added += 1
                dist[c] = 0
                flood(dist, collections.deque([c]), cs)
        return added

    # ================================================================================================= the table
    def n(self, kind):
        """Devices of a kind this hive builds (table.count)."""
        return T.count(kind, self.size, self.doctrine)

    def capn(self, kind):
        """Slots this hive's halls are laid out for (table.cap)."""
        return T.cap(kind, self.size)

    def add_part(self, spec, part):
        """One more part for a placement already made (a console in a wall, a dock's switchboard)."""
        c = [int(part[0]), int(part[1]), int(part[2]), part[3], int(part[4])]
        k = (c[0], c[1], c[2])
        if self.strict and k in self.dcell and self.dcell[k] != spec["id"]:
            raise AssertionError("%s's part at %r is %s's already" % (spec["id"], k, self.dcell[k]))
        spec["parts"].append(c)
        self.dcell[k] = spec["id"]
        for al in self.alcoves:
            if al["spec"] is spec:
                al["cells"].append(list(k))

    def shell(self, deck, hall, a, f, stand, cells):
        """A dedicated growth alcove (layout.md 13.3): an empty shell any one-slot kind whose footprint fits 3 x 3 x 4 can
        grow in; its anchor, facing, stand and interior cells are recorded (plan["alcoves"], id grow:alcove:<deck>:<n>)."""
        n = sum(1 for al in self.alcoves if al["spec"] is None and al["deck"] == deck) + 1
        aid = "grow:alcove:%d:%d" % (deck, n)
        xs = [c[0] for c in cells]
        zs = [c[2] for c in cells]
        y = a[1]
        self.alcoves.append({"id": aid, "deck": deck, "hall": hall, "kinds": list(T.ALCOVE_KINDS), "spec": None, "a": list(a),
                             "f": f, "stand": list(stand), "fp": [min(xs), y, min(zs), max(xs), y + 3, max(zs)],
                             "cells": [list(c) for c in cells]})
        self.reserve(tuple(a), tuple(stand))
        return aid
