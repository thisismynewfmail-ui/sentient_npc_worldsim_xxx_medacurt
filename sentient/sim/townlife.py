"""A town round the clock (docs/life.md): hours of trade, locked doors, lamps, and where the night goes on.

Every house of trade has its hours (HOURS, by the library's archetype or the kind of store, a little different from house to house).
Those who work there keep them: their day is laid round the shop's (sched_of) - the baker is up at four, the barkeep in bed at
three - and where a house is open longer than one person can stand, its people split the day.

  * closing: the last keeper on duty tells the customers, waits for them, puts out the lamps, goes out and locks the door behind
    them, and goes home (ai/townlife_actions.py LockUp).  In the morning whoever has the key opens it again (OpenUp).
  * with nobody near to see it, the doors are simply found as they should be by the hour (reconcile).
  * lamps burn where people are up: a house lights up at dusk when somebody is at home and goes dark when they are asleep.
  * the night goes on in the houses that are open late.  People go where others are: whoever has a good evening leaves a trace in
    the town's swarm field ("fun"), like ants on a trail, and the next one out follows it - so a street comes alive that nobody
    planned, and another falls quiet (night_places).

Nobody is ever locked in: a door is locked only when all who are left inside hold its key.  All of it is worked out for the towns
awake round the player; what is far away keeps its hours without anybody drawing them (is_open is a question of the clock).
"""
import math
from types import SimpleNamespace

from ..core import errors
from ..core.rng import hash64
from ..world import blocks as B, kit as K

KID = B.KIT_ID
LOCKED = B.DOOR_LOCKED
ALWAYS = (0.0, 24.0)
# opening and closing hour (a closing hour past 24 is the next morning's), by archetype first, then by store
HOURS = {
    # what never closes
    "convenience_store": ALWAYS, "guardhouse": ALWAYS, "hospital": ALWAYS, "guard_station": ALWAYS, "koban": ALWAYS, "fire_station": ALWAYS, "prison": ALWAYS, "barracks": ALWAYS,
    "stone_keep": ALWAYS, "ashen_scrap_fort": ALWAYS, "inn": ALWAYS, "hotel": ALWAYS, "capsule_hotel": ALWAYS, "neo_love_hotel": ALWAYS, "power_station": ALWAYS, "rail_station": (4.5, 25.0),
    # before the town is up
    "bakery": (5.5, 15.5), "fish_market": (5.0, 14.0), "creamery": (6.0, 15.0), "greengrocer": (6.5, 18.5), "butchery": (7.0, 18.0), "coffee_shop": (6.5, 19.0), "cafe": (6.5, 20.5), "tea_house": (8.0, 21.0),
    "temple": (4.5, 22.5), "chapel": (5.5, 21.5), "stables": (6.0, 20.0),
    # the day's trade
    "bank": (9.0, 16.5), "exchange": (8.0, 18.0), "town_hall": (8.0, 17.0), "capitol": (8.0, 18.0), "courthouse": (9.0, 17.0), "library": (8.5, 20.5), "museum": (9.5, 18.0), "observatory": (17.0, 26.0),
    "school": (7.5, 16.0), "clinic": (7.0, 21.0), "manor_office": (9.0, 17.0), "supermarket": (7.0, 22.0), "department_store": (9.5, 20.5), "mall": (9.5, 21.0), "boutique": (10.0, 19.0), "pawnshop": (10.0, 21.5),
    "barbershop": (8.5, 19.0), "bathhouse": (10.0, 23.5), "arena": (12.0, 23.0),
    # after work
    "tavern": (11.5, 25.5), "nightclub": (20.0, 28.0), "eatery": (11.0, 23.0), "restaurant": (11.0, 23.5), "banquet_hall": (17.0, 25.0), "noodle_bar": (11.0, 26.0), "arcade": (11.0, 25.5),
    "music_hall": (16.0, 24.5), "theatre": (16.0, 24.0), "cinema": (13.0, 26.0),
}
DAY = (8.0, 18.0)                         # everybody else
LEISURE = {"tavern", "eatery", "noodle_bar", "arcade", "music_hall", "coffee_shop", "convenience_store", "guardhouse", "temple", "clinic"}      # open on the day of rest too
NIGHT = {"tavern": 1.0, "nightclub": 1.5, "noodle_bar": 0.9, "arcade": 0.9, "music_hall": 0.8, "theatre": 0.8, "cinema": 0.9, "eatery": 0.6, "restaurant": 0.7, "banquet_hall": 0.6, "bathhouse": 0.5, "inn": 0.8}
LAMPS = ("table_lamp", "floor_lamp", "sconce", "pendant", "chandelier", "candles", "candle_stand", "ceiling_light", "string_lights")
LIT = {KID[k]: KID[k + "_off"] for k in LAMPS}
UNLIT = {v: k for k, v in LIT.items()}
NEAR = 86.0                               # how far off doors and lamps are kept
LAMP_STEP = 0.35                          # seconds between one lamp of a house and the next
DRAPES = frozenset((KID["curtain"], KID["curtain_shut"]))


