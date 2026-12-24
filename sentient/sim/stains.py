"""Blood that stays where it fell.

  drops       behind somebody who bleeds as they go: closer together, and bigger, the worse it is
  a pool      under somebody who stays where they are, or lies there: as wide as what has run out of them makes it
  a spray     behind whoever has been struck, the way the blow went - and up the wall, if there is one there
  footprints  out of a pool that somebody has walked through, fainter with every step
  a smear     behind somebody who drags themselves along

It dries (and goes brown), rain washes it away, somebody may scrub it up (ai/traces.py, which is also what people make of it),
a block dug from under it takes it along, and after a day there is nothing left of it.  Animals leave it as people do; what has no
blood leaves none.  It is saved with the world (stains.json) and told to the browser as it changes ({"t": "stains"}), which draws it
on whatever is really there (web/js/weapons/stains.js) - with the gore switched on.

Everything here is measured in ml, metres and the world's own seconds.  Chance comes from Python's random: nothing of the world's is
drawn from."""
import json
import math
import os
import random

from ..ai import nav
from ..core import errors
from ..core.rng import clamp
from ..persist import writer
from ..world import blocks as B

DROPS, POOL, SPRAY, WALL, FOOT, SMEAR = range(6)
LIFE = (700.0, 1500.0, 900.0, 1600.0, 420.0, 900.0)     # how long each kind of it is there (s; a day is 1200).  stains.js has the same
MOST = 600                                              # so many at a time, all over the world: then the oldest of the small ones go
EVERY = 0.2
WET = 75.0                                              # so long it comes off on a shoe
THICK = 1600.0                                          # ml on a square metre of floor (1.6 mm of it)
STEP = 1.15                                             # a trail is made of stretches this long: the drops of so much of the way (m)
SOAKS = {"dirt": 1.9, "grass": 1.9, "sand": 2.2, "snow": 2.2, "gravel": 1.8, "cloth": 1.7, "leaves": 1.8}     # (and how much more goes into these)

# how much of it flies when a blow lands, by what did it (life/wounds.py DT)
FLIES = {"bullet_lo": 0.55, "bullet_hi": 1.0, "firearm": 0.8, "kinetic": 1.25, "pellet": 1.0, "cut": 0.75, "chop": 0.95, "pierce": 0.4, "bite": 0.5, "lash": 0.4}
HARD = {"blunt": 0.3, "fist": 0.12, "fall": 0.2, "whip": 0.16}        # (these only where the skin splits: on the head, or a hard one)
HIGH = {"head": 0.92, "neck": 0.85, "chest": 0.72, "back": 0.72, "abdomen": 0.6, "pelvis": 0.52, "buttocks": 0.5, "upper_arm": 0.74, "forearm": 0.6,
        "hand": 0.48, "thigh": 0.4, "shin": 0.18, "foot": 0.05}
NONE, RED, OLD, GREEN = None, 0, 1, 2                                  # what runs in them
COOLANT = 3                                                               # (an android: sentient/androids)
BLOOD = {"skeleton": NONE, "risen_dead": OLD, "ghoul": OLD, "night_stalker": OLD, "crab": GREEN, "bee": GREEN, "scorpion": GREEN, "spider": GREEN, "cave_crawler": GREEN, "jellyfish": NONE,
         "husk_stag": OLD, "seam_tick": OLD, "lamp_moth": GREEN, "wire_crane": 3, "plate_tortoise": 3}


class Stain:
    __slots__ = ("id", "k", "x", "y", "z", "r", "a", "t0", "t", "c", "by", "ml", "w", "soak", "col")

    def row(self):
        """What the browser is told (and what is saved, with the rest of it).  r: how wide a pool is, how high it goes on a wall, how
        faint a footprint is - and of drops, a spray and a smear how far they go, the way a points (a yaw: (-sin, -cos))."""
        return [self.id, self.k, round(self.x, 2), round(self.y, 3), round(self.z, 2), round(self.r, 3), round(self.a, 2), round(self.t, 1), self.c, self.by, round(self.w, 2),
                round(self.ml, 1)]

    @property
    def pos(self):
        return (self.x, self.y, self.z)


