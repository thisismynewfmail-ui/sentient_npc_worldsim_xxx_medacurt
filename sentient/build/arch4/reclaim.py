"""The reclamation works: the building round a plant (docs/recycling.md).

What stands in it, where, and how high is the plant's own (androids/plant/layout.py): here are the walls, the pit, the decks and their
stairs, the light, and the front of it, which is the only part the public ever sees - a hall where things are handed in over a scale, a
hall where they are sold again, and between the two a lobby with chairs in it and a long window.

  _front      the street side: brick to the sills, plate above, the name in lamps; three silos, a tower with a pipe wound about it, and the
              bridge between them that nobody has been over for years
  _hall       piers, tall windows gone brown, a roof of teeth
  _public     the intake, the lobby, the shop
  _above      over them: where the robots charge, where the whole of it is looked at from, where the money is counted
  _inside     the pit, decks, stairs, rails; what is solid of every machine; the belts; the light
"""
import math

from ...world import blocks as B, kit as K
from ...androids.plant import layout as LY
from ..blueprint import PH_FOUND, PH_FLOOR, PH_WALL, PH_ROOF, PH_OPEN, PH_FURNISH
from ..house_engine import N_, E_, S_, W_
from ..structures.engine import BuildFailed

b = B.bid
KID = B.KIT_ID
M = K.MAT_ID
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
LOAD = {c: i for i, c in enumerate(K.LOADS)}

# wall, base, trim, girder, carved, glass, floor of the works, of the public halls
SKIN = {
    "meridian": ("metal_cladding", "bricks_brown", "concrete_gray", "steel_beam", "concrete", "glass_tinted", "metal_plate", "terrazzo"),
    "neo": ("concrete_dark", "basalt_bricks", "metal_cladding", "steel_beam", "dark_concrete", "glass_tinted", "metal_plate", "terrazzo"),
    "iron": ("bricks", "limestone_bricks", "bricks_brown", "steel_beam", "brick", "glass", "metal_plate", "checker_tiles"),
    "ashen": ("rusted_iron", "metal_plate", "scrap_heap", "rusted_iron", "rust", "glass_tinted", "metal_plate", "metal_plate"),
}
ANY = ("dirty_bricks", "bricks_brown", "concrete_stained", "steel_beam", "brick", "glass_tinted", "metal_plate", "stone_bricks")
EAVES = 20


def disc(cx, cz, r):
    q = r * r + r * 0.35
    R = int(r) + 1
    return {(x, z) for x in range(int(cx) - R, int(cx) + R + 2) for z in range(int(cz) - R, int(cz) + R + 2) if (x - cx) ** 2 + (z - cz) ** 2 <= q}


def build(E):
    """E: great_builders.Builder with nothing in it yet."""
    if E.w < LY.BIG[0] or E.d < LY.BIG[1] or E.headroom < 46:
        raise BuildFailed("reclaim: no room")
    R = Reclaim(E)
    R.ground()
    R.hall()
    R.front()
    R.public()
    R.above()
    R.inside()
    R.crown()
    E.lawn({(x, 0) for x in range(E.w)} | {(x, 1) for x in range(E.w)})
    E.close(2, max(q[1] for q in E.bp.blocks), plant="big")


