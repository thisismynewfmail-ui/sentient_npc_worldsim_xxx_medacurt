"""A plant at work: what is where in it, what moves, what each machine is in the middle of.

  Plant.step      belts, hooks and chutes run (`_edge`); machines do the next of what they are doing (`_station`)
  Plant.out       something put on an edge (or waiting for room on it);  `_arrive`: it has come to the end of one
  Plant.start     a machine begins on something: a run {name, t, dur, beats, seed} - which the browser hears of, and moves the machine by
  Plant.make / end / cube / flatten / shred        what becomes of things
  Plant.hand_in   something over the counter;  `take_out`: somebody lifted off it again
  Plant.tell      what has happened since the last breath, for the browsers (manager.py sends it)

With nobody near it runs in long steps and nothing new comes in; it is the same plant, and whoever is on the hook is still on it.
"""
import collections
import math
import random

from ...core import errors
from ...core.rng import hash64, clamp
from ...items import items as I
from ...world import blocks as B
from .. import is_android
from .. import catalog as K
from .. import maker as MK
from .. import parts as P
from . import cargo as C
from . import layout as LY
from . import stations as S

DAY = 1200.0
CAUSE = ("androids", None)
POLICY = {"good": "unmake", "poor": "mix", "heads": "keep"}
HEADS = {"basic": 11, "fembot": 8, "nandroid": 4, "labor": 3}


