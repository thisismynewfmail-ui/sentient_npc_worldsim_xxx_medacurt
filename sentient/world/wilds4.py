"""What stands alone in the country of a generation-4 world (docs/generation4.md): tombs, shrines, watchtowers, camps, and houses nobody
came back to.

One to a cell of the map at most, each a pure function of (seed, cell), so any worker makes the same: built once in world coordinates on
the ground as it lies there - a way of gates climbs the slope it finds, a barrow is dug into its own mound, a tower stands on a footing let
into the hill - then stamped chunk by chunk.  Each is of the people whose country it is (the nearest town's, else the land's own), and
no two peoples bury, pray or keep watch alike:

  tomb       a barrow, a stepped tomb, a temple front cut into a crag, a mausoleum over its vault, a house of ribs
  shrine     a way of gates, a ring of runes, trilithons, a round temple, a domed sanctuary, a tree with an altar in its roots, the two
             slabs, an idol of scrap, a ring for a star, the obelisk of vows
  tower      a lookout on legs, a round keep, a mud tower, a tower of staves, a house in a tree, a signal mast, stacked boxes, a spire
  ruin       a house of that people's own library, fallen in and grown over; now and then a whole hamlet of them about a dry well
  camp       a fire, some tents

Local coordinates: a to the right, c to the back, seen by whoever comes up to its front; the front looks down the hill.  What is kept in
them is kept in chests of the kit (tile "loot", sim/interact.py).
"""
import math
import random
from collections import OrderedDict

from ..core.rng import hash64
from . import blocks as B, kit as K
from .blight4 import Dead, _busy
from .chunk import CS, H
from .worldmap import BIOMES, WATER

CELL = 88                     # at most one to a square of this many blocks
REACH = 30                    # how far from its middle the largest of them reaches, its banks and all
b = B.bid
KID = B.KIT_ID
M = K.MAT_ID
AIR = 0
DIRS = ((0, -1), (1, 0), (0, 1), (-1, 0))
N_, E_, S_, W_ = 0, 1, 2, 3
KINDS = (("tomb", 1.0), ("shrine", 1.15), ("tower", 1.0), ("ruin", 1.7), ("camp", 0.45))
ROOM = {"tomb": 13, "shrine": 12, "tower": 8, "ruin": 12, "camp": 10}                 # the clear ground it asks for
ROUGH = {"tomb": 6, "shrine": 9, "tower": 6, "ruin": 4, "camp": 3}                    # how uneven it may be

LAND = {"desert": "sun", "savanna": "sun", "badlands": "sun", "jungle": "verdant", "swamp": "verdant", "bamboo_forest": "neo", "cherry_grove": "neo", "taiga": "frost", "tundra": "frost", "snowy_taiga": "frost",
        "giant_taiga": "frost", "mountains": "stone", "snowy_peaks": "stone", "alpine_meadow": "stone", "highlands": "stone", "wasteland": "ashen", "volcanic": "ashen", "tropical_beach": "verdant", "autumn_forest": "elder"}

# what each people builds of, out here: wall, fine wall, that wall grown old, floor, log, plank, roof and the stairs that go with it, stairs of
# stone, the kit's carved stuff, a brighter stone
STUFF = {
    "hearth": ("cobblestone", "stone_bricks", "mossy_stone_bricks", "stone_bricks", "log_oak", "planks_oak", "roof_shingle", "stairs_shingle", "stairs_stone", "greystone", "limestone"),
    "iron": ("bricks", "bricks", "dirty_bricks", "cobble_road", "log_dark", "planks_dark", "roof_slate", "stairs_slate", "stairs_brick", "cast_iron", "limestone_bricks"),
    "sun": ("adobe", "sandstone_bricks", "sandstone", "sandstone_bricks", "log_acacia", "planks_acacia", "roof_terracotta", "stairs_terracotta", "stairs_sandstone", "sandstone", "plaster_white"),
    "frost": ("cobblestone", "stone_bricks", "mossy_stone_bricks", "planks_pine", "log_pine", "planks_pine", "roof_shingle", "stairs_shingle", "stairs_stone", "greystone", "granite"),
    "verdant": ("mossy_cobblestone", "mossy_stone_bricks", "mossy_cobblestone", "planks_jungle", "log_jungle", "planks_jungle", "thatch", "stairs_thatch", "stairs_stone", "mossy", "jade_block"),
    "aurelian": ("limestone_bricks", "marble", "limestone", "marble_tiles", "log_oak", "planks_oak", "roof_terracotta", "stairs_terracotta", "stairs_marble", "marble", "marble"),
    "meridian": ("concrete_white", "concrete_gray", "concrete_stained", "polished_granite", "log_oak", "planks_oak", "roof_slate", "stairs_slate", "stairs_concrete", "concrete", "concrete_dark"),
    "ashen": ("rusted_iron", "metal_plate", "slag", "metal_grate", "log_dead", "planks_dark", "roof_tin", "stairs_tin", "stairs_copper", "rust", "blight_bone"),
    "stone": ("basalt_bricks", "stone_bricks", "cracked_stone_bricks", "polished_granite", "log_dark", "planks_dark", "roof_slate", "stairs_slate", "stairs_basalt", "basalt", "granite"),
    "neo": ("stone_bricks", "polished_granite", "mossy_stone_bricks", "polished_granite", "log_dark", "planks_dark", "roof_kawara", "stairs_kawara", "stairs_stone", "granite", "plaster_white"),
    "elder": ("ancient_bricks", "ancient_tiles", "ancient_bricks_mossy", "ancient_tiles", "log_oak", "planks_oak", "jade_block", "stairs_marble", "stairs_marble", "ancient", "white_composite"),
}
NAMES = ("wall", "fine", "old", "floor", "log", "plank", "roof", "rstair", "stair", "mat", "pale")
TREE = {"hearth": ("log_oak", "oak"), "iron": ("log_dead", None), "sun": ("log_palm", "palm"), "frost": ("log_pine", "spruce"), "verdant": ("log_jungle", "jungle"), "aurelian": ("log_oak", "oak"), "meridian": ("log_oak", "oak"),
        "ashen": ("log_dead", None), "stone": ("log_pine", "pine"), "neo": ("log_cherry", "blossom"), "elder": ("log_oak", "golden")}

EPITAPHS = ("WHO WAKES THIS ONE OWES IT AN ANSWER", "HE KEPT THE ROAD. KEEP IT FOR HIM", "SHE COUNTED US EVERY NIGHT\nCOUNT AGAIN", "SEVEN WENT IN\nSEVEN ARE WRITTEN\nTHERE ARE EIGHT", "NOT DEAD. SET DOWN",
            "WE GAVE BACK WHAT WAS LEFT", "THE NAME WAS TAKEN OFF AT THE FAMILY'S WISH", "DO NOT LEAVE A LIGHT. IT ONLY HOPES", "UNDER THIS STONE THE FIRST OF US\nAND WHAT IT WAS BUILT TO DO")
VOWS = ("WHAT YOU PROMISE HERE IS HEARD", "LEAVE SOMETHING OF YOURS\nTAKE NOTHING OF OURS", "WE ASKED FOR RAIN\nIT ASKED WHAT FOR", "STAND STILL. IT KNOWS THE ONES WHO DON'T", "GO BACK BEFORE THE LAMP DOES",
        "ALL WHO KNELT HERE WERE ANSWERED\nNONE OF THEM SAID HOW")


def rect(a0, c0, a1, c1):
    return {(a, c) for a in range(a0, a1 + 1) for c in range(c0, c1 + 1)}


def disc(r, oa=0, oc=0):
    R = int(math.ceil(r))
    return {(oa + a, oc + c) for a in range(-R, R + 1) for c in range(-R, R + 1) if a * a + c * c <= r * r + r * 0.35}


def rim(cells):
    return {q for q in cells if any((q[0] + da, q[1] + dc) not in cells for da in (-1, 0, 1) for dc in (-1, 0, 1))}


