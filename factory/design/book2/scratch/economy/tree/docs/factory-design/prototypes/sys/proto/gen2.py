"""Generator v2 prototype (scratch).  build(seed, doctrine, size) -> plan dict with a dense grid.

Local frame as v1: the surface core x, z 0..59 (gate north), the column's axis at (29.5, 29.5); decks below.
"""
import math
import random

from grid import (B, Grid, BView, OpenView, UNDEF, AIR, DIRS4, box, disc_cells, dome, annulus, vault, union, minus)
from sentient.core.rng import hash64
from sentient.hollow import hive_gen as V1

CARAPACE, BONE, FLESH, RESIN = B.HOLLOW_CARAPACE, B.HOLLOW_BONE, B.HOLLOW_FLESH, B.HOLLOW_RESIN
DECK, GRATE, GLASS, LAMP, VEIN, CONDUIT = B.HOLLOW_DECK, B.HOLLOW_GRATE, B.HOLLOW_GLASS, B.HOLLOW_LAMP, B.HOLLOW_VEIN, B.HOLLOW_CONDUIT
BARS, SEAL, SPINES, STAIRS, SLAB, PAD = B.HOLLOW_BARS, B.HOLLOW_DOOR, B.HOLLOW_SPINES, B.HOLLOW_STAIRS, B.HOLLOW_SLAB, B.HOLLOW_PAD
BELT, GULLET, VAULT = B.HOLLOW_BELT, B.HOLLOW_GULLET, B.HOLLOW_VAULT
NORTH, EAST, SOUTH, WEST = B.N, B.E, B.S, B.W
PIPE_Y, PIPE_X, PIPE_Z = 0, 1, 2
AX = (30.0, 30.0)                       # the Vital Column's axis (the core's centre: symmetric under rotate_xz)

# stand-in device blocks by shape (the real ones are appended to HOLLOW_DEVICE_DEFS, one per kind)
SHAPE_BLOCK = {"carpet": B.HOLLOW_DEVICE["frame"], "stool": B.HOLLOW_DEVICE["loom"], "chair": B.HOLLOW_DEVICE["memory"],
               "cube": B.HOLLOW_DEVICE["dynamo"], "chain": B.HOLLOW_DEVICE["cradle"]}
SOCKET = B.HOLLOW_DEVICE["loom"]          # stand-in for the new structural 'hollow_socket' (stool, furniture)

DECKS = (
    {"id": "d1", "name": "The Fold", "floor": -15, "feet": -14, "top": -4},
    {"id": "d2", "name": "The Sanguine Works", "floor": -26, "feet": -25, "top": -16},
    {"id": "d3", "name": "The Engine Deck", "floor": -37, "feet": -36, "top": -27},
)
FEET = {d["id"]: d["feet"] for d in DECKS}
# half extents (from the axis) per size: deck 1, deck 2, deck 3
HALF = {"small": (36, 40, 42), "medium": (44, 52, 56), "large": (50, 58, 64)}
COLUMN = {"small": (3.1, 6.1), "medium": (4.75, 7.75), "large": (4.75, 7.75)}     # core r, landing r
Y_LO, Y_HI = -40, 20


