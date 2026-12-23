"""The Ways: where the factory's transport runs (docs/factory-design/design/transport.md 3.1, 4; the path rule: ways_path.py).

    place(h) -> plan["ways"]          called after tubes.place(h): a pure function of the finished plan
    prove(sp, way) -> [fault, ...]    every rule of transport.md 3.1 for one way, exact on the cells (the tests call it)
    Space(...)                        what a way must miss: solid cells, devices' bodies, tubes, plaques, heads

A way's swept volume, about the line its trolley runs on (local metres; ENV by method): a rack hangs from 2.15 under the
rail to 0.45 over it, 0.50 to each side.
"""
import math

from .. import kindspec as KS
from .. import ways_path as WP
from ...world import blocks as B
from .graph import RoomIndex
from .grid import UNDEF, AIR

# (half width, from, to) about the rail's line, by method
ENV = {
    "rack": ((0.50, -2.15, 0.45),),
    "rope": ((0.40, -1.6, 0.35),),
    "belt": ((0.45, -0.25, 0.5),),
    "post": ((0.15, -0.15, 0.15),),
    "hoist": ((0.75, 0.0, 0.0),),
    "auger": ((0.45, 0.0, 0.0),),
    "bridge": ((0.35, -0.6, 0.3),),
}
HEAD = {"rack": (2.5, 3.0), "rope": (2.5, 3.0), "belt": (2.4, 2.4), "post": (2.2, 2.2), "bridge": (2.5, 3.0)}
RISE = {"rack": 30.0, "rope": 30.0, "belt": 40.0, "post": 90.0, "hoist": 90.0, "auger": 90.0, "bridge": 0.0, "lane": 0.0}
TUBE_CAR = 0.95                       # the trachea swells to this where the car passes (decisions.md)
TUBE_PAD = 0.1
QUIET = ("night_ward", "choir_crown", "bell_well", "mending_hall", "keepers_hall")       # no way in or through
HUSHED = ("recovery", "shelf_n", "shelf_s")                                             # only k <= 0.4
HUSH_K = 0.4
# bodies that reach past their footprint: (half x/z, from, to) about the anchor cell's floor centre
HULL = {"dynamo": (3.62, -3.05, 4.05), "cradle": (1.3, -3.92, 1.5), "vine": (0.5, -2.72, 1.0), "frame": (0.72, 0.0, 3.1),
        "cocoon": (0.92, 0.0, 2.62), "organ": (0.6, 0.0, 2.6), "loom": (0.96, 0.0, 2.4), "memory": (1.0, 0.0, 2.4),
        "echo": (0.74, 0.0, 2.7), "nexus": (1.0, 0.0, 3.0), "stand": (1.0, 0.0, 3.0)}
NAMED = ("hall", "landing", "quarters", "mezzanine", "throat", "stair", "yard")
PASSAGE = ("corridor", "spoke")
HATCH = {"rack": (1.6, 2.8, 2.25), "rope": (1.2, 2.2, 1.7), "belt": (1.3, 1.0, 0.35), "post": (0.6, 0.6, 0.3)}
#        (the frame: how wide, how high, how far its lower edge lies under the line)
EPS = 1e-6


def plaques(rooms, stairs=()):
    """The browser's plaques (decks.js junctions, the same rule): [centre, (dx, dz)] in local metres."""
    st = {s["id"]: s for s in stairs}
    out = []
    for ka, A in rooms.items():
        if A["kind"] not in NAMED:
            continue
        a = A["box"]
        for kb, C in rooms.items():
            if C["kind"] not in PASSAGE or kb == ka:
                continue
            pt = st.get(ka) if A["kind"] == "stair" else None
            if (C["deck"] not in (pt["from"], pt["to"])) if pt else C["deck"] != A["deck"]:
                continue
            b = C["box"]
            if b[0] > a[3] + 1 or b[3] < a[0] - 1 or b[2] > a[5] + 1 or b[5] < a[2] - 1 or b[1] > a[4] or b[4] < a[1]:
                continue
            mx, mz = (b[0] + b[3] + 1) / 2.0, (b[2] + b[5] + 1) / 2.0
            dx = 1 if mx > a[3] + 1 else -1 if mx < a[0] else 0
            dz = 1 if mz > a[5] + 1 else -1 if mz < a[2] else 0
            if (dx == 0) == (dz == 0):
                continue
            if dx:
                x, z = (a[3] + 1.2 if dx > 0 else a[0] - 0.2), (max(a[2], b[2]) + min(a[5], b[5]) + 1) / 2.0
            else:
                x, z = (max(a[0], b[0]) + min(a[3], b[3]) + 1) / 2.0, (a[5] + 1.2 if dz > 0 else a[2] - 0.2)
            top = min(b[4] + 1, b[1] + 4.2)
            if top - 0.3 < b[1] + 2.2:
                continue
            out.append(((x, top - 0.3, z), (dx, dz)))
    return out


