"""Where everything stands in a reclamation plant: pure geometry, read by all three that need it - the builder that raises the walls round
it (build/arch4/reclaim.py), the plant that runs in it (flow.py), and the browser that draws it (web/js/android/plant/).

The frame is the building's own: x to the east, z into the depth of it, the street door at z = 0; heights h are metres above the main floor
(the floor's own block is y = 0 of the blueprint, so a height h is y = h + 1).  A station stands on (x, h, z), the middle of its footprint's
floor, w wide, d deep, high tall in its own frame, and faces f (0 north, 1 east, 2 south, 3 west); in its own frame what it works on comes in
at its front (-z) and leaves at its back.  Edges are what carries things from one to the next:

    belt    things lie on it                      rail    they hang from it, by a hook in the neck ring (the rail is over their heads)
    chute   they slide down it                    tube    small things in a capsule, blown
    lift    straight up, in a bucket or a cage

An edge runs along its points; `a` and `b` are the stations it leaves and comes to (`port` which mouth of b), or `join` the edge it runs
into, at so many metres along it.  Its speed is in metres a second; things keep `gap` between them.
"""
import math

BIG = (57, 51)                         # the great plant's ground, and the small yard's
YARD = (21, 21)
HR = 3.7                               # how high the low rail is, and the high one
HW = 11.3
NECK = 0.78                            # a hook's length: from the rail down to the neck ring

EDGE = {"belt": (0.85, 1.25), "rail": (0.8, 1.5), "chute": (3.2, 0.5), "tube": (7.0, 0.8), "lift": (1.1, 1.0)}      # kind: (speed, gap)

# kind: (wide, deep, high) in blocks, and what of it is solid, as boxes of whole blocks from its own corner (x0, h0, z0, x1, h1, z1: both ends in)
SIZE = {
    "scale": (6, 4, 5), "rigger": (6, 6, 6), "strapper": (3, 3, 4), "separator": (3, 3, 4), "turnout": (6, 4, 6), "burner": (2, 3, 6), "bleeder": (6, 3, 6), "assessor": (6, 3, 6),
    "peeler": (6, 4, 6), "tip": (4, 3, 11), "arbiter": (7, 7, 16), "unmaker": (7, 7, 7), "gutter": (5, 4, 5), "points": (2, 2, 2), "vault": (7, 7, 18), "oculist": (5, 3, 4), "reader": (5, 4, 5),
    "lattice": (5, 4, 5), "jaw": (5, 4, 12), "shredder": (5, 5, 7), "magnet": (4, 3, 3), "elevator": (2, 2, 13), "crucible": (7, 7, 7), "ladle": (3, 3, 4), "caster": (7, 7, 3), "quench": (5, 2, 2),
    "hoist": (2, 2, 10), "forge": (4, 4, 6), "compactor": (5, 4, 5), "stacker": (9, 10, 6), "resurrector": (6, 4, 5), "mains": (2, 1, 3), "drop": (4, 2, 5),
}


# where things come in and go out of each, in its own frame: (x, h, z).  What goes out has the name of what the machine calls it by; what comes in,
# the name of the mouth (stations.py: begin(..., port, ...)).  In the first of the works they are written out by hand, below.
PORTS = {
    "scale": {"in": (0, 0.25, 0), "in2": (0, 0.25, 0)},
    "rigger": {"in": (0, 0.25, -1), "r1": (0, HR, 0.6)},
    "strapper": {"in2": (0, 0.9, -1.1), "b1": (0, 0.9, 1.1)},
    "turnout": {"r1": (0, HR, 0), "r2": (0, HR, 0), "t1": (-2.6, 5.4, 0), "t2": (2.6, 5.4, -0.6)},
    "bleeder": {"r2": (0, HR, 0), "r3": (0, HR, 0)},
    "assessor": {"r3": (0, HR, 0), "r4": (0, HR, 0)},
    "peeler": {"r4": (0, HR, 0), "r5": (0, HR, 0), "sh": (3.3, 1.2, 0.6)},
    "separator": {"b1": (0, 0.9, 0), "b2": (0, 0.9, 0)},
    "tip": {"tp": (0, 4.6, 0)},
    "unmaker": {"ru": (0, HR, 0), "u1": (1.0, 1.3, -3.7), "u2": (-2.0, 1.3, -3.7), "u3": (0, 1.4, 3.1), "u4": (3.7, 1.0, 0)},
    "gutter": {"u4": (0, 1.0, 0), "v1": (0, 1.0, 2.0), "v2": (2.1, 3.8, 0)},
    "points": {"tr": (-0.6, 0.3, 0.5), "s1": (-0.5, 0.3, -0.6), "s2": (0.6, 0.3, -0.5)},
    "oculist": {"m1": (0, 0.9, 0), "m2": (0, 0.9, 0)},
    "reader": {"m2": (0, 0.9, 0), "m3": (0, 0.9, 0)},
    "lattice": {"m3": (0, 0.9, 0), "m4": (0, 0.9, 0)},
    "jaw": {"m4": (0, 1.9, 0), "f1": (0, 1.1, 0)},
    "shredder": {"top": (0, 7.3, 0.7), "k0": (-2.1, 1.2, 0)},
    "compactor": {"top": (0, 4.9, -0.6), "q1": (0, 0.6, 2.4)},
    "stacker": {"q1": (1.0, 0.6, -4.4), "q2": (4.5, 0.9, 3.5)},
    "drop": {"hook": (0, 4.3, 0)},
    "magnet": {"k0": (1.6, 2.4, -0.1), "k1": (-2.2, 0.9, 0), "k4": (0, 2.8, 1.3)},
    "elevator": {"k1": (0.5, 0.9, 1.0), "k2": (0, 0.8, 0)},
    "crucible": {"feed": (1.9, 6.6, -1.5), "hook": (0, 11.9, 0)},
    "caster": {"n1": (0, 1.4, 3.7)},
    "quench": {"n1": (0, 1.2, -0.4), "n2": (2.1, 1.0, -0.5)},
    "hoist": {"n2": (0, 1.0, -0.5), "n3": (0, 1.0, 0)},
    "forge": {"g2": (1.4, 1.3, 0.5), "g3": (0.6, 1.3, -2.1)},
}


