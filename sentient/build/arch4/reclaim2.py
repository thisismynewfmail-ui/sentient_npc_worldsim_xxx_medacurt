"""The great works of a metropolis: the building round the Descent (androids/plant/grand.py; docs/recycling.md).

What stands in it, where, how high, and what goes through which floor is the plan's: here are the walls, the floors and the stairs, the room in
the middle, the light, and the front.  It is raised as reclaim.py raises the works of a city, with three times the ground and four times the storeys.

  ground      the street floor, and under it the pit and the two halls on either side of it
  hall        piers and tall windows gone brown, three storeys of them; a roof of teeth, and a lantern over the shaft
  floors      two more, of plate and grating, with holes in them; what holds them up; the stairs; whatever is solid of a machine, or of a belt
  pod         the control room, hung over the Well
  front       the street side: the counters, a flight of stairs for whoever would like to watch, the shop; over it the public gallery, and over that where they
              are counted
  crown       domes, a tower with a pipe wound about it, a bridge up to it, stacks with fire on them;   yard: where the wagons leave
"""
import math

from ...world import blocks as B, kit as K
from ...androids.plant import layout as LY, grand as GR
from ..blueprint import PH_FOUND, PH_FLOOR, PH_WALL, PH_ROOF, PH_OPEN, PH_FURNISH
from ..house_engine import N_, E_, S_, W_
from ..structures.engine import BuildFailed
from .reclaim import Reclaim, disc, KID, M, NEIGH, LOAD, SKIN, ANY, b

F, G, MID, TOP, ROOF = GR.F, GR.G_, GR.M_, GR.T_, GR.ROOF
CX, CZ = 50, 43


def build(E):
    """E: great_builders.Builder with nothing in it yet."""
    if E.w < GR.W or E.d < GR.D or E.headroom < 76:
        raise BuildFailed("reclaim: no room for the great one")
    R = Descent(E)
    for part in (R.ground, R.hall, R.front, R.floors, R.solids, R.pod, R.public, R.gallery, R.offices, R.rails, R.ropes, R.lights, R.about, R.crown, R.yard):
        part()
    E.lawn({(x, 0) for x in range(E.w)} | {(x, 1) for x in range(E.w)})
    E.close(4, max(q[1] for q in E.bp.blocks), plant="grand")


