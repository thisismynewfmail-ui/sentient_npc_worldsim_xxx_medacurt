"""The plan of the great works of a metropolis: the Descent.  Pure geometry, as layout.py's is, and read by the same three.

A works that works by falling.  Whoever is taken in at the front is hung on a hook, hoisted to the top of the house by a chain (the
Ascender), and taken apart on the way down, floor by floor, round a shaft that is open from the roof to the fire:

    T  +24   what they have on, what runs in them, their shells and their faces: three lines side by side, and what is made of shells and faces
             the Helix: a rail that goes one and three quarter times round the shaft, past the windows of the control room, down to
    M  +12   the Window: two arms hold them up to the glass, and it is said what they are for.  Six at a time on the Rosettes; what is made of heads,
             of hands and of what pulled them
    G    0   the street, the counters, the scrap; bodies rolled flat; legs set to work; everything that is made leaves by the back
    F  -12   the Well, under the control room, into which six are let down together; four pots more, each with its ladle, its wheel and its hoist

Nothing is kept.  There is not a shelf in it: what comes in at the front at noon has left at the back by a quarter past.

    x 0..100, z 0..88, the street door at z = 0;  works z 14..72, the yard behind;  the shaft x 33..67, z 26..60, with a gallery three wide round it
"""
import math

from . import layout as LY
from .layout import Layout, SIZE, HULL, PORTS, EDGE, HR, _posts

W, D = 101, 89
GRAND = (W, D)
F, G_, M_, T_, ROOF = -12, 0, 12, 24, 36                # the floors: what one stands on is at this height
CX, CZ = 50.5, 43.5                                     # the middle of the shaft
VOID = (33, 26, 67, 60)                                 # what is open from the fire to the roof (cells, both ends in)
RING = (30, 23, 70, 63)                                 # ... and the gallery round it on every floor
POD = (44, 37, 56, 49)                                  # the control room, hung in the middle of it
R1 = 15.5                                               # how far from the middle the Helix goes round

EDGE["pan"] = (0.75, 0.9)                               # pans on a chain: what lies in them goes straight up (or down) through the floors

# kind: (wide, deep, high), what of it is solid, and its mouths.  In its own frame, as ever: in at the front (-z)
SIZE.update({
    "wheel": (7, 7, 6), "facelift": (6, 4, 6), "facering": (9, 9, 5), "tailor": (7, 5, 5), "rosette": (11, 11, 8), "voicer": (4, 4, 5), "choir": (6, 4, 6), "quorum": (5, 5, 7),
    "grip": (5, 4, 5), "row": (4, 9, 4), "stringer": (4, 5, 5), "maypole": (5, 5, 7), "truing": (7, 5, 5), "crank": (7, 6, 5), "spreader": (5, 6, 6), "calender": (7, 9, 7), "kiln": (4, 9, 5),
    "skip": (3, 9, 11), "well": (13, 13, 7), "chandelier": (9, 9, 6), "magpie": (7, 27, 3), "recruit": (7, 6, 6), "boiler": (5, 5, 7), "lungs": (7, 5, 7), "dynamo": (5, 4, 4), "tank": (4, 4, 9),
    "packer": (4, 4, 4), "dock": (9, 13, 7), "assize": (9, 9, 12), "console": (7, 3, 3), "bay": (6, 5, 3),
})
HULL.update({
    "wheel": [(3, 0, 3, 3, 1, 3)],
    "facelift": [(0, 0, 0, 0, 5, 3), (5, 0, 0, 5, 5, 3)],
    "facering": [(3, 0, 3, 5, 2, 5)],
    "tailor": [(0, 0, 1, 1, 2, 4), (5, 0, 1, 6, 2, 4), (2, 0, 2, 4, 0, 3)],
    "rosette": [(4, 0, 4, 6, 1, 6), (0, 0, 0, 1, 2, 1), (9, 0, 0, 10, 2, 1), (0, 0, 9, 1, 2, 10), (9, 0, 9, 10, 2, 10)],
    "voicer": [(0, 0, 0, 0, 3, 3), (3, 0, 1, 3, 3, 3)],
    "choir": [(0, 0, 1, 5, 4, 3)],
    "quorum": [(0, 0, 0, 0, 2, 4), (4, 0, 0, 4, 2, 4), (1, 0, 3, 3, 5, 3)],
    "grip": [(0, 0, 0, 0, 2, 3), (4, 0, 0, 4, 2, 0), (4, 0, 3, 4, 2, 3)],
    "row": [(0, 0, 0, 0, 1, 8), (3, 0, 0, 3, 1, 8), (1, 0, 0, 2, 0, 8)],
    "stringer": [(0, 0, 0, 0, 3, 4), (3, 0, 0, 3, 3, 4)],
    "maypole": [(0, 0, 0, 4, 0, 4), (2, 1, 2, 2, 5, 2)],
    "truing": [(1, 0, 1, 5, 1, 3), (0, 0, 4, 6, 3, 4)],
    "crank": [(0, 0, 1, 0, 2, 4), (6, 0, 1, 6, 2, 4), (1, 0, 4, 5, 0, 5)],
    "spreader": [(0, 0, 2, 0, 2, 5), (4, 0, 2, 4, 2, 5)],
    "calender": [(0, 0, 0, 0, 5, 8), (6, 0, 0, 6, 5, 8), (1, 4, 2, 5, 5, 6)],
    "kiln": [(0, 0, 0, 0, 3, 8), (3, 0, 0, 3, 3, 8), (0, 3, 1, 3, 3, 7)],
    "skip": [(0, 0, 0, 0, 0, 2), (2, 0, 0, 2, 0, 2), (0, 0, 7, 0, 8, 7), (2, 0, 7, 2, 8, 7)],
    "well": "well",
    "chandelier": [],
    "magpie": [],
    "recruit": [(0, 0, 4, 6, 3, 5), (0, 0, 0, 0, 3, 0), (6, 0, 0, 6, 3, 0)],
    "boiler": [(0, 0, 1, 4, 6, 4), (0, 0, 0, 0, 1, 0), (4, 0, 0, 4, 1, 0)],
    "lungs": [(0, 0, 1, 6, 4, 4)],
    "dynamo": [(0, 0, 0, 4, 2, 3)],
    "tank": [(0, 0, 0, 3, 8, 3)],
    "packer": [(0, 0, 0, 0, 2, 3), (3, 0, 0, 3, 2, 3)],
    "dock": _posts(9, 13, 6) + [(2, 0, 3, 6, 0, 11)],
    "assize": [],
    "bay": [(0, 0, 0, 0, 1, 4), (5, 0, 0, 5, 1, 0), (5, 0, 4, 5, 1, 4), (1, 0, 0, 4, 1, 0), (1, 0, 4, 4, 1, 4)],
    "console": [(0, 0, 1, 6, 0, 2), (0, 0, 0, 0, 0, 0), (6, 0, 0, 6, 0, 0), (0, 1, 1, 6, 1, 1)],      # (its glasses too: that is what one looks at, and takes hold of)
})
PORTS.update({
    "wheel": {"r0": (0, HR, -3.0), "a": (-3.0, HR, 0), "b": (0, HR, 3.0), "c": (3.0, HR, 0)},
    "facelift": {"r4": (0, HR, 0), "r5": (0, HR, 0), "fc": (3.3, 1.2, 0.6)},
    "facering": {"fc": (0, 1.2, -4.3), "m": (4.4, 1.0, 0)},
    "tailor": {"sh": (0, 1.0, -2.4), "m": (0, 1.0, 2.5)},
    "rosette": {"ru": (0, HR, -5.4), "arm": (5.6, 1.2, -2.2), "leg": (5.6, 1.2, 2.4), "mt": (0, 3.4, 5.6), "head": (-5.6, 1.2, 2.4), "trunk": (-5.6, 1.0, -2.2)},
    "voicer": {"h": (0, 0.9, 0), "m1": (0, 0.9, 0), "vx": (1.9, 3.9, 1.0)},
    "choir": {"vx": (-2.4, 5.2, 0.6), "m": (0, 1.0, -1.6)},
    "quorum": {"h": (0, 0.9, -1.5), "sk": (2.7, 1.0, -1.2), "m": (0, 1.0, 2.6)},
    "grip": {"a": (0, 1.1, -1.8), "good": (0, 1.1, 2.0), "bad": (2.6, 1.0, 0)},
    "row": {"a": (0, 1.1, -4.4), "m": (0, 1.0, 4.6)},
    "stringer": {"a": (0, 1.1, -2.3), "cord": (0, 3.9, 2.0), "bone": (0, 1.0, 2.5)},
    "maypole": {"cord": (0, 4.6, -2.0), "m": (2.6, 1.0, 0)},
    "truing": {"l": (-3.4, 1.1, -1.4), "good": (3.4, 1.1, -1.4), "bad": (0, 1.0, -2.6)},
    "crank": {"l": (0, 1.1, -2.9), "m": (0, 1.0, 3.1)},
    "spreader": {"hook": (0, 5.0, -1.6), "bed": (0, 1.1, 3.0)},
    "calender": {"bed": (0, 1.1, -4.4), "pl": (0, 1.1, 4.5)},
    "kiln": {"pl": (0, 1.1, -4.4), "m": (0, 1.0, 4.6)},
    "skip": {"k1": (0, 1.0, -4.2), "k3": (0, 9.4, 4.3)},
    "well": {"feed": (0, 7.0, -5.0)},
    "chandelier": {"hook": (-3.4, 2.4, 0)},
    "magpie": {}, "recruit": {"part": (0, 3.0, 2.9)},
    "boiler": {"rg": (0, 5.2, -2.3)}, "lungs": {}, "dynamo": {}, "tank": {"cool": (0, 8.6, 0)},
    "packer": {"m": (0, 1.0, -1.9), "o": (0, 1.0, 2.0)},
    "dock": {"o": (0, 1.0, -6.4)},
    "assize": {"hook": (4.0, 5.0, -1.4), "ru": (1.6, 3.7, -4.4), "care": (3.4, 5.6, -4.4), "x": (-1.6, 5.6, -4.4), "rc": (-3.6, 3.7, -3.4), "rl": (-4.4, 5.2, 0.4)},
    "console": {}, "bay": {"f": (2.6, 0.9, 0)},
})