class Source:
    """Somebody who bleeds: what has run out of them since the last of it fell, where that was, and the pool they are standing in."""
    __slots__ = ("ml", "x", "z", "pool", "spurt", "hit", "t", "here")

    def __init__(self, x, z, now):
        self.ml, self.x, self.z, self.pool, self.spurt, self.hit, self.t, self.here = 0.0, x, z, None, now, -1e9, now, now


def width(ml, soak=1.0):
    """How far a pool of so much has run out: its radius."""
    return clamp(math.sqrt(max(ml, 0.0) / (THICK * soak * math.pi)), 0.03, 1.15)


def floor_at(world, x, y, z):
    """The floor under a point: (its height, the block it is), or None (nothing within a man's height, or water)."""
    i, k = int(math.floor(x)), int(math.floor(z))
    j = int(math.floor(y + 0.35))
    for h in (j, j - 1, j - 2):
        b = world.get(i, h, k)
        if b is None or (b and B.IS_LIQUID[b]):
            return None
        s = nav.surface(world, i, h, k)
        if s is not None and s <= y + 0.4:
            under = world.get(i, int(math.floor(s - 0.01)), k) or 0
            return s, under
    return None


def wall_before(world, x, y, z, dx, dz, far):
    """The first wall that way: (how far, 0..3: which way its face looks: +x -x +z -z, the block's cell), or None."""
    i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
    sx, sz = (1 if dx > 0 else -1), (1 if dz > 0 else -1)
    tx = ((i + (dx > 0)) - x) / dx if abs(dx) > 1e-6 else 1e9
    tz = ((k + (dz > 0)) - z) / dz if abs(dz) > 1e-6 else 1e9
    ax, az = abs(1.0 / dx) if abs(dx) > 1e-6 else 1e9, abs(1.0 / dz) if abs(dz) > 1e-6 else 1e9
    for _ in range(12):
        if tx < tz:
            t, i, face, tx = tx, i + sx, (1 if sx > 0 else 0), tx + ax
        else:
            t, k, face, tz = tz, k + sz, (3 if sz > 0 else 2), tz + az
        if t > far:
            return None
        b = world.get(i, j, k)
        if b is None:
            return None
        if b and B.SOLID[b]:
            return (t, face, (i, j, k)) if B.SHAPE[b] == "cube" else None      # (a fence, a table, a door: it goes where one can't follow it)
    return None


