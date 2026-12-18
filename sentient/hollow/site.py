"""Where a hive grows: near a town, just out of its sight.

A site is chosen from the world map alone (ai/routes.py LandMap samples, the map's height grid through
ai/landscape.py ground/line_of_sight - never WorldMap.column in a loop): 110-260 blocks beyond the edge of the town it
grows beside, on dry, nearly level land off the roads, away from every other town, the sites of the lost age and other
hives, on chunks nobody has edited (a saved chunk is never stamped over), and out of the line of sight of every town
near enough to see it - from its rooftops and from eyes all round its edge.  A spot hidden behind a ridge or in a fold of
the land is preferred; failing that, the farthest spot the land allows (still out of the town's sight range).

Generator v2's hives (the three-deck factory, layout.md 18) reach far beyond the compound - their halls lie under the land
round it, up to some 60 blocks from the centre - so their siting reads the plan: its extent (turned with the hive) for the
spacing, the samples and the edited-chunk check; the world map's own segments for exact distances to every river, lake,
road, town site and ancient ruin round the whole extent (`features_reason`); and the cover map - the highest hall cell of
every column outside the compound - for three blocks of natural ground over every hall (`cover_iter`), so no hall ever
opens into a valley, a river bed or the sea.  `candidates2` (the cheap loop, sliced: a generator) finds the best six spots;
`check2` takes them in turn through the exact checks and the cover sweep.  F6 "Hive here" (`here_reason2`) puts its own
spot through the same physical checks and says why it refuses.
"""
import math
import os

from ..ai import landscape as L
from ..ai import routes as R
from ..core.rng import seg_dist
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


# ====================================================================== v2: the factory (layout.md 18)
FLOOR_MIN, FLOOR_MAX = 51, 105       # a v2 hive's floor: its deepest cell (local -39) stays above the lava (world <= 9);
                                     # its top (+20) inside the world (128)
STEP2 = 8                            # the land samples over the turned extent
RIVER_PAD = 14.0                     # a river's width and its widest bank
ROAD_PAD = 6.0                       # a road's width + this from the compound (core and skirt)
LAKE_PAD = 8.0
SITE_K, SITE_PAD = 1.65, 8.0         # a town site's flattened ground (r * 1.65) + this
POI_R = 16.0                         # an ancient site's footprint (22 across) round its centre, + SITE_PAD
HIVE_GAP = 16.0                      # between two hives' extents
COVER = 3                            # natural blocks over every hall's top lining
CORE = (-6, -6, 65, 65)              # the compound with its skirt (local)
COMPOUND = 36                        # its reach from the centre (what could be seen of it above the land)
BLIGHT = 14                          # (stamp.BLIGHT_R) the dead ring round the skirt
REASONS = {
    "height": "the land is too low (or too high) for its decks",
    "water": "water lies over or beside its halls",
    "road": "a road runs through it",
    "site": "a town's ground or an ancient site is too near",
    "hive": "another hive is too near",
    "cover": "too little rock would lie over its halls",
    "changed": "the ground there has been changed",
}


def world_rect(x, z, rot, ext, pad=0.0, w=60, d=60):
    """The world box (x0, z0, x1, z1) of a local rectangle `ext` (x0, z0, x1, z1) of a hive centred at (x, z), turned by
    rot - cells, both ends inclusive - widened by pad."""
    from ..build.blueprint import rotate_xz
    ox, oz = int(x) - w // 2, int(z) - d // 2
    xs, zs = [], []
    for lx, lz in ((ext[0], ext[1]), (ext[2], ext[3]), (ext[0], ext[3]), (ext[2], ext[1])):
        rx, rz = rotate_xz(lx, lz, w, d, rot)
        xs.append(ox + rx)
        zs.append(oz + rz)
    return (min(xs) - pad, min(zs) - pad, max(xs) + pad, max(zs) + pad)


def rect_dist(px, pz, r):
    """From a point to a box of cells (x0, z0, x1, z1) - the cells' squares, x1 and z1 inclusive."""
    dx = max(r[0] - px, 0.0, px - (r[2] + 1))
    dz = max(r[1] - pz, 0.0, pz - (r[3] + 1))
    return math.hypot(dx, dz)


def _clips(ax, az, bx, bz, r):
    """Does the segment cross the box (Liang-Barsky)?"""
    x0, z0, x1, z1 = r[0], r[1], r[2] + 1, r[3] + 1
    dx, dz = bx - ax, bz - az
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, ax - x0), (dx, x1 - ax), (-dz, az - z0), (dz, z1 - az)):
        if p == 0:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            if t > t1:
                return False
            t0 = max(t0, t)
        else:
            if t < t0:
                return False
            t1 = min(t1, t)
    return t0 <= t1


