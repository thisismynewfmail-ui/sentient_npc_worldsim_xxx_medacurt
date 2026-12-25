"""The two counters of a plant: where they are handed in, and where what is left of them is sold.

  Intake     whatever the player has about them or walking behind them, weighed and paid for (`give`); the claws come out of the wall for
             the ones who can walk.  Everybody handed in gets a number (stations.Scale), and with the number they can be asked after:
             `tickets` says where on the line they are now, or what became of them; `claim` pays to have them back - somebody is unhooked,
             a head comes down the tube from the vault - as long as there is somebody to have back
  Store      second-hand ones on their feet (the bench made them: stations.Resurrector), parts out of the bins (works.py keeps those), heads
             off the racks or sent down from the vault, cubes, metal by weight, and what was in people's pockets
  the town   people whose new one has come and who bring the old one (`Bring`), people who want an arm for the one at home (`PartFor`),
             and now and then one of the first kind who cannot sleep, and comes back with the number in their hand (`Regret`)

Messages: {"t": "plant_intake" | "plant_store", ...the whole window}; from the browser: intake_* and store_*.
"""
import math
import random

from ...ai import actions as A
from ...ai import nav
from ...core import errors
from ...core.rng import hash64
from ...items import clothing as CL
from ...items import items as I
from .. import HEAD, PART, LIMBS, SLOT_NAMES, Q_NAMES, is_android
from .. import bond as BD
from .. import catalog as K
from .. import maker as MK
from .. import parts as P
from .. import persona as AP
from . import cargo as C
from . import stations2 as S2
from . import talk as TK

DAY = 1200.0
METAL = {"scrap_metal": 0.55, "wire": 0.5, "gear": 0.5, "servo_core": 0.5, "power_cell": 0.45, "coolant": 0.4, "iron_ingot": 0.5, "steel_ingot": 0.5, "copper_ingot": 0.5, "lens": 0.45, "persona_lattice": 0.6}
REACH = 7.5                       # how far the claws come out of the wall