def ring(a, r=R1):
    """A point of the circle round the middle of the shaft: a quarter-turns on from the south, going east (0 south, 1 east, 2 north, 3 west)."""
    t = a * math.pi / 2
    return CX + r * math.sin(t), CZ + r * math.cos(t)


def spiral(a0, a1, h0, h1, r0=R1, r1=None, n=12):
    """Points down it, n to a quarter."""
    r1 = r0 if r1 is None else r1
    k = max(2, int(round(abs(a1 - a0) * n)))
    out = []
    for i in range(k + 1):
        t = i / float(k)
        x, z = ring(a0 + (a1 - a0) * t, r0 + (r1 - r0) * t)
        out.append((round(x, 3), round(h0 + (h1 - h0) * t, 3), round(z, 3)))
    return out


class Grand(Layout):
    """Its floors have holes in them, and more than one thing goes through each."""

    def __init__(self):
        super().__init__("grand", W, D)
        self.void = VOID
        self.floors = []                                # [(x0, z0, x1, z1, h)]: slabs, both ends in; what goes through them cuts its own holes (holes)
        self.flights = []                               # [(x, z, dx, dz, h0, n, wide)]: stairs, one step a block
        self.cams, self.spots, self.public = [], {}, []
        self.drops = []                                 # [(station, [cells of its hatch])]
        self._cells = {}

    def rail(self, eid, a, role, way, b=None, port=None, **kw):
        return self.link(eid, "rail", a, role, way, b, port, **kw)

    def belt(self, eid, a, role, way, b=None, port=None, **kw):
        return self.link(eid, "belt", a, role, way, b, port, **kw)

    def way(self, eid, k, pts, **kw):
        self.e(eid, k, pts, kw.pop("a", None), kw.pop("b", None), **kw)

    # ---- its floors
    def levels(self):
        return sorted({q[4] for q in self.floors})

    def solid(self):
        """Every cell that nobody walks through for the sake of a machine: their hulls, the mouths behind the scales, what goes straight up in a casing
        (arch4/reclaim2.py solids lays them)."""
        out = set()
        for sid, s in self.st.items():
            out |= self.hull(sid)
            if s["k"] == "scale":
                x0 = int(s["x"]) - 2
                out |= {(x, h, 13) for x in range(x0, x0 + 4) for h in range(4)}
        for e in self.ed.values():
            if e["k"] in ("pan", "lift"):
                s = 0.0
                while s <= e["len"]:
                    (x, h, z), d = LY.along(e["pts"], s)
                    if abs(d[1]) > 0.8:
                        out.add((int(math.floor(x)), int(math.floor(h)), int(math.floor(z))))
                    s += 0.4
        return out

    def holes(self, h):
        """The cells of the floor at h that something goes through: whatever hangs, lies, falls or climbs there, and what stands on the floor
        below and is taller than it is."""
        out = set()
        y0, y1 = h - 1.0, h + 0.0
        for e in self.ed.values():
            r = 0.95 if e["k"] == "rail" else 0.72
            s = 0.0
            while s <= e["len"] + 1e-6:
                (x, q, z), _ = LY.along(e["pts"], s)
                lo, hi = (q - 2.75, q + 0.35) if e["k"] == "rail" else (q - 0.35, q + (1.0 if e["k"] in ("belt", "pan", "chute") else 0.45))
                if e["k"] == "belt" and q >= y1 - 0.02:                       # (it runs over the floor, not through it)
                    lo = q
                if lo < y1 - 1e-6 and hi > y0:
                    out |= {(int(math.floor(x + a)), int(math.floor(z + b))) for a in (-r, 0, r) for b in (-r, 0, r)}
                s += 0.2
        for sid, s in self.st.items():
            if s["h"] < h - 1 < s["h"] + s["hi"]:
                out |= {(x, z) for (x, q, z) in self.hull(sid) if q == h - 1}
        for x, z, dx, dz, h0, n, wide in self.flights:
            for i in range(n):
                if h0 + i < h and h0 + i + 4 > h - 1:
                    out |= {(x + dx * i + (k if dz else 0), z + dz * i + (k if dx else 0)) for k in range(wide)}
        for sid, cells in self.drops:
            if self.st[sid]["h"] == h:
                out |= set(cells)
        if h == G_:                                                               # (where there is only earth under the street nothing needs a hole to go into it)
            under = {(x, z) for x0, z0, x1, z1, q in self.floors if q == F for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
            out &= under
        return out

    def dip(self, eid, x, z, floor, half=1.1):
        """Let a belt down to the floor for as far as two people need to step across it."""
        e = self.ed[eid]
        s = self.near(eid, (x, self.at(eid, self.near(eid, (x, floor + 1.0, z)))[0][1], z))
        lens, acc = [0.0], 0.0
        for p, q in zip(e["pts"], e["pts"][1:]):
            acc += math.dist(p, q)
            lens.append(acc)
        P = lambda t: LY.along(e["pts"], t)[0]                                      # noqa: E731
        a, b = P(s - half), P(s + half)
        mid = [P(s - half - 0.9), (a[0], floor + 0.25, a[2]), (b[0], floor + 0.25, b[2]), P(s + half + 0.9)]
        e["pts"] = [p for p, t in zip(e["pts"], lens) if t < s - half - 0.95] + mid + [p for p, t in zip(e["pts"], lens) if t > s + half + 0.95]

    def floor_cells(self, h):
        """What of the floor at h is there."""
        got = self._cells.get(h)
        if got is None:
            got = {(x, z) for x0, z0, x1, z1, q in self.floors if q == h for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)} - self.holes(h)
            self._cells[h] = got
        return got


def around(x0, z0, x1, z1, a0, b0, a1, b1, h):
    """A slab with a hole in the middle of it, as four."""
    return [(x0, z0, x1, b0 - 1, h), (x0, b1 + 1, x1, z1, h), (x0, b0, a0 - 1, b1, h), (a1 + 1, b0, x1, b1, h)]


def make():
    L = Grand()
    for part in (_shell, _power, _intake, _strip, _shaft, _unmaking, _scrap, _heads, _hands, _faces, _legs, _relief, _fire, _under, _out, _finish):
        part(L)
    return L


def _shell(L):
    """The floors, and what goes up between them on foot."""
    L.floors += around(1, 2, 99, 87, *VOID, G_)
    for h in (M_, T_):
        L.floors += around(2, 14, 98, 72, *VOID, h)
        L.floors.append((2, 3, 98, 12, h))                                                    # (over the halls at the front)
    L.floors += [(POD[0], POD[1], POD[2], POD[3], M_), (48, 50, 52, 60, M_), (48, 26, 52, 36, M_), (57, 41, 67, 45, M_)]      # the control room, and three bridges to it
    L.floors += [(30, 23, 70, 63, F), (8, 25, 29, 61, F), (71, 25, 92, 61, F)]
    # two towers of stairs, one on either side of the shaft: each flight two wide, twelve steps
    L.flights += [(28, 56, 0, -1, F, 12, 2), (26, 45, 0, 1, G_, 12, 2), (28, 56, 0, -1, M_, 12, 2),
                  (71, 31, 0, 1, F, 12, 2), (73, 42, 0, -1, G_, 12, 2), (71, 31, 0, 1, M_, 12, 2)]
    L.flights += [(31, 71, -1, 0, G_, 5, 1)]                                                       # (up to where the boxes stand)
    # ... and one at the front, for whoever would like to watch
    L.flights += [(57, 11, -1, 0, G_, 12, 2)]