def seg_rect_dist(ax, az, bx, bz, r):
    """From a segment to a box of cells (0 when it crosses it)."""
    if _clips(ax, az, bx, bz, r):
        return 0.0
    out = min(rect_dist(ax, az, r), rect_dist(bx, bz, r))
    for cx, cz in ((r[0], r[1]), (r[2] + 1, r[1]), (r[0], r[3] + 1), (r[2] + 1, r[3] + 1)):
        out = min(out, seg_dist(cx, cz, ax, az, bx, bz)[0])
    return out


def rects_gap(a, b):
    """The gap between two boxes of cells (0 when they meet)."""
    dx = max(a[0] - (b[2] + 1), 0, b[0] - (a[2] + 1))
    dz = max(a[1] - (b[3] + 1), 0, b[1] - (a[3] + 1))
    return math.hypot(dx, dz)


def _feats(wm, r):
    idx = getattr(wm, "_seg_index", None) or {}
    out = []
    seen = set()
    for cx in range(int(math.floor(r[0])) // 64 - 1, int(math.floor(r[2])) // 64 + 2):
        for cz in range(int(math.floor(r[1])) // 64 - 1, int(math.floor(r[3])) // 64 + 2):
            for f in idx.get((cx, cz), ()):
                k = (f[0], f[1] if not isinstance(f[1], list) else tuple(f[1]))
                if k not in seen:
                    seen.add(k)
                    out.append(f)
    return out


def hive_rect(h):
    """Another hive's world box: a v2 hive's extent; a v1 hive's core and skirt."""
    if h.get("extent"):
        return tuple(h["extent"])
    b = h.get("bounds")
    if b:
        return (b[0] - 6, b[1] - 6, b[2] + 6, b[3] + 6)
    return (h["x"] - 36, h["z"] - 36, h["x"] + 35, h["z"] + 35)


def features_reason(sess, x, z, rot, ext, hives=(), skip=None):
    """The exact checks of a spot (layout.md 18.3) round the turned extent + 8 (Rw), from the world map's own segments:
    a river within its width + 14 of Rw, any lake water meeting it (v1 maps: a lake's circle within r + 8; v2: a lake
    cell of the map's grid), a road within its width + 6 of the compound (roads over the deep wings are fine: the cover
    check keeps the rock), a town site within r * 1.65 + 8 or an ancient site within 24, another hive's extent within 16.
    The reason ("water", "road", "site", "hive") or None."""
    wm = sess.wm
    rw = world_rect(x, z, rot, ext, pad=8.0)
    core = world_rect(x, z, rot, CORE)
    for kind, ref in _feats(wm, rw):
        try:
            if kind == "river":
                ri, i = ref
                rv = wm.rivers[ri]
                a, b = rv["pts"][i], rv["pts"][i + 1]
                w = max(float(rv["w"][i]), float(rv["w"][i + 1]))
                if seg_rect_dist(a[0], a[1], b[0], b[1], rw) < w + RIVER_PAD:
                    return "water"
            elif kind == "road":
                ri, i = ref
                rd = wm.roads[ri]
                a, b = rd["pts"][i], rd["pts"][i + 1]
                if seg_rect_dist(a[0], a[1], b[0], b[1], core) < float(rd.get("w", 3)) + ROAD_PAD:
                    return "road"
            elif kind == "lake":
                lk = wm.lakes[ref]
                if rect_dist(lk["x"], lk["z"], rw) < float(lk["r"]) + LAKE_PAD:
                    return "water"
            elif kind == "site":
                st = wm.sites[ref]
                if rect_dist(st["x"], st["z"], rw) < float(st["r"]) * SITE_K + SITE_PAD:
                    return "site"
        except (IndexError, KeyError, TypeError, ValueError):
            continue
    for lk in getattr(wm, "lakes", None) or ():
        if rect_dist(lk["x"], lk["z"], rw) < float(lk["r"]) + LAKE_PAD:
            return "water"                          # (lakes a map did not index)
    lc = getattr(wm, "lake_cells", None)
    if lc:
        G, cell = int(getattr(wm, "G", 0) or 0), int(getattr(wm, "grid_cell", 16) or 16)
        for gx in range(int(math.floor(rw[0])) // cell, int(math.floor(rw[2])) // cell + 1):
            for gz in range(int(math.floor(rw[1])) // cell, int(math.floor(rw[3])) // cell + 1):
                if 0 <= gx < G and 0 <= gz < G and (gz * G + gx) in lc:
                    return "water"
    for poi in getattr(wm, "pois", None) or ():
        if rect_dist(poi["x"], poi["z"], rw) < POI_R + SITE_PAD:
            return "site"
    mine = world_rect(x, z, rot, ext)
    for h in hives or ():
        if skip is not None and h.get("id") == skip:
            continue
        if rects_gap(mine, hive_rect(h)) < HIVE_GAP:
            return "hive"
    return None


def cover_iter(wm, x, z, y, rot, cover, w=60, d=60, batch=64):
    """The cover sweep (layout.md 18.4), a generator: over every column of the cover map (local (x, z) -> the highest
    hall cell's local y, outside the compound) the map's own column must stand at least COVER natural blocks over it, be
    neither water nor sea nor a volcano's ground.  Yields None every `batch` columns; returns the reason ("water",
    "cover") or None (StopIteration.value)."""
    from ..build.blueprint import rotate_xz
    from ..world.worldmap import SEA, BIOME_ID
    bad_b = {BIOME_ID.get(n) for n in ("ocean", "deep_ocean", "volcanic") if n in BIOME_ID}
    ox, oz = int(x) - w // 2, int(z) - d // 2
    n = 0
    for (lx, lz), c in cover.items():
        rx, rz = rotate_xz(lx, lz, w, d, rot)
        h, b, info = wm.column(ox + rx, oz + rz)
        if info and (info.get("water") is not None or info.get("lava") is not None):
            return "water"
        if b in bad_b:
            return "water" if b != BIOME_ID.get("volcanic") else "cover"
        if h < SEA + 1 or h < int(y) + int(c) + COVER:
            return "cover"
        n += 1
        if n % batch == 0:
            yield None
    return None


def run_iter(it):
    """Run a generator of these (cover_iter, candidates2) to its end at once: its return value."""
    try:
        while True:
            next(it)
    except StopIteration as e:
        return e.value


def _chunks_free_rect(sess, r):
    return _chunks_free(sess, r[0], r[1], r[2], r[3])


def candidates2(sess, town, rng, ext, half, hives=(), tries=220, avoid=None, near_min=NEAR_MIN, near_max=NEAR_MAX, slope=9,
                town_pad=1.0, keep=6, stats=None):
    """The cheap loop of v2 siting (layout.md 18.2), a generator that yields after each try (the caller slices it): spots
    `half` (the extent's largest offset from the centre) beyond `town`, away from towns, hives and the player; the
    compound's ground sampled as v1 does (dry, no road, level enough, its floor at 51..105) and v1's flags at its five
    points; then the turned extent's land beyond it sampled every 8 blocks (no water, no bridge); no chunk of the extent
    and its blight ring edited; out of the towns' sight.  Cheapest checks first.  Returns the best `keep` spots, best
    first: [{"x", "z", "y", "rot", "hidden", "d", "score"}].  stats: a dict counting the reasons tries were refused."""
    wm = sess.wm
    lm = R.landmap(wm)
    size = wm.size
    margin = half + 48
    tr = float(town.get("r", 40))
    out = []
    n_hidden = 0
    st = stats if stats is not None else {}

    def no(why):
        st[why] = st.get(why, 0) + 1
    for k in range(tries):
        yield None
        a = rng.random() * math.tau
        dist = tr + rng.uniform(near_min, near_max) + half
        x = int(town["x"] + math.cos(a) * dist)
        z = int(town["z"] + math.sin(a) * dist)
        if not (margin < x < size - margin and margin < z < size - margin):
            no("map")
            continue
        # a living town keeps the compound (what anyone could see of it: its reach COMPOUND) as far as a v1 hive; the halls
        # below come nearer, but never into a town's ground (features_reason: r * 1.65 + 8 from the extent + 8)
        if any(math.hypot(x - t["x"], z - t["z"]) < (float(t.get("r", 40)) * 1.6 + COMPOUND + 30) * town_pad for t in sess.towns
               if not t.get("destroyed")):
            no("town")
            continue
        if any(math.hypot(x - t["x"], z - t["z"]) < float(t.get("r", 40)) * SITE_K + SITE_PAD + 8 + COMPOUND for t in sess.towns):
            no("ruin")                              # (a town's levelled ground under the halls: the exact check would refuse)
            continue
        if any(math.hypot(x - h["x"], z - h["z"]) < max(320.0, half + float(h.get("half", 36)) + 64) for h in hives):
            no("hive")
            continue
        if avoid is not None and math.hypot(x - avoid[0], z - avoid[1]) < avoid[2] + half:
            no("player")
            continue
        ang = math.atan2(z - town["z"], x - town["x"])
        dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        rot = max(range(4), key=lambda r_: dirs[r_][0] * math.cos(ang) + dirs[r_][1] * math.sin(ang))
        core = world_rect(x, z, rot, CORE)
        # the compound's ground (as v1: 7 x 7 samples): dry, no road, level enough, at a height the decks fit
        hs = []
        bad = None
        for X in range(int(core[0]), int(core[2]) + 2, 11):
            for Z in range(int(core[1]), int(core[3]) + 2, 11):
                h, water, b, road, bridge = lm.column(X, Z)
                if water is not None or bridge is not None:
                    bad = "water"
                    break
                if road:
                    bad = "road"
                    break
                hs.append(h)
            if bad:
                break
        if bad or not hs:
            no(bad or "land")
            continue
        lo, hi = min(hs), max(hs)
        if hi - lo > slope:
            no("slope")
            continue
        hs.sort()
        y = int(round(hs[len(hs) // 2]))
        if not (FLOOR_MIN <= y <= FLOOR_MAX):
            no("height")
            continue
        flags_bad = False
        for px, pz in (((core[0] + core[2]) // 2, (core[1] + core[3]) // 2), (core[0], core[1]), (core[2], core[3]),
                       (core[0], core[3]), (core[2], core[1])):
            hh, bb, info = wm.column(int(px), int(pz))
            if info and (info.get("site") is not None or info.get("lava") is not None or info.get("ice") or
                         info.get("water") is not None or info.get("road") is not None):
                flags_bad = True
                break
        if flags_bad:
            no("flags")
            continue
        # the land over the wings beyond it: no water, no bridge (exactly checked later, with the cover over every hall)
        rext = world_rect(x, z, rot, ext)
        X = rext[0]
        while X <= rext[2] and not bad:
            Z = rext[1]
            while Z <= rext[3]:
                if not (core[0] <= X <= core[2] and core[1] <= Z <= core[3]):
                    h, water, b, road, bridge = lm.column(X, Z)
                    if water is not None or bridge is not None:
                        bad = "wing water"
                        break
                Z += STEP2
            X += STEP2
        if bad:
            no(bad)
            continue
        if not _chunks_free_rect(sess, (rext[0] - BLIGHT, rext[1] - BLIGHT, rext[2] + BLIGHT, rext[3] + BLIGHT)):
            no("changed")
            continue
        seen = seen_from(sess, lm, x, z, y + HIVE_TOP, 36)
        hidden = not seen
        score = (100.0 if hidden else 0.0) - (dist - tr) * 0.05 - (hi - lo) * 0.8 + rng.random() * 2.0
        out.append({"x": x, "z": z, "y": y, "rot": rot, "hidden": hidden, "d": round(dist - tr - half, 1), "score": score})
        n_hidden += 1 if hidden else 0
        if n_hidden >= keep or (n_hidden and k > 60):
            break
    out.sort(key=lambda c: -c["score"])
    return out[:keep]


def check2(sess, cand, ext, cover, hives=(), skip=None):
    """A candidate spot through the exact checks and the cover sweep (a generator: yields while it sweeps); returns the
    reason it fails or None."""
    why = features_reason(sess, cand["x"], cand["z"], cand["rot"], ext, hives, skip)
    if why:
        return why
    why = yield from cover_iter(sess.wm, cand["x"], cand["z"], cand["y"], cand["rot"], cover)
    return why


def here_reason2(sess, x, z, y, rot, ext, cover, hives=()):
    """F6 "Hive here" (layout.md 18.5): the admin's spot through the same physical checks as a rolled one - the floor's
    height, the waters, town sites and ruins, other hives, the cover over every hall, edited ground over the extent and
    its blight ring - but no town spacing (the admin's choice).  A generator (yields while it sweeps); returns the reason
    (a key of REASONS) or None."""
    if not (FLOOR_MIN <= int(y) <= FLOOR_MAX):
        return "height"
    r = world_rect(x, z, rot, ext)
    if not _chunks_free_rect(sess, (r[0] - BLIGHT, r[1] - BLIGHT, r[2] + BLIGHT, r[3] + BLIGHT)):
        return "changed"                            # (first: the admin's own edits are the likeliest reason, and the cheapest)
    why = features_reason(sess, x, z, rot, ext, hives)
    if why:
        return why
    why = yield from cover_iter(sess.wm, x, z, y, rot, cover)
    if why:
        return why
    return None