class Trade:
    def __init__(self, ps):
        self.ps = ps
        self.open = None          # ["intake" | "store", plant key, pos]
        self.t = self.t_npc = 0.0

    @property
    def m(self):
        return self.ps.m

    @property
    def s(self):
        return self.ps.m.s

    # ------------------------------------------------------------------ where things are, out here
    @staticmethod
    def spot(p, what, sid=None, near=None):
        """A place in the public halls: in front of the scale (that one, or the one nearest to somebody), at either counter, where a claimed head
        is set down."""
        if what == "scale" and p.lay.name == "grand":
            L = [q for q in p.lay.st.values() if q["k"] == "scale"]
            x = p.pl.back(*near)[0] if near is not None else None
            q = p.lay.st[sid] if sid in p.lay.st else min(L, key=lambda s: abs(s["x"] - x)) if x is not None else L[0]
            return p.pl.p(q["x"], q["h"], q["z"] - 3.4)
        if p.lay.name == "big":
            q = {"scale": (10, 0, 7.6), "desk": (16.5, 0, 8.4), "store": (47.5, 0, 9.4), "tube": (48.5, 1.0, 10.5), "door": (28.5, 0, 12.0), "watch": (18.5, 0, 6.0)}[what]
        else:
            q = {k: p.lay.spots.get(k, (p.lay.w / 2.0, 0, 3.0)) for k in ("scale", "desk", "store", "tube", "door", "watch")}[what]
        return p.pl.p(*q)

    def markup(self, p):
        return self.m.works.markup(p.key)

    # ------------------------------------------------------------------ what they would give for it
    def worth(self, q=None, n=None):
        """(credits, letter, kilos): by weight, by the letter, and a little more if it still talks."""
        if n is not None:
            head, t = n.part("head"), n.part("torso")
            kg = sum(P.mass(x) for x in (head, t) if x)
            w = C.Who(self.m, n.id)
            g = C.grade(w)[0]
            v = MK.value(n.d) * 0.34 + kg * 0.45
            return max(3, round(v * {"A": 1.25, "B": 1.05, "C": 0.9, "D": 0.7, "E": 0.55}[g] * (1.0 if not n.body.unconscious else 0.8))), g, round(kg, 1)
        g = C.of_part(q)
        kg = P.mass(q)
        return max(1, round(P.value(q) * 0.4 + kg * 0.3)), g, round(kg, 1)

    def yours(self, p):
        """Everything on the player, and everybody with them, that this place would buy."""
        pl, out = self.s.player, []
        for i, it in enumerate(pl.inv.slots):
            if not it:
                continue
            if it["k"] == PART and P.ok(it.get("ap")):
                c, g, kg = self.worth(it["ap"])
                out.append({"ref": "i:%d" % i, "kind": "part", "name": P.name(it["ap"]), "slot": it["ap"]["s"], "cls": it["ap"]["c"], "q": it["ap"]["q"], "look": P.look(it["ap"]), "grade": g, "kg": kg, "pay": c})
            elif it["k"] in METAL:
                v = I.value_of(dict(it, n=1)) * METAL[it["k"]] * it.get("n", 1)
                out.append({"ref": "i:%d" % i, "kind": "metal", "name": I.name_of(it), "k": it["k"], "n": it.get("n", 1), "pay": max(1, round(v))})
        at = self.spot(p, "scale", near=pl.pos)
        for n in self.s.npcs.active.values():
            if not is_android(n) or n.ad.get("pl") or n.ad.get("at"):
                continue
            mine = n.ad.get("carried") == pl.id
            if not mine and n.ad.get("own") != pl.id or not mine and math.dist(n.pos, pl.pos) > 12.0:
                continue
            c, g, kg = self.worth(n=n)
            r = n.mind.rel.get(pl.id) or {}
            out.append({"ref": "a:%s" % n.id, "kind": "unit", "name": n.d["first"], "cls": n.ad["cls"], "label": K.CLASS[n.ad["cls"]]["label"], "model": n.label(), "form": n.form(), "q": n.part("head")["q"], "look": P.look(n.part("head")),
                        "body": P.look(n.part("torso")) if n.part("torso") else None, "grade": g, "kg": kg, "pay": c, "alive": not n.body.unconscious, "carried": mine, "far": not mine and math.dist(n.pos, at) > REACH,
                        "years": max(0, self.m.year() - int(n.ad.get("made") or 0)), "like": round(r.get("like", 0.0), 2), "with": round(max(0.0, (self.m.now() - (n.ad.get("bond") or {}).get("t", self.m.now())) / DAY), 1),
                        "things": sum(1 for x in n.inv.slots if x) + len(n.outfit or {}), "outfit": n.outfit or {}})
        return out

    # ------------------------------------------------------------------ the windows
    def show(self, conn, p, what, first=True):
        pl = self.s.player
        self.open = [what, p.key, [round(v, 1) for v in pl.pos]]
        pl.open = {"kind": what, "pos": [round(v) for v in pl.pos]}
        self.send(conn, first)

    def send(self, conn=None, first=False):
        if not self.open:
            return
        p = self.ps.all.get(self.open[1])
        if p is None:
            return
        msg = {"t": "plant_" + self.open[0], "key": p.key, "name": p.name, "first": bool(first), "wallet": round(self.s.player.wallet, 2), "run": p.run, "town": (self.m.works.town_of(p.entry) or {}).get("name") if p.entry else None}
        msg.update(self.intake(p) if self.open[0] == "intake" else self.store(p))
        if conn is not None:
            self.s.send(conn, msg)
        else:
            self.s.app.broadcast(msg)

    def intake(self, p):
        return {"yours": self.yours(p), "tickets": self.tickets(p), "belt": [self.ps.card(p, c) for c in p.c.values() if c.get("aid") and c["at"][0] in ("e", "s") and (c["at"][1] in ("in", "in2", "scale", "rigger", "strapper", "r1", "b1") or c["at"][1][:-1] in ("in", "hin", "scale", "rigger", "strap", "hu"))][:9],
                "board": {"today": p.count_["in"], "ended": p.count_["ended"], "cubes": p.count_["cubes"], "kept": len((p.st.get("vault") or {}).get("shelf") or ())}}

    def tickets(self, p):
        """Everybody the player ever handed in here: the number, and what has become of them."""
        out, pl = [], self.s.player
        for tag, (aid, by, t) in sorted(p.tick.items(), key=lambda q: -q[1][2]):
            if by != pl.id:
                continue
            out.append(self.ticket(p, tag, aid, t))
        return out[:24]

    def ticket(self, p, tag, aid, t):
        sm = self.s.npcs.index.get(aid) or {}
        r = {"tag": int(tag), "aid": aid, "name": sm.get("first") or sm.get("name") or "?", "days": round((self.m.now() - t) / DAY, 1), "fee": None}
        c = next((x for x in p.c.values() if x.get("aid") == aid), None)
        if not sm.get("alive"):
            d = self.s.npcs.load_record(aid) or {}
            r.update({"state": "ended", "how": (d.get("body") or {}).get("cause_of_death") or "gone", "why": "Closed."})
        elif c is not None:
            w = C.Who(self.m, aid)
            r.update({"state": "cube" if c["k"] == "cube" else "vault" if c["at"][:2] == ["b", "vault"] else "line", "where": p.where(c), "next": self._next(p, c), "on": w.awake() if w else False, "look": P.look(w.head) if w and w.head else None,
                      "form": "cube" if c["k"] == "cube" else "head" if w and w.torso is None else "whole", "fee": self.fee(p, c), "asked": bool(c.get("for"))})
        else:
            d = self.s.npcs.active[aid].d if aid in self.s.npcs.active else self.s.npcs.load_record(aid) or {}
            own = (d.get("android") or {}).get("own")
            r.update({"state": "yours" if own == pl_id(self) else "shop" if own == "shop:" + p.key else "sold", "to": self.s.npcs.name_of(own) if own and not str(own).startswith(("shop:", "town:")) else None})
        return r

    def _next(self, p, c):
        from .stations import KIND
        k = p.ahead(c)
        return KIND[k]["label"] if k in KIND else None

    def fee(self, p, c):
        """What it costs to have them stop what they are doing."""
        w = C.Who(self.m, c["aid"])
        base = c.get("paid_out") or P.value(w.head) * 0.4 + (P.value(w.torso) * 0.4 if w and w.torso else 0.0)
        k = {"b": 1.05, "s": 1.4}.get(c["at"][0], 1.2)                           # (what was given for them, and something for the trouble)
        return max(12, round(base * k + 15))

    def store(self, p):
        k = self.markup(p)
        units = [dict(self.m.works.card(n.d, n.id, k * 0.72, True), hist=[h[1] for h in (n.ad.get("hist") or [])[-3:]]) for n in self.s.npcs.active.values() if is_android(n) and n.ad.get("own") == "shop:" + p.key and n.d.get("pod")]
        sh = (p.st.get("vault") or {}).get("shelf") or {}
        heads = []
        for b, (cid, _) in sorted(sh.items(), key=lambda q: int(q[0])):
            c = p.c.get(cid)
            w = C.Who(self.m, c["aid"]) if c and c.get("aid") else None
            if w:
                heads.append(dict(self.ps.card(p, c), price=self.head_price(p, w), bay=int(b), asked=bool(c.get("for")), q=w.head["q"], label=K.CLASS[w.ad["cls"]]["label"], model=K.model(w.ad["cls"], w.ad["mdl"])["name"], made=w.ad.get("made")))
        cubes = [dict(self.ps.card(p, p.c[v]), price=max(8, round(14 + 30 * p.c[v].get("sz", 0.5))), sz=p.c[v].get("sz"), asked=bool(p.c[v].get("for"))) for v in ((p.st.get("stacker") or {}).get("bays") or {}).values() if v in p.c and p.c[v].get("aid")]
        return {"wares": self.wares(p, k), "units": units, "parts": self.m.works.yard(p.key), "racked": self.m.works.racked(p.key), "heads": heads, "cubes": cubes[:16],
                "metal": [{"k": a, "name": I.name_of(I.make(a)), "n": n, "price": self.metal_price(a, k)} for a, n in sorted(p.stock.items()) if n > 0], "lost": [{"i": i, "k": it["k"], "it": it, "name": I.name_of(it), "price": self.lost_price(it, k), "of": self._whose(it)} for i, it in enumerate(p.lost)]}

    # ---- what the great works of a metropolis make of them (stations2.py WARES): none of it is a cube, and none of it is metal
    def wares(self, p, k):
        """[{key, it, name, n, lot, price, who, words}] of what stands on that shelf, or None: there is no such shelf here."""
        if not hasattr(p, "wares"):
            return None
        out = []
        for key, (item, lot, name) in S2.WARES.items():
            n = p.wares.get(key, 0) // lot
            L = p.names.get(key) or []
            out.append({"key": key, "it": item, "name": name, "n": n, "lot": lot, "price": self.ware_price(key, k), "words": S2.WARE_WORDS[key], "who": S2.names_of(L[0].get("who")) if L and n else "",
                        "made": p.count_.get("w_" + key, 0)})
        return out

    @staticmethod
    def ware_price(key, k):
        item, lot, _ = S2.WARES[key]
        v = CL.CLOTHES[item[6:]]["worth"] if item.startswith("cloth:") else I.value_of(I.make(item)) * lot
        return max(1, round(v * 1.15 * k))

    def take_ware(self, p, key):
        """One off the shelf.  None: there is none."""
        lot = S2.WARES[key][1]
        if p.wares.get(key, 0) < lot:
            return None
        p.wares[key] -= lot
        return p.made_item(key)

    def sold(self, p, key, n=None):
        """In the book: somebody has it now."""
        p.count_["sold"] = p.count_.get("sold", 0) + 1
        p.book("ware", "%s, sold%s" % (S2.WARES[key][2], " to %s" % n.d.get("first", "somebody") if n is not None else ""))

    def deliver(self, p, key, d):
        """A crate for the town: one of its shops has it by the evening (S2.SOLD says what sort takes which).  True: somebody took it."""
        if p.entry is None or p.rng.random() < 0.3:
            return False
        M, tid = self.s.economy, str(p.key).split(":")[0]
        if p.rng.random() < 0.35:                                          # (... or for one of the towns the roads go to)
            tid = p.rng.choice([q for q in (self.s.town_by_id.get(tid) or {}).get("trade") or () if q in self.s.town_by_id] or [tid])
        L = [e for e in self.s.townreg.buildings.get(tid, ()) if (e.get("store") in S2.SOLD[key]) and e.get("status") in (None, "built") and e["key"] != p.key]
        if not L:
            return False
        st = M.store(p.rng.choice(L)["key"])
        if st is None or sum(1 for q in st["inv"] if q and q["k"] == S2.WARES[key][0]) >= 2:
            return False
        it = p.made_item(key, d=d)
        M._add_stock(st, it)
        p.count_["sent"] = p.count_.get("sent", 0) + 1
        p.book("ware", "%s, to %s" % (S2.WARES[key][2], st["name"]))
        return True

    def _whose(self, it):
        sm = self.s.npcs.index.get(it.get("from") or "")
        return (sm.get("first") or sm.get("name")) if sm else None

    def head_price(self, p, w):
        return max(6, round(P.value(w.head) * 0.6 * self.markup(p)))

    @staticmethod
    def metal_price(a, k):
        return round(max(0.5, I.value_of(I.make(a)) * 1.05 * k), 1)

    @staticmethod
    def lost_price(it, k):
        return max(1, round(I.value_of(it) * 0.55 * k))

    # ------------------------------------------------------------------ handing over
    def give(self, conn, p, refs, sure=False):
        """Onto the scale with it."""
        pl, m = self.s.player, self.m
        rows = {r["ref"]: r for r in self.yours(p)}
        rows = [rows[r] for r in refs if r in rows][:16]
        rows.sort(key=lambda r: r["kind"] == "unit")
        paid = 0
        if not p.run:
            m.notify(conn, "The scale is dead. Somebody has stopped the works.")
            return
        for r in rows:
            if r["kind"] == "metal":
                it = pl.inv.take_slot(int(r["ref"][2:]))
                if it:
                    p.stocked(it["k"], it.get("n", 1))
                    paid += r["pay"]
            elif r["kind"] == "part":
                it = pl.inv.take_slot(int(r["ref"][2:]))
                if it:
                    p.hand_in(part=it["ap"], by=pl.id)
                    paid += r["pay"]
            else:
                n = m.person(r["ref"][2:])
                if n is None:
                    continue
                if r["far"]:
                    m.notify(conn, "%s has to stand by the scale: the arms only come so far." % n.d["first"])
                    continue
                if not sure and not n.body.unconscious:
                    now = m.now()
                    AP.say(m.mgr, n, "p_counter", force=True, who=pl.name)
                    n.mind.feel("fear", 0.7, pl.id, "I have read what it says over the door", None, now)
                    self.s.send(conn, {"t": "plant_sure", "key": p.key, "id": None, "arg": r["ref"], "name": n.d["first"], "label": "the scale", "pay": r["pay"], "things": r["things"], "days": r["with"]})
                    continue
                self.surrender(p, n, r["pay"])
                paid += r["pay"]
        if paid:
            pl.wallet = round(pl.wallet + paid, 2)
            self.s.push_inventory(conn)
            m.notify(conn, "%d credits." % paid, "item")
            self.ps.staff.at_counter(p, "s_paid", n=paid)
        self.send()

    def surrender(self, p, n, pay, by=None):
        """Somebody, given up for so much.  The claws have them."""
        m, mgr, now = self.m, self.s.npcs, self.m.now()
        pl = self.s.player
        by = by or pl.id
        nm = mgr.name_of(by)
        feels = K.CLASS[n.ad["cls"]]["feel"]
        n.mind.feel("fear", 0.9 * (1.3 - n.stats.get("courage", .5)), by, "%s sold me for %d" % (nm, pay), None, now)
        n.mind.feel("sadness", 0.9 * max(0.4, feels), by, "%s has gone back to counting the money" % nm, None, now)
        n.mind.adjust(by, like=-0.55 if feels > 0.3 else -0.15, trust=-0.85)
        n.mind.remember(now, "sold", "%s sold me to be taken apart, for %d" % (nm, pay), by, None, -1.0, 1.0, tags=["android", "violation"])
        AP.hist(n, now, "sold to %s by %s for %d" % (p.name, nm, pay))
        if by == pl.id and mgr.witness is not None:
            m.wits.kin(n, by, now, "selling %s for scrap" % n.d["first"])
        BD.given_up(n, "shop:" + p.key, now)
        n.ad.pop("stolen", None)
        was = [n.pos[0], n.pos[1], n.pos[2]]
        carried = bool(n.ad.get("carried"))
        for lst in (pl.inv.slots, pl.grid):
            for i, it in enumerate(lst):
                if it and it.get("aid") == n.id:
                    lst[i] = None
        if n.id in pl.party:
            pl.party.remove(n.id)
        c = p.hand_in(aid=n.id, by=by, frm=None if carried else was)
        if c is not None:
            c["paid_out"] = pay
        return c

    # ------------------------------------------------------------------ having them back
    def claim(self, conn, p, tag):
        q = p.tick.get(str(tag))
        pl, m = self.s.player, self.m
        if not q or q[1] != pl.id:
            return
        c = next((x for x in p.c.values() if x.get("aid") == q[0]), None)
        if c is None or c.get("for"):
            return
        fee = self.fee(p, c)
        if not self.pay(conn, p, fee):
            return
        self.ask_for(p, c, pl.id, paid=True)
        w = C.Who(self.m, q[0])
        self.ps.staff.at_counter(p, "s_claim", who=w.first, n=fee)
        m.notify(conn, {"b": "%s is being sent down to the shop's counter.", "s": "It is in a machine. They will see what they can do when it opens.", "e": "They are stopping the hook."}.get(c["at"][0] if not c.get("strap") else "b", "They will see.") % (() if c["at"][0] in "se" and not c.get("strap") else (w.first,)), "item")
        self.send()

    def ask_for(self, p, c, who, paid=False):
        """Whoever is asking: this one is not to go any further than it must, and is theirs as soon as it is out."""
        c["for"], c["keep"], c["paid"] = who, 1, bool(paid)
        if c["at"][:2] == ["b", "vault"]:
            p.st["vault"].setdefault("ask", []).append([c["id"], "vt"])
        elif c["at"][:2] == ["b", "stacker"]:
            c["day"] = 1e12

    def send_for(self, conn, p, cid, how="vt"):
        """A head off the vault's shelves, bought: down the tube to the shop's counter."""
        c = p.c.get(cid)
        if c is None or c.get("for") or c["at"][0] != "b":
            return
        w = C.Who(self.m, c["aid"])
        price = self.head_price(p, w) if c["k"] == "unit" else max(8, round(14 + 30 * c.get("sz", 0.5)))
        if not self.pay(conn, p, price):
            return
        self.ask_for(p, c, self.s.player.id, paid=True)
        self.m.notify(conn, "%s is on the way down." % w.first, "item")
        if c["k"] == "cube":
            self.cube_out(p, c)
        self.send()

    def cube_out(self, p, c):
        """One off the stack, wheeled round to the shop."""
        aid = c["aid"]
        who = c.get("for")
        p.take_out(c, "sold as a cube")
        n = self.m.person(aid) or self.m.bring(aid)
        if n is None:
            return None
        at = self.spot(p, "store")
        self.m.put(n, [at[0], at[1] + 0.05, at[2]], how="placed", upright=True)
        self.theirs(p, n, who, "bought as a cube")
        return n

    def theirs(self, p, n, who, how):
        """It is somebody's again."""
        m, now = self.m, self.m.now()
        pl = self.s.player
        nm = self.s.npcs.name_of(who)
        n.ad.pop("stolen", None)
        n.ad.pop("held_for", None)
        again = any(r[0] == n.id and r[1] == who for r in p.tick.values())
        if who == pl.id:
            m.set_owner(n, pl.id, "bought by %s at %s" % (nm, p.name) if not again else "fetched back out of %s by %s" % (p.name, nm))
        else:
            n.ad["own"] = who
            BD.given_up(n, who, now)
            AP.hist(n, now, "%s, by %s" % (how, nm))
        if n.ad.get("off"):
            n.ad["off"] = False
            n.body.unconscious = False
        if n.body.unconscious:
            return
        n.mind.feel("joy", 1.0 if again else 0.8, who, "%s came back for me" % nm if again else "%s has bought me out of there" % nm, None, now)
        n.mind.adjust(who, like=0.35, trust=0.2 if again else 0.35, familiarity=0.2)
        n.mind.remember(now, "rescued", "%s came back for me" % nm if again else "%s took me out of the works" % nm, who, None, 1.0, 1.0, tags=["android", "help"])
        AP.say(m.mgr, n, "p_back_again" if again else "p_bought_out", force=True, who=nm)
        m._sync(n)

    def pay(self, conn, p, cost):
        pl = self.s.player
        if pl.gamemode == "creative":
            return True
        if pl.wallet < cost:
            self.m.notify(conn, "That's %d. You have %d." % (cost, pl.wallet))
            return False
        pl.wallet = round(pl.wallet - cost, 2)
        e = p.entry
        if e is not None and e.get("owner") in self.s.npcs.index:
            self.s.npcs.add_money(e["owner"], cost * 0.3)
        self.s.push_inventory(conn)
        return True

    # ------------------------------------------------------------------ the shop's till
    def buy(self, conn, p, msg):
        pl, m, k = self.s.player, self.m, self.markup(p)
        what = msg.get("what")
        if what == "unit":
            n = m.person(str(msg.get("id")))
            if n is None or n.ad.get("own") != "shop:" + p.key or not n.d.get("pod"):
                return
            if not self.pay(conn, p, round(MK.value(n.d) * k * 0.72)):
                return
            n.d.pop("pod", None)
            self.theirs(p, n, pl.id, "bought second-hand")
            if not n.thing:
                m.mgr._chat_act(n, "follow", conn)
        elif what == "ware":
            key = str(msg.get("k"))
            if key not in S2.WARES or p.wares.get(key, 0) < S2.WARES[key][1]:
                return self.send(conn)
            if not self.pay(conn, p, self.ware_price(key, k)):
                return
            it = self.take_ware(p, key)
            self.sold(p, key)
            m.works.hand(conn, it)
            self.ps.staff.at_counter(p, "s_ware", what=S2.WARES[key][2].lower(), who=it.get("who") or "nobody you'd know")
        elif what == "part" and msg.get("ref"):
            r = next((x for x in m.works.yard(p.key) if x["ref"] == msg["ref"]), None)
            if r is None or not self.pay(conn, p, r["price"]):
                return
            x, y, z, i = (int(v) for v in r["ref"].split(":"))
            t = self.s.world.get_tile(x, y, z)
            it, t["inv"][i] = t["inv"][i], None
            self.s.world.update_tile(x, y, z, t)
            m.bin_seen((x, y, z), t)
            m.works.hand(conn, it)
        elif what == "racked":
            keep = m.works.open
            m.works.open = {"kind": "recycler", "key": p.key, "pos": [round(v) for v in pl.pos], "tab": None}
            try:
                m.works.take(conn, {"id": msg.get("id")})
            finally:
                m.works.open = keep
        elif what == "head":
            self.send_for(conn, p, str(msg.get("id")))
        elif what == "metal":
            a, n = str(msg.get("k")), max(1, min(64, int(msg.get("n") or 1)))
            n = min(n, p.stock.get(a, 0))
            if n <= 0 or not self.pay(conn, p, math.ceil(self.metal_price(a, k) * n)):
                return
            p.stock[a] -= n
            m.works.hand(conn, I.make(a, n))
        elif what == "lost":
            i = int(msg.get("i", -1))
            if not (0 <= i < len(p.lost)) or p.lost[i].get("k") != msg.get("k"):
                return self.send(conn)
            it = p.lost[i]
            if not self.pay(conn, p, self.lost_price(it, k)):
                return
            p.lost.pop(i)
            it = {a: b for a, b in it.items() if a not in ("from", "slot")}
            m.works.hand(conn, it)
        self.send()

    # ------------------------------------------------------------------ messages
    def on_message(self, conn, msg):
        t = str(msg.get("t") or "")
        if not self.open or not t.startswith(("intake_", "store_")):
            return False
        p, pl = self.ps.all.get(self.open[1]), self.s.player
        if p is None or not pl.body.alive or math.dist(pl.pos, self.open[2]) > 9.0:
            return True
        if t == "intake_give" and self.open[0] == "intake":
            refs = msg.get("refs")
            self.give(conn, p, [str(r) for r in refs[:16]] if isinstance(refs, list) else [str(msg.get("ref"))], bool(msg.get("sure")))
        elif t == "intake_claim":
            self.claim(conn, p, msg.get("tag"))
        elif t == "store_buy" and self.open[0] == "store":
            self.buy(conn, p, msg)
        elif t in ("intake_look", "store_look"):
            self.send(conn)
        return True

    # ------------------------------------------------------------------ time
    def step(self, dt):
        self.t += dt
        if self.t >= 0.5:
            self.t = 0.0
            for p in self.ps.all.values():
                self._claims(p)
            if self.open and math.dist(self.s.player.pos, self.open[2]) > 9.0:
                self.open = None
                self.s.app.broadcast({"t": "plant_close"})
        self.t_npc += dt
        if self.t_npc >= 5.0:
            self.t_npc = 0.0
            for p in self.ps.all.values():
                if p.near:
                    try:
                        self._town(p)
                    except Exception:
                        errors.report("a plant's customers", who=p.key)

    def _claims(self, p):
        """Those somebody has asked for, let out where they can be."""
        for c in [c for c in p.c.values() if c.get("for") and c["k"] == "unit"]:
            at = c["at"]
            w = C.Who(self.m, c["aid"])
            if not w:
                continue
            if w.torso is not None:
                if at[0] == "e" or at[0] == "s" and (at[2] == "in" or at[2] == "out") and not any(r["c"] == c["id"] for r in p.st[at[1]]["runs"]):
                    who = c["for"]
                    n = p.free(c)
                    if n is not None:
                        self.theirs(p, n, who, "unhooked and given back")
                        if who == self.s.player.id and not n.thing:
                            self.m.mgr._chat_act(n, "follow", None)
            elif p.lay.name == "grand":
                # (nothing is kept in a great works: a head somebody has asked for goes down the tube from wherever it is)
                if at[0] == "e" or at[0] == "s" and at[2] in ("in", "out") and not any(r["c"] == c["id"] for r in p.st[at[1]]["runs"]):
                    p.at_desk(c)
            elif at[0] == "b" and at[1] == "vault" and not any(q[0] == c["id"] for q in p.st["vault"].get("ask") or ()) and not any(r["c"] == c["id"] for r in p.st["vault"]["runs"]):
                p.st["vault"].setdefault("ask", []).append([c["id"], "vt"])

    # ------------------------------------------------------------------ the town
    def _town(self, p):
        """Who out there has business in here: one or two at a time."""
        rng, mgr, ctx = p.rng, self.s.npcs, self.s.npcs
        busy = sum(1 for n in mgr.active.values() if (mgr.brains.get(n.id) is not None and getattr(mgr.brains[n.id], "current", None) is not None and getattr(mgr.brains[n.id].current, "works", None) == p.key))
        if busy >= 3 or rng.random() > 0.42:
            return
        e = p.entry
        tid = str(p.key).split(":")[0]
        at = self.spot(p, "desk")
        folk = []
        for n in mgr.active.values():
            if is_android(n) or not n.alive or n.age < 18 or n.sleeping or n.combat or n.d.get("party") or n.d.get("species") or n.d.get("captive") or n.town != tid or math.dist(n.pos, at) > 95.0 or n.id in mgr.engaged:
                continue
            br = mgr.brains.get(n.id)
            cur = getattr(br, "current", None)
            if cur is None or not getattr(cur, "interruptible", True) or getattr(cur, "works", None) or cur.group in ("work", "combat", "body"):
                continue
            if self.m.now() - n.d.get("plant_t", -1e9) < 900.0 or n.mind.emotions.get("fear", 0) > 0.3:
                continue
            folk.append(n)
        if not folk or e is None:
            return
        n = rng.choice(folk)
        n.d["plant_t"] = round(self.m.now(), 1)
        reg = [q for q in p.tick.items() if q[1][1] == n.id and (mgr.index.get(q[1][0]) or {}).get("alive")]
        if reg:
            return mgr.brains[n.id].switch(Regret(works=p.key, tag=reg[-1][0]), ctx)
        if hasattr(p, "wares") and rng.random() < 0.5:                    # (what is made here, somebody has to want)
            from . import fancy as FA
            v = FA.visit(p, self, n, ctx)
            if v is not None:
                return mgr.brains[n.id].switch(v, ctx)
        own = [o for o in mgr.active.values() if is_android(o) and o.ad.get("own") == n.id and not o.thing and not o.ad.get("pl")]
        if own and rng.random() < 0.4:
            t = own[0].part("torso")
            if any(P.takes(t, s) and ((t.get("on") or {}).get(s) or {"q": 0})["q"] <= 2 for s in LIMBS):
                return mgr.brains[n.id].switch(PartFor(works=p.key, target=own[0].id), ctx)
        mgr.brains[n.id].switch(Bring(works=p.key), ctx)

    # ---- what they bring, when they bring it
    def old_one(self, p, n):
        """The android somebody has had for years and has done with: their own, if they have one here - else one out of their hall
        cupboard, that nobody has seen till now."""
        mgr, rng = self.s.npcs, p.rng
        own = [o for o in mgr.active.values() if is_android(o) and o.ad.get("own") == n.id and not o.thing and not o.ad.get("pl") and math.dist(o.pos, n.pos) < 40.0]
        if own:
            return own[0]
        from .. import populate as PO
        t = self.m.works.town_of(p.entry)
        T = PO.Town(self.m, t)
        T.rng = rng
        poor = n.wallet < 80
        cls = PO._wpick(rng, {"nandroid": 4, "basic": 5, "fembot": 3, "labor": 1})
        d = T.unit(cls, "maid", n.id, wear=1.4 if poor else 1.0)
        if rng.random() < 0.34:
            MK.strip(rng, d, "head")
        d["backstory"] = MK.story(rng, d, t, self.s.hist, "maid") + " %s has had %s for %d years." % (n.d["first"], "her" if cls in ("nandroid", "fembot") else "it", rng.randint(3, 14))
        a = rng.random() * 6.28
        at = [n.pos[0] + math.cos(a) * 1.4, n.pos[1], n.pos[2] + math.sin(a) * 1.4]
        self.m.register(d, at)
        o = self.m.bring(d["id"], at=at)
        if o is None:
            return None
        o.mind.adjust(n.id, like=0.5, trust=0.6, familiarity=0.8)
        o.mind.remember(self.m.now() - DAY * 400, "home", "%s let me choose the curtains" % n.d["first"], n.id, None, 0.8, 0.8, tags=["android"])
        if o.thing:
            it = self.m.item_of(o)
            if n.inv.add(it):
                self.m.put(o, at, how="dropped")
                return None
            o.ad["carried"], o.ad["c_t"] = n.id, round(self.m.now(), 1)
            self.m.settle(o)
        else:
            self.m.stand(o, at)
        self.m._sync(o)
        return o