def _intake(L):
    """Weighed in public at three plates, hooked behind the wall, and up."""
    for i, x in enumerate((10, 22, 34)):
        n = "ABC"[i]
        L.s("scale" + n, "scale", x, 11)
        L.s("rigger" + n, "rigger", x, 18)
        L.belt("in" + n, "scale" + n, "in", [(x, 0.25, 14.5)], "rigger" + n, "in", hide=1)
    for n, x, sx in (("A", 10, 4.5), ("B", 22, 27.5), ("C", 34, 40.5)):
        L.s("strap" + n, "strapper", sx, 18.5)
        L.belt("hin" + n, "scale" + n, "in2", [(x, 0.25, 14.5), (sx, 0.9, 14.5)], "strap" + n, "in2")
        # (heads that come by themselves: in a pan, straight up, to join the others)
        L.link("hu" + n, "pan", "strap" + n, "b1", [(sx, 0.9, 20.4), (sx, M_ + 0.9, 20.4), (sx, M_ + 0.9, 16.5)], join="H")
    # the line behind the wall, and the chain it goes up by; at the top half of them go to one side of the house, and half to the other
    t = T_ + HR
    L.rail("asc", "riggerA", "r1", [(10, HR, 20.4), (11.2, HR, 21.5), (47.5, HR, 21.5), (50.5, HR, 21.5), (50.5, t, 21.5)], split=["ascW", "ascE"], v=1.0)
    L.rail("upB", "riggerB", "r1", [(22, HR, 20.4), (23.2, HR, 21.5)], join="asc")
    L.rail("upC", "riggerC", "r1", [(34, HR, 20.4), (35.2, HR, 21.5)], join="asc")
    L.way("ascW", "rail", [(50.5, t, 21.5), (47.5, t, 21.5), (17.4, t, 21.5), (15.5, t, 22.4), (15.5, t, 23.5)], b="wheelW", port="r0", v=1.0)
    L.way("ascE", "rail", [(50.5, t, 21.5), (53.5, t, 21.5), (83.6, t, 21.5), (85.5, t, 22.4), (85.5, t, 23.5)], b="wheelE", port="r0", v=1.0)


LINES = (("A", 6, 0, "peel"), ("B", 15, 0, "face"), ("C", 24, 0, "face"), ("D", 78, -2, "peel"), ("E", 93, -2, "peel"))


def _strip(L):
    """The top of the house: whoever arrives is sent round to one of five lines.  White ones and faces to the middle, workmen to the wall, the
    worn-out to the other side of the shaft; everybody on any of them can see the next."""
    t = T_ + HR
    L.s("wheelW", "wheel", 15.5, 26.5, h=T_)
    L.s("wheelE", "wheel", 85.5, 26.5, h=T_)
    for n, x, dz, last in LINES:
        L.s("turn" + n, "turnout", x, 34 + dz, h=T_)
        L.s("bleed" + n, "bleeder", x, 39.5 + dz, h=T_)
        L.s("assess" + n, "assessor", x, 44.5 + dz, h=T_)
        L.s(last + n, "peeler" if last == "peel" else "facelift", x, 50 + dz, h=T_)
        L.rail("t2" + n, "turn" + n, "r2", [], "bleed" + n, "r2")
        L.rail("t3" + n, "bleed" + n, "r3", [], "assess" + n, "r3")
        L.rail("t4" + n, "assess" + n, "r4", [], last + n, "r4")
    # those with nobody in them, out of the yard at the back: through a flap in the south wall under the roof, and the whole length of the house over the heads of the rest
    L.way("y0", "rail", [(10.5, T_ + 9.4, 74.4), (10.5, T_ + 9.4, 24.6), (11.6, T_ + 8.6, 20.6), (13.6, T_ + 7.2, 18.6), (17.0, T_ + 5.4, 18.4), (20.4, t, 20.4), (20.6, t, 21.5)], join="ascW", v=1.15, out=1)
    L.rail("la", "wheelW", "a", [(8.2, t, 26.5), (6.6, t, 27.2), (6, t, 28.8)], "turnA", "r1")
    L.rail("lb", "wheelW", "b", [(15, t, 31.2)], "turnB", "r1")
    L.rail("lc", "wheelW", "c", [(21.8, t, 26.5), (23.4, t, 27.2), (24, t, 28.8)], "turnC", "r1")
    L.rail("ld", "wheelE", "a", [(80.2, t, 26.5), (78.6, t, 27.2), (78, t, 28.6)], "turnD", "r1")
    L.rail("le", "wheelE", "c", [(90.8, t, 26.5), (92.4, t, 27.2), (93, t, 28.6)], "turnE", "r1")
    # all together again, a little higher, and to the edge of the shaft: those with nobody in them go straight down
    c = t + 1.0
    L.rail("c1", "peelA", "r5", [(6, t, 51.6), (6, c, 55.2), (6, c, 56.8), (7.2, c, 58), (28.6, c, 58), (31, c, 58)], by={"unit": "hx", "part": "bd"})
    L.rail("c2", "faceB", "r5", [(15, t, 51.6), (15, c, 55.2), (15, c, 56.8), (16.2, c, 58)], join="c1")
    L.rail("c3", "faceC", "r5", [(24, t, 51.6), (24, c, 55.2), (24, c, 56.8), (25.2, c, 58)], join="c1")
    L.rail("c5", "peelE", "r5", [(93, t, 49.4), (93, c, 51.2), (91.8, c, 52.4), (69.0, c, 52.4), (66.6, c - 0.8, 51.4), (64.9, c - 1.75, 49.2)], join="hx")
    L.rail("c4", "peelD", "r5", [(78, t, 49.4), (78, c, 51.4), (76.8, c, 52.4)], join="c5")
    # what is shaken out of their pockets: what will sell to the shop, what will not to the boilers
    L.link("GD", "tube", "turnA", "t2", [(9.4, 30.4, 32.0), (11.8, 30.0, 32.0), (13.4, 31.8, 32.0), (28.6, 31.8, 32.0), (28.6, 31.8, 12.6), (64.4, 31.8, 12.6), (64.4, 7.0, 12.4)], b="store", port="lost")
    for n, x in (("B", 15), ("C", 24)):
        L.link("gd" + n, "tube", "turn" + n, "t2", [(x + 3.2, 31.8, 32.0)], join="GD")
    L.link("ge", "tube", "turnE", "t2", [(96.4, 31.8, 30.6), (96.4, 31.8, 13.6), (95.0, 31.8, 12.6), (66.4, 31.8, 12.6), (64.4, 31.4, 12.6)], join="GD")
    L.link("gdD", "tube", "turnD", "t2", [(81.4, 31.8, 30.6), (81.4, 31.8, 12.6)], join="ge")
    L.link("RG", "tube", "turnC", "t1", [(20.4, 31.2, 33.0), (20.4, 31.2, 30.4), (13.0, 30.6, 30.4), (11.6, 29.8, 30.4), (9.4, 29.8, 30.4), (8.0, 31.2, 30.4), (2.5, 31.2, 30.6), (2.5, -4.0, 30.6), (9.0, -4.0, 31.0), (18.0, -4.4, 38.0), (21.6, -5.4, 39.5), (24.5, -6.0, 39.5)], split=["rgA", "rgB"])
    for n, x in (("A", 6), ("B", 15)):
        L.link("rg" + n.lower(), "tube", "turn" + n, "t1", [(x - 3.4, 31.2, 33.0), (x - 3.4, 31.2, 30.6)], join="RG")
    # (round the front of them: they look at the pots, and whoever stands there looks at them)
    L.way("rgA", "tube", [(24.5, -6.0, 39.5), (27.0, -6.0, 39.5), (27.8, -6.1, 38.6), (27.7, -6.4, 37.3), L.port("boilerA", "rg")], b="boilerA", port="rg")
    L.way("rgB", "tube", [(24.5, -6.0, 39.5), (27.0, -6.0, 39.5), (27.8, -6.1, 40.4), (27.7, -6.4, 41.7), L.port("boilerB", "rg")], b="boilerB", port="rg")
    for i, x in enumerate((34, 42, 59, 67)):
        L.s("blue" + "ABCD"[i], "tank", x, 70, h=T_)


