"""The Ways' path rule (the factory's overhead rails; transport.md 3.2, 3.3): pure maths, no imports of the game.

One rule for the generator (hive2/ways.py), the living server (ways.py), the browser (web/js/hollow/ways_math.js) and the
tests.  tests/ways_vectors.json (written by `python3 -B tests/test_hollow_ways.py --vectors <file>`) holds numbers both
languages must meet: a point within 1 mm, a length within 1e-6, every integer exactly.  Keep the order of the operations
when you port it.

    fillet(pts, loop)            -> path    the polygon [[x, y, z, rc], ...] with its corners rounded: straights and arcs
    at(path, s)                  -> (x, y, z, tx, ty, tz)    the point and the unit tangent s metres along
    slots(length, pitch)         -> (n, pitch)               how many racks hang on it, and their exact spacing
    slot_s(k, pitch, S, length)  -> s       where slot k is when the way has travelled S metres
    target(k, torque, rhythm, slowed) -> v1                  the speed the hive wants of it, metres a clock second
    speed(v0, v1, dt, tau), metres(S0, v0, v1, dt, tau)      closed form: any absence costs one evaluation
    mix32(i, k)                  -> h       a 32-bit integer mix (way i in plan["ways"], slot k)
    slot(i, k, mix, q, N)        -> {"gap", "empties", "res", "u", "n"}   what hangs on slot k of way i

A path: {"loop", "len", "seg": [...]}, each seg {"s0", "L", "r": 0, "a", "d"} (a straight from a along the unit vector d) or
{"s0", "L", "r", "c", "u", "v"} (an arc round c: c + r (cos(t/r) u + sin(t/r) v), t metres into it).

The rule of a corner: at vertex P between the unit directions d0 (coming) and d1 (going) with the turn th = acos(d0 . d1),
the arc wants w = rc tan(th / 2) off each of its two sides (0: a sharp corner, an open path's end, a turn under 1e-6).  Two
arcs that want more of a side than it has share it in proportion: f(side) = min(1, side / (w + w')), and the corner takes
t = w min(f(one side), f(the other)); its radius is t / tan(th / 2).  A t under 1e-9 leaves the corner sharp.  A loop's s = 0 is the point where the side from pts[0] to
pts[1] begins, after pts[0]'s own arc, which is the loop's last piece.  Four points of a square with rc = half its side
are a perfect circle.
"""
import math

EPS_TURN = 1e-6
EPS_LEN = 1e-9
V_BASE, V_TORQUE = 0.35, 0.9                    # target speed: k (0.35 + 0.9 torque) (0.9 + 0.1 rhythm)
R_BASE, R_RHYTHM = 0.9, 0.1
TORQUE_MIN = 0.3                                # under it the ways stand
SLOWED = 0.4
TAU_UP, TAU_DOWN, TAU_JAM = 2.5, 1.2, 0.25      # seconds to gain speed, to lose it, to jerk to a stand
GAP, EMPTIES = 9, 7                             # one slot in nine hangs nothing, one in seven carries dark glass
SLOT_KINDS = {"rack": 2.0, "hoist": 1.6, "rope": 2.4, "belt": 1.2, "post": 9.0, "auger": 0.8, "lane": 24.0, "bridge": 1e9,
              "stack": 1e9}                     # the nominal pitch by method


def fillet(pts, loop):
    """The rounded path of a polygon (the module's docstring has the rule)."""
    n = len(pts)
    P = [(float(p[0]), float(p[1]), float(p[2])) for p in pts]
    R = [float(p[3]) if len(p) > 3 else 0.0 for p in pts]
    if n < 2:
        return {"loop": bool(loop), "len": 0.0, "seg": []}
    m = n if loop else n - 1                    # sides: i -> i + 1
    D, L = [], []
    for i in range(m):
        a, b = P[i], P[(i + 1) % n]
        x, y, z = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(x * x + y * y + z * z)
        L.append(ln)
        D.append((x / ln, y / ln, z / ln) if ln > EPS_LEN else (0.0, 0.0, 0.0))
    want = [0.0] * n                            # what each corner's arc wants off its two sides
    turn = [None] * n
    for i in range(n):
        if (not loop and i in (0, n - 1)) or R[i] <= 0.0:
            continue
        d0, d1 = D[(i - 1) % m], D[i % m]
        c = d0[0] * d1[0] + d0[1] * d1[1] + d0[2] * d1[2]
        c = max(-1.0, min(1.0, c))
        th = math.acos(c)
        if th < EPS_TURN or math.pi - th < EPS_TURN:
            continue
        k = math.tan(th / 2.0)
        turn[i] = (d0, d1, c, th, k)
        want[i] = R[i] * k
    f = []
    for i in range(m):                          # how much of what is wanted a side can give
        w = want[i] + want[(i + 1) % n]
        f.append(L[i] / w if w > L[i] else 1.0)
    cut = [0.0] * n                             # what each corner's arc takes
    arc = [None] * n
    for i in range(n):
        if turn[i] is None:
            continue
        d0, d1, c, th, k = turn[i]
        t = want[i] * min(f[(i - 1) % m], f[i % m])
        if t < EPS_LEN:
            continue
        r = t / k
        s = math.sin(th)
        a = (P[i][0] - d0[0] * t, P[i][1] - d0[1] * t, P[i][2] - d0[2] * t)
        w = ((d1[0] - d0[0] * c) / s, (d1[1] - d0[1] * c) / s, (d1[2] - d0[2] * c) / s)     # toward the arc's centre
        cut[i] = t
        arc[i] = {"r": r, "L": r * th, "c": (a[0] + w[0] * r, a[1] + w[1] * r, a[2] + w[2] * r),
                  "u": (-w[0], -w[1], -w[2]), "v": d0}
    seg, s0 = [], 0.0
    for i in range(m):
        j = (i + 1) % n
        ln = L[i] - cut[i] - cut[j]
        if ln > EPS_LEN:
            d = D[i]
            seg.append({"s0": s0, "L": ln, "r": 0.0, "d": d,
                        "a": (P[i][0] + d[0] * cut[i], P[i][1] + d[1] * cut[i], P[i][2] + d[2] * cut[i])})
            s0 += ln
        if arc[j] is not None:
            e = dict(arc[j])
            e["s0"] = s0
            seg.append(e)
            s0 += e["L"]
    return {"loop": bool(loop), "len": s0, "seg": seg}


