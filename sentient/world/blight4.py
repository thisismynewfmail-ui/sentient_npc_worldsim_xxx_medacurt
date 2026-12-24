"""The machine blight (generation 4, docs/generation4.md): the great dead things of the wastes.

Where the land has turned to hide, sinew and bone (terrain4._blight) stand the carcasses of the works that turned it.  One to a
region cell of the map, each a pure function of (seed, cell), so any worker makes the same: built once as a set of blocks in world
coordinates, then stamped chunk by chunk.

  ribs       a carcass the size of a church, its ribs a nave one walks through, its skull at the far end
  colossus   the head of a machine that was once a statue of its makers, down on its cheek, one hand still out of the ground
  spires     stacks of vertebra and hide that go on breathing, tied together by hanging gut; the greatest can be climbed inside
  maw        a throat in the ground, ring within ring of teeth, a ledge winding down to what it swallowed
  harvester  a walking thresher fallen asleep on its legs: a hatch, a ladder, the picking floor and its hoppers
  gallows    a drying yard: rows of gantries, on every hook the shell of something that was taken apart
  heart      an engine of muscle in a cage of ribs, its great vessels run out into the ground, still beating
  wrecks     what the harvesters could not use, in heaps

Every one of them can be walked into or round, and somewhere in each lies what a scavenger comes for (tile "loot": "wreck",
sim/interact.py).
"""
import math
import random
from collections import OrderedDict

from ..core.rng import hash64, clamp
from . import blocks as B, kit as K
from .chunk import CS, H

CELL = 68                     # one great dead thing to a square of this many blocks
REACH = 46                    # how far from its middle the largest of them reaches
b = B.bid
HIDE, SINEW, BONE, VEIN = b("blight_hide"), b("blight_sinew"), b("blight_bone"), b("blight_vein")
SLAG, SCRAP, RUST, PLATE, GRATE, BEAM, LADDER = b("slag"), b("scrap_heap"), b("rusted_iron"), b("metal_plate"), b("metal_grate"), b("steel_beam"), b("ladder")
POST, CLAD, RED = b("iron_post"), b("metal_cladding"), b("neon_red")
KID = B.KIT_ID
V0 = K.variant("ashen", 0)
DIRS = ((0, -1), (1, 0), (0, 1), (-1, 0))
KINDS = (("ribs", 1.2), ("colossus", 0.9), ("spires", 1.1), ("maw", 0.8), ("harvester", 0.9), ("gallows", 1.0), ("heart", 0.7), ("wrecks", 0.8))
ROOM = {"ribs": 30, "colossus": 22, "spires": 20, "maw": 22, "harvester": 22, "gallows": 20, "heart": 20, "wrecks": 20}      # clear ground it asks for
ROUGH = {"ribs": 12, "colossus": 11, "spires": 18, "maw": 7, "harvester": 10, "gallows": 6, "heart": 9, "wrecks": 16}          # how uneven it may be


class Dead:
    """One of them: its blocks by chunk, and the ground it stands on."""

    def __init__(self, ctx, x, z, h, rng):
        self.ctx, self.x, self.z, self.h, self.rng = ctx, x, z, h, rng
        self.c = {}
        self.tiles = {}
        self._g = {}

    def g(self, x, z):
        k = (int(x), int(z))
        v = self._g.get(k)
        if v is None:
            v = self._g[k] = self.ctx.wm.column(*k)[0]
        return v

    def set(self, x, y, z, bid, meta=0, over=True):
        y = int(math.floor(y))
        if 2 < y < H - 4:
            k = (int(math.floor(x)), y, int(math.floor(z)))
            if over or k not in self.c:
                self.c[k] = (bid, meta)

    def kit(self, kind, x, y, z, f=0):
        d = K.BY_KIND[kind]
        self.set(x, y, z, KID[kind], K.meta(f, V0 if d["vt"] == "style" else 0))
        if d["container"]:
            self.tiles[(int(x), int(y), int(z))] = {"type": "chest", "loot": "wreck"}

    def cache(self, x, y, z, f=0):
        """Something worth the way here."""
        self.kit(self.rng.choice(("locker", "trunk", "part_heap")), x, y, z, f)

    def ball(self, x, y, z, r, bid, ry=None, rz=None, shell=None, keep=False):
        """An ellipsoid (a shell of it, so thick)."""
        ry, rz = ry or r, rz or r
        for ix in range(int(math.floor(x - r)), int(math.ceil(x + r)) + 1):
            for iy in range(int(math.floor(y - ry)), int(math.ceil(y + ry)) + 1):
                for iz in range(int(math.floor(z - rz)), int(math.ceil(z + rz)) + 1):
                    q = ((ix - x) / r) ** 2 + ((iy - y) / ry) ** 2 + ((iz - z) / rz) ** 2
                    if q > 1.0:
                        continue
                    if shell is not None and q < (1.0 - shell / min(r, ry, rz)) ** 2:
                        continue
                    self.set(ix, iy, iz, bid(ix, iy, iz) if callable(bid) else bid, 0, not keep)

    def tube(self, pts, r, bid, keep=False):
        """A thick line through points: (x, y, z), its radius r or r(t)."""
        for k in range(len(pts) - 1):
            a, c = pts[k], pts[k + 1]
            n = max(1, int(max(abs(c[i] - a[i]) for i in range(3)) * 1.4))
            for q in range(n + 1):
                t = q / float(n)
                p = [a[i] + (c[i] - a[i]) * t for i in range(3)]
                rr = r((k + t) / (len(pts) - 1)) if callable(r) else r
                if rr <= 0.75:
                    self.set(p[0], p[1], p[2], bid(*p) if callable(bid) else bid, 0, not keep)
                else:
                    self.ball(p[0], p[1], p[2], rr, bid, keep=keep)

    def by_chunk(self):
        out = {}
        for (x, y, z), v in self.c.items():
            out.setdefault((x >> 4, z >> 4), []).append((x & 15, y, z & 15, v[0], v[1]))
        t = {}
        for (x, y, z), v in self.tiles.items():
            if self.c.get((x, y, z), (0,))[0] and B.CONTAINER[self.c[(x, y, z)][0]]:
                t.setdefault((x >> 4, z >> 4), []).append((x & 15, y, z & 15, v))
        return out, t