class Plant:
    def __init__(self, m, key, name, layout, placed):
        self.m, self.key, self.name = m, key, name
        self.lay, self.pl = layout, placed
        self.c, self.n = {}, 0
        self.e = {k: [] for k in layout.ed}
        self._big = {}               # aid -> ((how often its record was written, alive, what it is), is it big) (big)
        self.st = {k: self._new(k) for k in layout.st}
        self.run, self.off_by, self.off_t = True, None, 0.0
        self.policy = dict(POLICY)
        self.stock = {}                          # metal, cells, wire: {item: n}
        self.lost = []                           # what they had on them, and other single things
        self.spare = []                          # limbs there was no bin for
        self.tick = {}                           # ticket number -> [android, who brought it, when]
        self.tags = 0
        self.cut = {}                            # edge -> how far along it has been cut
        self.waits, self.give = {}, {}           # an edge that ends on another: since when it has had to wait;  one that is asked for a gap: [where, how long a one, till when]
        self.holes = []                          # [[x, y, z, block, meta], ...]: what of it has been broken out
        self.count_ = {"in": 0, "ended": 0, "cubes": 0, "ingots": 0, "freed": 0}
        self.near = False
        self.judge = "rule"
        self.bar = 9.0                           # how much metal there is to a bar
        self.parts_most = 26                     # loose arms and legs: when there are so many about, no more are tipped in
        self.rng = random.Random(hash64(m.s.seed, "plant", key))
        self.said = []                           # events since the last send
        self.wait = 8.0
        self.over = 20.0
        self.hatched = []                                                                   # (which cells of the Drop's hatch have been cut, in a works older than it)
        self.order = self._order()
        self.dirty = True
        self.alarm, self.gap = {}, {}            # what the staff have noticed; which of them are missing (staff.py)
        self.spoke = 0.0                         # when anybody on the line last said something of their own accord
        self.lately = []                         # ... and what: nobody says it again straight after
        self.again = 30.0                        # until the bench at the back makes the next one
        self.sp = {}                             # edge -> how fast it has been set to go, beside what it goes at by itself
        self.log = collections.deque(maxlen=90)  # what has happened: (when, what kind of thing, in words) - for the desk (control.py)

    # ------------------------------------------------------------------ small things
    def _new(self, sid):
        return {"id": sid, "k": self.lay.st[sid]["k"], "on": True, "runs": [], "hold": [], "out": [], "n": 0}

    def _order(self):
        """Edges, the last first: what is ahead makes room before what is behind moves up."""
        return [k for k in reversed(list(self.lay.ed))]

    def now(self):
        return self.m.now()

    @property
    def world(self):
        return self.m.s.world

    @property
    def entry(self):
        return self.m.s.townreg.by_key.get(self.key)

    def middle(self):
        return self.pl.p(self.lay.w / 2.0, 0, self.lay.d / 2.0)

    def who(self, c):
        if c is None or not c.get("aid"):
            return None
        w = C.Who(self.m, c["aid"])
        return w if w else None

    def giver(self, c):
        """Whoever brought it in, by name."""
        by = c.get("by")
        return self.m.mgr.name_of(by).split(" ")[0] if by and by not in ("town", "shop", "cart") else "Mister"

    def big(self, c):
        """A body with limbs on it: it hangs, and it is long."""
        aid, mgr = c.get("aid"), self.m.mgr
        if not aid or aid in mgr.active or c["k"] == "part":
            return self._is_big(c)
        # (only in the books: what they say of its shape is read once, not from the disk every tick it lies on a belt)
        v = (mgr.rec_v.get(aid, 0), bool((mgr.index.get(aid) or {}).get("alive")))
        got = self._big.get(aid)
        if got is None or got[0] != v:
            if len(self._big) > 400:
                self._big.clear()
            got = self._big[aid] = (v, self._is_big(c))
        return got[1]

    def _is_big(self, c):
        w = self.who(c)
        t = w.torso if w else c.get("part") if c["k"] == "part" and c["part"]["s"] == "torso" else None
        return bool(t) and (bool((t.get("on") or {})) or not P.has_legs(t))

    def count(self, k):
        return sum(1 for c in self.c.values() if c["k"] == k)

    def next_tag(self):
        self.tags += 1
        return 100 + (hash64(self.key) % 700) + self.tags

    def tell(self, *ev):
        if self.near:
            self.said.append(list(ev))

    def ch(self, c):
        """It looks different."""
        self.tell("ch", C.show(c, self.m))

    def fx(self, s, a, **kw):
        q = self.lay.st[s["id"]]
        pos = [round(v, 2) for v in self.pl.p(q["x"], q["h"] + 1.4, q["z"])]
        if self.near:
            self.m.s.app.broadcast(dict({"t": "fx", "kind": "andr", "a": a, "id": None, "pos": pos, "k": 0.6}, **kw))

    def seen(self, c):
        """On the counter's books: the ticket they were given, and who for."""
        if c.get("tag") and c.get("aid"):
            self.tick[str(c["tag"])] = [c["aid"], c.get("by"), round(self.now(), 1)]
            if len(self.tick) > 240:
                for k in list(self.tick)[:60]:
                    self.tick.pop(k, None)

    # ------------------------------------------------------------------ things
    def make(self, kind, **kw):
        self.n += 1
        c = dict({"id": "k%d" % self.n, "k": kind, "at": ["x"], "t": round(self.now(), 1), "nm": kind}, **kw)
        self.c[c["id"]] = c
        self.dirty = True
        self.tell("add", C.show(c, self.m), c["at"])
        return c

    def gone(self, c, how="gone"):
        self._lift(c)
        self.c.pop(c["id"], None)
        self.dirty = True
        self.tell("del", c["id"], how)

    def _lift(self, c):
        """Off whatever it is on."""
        at = c["at"]
        if at[0] == "e" and c["id"] in self.e.get(at[1], ()):
            self.e[at[1]].remove(c["id"])
        elif at[0] in ("s", "b") and at[1] in self.st:
            s = self.st[at[1]]
            s["hold"] = [h for h in s["hold"] if h[0] != c["id"]]
            s["runs"] = [r for r in s["runs"] if r["c"] != c["id"]]
            s["out"] = [o for o in s["out"] if o[0] != c["id"]]
            if s["k"] == "stacker":
                for k, v in list((s.get("bays") or {}).items()):
                    if v == c["id"]:
                        s["bays"].pop(k)
                        self.block(int(k), False)
            elif s["k"] == "vault":
                for k, v in list((s.get("shelf") or {}).items()):
                    if v[0] == c["id"]:
                        s["shelf"].pop(k)

    def moved(self, c):
        self.tell("at", c["id"], c["at"])

    def book(self, kind, text):
        """In the day book."""
        self.log.append((self.now(), kind, str(text)[:150]))

    def stocked(self, item, n=1, of=None):
        if item == "memory":
            t = self.memory_of(of)
            self.lost.append(I.make("memory_vial", 1, name="Bottled Memory", text=t or "a room, with the light on", of=of.id if of else None, who=of.first if of else "somebody") if t or of else I.make("scrap_metal", 1))
            del self.lost[:-60]
            return
        self.stock[item] = min(400, self.stock.get(item, 0) + int(n))

    # ------------------------------------------------------------------ along the way
    def span(self, c, rail=False):
        """Half of the room it takes up on what it is on."""
        k = c["k"]
        if k in ("unit", "part"):
            if self.big(c):
                return 0.72 if rail else 1.0
            return 0.34 if k == "unit" or c["part"]["s"] != "torso" else 0.5
        return c.get("sz", 0.6) * 0.6 if k == "cube" else 0.62 if k == "flat" else 0.3

    # ---- what a machine calls its ways out, and whoever works with it: where there is one of each kind those are their names (layout.py: link)
    def io(self, s, role):
        return (self.lay.st[s["id"]].get("io") or {}).get(role, role)

    def mate(self, s, kind):
        """The one of that kind that goes with this one: {} if there is none."""
        return self.st.get(self.lay.st[s["id"]].get(kind, kind)) or {}

    def room_on(self, eid):
        q = self.e.get(eid)
        if q is None:
            return False
        if not q:
            return True
        last = self.c[q[-1]]
        return last["at"][2] >= self.span(last, self.lay.ed[eid]["k"] == "rail") + 0.75

    def put_on(self, c, eid, s=0.0):
        q = self.e[eid]
        i = 0
        while i < len(q) and self.c[q[i]]["at"][2] > s:
            i += 1
        q.insert(i, c["id"])
        c["at"] = ["e", eid, round(s, 3)]
        self.tell("at", c["id"], c["at"])

    def out(self, c, s, eid):
        """Out of a machine: onto an edge as soon as there is room."""
        eid = self.io(s, eid)
        if eid not in self.e:
            return self.astray(c, s, eid)
        c["at"] = ["s", s["id"], "out"]
        s["out"].append([c["id"], eid])

    def _edge(self, eid, dt):
        q = self.e[eid]
        if not q:
            return
        ed = self.lay.ed[eid]
        rail, v = ed["k"] == "rail", ed["v"] * dt * self.sp.get(eid, 1.0)
        cut = self.cut.get(eid)
        ahead = None
        give = self.give.get(eid)
        if give and give[2] < self.now():
            give = self.give.pop(eid) and None
        for cid in list(q):
            c = self.c.get(cid)
            if c is None:
                q.remove(cid)
                continue
            s = c["at"][2]
            lim = ed["len"] if ahead is None else ahead[0] - ahead[1] - self.span(c, rail) - 0.1
            if ahead is None and ed.get("stop") and s <= ed["len"] - ed["stop"] + 0.02 and not self.lets_in(c, ed):
                lim = ed["len"] - ed["stop"]                                                     # (outside it, until there is nobody in it)
            if give:
                g = give[0] - give[1] - self.span(c, rail) - 0.1
                if s <= g:
                    lim = min(lim, g)                                                            # (one of those from the side is let in first)
            ns = max(s, min(s + v, lim))
            if cut is not None and s <= cut < ns + 0.3:
                self.spill(c, "the belt stops there")
                continue
            if eid == "g" and c["k"] == "ingot" and "g2" in self.e:
                f = self.lay.ed["g2"]["fork"]
                if s < f <= ns and self.room_on("g2") and len(self.e["g2"]) < 2 and self.rng.random() < 0.55:
                    q.remove(cid)
                    self.put_on(c, "g2")
                    continue
            for to, f, what, k in ed.get("forks") or ():
                if c["k"] == what and s < f <= ns and self.room_on(to) and len(self.e[to]) < 2 and self.rng.random() < k:
                    q.remove(cid)
                    self.put_on(c, to)
                    break
            if c["at"][1] != eid:
                continue
            if ns != s:
                c["at"][2] = round(ns, 3)
            if ahead is None and ns >= ed["len"] - 1e-3 and self._arrive(c, ed):
                continue
            ahead = (ns, self.span(c, rail))

    def lets_in(self, c, ed):
        """Would the machine at the end of an edge have this one now?"""
        s = self.st.get(ed["b"])
        return s is not None and s["on"] and not s.get("jam") and not s.get("broken") and S.WORK[s["k"]].takes(self, s, c, ed["port"])

    def astray(self, c, s, eid):
        """There is no such way out of it here: what nobody wants is gone, and whoever is somebody stands on the floor."""
        if c.get("aid"):
            self.free(c)
        else:
            self.gone(c)

    def turnout(self, c, ed):
        """Which way at a switch, of those there is room on: the one with the least on it, if it leads somewhere that is running."""
        L = [q for q in ed["split"] if self.room_on(q)]
        if not L:
            return None
        return min(L, key=lambda q: (self._dead(q), len(self.e[q]) + self.rng.random()))

    def _dead(self, eid):
        b = self.st.get(self.lay.ed[eid].get("b"))
        return bool(b) and (not b["on"] or bool(b.get("broken")))

    def _arrive(self, c, ed):
        """At the end of it.  True: it has gone on."""
        if ed.get("split") or ed.get("by"):
            to = self.turnout(c, ed) if ed.get("split") else ed["by"].get(c["k"]) or next(iter(ed["by"].values()))
            if to is None or not self.room_on(to):
                return False
            self.e[ed["id"]].remove(c["id"])
            self.put_on(c, to)
            return True
        j = ed.get("join")
        if j:
            at, rail = ed["js"], self.lay.ed[j]["k"] == "rail"
            mine = self.span(c, rail)
            for x in self.e[j]:
                o = self.c[x]
                if abs(o["at"][2] - at) < mine + self.span(o, rail) + 0.05:
                    now = self.now()
                    if now - self.waits.setdefault(ed["id"], now) > 6.0:                          # (nobody waits at the side of a busy line for ever)
                        self.give[j] = [at, mine + 0.1, now + 2.5]
                    return False
            self.waits.pop(ed["id"], None)
            self.give.pop(j, None)
            self.e[ed["id"]].remove(c["id"])
            self.put_on(c, j, at)
            return True
        b = ed["b"]
        if b == "store":
            self.e[ed["id"]].remove(c["id"])
            self._store(c, ed["port"])
            return True
        s = self.st.get(b)
        if s is None:
            self.gone(c)
            return True
        if not self.lets_in(c, ed):
            return False
        self.e[ed["id"]].remove(c["id"])
        self.enter(c, b, ed["port"])
        return True

    def enter(self, c, sid, port):
        s = self.st[sid]
        s["hold"].append([c["id"], port])
        c["at"] = ["s", sid, "in"]
        self.tell("at", c["id"], c["at"])
        S.WORK[s["k"]].entered(self, s, c, port)

    # ------------------------------------------------------------------ machines
    def start(self, s, cid, port, name, dur, beats):
        r = {"c": cid, "port": port, "name": name, "t": s.pop("t0", 0.0), "dur": round(dur, 2), "b": [[round(t, 2), w, a] for t, w, a in beats], "i": 0, "seed": self.rng.randrange(1 << 20)}
        if s.get("with"):                                                        # (whoever is in it together with that one)
            r["w"] = [k for k in s["with"] if k in self.c]
        s["runs"].append(r)
        s["n"] += 1
        self.tell("run", s["id"], self.view_run(r))
        return r

    @staticmethod
    def view_run(r):
        return {"c": r["c"], "port": r["port"], "name": r["name"], "t": round(r["t"], 2), "dur": r["dur"], "b": r["b"], "seed": r["seed"], **({"w": r["w"]} if r.get("w") else {})}

    def _station(self, s, dt):
        if not s["on"] or s.get("broken"):
            return
        W = S.WORK[s["k"]]
        pace = s.get("pace", 1.0) * self.force(s)
        for r in list(s["runs"]):
            if W.holds(self, s, r):
                continue
            r["t"] += dt * pace
            if s.get("hand") and r["i"] < len(r["b"]) and r["t"] > r["b"][r["i"]][0] - 0.02:                     # (by hand: it waits before the next thing it does, till it is told)
                if s.get("go"):
                    s["go"] = 0
                else:
                    r["t"] = max(0.0, r["b"][r["i"]][0] - 0.02)
            c = self.c.get(r["c"]) if r["c"] else None
            if r["c"] and c is None:
                s["runs"].remove(r)
                self.tell("end", s["id"], r["c"])
                continue
            while r["i"] < len(r["b"]) and r["b"][r["i"]][0] <= r["t"] and r in s["runs"]:
                _, what, arg = r["b"][r["i"]]
                r["i"] += 1
                try:
                    W.beat(self, s, r, c, what, arg)
                except Exception:
                    errors.report("a plant's %s" % s["k"], who=self.key)
            if r["t"] >= r["dur"] and r in s["runs"]:
                s["runs"].remove(r)
                self.tell("end", s["id"], r["c"])
                if r["c"] and r["c"] not in self.c:
                    continue
                try:
                    W.done(self, s, r, c)
                except Exception:
                    errors.report("a plant's %s, finishing" % s["k"], who=self.key)
        for o in list(s["out"]):
            if o[0] not in self.c:
                s["out"].remove(o)
            elif self.room_on(o[1]):
                s["out"].remove(o)
                self.put_on(self.c[o[0]], o[1])
        guard = 0
        while s["hold"] and len(s["runs"]) < W.cap and len(s["out"]) < 3 and guard < 6 and W.ready(self, s, dt):
            guard += 1
            cid, port = s["hold"].pop(0)
            c = self.c.get(cid)
            if c is None:
                continue
            S.WAY[0] = s.get("way")
            try:
                name, dur, beats = W.begin(self, s, c, port, self.rng)
            except Exception:
                errors.report("a plant's %s, beginning" % s["k"], who=self.key)
                self.gone(c)
                continue
            finally:
                S.WAY[0] = None
            self.start(s, cid, port, name, dur, beats)
        S.WAY[0] = s.get("way")
        try:
            W.idle(self, s, dt)
        except Exception:
            errors.report("a plant's %s, by itself" % s["k"], who=self.key)
        finally:
            S.WAY[0] = None

    def force(self, s):
        """How much of what drives it a machine has (grandflow.py: steam)."""
        return 1.0

    def step(self, dt):
        if not self.run:
            return
        for eid in self.order:
            self._edge(eid, dt)
        for sid in self.lay.order:
            self._station(self.st[sid], dt)
        if self.near:
            self.wait -= dt
            if self.wait <= 0:
                self.wait = self.rng.uniform(17.0, 34.0)
                self.arrivals()
            self.over -= dt
            if self.over <= 0:
                self.over = self.rng.uniform(24.0, 50.0)
                self.overflow()
        self.again -= dt
        if self.again <= 0:
            self.again = self.rng.uniform(70.0, 140.0) if self.near else 500.0
            self.second_hand()

    # ------------------------------------------------------------------ what becomes of things
    def end(self, c, how):
        """The end of somebody."""
        w = self.who(c)
        if not w:
            return
        self.count_["ended"] += 1
        self.book("end", "%s: %s" % (w.first, how))
        m = self.m
        mine = c.get("by") == m.s.player.id or w.ad.get("own") == m.s.player.id
        if w.n is not None:
            w.n.ad.pop("pl", None)
            m.unmake(w.n, how, None, quiet=not mine and w.n.mind.rel.get(m.s.player.id, {}).get("familiarity", 0) < 0.2)
        else:
            d = w.d
            d["android"].pop("pl", None)
            d["state"] = "dead"
            d.setdefault("body", {}).update({"alive": False, "cause_of_death": how})
            m.mgr.index[w.id].update({"alive": False, "state": "dead", "corpse": None})
            m.ids.discard(w.id)
            m.mgr._write(d)
            if mine:
                m.s.notify("death", "%s is no more: %s." % (d.get("name") or w.first, how))

    def parts_in(self, c):
        """Everything in it, as parts."""
        w = self.who(c)
        if w and c["k"] == "unit":
            return [q for q in (w.head, w.torso) if q]
        if c["k"] == "part":
            return [c["part"]]
        return list(c.get("parts") or ())

    def cube(self, c, more=()):
        """All of it, and whatever is in there with it, one cube.  If there is somebody in it, it is still them."""
        parts = self.parts_in(c)
        looks = C.looks_of(c)
        w = self.who(c)
        if w and c["k"] == "unit":
            a = w.app()
            looks = [q for q in (a["head"], a["body"]) if q]
        for o in more:
            parts += self.parts_in(o)
            looks += C.looks_of(o)
            self.gone(o, "in")
        sz = C.edge_of(parts)
        c.update({"k": "cube", "sz": sz, "looks": looks[:7], "hung": 0, "strap": 0, "nm": ("%s, cubed" % w.first) if w else "a cube"})
        c.pop("part", None)
        self.count_["cubes"] += 1
        if w:
            t = w.torso
            for q in [w.head, t] + list((t.get("on") or {}).values() if t else ()):
                if q and q["q"] > 1:
                    q["q"], q["hp"] = 1, 0.4
            w.ad["cube"] = {"sz": sz, "of": looks[:7], "t": round(self.now(), 1)}
            w.hist("made into a cube")
            w.remember("cubed", "three walls came in, one after another, and I am the shape of a box", imp=1.0)
            w.save()
        else:
            c["parts"] = parts
        self.ch(c)

    def flatten(self, c):
        parts = self.parts_in(c)
        y = C.tally(*parts) if parts else dict(c.get("yield") or {"scrap_metal": 2})
        kg = C.kilos(c, self.who(c))
        looks = C.looks_of(c)
        for k in ("part", "parts", "aid"):
            c.pop(k, None)
        c.update({"k": "flat", "yield": y, "kg": kg, "looks": looks[:5], "nm": "what the press left", "strap": 0})
        self.ch(c)

    def shred(self, c):
        parts = self.parts_in(c)
        y = C.tally(*parts) if parts else dict(c.get("yield") or {"scrap_metal": 2})
        y.pop("persona_lattice", None)
        kg = max(3.0, C.kilos(c))
        for k in ("part", "parts", "looks", "sz", "aid", "gut", "strap", "hung", "bare"):
            c.pop(k, None)
        c.update({"k": "shred", "yield": y, "kg": kg, "nm": "what comes out"})
        self.ch(c)

    def memory_of(self, w):
        """Something out of somebody's head, as one line."""
        if w is None:
            return None
        if w.n is not None:
            L = [x["text"] for x in w.n.mind.recall(None, n=24) if x.get("text")]
            if L:
                return self.rng.choice(L)
        t = (w.d.get("backstory") or "").replace("\n", " ").split(". ")
        t = [x.strip(". ") for x in t if len(x) > 12]
        return self.rng.choice(t) if t else None

    # ------------------------------------------------------------------ what they have on them
    def belongings(self, c):
        w = self.who(c)
        if not w:
            return []
        out = [("o", k) for k, v in (w.d.get("outfit") or {}).items() if v] if w.n is None else [("o", k) for k, v in (w.n.outfit or {}).items() if v]
        inv = w.n.inv.slots if w.n is not None else (w.d.get("inv") or {}).get("slots") or []
        return out + [("i", i) for i, it in enumerate(inv or ()) if it]

    def strip(self, c, n):
        """So many things off them: [item]."""
        w = self.who(c)
        got = []
        for kind, k in self.belongings(c)[:n]:
            if kind == "o":
                o = w.n.outfit if w.n is not None else w.d["outfit"]
                it = o.pop(k, None)
                if it is not None:
                    it = dict(it)
                    it.setdefault("slot", k)
                    it["n"] = 1
            else:
                inv = w.n.inv.slots if w.n is not None else w.d["inv"]["slots"]
                it, inv[k] = inv[k], None
            if it:
                got.append(it)
        if got:
            if w.n is not None:
                self.m.look_changed(w.n)
            else:
                self.m.mgr._write(w.d)
            self.ch(c)
        return got

    def sort_goods(self, s, items, c):
        for it in items:
            k = str(it.get("k") or "")
            if k == "android_head":
                continue
            poor = k.startswith("cloth:") and int(it.get("q", 1)) >= 3 or k in ("note",) or self.rng.random() < 0.18
            it["from"] = c.get("aid")
            s.setdefault("rags" if poor else "keep", []).append(it)

    def goods_out(self, s):
        for k, kind, eid, nm in (("keep", "goods", "t2", "what they had on them"), ("rags", "rags", "t1", "rags")):
            L = s.pop(k, None)
            if L and self.io(s, eid) in self.e:
                self.out(self.make(kind, items=L, nm=nm), s, eid)
            elif L and kind == "goods":
                self.lost += L

    # ------------------------------------------------------------------ to the front
    def _store(self, c, port):
        k = c["k"]
        if k == "goods":
            self.lost += c.get("items") or []
            del self.lost[:-60]
        elif k in ("metal", "shred", "flat"):
            for a, n in (c.get("yield") or {}).items():
                self.stocked(a, n)
        elif k == "ingot":
            self.stocked(c["item"], 1)
            self.count_["ingots"] += 1
        elif k == "part":
            it = P.item(c["part"])
            e = self.entry
            if e is None or not self.m.works.stash(e, it):
                self.spare.append(it)
                if len(self.spare) > 40:
                    for a, n in P.scrap_yield(self.spare.pop(0)["ap"]):
                        self.stocked(a, n)
        elif k in ("unit", "cube") and c.get("aid"):
            return self.at_desk(c)
        self.gone(c, "store")

    def at_desk(self, c):
        """Sent for, and here: it is set down on the shop's counter in front of whoever sent for it, and is theirs."""
        aid, who = c["aid"], c.get("for")
        T = self.m.plants.trade
        at = T.spot(self, "tube")
        self.take_out(c, "asked for at the counter")
        n = self.m.person(aid) or (self.m.bring(aid, at=list(at)) if self.near else None)
        if n is not None:
            self.m.put(n, [at[0], at[1] + 0.02, at[2]], how="placed", upright=True)
            if who:
                T.theirs(self, n, who, "bought off the shelf")
            return
        d = self.m.mgr.load_record(aid)                                      # (nobody is near: it stands there until somebody is)
        if d:
            d["pos"], d["android"]["own"] = list(at), who or "shop:" + self.key
            sm = self.m.mgr.index.get(aid)
            if sm is not None:
                sm["pos"], sm["pos_valid"] = list(at), True
            self.m.mgr._write(d)

    def take_out(self, c, why=None):
        """Somebody out of the plant altogether (the caller says where they are now).  Their number stays in the book."""
        w = self.who(c)
        self.gone(c, "out")
        if w:
            for x in ("pl",):
                w.ad.pop(x, None)
            w.ad["wired"] = False
            if why:
                w.hist(why)
            if w.n is None:
                self.m.mgr._write(w.d)
        return w

    def for_sale(self, c):
        """Off the bench, on its own feet, and into the shop."""
        w = self.who(c)
        w.ad["own"] = "shop:" + self.key
        aid = c["aid"]
        self.take_out(c, "for sale, second-hand")
        self.count_["made"] = self.count_.get("made", 0) + 1
        pods = self.pods()
        q = self.lay.st["resurrector"]
        at = self.pl.p(q["x"], 0.05, q["z"] - 3.4)
        d = w.d
        if pods:
            a = pods[0]
            from .. import machines as MC
            d["pod"] = [a["p"][0] + 0.5, a["p"][1] + 0.08, a["p"][2] + 0.5, round(MC.yaw_of(int(a.get("f", 2)) & 3), 3)]
        d["job"] = None
        if w.n is not None:
            self.m.stand(w.n, at)
        else:
            sm = self.m.mgr.index.get(aid)
            d["pos"] = list(d.get("pod") or at)[:3]
            if sm is not None:
                sm["pos"], sm["pos_valid"], sm["thing"] = list(d["pos"]), True, False
            self.m.mgr._write(d)

    def second_hand(self):
        """The next one for the front window: a body and four limbs off the shelves of the shop, sent through to the bench, and a head from
        the vault to go with them - when there is somewhere for it to stand, and enough in the bins to make it of."""
        if "resurrector" not in self.st or "p1" not in self.e:
            return
        s = self.st["resurrector"]
        if s["runs"] or s["hold"] or self.e["vr"] or not s["on"] or any(q[1] == "vr" for q in self.st["vault"].get("ask") or ()) or not self.pods():
            return
        bench = s.setdefault("bench", [])
        have = {q["s"] for q in bench} | {self.c[k]["part"]["s"] for k in self.e["p1"] if self.c[k]["k"] == "part"}
        want = [q for q in ("torso", "l_arm", "r_arm", "l_leg", "r_leg") if q not in have]
        for slot in want:
            if not self.room_on("p1") and self.e["p1"]:
                break
            q = self.from_stock(slot)
            if q is None:
                return
            c = self.make("part", part=q, nm=P.name(q), by="shop")
            c["grade"] = C.of_part(q)
            c["at"] = ["s", "resurrector", "out"]
            s["out"].append([c["id"], "p1"])
        if want:
            self.again = 25.0
            return
        sh = [(k, v[0]) for k, v in self.st["vault"].get("shelf", {}).items() if v[0] in self.c and not self.c[v[0]].get("keep") and not self.c[v[0]].get("blind")]
        if sh:
            cid = self.rng.choice(sh)[1]
            self.st["vault"].setdefault("ask", []).append([cid, "vr"])

    def from_stock(self, slot):
        """A part for the bench: out of what there was no bin for, or a bin; or one that was never anybody's."""
        good = [it for it in self.spare if it["ap"]["s"] == slot and it["ap"]["q"] >= 2]
        if good:
            it = max(good, key=lambda q: q["ap"]["q"])
            self.spare.remove(it)
            q = it["ap"]
        else:
            r = [x for x in (self.m.works.yard(self.key) if self.near else ()) if x["slot"] == slot and x["q"] >= 2]
            if r:
                x, y, z, i = (int(v) for v in self.rng.choice(r)["ref"].split(":"))
                t = self.world.get_tile(x, y, z)
                it, t["inv"][i] = t["inv"][i], None
                self.world.update_tile(x, y, z, t)
                self.m.bin_seen((x, y, z), t)
                q = it["ap"]
            else:
                q = MK.loose_part(self.rng, slot, wealth=0.5, year=self.m.year())
                q["q"] = max(2, q["q"])
        if slot == "torso":
            for k in list(q.get("on") or {}):                               # (its limbs go in a bin of their own)
                self.spare.append(P.item(q["on"].pop(k)))
            if not P.has_legs(q):
                q = self.whole_body(0)
        return q

    def pods(self):
        """The shop's own places to stand that nobody is standing in."""
        e = self.entry
        free = [(a, (a["p"][0] + 0.5, a["p"][1], a["p"][2] + 0.5)) for a in (e.get("anchors", ()) if e else ()) if a.get("mk") == "android_pod"]
        if not free:
            return []
        x0, x1 = min(q[0] for _, q in free) - 1.0, max(q[0] for _, q in free) + 1.0
        z0, z1 = min(q[2] for _, q in free) - 1.0, max(q[2] for _, q in free) + 1.0
        # (thousands of them in the world, a handful anywhere near this shop)
        took = [p for sm in map(self.m.mgr.index.get, self.m.ids) if sm and (p := sm.get("pos")) and x0 <= p[0] <= x1 and z0 <= p[2] <= z1]
        return [a for a, q in free if not any(math.dist(p, q) < 1.0 for p in took)]

    # ------------------------------------------------------------------ the stack stands on something
    def block(self, bay, on):
        x, h, z = self.lay.bays["stacker"][bay]
        c = self.pl.cell(int(x), h, int(z))
        w = self.world
        if w.get(*c) is None:
            return
        cur = w.get(*c)
        if on and (cur == 0 or B.REPLACEABLE[cur]):
            w.set(c[0], c[1], c[2], B.PLANT_CUBE, 0, CAUSE)
        elif not on and cur == B.PLANT_CUBE:
            w.set(c[0], c[1], c[2], 0, 0, CAUSE)

    # ------------------------------------------------------------------ what one says who is on the way
    def murmur(self, c):
        return ("p_over" if c["at"][1] in ("x", "x0") else "p_line") if c.get("hung") else "p_belt" if c.get("strap") else None

    # ------------------------------------------------------------------ in
    def scale_at(self, frm=None):
        """Which weighbridge."""
        return "scale"

    def way_in(self, form):
        """By which belt they come who come from the back room."""
        return "in" if form == "whole" else "in2"

    def hand_in(self, aid=None, part=None, by=None, at=None, frm=None):
        """Over the counter.  aid: somebody; part: something.  frm: where they are standing (the machine reaches out for them).  at: a belt; "back": the one that
        whoever has their shape comes in by from the back room."""
        s = self.st[self.scale_at(frm)]
        if aid:
            w = C.Who(self.m, aid)
            if not w:
                return None
            c = self.make("unit", aid=aid, nm=w.first, by=by)
            w.ad["pl"] = [self.key, c["id"]]
            w.ad["own"] = "shop:" + self.key
            w.ad["wired"] = True
            for k in ("carried", "dark", "box", "c_t", "post", "beat", "round"):
                w.ad.pop(k, None)
            w.d["job"], w.d["party"] = None, False
            w.d.pop("pod", None)
            if frm is not None and self.big(c):
                c["from"] = [round(v, 2) for v in frm]
            if w.n is not None:
                self.m.settle(w.n)
            w.save()
        else:
            c = self.make("part", part=part, nm=P.name(part), by=by)
            c["grade"] = C.of_part(part)
        if at == "back":
            at = self.way_in("whole" if self.big(c) else "head")
        if at:
            self.put_on(c, at)
        else:
            s["hold"].append([c["id"], "in"])
            c["at"] = ["s", s["id"], "in"]
            self.tell("at", c["id"], c["at"])
        self.count_["in"] += 1
        self.tell("ch", C.show(c, self.m))
        return c

    def units(self):
        return [c for c in self.c.values() if c["k"] == "unit"]

    def arrivals(self):
        """More of them, out of the back room: as many as keep the hooks from hanging empty."""
        busy = sum(1 for c in self.units() if c["at"][0] == "e" or c["at"][0] == "s")
        if busy > 9 or len(self.c) > 120:
            return
        self.newcomer("whole" if self.rng.random() < 0.72 else "head", at="in" if self.rng.random() < 0.72 else None)

    def overflow(self):
        """There are more of them than there are benches, and the yard at the back is full: out of a hole in the wall under the roof, along the
        hooks up there, and down the Drop.  Some have nobody on them."""
        if "x0" not in self.e or len(self.e["x0"]) + len(self.e["x"]) > 3 or len(self.c) > 120 or not self.room_on("x0") or not self.st["drop"]["on"]:
            return None
        c = self.overflow_of(self.rng.random() < 0.55)
        self.put_on(c, "x0")
        return c

    def through(self):
        """What somebody has laid across the hatch goes down it as well: its leaves have a ram behind each."""
        s = self.m.s
        for q in self.lay.hatch:
            c = self.pl.cell(*q)
            if s.world.get(*c):
                s.break_block(*c, cause=("works", self.key))

    def overflow_of(self, somebody):
        if somebody:
            c = self.newcomer("whole")
            self._lift(c)
            self.strip(c, 99)
            c["grade"] = C.grade(self.who(c))[0]
        else:
            c = self.make("part", part=self.whole_body(self.rng.choice((4, 4, 4, 3, 2))), nm="a body")
            c["grade"] = C.of_part(c["part"])
        c["hung"] = 1
        return c

    def town(self):
        """(the maker of a town's androids, the town's record): populate.Town, once for all of them."""
        t = self.__dict__.get("_town")
        if t is None:
            from .. import populate as PO
            e = self.entry
            r = self.m.works.town_of(e) if e else {}
            t = self._town = (PO.Town(self.m, r) if r.get("id") else None, r)
        return t

    def newcomer(self, form="whole", cls=None, at=None, wear=1.15):
        """Somebody whose owner has a new one."""
        from .. import populate as PO
        T, t = self.town()
        rng = self.rng
        cls = cls or PO._wpick(rng, HEADS)
        role = rng.choice(("shop", "laborer", "maid", "clerk", "stage", "porter", "kitchen"))
        if T is not None:
            # (they come from all over, and nobody gives up one that has been looked after)
            was, T.rng = (T.wealth, T.factory, T.rng), rng
            T.wealth, T.factory = rng.choice((0.1, 0.2, 0.35, 0.55, 0.8)), False
            d = T.unit(cls, role, None, wear=wear * rng.uniform(0.7, 1.7))
            T.wealth, T.factory, T.rng = was
        else:
            d = MK.unit(rng, self.m.mgr.new_id(), t, self.m.s.hist, cls, None, role=role, own=None, year=self.m.year())
        if form == "head":
            MK.strip(rng, d, "head")
        d["backstory"] = MK.story(rng, d, t, self.m.s.hist, "scrap" if form == "head" else role)
        d["android"]["hist"].append([round(self.now(), 1), rng.choice(("brought in by whoever owned %s, who had bought a new one", "left at the counter with a note pinned on", "sold by weight, on a wet day", "handed over in part exchange")).replace("%s", "it")])
        d["android"]["pl"] = [self.key, "k0"]
        self.m.register(d, list(self.pl.p(10, 0.5, 12)))
        return self.hand_in(aid=d["id"], by="town", at=at if at in self.e else self.way_in(form))

    # ------------------------------------------------------------------ as it is when the world is new
    filling = False             # it is being stocked (manager.py found): until it is, nothing moves in it

    def stock_up(self):
        for _ in self.stocking():
            pass

    def stocking(self):
        """Not one day has it ever been empty.  (One of them at a time - yield: here the rest may wait for the next step of the game.)"""
        rng, now = self.rng, self.now()
        v = self.st["vault"].setdefault("shelf", {}) if "vault" in self.st else None
        if v is not None:
            for i in rng.sample(range(S.SHELVES), rng.randint(11, 16)):
                c = self.newcomer("head")
                self._lift(c)
                c["strap"], c["bay"], c["at"] = 1, i, ["b", "vault", i]
                v[str(i)] = [c["id"], round(now + DAY * rng.uniform(0.2, 5.0), 1)]
                w = self.who(c)
                if w and rng.random() < 0.28:
                    w.ad["off"] = True
                    w.save()
                yield
        for eid, f in (("r1", 0.8), ("r2", 0.6), ("r3", 0.7), ("r5", 0.5), ("ru", 0.7)):
            if rng.random() < 0.9 and eid in self.e:
                c = self.newcomer("whole")
                self._lift(c)
                c["hung"] = 1
                if eid in ("r3", "r5", "ru"):
                    self.strip(c, 99)
                    c["grade"] = C.grade(self.who(c))[0]
                self.put_on(c, eid, self.lay.ed[eid]["len"] * f)
                yield
        for eid in ("x", "x0"):                                                        # (under the roof, on the way to the Drop: bodies, and somebody now and then)
            s = self.lay.ed[eid]["len"] - rng.uniform(4.0, 7.0) if eid in self.e else 0.0
            while s > 2.0:
                c = self.overflow_of(rng.random() < 0.5)
                self.put_on(c, eid, s)
                s -= rng.uniform(4.6, 9.0)
                yield
        for eid in ("b1", "b2", "g", "tr", "h"):
            if eid not in self.e:
                continue
            s = self.lay.ed[eid]["len"] - 1.0
            while s > 1.0:
                if rng.random() < 0.6:
                    if eid in ("b1", "h") and rng.random() < 0.5:
                        c = self.newcomer("head")
                        self._lift(c)
                        c["strap"] = rng.choice((1, 1, 1, 2, 3))
                    else:
                        q = MK.loose_part(rng, wealth=0.5, year=self.m.year())
                        c = self.make("part", part=q, nm=P.name(q))
                        c["grade"] = C.of_part(q)
                    if eid != "h" or c["k"] == "unit":
                        self.put_on(c, eid, s)
                    else:
                        self.gone(c)
                    yield
                s -= rng.uniform(2.0, 4.5)
        if "stacker" in self.st:
            s = self.st["stacker"]
            for i in range(rng.randint(9, 14)):
                r = rng.random()
                if r < 0.42:
                    c = self.newcomer("whole" if r < 0.2 else "head")
                    self._lift(c)
                    self.strip(c, 99)
                    self.cube(c)
                else:
                    c = self.make("part", part=self.whole_body(rng.randint(0, 4)), nm="a body")
                    self.cube(c)
                n = S.Stacker.free(self, s)
                s["bays"][str(n)] = c["id"]
                c["bay"], c["at"], c["day"] = n, ["b", "stacker", n], round(now + DAY * rng.uniform(0.3, 3.0), 1)
                yield
        self.stock = {"scrap_metal": rng.randint(30, 90), "wire": rng.randint(12, 40), "gear": rng.randint(8, 24), "servo_core": rng.randint(3, 9), "power_cell": rng.randint(3, 8), "coolant": rng.randint(3, 9), "iron_ingot": rng.randint(6, 18),
                      "steel_ingot": rng.randint(4, 14), "lens": rng.randint(2, 8), "persona_lattice": rng.randint(0, 2)}
        self.st["crucible"]["bath"] = rng.uniform(40.0, 90.0) if "crucible" in self.st else 0
        self.said = []

    def whole_body(self, limbs=4):
        """A body with nobody on it."""
        rng = self.rng
        cls = rng.choice(("basic", "basic", "fembot", "fembot", "labor", "nandroid"))
        i = rng.randrange(K.N_MODELS)
        from .. import genome as AG
        g = AG.pattern(AG.cast(rng, cls, i))
        t = P.make(cls, i, "torso", rng.randint(2, 4), g, None, self.m.year() - rng.randint(1, 20))
        for q in rng.sample(("l_arm", "r_arm", "l_leg", "r_leg"), limbs):
            t["on"][q] = P.make(cls, i, q, rng.randint(1, 4), g, None, t["y"])
        return t

    # ------------------------------------------------------------------ out of it again
    def pos_of(self, c):
        """Where it is, in the world: (x, y, z), and which way it faces."""
        at = c["at"]
        if at[0] == "e":
            (x, h, z), d = self.lay.at(at[1], at[2])
            rail = self.lay.ed[at[1]]["k"] == "rail"
            if rail:
                h -= LY.NECK
            X = self.pl.p(x, h, z)
            f = LY.turn((d[0], d[2]), self.pl.rot)
            return X, math.atan2(-f[0], -f[1]) if abs(f[0]) + abs(f[1]) > 1e-6 else 0.0
        if at[0] == "b":
            if at[1] == "stacker":
                x, h, z = self.lay.bays["stacker"][int(at[2])]
                return self.pl.p(x, h, z), 0.0
            q = self.lay.st["vault"]
            i = int(at[2])
            a = i % 4
            side = (("x", -2.6), ("x", 2.6), ("z", -2.6), ("z", 2.6))[a]
            x, z = (q["x"] + side[1], q["z"]) if side[0] == "x" else (q["x"], q["z"] + side[1])
            return self.pl.p(x, 1.2 + (i // 4) * 1.55, z), 0.0
        if at[0] == "s" and at[1] in self.lay.st:
            q = self.lay.st[at[1]]
            if c.get("from") and q["k"] == "scale":
                r = next((r for r in self.st[at[1]]["runs"] if r["c"] == c["id"]), None)
                if r is None or r["t"] < 1.0:
                    return tuple(c["from"]), 0.0
            up = {"rigger": 1.6, "scale": 0.3, "arbiter": 5.0, "unmaker": 1.4, "vault": 2.0, "crucible": 6.5, "shredder": 3.2, "jaw": 1.1, "compactor": 1.0, "stacker": 2.0, "drop": 2.2, "chandelier": 0.8, "assize": 2.6, "rosette": 1.3, "wheel": 1.2,
                  "facelift": 1.2, "magpie": 1.0, "calender": 1.1, "spreader": 1.2, "quorum": 1.0}.get(q["k"], 2.0 if c.get("hung") else 0.95)
            if q["k"] == "chandelier" and any(c["id"] in [r["c"]] + (self.st[at[1]].get("with") or []) for r in self.st[at[1]]["runs"]):
                r = self.st[at[1]]["runs"][0]
                up -= 12.6 * max(0.0, min(1.0, (r["t"] - 2.2) / 11.4))
            return self.pl.p(q["x"], q["h"] + up, q["z"]), 0.0
        return self.pl.p(self.lay.w / 2.0, 1.0, 14.5), 0.0

    def where(self, c):
        """In words."""
        at = c["at"]
        if at[0] == "e":
            ed = self.lay.ed[at[1]]
            a, b = ed.get("a"), ed.get("b") or (self.lay.ed[ed["join"]].get("b") if ed.get("join") else None)
            nm = lambda q: "the shop" if q == "store" else S.KIND[self.lay.st[q]["k"]]["label"] if q in self.lay.st else "the floor"          # noqa: E731
            if at[1] in ("x", "x0"):
                return "on a hook under the roof, on the way to the Drop"
            return "%s from %s to %s" % ("on a hook" if ed["k"] == "rail" else "in the tube" if ed["k"] == "tube" else "on the belt", nm(a), nm(b))
        if at[0] == "b":
            return "on shelf %d of the Vault" % (int(at[2]) + 1) if at[1] == "vault" else "in the Stack, %s" % ("at the bottom" if self.lay.bays["stacker"][int(at[2])][1] == 0 else "%d up" % (self.lay.bays["stacker"][int(at[2])][1] + 1))
        if at[0] == "s" and at[1] in self.lay.st:
            return "in %s" % S.KIND[self.lay.st[at[1]]["k"]]["label"].replace("The ", "the ", 1)
        return "somewhere on the floor"

    def ahead(self, c):
        """What is coming next for it, as far as anybody can say."""
        at = c["at"]
        if at[0] == "e":
            ed = self.lay.ed[at[1]]
            b = ed.get("b") or (self.lay.ed[ed["join"]].get("b") if ed.get("join") else None)
            return self.lay.st[b]["k"] if b in self.lay.st else b
        return None

    def free(self, c, to=None, vel=None, by=None):
        """Off the hook, off the belt, out of the machine: on the floor beside it, themselves again."""
        P0, yaw = self.pos_of(c)
        w = self.take_out(c, "got out of the works alive")
        self.count_["freed"] += 1
        if not w:
            return None
        n = self.m.person(w.id) or self.m.bring(w.id, at=list(P0))
        if n is None:
            return None
        pos = list(to or P0)
        if n.ad.get("cube"):
            self.m.put(n, pos, vel, by=by, how="placed")
        elif n.form() == "whole":
            self.m.stand(n, pos)
        else:
            self.m.put(n, pos, vel, by=by, how="dropped")
        return n

    def spill(self, c, why):
        """There is nothing under it any more."""
        if c.get("aid"):
            return self.free(c)
        x, y, z = self.pos_of(c)[0]
        ent = self.m.s.entities
        things = []
        if c["k"] == "part":
            things = [P.item(c["part"])] if c["part"]["s"] != "head" else []
        elif c["k"] == "ingot":
            things = [I.make(c["item"], 1)]
        elif c["k"] in ("goods", "rags"):
            things = c.get("items") or []
        else:
            things = [I.make(k, n) for k, n in (c.get("yield") or C.tally(*(c.get("parts") or ()))).items()]
        self.gone(c, "fell")
        for it in things[:8]:
            ent.drop(it, (x, y + 0.3, z), (self.rng.uniform(-1, 1), 1.0, self.rng.uniform(-1, 1)), owner=None)

    # ------------------------------------------------------------------ switches
    def power(self, on, by=None):
        if on == self.run:
            return
        self.run = on
        self.book("power", "started again, by %s" % (self.m.mgr.name_of(by) if by else "itself") if on else "everything stopped, by %s" % (self.m.mgr.name_of(by) if by else "nobody"))
        self.off_by, self.off_t = (None, 0.0) if on else (by, self.now())
        self.tell("pw", 1 if on else 0)
        self.m.mgr.hear_noise(list(self.middle()), 0.9, "work", by)

    def switch(self, sid, on, by=None):
        s = self.st.get(sid)
        if s is None or s["on"] == on:
            return
        s["on"] = on
        self.book("power", "%s %s" % (S.KIND[s["k"]]["label"], "started" if on else "stopped"))
        if on:
            s.pop("off_by", None)
        else:
            s["off_by"], s["off_t"] = by, round(self.now(), 1)
        self.tell("st", sid, self.view_st(s))

    # ------------------------------------------------------------------ books
    def view_st(self, s):
        out = {"on": 1 if s["on"] else 0, "n": s["n"]}
        for k in ("broken", "shows", "full", "off_by"):
            if s.get(k):
                out[k] = s[k]
        if s["k"] in ("crucible", "well"):
            out["bath"] = round(s.get("bath", 30.0))
        k = s.get("pace", 1.0) * self.force(s)
        if abs(k - 1.0) > 0.01:
            out["pace"] = round(k, 2)
        if s.get("hand"):
            out["hand"] = 1
        if s["k"] == "compactor" and s.get("with"):
            out["with"] = s["with"]
        if s["k"] == "resurrector":                                                    # (what hangs behind the bench, waiting to be somebody's)
            out["bench"] = [P.look(q) for q in (s.get("bench") or ())[:12]]
        return out

    def full(self):
        """All of it, for a browser that has just come by."""
        return {"t": "plant", "a": "full", "key": self.key, "name": self.name, "lay": self.pl.to_client(), "run": 1 if self.run else 0, "toks": [[C.show(c, self.m), c["at"]] for c in self.c.values()],
                "st": {k: self.view_st(s) for k, s in self.st.items()}, "runs": [[k, self.view_run(r)] for k, s in self.st.items() for r in s["runs"]], "cut": self.cut, "sp": self.sp}

    def to_json(self):
        return {"name": self.name, "lay": self.lay.name, "c": self.c, "n": self.n, "e": self.e, "st": self.st, "run": self.run, "off": [self.off_by, self.off_t], "policy": self.policy, "stock": self.stock, "lost": self.lost, "spare": self.spare,
                "tick": self.tick, "tags": self.tags, "cut": self.cut, "holes": self.holes, "count": self.count_, "wait": round(self.wait, 1), "over": round(self.over, 1), "hatched": self.hatched, "sp": self.sp}

    def load(self, d):
        self.c, self.n = d.get("c") or {}, int(d.get("n") or 0)
        for k in self.e:
            self.e[k] = [q for q in (d.get("e") or {}).get(k, ()) if q in self.c]
        for k in self.st:
            self.st[k].update((d.get("st") or {}).get(k) or {})
        self.run = bool(d.get("run", True))
        self.off_by, self.off_t = (d.get("off") or [None, 0.0])
        self.policy.update(d.get("policy") or {})
        self.stock, self.lost, self.spare = d.get("stock") or {}, d.get("lost") or [], d.get("spare") or []
        self.tick, self.tags, self.cut, self.holes = d.get("tick") or {}, int(d.get("tags") or 0), d.get("cut") or {}, d.get("holes") or []
        self.count_.update(d.get("count") or {})
        self.wait = float(d.get("wait") or 20.0)
        self.over = float(d.get("over") or 20.0)
        self.hatched = [int(q) for q in d.get("hatched") or ()]
        self.sp = {k: float(v) for k, v in (d.get("sp") or {}).items() if k in self.e}
        if self.policy.get("good") == "hang":
            self.policy["good"] = "unmake"
        # (whoever was going round under the roof when that was how it was done: the same hooks go to the Drop now)
        stray = [c for c in self.c.values() if c["at"][0] == "e" and c["at"][1] not in self.e]
        for eid in ("x", "x0"):
            s = min([self.c[k]["at"][2] for k in self.e[eid]] + [self.lay.ed[eid]["len"] - 1.1]) - 1.9 if eid in self.e else 0.0
            while stray and s > 1.0:
                c = stray.pop(0)
                self.e[eid].append(c["id"])
                c["at"] = ["e", eid, round(s, 3)]
                s -= 1.9
        for c in stray:
            if "arbiter" in self.st and "x0" in self.e and c["k"] in ("unit", "part"):
                self.out(c, self.st["arbiter"], "x0")

    def _in(self, cid, sid):
        """Is it (still) in that machine?  (Some are out of it before it has done.)"""
        at = (self.c.get(cid) or {}).get("at") or ["s", sid]
        return at[0] in ("s", "b") and at[1] == sid and at[-1] != "out"

    def sound(self):
        """Is every piece of cargo in exactly one place, and that one where it says it is?  [what is wrong]  (tests, and once after a load)"""
        bad, seen = [], {}
        for eid, q in self.e.items():
            last = 1e9
            for cid in q:
                c = self.c.get(cid)
                if c is None:
                    bad.append("%s: nobody called %s" % (eid, cid))
                    continue
                if c["at"][:2] != ["e", eid]:
                    bad.append("%s is on %s and says %s" % (cid, eid, c["at"]))
                if c["at"][2] > last + 1e-6:
                    bad.append("%s out of order on %s" % (cid, eid))
                last = c["at"][2]
                seen[cid] = seen.get(cid, 0) + 1
        for sid, s in self.st.items():
            for cid in [h[0] for h in s["hold"]] + [r["c"] for r in s["runs"] if r["c"] and self._in(r["c"], sid)] + [o[0] for o in s["out"]] + [v[0] for v in (s.get("shelf") or {}).values() if not any(r["c"] == v[0] for r in s["runs"])] + \
                    [v for v in (s.get("bays") or {}).values() if not any(r["c"] == v for r in s["runs"])]:
                seen[cid] = seen.get(cid, 0) + 1
        for cid, k in seen.items():
            if k != 1:
                bad.append("%s is in %d places" % (cid, k))
        inside = {q for s in self.st.values() for q in list((s.get("held") or {}).values()) + [s.get(k) for k in ("trunk", "body", "got", "face", "vox", "cord", "shell")] + list(s.get("lets") or ()) + list(s.get("with") or ()) + list(s.get("load") or ()) if isinstance(q, str)}
        for cid in self.c:
            if self.c[cid]["at"][0] == "h":                                   # (in the hands of one of those who work here: staff.py)
                n = self.m.mgr.active.get(self.c[cid]["at"][1])
                if n is not None and n.held == "android_part":
                    continue
            if cid not in seen and cid not in inside:
                bad.append("%s is nowhere: %s %s" % (cid, self.c[cid]["k"], self.c[cid]["at"]))
        return bad


assert clamp and is_android
__all__ = ["Plant", "POLICY"]
