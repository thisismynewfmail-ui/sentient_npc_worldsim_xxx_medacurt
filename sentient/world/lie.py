"""The lie of the land under a town (generation 4, docs/generation4.md).

A town of generation 4 is not set on a levelled disc: when the world is made, the ground under each site is surveyed - the
natural land, its rivers and shores - and eased just enough to build on: bumps smoothed away, slopes held to what a street can
climb, the square in the middle level.  The survey is kept in the town's record (and in the map's site), so the town planner
(build/city4.py), the height map (worldmap4.py) and the chunk generator (terrain4.py), in whatever process, all read the same
ground: streets climb and turn with it, every lot has a level of its own, water is left where it runs.

A level here is the y of the top block, as a float: 64.0 is a floor whose top block lies at y = 64.
"""
import array
import base64
import math
import sys
import zlib
from collections import OrderedDict

from ..core.rng import smoothstep, clamp

STEP = 6                 # blocks between the points of the height grid
WET = 2                  # blocks between the points of the water grid


def _pack(kind, values):
    a = array.array(kind, values)
    if sys.byteorder == "big" and kind != "B":
        a.byteswap()
    return base64.b64encode(zlib.compress(a.tobytes(), 9)).decode("ascii")


def _unpack(kind, text):
    a = array.array(kind)
    a.frombytes(zlib.decompress(base64.b64decode(text)))
    if sys.byteorder == "big" and kind != "B":
        a.byteswap()
    return a


class Lie:
    """The surveyed ground of one town."""
    __slots__ = ("x0", "z0", "s", "n", "v", "wx0", "wz0", "wn", "w", "level")

    def __init__(self, rec=None, level=64.0):
        self.level = float(level)
        self.v = self.w = None
        if rec:
            self.x0, self.z0, self.s, self.n = rec["x"], rec["z"], rec["s"], rec["n"]
            self.v = _unpack("h", rec["h"])
            if rec.get("w"):
                self.wx0, self.wz0, self.wn = rec["wx"], rec["wz"], rec["wn"]
                self.w = _unpack("B", rec["w"])

    def at(self, x, z):
        """The level of the ground at a point."""
        v = self.v
        if v is None:
            return self.level
        n = self.n
        fx = min(max((x - self.x0) / self.s, 0.0), n - 1.001)
        fz = min(max((z - self.z0) / self.s, 0.0), n - 1.001)
        ix, iz = int(fx), int(fz)
        tx, tz = fx - ix, fz - iz
        i = iz * n + ix
        a = v[i] + (v[i + 1] - v[i]) * tx
        b = v[i + n] + (v[i + n + 1] - v[i + n]) * tx
        return (a + (b - a) * tz) / 64.0

    def half(self, x, z):
        """The level in half blocks: an odd one is a slab on the block below."""
        return int(math.floor(self.at(x, z) * 2.0 + 0.5))

    def y(self, x, z):
        """The level as a whole block."""
        return int(math.floor(self.at(x, z) + 0.5))

    def wet(self, x, z):
        """The level of the water that lies here (0: dry land)."""
        w = self.w
        if w is None:
            return 0
        ix, iz = (int(x) - self.wx0) // WET, (int(z) - self.wz0) // WET
        if 0 <= ix < self.wn and 0 <= iz < self.wn:
            return w[iz * self.wn + ix]
        return 0

    def fall(self, x0, z0, x1, z1):
        """How much the ground falls across a rectangle."""
        pts = [self.at(x, z) for x in (x0, (x0 + x1) / 2.0, x1) for z in (z0, (z0 + z1) / 2.0, z1)]
        return max(pts) - min(pts)

    def dry(self, x0, z0, x1, z1, pad=0):
        """No water anywhere in a rectangle (grown by pad)."""
        if self.w is None:
            return True
        for x in range(x0 - pad, x1 + pad + WET, WET):
            for z in range(z0 - pad, z1 + pad + WET, WET):
                if self.wet(min(x, x1 + pad), min(z, z1 + pad)):
                    return False
        return True


_CACHE = OrderedDict()


def lie_of(town):
    """The survey a town's record carries (flat ground at its own height where it has none)."""
    rec = town.get("lie")
    if not rec:
        return Lie(None, town.get("h", 64) or 64)
    key = (rec["h"], rec["x"], rec["z"])
    v = _CACHE.get(key)
    if v is None:
        v = _CACHE[key] = Lie(rec)
        if len(_CACHE) > 400:
            _CACHE.popitem(last=False)
    else:
        _CACHE.move_to_end(key)
    return v


