"""Getting a lot ready to build on (generation 4: a lot lies as the land lies, and things grow on it).

Before a crew lays the first block it fells what trees stand on the lot, digs away the ground that lies above its level and fills
what lies below it, a pace all round included, so that there is somewhere to stand.  The work is shared out in jobs a builder walks
to and does with an axe or a shovel; the timber goes to the town's stock.  proj["site"] holds what is left to do:
  {"trees": [[x, y, z]], "cols": [[x, z, height above the lot]], "who": {job key: [npc id, until]}, "tries": {job key: n}}
and proj["cleared"] is set once there is nothing left (and at once, for a lot nobody need clear).
"""
import math

from ..core import errors
from ..world import blocks as B

LOGS = set(B.LOG.values())
LEAVES = set(B.LEAVES.values())
UP = 26                       # how high over the lot what grows there is looked for
CLUSTER = 9                   # columns dug from one place


def _ground(bid):
    return bool(bid) and B.SOLID[bid] and bid not in LOGS and bid not in LEAVES and B.SHAPE[bid] in ("cube", "farmland", "slab") and not B.CONTAINER[bid] and not B.IS_STATION[bid]


def _area(proj):
    p = proj.get("plot") or {}
    return (p["x0"] - 1, p["z0"] - 1, p["x1"] + 1, p["z1"] + 1) if p else None


def _measure(w, x, z, y, inside):
    """How far a column's ground is from the lot's level: blocks to take away (+) or to fill (-), None if it is not loaded."""
    top = None
    for yy in range(y + 12, y - 7, -1):
        v = w.get(x, yy, z)
        if v is None:
            return None
        if _ground(v):
            top = yy
            break
    if top is None:
        top = y - 7
    leaf = any(w.get(x, yy, z) in LEAVES for yy in range(y + 1, y + 15))
    want = y - 1 if inside and top < y else y
    d = top - want
    if d == 0 and leaf:
        return 0.5                                             # (only boughs hanging over it)
    return d


def survey(reg, tid, proj):
    """What there is to do on a lot (kept in proj["site"]); None while it is not loaded."""
    w = reg.s.world
    a = _area(proj)
    if a is None or proj.get("kind") == "addition":
        return {"trees": [], "cols": [], "who": {}, "tries": {}}
    y = proj.get("y")
    if y is None:
        y = proj["y"] = reg.project_y(tid, proj)
    plot = proj["plot"]
    from ..build.city_engine import kept_plan
    if getattr(reg.s, "running", False) and not reg.planned(reg.town(tid)):
        return None                                                # (the plan of the town is being drawn up: a moment)
    streets = kept_plan(reg.town(tid), reg.s.seed)["streets"]
    trees, cols = [], []
    for x in range(a[0], a[2] + 1):
        for z in range(a[1], a[3] + 1):
            inside = plot["x0"] <= x <= plot["x1"] and plot["z0"] <= z <= plot["z1"]
            if not inside and ((x, z) in streets or reg.building_at(x, z) not in (None, reg.by_key.get(proj.get("key")))):
                continue
            for yy in range(y - 3, y + UP):
                v = w.get(x, yy, z)
                if v is None:
                    return None
                if v in LOGS and w.get(x, yy - 1, z) not in LOGS:
                    if not any(abs(t[0] - x) <= 1 and abs(t[2] - z) <= 1 and abs(t[1] - yy) <= 3 for t in trees):
                        trees.append([x, yy, z])
                    break
            d = _measure(w, x, z, y, inside)
            if d is None:
                return None
            if d and -7 < d < 12:
                cols.append([x, z, d])
    return {"trees": trees, "cols": cols, "who": {}, "tries": {}}