def _posts(w, d, h, xs=None, zs=None):
    return [(x, 0, z, x, h - 1, z) for x in (xs or (0, w - 1)) for z in (zs or (0, d - 1))]


HULL = {
    "scale": [(0, 0, 3, 0, 4, 3), (5, 0, 3, 5, 4, 3), (0, 4, 3, 5, 4, 3)],
    "rigger": _posts(6, 6, 6) + [(0, 0, 2, 0, 2, 3), (5, 0, 2, 5, 2, 3)],
    "strapper": [(0, 0, 0, 2, 0, 2), (0, 1, 1, 0, 3, 1)],
    "separator": [(0, 0, 0, 0, 1, 2), (2, 0, 0, 2, 1, 2), (0, 2, 1, 0, 3, 1), (2, 2, 1, 2, 3, 1), (1, 0, 0, 1, 0, 2)],
    "turnout": _posts(6, 4, 6) + [(0, 0, 1, 0, 3, 2), (5, 0, 1, 5, 3, 2)],
    "burner": [(0, 0, 0, 1, 4, 2)],
    "bleeder": [(0, 0, 0, 0, 5, 2), (5, 0, 0, 5, 5, 2)],
    "assessor": [(0, 0, 0, 0, 5, 2), (5, 0, 0, 5, 5, 2)],
    "peeler": [(0, 0, 0, 0, 5, 3), (5, 0, 0, 5, 5, 3)],
    "tip": _posts(4, 3, 5) + [(0, 5, 0, 3, 9, 2)],
    "arbiter": [(1, 0, 1, 5, 1, 5), (2, 2, 2, 4, 15, 4), (0, 0, 2, 0, 1, 4), (6, 0, 2, 6, 1, 4), (2, 0, 0, 4, 1, 0), (2, 0, 6, 4, 1, 6)],
    "unmaker": [(0, 0, 0, 0, 1, 0), (6, 0, 0, 6, 1, 0), (0, 0, 6, 0, 1, 6), (6, 0, 6, 6, 1, 6), (2, 0, 2, 4, 0, 4), (0, 0, 3, 0, 5, 3), (6, 0, 3, 6, 5, 3)],
    "gutter": [(0, 0, 0, 0, 3, 3), (4, 0, 0, 4, 3, 3), (1, 0, 0, 3, 0, 3)],
    "points": [],
    "vault": [(0, 0, 0, 6, 17, 6)],
    "oculist": [(0, 0, 0, 4, 0, 2)],                                                      # (benches one can look over: what is done on them is done to be seen)
    "reader": [(0, 0, 0, 4, 0, 3), (0, 1, 3, 1, 2, 3), (3, 1, 3, 4, 2, 3)],
    "lattice": [(0, 0, 0, 4, 0, 3)],
    "jaw": _posts(5, 4, 12) + [(1, 0, 1, 3, 0, 2), (0, 9, 0, 4, 11, 3)],
    "shredder": [(0, 0, 0, 0, 1, 0), (4, 0, 0, 4, 1, 0), (0, 0, 4, 0, 1, 4), (4, 0, 4, 4, 1, 4), (1, 0, 1, 3, 1, 3), (0, 2, 0, 4, 3, 4), (0, 4, 0, 0, 6, 4), (4, 4, 0, 4, 6, 4), (1, 4, 0, 3, 6, 0), (1, 4, 4, 3, 6, 4)],
    "magnet": [(0, 0, 0, 3, 2, 2)],
    "elevator": [(0, 0, 0, 1, 12, 1)],
    "crucible": "round",
    "ladle": [],
    "caster": "wheel",
    "quench": [(0, 0, 0, 4, 0, 1)],
    "hoist": _posts(2, 2, 9),
    "forge": [(0, 0, 0, 0, 5, 3), (3, 0, 0, 3, 5, 3), (1, 0, 1, 2, 0, 3), (1, 4, 1, 2, 5, 2)],
    "compactor": [(0, 0, 0, 4, 3, 3)],
    "stacker": [(0, 0, 0, 0, 5, 0), (8, 0, 0, 8, 5, 0), (0, 0, 9, 0, 5, 9), (8, 0, 9, 8, 5, 9)],
    "resurrector": [(0, 0, 0, 5, 0, 0), (0, 0, 1, 0, 4, 3), (5, 0, 1, 5, 4, 3), (2, 0, 2, 3, 0, 3)],
    "mains": [(0, 0, 0, 1, 2, 0)],
    "drop": [],
}