def pl_id(t):
    return t.s.player.id


# ====================================================================== what people do there
class _Visit(A.Action):
    """To one of the counters, and something done at it."""
    group = "errand"
    interruptible = True

    def __init__(self, **kw):
        super().__init__(**kw)
        self.works = kw.get("works")
        self.said = {}

    def plant(self, ctx):
        return ctx.s.androids.plants.all.get(self.works)

    def walk_to(self, n, ctx, what, near=1.0):
        p = self.plant(ctx)
        if p is None:
            return False
        at = Trade.spot(p, what, getattr(self, "scale", None))
        g = nav.nearest_standable(ctx.world, int(math.floor(at[0])), int(math.floor(at[1] + 0.05)), int(math.floor(at[2])), 2)
        return bool(g) and self.go(n, ctx, g, near=near, max_nodes=8000)

    def once(self, k, t, at):
        """At so many seconds into this phase, once."""
        if t >= at and k not in self.said:
            self.said[k] = 1
            return True
        return False

    def look_at(self, n, pos):
        n.yaw = math.atan2(-(pos[0] - n.pos[0]), -(pos[2] - n.pos[2]))


@A.register
class Bring(_Visit):
    """The new one has come, and here is the old one.  It carries the bags."""
    name = "plant_bring"
    label = "taking the old one in"

    def start(self, n, ctx):
        p = self.plant(ctx)
        if p is None or not p.run:
            return False
        o = ctx.s.androids.plants.trade.old_one(p, n)
        if o is None:
            return False
        self.oid = o.id
        self.scale = random.choice([k for k, s in p.lay.st.items() if s["k"] == "scale"])          # (there may be several, and people have their habits)
        self.kind = max(-1.0, min(1.0, _regard(n)))
        if not o.thing:
            br = ctx.brains.get(o.id)
            if br is not None:
                br.switch(Led(target=n.id), ctx)
        if random.random() < 0.7:
            ctx.say(n, random.choice(TK.FOLK["come_warm" if self.kind > 0.2 else "come"]).format(it=o.d["first"]))
        return self.walk_to(n, ctx, "scale", 1.2)

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.oid)
        p = self.plant(ctx)
        T = ctx.s.androids.plants.trade
        if o is None or not o.alive or p is None:
            return "done"
        if o.ad.get("pl"):
            return self._after(n, ctx, dt, p, o)
        if o.thing and o.ad.get("carried") != n.id or o.ad.get("own") != n.id:
            return "done"                                         # (somebody else has it now)
        if self.phase == "go":
            if o.thing:
                n.held = HEAD
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived":
                self.phase, self.t = "wait", 0.0
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        n.anim = "idle"
        at = Trade.spot(p, "scale", self.scale)
        scale = p.st[self.scale]
        q = p.lay.st[scale["id"]]
        self.look_at(n, p.pl.p(q["x"], 0, q["z"]))
        if self.once("ask", self.t, 1.2):
            T.ps.staff.at_counter(p, "s_ask", who=o.d["first"])
        if self.once("tell", self.t, 4.2):
            ctx.say(n, random.choice(TK.FOLK["give_warm" if self.kind > 0.2 else "give"]).format(it=o.d["first"], years=random.randint(3, 14)))
        if self.once("beg", self.t, 6.6) and not o.body.unconscious:
            AP.say(ctx, o, "p_counter", force=True, who=n.d["first"])
            o.look = ("ent", n.id)
        if self.t > 9.4:
            if not o.thing and math.dist(o.pos, at) > REACH and self.t < 16.0:
                return "run"
            if not p.run or len(scale["hold"]) > 3:
                return "fail"
            pay = T.worth(n=o)[0]
            if self.kind > 0.45 and random.random() < 0.3 and not o.body.unconscious:
                ctx.say(n, random.choice(TK.FOLK["cannot"]).format(it=o.d["first"]))
                AP.say(ctx, o, "p_kept", force=True, who=n.d["first"])
                o.mind.feel("joy", 1.0, n.id, "%s could not do it" % n.d["first"], None, ctx.now())
                return "done"
            for i, it in enumerate(n.inv.slots):
                if it and it.get("aid") == o.id:
                    n.inv.slots[i] = None
            n.held = None
            T.surrender(p, o, pay, by=n.id)
            n.wallet += pay
            self.phase, self.t = "after", 0.0
        return "run"

    def _after(self, n, ctx, dt, p, o):
        """They watch, or they don't."""
        if self.phase != "after":
            return "done"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        n.anim = "idle"
        if self.kind > 0.0:
            n.look = ("ent", o.id)
            self.look_at(n, o.pos)
        else:
            n.look, n.anim = None, "examine" if self.t < 5.0 else "idle"
        if self.once("bye", self.t, 3.4):
            ctx.say(n, random.choice(TK.FOLK["bye_warm" if self.kind > 0.2 else "bye"]).format(it=o.d["first"]))
            n.mind.remember(ctx.now(), "gave_up", "I gave %s up at the works" % o.d["first"], o.id, None, -0.6 if self.kind > 0.1 else 0.1, 0.7 if self.kind > 0.1 else 0.3, tags=["android"])
            if self.kind > 0.1:
                n.mind.feel("guilt", 0.3 + 0.5 * self.kind, o.id, "%s looked back at me from the wall" % o.d["first"], None, ctx.now())
        return "done" if self.t > 9.0 else "run"

    def stop(self, n, ctx):
        o = ctx.active.get(getattr(self, "oid", ""))
        if o is not None and o.ad.get("carried") == n.id and not o.ad.get("pl"):
            for i, it in enumerate(n.inv.slots):
                if it and it.get("aid") == o.id:
                    n.inv.slots[i] = None
            ctx.s.androids.put(o, [n.pos[0] + 0.4, n.pos[1] + 0.4, n.pos[2]], by=n.id, how="dropped")
        n.held = None
        super().stop(n, ctx)