def _shaft(L):
    """The Helix, the Window, the Chandelier, and the Well under it; and in the middle the room from which all of it is run."""
    L.s("assize", "assize", 39.5, 43.5, f=3, h=M_)
    L.s("console", "console", 47.5, 43.5, f=3, h=M_)
    L.s("mains", "mains", 53, 38.5, h=M_)
    L.s("chandelier", "chandelier", CX, CZ, h=5)
    L.s("well", "well", CX, CZ, h=F)
    c = T_ + HR + 1.0
    L.way("hx", "rail", [(31, c, 58), (37.5, c - 0.2, 56.9)] + spiral(-0.3, 6.6, c - 0.4, 17.3, n=12) + [(38.1, 17.0, 37.0), L.port("assize", "hook")], b="assize", port="hook", v=0.95)
    # what is said at the Window: to the Rosettes; to the Frame, with care; to the box; round once more, lower, and into the Well; or flat
    L.rail("w0", "assize", "ru", [(29.5, 15.7, 41.9), (27.0, 15.7, 41.9)], split=["ru1", "ru2"])
    L.rail("rc", "assize", "rc", [(36.0, 15.7, 50.0), (36.0, 9.5, 50.0), (39.5, 9.4, 52.4)] + spiral(-0.4, 3.0, 9.3, 8.5, r0=10.5, n=9) + [(40.6, 8.4, 45.6), (43.6, 8.3, 45.2)], "chandelier", "hook", v=0.9)


def _unmaking(L):
    """Where they are taken down to their pieces, six at a time and one at a time; every piece leaves by a way of its own."""
    m = M_ + HR
    L.s("rosette1", "rosette", 11.5, 31.5, f=1, h=M_)
    L.s("rosette2", "rosette", 11.5, 51.5, f=1, h=M_)
    L.s("frame1", "unmaker", 25.5, 25.5, f=2, h=M_)
    L.s("frame2", "unmaker", 25.5, 62.5, f=2, h=M_, limbs=1)
    L.s("gut1", "gutter", 19, 25.5, f=1, h=M_)
    L.s("gut2", "gutter", 13.5, 42, f=2, h=M_)
    L.s("gut3", "gutter", 13.5, 21, f=2, h=M_)
    L.s("gut4", "gutter", 18, 62.5, f=1, h=M_)
    # to them: from the Window, and - those with nobody in them - straight down from the top of the house
    L.way("ru1", "rail", [(27.0, m, 41.9), (23.0, m, 38.8), (20.6, m, 33.4), (18.8, m, 31.6), L.port("rosette1", "ru")], b="rosette1", port="ru")
    L.way("ru2", "rail", [(27.0, m, 41.9), (23.0, m, 44.6), (20.6, m, 49.6), (18.8, m, 51.4), L.port("rosette2", "ru")], b="rosette2", port="ru")
    L.rail("care", "assize", "care", [(33.8, 17.6, 37.5), (32.0, 17.2, 28.6), (30.2, 16.2, 26.0), (28.8, m, 25.5)], "frame1", "ru")
    L.way("bd", "rail", [(31, T_ + HR + 1.0, 58), (31.4, T_ + HR + 1.0, 60.0), (31.4, 17.6, 60.0)], split=["bd1", "bd2"], v=1.1)
    L.way("bd1", "rail", [(31.4, 17.6, 60.0), (30.2, m, 62.0), (28.8, m, 62.5), L.port("frame2", "ru")], b="frame2", port="ru")
    L.way("bd2", "rail", [(31.4, 17.6, 60.0), (30.0, 17.6, 58.2), (22.0, 17.4, 57.8), (20.0, 16.2, 54.0), (19.2, m, 52.6)], join="ru2")
    # two belts that hang under the floor: arms on the upper one, legs on the lower
    a, l = 9.4, 8.0
    L.link("A", "belt", "rosette1", "arm", [(14.2, 13.0, 37.9), (15.6, 11.7, 38.0), (17.4, 9.9, 37.8), (18.8, a + 0.1, 37.0), (23.6, a, 37.0), (24.5, a, 37.9), (24.5, a, 65.0), (25.5, a, 66.0), (72.0, a, 66.0), (73.6, a, 66.0), (79.4, M_ + 1.1, 66.0)], split=["hA", "A2"], v=1.1)
    L.link("arm2", "belt", "rosette2", "arm", [(14.2, 13.0, 57.9), (15.6, 11.7, 58.0), (17.4, 9.9, 57.8), (18.8, a + 0.1, 57.0), (24.5, a, 57.0)], join="A")
    L.link("B", "belt", "rosette1", "leg", [(9.4, 12.4, 38.2), (10.4, l + 1.6, 38.8), (12.4, l + 0.2, 38.8), (22.4, l, 38.8), (23.2, l, 39.6), (23.2, l, 66.0), (24.5, l, 67.4), (72.6, l, 67.4), (75.6, l, 65.4), (75.6, l, 46.0), (75.8, 1.4, 35.0), (76.4, 1.1, 31.4), (77.4, 1.1, 30.1)], b="truing", port="l", v=1.1)
    L.link("leg2", "belt", "rosette2", "leg", [(9.4, 12.4, 58.2), (10.4, l + 1.6, 58.8), (12.4, l + 0.2, 58.8), (23.2, l, 58.8)], join="B")
    L.link("fa2", "chute", "frame2", "u1", [(24.5, 12.4, 67.1), (24.5, a + 0.4, 67.2), (25.6, a, 66.0)], join="A")
    L.link("fl2", "chute", "frame2", "u2", [(27.5, 12.2, 67.3), (27.5, l + 0.4, 67.8), (28.6, l, 67.4)], join="B")
    # ... and what the Frame does with care goes to the shop, along the wall over the heads of whoever is waiting
    L.link("G", "belt", "frame1", "u1", [(24.5, 12.4, 30.1), (24.5, a + 0.6, 30.8), (23.4, a, 30.4), (22.6, a, 29.2), (22.6, a, 15.0), (22.6, a, 13.4), (23.6, a, 12.4), (60.0, a, 12.4), (61.0, 7.4, 12.4)], b="store", port="bins", v=1.0)
    L.link("fl1", "chute", "frame1", "u2", [(27.5, 12.2, 30.3), (27.5, a + 1.2, 30.8), (26.4, a + 0.6, 28.6), (22.6, a, 28.0)], join="G")
    for n, g in (("1", "1"), ("2", "4")):
        L.link("ft" + n, "belt", "frame" + n, "u4", [], "gut" + g, "u4")
    # heads go to the front, and by before the glass
    k = M_ + 0.9
    L.link("H", "belt", "rosette2", "head", [(9.1, k, 44.6), (3.4, k, 44.0), (3.4, k, 17.4), (4.3, k, 16.5), (77.0, k, 16.5)], split=["hv1", "hv2"], v=1.0)
    L.link("head1", "belt", "rosette1", "head", [(9.1, k, 24.4), (9.1, k, 16.5)], join="H")
    L.link("fh1", "belt", "frame1", "u3", [(25.5, k, 21.4), (25.5, k, 16.5)], join="H")
    # what they were on: opened, wound out, and down
    L.link("tr1", "belt", "rosette1", "trunk", [(13.7, M_ + 1.0, 24.0), (13.5, M_ + 1.0, 23.4)], "gut3", "u4")
    L.link("tr2", "belt", "rosette2", "trunk", [(13.7, M_ + 1.0, 44.6)], "gut2", "u4")
    L.link("v1a", "chute", "gut1", "v1", [(15.9, 12.8, 25.0), (15.2, 11.6, 24.2), (12.6, 4.2, 24.2), (10.8, 1.4, 25.6), (10.4, 1.0, 27.2)], "bay", "f")
    L.link("v1c", "chute", "gut3", "v1", [(13.5, 12.9, 18.2), (14.2, 12.3, 17.9), (14.7, 9.8, 18.0), (14.8, 9.6, 19.4), (14.8, 9.3, 23.0), (14.6, 9.9, 24.2)], join="v1a")
    L.link("v1b", "chute", "gut2", "v1", [(13.9, 12.9, 39.4), (16.4, 12.8, 39.3), (17.7, 11.8, 40.2), (17.7, 1.8, 40.9), (16.6, 1.1, 39.4), (15.2, 1.0, 37.0), (15.0, 1.0, 31.0), (14.4, 1.0, 28.8), (13.2, 1.0, 28.0)], join="tb")
    L.link("v1d", "chute", "gut4", "v1", [(15.2, 12.9, 63.4), (15.1, 12.2, 64.6), (15.1, 11.0, 64.9), (15.1, 3.4, 64.9), (14.6, 2.2, 63.6)], "jaw", "m4")
    # what was wound out of them: blown to the shop
    L.link("MT", "tube", "gut4", "v2", [(16.0, 17.2, 66.4), (4.8, 17.2, 66.4), (3.8, 17.2, 65.4), (3.8, 17.2, 14.6), (4.8, 17.2, 12.6), (61.6, 17.2, 12.6), (62.6, 16.4, 12.6), (62.6, 7.0, 12.4)], b="store", port="metal")
    L.link("mt1", "tube", "rosette1", "mt", [(4.8, 16.4, 31.5), (3.8, 17.2, 31.0)], join="MT")
    L.link("mt2", "tube", "rosette2", "mt", [(4.8, 16.4, 51.5), (3.8, 17.2, 51.0)], join="MT")
    L.link("mg1", "tube", "gut1", "v2", [(18.4, 17.8, 24.4), (5.0, 17.8, 24.4), (3.8, 17.2, 23.6)], join="MT")
    L.link("mg2", "tube", "gut2", "v2", [(10.4, 17.4, 42.0), (5.0, 17.6, 42.0), (3.8, 17.2, 41.4)], join="MT")
    L.link("mg3", "tube", "gut3", "v2", [(10.4, 17.4, 21.0), (5.0, 17.6, 21.0), (3.8, 17.2, 20.4)], join="MT")