class Hive2(V1._Hive):
    def __init__(self, seed, doctrine, size):
        V1._Hive.__init__(self, seed, doctrine, size)
        self.half = HALF[size]
        self.g = Grid(-44, 104, -44, 104, Y_LO, Y_HI)            # (prototype: generous; the plan's extent is measured)
        self.b = BView(self.g)
        self.open = OpenView(self.g)
        self.rooms = {}           # name -> {"deck", "box": [x0,y0,z0,x1,y1,z1], "kind"}
        self.portals = []
        self.links = []
        self.lights_extra = []
        self.rng = random.Random(hash64(seed, "hollow2:layout"))
        self.rcore, self.rland = COLUMN[size]

    # ----------------------------------------------------------------------------------------------- carving
    def carve_spans(self, name, spans, deck=None, floor=DECK, ceil=DECK, wall=CARAPACE, rib=5, flesh=0, centre=None, kind="hall"):
        """Every interior cell becomes AIR; every face neighbour of an interior cell that the plan leaves undefined is
        lined (floor below, ceiling above, wall beside: ribbed with bone, flesh by noise).  A lining never replaces a
        defined cell, so volumes that overlap open into each other and volumes that touch share a wall."""
        g = self.g
        ids = g.ids
        for (x, z), (y0, y1) in spans.items():
            for y in range(y0, y1 + 1):
                i = g.idx(x, y, z)
                ids[i] = AIR
                g.meta[i] = 0
        cx, cz = centre if centre else (None, None)
        for (x, z), (y0, y1) in spans.items():
            i = g.idx(x, y0 - 1, z)
            if ids[i] == UNDEF:
                ids[i] = floor
            i = g.idx(x, y1 + 1, z)
            if ids[i] == UNDEF:
                ids[i] = ceil
            for dx, dz in DIRS4:
                nx, nz = x + dx, z + dz
                for y in range(y0, y1 + 1):
                    i = g.idx(nx, y, nz)
                    if ids[i] != UNDEF:
                        continue
                    if cx is not None:
                        a = math.atan2(nz + 0.5 - cz, nx + 0.5 - cx)
                        along = int(round(a * 32 / math.tau))
                        ribbed = rib and along % max(1, rib // 2) == 0
                    else:
                        along = nz if dx else nx
                        ribbed = rib and along % rib == 0
                    m = BONE if ribbed else wall
                    if m == wall and flesh and self._noise(nx, y, nz) < flesh:
                        m = FLESH
                    ids[i] = m
        for (x, z), (y0, y1) in spans.items():
            for yy in (y0 - 1,):
                for dx, dz in DIRS4:
                    i = g.idx(x + dx, yy, z + dz)
                    if ids[i] == UNDEF:
                        ids[i] = wall
        if name:
            xs = [k[0] for k in spans]
            zs = [k[1] for k in spans]
            y0 = min(v[0] for v in spans.values())
            y1 = max(v[1] for v in spans.values())
            self.rooms[name] = {"deck": deck, "box": [min(xs), y0, min(zs), max(xs), y1, max(zs)], "kind": kind}

    def solid_undef(self, x0, y0, z0, x1, y1, z1, bid):
        g = self.g
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(y0, y1 + 1):
                    if not g.defined(x, y, z):
                        g.set(x, y, z, bid)

    def rail(self, x, y, z, high=1):
        for k in range(high):
            if self.g.get(x, y + k, z) in (None, AIR):
                self.g.set(x, y + k, z, BARS)

    # ----------------------------------------------------------------------------------------------- stair runs
    def run(self, cells, yt, f_up, carve=True):
        """One straight flight: `cells` = [[(x, z), ...] per step] in descending order from the upper floor (feet yt);
        step i's stairs at yt-1-i facing f_up (the way up), four air over every step (carve=False: inside a hall whose
        own volume gives the headroom)."""
        for i, row in enumerate(cells):
            for (x, z) in row:
                if carve:
                    for y in range(yt - i, yt - i + 4):
                        self.g.set(x, y, z, AIR)
                self.g.set(x, yt - 1 - i, z, STAIRS, f_up)
                if not self.g.defined(x, yt - 2 - i, z):
                    self.g.set(x, yt - 2 - i, z, DECK)
                self.reserve((x, yt - i, z))

    def switchback(self, name, x0, z0, yt, n_a, n_b, along="z", sign=1, deck_from=None, deck_to=None):
        """A switchback stairwell from feet yt down n_a + n_b: flight A (3 wide at x0..x0+2) descends along +along*sign
        from its top landing (3 deep, before z0); a flat mid landing (3 deep, 7 wide) at the far end; flight B (x0+4..x0+6)
        climbs back, its bottom landing (3 deep) beside the top one.  Lined as one volume (walls between the flights)."""
        def P(a, b):            # a: across (0..6), b: along from z0
            return (x0 + a, z0 + sign * b) if along == "z" else (z0 + sign * b, x0 + a)

        fA = (NORTH if sign > 0 else SOUTH) if along == "z" else (WEST if sign > 0 else EAST)
        fB = (fA + 2) & 3
        spans = {}
        # top landing (feet yt), flight A, mid landing, flight B, bottom landing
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
        # the treads
        for i in range(n_a):
            for a in range(0, 3):
                x, z = P(a, i)
                self.g.set(x, yt - 1 - i, z, STAIRS, fA)
                if not self.g.defined(x, yt - 2 - i, z):
                    self.g.set(x, yt - 2 - i, z, DECK)
        for j in range(n_b):
            b = n_a - 1 - j
            for a in range(4, 7):
                x, z = P(a, b)
                self.g.set(x, ym - 1 - j, z, STAIRS, fB)
                if not self.g.defined(x, ym - 2 - j, z):
                    self.g.set(x, ym - 2 - j, z, DECK)
        top = P(1, -1)
        bot = P(5, bb)
        self.portals.append({"id": name, "kind": "stair", "top": [top[0], yt, top[1]], "bottom": [bot[0], yb, bot[1]],
                             "from": deck_from, "to": deck_to, "steps": n_a + n_b})
        return {"top_cells": [P(a, -1) for a in range(3)], "bottom_cells": [P(a, bb) for a in range(4, 7)],
                "top_out": [P(a, -4) for a in range(3)], "bottom_out": [P(a, bb - 3) for a in range(4, 7)]}

    # ----------------------------------------------------------------------------------------------- the surface's ways down
    def ramp2(self):
        """The Maw's ramp, turned: six steps south under the hood (as v1: z 30..35), a landing (z 36..38, feet -5), nine
        steps west (x 52..44) to deck 1 (feet -14 at x 43)."""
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
        self.carve_spans("ramp", spans, deck="d1", rib=0, kind="stair")
        for i in range(6):
            for x in range(53, 56):
                self.g.set(x, -i, 30 + i, STAIRS, NORTH)
                if not self.g.defined(x, -i - 1, 30 + i):
                    self.g.set(x, -i - 1, 30 + i, DECK)
                self.reserve((x, 1 - i, 30 + i))
        for k in range(9):
            for z in range(36, 39):
                self.g.set(52 - k, -6 - k, z, STAIRS, EAST)
                if not self.g.defined(52 - k, -7 - k, z):
                    self.g.set(52 - k, -7 - k, z, DECK)
                self.reserve((52 - k, -5 - k, z))
        self.rooms["maw"] = {"deck": "surface", "box": [53, 1, 26, 55, 4, 29], "kind": "hall"}
        self.ramp_ends = {"top": [54, 1, 30], "bottom": [43, -14, 37]}
        self.portals.append({"id": "ramp", "kind": "stair", "top": [54, 1, 30], "bottom": [43, -14, 37], "from": "surface",
                             "to": "d1", "steps": 15})

    def keepers_stair(self):
        """The Masks' Stair: a switchback from a bone hut in the courtyard (x 37..41) to deck 1 (8 + 7 steps)."""
        sb = self.switchback("masks_stair", 38, 7, 1, 8, 7, along="z", sign=1, deck_from="surface", deck_to="d1")
        # the hut: everything over the stair's mouth that is not air is bone and carapace up to a roof at y 6, a
        # doorway west onto the top landing (x 37, z 4..6)
        for x in range(36, 43):
            for z in range(3, 16):
                for y in range(1, 6):
                    if not self.g.defined(x, y, z):
                        edge = x in (36, 42) or z in (3, 15)
                        self.g.set(x, y, z, BONE if (edge and (x + z) % 4 == 0) else CARAPACE)
                if not self.g.defined(x, 6, z) or self.g.get(x, 6, z) == AIR:
                    self.g.set(x, 6, z, CARAPACE)
        for z in range(4, 7):
            for y in range(1, 5):
                for x in range(36, 38):
                    self.g.set(x, y, z, AIR)
        for x in range(37, 42):
            for z in range(3, 7):
                if (x, z) != (37, 3):
                    pass
        self.reserve(*[(x, 1, z) for x in range(36, 41) for z in range(4, 7)])
        self.masks_stair = sb

    def surface_lock_shaft(self):
        """The Spine's mouth beside the hood: a station on the courtyard (x 54, z 24), its 2x2 shaft down into deck 1."""
        spans = {(x, z): (-6, -1) for x in (54, 55) for z in (23, 24)}
        self.carve_spans("lock_shaft", spans, deck="d1", rib=0, kind="shaft")

    # ----------------------------------------------------------------------------------------------- the column
    def column(self):
        """The Vital Column: a core open from deck 3's floor to deck 1's dome, landings round it on every deck."""
        rc, rl = self.rcore, self.rland
        cx, cz = AX
        core = disc_cells(cx, cz, rc)
        ring = [c for c in disc_cells(cx, cz, rl) if c not in set(core)]
        # deck bands of the landings: deck 1 rises into the Breath Hall's dome
        sp = {}
        for (x, z) in core:
            d = math.hypot(x + 0.5 - cx, z + 0.5 - cz) / rl
            top = -6 + int(round(2 * math.sqrt(max(0.0, 1 - d * d))))
            sp[(x, z)] = (-36, top)
        self.carve_spans("column_core", sp, deck="d3", wall=BONE, ceil=FLESH, rib=0, kind="shaft")
        for dk in DECKS:
            f = dk["feet"]
            top = -6 if dk["id"] == "d1" else dk["top"]
            spans = {}
            for (x, z) in ring:
                d = math.hypot(x + 0.5 - cx, z + 0.5 - cz) / rl
                t = top if dk["id"] != "d1" else -7 + int(round(2 * math.sqrt(max(0.0, 1 - d * d))))
                spans[(x, z)] = (f, t)
            self.carve_spans("landing_" + dk["id"], spans, deck=dk["id"], wall=CARAPACE, rib=4, centre=AX, kind="landing")
        # the landings' floors under the ring (deck 2 and 3 landings' ceilings are the floors above)
        # rails: two high round the core on every landing; grate on the landing's inner edge
        core_set = set(core)
        for dk in DECKS:
            f = dk["feet"]
            for (x, z) in core:
                if any((x + dx, z + dz) in set(ring) for dx, dz in DIRS4):
                    self.g.set(x, f, z, BARS)
                    self.g.set(x, f + 1, z, BARS)
            for (x, z) in ring:
                if any((x + dx, z + dz) in core_set for dx, dz in DIRS4):
                    self.g.set(x, f - 1, z, GRATE)
                    if not self.g.defined(x, f - 2, z):
                        self.g.set(x, f - 2, z, DECK)
        self.core_cells, self.ring_cells = core, ring


def quarters2(h):
    """v1's quarters without the skin vat (it moves to the Atelier of Faces): rest niches along the long walls."""
    x0, z0, x1, z1 = 44, 4, 56, 22
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            if edge:
                along = z if x in (x0, x1) else x
                for y in range(1, 6):
                    h.put(x, y, z, BONE if along % 4 == 0 else LAMP if (y == 3 and along % 4 == 2) else CARAPACE)
                if along % 2 == 1:
                    h.put(x, 7, z, SPINES)
            roof_lamp = x in (47, 50, 53) and z in (7, 11, 15, 19)
            h.put(x, 6, z, LAMP if roof_lamp else CARAPACE)
    h.fill(x0, 1, 12, x0, 3, 13, AIR)
    h.rooms["quarters"] = {"deck": "surface", "box": [x0 + 1, 1, z0 + 1, x1 - 1, 5, z1 - 1], "kind": "hall"}
    slots = [(55, z, WEST, (54, 1, z)) for z in range(5, 22)]
    slots += [(45, z, EAST, (46, 1, z)) for z in list(range(5, 11)) + list(range(15, 22))]
    return slots


def build_skeleton(seed=1234, doctrine="harvest", size="large"):
    h = Hive2(seed, doctrine, size)
    h.surface_floor()
    h.ramp2()
    h.keepers_stair()
    h.surface_lock_shaft()
    h.column()
    return h


def surface(h):
    """the compound as v1 (the skin vat moves below; a hut over the Masks' Stair; the Surface Lock beside the hood)."""
    h.outer_wall()
    h.pad()
    h.surface_pens()
    h.vine_gantry()
    slots = quarters2(h)
    from sentient.hollow import CREW
    n = sum(CREW[h.size].values())
    for (x, z, f, st) in slots[:n]:
        _dev(h, "rest", (x, 1, z), f, st, "quarters", "surface")
    h.maw_hood()
    h.maw()
    h.rooms["courtyard"] = {"deck": "surface", "box": [2, 1, 2, 57, 16, 57], "kind": "yard"}


# ======================================================================================================= device templates
# Every kind's geometry: the anchor block (shape), the stand, per-slot body cells (sc: [x, y, z, f]), the footprint the
# browser draws into (fp, reserved: no veins, lamps, spawn points), walk-in cells.  Shapes are the K1 block shapes.
KIND_SHAPE = {
    # new kinds
    "carousel": "cube", "tally": "cube", "shelfward": "carpet", "censer": "cube", "carillon": "cube", "lavage": "carpet",
    "drover": "cube", "consoler": "stool", "mimic": "stool", "lexicon": "chair", "ignition": "stool", "lung": "chair",
    "orrery": "carpet", "spinneret": "carpet", "thorn": "chair", "bellows": "carpet", "bloom": "carpet", "orchard": "chair",
    "arbour": "carpet", "inmost": "cube", "lattice": "chair", "murmur": "stool", "galvanic": "stool", "stepmill": "cube",
    "galley": "stool", "yoke": "cube", "palate": "chair", "somnarium": "carpet", "mindseye": "chair", "mirrorhands": "stool",
    "throatway": "carpet", "vigil": "carpet", "ganglion": "stool",
    # existing kinds (as v1)
    "berth": "carpet", "frame": "carpet", "cocoon": "carpet", "loom": "stool", "memory": "chair", "cradle": "chain",
    "organ": "carpet", "dynamo": "cube", "maw": "carpet", "vine": "chain", "echo": "carpet", "skinvat": "cube",
    "rest": "carpet", "nexus": "carpet",
}
GLYPH = {
    "carousel": "C", "tally": "T", "shelfward": "n", "censer": "c", "carillon": "B", "lavage": "L", "drover": "R",
    "consoler": "k", "mimic": "m", "lexicon": "x", "ignition": "I", "lung": "U", "orrery": "O", "spinneret": "s",
    "thorn": "t", "bellows": "b", "bloom": "w", "orchard": "h", "arbour": "a", "inmost": "H", "lattice": "l",
    "murmur": "u", "galvanic": "g", "stepmill": "M", "galley": "y", "yoke": "Y", "palate": "p", "somnarium": "z",
    "mindseye": "e", "mirrorhands": "i", "throatway": "@", "vigil": "1", "ganglion": "N",
    "berth": "r", "frame": "F", "cocoon": "K", "loom": "W", "memory": "Q", "cradle": "d", "organ": "8", "dynamo": "Z",
    "maw": "A", "vine": "j", "echo": "E", "skinvat": "S", "rest": "q", "nexus": "X", "stand": "&", "pen": "P",
}
SLOTS2 = {"carousel": 6, "tally": 0, "shelfward": 10, "censer": 0, "carillon": 0, "lavage": 4, "drover": 6, "ignition": 4,
          "lung": 6, "orchard": 6, "arbour": 2, "lattice": 6, "galvanic": 8, "stepmill": 6, "galley": 8, "yoke": 2,
          "somnarium": 4, "dynamo": 3, "pen": 3}
WALK_IN2 = {"shelfward", "lavage", "orrery", "spinneret", "bellows", "bloom", "arbour", "somnarium", "throatway", "vigil",
            "frame", "cocoon", "organ", "echo", "maw", "rest", "nexus"}


def _dev(h, kind, a, f, stand, room, deck, sc=None, fp=None, **extra):
    did = h._next(kind)
    slots = SLOTS2.get(kind, 1)
    x, y, z = a
    h.g.set(x, y, z, SHAPE_BLOCK[KIND_SHAPE[kind]], f)
    h.tiles[(x, y, z)] = {"type": "hdev", "kind": kind, "dev": did, "v": 1, "f": f, "occ": [None] * slots, "pw": 1.0, "st": {},
                          "cfg": {}}
    d = {"id": did, "kind": kind, "a": [x, y, z], "f": f, "slots": slots, "stand": list(stand), "room": room, "deck": deck,
         "ch": GLYPH.get(kind, "?")}
    if sc is not None:
        d["sc"] = [list(c) for c in sc]
    if fp is not None:
        d["fp"] = list(fp)
        x0, y0, z0, x1, y1, z1 = fp
        for xx in range(x0, x1 + 1):
            for yy in range(y0, y1 + 1):
                for zz in range(z0, z1 + 1):
                    h.reserve((xx, yy, zz))
    d.update(extra)
    h.devices.append(d)
    h.reserve(a, stand)
    for c in d.get("sc", ()):
        h.reserve(tuple(c[:3]))
    return d


def socket(h, x, y, z, f=0):
    h.g.set(x, y, z, SOCKET, f)


def foot_pipe(h, x, y, z, axis):
    """the cell under a bed's foot end: a pipe in the floor (0.69 high) - nobody walks through the bed."""
    h.g.set(x, y - 1, z, CONDUIT, axis)
    if not h.g.defined(x, y - 2, z):
        h.g.set(x, y - 2, z, DECK)


def seal(h):
    """The last structural pass: every cell below the surface that is not an opaque cube gets all six face neighbours
    defined (an undefined one becomes bone) - the lining rule holds by construction, whatever was set after carving."""
    g = h.g
    ids = g.ids
    OPAQUE, SHAPE = B.OPAQUE, B.SHAPE
    added = 0
    for i in range(g.nx):
        x = g.x0 + i
        for k in range(g.nz):
            z = g.z0 + k
            base = (i * g.nz + k) * g.ny
            for j in range(0, -g.y0):                 # local y < 0
                v = ids[base + j]
                if v == UNDEF or (v and OPAQUE[v] and SHAPE[v] == "cube"):
                    continue
                y = g.y0 + j
                for (qx, qy, qz) in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                    if qy >= -7 and 0 <= qx < 60 and 0 <= qz < 60:
                        continue                      # (the core's column fill defines -7..-1)
                    if qy >= 0:
                        continue
                    q = g.idx(qx, qy, qz)
                    if q >= 0 and ids[q] == UNDEF:
                        ids[q] = BONE
                        added += 1
    return added


# ======================================================================================================= light
def _plan_standable(h, x, y, z):
    g = h.g
    f = g.get(x, y - 1, z)
    if f is None or not f or not B.SOLID[f] or B.SHAPE[f] not in ("cube", "stairs"):
        return False
    for yy in (y, y + 1):
        v = g.get(x, yy, z)
        if v is None or (v and B.SOLID[v]):
            return False
    return True


def lights(h):
    """Lumen nodes in every room's floor on a lattice ((x + 7z) % 25 == 0: no floor cell more than 3 from one), veins on
    the walls at shoulder height, lamps in the ceilings; then a coverage pass: every cell people walk on gets light >= 5
    (a node set into its floor, or the nearest floor beside it), checked against the browser's own flood."""
    g = h.g
    choir = h.doctrine == "choir"
    step = 3 if choir else 5
    cstep = 4 if choir else 6
    for name, r in list(h.rooms.items()):
        if r.get("deck") in (None, "surface"):
            continue
        x0, y0, z0, x1, y1, z1 = r["box"]
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x + 7 * z) % 25 == 0:
                    for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
                        xx, zz = x + dx, z + dz
                        if g.get(xx, y0 - 1, zz) == DECK and g.get(xx, y0, zz) == AIR and (xx, y0, zz) not in h.reserved:
                            g.set(xx, y0 - 1, zz, LAMP)
                            break
                # ceiling lamps on a lattice
                if x % cstep == 3 and z % cstep == 3:
                    for yy in range(y1 + 1, y0, -1):
                        c = g.get(x, yy, z)
                        if c is None:
                            break
                        if c in (DECK, FLESH, CARAPACE) and g.get(x, yy - 1, z) == AIR:
                            g.set(x, yy, z, LAMP)
                            break
                        if c != AIR:
                            break
        # veins at shoulder height on the walls
        yv = y0 + 3
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if g.get(x, yv, z) != AIR or (x, yv, z) in h.reserved:
                    continue
                if (x + z) % step != 2:
                    continue
                for f_, (dx, dz) in enumerate(B.DIRS):
                    w = g.get(x - dx, yv, z - dz)
                    if w is not None and w and B.OPAQUE[w] and B.SHAPE[w] == "cube" and w != LAMP:
                        g.set(x, yv, z, VEIN, f_)
                        break