def _arc(x0, y0, z0, x1, y1, z1, rise, n=10):
    """A line hung or arched between two points."""
    return [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + math.sin(t * math.pi) * rise, z0 + (z1 - z0) * t) for t in (k / float(n) for k in range(n + 1))]


# ================================================================================================ the things themselves
def _ribs(D):
    rng = D.rng
    L = rng.randint(36, 58)
    a = rng.random() * math.tau
    bend = rng.uniform(-0.018, 0.018)
    top, wide = rng.uniform(13, 19), rng.uniform(8, 11.5)
    x, z = D.x - math.cos(a) * L * 0.5, D.z - math.sin(a) * L * 0.5
    line = []
    for i in range(L):
        t = i / float(L - 1)
        s = math.sin(math.pi * clamp(0.08 + t * 0.84, 0, 1)) ** 0.7
        line.append((x, z, a, s, t))
        x += math.cos(a)
        z += math.sin(a)
        a += bend
    base = min(D.g(p[0], p[1]) for p in line[::4])
    for i, (px, pz, an, s, t) in enumerate(line):
        nx, nz = -math.sin(an), math.cos(an)
        up = base + 2 + top * s
        joint = i % 4 == 0
        # the spine: a drum at every joint, two spikes off it, gristle between
        D.ball(px, up, pz, 1.9 if joint else 1.2, BONE if joint else SINEW, ry=1.7 if joint else 1.1)
        if joint:
            for k in range(1, 5 if i % 8 else 7):
                D.set(px - math.cos(an) * k * 0.35, up + 1 + k, pz - math.sin(an) * k * 0.35, BONE)
            for sg in (-1, 1):
                broken = rng.random() < 0.16
                w = wide * s
                n = 15
                for q in range(n + 1):
                    u = q / float(n)
                    if broken and u > rng.uniform(0.35, 0.7):
                        break
                    # out from the spine and round to the ground, leaning a little back
                    ex = px + nx * sg * w * math.sin(u * math.pi * 0.62) - math.cos(an) * u * 2.2
                    ez = pz + nz * sg * w * math.sin(u * math.pi * 0.62) - math.sin(an) * u * 2.2
                    ey = up - (up - base + 3) * (1 - math.cos(u * math.pi * 0.5)) ** 0.9
                    D.ball(ex, ey, ez, 1.15 - u * 0.35, BONE, ry=1.2 - u * 0.2)
                # hide still stretched over the shoulders, sinew hanging in it
                if i + 4 < L and rng.random() < 0.55:
                    for j in range(1, 4):
                        qx, qz, qa, qs, _ = line[i + j]
                        mx, mz = -math.sin(qa), math.cos(qa)
                        for q in range(0, 7):
                            u = q / 14.0
                            ew = wide * qs * math.sin(u * math.pi * 0.62)
                            ey = base + 2 + top * qs - (2 + top * qs + 1) * (1 - math.cos(u * math.pi * 0.5)) ** 0.9
                            D.set(qx + mx * sg * ew - math.cos(qa) * u * 2.2, ey, qz + mz * sg * ew - math.sin(qa) * u * 2.2, HIDE, over=False)
                            if q == 5 and rng.random() < 0.5:
                                for k in range(1, rng.randint(2, 6)):
                                    D.set(qx + mx * sg * ew, ey - k, qz + mz * sg * ew, SINEW, over=False)
        # the gutter down the middle of the nave
        gy = D.g(px, pz)
        for o in (-1, 0, 1):
            D.set(px + nx * o, D.g(px + nx * o, pz + nz * o), pz + nz * o, VEIN if o == 0 and i % 3 else HIDE)
        if i % 7 == 3 and s > 0.6:
            f = 1 if abs(nx) > abs(nz) else 0
            for sg in (-1, 1):
                ox, oz = px + nx * sg * 4, pz + nz * sg * 4
                D.kit(rng.choice(("husk_pod", "nerve_coil", "part_heap", "spine_pillar", "vat")), ox, D.g(ox, oz) + 1, oz, f)
    # the skull
    (px, pz, an, s, t) = line[-1]
    dx, dz = math.cos(an), math.sin(an)
    hx, hz = px + dx * 6, pz + dz * 6
    hy = base + 5.5
    D.ball(hx - dx * 1.5, hy + 1.5, hz - dz * 1.5, 5.4, BONE, ry=5.0, shell=1.3)
    D.ball(hx + dx * 4, hy - 1, hz + dz * 4, 3.6, BONE, ry=3.0, shell=1.2)
    for sg in (-1, 1):
        ex, ez = hx + dx * 2.6 - dz * sg * 3.6, hz + dz * 2.6 + dx * sg * 3.6
        D.ball(ex, hy + 1.6, ez, 1.7, 0)
        D.set(ex - dx * 1.2 + dz * sg * 0.9, hy + 1.6, ez - dz * 1.2 - dx * sg * 0.9, RED if sg > 0 else HIDE)
    for k in range(-3, 4):
        tx, tz = hx + dx * (7.4 - abs(k) * 0.35) - dz * k, hz + dz * (7.4 - abs(k) * 0.35) + dx * k
        for q in range(0, 3 - (k & 1)):
            D.set(tx, hy - 3 - q, tz, BONE)
    D.cache(px - dx * 3, D.g(px - dx * 3, pz - dz * 3) + 1, pz - dz * 3)