def turn(p, f):
    """A point (or a direction) of a thing's own frame, turned to its facing: (x, z) -> (x, z)."""
    x, z = p
    f &= 3
    return (x, z) if f == 0 else (-z, x) if f == 1 else (-x, -z) if f == 2 else (z, -x)


class Layout:
    def __init__(self, name, w, d):
        self.name, self.w, self.d = name, w, d
        self.st, self.ed = {}, {}
        self.order = []
        self.posts, self.stops, self.docks, self.lamps = [], [], [], []
        self.pit = None                    # (x0, z0, x1, z1, h): the hole in the floor, both ends in
        self.decks = []                    # [(x0, z0, x1, z1, h)]
        self.stairs = []                   # [(x, h, z, facing)]: a step on (x, z) whose top is at h + 1
        self.bays = {}                     # station -> [(x, h, z)]: where things are put down in it
        self.hatch = []                    # [(x, h, z)]: cells of a deck that are not there, for what is let fall through it

    def s(self, sid, k, x, z, f=0, h=0, **kw):
        w, d, hi = SIZE[k]
        self.st[sid] = dict({"id": sid, "k": k, "x": float(x), "h": float(h), "z": float(z), "f": f, "w": w, "d": d, "hi": hi}, **kw)
        self.order.append(sid)

    # ---- by the names of a machine's own mouths (PORTS), wherever it stands and however it is turned
    def port(self, sid, name):
        """Where a mouth of a station is, in the building's frame."""
        s = self.st[sid]
        x, h, z = PORTS[s["k"]][name]
        x, z = turn((x, z), s["f"])
        return (s["x"] + x, s["h"] + h, s["z"] + z)

    def link(self, eid, k, a, role, way, b=None, port=None, join=None, **kw):
        """An edge from a mouth of one machine to a mouth of another, by way of these points.  The first knows it by its role (`io`), the
        second by the name of the mouth it comes to."""
        pts = ([self.port(a, role)] if a else []) + list(way) + ([self.port(b, port)] if b in self.st else [])
        self.e(eid, k, pts, a, b, port=port or eid, join=join, **kw)
        if a:
            self.st[a].setdefault("io", {})[role] = eid
        return self.ed[eid]

    def e(self, eid, k, pts, a=None, b=None, port=None, join=None, v=None, gap=None, **kw):
        v0, g0 = EDGE[k]
        pts = [tuple(float(q) for q in p) for p in pts]
        ln = sum(math.dist(p, q) for p, q in zip(pts, pts[1:]))
        self.ed[eid] = dict({"id": eid, "k": k, "pts": pts, "a": a, "b": b, "port": port or eid, "join": join, "v": v or v0, "gap": gap or g0, "len": round(ln, 3)}, **kw)

    def stands_off(self):
        """How far short of its end whoever is next stands, on each edge that ends inside a machine: outside it, where they can see what it is
        doing to the one before them - and not in the same place."""
        for q in self.ed.values():
            q["stop"] = 0.0
            s = self.st.get(q["b"]) if q["b"] else None
            if s is None:
                continue
            (x, h, z), d = self.at(q["id"], q["len"])
            w, dp, _, _ = (s["w"], s["d"], 0, 0) if s["f"] % 2 == 0 else (s["d"], s["w"], 0, 0)
            half = w / 2.0 if abs(d[0]) > abs(d[2]) else dp / 2.0
            into = half - math.hypot(x - s["x"], z - s["z"])
            if into > 0.4 and q["len"] > 2.4:
                q["stop"] = round(min(q["len"] - 1.0, into + (0.5 if q["k"] == "rail" else 0.55)), 2)

    # ---- where on an edge
    def at(self, eid, s):
        """(x, h, z), and the way it goes there, s metres along an edge."""
        return along(self.ed[eid]["pts"], s)

    def near(self, eid, p):
        """How far along an edge its nearest point to p is."""
        best, bs, s0 = 1e9, 0.0, 0.0
        pts = self.ed[eid]["pts"]
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b) or 1e-9
            t = max(0.0, min(1.0, sum((p[i] - a[i]) * (b[i] - a[i]) for i in range(3)) / L / L))
            q = [a[i] + (b[i] - a[i]) * t for i in range(3)]
            dd = math.dist(p, q)
            if dd < best:
                best, bs = dd, s0 + t * L
            s0 += L
        return bs

    # ---- what is solid
    def corner(self, s):
        w, d = (s["w"], s["d"]) if s["f"] % 2 == 0 else (s["d"], s["w"])
        return int(round(s["x"] - w / 2.0)), int(round(s["h"])), int(round(s["z"] - d / 2.0)), w, d

    def footprint(self, sid):
        x0, h0, z0, w, d = self.corner(self.st[sid])
        return {(x, z) for x in range(x0, x0 + w) for z in range(z0, z0 + d)}

    def hull(self, sid):
        """The cells of a station that nobody walks through: {(x, h, z)}."""
        s = self.st[sid]
        x0, h0, z0, w, d = self.corner(s)
        H = HULL[s["k"]]
        out = set()
        if H == "well":                                                                   # (the same, for a great many at a time)
            for x in range(13):
                for z in range(13):
                    r = math.hypot(x - 6, z - 6)
                    if r <= 6.6:
                        out |= {(x0 + x, h0 + h, z0 + z) for h in range(0, 7 if r > 5.3 else 4)}
            return out
        if H == "round":                                                                   # the pot: a wall of it, full to under the brim
            for x in range(7):
                for z in range(7):
                    r = math.hypot(x - 3, z - 3)
                    if r <= 3.55:
                        out |= {(x0 + x, h0 + h, z0 + z) for h in range(0, 7 if r > 2.3 else 4)}
            return out
        if H == "wheel":
            return {(x0 + x, h0, z0 + z) for x in range(7) for z in range(7) if math.hypot(x - 3, z - 3) <= 3.4}
        for (a, b, c, e, g, i) in H:
            for x in range(a, e + 1):
                for z in range(c, i + 1):
                    q = turned(x, z, s["w"], s["d"], s["f"])
                    for h in range(b, g + 1):
                        out.add((x0 + q[0], h0 + h, z0 + q[1]))
        return out

    def bath(self, sid):
        """The cells of a pot in which there is metal."""
        x0, h0, z0, w, d = self.corner(self.st[sid])
        if self.st[sid]["k"] == "well":
            return {(x0 + x, h0 + h, z0 + z) for x in range(13) for z in range(13) for h in (4, 5) if math.hypot(x - 6, z - 6) <= 5.3}
        return {(x0 + x, h0 + h, z0 + z) for x in range(7) for z in range(7) for h in (4, 5) if math.hypot(x - 3, z - 3) <= 2.3}

    def belts(self):
        """The cells the belts and chutes take up: {(x, h, z): how high its top is in that cell, 0..1}.  Low ones stand on the floor."""
        out = {}
        solid = set()
        for sid in self.st:
            solid |= self.hull(sid)
        for e in self.ed.values():
            if e["k"] not in ("belt", "chute") or e.get("hide"):
                continue
            s = 0.0
            while s <= e["len"] + 1e-6:
                (x, h, z), _ = along(e["pts"], s)
                c = (int(math.floor(x)), int(math.floor(h - 0.02)), int(math.floor(z)))
                if c not in solid:
                    out[c] = max(out.get(c, 0.0), h - c[1])
                s += 0.2
        return out

    where_ = None

    def where(self):
        """What of it is in which of its own cells: {(x, h, z): ("st", id) | ("ed", id) | ("stop", n) | ("bay", n)}.  Looked at once: every works of a kind is the
        same, and asked for by each of them whenever anybody anywhere had a block out."""
        m = self.where_
        if m is not None:
            return m
        m = {}
        for eid, ed in self.ed.items():
            if ed["k"] not in ("belt", "chute"):
                continue
            s = 0.0
            while s <= ed["len"]:
                (x, h, z), _ = self.at(eid, s)
                m[int(math.floor(x)), int(math.floor(h - 0.02)), int(math.floor(z))] = ("ed", eid)
                s += 0.25
        for sid in self.st:
            for c in self.hull(sid):
                m[c] = ("st", sid)
        for sid, s in self.st.items():
            if s["k"] in ("crucible", "well"):
                for c in self.bath(sid):
                    m[c] = ("st", sid)
            elif s["k"] == "scale" and self.name in ("big", "grand"):                          # (the mouth in the wall behind it)
                x0 = int(s["x"]) - 2
                for x in range(x0, x0 + 4):
                    for h in range(4):
                        m[x, h, 13] = ("st", sid)
        for i, (x, h, z) in enumerate(self.bays.get("stacker", ())):
            m[int(x), h, int(z)] = ("bay", i)
        for i, (x, h, z, f) in enumerate(self.stops):
            m[x, h, z] = ("stop", i)
        self.where_ = m
        return m

    # ---- as it stands in the world: a building's corner, its floor's y, and how it is turned
    def placed(self, ox, oy, oz, rot):
        return Placed(self, ox, oy, oz, rot)


