"""How a place grows over the land (generation 4).

A town is planned once, when its world is made.  What comes after - a lane beyond the last houses, the lots along it, the high road to
the next valley, a village that was not there a year ago - is laid out here, over the land as it lies:

  * a *way* (a lane, a road) is a line of cells.  It is looked for the way people wear a path: over a ribbon of ground each side of the
    straight line, whichever way climbs least, keeps off the water and turns no more than it must (`ribbon`).  Then it is given its
    levels, in half blocks: no steeper than half a step a pace where the land allows it, a bump cut through, a dip filled, a deck
    thrown over water (`levels`);
  * *lots* are measured out along a lane on both sides, each facing it and lying at its level before the door (`lots_along`), never on
    wet ground nor on a slope a cellar would fall out of;
  * where a lane is staked is a judgement: every street end and several headings are tried, and each is given its points - level
    ground, dry feet, near the square, a view, room for houses, wood at hand (`stake`; the weights are the town's own, ai/buildmind4).

Everything here is pure: from (the land, what stands already, a random stream) to plain lists that can be saved.  sim/roadworks.py lays
it in the world.  The long searches are generators: they hand back control every so often (None) and end with their result.
"""
import math

from ..core.rng import clamp
from ..world import blocks as B, kit as K

NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
b = B.bid
WATER_BID = b("water")

# what a new lane is called, by the people (the second list where it climbs)
LANES = {
    "hearth": (("Thatcher", "Miller", "Orchard", "Bramble", "Plough", "Cooper", "Goose", "Alder", "Candle", "Sexton"), ("{}'s Lane", "{} Row", "{} End", "{} Lane"), ("{} Rise", "{} Hill", "{} Bank")),
    "iron": (("Boiler", "Piston", "Foundry", "Rivet", "Coal", "Tender", "Valve", "Slag", "Whistle", "Crank"), ("{} Street", "{} Row", "{} Cut", "{} Yard"), ("{} Hill", "{} Steps")),
    "sun": (("Potters", "Lamps", "Date Palms", "Three Wells", "Scribes", "Saffron", "Copper", "Doves"), ("Street of the {}", "Way of the {}"), ("Stair of the {}",)),
    "frost": (("Kettle", "Seal", "Rime", "Whale", "Raven", "Birch", "Smoke", "Ember"), ("{}gata", "{}gard", "{}stig"), ("{}brekka", "{}stig")),
    "verdant": (("Fern", "Heron", "Vine", "Cistern", "Mango", "Frog", "Lotus", "Moss"), ("{} Walk", "{} Way", "{} Path"), ("{} Steps", "{} Terrace")),
    "aurelian": (("Nova", "Fabrorum", "Aquae", "Lauri", "Fullonum", "Figuli", "Vitraria", "Olearia"), ("Via {}", "Vicus {}"), ("Clivus {}", "Scalae {}")),
    "meridian": (("Cedar", "Harbor", "Jefferson", "Sunset", "Franklin", "Maple", "Lincoln", "Canal", "Mercer", "Division"), ("{} Street", "{} Avenue", "{} Court", "{} Drive"), ("{} Heights", "{} Hill Road")),
    "ashen": (("Rust", "Ditch", "Sump", "Bone", "Tyre", "Cable", "Drum", "Ash"), ("{} Cut", "{} Row", "{} Crawl"), ("{} Heap", "{} Climb")),
    "stone": (("Adit", "Cairn", "Granite", "Deep", "Lode", "Anvil", "Lantern", "Echo"), ("{} Level", "{} Row", "{} Way"), ("{} Stair", "{} Gallery")),
    "neo": (("Kawabe", "Yanagi", "Tera", "Hikari", "Kaji", "Matsu", "Suzume", "Kiri", "Ame"), ("{}-dori", "{}-yokocho"), ("{}-zaka",)),
    "elder": (("Embers", "the Quiet", "Blue Fire", "Echoes", "the Long Sleep", "Salt"), ("Way of {}", "Walk of {}"), ("Stair of {}",)),
}