def _scrap(L):
    """The street floor on the west: nothing here was ever anybody's, by the time it comes."""
    L.s("bay", "bay", 7, 28.5)
    L.s("magpie", "magpie", 6.5, 38.5, h=8, feeds=["teethA", "teethB"])
    L.s("teethA", "shredder", 6.5, 38.5, f=2)
    L.s("teethB", "shredder", 6.5, 48.5, f=2)
    L.s("jaw", "jaw", 13.5, 62)
    L.s("tip", "tip", 18, 28.5)
    L.way("tb", "belt", [(20.2, 1.0, 28.0), (12.0, 1.0, 28.0), L.port("bay", "f")], b="bay", port="f", through=["tip"])
    L.link("tp", "chute", "tip", "tp", [(18.0, 1.0, 28.0)], join="tb")
    # the box, twice: a hook in the floor above, a hole, and under the hole the walls
    for n, x in (("A", 8), ("B", 20)):
        L.s("drop" + n, "drop", x, 69, h=M_, compactor="box" + n)
        L.s("box" + n, "compactor", x + 2.5, 70, f=2, h=5, drop="drop" + n)
        L.drops.append(("drop" + n, [(x + q, z) for q in (-1, 0, 1) for z in (68, 69)]))
    L.floors += [(7, 68, 26, 72, 5)]
    L.rail("x", "assize", "x", [(33.0, 18.4, 45.3), (30.0, 20.0, 45.9), (22.4, 20.4, 47.0), (20.8, 20.4, 49.0), (20.8, 20.4, 65.0), (20.8, 19.0, 67.2)], split=["xB", "xA"], v=1.0)
    L.way("xB", "rail", [(20.8, 19.0, 67.2), (20.2, 17.2, 68.6), L.port("dropB", "hook")], b="dropB", port="hook")
    L.way("xA", "rail", [(20.8, 19.0, 67.2), (18.6, 18.6, 68.4), (11.4, 17.2, 69.0), L.port("dropA", "hook")], b="dropA", port="hook")
    # cubes: out along the south wall, to the dock
    L.link("qA", "belt", "boxA", "q1", [(10.5, 5.6, 67.2), (11.4, 5.6, 66.3), (68.0, 5.6, 66.3), (71.0, 5.0, 68.4), (74.4, 1.2, 69.6), (75.6, 1.0, 70.0)], join="O")
    L.link("qB", "belt", "boxB", "q1", [(22.5, 5.6, 66.3)], join="qA")
    # flat, and small; and down to the fire
    L.link("f1", "belt", "jaw", "f1", [(13.5, 1.1, 58.4), (13.5, 1.1, 57.0), (10.4, 4.0, 53.0), (7.4, 7.4, 50.4)], "teethB", "top")
    L.link("k0A", "chute", "teethA", "k0", [(10.4, 0.8, 38.5), (10.8, -0.6, 38.4), (10.8, -8.0, 36.8)], "drumA", "k0")
    L.link("k0B", "chute", "teethB", "k0", [(10.4, 0.8, 48.5), (10.8, -0.6, 48.6), (10.8, -8.0, 50.6)], "drumB", "k0")


def _heads(L):
    """The upper floor on the east, the north half of it: what is had out of heads."""
    k, m = M_ + 0.9, M_ + 1.0
    L.s("voicerA", "voicer", 80, 22, h=M_)
    L.s("oculist", "oculist", 80.5, 28.5, h=M_)
    L.s("reader", "reader", 80.5, 34, h=M_)
    L.s("quorumA", "quorum", 80.5, 41.5, h=M_)
    L.s("choir", "choir", 87, 24, f=2, h=M_)
    L.s("voicerB", "voicer", 94, 22, h=M_)
    L.s("quorumB", "quorum", 93.5, 30.5, h=M_)
    L.s("packA", "packer", 94, 42, f=2, h=M_)
    L.way("hv1", "belt", [(77.0, k, 16.5), (79.0, k, 16.5), (80.0, k, 17.6), L.port("voicerA", "h")], b="voicerA", port="h")
    L.way("hv2", "belt", [(77.0, k, 16.5), (92.8, k, 16.5), (94.0, k, 17.6), L.port("voicerB", "h")], b="voicerB", port="h")
    L.belt("m1", "voicerA", "m1", [(80.5, k, 25.0)], "oculist", "m1")
    L.belt("m2", "oculist", "m2", [], "reader", "m2")
    L.belt("m3", "reader", "m3", [], "quorumA", "h")
    L.belt("m1b", "voicerB", "m1", [(93.5, k, 25.2)], "quorumB", "h")
    L.link("vx", "tube", "voicerA", "vx", [(83.0, M_ + 4.9, 23.0), (87.0, M_ + 6.6, 21.4)], "choir", "vx")
    L.link("vxb", "tube", "voicerB", "vx", [(97.0, M_ + 5.6, 22.0), (96.0, M_ + 6.8, 19.6), (90.0, M_ + 6.8, 20.6)], "choir", "vx")
    L.belt("PA", "choir", "m", [(87, m, 28.0), (87, m, 45.0), (88.0, m, 46.0), (93.0, m, 46.0), (94.0, m, 45.0)], "packA", "m")
    L.belt("pq", "quorumA", "m", [(80.5, m, 45.0), (81.4, m, 46.0), (88.0, m, 46.0)], join="PA")
    L.belt("pqb", "quorumB", "m", [(93.5, m, 34.0), (92.6, m, 34.8), (87.0, m, 34.8)], join="PA")
    L.link("sk", "chute", "quorumA", "sk", [(84.2, M_ + 0.8, 40.4), (84.8, 11.0, 40.6), (84.6, 9.0, 41.6)], "teethC", "top")
    L.link("skb", "belt", "quorumB", "sk", [(97.0, M_ + 0.8, 29.6), (97.0, 10.2, 31.6), (96.4, 9.6, 33.6), (94.6, 9.6, 40.4), (93.4, 9.4, 41.4), (88.4, 8.4, 42.2)], "teethC", "top")
    # crated, and down through the floors
    L.link("oa", "pan", "packA", "o", [(94.0, m, 39.2), (95.0, m, 38.4), (97.0, m, 38.4), (97.0, 1.2, 38.4), (97.0, 1.0, 39.6)], join="OE")


def _hands(L):
    """... and the south half: what is made of hands, and of what pulled them."""
    b, m = M_ + 1.1, M_ + 1.0
    L.s("grip", "grip", 80.5, 61, f=2, h=M_)
    L.s("row", "row", 80, 52.5, f=2, h=M_)
    L.s("stringA", "stringer", 88, 62.5, f=2, h=M_)
    L.s("stringB", "stringer", 94, 62.5, f=2, h=M_)
    L.s("poleA", "maypole", 87.5, 55.5, f=2, h=M_)
    L.s("poleB", "maypole", 94.5, 55.5, f=2, h=M_)
    L.way("hA", "belt", [(79.4, b, 66.0), (80.5, b, 65.4), (80.5, b, 64.0), L.port("grip", "a")], b="grip", port="a")
    L.way("A2", "belt", [(79.4, b, 66.0), (86.6, b, 66.6)], split=["sA", "sB"])
    L.way("sA", "belt", [(86.6, b, 66.6), (88.0, b, 66.0), L.port("stringA", "a")], b="stringA", port="a")
    L.way("sB", "belt", [(86.6, b, 66.6), (92.8, b, 66.6), (94.0, b, 65.8), L.port("stringB", "a")], b="stringB", port="a")
    L.belt("gr", "grip", "good", [(80.4, b, 58.0)], "row", "a")
    L.link("gb", "chute", "grip", "bad", [(77.0, 12.8, 61.2), (76.5, 10.8, 61.0), (76.5, 9.6, 60.0), (77.6, 9.3, 56.4), (79.2, 8.4, 49.6)], "teethD", "top")
    L.belt("pr", "row", "m", [(80.4, m, 46.8), (81.4, m, 46.0)], join="pq")
    L.link("cA", "tube", "stringA", "cord", [(88.0, M_ + 4.8, 58.8)], "poleA", "cord")
    L.link("cB", "tube", "stringB", "cord", [(94.0, M_ + 4.8, 58.8)], "poleB", "cord")
    L.belt("pA", "poleA", "m", [(84.0, m, 55.5), (83.6, m, 54.6), (83.6, m, 46.8), (84.4, m, 46.0)], join="pq")
    L.belt("pB", "poleB", "m", [(91.4, m, 55.5), (91.0, m, 54.6), (91.0, m, 46.0)], join="PA")
    L.link("bA", "chute", "stringA", "bone", [(88.0, 12.4, 59.2), (88.0, 9.9, 59.1)], join="BN")
    L.link("bB", "chute", "stringB", "bone", [(94.0, 12.4, 59.2), (94.0, 10.0, 59.1)], join="BN")
    L.way("BN", "belt", [(95.2, 9.7, 59.1), (90.6, 9.5, 59.1), (89.6, 9.5, 58.2), (89.6, 9.2, 47.0), (87.0, 8.4, 44.4)], b="teethC", port="top")