@A.register
class Led(A.Action):
    """Somebody has said to come along, and has the bags carried."""
    name = "plant_led"
    label = "going where it was told"
    group = "work"
    interruptible = False

    def start(self, n, ctx):
        self.tid = self.kw.get("target")
        self.again = 0.0
        return ctx.active.get(self.tid) is not None

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        self.t += dt
        if o is None or self.t > 260.0 or n.ad.get("own") != self.tid:
            return "done"
        br = ctx.brains.get(o.id)
        if not isinstance(getattr(br, "current", None), (Bring,)):
            return "done"
        d = math.dist(o.pos, n.pos)
        self.again -= dt
        if d > 2.4 and self.again <= 0:
            self.again = 1.6
            c = (int(math.floor(o.pos[0])), int(math.floor(o.pos[1] + 0.05)), int(math.floor(o.pos[2])))
            self.go(n, ctx, c, near=1.6, run=d > 9.0, max_nodes=3000)
        if self.mover is not None or self.search is not None:
            self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if d < 1.7:
                self.mover = self.search = None
        else:
            n.vel[0] = n.vel[2] = 0.0
            n.anim = "idle"
        n.look = ("ent", o.id) if self.t % 7.0 < 4.0 else None
        if not n.speech and random.random() < dt * 0.03:
            AP.say(ctx, n, "p_led", 0.8, who=o.d["first"])
        return "run"