def _clock(h):
    h = h % 24.0
    return "%d:%02d" % (int(h), int(round(h % 1 * 60)) % 60)


class TownLife:
    def __init__(self, session):
        self.s = session
        self.t = 0.0
        self.lamps = {}                   # building key -> its lamps (cells)
        self.drapes = {}                  # building key -> its curtains (a cell of each)
        self.lamp_q = []                  # [(due, cell, on)]
        self.doors = {}                   # building key -> its outer doors (feet cells)
        self.work = {}                    # building key -> (until, [ids of those who work there])
        self.sch = {}                     # person -> (day, hours of their day)
        self.told = {}                    # building key -> when its customers were told to go
        self.i = 0
        self.busy = {}                    # building key -> (npc id, until): somebody is seeing to its door

    # ================================================================== hours
    @staticmethod
    def hours(e):
        """(opening, closing) hour of a building of trade; None for a house, a field, a square."""
        if not e.get("store") or e.get("kind") in ("plaza", "field", "house", "market"):
            return None
        h = HOURS.get(e.get("arch")) or HOURS.get(e.get("store")) or DAY
        if h == ALWAYS:
            return h
        j = ((hash64(e["key"], "hours") % 5) - 2) * 0.25
        return h[0] + j, h[1] + j

    def is_open(self, e, h=None, day=None):
        """By the clock: is this house open for trade?"""
        o = self.hours(e)
        if o is None or o == ALWAYS or e.get("status") not in (None, "built"):
            return True
        c = self.s.clock
        h = c.hour if h is None else h
        day = c.day if day is None else day
        if h < o[1] - 24.0:                                    # (the small hours belong to the evening before)
            h, day = h + 24.0, day - 1
        if day % 6 == 5 and e.get("store") not in LEISURE:
            return False
        return o[0] <= h < o[1]

    def says(self, e):
        """The hours on the door."""
        o = self.hours(e)
        if o is None or o == ALWAYS:
            return "always open"
        return "%s to %s%s" % (_clock(o[0]), _clock(o[1]), "" if e.get("store") in LEISURE else ", closed on the day of rest")

    def opens(self, e):
        """When it opens next, in words."""
        o = self.hours(e)
        h, day = self.s.clock.hour, self.s.clock.day
        for k in range(4):
            if ((day + k) % 6 != 5 or e.get("store") in LEISURE) and (k or h < o[0]):
                return ("at " if k == 0 else "tomorrow at " if k == 1 else "in %d days, at " % k) + _clock(o[0])
        return "some day"

    def workers(self, key):
        """Who works in a building (their ids, in a fixed order)."""
        now = self.s.clock.t
        w = self.work.get(key)
        if w is None or w[0] < now:
            m = self.s.npcs
            tid = key.split(":")[0]
            w = self.work[key] = (now + 240.0, sorted(nid for nid in m.by_town.get(tid, ()) if (m.index.get(nid) or {}).get("job") == key and (m.index.get(nid) or {}).get("alive")))
            if len(self.work) > 2000:
                self.work.clear()
        return w[1]

    def sched_of(self, n):
        """A person's day: {"wake", "bed", "work": (from, to)} - their own (NPCManager._sched_for), laid round the hours of the house
        they work in, and later on the nights they go out.  Hours past 24 are the next morning's."""
        base = n.d.get("sched") or {}
        day = self.s.clock.day
        key = (n.d.get("job") or {}).get("key")
        c = self.sch.get(n.id)
        if c is not None and c[0] == day and c[1] == key and c[2] is n.d.get("sched"):
            return c[3]
        wake, bed = float(base.get("wake", 6.5)), float(base.get("bed", 22.0))
        ws, we = base.get("work", (8.0, 17.0))
        e = self.s.townreg.by_key.get(key) if key else None
        o = self.hours(e) if e is not None else None
        if o is not None and o != ALWAYS and not n.d.get("android") and n.age >= 16:
            crew = self.workers(key)
            k = crew.index(n.id) if n.id in crew else 0
            a, b = o[0] - 0.3, o[1] + 0.3
            if b - a > 11.0:                                   # more than one can stand: two shifts, or one long one that opens late
                mid = (a + b) / 2.0
                if len(crew) > 1:
                    a, b = (a, mid + 0.4) if k % 2 == 0 else (mid - 0.4, b)
                else:
                    a = b - 11.0 if o[1] > 23.0 else a
                    b = min(b, a + 11.0)
            ws, we = a, b
            if we > bed - 1.0:
                bed = we + 1.0
                wake = max(wake, bed - 24.0 + 7.6)
            if ws < wake + 0.8:
                wake = max(3.0, ws - 0.9)
                bed = min(bed, wake + 16.6)
        elif not n.d.get("android") and 17 <= n.age <= 48:
            # a night out: the lively and the restless, some nights and not others - more before the day of rest
            t = n.tags
            itch = t.get("outgoing", 0) * 0.55 + t.get("impulsive", 0) * 0.45 + (0.18 if day % 6 == 4 else 0.0) + (0.12 if n.age < 28 else 0.0) - t.get("hardworking", 0) * 0.25 - t.get("shy", 0) * 0.4
            if itch * 0.8 > (hash64(n.id, day, "night out") % 1000) / 1000.0:
                late = 1.4 + (hash64(n.id, day, "how late") % 100) / 50.0
                bed, wake = min(27.2, max(bed, 23.0) + late), wake + late * 0.6
        out = {"wake": round(wake, 2), "bed": round(bed, 2), "work": (round(ws, 2), round(we, 2))}
        if len(self.sch) > 1500:
            self.sch.clear()
        self.sch[n.id] = (day, key, n.d.get("sched"), out)
        return out

    def sched_rec(self, d):
        """sched_of for a record of somebody who is not awake."""
        if not d.get("sched"):
            return d.get("sched")
        n = SimpleNamespace(id=d.get("id"), d=d, age=d.get("age", 30), tags=d.get("tags") or {})
        try:
            return self.sched_of(n)
        except Exception:
            return d.get("sched")

    @staticmethod
    def now_of(sh, h, day):
        """What the clock says of such a day: {"night", "working", "evening", "h"}, right through midnight."""
        wake, bed, (ws, we) = sh["wake"], sh["bed"], sh["work"]
        late = bed > 24.0 and h < bed - 24.0
        hh, d = (h + 24.0, day - 1) if late or we > 24.0 and h < we - 24.0 else (h, day)
        night = not late and (h >= bed or h < wake)
        return {"night": night, "working": d % 6 != 5 and ws <= hh < we, "evening": we <= hh < bed, "h": h, "late": late}

    # ================================================================== doors
    def outer(self, e):
        """The outer doors of a building: [feet cell]."""
        d = self.doors.get(e["key"])
        if d is None:
            d = []
            for a in e.get("anchors") or ():
                if a.get("k") == "door" and a.get("o") and not a.get("open_air") and not a.get("terrace"):
                    c = tuple(int(v) for v in a["p"])
                    if c not in d:
                        d.append(c)
            self.doors[e["key"]] = d
            if len(self.doors) > 4000:
                self.doors.clear()
        return d

    def set_locks(self, e, on, by=None):
        """Lock or unlock every outer door of a house (shut first).  Returns how many doors changed."""
        w = self.s.world
        n = 0
        for (x, y, z) in self.outer(e):
            bid = w.get(x, y, z)
            if not bid or B.SHAPE[bid] != "door":
                continue
            f = w.get_meta(x, y, z) & 3
            cells = [(x, z)]
            for side in ((f + 1) & 3, (f + 3) & 3):            # (its other leaf)
                dx, dz = B.DIRS[side]
                ob = w.get(x + dx, y, z + dz)
                if ob and B.SHAPE[ob] == "door" and (w.get_meta(x + dx, y, z + dz) & 3) == f:
                    cells.append((x + dx, z + dz))
            for cx, cz in cells:
                for yy in (y, y + 1):
                    ob = w.get(cx, yy, cz)
                    if not ob or B.SHAPE[ob] != "door":
                        continue
                    m = w.get_meta(cx, yy, cz)
                    q = (m & ~4) | LOCKED if on else m & ~LOCKED
                    if q != m:
                        w.set(cx, yy, cz, ob, q, ("npc", by) if by else ("world", None))
                        n += 1
        return n

    def locked(self, e):
        """Is its first outer door locked?  (None: it is not there to be seen.)"""
        w = self.s.world
        for c in self.outer(e):
            bid = w.get(*c)
            if bid and B.SHAPE[bid] == "door":
                return bool(w.get_meta(*c) & LOCKED)
        return None

    def inside(self, e):
        """Who is in a building: [people]."""
        x0, z0, x1, z1 = e["x0"], e["z0"], e["x1"], e["z1"]
        y = e.get("y", 0)
        return [n for n in self.s.npcs.active.values() if n.alive and x0 <= n.pos[0] < x1 + 1 and z0 <= n.pos[2] < z1 + 1 and y - 6 <= n.pos[1] <= y + 60]

    def belongs(self, n, e):
        """Does the key to a building hang on this person's ring?"""
        return e["key"] in ((n.d.get("home") or {}).get("key"), (n.d.get("job") or {}).get("key")) or n.id in (e.get("residents") or ())

    def strangers(self, e):
        """Those inside who could not let themselves out (the player counts)."""
        p = self.s.player
        out = [n for n in self.inside(e) if not self.belongs(n, e)]
        if p.body.alive and e["x0"] <= p.pos[0] < e["x1"] + 1 and e["z0"] <= p.pos[2] < e["z1"] + 1 and e.get("y", 0) - 6 <= p.pos[1] <= e.get("y", 0) + 60 and p.home != e["key"]:
            out.append(p)
        return out

    def keeper_wish(self, n):
        """Is there a door for this person to see to?  ("lock" | "open", building) or None."""
        key = (n.d.get("job") or {}).get("key")
        e = self.s.townreg.by_key.get(key) if key else None
        if e is None or n.d.get("android") or n.age < 16:
            return None
        o = self.hours(e)
        if o is None or o == ALWAYS or not self.outer(e):
            return None
        b = self.busy.get(key)
        if b is not None and b[0] != n.id and b[1] > self.s.clock.t:
            return None
        lk = self.locked(e)
        if lk is None:
            return None
        if self.is_open(e):
            return ("open", e) if lk else None
        if lk:
            return None
        # closing: whoever is still there does it - and the owner comes back for a door left open
        here = e["x0"] - 2 <= n.pos[0] <= e["x1"] + 3 and e["z0"] - 2 <= n.pos[2] <= e["z1"] + 3
        others = [m for m in self.inside(e) if m is not n and (m.d.get("job") or {}).get("key") == key and not m.sleeping]
        if here and (not others or n.id == min([n.id] + [m.id for m in others])):
            return ("lock", e)
        return ("lock", e) if e.get("owner") == n.id and not others and math.dist(n.pos, self.outer(e)[0]) < 60.0 else None

    def told_to_go(self, n):
        """Is this person in a shop that is closing, and not theirs?  The building, or None."""
        if not self.told:
            return None
        e = self.s.townreg.building_at(int(n.pos[0]), int(n.pos[2]))
        t = self.told.get((e or {}).get("key"))
        if t is None:
            return None
        if self.s.clock.t - t > 240.0:
            self.told.pop(e["key"], None)
            return None
        return None if self.belongs(n, e) else e

    # ================================================================== lamps
    def lamps_of(self, e):
        """The lamps of a house that can be lit and put out (the kit's), found once: [cell]."""
        q = self.lamps.get(e["key"])
        if q is not None:
            return q
        w = self.s.world
        out = []
        y0 = int(e.get("y", 0))
        top = y0 + 5 + 4 * int(e.get("floors") or 1)
        if any(w.get(x, y0, z) is None for x in (e["x0"], e["x1"]) for z in (e["z0"], e["z1"])):
            return []
        for x in range(e["x0"], e["x1"] + 1):
            for z in range(e["z0"], e["z1"] + 1):
                for y in range(y0, top):
                    b = w.get(x, y, z)
                    if b in LIT or b in UNLIT:
                        out.append((x, y, z))
        self.lamps[e["key"]] = out
        if len(self.lamps) > 1500:
            self.lamps.pop(next(iter(self.lamps)))
        return out

    def lights(self, e, on, spare=0):
        """Light a house, or put its lamps out, one after the other (spare: so many are left burning)."""
        w = self.s.world
        due = self.s.clock.t + LAMP_STEP
        n = 0
        for k, c in enumerate(self.lamps_of(e)):
            b = w.get(*c)
            if (b in UNLIT if on else b in LIT) and (on or k >= spare):
                self.lamp_q.append((due + n * LAMP_STEP, c, on))
                n += 1
        return n

    def _lamp_step(self, now):
        if not self.lamp_q:
            return
        w = self.s.world
        left = []
        for due, c, on in self.lamp_q:
            if due > now:
                left.append((due, c, on))
                continue
            if on in ("shut", "open"):
                from .kituse import draw
                draw(w, c[0], c[1], c[2], on == "shut", ("world", None))
                continue
            b = w.get(*c)
            to = UNLIT.get(b) if on else LIT.get(b)
            if to:
                w.set(c[0], c[1], c[2], to, w.get_meta(*c), ("world", None))
        self.lamp_q = left

    def _curtains(self, e, dark):
        """At home after dark one draws the curtains; in the morning they are opened."""
        w = self.s.world
        if self.hours(e) is not None or self.s.player.home == e["key"] or any(q[2] in ("shut", "open") for q in self.lamp_q):
            return
        cells = self.drapes.get(e["key"])
        if cells is None:
            y0 = int(e.get("y", 0))
            if any(w.get(x, y0, z) is None for x in (e["x0"], e["x1"]) for z in (e["z0"], e["z1"])):
                return
            cells = [(x, y, z) for x in range(e["x0"], e["x1"] + 1) for z in range(e["z0"], e["z1"] + 1) for y in range(y0 + 1, y0 + 5 + 4 * int(e.get("floors") or 1)) if w.get(x, y, z) in DRAPES]
            self.drapes[e["key"]] = cells
            if len(self.drapes) > 1500:
                self.drapes.pop(next(iter(self.drapes)))
        if not cells or not any(not n.sleeping for n in self.inside(e)):
            return                                             # (nobody there, or nobody up, to see to them)
        was = KID["curtain"] if dark else KID["curtain_shut"]
        due, n = self.s.clock.t + 2.0, 0
        for c in cells:
            if w.get(*c) == was:
                self.lamp_q.append((due + n * 0.6, c, "shut" if dark else "open"))
                n += 1

    def _house(self, e, dark):
        """Somebody up in the house after dark: its lamps burn; everybody asleep or out: they do not."""
        lamps = self.lamps_of(e)
        if not lamps or any(q[1] in lamps for q in self.lamp_q):
            return
        w = self.s.world
        lit = sum(1 for c in lamps if w.get(*c) in LIT)
        trade = self.hours(e)
        up = any(not n.sleeping for n in self.inside(e))
        if trade is not None:
            on = dark and (self.is_open(e) or up)
        else:
            on = dark and up
        if self.s.player.home == e["key"]:
            return                                             # (the player's own lamps are the player's)
        if on and lit < len(lamps):
            self.lights(e, True)
        elif not on and lit:
            self.lights(e, False)

    # ================================================================== the step
    def step(self, dt):
        s = self.s
        now = s.clock.t
        self._lamp_step(now)
        self.t += dt
        if self.t < 0.5:
            return
        self.t = 0.0
        try:
            self._round(now)
        except Exception:
            errors.report("a town's day")

    def _round(self, now):
        """One or two of the houses near the player at a time: are its lamps and its doors as they should be by now?"""
        s = self.s
        p = s.player
        t = s.townreg.town_at(p.pos[0], p.pos[2])
        if t is None:
            return
        es = s.townreg.buildings.get(t["id"]) or ()
        if not es:
            return
        dark = s.clock.is_night() or not 6.7 < s.clock.hour < 18.6
        done = 0
        for _ in range(min(len(es), 24)):
            self.i = (self.i + 1) % len(es)
            e = es[self.i]
            if e.get("status") not in (None, "built") or "x0" not in e:
                continue
            d = math.hypot((e["x0"] + e["x1"]) / 2.0 - p.pos[0], (e["z0"] + e["z1"]) / 2.0 - p.pos[2])
            if d > NEAR:
                continue
            self._house(e, dark)
            self._curtains(e, dark)
            if self.hours(e) is not None:
                self._reconcile(e, d, now)
            done += 1
            if done >= 2:
                break

    def _reconcile(self, e, d, now):
        """A door nobody saw to is as it should be - done while the player is too far off to see that nobody did it."""
        o = self.hours(e)
        if o == ALWAYS:
            if self.locked(e):
                self.set_locks(e, False)
            return
        lk = self.locked(e)
        if lk is None:
            return
        open_ = self.is_open(e)
        if open_ != lk:                                        # (open and unlocked, or shut and locked)
            return
        b = self.busy.get(e["key"])
        if b is not None and b[1] > now:
            return
        if open_:
            if d > 26.0 or not self._soon(e):
                self.set_locks(e, False)
        elif d > (10.0 if self._long_shut(o) else 26.0) and not self.strangers(e):          # (a keeper who never came: some time in the evening somebody turned the key)
            self.set_locks(e, True)
            self.told.pop(e["key"], None)

    def just_shut(self, e):
        """Within three hours of closing time: late, but not so late that nobody would go back for it."""
        o = self.hours(e)
        return o is not None and o != ALWAYS and (self.s.clock.hour - o[1]) % 24.0 < 3.0

    def _long_shut(self, o):
        """Is it an hour and more since closing time?"""
        return (self.s.clock.hour - o[1]) % 24.0 > 1.2

    def _soon(self, e):
        """Will somebody who has the key come and open it?"""
        m = self.s.npcs
        return any(nid in m.active and m.active[nid].alive and not m.active[nid].sleeping for nid in self.workers(e["key"]))

    # ================================================================== the night
    def night_places(self, n, reach=130.0):
        """Where the evening is, for this person: [(how much it calls them, building)], the best first.  A house open late, not too
        far off, that others have found their way to (the "fun" left in the swarm's field) and that is to their taste."""
        reg, m = self.s.townreg, self.s.npcs
        it = n.d.get("interests") or {}
        taste = it.get if isinstance(it, dict) else (lambda k, d=0: d)
        out = []
        for e in reg.buildings.get(n.town, ()):
            w = NIGHT.get(e.get("arch")) or NIGHT.get(e.get("store"))
            if not w or e.get("status") not in (None, "built") or not e.get("door") or not self.is_open(e):
                continue
            d = math.dist(n.pos, e["door"])
            if d > reach:
                continue
            crowd = m.swarm.sense(n.town, e["door"], "fun", 6)[0]
            like = w + min(1.2, crowd * 0.35) - d / reach * 0.5
            st = e.get("arch") if e.get("arch") in NIGHT else e.get("store")
            like += {"tavern": taste("drinking", 0), "nightclub": taste("music", 0) + (0.3 if n.age < 32 else -0.4), "arcade": 0.4 if n.age < 26 else -0.2, "music_hall": taste("music", 0),
                     "theatre": taste("music", 0) * 0.6 + taste("reading", 0) * 0.4, "noodle_bar": n.body.hunger * 0.6, "eatery": n.body.hunger * 0.6}.get(st, 0.0) * 0.6
            like += ((hash64(n.id, e["key"], self.s.clock.day) % 100) / 100.0 - 0.5) * 0.5
            if e["key"] == (n.d.get("home") or {}).get("key") or e["key"] == (n.d.get("job") or {}).get("key"):
                like -= 1.0
            if like > 0.3:
                out.append((like, e))
        out.sort(key=lambda q: -q[0])
        return out[:4]

    def debug(self, tid):
        """For the overlay: what is open, what is shut, who is seeing to it."""
        es = [e for e in self.s.townreg.buildings.get(tid, ()) if self.hours(e) is not None and e.get("status") in (None, "built")]
        op = [e for e in es if self.is_open(e)]
        return {"open": len(op), "shut": len(es) - len(op), "late": sorted({e.get("name") or e["kind"] for e in op if (self.hours(e) or (0, 0))[1] > 23.5})[:8], "lamps": len(self.lamp_q),
                "closing": [self.s.townreg.by_key[k].get("name") for k in list(self.told)[:5] if k in self.s.townreg.by_key]}