class Space:
    """What stands in the way.  cells: the plan's grid; specs: every placement (built or a growth slot) and the display
    stands; tubes, rooms, stairs, tanks: the plan's.  boxes: [x0, y0, z0, x1, y1, z1, what] in metres."""

    def __init__(self, grid, rooms, specs, tubes, stairs=(), tanks=(), reach=()):
        self.g = grid
        self.levels = {}                                # column -> the feet levels people walk at (the build's walk)
        for x, y, z in reach:
            self.levels.setdefault((x, z), []).append(y)
        self.rooms = rooms
        self.rix = RoomIndex(rooms)
        self.boxes = []
        for s in specs:
            a = s["a"]
            if s.get("fp"):
                f = s["fp"]
                self.boxes.append((f[0], f[1], f[2], f[3] + 1, f[4] + 1, f[5] + 1, s["id"]))
            else:
                self.boxes.append((a[0], a[1], a[2], a[0] + 1, a[1] + 1, a[2] + 1, s["id"]))
            hu = HULL.get(s["kind"])
            if hu:
                x, z = a[0] + 0.5, a[2] + 0.5
                self.boxes.append((x - hu[0], a[1] + hu[1], z - hu[0], x + hu[0], a[1] + hu[2], z + hu[0], s["id"]))
            for c in s.get("parts") or ():
                self.boxes.append((c[0], c[1], c[2], c[0] + 1, c[1] + 1, c[2] + 1, s["id"]))
        for t in tanks:
            b = t["box"]
            self.boxes.append((b[0], b[1], b[2], b[3] + 1, b[4] + 1, b[5] + 1, t["id"]))
        for (p, d) in plaques(rooms, stairs):
            hx, hz = (0.15, 1.0) if d[0] else (1.0, 0.15)
            self.boxes.append((p[0] - hx, p[1] - 0.35, p[2] - hz, p[0] + hx, p[1] + 0.35, p[2] + hz, "plaque"))
        self.near = {}
        for i, b in enumerate(self.boxes):
            for x in range(int(math.floor(b[0])) >> 2, (int(math.floor(b[3])) >> 2) + 1):
                for z in range(int(math.floor(b[2])) >> 2, (int(math.floor(b[5])) >> 2) + 1):
                    self.near.setdefault((x, z), []).append(i)
        self.tubes = []
        for t in tubes:
            r = (TUBE_CAR if t["kind"] == "trachea" else t["r"]) + TUBE_PAD
            for a, b in zip(t["pts"], t["pts"][1:]):
                self.tubes.append((a, b, r, t["id"]))

    def solid(self, x, y, z):
        """Is the cell in the way?  (undefined: the land's rock; a vein lies flat on its wall and is none)"""
        v = self.g.get(x, y, z)
        return v is None or not (v == AIR or v == B.HOLLOW_VEIN)

    def feet(self, x, y, z):
        """The highest feet level at or under the cell (x, y, z) somebody walks at in this column, with nothing solid
        between, or None."""
        f = max((q for q in self.levels.get((x, z), ()) if q <= y), default=None)
        if f is None or any(self.solid(x, q, z) for q in range(f + 1, y)):
            return None
        return f

    def height(self, x, y, z):
        """How high the room round a place is (its box): 3.0 m of headroom in the halls over 7."""
        r = self.rix.room_of((x, y, z))
        b = self.rooms[r]["box"] if r else None
        return (b[4] - b[1] + 1) if b else 0


def _cells(px, pz, tx, tz, hl, hw):
    """The grid columns an oriented rectangle (centre p, unit direction t, half length hl, half width hw) really cuts."""
    ex, ez = abs(tx) * hl + abs(tz) * hw, abs(tz) * hl + abs(tx) * hw
    for x in range(int(math.floor(px - ex + EPS)), int(math.floor(px + ex - EPS)) + 1):
        for z in range(int(math.floor(pz - ez + EPS)), int(math.floor(pz + ez - EPS)) + 1):
            dx, dz = x + 0.5 - px, z + 0.5 - pz
            h = 0.5 * (abs(tx) + abs(tz))
            if abs(dx * tx + dz * tz) < hl + h - EPS and abs(dz * tx - dx * tz) < hw + h - EPS:
                yield x, z


def _box_hit(b, px, pz, tx, tz, hl, hw):
    cx, cz, ax, az = (b[0] + b[3]) / 2.0, (b[2] + b[5]) / 2.0, (b[3] - b[0]) / 2.0, (b[5] - b[2]) / 2.0
    dx, dz = cx - px, cz - pz
    return (abs(dx) < ax + abs(tx) * hl + abs(tz) * hw - EPS and abs(dz) < az + abs(tz) * hl + abs(tx) * hw - EPS
            and abs(dx * tx + dz * tz) < hl + ax * abs(tx) + az * abs(tz) - EPS
            and abs(dz * tx - dx * tz) < hw + ax * abs(tz) + az * abs(tx) - EPS)