@A.register
class PartFor(_Visit):
    """An arm for the one at home: along the bins, held up to the light, paid for - and on it goes."""
    name = "plant_part"
    label = "looking for a part"

    def start(self, n, ctx):
        self.oid = self.kw.get("target")
        return ctx.active.get(self.oid) is not None and self.plant(ctx) is not None and self.walk_to(n, ctx, "store", 1.2)

    def step(self, n, ctx, dt):
        p, m = self.plant(ctx), ctx.s.androids
        o = ctx.active.get(self.oid)
        if p is None or o is None:
            return "done"
        if self.phase in ("go", "home"):
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived":
                self.phase, self.t, self.said = "pick" if self.phase == "go" else "fit", 0.0, {}
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        if self.phase == "pick":
            n.anim = "reach" if self.t % 3.0 < 1.6 else "look_down"
            if self.once("ask", self.t, 1.0):
                ctx.say(n, random.choice(TK.FOLK["part"]).format(it=o.d["first"]))
            if self.t < 7.0:
                return "run"
            t = o.part("torso")
            want = [s for s in LIMBS if t is not None and P.takes(t, s) and ((t.get("on") or {}).get(s) or {"q": 0})["q"] <= 2]
            best = None
            for r in m.works.yard(p.key):
                if r["slot"] in want and r["price"] <= max(20.0, n.wallet):
                    v = r["q"] + (0.8 if r["cls"] == t["c"] else 0.0) - r["price"] * 0.01
                    if r["q"] > ((t.get("on") or {}).get(r["slot"]) or {"q": 0})["q"] and (best is None or v > best[0]):
                        best = (v, r)
            if best is None or best[1]["price"] > n.wallet:
                ctx.say(n, random.choice(TK.FOLK["none"]))
                return "done"
            r = best[1]
            x, y, z, i = (int(v) for v in r["ref"].split(":"))
            tile = ctx.world.get_tile(x, y, z)
            it, tile["inv"][i] = tile["inv"][i], None
            ctx.world.update_tile(x, y, z, tile)
            m.bin_seen((x, y, z), tile)
            n.wallet -= r["price"]
            n.inv.add(it)
            self.slot, self.item = r["slot"], it
            n.held = PART
            ctx.say(n, random.choice(TK.FOLK["found"]).format(it=o.d["first"], part=SLOT_NAMES[r["slot"]]))
            self.phase = "home"
            c = (int(math.floor(o.pos[0])), int(math.floor(o.pos[1] + 0.05)), int(math.floor(o.pos[2])))
            if not self.go(n, ctx, c, near=1.3, max_nodes=8000):
                return "done"
            return "run"
        # home, and on with it
        n.anim = "work"
        self.look_at(n, o.pos)
        if self.once("hold", self.t, 0.5):
            ctx.say(n, random.choice(TK.FOLK["fit"]).format(it=o.d["first"], part=SLOT_NAMES[self.slot]))
        if self.t < 4.0:
            return "run"
        i = next((i for i, x in enumerate(n.inv.slots) if x is self.item), None)
        if i is None or o.thing or math.dist(o.pos, n.pos) > 3.5:
            return "done"
        old = o.part(self.slot)
        if old is not None:
            m.take_off(o, self.slot, n.id, True, quiet=True)
        if not m.fit(o, self.slot, self.item["ap"], n.id):
            n.inv.slots[i] = None
            o.mind.adjust(n.id, like=0.2, trust=0.15)
        n.held = None
        return "done"

    def stop(self, n, ctx):
        n.held = None
        super().stop(n, ctx)