class Reclaim:
    def __init__(self, E):
        self.E, self.bp, self.rr = E, E.bp, E.rr
        self.L = LY.get("big")
        self.w, self.d = LY.BIG
        sk = SKIN.get(E.cult, ANY)
        self.wall, self.base, self.trim, self.beam = (b(q) for q in sk[:4])
        self.carved, self.glass, self.plate, self.tile = M[sk[4]], b(sk[5]), b(sk[6]), b(sk[7])
        self.grate, self.dark = b("metal_grate"), b("concrete_stained")
        E.wall, E.wall2, E.carved, E.floorb = self.wall, self.base, self.carved, self.tile
        self.iron = M["rust"] if E.cult in ("ashen",) else M["cast_iron"]
        x0, z0, x1, z1, h = self.L.pit
        self.hole = {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
        self.solid = set()                                       # what of the floor plan a machine stands on, or a belt, at each height: (x, h, z)

    # ------------------------------------------------------------------ small things
    def put(self, x, y, z, bid, meta=0):
        self.bp.set(x, y, z, bid, meta)

    def kit(self, x, y, z, kind, f, mat=None, v=None):
        self.bp.set(x, y, z, KID[kind], K.meta(f, v if v is not None else self.carved if mat is None else M[mat] if isinstance(mat, str) else mat))

    def at(self, x, y, z):
        v = self.bp.blocks.get((x, y, z))
        return v[0] if v else 0

    # ------------------------------------------------------------------ the ground
    def ground(self):
        bp, E = self.bp, self.E
        bp.phase = PH_FOUND
        pave = b("concrete_gray") if E.tech > 0.5 else b("cobblestone")
        for x in range(self.w):
            for z in range(self.d):
                self.put(x, -1, z, b("stone"))
                inside = 1 <= x <= self.w - 2 and 2 <= z <= self.d - 2
                works = inside and z >= 13
                self.put(x, 0, z, pave if not inside else self.tile if not works else self.plate if (x // 3 + z // 4) % 6 else self.grate if (x + z) % 2 else self.dark)
        # the pit: lined, floored, open
        x0, z0, x1, z1, h = self.L.pit
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                edge = (x, z) not in self.hole
                for y in range(h, 1 if not edge else 0):
                    if y == h:
                        self.put(x, y, z, b("basalt_bricks") if (x + z) % 5 else self.plate)
                    elif edge:
                        self.put(x, y, z, self.dark if y % 3 else self.beam)
                    else:
                        self.put(x, y, z, 0)
                self.put(x, h - 1, z, b("stone"))

    # ------------------------------------------------------------------ the great hall
    def hall(self):
        bp, E, w, d = self.bp, self.E, self.w, self.d
        bp.phase = PH_WALL
        win = KID["window_grid"]
        cells = {(x, z) for x in range(1, w - 1) for z in range(13, d - 1)}
        for (x, z) in cells:
            sides = [f for f, (dx, dz) in enumerate(NEIGH) if (x + dx, z + dz) not in cells]
            if not sides:
                continue
            f = sides[0] if len(sides) == 1 else -1
            a = abs(x - w // 2) if f in (0, 2) else abs(z - 31)
            for y in range(1, EAVES + 1):
                if z == 13:                                                       # (the wall between what is seen and what is not: public() opens it)
                    v = (self.wall, 0)
                elif f >= 0 and a % 7 in (3, 4) and (9 <= y <= 17) and y != 13:
                    v = (win, K.meta(f, self.iron))
                elif y <= 3:
                    v = (self.base, 0)
                elif f >= 0 and a % 7 == 0:
                    v = (self.trim, 0)
                else:
                    v = (self.wall, 0)
                self.put(x, y, z, *v)
        E.pilasters(cells, 1, EAVES, lambda x, z, f: z > 13 and (abs(x - w // 2) if f in (0, 2) else abs(z - 31)) % 7 == 0, kind="buttress", mat=self.carved)
        E.course(EAVES + 1, {c for c in cells if c[1] > 13}, "cornice")
        # the roof: teeth of tin, with a strip of dirty glass down the back of each
        bp.phase = PH_ROOF
        tin = b("roof_tin") if "roof_tin" in B.BY_NAME else self.plate
        for x in range(1, w - 1):
            t = (x - 1) % 11
            y = EAVES + 1 + t // 3
            for z in range(13, d - 1):
                edge = z in (13, d - 2)
                self.put(x, y, z, self.wall if edge else tin)
                if edge or x in (1, w - 2):
                    for q in range(EAVES + 1, y):
                        self.put(x, q, z, self.wall)
                if t == 10:
                    for q in range(EAVES + 1, y + 1):
                        self.put(x, q, z, self.wall if edge else self.glass if z % 5 else self.beam)
        # girders, and the one the crane runs on
        for z in range(17, d - 3, 7):
            for x in range(2, w - 2):
                self.put(x, EAVES, z, self.beam)
                if x % 6 == 0:
                    self.put(x, EAVES - 1, z, self.beam)
        for z in (23, 26):
            for x in range(2, w - 2):
                self.put(x, 17, z, self.beam)
            for y in range(1, 17):
                for x in (2, w - 3):
                    if (x, z) not in {(2, 24)} and not self.at(x, y, z):
                        self.put(x, y, z, self.beam)
        for x in (9, 16, 24, 31, 38, 45):                                            # (hangers, up to the roof)
            for z in (23, 26):
                for y in (18, 19):
                    self.put(x, y, z, b("iron_bars"))
        # a door at the back, for the cart; one at the side, for what goes out in cubes
        bp.phase = PH_OPEN
        for q in (-1, 0, 1):
            for y in (1, 2, 3):
                self.put(17 + q, y, d - 2, 0)
        for y in (1, 2, 3):
            for z in (25, 26):
                self.put(w - 2, y, z, 0)
        bp.phase = PH_FURNISH
        for q in (-1, 0, 1):
            self.put(17 + q, 4, d - 1, KID["awning"], K.meta(S_, K.DYE_ID["black_stripe"]))

    # ------------------------------------------------------------------ the front
    def front(self):
        bp, E, w = self.bp, self.E, self.w
        top = 13
        bp.phase = PH_WALL
        cells = {(x, z) for x in range(1, w - 1) for z in range(2, 13)}
        for (x, z) in cells:
            f = N_ if z == 2 else W_ if x == 1 else E_ if x == w - 2 else None
            if f is None:
                continue
            a = abs(x - 28) if f == N_ else abs(z - 7)
            for y in range(1, top + 1):
                v = (self.wall, 0)
                if y <= 2:
                    v = (self.base, 0)
                elif f == N_ and x not in (1, w - 2) and a % 5 in (2, 3) and y in (3, 4, 5):
                    v = (KID["window_wide"], K.meta(N_, self.iron))
                elif f == N_ and a % 5 in (2, 3) and y in (9, 10):
                    v = (KID["window_grid"], K.meta(N_, self.iron))
                elif y == 7 or a % 5 == 0:
                    v = (self.trim, 0)
                self.put(x, y, z, *v)
        E.course(7, cells, "band")
        E.course(top + 1, cells, "cornice")
        bp.phase = PH_FLOOR
        for (x, z) in cells:                                                          # the floor over the halls, the roof over that
            if z > 2 and 1 < x < w - 2:
                self.put(x, 7, z, self.plate)
            self.put(x, top, z, self.wall if z == 2 or x in (1, w - 2) else b("concrete_gray") if (x + z) % 7 else self.grate)
        bp.phase = PH_ROOF
        for x in range(1, w - 1):
            if x % 2 == 0 or x in (1, w - 2):
                self.put(x, top + 1, 2, self.wall)
        for x in range(1, w - 1):
            self.kit(x, top + 1, 3, "iron_rail", S_, "cast_iron") if x % 2 and 1 < x < w - 2 else None
        # the way in
        E.doorway(28, 2, N_, wide=1, high=3)
        bp.phase = PH_FURNISH
        for x in range(25, 32):
            self.put(x, 4, 1, KID["awning"], K.meta(N_, K.DYE_ID["yellow_stripe"]))
        # where they are handed in: a gate for carts beside the door, painted so that nobody can say they did not see it
        bp.phase = PH_OPEN
        for x in (9, 10, 11):
            for y in (1, 2, 3, 4):
                self.put(x, y, 2, 0)
        bp.phase = PH_FURNISH
        for x in (8, 12):
            self.put(x, 1, 1, KID["bollard"], 0)
        # its name, in light
        name = "RECLAMATION"
        for i, ch in enumerate(name):
            x = 28 + len(name) - 1 - i * 2                                            # (read from the street)
            self.put(x, top + 3, 2, KID["letter"], K.meta(N_, K.LETTERS.index(ch)))
            self.put(x, top + 2, 2, b("steel_frame"))
        for i, ch in enumerate("INTAKE"):
            self.put(13 - i, 6, 1, KID["letter"], K.meta(N_, K.LETTERS.index(ch)))
        for i, ch in enumerate("PARTS"):
            self.put(47 - i, 6, 1, KID["letter"], K.meta(N_, K.LETTERS.index(ch)))
        for x in (6, 15, 24, 32, 41, 50):
            self.kit(x, 5, 1, "alarm_lamp", N_, v=0)
        for x in (4, 20, 36, 52):
            if not self.at(x, 1, 0):
                self.put(x, 1, 0, KID["street_light"], K.meta(0, 0))

    # ------------------------------------------------------------------ what the street sees over the wall
    def crown(self):
        bp, w = self.bp, self.w
        bp.phase = PH_ROOF
        skin, band = (b("rusted_iron"), b("metal_plate")) if self.E.cult != "iron" else (b("bricks_brown"), b("rusted_iron"))

        def tank(cx, cz, r, y0, h, dome=True):
            for y in range(y0, y0 + h):
                for c in disc(cx, cz, r) - disc(cx, cz, r - 1):
                    self.put(c[0], y, c[1], band if (y - y0) % 5 == 4 else skin)
            for c in disc(cx, cz, r):
                self.put(c[0], y0 + h, c[1], band)
            if dome:
                for k in range(1, int(r) + 1):
                    rr = math.sqrt(max(0.0, r * r - k * k))
                    for c in disc(cx, cz, rr) if rr >= 1 else {(cx, cz)}:
                        self.put(c[0], y0 + h + k, c[1], skin)
        for i, x in enumerate((6, 13, 20)):                                              # three silos on the roof of the front
            tank(x, 8, 2.6, 14, 9 + (i % 2) * 2)
            for y in range(14, 24):
                self.put(x, y, 11, b("ladder"), S_) if False else None
        # the tower: a pot on legs, a platform round it, a frame on top, and one pipe that has gone round it twice and comes down again
        cx, cz = 45, 8
        tank(cx, cz, 3.6, 14, 15, dome=False)
        for k, r in enumerate((3.4, 2.9, 2.4, 2.0)):
            for c in disc(cx, cz, r) - disc(cx, cz, r - 1):
                self.put(c[0], 30 + k, c[1], skin)
        ring = disc(cx, cz, 6.2)
        for c in ring - disc(cx, cz, 3.6):
            if c[1] >= 2:
                self.put(c[0], 29, c[1], self.grate)
        for c in ring:
            if c[1] >= 2 and any((c[0] + dx, c[1] + dz) not in ring for dx, dz in NEIGH):
                f = next(q for q, (dx, dz) in enumerate(NEIGH) if (c[0] + dx, c[1] + dz) not in ring)
                self.kit(c[0], 30, c[1], "iron_rail", (f + 2) & 3, "cast_iron")
        for sx in (-2, 2):
            for sz in (-2, 2):
                for y in range(34, 42):
                    self.put(cx + sx, y, cz + sz, self.beam)
        for y in (37, 41):
            for q in range(-2, 3):
                for s in (-2, 2):
                    self.put(cx + q, y, cz + s, self.beam)
                    self.put(cx + s, y, cz + q, self.beam)
        self.put(cx, 41, cz, b("brazier"))
        pipe = b("copper_block") if self.E.cult == "iron" else b("oxidized_copper")
        P = [(cx + 5, 14, cz + 3), (cx + 5, 26, cz + 3), (cx + 5, 33, cz), (cx + 1, 36, cz - 4), (cx - 4, 33, cz - 3), (cx - 5, 27, cz + 2), (cx - 7, 20, cz + 3), (cx - 9, 14, cz + 3)]
        for p, q in zip(P, P[1:]):
            n = int(max(abs(q[i] - p[i]) for i in range(3))) * 2
            for k in range(n + 1):
                c = [int(round(p[i] + (q[i] - p[i]) * k / n)) for i in range(3)]
                if c[2] >= 2:
                    self.put(c[0], c[1], c[2], pipe)
                    self.put(c[0], c[1] + 1, c[2], pipe) if k % 2 == 0 else None
        # the bridge from the silos up to it
        for x in range(21, cx - 5):
            y = 25 + int((x - 21) * 0.24)
            for z in (7, 9):
                self.put(x, y, z, self.beam)
                self.put(x, y + 2, z, b("iron_bars") if x % 3 else self.beam)
                if x % 3 == 0:
                    self.put(x, y + 1, z, b("iron_bars"))
            self.put(x, y, 8, b("rail") if "rail" in B.BY_NAME and False else self.grate)
        for q in (28, 35):
            for y in range(14, 25 + int((q - 21) * 0.24)):
                self.put(q, y, 8, self.beam if y % 4 else b("iron_block"))
        # chimneys at the back, two of them alight
        for i, (x, z) in enumerate(((5, self.d - 5), (14, self.d - 5), (51, 44 + 2))):
            h = 44 - i * 5
            for y in range(EAVES + 1, h):
                r = 2.0 if y < h - 9 else 1.5
                for c in disc(x, z, r) - disc(x, z, r - 1):
                    if 1 < c[0] < w - 1 and c[1] < self.d - 1:
                        self.put(c[0], y, c[1], self.base if y % 7 else band)
            self.put(x, h - 1, z, b("smokestack"))
            self.put(x, h - 2, z, b("smokestack"))

    # ------------------------------------------------------------------ the public side
    def public(self):
        bp, E = self.bp, self.E
        bp.phase = PH_WALL
        fin = b("plaster_white") if "plaster_white" in B.BY_NAME else self.trim
        for x, side in ((22, W_), (34, E_)):                                              # between the lobby and the two halls: an arch
            for z in range(3, 13):
                for y in range(1, 7):
                    self.put(x, y, z, 0 if 5 <= z <= 8 and y <= 4 else fin if y > 1 else self.base)
        bp.phase = PH_OPEN
        # into the wall to the works: the mouth behind the scale; the long windows; the staff's door
        for x in range(8, 12):
            for y in range(1, 5):
                self.put(x, y, 13, 0)
        for x in list(range(15, 21)) + list(range(23, 27)) + list(range(30, 34)):
            for y in (2, 3, 4):
                self.put(x, y, 13, self.glass)
        E._door(28, 1, 13, N_)
        bp.anchors[-1]["staff"] = 1
        self.put(38, 4, 13, 0)                                                             # (what comes through on the belt)
        self.put(38, 5, 13, 0)
        for y in (1, 2, 3):
            self.put(50, y, 13, 0)
        # where somebody stands and says what it is worth
        bp.phase = PH_FURNISH
        ct = KID["counter"]
        va = K.variant(E.cult, 1) if hasattr(K, "variant") else 0
        for x in range(14, 21):
            self.put(x, 1, 9, ct, K.meta(N_, va))
        self.put(15, 2, 9, KID["till"], K.meta(N_, va))
        self.put(18, 2, 9, KID["scales"], K.meta(N_, 0))
        self.put(20, 2, 9, KID["newspaper"], K.meta(N_, 0))
        bp.anchor("counter", 16, 1, 9, face=N_, stand=(16, 1, 10), customer=(16, 1, 8), block=ct, bar=False)
        bp.room("android_intake", 2, 3, 21, 12, 1, "public")
        st = list(E.spec.get("stations") or [])
        if "recycler_press" in st:
            self.put(19, 1, 12, B.STATIONS["recycler_press"], N_)
            bp.tile(19, 1, 12, {"type": "station", "station": "recycler_press"})
            bp.anchor("station", 19, 1, 12, face=N_, stand=(19, 1, 11), station="recycler_press")
        for x in (3, 4, 5):
            self.put(x, 1, 3, KID["bench"], K.meta(S_, va))
            bp.anchor("seat", x, 1, 3, face=S_, stand=(x, 1, 4))
        for x, z in ((6, 7), (6, 5), (13, 5), (13, 7)):
            self.put(x, 1, z, KID["rope_post"], K.meta(0, va))
        for x, mk, f in ((2, "limb_bin", E_), (2, "limb_bin", E_)):
            pass
        self.stuff([(2, 6, "limb_bin", E_), (2, 8, "limb_heap", E_), (21, 3, "android_rack", W_), (21, 10, "android_rack", W_), (3, 12, "limb_bin", N_)])
        self.kit(14, 3, 12, "tally_board", N_, v=0)
        self.kit(20, 3, 3, "wall_clock", S_, v=va)
        self.kit(4, 3, 12, "tool_rack", N_, v=va)
        self.sign(5, 3, 12, N_, "Bought by weight. Empty their pockets or we will.")
        # chairs, a number, a plant somebody waters
        for z in (4, 5, 9, 10):
            for x, f in ((24, E_), (32, W_)):
                self.put(x, 1, z, KID["bench"], K.meta(f, va))
                bp.anchor("seat", x, 1, z, face=f, stand=(x + (1 if f == E_ else -1), 1, z))
        for x, z in ((23, 3), (33, 3)):
            self.put(x, 1, z, KID["tall_plant"], K.meta(0, va))
        self.put(23, 1, 12, KID["water_pump"] if False else KID["vendor"], K.meta(N_, 0))
        self.kit(27, 4, 12, "watcher", N_, v=0)
        self.kit(29, 4, 12, "alarm_lamp", N_, v=0)
        self.sign(30, 5, 12, N_, "Relatives may wait here.") if False else None
        self.sign(27, 3, 12, N_, "STAFF ONLY. You will not like it.")
        self.put(26, 1, 7, KID["departure_board"], K.meta(N_, 0)) if False else None
        bp.room("waiting", 23, 3, 33, 12, 1, "public")
        # the shop: bins you can put your arm in, rails, shelves; three of them in the window with a price on
        for x in range(44, 53):
            self.put(x, 1, 10, ct, K.meta(N_, va))
        self.put(45, 2, 10, KID["till"], K.meta(N_, va))
        self.put(51, 2, 10, KID["scales"], K.meta(N_, 0))
        self.put(49, 2, 10, KID["eye_tray"], K.meta(N_, 0))
        bp.anchor("counter", 47, 1, 10, face=N_, stand=(47, 1, 11), customer=(47, 1, 9), block=ct)
        bp.anchor("counter", 50, 1, 10, face=N_, stand=(50, 1, 11), customer=(50, 1, 9), block=ct)
        bp.room("android_store", 35, 3, 54, 12, 1, "public")
        self.stuff([(37, 3, "android_pod", S_), (40, 3, "android_pod", S_), (43, 3, "android_pod", S_), (36, 8, "limb_bin", E_), (36, 10, "limb_bin", E_), (38, 11, "limb_heap", N_), (40, 11, "limb_bin", N_), (42, 11, "limb_bin", N_),
                    (40, 7, "body_stand", N_), (42, 7, "body_stand", N_), (44, 7, "body_stand", N_), (54, 4, "android_rack", W_), (54, 6, "android_rack", W_), (54, 8, "android_rack", W_), (48, 6, "limb_bin", N_), (50, 6, "limb_bin", N_),
                    (47, 3, "limb_heap", S_), (52, 3, "android_rack", S_)])
        for x, v in ((46, 0), (49, 2)):
            self.put(x, 1, 5, KID["hand_crate"], K.meta(N_, v))
        for x in (45, 48, 51):
            self.kit(x, 3, 12, "limb_rail", N_, v=0)
        self.kit(43, 3, 12, "price_board", N_, v=va)
        self.sign(53, 3, 12, N_, "As found. No questions. No returns. No crying on the merchandise.")
        lamp = KID["ceiling_light"]
        for x in (6, 12, 18, 26, 30, 38, 44, 50):
            for z in (5, 10):
                self.put(x, 6, z, lamp, K.meta(0, va))

    def sign(self, x, y, z, f, text):
        sg = b("sign") if "sign" in B.BY_NAME else None
        if sg is None:
            return
        self.put(x, y, z, sg, f)
        self.bp.tile(x, y, z, {"type": "sign", "text": text})

    def stuff(self, rows):
        """The androids' own fittings (androids/works.py keeps what is in them)."""
        for x, z, mk, f in rows:
            bid = b(mk)
            self.put(x, 1, z, bid, f)
            self.bp.tile(x, 1, z, {"type": "chest", "bin": mk, "inv": [None] * B.CONTAINER[bid], "f": f} if B.CONTAINER[bid] else {"type": "amount", "k": mk, "occ": None, "look": None, "name": None, "f": f, "on": True})
            dx, dz = NEIGH[f]
            a = {"face": f, "mk": mk}
            if mk != "android_pod":
                a["stand"] = (x + dx, 1, z + dz)
            self.bp.anchor("amount", x, 1, z, **a)

    # ------------------------------------------------------------------ over the halls
    def above(self):
        bp, E = self.bp, self.E
        y = 8
        bp.phase = PH_WALL
        for x in (15, 41):
            for z in range(3, 13):
                for q in range(y, 13):
                    self.put(x, q, z, self.trim)
        bp.phase = PH_OPEN
        for x in range(17, 40):                                                             # the long window over the works
            for q in (y + 1, y + 2):
                if abs(x - 28) > 1:
                    self.put(x, q, 13, self.glass)
        E._door(28, y, 13, N_)
        for x in (15, 41):
            for q in (y, y + 1):
                self.put(x, q, 8, 0)
        bp.phase = PH_FURNISH
        va = K.variant(E.cult, 1) if hasattr(K, "variant") else 0
        for x in range(19, 38, 3):
            if abs(x - 28) > 1:
                self.put(x, y, 11, KID["desk"], K.meta(S_, va))
                self.put(x + 1, y, 11, KID["desk"], K.meta(S_, va))
                self.put(x, y, 10, KID["office_chair"], K.meta(S_, va))
                self.put(x + 1, y + 1, 11, KID["viewer"], K.meta(N_, va))
        self.kit(22, y + 1, 3, "tally_board", S_, v=0)
        self.kit(33, y + 1, 3, "gauges", S_, v=0)
        for x in range(4, 14, 3):                                                            # where they stand at night to be full again
            for z in (4, 9):
                self.put(x, y, z, b("charge_dock"), S_ if z == 4 else N_)
                bp.tile(x, y, z, {"type": "amount", "k": "charge_dock", "occ": None, "f": S_ if z == 4 else N_, "on": True})
                bp.anchor("amount", x, y, z, face=S_ if z == 4 else N_, mk="charge_dock")
        for x in (44, 47, 50):
            self.put(x, y, 11, KID["filing_cabinet"], K.meta(N_, va))
        self.put(46, y, 7, KID["desk"], K.meta(N_, va))
        self.put(46, y, 8, KID["office_chair"], K.meta(N_, va))
        self.put(52, y, 5, KID["safe"], K.meta(W_, va))
        self.kit(48, y + 1, 3, "mouth_wall", S_, v=0)
        self.kit(49, y + 1, 3, "face_wall", S_, v=0)
        for x in (8, 22, 28, 34, 48):
            self.put(x, 12, 7, KID["ceiling_light"], K.meta(0, va))
        bp.room("office", 2, 3, 54, 12, y, "work", floor=1)

    # ------------------------------------------------------------------ behind the wall
    def inside(self):
        bp, E, L = self.bp, self.E, self.L
        up = lambda h: h + 1                                                                 # noqa: E731
        # ---- decks
        bp.phase = PH_FLOOR
        deck = set()
        for x0, z0, x1, z1, h in L.decks:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    deck.add((x, z))
        deck -= {(x, z) for x, _, z in L.hatch}                                               # (the hole they are dropped through)
        for (x, z) in deck:
            if not self.at(x, 7, z):
                self.put(x, 7, z, self.grate if (x + z) % 9 else self.plate)
        # ---- stairs, each step on something
        step = B.STAIRS["concrete"]
        bp.phase = PH_WALL
        stair_cells, landings = set(), set()
        for x, h, z, f in L.stairs:
            self.put(x, up(h), z, step, f)
            if h >= 0:
                if h > 0:
                    self.put(x, up(h) - 1, z, self.beam)
            else:
                for y in range(L.pit[4] + 1, up(h)):
                    self.put(x, y, z, self.dark)
            stair_cells.add((x, z, h))
            for q in range(1, 4):
                if self.at(x, up(h) + q, z):
                    self.put(x, up(h) + q, z, 0)
        first, last = L.stairs[0], [s for s in L.stairs if s[1] >= 0][-1]
        landings.add((last[0] + 1, last[2]))
        landings.add((19, 37))
        # ---- what is solid of the machines
        bp.phase = PH_FURNISH
        taken = set()
        for sid in L.order:
            for (x, h, z) in L.hull(sid):
                taken.add((x, h, z))
                if self.at(x, up(h), z) == 0:
                    self.put(x, up(h), z, B.PLANT_HULL)
        for sid, s in L.st.items():
            if s["k"] == "crucible":
                for (x, h, z) in L.bath(sid):
                    self.put(x, up(h), z, B.PLANT_BATH)
        for x in range(8, 12):                                                                # (the mouth: shut to anything that walks)
            for h in range(4):
                self.put(x, up(h), 13, B.PLANT_HULL)
        # ---- belts
        for (x, h, z), top in L.belts().items():
            if (x, h, z) in taken or z == 13 and h < 3:
                continue
            y = up(h)
            floor = self.at(x, y - 1, z)
            if self.at(x, y, z):
                continue
            on = floor and B.SOLID[floor] and not (floor in B.PLANT_BLOCKS)
            self.put(x, y, z, (B.PLANT_SILL if top < 0.4 else B.PLANT_BELT) if on else B.PLANT_SLAT[max(0, min(3, int(math.ceil(top * 4 - 0.02)) - 1))])
            taken.add((x, h, z))
        # ---- rails: round the pit, round the decks - but not where one comes up, or where a thing goes over the edge
        open_ = {(x, z) for (x, h, z) in taken if h == 0}
        for x in range(L.pit[0] - 1, L.pit[2] + 2):
            for z in range(L.pit[1] - 1, L.pit[3] + 2):
                if (x, z) in self.hole or (x, z) in landings or (x, z) in open_ or self.at(x, 1, z):
                    continue
                out = [f for f, (dx, dz) in enumerate(NEIGH) if (x + dx, z + dz) in self.hole]
                if out:
                    self.kit(x, 1, z, "iron_rail", (out[0] + 2) & 3, self.iron)
        hung = {(x, z) for (x, h, z) in taken if h in (7, 8)}
        for (x, z) in deck:
            if (x, z) in landings or (x, z) in hung or self.at(x, 8, z):
                continue
            out = [f for f, (dx, dz) in enumerate(NEIGH) if (x + dx, z + dz) not in deck and not self.solid_wall(x + dx, 8, z + dz)]
            out = [f for f in out if (x + NEIGH[f][0], z + NEIGH[f][1], 6) not in stair_cells and (x + NEIGH[f][0], z + NEIGH[f][1]) not in landings]
            if out:
                self.kit(x, 8, z, "iron_rail", (out[0] + 2) & 3, self.iron)
        # ---- stops, on their posts
        for x, h, z, f in L.stops:
            if not self.at(x, up(h), z):
                self.put(x, up(h), z, B.PLANT_STOP, f)
        # ---- light: brown, and not enough of it
        for x in range(5, self.w - 3, 8):
            for z in range(17, self.d - 3, 7):
                for h in (6 if (x, z) not in deck else 5, 15):
                    if self.at(x, up(h), z) == 0:
                        self.put(x, up(h), z, B.PLANT_LIGHT)
        for x, h, z in ((22, -4, 31), (28, -3, 27), (34, -4, 28), (24, 3, 24), (24, 1, 28), (33, -2, 24), (10, 2, 26), (10, 2, 32), (10, 2, 37), (4, 3, 40), (24, 3, 46), (34, 3, 45), (41, 3, 45), (43, 3, 22), (50, 3, 24), (50, 3, 31),
                        (50, 9, 36), (50, 9, 30), (50, 9, 24), (50, 9, 18), (35, 3, 16), (50, 3, 18), (4, 9, 20), (4, 9, 34), (18, 3, 20), (18, 3, 30)):
            if self.at(x, up(h), z) == 0:
                self.put(x, up(h), z, B.PLANT_LIGHT)
        # ---- what stands about: heaps in the corners, tanks along the wall, chains
        for x, z, k in ((2, 33, "part_heap"), (2, 34, "part_heap"), (2, 38, "hand_crate"), (15, 39, "part_heap"), (16, 40, "part_heap"), (30, 38, "hand_crate"), (45, 47, "hand_crate"), (40, 14, "crate"), (44, 14, "crate"), (2, 29, "pressure_tank"), (2, 20, "pressure_tank"),
                        (53, 31, "pressure_tank"), (29, 48, "part_heap"), (38, 47, "part_heap") if False else (2, 41, "part_heap")):
            if not self.at(x, 1, z) and (x, 0, z) not in taken:
                self.put(x, 1, z, KID[k], K.meta(0, 0))
        for x, z, k in ((20, 29, "part_heap"), (21, 34, "part_heap"), (24, 33, "hand_crate"), (25, 34, "part_heap"), (26, 30, "part_heap")):
            if not self.at(x, -5, z):
                self.put(x, -5, z, KID[k], K.meta(0, 0))
        for i, (x, z) in enumerate(((16, 24), (16, 31), (45, 24), (21, 31), (35, 17), (29, 38), (8, 24), (13, 31), (40, 24), (44, 38), (8, 45), (33, 45), (22, 17))):
            for y in range(EAVES - 1 - (i % 3) * 2, EAVES):
                if self.at(x, y, z) == 0:
                    self.put(x, y, z, KID["chain_hook"], K.meta(i % 4, LOAD[("none", "android_arm", "cable", "engine_part", "android_leg", "shell")[i % 6]] if y == EAVES - 1 - (i % 3) * 2 else 0))
        # ---- the names of things, where nobody reads them
        for x, y, z, f, t in ((13, 4, 14, S_, "NO TALKING TO THE STOCK"), (29, 3, 14, S_, "Days since anybody cared: 0")):
            if self.at(x, y, z) == 0:
                self.sign(x, y, z, f, t)

    def solid_wall(self, x, y, z):
        v = self.at(x, y, z)
        return bool(v) and B.SOLID[v] and not B.IS_KIT[v]


assert E_ and W_ and S_
