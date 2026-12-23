"""The hive blueprint: one Hollow hive in local coordinates, for stamp.py to rotate and stamp (docs/hollow.md).

    build_hive(seed, doctrine="harvest", size="medium") -> dict          (pure: the same seed, the same hive)

Every size shares one footprint: a core of 60 x 60 blocks (x 0..59 west->east, z 0..59 north->south; the gate is in the
north wall, local -z) and a skirt ring 6 wide round it where the land dies in graded terraces of coarse dirt.  y is
relative to the compound's floor: the surface deck is y 0 (people stand at y 1), the factory's deck y -15 (people stand
at -14).  Nothing goes below y -21 or above y 20.

Above ground: a wall of black chitin ribbed with bone round a courtyard - the sealed gate, the harrow pad, five pens of
ribbed bars open to the rain, a Nutrient Vine on a bone gantry, the quarters (rest niches, the skin vat) and the Sorting
Maw's hood over the one ramp down.  Below, every hall lined on all six faces so no cave ever opens into it: the factory
(harvest frames over the conveyor to the gullet and the vaults, the labor looms against a wall of pipes, the Lumen
Dynamo, a catwalk over the belt from the organ and the gallery), the Choir Organ and the Cantor's dais, the gallery of
display stands, the hush cradles and lithic cocoons, the transport racks, the memory loom, the echo cistern, the pens and
the intake vestibule at the foot of the ramp.  Sizes build fewer or more devices in the same halls (an unbuilt slot is
left out); the doctrine shifts the mix.

Everything people walk is walkable by the navigation's own rules (ai/nav.py): a floor, two clear blocks overhead (three
over every step), stairs that face the way up, nothing a hop could climb onto a roof from, and seal-doors locked for
everyone but the hive's own people.  tests/test_hive_gen.py walks it with nav.py itself and with tests/walkcheck.py.
"""
import random

from ..core.rng import hash64
from ..sim import display_cfg as DC
from ..world import blocks as B
from . import CREW, DOCTRINES, PEN_ROOM

SIZES = ("small", "medium", "large")
W = D = 60                 # the core
SKIRT = 6                  # the dying ring round it
Y_MIN, Y_MAX = -21, 20
DEEP = -15                 # the factory's floor blocks (people stand at -14)
TOP_Y = 16                 # the courtyard's air rises to here (columns clear on to Y_MAX)

AIR = 0
CARAPACE, BONE, FLESH, RESIN = B.HOLLOW_CARAPACE, B.HOLLOW_BONE, B.HOLLOW_FLESH, B.HOLLOW_RESIN
DECK, GRATE, LAMP, VEIN, CONDUIT = B.HOLLOW_DECK, B.HOLLOW_GRATE, B.HOLLOW_LAMP, B.HOLLOW_VEIN, B.HOLLOW_CONDUIT
BARS, SEAL, SPINES, STAIRS, PAD = B.HOLLOW_BARS, B.HOLLOW_DOOR, B.HOLLOW_SPINES, B.HOLLOW_STAIRS, B.HOLLOW_PAD
BELT, GULLET, VAULT = B.HOLLOW_BELT, B.HOLLOW_GULLET, B.HOLLOW_VAULT
DIRT, COARSE = B.bid("dirt"), B.bid("coarse_dirt")
NORTH, EAST, SOUTH, WEST = B.N, B.E, B.S, B.W
UPPER = 16                 # door meta: the upper half
PIPE_Y, PIPE_X = 0, 1             # pipe meta: its axis

# the devices that keep a captive (a maw holds her only while it marks her; rest niches, the skin vat, the vines and the
# Cantor's dais never hold one) - their slots are the hive's capacity
CAPTIVE_KINDS = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "echo", "stand", "pen")
SLOTS = {"dynamo": 3, "pen": PEN_ROOM}   # every other device holds one (a pen: hollow.PEN_ROOM, read by everyone)
# how many of each a hive builds (small, medium, large) and what its doctrine adds; never more than the halls have slots for
COUNTS = {"frame": (4, 6, 8), "cocoon": (2, 3, 4), "loom": (3, 4, 6), "organ": (3, 4, 5), "cradle": (2, 3, 4), "stand": (2, 3, 4),
          "memory": (1, 1, 1), "dynamo": (1, 1, 1), "vault": (6, 8, 10), "pen_up": (3, 5, 5), "pen_down": (2, 3, 3)}
PLUS = {"harvest": {"frame": 2, "cocoon": 2}, "labor": {"loom": 2, "dynamo": 1}, "archive": {"stand": 2, "memory": 1},
        "transport": {}, "choir": {"organ": 2}}
# berth columns (three tiers each) in transport racks A, B and C
RACKS = {"small": (4, 0, 0), "medium": (4, 4, 0), "large": (4, 4, 4)}
RACKS_TRANSPORT = {"small": (4, 4, 0), "medium": (4, 6, 0), "large": (4, 6, 6)}

# device slots, in the order a hive fills them
FRAME_X = (10, 13, 16, 19, 22, 25, 34, 37, 40, 43)                  # z 20, over the belt (x 28..30, 46..48: the catwalks)
LOOM_X = (15, 18, 21, 24, 33, 36, 39, 42)                           # z 36, desks at z 37 against the wall of pipes
COCOON_XZ = ((6, 13), (10, 13), (14, 13), (18, 13), (8, 10), (12, 10), (16, 10))
CRADLE_X = (6, 10, 14, 18)                                          # hanging at y -4 over z 6
ORGAN_X = (24, 26, 28, 30, 32)                                      # alcoves at z 4
STAND_XZ = ((43, 7), (47, 7), (51, 7), (47, 12), (43, 12), (51, 12))
MEMORY_XZ = ((25, 44), (25, 46))
DYNAMO_X = (40, 16)                                                 # axles at y -11, z 29
VAULT_Z = (20, 21, 22, 23, 25, 26, 27, 28, 29, 30)                  # x 50, east of the gullet
RACK_X = (6, 8, 10, 12, 14, 16, 18)
TIERS = (-14, -13, -12)
GATE_X = (29, 30)
CATWALK_X = ((28, 29, 30), (46, 47, 48))                            # from the organ and the gallery over the lane and belt
PATROL = ((4, 1, 4), (16, 1, 4), (29, 1, 4), (40, 1, 4), (42, 1, 14), (42, 1, 24), (48, 1, 27), (48, 1, 42), (54, 1, 52),
          (30, 1, 55), (10, 1, 55), (9, 1, 45), (9, 1, 32), (9, 1, 19), (4, 1, 12))

