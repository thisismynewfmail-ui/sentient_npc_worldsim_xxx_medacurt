"""The great works at work (grand.py is where everything stands, stations2.py what it does): a Plant with several of most things in it, that keeps nothing.

  Grand.arrivals     as many as keep five lines going: whole ones with somebody in them at the front, bodies out of the yard at the back, heads
  Grand.which_line   the Roundabout asks;   verdict: the Window asks - by rule (`routes`: how much of everybody goes where), or whoever has the desk
  Grand.turnout      a switch in a rail or a belt
  Grand.ware         something has been made;   shipped: it has left the house - some of it by way of the shop at the front
  Grand.force        steam: with the boilers cold the presses are slow
  Grand.call         the tannoy

Whoever came in as a stranger, and ended as one, is not kept in the books either (`_forget`).
"""
import os

from ...core import errors
from ...items import clothing as CL
from ...items import items as I
from ...persist import writer
from .. import LIMBS
from .. import parts as P
from . import cargo as C
from . import flow as F
from . import stations as S
from . import stations2 as S2

ROUTES = {"ru": 34, "care": 8, "rl": 16, "rc": 26, "x": 16}             # of a hundred who are held up to the Window: how many go where
ORDERS = {"rail": 50, "sinew": 50}                                      # of a hundred arms: how many are to hold, and how many are strung
STEAMED = {"compactor": 0.5, "jaw": 0.5, "shredder": 0.6, "calender": 0.5, "forge": 0.5, "rosette": 0.75, "magpie": 0.8, "skip": 0.6, "tailor": 0.7}      # kind: how fast it is with none
WHITE = ("nandroid", "fembot")


