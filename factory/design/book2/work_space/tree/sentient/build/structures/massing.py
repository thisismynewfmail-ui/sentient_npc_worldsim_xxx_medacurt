"""Massing: the shape a building takes on its lot (generation 3).

A massing is a list of *wings*.  A wing is a set of footprint cells (a rectangle, or an octagon / circle mask) with its own
number of floors and clear height.  The engine (engine.py) turns wings into walls with these rules:

  * a cell on the perimeter of a wing is a wall, unless it lies inside the interior of another wing at the same height
    (overlapping wings open into each other);
  * two wings that *abut* (share a wall line) keep that line as a partition and get doorways cut through it;
  * the first wing is the *core*: it holds the stairs, so every wing with upper floors abuts or overlaps the core at
    every one of those floors (the generators below guarantee it), and the core has the most floors;
  * the main door is on the front (local z = 0) at door_x = w // 2 - the city planner draws the path to the street
    there - so some wing's front face covers door_x with room behind it.

Local frame as everywhere: the front faces north (-z), x runs 0..w-1, z runs 0..d-1, y = 0 is the ground slab.
Everything is deterministic from the rng it is given.
"""
import math

NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))


class Wing:
    __slots__ = ("name", "cells", "floors", "h", "roof", "core", "tags", "x0", "z0", "x1", "z1", "_perim", "_inner", "lift")

    def __init__(self, name, cells, floors=1, h=3, roof=None, core=False, tags=(), lift=0):
        self.name = name
        self.cells = frozenset(cells)
        self.floors = max(1, int(floors))
        self.h = int(h)                    # clear height of a storey (3: the standard; 7: a tall hall)
        self.roof = roof                   # roof form, None: the style decides
        self.core = core
        self.tags = set(tags)
        self.lift = int(lift)              # floors below this wing's first floor (a bridge or a wing on a podium)
        xs = [c[0] for c in self.cells]
        zs = [c[1] for c in self.cells]
        self.x0, self.x1, self.z0, self.z1 = min(xs), max(xs), min(zs), max(zs)
        self._perim = None
        self._inner = None

    # storey geometry ---------------------------------------------------------------------------------------------
    @property
    def sh(self):
        return self.h + 1

    def top(self, base=0):
        """The y of the slab that roofs this wing."""
        return base + (self.lift + self.floors) * self.sh

    @property
    def width(self):
        return self.x1 - self.x0 + 1

    @property
    def depth(self):
        return self.z1 - self.z0 + 1

    def is_rect(self):
        return len(self.cells) == self.width * self.depth

    def perimeter(self):
        if self._perim is None:
            cs = self.cells
            self._perim = frozenset(c for c in cs if any((c[0] + dx, c[1] + dz) not in cs for dx, dz in NEIGH))
        return self._perim

    def interior(self):
        if self._inner is None:
            self._inner = self.cells - self.perimeter()
        return self._inner

    def has_floor(self, k):
        return self.lift <= k < self.lift + self.floors

    def __repr__(self):
        return "Wing(%s %d,%d-%d,%d f%d h%d%s)" % (self.name, self.x0, self.z0, self.x1, self.z1, self.floors, self.h,
                                                   " core" if self.core else "")


def rect(x0, z0, x1, z1):
    return [(x, z) for x in range(min(x0, x1), max(x0, x1) + 1) for z in range(min(z0, z1), max(z0, z1) + 1)]


def octagon(x0, z0, x1, z1, chamfer=None):
    w, d = x1 - x0 + 1, z1 - z0 + 1
    c = chamfer if chamfer is not None else max(1, int(round(min(w, d) * 0.29)))
    out = []
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            lx, lz = x - x0, z - z0
            if lx + lz < c or (w - 1 - lx) + lz < c or lx + (d - 1 - lz) < c or (w - 1 - lx) + (d - 1 - lz) < c:
                continue
            out.append((x, z))
    return out


def disc(x0, z0, x1, z1):
    """A round footprint in the box (an ellipse when it is not square), wall cells 4-connected."""
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    rx, rz = (x1 - x0 + 1) / 2.0, (z1 - z0 + 1) / 2.0
    out = []
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 <= 1.0 + 0.18 / max(1.0, min(rx, rz)):
                out.append((x, z))
    return out