@A.register
class Regret(_Visit):
    """Back, with the number in their hand."""
    name = "plant_regret"
    label = "come back for the old one"

    def start(self, n, ctx):
        self.tag = str(self.kw.get("tag"))
        p = self.plant(ctx)
        return p is not None and self.tag in p.tick and self.walk_to(n, ctx, "desk", 1.0)

    def step(self, n, ctx, dt):
        p = self.plant(ctx)
        if p is None or self.tag not in p.tick:
            return "done"
        T, aid = ctx.s.androids.plants.trade, p.tick[self.tag][0]
        nm = ctx.name_of(aid)
        if self.phase in ("go", "over"):
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived":
                self.phase, self.t, self.said = "ask" if self.phase == "go" else "wait", 0.0, {}
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        n.anim = "idle"
        c = next((x for x in p.c.values() if x.get("aid") == aid), None)
        if self.phase == "ask":
            if self.once("ask", self.t, 1.0):
                ctx.say(n, random.choice(TK.FOLK["back"]).format(it=nm.split(" ")[0], tag=self.tag))
                n.mind.feel("anxiety", 0.7, aid, "what if it is too late", None, ctx.now())
            if self.once("answer", self.t, 5.0):
                T.ps.staff.at_counter(p, "s_found" if c is not None else "s_too_late", who=nm.split(" ")[0], tag=self.tag)
            if self.t < 9.0:
                return "run"
            if c is None or c["k"] != "unit":
                ctx.say(n, random.choice(TK.FOLK["late"]).format(it=nm.split(" ")[0]))
                n.mind.feel("grief", 0.8, aid, "I was too late for %s" % nm.split(" ")[0], None, ctx.now())
                n.mind.remember(ctx.now(), "too_late", "I went back for %s and there was nobody to give back" % nm.split(" ")[0], aid, None, -0.9, 0.9, tags=["android"])
                p.tick.pop(self.tag, None)
                return "done"
            n.wallet = max(0.0, n.wallet - T.fee(p, c))
            T.ask_for(p, c, n.id, paid=True)
            self.phase = "over"
            return "run" if self.walk_to(n, ctx, "store", 1.4) else "done"
        # at the shop's counter, looking at the end of a tube
        n.look = ("pos", list(Trade.spot(p, "tube")))
        o = ctx.active.get(aid)
        if o is not None and not o.ad.get("pl"):
            if not o.thing:
                ctx.say(n, random.choice(TK.FOLK["have"]).format(it=o.d["first"]))
                p.tick.pop(self.tag, None)
                return "done"
            if math.dist(o.pos, n.pos) < 4.5 and not o.ad.get("carried") and None in n.inv.slots:
                n.inv.add(ctx.s.androids.item_of(o))
                o.ad["carried"], o.ad["c_t"] = n.id, round(ctx.now(), 1)
                ctx.s.androids.settle(o)
                ctx.s.androids._sync(o)
                n.held = HEAD
                ctx.say(n, random.choice(TK.FOLK["have"]).format(it=o.d["first"]))
                n.mind.feel("joy", 0.9, aid, "I have %s back" % o.d["first"], None, ctx.now())
                p.tick.pop(self.tag, None)
                return "done"
        if o is None and c is None:
            return "done"
        return "done" if self.t > 150.0 else "run"


def _regard(n):
    from ..people import regard
    return regard(n)


assert hash64 and Q_NAMES
__all__ = ["Trade", "Bring", "PartFor", "Regret", "Led", "METAL"]
