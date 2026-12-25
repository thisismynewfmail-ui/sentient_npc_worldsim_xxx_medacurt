"""Validation of a finished blueprint with the movement rules NPC navigation uses (the same rules as tests/walkcheck.py).

A building of the structure library is only accepted when its main door can be stood at from the street and every stand
and customer point (beds, seats, counters, storage, stations, stoves...) can be reached on foot from it: walking on
anything solid that is not a door, carpet, snow layer, fence, wall, pane or gate, through two blocks of headroom, up a
stair whose facing points the way, dropping one or two blocks.  Every station the archetype asks for must have been placed.
"""
from collections import deque

from ...world import blocks as B

DIRS = B.DIRS
_PASS_SHAPES = ("door", "carpet", "layer", "gate")
_NO_SUPPORT = ("door", "carpet", "layer", "fence", "wall", "pane", "gate")


def _passable(bid):
    return bid == 0 or not B.SOLID[bid] or B.SHAPE[bid] in _PASS_SHAPES or B.FLAT[bid] or bid == B.PLANT_SILL        # (a belt let down to the floor is stepped over)


def _support(bid):
    return bid != 0 and B.SOLID[bid] and B.SHAPE[bid] not in _NO_SUPPORT and not B.IS_KIT[bid]


def walk(bp, ground=None):
    """(errors, reachable cells) for a blueprint standing on flat ground."""
    ground = ground or B.bid("grass")
    blocks = bp.blocks

    def blk(x, y, z):
        v = blocks.get((x, y, z))
        if v is not None:
            return v[0], v[1]
        return (ground if y <= 0 else 0), 0

    xs = [k[0] for k in blocks]
    zs = [k[2] for k in blocks]
    ys = [k[1] for k in blocks]
    X0, X1, Z0, Z1, Y0, Y1 = min(xs) - 4, max(xs) + 4, min(zs) - 4, max(zs) + 4, min(ys) - 1, max(ys) + 2

    def st(x, y, z):
        below = blk(x, y - 1, z)[0]
        return _passable(blk(x, y, z)[0]) and _passable(blk(x, y + 1, z)[0]) and _support(below) and not B.TALL[below]

    errs = []
    doors = [a for a in bp.anchors if a["kind"] == "door" and a.get("main")] or [a for a in bp.anchors if a["kind"] == "door"]
    if not doors:
        return ["no main door"], set()
    start = tuple(doors[0]["outside"])
    if not st(*start):
        errs.append("door outside not standable %s" % (start,))
    seen = {start}
    dq = deque([start])
    while dq:
        x, y, z = dq.popleft()
        for f, (dx, dz) in enumerate(DIRS):
            nx, nz = x + dx, z + dz
            if not (X0 <= nx <= X1 and Z0 <= nz <= Z1):
                continue
            cands = []
            if st(nx, y, nz):
                cands.append((nx, y, nz))
            b0, m0 = blk(nx, y, nz)
            if B.SHAPE[b0] == "stairs" and (m0 & 3) == f and st(nx, y + 1, nz) and _passable(blk(x, y + 2, z)[0]):
                cands.append((nx, y + 1, nz))
            for dy in (1, 2):
                if st(nx, y - dy, nz) and all(_passable(blk(nx, y - k, nz)[0]) for k in range(0, dy)):
                    cands.append((nx, y - dy, nz))
                    break
            for c in cands:
                if c not in seen and Y0 <= c[1] <= Y1:
                    seen.add(c)
                    dq.append(c)
    for a in bp.anchors:
        for key in ("stand", "customer"):
            if key in a:
                p = tuple(a[key])
                if not st(*p):
                    errs.append("%s %s not standable at %s" % (a["kind"], key, p))
                elif p not in seen:
                    errs.append("%s %s unreachable at %s" % (a["kind"], key, p))
    entry = bp.meta.get("entry")
    if entry is not None and tuple(entry) not in seen:
        errs.append("porch stairs do not reach the ground entry %s" % (tuple(entry),))
    return errs, seen


def check(bp, stations=()):
    errs, _ = walk(bp)
    placed = {a.get("station") for a in bp.anchors if a["kind"] == "station"}
    for st in stations or ():
        if st not in placed:
            errs.append("station %s missing" % st)
    if bp.meta.get("unplaced_stations"):
        errs.append("unplaced stations " + ", ".join(bp.meta["unplaced_stations"]))
    return errs


PLANT = {B.PLANT_LIGHT, B.PLANT_HULL, *B.PLANT_SLAT}              # (... or a belt climbing on its own frame, a slat at a time)


def floating(bp):
    """Solid blocks of the blueprint (above the ground) that touch nothing at all - a sign of a broken design."""
    out = []
    bl = bp.blocks
    for (x, y, z), v in bl.items():
        if not v[0] or y <= 0 or v[0] in PLANT:                                             # (what a machine of the works is, or its light: the machine stands there)
            continue
        ok = False
        for (dx, dy, dz) in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = bl.get((x + dx, y + dy, z + dz))
            if n and n[0]:
                ok = True
                break
            if y + dy <= 0:
                ok = True
                break
        if not ok:
            out.append((x, y, z))
    return out
