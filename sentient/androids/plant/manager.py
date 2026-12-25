"""Every plant of a world (AndroidManager.plants), and what a player can do in one.

  open          a town's works, as soon as its people are (androids/populate.py): stocked as if it had never been empty
  step          the one the player is near runs as one watches it; the others in long strides
  settle/keep   an android in here is where its place on the line is, from tick to tick
  use_block     a hand on a machine, a belt, a stop, a cube
  on_message    {"t": "plant_op", "key", "op", ...}: the window of a machine, the board, the counters (trade.py)

To the browsers: {"t": "plant", "a": "full" all of one | "ev" what has happened, in order | "mv" how far along everything is | "gone"}.
"""
import math

from ...core import errors
from ...core import turns as TURNS
from ...items import items as I
from ...world import blocks as B, kit as KM
from .. import HEAD, PART, is_android
from .. import parts as P
from .. import persona as AP
from . import cargo as C
from . import flow as F
from . import grandflow as GF
from . import layout as LY
from . import stations as S
from . import trade as TR
from . import staff as SF
from . import control as CT

NEAR, FAR = 96.0, 116.0                   # metres round the middle of it: watched from here, let go of there
ARCH = {"great_reclaim": "big", "grand_reclaim": "grand"}
MAX_AWAKE = 15                            # of those on the line or shelved, how many are people in the world at once, the nearest ones


FRONT = {"counter", "till", "scales", "price_board", "tally_board", "eye_tray", "recycler_press", "android_pod", "limb_rail"}


def short(text, n=200):
    """As much of it as goes on a card: whole words, whole sentences where they fit."""
    t = str(text or "")
    if len(t) <= n:
        return t
    t = t[:n]
    i = max(t.rfind(". "), t.rfind("! "), t.rfind("? "))
    return t[:i + 1] if i > n * 0.55 else t[:max(1, t.rfind(" "))].rstrip(" ,;:-") + "\u2026"