def _colossus(D):
    rng = D.rng
    f = rng.randrange(4)
    fx, fz = DIRS[f]
    sx, sz = -fz, fx                                            # to its right
    R = rng.uniform(10.5, 13.0)
    cx, cz, cy = D.x, D.z, D.h + R * 0.62
    tilt = rng.choice((-1, 1)) * rng.uniform(0.14, 0.3)
    ct, st = math.cos(tilt), math.sin(tilt)

    def at(u, v, w):                                            # u to its right, v up, w out of the face - and it lies on its cheek
        uu, vv = u * ct - v * st, u * st + v * ct
        return cx + sx * uu + fx * w, cy + vv, cz + sz * uu + fz * w

    def relief(au, av):                                         # the face, in blocks out of the skull
        if ((au - 0.36) / 0.21) ** 2 + ((av - 0.05) / 0.15) ** 2 < 1:
            return -3.4                                         # sockets
        if au < 0.11 + 0.10 * clamp(0.22 - av, 0, 0.45) and -0.24 < av < 0.24:
            return 1.4 + (0.24 - av) * 3.4                      # the nose
        if 0.20 < av < 0.36 and au < 0.64:
            return 1.7                                          # a brow
        if au < 0.40 and -0.62 < av < -0.38:
            return -1.8                                         # the mouth
        if au < 0.34 and av < -0.68:
            return 1.2                                          # chin
        if 0.44 < au < 0.80 and -0.42 < av < -0.12:
            return 0.9                                          # cheek plates
        return 0.0
    ru, rv, rb = R * 0.84, R * 1.12, R * 1.3
    step = 0.62
    k = int(R * 1.5 / step)
    off = 1 if tilt > 0 else -1
    for iu in range(-k, k + 1):
        u = iu * step
        for iv in range(-k, k + 1):
            v = iv * step
            narrow = 1.0 - 0.3 * clamp(-v / R, 0, 1) ** 1.6     # (the jaw)
            e = 1.0 - (u / (ru * narrow)) ** 2 - (v / rv) ** 2
            if e <= 0:
                continue
            e = math.sqrt(e)
            au, av = abs(u) / R, v / R
            rl = relief(au, av)
            front, back = R * 0.92 * e + rl, -rb * e
            for iw in range(int(back / step), int(front / step) + 1):
                w = iw * step
                p = at(u, v, w)
                if w > front - 2.0:                             # the face
                    if rl <= -3:
                        m = HIDE
                    elif rl <= -1.5:
                        m = BONE if int(math.floor(u / 1.3)) % 2 else HIDE
                    elif abs(u) < 0.45 and av > 0.36 or abs(au - 0.66) < 0.035 and av > -0.4:
                        m = HIDE
                    elif rl == 0.9 and hash64(int(u), int(v), 5) % 5 < 2:
                        m = RUST
                    else:
                        m = CLAD
                    D.set(p[0], p[1], p[2], m)
                elif w < back + 1.8 or e < 0.36:
                    if u * off > R * 0.12 and v > R * 0.3 and w < R * 0.3:
                        m = VEIN if (iu * 3 + iv * 5 + iw) % 9 < 2 else SINEW        # the crown is off: what it thought with
                    else:
                        m = HIDE if abs(u) < 0.45 else RUST if hash64(int(u // 3), int(v // 3), int(w // 3)) % 4 == 0 else CLAD
                    D.set(p[0], p[1], p[2], m)
                elif w < back + 3.4 or e < 0.46:
                    D.set(p[0], p[1], p[2], RUST if (iu + iv) % 5 else GRATE, over=False)
                else:
                    D.set(p[0], p[1], p[2], 0, over=False)
    for sg in (-1, 1):                                          # one eye still lit, far back
        p = at(sg * R * 0.36, R * 0.05, R * 0.92 * math.sqrt(max(0.05, 1 - 0.36 ** 2 / 0.7)) - 3.2)
        for a_ in (-1, 0, 1):
            for b_ in (-1, 0, 1):
                D.set(p[0] + sx * a_, p[1] + b_, p[2] + sz * a_, (RED if a_ == 0 or b_ == 0 else HIDE) if sg == -off else (GRATE if a_ == 0 == b_ else HIDE))
    # the throat: a sheaf of pipes torn out of the ground
    for q in range(9):
        an = q / 9.0 * math.tau
        p = at(math.cos(an) * R * 0.34, -R * 0.95, math.sin(an) * R * 0.34 - R * 0.3)
        e = (p[0] - fx * rng.uniform(6, 12) + rng.uniform(-3, 3), 0, p[2] - fz * rng.uniform(6, 12) + rng.uniform(-3, 3))
        D.tube(_arc(p[0], p[1], p[2], e[0], D.g(e[0], e[2]) - 2, e[2], rng.uniform(-1, 3)), 0.9 if q % 3 else 1.3, HIDE if q % 2 else SINEW, keep=True)
    # a way in under the jaw
    for w in range(int(R * 0.2), int(R * 1.3)):
        for u in (-1, 0, 1):
            for v in range(3):
                X, Z = cx + sx * u + fx * w, cz + sz * u + fz * w
                gy = D.g(X, Z)
                D.set(X, max(gy + 1, D.h + 1) + v, Z, 0)
                if v == 0:
                    D.set(X, max(gy, D.h), Z, HIDE)
    for u in range(-3, 4):
        for w in range(-4, int(R * 0.3)):
            X, Z = cx + sx * u + fx * w, cz + sz * u + fz * w
            for v in range(4):
                D.set(X, D.h + 1 + v, Z, 0)
            D.set(X, D.h, Z, GRATE if (u + w) % 3 else HIDE)
    D.kit("nerve_coil", cx - sx * 3, D.h + 1, cz - sz * 3, f)
    D.kit("nerve_coil", cx + sx * 3, D.h + 1, cz + sz * 3, f)
    D.cache(cx - fx * 4, D.h + 1, cz - fz * 4, f)
    # the hand
    an = rng.uniform(-0.7, 0.7) + math.atan2(fz, fx)
    r = R + rng.uniform(13, 19)
    hx, hz = cx + math.cos(an) * r, cz + math.sin(an) * r
    hy = D.g(hx, hz)
    ux, uz = -math.sin(an), math.cos(an)
    for y in range(-2, 6):                                      # wrist and palm
        w = 3.2 if y < 2 else 4.4
        for q in range(-9, 10):
            u = q * 0.5
            if abs(u) <= w:
                for o in (-1, 0, 1):
                    D.set(hx + ux * u + math.cos(an) * o, hy + y, hz + uz * u + math.sin(an) * o, RUST if (y + int(u)) % 4 else HIDE)
    for i, (u, l, lean) in enumerate(((-3.6, 4, 0.2), (-1.3, 6, 0.1), (1.2, 6.5, 0.05), (3.6, 5, 0.15), (5.4, 3.2, 0.5))):
        y0 = hy + (6 if i < 4 else 2)
        p = [hx + ux * u, y0, hz + uz * u]
        curl = rng.uniform(0.15, 0.5)
        q = 0.0
        for seg in range(3):
            q += curl * (0.5 if seg == 0 else 1.0)
            e = [p[0] - math.cos(an) * math.sin(q) * l * 0.55 + ux * lean * (1 if u > 0 else -1), p[1] + math.cos(q) * l * 0.55, p[2] - math.sin(an) * math.sin(q) * l * 0.55 + uz * lean * (1 if u > 0 else -1)]
            D.tube([tuple(p), tuple(e)], 0.95, CLAD if seg < 2 else HIDE)
            D.ball(e[0], e[1], e[2], 1.2, BONE)
            p = e


def _tower(D, x, z, R, h, twist, enter=None):
    """One breathing stack: a twisted sheaf of ribs and hide, ringed at every joint."""
    rng = D.rng
    g = D.g(x, z)
    lobes = rng.choice((3, 4, 5))
    ph = rng.random() * math.tau
    for y in range(-3, h):
        t = y / float(h)
        r = R * (1.12 - 0.62 * clamp(t, 0, 1)) * (1.0 + 0.10 * math.sin(y * 0.55))
        ring = y % 6 == 0
        n = int(r) + 3
        for ix in range(-n, n + 1):
            for iz in range(-n, n + 1):
                d = math.hypot(ix, iz)
                an = math.atan2(iz, ix) + twist * y + ph
                e = r + 0.9 * math.cos(an * lobes) + (0.7 if ring else 0)
                if d > e:
                    continue
                hollow = enter is not None and d < R * 0.52 and y < h - 5 and r > 3.6
                if hollow:
                    D.set(x + ix, g + y, z + iz, 0 if y > 0 else GRATE)
                    continue
                edge = d > e - 1.2
                rib = math.cos(an * lobes) > 0.72
                D.set(x + ix, g + y, z + iz, BONE if edge and (rib or ring) else VEIN if edge and math.cos(an * lobes) < -0.93 and y % 6 in (2, 3) else HIDE if edge else SINEW)
    top = g + h
    for q in range(3):                                          # the mouth it breathes through
        an = ph + q * 2.1
        D.tube([(x, top - 1, z), (x + math.cos(an) * 1.6, top + 2.5 + q, z + math.sin(an) * 1.6)], 0.7, BONE)
    if enter is not None:
        ex, ez = DIRS[enter]
        for w in range(1, int(R * 1.12) + 4):
            for u in (-1, 0, 1):
                X, Z = x + ex * w - ez * u, z + ez * w + ex * u
                for v in range(1, 5 - abs(u)):
                    if w > R * 0.45:
                        D.set(X, g + v, Z, 0)
                D.set(X, g, Z, GRATE if u == 0 else HIDE)
        bx, bz = -ex, -ez                                       # rungs up the back, and a floor to stand on by the top
        rr = int(R * 0.52)
        lx, lz = x + bx * rr, z + bz * rr
        up = int((h - 8) * 0.55)
        for y in range(1, up + 2):
            D.set(lx + bx, g + y, lz + bz, HIDE)
            D.set(lx, g + y, lz, LADDER, (enter if enter in (0, 2) else enter) & 3)
        for ix in range(-rr - 1, rr + 2):
            for iz in range(-rr - 1, rr + 2):
                if math.hypot(ix, iz) < R * 0.6 and (x + ix, z + iz) != (lx, lz):
                    D.set(x + ix, g + up, z + iz, GRATE)
        D.cache(x + ex, g + up + 1, z + ez, enter)
        D.kit("nerve_coil", x - ez * 2, g + 1, z + ex * 2, enter)
        D.kit("vat", x + ez * 2, g + 1, z - ex * 2, enter)
    return (x, top, z)


def _spires(D):
    rng = D.rng
    R = rng.uniform(5.6, 6.8)
    tops = [_tower(D, D.x, D.z, R, rng.randint(40, 60), rng.uniform(0.05, 0.09) * rng.choice((-1, 1)), rng.randrange(4))]
    n = rng.randint(2, 5)
    a0 = rng.random() * math.tau
    for k in range(n):
        an = a0 + k * math.tau / n + rng.uniform(-0.3, 0.3)
        r = rng.uniform(13, 20)
        x, z = int(D.x + math.cos(an) * r), int(D.z + math.sin(an) * r)
        tops.append(_tower(D, x, z, rng.uniform(2.6, 4.0), rng.randint(18, 40), rng.uniform(-0.12, 0.12)))
    for k in range(1, len(tops)):                               # gut hung from each to the next
        a, c = tops[k], tops[0]
        y = min(a[1], c[1]) - rng.randint(5, 10)
        D.tube(_arc(a[0], y, a[2], c[0], y + rng.randint(2, 6), c[2], -rng.uniform(4, 8)), 0.95, SINEW, keep=True)
        if k > 1:
            p = tops[k - 1]
            y = min(a[1], p[1]) - rng.randint(4, 9)
            D.tube(_arc(a[0], y, a[2], p[0], y, p[2], -rng.uniform(3, 6)), 0.6, HIDE, keep=True)
    for k in range(rng.randint(5, 9)):
        an, r = rng.random() * math.tau, rng.uniform(9, 19)
        x, z = int(D.x + math.cos(an) * r), int(D.z + math.sin(an) * r)
        if (x, D.g(x, z) + 1, z) not in D.c:
            D.kit(rng.choice(("spine_pillar", "nerve_coil", "part_heap", "breathing_vent", "cranium_lamp")) if False else rng.choice(("spine_pillar", "nerve_coil", "part_heap")), x, D.g(x, z) + 1, z, rng.randrange(4))


def _maw(D):
    rng = D.rng
    R = rng.uniform(12, 16)
    deep = min(rng.randint(15, 20), D.h - 34)
    if deep < 10:
        return _heart(D)
    cx, cz, y0 = D.x, D.z, D.h
    a0 = rng.random() * math.tau
    turns = deep * 3.2 / (math.tau * (R * 0.62))
    floor = y0 - deep
    n = int(R) + 6
    for ix in range(-n, n + 1):
        for iz in range(-n, n + 1):
            d = math.hypot(ix, iz)
            if d > R + 5:
                continue
            X, Z = cx + ix, cz + iz
            an = (math.atan2(iz, ix) - a0) % math.tau
            g = D.g(X, Z)
            lip = y0 + int(round(2.2 * math.exp(-((d - R - 1.5) / 1.8) ** 2)))
            if d > R:
                for y in range(min(g, y0) - 1, lip + 1):
                    D.set(X, y, Z, SINEW if (int(an * 9) + y) % 5 == 0 else HIDE)
                for y in range(lip + 1, max(g, lip) + 6):
                    D.set(X, y, Z, 0)
                continue
            # how far down the ledge has wound by here: it follows the wall, narrowing toward the bottom
            wall = lambda y: R - (y0 - y) * (R * 0.42 / deep)                                       # noqa: E731
            for y in range(floor, max(g, y0) + 6):
                r = wall(min(y, y0))
                if d > r:
                    D.set(X, y, Z, SINEW if (y * 3 + int(an * 7)) % 11 < 3 else HIDE)
                else:
                    D.set(X, y, Z, 0)
            for q in range(int(turns) + 2):
                v = an / math.tau + q
                y = y0 - int(v / turns * deep) if v <= turns else None
                if y is None or y <= floor:
                    continue
                r = wall(y)
                if r - 3.2 < d <= r + 0.6:
                    D.set(X, y, Z, GRATE if d < r - 2.2 else HIDE)
                    D.set(X, y - 1, Z, HIDE)
            D.set(X, floor, Z, VEIN if (ix * ix + iz * 3) % 7 < 2 else SINEW)
            D.set(X, floor - 1, Z, HIDE)
    # the teeth: ring below ring, none of them over the ledge's head
    for ring, dy in enumerate((0, 5, 10)):
        if dy > deep - 4:
            break
        m = 22 - ring * 5
        for k in range(m):
            an = a0 + (k + 0.5 * ring) / m * math.tau
            r = R - dy * (R * 0.42 / deep)
            l = rng.uniform(2.2, 4.0) if ring == 0 else rng.uniform(1.4, 2.4)
            y = y0 - dy + (1 if ring == 0 else 0)
            v = ((an - a0) % math.tau) / math.tau
            if ring and any(0 <= y - (y0 - (v + q) / turns * deep) < 4.5 for q in range(int(turns) + 2)):
                continue
            if ring == 0 and v < 0.06:
                continue                                        # (the way in)
            D.tube([(cx + math.cos(an) * (r + 0.8), y + (2 if ring == 0 else 0), cz + math.sin(an) * (r + 0.8)), (cx + math.cos(an) * (r - l * 0.6), y + (l if ring == 0 else -0.8), cz + math.sin(an) * (r - l * 0.6))],
                   lambda t: 1.0 - t * 0.5, BONE)
    for k in (0, 1, 2):                                         # a gap in the lip where the ledge begins
        for q in range(0, 7):
            an = a0 + 0.05 + k * 0.07
            X, Z = cx + math.cos(an) * (R - 2 + q), cz + math.sin(an) * (R - 2 + q)
            D.set(X, y0, Z, HIDE)
            for v in range(1, 5):
                D.set(X, y0 + v, Z, 0)
    for k in range(3):
        an = rng.random() * math.tau
        D.kit(("reclaimer", "husk_pod", "vat")[k], cx + math.cos(an) * 3.4, floor + 1, cz + math.sin(an) * 3.4, rng.randrange(4))
    D.cache(cx, floor + 1, cz)


def _harvester(D):
    rng = D.rng
    f = rng.randrange(4)
    fx, fz = DIRS[f]
    sx, sz = -fz, fx
    L, W, T = rng.randint(11, 13), 6, 6
    y0 = max(D.g(D.x + sx * u + fx * w, D.z + sz * u + fz * w) for u in (-6, 0, 6) for w in (-L, 0, L)) + rng.randint(7, 9)

    def P(u, v, w):
        return D.x + sx * u + fx * w, y0 + v, D.z + sz * u + fz * w
    # the carapace: long, ridged, blunt behind and drawn to a muzzle before
    for w in range(-L, L + 1):
        t = w / float(L)
        rw = W * math.sqrt(max(0.0, 1 - (abs(t) ** 2.6))) + 0.6
        rh = T * math.sqrt(max(0.0, 1 - (abs(t) ** 3.2))) + 0.4
        ridge = w % 4 == 0
        for u in range(-W - 2, W + 3):
            for v in range(-2, T + 3):
                e = (abs(u) / (rw + (0.7 if ridge else 0))) ** 2.4 + (max(0, v) / (rh + (0.8 if ridge else 0))) ** 2.2
                if e > 1:
                    continue
                inside = (abs(u) / max(0.5, rw - 1.4)) ** 2.4 + (max(0, v) / max(0.5, rh - 1.3)) ** 2.2 < 1 and 0 < v and abs(w) < L - 2
                if inside:
                    D.set(*P(u, v, w), 0)
                elif v <= 0:
                    D.set(*P(u, v, w), GRATE if v == 0 and abs(u) < 3 and (u + w) % 2 == 0 else RUST if (w + v) % 5 else PLATE)
                else:
                    D.set(*P(u, v, w), BONE if ridge else HIDE if (w // 4 + (u > 0)) % 3 else CLAD)
        if ridge and abs(w) < L - 1:
            for k in range(1, 4):
                D.set(*P(0, int(rh) + k + 1, w - k // 2), BONE)
    # the picking floor: bins along one side, arms over them, a table at the end
    for w in range(-L + 4, L - 4, 3):
        D.kit("work_arm_off" if (w // 3) % 2 else "limb_rail" if False else "vat", *P(-3, 1, w), f=(f + 1) & 3)
        D.kit("part_heap" if (w // 3) % 2 else "husk_pod", *P(3, 1, w), f=(f + 3) & 3)
    D.cache(*P(0, 1, -L + 4), f=f)
    D.set(*P(0, T - 1, 0), RED)
    # the intake: a funnel of teeth under the muzzle
    for k in range(5):
        r = 1.6 + k * 0.7
        for q in range(16):
            an = q / 16.0 * math.tau
            D.set(*P(int(round(math.cos(an) * r)), -1 - k, L - 3 + int(round(math.sin(an) * r))), BONE if q % 2 and k > 2 else HIDE)
    for sg in (-1, 1):                                          # its lamps, dead or dying
        D.set(*P(sg * 3, 2, L - 1), RED if sg > 0 else GRATE)
    # six legs, knees over its back; one has gone through the ground, one has folded
    for sg in (-1, 1):
        for i, w in enumerate((-L + 3, 0, L - 4)):
            hip = P(sg * (W - 1), 1, w)
            out = rng.uniform(6, 8)
            splay = (i - 1) * rng.uniform(1.5, 4)
            knee = P(sg * (W + out * 0.62), rng.randint(T + 1, T + 5), w + splay * 0.5)
            foot = P(sg * (W + out + 1.5), 0, w + splay)
            gy = D.g(foot[0], foot[2])
            D.tube([hip, knee], 1.25, RUST)
            D.ball(knee[0], knee[1], knee[2], 1.9, BONE)
            D.tube([knee, (foot[0], gy + 1, foot[2])], lambda t: 1.25 - t * 0.5, HIDE)
            D.ball(foot[0], gy + 0.5, foot[2], 2.0, CLAD, ry=1.1)
            D.tube(_arc(hip[0], hip[1] + 1, hip[2], knee[0], knee[1] - 1, knee[2], -1.5, 6), 0.6, SINEW, keep=True)
    # the hatch, and the rungs up to it
    hx, _, hz = P(0, 0, -2)
    gy = D.g(hx, hz)
    back = (f + 2) & 3
    for y in range(gy + 1, y0 + 1):
        D.set(hx, y, hz, LADDER, f)
        D.set(hx - fx, y, hz - fz, BEAM)
    for v in range(1, 4):
        D.set(hx, y0 + v, hz, 0)
        D.set(hx + fx, y0 + v, hz + fz, 0)
    D.set(hx, y0 + 1, hz, LADDER, f)
    D.set(hx - fx, y0 + 1, hz - fz, BEAM)
    D.kit("gauges", *P(0, 2, -L + 3), f=f)
    for k in range(rng.randint(5, 9)):                          # what fell out of it
        x, z = D.x + rng.randint(-9, 9), D.z + rng.randint(-9, 9)
        q = (x, D.g(x, z) + 1, z)
        if q not in D.c:
            if rng.random() < 0.4:
                D.set(q[0], q[1], q[2], SCRAP)
            else:
                D.kit("part_heap", *q, f=rng.randrange(4))


def _gallows(D):
    rng = D.rng
    f = rng.choice((0, 1))
    ax, az = (1, 0) if f == 0 else (0, 1)
    rows, bays = rng.randint(3, 5), rng.randint(4, 7)
    for r in range(rows):
        o = int((r - (rows - 1) / 2.0) * 6)
        x0, z0 = D.x - az * -o - ax * bays * 2, D.z + ax * o - az * bays * 2
        g = max(D.g(x0 + ax * k * 4, z0 + az * k * 4) for k in range(bays + 1))
        for k in range(bays * 4 + 1):
            x, z = x0 + ax * k, z0 + az * k
            D.set(x, g + 6, z, BEAM)
            if k % 4 == 0:
                for y in range(D.g(x, z) + 1, g + 6):
                    D.set(x, y, z, POST)
                D.set(x, D.g(x, z), z, PLATE)
                D.set(x, g + 7, z, BONE)
            else:
                D.kit("chain_hook", x, g + 5, z, f)
                if k % 4 == 2:
                    if rng.random() < 0.8:                      # a shell on the hook: what is left when the use has been taken out
                        D.set(x, g + 4, z, HIDE)
                        D.set(x, g + 3, z, SINEW if rng.random() < 0.5 else HIDE)
                        if rng.random() < 0.5:
                            D.set(x, g + 2, z, SINEW)
                    q = D.g(x, z)
                    D.set(x, q, z, VEIN if rng.random() < 0.3 else HIDE)
                    if rng.random() < 0.4:
                        D.kit("part_heap", x, q + 1, z, rng.randrange(4))
            if rng.random() < 0.12 and k % 4 == 1:
                D.set(x, D.g(x, z) + 1, z, SCRAP)
        if r % 2 == 0:                                          # a lamp over every other row, and it still burns
            x, z = x0 + ax * (bays * 2), z0 + az * (bays * 2)
            D.set(x, g + 7, z, RED)
    # the block at the end, and the drain
    x, z = D.x + ax * (bays * 2 + 4), D.z + az * (bays * 2 + 4)
    for u in range(-2, 3):
        for w in range(-2, 3):
            X, Z = x + u, z + w
            D.set(X, D.g(x, z), Z, GRATE if (u + w) % 2 else HIDE)
            for v in range(1, 5):
                D.set(X, D.g(x, z) + v, Z, 0)
    D.kit("reclaimer", x, D.g(x, z) + 1, z, f)
    D.cache(x + az * 2, D.g(x, z) + 1, z + ax * 2, f)


def _heart(D):
    rng = D.rng
    R = rng.uniform(6.5, 8.5)
    cx, cz, cy = D.x, D.z, D.h + R + 2.5
    lean = rng.random() * math.tau
    lx, lz = math.cos(lean) * 0.35, math.sin(lean) * 0.35
    n = int(R * 1.5) + 2
    for ix in range(-n, n + 1):
        for iy in range(-n, n + 1):
            for iz in range(-n, n + 1):
                x, z = ix + lx * iy, iz + lz * iy
                t = clamp((iy / R + 1.15) / 2.2, 0.06, 1)
                r = R * (0.5 + 0.55 * t) * (1.05 if iy < R * 0.35 else 1.0)
                d = math.hypot(x, z) / r
                q = d * d + (iy / (R * 1.15)) ** 2
                if q > 1:
                    continue
                edge = q > 0.74
                an = math.atan2(z, x)
                vein = abs(math.sin(an * 2.5 + iy * 0.32)) < 0.13
                strap = abs(math.sin(iy * 0.5 + an * 0.5)) < 0.1
                D.set(cx + ix, cy + iy, cz + iz, (VEIN if vein else HIDE if strap else SINEW) if edge else SINEW)
    # its vessels: up out of the crown, over, and down into the ground
    m = rng.randint(6, 8)
    for k in range(m):
        an = k / float(m) * math.tau + rng.uniform(-0.2, 0.2)
        r = rng.uniform(14, 21)
        ex, ez = cx + math.cos(an) * r, cz + math.sin(an) * r
        gy = D.g(ex, ez)
        top = cy + R * 1.1
        pts = []
        for q in range(13):
            t = q / 12.0
            pts.append((cx + math.cos(an) * (R * 0.35 + (r - R * 0.35) * t ** 0.8), top + math.sin(t * math.pi) * rng.uniform(3.6, 4.4) - (top - gy + 1) * t ** 2.2, cz + math.sin(an) * (R * 0.35 + (r - R * 0.35) * t ** 0.8)))
        D.tube(pts, lambda t: 1.7 - t * 0.6, lambda *p: HIDE if int(p[1]) % 3 else BONE)
        D.ball(ex, gy, ez, 2.4, BONE, ry=1.0)
    # the cage that holds it up
    for k in range(5):
        an = (k + 0.5) / 5.0 * math.tau
        pts = []
        for q in range(11):
            t = q / 10.0
            w = R * 1.55 * math.sin(math.pi * (0.14 + t * 0.62))
            pts.append((cx + math.cos(an) * w, D.h - 1 + t * (R * 1.7 + 3), cz + math.sin(an) * w))
        D.tube(pts, 0.95, BONE)
    for ix in range(-6, 7):
        for iz in range(-6, 7):
            if ix * ix + iz * iz < 38:
                D.set(cx + ix, D.g(cx + ix, cz + iz), cz + iz, VEIN if (ix * 3 + iz * iz) % 6 == 0 else HIDE)
    D.kit("nerve_coil", cx + 5, D.g(cx + 5, cz) + 1, cz, 1)
    D.kit("nerve_coil", cx - 5, D.g(cx - 5, cz) + 1, cz, 3)
    D.cache(cx, D.g(cx, cz + 5) + 1, cz + 5, 0)


def _wrecks(D):
    rng = D.rng
    for k in range(rng.randint(4, 7)):
        an, r = rng.random() * math.tau, rng.uniform(0, 17)
        x, z = D.x + math.cos(an) * r, D.z + math.sin(an) * r
        R, up = rng.uniform(4, 7.5), rng.uniform(2.5, 5.5)
        n = int(R) + 1
        for ix in range(-n, n + 1):
            for iz in range(-n, n + 1):
                d = math.hypot(ix, iz) / R
                if d >= 1:
                    continue
                X, Z = int(x + ix), int(z + iz)
                g = D.g(X, Z)
                h = int(up * (1 - d * d) + rng.random() * 0.8)
                for y in range(1, h + 1):
                    D.set(X, g + y, Z, (SCRAP, RUST, SCRAP, SLAG, SCRAP, PLATE)[int(hash64(X, y, Z) % 6)])
                if h and rng.random() < 0.035:
                    D.kit("part_heap", X, g + h + 1, Z, rng.randrange(4))
    for k in range(rng.randint(2, 4)):                          # hulls, their ribs out of the heap
        an, r = rng.random() * math.tau, rng.uniform(4, 16)
        x, z, q = D.x + math.cos(an) * r, D.z + math.sin(an) * r, rng.random() * math.tau
        for i in range(5):
            X, Z = x + math.cos(q) * i * 2.5, z + math.sin(q) * i * 2.5
            w = 4.5 - abs(i - 2) * 0.6
            g = D.g(X, Z)
            pts = [(X - math.sin(q) * w * math.cos(t), g - 1 + w * 1.25 * math.sin(t), Z + math.cos(q) * w * math.cos(t)) for t in (j / 9.0 * math.pi * (0.8 if i % 2 else 1.0) for j in range(10))]
            D.tube(pts, 0.7, BONE if k % 2 else BEAM)
    D.cache(D.x, D.g(D.x, D.z) + 1, D.z)


MAKE = {"ribs": _ribs, "colossus": _colossus, "spires": _spires, "maw": _maw, "harvester": _harvester, "gallows": _gallows, "heart": _heart, "wrecks": _wrecks}


# ================================================================================================ where they lie
def site(ctx, gx, gz):
    """The dead thing of a region cell: (x, z, ground, kind) or None (cached)."""
    memo = ctx.__dict__.setdefault("dead4_sites", {})
    if (gx, gz) in memo:
        return memo[(gx, gz)]
    out = None
    wm = ctx.wm
    rng = random.Random(hash64(ctx.seed, "dead4", gx, gz))
    for _ in range(7):
        x, z = int(gx * CELL + rng.uniform(8, CELL - 8)), int(gz * CELL + rng.uniform(8, CELL - 8))
        kinds = [k for k in KINDS]
        kind = rng.choices([k for k, _w in kinds], [w for _k, w in kinds])[0]
        if not (60 < x < wm.size - 60 and 60 < z < wm.size - 60):
            continue
        h, biome, info = wm.column(x, z)
        if _BLIGHT is None or biome != _BLIGHT or _busy(info):
            continue
        r = ROOM[kind]
        if any((t["x"] - x) ** 2 + (t["z"] - z) ** 2 < (t["r"] * 1.16 + r + 8) ** 2 for t in ctx.towns):
            continue
        hs, ok = [h], True
        for k in range(16):
            an = k / 16.0 * math.tau
            for q in (0.5, 1.0):
                c = wm.column(int(x + math.cos(an) * r * q), int(z + math.sin(an) * r * q))
                if _busy(c[2]):
                    ok = False
                    break
                hs.append(c[0])
            if not ok:
                break
        if ok and max(hs) - min(hs) <= ROUGH[kind]:
            out = (x, z, h, kind)
            break
    memo[(gx, gz)] = out
    return out


def _busy(info):
    return bool(info) and any(info.get(k) is not None for k in ("site", "road", "water", "lava"))


_BLIGHT = None


def dead_thing(ctx, gx, gz):
    """The blocks of a region cell's dead thing by chunk, and its tiles (cached)."""
    memo = ctx.__dict__.setdefault("dead4", OrderedDict())
    v = memo.get((gx, gz))
    if v is None:
        s = site(ctx, gx, gz)
        if s is None:
            v = ({}, {})
        else:
            D = Dead(ctx, s[0], s[1], s[2], random.Random(hash64(ctx.seed, "dead4-make", gx, gz)))
            MAKE[s[3]](D)
            v = D.by_chunk()
        memo[(gx, gz)] = v
        if len(memo) > 40:
            memo.popitem(last=False)
    else:
        memo.move_to_end((gx, gz))
    return v


def stamp(ctx, ch, x0, z0):
    """What of the great dead things lies in this chunk."""
    global _BLIGHT
    if _BLIGHT is None:
        from .worldmap import BIOMES
        _BLIGHT = BIOMES.index("wasteland")
    cx, cz = x0 >> 4, z0 >> 4
    for gx in range((x0 - REACH) // CELL, (x0 + CS + REACH) // CELL + 1):
        for gz in range((z0 - REACH) // CELL, (z0 + CS + REACH) // CELL + 1):
            if site(ctx, gx, gz) is None:
                continue
            blocks, tiles = dead_thing(ctx, gx, gz)
            for (lx, y, lz, bid, meta) in blocks.get((cx, cz), ()):
                ch.set(lx, y, lz, bid, meta)
            for (lx, y, lz, tile) in tiles.get((cx, cz), ()):
                ch.set_tile(lx, y, lz, dict(tile))