def _seg_seg(p, q, a, b):
    """The least distance of two segments in space."""
    d1 = [q[i] - p[i] for i in range(3)]
    d2 = [b[i] - a[i] for i in range(3)]
    r = [p[i] - a[i] for i in range(3)]
    A, E, F = sum(c * c for c in d1), sum(c * c for c in d2), sum(d2[i] * r[i] for i in range(3))
    C = sum(d1[i] * r[i] for i in range(3))
    if A < 1e-12 and E < 1e-12:
        s = t = 0.0
    elif A < 1e-12:
        s, t = 0.0, max(0.0, min(1.0, F / E))
    elif E < 1e-12:
        t, s = 0.0, max(0.0, min(1.0, -C / A))
    else:
        bb = sum(d1[i] * d2[i] for i in range(3))
        den = A * E - bb * bb
        s = max(0.0, min(1.0, (bb * F - C * E) / den)) if den > 1e-12 else 0.0
        t = (bb * s + F) / E
        if t < 0.0:
            t, s = 0.0, max(0.0, min(1.0, -C / A))
        elif t > 1.0:
            t, s = 1.0, max(0.0, min(1.0, (bb - C) / A))
    return math.sqrt(sum((p[i] + d1[i] * s - a[i] - d2[i] * t) ** 2 for i in range(3)))


STEP = 0.25


def sweep(way, path=None):
    """(s, point, horizontal unit direction, half length, y0, y1) of every quarter metre of the way outside the rock - the
    half length and the heights cover the whole quarter metre, whatever its bend or climb."""
    path = path or WP.fillet(way["pts"], way["loop"])
    ln = path["len"]
    n = max(1, int(math.ceil(ln / STEP)))
    ds = ln / n
    rock = way.get("rock") or ()
    last = (1.0, 0.0)
    for i in range(n):
        s = (i + 0.5) * ds
        if any(a + EPS < s < b - EPS or a + EPS < s + ln < b - EPS for a, b in rock):
            continue
        p = WP.at(path, s)
        h = math.hypot(p[3], p[5])
        if h > 0.05:
            last = (p[3] / h, p[5] / h)
        q0, q1 = WP.at(path, s - ds / 2 + 1e-9), WP.at(path, s + ds / 2 - 1e-9)
        yield s, p, last, ds / 2 * h + 0.004, min(q0[1], q1[1], p[1]), max(q0[1], q1[1], p[1])


def prove(sp, way, path=None):
    """Every fault of a way against the rules of transport.md 3.1 (clearance, headroom, climb): [(rule, s, what), ...]."""
    out = []
    m = way["m"]
    env, head = ENV.get(m), HEAD.get(m)
    if env is None:
        return out
    path = path or WP.fillet(way["pts"], way["loop"])
    hang = min(e[1] for e in env)
    climb = math.sin(math.radians(RISE[m])) + 1e-6
    wide = max(e[0] for e in env)
    for s, p, (tx, tz), hl, ya, yb in sweep(way, path):
        if abs(p[4]) > climb:
            out.append(("climb", round(s, 2), round(math.degrees(math.asin(max(-1, min(1, p[4])))), 1)))
        for hw, lo, hi in env:
            y0, y1 = ya + lo, yb + hi
            cy0, cy1 = int(math.floor(y0 + EPS)), int(math.ceil(y1 - EPS)) - 1
            for x, z in _cells(p[0], p[2], tx, tz, hl, hw):
                for y in range(cy0, cy1 + 1):
                    if sp.solid(x, y, z):
                        out.append(("solid", round(s, 2), (x, y, z)))
            seen = set()
            for gx in range(int(math.floor(p[0] - 1)) >> 2, (int(math.floor(p[0] + 1)) >> 2) + 1):
                for gz in range(int(math.floor(p[2] - 1)) >> 2, (int(math.floor(p[2] + 1)) >> 2) + 1):
                    seen.update(sp.near.get((gx, gz), ()))
            for i in seen:
                b = sp.boxes[i]
                if b[1] < y1 - EPS and b[4] > y0 + EPS and _box_hit(b, p[0], p[2], tx, tz, hl, hw):
                    out.append(("body", round(s, 2), b[6]))
            for a, b, r, tid in sp.tubes:
                if min(a[1], b[1]) - r > y1 or max(a[1], b[1]) + r < y0:
                    continue
                if min(a[0], b[0]) - r - 1 > p[0] or max(a[0], b[0]) + r + 1 < p[0] or min(a[2], b[2]) - r - 1 > p[2] \
                        or max(a[2], b[2]) + r + 1 < p[2]:
                    continue
                if _tube_hit(a, b, r, p, tx, tz, hl, hw, y0, y1):
                    out.append(("tube", round(s, 2), tid))
        if head:
            low = ya + hang
            for x, z in _cells(p[0], p[2], tx, tz, hl, wide):
                f = sp.feet(x, int(math.floor(low + EPS)), z)
                if f is not None:
                    need = head[1] if sp.height(x, f, z) > 7 else head[0]
                    if low - f < need - EPS:
                        out.append(("head", round(s, 2), (x, f, z, round(low - f, 2))))
    return out


def _tube_hit(a, b, r, p, tx, tz, hl, hw, y0, y1):
    """Does the capsule (a, b, r) cut the box (centre p, direction t, hl, hw, y0..y1)?  The least distance from the box to
    the capsule's line, found on a fine walk along the line (a box is convex: the distance has one minimum)."""
    def d(q):
        x, y, z = a[0] + (b[0] - a[0]) * q - p[0], a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q - p[2]
        u, w = max(0.0, abs(x * tx + z * tz) - hl), max(0.0, abs(z * tx - x * tz) - hw)
        v = max(0.0, y0 - y, y - y1)
        return u * u + w * w + v * v
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m1, m2 = lo + (hi - lo) / 3.0, hi - (hi - lo) / 3.0
        if d(m1) <= d(m2):
            hi = m2
        else:
            lo = m1
    return d((lo + hi) / 2.0) < r * r - 1e-9