class Site(Dead):
    """A piece of country something is built on: its blocks in local coordinates, laid over the ground as it is."""

    def __init__(self, ctx, x, z, h, f, cult, biome, rng):
        super().__init__(ctx, x, z, h, rng)
        self.f, self.cult, self.biome = f, cult, biome
        s = STUFF[cult]
        for n, v in zip(NAMES, s):
            setattr(self, n, M[v] if n == "mat" else b(v))
        self.v = K.variant(cult, rng.choice((0, 1, 1, 2)))
        from .terrain2 import SURF, SAND, SNOW_BLOCK, STONE
        top, under, _n = SURF.get(biome, (b("grass"), b("dirt"), 3))
        self.soil, self.under = top, under if top != STONE else STONE
        self.sandy = top == SAND
        self.snowy = top == SNOW_BLOCK

    # -- where things are
    def at(self, a, c):
        x, z = ((a, c), (-c, a), (-a, -c), (c, -a))[self.f]
        return self.x + x, self.z + z

    def gr(self, a, c):
        return self.g(*self.at(a, c))

    def level(self, cells):
        """The height that asks least of the ground there."""
        hs = sorted(self.gr(a, c) for a, c in cells)
        return hs[len(hs) // 2]

    # -- setting things down
    def set(self, x, y, z, bid, meta=0, over=True):
        """over=False: only where nothing stands (ground that was cleared is free)."""
        if 2 < y < H - 4 and (over or not self.c.get((x, y, z), (0,))[0]):
            self.c[(x, y, z)] = (bid, meta)

    def put(self, a, y, c, bid, f=None, hi=0, over=True):
        x, z = self.at(a, c)
        self.set(x, y, z, bid, 0 if f is None else (f + self.f) & 3 | hi, over)

    def beam(self, a, y, c, bid, way=0):
        """A beam: way 0 upright, 1 along a, 2 along c."""
        x, z = self.at(a, c)
        self.set(x, y, z, bid, way if not way or not self.f & 1 else 3 - way)

    def piece(self, a, y, c, kind, f=0, v=None, loot=None, text=None):
        d = K.BY_KIND[kind]
        x, z = self.at(a, c)
        self.set(x, y, z, KID[kind], K.meta((f + self.f) & 3, self.v if v is None and d["vt"] == "style" else self.mat if v is None and d["vt"] == "mat" else v or 0))
        if d["container"]:
            self.tiles[(x, y, z)] = {"type": "chest", "loot": loot} if loot else {"type": "chest"}
        elif text:
            self.tiles[(x, y, z)] = {"type": "statue" if kind != "grave" else "grave", "text": text}

    def box(self, a0, y0, c0, a1, y1, c1, bid):
        for a in range(min(a0, a1), max(a0, a1) + 1):
            for c in range(min(c0, c1), max(c0, c1) + 1):
                for y in range(y0, y1 + 1):
                    self.put(a, y, c, bid(a, y, c) if callable(bid) else bid)

    def worn(self, share=0.3):
        """The wall of this place, weathered: fine, rough and old stone mixed."""
        r = self.rng

        def pick(a, y, c):
            q = r.random()
            return self.old if q < share else self.wall if q < share + 0.2 else self.fine
        return pick

    def pad(self, cells, y, top=None, clear=9, bank=4, under=None):
        """The ground levelled for these cells at y - filled up from below or cut down, everything over it cleared - and the land
        about it banked to it, a block of rise to a block of way."""
        cells = set(cells)
        for (a, c) in cells:
            g = self.gr(a, c)
            for yy in range(min(g, y) - 1, y):
                self.put(a, yy, c, under or self.under)
            for yy in range(y + 1, max(g + 7, y + clear) + 1):
                self.put(a, yy, c, AIR)
            self.put(a, y, c, (top(a, c) if callable(top) else top) or self.soil)
        ring, seen = cells, set(cells)
        for d in range(1, bank + 1):
            new = {(a + da, c + dc) for (a, c) in ring for da, dc in DIRS} - seen
            for (a, c) in new:
                g = self.gr(a, c)
                if g > y + d:
                    for yy in range(y + d + 1, g + 8):
                        self.put(a, yy, c, AIR)
                    self.put(a, y + d, c, self.soil)
                elif g < y - d:
                    for yy in range(g, y - d):
                        self.put(a, yy, c, self.under)
                    self.put(a, y - d, c, self.soil)
            seen |= new
            ring = new
        return y

    def way(self, y, c0, n, half=1, mat=None):
        """A path from the front out to the natural ground, a step at a time: c0 its first cell, n how far at most."""
        for k in range(n):
            c = c0 - k
            g = self.gr(0, c)
            nxt = y if abs(g - y) <= 0 else y + (1 if g > y else -1)
            for a in range(-half, half + 1):
                for yy in range(nxt + 1, max(nxt + 5, self.gr(a, c) + 5)):
                    self.put(a, yy, c, AIR)
                for yy in range(min(self.gr(a, c), nxt) - 1, nxt):
                    self.put(a, yy, c, self.under)
                self.put(a, nxt, c, mat or self.old)
                if nxt < y:                                    # (going down: the step hangs on the higher one behind it)
                    self.put(a, y, c, self.stair, S_)
                elif nxt > y:
                    self.put(a, nxt, c, self.stair, N_)
            if nxt == g and k > 1:
                return
            y = nxt

    def tree(self, a, y, c, h=None, dead=False):
        log, leaf = TREE[self.cult]
        rng = self.rng
        h = h or rng.randint(5, 8)
        lg, lv = b("log_dead") if dead or leaf is None else b(log), None if dead or leaf is None else B.LEAVES[leaf]
        for q in range(h):
            self.put(a, y + q, c, lg)
        if lv is None:
            for q in range(3):
                da, dc = DIRS[(q + rng.randrange(4)) & 3]
                k = h - 1 - q
                self.beam(a + da, y + k, c + dc, lg, 1 if da else 2)
                self.put(a + da * 2, y + k + 1, c + dc * 2, lg)
            return
        if leaf == "palm":
            for da, dc in DIRS + ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                for q in range(1, 4):
                    self.put(a + da * q, y + h - (q // 3) * 1, c + dc * q, lv, over=False) if abs(da) + abs(dc) == 1 or q < 3 else None
            self.put(a, y + h, c, lv)
            return
        for dy, r in ((-2, 2.2), (-1, 2.6), (0, 2.1), (1, 1.2)):
            for (da, dc) in disc(r):
                if (da or dc or dy >= 0) and rng.random() < 0.93:
                    self.put(a + da, y + h - 1 + dy, c + dc, lv, over=False)

    def growth(self, cells, y, share=0.12):
        """Something growing on ground that was laid: grass, moss, a fern."""
        rng = self.rng
        weeds = [b(n) for n in (("dead_bush", "pebbles") if self.sandy or self.cult == "ashen" else ("fern", "tall_grass", "moss_carpet", "leaf_litter"))]
        for (a, c) in cells:
            x, z = self.at(a, c)
            if rng.random() < share and self.c.get((x, y + 1, z), (0,))[0] == 0 and self.c.get((x, y, z), (0,))[0] and B.OPAQUE[self.c[(x, y, z)][0]]:
                self.put(a, y + 1, c, weeds[rng.randrange(len(weeds))])

    def by_chunk(self):
        out = {}
        for (x, y, z), v in self.c.items():
            out.setdefault((x >> 4, z >> 4), []).append((x & 15, y, z & 15, v[0], v[1]))
        t = {}
        for (x, y, z), v in self.tiles.items():
            if self.c.get((x, y, z), (0,))[0]:
                t.setdefault((x >> 4, z >> 4), []).append((x & 15, y, z & 15, v))
        return out, t


# ================================================================================================ tombs
def barrow(D):
    """A hill somebody made: two stones and a lintel, a passage, a round room, and whoever it was made for."""
    rng = D.rng
    R = rng.choice((8, 9))
    Ht = R - 1.6
    y = D.level(disc(R - 1))
    front = min(D.gr(a, -R - 1) for a in (-1, 0, 1))
    y = max(min(y, front + 1), front - 1)
    D.pad(disc(R + 0.6), y, clear=2, bank=5)
    stone = D.worn(0.45)
    # the mound, its skin of turf; inside it a room like a beehive
    for a in range(-R - 1, R + 2):
        for c in range(-R - 1, R + 2):
            top = None
            q0 = (a / (R + 0.4)) ** 2 + (c / (R + 0.4)) ** 2
            if q0 >= 1:
                continue
            Y = int(round(Ht * math.sqrt(1 - q0) + 0.3 * math.sin(a * 0.9 + c * 0.5)))
            for yy in range(1, Y + 1):
                q = (a / 4.6) ** 2 + ((c - 1) / 4.6) ** 2 + (max(0, yy - 1.4) / 3.6) ** 2
                if q < 0.72:
                    D.put(a, y + yy, c, AIR)
                elif q < 1.5:
                    D.put(a, y + yy, c, stone(a, yy, c))
                else:
                    D.put(a, y + yy, c, D.soil if yy == Y else D.under)
                top = yy
            if top and rng.random() < 0.12:
                D.put(a, y + top + 1, c, b("tall_grass") if not D.sandy else b("dead_bush"))
    for (a, c) in disc(4, 0, 1):
        D.put(a, y, c, D.floor if rng.random() < 0.8 else D.old)
    # the passage and its mouth
    for c in range(-R - 1, -2):
        for a in range(-2, 3):
            for yy in range(0, 5):
                if abs(a) == 2 or yy == 4 or yy == 0:
                    if yy == 0 or c > -R + 1 or abs(a) == 2 and yy < 4:
                        D.put(a, y + yy, c, stone(a, yy, c) if yy else D.floor)
                else:
                    D.put(a, y + yy, c, AIR)
    for a in (-2, 2):
        D.box(a, y + 1, -R - 1, a, y + 3, -R - 1, D.pale if D.cult != "neo" else b("lacquer_red"))
        D.piece(a + (1 if a > 0 else -1), y + 1, -R - 1, "rune_stone" if D.cult != "neo" else "stepped_plinth", N_)
    D.box(-3, y + 4, -R - 1, 3, y + 4, -R - 1, D.pale if D.cult != "neo" else D.fine)
    D.box(-2, y + 5, -R - 1, 2, y + 5, -R - 1, D.soil)
    D.way(y, -R - 2, 7, 1)
    # who lies there, and what was given along
    D.box(-1, y + 1, 1, 1, y + 1, 3, D.pale)
    D.piece(0, y + 2, 1, "coffin", N_, loot="crypt")
    D.piece(0, y + 2, 2, "coffin", N_, loot="crypt")
    D.piece(0, y + 1, 4, "trunk" if D.cult != "neo" else "crate", N_, loot="crypt")
    D.piece(-3, y + 1, 1, "urn", E_, loot="crypt")
    D.piece(3, y + 1, 1, "rune_stone" if D.cult in ("frost", "hearth") else "urn_stone", W_)
    for a in (-2, 2):
        D.piece(a, y + 1, -1, "candle_stand_off", S_)
    D.put(0, y + 4, 2, b("glow_mushroom")) if D.c.get((*D.at(0, 2)[:1], y + 5, D.at(0, 2)[1]), (0,))[0] and False else None
    D.piece(-2, y + 1, 3, "bust" if D.cult == "aurelian" else "monument", E_, text=rng.choice(EPITAPHS))
    # stones about it, some of them down
    n = 11
    for i in range(n):
        t = (i + 0.5) / n * math.tau - math.pi / 2
        a, c = int(round(math.cos(t) * (R + 3))), int(round(math.sin(t) * (R + 3)))
        if abs(a) < 3 and c < 0:
            continue
        g = D.gr(a, c)
        g = min(max(g, y - 3), y + 3) if abs(g - y) > 3 else g
        k = rng.randint(1, 3)
        if rng.random() < 0.2:
            D.put(a, g + 1, c, D.old)
            D.put(a + (1 if a < 0 else -1), g + 1, c, D.old)
        else:
            D.box(a, g, c, a, g + k, c, D.old if rng.random() < 0.6 else D.fine)
    if D.cult == "neo":
        gate(D, y, -R - 5, 2)
    elif rng.random() < 0.7:
        D.tree(rng.choice((-2, 2, 0)), y + int(Ht) + 1, rng.choice((1, 2)), dead=rng.random() < 0.6)


def gate(D, y, c, half=2, h=5, red=None):
    """Two posts and two beams: a gate that keeps nothing out."""
    red = red or b("lacquer_red")
    for a in (-half, half):
        g = min(y, D.gr(a, c))
        D.box(a, g, c, a, y + h, c, red)
        D.put(a, g, c, b("stone_bricks"))
    D.box(-half + 1, y + h - 1, c, half - 1, y + h - 1, c, red)
    D.box(-half - 1, y + h + 1, c, half + 1, y + h + 1, c, b("planks_dark"))
    for a in (-half - 1, half + 1):
        D.piece(a, y + h + 2, c, "eave_tip", N_ if a < 0 else E_, M["kawara"])


def stepped(D):
    """Step over step to a small house at the top; the door is below, and what it is all for is further in."""
    rng = D.rng
    half = rng.choice((8, 9))
    tiers = 4
    cells = rect(-half, -half, half, half)
    y = min(D.level(cells), min(D.gr(a, -half - 1) for a in (-1, 0, 1)) + 1)
    D.pad(cells, y, clear=14, bank=5)
    skin = D.worn(0.35 if D.cult != "sun" else 0.2)
    glyph = b("ancient_glyphs") if D.cult in ("sun", "elder", "stone") else D.pale
    for k in range(tiers):
        r = half - 2 * k
        for q in (1, 2):
            yy = y + 2 * k + q
            for (a, c) in rect(-r, -r, r, r):
                edge = max(abs(a), abs(c)) == r
                if edge or yy == y + 2 * k + 2 or max(abs(a), abs(c)) > r - 3:
                    D.put(a, yy, c, D.fine if edge and q == 2 and (a + c) % 2 == 0 else glyph if edge and q == 1 and (a % 4 == 0 and c % 4 == 0 or abs(a) == abs(c)) else skin(a, yy, c))
                else:
                    D.put(a, yy, c, D.under)
    T = y + 2 * tiers
    for k in range(2 * tiers):                                        # the stair up its back
        c = half - k
        for a in (-1, 0, 1):
            D.put(a, y + 1 + k, c + 1, D.stair, N_)
            for yy in range(y + 1, y + 1 + k):
                D.put(a, yy, c + 1, D.fine)
        for a in (-2, 2):
            for yy in range(y + 1, y + 2 + k):
                D.put(a, yy, c + 1, D.old)
    # the house on it
    r = half - 2 * tiers
    r = max(1, r)
    D.box(-2, T + 1, -2, 2, T + 4, 2, AIR)
    for a in (-2, 2):
        for c in (-2, 2):
            for q in range(1, 4):
                D.piece(a, T + q, c, "column")
    for (a, c) in rect(-2, -2, 2, 2):
        D.put(a, T, c, D.floor)
        D.put(a, T + 4, c, D.fine)
    for (a, c) in rect(-1, -1, 1, 1):
        D.put(a, T + 5, c, D.pale if (a, c) != (0, 0) else b("gold_block") if rng.random() < 0.5 else D.pale)
    D.piece(0, T + 1, 0, "fire_bowl_off" if rng.random() < 0.6 else "fire_bowl", N_)
    # the way in, and the room
    for c in range(-half, -2):
        for a in (-1, 0, 1):
            for q in (1, 2, 3):
                D.put(a, y + q, c, AIR)
            D.put(a, y, c, D.floor)
        for a in (-2, 2):
            for q in (1, 2, 3):
                D.put(a, y + q, c, D.fine if c % 3 else glyph)
        for a in range(-2, 3):
            D.put(a, y + 4, c, D.fine)
    for a in range(-5, 6):
        for c in range(-3, 7):
            wall = abs(a) == 5 or c in (-3, 6)
            for q in range(1, 5):
                if wall:
                    if not (c == -3 and abs(a) <= 1 and q < 4):
                        D.put(a, y + q, c, glyph if q == 2 and (a + c) % 3 == 0 else D.fine)
                else:
                    D.put(a, y + q, c, AIR)
            D.put(a, y, c, D.floor)
            D.put(a, y + 5, c, D.fine)
    for a in (-3, 3):
        for c in (-1, 4):
            for q in (1, 2, 3, 4):
                D.piece(a, y + q, c, "column")
    D.box(-1, y + 1, 1, 1, y + 1, 4, D.pale)
    D.piece(0, y + 2, 2, "coffin", N_, loot="crypt")
    D.piece(0, y + 2, 3, "coffin", N_, loot="crypt")
    for (a, c, k) in ((-4, 1, "urn"), (4, 1, "urn"), (-4, 5, "trunk"), (4, 5, "trunk")):
        D.piece(a, y + 1, c, k, E_ if a < 0 else W_, loot="crypt")
    D.piece(-4, y + 1, 3, "candle_stand", E_)
    D.piece(4, y + 1, 3, "candle_stand_off", W_)
    D.piece(0, y + 1, 5, "monument", N_, text=rng.choice(EPITAPHS))
    # guardians either side of the door
    for a in (-4, 4):
        D.box(a, y + 1, -half - 2, a, y + 1, -half - 1, D.fine)
        D.pad({(a, -half - 2), (a, -half - 1)}, y, D.fine, 6, 1)
        D.box(a, y + 1, -half - 2, a, y + 1, -half - 1, D.fine)
        D.put(a, y + 2, -half - 1, D.fine)
        D.piece(a, y + 2, -half - 2, "gargoyle", N_)
        D.put(a, y + 3, -half - 1, D.pale)
    D.way(y, -half - 1, 8, 1, D.fine)
    D.growth(rect(-half, -half, half, half), y + 2, 0.05)
    if D.cult == "verdant":
        D.tree(half - 1, y + 3, half - 3, 6)
    if D.cult == "elder":                                             # (the last of it does not touch the rest)
        for (a, c) in rect(-1, -1, 1, 1):
            D.put(a, T + 8, c, D.pale)
        D.put(0, T + 9, 0, D.pale)
        D.put(0, T + 7, 0, b("rune_lamp"))


def rockcut(D):
    """The front of a temple, cut into a crag; the crag goes on behind it as if nothing had happened."""
    rng = D.rng
    rock = {"sun": b("sandstone"), "aurelian": b("limestone"), "stone": b("stone"), "frost": b("granite")}.get(D.cult, b("stone"))
    y = min(D.level(rect(-7, -7, 7, 4)), min(D.gr(a, -8) for a in (-1, 0, 1)) + 1)
    D.pad(rect(-8, -8, 8, 9), y, clear=3, bank=5)
    n = rng.uniform(0.8, 1.25)
    tops = {}
    for a in range(-11, 12):                                          # the crag
        for c in range(-3, 13):
            q = (a / 10.5) ** 2 + ((c - 4) / 8.6) ** 2
            if q >= 1:
                continue
            h = (13.0 + 2.2 * math.sin(a * 0.7 * n + 1.3) + 1.8 * math.cos(c * 0.8 + a * 0.3)) * (1 - q) ** 0.42
            if c == -3:
                h = min(h, 12) if abs(a) > 6 else 12
            g = min(y, D.gr(a, c))
            for yy in range(g, y + int(h) + 1):
                D.put(a, yy, c, rock if rng.random() < 0.86 else D.old)
            tops[(a, c)] = y + int(h)
    for (a, c), t in tops.items():
        if c > -1 and rng.random() < 0.5 and not D.sandy:
            D.put(a, t, c, D.soil)
            if rng.random() < 0.3:
                D.put(a, t + 1, c, b("tall_grass"))
    # the front: four columns before a wall, a gable over them
    D.box(-7, y + 1, -4, 7, y + 11, -4, lambda a, yy, c: D.fine if rng.random() < 0.9 else D.old)
    D.box(-7, y + 1, -7, 7, y + 13, -5, AIR)
    for (a, c) in rect(-7, -7, 7, -5):
        D.put(a, y, c, D.floor)
    for a in (-6, -2, 2, 6):
        for q in range(1, 7):
            D.piece(a, y + q, -6, "column")
    D.box(-7, y + 7, -7, 7, y + 7, -5, D.fine)
    for a in range(-7, 8):
        D.piece(a, y + 7, -8, "cornice", N_) if False else None
    for k in range(4):
        D.box(-7 + 2 * k, y + 8 + k, -6, 7 - 2 * k, y + 8 + k, -5, D.fine)
        D.box(-6 + 2 * k, y + 8 + k, -7, 6 - 2 * k, y + 8 + k, -7, D.pale) if k < 3 else None
    D.piece(0, y + 12, -6, "finial")
    for a in (-4, 4):                                                 # blind windows, and somebody in each
        D.box(a, y + 2, -4, a, y + 4, -4, AIR)
        D.box(a, y + 1, -3, a, y + 5, -3, D.fine)
        D.put(a, y + 2, -4, D.fine)
        D.piece(a, y + 3, -4, "monument", N_, text=rng.choice(EPITAPHS))
    # the door and the hall
    D.box(-1, y + 1, -4, 1, y + 4, 0, AIR)
    for c in range(-3, 0):
        for a in (-2, 2):
            D.box(a, y + 1, c, a, y + 5, c, D.fine)
        D.box(-1, y + 5, c, 1, y + 5, c, D.fine)
        D.box(-1, y, c, 1, y, c, D.floor)
    for a in range(-6, 7):
        for c in range(0, 9):
            wall = abs(a) == 6 or c in (0, 8)
            D.put(a, y, c, D.floor)
            for q in range(1, 6):
                if wall:
                    if not (c == 0 and abs(a) <= 1 and q < 5):
                        D.put(a, y + q, c, D.fine if rng.random() < 0.85 else D.old)
                else:
                    D.put(a, y + q, c, AIR)
            D.put(a, y + 6, c, D.fine)
    for c in (2, 4, 6):
        for a in (-5, 5):
            for q in (1, 2, 3):
                D.piece(a, y + q, c, "niche_wall", E_ if a < 0 else W_)
    for c in (2, 6):
        for a in (-3, 3):
            for q in range(1, 6):
                D.piece(a, y + q, c, "column")
    D.box(-1, y + 1, 5, 1, y + 1, 6, D.pale)
    D.piece(0, y + 2, 5, "coffin", N_, loot="crypt")
    D.piece(0, y + 2, 6, "coffin", N_, loot="crypt")
    D.piece(-4, y + 1, 7, "trunk", N_, loot="crypt")
    D.piece(4, y + 1, 7, "urn", N_, loot="crypt")
    D.piece(-2, y + 1, 7, "candle_stand", N_)
    D.piece(2, y + 1, 7, "candle_stand", N_)
    D.way(y, -8, 7, 2, D.fine)


def mausoleum(D):
    """A house too narrow to live in, a fence round it, and stairs that only go down."""
    rng = D.rng
    lot = rect(-6, -8, 6, 8)
    y = min(D.level(lot), min(D.gr(a, -9) for a in (-1, 0, 1)) + 1)
    path = D.floor
    D.pad(lot, y, lambda a, c: path if abs(a) <= 1 and c < -3 or rng.random() < 0.05 else D.soil, clear=12, bank=4)
    wall = D.worn(0.2 if D.cult != "iron" else 0.05)
    W, L0, L1 = 3, -3, 5
    H1 = 5
    for a in range(-W, W + 1):
        for c in range(L0, L1 + 1):
            edge = abs(a) == W or c in (L0, L1)
            D.put(a, y, c, D.floor)
            for q in range(1, H1 + 1):
                D.put(a, y + q, c, (D.pale if abs(a) == W and c in (L0, L1) else wall(a, q, c)) if edge else AIR)
    # the roof: steep, or (in the cities) a slab with a slit in it
    if D.cult in ("meridian",):
        for (a, c) in rect(-W - 1, L0 - 1, W + 1, L1 + 1):
            D.put(a, y + H1 + 1, c, D.wall if (a or c < 0) else b("led_panel"))
        D.box(-W - 1, y + 1, L0 - 1, -W - 1, y + H1, L0 - 1, D.pale)
        D.box(W + 1, y + 1, L0 - 1, W + 1, y + H1, L0 - 1, D.pale)
    elif D.cult in ("aurelian", "elder"):
        for (a, c) in rect(-W - 1, L0 - 1, W + 1, L1 + 1):
            D.put(a, y + H1 + 1, c, D.fine)
        for q, r in enumerate((3.4, 3.2, 2.6, 1.4)):
            for (a, c) in disc(r, 0, 1):
                if q == 3 or (a, c) in rim(disc(r, 0, 1)):
                    D.put(a, y + H1 + 2 + q, c, b("oxidized_copper") if D.cult == "aurelian" else D.pale)
        D.piece(0, y + H1 + 6, 1, "finial", 0, M["gold"])
    else:
        for k in range(W + 2):
            r = W + 1 - k
            for c in range(L0 - 1, L1 + 2):
                if r == 0:
                    D.put(0, y + H1 + 1 + k, c, D.roof)
                    continue
                D.put(-r, y + H1 + 1 + k, c, D.rstair, E_)
                D.put(r, y + H1 + 1 + k, c, D.rstair, W_)
                if c in (L0, L1):
                    for a in range(-r + 1, r):
                        D.put(a, y + H1 + 1 + k, c, wall(a, k, c))
        D.piece(0, y + H1 + W + 3, L0, "pinnacle" if D.cult == "iron" else "finial")
        D.piece(0, y + H1 + W + 3, L1, "finial")
    for c in (-1, 1, 3):
        for a in (-W - 1, W + 1):
            for q in (1, 2, 3):
                D.piece(a, y + q, c, "buttress", W_ if a < 0 else E_)
    for a in (-2, 2):
        D.piece(a, y + 3, L0 - 1, "sconce_off" if rng.random() < 0.7 else "sconce", N_)
    D.piece(0, y + 5, L0 - 1, "corbel", N_)
    # the door stands open; a stair goes down behind it
    D.box(0, y + 1, L0, 0, y + 3, L0, AIR)
    D.put(0, y, L0 - 1, D.stair, S_) if False else None
    B0 = y - 6
    for a in range(-5, 6):                                            # the vault
        for c in range(-6, 7):
            wallq = abs(a) == 5 or c in (-6, 6)
            for q in range(0, 6):
                if q in (0, 5) or wallq:
                    D.put(a, B0 + q, c, D.floor if q == 0 else D.old if rng.random() < 0.4 else D.fine)
                else:
                    D.put(a, B0 + q, c, AIR)
    for k in range(6):                                                # eleven steps would be proper; six will do
        c = 4 - k
        for a in (0,):
            D.put(a, y - k, c, D.stair, S_)
            for q in range(1, 4 if k else 4):
                D.put(a, y - k + q, c, AIR)
            for yy in range(B0, y - k):
                D.put(a, yy, c, D.fine)
        for a in (-1, 1):
            if k > 0:
                D.put(a, y - k + 1, c, D.fine) if y - k + 1 < y else None
    for (a, c) in rect(-W + 1, L0 + 1, W - 1, L1 - 1):                 # the floor over it, but for the stairs
        if not (a == 0 and -1 <= c <= 4):
            D.put(a, y, c, D.floor)
    for c in (0, 2, 4):
        for a in (-1, 1):
            D.piece(a, y + 1, c, "iron_rail", E_ if a < 0 else W_, M["cast_iron"]) if False else None
    for a in (-4, 4):
        for c in (-4, -2, 2, 4):
            D.piece(a, B0 + 1, c, "coffin", E_ if a < 0 else W_, loot="crypt" if rng.random() < 0.5 else None)
        for q in (1, 2, 3):
            D.piece(a, B0 + q, 0, "niche_wall", E_ if a < 0 else W_)
    D.piece(-2, B0 + 1, 5, "trunk", N_, loot="crypt")
    D.piece(2, B0 + 1, 5, "candle_stand", N_)
    D.piece(0, B0 + 1, -5, "monument", S_, text=rng.choice(EPITAPHS))
    D.piece(-2, B0 + 1, -5, "candle_stand_off", S_)
    # the fence, the gate, the graves, a tree that died of it
    rail = "iron_rail"
    for (a, c) in rim(lot):
        if abs(a) <= 1 and c == -8:
            continue
        if (a + c) % 6 == 0 or abs(a) == 6 and abs(c) == 8 or abs(a) == 2 and c == -8:
            D.box(a, y + 1, c, a, y + 2, c, D.old if rng.random() < 0.5 else D.fine)
        elif rng.random() < 0.88:
            f = N_ if c == -8 else S_ if c == 8 else W_ if a == -6 else E_
            D.piece(a, y + 1, c, rail, (f + 2) & 3, M["cast_iron"] if D.cult != "ashen" else M["rust"])
    for c in (-6, -3, 0, 3, 6):
        for a in (-5, 5):
            if rng.random() < 0.7:
                D.piece(a, y + 1, c, "grave", E_ if a < 0 else W_, text=rng.choice(EPITAPHS))
    D.tree(rng.choice((-5, 5)), y + 1, 7, 6, dead=True)
    D.piece(-3, y + 1, -6, "street_light_off", N_)
    D.way(y, -9, 6, 1)
    D.growth(lot, y, 0.16)


def ossuary(D):
    """Ribs over a pit.  What is down there was never alive in the usual way, and has not altogether stopped."""
    rng = D.rng
    bone, hide, sinew = b("blight_bone"), b("blight_hide"), b("blight_sinew")
    y = D.level(disc(8))
    D.pad(disc(9.4), y, lambda a, c: hide if rng.random() < 0.4 else b("slag") if rng.random() < 0.4 else b("coarse_dirt"), clear=13, bank=5)
    deep = 5
    for (a, c) in disc(7):
        r = math.hypot(a, c)
        dp = deep if r < 5.4 else 3 if r < 6.4 else 1
        for q in range(0, dp):
            D.put(a, y - q, c, AIR)
        D.put(a, y - dp, c, b("metal_grate") if r < 5.4 and (a + c) % 3 == 0 else sinew if rng.random() < 0.22 else hide)
        for q in range(1, 3):
            D.put(a, y - dp - q, c, hide)
        if r >= 5.4:
            for q in range(1, dp):
                pass
    fl = y - deep
    for i in range(18):                                               # the walls of the pit
        t = i / 18.0 * math.tau
        a, c = math.cos(t) * 6.2, math.sin(t) * 6.2
        if i % 3 == 0 and not (c < -4 and abs(a) < 3):
            for q in range(1, 4):
                D.piece(int(round(a * 0.84)), fl + q, int(round(c * 0.84)), "rib_wall", int(((t + math.pi / 4) / (math.pi / 2))) % 4)
    for c in range(-8, 9, 4):                                         # the ribs: a pair to every stride, a spine along the top
        r = 8.4 * math.sqrt(max(0.1, 1 - (c / 10.5) ** 2))
        top = 9.0 * math.sqrt(max(0.1, 1 - (c / 12.5) ** 2))
        broke = rng.randrange(5) == 0
        for s in (-1, 1):
            last = None
            for k in range(0, 21):
                t = k / 20.0 * math.pi / 2
                p = (int(round(s * r * math.cos(t) ** 0.8)), y + int(round(top * math.sin(t))), c + int(round(math.sin(t) * 0.8)))
                if broke and s > 0 and k > 12:
                    break
                if p != last:
                    D.put(p[0], p[1], p[2], bone)
                    if last and abs(p[0] - last[0]) + abs(p[1] - last[1]) > 1:
                        D.put(last[0], p[1], p[2], bone)
                    if k % 4 == 1:
                        D.put(p[0] - s, p[1], p[2], b("rusted_iron"), over=False)
                last = p
    for c in range(-9, 10):
        D.put(0, y + int(round(9.0 * math.sqrt(max(0.1, 1 - (c / 12.5) ** 2)))) + 1, c, bone if c % 2 else b("rusted_iron"))
        if c % 4 == 0 and abs(c) < 8:
            for q in range(1, rng.randint(2, 4)):
                D.put(0, y + int(round(9.0 * math.sqrt(max(0.1, 1 - (c / 12.5) ** 2)))) + 1 - q, c, b("chain"))
    # the way down
    for k in range(deep):
        for a in (-1, 0, 1):
            c = -8 + k
            D.put(a, y - k, c, b("stairs_copper"), N_)
            D.put(a, y - k - 1, c, hide)
            for q in range(1, 5):
                D.put(a, y - k + q, c, AIR)
    for a in (-1, 0, 1):
        D.put(a, fl, -3, b("metal_grate"))
    # what is kept
    for (a, c) in disc(1.4):
        D.put(a, fl + 1, c, b("rusted_iron"))
    D.piece(0, fl + 2, 0, "pump_heart", N_)
    for i in range(6):
        t = i / 6.0 * math.tau + 0.52
        a, c = int(round(math.cos(t) * 4)), int(round(math.sin(t) * 4))
        if not (abs(a) < 2 and c < -1):
            D.piece(a, fl + 1, c, "specimen_tube" if i % 2 == 0 else "husk_pod", (W_ if a > 0 else E_) if abs(a) >= abs(c) else (N_ if c > 0 else S_))
    D.piece(3, fl + 1, 1, "part_heap", W_, loot="wreck")
    D.piece(-3, fl + 1, 1, "locker", E_, loot="wreck")
    D.piece(-2, fl + 1, 3, "cranium_lamp", N_)
    D.piece(2, fl + 1, 3, "trunk", N_, loot="crypt")
    for (a, c) in ((-9, -4), (9, -4), (-9, 4), (9, 4)):
        for q in range(3):
            D.piece(a, y + 1 + q, c, "spine_pillar", N_)
    D.way(y, -9, 6, 1, b("slag"))


# ================================================================================================ shrines
def gates(D):
    """Gate after gate up the hill, and something small at the end of them."""
    rng = D.rng
    y = D.gr(0, -13)
    levels = {}
    for c in range(-13, 6):                                           # the way: it climbs as the ground does, a step to a block at most
        want = sorted(D.gr(a, min(c + 1, 6)) for a in (-1, 0, 1))[1]
        y += 1 if want > y else -1 if want < y - 1 else 0
        levels[c] = y
    prev = None
    for c in range(-13, 6):
        y = levels[c]
        for a in range(-2, 3):
            g = D.gr(a, c)
            for yy in range(y + 1, max(g, y) + 8):
                D.put(a, yy, c, AIR)
            for yy in range(min(g, y) - 1, y):
                D.put(a, yy, c, D.under)
            D.put(a, y, c, (D.old if rng.random() < 0.5 else D.fine) if abs(a) == 2 else D.floor if rng.random() < 0.8 else D.old)
        if prev is not None and y > prev:
            for a in (-1, 0, 1):
                D.put(a, y, c, D.stair, S_)
        elif prev is not None and y < prev:
            for a in (-1, 0, 1):
                D.put(a, y + 1, c, D.stair, N_)
        prev = y
    for i, c in enumerate(range(-12, 3, 3)):
        gate(D, levels[c], c, 2)
        if i % 2 == 0:
            for a in (-4, 4):
                g = D.gr(a, c)
                D.box(a, g, c, a, g + 1, c, b("stone_bricks"))
                D.put(a, g + 2, c, b("lantern") if rng.random() < 0.7 else b("stone_bricks"))
                D.put(a, g + 3, c, b("slab_stone"))
    # the hall
    y = levels[5]
    D.pad(rect(-5, 6, 5, 12), y, lambda a, c: b("gravel") if rng.random() < 0.7 else D.old, clear=10, bank=4)
    for (a, c) in rect(-3, 8, 3, 11):
        D.put(a, y + 1, c, b("planks_dark"))
    red, dark = b("lacquer_red"), b("planks_dark")
    for (a, c) in ((-3, 8), (3, 8), (-3, 11), (3, 11), (-1, 8), (1, 8)):
        D.box(a, y + 2, c, a, y + 4, c, red)
    for a in range(-2, 3):
        D.box(a, y + 2, 11, a, y + 4, 11, b("paper_screen"))
    for c in (9, 10):
        for a in (-3, 3):
            D.box(a, y + 2, c, a, y + 4, c, b("paper_screen"))
    for k in range(4):                                                # its roof
        a0, c0, a1, c1 = -5 + k, 6 + k, 5 - k, 13 - k
        for a in range(a0, a1 + 1):
            for c in range(c0, c1 + 1):
                if a in (a0, a1) or c in (c0, c1):
                    f = S_ if c == c0 else N_ if c == c1 else E_ if a == a0 else W_
                    D.put(a, y + 5 + k, c, D.rstair if c1 - c0 > 1 or a in (a0, a1) else D.roof, f)
    D.box(-1, y + 8, 9, 1, y + 8, 10, D.roof)
    for a in (-2, 0, 2):
        D.piece(a, y + 9, 9, "ridge_crest", E_, M["kawara"])
    for (a, c, f) in ((-5, 6, N_), (5, 6, E_), (5, 13, S_), (-5, 13, W_)):
        D.piece(a, y + 6, c, "eave_tip", f, M["kawara"])
    for a in range(-1, 2):
        D.put(a, y + 1, 7, D.stair, S_)
    D.piece(0, y + 2, 10, "house_shrine", N_)
    D.piece(-1, y + 2, 10, "candles", N_)
    D.piece(1, y + 2, 10, "incense", N_)
    D.piece(-2, y + 2, 10, "trunk", N_)
    for a in (-2, 2):
        D.piece(a, y + 4, 8, "lantern_eave", N_, _dye("red"))
        D.box(a * 2, y + 1, 7, a * 2, y + 1, 7, b("stone_bricks"))
        D.piece(a * 2, y + 2, 7, "gargoyle", N_, M["granite"])
    D.piece(4, y + 1, 9, "basin", W_)
    for (a, c) in ((-7, -4), (7, 1), (-7, 6)):
        D.tree(a, D.gr(a, c) + 1, c, 6)


def _dye(name):
    return next(i for i, d in enumerate(K.DYES) if d[0] == name)


def runes(D):
    """A ring of written stones about a post with faces.  The fire is never quite cold."""
    rng = D.rng
    y = D.level(disc(7))
    D.pad(disc(7.4), y, lambda a, c: D.soil if math.hypot(a, c) > 5 or rng.random() < 0.35 else D.old if rng.random() < 0.5 else D.fine, clear=9, bank=4)
    n = 9
    for i in range(n):
        t = (i + 0.5) / n * math.tau - math.pi / 2
        a, c = int(round(math.cos(t) * 6)), int(round(math.sin(t) * 6))
        f = (W_ if a > 0 else E_) if abs(a) >= abs(c) else (N_ if c > 0 else S_)
        if i % 3 == 1:
            D.piece(a, y + 1, c, "rune_stone", f)
        else:
            h = rng.randint(3, 5)
            D.box(a, y, c, a, y + h, c, lambda *q: D.old if rng.random() < 0.4 else D.pale)
            D.piece(a, y + h + 1, c, "stepped_plinth") if rng.random() < 0.2 else None
    lg = D.at(0, 1)
    h = rng.randint(8, 10)
    for q in range(1, h + 1):
        D.put(0, y + q, 1, b("log_dark"))
    for q in (3, 5, 7):
        D.piece(0, y + q, 0, "gargoyle", N_, M["pine"])
    for s in (-1, 1):                                                 # horns
        for k, (da, dy) in enumerate(((1, 0), (2, 0), (2, 1), (3, 1), (3, 2), (3, 3))):
            D.put(s * da, y + h - 1 + dy, 1, b("blight_bone") if k else b("log_dark"))
    D.piece(0, y + h + 1, 1, "finial", 0, M["pine"])
    D.piece(0, y + 1, -2, "fire_bowl", N_)
    for (a, f) in ((-3, E_), (3, W_)):
        D.piece(a, y + 1, 0, "settle", f)
    D.piece(-2, y + 1, 3, "trunk", N_)
    D.piece(2, y + 1, 3, "monument", N_, text=rng.choice(VOWS))
    D.way(y, -8, 5, 1)
    D.growth(disc(7), y, 0.2)
    assert lg


def trilithons(D):
    """Stones on stones.  It lines up with something; nobody has the patience any more to find out with what."""
    rng = D.rng
    R = 9
    y = D.level(disc(R))
    D.pad(disc(R + 0.8), y, lambda a, c: D.soil if rng.random() < 0.9 else b("gravel"), clear=11, bank=5)
    st = lambda *q: D.old if rng.random() < 0.35 else D.fine if rng.random() < 0.3 else D.pale                     # noqa: E731
    n = 9
    for i in range(n):
        t = i / n * math.tau - math.pi / 2 + math.pi / n
        a, c = math.cos(t) * R, math.sin(t) * R
        u, v = -math.sin(t), math.cos(t)
        gone = rng.random()
        feet = [(int(round(a + u * s)), int(round(c + v * s))) for s in (-1.6, 1.6)]
        for k, (fa, fc) in enumerate(feet):
            h = 4 if gone > 0.25 or k else rng.randint(1, 3)
            D.box(fa, y, fc, fa, y + h, fc, st)
        if gone > 0.25:
            for s in range(-2, 3):
                D.put(int(round(a + u * s)), y + 5, int(round(c + v * s)), st())
        elif gone > 0.1:
            for s in range(-1, 2):
                D.put(int(round(a * 0.78 + u * s)), y + 1, int(round(c * 0.78 + v * s)), st())
    for a in (-3, 3):                                                 # the great one at the back
        D.box(a, y, 4, a, y + 7, 5, st)
    D.box(-4, y + 8, 4, 4, y + 8, 5, st)
    D.box(-2, y + 1, 1, 2, y + 1, 2, D.pale)
    D.piece(0, y + 2, 1, "incense", N_)
    D.piece(-1, y + 2, 2, "candles_off", N_)
    D.piece(0, y + 1, 4, "monument", N_, text=rng.choice(VOWS))
    D.piece(2, y + 1, 4, "trunk", N_)
    D.piece(-2, y + 1, 4, "rune_stone", N_)
    D.way(y, -R - 1, 4, 1)
    D.growth(disc(R), y, 0.22)


def tholos(D):
    """A round house for somebody who does not need walls."""
    rng = D.rng
    y = D.level(disc(6))
    D.pad(disc(8.2), y, lambda a, c: D.soil if math.hypot(a, c) > 7 else D.fine, clear=14, bank=4)
    for k, r in ((1, 6.6), (2, 5.6)):
        for (a, c) in disc(r):
            D.put(a, y + k, c, D.fine if rng.random() < 0.85 else D.old)
    for k, c0 in ((1, -7), (2, -6)):
        for a in (-1, 0, 1):
            D.put(a, y + k, c0, D.stair, S_)
    Y = y + 2
    for (a, c) in disc(4.4):
        D.put(a, Y, c, D.floor if (a + c) % 2 else D.pale)
    n = 10
    broken = rng.randrange(n) if rng.random() < 0.55 else -1
    ring = []
    for i in range(n):
        t = (i + 0.5) / n * math.tau - math.pi / 2
        a, c = int(round(math.cos(t) * 5.0)), int(round(math.sin(t) * 5.0))
        ring.append((a, c))
        for q in range(1, 6 if i != broken else 3):
            D.piece(a, Y + q, c, "column")
    T = Y + 6
    r0 = disc(5.6)
    for (a, c) in rim(r0):
        D.put(a, T, c, D.fine)
    for (a, c) in rim(disc(4.6)):
        D.put(a, T, c, D.fine, over=False)
    dome = b("oxidized_copper") if D.cult == "aurelian" else D.roof
    for q, r in enumerate((5.4, 5.0, 4.4, 3.4, 2.0)):
        cells = disc(r)
        for (a, c) in cells if q == 4 else rim(cells) | (cells - disc((5.0, 4.4, 3.4, 2.0)[q])):
            if broken >= 0 and rng.random() < 0.35 and math.hypot(a - ring[broken][0], c - ring[broken][1]) < 4.2:
                continue
            D.put(a, T + 1 + q, c, dome)
    D.piece(0, T + 6, 0, "finial", 0, M["gold"])
    if broken >= 0:
        a, c = ring[broken]
        for k in range(1, 4):                                         # (what came down lies where it fell)
            D.put(a + (k if a > 0 else -k), y + 1 if math.hypot(a, c) + k < 7 else D.gr(a + (k if a > 0 else -k), c) + 1, c, D.fine)
    D.box(-1, Y + 1, -1, 1, Y + 1, 1, D.pale)
    figure(D, 0, Y + 2, 0)
    D.piece(0, Y + 1, -2, "fire_bowl", N_)
    D.piece(-3, Y + 1, 2, "trunk", E_)
    D.piece(3, Y + 1, 2, "bench", W_)
    D.piece(2, Y + 1, 3, "monument", N_, text=rng.choice(VOWS))
    D.way(y, -9, 6, 1, D.fine)


def figure(D, a, y, c, m=None, gold=None):
    """Somebody in stone, five high: whoever it was, the hands are the best of it."""
    m, gold = m or D.pale, gold or b("gold_block")
    for q in (0, 1):
        for s in (-1, 1):
            D.put(a + s, y + q, c, m) if q == 0 else None
    for q in (1, 2, 3):
        for s in (-1, 0, 1):
            D.put(a + s, y + q, c, m)
    D.put(a, y + 4, c, m)
    D.put(a - 2, y + 3, c, m)
    D.put(a - 2, y + 4, c, m)
    D.put(a - 2, y + 5, c, gold)
    D.put(a + 2, y + 3, c, m)
    D.put(a + 2, y + 2, c - 1, m)


def qubba(D):
    """White walls, a dome, water before the door."""
    rng = D.rng
    y = D.level(rect(-5, -9, 5, 5))
    D.pad(rect(-6, -10, 6, 6), y, lambda a, c: D.fine if abs(a) <= 1 or max(abs(a), abs(c)) < 6 else D.soil, clear=14, bank=4)
    white = b("plaster_white")
    W = 4
    for (a, c) in rect(-W, -W, W, W):
        edge = max(abs(a), abs(c)) == W
        D.put(a, y, c, D.floor)
        for q in range(1, 7):
            arch = edge and (abs(a) <= 1 or abs(c) <= 1) and q <= 4 and not (q == 4 and (abs(a) == 1 and abs(c) == W or abs(c) == 1 and abs(a) == W))
            if edge and not arch:
                D.put(a, y + q, c, D.fine if q in (1, 6) or abs(a) == abs(c) else white if rng.random() < 0.94 else D.wall)
            elif edge and c > 0 and abs(a) <= 1:
                D.piece(a, y + q, c, "lattice", N_, M["sandstone"]) if q < 5 else None
            else:
                D.put(a, y + q, c, AIR)
    for (a, c) in rect(-W, -W, W, W):
        if max(abs(a), abs(c)) >= 3 or math.hypot(a, c) > 3.4:
            D.put(a, y + 7, c, white)
    for (a, c) in rim(rect(-W - 1, -W - 1, W + 1, W + 1)):
        f = N_ if c < -W else S_ if c > W else W_ if a < -W else E_
        if abs(a) != abs(c):
            D.piece(a, y + 7, c, "cornice", f)
    glaze = b("terracotta_cream") if rng.random() < 0.3 else b("mosaic_tiles") if rng.random() < 0.5 else white
    for q, r in enumerate((3.5, 3.6, 3.3, 2.7, 1.5)):
        cells = disc(r)
        for (a, c) in cells if q == 4 else rim(cells) | (cells - disc((3.6, 3.3, 2.7, 1.5)[q])):
            D.put(a, y + 8 + q, c, glaze)
    D.piece(0, y + 13, 0, "finial", 0, M["gold"])
    for a in (-W, W):
        for c in (-W, W):
            D.piece(a, y + 8, c, "finial", 0, M["whitewash"])
    D.box(-1, y + 1, 1, 1, y + 1, 2, b("mosaic_tiles"))
    D.piece(0, y + 2, 1, "house_shrine", N_)
    D.piece(-1, y + 2, 1, "candles", N_)
    D.piece(1, y + 2, 1, "incense", N_)
    D.piece(0, y + 6, 0, "pendant", 0) if False else None
    for a in (-2, 2):
        D.piece(a, y + 1, -2, "floor_cushion", S_)
    D.piece(3, y + 1, 3, "trunk", N_)
    D.piece(-3, y + 1, 3, "monument", N_, text=rng.choice(VOWS))
    for (a, c) in rect(-1, -9, 1, -6):                                # the pool
        D.put(a, y, c, b("water"))
        D.put(a, y - 1, c, b("mosaic_tiles"))
        D.put(a, y - 2, c, D.under)
    for (a, c) in rim(rect(-2, -10, 2, -5)):
        D.put(a, y, c, D.fine)
        D.put(a, y - 1, c, D.fine)
    for a in (-5, 5):
        D.tree(a, y + 1, -8, 7)
        D.piece(a, y + 1, -5, "agave", 0, rng.randrange(8))


def roots(D):
    """The tree was a tree before anybody knelt to it."""
    rng = D.rng
    y = D.level(disc(6))
    D.pad(disc(6.5), y, lambda a, c: b("moss_block") if rng.random() < 0.5 else D.soil, clear=4, bank=4)
    lg, lv = b("log_jungle"), B.LEAVES["jungle"]
    Ht = rng.randint(13, 17)
    for q in range(0, Ht):                                            # the trunk: wide at the foot, turning as it goes up
        r = 3.1 - 1.5 * min(1.0, q / 6.0)
        oa, oc = 0.6 * math.sin(q * 0.35), 2 + 0.6 * math.cos(q * 0.35)
        for a in range(-4, 5):
            for c in range(-3, 7):
                if (a - oa) ** 2 + (c - oc) ** 2 <= r * r:
                    D.put(a, y + q, c, lg)
    for i in range(8):                                                # roots, over the ground and into it
        t = i / 8.0 * math.tau + 0.2
        for k in range(3, rng.randint(6, 9)):
            a, c = int(round(math.cos(t) * k)), int(round(2 + math.sin(t) * k))
            if abs(a) <= 1 and c < 0:
                continue
            h = max(0, 3 - (k - 3))
            g = D.gr(a, c) if k > 6 else y
            D.box(a, g, c, a, g + max(0, h) + (1 if k < 6 else 0), c, lg)
    for i in range(6):                                                # boughs
        t = i / 6.0 * math.tau + rng.random()
        p = (math.cos(t) * 5.5, y + Ht - 2 + rng.randint(-2, 2), 2 + math.sin(t) * 5.5)
        for k in range(8):
            u = k / 7.0
            D.beam(int(round(p[0] * u)), int(round(y + Ht - 5 + (p[1] - y - Ht + 5) * u)), int(round(2 + (p[2] - 2) * u)), lg, 1 if abs(math.cos(t)) > 0.7 else 2)
        crown(D, p[0], p[1] + 1, p[2], 3.6, lv)
    crown(D, 0, y + Ht + 1, 2, 4.4, lv)
    # the hollow
    for a in (-1, 0, 1):
        for q in (1, 2, 3):
            if q < 3 or a == 0:
                for c in (-1, 0, 1):
                    D.put(a, y + q, c, AIR)
        for c in (-1, 0, 1):
            D.put(a, y, c, b("moss_block"))
        D.put(a, y + 1, 2, lg)
    D.piece(0, y + 1, 1, "house_shrine", N_)
    D.piece(-1, y + 1, 1, "candles", N_)
    D.piece(1, y + 1, 1, "fruit_bowl", N_)
    D.piece(0, y + 3, 1, "lantern_eave", N_, _dye("green"))
    for (a, c, f) in ((-3, -3, E_), (3, -3, W_)):
        D.piece(a, y + 1, c, "monument" if a > 0 else "trunk", f, text=rng.choice(VOWS) if a > 0 else None)
        for q in (1, 2, 3, 4):
            D.put(a * 2 // 1, y + q, c - 1, b("log_jungle"))
        D.piece(a * 2, y + 3, c - 2, "gargoyle", N_, M["bamboo"])
    for _ in range(26):
        a, c = rng.randint(-7, 7), rng.randint(-6, 9)
        x, z = D.at(a, c)
        g = y if a * a + c * c < 42 else D.gr(a, c)
        if D.c.get((x, g + 1, z), (0,))[0] == 0 and not (abs(a) <= 1 and c < 2):
            D.piece(a, g + 1, c, ("broadleaf", "toadstools")[rng.randrange(2)], 0, rng.randrange(8))
    D.way(y, -7, 4, 1, b("moss_block"))


def crown(D, a, y, c, r, leaf):
    rng = D.rng
    for da in range(-int(r) - 1, int(r) + 2):
        for dc in range(-int(r) - 1, int(r) + 2):
            for dy in range(-2, 3):
                q = (da / r) ** 2 + (dc / r) ** 2 + (dy / (r * 0.6)) ** 2
                if q < 1 and (q > 0.4 or dy > 0) and rng.random() < 0.94:
                    D.put(int(round(a)) + da, int(round(y)) + dy, int(round(c)) + dc, leaf, over=False)


def slabs(D):
    """Two slabs, and between them a gap as wide as a person.  At noon it is the only place out here without a shadow."""
    rng = D.rng
    y = D.level(disc(7))
    D.pad(disc(8), y, lambda a, c: b("polished_granite") if math.hypot(a, c) < 6.6 else b("gravel") if math.hypot(a, c) < 7.4 else D.soil, clear=16, bank=4)
    dark = b("concrete_dark")
    for s in (-1, 1):
        for q in range(1, 14):
            lean = q // 6
            for c in range(-2, 4):
                for w in (0, 1):
                    D.put(s * (2 + w + lean), y + q, c, dark if w or q % 4 else b("concrete_gray"))
            for c in range(-2, 4):
                if q > 11 and c < -2 + (q - 11) * 2:
                    D.put(s * (2 + lean), y + q, c, AIR)
                    D.put(s * (3 + lean), y + q, c, AIR)
        for c in range(-1, 3, 2):
            D.piece(s * 4, y + 2, c, "wall_shelf" if False else "tally_board", E_ if s > 0 else W_) if False else None
    for c in range(-2, 4):
        D.put(0, y, c, b("led_panel"))
    D.piece(0, y + 1, 4, "monument", N_, text=rng.choice(VOWS))
    for (a, c) in rect(-5, -6, -3, -4) | rect(3, -6, 5, -4):
        D.put(a, y, c, b("water"))
        D.put(a, y - 1, c, b("polished_granite"))
    for (a, c, f) in ((-6, 0, E_), (6, 0, W_)):
        D.piece(a, y + 1, c, "bench", f)
    for a in (-5, 5):
        D.piece(a, y + 1, 4, "bollard", N_)
    D.piece(-3, y + 1, 5, "locker", N_)
    D.way(y, -9, 5, 1, b("sidewalk"))


def idol(D):
    """It was made of what was left over, by people who were left over as well."""
    rng = D.rng
    y = D.level(disc(6))
    D.pad(disc(7.4), y, lambda a, c: b("slag") if rng.random() < 0.35 else b("ash") if rng.random() < 0.5 else b("metal_grate") if abs(a) < 2 and c < 0 else D.soil, clear=16, bank=4)
    rust, plate, scrap = b("rusted_iron"), b("metal_plate"), b("scrap_heap")
    mix = lambda *q: rust if rng.random() < 0.6 else plate if rng.random() < 0.6 else scrap                     # noqa: E731
    D.box(-4, y + 1, 1, 4, y + 2, 5, mix)                             # what it sits on
    for s in (-1, 1):
        D.box(s * 2, y + 3, 1, s * 3, y + 4, 4, mix)                  # thighs, shins, feet
        D.box(s * 2, y + 1, -1, s * 3, y + 4, 0, mix)
        D.box(s * 2, y + 1, -2, s * 3, y + 1, -2, plate)
        D.box(s * 4, y + 6, 2, s * 4, y + 9, 3, mix)                  # arms, laid along the knees
        D.box(s * 3, y + 5, -1, s * 4, y + 5, 2, mix)
    D.box(-3, y + 5, 3, 3, y + 9, 5, mix)                             # a trunk with something still going in it
    D.box(-1, y + 6, 3, 1, y + 8, 3, AIR)
    D.piece(0, y + 6, 3, "pump_heart", N_)
    D.box(-2, y + 10, 3, 2, y + 13, 5, mix)                           # the head
    D.put(-1, y + 12, 2, b("neon_red"))
    D.put(1, y + 12, 2, b("neon_red"))
    D.box(-1, y + 10, 2, 1, y + 10, 2, b("iron_bars"))
    for s in (-1, 1):
        for q in range(4):
            D.put(s * (3 + q // 2), y + 12 + q, 4, b("blight_bone"))
    halo = [(int(round(math.cos(i / 24.0 * math.pi) * 5)), y + 12 + int(round(math.sin(i / 24.0 * math.pi) * 5))) for i in range(25)]
    for i, (a, yy) in enumerate(halo):                                # a halo of saw blades
        D.put(a, yy, 6, b("gear_block") if i % 6 == 3 else rust)
        if i and halo[i - 1][0] != a and halo[i - 1][1] != yy:
            D.put(halo[i - 1][0], yy, 6, rust)
    for s in (-1, 1):
        D.box(s * 3, y + 12, 6, s * 5, y + 12, 6, rust)
    D.box(0, y + 13, 6, 0, y + 17, 6, rust)
    D.box(-2, y + 10, 6, 2, y + 12, 6, mix)
    for (a, c) in ((-5, -3), (5, -3)):
        D.piece(a, y + 1, c, "fire_barrel", N_)
    D.piece(0, y + 1, -4, "part_heap", N_, loot="wreck")
    D.piece(-2, y + 1, -4, "husk_pod", N_)
    D.piece(2, y + 1, -5, "limb_rail", N_) if False else None
    D.piece(3, y + 1, -4, "trunk", W_, loot="wreck")
    D.piece(-4, y + 1, -4, "monument", N_, text=rng.choice(VOWS))
    D.way(y, -8, 5, 1, b("slag"))


def star_ring(D):
    """A ring for one star.  On its night the light comes through; on the others something else looks out."""
    rng = D.rng
    y = D.level(disc(7))
    D.pad(disc(8), y, lambda a, c: D.floor if math.hypot(a, c) < 6.8 and rng.random() < 0.9 else b("ancient_glyphs") if math.hypot(a, c) < 7.5 else D.soil, clear=20, bank=4)
    white, gold = b("white_composite"), b("gold_block")
    R, cy = 7.4, y + 8.6
    gap = rng.uniform(0.3, 1.2)
    for k in range(120):
        t = k / 120.0 * math.tau
        if abs((t - gap + math.pi) % math.tau - math.pi) < 0.2:       # (a piece of it is missing, and hangs where it broke off)
            continue
        a, yy = math.cos(t) * R, cy + math.sin(t) * R
        for w in (0, 1):
            for r in (0.0, 0.8):
                D.put(int(round(a * (1 - r / R))), int(round(cy + math.sin(t) * (R - r))), 1 + w, gold if k % 15 == 0 else b("ancient_trim") if k % 15 in (1, 14) else white)
        assert yy
    for (a, c) in rect(-3, 0, 3, 3):
        D.box(a, y + 1, c, a, y + 1, c, D.wall)
    for s in (-1, 1):
        D.box(s * 3, y + 1, 1, s * 3, y + 3, 2, D.wall)
    t = gap
    for q in (0.0, 0.8):
        D.put(int(round(math.cos(t) * (R + 2 - q))), int(round(cy + math.sin(t) * (R + 2 - q))), 1, white)
    for (da, dy, dc) in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (0, 2, 0), (0, -2, 0)):
        D.put(da, int(cy) + dy, 1 + dc, b("crystal") if da or dy or dc else b("rune_lamp"))
    for i in range(6):
        u = (i + 0.5) / 6 * math.tau
        a, c = int(round(math.cos(u) * 6)), int(round(math.sin(u) * 6))
        h = rng.randint(2, 5)
        for q in range(1, h + 1):
            D.put(a, y + q, c, b("ancient_pillar") if q < h or rng.random() < 0.5 else b("rune_lamp"))
    D.piece(0, y + 1, -3, "stepped_plinth", N_)
    D.piece(0, y + 2, -3, "crystal_cluster", N_, rng.randrange(8))
    D.piece(4, y + 1, 4, "trunk", N_, loot="ancient")
    D.piece(-4, y + 1, 4, "monument", N_, text=rng.choice(VOWS))
    D.way(y, -9, 5, 1, D.floor)


def vows(D):
    """Iron and black stone, and chains to hold it down."""
    rng = D.rng
    y = D.level(rect(-5, -5, 5, 5))
    D.pad(rect(-6, -6, 6, 6), y, lambda a, c: b("cobble_road") if max(abs(a), abs(c)) < 6 else D.soil, clear=20, bank=4)
    black, red = b("polished_granite"), b("bricks")
    for k in range(3):
        r = 4 - k
        for (a, c) in rect(-r, -r, r, r):
            D.put(a, y + 1 + k, c, D.stair if max(abs(a), abs(c)) == r and abs(a) != abs(c) else red if k % 2 else b("limestone_bricks"),
                  (S_ if c == -r else N_ if c == r else E_ if a == -r else W_) if max(abs(a), abs(c)) == r and abs(a) != abs(c) else None)
    h = rng.randint(13, 17)
    for q in range(4, h + 1):
        t = (q - 4) / float(h - 4)
        for (a, c) in rect(-1, -1, 1, 1):
            if t < 0.5 or abs(a) + abs(c) < 2 and t < 0.86 or a == 0 and c == 0:
                D.put(a, y + q, c, black if (q + a) % 5 else b("steel_beam"))
    D.put(0, y + h + 1, 0, b("brass_block"))
    D.piece(0, y + h + 2, 0, "finial", 0, M["brass"])
    for f, (da, dc) in enumerate(DIRS):
        D.put(da * 2, y + 7, dc * 2, b("gear_block"))
        D.piece(da * 2, y + 6, dc * 2, "corbel", f, M["cast_iron"])
        for k in range(2):
            D.put(da * 4, y + 2 + k, dc * 4, b("chain")) if False else None
    for a in (-5, 5):
        for c in (-5, 5):
            D.box(a, y + 1, c, a, y + 2, c, red)
            D.piece(a, y + 3, c, "fire_bowl" if rng.random() < 0.6 else "fire_bowl_off", N_)
    D.piece(0, y + 1, -5, "monument", N_, text=rng.choice(VOWS))
    D.piece(3, y + 1, 5, "trunk", N_)
    D.piece(-3, y + 1, 5, "bench", N_)
    D.way(y, -7, 5, 1, b("cobble_road"))


# ================================================================================================ watchtowers
def _aloft(D, a0, c0, a1, c1, y, extra=()):
    """What a watch keeps by it, up there: a bed, a box, something to look through."""
    rng = D.rng
    free = [(a, c) for a in range(a0, a1 + 1) for c in range(c0, c1 + 1)]
    edge = [q for q in free if q[0] in (a0, a1) or q[1] in (c0, c1)]
    rng.shuffle(edge)
    for k in ("trunk", "camp_seat", "crate") + tuple(extra):
        while edge:
            a, c = edge.pop()
            x, z = D.at(a, c)
            if D.c.get((x, y, z), (0,))[0] == 0 and D.c.get((x, y - 1, z), (0,))[0] and B.OPAQUE[D.c[(x, y - 1, z)][0]]:
                D.piece(a, y, c, k, N_ if c == c1 else S_ if c == c0 else E_ if a == a0 else W_)
                break


def _ladder(D, a, c, y0, y1, f, back):
    """A ladder up the block behind it."""
    for y in range(y0, y1 + 1):
        D.put(a, y, c, b("ladder"), f)
        da, dc = DIRS[(f + 2) & 3]
        x, z = D.at(a + da, c + dc)
        if D.c.get((x, y, z), (0,))[0] == 0 or not B.OPAQUE[D.c[(x, y, z)][0]]:
            D.put(a + da, y, c + dc, back)


def lookout(D):
    """Four legs, a floor, a roof, and a very long view."""
    rng = D.rng
    steel = D.cult == "meridian"
    leg, deckb, brace = (b("steel_beam"), b("metal_grate"), b("iron_bars")) if steel else (D.log, D.plank, B.FENCE["dark" if D.cult in ("frost", "iron") else "oak"])
    legid = b("steel_beam") if steel else b(STUFF[D.cult][4])
    y = D.level(rect(-4, -4, 4, 4))
    D.pad(rect(-4, -4, 4, 4), y, lambda a, c: D.old if abs(a) == 4 and abs(c) == 4 else D.soil if rng.random() < 0.6 else b("coarse_dirt"), clear=20, bank=4)
    h = rng.randint(9, 13)
    for q in range(1, h + 1):
        k = 4 if q <= h * 0.45 else 3
        for s in (-1, 1):
            for t in (-1, 1):
                D.put(s * k, y + q, t * k, legid)
        if q in (int(h * 0.45), h - 3):
            for j in range(-k + 1, k):
                for s in (-1, 1):
                    D.beam(j, y + q, s * k, legid, 1) if not steel else D.put(j, y + q, s * k, brace)
                    D.beam(s * k, y + q, j, legid, 2) if not steel else D.put(s * k, y + q, j, brace)
    for s in (-1, 1):                                                 # braces, corner to corner
        for q in range(1, int(h * 0.45)):
            t = -3 + int(round(q / (h * 0.45) * 6))
            D.put(max(-3, min(3, t)), y + q, s * 4, brace)
            D.put(s * 4, y + q, max(-3, min(3, -t)), brace)
    Y = y + h + 1
    for (a, c) in rect(-4, -4, 4, 4):
        D.put(a, Y, c, D.plank if not steel else b("metal_plate"))
    for (a, c) in rim(rect(-4, -4, 4, 4)):
        D.put(a, Y + 1, c, brace)
    for (a, c) in rect(-2, -2, 2, 2):                                 # the cabin
        edge = max(abs(a), abs(c)) == 2
        for q in (1, 2, 3):
            if edge:
                D.put(a, Y + q, c, legid if abs(a) == abs(c) else AIR if (a, c) == (0, -2) and q < 3 else D.plank if q != 2 else b("glass") if steel else b("lattice_window"))
            else:
                D.put(a, Y + q, c, AIR)
    for k in range(4):
        r = 3 - k
        for (a, c) in rim(rect(-r, -r, r, r)) if r else {(0, 0)}:
            f = S_ if c == -r else N_ if c == r else E_ if a == -r else W_
            D.put(a, Y + 4 + k, c, D.rstair if r else D.roof, f if r else None)
    D.piece(0, Y + 8, 0, "aerial" if steel else "vane", 0, M["steel"] if steel else M["cast_iron"])
    _ladder(D, 1, 1, y + 1, Y, W_ if False else N_, legid)            # up through the floor of the cabin
    D.put(1, Y + 1, 1, AIR)
    D.piece(-1, Y + 1, 1, "trunk", N_)
    D.piece(-1, Y + 1, 0, "telescope", W_) if False else D.piece(-1, Y + 1, 0, "camp_seat", E_)
    D.piece(3, Y + 1, -3, "telescope", N_)
    D.piece(-3, Y + 1, -3, "fire_bowl_off" if rng.random() < 0.5 else "fire_bowl", N_)
    D.piece(-3, y + 1, 1, "crate", E_)
    D.piece(-3, y + 1, 2, "cask", E_)
    D.piece(2, y + 1, -3, "camp_tripod", N_) if rng.random() < 0.5 else None


def keep(D):
    """A round tower with walls thicker than its rooms."""
    rng = D.rng
    R = 4
    y = D.level(disc(R))
    D.pad(disc(R + 1.6), y, lambda a, c: D.old if math.hypot(a, c) < R + 0.8 else D.soil, clear=24, bank=4)
    n = rng.choice((3, 4, 4))
    wall = D.worn(0.3)
    cells = disc(R)
    rm = rim(cells)
    ruin = rng.random() < 0.4
    for k in range(n):
        for (a, c) in cells:
            Y = y + 4 * k
            D.put(a, Y, c, D.plank if k and (a, c) not in rm else D.floor if (a, c) not in rm else wall(a, 0, c))
            for q in (1, 2, 3):
                if (a, c) in rm:
                    slit = q == 2 and (a == 0 and abs(c) == R or c == 0 and abs(a) == R) and k
                    D.put(a, Y + q, c, AIR if slit else D.pale if k and q == 3 and k % 2 == 0 and (a + c) % 2 == 0 else wall(a, q, c))
                else:
                    D.put(a, Y + q, c, AIR)
    T = y + 4 * n
    top = disc(R + 1)
    for (a, c) in top:
        D.put(a, T, c, wall(a, 0, c) if (a, c) not in disc(R - 1) else D.plank)
    for (a, c) in rim(top):
        if ruin and a > 1:
            continue
        D.put(a, T + 1, c, wall(a, 1, c))
        if (a * 3 + c * 5) % 2 == 0:
            D.put(a, T + 2, c, wall(a, 2, c))
    for (a, c) in rim(top) - cells:
        if (a + c) % 2 == 0:
            f = (W_ if a < 0 else E_) if abs(a) >= abs(c) else (N_ if c < 0 else S_)
            D.piece(a, T - 1, c, "corbel", f)
    if not ruin and D.cult not in ("sun",):                            # a hat for it
        for q in (1, 2, 3):
            for (a, c) in ((-3, -3), (3, -3), (3, 3), (-3, 3)):
                D.put(a, T + q, c, b(STUFF[D.cult][4]))
        for k in range(6):
            r = 5.2 - k
            for (a, c) in rim(disc(r)) if r > 0.6 else {(0, 0)}:
                D.put(a, T + 4 + k, c, D.roof)
        D.piece(0, T + 10, 0, "finial")
    elif ruin:                                                        # (a corner of it went down the hill)
        for (a, c) in cells:
            if a > 1 and rng.random() < 0.6:
                for q in range(rng.randint(0, 2)):
                    D.put(a, T - 1 - q, c, AIR)
        for _ in range(14):
            a, c = rng.randint(R + 1, R + 5), rng.randint(-3, 4)
            D.put(a, (y if a < R + 2 else D.gr(a, c)) + 1, c, wall(a, 0, c))
    # up inside, floor by floor, first one side and then the other
    for k in range(n):
        a = 2 if k % 2 == 0 else -2
        for q in range(1, 5):
            D.put(a, y + 4 * k + q, 1, b("ladder"), W_ if a > 0 else E_)
            D.put(a + (1 if a > 0 else -1), y + 4 * k + q, 1, wall(a, q, 1) if q < 4 or k < n - 1 else D.plank)
        D.put(a, y + 4 * (k + 1), 1, b("ladder"), W_ if a > 0 else E_)
    # the door
    D.put(0, y + 3, -R, D.pale)
    door(D, 0, y + 1, -R, N_)
    for a in (-1, 1):
        D.piece(a, y + 3, -R - 1, "sconce" if rng.random() < 0.5 else "sconce_off", N_)
    things = (("trunk", "cask", "crate"), ("bed", "side_table", "candle_stand_off"), ("weapon_rack", "table", "stool"), ("crate", "camp_seat"))
    for k in range(n):
        spots = [(0, 2), (-1, 2), (-2, -1), (1, -2) if k else (-2, 0), (2, -1)]
        for kind in things[min(k, 3)]:
            if not spots:
                break
            a, c = spots.pop(0)
            if kind == "bed":
                D.put(-1, y + 4 * k + 1, 2, B.BED["straw"], W_, 4)
                D.put(0, y + 4 * k + 1, 2, B.BED["straw"], W_)
                spots = [q for q in spots if q != (-1, 2)]
                continue
            D.piece(a, y + 4 * k + 1, c, kind, N_ if c == 2 else E_ if a < 0 else W_)
    D.piece(0, T + 1, 0, "fire_bowl" if rng.random() < 0.5 else "fire_bowl_off", N_)
    D.way(y, -R - 2, 5, 1)


def door(D, a, y, c, f, kind=None):
    did = b("door_" + (kind or {"iron": "iron", "ashen": "rusty", "meridian": "iron", "stone": "iron", "frost": "dark", "neo": "dark"}.get(D.cult, "wood")))
    D.put(a, y, c, did, f)
    D.put(a, y + 1, c, did, f, 16)


def mud(D):
    """A tower of earth, as wide at the foot as its shadow, beams left in it for whoever mends it after the rains."""
    rng = D.rng
    y = D.level(rect(-4, -4, 4, 4))
    D.pad(rect(-5, -5, 5, 5), y, lambda a, c: D.fine if max(abs(a), abs(c)) < 5 else D.soil, clear=22, bank=4)
    n = rng.choice((3, 4))
    H1 = 4 * n
    log = b("log_acacia")
    for q in range(0, H1 + 1):
        r = 4 if q < 4 else 3
        for (a, c) in rect(-r, -r, r, r):
            edge = max(abs(a), abs(c)) == r
            lvl = q % 4 == 0
            if edge or r == 4 and q == 3 and max(abs(a), abs(c)) >= 3:
                win = q % 4 == 2 and q > 4 and (a == 0 or c == 0)
                D.put(a, y + q, c, AIR if win else D.wall if q % 8 < 6 else b("terracotta_orange") if rng.random() < 0.5 else D.wall)
            else:
                D.put(a, y + q, c, (D.plank if q else D.floor) if lvl else AIR)
        if q % 4 == 3 and q > 3:
            for s in (-2, 0, 2):
                for t in (-1, 1):
                    D.beam(s, y + q, t * (r + 1), log, 2)
                    D.beam(t * (r + 1), y + q, s, log, 1)
    T = y + H1
    for (a, c) in rim(rect(-3, -3, 3, 3)):
        D.put(a, T + 1, c, D.wall)
        if (a + c) % 2 == 0:
            D.put(a, T + 2, c, D.wall)
        if abs(a) == 3 and abs(c) == 3:
            D.put(a, T + 3, c, D.pale)
    for (a, c) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        for q in (1, 2, 3):
            D.put(a, T + q, c, B.FENCE["oak"])
    for (a, c) in rect(-2, -2, 2, 2):
        D.put(a, T + 4, c, b("wool_orange") if (a + 2) % 2 == 0 else b("wool_white"))
    for k in range(n):
        s = 1 if k % 2 == 0 else -1
        for q in range(1, 5):
            D.put(s * 2, y + 4 * k + q, 1, b("ladder"), W_ if s > 0 else E_)
            if k == 0:
                D.put(3, y + q, 1, D.wall)
    door(D, 0, y + 1, -4, N_)
    D.box(0, y + 1, -3, 0, y + 2, -3, AIR)
    D.piece(-2, y + 1, 2, "urn", E_)
    D.piece(-1, y + 1, 2, "sacks", N_)
    D.piece(-1, y + 5, 2, "trunk", N_)
    D.piece(0, y + 5, 2, "rug", N_)
    D.piece(1, y + 9, 2, "crate", N_)
    D.piece(0, T + 1, 1, "fire_bowl" if rng.random() < 0.6 else "fire_bowl_off", N_)
    D.piece(-1, T + 1, -1, "floor_cushion", N_)
    D.piece(1, T + 1, -1, "telescope", N_)
    D.way(y, -6, 5, 1, D.fine)


def staves(D):
    """Roof on roof on roof, and a beast's head at the end of every ridge."""
    rng = D.rng
    y = D.level(rect(-4, -4, 4, 4))
    D.pad(rect(-5, -5, 5, 5), y, lambda a, c: D.old if max(abs(a), abs(c)) < 5 else D.soil, clear=26, bank=4)
    log, plank = b("log_dark"), b("planks_dark")
    base = y
    for k, r in enumerate((4, 3, 2)):
        Y = base + 5 * k
        for (a, c) in rect(-r, -r, r, r):
            edge = max(abs(a), abs(c)) == r
            D.put(a, Y, c, plank)
            for q in range(1, 5):
                D.put(a, Y + q, c, (log if abs(a) == abs(c) or q == 4 else AIR if q == 2 and k and (a == 0 or c == 0) else plank if (a + c) % 2 else D.plank) if edge else AIR)
        if k < 2:
            for s in range(2):                                        # a skirt of shingles
                w = r + 1 - s
                for (a, c) in rim(rect(-w, -w, w, w)):
                    f = S_ if c == -w else N_ if c == w else E_ if a == -w else W_
                    D.put(a, Y + 4 + s, c, D.rstair, f)
            for f, (da, dc) in enumerate(DIRS):
                D.piece(da * (r + 1), Y + 5, dc * (r + 1), "gargoyle", f, M["pine"])
    Y = base + 15
    for k in range(7):                                                # the last roof is mostly roof
        r = 3 - k // 2
        for (a, c) in rim(rect(-r, -r, r, r)) if r else {(0, 0)}:
            f = S_ if c == -r else N_ if c == r else E_ if a == -r else W_
            D.put(a, Y + k, c, D.rstair if k % 2 == 0 and r else D.roof, f if k % 2 == 0 and r else None)
        if r:
            for (a, c) in rect(-r + 1, -r + 1, r - 1, r - 1):
                D.put(a, Y + k, c, plank if k == 0 else AIR) if k == 0 else None
    D.piece(0, Y + 7, 0, "finial", 0, M["pine"])
    for f, (da, dc) in enumerate(DIRS):
        D.piece(da * 4, Y + 1, dc * 4, "gargoyle", f, M["pine"]) if False else None
    for k in range(2):                                                # ladders
        for q in range(1, 6):
            s = 1 if k == 0 else -1
            D.put(s, base + 5 * k + q, 1, b("ladder"), N_)
            D.put(s, base + 5 * k + q, 2, log)
    door(D, 0, y + 1, -4, N_)
    D.piece(-3, y + 1, 3, "trunk", N_)
    D.piece(-3, y + 1, 1, "cask", E_)
    D.piece(3, y + 1, 0, "settle", W_)
    D.piece(0, y + 1, 0, "fire_bowl_off", N_)
    D.piece(-1, y + 6, -1, "camp_seat", N_) if False else None
    D.put(-2, y + 6, 0, B.BED["straw"], N_, 4)
    D.put(-2, y + 6, 1, B.BED["straw"], N_)
    D.piece(1, y + 11, -1, "telescope", N_)
    D.piece(1, y + 11, 1, "crate", W_)
    D.way(y, -6, 5, 1)


def treehouse(D):
    """Somebody's lookout, and then somebody's home, and then nobody's."""
    rng = D.rng
    y = D.level(disc(3))
    D.pad(disc(3.4), y, clear=3, bank=3)
    lg, lv = b("log_jungle"), B.LEAVES["jungle"]
    Ht = rng.randint(17, 21)
    for q in range(-1, Ht):
        r = 2.5 if q < 2 else 1.6
        for (a, c) in disc(r):
            D.put(a, y + q, c, lg)
    for i in range(6):
        t = i / 6.0 * math.tau
        for k in range(2, 5):
            a, c = int(round(math.cos(t) * k)), int(round(math.sin(t) * k))
            D.box(a, min(y, D.gr(a, c)), c, a, y + max(0, 3 - k), c, lg)
    for i in range(7):
        t = i / 7.0 * math.tau + 0.3
        p = (math.cos(t) * 5, y + Ht - 1 + rng.randint(0, 2), math.sin(t) * 5)
        for k in range(7):
            D.beam(int(round(p[0] * k / 6.0)), int(round(y + Ht - 4 + (p[1] - y - Ht + 4) * k / 6.0)), int(round(p[2] * k / 6.0)), lg, 1 if abs(math.cos(t)) > 0.7 else 2)
        crown(D, p[0], p[1] + 1, p[2], 3.3, lv)
    crown(D, 0, y + Ht + 2, 0, 4.2, lv)
    decks = (y + 6, y + 12)
    for n, Y in enumerate(decks):
        r = 4.3 if n == 0 else 3.6
        for (a, c) in disc(r) - disc(1.6):
            D.put(a, Y, c, D.plank)
        for (a, c) in rim(disc(r)):
            if not (c < 0 and abs(a) <= 1 and n == 0):
                D.put(a, Y + 1, c, B.FENCE["oak"])
        for (a, c) in ((3, 0), (-3, 0), (0, 3)):
            D.put(a, Y - 1, c, lg)
    Y = decks[0]                                                      # a hut on the first of them
    for (a, c) in ((-3, 2), (3, 2), (-3, -2), (3, -2)):
        for q in (1, 2, 3):
            D.put(a, Y + q, c, B.FENCE["oak"])
    for (a, c) in disc(4.8) - disc(1.6):
        D.put(a, Y + 4 if math.hypot(a, c) < 3.4 else Y + 3, c, D.roof) if math.hypot(a, c) > 1.7 else None
    # up the front of the trunk, and round it
    _ladder(D, 0, -2 if False else -3, y + 1, Y, N_, lg)
    for q in range(1, Y - y + 1):
        D.put(0, y + q, -2, lg)
    for q in range(1, 7):
        D.put(0, Y + q, 2, b("ladder"), S_)
    for q in (0,):
        D.put(0, decks[1], 2, b("ladder"), S_)
        D.put(0, Y + 4, 2, b("ladder"), S_)
    D.piece(-2, Y + 1, 2, "trunk", N_) if False else D.piece(-3, Y + 1, 1, "trunk", E_)
    D.piece(3, Y + 1, 1, "basket", W_)
    D.piece(2, Y + 1, -2, "floor_cushion", N_)
    D.piece(-2, decks[1] + 1, 1, "telescope", W_)
    D.piece(2, decks[1] + 1, 1, "crate", W_)
    D.piece(2, Y + 3, 2, "lantern_eave", N_, _dye("yellow")) if False else None
    D.piece(-2, y + 1, -4, "camp_tripod", N_)


def signal(D):
    """Two arms that used to say something to the next one of these, half a day off."""
    rng = D.rng
    y = D.level(rect(-3, -3, 3, 3))
    D.pad(rect(-4, -4, 4, 4), y, lambda a, c: b("cobble_road") if max(abs(a), abs(c)) < 4 else D.soil, clear=26, bank=4)
    steel, bars, grate = b("steel_beam"), b("iron_bars"), b("metal_grate")
    for a in range(-3, 4):                                            # a house of brick for the keeper, the mast standing on it
        for c in range(-3, 4):
            edge = max(abs(a), abs(c)) == 3
            for q in range(1, 5):
                D.put(a, y + q, c, (D.pale if abs(a) == abs(c) or q == 4 else b("glass") if q == 2 and (a, c) in ((-3, 0), (3, 0), (-2, -3), (2, -3)) else D.wall) if edge else AIR)
            D.put(a, y, c, D.floor)
            D.put(a, y + 5, c, D.pale if edge else D.plank)
    h = rng.randint(16, 20)
    for q in range(6, h + 1):
        for s in (-1, 1):
            for t in (-1, 1):
                D.put(s, y + q, t, steel)
        if q % 4 == 1:
            for (a, c) in rect(-2, -2, 2, 2):
                D.put(a, y + q, c, grate, over=False)
            for (a, c) in rim(rect(-2, -2, 2, 2)):
                D.put(a, y + q + 1, c, bars, over=False) if (a + c) % 2 else None
        elif q % 4 == 3:
            for (a, c) in ((0, -1), (0, 1), (-1, 0)):
                D.put(a, y + q, c, bars)
    for q in range(1, h + 1):                                         # the ladder goes up the middle
        D.put(0, y + q, 0, b("ladder"), W_)
        D.put(1, y + q, 0, steel)
    T = y + h + 1
    for (a, c) in rect(-2, -2, 2, 2):
        D.put(a, T, c, grate if (a, c) != (0, 0) else b("ladder"), W_ if (a, c) == (0, 0) else None)
    for (a, c) in rim(rect(-2, -2, 2, 2)):
        D.piece(a, T + 1, c, "iron_rail", ((N_ if c == -2 else S_ if c == 2 else W_ if a == -2 else E_) + 2) & 3, M["cast_iron"]) if abs(a) != abs(c) else D.put(a, T + 1, c, bars)
    D.box(1, T + 1, 1, 1, T + 8, 1, steel)                            # the post and its arms
    down = rng.random() < 0.5
    for s in (-1, 1):
        for k in range(1, 6):
            dy = k * (1 if s > 0 else 0 if not down else -1) // 1
            D.put(1 + s * k, T + 6 + (dy if abs(dy) < 6 else 5) // (1 if s > 0 else 2), 1, b("concrete_red") if k > 3 else b("planks_dark") if k % 2 else b("concrete_white"))
    D.piece(1, T + 9, 1, "aerial", 0, M["steel"])
    if rng.random() < 0.45:
        D.piece(-1, T + 1, -1, "beacon_lens", N_)
    else:
        D.piece(-1, T + 1, -1, "crate", N_)
    door(D, 0, y + 1, -3, N_)
    D.piece(-2, y + 1, 2, "trunk", N_)
    D.piece(-2, y + 1, 0, "desk", E_)
    D.piece(2, y + 1, 2, "heater_off", N_)
    D.put(2, y + 1, -1, B.BED["straw"], N_, 4)
    D.put(2, y + 1, 0, B.BED["straw"], N_)
    D.way(y, -5, 5, 1, b("cobble_road"))


def boxes(D):
    """Three boxes off something that used to float, put one on another by people who had no crane."""
    rng = D.rng
    y = D.level(rect(-4, -4, 4, 4))
    D.pad(rect(-5, -5, 5, 5), y, lambda a, c: b("slag") if rng.random() < 0.3 else b("coarse_dirt") if rng.random() < 0.5 else D.soil, clear=22, bank=4)
    paints = [b(n) for n in ("concrete_red", "concrete_blue", "rusted_iron", "metal_cladding", "oxidized_copper")]
    rng.shuffle(paints)
    way = 0
    lay = []
    for k in range(3):
        L, W_2 = 4, 2
        oa, oc = (rng.randint(-1, 1), 0) if k else (0, 0)
        cells = rect(-L + oa, -W_2 + oc, L + oa, W_2 + oc) if way == 0 else rect(-W_2 + oc, -L + oa, W_2 + oc, L + oa)
        lay.append((cells, way))
        Y = y + 4 * k
        for (a, c) in cells:
            edge = (a, c) in rim(cells)
            D.put(a, Y, c, b("metal_plate"))
            D.put(a, Y + 4, c, b("metal_plate"))
            for q in (1, 2, 3):
                D.put(a, Y + q, c, (b("rusted_iron") if rng.random() < 0.22 else paints[k]) if edge else AIR)
        way ^= 1
    T = y + 12
    for k in range(3):                                                # a ladder through all of them
        for q in range(1, 5):
            D.put(1, y + 4 * k + q, 1, b("ladder"), N_)
            D.put(1, y + 4 * k + q, 2, b("rusted_iron"))
    for k, (cells, w) in enumerate(lay):                              # holes to look out of
        for (a, c) in rim(cells):
            if (a if w == 0 else c) % 3 == 0 and abs(c if w == 0 else a) == 2 and k:
                D.put(a, y + 4 * k + 2, c, b("iron_bars"))
    for (a, c) in rim(lay[2][0]):
        if rng.random() < 0.7:
            D.put(a, T + 1, c, b("iron_bars") if rng.random() < 0.5 else b("rusted_iron"))
    for (a, c) in list(rim(lay[1][0]))[::5]:
        D.put(a, y + 9, c, b("blight_bone")) if (a, c) not in lay[2][0] else None
    door(D, 0, y + 1, -2, N_, "iron")
    D.piece(0, T + 1, 0, "alarm_lamp", N_) if False else D.piece(-1, T + 1, -1, "fire_barrel", N_)
    D.piece(0, T + 1, 1, "sat_dish", N_) if False else D.piece(-1, T + 1, 1, "camp_seat", N_)
    D.box(2 if False else -2, T + 1, -2, -2, T + 5, -2, b("iron_post"))
    D.piece(-2, T + 6, -2, "alarm_lamp", N_) if False else D.put(-2, T + 6, -2, b("neon_red"))
    D.piece(-3, y + 1, 1, "part_heap", E_, loot="wreck")
    D.piece(-3, y + 1, -1, "locker", E_, loot="wreck")
    D.piece(-1, y + 5, -2, "trunk", S_)
    D.put(-1, y + 5, 1, B.BED["straw"], S_, 4) if False else None
    D.piece(0, y + 9, -1, "workbench", S_)
    for (a, c) in ((-5, -4), (5, -3), (4, 5)):
        D.box(a, y, c, a, y + rng.randint(2, 3), c, b("rusted_iron"))
        D.piece(a, y + 4, c, "chain_hook", N_, rng.randrange(6)) if False else None
    D.way(y, -6, 4, 1, b("slag"))


def mast(D):
    """A core, two rings, a great many aerials.  It still listens."""
    rng = D.rng
    y = D.level(rect(-3, -3, 3, 3))
    D.pad(rect(-4, -4, 4, 4), y, lambda a, c: b("concrete_dark") if max(abs(a), abs(c)) < 4 else D.soil, clear=30, bank=4)
    dark, clad = b("concrete_dark"), b("metal_cladding")
    h = rng.randint(18, 22)
    for q in range(1, h + 1):
        for (a, c) in rect(-2, -2, 2, 2):
            edge = max(abs(a), abs(c)) == 2
            if abs(a) == 2 and abs(c) == 2:
                D.put(a, y + q, c, clad if q < h - 3 else AIR)
            else:
                D.put(a, y + q, c, (b("hex_glass") if q % 5 == 3 and q > 5 else dark) if edge else AIR)
    decks = (y + 7, y + 13, y + h)
    for n, Y in enumerate(decks):
        r = (5, 4.2, 3.4)[n]
        for (a, c) in disc(r):
            if max(abs(a), abs(c)) > 1 or n == 2:
                D.put(a, Y, c, b("metal_grate") if (a, c) not in rim(disc(r)) else clad)
        for (a, c) in rim(disc(r)):
            D.put(a, Y + 1, c, b("glass_railing") if (a + c) % 3 else clad) if max(abs(a), abs(c)) > 2 or n == 2 else None
        if n < 2:
            D.box(0, Y + 1, -2, 0, Y + 2, -2, AIR)
    for (a, c) in rect(-1, -1, 1, 1):
        for q in (0, 7, 13):
            D.put(a, y + q, c, b("metal_plate"))
    for q in range(1, h + 1):
        D.put(0, y + q, 1, b("ladder"), N_)
    for s in (-1, 1):                                                 # light down its edges
        for q in range(2, h - 3):
            D.piece(s * 3, y + q, 0, "neon_tube", E_ if s > 0 else W_, M["neon_cyan" if s > 0 else "neon_pink"]) if q not in (7, 8, 13, 14) else None
    D.piece(-4, decks[0] + 1, 0, "sat_dish", W_)
    D.piece(3, decks[1] + 1, 0, "sat_dish", E_)
    D.box(-1, y + h + 1, -1, -1, y + h + 4, -1, b("steel_beam"))
    D.piece(-1, y + h + 5, -1, "aerial", 0, M["steel"])
    D.piece(1, y + h + 1, -1, "vent_unit", N_, M["steel"])
    D.piece(-2, y + h + 1, 2, "crate", N_)
    door(D, 0, y + 1, -2, N_, "iron")
    D.piece(-1, y + 1, 1, "locker", E_)
    D.piece(-1, y + 1, 0, "gauges" if False else "crate", E_)
    D.piece(-1, decks[0] + 1, 0, "trunk", E_)
    D.piece(1, decks[0] + 1, 0, "office_chair", W_)
    D.way(y, -5, 5, 1, b("sidewalk"))


def spire(D):
    """It leans because the ground moved.  The top did not move with it."""
    rng = D.rng
    y = D.level(disc(4))
    D.pad(disc(5.4), y, lambda a, c: D.floor if math.hypot(a, c) < 5 else D.soil, clear=34, bank=4)
    white, trim = b("white_composite"), b("ancient_trim")
    h = rng.randint(16, 20)
    for q in range(0, h):
        r = 3.6 - 1.5 * q / h
        off = int(round(q * 0.14))
        cells = disc(r, off, 0)
        for (a, c) in cells:
            e = (a, c) in rim(cells)
            win = q % 6 == 3 and (a == off or c == 0) and q > 3
            D.put(a, y + q, c, (AIR if win else trim if q % 6 == 5 or (a + c * 3 + q) % 11 == 0 else white) if e else AIR if q % 6 else D.floor)
    for q in range(1, h):                                             # a ladder that leans with it
        off = int(round(q * 0.14))
        D.put(off + 1, y + q, 1, b("ladder"), N_)
        D.put(off + 1, y + q, 2, white)
    top = y + h + 4
    off = int(round(h * 0.14)) - 2
    for q in range(8):                                                # the rest of it
        r = 1.9 * (1 - q / 8.0) + 0.3
        for (a, c) in disc(r, off, 0):
            D.put(a, top + q, c, white if q % 3 else trim)
    for (a, c) in disc(1.2, off, 0):
        D.put(a, top - 1, c, trim)
    D.put(off, top - 2, 0, b("rune_lamp"))
    D.put(off, top + 8, 0, b("gold_block"))
    for i in range(5):
        t = i / 5.0 * math.tau
        D.put(off + int(round(math.cos(t) * 3)), top + 1 + i % 3, int(round(math.sin(t) * 3)), white)
    for q in (1, 2, 3):
        for a in ((-1, 0, 1) if q < 3 else (0,)):
            D.put(a, y + q, -4, AIR)
            D.put(a, y + q, -3, AIR)
    D.piece(-2, y + 1, 1, "trunk", E_, loot="ancient")
    D.piece(-2, y + 1, -1, "crystal_cluster", 0, rng.randrange(8))
    D.piece(3 if False else -1, y + 7, 1, "crate", N_)
    for i in range(5):
        t = i / 5.0 * math.tau + 0.6
        a, c = int(round(math.cos(t) * 7)), int(round(math.sin(t) * 7))
        g = D.gr(a, c)
        D.box(a, g, c, a, g + rng.randint(1, 4), c, b("ancient_pillar"))
    D.way(y, -6, 5, 1, D.floor)


# ================================================================================================ ruins and camps
HOUSES = {"home": ("cottage", "family_house", "farmhouse", "townhouse", "round_house", "octagon_house", "tower_house", "split_house"),
          "trade": ("general_store", "bakery", "smithy", "tavern", "apothecary", "tea_house", "weavery", "brewery", "pottery", "chandlery", "scriptorium", "library", "hunting_lodge", "explorers_lodge", "guard_station", "clinic", "observatory", "chapel",
                    "barn", "stables", "granary", "bank", "post_office", "printing_house")}


def _blueprint(D, arch, w, d, seed, tier=2, ruined=True):
    from ..build import arch4
    from ..build.structures import catalogue as C
    a = C.get(arch)
    if a is None or a.cultures and D.cult not in a.cultures:
        a = C.get("cottage")
    w, d = max(a.min_size[0], min(w, a.size[0][1])), max(a.min_size[1], min(d, a.size[1][1]))
    return arch4.build_structure({"kind": a.kind, "arch": a.id, "culture": D.cult, "tier": tier, "tech": 0.5, "w": w, "d": d, "seed": seed, "gen": 4, "ruined": ruined, "residents": 0, "stations": [], "store": None})


def _lay(D, bp, a0, c0, y, turn=0):
    """A blueprint set down with its front to the front (or turned), its ground cells the land's own where nothing was laid."""
    from ..build.blueprint import rotate_xz, rotate_meta
    rot = (D.f + turn) & 3
    fw, fd = (bp.w, bp.d) if turn & 1 == 0 else (bp.d, bp.w)
    foot = set()
    for (x, yy, z), v in bp.blocks.items():
        if not v[0] and yy < 1:
            continue
        p, q = rotate_xz(x, z, bp.w, bp.d, turn)                       # to local cells, then to the land's
        a, c = a0 + p, c0 + q
        X, Z = D.at(a, c)
        k = (X, y + yy, Z)
        D.c[k] = (v[0], rotate_meta(v[0], v[1], rot) if v[0] else 0)
        t = bp.tiles.get((x, yy, z))
        if v[0] and t and t.get("type") in ("sign", "statue", "grave"):
            D.tiles[k] = dict(t)
        foot.add((a, c))
    return fw, fd, foot


def ruin(D):
    """A house of theirs.  Whoever lived in it left the table laid."""
    rng = D.rng
    if rng.random() < 0.3:
        return hamlet(D)
    arch = rng.choice(HOUSES["home"] if rng.random() < 0.5 else HOUSES["trade"])
    w, d = rng.randint(9, 13), rng.randint(8, 12)
    bp = _blueprint(D, arch, w, d, rng.randrange(1 << 30), rng.choice((1, 2, 2, 3)))
    a0, c0 = -(bp.w // 2), -(bp.d // 2)
    cells = rect(a0 - 1, c0 - 2, a0 + bp.w, c0 + bp.d)
    y = D.level(cells)
    D.pad(cells, y, lambda a, c: D.soil if rng.random() < 0.8 else b("coarse_dirt"), clear=bp.top + 3, bank=4)
    _lay(D, bp, a0, c0, y)
    _overgrown(D, bp, a0, c0, y)
    for _ in range(9):                                                # what is left of a yard wall
        a, c = rng.choice((a0 - 3, a0 + bp.w + 2)), c0 + rng.randint(-3, bp.d + 1)
        g = D.gr(a, c)
        if abs(g - y) <= 3:
            D.put(a, g + 1, c, D.old)
            if rng.random() < 0.4:
                D.put(a, g + 2, c, D.old)
    if rng.random() < 0.6:
        a, c = a0 - 3, c0 - 3
        D.piece(a, D.gr(a, c) + 1, c, rng.choice(("water_butt", "handcart", "well_head", "trough", "scarecrow")), N_)
    D.way(y, c0 - 3, 5, 0, b("gravel"))


def _overgrown(D, bp, a0, c0, y):
    """Trees do not mind a floor."""
    rng = D.rng
    inside = [(a0 + x, c0 + z) for x in range(2, bp.w - 2) for z in range(2, bp.d - 2) if not (bp.blocks.get((x, 1, z)) or (0,))[0] and not (bp.blocks.get((x, 2, z)) or (0,))[0]]
    if inside and D.cult != "ashen" and not D.sandy and rng.random() < 0.7:
        a, c = rng.choice(inside)
        D.put(a, y, c, D.soil)
        D.tree(a, y + 1, c, rng.randint(5, 8))
    for (a, c) in inside:
        if rng.random() < 0.18:
            D.put(a, y, c, D.soil)
    D.growth(inside, y, 0.3)
    spots = [q for q in inside if (D.c.get((*D.at(*q)[:1], y + 1, D.at(*q)[1])) or (0,))[0] == 0]
    if spots:
        a, c = rng.choice(spots)
        D.piece(a, y + 1, c, rng.choice(("trunk", "crate", "cask", "dresser")), rng.randrange(4))


def hamlet(D):
    """Three doors round a well.  All of them open inwards, and all of them were broken from inside."""
    rng = D.rng
    y = D.level(disc(9))
    put = 0
    for k, (oa, oc, turn) in enumerate(((-13, -2, 1), (5, -4, 3), (-4, 6, 0))):
        bp = _blueprint(D, rng.choice(HOUSES["home"][:4]), rng.randint(7, 9), rng.randint(7, 8), rng.randrange(1 << 30), 1)
        fw, fd = (bp.w, bp.d) if turn & 1 == 0 else (bp.d, bp.w)
        turn = {1: 1, 3: 3, 0: 0}[turn]
        cells = rect(oa - 1, oc - 1, oa + fw, oc + fd)
        yy = max(y - 3, min(y + 3, D.level(cells)))
        D.pad(cells, yy, lambda a, c: D.soil if rng.random() < 0.8 else b("coarse_dirt"), clear=bp.top + 3, bank=3)
        _lay(D, bp, oa, oc, yy, turn)
        D.growth(cells, yy, 0.15)
        inside = [q for q in rect(oa + 2, oc + 2, oa + fw - 3, oc + fd - 3) if all((D.c.get((*D.at(*q)[:1], yy + e, D.at(*q)[1])) or (0,))[0] == 0 for e in (1, 2))]
        if inside:
            D.piece(*(lambda q: (q[0], yy + 1, q[1]))(rng.choice(inside)), rng.choice(("trunk", "crate", "cask", "dresser", "sacks")), rng.randrange(4))
        put += 1
    for (a, c) in disc(3.2, 0, 0):
        g = D.gr(a, c)
        if abs(g - y) <= 3:
            D.put(a, g, c, D.old if rng.random() < 0.4 else b("gravel"))
            for q in range(1, 4):
                D.put(a, g + q, c, AIR)
    g = D.gr(0, 0)
    D.piece(0, g + 1, 0, "well_head", N_)
    D.piece(2, D.gr(2, -1) + 1, -1, "signpost", N_)
    D.tree(-2, D.gr(-2, 3) + 1, 3, 6, dead=True)
    for (a, c) in ((-8, 7), (-9, 8), (-7, 8), (9, 9), (10, 8)):
        D.piece(a, D.gr(a, c) + 1, c, "grave", N_, text=rng.choice(EPITAPHS)) if rng.random() < 0.8 else None
    assert put


def camp(D):
    """Whoever sleeps here will be gone by the time you come back with somebody."""
    from ..build.arch4 import places
    rng = D.rng
    bp = None
    for k in range(3):
        try:
            bp, _e = places.build({"kind": "camp", "culture": D.cult, "tier": 1, "tech": 0.4, "w": 17, "d": 17, "seed": rng.randrange(1 << 30), "gen": 4})
            break
        except Exception:                                             # noqa: BLE001
            continue
    if bp is None:
        return
    cells = rect(-8, -8, 8, 8)
    y = D.level(cells)
    D.pad(cells, y, clear=7, bank=4)
    _lay(D, bp, -8, -8, y)
    D.way(y, -9, 4, 1, b("coarse_dirt"))


TOMBS = {"hearth": (barrow, mausoleum, barrow), "iron": (mausoleum, mausoleum), "sun": (stepped, rockcut, stepped), "frost": (barrow, rockcut, barrow), "verdant": (stepped, barrow), "aurelian": (rockcut, mausoleum), "meridian": (mausoleum, ossuary),
         "ashen": (ossuary,), "stone": (rockcut, stepped, barrow), "neo": (barrow, mausoleum), "elder": (stepped, mausoleum)}
SHRINES = {"hearth": (trilithons, runes, tholos), "iron": (vows,), "sun": (qubba, qubba, vows), "frost": (runes, trilithons), "verdant": (roots,), "aurelian": (tholos,), "meridian": (slabs,), "ashen": (idol,), "stone": (trilithons, vows), "neo": (gates,),
           "elder": (star_ring,)}
TOWERS = {"hearth": (lookout, keep), "iron": (signal, keep), "sun": (mud,), "frost": (staves, lookout), "verdant": (treehouse,), "aurelian": (keep,), "meridian": (lookout, mast), "ashen": (boxes,), "stone": (keep,), "neo": (mast,), "elder": (spire,)}
MAKE = {"tomb": lambda D: D.rng.choice(TOMBS[D.cult])(D), "shrine": lambda D: D.rng.choice(SHRINES[D.cult])(D), "tower": lambda D: D.rng.choice(TOWERS[D.cult])(D), "ruin": ruin, "camp": camp}


# ================================================================================================ where they stand
def _people(ctx, x, z, biome):
    """Whose country this is: the nearest town's within a day's walk, else the people the land itself makes."""
    best = None
    for t in ctx.towns:
        d = (t["x"] - x) ** 2 + (t["z"] - z) ** 2
        if d < 620 ** 2 and t["culture"] in STUFF and (best is None or d < best[0]):
            best = (d, t["culture"])
    return best[1] if best else LAND.get(biome, "hearth")


def site(ctx, gx, gz):
    """What stands alone in a cell of the map: (x, z, ground, kind, people, the way it looks, its radius) or None (cached)."""
    memo = ctx.__dict__.setdefault("wild4_sites", {})
    if (gx, gz) in memo:
        return memo[(gx, gz)]
    out = None
    wm = ctx.wm
    rng = random.Random(hash64(ctx.seed, "wilds4", gx, gz))
    rf = float(getattr(ctx, "ruins", 1.0) or 0.0)
    if rng.random() < min(1.0, 0.85 * (0.35 + 0.65 * rf)):
        kinds = [(k, w * (rf if k == "ruin" else 1.0)) for k, w in KINDS]
        for _ in range(9):
            x, z = int(gx * CELL + rng.uniform(6, CELL - 6)), int(gz * CELL + rng.uniform(6, CELL - 6))
            kind = rng.choices([k for k, _w in kinds], [max(0.01, w) for _k, w in kinds])[0]
            if not (48 < x < wm.size - 48 and 48 < z < wm.size - 48):
                continue
            h, biome, info = wm.column(x, z)
            bn = BIOMES[biome]
            if h <= WATER + 2 or h > 128 or _busy(info) or bn in ("ocean", "deep_ocean", "river", "beach", "wasteland"):
                continue                                              # (the wastes have their own: blight4.py)
            r = ROOM[kind]
            if any((t["x"] - x) ** 2 + (t["z"] - z) ** 2 < (t["r"] * 1.45 + 44) ** 2 for t in ctx.towns):
                continue
            if any((p["x"] - x) ** 2 + (p["z"] - z) ** 2 < 76 ** 2 for p in (getattr(wm, "pois", None) or ())):
                continue
            from . import wild4
            if any((q[0] - x) ** 2 + (q[1] - z) ** 2 < 40 ** 2 for q in wild4.titans_near(wm, ctx.seed, ctx.towns, x, z, 40)):
                continue
            hs, ok = [], True
            for k in range(16):
                an = k / 16.0 * math.tau
                for q in (0.5, 1.0):
                    c = wm.column(int(x + math.cos(an) * r * q), int(z + math.sin(an) * r * q))
                    if _busy(c[2]) or c[0] <= WATER:
                        ok = False
                        break
                    hs.append(c[0])
                if not ok:
                    break
            if not ok or max(hs + [h]) - min(hs + [h]) > ROUGH[kind]:
                continue
            f = min(range(4), key=lambda q: (sum(wm.column(x + DIRS[q][0] * e, z + DIRS[q][1] * e)[0] for e in (8, 14)) * 2 + rng.random()))
            if kind == "tower":                                       # (to the top of the rise it is on)
                for _s in range(10):
                    n = max(((x + dx * 3, z + dz * 3) for dx, dz in DIRS), key=lambda c: wm.column(*c)[0])
                    if wm.column(*n)[0] <= wm.column(x, z)[0] or abs(n[0] - (gx + 0.5) * CELL) > CELL * 0.6 or abs(n[1] - (gz + 0.5) * CELL) > CELL * 0.6 or _busy(wm.column(*n)[2]):
                        break
                    x, z = n
                h = wm.column(x, z)[0]
                if h > 132:
                    continue
            out = (x, z, h, kind, _people(ctx, x, z, bn), f, r + 6)
            break
    memo[(gx, gz)] = out
    return out


def near(ctx, xa, za, xb, zb, pad=REACH):
    """The sites that may reach into this rectangle."""
    out = []
    for gx in range(int(xa - pad) // CELL, int(xb + pad) // CELL + 1):
        for gz in range(int(za - pad) // CELL, int(zb + pad) // CELL + 1):
            s = site(ctx, gx, gz)
            if s is not None:
                out.append((gx, gz, s))
    return out


def make(ctx, x, z, h, kind, cult, f, seed, builder=None):
    """One of them built (builder: a particular one, for the studio and the tests).  -> its Site"""
    biome = BIOMES[ctx.wm.column(x, z)[1]]
    D = Site(ctx, x, z, h, f, cult, biome, random.Random(seed))
    (builder or MAKE[kind])(D)
    return D


def standing(ctx, gx, gz):
    """The blocks of a cell's site by chunk, and its tiles (cached)."""
    memo = ctx.__dict__.setdefault("wild4_made", OrderedDict())
    v = memo.get((gx, gz))
    if v is None:
        s = site(ctx, gx, gz)
        v = ({}, {})
        if s is not None:
            v = make(ctx, s[0], s[1], s[2], s[3], s[4], s[5], hash64(ctx.seed, "wilds4-make", gx, gz)).by_chunk()
        memo[(gx, gz)] = v
        if len(memo) > 40:
            memo.popitem(last=False)
    else:
        memo.move_to_end((gx, gz))
    return v


def stamp(ctx, ch, x0, z0):
    """What of them lies in this chunk."""
    cx, cz = x0 >> 4, z0 >> 4
    for gx, gz, s in near(ctx, x0, z0, x0 + CS - 1, z0 + CS - 1):
        blocks, tiles = standing(ctx, gx, gz)
        for (lx, y, lz, bid, meta) in blocks.get((cx, cz), ()):
            if 1 < y < H - 2:
                ch.set(lx, y, lz, bid, meta)
        for (lx, y, lz, tile) in tiles.get((cx, cz), ()):
            ch.set_tile(lx, y, lz, dict(tile))
        if x0 <= s[0] < x0 + CS and z0 <= s[1] < z0 + CS:
            name = "w4_%d_%d" % (gx, gz)
            ch.structures.append(name)
            ch.spawns.append({"type": "structure", "kind": s[3], "x": s[0], "y": s[2] + 1, "z": s[1], "id": name, "culture": s[4]})
