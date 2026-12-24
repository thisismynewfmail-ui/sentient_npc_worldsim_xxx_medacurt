"""Work for hire, and bargains: one person asks another to do something for money, and it is done; one sells another what is
theirs, and it is the other's from then on.

A job: {id, by, to, kind, pay, hours, what, n, target, text, pos, via, town, status, t0, due}.  by and to are people, or the player.
  kinds    guard (keep them safe), company (walk with them), watch (stand guard somewhere), fetch (bring something: out of their own
           pack, or bought - what it costs is on top), gather (cut wood, dig stone), word (go and tell somebody something)
  via      person (asked to their face), board (a notice pinned up: the notice boards, sim/kituse.py v_notices), phone (where there
           are telephones: v_phone)
  status   open (on the board, for anybody) -> agreed -> done | failed; or off (called off)
Whoever is asked weighs it (weigh): what it pays against what they would want for it - their trade, how well off they are, how much
they like whoever asks, the danger in it - and says yes, no, or names a price.  What is agreed is kept: Hand is the action, and the
brain comes back to it (candidates) until it is done.  Pay changes hands when it is; whoever does not pay is remembered for it.

A bargain: {id, by, to, item | android, price}: something of the seller's for the buyer's money.  An android is sold as one sells a
house: it is not moved, it changes owners (androids/manager.py set_owner), and it knows.

None of this needs a language model; with one, people do it of their own accord as well (ai/agent.py).
"""
import json
import math
import os
import random

from ..ai import actions as A
from ..ai import nav
from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from ..items import clothing as C
from ..persist import writer

HOUR = 50.0                                         # seconds of the clock
KINDS = {
    "guard": {"label": "Keep me safe", "says": "keep %s safe for %s", "rate": 7.0, "hours": 4.0, "danger": 0.7, "age": 18},
    "company": {"label": "Come along with me", "says": "keep %s company for %s", "rate": 3.0, "hours": 3.0, "danger": 0.1, "age": 14},
    "watch": {"label": "Stand watch here", "says": "stand watch for %s for %s", "rate": 5.0, "hours": 4.0, "danger": 0.35, "age": 16},
    "fetch": {"label": "Fetch me something", "says": "bring %s %s", "rate": 0.0, "hours": 10.0, "danger": 0.05, "age": 8},
    "gather": {"label": "Cut wood or dig stone", "says": "bring %s %s", "rate": 0.0, "hours": 12.0, "danger": 0.1, "age": 14},
    "word": {"label": "Take a message", "says": "carry a word for %s to %s", "rate": 0.0, "hours": 10.0, "danger": 0.05, "age": 8},
}
YES = ["All right. You've got yourself a deal.", "I'll do it.", "Fair enough. Consider it done.", "You're on."]
NO = {"like": ["Not for you. Not for any money."], "young": ["I'm not old enough for that."], "busy": ["I've given my word elsewhere already.", "I've no time for it."], "ill": ["Look at me. I'm in no state for it."],
      "pay": ["For that? No.", "You'll have to find somebody hungrier."], "held": ["I'm hardly in a position to."], "danger": ["I'd like to live to spend it."]}
ASK = ["Make it %d and I'm yours.", "%d. Not a coin less.", "I'd want %d for that."]
DONE = ["That's done, then.", "There you are. As agreed.", "Job's finished. I'll take what I'm owed."]
UNPAID = ["We had an agreement!", "You said %d. Where is it?", "So that's what your word is worth."]


class Heed(A.Stay):
    """Somebody called after them: they stop, and wait for whoever it is."""
    name = "heed"
    label = "waiting for somebody who called"
    group = "social"
    interruptible = True
    pinned = False

    def start(self, npc, ctx):
        self.label = self.kw.get("label") or self.label
        return super().start(npc, ctx)


class Going(A.Action):
    """On the way to somebody or somewhere that may move, and what one does about it."""
    re, sub = 0.0, None

    def _near(self, npc, ctx, dt, pos, near=2.2, run=False):
        """On the way to a place that may move: True there, None not to be reached."""
        d = math.dist(npc.pos, pos)
        if d <= near + 0.6:
            self.mover = self.search = None
            npc.vel[0] = npc.vel[2] = 0.0
            return True
        if d < getattr(self, "_best", 1e9) - 1.5 or math.dist(getattr(self, "_goal", pos), pos) > 4.0:
            self._best, self.fails = d, 0                      # (getting nearer, or it has moved: it is worth going on)
            self._goal = tuple(pos)
        self.re -= dt
        idle = self.mover is None and self.search is None
        if self.re <= 0.0 and (idle or math.dist(getattr(self, "_aim", pos), pos) > max(1.6, d * 0.12)):
            self.re, self._aim = 1.2 if d < 8.0 else 2.5, tuple(pos)
            cell = nav.nearest_standable(ctx.world, int(math.floor(pos[0])), int(math.floor(pos[1] + 0.05)), int(math.floor(pos[2])), 2) or (int(math.floor(pos[0])), int(math.floor(pos[1])), int(math.floor(pos[2])))
            if not self.go(npc, ctx, cell, near=near, run=run, max_nodes=int(min(9000, 2500 + d * 90))):
                self.fails = getattr(self, "fails", 0) + 1
                return None if self.fails > 5 else False
        r = self.move(npc, ctx, dt)
        if r == "stuck":
            self.fails = getattr(self, "fails", 0) + 1
            self.mover = self.search = None
            return None if self.fails > 5 else False
        npc.anim = ("run" if run else "walk") if self.mover is not None else "idle"
        return False

    def _hail(self, npc, ctx, oid, pos):
        """Whoever they are after is walking off: they call out, and mostly the other one stops and waits."""
        o = ctx.active.get(oid)
        if o is None or self.t < getattr(self, "hailed", 0.0) or math.dist(npc.pos, pos) > 15.0 or math.hypot(o.vel[0], o.vel[2]) < 0.25:
            return
        self.hailed = self.t + 6.0
        ctx.say(npc, random.choice(("Wait up, %s!", "%s! A moment!", "Hey, %s! Hold on!")) % o.d["first"])
        br = ctx.brains.get(o.id)
        cur = br.current if br is not None else None
        if br is not None and (cur is None or cur.interruptible and cur.group in ("idle", "leisure", "social", "curiosity", "work", "travel", "home")) and not o.sleeping and o.mind.rel_of(npc.id)["like"] > -0.5:
            br.switch(Heed(secs=8.0, face=npc.id), ctx)