# ------------------------------------------------------------------------------------------------------------ the rock
def bore(sp, way, path=None):
    """The stretches of a way inside the rock: [[s0, s1], ...] - the maximal runs of quarter metres whose swept volume
    touches a solid cell.  prove_rock tells whether each is honest (solid all through but for the faces of its walls)."""
    env = ENV.get(way["m"])
    if env is None:
        return []
    path = path or WP.fillet(way["pts"], way["loop"])
    runs = []
    for s, hit, _full in _touch(sp, way, path, env):
        ds = path["len"] / max(1, int(math.ceil(path["len"] / STEP))) / 2
        if hit:
            if runs and s - ds - runs[-1][1] < 1e-6:
                runs[-1][1] = s + ds
            else:
                runs.append([s - ds, s + ds])
    if way["loop"] and len(runs) > 1 and runs[0][0] < 1e-6 and runs[-1][1] > path["len"] - 1e-6:
        runs[-1][1] = path["len"] + runs[0][1]          # one stretch over the loop's start: s1 > len
        runs.pop(0)
    return [[round(a, 4), round(b, 4)] for a, b in runs]


def _touch(sp, way, path, env):
    solid = sp.solid
    for s, p, (tx, tz), hl, ya, yb in sweep({"rock": (), "m": way["m"]}, path):
        hit, full = False, True
        for hw, lo, hi in env:
            y0, y1 = int(math.floor(ya + lo + EPS)), int(math.ceil(yb + hi - EPS)) - 1
            for x, z in _cells(p[0], p[2], tx, tz, hl, hw):
                for y in range(y0, y1 + 1):
                    if solid(x, y, z):
                        hit = True
                    else:
                        full = False
        yield s, hit, full


FACE = 1.3                                              # how much of a way may stand half in a wall where it enters it


def prove_rock(sp, way, path=None):
    """Every fault of a way's rock stretches and hatches: a stretch solid all through but for its walls' faces; a hatch on
    a flat face of solid cells (1.6 wide and 2.4 high for a rack), met nearly straight on."""
    out = []
    env = ENV.get(way["m"])
    if env is None or not way["rock"]:
        return out
    path = path or WP.fillet(way["pts"], way["loop"])
    ln = path["len"]
    for s, hit, full in _touch(sp, way, path, env):
        if not hit or full:
            continue
        near = min((min(abs(s - a), abs(s - b), abs(s + ln - b), abs(s - ln - a)) for a, b in way["rock"]), default=99.0)
        if near > FACE:
            out.append(("rock", round(s, 2), "open cells in a stretch of rock"))
    need = {"rack": (1.6, 2.4)}.get(way["m"], (0.0, 0.0))
    for q in way["hatch"]:
        (x, y, z), n = q["p"], q["n"]
        p = WP.at(path, q["s"])
        if abs(p[3] * n[0] + p[5] * n[1]) < math.cos(math.radians(25)):
            out.append(("hatch", q["s"], "met aslant"))
        hw = need[0] / 2.0
        y0 = y - q["drop"] + 0.1
        for i in range(7):
            o = -hw + EPS + i * (2 * hw - 2 * EPS) / 6
            for j in range(5):
                yy = y0 + j * need[1] / 4
                cx, cz = x - n[0] * 0.5 + abs(n[1]) * o, z - n[1] * 0.5 + abs(n[0]) * o
                if not sp.solid(int(math.floor(cx)), int(math.floor(yy)), int(math.floor(cz))):
                    out.append(("hatch", q["s"], "not on solid wall at %r" % ((round(cx, 1), round(yy, 1), round(cz, 1)),)))
                    break
    return out


def prove_apart(ways, paths=None):
    """Every place two ways' swept volumes meet outside the rock and inside it: [(way, s, other way, s), ...]."""
    out, cells = [], {}
    for i, w in enumerate(ways):
        env = ENV.get(w["m"])
        if env is None:
            continue
        path = paths[i] if paths else WP.fillet(w["pts"], w["loop"])
        for s, p, t, hl, ya, yb in sweep({"rock": (), "m": w["m"]}, path):
            e = (i, s, p, t, hl, ya, yb, env)
            k = (int(p[0]) >> 1, int(p[2]) >> 1)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for o in cells.get((k[0] + a, k[1] + b), ()):
                        if o[0] != i and _meet(e, o):
                            out.append((w["id"], round(s, 1), ways[o[0]]["id"], round(o[1], 1)))
            cells.setdefault(k, []).append(e)
    return out


def _meet(e, o):
    for hw, lo, hi in e[7]:
        for hw2, lo2, hi2 in o[7]:
            if e[5] + lo < o[6] + hi2 - EPS and o[5] + lo2 < e[6] + hi - EPS and _rects(e[2], e[3], e[4], hw, o[2], o[3], o[4], hw2):
                return True
    return False