def _faces(L):
    """The top floor on the east: what they looked like."""
    k, y = T_ + 1.1, T_ + 1.0
    L.s("dryer", "facering", 80.5, 58.5, f=2, h=T_)
    L.s("tailorA", "tailor", 88.5, 60.5, f=2, h=T_)
    L.s("tailorB", "tailor", 95.5, 60.5, f=2, h=T_)
    L.s("packB", "packer", 95, 54, f=2, h=T_)
    L.link("FS", "belt", "peelA", "sh", [(10.6, k, 51.6), (10.6, k, 63.8), (11.8, k, 65.0), (72.0, k, 65.0), (79.0, k, 65.0)], by={"face": "fr", "shell": "S1"})
    for n, x in (("B", 18.4), ("C", 27.3)):
        L.link("fc" + n, "belt", "face" + n, "fc", [(x, k, 51.8), (x, k, 65.0)], join="FS")
    L.way("fr", "belt", [(79.0, k, 65.0), (80.5, k, 64.4), L.port("dryer", "fc")], b="dryer", port="fc")
    L.way("S1", "belt", [(79.0, k, 65.0), (86.8, k, 65.0)], split=["sh1", "sh2"])
    L.way("sh1", "belt", [(86.8, k, 65.0), (88.5, k, 64.4), L.port("tailorA", "sh")], b="tailorA", port="sh")
    L.way("sh2", "belt", [(86.8, k, 65.0), (94.2, k, 65.0), (95.5, k, 64.4), L.port("tailorB", "sh")], b="tailorB", port="sh")
    L.belt("PB", "tailorB", "m", [(95.0, y, 57.2)], "packB", "m")
    L.belt("pt", "tailorA", "m", [(88.5, y, 57.2), (89.4, y, 56.4), (95.0, y, 56.4)], join="PB")
    L.belt("pd", "dryer", "m", [(75.2, y, 58.5), (74.6, y, 57.6), (74.6, y, 53.6), (75.6, y, 52.8), (85.4, y, 52.8), (86.2, y, 53.6), (86.2, y, 55.6), (87.0, y, 56.4), (89.4, y, 56.4)], join="pt")
    L.link("ob", "pan", "packB", "o", [(95.4, y, 51.2), (97.4, y, 51.2), (97.4, 1.2, 51.2), (97.0, 1.0, 52.4)], join="OE")


def _legs(L):
    """The street floor on the east, the north of it: legs, that were made to walk."""
    b, m = 1.1, 1.0
    L.s("truing", "truing", 82.5, 31.5)
    L.s("crank", "crank", 93.5, 31)
    L.s("packC", "packer", 94, 38)
    L.belt("lg", "truing", "good", [(87.0, b, 30.1), (88.0, b, 29.0), (88.0, b, 26.8), (89.0, b, 25.8), (92.5, b, 25.8), (93.5, b, 26.8)], "crank", "l")
    L.link("lb", "belt", "truing", "bad", [(82.5, m, 27.4), (81.4, m, 26.6), (75.0, m, 26.6), (74.0, 0.8, 26.2), (73.4, -1.0, 25.9), (73.2, -8.6, 25.9)], join="k1C") if False else None
    L.belt("pc", "crank", "m", [(94.0, m, 35.0)], "packC", "m")
    L.belt("oc", "packC", "o", [(94.0, m, 41.0), (95.0, m, 42.0), (97.0, m, 42.0)], join="OE")


def _relief(L):
    """... and the south of it: whole ones, laid down, rolled, and fired."""
    L.s("spreader", "spreader", 76, 53.5, f=3)
    L.s("calender", "calender", 85.5, 53.5, f=3)
    L.s("kiln", "kiln", 94, 62.5)
    L.rail("rl", "assize", "rl", [(41.4, 17.2, 51.0), (44.0, 17.2, 52.0), (64.4, 17.2, 52.0), (66.0, 17.2, 53.5), (66.0, 5.0, 53.5)], "spreader", "hook")
    L.belt("bed", "spreader", "bed", [], "calender", "bed", v=0.6)
    L.belt("pl", "calender", "pl", [(92.8, 1.1, 53.5), (94.0, 1.1, 54.7)], "kiln", "pl", v=0.6)


def _fire(L):
    """Four pots in the corners of the pit, each with what carries it, casts it, cools it and brings it up."""
    y = F + 15
    for n, px, pz, pf, f in (("A", 36.5, 29.5, 3, 0), ("B", 64.5, 29.5, 0, 2), ("C", 36.5, 57.5, 2, 0), ("D", 64.5, 57.5, 1, 2)):
        g = 1 if f == 0 else -1
        L.s("pot" + n, "crucible", px, pz, f=pf, h=F, ladle="ladle" + n)
        L.s("ladle" + n, "ladle", px + 5 * g, pz, f=f, h=y, crucible="pot" + n, caster="wheel" + n)
        L.s("wheel" + n, "caster", px + 10 * g, pz, f=f, h=F, ladle="ladle" + n)
        L.s("tank" + n, "quench", px + 10 * g, pz + 5.5 * g, f=f, h=F)
        L.s("cage" + n, "hoist", px + 13.5 * g, pz + 5.5 * g, f=f, h=F)
        L.belt("n1" + n, "wheel" + n, "n1", [], "tank" + n, "n1")
        L.belt("n2" + n, "tank" + n, "n2", [(px + 13.5 * g, F + 1.0, pz + 5.0 * g)], "cage" + n, "n2")
    # up, through the open, and under the hammers: on one side of the house for the shop, on the other for the dock
    i = 1.1
    L.link("n3A", "lift", "cageA", "n3", [(50.0, 2.8, 35.0)], join="IA")
    L.way("IA", "belt", [(50.0, 2.8, 35.6), (50.0, 2.6, 27.0), (50.0, i, 24.4), (51.0, i, 23.4), (54.0, i, 21.0), (69.0, i, 21.0), (70.0, i, 20.0), (70.0, i, 14.6), (70.0, i, 12.6)], b="store", port="bins", forks=[])
    L.link("n3B", "lift", "cageB", "n3", [(51.0, i + 0.1, 24.0)], join="IA")
    L.link("n3D", "lift", "cageD", "n3", [(51.0, 2.8, 52.0)], join="ID")
    L.way("ID", "belt", [(51.0, 2.8, 51.4), (51.0, 2.6, 59.6), (51.0, i, 62.6), (51.0, i, 63.8), (52.0, i, 64.8), (68.6, i, 64.8), (69.6, i, 65.8), (69.6, i, 74.6)], b="store", port="bins", forks=[])
    L.link("n3C", "lift", "cageC", "n3", [(50.0, i + 0.1, 63.0), (51.0, i, 63.2)], join="ID")
    for n, x, z, f, on in (("A", 58, 17, 1, "IA"), ("B", 65, 17, 1, "IA"), ("C", 57, 69, 3, "ID"), ("D", 64, 69, 3, "ID")):
        g = 1 if f == 1 else -1
        L.s("hammer" + n, "forge", x, z, f=f)
        p = L.port("hammer" + n, "g2")
        zb = 21.0 if f == 1 else 64.8
        L.way("g2" + n, "belt", [(p[0], i, zb), (p[0], 1.3, zb - 1.0 * g), p], b="hammer" + n, port="g2", v=0.8)
        q = L.port("hammer" + n, "g3")
        L.link("g3" + n, "belt", "hammer" + n, "g3", [(q[0] + 0.8 * g, 1.3, q[2]), (q[0] + 0.9 * g, i, zb)], join=on)
        L.ed[on]["forks"].append(["g2" + n, round(L.near(on, (p[0], i, zb)), 2), "ingot", 0.5])