class Plants:
    MAX_AWAKE = MAX_AWAKE

    def __init__(self, m):
        self.m = m
        self.all = {}
        self.t = self.t_mv = self.t_near = self.t_far = 0.0
        self.turns = []                       # (the works nobody is at, and for how long: waiting to be brought up to date, step)
        self.trade = TR.Trade(self)
        self.staff = SF.Staff(self)
        self.desk = CT.Desk(self)
        self.cells = {}                    # key -> {(x, y, z): ("st", id) | ("ed", id) | ("stop", n) | ("bay", n)}
        self.open_ = None                  # the panel the player has open: [key, station]
        self._full = set()                 # to be sent again, whole

    @property
    def s(self):
        return self.m.s

    # ------------------------------------------------------------------ having them
    def open(self, e, stock=True):
        """The plant of a building."""
        key = e["key"]
        if key in self.all or e.get("arch") not in ARCH:
            return self.all.get(key)
        lay = LY.get(ARCH[e["arch"]])
        p = self.all[key] = {"grand": GF.Grand}.get(lay.name, F.Plant)(self.m, key, e.get("name") or "The Reclamation Works", lay, lay.placed(e["x0"], e["y"], e["z0"], int(e.get("rot") or 0)))
        if stock:
            p.stock_up()
        return p

    def of(self, e):
        return self.all.get(e["key"]) if e else None

    def found(self):
        """Any works that has none running in it yet (a town planned, or grown, since): it starts."""
        for e in list(self.s.townreg.by_key.values()):
            if e.get("arch") in ARCH and e.get("status") == "built" and e["key"] not in self.all and str(e["key"]).split(":")[0] in self.m.towns:
                try:
                    self.start(e)
                except Exception:
                    errors.report("a plant begun", who=e["key"])
                    self.all.pop(e["key"], None)
                return

    def start(self, e):
        """Stocked, and with those who work there."""
        p = self.open(e)
        if p is not None:
            self.staff.hire(p)
        return p

    def at(self, x, y, z):
        """(plant, what of it is in this cell)."""
        for k, p in self.all.items():
            q = self.map(p).get((x, y, z))
            if q:
                return p, q
        return None, None

    def map(self, p):
        m = self.cells.get(p.key)
        if m is None:
            m = self.cells[p.key] = {}
            for (x, h, z) in p.lay.belts():
                pass
            for eid, ed in p.lay.ed.items():
                if ed["k"] not in ("belt", "chute"):
                    continue
                s = 0.0
                while s <= ed["len"]:
                    (x, h, z), _ = p.lay.at(eid, s)
                    m[p.pl.cell(int(math.floor(x)), int(math.floor(h - 0.02)), int(math.floor(z)))] = ("ed", eid)
                    s += 0.25
            for sid in p.lay.st:
                for (x, h, z) in p.lay.hull(sid):
                    m[p.pl.cell(x, h, z)] = ("st", sid)
            for sid, s in p.lay.st.items():
                if s["k"] in ("crucible", "well"):
                    for (x, h, z) in p.lay.bath(sid):
                        m[p.pl.cell(x, h, z)] = ("st", sid)
                elif s["k"] == "scale" and p.lay.name in ("big", "grand"):                          # (the mouth in the wall behind it)
                    x0 = int(s["x"]) - 2
                    for x in range(x0, x0 + 4):
                        for h in range(4):
                            m[p.pl.cell(x, h, 13)] = ("st", sid)
            for i, (x, h, z) in enumerate(p.lay.bays.get("stacker", ())):
                m[p.pl.cell(int(x), h, int(z))] = ("bay", i)
            for i, (x, h, z, f) in enumerate(p.lay.stops):
                m[p.pl.cell(x, h, z)] = ("stop", i)
        return m

    # ------------------------------------------------------------------ books
    def to_json(self):
        return {k: p.to_json() for k, p in self.all.items()}

    def load(self, d):
        self.all, self.cells, self._full = {}, {}, set()
        for key, j in (d or {}).items():
            e = self.s.townreg.by_key.get(key)
            if e is None or e.get("arch") not in ARCH:
                continue
            p = self.open(e, stock=False)
            try:
                p.load(j)
                bad = p.sound()
                if bad:
                    self.mend_books(p, bad)
            except Exception:
                errors.report("a plant's books", who=key)

    def mend_books(self, p, bad):
        """Whatever has slipped between two places is put back at the beginning."""
        seen = {q for L in p.e.values() for q in L}
        for s in p.st.values():
            seen |= {h[0] for h in s["hold"]} | {r["c"] for r in s["runs"]} | {o[0] for o in s["out"]} | {v[0] for v in (s.get("shelf") or {}).values()} | set((s.get("bays") or {}).values())
        for cid, c in list(p.c.items()):
            if cid not in seen:
                if c.get("aid") and c["k"] == "unit":
                    p.put_on(c, p.way_in("whole" if p.big(c) else "head"))
                else:
                    p.c.pop(cid)

    def on_join(self, conn):
        self.open_ = None
        self.desk.close()
        self._full |= {k for k, p in self.all.items() if p.near}

    # ------------------------------------------------------------------ time
    def refit(self, p):
        """A piece of the building that has been kept from before its plan was last changed (somebody had put something there): what one cannot see in it is
        laid again, where the machines are now.  Once for every piece."""
        w, done = self.s.world, p.__dict__.setdefault("fitted", set())
        a, b = p.pl.cell(0, 0, 0), p.pl.cell(p.lay.w - 1, 0, p.lay.d - 1)
        for cx in range(min(a[0], b[0]) >> 4, (max(a[0], b[0]) >> 4) + 1):
            for cz in range(min(a[2], b[2]) >> 4, (max(a[2], b[2]) >> 4) + 1):
                c = None if (cx, cz) in done else w.get_chunk(cx, cz)
                if c is None:
                    continue
                done.add((cx, cz))
                if not c.touched:
                    continue
                if not hasattr(p, "solid_"):
                    p.solid_ = {}
                    for q in p.lay.solid():
                        x, y, z = p.pl.cell(*q)
                        p.solid_.setdefault((x >> 4, z >> 4), set()).add((x, y, z))
                want, y0, y1 = p.solid_.get((cx, cz), ()), p.pl.cell(0, min(q[0] for q in CT.LEVELS), 0)[1], p.pl.cell(0, max(q[0] for q in CT.LEVELS), 0)[1] + 13
                there = {((cx << 4) + lx, y, (cz << 4) + lz) for lx in range(16) for lz in range(16) for y in range(y0, y1) if c.get(lx, y, lz) == B.PLANT_HULL}
                for x, y, z in there - set(want):
                    w.set(x, y, z, 0, 0, F.CAUSE)
                for x, y, z in set(want) - there:
                    if w.get(x, y, z) == 0:
                        w.set(x, y, z, B.PLANT_HULL, 0, F.CAUSE)

    def step(self, dt):
        pl = self.s.player.pos
        self.t_find = getattr(self, "t_find", 2.0) - dt
        if self.t_find <= 0:
            self.t_find = 6.0
            self.found()
        self.t_near -= dt
        if self.t_near <= 0:
            self.t_near = 0.5
            for k, p in self.all.items():
                x, y, z = p.middle()
                d = math.hypot(pl[0] - x, pl[2] - z)
                was = p.near
                p.near = d < (FAR if was else NEAR)
                if p.near and p.lay.name == "grand":
                    self.refit(p)
                if p.near and not was:
                    p.said = []
                    self._full.add(k)
                elif was and not p.near:
                    self.s.app.broadcast({"t": "plant", "a": "gone", "key": k})
        self.t += dt
        if self.t >= 0.1:
            t, self.t = self.t, 0.0
            for p in self.all.values():
                if p.near:
                    p.step(t)
                    self._keep(p)
                    self._harm(p, t)
        self.t_far += dt
        if self.t_far >= 3.0:
            t, self.t_far = self.t_far, 0.0
            self.turns = [(p, t) for p in self.all.values() if not p.near]
        while self.turns:                              # (those nobody is at, three seconds at a time: one of the works a step, not all ten of them in the same)
            p, t = self.turns.pop(0)
            if self.all.get(p.key) is p and not p.near:
                p.step(t)
                self._books(p)
                if TURNS.few(dt):
                    break
        for k in list(self._full):
            self._full.discard(k)
            if k in self.all:
                self.all[k].said = []
                self.s.app.broadcast(self.all[k].full())
        self.t_mv += dt
        mv = self.t_mv >= 0.2
        for k, p in self.all.items():
            if not p.near:
                continue
            if p.said:
                ev, p.said = p.said, []
                self.s.app.broadcast({"t": "plant", "a": "ev", "key": k, "ev": ev})
            if mv:
                self.s.app.broadcast({"t": "plant", "a": "mv", "key": k, "l": [[c["id"], c["at"][2]] for c in p.c.values() if c["at"][0] == "e"],
                                          "r": [[sid, r["c"], round(r["t"], 2)] for sid, q in p.st.items() for r in q["runs"]]})
        if mv:
            self.t_mv = 0.0
        self.staff.step(dt)
        self.trade.step(dt)
        self.desk.step(dt)

    def _keep(self, p):
        """Those in here are where they are carried."""
        idx, act = self.m.mgr.index, self.m.mgr.active
        for c in p.c.values():
            aid = c.get("aid")
            if not aid:
                continue
            pos, yaw = p.pos_of(c)
            n = act.get(aid)
            if n is not None:
                n.pos = [pos[0], pos[1], pos[2]]
                n.vel = [0.0, 0.0, 0.0]
                n.yaw = yaw
                n.tilt = [0.0, 0.0]
                n.on_ground = True
            sm = idx.get(aid)
            if sm is not None:
                sm["pos"], sm["pos_valid"] = [round(v, 2) for v in pos], True

    def _books(self, p):
        for c in p.c.values():
            sm = self.m.mgr.index.get(c.get("aid") or "")
            if sm is not None:
                sm["pos"], sm["pos_valid"] = [round(v, 2) for v in p.pos_of(c)[0]], True

    def _harm(self, p, dt):
        """A machine does not know who that is."""
        pl = self.s.player
        if not p.run or not pl.body.alive or pl.gamemode == "creative" or pl.flying:
            return
        x, h, z = p.pl.back(*pl.pos)
        if not (0 <= x <= p.lay.w and 0 <= z <= p.lay.d):
            return
        for sid, s in p.st.items():
            hm = S.KIND[s["k"]].get("harm")
            if not hm or not s["on"]:
                continue
            q = p.lay.st[sid]
            r, lo, hi, dmg = hm
            top = 7 if s["k"] in ("crucible", "well") else 0
            if math.hypot(x - q["x"], z - q["z"]) < r and lo + top <= h - q["h"] <= hi + top and (s["runs"] or s["k"] in ("shredder", "crucible", "well")):
                self._hurt(p, s, dmg * dt)

    def _hurt(self, p, s, dmg):
        pl, k = self.s.player, s["k"]
        part, how = {"shredder": ("l_shin", "cut"), "crucible": ("l_foot", "burn"), "well": ("l_foot", "burn"), "rosette": ("r_upper_arm", "cut"), "calender": ("l_hand", "blunt")}.get(k, ("chest", "blunt"))
        pl.body.hit(part, dmg, how, None)
        now = p.now()
        if now - s.get("ate", -99.0) > 3.0:
            s["ate"] = round(now, 1)
            self.m.notify(None, {"shredder": "The teeth have your boot.", "crucible": "You are standing in steel.", "jaw": "It is coming down, and you are under it.", "compactor": "The wall touches your back.", "well": "You are in the Well. There is no bottom to stand on.",
                                 "rosette": "The wheel has turned, and it is your place it has come to.", "calender": "It has your sleeve."}.get(k, "The machine has not noticed that you are not scrap."), "death")
            for n in self.staff.here(p):
                self.staff.jeer(p, n, k)

    DECK = {B.bid("metal_grate"), B.bid("metal_plate")}         # (what a works' deck is laid with: build/arch4/reclaim.py)

    def hatch(self, p, x0, z0):
        """The hole in the deck over the Compactor: a works that was built before there was one has it cut, once, and a rail put round it.  Only
        its own plates are taken up: what somebody has put there since stays - until something is dropped on it (stations.py: Drop)."""
        w = self.s.world
        cells = {(x, z) for x, _, z in p.lay.hatch}
        new = False
        for i, (x, h, z) in enumerate(p.lay.hatch):
            c = p.pl.cell(x, h, z)
            if i in p.hatched or not (x0 <= c[0] < x0 + 16 and z0 <= c[2] < z0 + 16):
                continue
            p.hatched.append(i)
            if p.lay.name == "big" and w.get(*c) in self.DECK:
                w.set(c[0], c[1], c[2], 0, 0, ("works", p.key))
                new = True
        if not new:
            return
        for x, z in cells:
            for f, (dx, dz) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                q = (x + dx, z + dz)
                if q in cells or q[0] < 46:
                    continue
                c = p.pl.cell(q[0], 7, q[1])
                if x0 <= c[0] < x0 + 16 and z0 <= c[2] < z0 + 16 and w.get(*c) == 0 and w.get(c[0], c[1] - 1, c[2]):
                    w.set(c[0], c[1], c[2], B.KIT_ID["iron_rail"], KM.meta(p.pl.face(f), KM.MAT_ID["cast_iron"]), ("works", p.key))

    def on_chunk(self, ch):
        """The stack stands again where it stood."""
        x0, z0 = ch.cx * 16, ch.cz * 16
        for p in self.all.values():
            if p.lay.hatch:
                self.hatch(p, x0, z0)
            s = p.st.get("stacker")
            for k in list((s or {}).get("bays") or ()):
                b = p.lay.bays["stacker"][int(k)]
                c = p.pl.cell(int(b[0]), b[1], int(b[2]))
                if x0 <= c[0] < x0 + 16 and z0 <= c[2] < z0 + 16:
                    p.block(int(k), True)

    def on_broken(self, c, bid, meta, cause):
        """Somebody has had a piece of it out: the belt ends there, the machine stands still, a cube comes down."""
        p, q = self.at(*c)
        if p is None:
            return
        what, i = q
        by = cause[1] if cause else None
        if what == "bay":
            s = p.st["stacker"]
            t = p.c.get((s.get("bays") or {}).pop(str(i), None) or "")
            if t is not None:
                s["runs"] = [r for r in s["runs"] if r["c"] != t["id"]]
                t["at"] = ["x"]
                at = [c[0] + 0.5, c[1] + 0.05, c[2] + 0.5]
                if t.get("aid"):
                    n = p.free(t, to=at, by=by)
                    if n is not None and by:
                        self.staff.saw(p, "freed", by)
                else:
                    p.c.pop(t["id"], None)
                    p.tell("del", t["id"], "fell")
                    for k, v in C.tally(*(t.get("parts") or ())).items():
                        self.s.entities.drop(I.make(k, v), (at[0], at[1] + 0.3, at[2]), owner=None)
            return
        p.holes.append([c[0], c[1], c[2], bid, int(meta or 0), what, i])
        self.uncut(p)
        if by:
            self.staff.saw(p, "switched", by, i if what == "st" else None)

    def uncut(self, p):
        """What the holes in it mean for the belts and the machines."""
        was = dict(p.cut)
        p.cut = {}
        bad = set()
        for x, y, z, bid, meta, what, i in p.holes:
            if what == "st":
                bad.add(i)
            elif what == "ed":
                s = 0.0
                while s <= p.lay.ed[i]["len"]:
                    (a, h, b), _ = p.lay.at(i, s)
                    if p.pl.cell(int(math.floor(a)), int(math.floor(h - 0.02)), int(math.floor(b))) == (x, y, z):
                        p.cut[i] = min(p.cut.get(i, 1e9), round(s, 2))
                        break
                    s += 0.2
        for sid, s in p.st.items():
            on = sid in bad
            if bool(s.get("broken")) != on:
                if on:
                    s["broken"] = 1
                else:
                    s.pop("broken", None)
                p.tell("st", sid, p.view_st(s))
        if was != p.cut:
            p.tell("cut", p.cut)

    # ------------------------------------------------------------------ what they say, on the way through
    def speak(self, p, n, key, **kw):
        """A line for the moment that nobody in here has said just now."""
        from .. import lines as X
        if n.ad.get("mute"):
            key = "p_mute"
        for _ in range(5):
            line = X.pick(self.m.rng, n, key, **dict({"who": self.s.player.name}, **{k: v for k, v in kw.items() if v is not None}))
            if line and line not in p.lately:
                break
        else:
            return ""
        if not line:
            return ""
        p.lately.append(line)
        del p.lately[:-26]
        p.spoke = self.m.now()
        self.m.mgr.say(n, line if key == "p_mute" else X.garble(self.m.rng, line, n.body.glitch))
        return line

    def chatter(self, n, now, blind):
        """Whoever is in here, of their own accord - and how long until they might again."""
        p, c = self.cargo_of(n)
        rng = self.m.rng
        if c is None:
            return 8.0
        nxt = n.__dict__.pop("_say_next", None)
        if nxt:
            self.speak(p, n, nxt)
            return rng.uniform(12.0, 26.0)
        if now - p.spoke < 1.8:
            return rng.uniform(1.6, 4.0)
        at, pl = c["at"], self.s.player
        nerve = 0.6 + n.mind.emotions.get("fear", 0.0) * 0.8 + n.tags.get("outgoing", 0) * 0.4
        d = math.dist(pl.pos, n.pos)
        if not blind and pl.body.alive and d < 11.0 and now - n.__dict__.get("_pled", -999.0) > 45.0 and any(q.get("id") == pl.id for q in n.percepts):
            n._pled = now
            n.look = ("ent", pl.id)
            mine = c.get("by") == pl.id or (n.mind.rel.get(pl.id) or {}).get("familiarity", 0.0) > 0.35
            self.speak(p, n, "p_owner" if mine else "p_please", who=pl.name)
            n.mind.feel("hope", 0.5, pl.id, "there is somebody down there with hands", None, now)
            return rng.uniform(9.0, 20.0) / nerve
        ahead = self.next_of(p, c)
        if ahead is not None and rng.random() < 0.55:
            c2, o = ahead
            if o is not None and c2["at"][0] == "s" and any(r["c"] == c2["id"] for r in p.st[c2["at"][1]]["runs"]) and not blind:
                self.speak(p, n, "p_watch")
                n.mind.feel("fear", 0.5, None, "I can see what it is doing to %s" % o.d["first"], None, now)
                return rng.uniform(10.0, 24.0) / nerve
            if o is not None and not o.body.unconscious and now - o.__dict__.get("_told", -999.0) > 60.0:
                o._told = now
                self.speak(p, n, "p_ask_ahead")
                o._say_next = "p_tell_ahead"
                o.next_word = now + rng.uniform(2.6, 4.2)
                n.look = ("ent", o.id)
                return rng.uniform(14.0, 34.0) / nerve
        key = "p_cube" if n.form() == "cube" else "p_shelf" if at[0] == "b" else p.murmur(c) if at[0] == "e" else "p_line" if c.get("hung") else "p_belt" if c.get("strap") else None
        if key and rng.random() < 0.6:
            self.speak(p, n, key, count=int(at[2]) + 1 if at[0] == "b" else None)
        return rng.uniform(11.0, 38.0) / nerve

    def next_of(self, p, c):
        """Whoever is in front of it: (their cargo, the person or None)."""
        at = c["at"]
        if at[0] != "e" or c["id"] not in p.e.get(at[1], ()):
            return None
        q = p.e[at[1]]
        i = q.index(c["id"])
        if i > 0:
            o = p.c.get(q[i - 1])
        else:
            b = p.lay.ed[at[1]].get("b")
            s = p.st.get(b) if b else None
            o = p.c.get(s["runs"][0]["c"] or "") if s and s["runs"] else None
        if o is None or not o.get("aid"):
            return None
        return o, self.m.person(o["aid"])

    # ------------------------------------------------------------------ who is in here
    def cargo_of(self, n):
        """(the plant, the cargo) an android is, or (None, None)."""
        q = n.ad.get("pl")
        p = self.all.get(q[0]) if q else None
        c = p.c.get(q[1]) if p else None
        if q and (c is None or c.get("aid") != n.id):
            c = next((x for x in (p.c.values() if p else ()) if x.get("aid") == n.id), None)
            if c is not None:
                n.ad["pl"] = [p.key, c["id"]]
        return (p, c) if c is not None else (None, None)

    def settle(self, n):
        """Where it is, as the plant has it (manager.settle).  False: it is in no plant after all."""
        p, c = self.cargo_of(n)
        if c is None:
            n.ad.pop("pl", None)
            return False
        pos, yaw = p.pos_of(c)
        n.pos, n.yaw, n.vel = list(pos), yaw, [0.0, 0.0, 0.0]
        return True

    def snapshot(self, n, a):
        q = n.ad.get("pl")
        if q:
            a["pl"] = q
            if n.ad.get("blind"):
                a["bl"] = 1

    def words(self, n):
        """For the language model that speaks for one (persona.prompt), and for its window: where it is and what is coming."""
        p, c = self.cargo_of(n)
        if c is None:
            return None
        nx = p.ahead(c)
        k = S.KIND.get(nx) if nx else None
        at = p.lay.st[c["at"][1]]["k"] if c["at"][0] in ("s", "b") and c["at"][1] in p.lay.st else None
        here = S.KIND[at] if at else None
        out = "You are inside %s, a plant where robots are taken apart, crushed and melted, and you are what it is working on. You are %s." % (p.name, p.where(c))
        if n.ad.get("cube"):
            out += " You have been pressed into a cube, %d centimetres on a side. You can still think, see out of one side of it, and talk." % round(n.ad["cube"]["sz"] * 100)
        if here:
            out += " It is %s. %s" % (here["words"], here["feel"])
        elif c.get("hung"):
            out += " You hang by a hook in the ring at the back of your neck, facing the way you are going, and can see the ones ahead of you."
        elif c.get("strap"):
            out += " You are only a head, buckled into an open cradle on a moving belt."
        if k:
            out += " What comes next is %s: %s." % (k["label"], k["words"])
        if not p.run:
            out += " Everything has stopped: somebody has thrown the switch."
        if c.get("grade"):
            out += " A machine has graded you %s." % c["grade"]
        if n.ad.get("blind"):
            out += " Your lenses have been taken out: you see nothing at all."
        if n.ad.get("faceless"):
            out += " Your face has been taken off, in one piece, to be worn by somebody else: there is only what was under it."
        if n.ad.get("mute"):
            out += " Your voice has been drawn out on a hook. You can move your mouth, and no sound comes: answer only with what your mouth and eyes do, in brackets."
        return out

    def unit_acts(self, n):
        """The buttons of the window of somebody in here (menu.acts): [key, words, kind]."""
        p, c = self.cargo_of(n)
        out = []
        if c is None:
            return out
        big = p.big(c) or c["k"] == "cube" and c.get("sz", 1.0) > 0.62
        at = c["at"]
        if big or c["k"] == "cube":
            out.append(["rescue", "Get [im] down" if c.get("hung") else "Get [im] out", "main"])
        else:
            out.append(["pickup", "Take [im] off the belt" if at[0] == "e" else "Take [im] out", "main"])
        out.append(["power", "Switch On" if n.ad.get("off") else "Switch Off", "plain"])
        if p.run:
            out.append(["halt", "Look for the switch", "plain"])
        return out

    def about(self, n):
        """Where it is and what is coming, for its window."""
        p, c = self.cargo_of(n)
        if c is None:
            return None
        k = p.ahead(c)
        at = p.lay.st[c["at"][1]]["k"] if c["at"][0] in ("s", "b") and c["at"][1] in p.lay.st else None
        return {"key": p.key, "name": p.name, "where": p.where(c), "in": S.KIND[at]["label"] if at else None, "words": S.KIND[at]["words"] if at else None, "next": S.KIND[k]["label"] if k in S.KIND else None,
                "nwords": S.KIND[k]["words"] if k in S.KIND else None, "grade": c.get("grade"), "tag": c.get("tag"), "run": p.run, "why": c.get("why")}

    def halt(self, conn, n):
        """Which way is the nearest red button?"""
        p, c = self.cargo_of(n)
        if p is None:
            return
        pl = self.s.player.pos
        best = min((p.pl.p(x + 0.5, h, z + 0.5) for x, h, z, f in p.lay.stops), key=lambda q: math.dist(q, pl), default=None)
        if best is None:
            return
        d = math.dist(best, pl)
        dx, dz = best[0] - pl[0], best[2] - pl[2]
        way = ("north", "east", "south", "west")[int(((math.atan2(dx, -dz) + math.pi / 4) % math.tau) / (math.pi / 2)) % 4]
        self.m.notify(conn, "There is a red button on a post, %d steps to the %s%s." % (max(1, round(d)), way, ", on another floor" if abs(best[1] - pl[1]) > 2.5 else ""))

    # ------------------------------------------------------------------ hands
    def front(self, conn, x, y, z, bid):
        """A counter, a till, a scale, a board in one of the public halls: what is done there.  True: seen to."""
        nm = B.BLOCKS[bid]["name"]
        if not self.all or (nm[2:] if nm.startswith("k_") else nm) not in FRONT:
            return False
        for p in self.all.values():
            if not p.near:
                continue
            a, h, b = p.pl.back(x + 0.5, y + 0.5, z + 0.5)
            if not (0 <= a <= p.lay.w and 0 <= b <= 13.0 and 0.0 <= h < 6.0):
                continue
            pub = getattr(p.lay, "public", None)
            hall = next((q[4] for q in pub or () if q[0] <= a <= q[2] + 1 and q[1] <= b <= q[3]), None)
            if pub and hall is None:
                continue
            if nm == "android_pod" and any(is_android(n) and math.dist(n.pos, (x + 0.5, y, z + 0.5)) < 0.9 for n in self.m.mgr.active.values()):
                return False                                                                 # (somebody stands in it: their window)
            self.trade.show(conn, p, hall or ("store" if a > p.lay.w * 0.58 else "intake"))
            return True
        return False

    def use_block(self, conn, x, y, z, bid):
        """A right-click on some of it.  True: seen to."""
        p, q = self.at(x, y, z)
        if p is None:
            return False
        what, i = q
        pl = self.s.player
        if what == "stop":
            self.stop(conn, p)
        elif what == "ed":
            c = self.under_hand(p, i, (x + 0.5, y + 0.5, z + 0.5))
            if c is None:
                self.m.notify(conn, "It runs from %s." % p.where({"at": ["e", i, 0.0]}).split("from ", 1)[-1] if " from " in p.where({"at": ["e", i, 0.0]}) else "A belt.")
            else:
                self.touch(conn, p, c)
        elif what == "bay":
            s = p.st["stacker"]
            c = p.c.get((s.get("bays") or {}).get(str(i)) or "")
            if c is None:
                return False
            self.touch(conn, p, c)
        elif p.st[i]["k"] == "console":
            self.desk.open(conn, p)
        else:
            self.panel(conn, p, i)
        assert pl
        return True

    def under_hand(self, p, eid, at, r=0.95):
        """What of the cargo is under somebody's hand there."""
        best = None
        for c in p.c.values():
            if c["at"][0] != "e":
                continue
            d = math.dist(p.pos_of(c)[0], at)
            if d < r and (best is None or d < best[0]):
                best = (d, c)
        return best[1] if best else None

    def touch(self, conn, p, c):
        """Somebody's hand on a piece of cargo: whoever it is, their window; whatever it is, into the pack (it is not theirs)."""
        if c.get("aid"):
            n = self.m.person(c["aid"]) or self.m.bring(c["aid"])
            if n is not None:
                return self.m.menu.show(conn, n)
            return
        if c["k"] == "part" and c["part"]["s"] != "head":
            it = P.item(c["part"])
        elif c["k"] == "ingot":
            it = I.make(c["item"], 1)
        else:
            return self.m.notify(conn, {"cube": "A cube. Nobody in it, as far as you can see. It weighs %d kilos." % C.kilos(c), "shred": "It is still warm. You leave it.", "flat": "It weighs more than you do."}.get(c["k"], "It goes by."))
        p.gone(c, "taken")
        pl = self.s.player
        left = pl.inv.add(it)
        if left:
            self.s._throw(left)
        self.s.push_inventory(conn)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "pickup", "id": None, "pos": [round(v, 2) for v in pl.pos]})
        self.staff.saw(p, "took", pl.id)

    def stop(self, conn, p):
        """The red button."""
        pl = self.s.player
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "estop", "id": None, "pos": [round(v, 2) for v in pl.pos], "on": 0 if p.run else 1})
        if p.run:
            p.power(False, pl.id)
            self.m.notify(conn, "Everything stops. It takes the line four seconds to stop swinging.", "world")
            self.staff.saw(p, "stopped", pl.id)
        else:
            p.power(True, pl.id)
            self.m.notify(conn, "It all begins again, from where it was.", "world")

    # ---- the window of a machine
    def panel(self, conn, p, sid, first=True):
        self.open_ = [p.key, sid]
        self.s.player.open = {"kind": "plant", "pos": [round(v) for v in self.s.player.pos]}
        self.s.send(conn, dict(self.view(p, sid), t="plant_panel", first=bool(first)))

    def view(self, p, sid):
        s = p.st[sid]
        k = S.KIND[s["k"]]
        rows = []
        for cid in [r["c"] for r in s["runs"] if r["c"]] + [h[0] for h in s["hold"]]:
            c = p.c.get(cid)
            if c:
                rows.append(self.card(p, c))
        out = {"key": p.key, "id": sid, "k": s["k"], "plant": p.name, "label": k["label"], "words": k["words"], "on": s["on"], "run": p.run, "n": s["n"], "broken": bool(s.get("broken")), "in": rows, "acts": self.acts(p, sid)}
        r = s["runs"][0] if s["runs"] else None
        if r:
            out["prog"] = {"name": r["name"], "t": round(r["t"], 1), "dur": r["dur"]}
        if s.get("shows"):
            out["shows"] = s["shows"]
        if s["k"] == "vault":
            out["shelf"] = [dict(self.card(p, p.c[v[0]]), bay=int(b), days=round(max(0.0, (v[1] - p.now()) / F.DAY), 1)) for b, v in sorted((s.get("shelf") or {}).items(), key=lambda q: int(q[0])) if v[0] in p.c]
        elif s["k"] == "stacker":
            out["shelf"] = [dict(self.card(p, p.c[v]), bay=int(b)) for b, v in sorted((s.get("bays") or {}).items(), key=lambda q: int(q[0])) if v in p.c]
        elif s["k"] == "reader":
            out["tape"] = s.get("tape") or []
        elif s["k"] == "arbiter":
            out["policy"] = p.policy
        elif s["k"] == "crucible":
            out["bath"] = round(s.get("bath", 30.0))
        elif s["k"] == "resurrector":
            out["bench"] = [P.name(q) for q in s.get("bench") or ()]
        elif s["k"] == "mains":
            out["board"] = self.board(p)
        return out

    def card(self, p, c):
        out = {"id": c["id"], "k": c["k"], "nm": c.get("nm"), "where": p.where(c), "grade": c.get("grade"), "tag": c.get("tag")}
        if c.get("aid"):
            sm = self.m.mgr.index.get(c["aid"]) or {}
            out.update({"aid": c["aid"], "nm": sm.get("first") or c.get("nm"), "mine": c.get("by") == self.s.player.id})
            w = C.Who(self.m, c["aid"])
            if w:
                out.update({"on": w.awake(), "look": P.look(w.head) if w.head else None, "cls": w.ad["cls"], "story": short(w.d.get("backstory"))})
        elif c["k"] == "part":
            out["look"] = P.look(c["part"])
        return out

    def board(self, p):
        """All of it at once, for the board in the control room: which machines are on, who is where."""
        return {"st": [[k, s["k"], 1 if s["on"] else 0, len(s["runs"]), len(s["hold"]), s["n"]] for k, s in p.st.items()], "units": [self.card(p, c) for c in p.c.values() if c.get("aid")][:60], "count": p.count_, "policy": p.policy, "run": p.run}

    def acts(self, p, sid):
        """[[op, its words, arg]]: what can be done at this one, now."""
        s, pl, k = p.st[sid], self.s.player, p.st[sid]["k"]
        out = []
        if k == "mains":
            return [["power", "Throw the switch: stop everything" if p.run else "Throw the switch: start it all", 0 if p.run else 1]]
        out.append(["switch", "Stop this machine" if s["on"] else "Start it again", 0 if s["on"] else 1])
        held = pl.held()
        if held and held["k"] in (HEAD, PART) and self.feeds(p, sid, held):
            out.append(["feed", "Put %s in it" % (held.get("name") or "what you're holding"), "held"])
        for n in self.followers(p):
            if self.feeds(p, sid, n):
                out.append(["feed", "Put %s in it" % n.d["first"], n.id])
        if (s["runs"] or s["hold"]) and k not in ("vault", "stacker", "ladle", "caster", "tip", "well", "magpie", "dock", "recruit"):
            out.append(["eject", "Pull out what is in it", 1])
        return out

    def followers(self, p):
        pl = self.s.player
        return [n for n in self.m.mgr.active.values() if is_android(n) and n.ad.get("own") == pl.id and not n.ad.get("carried") and not n.ad.get("pl") and not n.ad.get("at") and math.dist(n.pos, pl.pos) < 7.0]

    MOUTH = {"scale": "in", "rigger": "in", "strapper": "in2", "separator": "b1", "turnout": "r1", "bleeder": "r2", "assessor": "r3", "peeler": "r4", "unmaker": "ru", "gutter": "u4", "points": "tr", "vault": "in", "oculist": "m1", "reader": "m2", "lattice": "m3",
             "jaw": "m4", "shredder": "top", "crucible": "hook", "compactor": "top", "arbiter": "belt",
             "wheel": "r0", "facelift": "r4", "rosette": "ru", "voicer": "h", "quorum": "h", "spreader": "hook", "calender": "bed", "chandelier": "hook", "well": "feed", "grip": "a", "stringer": "a", "truing": "l", "crank": "l", "bay": "f",
             "assize": "hook"}

    def feeds(self, p, sid, what):
        """Would this machine take that?"""
        k = p.st[sid]["k"]
        if k not in self.MOUTH:
            return False
        if isinstance(what, dict):
            if what["k"] == HEAD:
                return k in ("scale", "strapper", "vault", "oculist", "reader", "lattice", "jaw", "shredder", "crucible", "compactor", "arbiter", "voicer", "quorum", "well")
            t, q = what["ap"]["s"] == "torso", what["ap"]["s"]
            return k in ("scale", "strapper", "jaw", "shredder", "compactor", "arbiter", "bay", "well") or t and k in ("gutter", "unmaker", "rosette", "calender") or q.endswith("arm") and k in ("grip", "stringer") or q.endswith("leg") and k in ("stringer", "truing", "crank")
        whole = what.form() == "whole"
        if whole:
            return k in ("scale", "rigger", "turnout", "bleeder", "assessor", "peeler", "unmaker", "crucible", "shredder", "compactor", "arbiter", "wheel", "facelift", "rosette", "spreader", "calender", "chandelier", "assize")
        return k in ("scale", "strapper", "separator", "jaw", "shredder", "crucible", "compactor", "arbiter", "voicer", "quorum")

    def feed(self, conn, p, sid, arg, sure=False):
        """Something of the player's into a machine, by hand."""
        pl, s = self.s.player, p.st[sid]
        port = self.MOUTH.get(s["k"])
        if port is None or not s["on"] or not p.run:
            return self.m.notify(conn, "It is standing still.")
        if len(s["hold"]) > (3 if s["k"] not in ("chandelier", "crank", "bay") else 7) or s["k"] == "chandelier" and s["runs"]:
            return self.m.notify(conn, "It has its mouth full.")
        if arg == "held":
            it = pl.held()
            if not it or it["k"] not in (HEAD, PART) or not self.feeds(p, sid, it):
                return
            if it["k"] == PART:
                pl.inv.take_slot(pl.hotbar)
                self.s.push_inventory(conn)
                c = p.make("part", part=it["ap"], nm=P.name(it["ap"]), by=pl.id)
                c["grade"] = C.of_part(it["ap"])
                return p.enter(c, sid, port)
            n = self.m.wake_item(it, pl.pos)
        else:
            n = self.m.person(arg)
            if n is None or n not in self.followers(p) or not self.feeds(p, sid, n):
                return
        if n is None:
            return
        now = p.now()
        if not n.body.unconscious and not sure and s["k"] != "scale":
            AP.say(self.m.mgr, n, "p_fed_beg", force=True)
            n.mind.feel("fear", 1.0, pl.id, "I'm in front of %s" % S.KIND[s["k"]]["label"], None, now)
            return self.s.send(conn, {"t": "plant_sure", "key": p.key, "id": sid, "arg": arg, "name": n.d["first"], "label": S.KIND[s["k"]]["label"]})
        for lst in (pl.inv.slots, pl.grid):
            for i, q in enumerate(lst):
                if q and q.get("aid") == n.id:
                    lst[i] = None
        self.s.push_inventory(conn)
        if n.id in pl.party:
            pl.party.remove(n.id)
        from .. import bond as BD
        BD.given_up(n, "shop:" + p.key, now)
        n.mind.adjust(pl.id, like=-0.7, trust=-0.9)
        n.mind.remember(now, "fed", "%s put me into %s" % (pl.name, S.KIND[s["k"]]["label"]), pl.id, None, -1.0, 1.0, tags=["android", "violation"])
        AP.hist(n, now, "put into %s by %s" % (S.KIND[s["k"]]["label"], pl.name))
        self.m.mgr.witness(n.pos, "cruelty", pl.id, n.id)
        c = p.make("unit", aid=n.id, nm=n.d["first"], by=pl.id)
        n.ad["pl"], n.ad["own"], n.ad["wired"] = [p.key, c["id"]], "shop:" + p.key, True
        for k in ("carried", "dark", "box", "c_t"):
            n.ad.pop(k, None)
        n.d["job"], n.d["party"] = None, False
        self.m.settle(n)
        self.m.look_changed(n)
        self.m._sync(n)
        p.enter(c, sid, port)
        p.ch(c)

    # ---- off it
    def may_take(self, conn, n):
        """Can a hand get at it where it is?  A thing on a belt can be snatched; what hangs, or is in a machine, only when that has stopped."""
        p, c = self.cargo_of(n)
        if c is None:
            return True
        at = c["at"]
        if at[0] == "e" and p.lay.ed[at[1]]["k"] in ("belt", "chute") and not p.big(c) and not n.ad.get("cube"):
            return True
        if at[0] == "e" and p.lay.ed[at[1]]["k"] == "tube":
            self.m.notify(conn, "It goes by behind the glass.")
            return False
        if at[0] == "s" and at[1] in p.st and p.run and p.st[at[1]]["on"] and p.st[at[1]]["runs"]:
            self.m.notify(conn, "Not while it is running.")
            return False
        if at[0] == "b" and at[1] == "vault" and p.run and p.st["vault"]["on"]:
            self.m.notify(conn, "The shelves do not stop for you. (Stop the Vault, or have them sent down.)")
            return False
        if p.run and at[0] == "e" and p.lay.ed[at[1]]["k"] == "rail":
            self.m.notify(conn, "The hook does not open while the line is running.")
            return False
        return True

    def let_go(self, n, by=None):
        """It is out of the plant: the caller has it now, or it stands there."""
        p, c = self.cargo_of(n)
        if c is None:
            n.ad.pop("pl", None)
            return
        p.take_out(c, "taken off the line by %s" % self.m.mgr.name_of(by) if by else "came off the line")
        p.count_["freed"] += 1
        n.ad.pop("pl", None)
        if by:
            self.staff.saw(p, "freed", by)

    def rescue(self, conn, n):
        """Down off the hook, on its own feet."""
        pl = self.s.player
        p, c = self.cargo_of(n)
        if c is None:
            return
        if math.dist(n.pos, pl.pos) > 6.5:
            return self.m.notify(conn, "Too far away.")
        if not self.may_take(conn, n):
            return
        from .. import bond as BD
        now = p.now()
        out = p.free(c, by=pl.id)
        if out is None:
            return
        self.staff.saw(p, "freed", pl.id)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "unhook", "id": n.id, "pos": [round(v, 2) for v in out.pos]})
        out.ad["own"] = pl.id
        out.ad["stolen"] = ["shop:" + p.key, round(now, 1)]
        if not out.body.unconscious:
            BD.take(self.m, out, pl.id, "shop:" + p.key, "won", now, None)
            out.mind.adjust(pl.id, like=0.6, trust=0.6, familiarity=0.2)
            out.mind.feel("joy", 1.0, pl.id, "%s took me down off the hook" % pl.name, None, now)
            out.mind.remember(now, "rescued", "%s stopped the line and took me down" % pl.name, pl.id, None, 1.0, 1.0, tags=["android", "help"])
            AP.say(self.m.mgr, out, "p_freed", force=True, who=pl.name)
            if not out.thing:
                self.m.mgr._chat_act(out, "follow", conn)
        AP.hist(out, now, "taken off the line by %s" % pl.name)
        self.m._sync(out)

    # ------------------------------------------------------------------ messages
    def on_message(self, conn, msg):
        t = msg.get("t")
        if t == "plant_close":
            self.open_ = None
            self.desk.close()
            if (self.s.player.open or {}).get("kind") in ("plant", "intake", "store"):
                self.s.player.open = None
            return True
        if t != "plant_op":
            return self.trade.on_message(conn, msg)
        p = self.all.get(str(msg.get("key")))
        sid, op, arg = str(msg.get("id") or ""), msg.get("op"), msg.get("arg")
        if p is None or not self.s.player.body.alive or not p.near:
            return True
        if self.desk.op(conn, p, msg):
            return True
        pl = self.s.player
        near = sid in p.lay.st and self.reach(p, sid, pl.pos)
        board = next((k for k, s in p.st.items() if s["k"] == "mains"), None)                     # (from the board one can stop any of them)
        board = board if board and self.open_ == [p.key, board] and op in ("switch", "policy", "power") and self.reach(p, board, pl.pos) else None
        near = near or bool(board)
        if op == "look":
            if sid in p.st:
                self.panel(conn, p, sid, first=False)
            return True
        if not near and pl.gamemode != "creative":
            self.m.notify(conn, "You are too far from it.")
            return True
        if op == "power":
            self.stop(conn, p)
        elif op == "switch" and sid in p.st:
            p.switch(sid, bool(arg), pl.id)
            if not arg:
                self.staff.saw(p, "switched", pl.id, sid)
        elif op == "feed" and sid in p.st:
            self.feed(conn, p, sid, arg, bool(msg.get("sure")))
        elif op == "eject" and sid in p.st:
            self.eject(conn, p, sid)
        elif op == "policy" and p.st.get("arbiter"):
            k, v = str(msg.get("k")), str(msg.get("v"))
            if k in ("good", "poor", "heads") and v in ("unmake", "drop", "mix", "melt", "press", "shred", "keep", "crush", "awake"):
                p.policy[k] = v
                self.staff.saw(p, "meddled", pl.id, "arbiter")
        elif op == "fetch":
            self.trade.send_for(conn, p, str(arg), "vt")
        elif op == "take":
            c = p.c.get(str(arg))
            if c and c.get("aid"):
                n = self.m.person(c["aid"]) or self.m.bring(c["aid"])
                if n is not None:
                    self.rescue(conn, n)
        if self.open_ == [p.key, sid] or board:
            self.panel(conn, p, board or sid, first=False)
        return True

    @staticmethod
    def reach(p, sid, pos):
        x, h, z = p.pl.back(*pos)
        q = p.lay.st[sid]
        w, d = (q["w"], q["d"]) if q["f"] % 2 == 0 else (q["d"], q["w"])
        dx, dz = max(0.0, abs(x - q["x"]) - w / 2.0), max(0.0, abs(z - q["z"]) - d / 2.0)
        return math.hypot(dx, dz) < 4.5 and -3.0 < h - q["h"] < q["hi"] + 2.0

    def eject(self, conn, p, sid, at=None):
        """What is in it, out on the floor."""
        s = p.st[sid]
        at = at or self.s.player.pos
        held = s.get("held") if isinstance(s.get("held"), dict) else {}
        more = [q for q in list(held.values()) + list(s.get("with") or ()) + list(s.get("load") or () if s["k"] == "magpie" else ()) + [s.get(q) for q in ("trunk", "body", "got", "face", "vox", "cord", "shell")] if isinstance(q, str)]
        for k in ("held", "with", "trunk", "body", "got", "face", "vox", "cord", "shell", "asks") + (("load",) if s["k"] == "magpie" else ()):
            s.pop(k, None)
        for cid in [r["c"] for r in s["runs"]] + [h[0] for h in s["hold"]] + more:
            c = p.c.get(cid or "")
            if c is None:
                continue
            if c.get("aid"):
                n = p.free(c, to=[at[0], at[1] + 0.4, at[2]], by=self.s.player.id)
                if n is not None and not n.body.unconscious:
                    AP.say(self.m.mgr, n, "p_freed", force=True, who=self.s.player.name)
            else:
                p.spill(c, "pulled out")
        s["runs"], s["hold"] = [], []
        p.tell("end", sid, None)
        self.staff.saw(p, "switched", self.s.player.id, sid)


assert B and is_android
__all__ = ["Plants", "ARCH"]