def _rects(p, t, hl, hw, q, u, kl, kw):
    dx, dz = q[0] - p[0], q[2] - p[2]
    c, s = abs(t[0] * u[0] + t[1] * u[1]), abs(t[0] * u[1] - t[1] * u[0])
    return (abs(dx * t[0] + dz * t[1]) < hl + kl * c + kw * s - EPS and abs(dz * t[0] - dx * t[1]) < hw + kl * s + kw * c - EPS
            and abs(dx * u[0] + dz * u[1]) < kl + hl * c + hw * s - EPS and abs(dz * u[0] - dx * u[1]) < kw + hl * s + hw * c - EPS)


def hatches(sp, way, path=None):
    """The dark frame at each end of a rock stretch: {"s", "p": the rail's point on the wall's face, "n": [nx, nz] (out of
    the rock, into the hall), "w", "h", "drop": the frame's lower edge under the rail}.  The face is where the middle of a
    rack passing there meets the first solid cell."""
    path = path or WP.fillet(way["pts"], way["loop"])
    env = ENV[way["m"]]
    mid = env[0][1] / 2.0
    w, h, drop = HATCH.get(way["m"], (1.6, 2.8, 2.25))
    out = []
    for a, b in way["rock"]:
        for s0, sgn in ((a, 1), (b, -1)):
            if not way["loop"] and (s0 < 0.01 or s0 > path["len"] - 0.01):
                continue                                # (an open way's end: it stays in the rock)
            s, prev = s0 - sgn * 0.6, None
            for _ in range(60):
                p = WP.at(path, s)
                c = (int(math.floor(p[0])), int(math.floor(p[1] + mid)), int(math.floor(p[2])))
                if sp.solid(*c):
                    break
                prev = c
                s += sgn * 0.05
            t = (p[3] * sgn, p[5] * sgn)                # the way into the rock
            if abs(t[0]) >= abs(t[1]):
                n = [-1 if t[0] > 0 else 1, 0]
                q = [float(c[0] if t[0] > 0 else c[0] + 1), p[1], p[2]]
            else:
                n = [0, -1 if t[1] > 0 else 1]
                q = [p[0], p[1], float(c[2] if t[1] > 0 else c[2] + 1)]
            out.append({"s": round(s % path["len"], 3), "p": [round(v, 3) for v in q], "n": n, "w": w, "h": h, "drop": drop})
    return out


# ------------------------------------------------------------------------------------------------------------- shapes
def rect(x0, z0, x1, z1, y, rc=1.6, ccw=False):
    """A loop round a rectangle, at one height."""
    pts = [[x0, y, z0, rc], [x1, y, z0, rc], [x1, y, z1, rc], [x0, y, z1, rc]]
    return pts[::-1] if ccw else pts


AXC = (30.0, 30.0)
QUARTER = {"e": 0, "s": 1, "w": 2, "n": 3}


def _turn(q, u, w, y):
    """A point of a spoke's frame (u out from the column along it, w across it) at the quarter q."""
    for _ in range(q):
        u, w = -w, u
    return [AXC[0] + u, y, AXC[1] + w]


def _arc(r, y, a, b):
    """The corners of the circle of radius r round the column from angle a to b > a (arcs under 80 degrees)."""
    n = max(1, int(math.ceil((b - a) / 1.4)))
    h = (b - a) / n / 2
    out = []
    for k in range(n):
        m = a + h * (2 * k + 1)
        out.append([AXC[0] + r / math.cos(h) * math.cos(m), y, AXC[1] + r / math.cos(h) * math.sin(m), r])
    return out


def _duck(r, y, dodge):
    """(the angle the lane leaves the circle at, the angle it is back at, the corners between)."""
    spoke, side, off, rho, y1 = dodge
    q = QUARTER[spoke]
    e = 1.0                                             # the turn into the wall begins this far before the hatch's line
    ph = 0.0
    for _ in range(60):                                 # the circle's tangent point whose tangent meets w = -off after e
        ph = -math.asin(min(1.0, (off + e * math.cos(ph)) / r))
    u = r * math.cos(ph) - e * math.sin(ph)
    th = math.acos(max(-1.0, min(1.0, -math.sin(ph) * side)))
    rc = e / math.tan(th / 2.0)
    half = [(u, -off, y, rc)]
    flat = 2.2                                          # half the spoke's width and a little: over it the way runs level
    run = (y1 - y) / math.tan(math.radians(29.0))
    if off - 1.0 - flat >= run:                         # there is room to climb along the crossing
        half += [(rho, -off, y, 1.0), (rho, -flat - run, y, 1.0), (rho, -flat, y1, 1.0)]
    else:                                               # a narrow one: it climbs on the way in, then crosses
        u0 = r + 3.4 * side
        half += [(u0, -off, y, 1.0), (u0 + side * run, -off, y1, 1.0), (rho, -off, y1, 1.0)]
    full = half + [(a, -b, c, d) for a, b, c, d in reversed(half)]
    return q * math.pi / 2 + ph, q * math.pi / 2 - ph, [_turn(q, a, b, c) + [d] for a, b, c, d in full]