class Land:
    """The land as the map has it, looked at a column at a time and remembered: (top block, level of the water over it or 0)."""

    def __init__(self, wm):
        self.wm, self.c = wm, {}
        self.size = int(getattr(wm, "size", 4096))
        self.n = 0

    def __call__(self, x, z):
        c = (int(x), int(z))
        v = self.c.get(c)
        if v is None:
            self.n += 1
            h, _biome, info = self.wm.column(c[0], c[1])
            w = info.get("water") if info else None
            if w is None and h < 47:
                w = 47
            v = self.c[c] = (int(h), int(w) if w is not None and w > h else 0)
            if len(self.c) > 60000:
                self.c.clear()
                self.c[c] = v
        return v

    def inside(self, x, z, m=24):
        return m < x < self.size - m and m < z < self.size - m


# ================================================================================================ a line over the land
def line(ax, az, bx, bz):
    """The cells of a straight line from a to b (each a neighbour of the last, corners allowed)."""
    dx, dz = bx - ax, bz - az
    n = max(abs(dx), abs(dz))
    if n == 0:
        return [(ax, az)]
    return [(int(round(ax + dx * i / float(n))), int(round(az + dz * i / float(n)))) for i in range(n + 1)]


def ribbon(land, pts, reach=10, step=2, climb=1.0, turn=1.0, bar=None, loose=False, every=40):
    """(generator) The line a way takes from the first of pts to the last: within `reach` of the straight lines between them, wherever
    it climbs and turns least and stays dry.  bar(x, z): where it may not go.  loose: it may end anywhere across the ribbon.
    Returns its cells [(x, z)], or None if there is no way through."""
    rows = []                                                 # (x, z, unit normal) every `step` along
    left = 0.0
    for i in range(len(pts) - 1):
        (ax, az), (bx, bz) = pts[i][:2], pts[i + 1][:2]
        L = math.hypot(bx - ax, bz - az)
        if L < 0.5:
            continue
        ux, uz = (bx - ax) / L, (bz - az) / L
        d = left
        while d < L:
            rows.append((ax + ux * d, az + uz * d, -uz, ux))
            d += step
        left = d - L
    if len(rows) < 2:
        return None
    lx, lz = pts[-1][:2]
    rows.append((lx, lz, rows[-1][2], rows[-1][3]))
    m = reach // step
    INF = 1e18
    n = len(rows)

    def at(k, j):
        x, z, nx, nz = rows[k]
        return int(round(x + nx * j * step)), int(round(z + nz * j * step))
    cost = [INF] * (2 * m + 1)
    cost[m] = 0.0
    prev_h = [land(*at(0, j - m))[0] if j == m else 0 for j in range(2 * m + 1)]
    back = []
    looked = 0
    for k in range(1, n):
        new, frm, hs = [INF] * (2 * m + 1), [-1] * (2 * m + 1), [0] * (2 * m + 1)
        room = m if loose else min(m, n - 1 - k)              # (it has to come back to the line by the end)
        for q in range(max(0, m - min(k, room)), min(2 * m, m + min(k, room)) + 1):
            c = at(k, q - m)
            looked += 1
            if looked % every == 0:
                yield None
            if not land.inside(*c) or bar is not None and bar(*c):
                continue
            h, w = land(*c)
            if w:
                h = w + 1
            hs[q] = h
            own = abs(q - m) * 0.05 + (5.0 * step if w else 0.0)
            for p in (q - 1, q, q + 1):
                if 0 <= p <= 2 * m and cost[p] < INF:
                    rise = abs(h - prev_h[p]) / float(step)
                    v = cost[p] + own + step + turn * abs(p - q) * 1.3 + climb * (rise * 2.2 + max(0.0, rise - 0.5) * 9.0) * step
                    if v < new[q]:
                        new[q], frm[q] = v, p
        if min(new) >= INF:
            return None
        cost, prev_h = new, hs
        back.append(frm)
    if loose:
        q = min(range(2 * m + 1), key=lambda i: cost[i])
    else:
        q = m if cost[m] < INF else min(range(2 * m + 1), key=lambda i: cost[i])
    way = [at(n - 1, q - m)]
    for k in range(n - 2, -1, -1):
        q = back[k][q]
        way.append(at(k, q - m))
    way.reverse()
    out = [way[0]]
    for c in way[1:]:
        out += line(out[-1][0], out[-1][1], c[0], c[1])[1:]
    # no needless knee: a corner cut where the cells before and after it already touch
    k = 1
    while k < len(out) - 1:
        if max(abs(out[k - 1][0] - out[k + 1][0]), abs(out[k - 1][1] - out[k + 1][1])) <= 1:
            del out[k]
        else:
            k += 1
    return out