def at(path, s):
    """The point and the unit tangent s metres along (a loop wraps, an open path is held to its ends)."""
    seg, ln = path["seg"], path["len"]
    if not seg:
        return (0.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    s = float(s)
    if path["loop"]:
        s = s % ln
    else:
        s = max(0.0, min(ln, s))
    lo, hi = 0, len(seg) - 1
    while lo < hi:                              # the last piece that begins at or before s
        mid = (lo + hi + 1) >> 1
        if seg[mid]["s0"] <= s:
            lo = mid
        else:
            hi = mid - 1
    g = seg[lo]
    t = s - g["s0"]
    if g["r"] == 0.0:
        a, d = g["a"], g["d"]
        return (a[0] + d[0] * t, a[1] + d[1] * t, a[2] + d[2] * t, d[0], d[1], d[2])
    r, c, u, v = g["r"], g["c"], g["u"], g["v"]
    q = t / r
    co, si = math.cos(q), math.sin(q)
    return (c[0] + r * (co * u[0] + si * v[0]), c[1] + r * (co * u[1] + si * v[1]), c[2] + r * (co * u[2] + si * v[2]),
            co * v[0] - si * u[0], co * v[1] - si * u[1], co * v[2] - si * u[2])


def slots(length, pitch):
    """(how many, the exact pitch): floor(length / pitch) of them, spread evenly (at least one)."""
    n = max(1, int(math.floor(float(length) / float(pitch) + 1e-9)))
    return n, float(length) / n


def slot_s(k, pitch, S, length):
    return (k * pitch + S) % length if length > 0 else 0.0


def target(k, torque, rhythm=1.0, slowed=False):
    if not torque >= TORQUE_MIN:
        return 0.0
    v = k * (V_BASE + V_TORQUE * torque) * (R_BASE + R_RHYTHM * rhythm)
    return v * SLOWED if slowed else v


def speed(v0, v1, dt, tau):
    return v1 + (v0 - v1) * math.exp(-dt / tau)


def metres(S0, v0, v1, dt, tau):
    return S0 + v1 * dt + (v0 - v1) * tau * (1.0 - math.exp(-dt / tau))


def _imul(a, b):
    return (a * b) & 0xFFFFFFFF                 # (Math.imul(a, b) >>> 0)


def mix32(i, k):
    """An unsigned 32-bit mix of two integers (murmur3's finaliser over the two multiplied in)."""
    h = _imul((i + 1) & 0xFFFFFFFF, 0x9E3779B1) ^ _imul((k + 1) & 0xFFFFFFFF, 0x85EBCA77)
    h ^= h >> 16
    h = _imul(h, 0x85EBCA6B)
    h ^= h >> 13
    h = _imul(h, 0xC2B2AE35)
    h ^= h >> 16
    return h


def slot(i, k, mix, q, N):
    """What hangs on slot k of way i (transport.md 3.3).  mix: [[res, integer weight], ...]; q: {res: 0..20}, the hive's
    stock over its cap in twentieths, or one such number; N: the vessels a rack of that load holds (or {res: N}).
        h = mix32(i, k);  a gap when h % 9 == 0;  an empties rack when (h >>> 8) % 7 == 0;
        its resource: r = (h & 0xFFF) * (the weights' sum) >> 12, walked along the weights;  u = (h >>> 16) / 65536;
        n = floor(N * clamp((q / 20 * 1.15 - u) * 3 + 0.5) + 0.5), 0 for a gap and for empties"""
    h = mix32(i, k)
    out = {"gap": h % GAP == 0, "empties": False, "res": None, "u": (h >> 16) / 65536.0, "n": 0}
    if out["gap"]:
        return out
    w = 0
    for _r, a in mix:
        w += int(a)
    if w <= 0:
        out["empties"] = True
        return out
    r = ((h & 0xFFF) * w) >> 12
    for res, a in mix:
        r -= int(a)
        if r < 0:
            out["res"] = res
            break
    out["empties"] = (h >> 8) % EMPTIES == 0
    if out["empties"]:
        return out
    n = N.get(out["res"], 0) if isinstance(N, dict) else N
    qq = q.get(out["res"], 0) if isinstance(q, dict) else q
    f = (qq / 20.0 * 1.15 - out["u"]) * 3.0 + 0.5
    f = 0.0 if f < 0.0 else 1.0 if f > 1.0 else f
    out["n"] = int(math.floor(n * f + 0.5))
    return out