def survey(natural, cx, cz, r, slope=0.2, sea=48.0):
    """Survey the ground of a town of radius r round (cx, cz).  natural(x, z) -> (height of the top block, level of the water over
    it or None).  Returns the record (see Lie) and the level of the middle."""
    s = STEP
    half = int(math.ceil((r * 1.6 + 14) / s))
    n = half * 2 + 1
    x0, z0 = int(cx) - half * s, int(cz) - half * s
    raw = [0.0] * (n * n)
    wet = [None] * (n * n)
    for iz in range(n):
        for ix in range(n):
            h, w = natural(x0 + ix * s, z0 + iz * s)
            raw[iz * n + ix] = float(h)
            if w is not None and w > h:
                wet[iz * n + ix] = float(w)
    # the water itself, at a finer grid, wherever a coarse point is near it
    rec = {"x": x0, "z": z0, "s": s, "n": n}
    if any(w is not None for w in wet):
        m = (n - 1) * s // WET + 1
        near = set()
        for i, w in enumerate(wet):
            if w is not None:
                ix, iz = i % n, i // n
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        if 0 <= ix + dx < n and 0 <= iz + dz < n:
                            near.add((ix + dx, iz + dz))
        fine = bytearray(m * m)
        k = s // WET
        for (ix, iz) in near:
            i = iz * n + ix
            around = [wet[q] for q in (i, i + 1, i + n, i + n + 1) if q < n * n]
            deep = len(around) == 4 and all(a is not None for a in around)
            for ux in range(k):
                for uz in range(k):
                    fx, fz = ix * k + ux, iz * k + uz
                    if fx >= m or fz >= m:
                        continue
                    if deep:
                        fine[fz * m + fx] = int(clamp(around[0], 1, 255))
                        continue
                    h, w = natural(x0 + fx * WET, z0 + fz * WET)
                    if w is not None and w > h:
                        fine[fz * m + fx] = int(clamp(w, 1, 255))
        rec.update({"wx": x0, "wz": z0, "wn": m, "w": _pack("B", fine)})
    # the land under the water does not count: the ground there is what the banks around it would make it
    v = list(raw)
    bank = [None] * (n * n)
    todo = [i for i, w in enumerate(wet) if w is not None]
    known = [w is None for w in wet]
    for _ in range(n):
        if not todo:
            break
        left = []
        put = []
        for i in todo:
            ix, iz = i % n, i // n
            q = [v[j] for j, ok in ((i - 1, ix > 0), (i + 1, ix < n - 1), (i - n, iz > 0), (i + n, iz < n - 1)) if ok and known[j]]
            if q:
                put.append((i, max(sum(q) / len(q), (wet[i] or sea) + 1.0)))
            else:
                left.append(i)
        for i, h in put:
            v[i] = h
            known[i] = True
        if not put:
            for i in left:
                v[i] = (wet[i] or sea) + 1.5
            break
        todo = left
    for i, w in enumerate(wet):
        if w is not None:
            ix, iz = i % n, i // n
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    jx, jz = ix + dx, iz + dz
                    if 0 <= jx < n and 0 <= jz < n:
                        j = jz * n + jx
                        bank[j] = max(bank[j] or 0.0, w + 1.25)
    # smoothed, more the larger the town (a city's streets run straight for longer), and only as far as it reaches
    passes = 2 if r < 45 else 3 if r < 75 else 5
    b = v
    for _ in range(passes):
        t = list(b)
        for iz in range(n):
            for ix in range(n):
                i = iz * n + ix
                l, rr = b[i - 1] if ix else b[i], b[i + 1] if ix < n - 1 else b[i]
                t[i] = (l + 2.0 * b[i] + rr) * 0.25
        u = list(t)
        for iz in range(n):
            for ix in range(n):
                i = iz * n + ix
                l, rr = t[i - n] if iz else t[i], t[i + n] if iz < n - 1 else t[i]
                u[i] = (l + 2.0 * t[i] + rr) * 0.25
        b = u
    dist = [math.hypot(x0 + (i % n) * s - cx, z0 + (i // n) * s - cz) for i in range(n * n)]
    for i in range(n * n):
        k = smoothstep(r * 1.2, r * 1.5, dist[i])
        b[i] = b[i] + (v[i] - b[i]) * k
    # the square in the middle is level
    mid = half * n + half
    lvl = sum(b[mid + dx + dz * n] for dx in (-1, 0, 1) for dz in (-1, 0, 1)) / 9.0
    lvl = float(int(round(max(lvl, bank[mid] or 0.0, sea + 1.0))))
    core = max(9.0, min(17.0, r * 0.2))
    for i in range(n * n):
        k = smoothstep(core, core + 16.0, dist[i])
        b[i] = lvl + (b[i] - lvl) * k
    # no street climbs steeper than `slope` (blocks a block); beyond the town the land is as steep as it likes
    lim = slope * s
    for it in range(90):
        worst = 0.0
        for i in range(n * n):
            if dist[i] > r * 1.3:
                continue
            ix, iz = i % n, i // n
            for j, ok in ((i + 1, ix < n - 1), (i + n, iz < n - 1)):
                if not ok:
                    continue
                d = b[j] - b[i]
                over = abs(d) - lim
                if over > 0.0:
                    worst = max(worst, over)
                    m = over * (0.5 if d > 0 else -0.5)
                    fi, fj = dist[i] < core, dist[j] < core
                    if fi and not fj:
                        b[j] -= m * 2.0
                    elif fj and not fi:
                        b[i] += m * 2.0
                    else:
                        b[i] += m
                        b[j] -= m
        if worst < 0.05:
            break
    for i in range(n * n):
        if bank[i] is not None and dist[i] < r * 1.5:
            b[i] = max(b[i], bank[i])
        b[i] = max(b[i], sea + 0.6)
    rec["h"] = _pack("h", [int(clamp(round(q * 64.0), -32000, 32000)) for q in b])
    return rec, int(lvl)


def drained(rec, rect):
    """The survey again, with no water in a rectangle: ground has been made there."""
    if not rec.get("w"):
        return rec
    w, n = _unpack("B", rec["w"]), rec["wn"]
    for iz in range(max(0, (rect[1] - rec["wz"]) // WET), min(n - 1, (rect[3] - rec["wz"]) // WET) + 1):
        for ix in range(max(0, (rect[0] - rec["wx"]) // WET), min(n - 1, (rect[2] - rec["wx"]) // WET) + 1):
            w[iz * n + ix] = 0
    return dict(rec, w=_pack("B", w))


def bench(rec, rect, lvl, cx, cz, r, slope=0.17, pad=4):
    """A bench dug for one great building: the survey again, with a rectangle (x0, z0, x1, z1) of it level, the square where it was, and the land between
    and behind eased to what a street can climb."""
    L, s, n = Lie(rec), rec["s"], rec["n"]
    b = [q / 64.0 for q in L.v]
    x0, z0, x1, z1 = rect[0] - pad, rect[1] - pad, rect[2] + pad, rect[3] + pad
    X, Z = [rec["x"] + i * s for i in range(n)], [rec["z"] + i * s for i in range(n)]
    core = max(9.0, min(17.0, r * 0.2))
    away = math.hypot(max(x0 - cx, 0, cx - x1), max(z0 - cz, 0, cz - z1))
    inn = [iz * n + ix for iz in range(n) for ix in range(n) if x0 - s < X[ix] < x1 + s and z0 - s < Z[iz] < z1 + s]
    if not inn:
        return rec
    give = max(0.0, away - core) * slope * 0.8                                       # (not so high over the square, or so far under it, that there is no way between)
    level = min(max(sum(b[i] for i in inn) / len(inn), lvl - give), lvl + give)
    near = max([L.wet(x, z) for x in range(int(x0) - 12, int(x1) + 13, 6) for z in range(int(z0) - 12, int(z1) + 13, 6)] or [0])
    level = float(round(max(level, near + 1.5 if near else 0.0)))
    dist = [math.hypot(X[i % n] - cx, Z[i // n] - cz) for i in range(n * n)]
    held = set(inn)
    for i in inn:
        b[i] = level
    was = [L.wet(X[i % n], Z[i // n]) for i in range(n * n)]
    held |= {i for i in range(n * n) if dist[i] < core}
    lim, old = slope * s, [q / 64.0 for q in L.v]                                     # (what was as steep as that before stays as it was)
    for _ in range(140):
        worst = 0.0
        for i in range(n * n):
            if dist[i] > r * 1.3:
                continue
            ix, iz = i % n, i // n
            for j, ok in ((i + 1, ix < n - 1), (i + n, iz < n - 1)):
                if not ok:
                    continue
                d = b[j] - b[i]
                over = abs(d) - max(lim, abs(old[j] - old[i]))
                if over > 0.0:
                    fi, fj = i in held, j in held
                    if fi and fj:
                        continue
                    worst = max(worst, over)
                    m = over * (0.5 if d > 0 else -0.5)
                    if fi:
                        b[j] -= m * 2.0
                    elif fj:
                        b[i] += m * 2.0
                    else:
                        b[i] += m
                        b[j] -= m
        if worst < 0.05:
            break
    for i in range(n * n):
        if was[i]:
            b[i] = max(b[i], was[i] + 0.6)
    return dict(rec, h=_pack("h", [int(clamp(round(q * 64.0), -32000, 32000)) for q in b]))