def levels(land, cells, first=None, last=None):
    """The level of each cell of a way, in half blocks (2 * y: a whole block, 2 * y + 1: with a half step on it), and which of them are
    bridges: [half], [bool].  first, last: the levels it has to meet at its ends."""
    n = len(cells)
    H, wet = [], []
    for c in cells:
        h, w = land(*c)
        wet.append(bool(w))
        H.append(2 * (w + 1) if w else 2 * h)
    out = None
    for s in (1, 2):                                          # (half a step a pace; where the land is too steep for that, a whole one)
        lo, hi = list(H), list(H)
        for i in range(1, n):
            lo[i] = min(lo[i], lo[i - 1] + s)
            hi[i] = max(hi[i], hi[i - 1] - s)
        for i in range(n - 2, -1, -1):
            lo[i] = min(lo[i], lo[i + 1] + s)
            hi[i] = max(hi[i], hi[i + 1] - s)
        L = [(p + q) // 2 for p, q in zip(lo, hi)]
        # never lower than its bridges
        need = [H[i] if wet[i] else -10 ** 6 for i in range(n)]
        for i in range(1, n):
            need[i] = max(need[i], need[i - 1] - s)
        for i in range(n - 2, -1, -1):
            need[i] = max(need[i], need[i + 1] - s)
        L = [max(p, q) for p, q in zip(L, need)]
        for end, v in ((0, first), (n - 1, last)):
            if v is not None:
                for i in range(n):
                    d = abs(i - end) * s
                    L[i] = int(clamp(L[i], v - d, v + d))
        off = max(abs(L[i] - H[i]) for i in range(n))
        out = L
        if off <= 7:                                         # (no cut and no bank deeper than three blocks and a half, unless it must be)
            break
    # a bridge is as long as its gap, and a pace at each end
    br = [wet[i] or out[i] - H[i] >= 6 for i in range(n)]
    return out, br


def way(cells, half, bridge, w=1):
    """A way as it is kept: {"c": [[x, z, level in half blocks, 1 if a bridge]], "w": how many cells wide each side of its middle}."""
    return {"c": [[c[0], c[1], int(h), 1 if q else 0] for c, h, q in zip(cells, half, bridge)], "w": int(w)}


_ROUND = {0: ((0, 0),), 1: ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)),
          2: tuple((dx, dz) for dx in range(-2, 3) for dz in range(-2, 3) if dx * dx + dz * dz <= 6)}


def spread(w):
    """Every cell of a way: {(x, z): (level in half blocks, index of the cell of the middle line it goes with, how far from it - in
    cells -, bridge)}."""
    out, best = {}, {}
    for i, (x, z, h, br) in enumerate(w["c"]):
        for dx, dz in _ROUND[min(2, w["w"])]:
            d = dx * dx + dz * dz
            c = (x + dx, z + dz)
            if c not in best or d < best[c]:
                best[c] = d
                out[c] = (h, i, max(abs(dx), abs(dz)), br)
    return out