def lane(r, y, dodges, a=None, b=None):
    """A lane of the Long Throat, clockwise from above (east, south, west, north): the circle of radius r round the column at
    height y - whole, or from angle a to b.  Where mains hang through the ring along a spoke it ducks into the rock
    (`dodges`: (spoke, side, off, rho, y1) - it leaves by a hatch `off` metres before the spoke's axis through the ring's
    outer (side 1) or inner (-1) wall, climbs to y1, crosses over the spoke's roof rho metres from the column's axis and
    comes back the same way on the other side)."""
    tau = 2 * math.pi
    cuts = []
    for d in dodges:
        p, q, c = _duck(r, y, d)
        while a is not None and p < a:
            p, q = p + tau, q + tau
        cuts.append((p, q, c))
    cuts.sort(key=lambda c: c[0])
    pts = []
    if a is not None:
        for p, q, c in cuts:
            pts += _arc(r, y, a, p) + c
            a = q
        return pts + _arc(r, y, a, b)
    if not cuts:
        return [[AXC[0] + r * i, y, AXC[1] + r * j, r] for i, j in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    for i, (_p, q, c) in enumerate(cuts):
        n = cuts[(i + 1) % len(cuts)][0]
        pts += c + _arc(r, y, q, n if n > q else n + tau)
    return pts


def horseshoe(r0, r1, y, d0, d1, a, b):
    """Both lanes of the Long Throat as one way where the ring itself is barred: out along r0 from angle a to b, a turn in
    the open round a wheel, and back along r1."""
    w = (r0 - r1) / 2.0

    def end(r, t, sgn):                                 # the turn's corner: w past the lane's end along its tangent
        return [AXC[0] + r * math.cos(t) - sgn * w * math.sin(t), y, AXC[1] + r * math.sin(t) + sgn * w * math.cos(t), w]
    return (lane(r0, y, d0, a, b) + [end(r0, b, 1), end(r1, b, 1)] + lane(r1, y, d1, a, b)[::-1]
            + [end(r1, a, -1), end(r0, a, -1)])


# ----------------------------------------------------------------------------------------------------------- the goods
GOODS = ("gems", "geodes", "plates", "silk", "lumen", "serum", "ichor", "haem", "bloom", "salt", "resin", "designs", "clotsilk",
         "gel", "medicine", "food", "tools", "crowns", "hoard", "water")
SERVED = tuple(g for g in GOODS if g not in ("water", "hoard"))
ARM = {"haem": "pump", "ichor": "pump", "gel": "pump", "salt": "chute", "resin": "chute", "silk": "hook", "clotsilk": "hook",
       "bloom": "hook", "serum": "hook"}                # (every other: the claw)
REACH = 7.0                                             # a station's arm reaches this far from the rail (over the floor)


UNSERVED = ("throatway", "rest", "vigil", "vine")       # what they use comes by the mains, the Wrights or the Keepers


def goods_of(kind):
    """(what a kind makes, what it eats) of the things a way can carry, from its registry row."""
    if kind in UNSERVED:
        return [], []
    try:
        s = KS.spec(kind)
    except KeyError:
        return [], []
    mk, eat, tray = _f(s, "makes"), _f(s, "eats"), _f(s, "tray")
    out = [g for g in SERVED if g in mk or (g in tray and g not in eat)]
    return out, [g for g in SERVED if g in eat and g not in mk]


def _f(s, name):
    v = s.get(name) if isinstance(s, dict) else getattr(s, name, None)
    return v or {}


def tray_point(d):
    """Where an arm takes from or gives to a device: over its tray's side - between its anchor and its stand, at a hand's
    height (the browser's own table knows the models better: ways4)."""
    a, st = d["a"], d["stand"]
    y = min(a[1], st[1]) + 1.2
    return [round((a[0] + st[0] + 1) / 2.0, 2), round(y, 2), round((a[2] + st[2] + 1) / 2.0, 2)]


def in_rock(way, s, ln):
    return any(a <= s <= b or a <= s + ln <= b for a, b in way["rock"])


def stations(ways, devices, rooms):
    """A station on the nearest way for every built device of the halls the ways serve that makes or eats something they
    carry.  ways: [(way, path, the rooms it serves)]."""
    n = {}
    for d in devices:
        mk, eat = goods_of(d["kind"])
        if not mk and not eat or d.get("hall") is None:
            continue
        p = tray_point(d)
        best = None
        for w, path, halls in ways:
            if d["hall"] not in halls:
                continue
            m = max(1, int(path["len"] * 2))
            for i in range(m):
                s = (i + 0.5) * path["len"] / m
                q = WP.at(path, s)
                e = math.hypot(q[0] - p[0], q[2] - p[2])
                if (best is None or e < best[0] - 1e-9) and not in_rock(w, s, path["len"]):
                    best = (e, s, w)
        if best is None or best[0] > REACH:
            continue
        e, s, w = best
        res = mk + eat
        n[w["id"]] = n.get(w["id"], 0) + 1
        w["st"].append({"id": "%s/%d" % (w["id"], n[w["id"]]), "s": round(s, 3), "dev": d["id"],
                        "do": "both" if mk and eat else "load" if mk else "drop", "res": res, "p": p,
                        "stand": list(d["stand"]), "arm": ARM.get(res[0], "claw")})


def mixed(base, sts):
    """A way's goods: what its halls live on (base weights) and one more for every station that gives or takes it."""
    w = {r: a for r, a in base}
    for s in sts:
        for r in s["res"]:
            w[r] = w.get(r, 0) + 1
    return [[r, w[r]] for r in GOODS if w.get(r)]


# --------------------------------------------------------------------------------------------------------- the network
F1, F2, F3 = -14, -25, -36
R_OUT, R_BACK, RING_Y = 28.55, 27.45, 5.5
WHEEL_GAP = 3.0 / 28.0                                  # from the gap's middle to where a wheel begins, radians
OVER = 7.25                                             # a rail this high over the feet clears a spoke's roof


def _halls(h):
    """[(id, method, deck, loop, pts, k, base mix, the halls it serves), ...] in plan order."""
    R = h.rooms
    out = []
    tubes = {t["id"] for t in h.tubes}

    def way(wid, m, deck, pts, k, mix, halls, loop=True):
        out.append((wid, m, deck, loop, pts, k, mix, halls))

    # the Long Throat: two lanes a deck, ducking into the rock where the mains hang through the ring
    y = F2 + RING_Y
    o = [("e", 1, 7.0, 31.0, F2 + OVER), ("n", -1, 3.5, 21.3, F2 + OVER)]
    b = [("e", -1, 7.0, 23.4, F2 + OVER), ("n", -1, 7.0, 20.0, F2 + OVER)]
    mix = [["haem", 4], ["ichor", 2], ["serum", 2], ["clotsilk", 2], ["gel", 2], ["medicine", 1], ["resin", 1]]
    gap = math.radians(90)                              # between the two return wheels the capsules' branch goes by
    way("d2.ring", "rack", 2, horseshoe(R_OUT, R_BACK, y, o, b, gap + WHEEL_GAP, gap + 2 * math.pi - WHEEL_GAP), 0.9, mix,
        ("throat_d2",))
    # deck 3: the sap and the water main bar the ring in the west: the two lanes are one way, turning before the one and
    # behind the other
    y = F3 + RING_Y
    o = [("e", 1, 7.0, 31.0, F3 + OVER)]
    b = [("e", -1, 7.0, 23.4, F3 + OVER)]
    mix = [["plates", 4], ["lumen", 3], ["silk", 2], ["salt", 2], ["gel", 2], ["geodes", 1], ["crowns", 1]]
    way("d3.ring", "rack", 3, horseshoe(R_OUT, R_BACK, y, o, b, math.radians(185.5), math.radians(509.0)), 0.9, mix, ("throat_d3",))
    # one loop a hall
    b_ = R["sanguine"]["box"]
    zh = (b_[2] + b_[5]) // 2                           # the haem main leaves the hall here, falling westward
    z = zh + 0.5 + (29 - zh) / 6.0                      # and crosses x 73 here: the east side dives under it
    y0, y1, z0, z1 = F2 + 8.9, F2 + 6.7, 13, b_[5] - 4
    run = (y0 - y1) / math.tan(math.radians(28))
    yw = F2 + 9.35                                      # the west side runs over it
    way("d2.sanguine", "rack", 2, [[69, yw, z0, 1.6], [73, y0, z0, 1.6], [73, y0, z - 1.8 - run, 1.5], [73, y1, z - 1.8, 1.5],
                                   [73, y1, z + 1.8, 1.5], [73, y0, z + 1.8 + run, 1.5], [73, y0, z1, 1.6], [69, yw, z1, 1.6]],
        0.9, [["haem", 5], ["gems", 2], ["clotsilk", 2], ["salt", 1]], ("sanguine",))
    b_ = R["recovery"]["box"]
    way("d2.recovery", "rack", 2, rect(b_[0] + 2, b_[2] + 4, b_[3] - 1, b_[5] - (4 if h.size == "small" else 2), F2 + 7.35), 0.35,
        [["gel", 4], ["medicine", 3], ["haem", 2], ["food", 1]], ("recovery",))
    if "root_hall" in R:
        rx = -25 if h.size == "large" else -22
        pts = rect(rx, 17 if h.size == "large" else 19, -2, 42 if h.size == "large" else 41, F2 + 6.3)
    else:
        pts = rect(-15, 19, -2, 41, F2 + 6.4)
    way("d2.warm", "rack", 2, pts, 0.8, [["serum", 4], ["bloom", 2], ["resin", 2]], ("warm_gallery", "root_hall"))
    b_ = R["loom_hall"]["box"]
    way("d3.loom", "rack", 3, rect(b_[0] + 2, b_[2] + 3, b_[3] - 1, -7, F3 + 6.5), 1.0,
        [["plates", 5], ["silk", 4], ["lumen", 2], ["crowns", 1]], ("loom_hall",))
    b_ = R["coil_hall"]["box"]
    way("d3.coil", "rack", 3, rect(75, 17, 80, 34, F3 + 6.0) if h.size == "small" else rect(78, 6, 83, 42, F3 + 7.0), 1.0,
        [["lumen", 5], ["salt", 3]], ("coil_hall",))
    b_ = R["well_hall"]["box"]
    way("d3.well", "rack", 3, rect(b_[0] + 2, b_[2] + 2, b_[3] - 6, b_[5] - 1, F3 + 6.6), 0.8,
        [["water", 3], ["salt", 3], ["gel", 2], ["resin", 1]], ("well_hall",))
    way("d1.fold", "rack", 1, rect(48, 4, 52, 19, F1 + 6.5), 0.8, [["hoard", 4], ["tools", 2], ["food", 2], ["designs", 1]], ("atelier",))
    b_ = R["racks"]["box"]
    way("d1.racks", "rack", 1, rect(b_[0] - 3, 13, b_[3] - 1, 20, F1 + 5.0), 0.7, [["food", 3], ["medicine", 2], ["gel", 2]],
        ("racks",))
    return out


def wheels(path):
    """The return wheels of a loop that turns back on itself: [x, y, z, r] of every half circle (two quarter arcs with
    nothing between) - the toothed wheel the rail is laid round."""
    arcs = [g for g in path["seg"] if g["L"] > 0.02]
    out = []
    for a, b in zip(arcs, arcs[1:] + arcs[:1]):
        if 0.0 < a["r"] < 2.0 and abs(a["r"] - b["r"]) < 0.02:
            c = [WP.at(path, a["s0"] + 1e-9), WP.at(path, b["s0"] + b["L"] - 1e-9)]
            if c[0][3] * c[1][3] + c[0][5] * c[1][5] > -0.99:
                continue
            out.append([round((c[0][i] + c[1][i]) / 2.0, 3) for i in range(3)] + [round(a["r"], 3)])
    return out


def _open_start(path, way):
    """(which corner comes next, a point) in the middle of a loop's longest straight stretch outside the rock: where such a
    loop begins when its own start lies in the rock.  (None: it has none.)"""
    best, corner = (0.0, 0, None), 0
    free = [(0.0, path["len"])]
    for a, b in way["rock"]:
        for c, d in ((a, b), (a - path["len"], b - path["len"])):
            free = [e for u, v in free for e in ((u, min(v, c)), (max(u, d), v)) if e[1] - e[0] > 0.5]
    for g in path["seg"]:
        if g["r"] != 0.0:
            corner += 1
            continue
        for u, v in free:
            u, v = max(u, g["s0"]), min(v, g["s0"] + g["L"])
            if v - u > best[0] + 1e-9:
                best = (v - u, corner + 1, WP.at(path, (u + v) / 2.0)[:3])
    return best[1] % len(way["pts"]), best[2]


def world_msg(ways, to_pt, dev_id, k3):
    """The plan message's `ways`: each way in world coordinates.  to_pt((x, y, z)): a local point -> world, exact to the
    millimetre (a hive turns by quarters: the path's rule and its length stay the same); dev_id: a device's world id; k3: a
    cell -> world."""
    def pt(q):
        return [round(v, 3) for v in to_pt(q)]
    out = []
    o = to_pt((0.0, 0.0, 0.0))
    for w in ways or ():
        e = {k: w[k] for k in ("id", "m", "deck", "decks", "loop", "len", "pitch", "slots", "rock", "mix", "k")}
        e["pts"] = [pt(p) + [p[3]] for p in w["pts"]]
        e["wheels"] = [pt(q) + [q[3]] for q in w.get("wheels") or ()]
        e["hatch"] = []
        for q in w.get("hatch") or ():
            n = to_pt((float(q["n"][0]), 0.0, float(q["n"][1])))
            e["hatch"].append(dict(q, p=pt(q["p"]), n=[int(round(n[0] - o[0])), int(round(n[2] - o[2]))]))
        e["st"] = [dict(t, dev=dev_id(t["dev"]) if t["dev"] else None, p=pt(t["p"]),
                        stand=k3(t["stand"]) if t["stand"] else None) for t in w["st"]]
        out.append(e)
    return out


def place(h):
    """plan["ways"] (transport.md 3.1; the module's docstring)."""
    sp = Space(h.g, h.rooms, h.specs + [d for d in h.devices if not d.get("parts")], h.tubes, h.stairs, h.tanks, h.reach)
    done, out = [], []
    for wid, m, deck, loop, pts, k, mix, halls in _halls(h):
        pts = [[round(p[0], 3), round(p[1], 3), round(p[2], 3), round(p[3], 3)] for p in pts]
        path = WP.fillet(pts, loop)
        n, pitch = WP.slots(path["len"], WP.SLOT_KINDS[m])
        w = {"id": wid, "m": m, "deck": deck, "decks": [deck], "loop": loop, "pts": pts, "len": path["len"], "pitch": pitch,
             "slots": n, "rock": [], "hatch": [], "wheels": [], "mix": mix, "st": [], "k": k}
        w["rock"] = bore(sp, w, path)
        if loop and w["rock"] and w["rock"][-1][1] > path["len"]:       # (its start lies in the rock: begin in a hall)
            i, q = _open_start(path, w)
            if q is not None:
                w["pts"] = pts = [[round(v, 3) for v in q] + [0.0]] + pts[i:] + pts[:i]
                path = WP.fillet(pts, loop)
                w["len"] = path["len"]
                w["rock"] = bore(sp, w, path)
        w["hatch"] = hatches(sp, w, path) if w["rock"] else []
        w["wheels"] = wheels(path) if ".ring" in wid else []
        out.append(w)
        done.append((w, path, halls))
    stations(done, h.devices, h.rooms)
    for w in out:
        w["st"].sort(key=lambda s: s["s"])
        w["mix"] = mixed(w["mix"], w["st"])
    h.ways, h.way_space = out, sp
    return out