def turned(x, z, w, d, f):
    """A cell of a footprint w x d, turned to facing f."""
    f &= 3
    return (x, z) if f == 0 else (d - 1 - z, x) if f == 1 else (w - 1 - x, d - 1 - z) if f == 2 else (z, w - 1 - x)


def along(pts, s):
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        if s <= L or b is pts[-1]:
            t = max(0.0, min(1.0, s / L if L > 1e-9 else 0.0))
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(3)), tuple((b[i] - a[i]) / (L or 1.0) for i in range(3))
        s -= L
    return pts[-1], (0.0, 0.0, 1.0)


class Placed:
    """A layout in the world: its points and cells through the building's place and turn (build/blueprint.py rotate_xz, for whole and broken numbers)."""

    def __init__(self, lay, ox, oy, oz, rot):
        self.lay, self.o, self.rot = lay, (ox, oy, oz), rot & 3

    def p(self, x, h, z):
        w, d, r = self.lay.w, self.lay.d, self.rot
        X, Z = (x, z) if r == 0 else (d - z, x) if r == 1 else (w - x, d - z) if r == 2 else (z, w - x)
        return (self.o[0] + X, self.o[1] + 1 + h, self.o[2] + Z)

    def cell(self, x, h, z):
        w, d, r = self.lay.w, self.lay.d, self.rot
        X, Z = (x, z) if r == 0 else (d - 1 - z, x) if r == 1 else (w - 1 - x, d - 1 - z) if r == 2 else (z, w - 1 - x)
        return (self.o[0] + X, self.o[1] + 1 + h, self.o[2] + Z)

    def what(self, X, Y, Z):
        """What of the works is in this cell of the world (Layout.where), or None."""
        X, Y, Z = X - self.o[0], Y - self.o[1] - 1, Z - self.o[2]
        w, d, r = self.lay.w, self.lay.d, self.rot
        x, z = (X, Z) if r == 0 else (Z, d - 1 - X) if r == 1 else (w - 1 - X, d - 1 - Z) if r == 2 else (w - 1 - Z, X)
        return self.lay.where().get((x, Y, z)) if -16 < x < w + 16 and -16 < z < d + 16 else None

    def back(self, X, Y, Z):
        """A world point in the layout's own frame."""
        X, Y, Z = X - self.o[0], Y - self.o[1] - 1, Z - self.o[2]
        w, d, r = self.lay.w, self.lay.d, self.rot
        x, z = (X, Z) if r == 0 else (Z, d - X) if r == 1 else (w - X, d - Z) if r == 2 else (w - Z, X)
        return (x, Y, z)

    def face(self, f):
        return (f + self.rot) & 3

    def to_client(self):
        """What the browser needs to draw it, in the world's own coordinates."""
        L = self.lay
        rnd = lambda q: [round(v, 3) for v in q]                                                                                   # noqa: E731
        return {"name": L.name, "box": rnd(self.p(0, 0, 0)) + rnd(self.p(L.w, 0, L.d)),
                "st": [{"id": s["id"], "k": s["k"], "p": rnd(self.p(s["x"], s["h"], s["z"])), "f": self.face(s["f"]), **({"io": s["io"]} if s.get("io") else {}), **({"bays": [rnd(self.p(*b)) for b in L.bays[s["id"]]]} if s["id"] in L.bays else {})} for s in L.st.values()],
                "ed": [{"id": e["id"], "k": e["k"], "pts": [rnd(self.p(*q)) for q in e["pts"]], "v": e["v"], "len": e["len"], "a": e["a"], "b": e["b"], "port": e["port"], **({"hide": 1} if e.get("hide") else {})} for e in L.ed.values()],
                "stops": [rnd(self.p(x + 0.5, h, z + 0.5)) + [self.face(f)] for x, h, z, f in L.stops], **({"lamps": [rnd(self.p(*q)) for q in L.lamps]} if L.lamps else {})}