def light_cover(h, reach, world, passes=4):
    """Add floor nodes under (or beside) every reachable cell that the flood leaves under 5 (prototype: flood, fix,
    flood again)."""
    import walk
    g = h.g
    lo = (g.x0, g.y0, g.z0)
    hi = (g.x0 + g.nx - 1, 0, g.z0 + g.nz - 1)
    added = 0
    for p in range(passes):
        lit = walk.light_map(world, lo, hi)
        dark = sorted(c for c in reach if c[1] < 0 and lit.get(c, 0) < 5)
        if not dark:
            return added, 0
        done = set()
        for (x, y, z) in dark:
            if lit.get((x, y, z), 0) >= 5 or (x, z) in done:
                continue
            placed = False
            for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                xx, zz = x + dx, z + dz
                if g.get(xx, y - 1, zz) == DECK and g.get(xx, y, zz) == AIR:
                    g.set(xx, y - 1, zz, LAMP)
                    placed = True
                    break
            if not placed:
                # a lamp in the wall at shoulder height beside the cell
                for dx, dz in B.DIRS:
                    w = g.get(x + dx, y + 1, z + dz)
                    if w is not None and w and B.OPAQUE[w] and B.SHAPE[w] == "cube" and w != LAMP:
                        g.set(x + dx, y + 1, z + dz, LAMP)
                        placed = True
                        break
            if placed:
                added += 1
                for ddx in range(-4, 5):
                    for ddz in range(-4, 5):
                        done.add((x + ddx, z + ddz))
    lit = walk.light_map(world, lo, hi)
    dark = [c for c in reach if c[1] < 0 and lit.get(c, 0) < 5]
    return added, len(dark)


