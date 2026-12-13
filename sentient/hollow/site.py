"""Where a hive grows: near a town, just out of its sight.

A site is chosen from the world map alone (ai/routes.py LandMap samples, the map's height grid through
ai/landscape.py ground/line_of_sight - never WorldMap.column in a loop): 110-260 blocks beyond the edge of the town it
grows beside, on dry, nearly level land off the roads, away from every other town, the sites of the lost age and other
hives, on chunks nobody has edited (a saved chunk is never stamped over), and out of the line of sight of every town
near enough to see it - from its rooftops and from eyes all round its edge.  A spot hidden behind a ridge or in a fold of
the land is preferred; failing that, the farthest spot the land allows (still out of the town's sight range).
"""
import math
import os

from ..ai import landscape as L
from ..ai import routes as R
from ..world.chunk import CS

HIVE_TOP = 11.0           # how high the hive stands above its ground (the wall crowns and the pad's lights)
SEE_RANGE = 420.0         # beyond this from a town's edge nobody there could make it out anyway
NEAR_MIN, NEAR_MAX = 110.0, 260.0


def _eyes(lm, t):
    """Where people in town `t` could look from: its roofs and towers, and its edge."""
    out = [(t["x"], t["z"], L.ground(lm, t["x"], t["z"]) + L.LM_TOP.get(t.get("type"), 9))]
    r = float(t.get("r", 40))
    for f in (0.5, 1.0, 1.3):
        for k in range(12):
            a = k * math.tau / 12
            x = t["x"] + math.cos(a) * r * f
            z = t["z"] + math.sin(a) * r * f
            out.append((x, z, L.ground(lm, x, z) + 1.6))
    return out


def seen_from(sess, lm, x, z, top, wall_r, towns=None):
    """The towns from which a thing at (x, z) rising to `top` can be seen (a list of town ids)."""
    skip = min(24.0, 6.0 + wall_r * 0.5)
    seen = []
    for t in towns if towns is not None else sess.towns:
        if t.get("destroyed"):
            continue
        d = math.hypot(x - t["x"], z - t["z"]) - float(t.get("r", 40))
        if d > SEE_RANGE:
            continue
        for ex, ez, ey in _eyes(lm, t):
            if L.line_of_sight(lm, ex, ey, ez, x, top, z, skip_end=skip):
                seen.append(t["id"])
                break
    return seen


def _chunks_free(sess, x0, z0, x1, z1):
    """No chunk of the footprint has been edited (a saved file, or touched in memory)."""
    w = sess.world
    for cx in range(int(x0) >> 4, (int(x1) >> 4) + 1):
        for cz in range(int(z0) >> 4, (int(z1) >> 4) + 1):
            c = w.chunks.get((cx, cz))
            if c is not None and getattr(c, "touched", False):
                return False
            try:
                if os.path.exists(w._chunk_path(cx, cz)):
                    return False
            except Exception:
                return False
    return True


def choose_site(sess, town, rng, half, hives=(), tries=220, avoid=None):
    """A site for a hive reaching `half` blocks from its centre in every direction (footprint and skirt), grown beside
    `town`.  Returns {"x", "z", "y", "rot", "hidden", "d"} or None.  `y` is the height of the ground the compound is
    levelled to (its floor blocks); `rot` turns the hive so its gate faces away from the town.  Crowded land gets a
    second, wider look (farther out, steeper ground) before the town is given up on."""
    best = _choose(sess, town, rng, half, hives, tries, NEAR_MIN, NEAR_MAX, 9, avoid=avoid)
    if best is None:
        best = _choose(sess, town, rng, half, hives, tries, NEAR_MIN * 0.8, NEAR_MAX * 1.6, 13, town_pad=0.7, avoid=avoid)
    return best


def _choose(sess, town, rng, half, hives, tries, near_min, near_max, slope, town_pad=1.0, avoid=None):
    wm = sess.wm
    lm = R.landmap(wm)
    size = wm.size
    margin = half + 48
    best = None
    tr = float(town.get("r", 40))
    for k in range(tries):
        a = rng.random() * math.tau
        dist = tr + rng.uniform(near_min, near_max) + half
        x = int(town["x"] + math.cos(a) * dist)
        z = int(town["z"] + math.sin(a) * dist)
        if not (margin < x < size - margin and margin < z < size - margin):
            continue
        if any(math.hypot(x - t["x"], z - t["z"]) < (float(t.get("r", 40)) * 1.6 + half + 30) * town_pad for t in sess.towns
               if not t.get("destroyed")):
            continue
        if any(math.hypot(x - h["x"], z - h["z"]) < 320 for h in hives):
            continue
        if avoid is not None and math.hypot(x - avoid[0], z - avoid[1]) < avoid[2] + half:
            continue                    # (never where the player could watch it grow out of the ground)
        hs = []
        bad = False
        step = max(6, half // 3)
        for dx in range(-half, half + 1, step):
            for dz in range(-half, half + 1, step):
                h, water, b, road, bridge = lm.column(x + dx, z + dz)
                if water is not None or bridge is not None or (road and abs(dx) < half - 4 and abs(dz) < half - 4):
                    bad = True
                    break
                hs.append(h)
            if bad:
                break
        if bad or not hs:
            continue
        lo, hi = min(hs), max(hs)
        if hi - lo > slope or lo <= 50:
            continue
        flags_bad = False
        for dx, dz in ((0, 0), (-half, -half), (half, half), (-half, half), (half, -half)):
            hh, bb, info = wm.column(x + dx, z + dz)
            if info and (info.get("site") is not None or info.get("lava") is not None or info.get("ice") or info.get("water") is not None
                         or info.get("road") is not None and abs(dx) < half - 4):
                flags_bad = True
                break
        if flags_bad:
            continue
        if not _chunks_free(sess, x - half, z - half, x + half, z + half):
            continue
        hs.sort()
        y = int(round(hs[len(hs) // 2]))
        seen = seen_from(sess, lm, x, z, y + HIVE_TOP, half)
        hidden = not seen
        # the gate (the hive's local north, -z) faces away from the town
        ang = math.atan2(z - town["z"], x - town["x"])               # direction town -> hive
        # local -z rotated by rot: rot 0 -> (0,-1), 1 -> (1,0), 2 -> (0,1), 3 -> (-1,0)
        dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        want = (math.cos(ang), math.sin(ang))
        rot = max(range(4), key=lambda r_: dirs[r_][0] * want[0] + dirs[r_][1] * want[1])
        score = (100.0 if hidden else 0.0) - (dist - tr) * 0.05 - (hi - lo) * 0.8 + rng.random() * 2.0
        cand = {"x": x, "z": z, "y": y, "rot": rot, "hidden": hidden, "d": round(dist - tr - half, 1), "score": score}
        if best is None or score > best["score"]:
            best = cand
        if hidden and k > 30:
            break
    if best is not None:
        best.pop("score", None)
    return best