def _under(L):
    """Under the street, on either side of the pit: what sorts it, what feeds the pots, what breathes on them, what burns to drive all of it."""
    for n, x, z, f in (("A", 14, 34.5, 2), ("B", 14, 52.5, 2), ("C", 84, 34.5, 0), ("D", 84, 52.5, 0)):
        L.s("drum" + n, "magnet", x, z, f=f, h=F)
    for n, x, z, f, pot in (("A", 28.5, 27.5, 3, "potA"), ("B", 28.5, 59.5, 3, "potC"), ("C", 72.5, 27.5, 1, "potB"), ("D", 72.5, 59.5, 1, "potD")):
        L.s("skip" + n, "skip", x, z, f=f, h=F)
        L.link("k3" + n, "chute", "skip" + n, "k3", [], pot, "feed")
    b = F + 0.9
    L.belt("k1A", "drumA", "k1", [(20.0, b, 34.5), (21.0, b, 33.4), (21.0, b, 28.6), (22.0, b, 27.6)], "skipA", "k1")
    L.belt("k1B", "drumB", "k1", [(20.0, b, 52.5), (21.0, b, 53.6), (21.0, b, 58.4), (22.0, b, 59.4)], "skipB", "k1")
    L.belt("k1C", "drumC", "k1", [(80.0, b, 34.5), (79.0, b, 33.4), (79.0, b, 28.6), (78.4, b, 27.6)], "skipC", "k1")
    L.belt("k1D", "drumD", "k1", [(80.0, b, 52.5), (79.0, b, 53.6), (79.0, b, 58.4), (78.4, b, 59.4)], "skipD", "k1")
    L.s("teethC", "shredder", 85.5, 42.5)
    L.s("teethD", "shredder", 79.5, 46.5, f=2)
    L.link("k0C", "chute", "teethC", "k0", [(82.6, 0.8, 42.5), (82.0, 0.2, 42.4), (81.9, -1.2, 42.0), (82.2, -6.0, 38.0), (84.4, -8.6, 35.2)], "drumC", "k0")
    L.link("k0D", "chute", "teethD", "k0", [(82.6, 0.7, 46.7), (83.0, -1.0, 47.2), (83.4, -6.0, 49.6), (85.0, -8.6, 51.8)], "drumD", "k0")


def _power(L):
    """What burns, breathes and turns down there, so that the rest of it can."""
    L.s("boilerA", "boiler", 24.5, 36.5, f=1, h=F)
    L.s("boilerB", "boiler", 24.5, 42.5, f=1, h=F)
    L.s("lungsA", "lungs", 87.5, 40.5, f=2, h=F)
    L.s("lungsB", "lungs", 87.5, 46.5, f=2, h=F)
    L.s("dynamoA", "dynamo", 77.5, 40, f=1, h=F)
    L.s("dynamoB", "dynamo", 77.5, 47, f=1, h=F)


def _out(L):
    """What is made here leaves by the back.  And what those are made of who work here."""
    L.s("dock", "dock", 76.5, 80.5)
    L.way("O", "belt", [(96.0, 1.0, 69.6), (77.6, 1.0, 69.6), (76.5, 1.0, 70.6), L.port("dock", "o")], b="dock", port="o", v=1.0)
    L.way("OE", "belt", [(97.0, 1.0, 38.0), (97.0, 1.0, 68.6), (96.0, 1.0, 69.6)], join="O", v=1.0)
    L.belt("km", "kiln", "m", [(94.0, 1.0, 69.6)], join="O")
    L.s("recruit", "recruit", 50.5, 69, h=M_)


def _finish(L):
    # places to step over
    for eid, x, z, h in (("H", 7.0, 16.5, M_), ("H", 45.0, 16.5, M_), ("H", 3.4, 28.0, M_), ("PA", 87.0, 39.0, M_), ("PA", 89.6, 46.0, M_), ("pA", 83.6, 50.4, M_), ("pB", 91.0, 50.0, M_), ("A2", 83.4, 66.3, M_), ("IA", 70.0, 17.4, G_), ("ID", 69.6, 69.4, G_),
                         ("FS", 10.6, 56.6, T_), ("FS", 40.0, 65.0, T_), ("FS", 60.0, 65.0, T_), ("fcB", 18.4, 61.0, T_), ("fcC", 27.3, 61.0, T_), ("O", 85.0, 69.6, G_), ("OE", 97.0, 60.0, G_), ("pd", 80.0, 52.8, T_), ("tb", 15.6, 28.0, G_)):
        L.dip(eid, x, z, h)
    for q in L.ed.values():                                    # (how far along the one it runs into)
        q["len"] = round(sum(math.dist(p, r) for p, r in zip(q["pts"], q["pts"][1:])), 3)
        if q["join"] and q["join"] in L.ed:
            q["js"] = round(L.near(q["join"], q["pts"][-1]), 2)
    L.stands_off()
    L._cells = {}
    L.pit = (*VOID, F)
    L.hatch = [(x, M_ - 1, z) for _, cells in L.drops for x, z in cells]
    # ---- the counters, and what a hand on the public side of them reaches: (x0, z0, x1, z1, which)
    L.public = [(2, 3, 44, 13, "intake"), (59, 3, 98, 13, "store")]
    L.spots = {"scale": (10, 0, 7.6), "desk": (16.5, 0, 8.4), "store": (72.5, 0, 9.4), "tube": (73.5, 1.0, 10.5), "door": (52.5, 0, 9.0), "watch": (18.5, 0, 6.0),
               "clerk": (16.5, 0, 10.5), "till": (72.5, 0, 11.5), "shelves": (66.5, 0, 9.5), "gallery": (30.5, M_, 11.0)}
    _places(L)
    _eyes(L)
    _lamps(L)


def _lamps(L):
    """A light here and there in the passages, for those who carry: (x, height, z).  (Over the machines they are hung by the browser: hall.js.)"""
    by = {}
    for x, h, z in sorted(L.reach):
        by.setdefault(h, []).append((x, z))
    for h in (G_, M_, T_, F):
        for gx in range(8, W - 4, 13):
            for gz in range(19, 74, 11):
                c = min(by.get(h, ()), key=lambda q: (q[0] - gx) ** 2 + (q[1] - gz) ** 2, default=None)
                if c is None or math.hypot(c[0] - gx, c[1] - gz) > 4.0 or any(abs(s["h"] - h) < 2 and math.hypot(s["x"] - c[0] - 0.5, s["z"] - c[1] - 0.5) < 4.5 for s in L.st.values()):
                    continue
                if not any(q[1] == h and math.hypot(q[0] - c[0] - 0.5, q[2] - c[1] - 0.5) < 7.0 for q in L.lamps):
                    L.lamps.append((c[0] + 0.5, h, c[1] + 0.5))


def _free(L, rails=True):
    """(what is taken, what one can stand on): cells, by height.  rails: whoever hangs over a place takes it up as well (one can walk through under them)."""
    solid = set()
    for sid in L.st:
        solid |= L.hull(sid)
    low = set()
    for e in L.ed.values():
        if e.get("hide"):
            continue
        s = 0.0
        while s <= e["len"] + 1e-6:
            (x, h, z), _ = LY.along(e["pts"], s)
            if e["k"] in ("belt", "chute", "pan", "lift"):
                for a in (-0.45, 0.45):
                    for b in (-0.45, 0.45):
                        low.add((int(math.floor(x + a)), int(math.floor(h - 0.02)), int(math.floor(z + b))))
            elif e["k"] == "rail" and rails:
                for q in (1.0, 2.0, 2.5):
                    low.add((int(math.floor(x)), int(math.floor(h - q)), int(math.floor(z))))
            s += 0.3
    for x, z, dx, dz, h0, n, wide in L.flights:
        for i in range(-2, n + 2):
            for k in range(wide):
                for q in range(-1, 4):
                    low.add((x + dx * i + (k if dz else 0), h0 + min(max(i, 0), n) + q, z + dz * i + (k if dx else 0)))
    floor = {h: L.floor_cells(h) for h in L.levels()}
    return solid, low, floor


def aside(open_, x, z):
    """Could something stand in that cell without shutting a way?  open_(x, z): can one walk there.  (What is open round it must be one piece.)"""
    ring = [bool(open_(x + a, z + b)) for a, b in ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))]
    return sum(1 for i in range(8) if ring[i] and not ring[i - 1]) <= 1