class Descent(Reclaim):
    def __init__(self, E):
        self.E, self.bp, self.rr = E, E.bp, E.rr
        self.L = L = LY.get("grand")
        self.w, self.d = GR.GRAND
        sk = SKIN.get(E.cult, ANY)
        self.wall, self.base, self.trim, self.beam = (b(q) for q in sk[:4])
        self.carved, self.glass, self.plate, self.tile = M[sk[4]], b(sk[5]), b(sk[6]), b(sk[7])
        self.grate, self.dark = b("metal_grate"), b("concrete_stained")
        E.wall, E.wall2, E.carved, E.floorb = self.wall, self.base, self.carved, self.tile
        self.iron = M["rust"] if E.cult in ("ashen",) else M["cast_iron"]
        self.solid, self.low, self.fl = GR._free(L)
        self.pit = {(x, z) for x0, z0, x1, z1, h in L.floors if h == F for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
        self.void = {(x, z) for x in range(GR.VOID[0], GR.VOID[2] + 1) for z in range(GR.VOID[1], GR.VOID[3] + 1)}
        self.podc = {(x, z) for x in range(GR.POD[0], GR.POD[2] + 1) for z in range(GR.POD[1], GR.POD[3] + 1)}
        self.steps, self.keep = set(), set()                      # cells a stair is in;  cells nothing is to be put in (stairs, landings, posts)
        self.under = self._under()

    def _under(self):
        """What of each floor something hangs or runs over: there it is a grating, or it would never dry."""
        out = {}
        for e in self.L.ed.values():
            s = 0.0
            while s <= e["len"]:
                (x, h, z), _ = LY.along(e["pts"], s)
                for q in (G, MID, TOP):
                    if q <= h < q + 5.4 and e["k"] == "rail":
                        for a in (-1, 0, 1):
                            for c in (-1, 0, 1):
                                out.setdefault(q, set()).add((int(math.floor(x)) + a, int(math.floor(z)) + c))
                s += 0.5
        return out

    # ------------------------------------------------------------------ the street floor, and what is under it
    def ground(self):
        bp, E = self.bp, self.E
        bp.phase = PH_FOUND
        pave = b("concrete_gray") if E.tech > 0.5 else b("cobblestone")
        rim = {(x + dx, z + dz) for (x, z) in self.pit for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - self.pit
        for (x, z) in rim:                                                                      # (lined: brick below, plate above, a girder every so often)
            for y in range(F, 0):
                self.put(x, y, z, self.base if y < F + 4 else self.beam if (x + z) % 7 == 0 else self.dark)
        for (x, z) in self.pit:
            self.put(x, F - 1, z, b("stone"))
            self.put(x, F, z, b("basalt_bricks") if (x + z * 2) % 7 else self.plate)
            for y in range(F + 1, 0):
                self.put(x, y, z, 0)
        for x in range(self.w):
            for z in range(self.d):
                if (x, z) in self.pit and (x, z) not in self.fl[G]:
                    self.put(x, 0, z, 0)
                    continue
                if (x, z) not in self.pit:
                    self.put(x, -1, z, b("stone"))
                inside = 1 <= x <= self.w - 2 and 2 <= z <= 73
                works = inside and z >= 13
                if not inside:
                    v = pave if z < 74 else self.dark if (x * 3 + z) % 5 else self.plate
                elif not works:
                    v = self.tile
                elif (x, z) in self.pit:                                                         # (over the halls below it is a floor like the ones above)
                    v = self.grate if (x, z) in self.under.get(G, ()) or (x + z) % 11 == 0 else self.plate
                else:
                    v = self.plate if (x // 3 + z // 4) % 6 else self.dark
                self.put(x, 0, z, v)

    # ------------------------------------------------------------------ the great hall
    def hall(self):
        bp, E, w = self.bp, self.E, self.w
        bp.phase = PH_WALL
        win = KID["window_grid"]
        cells = {(x, z) for x in range(1, w - 1) for z in range(13, 74)}
        for (x, z) in cells:
            sides = [f for f, (dx, dz) in enumerate(NEIGH) if (x + dx, z + dz) not in cells]
            if not sides:
                continue
            f = sides[0] if len(sides) == 1 else -1
            a = abs(x - CX) if f in (0, 2) else abs(z - CZ)
            for y in range(1, ROOF + 1):
                q = (y - 1) % 12                                                                    # (how high in its storey)
                if z == 13:
                    v = (self.wall, 0) if y % 12 else (self.trim, 0)
                elif f >= 0 and a % 7 in (2, 3, 4) and 3 <= q <= 9 and q != 6:
                    v = (win, K.meta(f, self.iron))
                elif y <= 3:
                    v = (self.base, 0)
                elif q == 11 or f >= 0 and a % 7 == 0:
                    v = (self.trim, 0)
                else:
                    v = (self.wall, 0)
                self.put(x, y, z, *v)
        E.pilasters(cells, 1, ROOF, lambda x, z, f: z > 13 and (abs(x - CX) if f in (0, 2) else abs(z - CZ)) % 7 == 0, kind="buttress", mat=self.carved)
        for y in (12, 24):
            E.course(y, {c for c in cells if c[1] > 13}, "band")
        E.course(ROOF + 1, {c for c in cells if c[1] > 13}, "cornice")
        # the roof: teeth of tin with dirty glass down the back of each, and over the shaft a lantern as long as a church
        bp.phase = PH_ROOF
        tin = b("roof_tin") if "roof_tin" in B.BY_NAME else self.plate
        lan = {(x, z) for (x, z) in self.void if 1}
        for x in range(1, w - 1):
            t = (x - 1) % 11
            y = ROOF + 1 + t // 3
            for z in range(13, 74):
                edge = z in (13, 73)
                if (x, z) in lan:
                    continue
                self.put(x, y, z, self.wall if edge else tin)
                near = any((x + dx, z + dz) in lan for dx, dz in NEIGH)
                if edge or x in (1, w - 2) or near:
                    for q in range(ROOF + 1, y if not near else ROOF + 6):
                        if self.at(x, q, z) == 0 or near:
                            self.put(x, q, z, self.wall if edge or not near else self.trim)
                if t == 10:
                    for q in range(ROOF + 1, y + 1):
                        if not near:
                            self.put(x, q, z, self.wall if edge else self.glass if z % 5 else self.beam)
        vx0, vz0, vx1, vz1 = GR.VOID
        half = (vx1 - vx0) // 2
        for (x, z) in lan:
            k = min(x - vx0, vx1 - x)
            y = ROOF + 6 + int(8.4 * math.sqrt(max(0.0, 1.0 - (1.0 - k / float(half)) ** 2)))
            rib = (z - vz0) % 6 == 0 or k in (0, half)
            self.put(x, y, z, self.beam if rib else self.glass)
            if k and rib:
                self.put(x, y - 1, z, self.beam)
            if z in (vz0, vz1):
                for q in range(ROOF + 2, y):
                    self.put(x, q, z, self.beam if (x - vx0) % 5 == 0 or q % 4 == 0 else self.glass)
        # girders across, one storey under the roof each a man's height deep; and a pair along the shaft that carry the room in the middle of it
        for z in range(17, 72, 6):
            for x in range(2, w - 2):
                if (x, z) in self.void:
                    continue
                self.put(x, ROOF, z, self.beam)
                if x % 6 == 0:
                    self.put(x, ROOF - 1, z, self.beam)
        for z in (39, 47):
            for x in range(vx0 - 1, vx1 + 2):
                self.put(x, ROOF, z, self.beam)
                self.put(x, ROOF + 2, z, self.beam)
                if x % 4 == 0:
                    self.put(x, ROOF + 1, z, b("iron_bars"))
        # what the walls are open for: rails and belts, at the back
        bp.phase = PH_OPEN
        for x0, x1, y0, y1 in ((9, 11, 31, 35), (69, 70, 1, 3), (75, 78, 1, 3)):
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    self.put(x, y, 73, 0)
        for x, z, f in ((84, 73, S_), (40, 73, S_)):                                                 # the staff's own doors, to the yard
            E._door(x, 1, z, f)
            bp.anchors[-1]["staff"] = 1

    # ------------------------------------------------------------------ the front: three storeys of it
    def front(self):
        bp, E, w = self.bp, self.E, self.w
        top = ROOF - 2
        bp.phase = PH_WALL
        cells = {(x, z) for x in range(1, w - 1) for z in range(2, 13)}
        for (x, z) in cells:
            f = N_ if z == 2 else W_ if x == 1 else E_ if x == w - 2 else None
            if f is None:
                continue
            a = abs(x - CX) if f == N_ else abs(z - 7)
            for y in range(1, top + 1):
                q = (y - 1) % 12
                v = (self.wall, 0)
                if y <= 2:
                    v = (self.base, 0)
                elif f == N_ and x not in (1, w - 2) and a % 7 in (2, 3, 4, 5) and (2 <= q <= 5 if y < 12 else 2 <= q <= 8 and q != 5):
                    v = (KID["window_wide" if y < 12 else "window_grid"], K.meta(N_, self.iron))
                elif f != N_ and a % 4 == 2 and 3 <= q <= 7:
                    v = (KID["window_grid"], K.meta(f, self.iron))
                elif q == 11 or a % 7 == 0:
                    v = (self.trim, 0)
                self.put(x, y, z, *v)
        E.pilasters(cells, 1, top, lambda x, z, f: f == N_ and abs(x - CX) % 7 == 0 and abs(x - CX) > 3, kind="buttress", mat=self.carved)
        for y in (12, 24):
            E.course(y, cells, "band")
        E.course(top + 1, cells, "cornice")
        bp.phase = PH_ROOF
        for (x, z) in cells:
            self.put(x, top, z, self.wall if z == 2 or x in (1, w - 2) else b("concrete_gray") if (x + z) % 7 else self.grate)
        for x in range(1, w - 1):
            if x % 2 == 0 or x in (1, w - 2):
                self.put(x, top + 1, 2, self.wall)
        # the way in; and where the carts are let in to the scales, painted so that nobody can say they did not see it
        E.doorway(52, 2, N_, wide=2, high=4)
        bp.phase = PH_FURNISH
        for x in range(48, 57):
            self.put(x, 5, 1, KID["awning"], K.meta(N_, K.DYE_ID["yellow_stripe"]))
        for s in (10, 22, 34):
            bp.phase = PH_OPEN
            for x in (s - 1, s, s + 1):
                for y in range(1, 5):
                    self.put(x, y, 2, 0)
            bp.phase = PH_FURNISH
            for x in (s - 2, s + 2):
                self.put(x, 1, 1, KID["bollard"], 0)
            self.kit(s, 6, 1, "alarm_lamp", N_, v=0)
        # its name, in light: over the whole width of it
        name = "RECLAMATION"
        for i, ch in enumerate(name):
            x = CX + len(name) * 3 // 2 - 1 - i * 3
            for q in (0,):
                self.put(x, top + 4, 2, KID["letter"], K.meta(N_, K.LETTERS.index(ch)))
                for y in (top + 2, top + 3):
                    self.put(x, y, 2, b("steel_frame"))
        for i, ch in enumerate("INTAKE"):
            self.put(25 - i, 8, 1, KID["letter"], K.meta(N_, K.LETTERS.index(ch)))
        for i, ch in enumerate("GOODS"):
            self.put(80 - i, 8, 1, KID["letter"], K.meta(N_, K.LETTERS.index(ch)))
        for i, ch in enumerate("GALLERY"):
            self.put(55 - i, 8, 1, KID["letter"], K.meta(N_, K.LETTERS.index(ch)))
        for x in (6, 16, 28, 40, 46, 58, 66, 74, 86, 94):
            self.kit(x, 7, 1, "alarm_lamp", N_, v=0)
        for x in range(4, w - 2, 12):
            if not self.at(x, 1, 0):
                self.put(x, 1, 0, KID["street_light"], K.meta(0, 0))

    # ------------------------------------------------------------------ two floors over the works, and what they rest on
    def floors(self):
        bp, L = self.bp, self.L
        bp.phase = PH_FLOOR
        for h in (MID, TOP):
            for (x, z) in self.fl[h]:
                if (x, z) in self.podc or z == 13:
                    continue
                front = z < 13
                on = h == MID and (48 <= x <= 52 and (26 <= z <= 36 or 50 <= z <= 60) or 57 <= x <= 67 and 41 <= z <= 45) or (GR.RING[0] <= x <= GR.RING[2] and GR.RING[1] <= z <= GR.RING[3])
                v = (self.tile if h == MID else self.plate) if front else self.grate if on or (x, z) in self.under.get(h, ()) or (x * 5 + z * 3) % 23 == 0 else self.plate
                self.put(x, h, z, v)
        for (x, z) in self.fl.get(5, ()):
            if 7 <= x <= 26 and 68 <= z <= 72:
                self.put(x, 5, z, self.grate)
        # under every edge of a floor that ends in the open, a girder
        for h in (MID, TOP):
            for (x, z) in self.fl[h]:
                if z > 13 and (x, z) not in self.podc and any((x + dx, z + dz) in self.void and (x + dx, z + dz) not in self.fl[h] for dx, dz in NEIGH) and (x, h - 2, z) not in self.low and (x, h - 2, z) not in self.solid and not self.at(x, h - 1, z):
                    self.put(x, h - 1, z, self.beam)
        # columns: riveted, with a foot and a head
        bp.phase = PH_WALL
        for x, h, z, top in L.columns:
            for y in range(h + 1, top):
                self.put(x, y, z, self.beam if y not in (h + 1, h + 5) else b("iron_block"))
            for dx, dz in NEIGH:
                c = (x + dx, top - 2, z + dz)
                if c not in self.low and c not in self.solid and not self.at(x + dx, top - 1, z + dz):
                    self.put(x + dx, top - 1, z + dz, self.beam)
        # stairs, each flight two wide, on plates
        step = B.STAIRS["concrete"]
        face = {(0, -1): N_, (1, 0): E_, (0, 1): S_, (-1, 0): W_}
        for x, z, dx, dz, h0, n, wide in L.flights:
            f = face[(dx, dz)]
            for i in range(n):
                for k in range(wide):
                    a, c, h = x + dx * i + (k if dz else 0), z + dz * i + (k if dx else 0), h0 + i
                    self.put(a, h + 1, c, step, f)
                    if i:
                        self.put(a, h, c, self.beam if k else self.plate)
                    for q in range(2, 5):
                        if self.at(a, h + q, c):
                            self.put(a, h + q, c, 0)
                    self.steps.add((a, h, c))
                    self.keep |= {(a, h + q, c) for q in range(0, 4)}
            for i in (-1, -2, n, n + 1):
                for k in range(wide):
                    a, c, h = x + dx * i + (k if dz else 0), z + dz * i + (k if dx else 0), h0 if i < 0 else h0 + n
                    self.keep |= {(a, h + q, c) for q in (0, 1)}
        for p in L.posts:
            self.keep |= {(p[1], p[2], p[3]), (p[1], p[2] + 1, p[3])}
        self.keep |= {(x + a, h, z + c) for x, h, z in L.sill for a in (-1, 0, 1) for c in (-1, 0, 1)}

    # ------------------------------------------------------------------ what is solid
    def solids(self):
        bp, L = self.bp, self.L
        bp.phase = PH_FURNISH
        self.taken = taken = set()
        for sid in L.order:
            for (x, h, z) in L.hull(sid):
                taken.add((x, h, z))
                v = self.at(x, h + 1, z)
                if v == 0 or v in (self.plate, self.grate):
                    self.put(x, h + 1, z, B.PLANT_HULL)
        for sid, s in L.st.items():
            if s["k"] in ("crucible", "well"):
                for (x, h, z) in L.bath(sid):
                    self.put(x, h + 1, z, B.PLANT_BATH)
            elif s["k"] == "scale":                                                            # (the mouths behind them: shut to anything that walks)
                x0 = int(s["x"]) - 2
                for x in range(x0, x0 + 4):
                    for h in range(4):
                        self.put(x, h + 1, 13, B.PLANT_HULL)
        for e in L.ed.values():                                                                # (what goes straight up in a casing)
            if e["k"] not in ("pan", "lift"):
                continue
            s = 0.0
            while s <= e["len"]:
                (x, h, z), d = LY.along(e["pts"], s)
                c = (int(math.floor(x)), int(math.floor(h)), int(math.floor(z)))
                if abs(d[1]) > 0.8 and c not in taken:
                    taken.add(c)
                    if self.at(c[0], c[1] + 1, c[2]) == 0:
                        self.put(c[0], c[1] + 1, c[2], B.PLANT_HULL)
                s += 0.4
        for (x, h, z), top in L.belts().items():
            if (x, h, z) in taken or z in (13, 73):
                continue
            y = h + 1
            floor = self.at(x, y - 1, z)
            if self.at(x, y, z):
                continue
            on = floor and B.SOLID[floor] and not (floor in B.PLANT_BLOCKS)
            self.put(x, y, z, (B.PLANT_SILL if top < 0.4 else B.PLANT_BELT) if on else B.PLANT_SLAT[max(0, min(3, int(math.ceil(top * 4 - 0.02)) - 1))])
            taken.add((x, h, z))
        for x, h, z, f in L.stops:
            if not self.at(x, h + 1, z):
                self.put(x, h + 1, z, B.PLANT_STOP, f)

    # ------------------------------------------------------------------ the room in the middle
    def pod(self):
        bp, E = self.bp, self.E
        x0, z0, x1, z1 = GR.POD
        y = MID
        bp.phase = PH_FLOOR
        for (x, z) in self.podc:
            mid = abs(x - CX) <= 3 and abs(z - CZ) <= 3
            self.put(x, y, z, self.glass if mid and (abs(x - CX) != 3 or abs(z - CZ) != 3) and x % 3 and z % 3 else self.beam if mid else self.dark if (x + z) % 2 else self.plate)
            edge = x in (x0, x1) or z in (z0, z1)
            if edge:
                self.put(x, y - 1, z, self.beam)
        bp.phase = PH_WALL
        for (x, z) in self.podc:
            f = W_ if x == x0 else E_ if x == x1 else N_ if z == z0 else S_ if z == z1 else None
            corner = x in (x0, x1) and z in (z0, z1)
            for q in range(y + 1, y + 7):
                if f is None:
                    if q == y + 6:
                        self.put(x, q, z, self.plate if (x + z) % 3 else self.dark)
                    continue
                a = z - z0 if f in (W_, E_) else x - x0
                v = self.beam if corner or q in (y + 6,) else self.glass if q > y + 1 and a % 4 else self.beam if a % 4 == 0 else self.wall if f != W_ else self.glass
                self.put(x, q, z, v)
        # doors, on to three bridges
        bp.phase = PH_OPEN
        for (x, z) in ((50, z0), (50, z1), (x1, 43)):
            for dx in ((0,) if x == x1 else (-1, 0, 1)):
                for dz in ((-1, 0, 1) if x == x1 else (0,)):
                    for q in (1, 2, 3):
                        self.put(x + dx, y + q, z + dz, 0)
        # what it hangs by, and what is on top of it
        bp.phase = PH_ROOF
        for x in (x0, x1):
            for z in (z0 + 2, z1 - 2):
                for q in range(y + 7, ROOF):
                    self.put(x, q, z, b("iron_bars") if q % 5 else self.beam)
        for (x, z) in disc(CX, CZ, 3.4):
            for q in (y + 7, y + 8):
                self.put(x, q, z, self.beam if (x + z) % 3 == 0 else self.plate)
        for q in range(y + 9, y + 13):
            self.put(CX, q, CZ, self.beam)
        self.put(CX, y + 13, CZ, KID["aerial"], K.meta(0, 0))
        for x, z, f in ((x0 + 1, z0 + 1, N_), (x1 - 1, z0 + 1, N_), (x0 + 1, z1 - 1, S_), (x1 - 1, z1 - 1, S_)):
            self.put(x, y + 7, z, KID["vent_unit"], K.meta(f, 0))
        # inside: a desk for the whole house (its own cells are the plan's), and what is on the walls
        bp.phase = PH_FURNISH
        va = K.variant(E.cult, 1)
        for z in (39, 40, 46, 47):
            self.kit(x1 - 1, y + 2, z, "gauges", W_, v=0)
        for x in (46, 47):
            self.kit(x, y + 2, z0 + 1, "tally_board", S_, v=0)
            self.kit(x, y + 2, z1 - 1, "gauges", N_, v=0)
        for x in (52, 53, 54):
            self.put(x, y + 1, z1 - 1, KID["desk"], K.meta(N_, va))
            self.put(x, y + 2, z1 - 1, KID["viewer"], K.meta(N_, va))
        self.put(53, y + 1, z1 - 2, KID["office_chair"], K.meta(S_, va))
        self.put(50, y + 1, 43, KID["office_chair"], K.meta(W_, va))
        self.put(x0 + 1, y + 1, z1 - 1, KID["filing_cabinet"], K.meta(N_, va))
        self.kit(53, y + 3, z0 + 1, "wall_clock", S_, v=va)
        self.kit(55, y + 4, 41, "alarm_lamp", W_, v=0)
        self.sign(48, y + 4, z1 - 1, N_, "Everything that goes in at the top comes out at the bottom.")
        for x, z in ((47, 40), (53, 40), (47, 46), (53, 46)):
            self.put(x, y + 5, z, KID["ceiling_light"], K.meta(0, va))
        bp.room("control", x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 1, "work", floor=1)

    # ------------------------------------------------------------------ the public side
    def public(self):
        bp, E = self.bp, self.E
        va = K.variant(E.cult, 1)
        bp.phase = PH_WALL
        fin = b("plaster_white") if "plaster_white" in B.BY_NAME else self.trim
        for x in (45, 59):                                                                          # between the lobby and the two halls: arches
            for z in range(3, 13):
                for y in range(1, 12):
                    self.put(x, y, z, 0 if 5 <= z <= 9 and y <= 5 else fin if y > 1 else self.base)
        bp.phase = PH_OPEN
        # into the works: the mouths behind the scales; what goes through on belts; long windows between; the staff's door
        for s in (10, 22, 34):
            for x in range(s - 2, s + 2):
                for y in range(1, 5):
                    if self.at(x, y, 13) != B.PLANT_HULL:
                        self.put(x, y, 13, 0)
        for x0, x1 in ((2, 7), (13, 19), (25, 31), (37, 43)):
            for x in range(x0, x1 + 1):
                for y in (3, 4, 5, 6):
                    self.put(x, y, 13, self.glass)
        for x in (22, 23):
            for y in (10, 11):
                self.put(x, y, 13, 0)
        for x in (69, 70):
            for y in (1, 2):
                self.put(x, y, 13, 0)
        E._door(52, 1, 13, N_)
        bp.anchors[-1]["staff"] = 1
        E._door(90, 1, 13, N_)
        bp.anchors[-1]["staff"] = 1
        bp.phase = PH_FURNISH
        ct = KID["counter"]
        for x0 in (14, 26):
            for x in range(x0, x0 + 5):
                self.put(x, 1, 9, ct, K.meta(N_, va))
            self.put(x0 + 1, 2, 9, KID["till"], K.meta(N_, va))
            self.put(x0 + 3, 2, 9, KID["scales"], K.meta(N_, 0))
            bp.anchor("counter", x0 + 2, 1, 9, face=N_, stand=(x0 + 2, 1, 10), customer=(x0 + 2, 1, 8), block=ct, bar=False)
        bp.room("android_intake", 2, 3, 44, 12, 1, "public")
        if "recycler_press" in list(E.spec.get("stations") or []):
            self.put(40, 1, 11, B.STATIONS["recycler_press"], N_)
            bp.tile(40, 1, 11, {"type": "station", "station": "recycler_press"})
            bp.anchor("station", 40, 1, 11, face=N_, stand=(40, 1, 10), station="recycler_press")
        for x in (3, 4, 5, 15, 16, 17, 27, 28, 29, 39, 40, 41):
            self.put(x, 1, 3, KID["bench"], K.meta(S_, va))
            bp.anchor("seat", x, 1, 3, face=S_, stand=(x, 1, 4))
        for s in (10, 22, 34):
            for x, z in ((s - 4, 7), (s - 4, 5), (s + 3, 5), (s + 3, 7)):
                if not self.at(x, 1, z):
                    self.put(x, 1, z, KID["rope_post"], K.meta(0, va))
        self.stuff([(2, 6, "limb_bin", E_), (2, 8, "limb_heap", E_), (43, 5, "body_stand", W_), (43, 8, "limb_heap", W_), (20, 11, "limb_bin", N_), (32, 11, "limb_heap", N_)])      # (no racks: nobody's head is kept here)
        self.kit(16, 7, 12, "tally_board", N_, v=0)
        self.kit(28, 7, 12, "tally_board", N_, v=0)
        self.sign(20, 3, 12, N_, "Bought by weight. Empty their pockets or we will.") if not self.at(20, 3, 12) else None
        self.sign(31, 7, 12, N_, "Do not wave to them.")
        # the lobby: chairs, numbers, a plant somebody waters
        for z in (4, 5, 6):
            for x, f in ((46, E_), (58, W_)):
                self.put(x, 1, z, KID["bench"], K.meta(f, va))
                bp.anchor("seat", x, 1, z, face=f, stand=(x + (1 if f == E_ else -1), 1, z))
        for x, z in ((46, 3), (58, 3)):
            self.put(x, 1, z, KID["tall_plant"], K.meta(0, va))
        self.sign(50, 4, 12, N_, "PUBLIC GALLERY: up the stairs. Children half price. Please do not tap on the glass.")
        self.sign(54, 3, 12, N_, "STAFF ONLY. You will not like it.")
        bp.room("waiting", 46, 3, 58, 12, 1, "public")
        # the shop
        for x in range(68, 78):
            self.put(x, 1, 10, ct, K.meta(N_, va))
        self.put(69, 2, 10, KID["till"], K.meta(N_, va))
        self.put(76, 2, 10, KID["scales"], K.meta(N_, 0))
        self.put(74, 2, 10, KID["eye_tray"], K.meta(N_, 0))
        bp.anchor("counter", 71, 1, 10, face=N_, stand=(71, 1, 11), customer=(71, 1, 9), block=ct)
        bp.anchor("counter", 75, 1, 10, face=N_, stand=(75, 1, 11), customer=(75, 1, 9), block=ct)
        bp.room("android_store", 60, 3, 98, 12, 1, "public")
        self.stuff([(62, 3, "android_pod", S_), (65, 3, "android_pod", S_), (68, 3, "android_pod", S_), (84, 3, "android_pod", S_), (87, 3, "android_pod", S_), (60, 7, "limb_bin", E_), (60, 9, "limb_bin", E_), (64, 11, "limb_heap", N_), (66, 11, "limb_bin", N_),
                    (80, 11, "limb_bin", N_), (82, 11, "limb_bin", N_), (84, 11, "limb_heap", N_), (64, 7, "body_stand", N_), (66, 7, "body_stand", N_), (82, 7, "body_stand", N_), (84, 7, "body_stand", N_), (98, 4, "limb_bin", W_), (98, 6, "limb_heap", W_),
                    (72, 5, "limb_bin", N_), (74, 5, "limb_bin", N_), (90, 6, "limb_bin", N_), (92, 6, "limb_bin", N_)])
        for x, v in ((70, 0), (76, 2), (94, 1)):
            self.put(x, 1, 6, KID["hand_crate"], K.meta(N_, v))
        for x in (62, 79, 86, 94):
            self.kit(x, 3, 12, "limb_rail", N_, v=0)
        self.kit(72, 4, 12, "tally_board", N_, v=0)
        self.kit(75, 4, 12, "tally_board", N_, v=0)
        self.sign(92, 3, 12, N_, "As found. No questions. No returns. No crying on the merchandise.")
        # what is made here, one of each set out to be looked at.  (They work, all of them.  Nobody has said so.)
        for x, z, k in ((92, 9, "gait_engine"), (95, 9, "throat_organ"), (88, 9, "quorum"), (84, 9, "grasp_rail"), (85, 9, "grasp_rail"), (86, 9, "grasp_rail")):
            if not self.at(x, 1, z):
                self.put(x, 1, z, KID[k], K.meta(N_, 0))
        for i, x in enumerate((83, 89, 97)):
            self.kit(x, 2, 12, "relief", N_, v=(1, 5, 9)[i])
        if all(not self.at(97, q, 10) for q in range(1, 12)):
            for q in range(2, 12):
                self.put(97, q, 10, KID["sinew_hoist"], K.meta(0, 0))
            self.sign(98, 2, 11, W_, "SINEW HOIST. Demonstration length. Let go BEFORE the ceiling.")
        lamp = KID["ceiling_light"]
        for x in (6, 14, 24, 30, 40, 50, 55, 64, 72, 80, 88, 95):
            for z in (5, 10):
                if not self.at(x, 11, z) and (x, z) in self.fl[MID]:
                    self.put(x, 11, z, lamp, K.meta(0, va))

    # ------------------------------------------------------------------ whoever would like to watch
    def gallery(self):
        bp, E = self.bp, self.E
        va = K.variant(E.cult, 2)
        y = MID + 1
        bp.phase = PH_OPEN
        for x in range(2, self.w - 2):                                                               # the long glass
            for q in range(y + 1, y + 6):
                if x % 6:
                    self.put(x, q, 13, self.glass)
            if x % 6 and (x, 14) in self.fl[TOP]:
                for q in range(TOP + 2, TOP + 6):
                    self.put(x, q, 13, self.glass)
        E._door(52, y, 13, N_)
        bp.anchors[-1]["staff"] = 1
        E._door(52, TOP + 1, 13, N_)
        bp.anchors[-1]["staff"] = 1
        bp.phase = PH_FURNISH
        for x in range(5, self.w - 4, 5):
            if (x, 10) not in self.fl[MID] or (x, 9) not in self.fl[MID] or self.at(x, y, 10) or 45 <= x <= 60:
                continue
            self.put(x, y, 9, KID["bench"], K.meta(S_, va))
            bp.anchor("seat", x, y, 9, face=S_, stand=(x, y, 10))
            self.keep.add((x, MID, 10))
        for x in (14, 33, 68, 87):
            if not self.at(x, y, 12):
                self.put(x, y, 12, KID["telescope"], K.meta(S_, va))
        for x in (24, 43, 77):
            self.put(x, y, 4, KID["vendor"], K.meta(S_, 0))
        for x in (9, 29, 39, 63, 73, 83, 93):
            self.put(x, y, 4, KID["glass_case"], K.meta(S_, K.GOODS.index("jewels")))                      # (souvenirs)
        for x in (19, 58, 96):
            self.put(x, y, 5, KID["tall_plant"], K.meta(0, va))
        self.put(35, y, 6, KID["shop_bar"], K.meta(S_, va))
        self.put(36, y, 6, KID["shop_bar"], K.meta(S_, va))
        self.sign(37, y + 1, 3, S_, "Hot chocolate. Commemorative thimbles. One free look through the telescope.")
        self.sign(50, y + 1, 3, S_, "They can see you too. This is considered part of the experience.")
        for x in range(8, self.w - 4, 9):
            if (x, 6) in self.fl[TOP]:
                self.put(x, TOP - 1, 6, KID["ceiling_light"], K.meta(0, va))
        bp.room("gallery", 2, 3, 98, 12, y, "public")
        bp.anchor("gather", 30, y, 11)
        bp.anchor("gather", 70, y, 11)

    def offices(self):
        """Over that: where they are counted; and where those who work there stand at night to be full again."""
        bp, E = self.bp, self.E
        va = K.variant(E.cult, 1)
        y = TOP + 1
        bp.phase = PH_WALL
        for x in (32, 62):
            for z in range(3, 13):
                for q in range(y, ROOF - 2):
                    self.put(x, q, z, 0 if z in (8, 9) and q < y + 3 else self.trim)
        bp.phase = PH_FURNISH
        for x in range(4, 31, 3):
            for z in (4, 9):
                self.put(x, y, z, b("charge_dock"), S_ if z == 4 else N_)
                bp.tile(x, y, z, {"type": "amount", "k": "charge_dock", "occ": None, "f": S_ if z == 4 else N_, "on": True})
                bp.anchor("amount", x, y, z, face=S_ if z == 4 else N_, mk="charge_dock")
        for x in range(35, 60, 4):
            if 48 <= x <= 56:
                continue
            for z in (5, 9):
                self.put(x, y, z, KID["desk"], K.meta(S_, va))
                self.put(x + 1, y, z, KID["desk"], K.meta(S_, va))
                self.put(x, y, z - 1, KID["office_chair"], K.meta(S_, va))
                self.put(x + 1, y + 1, z, KID["typewriter"] if z == 5 else KID["viewer"], K.meta(N_, va))
        for x in range(64, 97, 3):
            self.put(x, y, 11, KID["filing_cabinet"], K.meta(N_, va))
        for x in (66, 72, 78, 84, 90):
            self.kit(x, y + 1, 3, ("mouth_wall", "face_wall", "limb_rail")[(x // 6) % 3], S_, v=0)
        self.put(80, y, 7, KID["desk"], K.meta(N_, va))
        self.put(80, y, 8, KID["office_chair"], K.meta(N_, va))
        self.put(95, y, 5, KID["safe"], K.meta(W_, va))
        for x in range(6, self.w - 4, 8):
            if (x, 7) in self.fl[TOP]:
                self.put(x, ROOF - 3, 7, KID["ceiling_light"], K.meta(0, va))
        bp.room("office", 33, 3, 61, 12, y, "work", floor=2)
        bp.room("records", 63, 3, 98, 12, y, "work", floor=2)
        # a flight of its own from the gallery (whoever counts them does not come through the works)
        bp.phase = PH_WALL

    # ------------------------------------------------------------------ so that nobody falls who is not meant to
    def rails(self):
        bp = self.bp
        bp.phase = PH_FURNISH
        kit = KID["iron_rail"]
        for h in (G, 5, MID, TOP):
            fl = self.fl.get(h, ())
            for (x, z) in fl:
                if h == 5 and not (7 <= x <= 26 and 68 <= z <= 72) or (x, z) in self.podc or not (1 < x < self.w - 2) or not 2 < z < 73:
                    continue
                if (x, h, z) in self.taken or (x, h, z) in self.keep or self.at(x, h + 1, z):
                    continue
                out = []
                for f, (dx, dz) in enumerate(NEIGH):
                    n = (x + dx, z + dz)
                    if n in fl or h == 5 and n[1] > 72 or not (1 < n[0] < self.w - 2 and 2 < n[1] < 73) or n[1] == 13 or n in self.podc:
                        continue
                    if self.at(n[0], h + 1, n[1]) or (n[0], h, n[1]) in self.taken or (n[0], h, n[1]) in self.keep or (n[0], h - 1, n[1]) in self.steps or (n[0], h - 1, n[1]) in self.taken and (n[0], h, n[1]) in self.taken:
                        continue
                    out.append(f)
                if out:
                    self.put(x, h + 1, z, kit, K.meta((out[0] + 2) & 3, self.iron))

    # ------------------------------------------------------------------ and for whoever is in a hurry
    ROPES = ((41, 26, 0, -1), (60, 60, 0, 1))                                                        # (where in the shaft, and which way the floors are from there)

    def ropes(self):
        """Two lengths of what is made here, from the roof to the fire, down either side of the shaft: whoever takes hold is pulled (Sinew Hoist: sim/made.py).  At every
        floor there is a gap in the rail, and a light in the floor before it."""
        self.bp.phase = PH_FURNISH
        for x, z, dx, dz in self.ROPES:
            top = next((q for q in range(TOP + 8, ROOF + 8) if self.at(x + dx, q, z + dz) and B.OPAQUE[self.at(x + dx, q, z + dz)]), None)
            if top is None or any(self.at(x, q, z) not in (0, B.PLANT_LIGHT) for q in range(F + 1, top)):
                continue
            self.put(x, top, z, self.beam)
            for q in range(F + 2, top):
                self.put(x, q, z, KID["sinew_hoist"], K.meta(0, 0))
            for h in (F, G, MID, TOP):
                c = (x + dx, h, z + dz)
                if self.at(c[0], h + 1, c[2]) == KID["iron_rail"]:
                    self.put(c[0], h + 1, c[2], 0)
                self.put(*c, b("neon_amber"))
                self.keep.add(c)

    # ------------------------------------------------------------------ light: brown, and not enough of it
    def lights(self):
        for h, hi in ((F, -1), (G, 11), (MID, 23), (TOP, 35)):
            for x in (*range(5, self.w - 3, 8), self.w - 4):
                for z in (*range(17, 68, 7), 71):
                    if h == F and (x, z) not in self.pit or (x, z) in self.podc and h == MID:
                        continue
                    for q in (h + 4, h + 9):
                        if q < hi and self.at(x, q + 1, z) == 0 and (x, q, z) not in self.solid:
                            self.put(x, q + 1, z, B.PLANT_LIGHT)
        for sid, s in self.L.st.items():                                                             # and before every machine that somebody is worked on at
            if s["k"] in ("rosette", "unmaker", "assessor", "bleeder", "turnout", "facelift", "peeler", "quorum", "voicer", "calender", "spreader", "chandelier", "truing", "crank", "grip", "row", "facering", "tailor", "choir", "stringer", "maypole", "recruit", "kiln", "compactor"):
                dx, dz = LY.turn((0.6, -s["d"] / 2.0 - 1.0), s["f"])
                x, z, q = int(math.floor(s["x"] + dx)), int(math.floor(s["z"] + dz)), int(s["h"]) + 3
                if self.at(x, q + 1, z) == 0 and (x, q, z) not in self.solid:
                    self.put(x, q + 1, z, B.PLANT_LIGHT)
        # the front is another matter: it is where the public comes.  Lamps on chains, low enough to read the back of a form by
        va, chain = K.variant(self.E.cult, 2), b("chain")
        for floor, step, zs in ((G, 6, (4, 8, 11)), (MID, 7, (5, 10)), (TOP, 7, (6, 10))):
            for i, x in enumerate(range(4, self.w - 2, step)):
                z = zs[i % len(zs)]
                if (x, z) not in self.fl.get(floor, ()):
                    continue
                y = floor + 6
                top = next((q for q in range(y, y + 9) if self.at(x, q, z)), None)
                if top is None or top - y < 1 or not B.OPAQUE[self.at(x, top, z)]:
                    continue
                self.put(x, y, z, KID["pendant"], K.meta(0, va))
                for q in range(y + 1, top):
                    self.put(x, q, z, chain)
        for floor in (G, MID, TOP):
            for x in range(8, self.w - 4, 9):
                for z, f in ((12, N_), (3, S_)):
                    if (x, z) in self.fl.get(floor, ()) and self.solid_wall(x, floor + 4, z + (1 if f == N_ else -1)) and not any(self.at(x, floor + q, z) for q in (3, 4, 5)):
                        self.kit(x, floor + 4, z, "sconce", f, v=va)

    # ------------------------------------------------------------------ what stands about
    def about(self):
        bp = self.bp
        rr = self.rr
        bp.phase = PH_FURNISH

        def free(x, h, z, r=0):
            return all((x + a, z + c) in self.fl.get(h, ()) and not self.at(x + a, h + 1, z + c) and (x + a, h, z + c) not in self.taken and (x + a, h, z + c) not in self.keep and (x + a, h, z + c) not in self.low for a in range(-r, r + 1) for c in range(-r, r + 1))
        # what is written up, where nobody reads it (first: nothing tall is put before it)
        for x, y, z, f, t in ((52, 3, 14, S_, "NO TALKING TO THE STOCK"), (30, 14, 14, S_, "Days since anybody cared: 0"), (60, 14, 14, S_, "They only sound like people."), (30, 26, 14, S_, "MIND YOUR HEAD. Mind theirs."),
                              (70, 26, 14, S_, "If it says your name, it is a coincidence."), (90, 3, 14, S_, "Wash your hands. Wash the other hands.")):
            if self.at(x, y, z) == 0:
                self.sign(x, y, z, f, t)
        # tanks and heaps against the walls, a crate with hands in it, a drain
        for h in (F, G, MID, TOP):
            for (x, z) in sorted(self.fl.get(h, ())):
                if z < 14 or z > 72 or not (1 < x < self.w - 2):
                    continue
                wall = [f for f, (dx, dz) in enumerate(NEIGH) if self.solid_wall(x + dx, h + 1, z + dz) and self.solid_wall(x + dx, h + 2, z + dz)]
                if not wall or not free(x, h, z):
                    continue
                r = rr.random()
                if r < 0.10 and free(x, h, z):
                    k = rr.choice(("pressure_tank", "pipework", "part_heap", "hand_crate", "crate", "part_heap", "cable_run", "vat", "locker", "pressure_tank"))
                    f = (wall[0] + 2) & 3
                    # (never where it would shut a way: what is beside it must still be open on the far side)
                    dx, dz = NEIGH[f]
                    if free(x + dx, h, z + dz) and GR.aside(lambda u, v: (u, h, v) in self.L.reach and not self.at(u, h + 1, v), x, z):
                        if K.BY_KIND[k]["tall"] and self.at(x, h + 2, z):
                            k = "part_heap"                                                              # (there is a belt over it)
                        self.put(x, h + 1, z, KID[k], K.meta(f, 0))
        for (x, z) in ((20, 34), (16, 47), (20, 55), (25, 34), (80, 57), (88, 47), (72, 48), (86, 21), (75, 20), (40, 68), (45, 71), (34, 70)):
            if free(x, G, z) and GR.aside(lambda u, v: (u, G, v) in self.L.reach and not self.at(u, 1, v), x, z):
                self.put(x, 1, z, KID[rr.choice(("part_heap", "hand_crate", "ore_tub", "fire_barrel"))], K.meta(rr.randrange(4), 0))
        # hooks with nothing on them, or with what was left; under every ceiling
        for h, top in ((G, MID), (MID, TOP), (TOP, ROOF)):
            for i in range(26):
                x, z = rr.randrange(4, self.w - 4), rr.randrange(16, 71)
                n = rr.randint(1, 5)
                if (x, z) in self.void or not self.at(x, top, z) or self.at(x, top, z) == self.glass:
                    continue
                if any((x, q, z) in self.low or (x, q, z) in self.solid or self.at(x, q + 1, z) not in (0, B.PLANT_LIGHT) for q in range(top - 2 - n, top - 1)):
                    continue
                for q in range(n):
                    self.put(x, top - 1 - q, z, KID["chain_hook"], K.meta(i % 4, LOAD[("none", "android_arm", "cable", "engine_part", "android_leg", "shell")[i % 6]] if q == n - 1 else 0))

    # ------------------------------------------------------------------ what the city sees over its roofs
    def crown(self):
        bp, w = self.bp, self.w
        bp.phase = PH_ROOF
        skin, band = (b("rusted_iron"), b("metal_plate")) if self.E.cult != "iron" else (b("bricks_brown"), b("rusted_iron"))
        r0 = ROOF - 1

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
        for i, x in enumerate((7, 15, 23, 31)):                                                       # four domes in a row over the counters
            tank(x, 7, 3.4, r0, 9 + (i % 2) * 3)
        # the tower: a pot on legs with a platform round it, a frame on top, and one pipe that has gone round it and comes down again
        cx, cz = 80, 8
        tank(cx, cz, 4.4, r0, 17, dome=False)
        for k, r in enumerate((4.4, 3.8, 3.2, 2.6, 2.2)):
            for c in disc(cx, cz, r) - disc(cx, cz, r - 1):
                self.put(c[0], r0 + 18 + k, c[1], skin)
        ring = disc(cx, cz, 7.0)
        for c in ring - disc(cx, cz, 4.4):
            if c[1] >= 1:
                self.put(c[0], r0 + 16, c[1], self.grate)
        for c in ring:
            if c[1] >= 1 and any((c[0] + dx, c[1] + dz) not in ring for dx, dz in NEIGH):
                f = next(q for q, (dx, dz) in enumerate(NEIGH) if (c[0] + dx, c[1] + dz) not in ring)
                self.kit(c[0], r0 + 17, c[1], "iron_rail", (f + 2) & 3, "cast_iron")
        for sx in (-3, 3):
            for sz in (-3, 3):
                for y in range(r0 + 20, r0 + 32):
                    self.put(cx + sx, y, cz + sz, self.beam)
        for y in (r0 + 24, r0 + 28, r0 + 32):
            for q in range(-3, 4):
                for s in (-3, 3):
                    self.put(cx + q, y, cz + s, self.beam)
                    self.put(cx + s, y, cz + q, self.beam)
        self.put(cx, r0 + 32, cz, b("brazier"))
        for q in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.put(cx + q[0], r0 + 32, cz + q[1], b("brazier"))
        pipe = b("copper_block") if self.E.cult == "iron" else b("oxidized_copper")
        P = [(cx + 6, r0, cz + 3), (cx + 6, r0 + 12, cz + 3), (cx + 6, r0 + 20, cz), (cx + 1, r0 + 25, cz - 5), (cx - 5, r0 + 21, cz - 3), (cx - 6, r0 + 13, cz + 3), (cx - 10, r0 + 6, cz + 3), (cx - 14, r0, cz + 3)]
        for p, q in zip(P, P[1:]):
            n = int(max(abs(q[i] - p[i]) for i in range(3))) * 2
            for k in range(n + 1):
                c = [int(round(p[i] + (q[i] - p[i]) * k / n)) for i in range(3)]
                for a, e in ((0, 0), (1, 0), (0, 1)):
                    if c[2] >= 1:
                        self.put(c[0] + a, c[1] + e, c[2], pipe)
        # the bridge from the domes up to it
        for x in range(34, cx - 6):
            y = r0 + 9 + int((x - 34) * 0.16)
            for z in (6, 8):
                self.put(x, y, z, self.beam)
                self.put(x, y + 2, z, b("iron_bars") if x % 3 else self.beam)
                if x % 3 == 0:
                    self.put(x, y + 1, z, b("iron_bars"))
            self.put(x, y, 7, self.grate)
        for q in (42, 52, 62):
            for y in range(r0, r0 + 9 + int((q - 34) * 0.16)):
                self.put(q, y, 7, self.beam if y % 4 else b("iron_block"))

    # ------------------------------------------------------------------ and what is behind it
    def yard(self):
        bp, w, d = self.bp, self.w, self.d
        bp.phase = PH_WALL
        skin, band = (b("rusted_iron"), b("metal_plate")) if self.E.cult != "iron" else (b("bricks_brown"), b("rusted_iron"))
        tin = b("roof_tin") if "roof_tin" in B.BY_NAME else self.plate
        # the shed the wagons are loaded in: a roof on posts, open to the lane
        for x in (70, 82):
            for z in (75, 81, 87):
                for y in range(1, 9):
                    self.put(x, y, z, self.beam)
        bp.phase = PH_ROOF
        for x in range(69, 84):
            for z in range(74, 88):
                self.put(x, 9 + (x - 69) // 5, z, tin if (x - 69) % 5 else self.glass if z % 4 else self.beam)
        for z in (75, 81, 87):
            for x in range(70, 83):
                self.put(x, 9 + (x - 69) // 5 - 1, z, self.beam)
        bp.phase = PH_FURNISH
        for x in range(73, 81):
            self.put(x, 1, 87, KID["rail_track"], K.meta(E_, 0)) if "rail_track" in KID and x not in (70, 82) else None
        # two gasometers, a row of stacks with fire on two of them, and heaps
        bp.phase = PH_WALL
        for cx, r, h in ((12, 5.4, 15), (27, 5.4, 12)):
            for y in range(1, h + 1):
                for c in disc(cx, 81, r) - disc(cx, 81, r - 1):
                    if c[1] >= 74:
                        self.put(c[0], y, c[1], band if y % 5 == 0 else skin)
            for k in range(0, 3):
                for c in disc(cx, 81, r - k * 1.5):
                    if c[1] >= 74:
                        self.put(c[0], h + 1 + k, c[1], skin if k else band)
            for a in range(6):
                x, z = int(round(cx + math.sin(a * math.pi / 3) * (r + 1))), int(round(81 + math.cos(a * math.pi / 3) * (r + 1)))
                if 0 <= x < w and 74 <= z < d:
                    for y in range(1, h + 6):
                        self.put(x, y, z, self.beam)
        for i, (x, z, h) in enumerate(((40, 80, 62), (50, 82, 54), (60, 79, 58), (92, 80, 66))):
            for y in range(1, h):
                r = 2.6 if y < 14 else 2.0 if y < h - 10 else 1.5
                for c in disc(x, z, r) - disc(x, z, r - 1):
                    if 0 <= c[0] < w and 74 <= c[1] < d:
                        self.put(c[0], y, c[1], self.base if y % 9 else band)
            self.put(x, h - 1, z, b("smokestack"))
            self.put(x, h - 2, z, b("smokestack"))
            if i % 2:
                for q in NEIGH:
                    self.put(x + q[0], h, z + q[1], b("brazier"))
        # pipes from the gasometers up the back of the house
        pipe = b("copper_block") if self.E.cult == "iron" else b("oxidized_copper")
        for x, y0 in ((12, 17), (27, 14)):
            for z in range(74, 82):
                self.put(x, y0, z, pipe)
            for y in range(y0, ROOF + 4):
                self.put(x, y, 74, pipe)
        bp.phase = PH_FURNISH
        for x, z, k in ((66, 77, "part_heap"), (67, 78, "part_heap"), (66, 80, "hand_crate"), (85, 76, "crate"), (86, 76, "crate"), (86, 78, "part_heap"), (35, 77, "ore_tub"), (46, 76, "part_heap"), (47, 77, "part_heap"), (33, 85, "part_heap")):
            if not self.at(x, 1, z):
                self.put(x, 1, z, KID[k], K.meta(0, 0))
        got = []                                                                                    # a lamp wherever there is a corner somebody could be in, by night
        for x in range(2, w - 1):
            for z in range(75, d - 1):
                if all(math.hypot(x - a, z - c) > 9.5 for a, c in got) and all(not self.at(x + a, q, z + c) for a in (-1, 0, 1) for c in (-1, 0, 1) for q in range(1, 7)):
                    self.put(x, 1, z, KID["street_light"], K.meta(0, 0))
                    got.append((x, z))
        for x in (72, 80):                                                                          # (and under the roof of the shed)
            y = next((q for q in range(6, 14) if self.at(x, q, 81)), None)
            if y and all(not self.at(x, q, 81) for q in range(1, y)):
                self.put(x, y - 1, 81, KID["ceiling_light"], K.meta(0, 0))


assert E_ and W_ and TOP