class Grand(F.Plant):
    grand = True

    def __init__(self, m, key, name, layout, placed):
        super().__init__(m, key, name, layout, placed)
        self.parts_most, self.bar = 90, 26.0
        self.routes, self.orders = dict(ROUTES), dict(ORDERS)
        self.judge = "rule"                         # or "hand": the Window waits for whoever has the desk
        self.rate = 1.0                             # how fast they are let in at the front
        self.wares, self.names = {}, {}             # what of what is made here is in the shop: key -> n; and whose it was
        self.steam = 1.0
        self.w_body, self.w_head = 3.0, 9.0
        self.dead = []                              # strangers who have ended: aid
        self.turn_ = 0
        self.calls = []                             # what has been said over the tannoy: [[when, by, words], ...]
        self.on_bench = None                        # whoever is being put together (stations2.py Recruit): on paper
        self.kin = {}                               # kind -> the stations of it
        for sid, s in self.st.items():
            self.kin.setdefault(s["k"], []).append(s)

    def murmur(self, c):
        """Going up, going round, going round lower."""
        e = c["at"][1]
        if not c.get("hung"):
            return "p_belt" if c.get("strap") else None
        return "p_ascend" if e in ("asc", "ascW", "ascE") else "p_helix" if e == "hx" and self.rng.random() < 0.8 else "p_low" if e == "rc" and c["at"][2] > 9.0 else "p_over" if e in ("x", "xA", "xB") else "p_line"

    # ------------------------------------------------------------------ in
    def scale_at(self, frm=None):
        L = [k for k, s in self.st.items() if s["k"] == "scale"]
        if frm is None:
            return min(L, key=lambda k: len(self.st[k]["hold"]) + len(self.st[k]["runs"]))
        x, _, z = self.pl.back(*frm)
        return min(L, key=lambda k: abs(self.lay.st[k]["x"] - x) + (3.0 if len(self.st[k]["hold"]) > 2 else 0.0))

    def way_in(self, form):
        """The belt behind a scale with the least on it."""
        k = "in" if form == "whole" else "hin"
        self.turn_ += 1
        return min(("%s%s" % (k, n) for n in "ABC"), key=lambda e: (len(self.e[e]) * 2 + len(self.st[self.lay.ed[e]["b"]]["hold"]) * 2, (ord(e[-1]) + self.turn_) % 3))

    def about(self):
        return sum(1 for c in self.c.values() if c["k"] == "unit")

    def arrivals(self):
        n = self.about()
        if n > 78 or len(self.c) > 420:
            return
        e = self.way_in("whole")
        if len(self.e[e]) < 2:
            self.newcomer("whole", at=e)

    def overflow(self):
        """(Plant's: out of the wall under the roof.  Here they come by the back door, and all day)"""

    def step(self, dt):
        if not self.run:
            return
        near = self.near
        self.near_ = near
        self.t_let = getattr(self, "t_let", 0.0) - dt
        if self.t_let <= 0.0:                                                       # (whoever is to be let down as soon as a machine has done with them)
            self.t_let = 0.5
            for c in [q for q in self.c.values() if q.get("spare") == 2 and not self.fast(q)]:
                self.m.plants.desk.let_down(self, c)
        if near:
            self.wait = min(self.wait, 9.0)
            self.w_body -= dt * self.rate
            self.w_head -= dt * self.rate
            if self.w_body <= 0:
                self.w_body = self.rng.uniform(7.0, 12.0)
                if self.room_on("y0") and sum(1 for c in self.c.values() if c["k"] == "part" and self.big(c)) < 40:
                    c = self.make("part", part=self.whole_body(self.rng.choice((4, 4, 4, 4, 3, 2))), nm="a body", hung=1)
                    c["grade"] = C.of_part(c["part"])
                    self.put_on(c, "y0")
            if self.w_head <= 0:
                self.w_head = self.rng.uniform(16.0, 30.0)
                if self.about() < 78:
                    self.newcomer("head", at=self.way_in("head"))
        super().step(dt)
        if near and self.wait > 9.5:                                              # (Plant.step has just let somebody in, and means to wait half a minute)
            self.wait = self.rng.uniform(7.0, 10.5) / max(0.2, self.rate)
        B = self.kin["boiler"]
        want = sum(1.0 if s["on"] and s.get("fuel", 60.0) > 6.0 else 0.0 for s in B) / max(1, len(B))
        want = min(1.0, want * 1.5) * (1.0 if any(s["on"] for s in self.kin["dynamo"]) else 0.7)
        k = self.steam + (want - self.steam) * min(1.0, dt * 0.08)
        if abs(k - getattr(self, "steam_", 1.0)) > 0.06:
            self.steam_ = k
            for s in self.st.values():
                if s["k"] in STEAMED:
                    self.tell("st", s["id"], self.view_st(s))
        self.steam = round(k, 3)
        if len(self.dead) > 24:
            self._forget()

    def force(self, s):
        lo = STEAMED.get(s["k"])
        return 1.0 if lo is None else lo + (1.0 - lo) * getattr(self, "steam_", 1.0)

    # ------------------------------------------------------------------ which way
    def which_line(self, s, c):
        w = self.who(c)
        cls = w.ad["cls"] if w else (c.get("part") or {}).get("c", "basic")
        if s.get("line") and self.io(s, s["line"]) in self.e:                    # (whoever has the desk has said which)
            return s["line"]
        have = [r for r in "abc" if self.io(s, r) in self.e and self.room_on(self.io(s, r))] or [r for r in "abc" if self.io(s, r) in self.e]
        load = {r: len(self.e[self.io(s, r)]) + len(self.st[self.lay.ed[self.io(s, r)]["b"]]["hold"]) for r in have}
        like = {r: (-1.4 if (r in "bc") == (cls in WHITE) else 0.0) if s["id"] == "wheelW" else 0.0 for r in have}
        return min(have, key=lambda r: load[r] + like[r] + self.rng.random() * 0.8)

    def turnout(self, c, ed):
        L = [q for q in ed["split"] if self.room_on(q)]
        if not L:
            return None
        if ed["id"] == "A":                                                       # (only arms can be shaken by the hand)
            part = c.get("part") or {}
            if not str(part.get("s", "")).endswith("arm"):
                return "A2" if "A2" in L else None
            if len(L) == 2:
                a, b = max(1, self.orders["rail"]), max(1, self.orders["sinew"])
                return "hA" if self.rng.random() * (a + b) < a else "A2"
        elif ed["id"] == "asc" and c.get("aid"):
            w = self.who(c)
            if w and w.ad["cls"] in WHITE and "ascW" in L and self.rng.random() < 0.8:
                return "ascW"
        return min(L, key=lambda q: (self._dead(q), len(self.e[q]) + self.rng.random()))

    def way_of(self, s, c, role):
        """A leg now and then goes with the arms: it has cords in it too."""
        if role == "leg" and self.rng.random() < 0.42 and self.room_on(self.io(s, "arm")):
            return "arm"
        return role

    def verdict(self, s, c):
        """(where, why)."""
        w = self.who(c)
        if c.get("spare"):
            return "free", "somebody behind the glass has said so"
        g = c.get("grade") or (C.grade(w)[0] if w else "C")
        c["grade"] = g
        if c.get("fate") in S2.SAID and self.room_on(self.io(s, c["fate"])):
            return c["fate"], "somebody behind the glass has said so"
        k = dict(self.routes)
        if g in "AB":
            k["care"] *= 3.0
            k["x"] *= 0.4
        elif g in "DE":
            k["care"] *= 0.2
            k["rc"] *= 1.4
            k["x"] *= 1.5
        ok = {}
        for r, v in k.items():
            e = self.io(s, r)
            if v > 0 and e in self.e and self.room_on(e) and not self._shut(r):
                ok[r] = v / (1.0 + 0.5 * len(self.e[e]))
        if not ok:
            ok = {r: 1.0 for r in k if self.io(s, r) in self.e and not self._shut(r)} or {"ru": 1.0}
        x = self.rng.random() * sum(ok.values())
        for r, v in ok.items():
            x -= v
            if x <= 0:
                break
        return r, {"ru": "sound enough to be taken to pieces", "care": "sound: worth doing slowly", "rl": "a good figure", "rc": "nothing in it worth the bench", "x": "one too many"}.get(r, "")

    ENDS = {"ru": ("rosette1", "rosette2"), "care": ("frame1",), "rl": ("spreader", "calender", "kiln"), "rc": ("chandelier",), "x": ("boxA", "boxB")}

    def _shut(self, role):
        L = [self.st[q] for q in self.ENDS.get(role, ()) if q in self.st]
        bad = [q for q in L if not q["on"] or q.get("broken")]
        return len(bad) == len(L) if role in ("ru", "x") else bool(bad)

    def decide(self, to, by=None):
        """From the desk: whoever is at the glass just now goes there.  True: there was somebody."""
        s = self.st["assize"]
        for r in s["runs"]:
            nx = next((q for q in r["b"][r["i"]:] if q[1] == "say"), None)
            c = self.c.get(r["c"] or "")
            if nx is None or c is None or to not in S2.SAID or to != "free" and self.io(s, to) not in self.e:
                continue
            c["to"], c["why"] = to, "somebody behind the glass has said so"
            for q in r["b"]:
                if q[1] in ("say", "place"):
                    q[2] = to
            if s.pop("asks", None) is None:
                c["told"] = 1                                                        # (before it had been asked: then it is not asked)
            if not c.get("told") or r["t"] >= nx[0] - 0.6:
                r["t"] = max(r["t"], nx[0] - 0.05)
            self.tell("cue", s["id"], self.view_run(r))
            return True
        return False

    def landing(self, at):
        """Somewhere to stand, as near to that as there is: a machine's name, or a place in the world."""
        if isinstance(at, str):
            po = next((q for q in self.lay.posts if q[0] == at), None)
            if po is not None:
                return self.pl.p(po[1] + 0.5, po[2] + 0.05, po[3] + 0.5)
            q = self.lay.st[at]
            x, h, z = q["x"], q["h"], q["z"]
        else:
            x, h, z = self.pl.back(*at)
        g = min(self.lay.reach, key=lambda c: abs(c[0] + 0.5 - x) + abs(c[2] + 0.5 - z) + (abs(c[1] - h) * 0.8 if c[1] <= h + 1.0 else 60.0))
        return self.pl.p(g[0] + 0.5, g[1] + 0.05, g[2] + 0.5)

    def fast(self, c):
        """Has a machine hold of it, that is going on with it?"""
        s = self.st.get(c["at"][1]) if c["at"][0] == "s" else None
        return bool(s and self.run and s["on"] and (c["id"] in (s.get("with") or ()) or any(r["c"] == c["id"] for r in s["runs"])))

    def snatch(self, c):
        """Out of a machine with its hands still in them.  It goes on with whoever else it has; if there is nobody else it lets go of nothing, and stops."""
        s, cid = self.st[c["at"][1]], c["id"]
        rest = [k for k in s.get("with") or () if k != cid and k in self.c]
        if "with" in s:
            s["with"] = rest
        for r in s["runs"]:
            if r["c"] == cid:
                self.tell("end", s["id"], cid)
                if rest and s["k"] == "chandelier":
                    r["c"], r["w"], s["with"] = rest[0], rest[1:], rest[1:]
                    self.tell("run", s["id"], self.view_run(r))
            elif cid in (r.get("w") or ()):
                r["w"].remove(cid)

    def free(self, c, to=None, vel=None, by=None):
        """(half of them hang over nothing: they are let down where there is a floor)"""
        return super().free(c, to or self.landing(self.pos_of(c)[0]), vel, by)

    def spared(self, c):
        """Set down on the bridge, on their own feet, and nobody has hold of them."""
        c["hung"] = 0
        self.book("free", "%s was let go, from the Window" % (c.get("nm") or "somebody"))
        n = self.free(c, to=self.pl.p(50.5, 12.1, 52.5))
        if n is not None and not n.body.unconscious:
            from .. import persona as AP
            n.ad["own"] = None
            AP.say(self.m.mgr, n, "p_spared", force=True)
            n.mind.feel("joy", 1.0, None, "somebody behind the glass shook their head, and I am standing on the floor", None, self.now())
        return n

    # ------------------------------------------------------------------ what is made of them
    def ware(self, c, s, key, of=None, who=(), says=(), pin=None):
        """Something is made: whatever it was made of is it now."""
        n = S2.WARES[key][1]
        if c is None:
            c = self.make("ware", at=["s", s["id"], "out"])
        for k in ("part", "parts", "aid", "gut", "strap", "hung", "bare", "lid", "looks", "bay", "was", "yield", "ex"):
            c.pop(k, None)
        c.update({"k": "ware", "it": key, "of": [q for q in of or () if q][:6], "nm": S2.WARES[key][2], "n": n, "kg": 6.0})
        W = [q for q in who if q]
        if W:
            c["who"] = W[:8]
        if says:
            c["says"] = [str(q)[:140] for q in says if q][:4]
        if pin is not None:
            c["pin"] = pin
        self.count_["w_" + key] = self.count_.get("w_" + key, 0) + n
        self.book("ware", "%s%s%s" % (S2.WARES[key][2], " x%d" % n if n > 1 else "", ": %s" % ", ".join(W[:8]) if W else ""))
        self.ch(c)
        self.out(c, s, "m")
        return c

    def shipped(self, c):
        """It is on the wagon.  One in so many goes round to the front."""
        k = c["k"]
        self.count_["shipped"] = self.count_.get("shipped", 0) + 1
        if c.get("aid"):
            self.end(c, "sent out on a wagon, one of a stack, to be built into something")
            c.pop("aid", None)
        elif k == "crate" and c.get("it") in S2.WARES:
            key, d = c["it"], {"of": (c.get("of") or [])[:3], "who": c.get("who"), "says": c.get("says"), "pin": c.get("pin")}
            if self.wares.get(key, 0) >= 3 * S2.WARES[key][1] and self.m.plants.trade.deliver(self, key, d):
                return                                                      # (the front has some: this one goes to a shop in the town)
            if self.wares.get(key, 0) >= 5 * S2.WARES[key][1]:              # (and nobody in the town has room for one more: it goes further, with the rest)
                self.count_["away"] = self.count_.get("away", 0) + 1
                if self.entry is not None and self.entry.get("owner") in self.m.mgr.index:
                    self.m.mgr.add_money(self.entry["owner"], 6.0)
                return
            self.wares[key] = self.wares.get(key, 0) + int(c.get("n") or 1)
            L = self.names.setdefault(key, [])
            L.append(d)
            del L[:-24]
        elif k == "ingot":
            self.stocked(c["item"], 1)
            self.count_["ingots"] += 1
        elif k == "part":
            e = self.entry
            if e is not None:
                self.m.works.stash(e, P.item(c["part"]))

    def made_item(self, key, n=None, d=None):
        """What one gets for it over the counter: the item, and whose it was (d: who that was, if it is not the next off the shelf)."""
        item, k, name = S2.WARES[key]
        L = self.names.get(key) or []
        d = d if d is not None else L.pop(0) if L else {}
        kw = {}
        if d.get("who"):
            kw["who"] = S2.names_of(d["who"])
        if d.get("says"):
            kw["says"] = d["says"] if isinstance(d["says"], str) else d["says"][0]
        if d.get("of"):
            kw["look"] = d["of"][0]
        if d.get("pin") is not None:
            kw["pin"] = d["pin"]
        if item.startswith("cloth:"):
            # (a face is the colour it was; so is a chest)
            col = {"n": "#e6c8ae", "f": "#d8a884", "b": "#a8b0b6", "l": "#8a5a4a", "t": "#5a6a72", "o": "#5e3c2a"}.get(str(kw.get("look") or "")[:1])
            it = CL.garment(item[6:], self.rng, 1, color=col if col and self.rng.random() < 0.6 else None)
            it.update(kw)
            return it
        it = I.make(item, n or k, **kw)
        if key == "relief":
            it["v"] = self.rng.randrange(12)                               # (how it was laid, and what it was glazed with: kit.py "pose")
        return it

    def patched(self):
        """Somebody for the front window, out of whatever was going past: nobody's body, four other people's limbs.  None: there is nowhere for them to stand."""
        pods = self.pods()
        if not pods:
            return None
        from .. import machines as MC
        from .. import maker as MK
        from .. import populate as PO
        t = self.m.works.town_of(self.entry) if self.entry else {}
        rng, cls = self.rng, self.rng.choice(("nandroid", "nandroid", "basic", "basic", "labor", "fembot"))
        d = PO.Town(self.m, t).unit(cls, "scrap", "shop:" + self.key, wear=0.5) if t.get("id") else MK.unit(rng, self.m.mgr.new_id(), t, self.m.s.hist, cls, None, role="scrap", own="shop:" + self.key, year=self.m.year())
        body = d["android"]["parts"]["torso"]
        for q in LIMBS:
            if P.takes(body, q) and rng.random() < 0.6:
                x = MK.loose_part(rng, q, wealth=0.5, year=self.m.year())
                x["q"] = max(2, x["q"])
                body["on"][q] = x
        a = pods[0]
        d["job"], d["android"]["role"] = None, "sale"
        d["pod"] = [a["p"][0] + 0.5, a["p"][1] + 0.08, a["p"][2] + 0.5, round(MC.yaw_of(int(a.get("f", 2)) & 3), 3)]
        d["android"].setdefault("hist", []).append([round(self.now(), 1), "put together out of five others, on the recruiting bench"])
        return d

    def fallen(self, c, s, f=0.5):
        """Dropped on the way: it is on the floor under the crane, and anybody's."""
        q = self.lay.st[s["id"]]
        at = self.pl.p(q["x"], 0.6, q["z"] - 9.0 + 12.0 * f)
        if c.get("aid"):
            return self.free(c, to=at)
        c["at"] = ["x"]
        things = [P.item(c["part"])] if c["k"] == "part" and c["part"]["s"] != "head" and c["part"]["q"] > 0 else [I.make("scrap_metal", 2)]
        self.gone(c, "fell")
        for it in things:
            self.m.s.entities.drop(it, at, (self.rng.uniform(-1, 1), 0.5, self.rng.uniform(-1, 1)), owner=None)

    # ------------------------------------------------------------------ what is heard
    def mumble(self, s, key, **kw):
        """Something in a machine says something: there is nobody whose mouth it comes out of."""
        if not self.near:
            return
        from . import talk as TK
        L = TK.MACHINE.get(key)
        if not L:
            return
        for _ in range(4):
            t = self.rng.choice(L)
            if t not in self.lately:
                break
        self.lately.append(t)
        q = self.lay.st[s["id"]]
        at = self.pl.p(q["x"], q["h"] + min(4.0, q["hi"] * 0.6), q["z"])
        try:
            t = t.format(**{"who": "somebody", "other": "somebody", **kw})
        except (KeyError, IndexError):
            pass
        self.m.s.app.broadcast({"t": "fx", "kind": "andr", "a": "mumble", "id": None, "pos": [round(v, 2) for v in at], "text": t, "secs": round(2.4 + len(t) * 0.05, 1)})

    def call(self, text, by=None):
        """Over the tannoy: the whole house hears it, whoever hangs in it too."""
        text = str(text or "").strip()[:160]
        if not text:
            return
        now = self.now()
        self.book("call", "\"%s\"" % text)
        self.calls.append([round(now, 1), self.m.mgr.name_of(by) if by else "the works", text])
        del self.calls[:-12]
        at = [round(v, 2) for v in self.pl.p(50.5, 19, 43.5)]
        self.m.s.app.broadcast({"t": "fx", "kind": "andr", "a": "tannoy", "id": None, "pos": at, "text": text, "key": self.key})
        k = 0
        for c in list(self.c.values()):
            n = self.m.person(c.get("aid") or "")
            if n is None or n.body.unconscious:
                continue
            n.mind.feel("fear", 0.35, by, "the ceiling said: %s" % text[:80], None, now)
            n.mind.remember(now, "tannoy", "a voice out of the ceiling said \"%s\"" % text[:110], by, None, -0.2, 0.5, tags=["android"])
            if k < 4 and self.rng.random() < 0.5:
                n.next_word = now + 1.6 + k * 1.7
                n._say_next = "p_tannoy"
                k += 1

    # ------------------------------------------------------------------ those nobody knew
    def end(self, c, how):
        aid, by = c.get("aid"), c.get("by")
        w = self.who(c)
        known = bool(w) and (by == self.m.s.player.id or w.ad.get("own") == self.m.s.player.id or w.n is not None and w.n.mind.rel.get(self.m.s.player.id, {}).get("familiarity", 0) >= 0.1)
        super().end(c, how)
        if aid and not known and by in ("town", None):
            self.dead.append(aid)

    def _forget(self):
        """Out of the books, one at a time, the longest gone first."""
        mgr = self.m.mgr
        aid = self.dead[0]
        sm = mgr.index.get(aid)
        if sm is None or sm.get("alive"):
            self.dead.pop(0)
            return
        path = mgr._path(aid)
        if writer.pending(path) is not None:
            return
        self.dead.pop(0)
        mgr.index.pop(aid, None)
        mgr.forget_record(aid)
        self._big.pop(aid, None)
        for k in [k for k, v in self.tick.items() if v[0] == aid]:
            self.tick.pop(k, None)
        try:
            os.remove(path)
        except OSError:
            pass

    # ------------------------------------------------------------------ as it is when the world is new
    def stocking(self):
        rng = self.rng
        L = self.lay
        self.turn_ = rng.randrange(3)

        def fill(eid, make, first, step):
            s = L.ed[eid]["len"] - first
            while s > 1.2:
                c = make()
                if c is None:
                    break
                self._lift(c)
                self.put_on(c, eid, s)
                s -= rng.uniform(*step)
                yield

        def person(done=0):
            c = self.newcomer("whole", at="inA")
            c["hung"] = 1
            if done:
                self.strip(c, 99)
                c["grade"] = C.grade(self.who(c))[0]
                w = self.who(c)
                if w and rng.random() < 0.45 and w.head and w.head["q"] > 1 and w.ad["cls"] in ("fembot", "nandroid", "basic"):
                    w.head["q"], w.head["hp"], c["bare"], w.ad["faceless"] = 1, 1.0, 1, 1
                    w.save()
            return c

        def body():
            c = self.make("part", part=self.whole_body(rng.choice((4, 4, 4, 3))), nm="a body", hung=1)
            c["grade"] = C.of_part(c["part"])
            return c

        def limb(*slots):
            from .. import maker as MK
            q = MK.loose_part(rng, rng.choice(slots), wealth=0.5, year=self.m.year())
            c = self.make("part", part=q, nm=P.name(q))
            c["grade"] = C.of_part(q)
            return c

        def head():
            c = self.newcomer("head", at="hinA")
            c["strap"] = rng.choice((1, 1, 1, 2, 3))
            return c

        try:
            yield from fill("asc", person, 3.0, (11.0, 17.0))
            for e in ("ascW", "ascE"):
                yield from fill(e, person, 6.0, (15.0, 24.0))
            for e in ("la", "lb", "lc", "ld", "le"):
                if rng.random() < 0.6:
                    yield from fill(e, person, 2.4, (30.0, 40.0))
            yield from fill("c1", lambda: person(1), 3.0, (16.0, 24.0))
            yield from fill("c5", lambda: person(1), 4.0, (16.0, 24.0))
            yield from fill("hx", lambda: person(1), 7.0, (12.0, 20.0))
            yield from fill("rc", lambda: person(1), 9.0, (13.0, 20.0))
            yield from fill("rl", lambda: person(1), 7.0, (20.0, 30.0))
            for e in ("y0", "bd", "bd2", "x"):
                yield from fill(e, body, 3.0, (8.0, 13.0))
            yield from fill("A", lambda: limb("l_arm", "r_arm"), 2.0, (3.0, 7.0))
            yield from fill("B", lambda: limb("l_leg", "r_leg"), 2.0, (3.4, 8.0))
            yield from fill("G", lambda: limb("l_arm", "r_arm", "l_leg", "r_leg"), 2.0, (6.0, 14.0))
            yield from fill("H", head, 4.0, (12.0, 22.0))
            for i in range(5):
                c = limb("l_arm", "r_leg", "l_leg", "r_arm")
                self.enter(c, "bay", "f")
                yield
        except Exception:
            errors.report("a great works, stocked", who=self.key)
        for s in self.kin["crucible"]:
            s["bath"] = rng.uniform(40.0, 95.0)
        self.st["well"]["bath"] = rng.uniform(170.0, 210.0)
        for s in self.kin["boiler"]:
            s["fuel"] = rng.uniform(50.0, 90.0)
        for s in self.kin["tank"]:
            s["lv"] = rng.uniform(45.0, 85.0)
        for s in self.kin["choir"]:
            s["pipes"] = []
        self.stock = {"scrap_metal": rng.randint(60, 160), "wire": rng.randint(30, 80), "gear": rng.randint(20, 50), "servo_core": rng.randint(6, 16), "power_cell": rng.randint(6, 16), "coolant": rng.randint(8, 20), "iron_ingot": rng.randint(16, 40),
                      "steel_ingot": rng.randint(12, 30), "lens": rng.randint(4, 12), "persona_lattice": rng.randint(0, 2)}
        self.wares = {k: rng.randint(1, 3) * v[1] for k, v in S2.WARES.items()}
        from .. import maker as MK
        call = lambda: rng.choice(MK.NAMES[rng.choice(("nandroid", "basic", "fembot", "labor"))])                                        # noqa: E731
        self.names = {k: [{"who": [call() for _ in range(8 if k == "quorum" else 7 if k == "organ" else rng.randint(1, 4) if k != "face" else 1)], "of": [rng.choice(("n1", "b2", "f0", "l1"))]}
                          for _ in range(self.wares[k] // S2.WARES[k][1])] for k in S2.WARES}
        self.said = []

    # ------------------------------------------------------------------ books
    def view_st(self, s):
        out = super().view_st(s)
        k = s["k"]
        if k == "choir" and s.get("pipes"):
            out["pipes"] = [q[1] for q in s["pipes"]]
        elif k == "quorum" and s.get("in"):
            out["in"] = [q[2] for q in s["in"]]
        elif k == "dock":
            out["load"] = s.get("load") or []
            out["away"] = s.get("away", 0)
        elif k == "assize" and s.get("asks"):
            out["asks"] = 1
        elif k == "boiler":
            out["fuel"] = round(s.get("fuel", 60.0))
        elif k == "tank":
            out["lv"] = round(s.get("lv", 70.0))
        elif k in ("row", "facering", "rosette"):
            out["ck"] = round(s.get("ck", 0.0), 2)
        return out

    def full(self):
        out = super().full()
        out.update({"grand": 1, "judge": self.judge, "rate": self.rate})
        return out

    def to_json(self):
        out = super().to_json()
        out.update({"routes": self.routes, "orders": self.orders, "judge": self.judge, "rate": self.rate, "wares": self.wares, "names": self.names, "dead": self.dead, "calls": self.calls, "steam": self.steam})
        return out

    def load(self, d):
        super().load(d)
        self.routes.update({k: float(v) for k, v in (d.get("routes") or {}).items() if k in ROUTES})
        self.orders.update({k: float(v) for k, v in (d.get("orders") or {}).items() if k in ORDERS})
        self.judge = "hand" if d.get("judge") == "hand" else "rule"
        self.rate = float(d.get("rate") or 1.0)
        self.wares, self.names = d.get("wares") or {}, d.get("names") or {}
        self.dead, self.calls = d.get("dead") or [], d.get("calls") or []
        self.steam = self.steam_ = float(d.get("steam") or 1.0)
        self.kin = {}
        for s in self.st.values():
            self.kin.setdefault(s["k"], []).append(s)


assert S.WORK
__all__ = ["Grand", "ROUTES", "ORDERS", "STEAMED"]