# ================================================================================================ lots along a lane
def lots_along(land, w, taken, rng, wide=(11, 15), deep=(13, 16), gap=(0, 2), first=2, most=12, y_off=0, max_fall=6.0):
    """Lots each side of a lane, facing it.  taken(x0, z0, x1, z1) -> is any of that ground somebody's (or a street)?
    Returns [{"x0", "z0", "x1", "z1", "rot", "y", "i" (how far along the lane), "side"}], in the order one comes to them."""
    c = w["c"]
    half_w = w["w"] + 1                                       # (the lane, and a verge)
    ax = 0 if abs(c[-1][0] - c[0][0]) >= abs(c[-1][1] - c[0][1]) else 1          # it runs along x, or along z
    way_ = 1 if c[-1][ax] >= c[0][ax] else -1
    first_at = {}
    for i, q in enumerate(c):
        first_at.setdefault(q[ax], []).append((q[1 - ax], q[2], i, q[3]))
    a0, a1 = c[0][ax], c[-1][ax]
    out = []
    for side in (1, -1):
        a = a0 + way_ * first
        while (a1 - a) * way_ >= wide[0] - 1 and len(out) < most:
            W = min(rng.randint(wide[0], wide[1]), abs(a1 - a) + 1)
            D = rng.randint(deep[0], deep[1])
            lo, hi = (a, a + W - 1) if way_ > 0 else (a - W + 1, a)
            mid = (lo + hi) // 2
            cells = [q for v in range(lo, hi + 1) for q in first_at.get(v, ())]
            here = first_at.get(mid) or cells
            if not cells or any(q[3] for q in cells):
                a += way_ * 3
                continue
            lat = max(q[0] for q in cells) if side > 0 else min(q[0] for q in cells)
            f = lat + side * (half_w + 1)
            b0, b1 = (f, f + D - 1) if side > 0 else (f - D + 1, f)
            x0, z0, x1, z1 = (lo, b0, hi, b1) if ax == 0 else (b0, lo, b1, hi)
            rot = (0 if side > 0 else 2) if ax == 0 else (3 if side > 0 else 1)          # (the front looks at the lane)
            lvl = here[0][1] >> 1
            ok = land.inside(x0, z0) and land.inside(x1, z1) and not taken(x0 - 1, z0 - 1, x1 + 1, z1 + 1)
            if ok:
                hs = [land(x, z) for x in (x0, (x0 + x1) // 2, x1) for z in (z0, (z0 + z1) // 2, z1)]
                hh = [h for h, _w in hs]
                if any(v for _h, v in hs) or max(hh) - min(hh) > max_fall or not -4.0 <= sum(hh) / 9.0 - lvl <= 5.0:
                    ok = False
            if ok:
                y = lvl + y_off
                out.append({"x0": x0, "z0": z0, "x1": x1, "z1": z1, "rot": rot, "y": y, "i": min(q[2] for q in here), "side": side,
                            "fall": max(hh) - min(hh)})
                a += way_ * (W + rng.randint(gap[0], gap[1]))
            else:
                a += way_ * 3
    # no two on the same ground (a lane that bends)
    keep = []
    for l_ in sorted(out, key=lambda q: q["i"]):
        if all(l_["x1"] < k["x0"] or l_["x0"] > k["x1"] or l_["z1"] < k["z0"] or l_["z0"] > k["z1"] for k in keep):
            keep.append(l_)
    return keep


# ================================================================================================ where the next lane goes
FEATURES = ("level ground", "dry ground", "near the square", "a view", "room for houses", "wood at hand", "water near by", "out of the wind")


def judge(land, w, lots, cx, cz, R):
    """What there is to be said for a lane: FEATURES, each 0..1."""
    hs = [land(l_["x0"] + 5, l_["z0"] + 5)[0] for l_ in lots] or [land(w["c"][-1][0], w["c"][-1][1])[0]]
    fall = sum(l_["fall"] for l_ in lots) / max(1, len(lots))
    steep = sum(abs(w["c"][i][2] - w["c"][i - 1][2]) for i in range(1, len(w["c"]))) / float(max(1, len(w["c"]) - 1))
    e = w["c"][len(w["c"]) // 2]
    h0 = e[2] / 2.0
    ring = [land(e[0] + int(math.cos(a * math.pi / 4) * 40), e[1] + int(math.sin(a * math.pi / 4) * 40)) if land.inside(e[0], e[1], 70) else (int(h0), 0) for a in range(8)]
    lower = sum(1 for h, _w in ring if h < h0 - 3) / 8.0
    higher = sum(1 for h, _w in ring if h > h0 + 5) / 8.0
    water = sum(1 for _h, v in ring if v) / 8.0
    trees = 0.0
    wm = land.wm
    try:
        from ..world.worldmap import BIOMES
        bi = BIOMES[wm.column(e[0], e[1])[1]]
        trees = 1.0 if "forest" in bi or bi in ("taiga", "giant_taiga", "jungle", "snowy_taiga", "cherry_grove") else 0.35 if bi in ("meadow", "savanna", "swamp") else 0.1
    except Exception:
        pass
    d = math.hypot(e[0] - cx, e[1] - cz)
    return [clamp(1.0 - fall / 6.0 - steep * 0.4), clamp(1.0 - sum(1 for q in w["c"] if q[3]) / 6.0), clamp(1.4 - d / max(20.0, R * 1.5)), clamp(lower * 1.3), clamp(len(lots) / 8.0), trees,
            clamp(water * 2.0), clamp(higher * 1.6)]


def stake(land, starts, taken, rng, cx, cz, R, score, length=(34, 58), w=1, lots_kw=None, want=3, bar=None, used=()):
    """(generator) Try the starts - [(x, z, level in half blocks, heading 0..3)] - and stake out the best lane there is.
    score(features) -> (points, why); used: the cells of the streets and lanes there are - it leaves them, and does not come back to
    them.  Returns {"way", "lots", "score", "f", "why", "head"} or None."""
    best = None
    tried = 0
    for (x, z, half, head) in starts:
        dx, dz = NEIGH[head]
        L = rng.randint(*length)
        # a quick look along it before the careful one
        look = [land(x + dx * k, z + dz * k) for k in range(4, L, 6) if land.inside(x + dx * k, z + dz * k)]
        yield None
        if len(look) < 4 or sum(1 for _h, v in look if v) > 1 or max(h for h, _w in look) - min(h for h, _w in look) > 17:
            continue
        def shut(a, c, sx=x, sz=z):
            return bar is not None and bar(a, c) or max(abs(a - sx), abs(c - sz)) > 4 and any((a + i, c + j) in used for i, j in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3)))
        g = ribbon(land, [(x, z), (x + dx * L, z + dz * L)], reach=10, climb=1.4, turn=2.6, bar=shut, loose=True)
        cells = None
        while True:
            try:
                next(g)
                yield None
            except StopIteration as e:
                cells = e.value
                break
        if not cells or len(cells) < 20:
            continue
        hs, br = levels(land, cells, first=half)
        w_ = way(cells, hs, br, w)
        lots = lots_along(land, w_, taken, rng, **(lots_kw or {}))
        yield None
        if len(lots) < want:
            continue
        # no farther than its last house needs
        end = max(l_["i"] for l_ in lots) + 9
        w_["c"] = w_["c"][:max(12, min(len(w_["c"]), end))]
        f = judge(land, w_, lots, cx, cz, R)
        pts, why = score(f)
        if best is None or pts > best["score"]:
            best = {"way": w_, "lots": lots, "score": round(pts, 3), "f": [round(v, 3) for v in f], "why": why, "head": head}
        tried += 1
        if tried >= 5:
            break
    return best


def lane_name(rng, culture, w, used=()):
    """What the people call it."""
    names, flat, steep = LANES.get(culture) or LANES["hearth"]
    c = w["c"]
    up = abs(c[-1][2] - c[0][2]) / 2.0 / max(1, len(c)) > 0.09
    for _ in range(24):
        v = rng.choice(steep if up else flat).format(rng.choice(names))
        if v not in used:
            return v
    return v


# ================================================================================================ what stands beside a way
def lamps(w, culture, tier, tech, every=13, start=4):
    """Lamps along it, now on one side, now on the other: [[x, z, y, facing, kind, meta]]."""
    if tech < 0.28 and culture not in ("elder", "neo", "sun"):
        return []
    c = w["c"]
    var = K.variant(culture, int(round(clamp(tier, 0, 4))))
    out, side = [], 1
    ways = spread(w)
    for i in range(start, len(c) - 2, every):
        if c[i][3] or c[i][2] & 1:
            continue
        dx, dz = c[min(i + 2, len(c) - 1)][0] - c[max(0, i - 2)][0], c[min(i + 2, len(c) - 1)][1] - c[max(0, i - 2)][1]
        if abs(dx) >= abs(dz):
            q, f = (c[i][0], c[i][1] + side * (w["w"] + 1)), 0 if side > 0 else 2                 # (it leans over the way)
        else:
            q, f = (c[i][0] + side * (w["w"] + 1), c[i][1]), 3 if side > 0 else 1
        if q in ways:
            continue
        out.append([q[0], q[1], c[i][2] >> 1, f, "street_light", K.meta(f, var)])
        side = -side
    return out