class Stains:
    def __init__(self, session):
        self.s = session
        self.path = os.path.join(session.dir, "stains.json")
        self.items = {}                      # id -> Stain
        self.cols = {}                       # (x, z) -> ids: what a change of a block there is about
        self.src = {}                        # whose -> Source
        self.feet = {}                       # who has it on their shoes: [steps left, which foot, x, z, colour, whose]
        self.nid = 1
        self.new, self.gone = set(), []
        self.acc = self.told = self.aged = 0.0
        self.turn = 0
        session.world.listeners.append(self._on_block)

    # ================================================================== the world's step
    def step(self, dt):
        self.acc += dt
        if self.acc < EVERY:
            return
        dt, self.acc = self.acc, 0.0
        s, now = self.s, self.s.clock.t
        k = dt * s.clock.scale
        for n in list(s.npcs.active.values()):
            d = n.d
            if d.get("species") or d.get("ahold") or d.get("display") or d.get("breeder") or d.get("beam") or d.get("tether"):
                continue                                    # (the Hollow's own, and whoever is held)
            b = n.body
            if n.alive:
                rate = b.bleeding()
            else:
                since = now - float((d.get("corpse") or {}).get("t", -1e9))       # (it goes on running for a while, less and less)
                rate = min(36.0, b.total_bleed()) * math.exp(-since / 20.0) if 0.0 <= since < 80.0 else 0.0
            if rate > 0.03:
                self._leaks(n.id, n, n.pos, rate, k, now, RED)
        p = s.player
        if p.body.alive and not getattr(p, "fly", False):
            rate = p.body.bleeding()
            if rate > 0.03:
                self._leaks(p.id, p, p.pos, rate, k, now, RED, crawls=p.body.legs() < 0.1)
        if hasattr(s, "creatures"):
            for c in list(s.creatures.items.values()):
                if c.air or getattr(c, "body", None) is None:
                    continue
                rate = c.body.total_bleed()
                if rate > 0.03 and (c.alive or now - self._died(c, now) < 40.0):
                    kind = BLOOD.get(c.species, RED)
                    if kind is not NONE:
                        self._leaks(c.id, c, c.pos, rate * (1.0 if c.alive else 0.4), k, now, kind)
        self._walked_in(now)
        if now - self.aged >= 0.5 or now < self.aged:
            self._ages(now, clamp(now - self.aged, 0.0, 5.0))
            self.aged = now
        if (self.new or self.gone) and now - self.told >= 0.35 or now < self.told:
            self._tell(now)

    def _died(self, c, now):
        t = getattr(c, "bled_t", None)
        if t is None:
            t = c.bled_t = now
        return t

    # ================================================================== where it comes from
    def _leaks(self, who, v, pos, rate, k, now, c, crawls=False):
        """So much runs out of them: onto the ground, where they are."""
        q = self.src.get(who)
        if q is None or now - q.t > 30.0 or math.hypot(pos[0] - q.x, pos[2] - q.z) > 12.0:
            q = self.src[who] = Source(pos[0], pos[2], now)
            if len(self.src) > 80:
                for x in [x for x, o in self.src.items() if now - o.t > 60.0]:
                    del self.src[x]
        q.ml, q.t = min(q.ml + rate * k, 120.0), now
        moved = math.hypot(pos[0] - q.x, pos[2] - q.z)
        if moved > 0.5 and q.pool is not None:
            q.pool = None                                   # (off again: a trail begins here)
        if moved > STEP:
            # on their way: drops, and more of them the worse it is, all along it
            if q.ml < 0.5 and moved < 9.0:
                return
            if q.ml >= 0.5 and moved < 4.0:
                self._put(SMEAR if crawls else DROPS, q.x, pos[1], q.z, now, c, who, ml=q.ml, r=moved, a=math.atan2(-(pos[0] - q.x), -(pos[2] - q.z)))
            elif q.ml >= 0.5:
                self._put(DROPS, pos[0], pos[1], pos[2], now, c, who, ml=q.ml, r=0.2, a=0.0)         # (one here, and there one)
            q.ml, q.x, q.z, q.pool, q.here = 0.0, pos[0], pos[2], None, now
        elif q.ml >= 0.8 and moved < 0.5 and now - q.here > 0.9:
            o = self.items.get(q.pool)
            if o is None:
                x, z = self._under(v, pos)
                o = next((o for o in self.near((x, pos[1], z), 0.5) if o.k == POOL and o.c == c), None)
                if o is None:
                    o = self._put(POOL, x, pos[1], z, now, c, who, ml=q.ml, a=random.uniform(0.0, 6.28))
                    q.ml = 0.0
                    q.pool = o.id if o is not None else None
                    return
                q.pool = o.id
            self.feed(o, q.ml, now)
            q.ml = 0.0
        # an open artery: with every beat of it a little further out
        art = (getattr(v.body, "inner", None) or {}).get("art")
        if art and now >= q.spurt:
            q.spurt = now + random.uniform(1.3, 2.4)
            a = random.uniform(0.0, 6.28)
            self._put(SPRAY, pos[0], pos[1], pos[2], now, c, who, ml=3.0 + 2.0 * rate, r=random.uniform(0.35, 0.85), a=a)

    def _under(self, v, pos):
        """Where the wound is that it runs from: under that part of them as they lie, or by their feet, on that side."""
        parts = v.body.parts
        part = max(parts, key=lambda p: parts[p]["bleed"])
        try:
            from ..ai import aftermath as AF
            lay = AF.lain(v) if getattr(v, "d", None) is not None else None
            if lay is not None:
                a, b, k = AF.BETWEEN.get(part, AF.BETWEEN["chest"])
                (ax, az), (bx, bz) = lay[a], lay[b]
                return ax + (bx - ax) * k, az + (bz - az) * k
        except Exception:
            errors.report("the stains: where somebody lies")
        yaw = float(getattr(v, "yaw", 0.0) or 0.0)
        side = -0.16 if part.startswith("l_") else 0.16 if part.startswith("r_") else 0.0
        on = 0.16 if part not in ("back", "buttocks") else -0.16
        return (pos[0] + math.cos(yaw) * side - math.sin(yaw) * on, pos[2] - math.sin(yaw) * side - math.cos(yaw) * on)

    def struck(self, who, v, pos, tall, d, res, now, c=RED):
        """A blow has landed on somebody: what flies, the way it went - onto the ground behind them, and the wall."""
        dt, sev, part = res.get("dt") or "blunt", float(res.get("sev") or 0.0), str(res.get("part") or "chest")
        k = FLIES.get(dt, 0.0)
        if not k and (sev > 0.55 or part in ("head", "neck") and sev > 0.3):
            k = HARD.get(dt, 0.0)
        ev = res.get("events") or ()
        if k <= 0.0 or sev < 0.12 or "warded" in res and k < 0.5:
            return
        q = self.src.get(who)
        if q is None:
            q = self.src[who] = Source(pos[0], pos[2], now)
        if now - q.hit < 0.15 and random.random() < 0.7:
            return                                          # (a burst of them: not a splash for each)
        q.hit = q.t = now
        k = k * (0.4 + sev) * (1.35 if "death" in ev or "artery" in ev else 1.0)
        dx, dz = float(d[0]), float(d[1])
        l = math.hypot(dx, dz)
        a = math.atan2(-dx, -dz) if l > 0.1 else random.uniform(0.0, 6.28)
        if dt in ("cut", "chop", "lash", "whip"):
            a += random.choice((-1.0, 1.0)) * random.uniform(0.4, 1.3)          # (off the blade, to one side of it)
        a += random.uniform(-0.22, 0.22)
        ux, uz = -math.sin(a), -math.cos(a)
        y = pos[1] + tall * HIGH.get(part[2:] if part[1:2] == "_" else part, 0.65)
        long = 0.35 + 1.7 * k
        w = wall_before(self.s.world, pos[0], y, pos[2], ux, uz, min(2.6, 0.7 + 1.5 * long))
        if w is not None:
            t, face, cell = w
            if t > 0.25 and dt not in ("blunt", "fist", "fall", "whip"):
                self._put(WALL, pos[0] + ux * t, y - 0.12 * t, pos[2] + uz * t, now, c, who, ml=6.0 + 40.0 * k, r=clamp((0.12 + 0.34 * k) * (1.15 - 0.2 * t), 0.1, 0.62), a=face, cell=cell)
            long = min(long, t - 0.15)
        if long > 0.25:
            self._put(SPRAY, pos[0] + ux * 0.2, pos[1], pos[2] + uz * 0.2, now, c, who, ml=3.0 + 24.0 * k, r=min(long, 2.4), a=a)

    def spit(self, who, pos, yaw, ml, now, far=0.45):
        """Coughed up, or spat out: in front of them."""
        self._put(DROPS, pos[0] - math.sin(yaw) * far, pos[1], pos[2] - math.cos(yaw) * far, now, RED, who, ml=ml, r=0.16, a=random.uniform(0.0, 6.28))

    # ================================================================== shoes
    def _walked_in(self, now):
        """Through a pool of it, and on: every step leaves a little less."""
        s = self.s
        wet = [o for o in self.items.values() if o.k == POOL and now - o.t < WET and o.r > 0.13 and o.w < 0.4]
        folk = [n for n in s.npcs.active.values() if n.alive and not n.body.unconscious and n.d.get("kd") is None and not n.sitting
                and not getattr(n, "thing", False)] if wet or self.feet else ()          # (a head has no shoes)
        if wet:
            p = s.player
            if p.body.alive and not getattr(p, "fly", False):
                folk.append(p)
            for o in wet:
                for n in folk:
                    q = n.pos
                    if abs(q[1] - o.y) < 0.4 and (q[0] - o.x) ** 2 + (q[2] - o.z) ** 2 < (o.r * 0.9) ** 2:
                        f = self.feet.get(n.id)
                        if f is None or f[0] < 9:
                            self.feet[n.id] = [9, 1 if f is None else f[1], q[0], q[2], o.c, o.by]
        for i in list(self.feet):
            f = self.feet[i]
            n = s.player if i == s.player.id else s.npcs.active.get(i)
            if n is None or f[0] <= 0:
                del self.feet[i]
                continue
            dx, dz = n.pos[0] - f[2], n.pos[2] - f[3]
            m = math.hypot(dx, dz)
            if m < 0.62:
                continue
            f[2], f[3] = n.pos[0], n.pos[2]
            if m > 2.5:
                continue
            f[0] -= 1
            f[1] = -f[1]
            ux, uz = dx / m, dz / m
            self._put(FOOT, n.pos[0] - uz * 0.1 * f[1], n.pos[1], n.pos[2] + ux * 0.1 * f[1], now, f[4], f[5], ml=0.2, r=(f[0] + 1) / 10.0, a=math.atan2(-ux, -uz))

    # ================================================================== the marks themselves
    def _put(self, k, x, y, z, now, c, by, ml, r=None, a=0.0, cell=None):
        world, soak = self.s.world, 1.0
        if k != WALL:
            f = floor_at(world, x, y, z)
            if f is None:
                return None
            y, under = f
            soak = SOAKS.get(B.BLOCKS[under].get("mat"), 1.0) if under else 1.0
            cell = (int(math.floor(x)), int(math.floor(y - 0.01)), int(math.floor(z)))
        o = Stain()
        o.id, self.nid = self.nid, self.nid + 1
        o.k, o.x, o.y, o.z, o.a, o.t0, o.t, o.c, o.by, o.ml, o.w, o.soak, o.col = k, x, y, z, a, now, now, c, by, ml, 0.0, soak, cell
        o.r = width(ml, soak) if r is None else r
        self._keep(o)
        self.new.add(o.id)
        if len(self.items) > MOST:
            small = [q for q in self.items.values() if q.k in (DROPS, FOOT)] or list(self.items.values())
            self.drop(min(small, key=lambda q: q.t).id)
        return o

    def _keep(self, o):
        self.items[o.id] = o
        self.cols.setdefault((o.col[0], o.col[2]), []).append(o.id)

    def drop(self, i):
        o = self.items.pop(i, None)
        if o is None:
            return
        L = self.cols.get((o.col[0], o.col[2]))
        if L is not None:
            if i in L:
                L.remove(i)
            if not L:
                del self.cols[(o.col[0], o.col[2])]
        self.new.discard(i)
        self.gone.append(i)

    def feed(self, o, ml, now):
        """More of it into the same pool."""
        o.ml, o.t = o.ml + ml, now
        if o.w > 0.0:
            o.w = max(0.0, o.w - 0.1)
        r = width(o.ml, o.soak)
        if r > o.r * 1.04 + 0.004:
            o.r = r
            self.new.add(o.id)

    def wash(self, i, k):
        """Scrubbed at, or rained on.  True: there is nothing left of it."""
        o = self.items.get(i)
        if o is None:
            return True
        was = o.w
        o.w = min(1.0, o.w + k)
        if o.w >= 0.995:
            self.drop(i)
            return True
        if int(o.w * 8) != int(was * 8):
            self.new.add(i)
        return False

    def _ages(self, now, dt):
        """Half a second's worth of it, for one in eight of them at a time."""
        if not self.items:
            return
        self.turn = (self.turn + 1) % 8
        wx = self.s.weather
        for i in [i for i in self.items if i % 8 == self.turn]:
            o = self.items[i]
            if now - o.t > LIFE[o.k] or now < o.t0 - 5.0:
                self.drop(i)
                continue
            if o.k == WALL and o.id % 3:
                continue
            e = wx.env_at((o.x, o.y + 0.2, o.z))
            if e.get("raining") and not e.get("sheltered"):
                self.wash(i, (0.03 if o.k != POOL else 0.02) * dt * 8.0)

    def _on_block(self, x, y, z, bid, meta, cause):
        """A block has changed: what was on it is gone with it, and what it covers is covered."""
        L = self.cols.get((x, z))
        if not L:
            return
        for i in list(L):
            o = self.items.get(i)
            if o is None:
                continue
            cx, cy, cz = o.col
            shape = B.SHAPE[bid] if bid else None
            if y == cy and (not bid or not B.SOLID[bid] or o.k == WALL and shape != "cube"):
                self.drop(i)
            elif o.k != WALL and bid and y in (cy, cy + 1):
                if y > cy and (shape == "layer" or shape == "cube" and B.SOLID[bid]):
                    self.drop(i)                             # (paved over; snowed under)
                elif y == cy or shape in ("layer", "carpet", "slab", "farmland"):
                    f = floor_at(self.s.world, o.x, o.y + 0.1, o.z)
                    if f is None or abs(f[0] - o.y) > 0.04:
                        self.drop(i)                         # (the snow it lay on is deeper now, or has thawed, or there is a block in its place)

    # ================================================================== what others ask
    def near(self, pos, r):
        """All of it within so far of there (walls and all), the nearest first."""
        out, x, y, z = [], pos[0], pos[1], pos[2]
        for o in self.items.values():
            dx, dz = o.x - x, o.z - z
            if -r < dx < r and -r < dz < r and abs(o.y - y) < 2.2:
                d = dx * dx + dz * dz
                if d < r * r:
                    out.append((d, o.id, o))
        out.sort(key=lambda e: e[:2])
        return [o for _, _, o in out]

    def of(self, who, since=-1e9):
        """All that one has left behind them, in the order they left it (footprints are other people's)."""
        return sorted((o for o in self.items.values() if o.by == who and o.k not in (FOOT, WALL) and o.t0 >= since), key=lambda o: (o.t0, o.id))

    # ================================================================== the browser
    def _tell(self, now):
        self.told = now
        add = [self.items[i].row() for i in self.new if i in self.items]
        gone, self.gone = self.gone, []
        self.new = set()
        self.s.app.broadcast({"t": "stains", "add": add, "del": gone, "now": round(now, 2)})

    def on_join(self, conn):
        self.s.send(conn, {"t": "stains", "all": [o.row() for o in self.items.values()], "now": round(self.s.clock.t, 2)})

    # ================================================================== kept with the world
    def save(self):
        writer.write_json(self.path, {"v": 1, "next": self.nid, "list": [o.row() + [round(o.t0, 1), o.soak, list(o.col)] for o in self.items.values()]})

    def restore(self):
        writer.flush()
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            return
        for q in (d or {}).get("list") or () if isinstance(d, dict) else ():
            try:
                o = Stain()
                (o.id, o.k, o.x, o.y, o.z, o.r, o.a, o.t, o.c, o.by, o.w, o.ml, o.t0, o.soak), col = q[:14], q[14]
                o.col = (int(col[0]), int(col[1]), int(col[2]))
                if not (isinstance(o.id, int) and 0 <= o.k <= SMEAR and all(math.isfinite(float(v)) for v in (o.x, o.y, o.z, o.r, o.a, o.t))):
                    continue
            except (TypeError, ValueError, IndexError):
                continue
            self._keep(o)
            self.nid = max(self.nid, o.id + 1)