# ================================================================================================ the great plant
def big():
    L = Layout("big", *BIG)
    s, e = L.s, L.e
    # ---- taken in: weighed in public, hooked behind the wall
    s("scale", "scale", 10, 11)
    s("rigger", "rigger", 10, 18)
    s("strapper", "strapper", 4.5, 18.5)
    # ---- the line: down the west wall, everybody on it in sight of everybody else
    s("turnout", "turnout", 10, 24)
    s("burner", "burner", 3, 24.5)
    s("bleeder", "bleeder", 10, 29.5)
    s("separator", "separator", 4.5, 30.5)
    s("assessor", "assessor", 10, 34.5)
    s("peeler", "peeler", 10, 40)
    s("tip", "tip", 14, 47.5)
    # ---- the middle of it: what everything is brought to, and what it is told
    s("arbiter", "arbiter", 23.5, 42.5)
    s("unmaker", "unmaker", 34.5, 43.5)
    s("gutter", "gutter", 41, 43.5, f=3)
    s("points", "points", 43, 38, h=3)
    # ---- heads: kept, and what is had out of them
    s("vault", "vault", 50.5, 44.5)
    s("oculist", "oculist", 49.5, 35.5, f=2, h=7)
    s("reader", "reader", 49.5, 30, f=2, h=7)
    s("lattice", "lattice", 49.5, 24, f=2, h=7)
    # ---- where it is made small
    s("jaw", "jaw", 42.5, 18)
    s("shredder", "shredder", 42.5, 32.5)
    s("compactor", "compactor", 49.5, 34, f=2)
    s("stacker", "stacker", 50.5, 25, f=2)
    s("drop", "drop", 47, 33, h=7)
    # ---- the pit
    s("magnet", "magnet", 34, 33.5, h=-6)
    s("elevator", "elevator", 28, 20, h=-6)
    s("crucible", "crucible", 23.5, 24.5, h=-6)
    s("ladle", "ladle", 28.5, 24.5, h=9)
    s("caster", "caster", 33.5, 24.5, h=-6)
    s("quench", "quench", 33.5, 30, h=-6)
    s("hoist", "hoist", 37, 30, h=-6)
    # ---- and what is made of it again
    s("forge", "forge", 35, 17)
    s("resurrector", "resurrector", 50, 16)
    s("mains", "mains", 21, 14.5)

    # ---- in through the wall
    e("in", "belt", [(10, 0.25, 11), (10, 0.25, 17)], "scale", "rigger", hide=1)
    e("in2", "belt", [(10, 0.25, 11), (10, 0.25, 14.5), (4.5, 0.9, 14.5), (4.5, 0.9, 17.4)], "scale", "strapper")
    # ---- the hanging line
    e("r1", "rail", [(10, HR, 18.6), (10, HR, 24)], "rigger", "turnout")
    e("r2", "rail", [(10, HR, 24), (10, HR, 29.5)], "turnout", "bleeder")
    e("r3", "rail", [(10, HR, 29.5), (10, HR, 34.5)], "bleeder", "assessor")
    e("r4", "rail", [(10, HR, 34.5), (10, HR, 40)], "assessor", "peeler")
    e("r5", "rail", [(10, HR, 40), (10, HR, 42.7), (10.6, HR, 43.9), (12, HR, 44.4), (18.2, HR, 44.4), (19.4, HR, 43.8)], "peeler", "arbiter", port="rail")
    # ---- heads and what comes loose, on the belt beside them; and the funnel over it
    e("b1", "belt", [(4.5, 0.9, 19.6), (4.5, 0.9, 30.5)], "strapper", "separator")
    e("b2", "belt", [(4.5, 0.9, 30.5), (4.5, 0.9, 47.5), (23.5, 0.9, 47.5)], "separator", "arbiter", port="belt")
    e("tp", "chute", [(14, 4.6, 47.5), (14, 1.0, 47.5)], "tip", join="b2")
    # ---- what the arbiter says
    e("ru", "rail", [(27.2, HR, 43.5), (34.5, HR, 43.5)], "arbiter", "unmaker")
    e("rf", "rail", [(23.5, HR, 38.6), (23.5, HR, 36.5), (23.5, 5.9, 30.5), (23.5, 5.9, 24.5)], "arbiter", "crucible", port="hook")
    # (whoever there is no bench for: across the hall under the roof, to a hatch in the deck with the Compactor under it.  What the yard has too much
    # of comes in by the same way, out of a hole in the back wall)
    e("x0", "rail", [(17, HW, 49.4), (17, HW, 39.6), (18.8, HW, 37.6), (24.6, HW, 37.6)], None, join="x", v=1.1)
    e("x", "rail", [(24.6, HW, 37.6), (43.4, HW, 37.6), (45.2, HW, 36.2), (45.2, HW, 34.4), (45.9, HW, 33.3), (47, HW, 33)], "arbiter", "drop", port="hook", v=1.1)
    e("tr", "belt", [(27.5, 3.3, 39.6), (27.5, 3.3, 38.5), (42.4, 3.3, 38.5)], "arbiter", "points")
    e("g", "belt", [(26.5, 3.3, 38.8), (26.5, 3.3, 37.5), (38.5, 3.3, 37.5), (38.5, 3.3, 14.4), (38.5, 3.0, 12.4)], "arbiter", "store", port="bins", v=1.0)
    e("h", "belt", [(27.5, 0.9, 47.5), (46.8, 0.9, 47.5)], "arbiter", "vault", port="in")
    # ---- out of the frame it is taken apart in
    e("u1", "belt", [(35.5, 1.3, 39.8), (35.5, 1.3, 39.4), (35.5, 3.3, 37.6)], "unmaker", join="g")
    e("u2", "belt", [(32.5, 1.3, 39.8), (32.5, 1.3, 39.6), (32.5, 3.3, 38.6)], "unmaker", join="tr")
    e("u3", "belt", [(34.5, 1.4, 46.6), (34.5, 0.95, 47.4)], "unmaker", join="h")
    e("u4", "belt", [(38.2, 1.0, 43.5), (41, 1.0, 43.5)], "unmaker", "gutter")
    e("v1", "belt", [(43.0, 1.0, 43.5), (44.5, 1.0, 43.5), (44.5, 1.0, 42.8), (44.5, 3.3, 39.8), (44.5, 3.3, 38.5), (43.8, 3.3, 38.5)], "gutter", "points")
    e("v2", "tube", [(41, 3.8, 41.4), (41, 5.7, 40.6), (45.4, 5.7, 40.6), (45.4, 5.7, 14.5), (44.4, 5.7, 12.4)], "gutter", "store", port="metal")
    # ---- the points: into the teeth, or into the box
    e("s1", "belt", [(42.5, 3.3, 37.4), (42.5, 7.3, 34.0), (42.5, 7.3, 33.2)], "points", "shredder", port="top", v=1.0)
    e("s2", "belt", [(43.6, 3.3, 37.5), (49.5, 3.3, 37.5), (49.5, 4.9, 35.8), (49.5, 4.9, 34.6)], "points", "compactor", port="top")
    # ---- the deck where minds are seen to
    e("m1", "belt", [(49.5, 7.9, 41.0), (49.5, 7.9, 35.5)], "vault", "oculist")
    e("m2", "belt", [(49.5, 7.9, 35.5), (49.5, 7.9, 30)], "oculist", "reader")
    e("m3", "belt", [(49.5, 7.9, 30), (49.5, 7.9, 24)], "reader", "lattice")
    e("m4", "chute", [(49.5, 7.9, 24), (49.5, 7.9, 21.6), (48.6, 7.8, 20.2), (46.2, 7.5, 19.2), (43.9, 5.0, 18.2), (42.5, 1.9, 18)], "lattice", "jaw", v=2.2)
    e("vt", "tube", [(53.2, 15.5, 41.4), (54.4, 15.0, 40.6), (54.4, 6.2, 39.0), (54.4, 6.2, 13.6), (52.4, 4.4, 12.2)], "vault", "store", port="desk")
    e("vr", "tube", [(47.8, 15.5, 41.4), (46.4, 13.0, 40.4), (46.4, 5.8, 39.6), (46.4, 5.8, 18.6), (48.4, 4.0, 16.6)], "vault", "resurrector", port="head")
    # ---- flat; small; sorted by a magnet; up in a bucket; and in
    e("f1", "belt", [(42.5, 1.1, 18), (42.5, 1.1, 22.4), (42.5, 7.3, 31.0), (42.5, 7.3, 31.7)], "jaw", "shredder", port="top", v=0.9)
    e("k0", "chute", [(40.4, 1.2, 32.5), (38.6, 0.7, 32.5), (37.2, -0.6, 32.7), (35.6, -3.6, 33.4)], "shredder", "magnet")
    e("k1", "belt", [(31.8, -5.1, 33.5), (28.5, -5.1, 33.5), (28.5, -5.1, 21.0)], "magnet", "elevator")
    e("k2", "lift", [(28, -5.2, 20), (28, 6.2, 20)], "elevator", join="k3")
    e("k3", "chute", [(28, 6.2, 20), (26.4, 3.4, 21.8), (25.4, 0.6, 23.0)], None, "crucible", port="feed")
    e("k4", "tube", [(34, -3.2, 34.8), (36.6, -3.0, 35.4), (36.6, 5.7, 35.4), (36.6, 5.7, 14.6), (37.4, 4.6, 12.4)], "magnet", "store", port="metal")
    # ---- cast, quenched, sent up
    e("n1", "belt", [(33.5, -4.6, 28.2), (33.5, -4.8, 29.6)], "caster", "quench")
    e("n2", "belt", [(35.6, -5.0, 29.5), (37, -5.0, 29.5)], "quench", "hoist")
    e("n3", "lift", [(37, -5.0, 30), (37, 3.6, 30), (38.3, 3.4, 30)], "hoist", join="g")
    # ---- under the hammer, and back on the belt
    e("g2", "belt", [(38.2, 3.3, 17.5), (37.4, 2.6, 17.5), (36.4, 1.3, 17.5)], None, "forge", v=0.8)
    e("g3", "belt", [(35.6, 1.3, 14.9), (36.5, 1.5, 14.5), (38.2, 3.3, 14.5)], "forge", join="g")
    # ---- the box, the stack
    e("q1", "belt", [(49.5, 0.6, 31.6), (49.5, 0.6, 29.4)], "compactor", "stacker")
    e("q2", "belt", [(46.0, 0.9, 21.5), (42.9, 1.1, 21.5)], "stacker", join="f1")
    # ---- what they had on them
    e("t1", "tube", [(7.4, 5.4, 24), (5.4, 5.8, 24.3), (3.2, 5.6, 24.5)], "turnout", "burner")
    e("t2", "tube", [(12.6, 5.4, 23.4), (15.4, 5.7, 23), (15.4, 5.7, 15.4), (16.4, 5.7, 14.5), (39.6, 5.7, 14.5), (40.6, 5.2, 12.6)], "turnout", "store", port="lost")
    # ---- somebody again
    e("p1", "tube", [(41.6, 5.0, 12.6), (42.4, 5.6, 14.4), (46.0, 5.0, 15.2), (47.2, 3.4, 15.6)], "store", "resurrector", port="part")
    for q in L.ed.values():                                    # (how far along the one it runs into)
        if q["join"]:
            q["js"] = round(L.near(q["join"], q["pts"][-1]), 2)
    L.ed["g2"]["fork"] = round(L.near("g", L.ed["g2"]["pts"][0]), 2)
    L.stands_off()
    L.hatch = [(x, 6, z) for x in (46, 47, 48) for z in (32, 33)]

    L.pit = (19, 19, 37, 36, -6)
    L.decks = [(46, 14, 54, 40, 7), (7, 14, 45, 15, 7), (2, 14, 6, 45, 7), (20, 16, 21, 16, 7)]
    # (from the floor up to the bridge; down into the pit)
    L.stairs = [(13 + i, i, 16, 1) for i in range(7)] + [(19, -1 - i, 36 - i, 2) for i in range(6)]
    L.bays["stacker"] = [(47.5 + i, h, 21.5 + j) for h in range(4) for j in range(6) for i in range(7) if not (j >= 5 and 1 <= i <= 3)]
    # where somebody stands who works here: (station, x, h, z, faces)
    L.posts = [("scale", 14, 0, 11, 3), ("rigger", 14, 0, 18, 3), ("strapper", 6, 0, 21, 3), ("turnout", 13, 0, 26, 0), ("bleeder", 13, 0, 31, 0), ("assessor", 13, 0, 36, 0), ("peeler", 13, 0, 42, 0), ("arbiter", 18, 0, 41, 1),
               ("unmaker", 30, 0, 41, 1), ("gutter", 38, 0, 41, 1), ("vault", 52, 7, 39, 3), ("oculist", 52, 7, 33, 3), ("reader", 52, 7, 28, 3), ("lattice", 52, 7, 21, 3), ("jaw", 39, 0, 21, 1), ("shredder", 45, 0, 29, 3),
               ("compactor", 52, 0, 30, 3), ("drop", 52, 7, 32, 3), ("stacker", 45, 0, 25, 1), ("crucible", 17, 0, 25, 1), ("caster", 30, -6, 28, 1), ("magnet", 30, -6, 35, 1), ("forge", 32, 0, 17, 1), ("resurrector", 53, 0, 18, 3), ("mains", 23, 0, 14, 3)]
    L.stops = [(13, 0, 21, 3), (13, 0, 37, 3), (17, 0, 31, 1), (29, 0, 39, 2), (39, 0, 22, 3), (45, 0, 36, 0), (54, 7, 30, 3), (45, 0, 19, 0), (27, 0, 17, 2)]
    L.docks = [(12, 0, 46), (17, 0, 46)]
    return L


LAYOUTS = {}


def _grand():
    from . import grand
    return grand.make()


def get(name):
    if name not in LAYOUTS:
        LAYOUTS[name] = {"big": big, "grand": _grand}[name]()
    return LAYOUTS[name]


__all__ = ["Layout", "Placed", "get", "along", "SIZE", "HULL", "EDGE", "PORTS", "BIG", "YARD", "HR", "HW", "NECK", "turn"]