def next_job(reg, tid, proj, npc, now):
    """The next piece of site work for a builder: a job, "wait" while others finish the last of it, or None when the lot is clear."""
    if proj.get("cleared") or proj.get("progress", 0) > 60 or proj.get("kind") == "addition":
        proj["cleared"] = True
        proj.pop("site", None)
        return None
    s = proj.get("site")
    if s is None:
        s = survey(reg, tid, proj)
        if s is None:
            return "wait"
        proj["site"] = s
    who = s["who"] = {k: v for k, v in s["who"].items() if v[1] > now}
    y = proj["y"]
    px, pz = npc.pos[0], npc.pos[2]
    free = [t for t in s["trees"] if "t%d,%d" % (t[0], t[2]) not in who]
    if free:
        t = min(free, key=lambda q: (q[0] - px) ** 2 + (q[2] - pz) ** 2)
        k = "t%d,%d" % (t[0], t[2])
        who[k] = [npc.id, now + 45.0]
        return {"k": "tree", "key": k, "c": list(t), "near": 1.9, "t": 5.0, "say": "felling a tree"}
    taken = {c for v in who.values() if len(v) > 2 for c in map(tuple, v[2])}
    free = [c for c in s["cols"] if (c[0], c[1]) not in taken]
    if not s["trees"] and free:
        # the highest ground first, near where they are
        c = max(free, key=lambda q: (q[2] if q[2] > 0 else 0) * 3.0 - math.hypot(q[0] - px, q[1] - pz))
        near = sorted(free, key=lambda q: (q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2)[:CLUSTER]
        near = [q for q in near if (q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2 <= 8]
        k = "c%d,%d" % (c[0], c[1])
        who[k] = [npc.id, now + 45.0, [[q[0], q[1]] for q in near]]
        n = sum(abs(q[2]) for q in near)
        return {"k": "dig", "key": k, "c": [c[0], int(y + max(0, math.floor(c[2]))), c[1]], "cols": near, "near": 3.0, "t": min(8.0, 1.0 + n * 0.3),
                "say": "digging out the ground" if c[2] > 0.6 else "filling the ground" if c[2] < 0 else "cutting back the boughs"}
    if s["trees"] or s["cols"]:
        return "wait"
    proj["cleared"] = True
    proj.pop("site", None)
    try:
        hold_banks(reg, tid, proj)
    except Exception:
        errors.report("holding the banks of a lot", what=proj.get("key"))
    return None


SOIL = {B.bid(n) for n in ("dirt", "grass", "coarse_dirt", "podzol", "sand", "red_sand", "gravel", "mud", "clay", "moss_block", "dry_grass", "snow_block", "cracked_earth", "ash")}
TURF = {B.bid(n) for n in ("grass", "podzol", "sand", "red_sand", "moss_block", "dry_grass", "coarse_dirt", "cracked_earth", "snow_block")}


def hold_banks(reg, tid, proj):
    """What the levelling left: where the lot stands up out of the land, or the land above it, its face is laid up in the stone the
    people of the town hold their banks with; the margin round the house is what the ground about it is."""
    w, a, y = reg.s.world, _area(proj), proj.get("y")
    if a is None or y is None:
        return 0
    from .roadworks import HOLD
    hold = B.bid(HOLD.get((reg.town(tid) or {}).get("culture"), "cobblestone"))
    cause = ("construction", tid)
    ring = [(x, z) for x in range(a[0], a[2] + 1) for z in range(a[1], a[3] + 1) if x in (a[0], a[2]) or z in (a[1], a[3])]
    seen, n = {}, 0

    def top(x, z):
        for yy in range(y + 10, y - 9, -1):
            v = w.get(x, yy, z)
            if v is None:
                return None, 0
            if _ground(v):
                return yy, v
        return y - 9, 0
    out = []
    for (x, z) in ring:
        for dx, dz in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            q = (x + dx, z + dz)
            if a[0] <= q[0] <= a[2] and a[1] <= q[1] <= a[3]:
                continue
            t, v = top(*q)
            if t is None:
                continue
            out.append(((x, z), q, t))
            if v in TURF:
                seen[v] = seen.get(v, 0) + 1
    turf = max(seen, key=seen.get) if seen else B.bid("grass")
    for (x, z) in ring:
        if w.get(x, y, z) == B.bid("dirt") and not w.get(x, y + 1, z):
            w.set(x, y, z, turf, 0, cause)
            n += 1
    for (x, z), q, t in out:
        if y - t >= 2:                                           # (it stands up out of the land)
            for yy in range(t + 1, y):
                if w.get(x, yy, z) in SOIL:
                    w.set(x, yy, z, hold, 0, cause)
                    n += 1
        elif t - y >= 2 and reg.building_at(*q) is None:         # (it is cut into it)
            for yy in range(y + 1, t):
                if w.get(q[0], yy, q[1]) in SOIL:
                    w.set(q[0], yy, q[1], hold, 0, cause)
                    n += 1
    return n


def give_up(proj, job):
    """No way to it (or it came to nothing): the next one tries; the third time it is done from wherever they are."""
    s = proj.get("site")
    if s is None:
        return False
    s["who"].pop(job["key"], None)
    n = s["tries"][job["key"]] = s["tries"].get(job["key"], 0) + 1
    return n >= 2


def tree(w, x, y, z):
    """The natural tree a trunk belongs to: (its logs, its leaves)."""
    logs, todo = set(), [(x, y, z)]
    while todo and len(logs) < 260:
        c = todo.pop()
        if c in logs or w.get(*c) not in LOGS:
            continue
        logs.add(c)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    n = (c[0] + dx, c[1] + dy, c[2] + dz)
                    if n not in logs and abs(n[0] - x) <= 9 and abs(n[2] - z) <= 9:
                        todo.append(n)
    leaves, seen, ring = set(), set(logs), list(logs)
    for _ in range(5):
        nxt = []
        for c in ring:
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                n = (c[0] + dx, c[1] + dy, c[2] + dz)
                if n in seen:
                    continue
                seen.add(n)
                if w.get(*n) in LEAVES:
                    leaves.add(n)
                    nxt.append(n)
        ring = nxt
    return logs, leaves


def do(reg, tid, proj, job, npc):
    """The job is done: the tree is down, the ground lies level."""
    w = reg.s.world
    s = proj.get("site")
    if s is None:
        return 0
    cause = ("construction", tid)
    s["who"].pop(job["key"], None)
    n = 0
    if job["k"] == "tree":
        x, y, z = job["c"]
        logs, leaves = tree(w, x, y, z)
        for c in leaves:
            w.set(c[0], c[1], c[2], 0, 0, cause)
        for c in logs:
            w.set(c[0], c[1], c[2], 0, 0, cause)
        n = len(logs)
        s["trees"] = [t for t in s["trees"] if t != job["c"] and w.get(t[0], t[1], t[2]) in LOGS]
        st = reg.state.get(tid)
        if st is not None and n:
            st["stock"]["wood"] = st["stock"].get("wood", 0.0) + n * 1.5
        return n
    y, plot = proj["y"], proj["plot"]
    dirt = B.bid("dirt")
    done = set()
    for x, z, _d in job["cols"]:
        inside = plot["x0"] <= x <= plot["x1"] and plot["z0"] <= z <= plot["z1"]
        done.add((x, z))
        for yy in range(y + 15, y, -1):
            v = w.get(x, yy, z)
            if v and (_ground(v) or v in LEAVES or B.REPLACEABLE[v] or B.SHAPE[v] in ("cross", "layer", "carpet")) and not reg._body_in(x, yy, z):
                w.set(x, yy, z, 0, 0, cause)
                n += 1
        for yy in range(y - 1 if inside else y, y - 7, -1):
            v = w.get(x, yy, z)
            if v is None or _ground(v):
                break
            if not reg._body_in(x, yy, z):
                w.set(x, yy, z, dirt, 0, cause)
                n += 1
    s["cols"] = [c for c in s["cols"] if (c[0], c[1]) not in done]
    return n
