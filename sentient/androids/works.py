"""The Android Factory and the Recycling Center: where they come from, where they are mended, and where they end.

A factory (store "android_factory": one in every modern or future city, city3.CIVIC) sells units - some standing in its pods, awake,
looking out at whoever comes in; the rest crated, each already somebody (`offers`: an offer is a seed, and the unit it makes is the
one that was shown) - casts one to order, sells limbs new, and mends: its cradle finds every android part on whoever steps up to it
- in the pack, on the androids with them, on themselves - and brings any of them back a quality or five, for money and a little time.

A recycler (store "android_recycler") buys by weight.  Its bins, rails and heaps hold real limbs anybody can look through; its
racks hold heads that are switched on, with a day written on the tag; its press makes metal of anything.  What goes through the
press is the only thing that ever dies of all this (manager.unmake), and the racks fill up again.

Messages to the browser: `andw` {kind: "factory" | "recycler", ...the whole window}; from it: andw_buy, andw_order, andw_part,
andw_repair, andw_sell, andw_take, andw_press.
"""
import math
import random

from ..core import errors
from ..core.rng import hash64, clamp
from ..items import items as I
from ..world import blocks as B
from . import HEAD, PART, LIMBS, SLOTS, SLOT_NAMES, Q_NAMES, is_android
from . import bond as BD
from . import catalog as K
from . import machines as MC
from . import maker as MK
from . import parts as P
from . import persona as AP

DAY = 1200.0
STOCK = 9                         # crated units on a factory's list
REPAIR_SECS = (2.2, 1.1)          # a repair: so long to start with, and for each quality
CLASS_MIX = {"factory": (("basic", 5), ("fembot", 4), ("nandroid", 3), ("labor", 3), ("tracked", 1), ("errand", 4))}
NEAR = 9.0                        # how far from the cradle an android can stand and be mended
PRESS_DAYS = (2.0, 7.0)           # how long a head stays on a recycler's rack