# ---------------------------------------------------------------------------------------------------------------- generators
# Each takes (w, d, floors, rng, opts) and returns a list of wings (core first) or None when the lot does not suit it.
# `floors` is what the archetype wants for the core; other wings may be lower.  door_x is always w // 2.

def _door_ok(wings, w):
    """Some wing has a front face at z = 0 over door_x with interior behind it."""
    dx = w // 2
    for wg in wings:
        if wg.lift:
            continue
        if (dx, 0) in wg.cells and (dx, 1) in wg.interior() and (dx - 1, 0) in wg.cells and (dx + 1, 0) in wg.cells:
            return True
    return False


def m_rect(w, d, floors, rng, opts):
    if w < 5 or d < 5:
        return None
    return [Wing("main", rect(0, 0, w - 1, d - 1), floors, core=True)]


def m_l(w, d, floors, rng, opts):
    """A front range across the lot and a back wing down one side: the open corner is a garden."""
    if w < 8 or d < 9:
        return None
    a = max(5 if d < 11 else 6, min(d - 4, int(round(d * rng.uniform(0.48, 0.62)))))
    b = max(5, min(w - 4, int(round(w * rng.uniform(0.42, 0.58)))))
    side = opts.get("side", rng.choice((0, 1)))
    front = Wing("front", rect(0, 0, w - 1, a - 1), floors, core=True)
    bx0, bx1 = (0, b - 1) if side == 0 else (w - b, w - 1)
    back = Wing("back", rect(bx0, a - 1, bx1, d - 1), max(1, floors - rng.choice((0, 0, 1))), tags=("rear",))
    if back.depth < 5:
        return None
    return [front, back]