class Hand(Going):
    """Doing what they have been hired for."""
    name = "hired"
    label = "doing a job for somebody"
    group = "work"
    keeps = True

    def start(self, npc, ctx):
        self.H = ctx.s.hire
        self.job = self.H.jobs.get(self.kw.get("job"))
        if self.job is None or self.job["status"] != "agreed":
            return False
        self.label = self.H.describe(self.job, short=True)
        self.phase, self.re, self.sub = "go", 0.0, None
        return True

    def step(self, npc, ctx, dt):
        j, now = self.job, ctx.now()
        self.t += dt
        if j["status"] != "agreed":
            return "done"
        if now > j["due"] + (0.0 if j["kind"] in ("guard", "company", "watch") else HOUR * 4):
            self.H.settle(j, j["kind"] in ("guard", "company", "watch"), now)
            return "done"
        return getattr(self, "_" + j["kind"])(npc, ctx, dt, j, now)

    # -------------------------------------------------------- with somebody
    def _company(self, npc, ctx, dt, j, now):
        tp = ctx.entity_pos(j["by"])
        if tp is None:
            return "run"
        npc.look = ("ent", j["by"])
        d = math.dist(tp, npc.pos)
        if d > 60.0:
            ctx.teleport_near(npc, tp)
        there = self._near(npc, ctx, dt, tp, 2.4, run=d > 9.0)
        if there:
            npc.anim = "idle"
        elif there is None:
            self.fails = 0
            if d > 22.0:
                ctx.teleport_near(npc, tp)
        return "run"

    def _guard(self, npc, ctx, dt, j, now):
        # (whoever goes for the one they are paid to look after has them to deal with)
        if self.t > getattr(self, "looked", 0.0):
            self.looked = self.t + 0.6
            foe = self.H.after(j["by"], npc)
            if foe is not None and npc.mind.emotions.get("fear", 0.0) < npc.stats.get("courage", 0.5) + 0.35:
                br = ctx.brains.get(npc.id)
                ctx.say(npc, random.choice(("Get away from them!", "You'll have to get past me!", "Behind me!")))
                if br is not None and br.switch(A.Fight(target=foe), ctx):
                    return "run"
        return self._company(npc, ctx, dt, j, now)

    def _watch(self, npc, ctx, dt, j, now):
        there = self._near(npc, ctx, dt, j["pos"], 1.0)
        if there is None:
            self.H.settle(j, False, now)
            return "fail"
        if there:
            npc.anim = "stand_guard"
            npc.look = ("yaw", npc.yaw + math.sin(self.t * 0.3) * 0.9)
        return "run"

    # -------------------------------------------------------- errands
    def _bring(self, npc, ctx, dt, j, now):
        tp = ctx.entity_pos(j["by"]) or self.H.where(j["by"])
        if tp is None:
            return "run"
        self._hail(npc, ctx, j["by"], tp)
        there = self._near(npc, ctx, dt, tp, 2.0, run=math.dist(tp, npc.pos) > 14.0)
        if there is None:
            self.H.settle(j, False, now)
            return "fail"
        if there:
            npc.look, npc.anim = ("ent", j["by"]), "reach"
            self.H.hand_over(npc, j)
            self.H.settle(j, True, now)
            return "done"
        return "run"

    def _fetch(self, npc, ctx, dt, j, now):
        if self.phase == "bring" or self.H.has(npc.inv, j["what"], j["n"]):
            self.phase = "bring"
            return self._bring(npc, ctx, dt, j, now)
        if self.phase == "go":
            self.shop = self.H.shop_with(npc, j["what"])
            if self.shop is None:
                self.H.settle(j, False, now, "There's none of it to be had anywhere.")
                return "fail"
            self.phase = "shop"
        there = self._near(npc, ctx, dt, self.shop[1], 1.8)
        if there is None:
            self.H.settle(j, False, now)
            return "fail"
        if there:
            npc.anim = "reach"
            if not self.H.buy_for(npc, self.shop[0], j):
                self.H.settle(j, False, now, "They'd sold the last of it.")
                return "fail"
            self.phase = "bring"
        return "run"

    def _gather(self, npc, ctx, dt, j, now):
        have = self.H.count(npc.inv, j["what"])
        if self.phase == "bring" or have >= j["n"]:
            self.phase = "bring"
            return self._bring(npc, ctx, dt, j, now)
        if self.sub is None:
            self.sub = A.Gather(kind="wood" if j["what"] == "wood" else "stone", count=max(1, j["n"] - have))
            if not self.sub.start(npc, ctx):
                self.H.settle(j, have > 0, now, None if have else "There's nothing round here to cut.")
                return "fail"
        r = self.sub.step(npc, ctx, dt)
        if r != "run":
            self.sub.stop(npc, ctx)
            self.sub, self.tries = None, getattr(self, "tries", 0) + 1
            if self.tries > 6:
                self.phase = "bring"
        return "run"

    def _word(self, npc, ctx, dt, j, now):
        if self.phase == "go":
            tp = ctx.entity_pos(j["target"]) or self.H.where(j["target"])
            if tp is None:
                self.H.settle(j, False, now, "I couldn't find them.")
                return "fail"
            self._hail(npc, ctx, j["target"], tp)
            there = self._near(npc, ctx, dt, tp, 2.0, run=math.dist(tp, npc.pos) > 14.0)
            if there is None:
                self.H.settle(j, False, now, "I couldn't get to them.")
                return "fail"
            if there:
                o = ctx.active.get(j["target"])
                if o is None and j["target"] != ctx.s.player.id:
                    self.H.settle(j, False, now, "%s wasn't there." % ctx.name_of(j["target"]))
                    return "fail"
                who = ctx.name_of(j["by"])
                npc.look, npc.anim = ("ent", j["target"]), "talk"
                ctx.say(npc, "%s asked me to tell you: %s" % (who, j["text"]))
                if o is not None:
                    o.look = ("ent", npc.id)
                    o.mind.remember(now, "word", "%s sent word by %s: \"%s\"" % (who, npc.d["first"], j["text"][:140]), j["by"], [round(v) for v in o.pos], 0.1, 0.55, tags=["word"], about=npc.id)
                    self.H.heard_word(o, j, now)
                self.phase, self.wait = "back", self.t + 2.4
            return "run"
        if self.t < getattr(self, "wait", 0.0):
            return "run"
        tp = ctx.entity_pos(j["by"]) or self.H.where(j["by"])
        if tp is not None:
            self._hail(npc, ctx, j["by"], tp)
        there = self._near(npc, ctx, dt, tp, 2.0) if tp is not None else True
        if there or there is None:
            ctx.say(npc, "I told %s. Word for word." % ctx.name_of(j["target"]).split(" ")[0])
            self.H.settle(j, True, now)
            return "done"
        return "run"

    def stop(self, npc, ctx):
        if self.sub is not None:
            self.sub.stop(npc, ctx)
        super().stop(npc, ctx)