class Works:
    def __init__(self, m):
        self.m = m
        self.f = {}               # building key -> {"kind", "offers": [...], "t": restocked, "doom": {aid: day it goes into the press}}
        self.jobs = []            # repairs under way: {"ref", "to", "end", "cost", "key"}
        self.open = None          # (kind, key, pos) of the window the player has open
        self.t = 0.0

    @property
    def s(self):
        return self.m.s

    @property
    def mgr(self):
        return self.m.s.npcs

    def to_json(self):
        return {"f": self.f}

    def load(self, d):
        self.f = dict((d or {}).get("f") or {})
        self.jobs, self.open = [], None

    def kind_of(self, e):
        return {"android_factory": "factory", "android_recycler": "recycler"}.get((e or {}).get("store"))

    def state(self, key, kind):
        st = self.f.get(key)
        if st is None:
            st = self.f[key] = {"kind": kind, "offers": [], "t": -1e9, "doom": {}, "n": 0}
        return st

    def town_of(self, e):
        return self.s.town_by_id.get(str(e["key"]).split(":")[0]) or {}

    # ------------------------------------------------------------------ blocks
    def use_block(self, conn, x, y, z, bid):
        """Right-click on one of the androids' blocks.  True: dealt with (a bin opens as any chest does: False)."""
        s, m, p = self.s, self.m, self.s.player
        k = MC.KIND_OF.get(bid)
        if k is not None:
            f = m.fix.get((x, y, z)) or {}
            t = m.machine_at(x, y, z)[1] or {}
            n = m.person(t.get("occ") or f.get("aid") or "")
            if n is not None:
                m.menu.show(conn, n)
            else:
                held = p.held()
                if held and held["k"] == HEAD:
                    m.place(conn, {"x": x, "y": y, "z": z, "face": 1})
                else:
                    m.notify(conn, "%s. The cradle in it is the size of a head, and empty." % MC.KINDS[k]["label"])
            return True
        if bid == B.ANDROID_POD:
            n = next((q for q in self.mgr.active.values() if is_android(q) and math.dist(q.pos, (x + 0.5, y, z + 0.5)) < 0.9), None)
            e = s.townreg.building_at(x, z)
            if n is not None:
                m.menu.show(conn, n)
            elif self.kind_of(e):
                self.show(conn, e, (x, y, z), tab="buy")
            else:
                m.notify(conn, "An empty pod. There is a shine on the floor where somebody stood.")
            return True
        if bid == B.CHARGE_DOCK:
            m.notify(conn, "A charging dock: an android stands on it, and is full again in a couple of hours.")
            return True
        if B.IS_STATION[bid] and bid in (B.STATIONS["assembly_cradle"], B.STATIONS["android_desk"], B.STATIONS["recycler_press"]):
            e = s.townreg.building_at(x, z)
            name = B.BLOCKS[bid]["name"]
            if m.plants.front(conn, x, y, z, bid):
                return True
            if name == "recycler_press":
                self.show(conn, e, (x, y, z), kind="recycler", tab="sell")
            else:
                self.show(conn, e, (x, y, z), kind="factory", tab="repair" if name == "assembly_cradle" else "buy")
            return True
        return False

    # ------------------------------------------------------------------ the window
    def show(self, conn, e, pos, kind=None, tab=None):
        kind = kind or self.kind_of(e) or "factory"
        key = e["key"] if e is not None and self.kind_of(e) == kind else "own:%d:%d:%d" % tuple(pos)
        self.open = {"kind": kind, "key": key, "pos": list(pos), "tab": tab}
        self.s.player.open = {"kind": "works", "pos": list(pos)}
        self.restock(key, kind, e)
        self.send(conn, True)

    def entry(self, key):
        return self.s.townreg.by_key.get(key)

    def send(self, conn=None, first=False):
        if not self.open:
            return
        msg = {"t": "andw", "first": bool(first), "tab": self.open.get("tab") if first else None}
        msg.update(self.view(self.open["kind"], self.open["key"]))
        if conn is not None:
            self.s.send(conn, msg)
        else:
            self.s.app.broadcast(msg)

    def view(self, kind, key):
        p = self.s.player
        e = self.entry(key)
        t = self.town_of(e) if e else {}
        out = {"kind": kind, "key": key, "name": (e or {}).get("name") or ("Assembly Cradle" if kind == "factory" else "Reclamation Press"), "town": t.get("name"),
               "wallet": round(p.wallet, 2), "pos": self.open["pos"], "own": key.startswith("own:"), "store": key if e else None,
               "jobs": [{"ref": j["ref"], "to": j["to"], "left": round(max(0.0, j["end"] - self.mgr.now()), 1), "secs": j["secs"], "name": j["name"]}
                        for j in self.jobs]}
        if kind == "factory":
            out["units"] = [] if key.startswith("own:") else self.units(key)
            out["repairs"] = self.found()
            out["k"] = k = self.markup(key)
            # what a unit to order costs, and what a new part does: by class (and slot), each model
            out["prices"] = {c: [round(K.price_of(c, i) * 1.35 * k) for i in range(K.N_MODELS)] for c in K.CLASSES}
            out["pprices"] = {c: {s_: [round(P.value(P.make(c, i, s_, 5)) * 1.15 * k) for i in range(K.N_MODELS)] for s_ in SLOTS if s_ != "head" and not (c in P.NO_LEGS and s_.endswith("_leg"))}
                              for c in K.CLASSES}
        else:
            out["yours"] = self.found(sell=True)
            out["heads"] = [] if key.startswith("own:") else self.racked(key)
            out["yard"] = [] if key.startswith("own:") else self.yard(key)
        return out

    def markup(self, key):
        e = self.entry(key)
        w = float(self.town_of(e).get("wealth", 0.5)) if e else 0.5
        return round((0.85 + 0.4 * w) * (1.0 - min(0.15, self.s.player.skills.get("trade", 0.15) * 0.15)), 3)

    # ---- units
    def offer_unit(self, key, o):
        """The record an offer makes (its own seed: the same somebody every time it is asked)."""
        e = self.entry(key)
        t = self.town_of(e) if e else {}
        rng = random.Random(o["seed"])
        d = MK.unit(rng, "offer", t, self.s.hist, o["cls"], o["mdl"], role="sale", own="shop:" + key, year=self.m.year(), made=o.get("made"))
        if o.get("used"):
            MK.age(rng, d, o["used"], 0.62, True, "shop", year=self.m.year())
        return d

    def restock(self, key, kind, e=None):
        st = self.state(key, kind)
        now = self.mgr.now()
        if kind != "factory" or key.startswith("own:") or (st["offers"] and now - st["t"] < DAY * 3):
            return st
        rng = random.Random(hash64(self.s.seed, "android stock", key, int(now // (DAY * 3))))
        keep = [o for o in st["offers"] if rng.random() < 0.45]
        e = e or self.entry(key)
        t = self.town_of(e) if e else {}
        w = float(t.get("wealth", 0.5))
        while len(keep) < STOCK:
            mix = CLASS_MIX["factory"]
            x = rng.random() * sum(v for _, v in mix)
            cls = mix[0][0]
            for c, v in mix:
                x -= v
                if x <= 0:
                    cls = c
                    break
            st["n"] += 1
            mdl = MK.pick_model(rng, cls, None, tier=1 + w * 4)
            used = 0 if rng.random() < 0.35 + 0.4 * w else rng.choice((4, 8, 12, 20))
            keep.append({"id": "o%d" % st["n"], "seed": rng.getrandbits(40), "cls": cls, "mdl": mdl, "used": used,
                         "made": max(K.model(cls, mdl)["year"], self.m.year() - used)})
        st["offers"], st["t"] = keep, now
        return st

    def units(self, key):
        """What is for sale: those standing in the pods, then the crated ones."""
        out = []
        k = self.markup(key)
        for n in self.mgr.active.values():
            if is_android(n) and n.ad.get("own") == "shop:" + key and n.d.get("pod"):
                out.append(self.card(n.d, n.id, k, True))
        for o in self.state(key, "factory")["offers"]:
            c = o.get("card")
            if c is None:
                try:
                    c = o["card"] = self.card(self.offer_unit(key, o), o["id"], k, False)
                except Exception:
                    errors.report("a factory's offer", who=key)
                    continue
            out.append(dict(c, price=round(c["base"] * k)))
        return out

    def card(self, d, uid, k, pod):
        ad = d["android"]
        m = K.model(ad["cls"], ad["mdl"])
        tags = sorted(((v, t) for t, v in d["tags"].items() if t not in ("android", "servile", "casual", "modern") and not t.startswith(("profession", "_"))), reverse=True)
        base = MK.value(d)
        ps = ad["parts"]
        return {"id": uid, "pod": pod, "name": d["first"], "cls": ad["cls"], "label": K.CLASS[ad["cls"]]["label"], "model": m["name"], "maker": m["maker"], "made": ad["made"],
                "blurb": m["blurb"], "about": K.CLASS[ad["cls"]]["blurb"], "tags": [t for _, t in tags[:5]], "traits": self.m.menu.traits(_Phen(d)), "base": base,
                "price": round(base * k), "q": MK.sketch(d), "wears": K.CLASS[ad["cls"]]["wears"],
                "app": {"android": 1, "cls": ad["cls"], "sex": d["phen"]["sex"], "age": 30, "h": d["phen"]["height"], "seed": hash64(str(d["android"]["serial"])) % 100000,
                        "head": P.look(ps["head"]), "body": P.look(ps["torso"]) if ps.get("torso") else None, "outfit": d.get("outfit") or {}, "dirt": 0.0}}

    def buy(self, conn, uid, name=None):
        key = self.open["key"]
        st = self.state(key, "factory")
        p, mgr, m = self.s.player, self.mgr, self.m
        k = self.markup(key)
        n = mgr.active.get(uid) if uid in mgr.index else None
        if n is not None and is_android(n) and n.ad.get("own") == "shop:" + key:
            price = round(MK.value(n.d) * k)
            if not self.pay(conn, price):
                return
            n.d.pop("pod", None)
        else:
            o = next((x for x in st["offers"] if x["id"] == uid), None)
            if o is None:
                return
            d = self.offer_unit(key, o)
            if not self.pay(conn, round(MK.value(d) * k)):
                return
            st["offers"].remove(o)
            d["id"] = mgr.new_id()
            d["backstory"] = MK.story(random.Random(o["seed"]), d, self.town_of(self.entry(key)), self.s.hist, "sale")
            n = self.deliver(d)
        if n is None:
            return
        now = mgr.now()
        if name:
            self.rename(n, name)
        m.set_owner(n, p.id, "bought by %s" % p.name)
        n.mind.feel("hope", 0.7, p.id, "somebody chose me", None, now)
        n.mind.feel("anxiety", 0.3, p.id, "I don't know where we're going", None, now)
        n.mind.adjust(p.id, like=0.18, trust=0.25, familiarity=0.2)
        n.mind.remember(now, "bought", "%s bought me at %s" % (p.name, (self.entry(key) or {}).get("name") or "the factory"), p.id, None, 0.6, 0.9, tags=["android"])
        if not n.thing:
            mgr._chat_act(n, "follow", conn)
        AP.say(mgr, n, "bought", force=True, who=p.name)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "bought", "id": n.id, "pos": [round(v, 2) for v in n.pos], "cls": n.ad["cls"]})
        self.send()

    def deliver(self, d):
        """A unit out of its crate: standing in front of the desk."""
        p = self.s.player
        fx, fz = -math.sin(p.yaw), -math.cos(p.yaw)
        pos = [p.pos[0] + fx * 1.2 + fz * 0.8, p.pos[1] + 0.05, p.pos[2] + fz * 1.2 - fx * 0.8]
        self.m.register(d, pos)
        n = self.m.bring(d["id"], at=pos)
        if n is not None:
            self.m.stand(n, pos)
            n.yaw = math.atan2(-(p.pos[0] - n.pos[0]), -(p.pos[2] - n.pos[2]))
        return n

    @staticmethod
    def rename(n, name):
        name = "".join(c for c in str(name) if c.isprintable())[:24].strip()
        if name:
            n.d["first"] = name
            n.d["name"] = "%s %s" % (name, n.ad["serial"])

    def pay(self, conn, cost):
        p = self.s.player
        if p.gamemode == "creative":
            return True
        if p.wallet < cost:
            self.m.notify(conn, "That's %d. You have %d." % (cost, p.wallet))
            return False
        p.wallet = round(p.wallet - cost, 2)
        e = self.entry(self.open["key"]) if self.open else None
        if e is not None and e.get("owner") in self.mgr.index:
            self.mgr.add_money(e["owner"], cost * 0.3)
        self.s.push_inventory(conn)
        return True

    def order(self, conn, msg):
        """One cast to order: the class and the model chosen, the rest as it comes out of the mould."""
        cls = msg.get("cls")
        if cls not in K.CLASS:
            return
        try:
            mdl = int(msg.get("mdl", 0)) % K.N_MODELS
        except (TypeError, ValueError):
            return
        cost = round(K.price_of(cls, mdl) * 1.35 * self.markup(self.open["key"]))
        if not self.pay(conn, cost):
            return
        rng = random.Random(hash64(self.s.seed, "order", self.mgr.next_id, self.s.tick_n))
        t = self.town_of(self.entry(self.open["key"])) if self.entry(self.open["key"]) else {}
        d = MK.unit(rng, self.mgr.new_id(), t, self.s.hist, cls, mdl, role="sale", own=self.s.player.id, year=self.m.year(), made=self.m.year())
        d["backstory"] = MK.story(rng, d, t, self.s.hist, "sale")
        n = self.deliver(d)
        if n is None:
            return
        self.rename(n, msg.get("name") or n.d["first"])
        now, p = self.mgr.now(), self.s.player
        self.m.set_owner(n, p.id, "made to order for %s" % p.name)
        n.mind.feel("surprise", 0.9, None, "there is something, and it is me", None, now)
        n.mind.feel("joy", 0.5, p.id, "the first thing I ever saw was %s" % p.name, None, now)
        n.mind.adjust(p.id, like=0.3, trust=0.35, familiarity=0.3)
        n.mind.remember(now, "born", "I was switched on, and %s was there" % p.name, p.id, None, 0.8, 1.0, tags=["android"])
        self.mgr._chat_act(n, "follow", conn)
        AP.say(self.mgr, n, "on", force=True)
        self.send()

    def part(self, conn, msg):
        """A new limb (or body) off the shelf."""
        cls, slot = msg.get("cls"), msg.get("slot")
        if cls not in K.CLASS or slot not in SLOTS or slot == "head" or (cls in P.NO_LEGS and slot in ("l_leg", "r_leg")):
            return
        try:
            mdl = int(msg.get("mdl", 0)) % K.N_MODELS
        except (TypeError, ValueError):
            return
        rng = self.mgr.rng
        from . import genome as AG
        year = self.m.year()
        q = P.make(cls, mdl, slot, 5, AG.pattern(AG.cast(rng, cls, mdl)), "%s%02d-%04d" % (MK.initials(K.model(cls, mdl)["maker"]), year % 100, rng.randint(1, 9999)), year)
        if not self.pay(conn, round(P.value(q) * 1.15 * self.markup(self.open["key"]))):
            return
        self.hand(conn, P.item(q))
        self.send()

    def hand(self, conn, it):
        p = self.s.player
        left = p.inv.add(it)
        if left:
            self.s._throw(left)
        self.s.push_inventory(conn)

    # ---- what the machine finds on whoever stands at it
    def found(self, sell=False):
        """Every android part on the player and on the androids with them: [{ref, name, q, ...}].  A torso's limbs are listed too."""
        p = self.s.player
        k = self.markup(self.open["key"]) if self.open else 1.0
        out = []

        def add(ref, q, where, who=None):
            full, one = P.repair_cost(q, 5), P.repair_cost(q)
            out.append({"ref": ref, "name": P.name(dict(q, on={})) if q["s"] == "torso" else P.name(q), "slot": q["s"], "cls": q["c"], "q": q["q"], "hp": round(q.get("hp", 1.0), 2),
                        "look": P.look(dict(q, on={})), "where": where, "who": who, "one": round(one * k, 1), "full": round(full * k, 1),
                        "sell": round(P.value(q) * 0.42, 1), "scrap": [[a, n] for a, n in P.scrap_yield(q)]})
        for i, it in enumerate(p.inv.slots):
            if it and it.get("k") == PART and P.ok(it.get("ap")):
                add("i:%d" % i, it["ap"], "in your pack")
                for s, q in ((it["ap"].get("on") or {}).items() if not sell else ()):
                    add("i:%d:%s" % (i, s), q, "on the %s in your pack" % P.name(dict(it["ap"], on={})).lower())
        at = self.open["pos"] if self.open else p.pos
        for n in self.mgr.active.values():
            if not is_android(n) or n.ad.get("own") != p.id and n.ad.get("carried") != p.id:
                continue
            if n.ad.get("carried") != p.id and math.dist(n.pos, at) > NEAR:
                continue
            if sell:
                if n.ad.get("carried") == p.id or math.dist(n.pos, at) < 5.0:
                    out.append({"ref": "a:%s" % n.id, "name": n.d["first"], "slot": "unit", "cls": n.ad["cls"], "q": n.part("head")["q"], "hp": 1.0,
                                "look": P.look(n.part("head")), "body": P.look(n.part("torso")) if n.part("torso") else None, "where": "with you", "who": n.id,
                                "one": 0, "full": 0, "sell": round(MK.value(n.d) * 0.4, 1), "scrap": [[a, c] for a, c in self.whole_scrap(n)], "alive": not n.body.unconscious})
                continue
            for s in SLOTS:
                q = n.part(s)
                if q is not None:
                    add("a:%s:%s" % (n.id, s), q, "%s's" % n.d["first"], n.id)
        return out

    @staticmethod
    def whole_scrap(n):
        tot = {}
        for x in (n.part("head"), n.part("torso")):
            for a, c in P.scrap_yield(x) if x else ():
                tot[a] = tot.get(a, 0) + c
        return sorted(tot.items())

    def resolve(self, ref):
        """(the part, who it is on or None, its slot) of a reference."""
        p = self.s.player
        a = str(ref or "").split(":")
        try:
            if a[0] == "i":
                it = p.inv.slots[int(a[1])]
                if not it or it.get("k") != PART:
                    return None, None, None
                q = it["ap"]
                return ((q.get("on") or {}).get(a[2]), None, a[2]) if len(a) > 2 else (q, None, q["s"])
            if a[0] == "a":
                n = self.mgr.active.get(a[1])
                if n is None or not is_android(n):
                    return None, None, None
                return n.part(a[2]) if len(a) > 2 else None, n, a[2] if len(a) > 2 else None
        except (IndexError, ValueError, KeyError):
            pass
        return None, None, None

    def repair(self, conn, msg):
        """Mend one part, or everything the machine found: one better, or as new."""
        refs = msg.get("refs") if isinstance(msg.get("refs"), list) else [msg.get("ref")]
        full = bool(msg.get("full"))
        now = self.mgr.now()
        end = max([j["end"] for j in self.jobs] + [now])
        for ref in refs[:24]:
            q, n, slot = self.resolve(ref)
            if q is None or any(j["ref"] == ref for j in self.jobs):
                continue
            to = 5 if full else min(5, q["q"] + 1)
            k = self.markup(self.open["key"])
            own = self.open["key"].startswith("own:")
            cost = round(P.repair_cost(q, to) * (0.55 if own else k), 1)
            if cost <= 0:
                continue
            if own:
                need = max(1, int(round(cost / 25.0)))
                if self.s.player.gamemode != "creative" and self.s.player.inv.count("scrap_metal") < need:
                    self.m.notify(conn, "Your own cradle needs %d scrap metal for that." % need)
                    continue
                if self.s.player.gamemode != "creative":
                    self.s.player.inv.remove("scrap_metal", need)
            elif not self.pay(conn, cost):
                break
            secs = round((REPAIR_SECS[0] + REPAIR_SECS[1] * max(0, to - q["q"])) * (0.45 if len(refs) > 1 else 1.0), 1)
            end += secs
            self.jobs.append({"ref": ref, "to": to, "end": end, "secs": secs, "key": self.open["key"], "pos": list(self.open["pos"]), "name": P.name(q), "pid": id(q)})
            self.m.devices.later(max(0.0, end - secs - now), lambda c=tuple(int(v) for v in self.open["pos"]), k=P.look(q), a=q["q"], s=secs, i=n.id if n else None: self.m.devices.ops.tell(c, "assembly_cradle", "repair", i, self.s.player.id, dur=s, look=k, q0=a, to=to))
            self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "weld", "id": n.id if n else None, "pos": [self.open["pos"][0] + 0.5, self.open["pos"][1] + 1.0,
                                                                                                                 self.open["pos"][2] + 0.5], "secs": round(end - now, 1)})
        self.s.push_inventory(conn)
        self.send()

    def _finish(self, j):
        q, n, slot = self.resolve(j["ref"])
        if q is None or id(q) != j["pid"]:
            # (it moved meanwhile: found again wherever it went, or let go)
            return
        was = q["q"]
        broken = was <= 0
        q["q"], q["hp"] = max(q["q"], int(j["to"])), 1.0
        now = self.mgr.now()
        if n is not None:
            if slot == "torso":
                n.body.leak, n.body.coolant = 0.0, 1.0
            if slot == "head":
                n.body.glitch = 0.0
                if broken:
                    n.body.unconscious, n.body.reboot, n.body.charge = False, 0.0, max(0.4, n.body.charge)
                    n.mind.feel("surprise", 0.9, None, "I was nowhere, and now I'm here", None, now)
                    AP.hist(n, now, "head mended; woke again")
            n.retune()
            n.body._mirror()
            AP.repaired(self.mgr, n, slot, was, self.s.player.id, now)
            self.m.rebuilt(n)
        else:
            a = j["ref"].split(":")
            it = self.s.player.inv.slots[int(a[1])]
            P.refresh(it)
            self.s.push_inventory()

    # ------------------------------------------------------------------ the recycler
    def racked(self, key):
        """The heads on its racks: who, how long they have."""
        e = self.entry(key)
        out = []
        now = self.mgr.now()
        st = self.state(key, "recycler")
        k = self.markup(key)
        for a in e.get("anchors", ()) if e else ():
            if a["k"] != "amount" or a.get("mk") not in MC.KINDS:
                continue
            f = self.m.fix.get(tuple(a["p"]))
            aid = (f or {}).get("aid")
            sm = self.mgr.index.get(aid) if aid else None
            if not sm or not sm.get("alive"):
                continue
            d = self.mgr.active[aid].d if aid in self.mgr.active else self.mgr.load_record(aid)
            if not d:
                continue
            h = d["android"]["parts"]["head"]
            m = K.model(d["android"]["cls"], d["android"]["mdl"])
            left = max(0.0, (st["doom"].get(aid, now + DAY) - now) / DAY)
            out.append({"id": aid, "name": d["first"], "cls": d["android"]["cls"], "label": K.CLASS[d["android"]["cls"]]["label"], "model": m["name"], "made": d["android"]["made"],
                        "look": P.look(h), "q": h["q"], "price": round(P.value(h) * 0.7 * k), "days": round(left, 1), "story": (d.get("backstory") or "")[:220],
                        "dark": bool((d.get("body") or {}).get("charge", 1.0) <= 0.01 or d["android"].get("off") or h["q"] <= 0)})
        return out

    def yard(self, key):
        """What is in its bins and heaps, as a list with prices."""
        e = self.entry(key)
        out = []
        k = self.markup(key)
        for a in e.get("anchors", ()) if e else ():
            if a["k"] != "amount" or a.get("mk") not in ("limb_bin", "limb_heap", "body_stand"):
                continue
            c = tuple(a["p"])
            t = self.s.world.get_tile(*c)
            if not t or not t.get("bin"):
                continue
            for i, it in enumerate(t["inv"]):
                if it and it.get("k") == PART and P.ok(it.get("ap")):
                    q = it["ap"]
                    out.append({"ref": "%d:%d:%d:%d" % (c + (i,)), "name": P.name(q), "slot": q["s"], "cls": q["c"], "q": q["q"], "look": it.get("look") or P.look(q),
                                "price": max(2, round(P.value(q) * 0.75 * k))})
        out.sort(key=lambda r: (SLOTS.index(r["slot"]), r["cls"], -r["q"]))
        return out[:120]

    def take(self, conn, msg):
        """Bought off the rack or out of a bin."""
        key = self.open["key"]
        if msg.get("id"):
            r = next((x for x in self.racked(key) if x["id"] == msg["id"]), None)
            n = (self.m.person(msg["id"]) or self.m.bring(msg["id"])) if r else None
            if n is None or not self.pay(conn, r["price"]):
                return
            self.state(key, "recycler")["doom"].pop(n.id, None)
            p = self.s.player
            self.m.set_owner(n, p.id, "bought off the rack by %s" % p.name)
            n.pos = [p.pos[0], p.pos[1] + 1.0, p.pos[2]]            # (handed over the counter)
            if not self.m.pick_up(conn, n, willing=True):
                self.m.unmount(n)
                self.m.put(n, [p.pos[0], p.pos[1] + 0.6, p.pos[2]], how="placed", by=p.id)
            n.mind.feel("joy", 0.9, p.id, "%s took me off the rack before the day on my tag" % p.name, None, self.mgr.now())
            n.mind.adjust(p.id, like=0.35, trust=0.35)
            AP.say(self.mgr, n, "bought", force=True, who=p.name)
        elif msg.get("ref"):
            r = next((x for x in self.yard(key) if x["ref"] == msg["ref"]), None)
            if r is None or not self.pay(conn, r["price"]):
                return
            x, y, z, i = (int(v) for v in r["ref"].split(":"))
            t = self.s.world.get_tile(x, y, z)
            it, t["inv"][i] = t["inv"][i], None
            self.s.world.update_tile(x, y, z, t)
            self.m.bin_seen((x, y, z), t)
            self.hand(conn, it)
        self.send()

    def sell(self, conn, msg):
        """Weighed and paid for.  Somebody's head is weighed like anything else."""
        ref = str(msg.get("ref") or "")
        p = self.s.player
        r = next((x for x in self.found(sell=True) if x["ref"] == ref), None)
        if r is None:
            return
        key = self.open["key"]
        e = self.entry(key)
        if ref.startswith("i:"):
            it = p.inv.take_slot(int(ref.split(":")[1]))
            self.stash(e, it)
        else:
            n = self.mgr.active.get(ref.split(":")[1])
            if n is None:
                return
            now = self.mgr.now()
            willing = AP.VANITY.get(n.ad["cls"], .3) < 0.1
            n.mind.feel("fear", 0.8 * (1.3 - n.stats.get("courage", .5)), p.id, "%s sold me by weight" % p.name, None, now)
            n.mind.feel("sadness", 0.8, p.id, "%s sold me" % p.name, None, now)
            n.mind.adjust(p.id, like=-0.6 if not willing else -0.1, trust=-0.8 if not willing else -0.2)
            n.mind.remember(now, "sold", "%s sold me to the recyclers for %d" % (p.name, r["sell"]), p.id, None, -1.0, 1.0, tags=["android", "violation"])
            AP.hist(n, now, "sold to a recycler by %s" % p.name)
            AP.say(self.mgr, n, "beg_off" if n.stats.get("courage", .5) < .6 else "defiant", force=True, part="head")
            BD.given_up(n, "shop:" + key, now)                          # (that is over: bond.py)
            n.ad["own"] = "shop:" + key
            n.ad.pop("stolen", None)
            t = n.part("torso")
            if t is not None:
                self.m.take_off(n, "torso", None, True, quiet=True)
                self.stash(e, P.item(t))
            for lst in (p.inv.slots, p.grid):
                for i, it in enumerate(lst):
                    if it and it.get("aid") == n.id:
                        lst[i] = None
            self.shelve(e, n)
        p.wallet = round(p.wallet + r["sell"], 2)
        self.s.push_inventory(conn)
        self.m.notify(conn, "%d credits. They don't write you a receipt." % r["sell"], "item")
        self.send()

    def stash(self, e, it):
        """A part into one of the yard's bins (or on the floor of it)."""
        for a in e.get("anchors", ()) if e else ():
            if a["k"] == "amount" and a.get("mk") in (("body_stand", "limb_heap") if it["ap"]["s"] == "torso" else ("limb_bin", "limb_heap")):
                t = self.s.world.get_tile(*a["p"])
                if t and t.get("bin") and None in t["inv"]:
                    t["inv"][t["inv"].index(None)] = it
                    self.s.world.update_tile(a["p"][0], a["p"][1], a["p"][2], t)
                    self.m.bin_seen(a["p"], t)
                    return True
        return False

    def shelve(self, e, n):
        """A head onto a free rack - or the floor beside it, if they are full."""
        for a in e.get("anchors", ()) if e else ():
            if a["k"] == "amount" and a.get("mk") == "android_rack":
                f = self.m.fix.get(tuple(a["p"])) or {}
                if not f.get("aid") and not self.m.mount(n, a["p"]):
                    self.state(e["key"], "recycler")["doom"][n.id] = round(self.mgr.now() + DAY * self.mgr.rng.uniform(*PRESS_DAYS), 1)
                    return True
        o = self.open["pos"] if self.open else n.pos
        self.m.put(n, [o[0] + 0.5, o[1] + 1.1, o[2] + 1.2], how="dropped")
        return False

    def press(self, conn, msg):
        """Into the press: metal out.  If there is somebody in it, there was."""
        ref = str(msg.get("ref") or "")
        p = self.s.player
        r = next((x for x in self.found(sell=True) if x["ref"] == ref), None)
        if r is None:
            return
        pos = [self.open["pos"][0] + 0.5, self.open["pos"][1] + 1.0, self.open["pos"][2] + 0.5]
        if ref.startswith("i:"):
            p.inv.take_slot(int(ref.split(":")[1]))
        else:
            n = self.mgr.active.get(ref.split(":")[1])
            if n is None:
                return
            if not n.body.unconscious and not msg.get("sure"):
                AP.say(self.mgr, n, "beg_off", force=True, part="head")
                n.mind.feel("fear", 1.0, p.id, "I'm in front of the press", None, self.mgr.now())
                self.m.menu._begged(n, "press", self.mgr.now())
                self.s.send(conn, {"t": "andw_sure", "ref": ref, "name": n.d["first"]})
                return
            if n.id in p.party:
                p.party.remove(n.id)
            self.mgr.witness(n.pos, "cruelty", p.id, n.id)
        ops = self.m.devices.ops
        if ops.on.get(tuple(self.open["pos"])):
            return self.m.notify(conn, "It is still busy with the last one.")
        somebody = None if ref.startswith("i:") else n

        def crush():
            ops.show(look=r.get("look"), body=r.get("body"), alive=bool(r.get("alive")), slot=r.get("slot"), nm=r.get("name"))
            if somebody is not None:
                self.m.unmake(somebody, "put through a press by %s" % p.name, p.id)
            for k, c in r["scrap"]:
                self.m.devices.give(conn, I.make(k, c))
            self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "press", "id": None, "pos": pos, "k": 1.0})
        if ops.slow:
            ops.at(tuple(int(v) for v in self.open["pos"]), "recycler_press", "crush", crush, by=p.id)
        else:
            crush()
        self.mgr.hear_noise(pos, 0.9, "work", p.id)
        self.s.push_inventory(conn)
        self.send()

    # ------------------------------------------------------------------ time
    def step(self, dt):
        now = self.mgr.now()
        for j in list(self.jobs):
            if now >= j["end"]:
                self.jobs.remove(j)
                try:
                    self._finish(j)
                except Exception:
                    errors.report("androids: a repair")
                if self.open:
                    self.send()
        self.t += dt
        if self.t < 4.0:
            return
        self.t = 0.0
        if self.open:
            p = self.s.player
            if math.dist(p.pos, self.open["pos"]) > 8.0:
                self.open = None
                self.s.app.broadcast({"t": "andw_close"})
        self._doom(now)

    def _doom(self, now):
        """The day on somebody's tag comes round: the rack is emptied into the press, and what came in overnight goes on it."""
        for key, st in self.f.items():
            if st.get("kind") != "recycler":
                continue
            for aid, t in list(st["doom"].items()):
                sm = self.mgr.index.get(aid)
                if sm is None or not sm.get("alive") or sm.get("carrier"):
                    st["doom"].pop(aid, None)
                    continue
                if now < t:
                    n = self.mgr.active.get(aid)
                    if n is not None and t - now < 60.0 and self.mgr.rng.random() < 0.3:
                        AP.say(self.mgr, n, "rack", force=True)
                    continue
                st["doom"].pop(aid, None)
                self._pressed(key, aid, now)
                break                                          # (one at a time: the press is a slow machine)

    def _pressed(self, key, aid, now):
        n = self.mgr.active.get(aid)
        e = self.entry(key)
        at = None
        works = self.m.plants.all.get(key)
        if works is not None:
            # (no press on the counter here: back through the wall, on to the belt with the rest)
            if n is not None:
                at = (n.ad.get("at") or {}).get("p")
                AP.say(self.mgr, n, "beg_off", force=True, part="head")
                self.m.unmount(n)
            else:
                d = self.mgr.load_record(aid) or {"android": {}}
                at = (d["android"].get("at") or {}).get("p")
                d["android"]["at"] = None
                self.mgr._write(d) if d.get("id") else None
                f = self.m.fix.get(tuple(at or ()))
                if f:
                    f["aid"] = None
            works.hand_in(aid=aid, by="shop", at="back")
            if e is not None and at:
                from . import populate
                populate.rack_one(self.m, self.town_of(e), e, at, self.mgr.rng, now)
            return
        if n is not None:
            at = (n.ad.get("at") or {}).get("p")
            AP.say(self.mgr, n, "beg_off", force=True, part="head")
            self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "press", "id": aid, "pos": [round(v, 2) for v in n.pos], "k": 1.0})
            self.m.unmake(n, "put through the press")
        else:
            d = self.mgr.load_record(aid)
            if d is None:
                return
            at = (d["android"].get("at") or {}).get("p")
            d["state"] = "dead"
            d.setdefault("body", {}).update({"alive": False, "cause_of_death": "put through the press"})
            self.mgr.index[aid].update({"alive": False, "state": "dead", "corpse": None})
            self.m.ids.discard(aid)
            self.mgr._write(d)
            f = self.m.fix.get(tuple(at or ()))
            if f:
                f["aid"] = None
        if e is not None and at:
            from . import populate
            populate.rack_one(self.m, self.town_of(e), e, at, self.mgr.rng, now)

    # ------------------------------------------------------------------ bins filled as their chunk comes in
    def on_chunk(self, ch):
        """The bins, rails and heaps of a building in this chunk: filled once, the same way every time until somebody changes one."""
        reg = self.s.townreg
        x0, z0 = ch.cx * 16, ch.cz * 16
        keys = set()
        for gx in (x0 // 32, (x0 + 15) // 32):
            for gz in (z0 // 32, (z0 + 15) // 32):
                keys.update(reg.grid.get((gx, gz), ()))
        for key in keys:
            e = reg.by_key.get(key)
            if not e or e.get("status") != "built" or e["x0"] > x0 + 15 or e["x1"] < x0 or e["z0"] > z0 + 15 or e["z1"] < z0:
                continue
            for a in e.get("anchors", ()):
                if a["k"] != "amount" or a.get("mk") not in ("limb_bin", "limb_heap", "body_stand"):
                    continue
                x, y, z = (int(v) for v in a["p"])
                if x >> 4 != ch.cx or z >> 4 != ch.cz:
                    continue
                self.fill(e, a, (x, y, z))

    def fill(self, e, a, c):
        w = self.s.world
        bid = w.get(*c)
        if bid != B.bid(a["mk"]):
            return
        t = w.get_tile(*c)
        if t and t.get("filled"):
            self.m.bin_seen(c, t)
            return
        town = self.town_of(e)
        rng = random.Random(hash64(self.s.seed, "bin", c[0], c[1], c[2]))
        fac = self.kind_of(e) == "factory"
        wealth = float(town.get("wealth", 0.4))
        n = B.CONTAINER[bid]
        inv = [None] * n
        if a["mk"] == "body_stand":
            k = 1 if rng.random() < 0.9 else 0
        else:
            k = int(n * rng.uniform(0.45, 0.95)) if not fac else int(n * rng.uniform(0.4, 0.75))
        for i in range(k):
            if fac:
                q = self.new_part(rng, "torso" if a["mk"] == "body_stand" else rng.choice(LIMBS))
            else:
                q = MK.loose_part(rng, "torso" if a["mk"] == "body_stand" or (a["mk"] == "limb_heap" and rng.random() < 0.12) else rng.choice(LIMBS), wealth=wealth * 0.7, year=2020)
            inv[i] = P.item(q)
        if a["mk"] == "limb_heap" and rng.random() < 0.5:
            inv[-1] = I.make(rng.choice(("scrap_metal", "wire", "gear", "servo_core")), rng.randint(1, 4))
        t = {"type": "chest", "bin": a["mk"], "inv": inv, "owner": e.get("owner"), "plot": e["key"], "f": w.get_meta(*c) & 3, "filled": 1}
        w.set(c[0], c[1], c[2], bid, w.get_meta(*c), ("androids", None), tile=t)
        self.m.bin_seen(c, t)

    def new_part(self, rng, slot):
        from . import genome as AG
        cls = rng.choice(("basic", "basic", "fembot", "fembot", "nandroid", "labor"))
        i = rng.randrange(K.N_MODELS)
        return P.make(cls, i, slot, 5 if rng.random() < 0.8 else 4, AG.pattern(AG.cast(rng, cls, i)), "%s20-%04d" % (MK.initials(K.model(cls, i)["maker"]), rng.randint(1, 9999)), 2020)

    # ------------------------------------------------------------------ messages
    def on_message(self, conn, msg):
        t = msg.get("t")
        if t == "andw_close":
            self.open = None
            if (self.s.player.open or {}).get("kind") == "works":
                self.s.player.open = None
            return True
        if not self.open or not self.s.player.body.alive or math.dist(self.s.player.pos, self.open["pos"]) > 8.0:
            return True
        if t == "andw_look":
            self.send(conn)
        elif self.open["kind"] == "factory":
            if t == "andw_buy":
                self.buy(conn, msg.get("id"), msg.get("name"))
            elif t == "andw_order":
                self.order(conn, msg)
            elif t == "andw_part":
                self.part(conn, msg)
            elif t == "andw_repair":
                self.repair(conn, msg)
        else:
            if t == "andw_take":
                self.take(conn, msg)
            elif t == "andw_sell":
                self.sell(conn, msg)
            elif t == "andw_press":
                self.press(conn, msg)
        return True


class _Phen:
    """Just enough of a person for menu.traits (a record that is nobody yet)."""

    def __init__(self, d):
        self.d, self.phen = d, d.get("phen") or {}


__all__ = ["Works", "clamp", "Q_NAMES", "SLOT_NAMES"]
