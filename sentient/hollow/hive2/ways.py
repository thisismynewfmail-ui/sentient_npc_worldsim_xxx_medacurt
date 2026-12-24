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
from .yard import TOP as TOP_YARD
from . import common as C

# (half width, from, to) about the rail's line, by method
ENV = {
    "rack": ((0.50, -2.15, 0.45),),
    "rope": ((0.40, -1.6, 0.35),),
    "belt": ((0.45, -0.25, 0.5),),
    "post": ((0.15, -0.15, 0.15),),
    "hoist": ((0.60, -0.5, 0.5),),
    "auger": ((0.45, -0.1, 0.1),),
    "lane": ((0.60, 0.05, 1.9),),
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
HATCH = {"rack": (1.6, 2.8, 2.25), "rope": (1.2, 2.2, 1.7), "belt": (1.3, 1.0, 0.35), "post": (0.6, 0.6, 0.3),
         "hoist": (1.6, 1.6, 0.8)}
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
        self.reach, self._levels = reach, None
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

    @property
    def levels(self):
        """column -> the feet levels people walk at (the build's walk; the proofs' alone: made when first asked for)."""
        if self._levels is None:
            self._levels = {}
            for x, y, z in self.reach:
                self._levels.setdefault((x, z), []).append(y)
        return self._levels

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


def env_of(way):
    """A way's own envelope: ENV by its method; a bridge crane's girder spans the hall (`span`: half its length)."""
    env = ENV.get(way["m"])
    if way.get("span"):
        env = tuple((way["span"], lo, hi) for _hw, lo, hi in env)
    return env


def sweep(way, path=None):
    """(s, point, horizontal unit direction, half length, y0, y1) of every quarter metre of the way outside the rock - the
    half length and the heights cover the whole quarter metre, whatever its bend or climb."""
    path = path or WP.fillet(way["pts"], way["loop"])
    ln = path["len"]
    n = max(1, int(math.ceil(ln / STEP)))
    ds = ln / n
    rock = way.get("rock") or ()
    last = (1.0, 0.0)
    thick = max(e[0] for e in ENV[way["m"]])
    level = all(q[1] == way["pts"][0][1] for q in way["pts"]) if "pts" in way else False
    for i in range(n):
        s = (i + 0.5) * ds
        if any(a + EPS < s < b - EPS or a + EPS < s + ln < b - EPS for a, b in rock):
            continue
        p = WP.at(path, s)
        h = math.hypot(p[3], p[5])
        if h > 0.05:
            last = (p[3] / h, p[5] / h)
        if h < 0.3 and thick:                           # (upright: what hangs on it is as deep as it is wide)
            q0, q1 = WP.at(path, s - ds / 2 + 1e-9), WP.at(path, s + ds / 2 - 1e-9)
            yield s, p, last, thick, min(q0[1], q1[1]), max(q0[1], q1[1])
            continue
        if level:
            yield s, p, last, ds / 2 * h + 0.004, p[1], p[1]
            continue
        q0, q1 = WP.at(path, s - ds / 2 + 1e-9), WP.at(path, s + ds / 2 - 1e-9)
        yield s, p, last, ds / 2 * h + 0.004, min(q0[1], q1[1], p[1]), max(q0[1], q1[1], p[1])


def prove(sp, way, path=None):
    """Every fault of a way against the rules of transport.md 3.1 (clearance, headroom, climb): [(rule, s, what), ...].
    (`own`: the kind of machine whose body the way itself is a part of.)"""
    out = []
    m = way["m"]
    env, head = env_of(way), HEAD.get(m)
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
            for gx in range(int(math.floor(p[0] - wide - 0.5)) >> 2, (int(math.floor(p[0] + wide + 0.5)) >> 2) + 1):
                for gz in range(int(math.floor(p[2] - wide - 0.5)) >> 2, (int(math.floor(p[2] + wide + 0.5)) >> 2) + 1):
                    seen.update(sp.near.get((gx, gz), ()))
            for i in seen:
                b = sp.boxes[i]
                if way.get("own") and b[6].split(":")[-2 if b[6][-1:].isdigit() else -1] == way["own"]:
                    continue
                if b[1] < y1 - EPS and b[4] > y0 + EPS and _box_hit(b, p[0], p[2], tx, tz, hl, hw):
                    out.append(("body", round(s, 2), b[6]))
            for a, b, r, tid in sp.tubes:
                if min(a[1], b[1]) - r > y1 or max(a[1], b[1]) + r < y0:
                    continue
                if min(a[0], b[0]) - r - wide - 0.5 > p[0] or max(a[0], b[0]) + r + wide + 0.5 < p[0] or min(a[2], b[2]) - r - wide - 0.5 > p[2] \
                        or max(a[2], b[2]) + r + wide + 0.5 < p[2]:
                    continue
                if _tube_hit(a, b, r, p, tx, tz, hl, hw, y0, y1):
                    out.append(("tube", round(s, 2), tid))
        if head and abs(p[4]) < 0.7:                    # (an upright pipe on a wall comes down to the hand)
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
    env = env_of(way)
    if env is None:
        return []
    path = path or WP.fillet(way["pts"], way["loop"])
    runs, cut, solid = [], {}, sp.solid
    ds = path["len"] / max(1, int(math.ceil(path["len"] / STEP))) / 2
    for s, p, (tx, tz), hl, ya, yb in sweep({"rock": (), "m": way["m"], "pts": way["pts"]}, path):
        hit = False
        for hw, lo, hi in env:
            y0, y1 = int(math.floor(ya + lo + EPS)), int(math.ceil(yb + hi - EPS)) - 1
            for x, z in _cells(p[0], p[2], tx, tz, hl, hw):
                q = cut.get((x, z, y0, y1))             # (a column of cells is asked for a few times running)
                if q is None:
                    q = cut[(x, z, y0, y1)] = any(solid(x, y, z) for y in range(y0, y1 + 1))
                if q:
                    hit = True
                    break
            if hit:
                break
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
    for s, p, (tx, tz), hl, ya, yb in sweep(dict(way, rock=()), path):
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
    env = env_of(way)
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
        if n == [0, 0]:
            continue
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


SELF = 7.0


def prove_apart(ways, paths=None):
    """Every place two ways' swept volumes meet outside the rock and inside it, or two stretches of one way (further than two
    turns of a wheel apart along it): [(way, s, other way, s), ...]."""
    out, cells = [], {}
    for i, w in sorted(enumerate(ways), key=lambda e: e[1].get("span") or 0.0):       # (the wide ones last)
        env = env_of(w)
        if env is None:
            continue
        path = paths[i] if paths else WP.fillet(w["pts"], w["loop"])
        for s, p, t, hl, ya, yb in sweep(dict(w, rock=()), path):
            e = (i, s, p, t, hl, ya, yb, env)
            k = (int(math.floor(p[0])) >> 1, int(math.floor(p[2])) >> 1)
            n = 1 + int(max(q[0] for q in env))
            for a in range(-n, n + 1):
                for b in range(-n, n + 1):
                    for o in cells.get((k[0] + a, k[1] + b), ()):
                        if o[0] == i:
                            d = abs(o[1] - s)
                            if (min(d, path["len"] - d) if w["loop"] else d) < SELF:
                                continue
                        if _meet(e, o):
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
    env = env_of(way)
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
            if abs(p[4]) > 0.7:                         # a slot in a ceiling or a floor: n is none, `up` tells which
                up = p[4] * sgn > 0
                c = (c[0], int(math.floor(p[1])), c[2])
                while up and not sp.solid(*c):
                    c = (c[0], c[1] + 1, c[2])
                while up and sp.solid(c[0], c[1] - 1, c[2]):
                    c = (c[0], c[1] - 1, c[2])
                out.append({"s": round(s % path["len"], 3), "p": [round(p[0], 3), float(c[1] if up else c[1] + 1), round(p[2], 3)],
                            "n": [0, 0], "up": -1 if up else 1, "w": w, "h": w, "drop": w / 2.0})
                continue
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


def _turn(q, u, w, y):
    """A point of a spoke's frame (u out from the column along it, w across it) at the quarter q."""
    for _ in range(q):
        u, w = -w, u
    return [AXC[0] + u, y, AXC[1] + w]


def _arc(r, y, a, b, bend=None):
    """The corners of the circle of radius r round the column from angle a to b > a (arcs under 80 degrees); where the Long
    Throat winds (bend: (the diagonal it winds on in degrees, (radius, bearing) -> radius there)) a corner every few degrees."""
    if bend:
        d = math.radians(bend[0])
        while d - math.pi / 4 >= b:
            d -= 2 * math.pi
        while d + math.pi / 4 <= a:
            d += 2 * math.pi
        u, v = max(a, d - math.pi / 4), min(b, d + math.pi / 4)
        if v - u > 1e-6:
            n = max(2, int(math.ceil((v - u) / math.radians(3.0))))
            mid = []
            for k in range(n + 1):
                m = u + (v - u) * k / n
                q = bend[1](r, math.degrees(m) % 360.0)
                mid.append([AXC[0] + q * math.cos(m), y, AXC[1] + q * math.sin(m), r if 0 < k < n else 0.0])
            return (_arc(r, y, a, u) if u - a > 1e-6 else []) + mid + (_arc(r, y, v, b, bend) if b - v > 1e-6 else [])
    n = max(1, int(math.ceil((b - a) / 1.4)))
    h = (b - a) / n / 2
    out = []
    for k in range(n):
        m = a + h * (2 * k + 1)
        out.append([AXC[0] + r / math.cos(h) * math.cos(m), y, AXC[1] + r / math.cos(h) * math.sin(m), r])
    return out


def _duck(r, y, dodge, bend=None):
    """(the angle the lane leaves the circle at, the angle it is back at, the corners between)."""
    q, side, off0, rho, y1, wound = dodge               # (q: 0 east, 1 south, 2 west, 3 north)
    ends, sides = [], []
    for w in (-1, 1):                                   # (either side by itself: the Throat may wind at one)
        rr, off, e = r, off0, 1.0                       # (e: the turn into the wall begins this far before the hatch's line)
        if bend:
            at = 90.0 * q + w * math.degrees(math.asin(min(1.0, off / r)))
            if abs((at - bend[0] + 180.0) % 360.0 - 180.0) < 45.0:
                rr = bend[1](r, at % 360.0)
                off, e = wound, 0.5
        ph = 0.0
        for _ in range(60):                             # the circle's tangent point whose tangent meets w = -off after e
            ph = -math.asin(min(1.0, (off + e * math.cos(ph)) / rr))
        u = rr * math.cos(ph) - e * math.sin(ph)
        th = math.acos(max(-1.0, min(1.0, -math.sin(ph) * side)))
        half = [(u, -off, y, e / math.tan(th / 2.0))]
        flat = 2.2                                      # half the spoke's width and a little: over it the way runs level
        run = (y1 - y) / math.tan(math.radians(29.0))
        if off - 1.0 - flat >= run:                     # there is room to climb along the crossing
            half += [(rho, -off, y, 1.0), (rho, -flat - run, y, 1.0), (rho, -flat, y1, 1.0)]
        else:                                           # a narrow one: it climbs on the way in, then crosses
            u0 = rr + 3.4 * side
            half += [(u0, -off, y, 1.0), (u0 + side * run, -off, y1, 1.0), (rho, -off, y1, 1.0)]
        ends.append(q * math.pi / 2 + (ph if w < 0 else -ph))
        sides.append(half)
    full = sides[0] + [(a, -b, c, d) for a, b, c, d in reversed(sides[1])]
    return ends[0], ends[1], [_turn(q, a, b, c) + [d] for a, b, c, d in full]


def lane(r, y, dodges, a=None, b=None, bend=None):
    """A lane of the Long Throat, clockwise from above (east, south, west, north): the circle of radius r round the column at
    height y - whole, or from angle a to b.  Where mains hang through the ring along a spoke it ducks into the rock
    (`dodges`: (spoke, side, off, rho, y1, wound) - it leaves by a hatch `off` metres before the spoke's axis (`wound`: on a
    side where the Throat winds, whose wall stands otherwise there) through the ring's
    outer (side 1) or inner (-1) wall, climbs to y1, crosses over the spoke's roof rho metres from the column's axis and
    comes back the same way on the other side)."""
    tau = 2 * math.pi
    cuts = []
    for d in dodges:
        p, q, c = _duck(r, y, d, bend)
        while a is not None and p < a:
            p, q = p + tau, q + tau
        cuts.append((p, q, c))
    cuts.sort(key=lambda c: c[0])
    pts = []
    if a is not None:
        for p, q, c in cuts:
            pts += _arc(r, y, a, p, bend) + c
            a = q
        return pts + _arc(r, y, a, b, bend)
    if not cuts and bend:
        a = math.radians(bend[0]) + math.pi / 4
        return _arc(r, y, a, a + 2 * math.pi, bend)
    if not cuts:
        return [[AXC[0] + r * i, y, AXC[1] + r * j, r] for i, j in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
    for i, (_p, q, c) in enumerate(cuts):
        n = cuts[(i + 1) % len(cuts)][0]
        pts += c + _arc(r, y, q, n if n > q else n + tau, bend)
    return pts


def horseshoe(r0, r1, y, d0, d1, a, b, bend=None):
    """Both lanes of the Long Throat as one way where the ring itself is barred: out along r0 from angle a to b, a turn in
    the open round a wheel, and back along r1."""
    w = (r0 - r1) / 2.0

    def end(r, t, sgn):                                 # the turn's corner: w past the lane's end along its tangent
        if bend and abs((math.degrees(t) - bend[0] + 180.0) % 360.0 - 180.0) < 45.0:
            r = bend[1](r, math.degrees(t) % 360.0)
        return [AXC[0] + r * math.cos(t) - sgn * w * math.sin(t), y, AXC[1] + r * math.sin(t) + sgn * w * math.cos(t), w]
    return (lane(r0, y, d0, a, b, bend) + [end(r0, b, 1), end(r1, b, 1)] + lane(r1, y, d1, a, b, bend)[::-1]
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
    return any(a <= s <= b or way["loop"] and a <= s + ln <= b for a, b in way["rock"])


MINOR = ("post", "auger", "lane", "bridge")             # they serve what no rail, belt or rope reaches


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
            if d["hall"] not in halls or best is not None and best[0] <= REACH and w["m"] in MINOR:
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


def _winding(h, deck):
    """What bends a lane of a deck's Long Throat (_arc), or None where the ring is round."""
    at = (h.form("meander") or {}).get(deck)
    if at is None:
        return None

    def wind(r, b):                                     # (aslant, the lanes stand further apart along the radius: as far across)
        slope = (C.bend(h, deck, b + 1.0) - C.bend(h, deck, b - 1.0)) / math.radians(2.0) / 28.0
        return 28.0 + C.bend(h, deck, b) + (r - 28.0) * math.hypot(1.0, slope)
    return at, wind


def _crossing(h, tid, feet):
    """The bearing (degrees) a main crosses the Long Throat at, or None."""
    for t in h.tubes:
        if t["id"] == tid:
            for a, b in zip(t["pts"], t["pts"][1:]):
                r0, r1 = (math.hypot(p[0] - AXC[0], p[2] - AXC[1]) for p in (a, b))
                if (r0 - 28.0) * (r1 - 28.0) < 0 and feet + 2 < (a[1] + b[1]) / 2 < feet + 8:
                    q = (28.0 - r0) / (r1 - r0)
                    return math.degrees(math.atan2(a[2] + (b[2] - a[2]) * q - AXC[1], a[0] + (b[0] - a[0]) * q - AXC[0])) % 360.0
    return None


def _own(fr, X, Z):
    """A plan's point in a frame's own coordinates (Turned.own is for cells)."""
    x, z = fr.own(X - 0.5, Z - 0.5)
    return x + 0.5, z + 0.5


def _mains_at(h, fr, x, ids, wide=0.5):
    """Where the mains cross the line x of a frame, as far as something `wide` to each side of it goes: (the least z, the
    greatest, the lowest underside), or None."""
    out = []
    for t in h.tubes:
        if t["id"] not in ids:
            continue
        q = [(*_own(fr, p[0], p[2]), p[1]) for p in t["pts"]]
        for a, b in zip(q, q[1:]):
            for e in (x - wide, x, x + wide):
                if (a[0] - e) * (b[0] - e) < 0:
                    u = (e - a[0]) / (b[0] - a[0])
                    out.append((a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u - t["r"] - TUBE_PAD))
    return (min(o[0] for o in out), max(o[0] for o in out), min(o[1] for o in out)) if out else None


def _dive(x, za, zb, main, hi, over, rc=1.6, flat=1.8):
    """One side of a loop, at x from za to zb (either way), that dives from height hi under a main (_mains_at): what stands
    `over` the rail passes a hand's breadth under it."""
    if main is None:
        return [[x, hi, za, rc], [x, hi, zb, rc]]
    d = 1.0 if zb > za else -1.0
    lo = math.floor((main[2] - over - 0.03) * 100) / 100.0
    z0, z1 = (main[0], main[1]) if d > 0 else (main[1], main[0])
    run = (hi - lo) / math.tan(math.radians(28)) + flat
    out = [[x, hi, za, rc], [x, hi, z0 - d * run, 1.5], [x, lo, z0 - d * flat, 1.5], [x, lo, z1 + d * flat, 1.5],
           [x, hi, z1 + d * run, 1.5], [x, hi, zb, rc]]
    if (z0 - d * run - za) * d < rc + 0.1:              # (no room to come down between the corner and the main)
        out[0:3] = [[x, lo, za, rc]]
    if (zb - z1 - d * run) * d < rc + 0.1:
        out[-3:] = [[x, lo, zb, rc]]
    return out


def _free_of_mains(h, pts, m):
    """Does an open line miss every tube of the plan?"""
    (hw, lo, hi), = ENV[m]
    w = {"m": m, "pts": pts, "loop": False, "rock": ()}
    for _s, p, (tx, tz), hl, ya, yb in sweep(w):
        for t in h.tubes:
            r = (TUBE_CAR if t["kind"] == "trachea" else t["r"]) + TUBE_PAD
            for a, b in zip(t["pts"], t["pts"][1:]):
                if all(min(a[i], b[i]) - r - 1 < p[i] < max(a[i], b[i]) + r + 1 for i in range(3)) \
                        and _tube_hit(a, b, r, p, tx, tz, hl, hw, ya + lo, yb + hi):
                    return False
    return True


def _halls(h):
    """[(id, method, deck, loop, pts, k, base mix, the halls it serves, further fields), ...] in plan order.

    A hall of decks 2 and 3 stands elsewhere, turned and in other forms, in every layout variant: its ways are written down
    in its own coordinates (`fr`: the frame it was built in) and turned with it."""
    R = h.rooms
    out = []
    small, large = h.size == "small", h.size == "large"

    def way(wid, m, deck, pts, k, mix, halls, loop=True, fr=None, **extra):
        if fr is not None and fr is not h:
            pts = [[*(lambda q: (q[0], p[1], q[1]))(fr.point(p[0], p[2])), p[3]] for p in pts]
        out.append((wid, m, deck, loop, pts, k, mix, halls, extra))

    def join(*parts):
        """Corners in the coordinates of more than one frame: (frame, corners), ..."""
        return [[fr.point(p[0], p[2])[0], p[1], fr.point(p[0], p[2])[1], p[3]] for fr, pts in parts for p in pts]

    def clear(line, where=(-1, 1)):
        """A small throat along one side of a spoke or along the other: the first of the places no capsule comes down on."""
        return next((q for q in map(line, where) if _free_of_mains(h, q, "post")), line(where[0]))

    # the Long Throat: two lanes a deck, ducking into the rock where the mains hang through the ring at their halls' spokes
    sec = h.var.sector
    y, e, n = F2 + RING_Y, sec["sanguine"], sec["crown"]
    o = [(e, 1, 7.0, 31.0, F2 + OVER, 7.0), (n, -1, 3.5, 21.3, F2 + OVER, 3.0)]
    b = [(e, -1, 7.0, 23.4, F2 + OVER, 3.0), (n, -1, 7.0, 20.0, F2 + OVER, 8.0)]
    mix = [["haem", 4], ["ichor", 2], ["serum", 2], ["clotsilk", 2], ["gel", 2], ["medicine", 1], ["resin", 1]]
    gap = math.radians(90 * sec["recovery"])            # between the two return wheels the capsules' branch goes by
    way("d2.ring", "rack", 2, horseshoe(R_OUT, R_BACK, y, o, b, gap + WHEEL_GAP, gap + 2 * math.pi - WHEEL_GAP, _winding(h, 2)), 0.9,
        mix, ("throat_d2",))
    # deck 3: the sap and the water main bar the ring beside the Galley's spoke, the water on either side of it: the two lanes
    # are one way, turning before the one and behind the other
    y, e, g = F3 + RING_Y, sec["coil"], 90.0 * sec["galley"]
    o = [(e, 1, 7.0, 31.0, F3 + OVER, 7.0)]
    b = [(e, -1, 7.0, 23.4, F3 + OVER, 5.5)]
    mix = [["plates", 4], ["lumen", 3], ["silk", 2], ["salt", 2], ["gel", 2], ["geodes", 1], ["crowns", 1]]
    w = _crossing(h, "water", F3)
    g0, g1 = (g - 31.0, g + 5.5) if w is None or (w - g + 180.0) % 360.0 < 180.0 else (g - 5.5, g + 31.0)
    way("d3.ring", "rack", 3, horseshoe(R_OUT, R_BACK, y, o, b, math.radians(g1), math.radians(g0 + 360.0), _winding(h, 3)), 0.9, mix,
        ("throat_d3",))
    # one loop a hall
    v, s = h.frame("sanguine"), h.sectors["sanguine"]
    ends = h.form("sanguine") == "ends"
    b_ = v.room_box("sanguine")
    # the haem main leaves the hall's middle for its spoke, falling: both sides of the loop dive under it.  Off the hall's
    # north end the Lower Ward's main comes in along the west side where the ward stands there: the loop keeps off it
    z0, z1, hi, x = 13, b_[5] - 4, F2 + 8.5, 70.3 if ends else 69
    over = ENV["rack"][0][2]
    w = _mains_at(h, v, x, ("haem",))                   # (and where the main hangs low, under it nearer the middle)
    if w and w[2] - over - 2.2 < F2 + 3.0:
        x = 70.3
    at = [_mains_at(h, v, q, ("haem",)) for q in (73, x)]
    rc = min(1.6, (73 - x) / 2 - 0.02)
    way("d2.sanguine", "rack", 2, rect(x, 12.9, 73, at[0][0] - 1.6, hi, rc) if small else       # (a small hall's ends before it)
        _dive(73, z0, z1, at[0], hi, over, rc) + _dive(x, z1, z0, at[1], hi, over, rc),
        0.9, [["haem", 5], ["gems", 2], ["clotsilk", 2], ["salt", 1]], ("sanguine",), fr=v)
    v = h.frame("recovery")
    b_ = v.room_box("recovery")
    way("d2.recovery", "rack", 2, rect(b_[0] + 2, b_[2] + 4, b_[3] - 1, b_[5] - (4 if small else 2), F2 + 7.35), 0.35,
        [["gel", 4], ["medicine", 3], ["haem", 2], ["food", 1]], ("recovery",), fr=v)
    v = h.frame("warm_gallery")
    mix, both = [["serum", 4], ["bloom", 2], ["resin", 2]], ("warm_gallery", "root_hall")
    side = 0                                            # does the Root Hall stand along the gallery's end (1 south, -1 north)
    if "root_hall" in R:
        a, b = v.room_box("warm_gallery"), h.frame("root_hall").room_box("root_hall")
        c = [_own(v, *h.frame("root_hall").point(q, (b[2] + b[5] + 1) / 2.0)) for q in (b[0], b[3] + 1)]
        if min(c[0][0], c[1][0]) > a[0] - 4:
            side = 1 if c[0][1] > (a[2] + a[5]) / 2.0 else -1
    if "root_hall" not in R:
        way("d2.warm", "rack", 2, rect(-15, 19, -2, 41, F2 + 6.4), 0.8, mix, both, fr=v)
    elif side:                                          # (between the thorns, and round by the rock behind them and the far end)
        a, y = 19 if side > 0 else 41, F2 + 6.4
        way("d2.warm", "rack", 2, [[-2, y, a, 1.6], [-2, y, 26.5, 0.6], [-19, y, 26.5, 1.6], [-19, y, a, 1.6]], 0.8, mix, both, fr=v)
        u = h.frame("root_hall")                        # and a ring of its own under the Root Hall's dome
        b_ = u.room_box("root_hall")
        cx, cz, q = (b_[0] + b_[3] + 1) / 2.0, (b_[2] + b_[5] + 1) / 2.0, min(b_[3] - b_[0], b_[5] - b_[2]) / 2.0 - 1.9
        way("d2.roots", "rack", 2, rect(cx - q, cz - q, cx + q, cz + q, F2 + 6.2, q), 0.6, mix, both, fr=u)
    else:
        way("d2.warm", "rack", 2, rect(-25 if large else -22, 17 if large else 19, -2, 42 if large else 41, F2 + 6.3), 0.8, mix, both, fr=v)
    # a rope of buckets between the thorns, through the wall into the Root Hall where it stands behind it
    way("d2.combs", "rope", 2, rect(-12.6 if "root_hall" not in R or side else -23 if large else -20, 31.45, -4, 32.5, F2 + 5.6, 0.52),
        0.7, [["serum", 3], ["bloom", 2], ["resin", 2]], both, fr=v)
    if "mill_gallery" in R:                             # the bobbins' raised belt, over the frames and round the gallery
        v, y = h.frame("mill_gallery"), F2 + 4.6
        way("d2.bobbins", "belt", 2, rect(80.55, 12.7, 84.6, 24.8, F2 + 4.7, 0.6) if ends else [[x, y, z, 0.6] for x, z in (
            (72.9, 21.5), (83.4, 21.5), (83.4, 13.5), (84.6, 13.5), (84.6, 22.7), (72.9, 22.7))], 0.8, [["clotsilk", 5], ["gems", 1]],
            ("mill_gallery",), fr=v)
    if "lower_ward" in R:
        way("d2.lower", "rope", 2, rect(83.4, 30, 85.4, 43, F2 + 4.45, 0.9), 0.35, [["lumen", 3], ["ichor", 2]], ("lower_ward",),
            fr=h.frame("lower_ward"))
    # small throats: from the Sanguine Hall's inner wall over the ring to the landing round the Heart; and to the Cantor's
    # dais, silent
    b_ = R["landing_d2"]["box"]
    x, z, y = b_[3] - 0.6, b_[2] + 1.4, F2 + 8.6
    v = h.frame("sanguine")
    way("d2.post.heart", "post", 2, clear(lambda q: join(
        (v, [[62.35, F2 + 6.4, 9.5, 0], [62.35, F2 + 7.9, 9.5, 0.4]]),
        (s, [[62.35, F2 + 7.9, 30 + 3.8 * q, 0.6], [61.2, F2 + 7.9, 30 + 3.8 * q, 0.3], [61.2, y, 30 + 3.8 * q, 0.3],
             [x, y, 30 + 3.8 * q, 0.6], [x, F2 + 1.5, 30 + 3.8 * q, 0]])), (-1, 1, -1.2, 1.2, -0.8, 0.8)), 0.9,
        [["haem", 3], ["medicine", 2], ["gems", 1]], ("landing_d2",), loop=False,
        ends=[(0.0, "load", ["haem", "gems"]), (1.0, "drop", ["medicine", "haem"])])
    zc = -0.6 if small else -2
    v, s = h.frame("choir_crown"), h.sectors["crown"]
    way("d2.post.cantor", "post", 2, clear(lambda q: join(
        (s, [[30 - 3.5 * q, F2 + 1.5, z, 0], [30 - 3.5 * q, y, z, 0.5], [30 - 3.5 * q, y, zc, 0.4], [30 - 3.5 * q, F2 + 7.6, zc, 0.4]]),
        (v, [[30 - 3.5 * q, F2 + 7.6, -3.4, 0.6], [30 - 1.5 * q, F2 + 7.6, -3.4, 0.6], [30 - 1.5 * q, F2 + 7.6, -9, 0]]))), 0.9,
        [["designs", 1]], (), loop=False, silent=True, ends=[(0.0, "load", ["designs"]), (1.0, "drop", ["designs"])])
    # deck 3
    v = h.frame("loom_hall")
    b_ = v.room_box("loom_hall")
    x0, x1 = b_[0] + 2, b_[3] - 1
    way("d3.loom", "rack", 3, rect(x0, b_[2] + 3, x1, -7, F3 + 6.0), 1.0,
        [["plates", 5], ["silk", 4], ["lumen", 2], ["crowns", 1]], ("loom_hall",), fr=v)
    way("d3.loom.belt", "belt", 3, rect(x0 + 2.5, b_[2] + 5.4, x1 - 1.5, b_[2] + 6.5, F3 + 3.1, 0.55), 0.8,
        [["plates", 3], ["crowns", 2]], (), fr=v)
    z0, z1 = b_[2] + 1.6, b_[5] + 0.4
    way("d3.loom.crane", "bridge", 3, [[x0 + 0.5, F3 + 7.3, (z0 + z1) / 2, 0], [x1 - 0.5, F3 + 7.3, (z0 + z1) / 2, 0]], 0.5,
        [["plates", 2], ["silk", 1], ["crowns", 1]], (), loop=False, span=(z1 - z0) / 2, fr=v)
    way("d3.post.designs", "post", 3, [[3.5, F3 + 1.5, -7.4, 0], [3.5, F3 + 4.6, -7.4, 0.4], [8.6, F3 + 4.6, -7.4, 0.4],
                                       [8.6, F3 + 1.5, -7.4, 0]], 0.9, [["designs", 3], ["tools", 1]], ("wright_studio",),
        loop=False, ends=[(1.0, "drop", ["designs"])], fr=h.frame("wright_studio"))
    v = h.frame("coil_hall")
    if small:
        way("d3.coil", "rack", 3, rect(74.6, 17, 77, 34, F3 + 6.0, 1.1), 1.0, [["lumen", 5], ["salt", 3]], ("coil_hall",), fr=v)
        way("d3.coil.rope", "rope", 3, rect(63, 31.3, 72, 35, F3 + 8.6, 1.0), 0.6, [["salt", 5], ["resin", 1]], ("coil_hall",), fr=v)
    else:
        narrow = h.form("coil") == "narrow"             # (its outer half hangs from its outer wall: the wheels leave less)
        way("d3.coil", "rack", 3, rect(75.7, 6, 78, 42, F3 + 7.0, 1.1) if narrow else rect(79, 6, 83, 42, F3 + 7.0), 1.0,
            [["lumen", 5], ["salt", 3]], ("coil_hall",), fr=v)
        mix = [["salt", 5], ["resin", 1]]
        if narrow:                                      # (no strand passes the mains between the wheels and the wall: one each side)
            way("d3.coil.rope", "rope", 3, rect(65.4, 7, 66.45, 21.5, F3 + 8.6, 0.52), 0.6, mix, ("coil_hall",), fr=v)
            way("d3.coil.rope.2", "rope", 3, rect(65.4, 29.5, 66.45, 42, F3 + 8.6, 0.52), 0.6, mix, ("coil_hall",), fr=v)
        else:
            at = [_mains_at(h, v, q, ("heat", "conduit"), 0.4) for q in (77.6, 66.45)]
            way("d3.coil.rope", "rope", 3, _dive(77.6, 7, 41, at[0], F3 + 8.6, 0.35, 1.4) + _dive(66.45, 41, 7, at[1], F3 + 8.6, 0.35, 1.4),
                0.6, mix, ("coil_hall",), fr=v)
    # through the Galley Hall and the Well Hall: one line, two halls
    v = h.frame("well_hall")
    b_, g_ = v.room_box("well_hall"), v.room_box("galley_hall")
    way("d3.well", "rack", 3, rect(b_[0] + 2, g_[2] + 3, -10, b_[5] - 1, F3 + 7.5), 0.8,
        [["water", 3], ["salt", 3], ["gel", 2], ["resin", 1]], ("well_hall", "galley_hall"), fr=v)
    for i, x in enumerate((b_[0] + 0.6, b_[0] + 3.4)):  # two screws at the hall's south wall: salt out of the brine
        way("d3.screw.%d" % (i + 1), "auger", 3, [[x, F3 + 0.3, b_[5] + 0.4, 0], [x, F3 + 7.4, b_[5] + 0.4, 0]], 0.5,
            [["salt", 4], ["resin", 1]], (), loop=False, ends=[(0.0, "load", ["salt"]), (1.0, "drop", ["salt"])], fr=v)
    v = h.frame("gut_annex")
    way("d3.post.gel", "post", 3, clear(lambda x: join((v, [[37.4, F3 + 5.3, 45.5, 0], [37.4, F3 + 5.3, 35.4, 0.5], [x, F3 + 5.3, 35.4, 0]])),
                                        (30, 32, 34, 36.2) if small else (33.5, 35, 36.2)), 0.8,
        [["gel", 4], ["salt", 1]], ("gut_annex", "landing_d3"), loop=False, ends=[(0.0, "load", ["gel"]), (1.0, "drop", ["gel"])])
    if not small:                                       # round the well's landing: what the Palates want and give
        way("d3.post.palates", "post", 3, lane(6.6, F3 + 6.6, ()), 0.8, [["food", 3], ["salt", 2], ["gel", 2]],
            ("landing_d3",))
    u = h.frame("deep_rock")
    b_ = u.room_box("deep_rock")
    way("d3.deep", "rope", 3, rect(35, 64, 50.4, b_[5] - 2, F3 + 5.5, 1.2), 0.6, [["geodes", 5], ["resin", 1]], ("deep_rock",), fr=u)
    # screws that lift what is loose: the Deep Rock's grit, the salt cake at the gel tank
    for wid, x, z, top, res, fr in (("d3.screw.deep", 33.7, 62.7, 5.8, "resin", u), ("d3.screw.gut", 46.4, 46.4, 5.4, "salt", v)):
        way(wid, "auger", 3, [[x, F3 + 0.3, z, 0], [x, F3 + top, z, 0]], 0.5, [[res, 1]], (), loop=False,
            ends=[(0.0, "load", [res]), (1.0, "drop", [res])], fr=fr)
    way("d3.mill", "rope", 3, rect(42.5, 14, 46.4, 23, F3 + 5.6, 1.2), 0.7, [["crowns", 4], ["tools", 1]], ("mill_hall",),
        fr=h.frame("mill_hall"))
    # deck 1: one long line through the Atelier, the Flight Works, the Intake Hall and the Hub
    # (out by the Atelier's west wall, a dip into the Flight Works' north end, over the Keepers' Hall and the north spoke
    # in the rock, down through the Intake Hall, a look into the Hub, round behind the Tally's room and home)
    y, yh = F1 + 5.5, F1 + 6.4
    way("d1.fold", "rack", 1, [
        [50, yh, 3, 1.6], [38, yh, 3, 1.2], [35, y, 3, 1.2], [30.9, y, 3, 1.2], [30.9, y, 6.4, 1.2], [26.1, y, 6.4, 1.2],
        [26.1, y, 3, 1.2], [24.7, y, 3, 0.5], [21.2, F1 + 7.4, 3, 0.5], [18, F1 + 7.4, 3, 1.6], [18, F1 + 7.4, 21.5, 1.6],
        [20.5, F1 + 7.4, 21.5, 0.5], [22.5, F1 + 8.4, 21.5, 0.5], [32.2, F1 + 8.4, 21.5, 0.5], [36.2, yh, 21.5, 0.5],
        [38.9, yh, 21.5, 1.2], [38.9, yh, 25.5, 1.2], [43, yh, 25.5, 1.6], [43, yh, 42.8, 1.6], [38.9, yh, 42.8, 1.6], [38.9, yh, 48.8, 1.2], [42.2, yh, 48.8, 1.2],
        [42.2, yh, 52.3, 1.2], [38.9, yh, 52.3, 1.2], [38.9, yh, 64.5, 1.6], [50, yh, 64.5, 1.0], [53.6, F1 + 8.2, 64.5, 1.0],
        [57, F1 + 8.2, 64.5, 1.6], [57, F1 + 8.2, 45, 0.5], [57, F1 + 5.2, 39.5, 0.3], [57, F1 + 5.2, 37.6, 1.6],
        [50, F1 + 5.2, 37.6, 1.6],
        [50, F1 + 5.2, 22, 1.0], [50, yh, 19, 1.0]],
        0.8, [["hoard", 4], ["tools", 2], ["food", 2], ["designs", 1]], ("atelier", "flight_works", "intake", "hub"))
    y = F1 + 8.4                                        # (over the berths' upper walkways: in and out by the end walls)
    if h.size == "small":
        way("d1.wards", "rack", 1, rect(2, 38.5, 7, 64, y), 0.35, [["food", 4], ["medicine", 2], ["resin", 1]], ("shelf_s",))
    elif h.size == "medium":                            # through both wards and round the Bell-Well in the rock
        way("d1.wards", "rack", 1, [[7, y, 64, 1.6], [7, y, 38.5, 1.6], [2, y, 38.5, 1.6], [2, y, 64, 1.6], [-5, y, 64, 1.6],
                                    [-5, y, -4, 1.6], [2, y, -4, 1.6], [2, y, 22, 1.6], [7, y, 22, 1.6], [7, y, -4, 1.6],
                                    [13, y, -4, 1.6], [13, y, 64, 1.6]], 0.35,
            [["food", 4], ["medicine", 2], ["resin", 1]], ("shelf_n", "shelf_s"))
    else:                                               # three tiers of berths: nothing but a small throat finds room
        y = F1 + 8.6
        way("d1.wards", "post", 1, [[1.4, y, 22.5, 0.6], [1.4, y, 0.6, 0.6], [-5, y, 0.6, 0.6], [-5, y, 60.4, 0.6], [1.4, y, 60.4, 0.6],
                                    [1.4, y, 38, 0.6], [12.8, y, 38, 0.6], [12.8, y, 22.5, 0.6]], 0.35,
            [["medicine", 3], ["resin", 1]], ("shelf_n", "shelf_s"))
    way("d1.post.count", "post", 1, [[50.6, F1 + 1.5, 59.4, 0], [50.6, F1 + 6.2, 59.4, 0.5], [54.75, F1 + 6.2, 59.4, 0.5],
                                     [54.75, F1 + 6.2, 40, 0.5], [54.75, F1 + 8.4, 40, 0.5], [54.75, F1 + 8.4, 33.4, 0]], 0.9,
        [["designs", 1], ["tools", 1]], (), loop=False, ends=[(0.0, "load", ["designs"]), (1.0, "drop", ["designs"])])
    way("d1.post.flight", "post", 1, [[22.4, F1 + 1.5, 7.6, 0], [22.4, F1 + 4.6, 7.6, 0.5], [22.4, F1 + 4.6, 16.4, 0.5],
                                      [22.4, F1 + 1.5, 16.4, 0]], 0.9, [["designs", 1], ["gems", 1], ["tools", 1]], (), loop=False,
        ends=[(0.0, "load", ["designs"]), (1.0, "drop", ["gems", "tools"])])
    v = h.frame("racks")                                # (out by the rock behind it, where no ward stands there)
    b_ = v.room_box("racks")
    way("d1.racks", "rack", 1, rect(b_[0] - 3 if v is h or not small else b_[0] + 1, 13, b_[3] - 1, 20, F1 + 5.0), 0.7, [["food", 3], ["medicine", 2], ["gel", 2]],
        ("racks",), fr=v)
    x = b_[3] - 2.5                                     # and a small throat from there over the link into the Deep Pens
    way("d1.post.pens", "post", 1, [[x, F1 + 3.3, b_[5] - 0.5, 0], [x, F1 + 3.3, 34.6, 0]], 0.5, [["medicine", 2], ["resin", 2]],
        ("pens_d1",), loop=False, ends=[(0.0, "load", ["medicine", "resin"])], fr=v)
    if getattr(h, "yard", None):
        _yard(h, way)
    # the Packers' lanes: the floor of the two rings
    for d, f in ((2, F2), (3, F3)):
        way("d%d.lane" % d, "lane", d, lane(28.0, f, (), bend=_winding(h, d)), 0.6, [["food", 2], ["tools", 1], ["resin", 1], ["plates", 1]], ())
    return out


def _yard(h, way):
    """The Marshalling Yard's own ways (yard.py): racks on four levels between hatches in all its walls, the Marrow Hoist
    from its floor to the Vault Hall, the Reachers' girder under its crown, a rope, a belt and a small throat."""
    y = h.yard
    x0, z0, x1, z1 = y["box"]
    small, both = h.size == "small", ("yard", "yard_gallery")
    solid = [["plates", 3], ["silk", 2], ["salt", 2], ["geodes", 1], ["resin", 1]]
    care = [["haem", 3], ["gel", 2], ["serum", 2], ["medicine", 1], ["food", 1]]
    l1, l2, l3, l4 = F3 + 5.3, F3 + 8.7, F2 + 1.8, F2 + 5.15             # the four levels of the rail
    zi = 65.4 if small else 70.4                        # (the middle's last row north of the stair)
    way("yard.sort", "rack", 3, rect(65.5 if small else 67, z0 - 1.5, 75 if small else 76.2, zi, l1), 0.8, solid, both)
    way("yard.cross", "rack", 3, rect(x0 - 1.5, z0 + (0.7 if small else 1.2), x1 + 3, zi, l2, 1.3), 1.0, care + [["hoard", 1]], both)
    if not small:
        way("yard.east", "rack", 3, rect(78.2, 65.6, x1 + 3, zi, l1), 0.7, [["lumen", 3], ["crowns", 1], ["tools", 1]], both)
        way("yard.stacks", "rack", 2, rect(67, z1, x1 + 2, z1 + 4, l3, 1.0), 0.9, solid + [["hoard", 3]], both)
    way("yard.high", "rack", 2, rect(68 if small else 67.5, z0 - 1.5, 74.5 if small else 75.9, z1 + 3, l4), 1.0,
        [["gems", 2], ["designs", 1], ["bloom", 2], ["ichor", 2], ["haem", 2], ["clotsilk", 2]], both)
    # the Marrow Hoist: up by the bay's west end, through the crown, over the South-East Tower's shoulder in the rock, into
    # the Atelier under the Vault Hall's stair, round a wheel and home: its two strands lie over one another where it runs level
    a, b, z, zv = x0 + 0.7, x0 + 2.2, z1 - 0.1 if not small else z1, 19.6
    f, t = F3 + 0.75, F1 + 1.6
    way("yard.hoist", "hoist", 3, [[a, t, z, 0.7], [67, t, z, 0.7], [67, t, zv, 0.7], [62.4, t, zv, 0.7], [62.4, F1 + 6.4, zv, 0.7],
                                   [55.2, F1 + 6.4, zv, 0.7], [55.2, F1 + 5.0, zv, 0.7], [61, F1 + 5.0, zv, 0.7], [61, t - 1.4, zv, 0.7],
                                   [67, t - 1.4, zv, 0.7], [67, t - 1.4, z, 0.7], [b, t - 1.4, z, 0.7], [b, f, z, 0.75], [a, f, z, 0.75]],
        0.6, solid + [["hoard", 1], ["food", 1], ["tools", 1]], (), own="hoist", decks=[1, 2, 3],
        ends=[((a, F3 + 1.6, z), "load", ["plates", "silk", "salt"], "d3"), ((a, F2 + 1.2, z), "both", ["plates", "clotsilk"], "d2"),
              ((55.2, F1 + 5.7, zv), "drop", ["plates", "silk", "salt", "hoard"], "d1")])
    c0, c1 = z0 + 2, y["bay"] + (0 if small else 1)
    way("yard.crane", "bridge", 2, [[x0 + 3.6, TOP_YARD - 0.3, (c0 + c1) / 2.0, 0], [x1 - (2.5 if small else 4.9), TOP_YARD - 0.3, (c0 + c1) / 2.0, 0]],
        0.5, [["plates", 2], ["geodes", 1], ["hoard", 1]], (), loop=False, span=(c1 - c0) / 2.0)
    if y["door"]:                                       # stone by the bucket from the Deep Rock, over its door
        x = h.rooms[y["door"]]["box"][3]
        way("yard.geodes", "rope", 3, rect(x - 1.8, z0 + 1.45, x0 + 1.4, z0 + 2.5, F3 + 4.6, 0.52), 0.6, [["geodes", 5], ["resin", 1]], ())
    way("yard.belt", "belt", 3, rect(x0 + 0.7, 67.6, x0 + 1.8, y["bay"] - 3.6, F3 + 3.1, 0.55), 0.8,
        [["plates", 2], ["resin", 1], ["tools", 1]], ()) if not small else None
    way("yard.post", "post", 2, [[x0 + 0.4, F2 + 1.5, 62.6, 0], [x0 + 0.4, F2 + 4.5, 62.6, 0.4], [56.2, F2 + 4.5, 62.6, 0.5],
                                 [56.2, F2 + 4.5, 50.5, 0.5], [53, F2 + 3.6, 50.5, 0.3], [51.4, F2 + 3.6, 50.5, 0.2], [51.4, F2 + 1.5, 50.5, 0]],
        0.9, [["designs", 3], ["gems", 1]], (), loop=False, ends=[(0.0, "load", ["designs"]), (1.0, "drop", ["designs"])])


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
        e.update((k, w[k]) for k in ("span", "silent") if w.get(k))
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
    for wid, m, deck, loop, pts, k, mix, halls, extra in _halls(h):
        pts = [[round(p[0], 3), round(p[1], 3), round(p[2], 3), round(p[3], 3)] for p in pts]
        path = WP.fillet(pts, loop)
        n, pitch = WP.slots(path["len"], WP.SLOT_KINDS[m])
        w = {"id": wid, "m": m, "deck": deck, "decks": [deck], "loop": loop, "pts": pts, "len": path["len"], "pitch": pitch,
             "slots": n, "rock": [], "hatch": [], "wheels": [], "mix": mix, "st": [], "k": k}
        ends = extra.pop("ends", None)
        w.update(extra)
        w["rock"] = bore(sp, w, path)
        if loop and w["rock"] and w["rock"][-1][1] > path["len"]:       # (its start lies in the rock: begin in a hall)
            i, q = _open_start(path, w)
            if q is not None:
                w["pts"] = pts = [[round(v, 3) for v in q] + [0.0]] + pts[i:] + pts[:i]
                path = WP.fillet(pts, loop)
                w["len"] = path["len"]
                w["rock"] = bore(sp, w, path)
        w["hatch"] = hatches(sp, w, path) if w["rock"] and m != "auger" else []
        w["wheels"] = wheels(path) if ".ring" in wid or m == "hoist" else []
        for e in ends or ():                            # a mouth nobody's machine stands at: a share of the length, or a place
            (s, do, res), name = e[:3], e[3] if len(e) > 3 else "in" if e[1] == "load" else "out"
            if isinstance(s, tuple):
                n_ = max(1, int(path["len"] * 4))
                s = min((math.dist(WP.at(path, (i + 0.5) * path["len"] / n_)[:3], s), (i + 0.5) / n_) for i in range(n_))[1]
            q = WP.at(path, s * path["len"])
            w["st"].append({"id": "%s/%s" % (wid, name), "s": round(s * path["len"], 3), "dev": None,
                            "do": do, "res": list(res), "p": [round(v, 3) for v in q[:3]], "stand": None, "arm": "hand"})
        out.append(w)
        done.append((w, path, halls))
    stations(sorted(done, key=lambda e: e[0]["m"] in MINOR), h.devices, h.rooms)
    for w in out:
        w["st"].sort(key=lambda s: s["s"])
        w["mix"] = mixed(w["mix"], w["st"])
    h.ways, h.way_space = out, sp
    return out