def light_cover_bfs(h, reach_cells):
    """The generator's own coverage pass (no flood): every walkable cell must be within 6 steps (4-neighbour, along cells
    people walk at the same feet level) of a floor node under that level, else a node goes into its floor (or the wall
    beside it at shoulder height).  Deterministic: cells in (y, x, z) order."""
    import collections
    g = h.g
    walk = set(reach_cells)
    by_y = collections.defaultdict(list)
    for c in walk:
        if c[1] < 0:
            by_y[c[1]].append(c)
    added = 0
    for y in sorted(by_y):
        cells = by_y[y]
        cs = set(cells)
        dist = {}
        dq = collections.deque()
        seeds = []
        for c in cells:
            x, _, z = c
            d0 = None
            if g.get(x, y - 1, z) == LAMP or any(g.get(x + dx, y + 1, z + dz) == LAMP for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                d0 = 0
            else:
                for k in range(2, 5):
                    if g.get(x, y + k, z) == LAMP:
                        d0 = k - 1
                        break
            if d0 is not None:
                seeds.append((d0, c))
        seeds.sort()
        for d0, c in seeds:
            if c not in dist or dist[c] > d0:
                dist[c] = d0
        dq = collections.deque(sorted(dist, key=lambda c: (dist[c], c)))
        while dq:
            c = dq.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (c[0] + dx, y, c[2] + dz)
                if q in cs and dist.get(q, 99) > dist[c] + 1:
                    dist[q] = dist[c] + 1
                    dq.append(q)
        for c in sorted(cells, key=lambda c: (c[0], c[2])):
            if dist.get(c, 99) <= 5:
                continue
            x, _, z = c
            if g.get(x, y - 1, z) == DECK:
                g.set(x, y - 1, z, LAMP)
            else:
                ok = False
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    w = g.get(x + dx, y + 1, z + dz)
                    if w is not None and w and B.OPAQUE[w] and B.SHAPE[w] == "cube" and w != LAMP:
                        g.set(x + dx, y + 1, z + dz, LAMP)
                        ok = True
                        break
                if not ok:
                    continue
            added += 1
            dist[c] = 0
            dq.append(c)
            while dq:
                cc = dq.popleft()
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (cc[0] + dx, y, cc[2] + dz)
                    if q in cs and dist.get(q, 99) > dist[cc] + 1:
                        dist[q] = dist[cc] + 1
                        dq.append(q)
    return added