def m_t_front(w, d, floors, rng, opts):
    """An entrance pavilion stepping forward from a wide main range (civic buildings, villas): gardens either side."""
    if w < 11 or d < 11:
        return None
    a = max(4, min(d - 7, int(round(d * rng.uniform(0.28, 0.4)))))
    p = max(2, min((w - 5) // 2, int(round(w * rng.uniform(0.16, 0.24)))))
    cx = w // 2
    main = Wing("main", rect(0, a - 1, w - 1, d - 1), floors, core=True)
    if main.depth < 6:
        return None
    pav = Wing("pavilion", rect(cx - p, 0, cx + p, a - 1), max(1, min(floors, opts.get("pav_floors", floors))), tags=("entrance",))
    return [main, pav]


def m_t_back(w, d, floors, rng, opts):
    """A front range with a wing running back from its middle (halls, chapels, workshops behind a shop)."""
    if w < 9 or d < 10:
        return None
    a = max(5 if d < 12 else 6, min(d - 5, int(round(d * rng.uniform(0.45, 0.6)))))
    q = max(2, min((w - 5) // 2, int(round(w * rng.uniform(0.18, 0.3)))))
    cx = w // 2
    front = Wing("front", rect(0, 0, w - 1, a - 1), floors, core=True)
    back = Wing("back", rect(cx - q, a - 1, cx + q, d - 1), max(1, floors - rng.choice((0, 1))), tags=("rear",))
    if back.depth < 5:
        return None
    return [front, back]


def m_u(w, d, floors, rng, opts):
    """A front range and two wings back: a three-sided court behind (manors, inns, schools)."""
    if w < 15 or d < 12:
        return None
    a = max(6, min(d - 5, int(round(d * rng.uniform(0.38, 0.5)))))
    b = max(5, min((w - 5) // 2, int(round(w * rng.uniform(0.26, 0.34)))))
    front = Wing("front", rect(0, 0, w - 1, a - 1), floors, core=True)
    f2 = max(1, floors - rng.choice((0, 1)))
    left = Wing("left", rect(0, a - 1, b - 1, d - 1), f2, tags=("rear",))
    right = Wing("right", rect(w - b, a - 1, w - 1, d - 1), f2, tags=("rear",))
    if left.depth < 5:
        return None
    return [front, left, right]


def m_court(w, d, floors, rng, opts):
    """Four ranges round an open courtyard (courtyard houses, cloisters, palaces, caravanserais)."""
    if w < 15 or d < 15:
        return None
    a = max(6, min(d // 2 - 2, int(round(d * rng.uniform(0.3, 0.36)))))
    b = max(5, min(w // 2 - 2, int(round(w * rng.uniform(0.27, 0.33)))))
    c = max(5, min(d // 2 - 2, int(round(d * rng.uniform(0.27, 0.33)))))
    front = Wing("front", rect(0, 0, w - 1, a - 1), floors, core=True)
    back = Wing("back", rect(0, d - c, w - 1, d - 1), max(1, floors - rng.choice((0, 0, 1))), tags=("rear",))
    left = Wing("left", rect(0, a - 1, b - 1, d - c), max(1, min(back.floors, floors)), tags=("side",))
    right = Wing("right", rect(w - b, a - 1, w - 1, d - c), left.floors, tags=("side",))
    if (w - 2 * b) < 3 or (d - c - a) < 3:
        return None
    return [front, left, right, back]


def m_cross(w, d, floors, rng, opts):
    """A cross: an entrance arm, a crossing range and an apse arm behind (temples, halls, capitols)."""
    if w < 13 or d < 13:
        return None
    m0 = max(4, int(round(d * rng.uniform(0.26, 0.34))))
    m1 = min(d - 4, m0 + max(7, int(round(d * rng.uniform(0.36, 0.44)))))
    p = max(2, min((w - 5) // 2, int(round(w * rng.uniform(0.18, 0.24)))))
    cx = w // 2
    cross = Wing("crossing", rect(0, m0 - 1, w - 1, m1), floors, core=True)
    arm_f = max(1, floors - rng.choice((0, 1)))
    front = Wing("entrance", rect(cx - p, 0, cx + p, m0 - 1), arm_f, tags=("entrance",))
    back = Wing("apse", rect(cx - p, m1, cx + p, d - 1), arm_f, tags=("rear",))
    if cross.depth < 7 or back.depth < 3:
        return None
    if back.depth < 5:
        return [cross, front]
    return [cross, front, back]


def m_octagon(w, d, floors, rng, opts):
    if w < 9 or d < 9:
        return None
    return [Wing("octagon", octagon(0, 0, w - 1, d - 1), floors, core=True, tags=("round",))]


def m_round(w, d, floors, rng, opts):
    if w < 9 or d < 9 or abs(w - d) > 2:
        return None
    return [Wing("rotunda", disc(0, 0, w - 1, d - 1), floors, core=True, tags=("round",))]


def m_front_tower(w, d, floors, rng, opts):
    """A main range with a tower rising at one front corner (town halls, guard stations, churches, villas)."""
    if w < 11 or d < 9 or floors < 1:
        return None
    t = 5 if w < 15 else rng.choice((5, 5, 7))
    side = rng.choice((0, 1))
    tx0 = 0 if side == 0 else w - t
    main = Wing("main", rect(0, 0, w - 1, d - 1), floors, core=True)
    tower = Wing("tower", rect(tx0, 0, tx0 + t - 1, t - 1), floors + rng.choice((1, 1, 2)), tags=("tower",))
    # (the tower overlaps the main range: the engine opens its lower storeys into the main range and the tower's
    #  upper storeys are reached by the core's stairs only when they are the core's height - see engine._tower_access)
    if abs(tx0 + t // 2 - w // 2) <= t // 2 + 1:
        return None
    return [main, tower]


def m_setback(w, d, floors, rng, opts):
    """Storeys stepping back as they rise, the roofs of the lower ones terraces (ziggurats, modern blocks, arcologies)."""
    if w < 11 or d < 11 or floors < 2:
        return None
    steps = max(1, min(opts.get("steps", 2), (min(w, d) - 7) // 4, floors - 1))
    wings = []
    left = floors
    per = [floors // (steps + 1)] * (steps + 1)
    for i in range(floors - sum(per)):
        per[i] += 1
    per = [max(1, p) for p in per]
    # the core is the innermost (tallest) one: it holds the stairs of every floor
    inset = 0
    cum = 0
    for i, pf in enumerate(per):
        x0, z0, x1, z1 = inset, inset if i else 0, w - 1 - inset, d - 1 - inset
        if i:
            z0 = inset                     # (the front steps back too; the entrance is on the ground storey)
        wings.append([x0, z0, x1, z1, cum + pf])
        cum += pf
        inset += 2
    out = []
    for i, (x0, z0, x1, z1, f) in enumerate(reversed(wings)):
        out.append(Wing("tier%d" % (len(wings) - 1 - i), rect(x0, z0, x1, z1), f, core=(i == 0), tags=("tier",)))
    if out[0].width < 8 or out[0].depth < 7:
        return None
    return out


def m_podium_tower(w, d, floors, rng, opts):
    """A broad podium of one or two storeys and a tower set back on it (offices, apartment towers, hotels)."""
    if w < 13 or d < 12 or floors < 4:
        return None
    pod = rng.choice((1, 2))
    tw = max(9, min(w - 2, int(round(w * rng.uniform(0.62, 0.8)))))
    td = max(9, min(d - 2, int(round(d * rng.uniform(0.62, 0.8)))))
    tx0 = (w - tw) // 2
    tz0 = max(1, (d - td) // 2)
    tower = Wing("tower", rect(tx0, tz0, tx0 + tw - 1, tz0 + td - 1), floors, core=True, tags=("tower",))
    podium = Wing("podium", rect(0, 0, w - 1, d - 1), pod, tags=("podium",))
    return [tower, podium]


def m_chamfer(w, d, floors, rng, opts):
    """A block whose corners are cut back on the diagonal (corner shops, pavilions, modern villas)."""
    if w < 7 or d < 7:
        return None
    c = 1 if min(w, d) < 13 or floors > 1 else 2
    return [Wing("main", octagon(0, 0, w - 1, d - 1, chamfer=c), floors, core=True, tags=("chamfer",))]


def m_xgable(w, d, floors, rng, opts):
    """A side-gabled range with a cross gable over its middle facing the street (and sometimes a second one behind):
    a roof-only wing over the same rooms, so the roof turns a gable to the street."""
    if w < 9 or d < 7:
        return None
    main = Wing("main", rect(0, 0, w - 1, d - 1), floors, core=True)
    g = 1 if w < 12 else rng.choice((1, 2))
    cx = w // 2
    dz = max(3, min(d - 1, int(round(d * rng.uniform(0.55, 0.8)))))
    front = Wing("xgable", rect(cx - g, 0, cx + g, dz), floors, roof="gable_z", tags=("roofonly",))
    out = [main, front]
    if d >= 10 and rng.random() < 0.35:
        out.append(Wing("xgable_back", rect(cx - g, d - 1 - dz // 2, cx + g, d - 1), floors, roof="gable_z", tags=("roofonly",)))
    return out


def m_wings_hall(w, d, floors, rng, opts):
    """A tall central hall with lower wings either side (basilicas with aisles, palaces, stations, markets)."""
    if w < 13 or d < 9:
        return None
    b = max(4, min((w - 7) // 2, int(round(w * rng.uniform(0.22, 0.28)))))
    hall = Wing("hall", rect(b - 1, 0, w - b, d - 1), 1, core=True, tags=("nave",))
    left = Wing("aisle_l", rect(0, 1, b - 1, d - 2), 1, tags=("aisle",))
    right = Wing("aisle_r", rect(w - b, 1, w - 1, d - 2), 1, tags=("aisle",))
    return [hall, left, right]


GENERATORS = {
    "rect": m_rect, "L": m_l, "T": m_t_front, "Tb": m_t_back, "U": m_u, "court": m_court, "cross": m_cross,
    "octagon": m_octagon, "round": m_round, "tower": m_front_tower, "setback": m_setback, "podium": m_podium_tower,
    "chamfer": m_chamfer, "xgable": m_xgable, "aisled": m_wings_hall,
}


def make(kind, w, d, floors, rng, opts=None):
    """Wings for a massing kind on a w x d lot, or None if it does not fit (the caller falls back to another)."""
    fn = GENERATORS.get(kind)
    if fn is None:
        return None
    try:
        wings = fn(w, d, floors, rng, dict(opts or {}))
    except (ValueError, ZeroDivisionError):
        return None
    if not wings or not _door_ok(wings, w):
        return None
    core = wings[0]
    for wg in wings[1:]:
        if wg.floors + wg.lift > core.floors + core.lift and "tower" not in wg.tags:
            wg.floors = max(1, core.floors + core.lift - wg.lift)
        if "roofonly" in wg.tags:
            wg.floors = core.floors
    return wings


def footprint(wings):
    s = set()
    for wg in wings:
        s |= wg.cells
    return s