# the display gallery's tastes: the hive's cold way of keeping the people it studies - slow turns, cold or violet or green
# fields, a veil, the scanning line always on, a low hum.  The pose stays the stand's most neutral (upright, arms low, no
# strain at all): clean_cfg holds the envelope, and these values never ask for more than a still, upright stand.
TASTES = (
    ("violet", ("#8a5cff", "#9b6dff", "#7d4fe8"), ("#c9b0ff", "#a884ff")),
    ("green", ("#5dff8a", "#3cf09e", "#62e8a6"), ("#a8ffc8", "#5dff8a")),
    ("cold", ("#dff4ff", "#e8f0ff", "#cfe6ff"), ("#f2f9ff", "#bfe0ff")),
)


CAP = {"frame": len(FRAME_X), "loom": len(LOOM_X), "cocoon": len(COCOON_XZ), "cradle": len(CRADLE_X), "organ": len(ORGAN_X),
       "stand": len(STAND_XZ), "memory": len(MEMORY_XZ), "dynamo": len(DYNAMO_X), "vault": len(VAULT_Z), "pen_up": 5, "pen_down": 3}


def _count(kind, size, doctrine):
    """How many of a kind this hive builds: its size's count, the doctrine's extra, no more than the slots."""
    return min(COUNTS[kind][SIZES.index(size)] + PLUS.get(doctrine, {}).get(kind, 0), CAP[kind])


# the display settings a v1 gallery's stands were frozen with (v1's output is pinned - tests/test_hive_v1_pin.py: an old
# save re-stamps its hives from build_hive at every load): a setting display_cfg gains later (the Shock interval) is not
# written onto them; the stand fills its default in wherever a stand's cfg lacks it (display.py reads every cfg through
# clean_cfg).  Generator v2 is not frozen: its stands take every current setting (gallery_cfg).
V1_GALLERY_KEYS = ("rot", "face", "sway", "height", "bob", "tilt", "arm", "leg", "hip", "slack", "waist", "cuffs", "color",
                   "field", "glow", "veil", "pulse", "sparks", "hum", "scan", "light")


def gallery_cfg(seed):
    """The display settings a hive keeps its gallery at (a cleaned display_cfg dict, the same on every stand it builds;
    seeded by the hive's seed alone, so its size and doctrine never change its taste)."""
    rng = random.Random(hash64(seed, "hollow:gallery"))
    _taste, fields, colors = rng.choice(TASTES)
    still = rng.random() < 0.3
    raw = {"rot": 0.0 if still else round(rng.uniform(3.0, 12.0), 1), "sway": round(rng.uniform(2.0, 8.0), 1) if still else 0.0,
           "face": 180.0, "height": round(rng.uniform(0.45, 0.8), 2), "bob": round(rng.uniform(0.05, 0.25), 2), "tilt": 0.0,
           "arm": round(rng.uniform(0.08, 0.2), 3), "leg": round(rng.uniform(0.02, 0.08), 3), "hip": round(rng.uniform(2.0, 8.0), 1),
           "slack": round(rng.uniform(0.5, 0.8), 2), "waist": False, "cuffs": rng.choice(("ring", "band")),
           "color": rng.choice(colors), "field": rng.choice(fields), "glow": round(rng.uniform(0.35, 0.6), 2),
           "veil": round(rng.uniform(0.3, 0.65), 2), "pulse": round(rng.uniform(0.15, 0.4), 2), "sparks": round(rng.uniform(0.0, 0.2), 2),
           "hum": round(rng.uniform(0.1, 0.3), 2), "scan": True, "light": round(rng.uniform(0.3, 0.5), 2)}
    return DC.clean_cfg(raw)[0]


def gallery_cfg_v1(seed):
    """gallery_cfg as v1 builds it: the keys v1 was frozen with (V1_GALLERY_KEYS)."""
    cfg = gallery_cfg(seed)
    return {k: cfg[k] for k in V1_GALLERY_KEYS if k in cfg}