def _places(L):
    """Where somebody stands who has a machine to mind, where the red buttons are, and what holds the floors up."""
    solid, low, floor = _free(L)
    ok = lambda x, h, z: h in floor and (x, z) in floor[h] and not any((x, h + q, z) in solid or (x, h + q, z) in low for q in (0, 1))      # noqa: E731
    L.can = ok
    # where one gets to from the door to the works, over what can be stepped over
    sill = {(int(math.floor(x + a)), int(math.floor(h)), int(math.floor(z + b))) for e in L.ed.values() if e["k"] == "belt" for t in range(int(e["len"] / 0.4) + 1) for (x, h, z), _ in (LY.along(e["pts"], t * 0.4),) if h % 1.0 < 0.36 for a in (-0.45, 0.45) for b in (-0.45, 0.45)}
    edge = lambda x, h, z: any((x + a, z + b) not in floor[h] and not (x + a, z + b) in _WALLS for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0)))      # noqa: E731
    down = _free(L, False)[1]
    seen, todo = set(), [(52, G_, 15), (52, M_, 15), (52, T_, 15), (50, F, 52), (24, F, 33), (80, F, 38), (25, 5, 71)]
    while todo:
        c = todo.pop()
        if c in seen:
            continue
        x, h, z = c
        if (x, z) in _WALLS or h not in floor or (x, z) not in floor[h] or (x, h, z) in solid or (x, h + 1, z) in solid or edge(x, h, z) or (x, h, z) in down and (x, h, z) not in sill or (x, h + 1, z) in down:
            continue
        seen.add(c)
        todo += [(x + 1, h, z), (x - 1, h, z), (x, h, z + 1), (x, h, z - 1)]
    L.reach = seen
    WANT = {"ladle": "wheel", "chandelier": None, "assize": None, "magpie": None, "well": None}
    for sid, s in L.st.items():
        k = s["k"]
        if k in WANT:
            continue
        x0, h0, z0, w, d = L.corner(s)
        if k == "compactor":
            h0 = 5
        best = None
        for x in range(x0 - 2, x0 + w + 2):
            for z in range(z0 - 2, z0 + d + 2):
                out = max(x0 - x, x - (x0 + w - 1), z0 - z, z - (z0 + d - 1))
                if out < 1 or not ok(x, h0, z) or (x, z) in _WALLS or (x, h0, z) not in seen:
                    continue
                lx, lz = LY.turn((x + 0.5 - s["x"], z + 0.5 - s["z"]), -s["f"])
                v = out * 2.0 + abs(lz) * 0.7 + (0.0 if lx > 0 else 1.2) + (2.0 if lz > d / 2.0 else 0.0)
                if k == "boiler":                                             # (whoever feeds it stands before its mouth, and a little to the side)
                    v = abs(lz + 4.0) + abs(lx - 1.0) * 0.6
                if best is None or v < best[0]:
                    best = (v, x, z)
        if best:
            _, x, z = best
            dx, dz = s["x"] - x - 0.5, s["z"] - z - 0.5
            L.posts.append((sid, x, h0, z, (1 if dx > 0 else 3) if abs(dx) > abs(dz) else (2 if dz > 0 else 0)))
    taken, stops = {(p[1], p[2], p[3]) for p in L.posts}, set()
    # a red button wherever one might want one: along the galleries, by whatever has walls that move, and none of them where one would walk into it
    for x, h, z, f in ((12, 0, 24, 2), (25, 0, 27, 3), (12, 0, 45, 1), (21, 0, 62, 0), (31, 0, 30, 1), (31, 0, 56, 1), (69, 0, 30, 3), (69, 0, 56, 3), (60, 0, 23, 0), (40, 0, 62, 2), (60, 0, 71, 2), (76, 0, 24, 1), (88, 0, 37, 2), (91, 0, 58, 1), (74, 0, 58, 1),
                       (22, 12, 34, 3), (18, 12, 45, 3), (30, 12, 30, 1), (30, 12, 56, 1), (69, 12, 30, 3), (69, 12, 57, 3), (54, 12, 41, 0), (77, 12, 27, 1), (77, 12, 50, 1), (90, 12, 36, 1), (22, 12, 67, 0), (40, 12, 67, 2), (60, 12, 67, 2),
                       (11, 24, 31, 2), (20, 24, 47, 2), (11, 24, 55, 0), (31, 24, 45, 1), (69, 24, 42, 3), (85, 24, 34, 2), (74, 24, 50, 1), (72, 24, 62, 1), (50, 24, 62, 2), (42, 24, 20, 2),
                       (41, -12, 34, 2), (60, -12, 52, 0), (32, -12, 43, 1), (69, -12, 43, 3), (20, -12, 46, 1), (81, -12, 43, 3), (12, 5, 67, 0) if False else (26, 0, 60, 1)):
        q = min(((abs(x - a) + abs(z - b), a, b) for a in range(x - 4, x + 5) for b in range(z - 4, z + 5) if ok(a, h, b) and (a, h, b) in seen and (a, h, b) not in taken and (a, b) not in _WALLS and aside(lambda u, v: (u, h, v) in seen and (u, h, v) not in stops, a, b)), default=None)
        if q is not None:
            L.stops.append((q[1], h, q[2], f))
            stops.add((q[1], h, q[2]))
            taken.add((q[1], h, q[2]))
    # columns: a forest of them, where there is room
    L.columns = []
    taken |= {(x + a, h, z + b) for x, h, z in sill for a in (-1, 0, 1) for b in (-1, 0, 1)}      # (never where one steps over a belt)
    L.sill = sill
    mid = {G_: (F, None), M_: (G_, None), T_: (M_, None), ROOF: (T_, None)}
    for top, (h, _) in mid.items():
        for x in (2, 10, 11, 18, 19, 29, 30, 38, 46, 54, 62, 70, 71, 76, 77, 84, 87, 91, 98):
            for z in (15, 23, 33, 42, 53, 63, 72):
                if h == F and not ((x, z) in floor[F]) or VOID[0] <= x <= VOID[2] and VOID[1] <= z <= VOID[3]:
                    continue
                if any(abs(x - a) < 5 and abs(z - b) < 5 and q == h for a, q, b, _ in L.columns):
                    continue
                if (x, z) in floor.get(h, ()) and all((x, q, z) not in solid and (x, q, z) not in low for q in range(h, top - 1)) and (x, h, z) not in taken and (top == ROOF or (x, z) in floor.get(top, ())) and (x, z) not in _WALLS:
                    if any((x + a, h, z + b) in taken for a in (-1, 0, 1) for b in (-1, 0, 1)) or not aside(lambda u, v: (u, h, v) in seen, x, z):
                        continue
                    L.columns.append((x, h, z, top))


_WALLS = {(x, z) for x in range(0, W) for z in (0, 1, 2, 13, 73, 87, 88)} | {(x, z) for z in range(0, D) for x in (0, 1, 99, 100)}


def _eyes(L):
    """What can be looked at from the control room, and from where: (name, where the eye is, what it looks at)."""
    L.cams = [("The street", (64.1, 9.1, -16.3), (46, 5, 3)), ("The scales", (31.7, 9.9, 3.5), (16, 1, 11)), ("Behind the wall", (40.8, 7.0, 17.7), (20, 2.4, 20)), ("The Ascender", (54.7, 14.2, 31.7), (50.5, 18, 21.5)),
              ("The west lines", (28.5, 33, 30), (12, 26, 46)), ("The east lines", (75.5, 32.9, 27.3), (88, 26, 42)), ("The Helix", (35.5, 33.1, 27.3), (56, 22, 50)), ("The Window", (33, 18.5, 37), (40, 14.5, 43.5)),
              ("The first Rosette", (22, 19, 25), (11.5, 14, 31.5)), ("The second Rosette", (22, 19, 58), (11.5, 14, 51.5)), ("Heads", (78.1, 21.6, 15.1), (84, 13, 32)), ("Hands", (72.9, 21.2, 70.8), (86, 13, 55)),
              ("Faces", (75.0, 31.0, 51.0), (84, 25, 57)), ("Legs", (75, 6, 24), (88, 1, 31)), ("Rolled flat", (73, 7, 47), (88, 1, 56)), ("The bay", (12, 6, 23), (6, 1, 36)), ("The jaw", (20, 6, 57), (13.5, 3, 62)),
              ("The boxes", (17, 9.8, 65), (22, 5, 70)), ("The Chandelier", (63, 4, 33), (50.5, 1, 43.5)), ("The Well", (61, -2, 54), (50.5, -6, 43.5)), ("The fire", (33, 3, 43), (52, -9, 40)), ("The skips", (12, -5, 40), (30, -8, 29)),
              ("The Lungs", (72.9, -2.3, 34.0), (88, -10, 44)), ("The dock", (66.5, 7.2, 76.9), (77, 1.5, 80)), ("The public gallery", (20.7, 20.3, 5.4), (44, 13, 12))]