class Hire:
    def __init__(self, session):
        self.s = session
        self.path = os.path.join(session.dir, "hire.json")
        self.jobs, self.deals, self.next_id = {}, {}, 1
        self.on_sale, self.texts, self.asked = {}, [], {}      # what is for sale on the boards; what else is pinned up there; what the player has been asked and not answered
        self.t_look, self.t_post, self.rng = 0.0, 0.0, random.Random()

    @property
    def mgr(self):
        return self.s.npcs

    def save(self):
        writer.write_json(self.path, {"jobs": list(self.jobs.values()), "next": self.next_id, "sales": list(self.on_sale.values()), "texts": self.texts})

    def restore(self):
        writer.flush()
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                d = json.load(f)
            self.jobs = {j["id"]: j for j in d.get("jobs") or []}
            self.next_id = int(d.get("next", 1))
            self.on_sale = {q["id"]: q for q in d.get("sales") or []}
            self.texts = list(d.get("texts") or [])
        except (OSError, ValueError, TypeError, KeyError):
            pass

    # ------------------------------------------------------------------ who, what, where
    def person(self, pid):
        return None if pid == self.s.player.id else self.mgr.active.get(pid)

    def wallet(self, pid):
        if pid == self.s.player.id:
            return self.s.player.wallet
        n = self.person(pid)
        return n.wallet if n is not None else float((self.mgr.index.get(pid) or {}).get("wallet", 60.0))

    def money(self, frm, to, amount):
        """Coins from one purse to another: as much of it as there is -> what was paid."""
        amount = round(max(0.0, min(amount, self.wallet(frm))), 2)
        for pid, v in ((frm, -amount), (to, amount)):
            if pid == self.s.player.id:
                self.s.player.wallet = round(self.s.player.wallet + v, 2)
            else:
                n = self.person(pid)
                if n is not None:
                    n.wallet = n.wallet + v
        return amount

    def where(self, pid):
        """Where somebody may be found who is not about: their home, or where they were last."""
        r = self.mgr.index.get(pid) or {}
        p = r.get("pos")
        return p if p and math.dist(p, self.s.player.pos) < 220.0 else None

    @staticmethod
    def _is(inst, what):
        if not inst:
            return False
        k = inst["k"]
        d = I.get(k)
        if what in ("wood", "stone"):
            return ("log" in k or "wood" in k or "plank" in k) if what == "wood" else ("stone" in k or "granite" in k or "cobble" in k)
        return k == what or k == "b:" + what or (d is not None and (what in d.get("tags", ()) or d.get("name", "").lower() == what.lower())) or I.name_of(inst).lower() == str(what).lower()

    def count(self, inv, what):
        return sum(int(q.get("n", 1)) for q in inv.slots if self._is(q, what))

    def has(self, inv, what, n=1):
        return self.count(inv, what) >= n

    def take(self, inv, what, n):
        out = []
        for i, q in enumerate(inv.slots):
            if n > 0 and self._is(q, what):
                got = inv.take_slot(i, min(n, int(q.get("n", 1))))
                if got:
                    out.append(got)
                    n -= int(got.get("n", 1))
        return out

    def shop_with(self, n, what):
        """A shop in their town that has it: (key, where one stands to buy)."""
        best = None
        for e in self.s.townreg.buildings.get(n.town, []):
            st = self.s.economy.store(e["key"]) if e.get("store") and e.get("status") == "built" else None
            if not st or not any(self._is(q, what) for q in st["inv"]):
                continue
            at = e.get("outside") or e.get("door")
            for a in e.get("anchors", []):
                if a.get("kind") in ("counter", "stall", "station") and a.get("stand"):
                    at = a["stand"]
                    break
            if at:
                d = math.dist(at, n.pos)
                if best is None or d < best[0]:
                    best = (d, e["key"], [at[0] + 0.5, at[1], at[2] + 0.5])
        return (best[1], best[2]) if best else None

    def buy_for(self, npc, key, j):
        """Bought with the employer's money, for them."""
        st = self.s.economy.store(key)
        need = j["n"] - self.count(npc.inv, j["what"])
        for i in range(len(st["inv"]) - 1, -1, -1):
            q = st["inv"][i]
            if need <= 0 or not self._is(q, j["what"]):
                continue
            k = min(need, int(q.get("n", 1)))
            cost = self.s.economy.price(st["tid"], q) * k
            paid = self.money(j["by"], npc.id, cost)
            if paid < cost * 0.98 and npc.wallet < cost:
                break
            part = dict(q, n=k)
            if npc.inv.add(part) is not None:
                break
            npc.wallet = npc.wallet - cost
            st["cash"] += cost
            q["n"] = int(q.get("n", 1)) - k
            if q["n"] <= 0:
                st["inv"].pop(i)
            need -= k
            j["cost"] = round(j.get("cost", 0.0) + cost, 2)
        return need <= 0

    def hand_over(self, npc, j):
        got = self.take(npc.inv, j["what"], j["n"])
        if j["by"] == self.s.player.id:
            p = self.s.player
            for q in got:
                left = p.inv.add(q)
                if left:
                    self.s.entities.drop(left, (p.pos[0], p.pos[1] + 0.5, p.pos[2]), owner=p.id)
            self.s.push_inventory()
        else:
            o = self.person(j["by"])
            for q in got:
                if o is not None:
                    o.inv.add(q)
        return bool(got)

    def after(self, pid, npc):
        """Whoever is going for them right now."""
        for o in self.mgr.active.values():
            if o is npc or not o.alive or math.dist(o.pos, npc.pos) > 18.0:
                continue
            cur = self.mgr.brains[o.id].current if o.id in self.mgr.brains else None
            if cur is not None and cur.group == "combat" and getattr(cur, "target", None) == pid and self.mgr.truce.get(o.id, 0.0) <= self.mgr.now():
                return o.id
        for c in self.s.creatures.near(npc.pos, 14):
            if c.hostile and getattr(c, "target", None) == pid:
                return c.id
        return None

    def heard_word(self, o, j, now):
        t = j["text"].lower()
        if j["by"] == self.s.player.id:
            o.mind.adjust(j["by"], familiarity=0.03, like=0.03 if any(k in t for k in ("love", "thank", "sorry", "miss", "friend")) else 0.0)
        if any(k in t for k in ("come to", "meet me", "come here", "need you", "come at once")) and o.mind.rel_of(j["by"])["like"] > 0.05:
            tp = self.mgr.entity_pos(j["by"])
            br = self.mgr.brains.get(o.id)
            if tp is not None and br is not None:
                br.switch(A.GoTo(pos=tuple(int(math.floor(v)) for v in tp), label="going to %s, who sent for them" % self.mgr.name_of(j["by"])), self.mgr)

    # ------------------------------------------------------------------ what it is worth to them
    def fair(self, j, who=None):
        """What it goes for, as such things go."""
        K = KINDS[j["kind"]]
        if j["kind"] == "fetch":
            return 5.0 + 1.5 * j["n"] ** 0.5
        if j["kind"] == "gather":
            return 3.0 + 1.6 * j["n"]
        if j["kind"] == "word":
            a, b = self.where(j["by"]) or self.s.player.pos, self.where(j["target"])
            return 5.0 + (math.dist(a, b) / 40.0 if b else 6.0)
        return K["rate"] * max(1.0, j["hours"])

    def weigh(self, n, j):
        """-> (answer 'yes' | 'no' | 'ask', the price they would want, why not)."""
        K, r, t = KINDS[j["kind"]], n.mind.rel_of(j["by"]), n.tags
        if n.d.get("ahold") or n.d.get("display") or n.d.get("breeder") or n.d.get("android") or n.d.get("species"):
            return "no", 0.0, "held"
        if n.age < K["age"]:
            return "no", 0.0, "young"
        if n.body.health() < 0.45 or n.body.mobility() < 0.5:
            return "no", 0.0, "ill"
        if r["like"] < -0.3 or r["fear"] > 0.6:
            return "no", 0.0, "like"
        if any(q["to"] == n.id and q["status"] == "agreed" and q["id"] != j["id"] for q in self.jobs.values()):
            return "no", 0.0, "busy"
        tier = (0.75, 0.9, 1.1, 1.8, 3.4)[min(4, n.wealth_tier())]
        brave = n.stats.get("courage", 0.5)
        k = tier * (1.0 + 0.45 * t.get("greedy", 0) + 0.35 * t.get("lazy", 0) - 0.3 * t.get("kind", 0) - 0.45 * max(0.0, r["like"]) - 0.2 * t.get("adventurous", 0) + 1.6 * K["danger"] * max(0.0, 0.75 - brave))
        if K["danger"] > 0.5 and brave < 0.28 and j["pay"] < self.fair(j) * 6:
            return "no", 0.0, "danger"
        ask = max(1.0, round(self.fair(j) * max(0.35, k)))
        if j["pay"] >= ask * 0.95:
            return "yes", ask, None
        return ("ask", ask, None) if j["pay"] >= ask * 0.3 or n.wealth_tier() < 2 else ("no", ask, "pay")

    def describe(self, j, short=False, to=None):
        who = self.mgr.name_of(j["by"])
        hours = "%d hour%s" % (round(j["hours"]), "" if round(j["hours"]) == 1 else "s")
        what = "%s%s" % ("%d " % j["n"] if j.get("n", 1) > 1 else "", str(j.get("what") or "").replace("_", " "))
        tail = {"fetch": what, "gather": what, "word": self.mgr.name_of(j["target"]) if j.get("target") else ""}.get(j["kind"], hours)
        s = KINDS[j["kind"]]["says"] % (who, tail)
        return s if short else "%s, for %d coins" % (s, round(j["pay"]))

    # ------------------------------------------------------------------ asking
    def make(self, by, kind, pay, hours=None, what=None, n=1, target=None, text=None, pos=None, via="person", town=None):
        if kind not in KINDS:
            return None
        what = str(what or "").strip().lower()[:40] or None
        if kind == "gather":
            what = "stone" if what and "ston" in what else "wood"
        if kind == "fetch" and not what or kind == "word" and not target:
            return None
        self.next_id += 1
        j = {"id": "j%d" % self.next_id, "by": by, "to": None, "kind": kind, "pay": round(clamp(float(pay or 0.0), 0.0, 1e6), 1), "hours": clamp(float(hours or KINDS[kind]["hours"]), 0.5, 48.0), "what": what, "n": int(clamp(int(n or 1), 1, 64)),
             "target": target, "text": str(text or "")[:240], "pos": [round(v, 2) for v in (pos or self.mgr.entity_pos(by) or self.s.player.pos)], "via": via, "town": town, "status": "asked", "t0": self.mgr.now(), "due": 0.0}
        self.jobs[j["id"]] = j
        if len(self.jobs) > 160:
            for q in sorted((q for q in self.jobs.values() if q["status"] in ("done", "failed", "off", "asked")), key=lambda q: q["t0"])[:40]:
                self.jobs.pop(q["id"], None)
        return j

    def ask(self, n, j):
        """Put it to somebody.  -> {answer, ask, say}"""
        ans, want, why = self.weigh(n, j)
        if ans == "yes":
            self.agree(j, n.id)
            return {"answer": "yes", "ask": want, "say": self.rng.choice(YES), "job": j["id"]}
        if ans == "ask":
            j["ask"], j["askto"] = want, n.id
            return {"answer": "ask", "ask": want, "say": self.rng.choice(ASK) % want, "job": j["id"]}
        j["status"] = "off"
        return {"answer": "no", "ask": want, "say": self.rng.choice(NO.get(why, NO["pay"])), "job": j["id"]}

    def agree(self, j, to):
        """Shaken on: from now on it is their job."""
        now = self.mgr.now()
        j["to"], j["status"], j["t0"], j["due"] = to, "agreed", now, now + j["hours"] * HOUR
        n = self.person(to)
        if n is not None:
            n.mind.remember(now, "job", "I agreed to %s" % self.describe(j), j["by"], [round(v) for v in n.pos], 0.2, 0.6, tags=["job"])
            n.mind.adjust(j["by"], familiarity=0.05, trust=0.02)
            br = self.mgr.brains.get(n.id)
            if br is not None:
                self.mgr.engaged[n.id] = min(self.mgr.engaged.get(n.id, 0.0), now + 1.5)
                br.switch(Hand(job=j["id"]), self.mgr)
        o = self.person(j["by"])
        if o is not None:
            o.mind.remember(now, "job", "%s agreed to %s" % (self.mgr.name_of(to), self.describe(j)), to, None, 0.2, 0.5, tags=["job"])
        if self.s.player.id in (j["by"], to):
            self.s.notify("system", "%s will %s." % (self.mgr.name_of(to).split(" ")[0] if to != self.s.player.id else "You", self.describe(j)))
        return j

    def settle(self, j, ok, now, say=None):
        """It is over: done, and paid - or not."""
        if j["status"] != "agreed":
            return
        j["status"] = "done" if ok else "failed"
        n, me = self.person(j["to"]), self.s.player.id
        if ok:
            paid = self.money(j["by"], j["to"], j["pay"])
            j["paid"] = paid
            if n is not None:
                if paid >= j["pay"] * 0.98:
                    self.mgr.say(n, say or self.rng.choice(DONE))
                    n.mind.feel("contentment", 0.3, j["by"], "paid for honest work", None, now)
                    n.mind.adjust(j["by"], like=0.05, trust=0.08)
                    n.mind.needs["purpose"] = min(1.0, n.mind.needs.get("purpose", 0.5) + 0.25)
                else:
                    self.mgr.say(n, self.rng.choice(UNPAID) % round(j["pay"]) if self.rng.random() < 0.0 else "You said %d. There's %d here." % (round(j["pay"]), round(paid)))
                    n.mind.feel("anger", 0.5, j["by"], "not paid what was agreed", None, now)
                    n.mind.adjust(j["by"], like=-0.3, trust=-0.4)
                    n.mind.remember(now, "cheated", "%s didn't pay me what we had agreed" % self.mgr.name_of(j["by"]), j["by"], None, -0.6, 0.75, tags=["job"])
                    if j["by"] == me:
                        self.s.player.add_rep([n.town, n.d.get("civ")], -3.0, "cheat", 0.15)
            if j["to"] == me:
                self.s.notify("system", "Paid: %d coins." % round(paid))
                o = self.person(j["by"])
                if o is not None:
                    o.mind.adjust(me, like=0.06, trust=0.1)
                    self.s.player.add_rep([o.town, o.d.get("civ")], 1.0, "helper", 0.05)
            elif j["by"] == me:
                self.s.notify("system", "%s has done what you hired them for: %d coins." % (self.mgr.name_of(j["to"]), round(paid)))
        else:
            if n is not None:
                self.mgr.say(n, say or "I couldn't do it. Keep your money.")
            if me in (j["by"], j["to"]):
                self.s.notify("system", "Nothing came of it: %s." % self.describe(j, short=True))
        if self.s.player.id in (j["by"], j["to"]):
            self.s.push_hud() if hasattr(self.s, "push_hud") else None

    def call_off(self, j, who):
        if j["status"] in ("open", "asked"):
            j["status"] = "off"
        elif j["status"] == "agreed":
            j["status"] = "off"
            n = self.person(j["to"])
            if n is not None:
                n.mind.adjust(j["by"], trust=-0.05)
                br = self.mgr.brains.get(n.id)
                if br is not None and br.current is not None and br.current.name == "hired":
                    br.finish(self.mgr, interrupted=True)

    # ------------------------------------------------------------------ the board
    def post(self, by, town, **kw):
        j = self.make(by, via="board", town=town, **kw)
        if j is not None:
            j["status"] = "open"
        return j

    def on_board(self, town):
        return sorted((j for j in self.jobs.values() if j["status"] == "open" and j["town"] == town), key=lambda j: -j["t0"])

    def of(self, pid):
        return [j for j in self.jobs.values() if j["status"] == "agreed" and pid in (j["by"], j["to"])]

    def row(self, j):
        return {"id": j["id"], "by": self.mgr.name_of(j["by"]), "mine": j["by"] == self.s.player.id, "kind": j["kind"], "text": self.describe(j), "pay": j["pay"], "status": j["status"], "to": self.mgr.name_of(j["to"]) if j["to"] else None}

    # ------------------------------------------------------------------ time
    def step(self, dt):
        now, mgr = self.mgr.now(), self.mgr
        if now >= self.t_look:
            self.t_look = now + 6.0
            for j in [j for j in self.jobs.values() if j["status"] == "open"]:
                if now - j["t0"] > HOUR * 48:
                    j["status"] = "off"
                elif now - j["t0"] > 8.0 and self.rng.random() < 0.3:
                    self._taker(j, now)
            for j in [j for j in self.jobs.values() if j["status"] == "agreed" and j["to"] != self.s.player.id]:
                if j["to"] not in mgr.active and now > j["due"]:
                    self.settle(j, True, now)                      # (done out of sight, as such things are)
            for j in [j for j in self.jobs.values() if j["status"] == "agreed" and j["to"] == self.s.player.id and now > j["due"] + HOUR * 24]:
                self.settle(j, False, now)                         # (promised, and never done)
                o = self.person(j["by"])
                if o is not None:
                    o.mind.adjust(j["to"], trust=-0.1, like=-0.05)
        if now >= self.t_post:
            self.t_post = now + HOUR * self.rng.uniform(1.5, 4.0)
            try:
                self._notice(now)
            except Exception:
                errors.report("a notice on the board")

    def _taker(self, j, now):
        """Somebody with nothing better to do reads it, and would do it for that."""
        me = self.s.player.id
        pool = [n for n in self.mgr.active.values() if n.alive and n.id != j["by"] and n.town == j["town"] and not n.sleeping and not n.combat and n.id in self.mgr.brains
                and (self.mgr.brains[n.id].current is None or self.mgr.brains[n.id].current.group in ("idle", "leisure", "social", "curiosity"))]
        self.rng.shuffle(pool)
        for n in pool[:5]:
            if self.weigh(n, j)[0] == "yes":
                if j["by"] == me:
                    if math.dist(n.pos, self.s.player.pos) < 14.0:
                        self.mgr.say(n, "I saw your notice. %s" % self.rng.choice(YES))
                self.agree(j, n.id)
                return n
        return None

    def _notice(self, now):
        """One of the townspeople wants something done, and has the money for it."""
        t = self.s.townreg.town_at(self.s.player.pos[0], self.s.player.pos[2])
        if t is None or len(self.on_board(t["id"])) >= 5:
            return
        pool = [n for n in self.mgr.active.values() if n.alive and n.town == t["id"] and n.age >= 20 and n.wallet > 60 and not n.d.get("android") and not n.d.get("species") and not n.d.get("party") and not any(q["by"] == n.id and q["status"] in ("open", "agreed") for q in self.jobs.values())]
        if not pool:
            return
        n = self.rng.choice(pool)
        others = [r for r in (n.mind.rel or {}) if r != self.s.player.id and r in self.mgr.index and self.mgr.index[r].get("alive")]
        kind = self.rng.choices(["fetch", "gather", "word", "watch", "company"], [3, 2.2, 1.4 if others else 0, 0.8 + n.tags.get("anxious", 0), 0.5 + n.tags.get("lonely", 0)])[0]
        kw = {"what": self.rng.choice(["bread", "cheese", "apple", "bandage", "rope", "candle"]) if kind == "fetch" else self.rng.choice(["wood", "stone"]) if kind == "gather" else None, "n": self.rng.randint(1, 3) if kind == "fetch" else self.rng.choice([4, 6, 8]) if kind == "gather" else 1}
        if kind == "word":
            kw.update(target=self.rng.choice(others), text=self.rng.choice(["Come by when you can. I'd like to talk.", "I haven't forgotten what I owe you.", "Thank you for the other day. I meant to say so.", "I'm sorry for what I said. Come and see me."]))
        j = self.post(n.id, t["id"], kind=kind, pay=0, **kw)
        if j is not None:
            j["pay"] = round(self.fair(j) * self.rng.uniform(1.0, 1.7))

    def candidates(self, br, n, add):
        """(ai/brain.py: what they have given their word on)"""
        for j in self.jobs.values():
            if j["to"] == n.id and j["status"] == "agreed":
                add(1.3 + 0.3 * n.tags.get("lawful", 0), Hand, "I gave my word", job=j["id"])
                return

    # ================================================================== bargains
    def androids_of(self, pid):
        AD = getattr(self.s, "androids", None)
        return [n for n in self.mgr.active.values() if n.d.get("android") and n.alive and n.ad.get("own") == pid] if AD is not None else []

    @staticmethod
    def android_worth(a):
        from ..androids import maker as MK
        try:
            return float(MK.value(a.d))
        except Exception:
            return 400.0

    def worth(self, thing):
        if thing.get("android"):
            a = self.mgr.active.get(thing["android"])
            return self.android_worth(a) if a is not None else 0.0
        q = thing["item"]
        return float(C.value_of(q) if q["k"].startswith("cloth:") else I.value_of(q)) * int(q.get("n", 1))

    def name(self, thing):
        if thing.get("android"):
            a = self.mgr.active.get(thing["android"])
            return "%s, an android" % a.name if a is not None else "an android"
        q = thing["item"]
        nm = (q.get("name") or q["k"].split(":")[-1].replace("_", " ")) if q["k"].startswith("cloth:") else I.name_of(q).lower()
        return "%d %s" % (q["n"], nm) if int(q.get("n", 1)) > 1 else nm

    def find_thing(self, seller, words):
        """Something of the seller's by what it is called: {'item': inst, 'slot': i} or {'android': id}."""
        w = str(words or "").lower().strip()
        for a in self.androids_of(seller):
            if w and (w in a.name.lower() or a.d["first"].lower() in w or w in ("android", "my android", "your android", "the android", "robot")):
                return {"android": a.id}
        inv = self.s.player.inv if seller == self.s.player.id else getattr(self.person(seller), "inv", None)
        if inv is None or not w:
            return None
        for i, q in enumerate(inv.slots):
            if q and not q.get("fav") and (self._is(q, w) or w in (q.get("name") or I.name_of(q)).lower() or q["k"].split(":")[-1].replace("_", " ") in w):
                return {"item": dict(q), "slot": i}
        return None

    def propose(self, seller, buyer, thing, price):
        """Something of the seller's for the buyer's money, to be answered."""
        self.next_id += 1
        d = {"id": "d%d" % self.next_id, "by": seller, "to": buyer, "thing": thing, "price": round(max(0.0, float(price)), 1), "t": self.mgr.now(), "name": self.name(thing)}
        self.deals[d["id"]] = d
        for k in [k for k, q in self.deals.items() if self.mgr.now() - q["t"] > 600.0]:
            self.deals.pop(k, None)
        return d

    def would_buy(self, n, thing, price, who=None):
        """What somebody makes of being offered it: (yes, what they would give)."""
        w, t = self.worth(thing), n.tags
        like = max(0.0, n.mind.rel_of(who or self.s.player.id)["like"])
        fancy = 0.55 + 0.35 * t.get("materialistic", 0) + 0.3 * t.get("curious", 0) * (1.0 if thing.get("android") else 0.3) + 0.15 * like - 0.2 * t.get("frugal", 0) - (0.35 if thing.get("android") and t.get("traditional", 0) > 0.5 else 0.0)
        food = not thing.get("android") and (I.get(thing["item"]["k"]) or {}).get("food")
        if food:
            fancy += 0.5 * n.body.hunger
        give = min(round(w * clamp(fancy, 0.2, 1.25)), n.wallet * (0.8 if thing.get("android") else 0.4))
        return price <= give and price <= n.wallet, max(0, round(give))

    def would_sell(self, n, thing, price, who=None):
        """... and of being asked to part with something of theirs: (yes, what they want for it)."""
        w, t = self.worth(thing), n.tags
        need = 0.35 * (n.wealth_tier() == 0) + 0.15 * (n.wealth_tier() == 1)
        k = 1.05 + 0.5 * t.get("greedy", 0) - need - 0.2 * max(0.0, n.mind.rel_of(who or self.s.player.id)["like"])
        if thing.get("android"):
            a = self.mgr.active.get(thing["android"])
            fond = (n.mind.rel.get(thing["android"]) or {}).get("like", 0.0)
            if a is None or fond > 0.55:
                return False, 0
            k += 0.8 * max(0.0, fond)
        ask = max(1, round(w * max(0.6, k)))
        return price >= ask * 0.97, ask

    @staticmethod
    def _slot(inv, th):
        """Where the thing is now: where it was, or wherever they have put it since."""
        it = th["item"]
        ok = lambda q: q and q["k"] == it["k"] and int(q.get("n", 1)) >= int(it.get("n", 1)) and q.get("name") == it.get("name")          # noqa: E731
        s = th.get("slot")
        if inv is None:
            return None
        return s if s is not None and s < len(inv.slots) and ok(inv.slots[s]) else next((i for i, q in enumerate(inv.slots) if ok(q)), None)

    def strike(self, d, conn=None):
        """Agreed: the money one way, the thing the other, and whose it is from now on is known to everybody it concerns.  -> None, or why not."""
        by, to, me, th, now = d["by"], d["to"], self.s.player.id, d["thing"], self.mgr.now()
        self.deals.pop(d["id"], None)
        self.on_sale.pop(d["id"], None)
        self.asked.pop(d["id"], None)
        if self.wallet(to) + 1e-6 < d["price"]:
            return "There isn't the money for it."
        seller, buyer = self.person(by), self.person(to)
        if th.get("android"):
            a = self.mgr.active.get(th["android"])
            if a is None or a.ad.get("own") != by:
                return "It isn't theirs to sell."
            self.money(to, by, d["price"])
            self.s.androids.set_owner(a, to, "bought from %s for %d" % (self.mgr.name_of(by), round(d["price"])))
            a.mind.remember(now, "sold", "%s sold me to %s for %d coins" % (self.mgr.name_of(by), self.mgr.name_of(to), round(d["price"])), to, [round(v) for v in a.pos], -0.2, 0.95, tags=["android", "owner"], about=by)
            br = self.mgr.brains.get(a.id)
            if br is not None and not getattr(a, "thing", False) and not a.body.unconscious:
                br.switch(A.Follow(target=to, until=60.0), self.mgr)
        else:
            inv = self.s.player.inv if by == me else getattr(seller, "inv", None)
            it, slot = th["item"], self._slot(inv, th)
            if slot is None:
                return "It's gone."
            got = inv.take_slot(slot, int(it.get("n", 1)))
            if got["k"].startswith("cloth:"):
                got = C.degrade_on_trade(got)
            got.pop("owner", None)
            left = self.s.player.inv.add(got) if to == me else buyer.inv.add(got) if buyer is not None else got
            if left:
                inv.add(left)
                return "There's no room for it."
            self.money(to, by, d["price"])
        for n, what, v in ((seller, "I sold %s to %s for %d" % (d["name"], self.mgr.name_of(to), round(d["price"])), to), (buyer, "I bought %s from %s for %d" % (d["name"], self.mgr.name_of(by), round(d["price"])), by)):
            if n is not None:
                n.mind.remember(now, "trade", what, v, [round(q) for q in n.pos], 0.2, 0.55, tags=["trade"])
                n.mind.adjust(v, like=0.03, trust=0.04, familiarity=0.03)
        if me in (by, to):
            self.s.push_inventory(conn) if conn is not None else self.s.push_inventory()
            self.s.notify("system", "%s: %s for %d coins." % ("Sold" if by == me else "Bought", d["name"], round(d["price"])))
        return None

    # ------------------------------------------------------------------ the browser
    def on_message(self, conn, msg):
        t, p = msg.get("t"), self.s.player
        if t == "board_post":
            town = self.s.townreg.town_at(p.pos[0], p.pos[2])
            if town is None:
                return True
            tgt = self._named(msg.get("target"), town["id"]) if msg.get("kind") == "word" else None
            j = self.post(p.id, town["id"], kind=str(msg.get("kind")), pay=self._num(msg.get("pay")), hours=self._num(msg.get("hours")) or None, what=msg.get("what"), n=int(self._num(msg.get("n")) or 1), target=tgt, text=msg.get("text"))
            self.s.notify("system", "Pinned up: %s." % self.describe(j) if j is not None else "Nobody would know what to make of that notice.")
            self.show_board(conn, town)
            return True
        if t == "board_take":
            j = self.jobs.get(msg.get("id"))
            if j is not None and j["status"] == "open":
                if j["by"] == p.id:
                    j["status"] = "off"
                elif j["kind"] in ("fetch", "gather", "word"):
                    self.agree(j, p.id)
                else:
                    self.s.notify("system", "They want somebody they know for that.")
                town = self.s.townreg.town_at(p.pos[0], p.pos[2])
                if town is not None:
                    self.show_board(conn, town)
            return True
        if t == "board_buy":
            d = self.on_sale.get(msg.get("id"))
            town = self.s.townreg.town_at(p.pos[0], p.pos[2])
            if d is not None and town is not None:
                why = "That is your own." if d["by"] == p.id else self.strike(dict(d, to=p.id), conn)
                if why:
                    self.s.notify("system", why)
                self.show_board(conn, town)
            return True
        if t == "job_answer":
            j = self.jobs.get(msg.get("id"))
            self.asked.pop(msg.get("id"), None)
            if j is not None and j["status"] == "asked" and j["by"] != p.id:
                if msg.get("yes"):
                    self.agree(j, p.id)
                else:
                    j["status"] = "off"
                M = getattr(self.s, "minds", None)
                if M is not None:
                    M.wake(j["by"], "%s %s" % (p.name, "has agreed to %s" % self.describe(j) if msg.get("yes") else "will not do it: %s" % self.describe(j, short=True)), 0.7)
                self.s.app.broadcast({"t": "deal_over", "id": j["id"]})
            return True
        if t == "phone_call":
            n = self.mgr.active.get(msg.get("id"))
            if n is not None and n.alive and not n.sleeping:
                self.s.call = n.id
                self.mgr.open_talk(conn, n, call=True)
            else:
                self.s.notify("system", "It rings, and rings.")
            return True
        if t == "deal":
            d = self.deals.get(msg.get("id"))
            if d is not None and p.id in (d["by"], d["to"]):
                if msg.get("yes"):
                    why = self.strike(d, conn)
                    if why:
                        self.s.notify("system", why)
                else:
                    self.deals.pop(d["id"], None)
                    self.asked.pop(d["id"], None)
                M, o = getattr(self.s, "minds", None), d["by"] if d["by"] != p.id else d["to"]
                if M is not None:
                    M.wake(o, "%s %s: %s for %d" % (p.name, "has agreed" if msg.get("yes") else "does not want that", d["name"], round(d["price"])), 0.65)
                self.s.app.broadcast({"t": "deal_over", "id": d["id"]})
            return True
        return False

    @staticmethod
    def _num(v):
        try:
            return float(v or 0.0)
        except (TypeError, ValueError):
            return 0.0

    def _named(self, name, town=None):
        w = str(name or "").strip().lower()
        best = None
        for i, r in self.mgr.index.items():
            nm = str(r.get("name") or "").lower()
            if r.get("alive") and w and (nm == w or nm.split(" ")[0] == w or w in nm):
                k = (nm == w) * 2 + (r.get("town") == town)
                if best is None or k > best[0]:
                    best = (k, i)
        return best[1] if best else None

    def show_board(self, conn, town, news=None):
        mine = "\n\n".join("%s\n- %s" % (q["text"], q["name"]) for q in self.texts if q["town"] == town["id"] and self.mgr.now() - q["t"] < HOUR * 24 * 8)
        news = "\n\n".join(q for q in (news, mine) if q) or None
        self.s.send(conn, {"t": "board", "town": town["name"], "news": news, "sales": [{"id": d["id"], "by": self.mgr.name_of(d["by"]), "name": d["name"], "price": d["price"], "mine": d["by"] == self.s.player.id} for d in self.sales(town["id"])], "jobs": [self.row(j) for j in self.on_board(town["id"])], "mine": [self.row(j) for j in self.of(self.s.player.id)],
                           "kinds": [[k, v["label"], v["hours"]] for k, v in KINDS.items() if k in ("fetch", "gather", "word", "watch", "guard", "company")], "wallet": self.s.player.wallet})

    # ------------------------------------------------------------------ what else is on the board, and what the player is asked
    def for_sale(self, n, thing, price):
        """A notice: this is for sale, whoever wants it."""
        d = self.propose(n.id, None, thing, price)
        self.deals.pop(d["id"], None)
        d["town"] = n.town
        self.on_sale[d["id"]] = d
        for q in sorted(self.on_sale.values(), key=lambda q: q["t"])[:-60]:
            self.on_sale.pop(q["id"], None)
        return d

    def sales(self, town):
        out = []
        for d in list(self.on_sale.values()):
            o, th = self.person(d["by"]), d["thing"]
            if o is not None and (not o.alive or th.get("android") and th["android"] in self.mgr.active and self.mgr.active[th["android"]].ad.get("own") != d["by"] or th.get("item") and self._slot(o.inv, th) is None) or self.mgr.now() - d["t"] > HOUR * 24 * 6:
                self.on_sale.pop(d["id"], None)                 # (sold, lost, or long since off the board)
            elif d["town"] == town:
                out.append(d)
        return sorted(out, key=lambda d: -d["t"])

    def pin_text(self, n, text):
        """Something somebody wrote for everybody to read."""
        self.texts = (self.texts + [{"by": n.id, "name": n.name, "town": n.town, "text": str(text)[:300], "t": round(self.mgr.now(), 1)}])[-80:]

    def put_to_player(self, kind, obj, text):
        """Somebody offers the player something, or asks something of them: in the window if it is open, else to be answered when they talk."""
        who = obj["by"] if obj["by"] != self.s.player.id else obj["to"]
        self.asked[obj["id"]] = {"id": obj["id"], "kind": kind, "who": who, "text": text, "t": self.mgr.now(), "price": round(obj["price"] if kind == "deal" else obj["pay"])}
        self.s.app.broadcast({"t": "offer", "id": obj["id"], "kind": kind, "who": who, "name": self.mgr.name_of(who), "text": text, "price": self.asked[obj["id"]]["price"]})
        if not (self.s.parley.on and self.s.parley.id == who):
            self.s.notify("system", "%s. (Talk to them to answer.)" % text)

    def standing(self, n):
        """What this one has put to the player and is waiting to hear about."""
        now = self.mgr.now()
        for k in [k for k, q in self.asked.items() if now - q["t"] > 900.0 or (q["kind"] == "deal" and k not in self.deals) or (q["kind"] == "job" and (self.jobs.get(k) or {}).get("status") != "asked")]:
            self.asked.pop(k, None)
        return [q for q in self.asked.values() if q["who"] == n.id]

    # what the dialog window offers about work and wares: for the one the window is on
    def wares(self):
        """What the player has to sell to somebody: what is in their hand, the androids that are theirs."""
        h = self.s.player.held()
        return ([{"name": self.name({"item": h}), "worth": round(self.worth({"item": h}))}] if h else []) + [{"android": q.id, "name": q.name, "worth": round(self.android_worth(q))} for q in self.androids_of(self.s.player.id)]

    def menu(self, n):
        p, out = self.s.player.id, []
        if any(j["target"] == n.id and j["to"] == p and j["kind"] == "word" and not j.get("told") for j in self.of(p)):
            out.append("tell_word")
        if any(j["by"] == n.id and j["to"] == p for j in self.of(p)):
            out.append("job_done")
        if n.age >= 8 and not n.d.get("android"):
            out.append("hire")
        if self.androids_of(n.id):
            out.append("buy_android")
        if n.age >= 16 and (self.androids_of(p) or self.s.player.held()):
            out.append("sell")
        return out

    def _asks(self, conn, n, kind, obj, words):
        """In True LLM Mode it is put to them in words, and they think about it (ai/agent.py)."""
        M = getattr(self.s, "minds", None)
        if M is None or not M.speaks_for(n):
            return False
        if kind:
            from ..ai.agent import ANSWER
            M.offers[obj["id"]] = {"id": obj["id"], "to": n.id, "by": self.s.player.id, "kind": kind, "until": self.mgr.now() + ANSWER, "text": ("%s asks you to %s" % (self.s.player.name, self.describe(obj))) if kind == "job" else "%s offers you %s for %d coins" % (self.s.player.name, obj["name"], round(obj["price"]))}
        self.mgr.player_talk(n, words, conn)
        return True

    def act(self, conn, n, a, msg):
        """A button of the window about work or wares.  -> what they say to it, or None if it was not one of these."""
        p = self.s.player
        if a == "come":
            r = n.mind.rel_of(p.id)
            br = self.mgr.brains.get(n.id)
            if r["like"] < 0.05 and n.tags.get("kind", 0) < 0.6 or n.age < 14 or br is None:
                return {"say": self.rng.choice(("Now? No. I'm busy.", "Come to me, if it's so important."))}
            br.switch(A.GoTo(pos=tuple(int(math.floor(v)) for v in p.pos), label="going to %s, who rang" % p.name), self.mgr)
            return {"say": self.rng.choice(("I'll be right there.", "Stay where you are. I'm on my way."))}
        if a == "tell_word":
            for j in self.of(p.id):
                if j["kind"] == "word" and j["target"] == n.id and j["to"] == p.id and not j.get("told"):
                    j["told"] = True
                    who = self.mgr.name_of(j["by"])
                    n.mind.remember(self.mgr.now(), "word", "%s brought me word from %s: \"%s\"" % (p.name, who, j["text"][:140]), j["by"], [round(v) for v in n.pos], 0.15, 0.55, tags=["word", "player"], about=p.id)
                    n.mind.adjust(p.id, like=0.02, trust=0.03)
                    self.heard_word(n, j, self.mgr.now())
                    return {"say": "%s said that? \"%s\" ...Tell them I heard." % (who.split(" ")[0], j["text"][:90]), "action": "nod"}
            return {"say": "What word?"}
        if a == "hire":
            k = str(msg.get("kind") or "company")
            j = self.make(p.id, k, self._num(msg.get("pay")), hours=self._num(msg.get("hours")) or None, what=msg.get("what"), n=int(self._num(msg.get("n")) or 1), target=self._named(msg.get("target"), n.town) if k == "word" else None, text=msg.get("text"), pos=list(p.pos), via="phone" if getattr(self.s, "call", None) == n.id else "person")
            if j is None:
                return {"say": "What is it you want, exactly?"}
            if self._asks(conn, n, "job", j, "Would you %s? I'd pay you %d." % (KINDS[k]["says"] % (("me",) + ((str(j.get("what") or "").replace("_", " "),) if k in ("fetch", "gather") else (self.mgr.name_of(j["target"]),) if k == "word" else ("%d hours" % round(j["hours"]),))), round(j["pay"]))):
                return {"later": True}
            return self.ask(n, j)
        if a == "hire_yes":
            j = self.jobs.get(msg.get("job"))
            if j is None or j["status"] != "asked" or j.get("askto") != n.id:
                return {"say": "What are you talking about?"}
            j["pay"] = max(j["pay"], j.get("ask", j["pay"]))
            self.agree(j, n.id)
            return {"answer": "yes", "say": self.rng.choice(YES), "job": j["id"]}
        if a == "job_done":
            for j in self.of(p.id):
                if j["by"] != n.id or j["to"] != p.id:
                    continue
                if j["kind"] in ("fetch", "gather"):
                    if not self.has(p.inv, j["what"], j["n"]):
                        return {"say": "You said %d %s. I don't see it." % (j["n"], str(j["what"]).replace("_", " "))}
                    for q in self.take(p.inv, j["what"], j["n"]):
                        n.inv.add(q)
                    self.s.push_inventory(conn)
                elif j["kind"] == "word" and not j.get("told"):
                    return {"say": "Have you told %s yet?" % self.mgr.name_of(j["target"])}
                self.settle(j, True, self.mgr.now())
                return {"say": self.rng.choice(("Just what I wanted. Here - as agreed.", "You're as good as your word. Here you are.")), "action": "nod"}
            return {"say": "You don't owe me anything."}
        if a == "buy_android":
            L = self.androids_of(n.id)
            if not L:
                return {"say": "I haven't got one to sell."}
            if self._asks(conn, n, None, None, "Would you sell me your android, %s?" % L[0].d["first"]):
                return {"later": True}
            th = {"android": L[0].id}
            ok, ask = self.would_sell(n, th, 0)
            if not ask:
                return {"say": "%s? No. Not for anything." % L[0].d["first"]}
            d = self.propose(n.id, p.id, th, ask)
            return {"say": "%s? ...%d. And you'd treat it decently." % (L[0].d["first"], ask), "deal": self.deal_row(d)}
        if a == "sell":
            own = self.androids_of(p.id)
            th = {"android": msg["android"]} if msg.get("android") in [q.id for q in own] else {"item": dict(p.held()), "slot": p.hotbar} if p.held() else None
            if th is None:
                return {"say": "Sell me what?", "wares": self.wares()}
            price = self._num(msg.get("price")) or round(self.worth(th))
            M = getattr(self.s, "minds", None)
            if M is not None and M.speaks_for(n):
                d = self.propose(p.id, n.id, th, price)
                self._asks(conn, n, "deal", d, "I'd sell you %s for %d. What do you say?" % (("my android, " + d["name"].split(",")[0]) if th.get("android") else d["name"], round(price)))
                return {"later": True}
            ok, give = self.would_buy(n, th, price)
            if ok:
                why = self.strike(self.propose(p.id, n.id, th, price), conn)
                return {"say": why or self.rng.choice(("Done. It's mine, then.", "All right. Here's your money.")), "action": "nod"}
            if give < 1:
                return {"say": "What would I want with that?"}
            d = self.propose(p.id, n.id, th, give)
            return {"say": "%d? I'd give you %d for it." % (round(price), give), "deal": self.deal_row(d)}
        return None

    def deal_row(self, d):
        return {"id": d["id"], "name": d["name"], "price": d["price"], "buy": d["to"] == self.s.player.id}