class _Hive:
    def __init__(self, seed, doctrine, size):
        self.seed, self.doctrine, self.size = seed, doctrine, size
        self.salt = hash64(seed, "hollow:hive:lining") & 0xFFFF
        self.b = {}               # (x, y, z) -> (bid, meta)
        self.open = set()         # cells carved to air (a lining never goes there)
        self.tiles = {}
        self.devices = []
        self.pens = []
        self.rooms = {}
        self.vaults = []
        self.reserved = set()     # cells kept clear of veins and spawn points (devices, their stands, ways through)
        self.counter = {}
        self.anchors = []

    # ------------------------------------------------------------------------------------------------ primitives
    def put(self, x, y, z, bid, meta=0):
        p = (x, y, z)
        self.b[p] = (bid, meta)
        if bid:
            self.open.discard(p)
        else:
            self.open.add(p)

    def fill(self, x0, y0, z0, x1, y1, z1, bid, meta=0):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    self.put(x, y, z, bid, meta)

    def bid(self, x, y, z):
        """What will stand in this cell once stamped (None: the land's own, unknown here)."""
        v = self.b.get((x, y, z))
        if v is not None:
            return v[0]
        if 0 <= x < W and 0 <= z < D:
            if 1 <= y <= Y_MAX:
                return AIR
            if -7 <= y <= -1:
                return DECK if y == -1 else DIRT
        return None

    def _noise(self, x, y, z):
        return ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791) ^ self.salt) & 1023

    def carve(self, name, x0, y0, z0, x1, y1, z1, wall=CARAPACE, floor=DECK, ceil=DECK, rib=5, flesh=0):
        """An air volume lined on all six faces (walls ribbed with bone every `rib` blocks, `flesh` patches in 1024) - a
        lining never closes a cell some other volume has opened, so halls and corridors join where they meet."""
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                for y in range(y0 - 1, y1 + 2):
                    p = (x, y, z)
                    if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
                        self.b[p] = (AIR, 0)
                        self.open.add(p)
                        continue
                    if p in self.open or p in self.b:
                        continue
                    if y == y0 - 1:
                        m = floor
                    elif y == y1 + 1:
                        m = ceil
                    else:
                        along = z if x in (x0 - 1, x1 + 1) else x
                        m = BONE if rib and along % rib == 0 else wall
                        if m == wall and flesh and self._noise(x, y, z) < flesh:
                            m = FLESH
                    self.b[p] = (m, 0)
        if name:
            self.rooms[name] = [x0, y0, z0, x1, y1, z1]

    def under(self, x, y, z, bid=DECK):
        """A lining block under (x, y, z) if nothing is there yet (under stairs, a pipe or resin floor)."""
        if (x, y - 1, z) not in self.b:
            self.b[(x, y - 1, z)] = (bid, 0)

    def door(self, x, y, z, f):
        """A locked seal-door: the hive keeps them shut; its people hold the key."""
        self.put(x, y, z, SEAL, f | B.DOOR_LOCKED)
        self.put(x, y + 1, z, SEAL, f | UPPER | B.DOOR_LOCKED)

    def reserve(self, *cells):
        for c in cells:
            self.reserved.add(tuple(c))

    def _next(self, kind):
        n = self.counter[kind] = self.counter.get(kind, 0) + 1
        return "%s:%d" % (kind, n)

    def device(self, kind, a, f, stand, room, **extra):
        did = self._next(kind)
        slots = SLOTS.get(kind, 1)
        x, y, z = a
        self.put(x, y, z, B.HOLLOW_DEVICE[kind], f)
        self.tiles[(x, y, z)] = {"type": "hdev", "kind": kind, "dev": did, "v": 1, "f": f, "occ": [None] * slots, "pw": 1.0,
                                 "st": {}, "cfg": {}}
        d = {"id": did, "kind": kind, "a": [x, y, z], "f": f, "slots": slots, "stand": list(stand), "room": room}
        d.update(extra)
        self.devices.append(d)
        self.reserve(a, stand)
        return d

    # ------------------------------------------------------------------------------------------------ the land
    def columns(self):
        out = {}
        for x in range(-SKIRT, W + SKIRT):
            for z in range(-SKIRT, D + SKIRT):
                r = max(-x, x - (W - 1), -z, z - (D - 1), 0)
                if r == 0:
                    out[(x, z)] = (-1, 1, DECK)
                else:
                    out[(x, z)] = (-1 - r // 2, 1 + r // 2, COARSE)
        return out

    # ------------------------------------------------------------------------------------------------ above ground
    def surface_floor(self):
        for x in range(W):
            for z in range(D):
                self.b[(x, 0, z)] = (DECK, 0)

    def outer_wall(self):
        ring = set()
        for i in range(W):
            for t in (0, 1, W - 2, W - 1):
                ring.add((i, t))
                ring.add((t, i))
        for (x, z) in ring:
            along = x if z in (0, 1, D - 2, D - 1) else z
            corner = (x < 2 or x > W - 3) and (z < 2 or z > D - 3)
            pillar = along % 6 == 0 and not (z < 2 and 28 <= x <= 31)
            if z < 2 and x in (28, 31):
                pillar = True                                    # the gate's own bone frame
            top = 9 if corner else 8 if pillar else 6
            for y in range(1, top + 1):
                self.put(x, y, z, BONE if (pillar or corner) else CARAPACE)
            outer = x == 0 or z == 0 or x == W - 1 or z == D - 1
            if outer and not pillar and not corner and along % 2 == 0:
                self.put(x, 7, z, SPINES)
            inner = x in (1, W - 2) or z in (1, D - 2)
            if inner and not corner and not pillar and along % 6 == 3 and not (z < 2 and 28 <= x <= 31):
                self.put(x, 4, z, LAMP)
        # the gate: the inner layer holds the seal-doors, the outer layer is opened round them; a bone lintel over both,
        # three blocks up (the snow lies deep in the open courtyard behind it: a lintel right over the doors' tops would
        # leave too little headroom over the step up onto it - nav's 1.75 + the rise)
        for x in GATE_X:
            self.fill(x, 1, 0, x, 3, 0, AIR)
            self.door(x, 1, 1, NORTH)
            self.put(x, 3, 1, AIR)
            self.fill(x, 4, 0, x, 6, 1, BONE)
            self.put(x, 7, 1, SPINES)
        # a path out over the terraces (the stamp blends the land beyond)
        for x in range(28, 32):
            for z in range(-SKIRT, 0):
                for y in range(-3, 1):
                    self.put(x, y, z, DECK if (y == 0 and x in GATE_X) else COARSE)
                self.fill(x, 1, z, x, 3, z, AIR)
        self.reserve((29, 1, -1), (30, 1, -1), (29, 1, 0), (30, 1, 0), (29, 1, 1), (30, 1, 1), (29, 1, 2), (30, 1, 2))
        self.anchors.append({"k": "gate", "p": [29, 1, 1], "s": [29, 1, 3], "f": NORTH, "outside": [29, 1, -1], "inside": [29, 1, 3]})

    def pad(self):
        for x in range(22, 35):
            for z in range(6, 19):
                if x in (22, 34) and z in (6, 18):
                    self.put(x, 1, z, BONE)                     # a lumen node on a bone stub at each corner (too tall to hop onto)
                    self.put(x, 2, z, LAMP)
                else:
                    self.put(x, 1, z, PAD)
                    self.reserve((x, 1, z))
        self.anchors.append({"k": "pad", "p": [28, 1, 12], "s": [28, 1, 12], "f": NORTH})

    def pen(self, x0, z0, x1, z1, y, door, f, surface, room):
        """A cell of ribbed bars three high round x0..x1, z0..z1 (feet at y) with a locked seal-door in its bars, a resin
        floor; open to the sky above ground - and over the door itself, where no bar spans it: snow lies on both sides
        of it there, and a lintel right over the door's top would leave too little headroom over the step up onto it (nav's
        1.75 + the rise).  Nobody climbs out over it: the door's top is two blocks over the floor."""
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if x0 <= x <= x1 and z0 <= z <= z1:
                    self.put(x, y - 1, z, RESIN)
                    if not surface:
                        self.under(x, y - 1, z, DECK)
                    continue
                for yy in range(y, y + 3):
                    self.put(x, yy, z, BARS)
        dx, dz = B.DIRS[f]
        self.door(door[0], y, door[2], f)
        if surface:
            self.put(door[0], y + 2, door[2], AIR)
        outside = [door[0] + dx, y, door[2] + dz]
        inside = [door[0] - dx, y, door[2] - dz]
        cells = [[x, y, z] for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)]
        pid = self._next("pen")
        rec = {"id": pid, "cells": cells, "door": [door[0], y, door[2]], "outside": outside, "inside": inside, "surface": surface}
        self.pens.append(rec)
        centre = [(x0 + x1) // 2, y, (z0 + z1) // 2]
        self.devices.append({"id": pid, "kind": "pen", "a": centre, "f": f, "slots": SLOTS["pen"], "stand": outside, "room": room,
                             "door": rec["door"], "inside": inside, "surface": surface})
        self.reserve(outside, rec["door"], *[tuple(c) for c in cells])

    def surface_pens(self):
        for i in range(_count("pen_up", self.size, self.doctrine)):
            z0 = 23 + 4 * i
            self.pen(4, z0, 6, z0 + 2, 1, (7, 1, z0 + 1), EAST, True, "courtyard")

    def vine_gantry(self):
        # a bone post with an arm reaching out over the basin; the vine hangs from the arm's end
        self.fill(12, 1, 32, 12, 5, 32, BONE)
        self.fill(10, 5, 32, 11, 5, 32, BONE)
        self.put(12, 6, 32, SPINES)
        self.device("vine", (10, 4, 32), WEST, (10, 1, 32), "courtyard")
        self.reserve((10, 2, 32), (10, 3, 32))

    def quarters(self):
        x0, z0, x1, z1 = 44, 4, 56, 22
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                if edge:
                    along = z if x in (x0, x1) else x
                    for y in range(1, 6):
                        self.put(x, y, z, BONE if along % 4 == 0 else LAMP if (y == 3 and along % 4 == 2) else CARAPACE)
                    if along % 2 == 1:
                        self.put(x, 7, z, SPINES)
                roof_lamp = x in (47, 50, 53) and z in (7, 11, 15, 19)
                self.put(x, 6, z, LAMP if roof_lamp else CARAPACE)
        self.fill(x0, 1, 12, x0, 3, 13, AIR)                  # the doorway, on the courtyard side
        self.rooms["quarters"] = [x0 + 1, 1, z0 + 1, x1 - 1, 5, z1 - 1]
        # rest niches along the long walls (one per unit of the crew this size grows), the skin vat at the north end
        n = sum(CREW[self.size].values())
        slots = [(55, z, WEST, (54, 1, z)) for z in range(5, 22)]
        slots += [(45, z, EAST, (46, 1, z)) for z in list(range(5, 11)) + list(range(15, 22))]
        for (x, z, f, st) in slots[:n]:
            self.device("rest", (x, 1, z), f, st, "quarters")
        self.device("skinvat", (50, 1, 6), SOUTH, (50, 1, 7), "quarters")
        for x in (47, 53):                                    # veins down the end walls either side of the vat
            for z, f in ((5, SOUTH), (21, NORTH)):
                self.put(x, 3, z, VEIN, f)

    def maw_hood(self):
        """The bone-ribbed hood over the ramp's mouth: the Sorting Maw's arch (3 wide, 4 high) with an outer rib like a jaw's
        lip, the ramp's roof stepping down to the courtyard, every exposed top at least two blocks up (nobody hops onto it)."""
        self.fill(53, 1, 26, 55, 4, 29, AIR)                  # the approach and the arch's mouth stay open
        # the outer rib (z 28) and the arch (z 29)
        self.fill(51, 1, 28, 51, 5, 28, BONE)
        self.fill(57, 1, 28, 57, 5, 28, BONE)
        self.fill(51, 6, 28, 57, 6, 28, BONE)
        self.fill(52, 1, 29, 52, 4, 29, BONE)
        self.fill(56, 1, 29, 56, 4, 29, BONE)
        self.fill(52, 5, 29, 56, 5, 29, BONE)
        self.fill(51, 1, 29, 51, 5, 29, CARAPACE)
        self.fill(57, 1, 29, 57, 5, 29, CARAPACE)
        self.fill(52, 6, 29, 56, 6, 29, CARAPACE)
        for x in (52, 54, 56):
            self.put(x, 7, 28, SPINES)
        # over the stepping ramp: walls x 52 / 56, the shell to the outer wall (x 57), ribs at x 51
        for i in range(0, 5):
            z = 30 + i
            roof = 5 - i
            top = roof if i == 0 else roof + 1                # a shell over the roof, as high as the step above's
            for x in range(52, 58):
                for y in range(max(roof, 1), top + 1):
                    self.put(x, y, z, BONE if (x in (52, 56) and z % 2 == 0) else CARAPACE)
            for x in (52, 56, 57):
                for y in range(1, top + 1):
                    if (x, y, z) not in self.open:
                        self.put(x, y, z, BONE if (x != 57 and z % 2 == 0) else CARAPACE)
            if z % 2 == 0:
                self.fill(51, 1, z, 51, top + 1, z, BONE)
            for x in (53, 55):
                self.put(x, top + 1, z, SPINES)
        self.reserve(*[(x, 1, z) for x in range(53, 56) for z in range(26, 30)])

    # ------------------------------------------------------------------------------------------------ the ramp
    def ramp(self):
        """Fifteen steps down from the maw (step 0's stairs at the deck, y 0) to the vestibule (step 14's at y -14), every
        step with four air blocks over it, lined on both sides and roofed."""
        for i in range(15):
            z = 30 + i
            self.carve(None, 53, 1 - i, z, 55, 4 - i, z, rib=0)
            for x in range(53, 56):
                self.put(x, -i, z, STAIRS, NORTH)            # ascending north, toward the maw
                self.under(x, -i, z)
                self.reserve((x, 1 - i, z))
        for x in range(52, 57):
            self.b.pop((x, 1, 35), None)                     # the last roofed step's lining would sit on the courtyard
        self.rooms["ramp"] = [53, -13, 30, 55, 4, 44]
        self.rooms["maw"] = [53, 1, 26, 55, 4, 29]

    # ------------------------------------------------------------------------------------------------ below ground
    def halls(self):
        self.carve("hall", 6, -14, 19, 50, -7, 38, flesh=60)        # the factory (z 19: the frames' service lane)
        self.carve("organ", 22, -14, 3, 36, -4, 16, rib=4, flesh=90)
        self.carve("gallery", 40, -14, 3, 55, -8, 16, rib=4)
        self.carve("cradles", 3, -14, 3, 20, -4, 16, ceil=FLESH, flesh=200)
        self.carve("racks", 4, -14, 41, 21, -9, 56, rib=6)
        self.carve("memory", 23, -14, 41, 27, -10, 47, rib=3, flesh=300)
        self.carve("echo", 33, -14, 41, 36, -10, 47, rib=3, flesh=300)
        self.carve("spine", 29, -14, 39, 31, -10, 48, rib=3)
        self.carve("pens", 23, -14, 49, 36, -11, 55, rib=0, flesh=120)
        self.carve("vestibule", 38, -14, 41, 51, -8, 56, flesh=40)
        self.carve(None, 52, -14, 45, 56, -8, 56, flesh=40)          # its east end, beyond the ramp's walls
        self.rooms["vestibule"] = [38, -14, 41, 56, -8, 56]
        self.carve("corridor_cradles", 6, -14, 17, 8, -10, 18, rib=0)
        self.carve("corridor_organ", 28, -14, 17, 30, -9, 18, rib=0)
        self.carve("corridor_gallery", 46, -14, 17, 48, -9, 18, rib=0)
        self.carve("corridor_racks", 12, -14, 39, 14, -10, 40, rib=0)
        self.carve("corridor_vestibule", 44, -14, 39, 46, -10, 40, rib=0)
        self.carve(None, 28, -14, 44, 28, -12, 44, rib=0)            # doorways off the spine
        self.carve(None, 32, -14, 44, 32, -12, 44, rib=0)

    def catwalks(self):
        """From the organ and the gallery up over the frames' lane and the belt and down into the factory: three steps up
        in the corridor, a grate deck over the lane and the frame row, stairs over the belt (its items pass underneath) and
        three steps down."""
        for xs in CATWALK_X:
            for x in xs:
                self.put(x, -14, 17, STAIRS, SOUTH)
                self.put(x, -14, 18, DECK)
                self.put(x, -13, 18, STAIRS, SOUTH)
                self.put(x, -12, 19, STAIRS, SOUTH)          # the lane passes beneath, two high
                self.put(x, -14, 20, CONDUIT, PIPE_Y)
                self.put(x, -13, 20, CONDUIT, PIPE_Y)
                self.put(x, -12, 20, GRATE)
                self.put(x, -12, 21, STAIRS, NORTH)          # over the belt
                self.put(x, -14, 22, DECK)
                self.put(x, -13, 22, STAIRS, NORTH)
                self.put(x, -14, 23, STAIRS, NORTH)
                for c in ((x, -14, 19), (x, -13, 19), (x, -11, 19), (x, -11, 20), (x, -11, 21), (x, -12, 22), (x, -13, 23),
                          (x, -13, 17), (x, -12, 18)):
                    self.reserve(c)
            # a rail of bars along both sides: nobody steps off onto the feed pipes' tops or drops onto the belt
            for x in (xs[0] - 1, xs[-1] + 1):
                for z in (19, 20, 21):
                    self.put(x, -11, z, BARS)

    def factory(self):
        y = -14
        # the conveyor: from x 9 east along z 21 to the gullet, the vaults beside it and on along the east wall
        self.belts = []
        for x in range(9, 49):
            self.put(x, y, 21, BELT, EAST)
            self.belts.append([x, y, 21, EAST])
        self.gullet = [49, y, 21]
        self.put(49, y, 21, GULLET)
        self.tiles[(49, y, 21)] = {"type": "chest", "inv": [None] * B.CONTAINER[GULLET], "owner": None, "plot": "hive"}
        self.anchors.append({"k": "gullet", "p": [49, y, 21], "s": [49, y, 22], "f": NORTH})
        self.reserve((49, y, 22), (49, y, 20))
        for z in VAULT_Z[:_count("vault", self.size, self.doctrine)]:
            self.put(50, y, z, VAULT, WEST)
            self.tiles[(50, y, z)] = {"type": "chest", "inv": [None] * B.CONTAINER[VAULT], "owner": None, "plot": "hive"}
            st = [49, y, z] if z != 21 else [49, y, 22]
            self.vaults.append([50, y, z])
            self.anchors.append({"k": "vault", "p": [50, y, z], "s": st, "f": WEST})
            self.reserve(tuple(st))
        # the frame row: harvest frames in alcoves between glowing feed pipes, a Keeper's lane behind them (z 19)
        n = _count("frame", self.size, self.doctrine)
        built = set(FRAME_X[:n])
        walk = {x for xs in CATWALK_X for x in xs}
        for x in range(9, 49):
            if x in FRAME_X or x in walk:
                continue
            self.fill(x, y, 20, x, -12, 20, CONDUIT, PIPE_Y)
        for x in FRAME_X:
            if x in built:
                self.device("frame", (x, y, 20), SOUTH, (x, y, 19), "hall")
            self.reserve((x, y, 19), (x, -13, 20), (x, -12, 20), (x, -11, 20))
        # the labor looms: seats at z 36 facing their desks (z 37, the browser draws them; a feed pipe runs beneath) and the
        # wall of pipes behind (z 38, open where the corridors leave the hall)
        for x in range(6, 51):
            if 12 <= x <= 14 or 29 <= x <= 31 or 44 <= x <= 46:
                continue
            self.fill(x, y, 38, x, -8, 38, CONDUIT if x % 2 == 0 else BONE, PIPE_Y if x % 2 == 0 else 0)
        for x in LOOM_X[:_count("loom", self.size, self.doctrine)]:
            self.device("loom", (x, y, 36), SOUTH, (x, y, 35), "hall")
            self.put(x, y, 37, CONDUIT, PIPE_X)
            self.reserve((x, -13, 37), (x, -12, 37))
        # the Lumen Dynamo: an axle in the air, its walkers under it (the wheel's space kept clear)
        for k, ax in enumerate(DYNAMO_X[:_count("dynamo", self.size, self.doctrine)]):
            walk3 = [[ax - 1, y, 29], [ax, y, 29], [ax + 1, y, 29]]
            self.device("dynamo", (ax, -11, 29), SOUTH, (ax, y, 25), "hall", walk=walk3)
            for c in walk3:
                self.anchors.append({"k": "walker", "p": c, "s": c, "f": SOUTH, "dev": "dynamo:%d" % (k + 1)})
            for xx in range(ax - 3, ax + 4):
                for zz in range(26, 33):
                    for yy in range(-14, -7):
                        self.reserve((xx, yy, zz))
        # a column of conduit under a cone of chitin hanging from the ceiling
        self.fill(27, y, 29, 27, -10, 29, CONDUIT, PIPE_Y)
        self.put(27, -9, 29, CARAPACE)
        self.fill(26, -8, 28, 28, -8, 30, CARAPACE)
        for xx in range(25, 30):
            for zz in range(27, 32):
                if abs(xx - 27) + abs(zz - 29) <= 3:
                    self.put(xx, -7, zz, CARAPACE)
        # Nutrient Vine #2, hanging from a knot of flesh in the ceiling
        self.put(30, -7, 34, FLESH)
        self.device("vine", (30, -8, 34), SOUTH, (30, y, 34), "hall")
        self.reserve(*[(30, yy, 34) for yy in range(-14, -8)])

    def organ(self):
        """The Choir Organ against the north wall: a bone facade with glowing conduit pipes rising to the dark, alcoves at
        its foot, the Cantor's dais facing it under a ring of bone pillars."""
        y = -14
        for x in range(22, 37):
            for yy in range(y, -3):
                self.put(x, yy, 3, BONE)
                self.put(x, yy, 4, BONE)
        for x in range(23, 36, 2):                            # the back rank of pipes
            self.fill(x, -13, 3, x, -4 - abs(x - 29) // 2, 3, CONDUIT, PIPE_Y)
        for x in ORGAN_X:                                     # the front rank, over the alcoves
            self.fill(x, y, 4, x, -12, 4, AIR)
            self.fill(x, -11, 4, x, -5 - abs(x - 28) // 2, 4, CONDUIT, PIPE_Y)
        for x in ORGAN_X[:_count("organ", self.size, self.doctrine)]:
            self.device("organ", (x, y, 4), SOUTH, (x, y, 5), "organ")
        for x in ORGAN_X:
            self.reserve((x, y, 5), (x, -13, 4), (x, -12, 4))
        self.device("nexus", (29, y, 10), NORTH, (29, y, 11), "organ")
        for (x, z) in ((27, 8), (31, 8), (27, 12), (31, 12)):
            self.fill(x, y, z, x, -4, z, BONE)
            self.put(x, -9, z, LAMP)

    def gallery(self):
        cfg = gallery_cfg_v1(self.seed)                # (v1's frozen settings: V1_GALLERY_KEYS)
        y = -14
        for (x, z) in STAND_XZ[:_count("stand", self.size, self.doctrine)]:
            did = self._next("stand")
            self.put(x, y, z, B.DISPLAY_STAND, 0)
            self.tiles[(x, y, z)] = {"type": "display", "v": 1, "by": None, "t": 0.0, "occ": None, "name": None, "since": None,
                                     "cool": 0.0, "cfg": dict(cfg)}
            self.devices.append({"id": did, "kind": "stand", "a": [x, y, z], "f": SOUTH, "slots": 1, "stand": [x, y, z + 1],
                                 "room": "gallery"})
        for (x, z) in STAND_XZ:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for yy in range(y, y + 4):
                        self.reserve((x + dx, yy, z + dz))
        self.cfg = cfg

    def cradles(self):
        y = -14
        # each chrysalis hangs from a stalk of ribbed bone grown down from the flesh ceiling: its anchor (the knot the cords
        # hang from) five blocks over the floor, the body curled in its membrane about a man's height lower (devices:
        # body_at = anchor - 3.6) - within a rescuer's reach from the floor
        for x in CRADLE_X[:_count("cradle", self.size, self.doctrine)]:
            for yy in range(-8, -3):
                self.put(x, yy, 6, BONE)
            self.device("cradle", (x, -9, 6), SOUTH, (x, y, 6), "cradles")
        for x in CRADLE_X:
            for yy in range(y, -9):
                self.reserve((x, yy, 6))
        for (x, z) in COCOON_XZ[:_count("cocoon", self.size, self.doctrine)]:
            self.put(x, DEEP, z, RESIN)                       # amber roots under the shell
            self.under(x, DEEP, z)
            self.device("cocoon", (x, y, z), NORTH, (x, y, z - 1), "cradles")
            self.reserve((x, -13, z), (x, -12, z))

    def racks(self):
        """Transport racks: coffin pods three high in a bone lattice, each pod two cells long from its anchor toward its
        foot (the browser draws them); a glowing feed pipe in the floor under the feet keeps the pods' ends clear."""
        cols = (RACKS_TRANSPORT if self.doctrine == "transport" else RACKS)[self.size]
        # (anchor row z, facing, foot row, backing row, stand row)
        rows = ((42, SOUTH, 43, 41, 44), (55, NORTH, 54, 56, 53), (49, NORTH, 48, 50, 47))
        for (n, (za, f, zf, zb, zs)) in zip(cols, rows):
            if not n:
                continue
            xs = RACK_X[:n]
            x0, x1 = xs[0] - 1, xs[-1] + 1
            for x in range(x0, x1 + 1):
                lattice = x not in xs
                for yy in range(-14, -10):
                    for z in (za, zf):
                        if lattice or yy == -11:
                            self.put(x, yy, z, BONE)
                if not (za == 42 and x >= 12):                # the corridor comes in behind rack A's east end
                    for yy in range(-14, -10):
                        self.put(x, yy, zb, BONE if x % 2 else CARAPACE)
                self.put(x, DEEP, zf, CONDUIT, PIPE_X)
                self.under(x, DEEP, zf)
            for x in xs:
                for t in TIERS:
                    self.device("berth", (x, t, za), f, (x, -14, zs), "racks")
                self.reserve((x, -14, zs), (x, -14, zf), (x, -13, zf), (x, -12, zf))
        for z in (44, 50, 55):
            self.put(22, -12, z, LAMP)                        # in the east wall (the memory cell's and the pens' too)

    def memory_echo(self):
        y = -14
        for i, (x, z) in enumerate(MEMORY_XZ[:_count("memory", self.size, self.doctrine)]):
            self.device("memory", (x, y, z), EAST, (x, y, z - 1 if i == 0 else z + 1), "memory")
        self.device("echo", (34, y, 44), WEST, (34, y, 43), "echo")
        self.reserve((27, y, 44), (28, y, 44), (32, y, 44), (33, y, 44), (25, y, 45), (26, y, 44))

    def under_pens(self):
        for (x0, door_x) in ((24, 25), (29, 30), (33, 34))[:_count("pen_down", self.size, self.doctrine)]:
            self.pen(x0, 52, x0 + 2, 54, -14, (door_x, -14, 51), NORTH, False, "pens")

    def maw(self):
        self.device("maw", (54, 1, 29), SOUTH, (54, 1, 28), "maw")

    # ------------------------------------------------------------------------------------------------ light
    def light(self):
        """Lumen nodes set into the floors in a lattice (no walked cell more than a few blocks from one), veins on the hall
        walls, lamps in the ceilings - the browser lights a cell from emitters within about six blocks."""
        choir = self.doctrine == "choir"
        # nodes in the floors on a lattice whose Manhattan balls tile the plane: no floor cell more than 4 blocks from one
        # in the courtyard (one in 41 cells), 3 below (one in 25)
        for x in range(2, W - 2):
            for z in range(2, D - 2):
                if (x + 9 * z) % 41 == 0:
                    self._floor_lamp(x, 0, z, 2, W - 3, 2, D - 3)
        for name in ("hall", "organ", "gallery", "cradles", "racks", "memory", "echo", "spine", "pens", "vestibule",
                     "corridor_cradles", "corridor_organ", "corridor_gallery", "corridor_racks", "corridor_vestibule"):
            x0, _, z0, x1, _, z1 = self.rooms[name]
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if (x + 7 * z) % 25 == 0:
                        self._floor_lamp(x, DEEP, z, x0, x1, z0, z1)
        # the pens take no node in their resin floors: one over each below ground, one in the wall behind each above;
        # nodes in the factory's north wall over the frames' lane, and in the ramp's walls every third step
        for p in self.pens:
            x, y, z = p["cells"][len(p["cells"]) // 2]
            if p["surface"]:
                self.put(1, 2, z, LAMP)
            else:
                self.put(x, -10, z, LAMP)
        for x in range(8, 51, 6):
            if (x, -12, 18) in self.b and B.SHAPE[self.b[(x, -12, 18)][0]] == "cube":
                self.put(x, -12, 18, LAMP)
        for i in range(0, 15, 3):
            for x in (52, 56):
                self.put(x, 3 - i, 30 + i, LAMP)
        self.put(54, 2, 34, LAMP)                             # the hood's lip, over the courtyard south of it
        # veins along the walls at shoulder height, lamps in the ceilings (more of both for a choir hive)
        step = 3 if choir else 5
        for name in ("hall", "organ", "gallery", "cradles", "racks", "vestibule", "spine", "memory", "echo", "pens"):
            x0, y0, z0, x1, y1, z1 = self.rooms[name]
            yv = y0 + 3
            for x in range(x0, x1 + 1):
                for (z, wz, f) in ((z0, z0 - 1, SOUTH), (z1, z1 + 1, NORTH)):
                    if x % step == 2:
                        self._vein(x, yv, z, x, wz, f)
            for z in range(z0, z1 + 1):
                for (x, wx, f) in ((x0, x0 - 1, EAST), (x1, x1 + 1, WEST)):
                    if z % step == 2:
                        self._vein(x, yv, z, wx, z, f)
            cstep = 4 if choir else 6
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if x % cstep == 3 and z % cstep == 3:
                        c = self.b.get((x, y1 + 1, z))
                        if c is not None and c[0] in (DECK, FLESH, CARAPACE) and (x, y1, z) in self.open:
                            self.put(x, y1 + 1, z, LAMP)

    def _floor_lamp(self, x, y, z, x0, x1, z0, z1):
        """A node in the floor at this lattice point, or beside it when something stands there (bars, a belt, a wall)."""
        for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            if x0 <= x + dx <= x1 and z0 <= z + dz <= z1 and self._floor_ok(x + dx, y, z + dz):
                self.put(x + dx, y, z + dz, LAMP)
                return

    def _floor_ok(self, x, y, z):
        """A plain deck block with open air over it (a node set into the floor is below anything's body height)."""
        v = self.b.get((x, y, z))
        if v is None or v[0] != DECK:
            return False
        return self.bid(x, y + 1, z) == AIR

    def _vein(self, x, y, z, wx, wz, f):
        p = (x, y, z)
        w = self.b.get((wx, y, wz))
        if p in self.open and p not in self.reserved and w is not None and B.OPAQUE[w[0]] and B.SHAPE[w[0]] == "cube":
            self.put(x, y, z, VEIN, f)

    # ------------------------------------------------------------------------------------------------ people
    def standable(self, x, y, z):
        f = self.bid(x, y - 1, z)
        if f is None or not f or not B.SOLID[f] or B.SHAPE[f] != "cube":
            return False
        for yy in (y, y + 1, y + 2):
            v = self.bid(x, yy, z)
            if v is None or (v and B.SOLID[v]):
                return False
        return True

    def spawn_points(self, want=36):
        """Where the hive's people stand when it is founded: open floor spread through the courtyard and the halls."""
        rng = random.Random(hash64(self.seed, "hollow:hive:spawn"))
        cand = []
        for x in range(3, W - 3):
            for z in range(3, D - 3):
                for y in (1, -14):
                    if (x, y, z) in self.reserved or (x, y - 1, z) in self.reserved:
                        continue
                    if y == 1 and (22 <= x <= 34 and 6 <= z <= 18):
                        continue                              # not on the pad: the ship lands there
                    if self.standable(x, y, z) and all(self.standable(x + dx, y, z + dz) for dx, dz in B.DIRS):
                        cand.append((x, y, z))
        rng.shuffle(cand)
        picked = []
        for gap in (6, 4, 3, 2, 1):
            for c in cand:
                if len(picked) >= want:
                    break
                if c in picked:
                    continue
                if all(abs(c[0] - p[0]) + abs(c[2] - p[2]) >= gap or c[1] != p[1] for p in picked):
                    picked.append(c)
            if len(picked) >= want:
                break
        return [list(c) for c in picked]

    # ------------------------------------------------------------------------------------------------ all of it
    def build(self):
        self.surface_floor()
        self.ramp()
        self.halls()
        self.catwalks()
        self.outer_wall()
        self.pad()
        self.surface_pens()
        self.vine_gantry()
        self.quarters()
        self.maw_hood()
        self.maw()
        self.factory()
        self.organ()
        self.gallery()
        self.cradles()
        self.racks()
        self.memory_echo()
        self.under_pens()
        self.light()
        self.rooms["courtyard"] = [2, 1, 2, W - 3, TOP_Y, D - 3]
        spawn = self.spawn_points()
        nexus = next(d["a"] for d in self.devices if d["kind"] == "nexus")
        skin = next(d["a"] for d in self.devices if d["kind"] == "skinvat")
        rest = [d["a"] for d in self.devices if d["kind"] == "rest"]
        capacity = sum(d["slots"] for d in self.devices if d["kind"] in CAPTIVE_KINDS)
        anchors = []
        for d in self.devices:
            a = {"k": d["kind"], "p": d["a"], "s": d["stand"], "f": d["f"], "id": d["id"], "slots": d["slots"], "room": d["room"]}
            if "walk" in d:
                a["walk"] = d["walk"]
            anchors.append(a)
        anchors += self.anchors
        anchors.append({"k": "ramp_top", "p": [54, 1, 30], "s": [54, 1, 30], "f": NORTH})
        anchors.append({"k": "ramp_bottom", "p": [54, -14, 45], "s": [54, -14, 45], "f": NORTH})
        anchors += [{"k": "patrol", "p": list(p), "s": list(p), "f": NORTH} for p in PATROL]
        anchors += [{"k": "spawn", "p": p, "s": p, "f": NORTH} for p in spawn]
        return {
            "w": W, "d": D, "skirt": SKIRT, "seed": self.seed, "doctrine": self.doctrine, "size": self.size,
            "blocks": self.b, "columns": self.columns(), "tiles": self.tiles,
            "devices": self.devices, "pens": self.pens, "belts": self.belts, "gullet": self.gullet, "vaults": self.vaults,
            "pad": [28, 1, 12], "gate": {"doors": [[x, 1, 1] for x in GATE_X], "outside": [29, 1, -1], "inside": [29, 1, 3]},
            "ramp": {"top": [54, 1, 30], "bottom": [54, -14, 45]}, "nexus": nexus, "rest": rest, "skinvat": skin,
            "patrol": [list(p) for p in PATROL], "spawn": spawn, "rooms": self.rooms, "capacity": capacity,
            "gallery_cfg": self.cfg, "anchors": anchors,
        }


def build_hive(seed, doctrine="harvest", size="medium"):
    """One hive's blueprint in local coordinates (see the module docstring and docs/hollow.md).  Deterministic: seeded by
    `seed` alone; the doctrine and size choose how many devices fill the same halls."""
    if doctrine not in DOCTRINES:
        doctrine = "harvest"
    if size not in SIZES:
        size = "medium"
    return _Hive(int(seed), doctrine, size).build()
