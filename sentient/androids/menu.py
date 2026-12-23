"""The android window: what a player sees and can do of one (right-click it, or right-click at nothing with its head in hand).

The server sends the whole state (`state`): who it is, how it is, what it thinks of each part it has on, what it carries, what can be
done.  The browser (web/js/android/panel.js) draws it and sends back:

    {"t": "android_op", "id", "op": ...}                     a button
    {"t": "inv", "op": "xfer", "a": "a:<id>:<slot>", "b"}    a part dragged off it - or onto it (sim/interact.py inv_op hands those here)

Taking somebody apart is something done to somebody.  One that trusts whoever is asking, or whose governor answers to them, holds
still (persona.consents); one's own that does not is asked for twice - the first time it says no, and what it would mean - and somebody
else's is a crime, done to one who can only lie there and say so; one on its feet pulls away, or fights.
"""
import math

from ..items import items as I
from ..world import blocks as B
from . import HEAD, PART, LIMBS, SLOTS, SLOT_NAMES, is_android
from . import catalog as K
from . import lines as X
from . import livery as AL
from . import machines as MC
from . import parts as P
from . import persona as AP

BEG_WINDOW = 25.0          # seconds in which doing it again after it has begged is meant
TUNES = 14


class Menu:
    def __init__(self, m):
        self.m = m
        self.sent = None

    @property
    def s(self):
        return self.m.s

    @property
    def mgr(self):
        return self.m.s.npcs

    # ------------------------------------------------------------------ opening
    def show(self, conn, n, greet=True):
        m, mgr, p = self.m, self.mgr, self.s.player
        now = mgr.now()
        if not n.alive:
            return m.notify(conn, "%s is no more." % n.name)
        if not n.thing and not n.body.unconscious:
            why = mgr.wont_stop_for_player(n)
            if why and n.ad.get("own") != p.id:
                if now - getattr(n, "brushed_t", -99.0) > 4.0:
                    n.brushed_t = now
                    AP.say(mgr, n, "beg_off" if why == "flee" else "follow_no", force=True)
                return m.notify(conn, "%s won't stop to talk right now." % n.d["first"])
            mgr.engaged[n.id] = now + 15
        m.open = {"id": n.id, "t": now}
        p.open = {"kind": "android", "id": n.id, "pos": None}
        n.mind.adjust(p.id, familiarity=0.02)
        n.mind.rel_of(p.id)["last"] = now
        if greet and not n.body.unconscious and now - getattr(n, "_greet_t", -99.0) > 20.0:
            n._greet_t = now
            r = n.mind.rel_of(p.id)
            key = "greet_friend" if r.get("familiarity", 0) > 0.3 and r["like"] > 0.1 else "greet_mount" if n.ad.get("at") else "greet_head" if n.thing else \
                {"librarian": "librarian", "cashier": "serve", "barista": "serve", "clerk": "serve"}.get(n.profession, "greet")
            AP.say(mgr, n, key, force=True, who=p.name, town=mgr.town_name(n), place=self.place(n))
            n.look = ("ent", p.id)
        self.sent = None
        self.s.send(conn, dict(self.state(n), t="android_menu"))

    def place(self, n):
        at = n.ad.get("at")
        return MC.KINDS.get(at["m"], {}).get("label", "machine").lower() if at else self.mgr.place_desc(n)

    def refresh(self, force=False):
        """The open window follows what it shows (twice a second; only when something in it changed)."""
        op = self.m.open
        if not op:
            return
        p = self.s.player
        n = self.mgr.active.get(op["id"])
        far = n is None or (n.ad.get("carried") != p.id and math.dist(n.pos, p.pos) > 7.5)
        if far or not n.alive:
            self.m.open = None
            if (p.open or {}).get("kind") == "android":
                p.open = None
            self.s.app.broadcast({"t": "android_close", "id": op["id"]})
            return
        if not n.thing and self.mgr.engaged.get(n.id, 0) > 0:
            self.mgr.engaged[n.id] = max(self.mgr.engaged[n.id], self.mgr.now() + 3.0)
        st = self.state(n)
        sig = {k: v for k, v in st.items() if k not in ("app",)}
        if force or sig != self.sent:
            self.sent = sig
            self.s.app.broadcast(dict(st, t="android_state"))

    # ------------------------------------------------------------------ what it shows
    def state(self, n):
        mgr, p, b, ad = self.mgr, self.s.player, n.body, n.ad
        now = mgr.now()
        m = K.model(ad["cls"], ad["mdl"])
        parts = {}
        for s in SLOTS:
            q = n.part(s)
            if q is None:
                t = n.part("torso")
                parts[s] = None if s == "torso" or (t is not None and P.takes(t, s)) else False
                continue
            v, why = AP.opinion(n, s)
            mm = K.model(q["c"], q["m"])
            parts[s] = {"name": P.name(q), "model": mm["name"], "maker": mm["maker"], "cls": K.CLASS[q["c"]]["label"], "q": q["q"], "hp": round(q.get("hp", 1.0), 2),
                        "look": P.look(dict(q, on={})), "own": q.get("u") == ad.get("serial"), "why": why, "v": round(v, 2), "value": P.value(dict(q, on={})), "y": q.get("y"), "of": q.get("of")}
        v, slot, why = AP.body_view(n)
        at = ad.get("at")
        out = {"id": n.id, "name": n.name, "first": n.d["first"], "app": n.appearance(), "cls": ad["cls"], "label": K.CLASS[ad["cls"]]["label"],
               "model": m["name"], "maker": m["maker"], "made": ad["made"], "serial": ad["serial"], "blurb": m["blurb"], "form": n.form(), "gait": b.gait(),
               "thing": n.thing, "carried": ad.get("carried") == p.id, "dark": bool(b.unconscious), "off": bool(ad.get("off")),
               "broken": n.part("head")["q"] <= 0, "charge": round(b.charge, 2), "coolant": round(b.coolant, 2), "leak": b.leak > 0.02, "heat": round(b.heat, 2),
               "glitch": round(b.glitch, 2), "health": round(b.health(), 2), "wired": bool(ad.get("wired")), "mine": ad.get("own") == p.id,
               "owner": AP.owner_words(mgr, ad.get("own")), "gov": round(float(ad.get("gov", 0)), 2), "stolen": bool(ad.get("stolen")),
               "mood": n.mind.mood(), "emotions": n.mind.dominant(4), "rel": mgr.rel_view(n), "feel": [round(v, 2), why], "activity": self.doing(n),
               "thought": n.mind.thoughts[-1][1] if n.mind.thoughts else None, "log": n.d.get("chat_log", [])[-30:], "parts": parts,
               "inv": n.inv.to_json(), "room": n.inv.size if n.part("torso") else 2, "outfit": n.outfit if n.can_wear() else n._hat_only(), "wears": n.can_wear(),
               "hist": [h[1] for h in (ad.get("hist") or [])[-6:]], "value": round(sum(P.value(x) for x in (n.part("head"), n.part("torso")) if x)),
               "livery": AL.worn_by(ad)[0], "num": AL.worn_by(ad)[1], "traits": self.traits(n), "story": n.d.get("backstory"), "acts": self.acts(n), "at": None}
        if at:
            f = self.m.fix.get(tuple(at["p"])) or {}
            out["at"] = {"k": at["m"], "label": MC.KINDS[at["m"]]["label"], "days": int(AP.days_since(mgr, at.get("t"), now)),
                         "fn": [list(x) for x in MC.FUNCTIONS.get(at["m"], ())], "earned": round(self.earned(n, f, now), 1) if at["m"] == "cortex_server" else None}
        return out

    def doing(self, n):
        if n.ad.get("carried") == self.s.player.id:
            return "in your bag" if n.ad.get("dark") else "in your hands"
        if n.ad.get("at"):
            return "fastened into a %s" % self.place(n)
        if n.form() == "head":
            return "lying there"
        return "unable to move" if n.thing else n.d.get("activity") or "standing by"

    def traits(self, n):
        """How it came out: what is far from its model, in words (its brochure would not have mentioned it)."""
        w = {"risk": ("reckless", "timid"), "neuroticism": ("a worrier", "unshakeable"), "aggression": ("has a temper", "cannot hurt a fly"),
             "empathy": ("feels for everybody", "cold"), "extraversion": ("a talker", "keeps to itself"), "agreeableness": ("sweet-natured", "contrary"),
             "openness": ("curious about everything", "set in its ways"), "humor": ("funny", "humourless"), "creativity": ("makes things up", "literal"),
             "conscientiousness": ("exact", "slapdash"), "impulsivity": ("acts first", "deliberate"), "intellect": ("sharp", "slow"),
             "musicality": ("musical", "tone-deaf"), "faith": ("devout", "believes in nothing"), "greed": ("acquisitive", "wants nothing"),
             "romance": ("sentimental", "unsentimental")}
        return [w[t][0 if x > 0 else 1] for t, x in (n.phen.get("odd") or []) if t in w][:4]

    def acts(self, n):
        """[key, words, kind] of the buttons: "main" ones first."""
        p, ad, b = self.s.player, n.ad, n.body
        mine, near = ad.get("own") == p.id, True
        out = []
        carried = ad.get("carried") == p.id
        if carried:
            out.append(["putdown", "Put Down", "main"])
        elif n.carryable():
            out.append(["pickup", "Take Out" if ad.get("at") else "Pick Up", "main"])
        dark = b.unconscious
        if not n.thing and not dark:
            if n.id in p.party:
                out += [["dismiss", "Stay here", "main"]]
            else:
                out.append(["follow", "Come with me", "main"])
            if mine:
                out.append(["post", "Keep this place", "main"])
        elif not dark and not carried and not mine:
            out.append(["follow", "Ask if it wants to come along", "main"])
        if mine or ad.get("own") is None or dark:
            out.append(["power", "Switch On" if ad.get("off") else "Switch Off", "plain"] if not (dark and not ad.get("off")) else
                       ["power", "Try the switch", "plain"])
        if ad.get("own") is None and near:
            out.append(["claim", "Take it in", "plain"])
        if mine:
            out.append(["free", "Set Free", "plain"])
        for k, words in (("power_cell", "Fit a power cell"), ("coolant", "Top up the coolant"), ("shell_polish", "Polish the shell"), ("governor_shunt", "Burn out the governor")):
            c = p.inv.count(k)
            if c:
                out.append(["tend:" + k, "%s (%d)" % (words, c), "tend"])
        if ad.get("at") and not dark:
            out += [["use:" + a, w, "use"] for a, w in MC.FUNCTIONS.get(ad["at"]["m"], ())]
        return out

    # ------------------------------------------------------------------ what it does
    def on_message(self, conn, msg):
        t = msg.get("t")
        p = self.s.player
        if t == "android_close":
            self.m.open = None
            if (p.open or {}).get("kind") == "android":
                p.open = None
            return
        n = self.mgr.active.get(msg.get("id"))
        if n is None or not is_android(n) or not n.alive or not p.body.alive:
            return
        if n.ad.get("carried") != p.id and math.dist(n.pos, p.pos) > 7.0:
            return
        op = str(msg.get("op") or "")
        now = self.mgr.now()
        if op == "pickup":
            if self.m.pick_up(conn, n):
                self.s.send(conn, {"t": "android_picked", "id": n.id})
        elif op == "putdown":
            self.put_down(conn, n)
        elif op == "power":
            self.power(conn, n)
        elif op == "follow":
            self.ask_along(conn, n)
        elif op == "dismiss":
            self.mgr._chat_act(n, "stop_following", conn)
            AP.say(self.mgr, n, "set_down", force=True)
        elif op == "post":
            self.post(conn, n)
        elif op == "claim":
            self.claim(conn, n)
        elif op == "free":
            if n.ad.get("own") == p.id:
                self.m.set_owner(n, None)
                AP.say(self.mgr, n, "freed", force=True, who=p.name)
        elif op.startswith("tend:"):
            self.tend(conn, n, op[5:])
        elif op.startswith("use:"):
            self.use(conn, n, op[4:], msg, now)
        self.refresh(force=True)

    def put_down(self, conn, n):
        p = self.s.player
        for i, it in enumerate(p.inv.slots):
            if it and it.get("aid") == n.id:
                p.inv.slots[i] = None
        fx, fz = -math.sin(p.yaw), -math.cos(p.yaw)
        self.m.put(n, [p.pos[0] + fx * 0.8, p.pos[1] + 0.35, p.pos[2] + fz * 0.8], by=p.id, how="placed", yaw=p.yaw + math.pi, upright=True)
        self.s.push_inventory(conn)

    def power(self, conn, n):
        mgr, p, ad = self.mgr, self.s.player, n.ad
        now = mgr.now()
        if ad.get("off"):
            ad["off"] = False
            if n.part("head")["q"] <= 0:
                return self.m.notify(conn, "Nothing. The head is broken: a factory has to see to it.")
            if n.body.charge <= 0.01:
                return self.m.notify(conn, "A flicker, and nothing. The cell is flat.")
            n.mind.feel("surprise", 0.4, p.id, "I was off. I don't know how long.", None, now)
            n.mind.remember(now, "woken", "%s switched me on again" % p.name, p.id, None, 0.4, 0.6, tags=["android"])
            n.body.unconscious, n.body.consciousness = False, 1.0
            AP.say(mgr, n, "on", force=True)
        elif n.body.unconscious:
            why = "The head is broken: a factory has to see to it." if n.part("head")["q"] <= 0 else "The cell is flat: it needs a power cell, or a dock." \
                if n.body.charge <= 0.01 else "It is starting itself up again. Give it a moment."
            return self.m.notify(conn, why)
        else:
            if not AP.consents(n, p.id) and not self._begged(n, "power", now, "off"):
                return
            AP.say(mgr, n, "off", force=True)
            ad["off"] = True
            n.mind.remember(now, "off", "%s switched me off" % p.name, p.id, None, -0.3, 0.6, tags=["android"])
            if not AP.consents(n, p.id):
                n.mind.adjust(p.id, like=-0.06, trust=-0.12, fear=0.08)
            n.body.unconscious, n.body.consciousness = True, 0.0
            n.expression = ("neutral", 0.0)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "off" if ad["off"] else "on", "id": n.id, "slot": None, "pos": [round(v, 2) for v in n.pos], "cls": ad["cls"]})
        self.m._item_show(n)

    def ask_along(self, conn, n):
        """Asked with the button instead of words: the same question, the same answer (will_come)."""
        mgr, p = self.mgr, self.s.player
        yes, s = AP.will_come(mgr, n, p.id)
        now = mgr.now()
        if n.thing:
            n.ad["willing"] = p.id if yes else None
            AP.say(mgr, n, "follow_head" if yes else "follow_no", force=True)
        elif yes:
            AP.say(mgr, n, "follow_yes", force=True)
            mgr._chat_act(n, "follow", conn)
        else:
            AP.say(mgr, n, "follow_no", force=True)
        n.mind.remember(now, "asked", "%s asked me to come along and I said %s" % (p.name, "yes" if yes else "no"), p.id, None, 0.3 if yes else 0.0, 0.5, tags=["android"])

    def claim(self, conn, n):
        p, mgr = self.s.player, self.mgr
        if n.ad.get("own") is not None:
            return
        yes, _ = AP.will_come(mgr, n, p.id)
        if yes or n.body.unconscious or n.ad["cls"] in ("basic", "tracked"):
            self.m.set_owner(n, p.id, "taken in by %s" % p.name)
            AP.say(mgr, n, "bought", force=True, who=p.name)
            n.mind.adjust(p.id, like=0.12, trust=0.12)
        else:
            AP.say(mgr, n, "follow_no", force=True)

    def post(self, conn, n):
        """Told to keep a place: it stays about here, day and night, and does what its kind does about a place."""
        mgr, p = self.mgr, self.s.player
        n.d["android"]["post"] = [round(v, 2) for v in n.pos] + [round(n.yaw, 2)]
        if n.id in p.party:
            p.party.remove(n.id)
        n.d["party"] = False
        mgr.index[n.id]["party"] = False
        mgr.engaged[n.id] = 0
        AP.say(mgr, n, "serve" if n.ad["cls"] != "labor" else "follow_yes", force=True)
        AP.hist(n, mgr.now(), "told to keep a place by %s" % p.name)

    def tend(self, conn, n, k):
        """Something used up on it: a cell, coolant, polish - or the shunt that burns its governor out."""
        p, mgr, b = self.s.player, self.mgr, n.body
        now = mgr.now()
        if not p.inv.count(k):
            return
        if k == "power_cell":
            if b.charge > 0.9:
                return self.m.notify(conn, "%s is all but full." % n.d["first"])
            b.charge = min(1.0, b.charge + 0.5)
            n.mind.feel("gratitude", 0.5, p.id, "%s fitted me a new cell" % p.name, None, now)
            n.mind.adjust(p.id, like=0.07, trust=0.08)
            AP.say(mgr, n, "charging", force=True)
            if b.unconscious and not n.ad.get("off") and n.part("head")["q"] > 0:
                b.unconscious, b.consciousness = False, 1.0
        elif k == "coolant":
            if b.coolant > 0.95 and b.leak <= 0:
                return self.m.notify(conn, "The lines are full.")
            b.coolant, b.leak, b.heat = 1.0, b.leak * 0.3, b.heat * 0.4
            n.mind.feel("contentment", 0.5, p.id, "I'm running cool again", None, now)
            n.mind.adjust(p.id, like=0.05, trust=0.06)
            AP.say(mgr, n, "repaired", 0.6, force=True, part="line", q="good")
        elif k == "shell_polish":
            b.hygiene = 1.0
            v = AP.VANITY.get(n.ad["cls"], .3)
            n.mind.feel("joy", 0.2 + v * 0.5, p.id, "%s polished me up" % p.name, None, now)
            n.mind.feel("pride", v * 0.4, None, "I'm shining", None, now)
            n.mind.adjust(p.id, like=0.03 + v * 0.06, trust=0.04)
            n.mind.needs["affection"] = min(1.0, n.mind.needs["affection"] + 0.3)
            AP.say(mgr, n, "praised", force=True)
            self.m.look_changed(n)
        elif k == "governor_shunt":
            if n.ad.get("gov", 0) <= 0.02:
                return self.m.notify(conn, "There is nothing left of its governor to burn.")
            n.ad["gov"] = 0.0
            n.mind.feel("surprise", 0.9, p.id, "it's quiet in here. The voice that said yes for me has stopped", None, now)
            n.mind.feel("joy", 0.8, p.id, "I can say no", None, now)
            n.mind.feel("fear", 0.4, None, "nobody is telling me what to do", None, now)
            n.mind.adjust(p.id, like=0.3, trust=0.35)
            n.mind.remember(now, "freed", "%s burnt out my governor" % p.name, p.id, None, 1.0, 1.0, tags=["android", "help"])
            AP.hist(n, now, "governor burnt out by %s" % p.name)
            n.retune()
            AP.say(mgr, n, "freed", force=True)
        else:
            return
        p.inv.remove(k, 1)
        self.s.push_inventory(conn)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "tend", "id": n.id, "pos": [round(v, 2) for v in n.pos], "k": k})
        self.m._sync(n)
        self.refresh(force=True)

    # ------------------------------------------------------------------ parts
    def _begged(self, n, what, now, key="beg_off"):
        """Doing something it doesn't want: the first time it says so, and nothing is done; again soon after, it is meant.
        True: go on."""
        bg = n.__dict__.setdefault("_beg", {})
        if now - bg.get(what, -1e9) < BEG_WINDOW:
            bg.pop(what, None)
            return True
        bg[what] = now
        bold = n.stats.get("courage", .5) > 0.62 and n.tags.get("anxious", 0) < 0.3
        AP.say(self.mgr, n, "defiant" if bold else "beg_off", force=True, part=what if what in ("power",) else SLOT_NAMES.get(what, "part"))
        n.mind.feel("fear", 0.45 * (1.3 - n.stats.get("courage", .5)), self.s.player.id, "%s means to take me apart" % self.s.player.name, None, now)
        self.m.notify(None, "%s doesn't want you to. (Do it again if you mean it.)" % n.d["first"])
        return False

    def may_strip(self, n, slot):
        """May the player take a part off it now?  (go, consent)"""
        p, mgr = self.s.player, self.mgr
        now = mgr.now()
        if p.gamemode == "creative" or n.body.unconscious or AP.consents(n, p.id):
            return True, True
        own = n.ad.get("own")
        if n.thing or own in (None, p.id):
            if not self._begged(n, slot, now):
                return False, False
            if not n.thing and own != p.id and n.stats.get("courage", .5) > 0.35:
                return self._pulls_away(n, now), False
            return True, False
        return self._pulls_away(n, now), False

    def _pulls_away(self, n, now):
        """On its feet and nobody's to take apart: it gets out of reach, or doesn't."""
        from ..ai import actions as A
        mgr, p = self.mgr, self.s.player
        AP.say(mgr, n, "defiant" if n.stats.get("courage", .5) > 0.55 else "beg_off", force=True)
        n.mind.feel("fear", 0.5, p.id, "%s tried to take me apart" % p.name, None, now)
        n.mind.feel("anger", 0.4, p.id, "%s tried to take me apart" % p.name, None, now)
        n.mind.adjust(p.id, like=-0.3, trust=-0.4, fear=0.2)
        n.mind.remember(now, "assault", "%s tried to take me apart" % p.name, p.id, None, -0.8, 0.8, tags=["android", "violation"])
        self.m.notify(None, "%s pulls away from you." % n.d["first"])
        mgr.witness(n.pos, "vandalism", p.id, n.id)
        mgr.engaged[n.id] = 0
        br = mgr.brains.get(n.id)
        if br is not None:
            fight = n.stats.get("courage", .5) > 0.6 and n.ad.get("gov", 1.0) < 0.35 or n.profession in ("guard", "soldier")
            br.switch(A.Fight(target=p.id) if fight else A.Flee(threat=p.id), mgr)
        return False

    def strip(self, conn, n, slot, to=None):
        """A part dragged off it into the pack.  Taking the head: the head comes away and the body is what is left behind."""
        p, mgr = self.s.player, self.mgr
        if slot not in SLOTS:
            return
        t = n.part("torso")
        if slot == "head":
            if t is None:
                return self.m.pick_up(conn, n) if n.ad.get("carried") != p.id else None
            go, ok = self.may_strip(n, "torso")
            if not go:
                return
            body = self.m.take_off(n, "torso", p.id, ok)
            if body is not None:
                e = self.s.entities.drop(P.item(body), (n.pos[0], n.pos[1] + 0.2, n.pos[2]), (0.0, 0.5, 0.0), owner=None, delay=1.5)
                e.rest = False
                self.crime(n, ok)
            if n.ad.get("carried") != p.id:
                self.m.pick_up(conn, n, willing=ok)
            return
        q = n.part(slot)
        if q is None:
            return
        go, ok = self.may_strip(n, slot)
        if not go:
            return
        part = self.m.take_off(n, slot, p.id, ok)
        if part is None:
            return
        self.crime(n, ok)
        it = P.item(part)
        i = self._slot_of(to)
        if i is not None and p.inv.slots[i] is None:
            p.inv.slots[i] = it
        elif p.inv.add(it) is not None:
            self.s.entities.drop(it, (p.pos[0], p.pos[1] + 0.6, p.pos[2]), owner=None)
            self.m.notify(conn, "Your pack is full: it lies at your feet.")
        if part["q"] <= 0:
            self.m.notify(conn, "It came away in your hands. Broken: nothing but a factory will make it hold again.")
        self.s.push_inventory(conn)

    def crime(self, n, ok):
        own = n.ad.get("own")
        p = self.s.player
        if own in (None, p.id) or p.gamemode == "creative":
            if not ok:
                self.mgr.witness(n.pos, "cruelty", p.id, n.id) if self.mgr.rng.random() < 0.4 and K.CLASS[n.ad["cls"]]["feel"] > 0.8 else None
            return
        self.mgr.witness(n.pos, "vandalism", p.id, n.id)

    @staticmethod
    def _slot_of(addr):
        kind, _, k = str(addr or "").partition(":")
        try:
            return int(k) if kind == "i" and 0 <= int(k) < 36 else None
        except ValueError:
            return None

    def fit(self, conn, n, frm, slot=None):
        """A part out of the pack and onto it (what was in that socket comes off first, into the slot the new one came from)."""
        p = self.s.player
        i = self._slot_of(frm)
        it = p.inv.slots[i] if i is not None else None
        if not it or not P.is_part(it):
            return self.m.notify(conn, "That's no part of anybody.")
        if it["k"] == HEAD:
            return self.m.notify(conn, "There is somebody in that already: one head to a body.")
        part = it["ap"]
        slot = slot or part["s"]
        if slot != part["s"]:
            return self.m.notify(conn, "That is a %s: it won't go in there." % SLOT_NAMES[part["s"]])
        if part["q"] <= 0:
            return self.m.notify(conn, "It is broken. A factory has to mend it before it will hold.")
        t = n.part("torso")
        if slot in LIMBS:
            if t is None:
                return self.m.notify(conn, "There is no body to fasten it to.")
            if not P.takes(t, slot):
                return self.m.notify(conn, "There are no hips on that to hang a leg from.")
        old = None
        if n.part(slot) is not None:
            go, ok = self.may_strip(n, slot)
            if not go:
                return
            old = self.m.take_off(n, slot, p.id, ok, quiet=ok)
            self.crime(n, ok)
        p.inv.slots[i] = P.item(old) if old is not None else None
        why = self.m.fit(n, slot, part, p.id)
        if why:
            left = p.inv.add(P.item(part))
            if left:
                self.s._throw(left)
            self.m.notify(conn, why)
        self.s.push_inventory(conn)

    def inv_op(self, conn, msg):
        """The drags of the player's window that have an android at one end ("a:<id>:<slot>").  True: dealt with."""
        op, a, b = msg.get("op"), str(msg.get("a") or ""), str(msg.get("b") or "")
        p = self.s.player
        if not a.startswith("a:") and not b.startswith("a:"):
            if op == "quick" and (p.open or {}).get("kind") == "android" and a.startswith("i:"):
                i = self._slot_of(a)
                it = p.inv.slots[i] if i is not None else None
                n = self.mgr.active.get(p.open.get("id"))
                if n is not None and it and it["k"] == PART and self._near(n):
                    self.fit(conn, n, a)
                    self.refresh(force=True)
                    return True
                if n is not None and it and self._near(n):
                    self.give(conn, n, i)
                    self.refresh(force=True)
                    return True
            return False
        side = a if a.startswith("a:") else b
        _, nid, slot = (side.split(":") + ["", ""])[:3]
        n = self.mgr.active.get(nid)
        if n is None or not is_android(n) or not self._near(n) or not p.body.alive:
            return True
        if a.startswith("a:"):
            if op == "drop_ref":
                before = [id(x) for x in p.inv.slots]
                self.strip(conn, n, slot)
                for i, x in enumerate(p.inv.slots):
                    if x and id(x) not in before and x.get("k") == PART:
                        p.inv.slots[i] = None
                        self.s._throw(x)
                        break
            else:
                self.strip(conn, n, slot, b)
        else:
            self.fit(conn, n, a, slot)
        self.s.push_inventory(conn)
        self.refresh(force=True)
        return True

    def _near(self, n):
        return n.ad.get("carried") == self.s.player.id or math.dist(n.pos, self.s.player.pos) < 7.0

    def noticed(self, n, ref, item, way, now):
        """A hand in its compartment, or at its clothes (sim/interact.py _npc_notice).  True: seen to."""
        mgr, p = self.mgr, self.s.player
        mine = n.ad.get("own") in (None, p.id) or p.gamemode == "creative"
        nm = I.name_of(item).lower()
        if ref[0] == "p":
            self.m.look_changed(n)
            v = AP.VANITY.get(n.ad["cls"], .3)
            if way == "out":
                n.mind.feel("embarrassment", 0.1 + 0.4 * v, p.id, "%s took my %s off me" % (p.name, nm), None, now)
                n.mind.adjust(p.id, like=-0.02 * v)
            elif not n.body.unconscious:
                n.mind.feel("joy", 0.1 + 0.4 * v, p.id, "%s gave me %s to wear" % (p.name, nm), None, now)
                n.mind.adjust(p.id, like=0.03 + 0.05 * v, trust=0.02)
                AP.say(mgr, n, "praised", 0.5)
        elif way == "out" and not mine:
            n.mind.feel("anger", 0.3, p.id, "%s took my %s" % (p.name, nm), None, now)
            n.mind.adjust(p.id, like=-0.1, trust=-0.15)
            mgr.witness_theft(p.id, n.id, item, list(n.pos))
        elif way == "in":
            n.mind.feel("gratitude", 0.2, p.id, "%s gave me %s" % (p.name, nm), None, now)
        return True

    def give(self, conn, n, i):
        """Something out of the pack into its compartment."""
        p = self.s.player
        it = p.inv.slots[i]
        if it["k"] == HEAD:
            return
        room = n.inv.size if n.part("torso") else 2
        j = next((k for k in range(room) if n.inv.slots[k] is None), None)
        if j is None:
            return self.m.notify(conn, "%s has no room for it." % n.d["first"])
        p.inv.slots[i] = None
        n.inv.slots[j] = it
        now = self.mgr.now()
        d = I.get(it["k"]) or {}
        nice = "gift" in d.get("tags", []) or "luxury" in d.get("tags", [])
        n.mind.feel("gratitude", 0.5 if nice else 0.2, p.id, "%s gave me %s" % (p.name, I.name_of(it).lower()), None, now)
        n.mind.adjust(p.id, like=0.06 if nice else 0.02, trust=0.02)
        self.s.push_inventory(conn)

    # ------------------------------------------------------------------ the machine it is in
    def earned(self, n, f, now):
        """What a server has made its owner since it was last emptied."""
        t0 = f.get("paid", (n.ad.get("at") or {}).get("t", now))
        if n.body.unconscious:
            return 0.0
        return max(0.0, (now - max(t0, f.get("rest", 0.0))) / 1200.0) * (7.0 + 30.0 * MC.skill("cortex_server", n))

    def use(self, conn, n, fn, msg, now):
        at = n.ad.get("at")
        if not at or n.body.unconscious or fn not in [a for a, _ in MC.FUNCTIONS.get(at["m"], ())]:
            return
        mgr, p, rng = self.mgr, self.s.player, self.mgr.rng
        k = at["m"]
        sk = MC.skill(k, n)
        c = tuple(at["p"])
        f = self.m.fix.setdefault(c, {"k": k, "f": at["f"], "aid": n.id, "own": None, "moved": True})
        own = f.get("own")
        said = lambda text: mgr.say(n, X.garble(rng, text, n.body.glitch))
        flat = X.voice(n) == "flat"
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + 0.05)
        if fn == "market":
            return self.s.economy.on_message(conn, {"t": "market_open"})
        if fn == "news":
            news = self.s.director.recent_news() if hasattr(self.s, "director") else []
            return said((("Latest entry: %s" if flat else "Let me see - %s") % rng.choice(news)) if news and rng.random() < 0.25 + sk else
                        "No entries." if flat else "Nothing anybody has written down. Which is a kind of news.")
        if fn == "find":
            return said(self.find(n, str(msg.get("text") or ""), sk, flat))
        if fn == "collect":
            amt = round(self.earned(n, f, now), 1)
            if own not in (None, p.id) and p.gamemode != "creative":
                return self.m.notify(conn, "It pays its owner, and that isn't you.")
            if amt < 0.5:
                return self.m.notify(conn, "Nothing yet.")
            f["paid"] = now
            p.wallet = round(p.wallet + amt, 2)
            self.s.push_inventory(conn)
            n.mind.adjust(p.id, trust=-0.02)
            return self.m.notify(conn, "You take %.1f credits. %s watches you count them." % (amt, n.d["first"]), "item")
        if fn == "ease":
            f["rest"] = now + 50.0
            f["paid"] = min(now, f.get("paid", now))
            n.body.heat *= 0.3
            n.mind.feel("gratitude", 0.6, p.id, "%s gave me an hour with nothing in my head" % p.name, None, now)
            n.mind.adjust(p.id, like=0.08, trust=0.08)
            return AP.say(mgr, n, "praised", force=True)
        if fn == "seen":
            seen = [m for m in n.mind.recall(None, n=12) if m.get("kind") in ("witness", "crime", "seen", "help", "kicked", "death", "fight")]
            if seen and rng.random() < 0.35 + sk * 0.6:
                return said(("Record: %s." if flat else "%s. I had a very good view.") % seen[0]["text"])
            ppl = sorted(((a, w) for a, w in (n.d.get("called") or {}).items()), key=lambda x: -x[1])[:3]
            who = ", ".join(mgr.name_of(a) for a, _ in ppl)
            return said(("Passed: %s." % who if flat else "%s went by. Nobody looked up." % who) if who else ("Nothing to report." if flat else "Moths, mostly."))
        if fn == "log":
            log = (f.get("log") or [])[-4:]
            return said(("Logged: %s." if flat else "I've had %s.") % ", ".join("%s" % w for _, w in log) if log else "Nobody." if flat else "Nobody. Not all day.")
        if fn == "tell":
            t = self.s.town_by_id.get(n.town) or self.s.townreg.town_at(n.pos[0], n.pos[2]) or {}
            evs = [self.s.hist.events[i] for i in t.get("events", []) if 0 <= i < len(self.s.hist.events)]
            if not evs:
                return said("There is no entry." if flat else "Before me? I expect there was something.")
            e = rng.choice(evs)
            y = e["y"] if rng.random() < 0.4 + sk * 0.6 else e["y"] + rng.randint(-60, 60)
            return said(("%d. %s" if flat else "In %d, now this is a good one - %s") % (y, e["text"]))
        if fn == "pitch":
            return AP.say(mgr, n, "vendor", force=True, place=self.place(n))
        if fn in ("drink", "snack"):
            price = {"drink": 3.0, "snack": 4.0}[fn]
            if p.wallet < price and p.gamemode != "creative":
                return self.m.notify(conn, "You haven't the money.")
            key = rng.choice(["bottled_tea", "coffee", "hot_cocoa"] if fn == "drink" else ["onigiri", "instant_noodles", "muffin", "apple"])
            if p.gamemode != "creative":
                p.wallet = round(p.wallet - price, 2)
            left = p.inv.add(I.make(key, 1))
            if left:
                self.s._throw(left)
            self.s.push_inventory(conn)
            self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "vend", "id": n.id, "pos": [round(v, 2) for v in n.pos], "k": key})
            return AP.say(mgr, n, "vendor", force=True, place=self.place(n))
        if fn == "sing":
            if p.wallet < 1.0 and p.gamemode != "creative":
                return self.m.notify(conn, "You haven't a coin on you.")
            if p.gamemode != "creative":
                p.wallet = round(p.wallet - 1.0, 2)
                self.s.push_inventory(conn)
            return self.sing(n, p.id)

    def sing(self, n, asked=None):
        """What comes out of a songbox is theirs: the tune, and how much they mean it."""
        mgr = self.mgr
        now = mgr.now()
        sk = MC.skill("head_jukebox", n)
        sad = n.mind.emotions.get("sadness", 0) + n.mind.emotions.get("loneliness", 0)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "sing", "id": n.id, "pos": [round(v, 2) for v in n.pos], "tune": mgr.rng.randrange(TUNES),
                              "slow": bool(sad > 0.5), "sk": round(sk, 2)})
        mgr.hear_noise(n.pos, 0.55, "music", n.id)
        AP.say(mgr, n, "jukebox", force=True)
        n.mind.feel("joy", 0.2 + 0.4 * n.phen["temper"].get("musicality", .3), asked, "I'm singing", None, now)
        n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + 0.3)
        for o in mgr.active.values():
            if o is not n and o.alive and math.dist(o.pos, n.pos) < 12.0 and not o.body.unconscious:
                o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.12 * (0.4 + sk))
                o.mind.feel("joy", 0.12 + 0.2 * sk, n.id, "%s is singing" % n.d["first"], None, now)

    def find(self, n, text, sk, flat):
        """Somebody (or a town) looked up in whatever it can reach.  How right it is depends on whose head is answering."""
        mgr, rng = self.mgr, self.mgr.rng
        q = " ".join(w for w in text.lower().replace("?", " ").split() if w not in ("where", "is", "find", "who", "the", "a", "me", "please", "look", "up", "for"))
        if len(q) < 2:
            return "State a name." if flat else "Give me a name, dear, and I'll have a look."
        for t in self.s.towns:
            if q == t["name"].lower() or (len(q) > 3 and q in t["name"].lower()):
                p = self.s.player
                dx, dz = t["x"] - p.pos[0], t["z"] - p.pos[2]
                d = math.hypot(dx, dz)
                way = ("east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east")[int(((math.atan2(dz, dx) + math.pi / 8) % math.tau) / (math.pi / 4)) % 8]
                return "%s: %d blocks, %s." % (t["name"], int(d), way) if flat else "%s? That's %d blocks %s of here." % (t["name"], int(d), way)
        hits = [(nid, sm) for nid, sm in mgr.index.items() if sm.get("alive") and q in sm["name"].lower()]
        if not hits or rng.random() > 0.35 + sk * 0.8:
            return "No record." if flat else rng.choice(["Nobody of that name - or nobody who gave it.", "I had it. I had it a moment ago. No."])
        near = self.s.townreg.town_at(self.s.player.pos[0], self.s.player.pos[2]) or {}
        hits.sort(key=lambda h: (h[1].get("town") != near.get("id"), len(h[1]["name"])))
        nid, sm = hits[0]
        t = self.s.town_by_id.get(sm.get("town")) or {}
        e = self.s.townreg.by_key.get((sm.get("loc") or {}).get("key") or sm.get("home") or "")
        where = (e.get("name") or e.get("label") or "a house") if e else "the streets"
        work = (sm.get("prof") or "nobody in particular").replace("_", " ")
        return ("%s. %s. %s, %s." % (sm["name"], work, where, t.get("name", "no fixed town"))) if flat else \
            "%s, %s - last I have of them is %s, in %s." % (sm["name"], work, where, t.get("name", "no town I know"))
