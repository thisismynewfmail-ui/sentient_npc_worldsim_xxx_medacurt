"""The android window: what a player sees and can do of one (right-click it, or right-click at nothing with its head in hand).

The server sends the whole state (`state`): who it is, how it is, what it thinks of each part it has on, what it carries, what can be
done.  The browser (web/js/android/panel.js) draws it and sends back:

    {"t": "android_op", "id", "op": ...}                     a button
    {"t": "inv", "op": "xfer", "a": "a:<id>:<slot>", "b"}    a part dragged off it - or onto it (sim/interact.py inv_op hands those here)

It always opens: one that is running, fighting, hiding, on the floor, in a machine, switched off, flat, broken.  A hand on one stops it
where it is for as long as the window is open (`show`, `held`) - what it thinks of that is its own - and something said to one in
the dark is answered by the dark, and kept (`dark_heard`): some of them remember it afterwards.

Taking somebody apart is something done to somebody.  One that trusts whoever is asking, or whose governor answers to them, holds
still (persona.consents); any other says no the first time, and what it would mean - and the second time it is done all the same
(`may_strip`): somebody else's is a crime, and one on its feet that has the nerve for it does not leave it at that.  The overseer's
view (F6: an address with ":f6" on the end) asks nobody.
"""
import math

from ..items import items as I
from ..world import blocks as B
from . import HEAD, PART, LIMBS, SLOTS, SLOT_NAMES, is_android
from . import catalog as K
from . import duty as DU
from . import errand as ER
from . import recall as RC
from . import rigs as RG
from . import lines as X
from . import livery as AL
from . import machines as MC
from . import parts as P
from . import persona as AP
from . import pronoun as PN
from . import bond as BD
from . import dark as DK
from . import station as ST
from . import yard as YD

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
        why = None
        if greet:
            self.s.parley.open(conn, n)                        # (everything stands still while the window is open: ai/parley.py)
        if not n.thing and not n.body.unconscious:
            why = mgr.wont_stop_for_player(n)
            br = mgr.brains.get(n.id)
            if why and br is not None and br.current is not None and br.current.group in ("safety", "combat"):
                br.finish(mgr, interrupted=True)               # (a hand on its arm: that stops it, whatever it was in the middle of)
            n.combat = False if n.combat == p.id else n.combat
            mgr.engaged[n.id] = now + 15
        m.open = {"id": n.id, "t": now}
        p.open = {"kind": "android", "id": n.id, "pos": None}
        if (n.ad.get("at") or {}).get("m") == "head_breather" and not n.body.unconscious:
            greet = not m.devices.distracted(n, now) and greet          # (it was counting)
        n.mind.adjust(p.id, familiarity=0.02)
        n.mind.rel_of(p.id)["last"] = now
        if greet and not n.body.unconscious and why:
            AP.say(mgr, n, "held", force=True, who=p.name)
            n.look = ("ent", p.id)
        elif greet and not n.body.unconscious and now - getattr(n, "_greet_t", -99.0) > 20.0:
            n._greet_t = now
            r = n.mind.rel_of(p.id)
            key = "greet_friend" if r.get("familiarity", 0) > 0.3 and r["like"] > 0.1 else "greet_mount" if n.ad.get("at") else "greet_head" if n.thing else \
                {"librarian": "librarian", "cashier": "serve", "barista": "serve", "clerk": "serve"}.get(n.profession, "greet")
            AP.say(mgr, n, key, force=True, who=p.name, town=mgr.town_name(n), place=self.place(n))
            n.look = ("ent", p.id)
        self.sent = None
        self.s.send(conn, dict(self.state(n), t="android_menu"))

    def held(self, n):
        """Has the player a hand on it - is its window open?"""
        op = self.m.open
        return bool(op and op["id"] == n.id)

    def why_dark(self, n):
        """Why nobody answers in there, or None: they do."""
        b = n.body
        if not b.unconscious:
            return None
        if n.part("head")["q"] <= 0:
            return "broken"
        return "off" if n.ad.get("off") else "flat" if b.charge <= 0.01 else "starting"

    DARK = {"broken": "The head is broken. Whoever is in there is in there, and it is dark, until a factory opens it up.",
            "off": "Switched off. The eyes are open.", "flat": "The cell is flat. The eyes are open.", "starting": "[It] has shut [self] down, and is starting up again."}

    def into_the_dark(self, conn, n, text, now):
        """Something said to one that cannot answer.  It is not nothing: it goes in, and may be there when the lights come back."""
        mgr, p = self.mgr, self.s.player
        why = self.why_dark(n)
        mgr._chat_log(n, "you", text)
        if why != "broken":
            L = n.ad.setdefault("dark_heard", [])
            L.append([round(now, 1), p.id, str(text)[:160]])
            del L[:-6]
        say = mgr.rng.choice({"broken": ["(Nothing. A click, somewhere behind the face, that might be the cold.)", "(Nothing.)"],
                              "off": ["(Nothing. Your own face, twice, very small, in [its] eyes.)", "(No answer. [It] is switched off.)", "(Nothing moves.)"],
                              "flat": ["(Nothing. Then the smallest flicker, or your shadow.)", "(No answer. The cell is flat.)"],
                              "starting": ["(A rising hum. Not yet.)", "(One eye finds you, loses you.)"]}[why])
        say = PN.say(say, n)
        mgr._chat_log(n, "sys", say)
        self.s.app.broadcast({"t": "npc_reply", "id": n.id, "text": say, "dark": why, "action": "none", "emotion": None, "rel": mgr.rel_view(n)})
        return True

    def came_back(self, n, now):
        """Awake again: was anybody talking in here?"""
        L = n.ad.pop("dark_heard", None)
        if not L or n.body.unconscious:
            return
        mgr = self.mgr
        t, who, text = L[-1]
        n.mind.remember(now, "chat", "while I was in the dark %s said: \"%s\"" % (mgr.name_of(who), text), who, None, 0.2, 0.7, tags=["android", "player"])
        n.mind.adjust(who, trust=0.04, familiarity=0.04)
        AP.say(mgr, n, "dark_heard", 0.9, force=True, who=mgr.name_of(who), heard=text[:60].rstrip(".!? "))

    def place(self, n):
        at = n.ad.get("at")
        if n.ad.get("rig"):
            return RG.RIGS[n.ad["rig"]]["label"].lower()
        return MC.KINDS.get(at["m"], {}).get("label", "machine").lower() if at else self.mgr.place_desc(n)

    def push(self, n):
        """Something about it has changed: its window, if it is open, at once."""
        if self.held(n):
            self.refresh(force=True)

    def refresh(self, force=False):
        """The open window follows what it shows (twice a second; only when something in it changed)."""
        op = self.m.open
        if not op:
            return
        p = self.s.player
        n = self.mgr.active.get(op["id"])
        far = n is None or (n.ad.get("carried") != p.id and math.dist(n.pos, p.pos) > 7.5 and not op.get("f6"))
        if far or not n.alive:
            self.m.open = None
            if n is not None and n.alive:
                self.let_go(n)
            if (p.open or {}).get("kind") == "android":
                p.open = None
            self.s.app.broadcast({"t": "android_close", "id": op["id"]})
            return
        if not n.thing:
            self.mgr.engaged[n.id] = max(self.mgr.engaged.get(n.id, 0.0), self.mgr.now() + 3.0)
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
        gm = None
        if not n.thing and not b.unconscious:
            from ..ai import gunpoint as GP
            gm = GP.menu(mgr, n)                               # (a weapon on it: what it can be told to do, besides)
        out = {"id": n.id, "name": n.name, "first": n.d["first"], "app": n.appearance(), "cls": ad["cls"], "label": K.CLASS[ad["cls"]]["label"],
               "model": m["name"], "maker": m["maker"], "made": ad["made"], "serial": ad["serial"], "blurb": m["blurb"], "form": n.form(), "gait": b.gait(),
               "thing": n.thing, "carried": ad.get("carried") == p.id, "dark": bool(b.unconscious), "off": bool(ad.get("off")),
               "broken": n.part("head")["q"] <= 0, "charge": round(b.charge, 2), "coolant": round(b.coolant, 2), "leak": b.leak > 0.02, "heat": round(b.heat, 2),
               "glitch": round(b.glitch, 2), "health": round(b.health(), 2), "wired": bool(ad.get("wired")), "mine": ad.get("own") == p.id,
               "owner": AP.owner_words(mgr, ad.get("own")), "gov": round(float(ad.get("gov", 0)), 2), "stolen": bool(ad.get("stolen")),
               "mood": n.mind.mood(), "emotions": n.mind.dominant(4), "rel": mgr.rel_view(n), "feel": [round(v, 2), why], "activity": self.doing(n),
               "thought": n.mind.thoughts[-1][1] if n.mind.thoughts else None, "log": n.d.get("chat_log", [])[-30:], "parts": parts,
               "inv": n.inv.to_json(), "room": n.inv.size if n.part("torso") else 2, "outfit": n.outfit if n.can_wear() else n._hat_only(), "wears": n.can_wear(),
               "why": self.why_dark(n), "dark_say": PN.say(self.DARK.get(self.why_dark(n)) or "", n) or None, "scared": round(n.mind.emotions.get("fear", 0.0), 2),
               "gp": [[k, (gm[1] or {}).get(k) or k.replace("_", " ")] for k in gm[0] if str(k).startswith("gp_")] if gm else [],
               "begged": [k for k, t in (n.__dict__.get("_beg") or {}).items() if now - t < BEG_WINDOW],
               "with": mgr.name_of(ad["carried"]) if ad.get("carried") and ad["carried"] not in (p.id, "box") else None,
               "hist": [h[1] for h in (ad.get("hist") or [])[-6:]], "value": round(sum(P.value(x) for x in (n.part("head"), n.part("torso")) if x)),
               "livery": AL.worn_by(ad)[0], "num": AL.worn_by(ad)[1], "traits": self.traits(n), "story": n.d.get("backstory"), "acts": [[a[0], PN.say(a[1], n)] + a[2:] for a in self.acts(n)], "at": None}
        # what it is there for, how that place stands, and what pulls at it just now (duty.py)
        small = ER.chassis(n) if not n.thing else None
        pl = self.m.places.of(n) if not n.thing and small is None else None
        out["keeps"] = {"name": pl.name(), "state": round(pl.state(now), 2), "role": ad.get("role")} if pl is not None else None
        out["pulls"] = DU.view(n, mgr, 5) if not n.thing and not b.unconscious and small is None else []
        # whose it is and how it stands with that; what it could be put to, and what it would make of each (bond.py, station.py)
        out["bond"] = BD.view(n, mgr, now) if out["mine"] else None
        give = out["mine"] and not n.thing and not b.unconscious and small is None
        out["jobs"] = BD.jobs(n) if give else []
        out["tasks"] = BD.tasks(n, lambda k: DU.able(n, DU.DU[k]) > 0.12) if give else []
        out["doing"] = [o["d"] for o in ad.get("orders") or ()]
        out["she"] = PN.she(n)                                     # (every nandroid, every fembot: pronoun.py)
        out["rig"] = self.m.rigs.view(n)
        out["plant"] = self.m.plants.about(n) if ad.get("pl") else None
        out["kin"] = self.m.kin.shown(n)
        # a yard machine: how its work stands, what it can be asked for (errand.py), and whose it is made of (yard.py)
        note, asks = self.m.errands.view(n)
        out["trade"] = {"k": small, "name": K.model("errand", n.part("torso")["m"])["name"], "does": ER.JOBS[small].du.label, "on": K.CHASSIS[small][4], "note": note, "asks": asks,
                        "ask": (ad.get("ask") or {}).get("fn"), "feel": list(ST.view(n, "c:errand:" + small)), "don": YD.page(n, mgr)} if small and not b.unconscious else None
        if DK.left(n) < 0.97:
            out["left"] = [round(DK.left(n), 2), DK.left_word(DK.left(n))]            # (how much of it there still is: dark.py)
        if at:
            f = self.m.fix.get(tuple(at["p"])) or {}
            out["at"] = {"k": at["m"], "label": MC.KINDS[at["m"]]["label"], "a": MC.art(at["m"]), "days": int(AP.days_since(mgr, at.get("t"), now)),
                         "use": list(ST.view(n, "m:" + at["m"], AP.days_since(mgr, at.get("t"), now))),
                         "note": self.m.devices.note(n, f, now), "dials": self.m.devices.dials(n), "keys": 8 if at["m"] == "head_threnody" else 0,
                         "fn": [[x[0], PN.say(x[1], n)] + list(x[2:]) for x in MC.FUNCTIONS.get(at["m"], ())], "earned": round(self.earned(n, f, now), 1) if at["m"] == "cortex_server" else None}
        return out

    def doing(self, n):
        if n.ad.get("carried") == self.s.player.id:
            return "in your bag" if n.ad.get("dark") else "in your hands"
        if n.ad.get("pl"):
            q = self.m.plants.about(n)
            return q["where"] if q else "in the works"
        if n.ad.get("at"):
            return "fastened into %s" % MC.art(n.ad["at"]["m"])
        if n.ad.get("rig"):
            return "being %s" % RG.RIGS[n.ad["rig"]]["words"]
        if n.form() == "head":
            return "lying there"
        return "unable to move" if n.thing else n.d.get("activity") or "standing by"

    def traits(self, n):
        """How it came out: what is far from its model, in words (its brochure would not have mentioned it)."""
        w = {"risk": ("reckless", "timid"), "neuroticism": ("a worrier", "unshakeable"), "aggression": ("has a temper", "cannot hurt a fly"),
             "empathy": ("feels for everybody", "cold"), "extraversion": ("a talker", "keeps to itself"), "agreeableness": ("sweet-natured", "contrary"),
             "openness": ("curious about everything", "set in [its] ways"), "humor": ("funny", "humourless"), "creativity": ("makes things up", "literal"),
             "conscientiousness": ("exact", "slapdash"), "impulsivity": ("acts first", "deliberate"), "intellect": ("sharp", "slow"),
             "musicality": ("musical", "tone-deaf"), "faith": ("devout", "believes in nothing"), "greed": ("acquisitive", "wants nothing"),
             "romance": ("sentimental", "unsentimental")}
        return [PN.say(w[t][0 if x > 0 else 1], n) for t, x in (n.phen.get("odd") or []) if t in w][:4]

    def acts(self, n):
        """[key, words, kind] of the buttons: "main" ones first."""
        p, ad, b = self.s.player, n.ad, n.body
        mine, near = ad.get("own") == p.id, True
        out = []
        carried = ad.get("carried") == p.id
        if ad.get("pl"):
            return self.m.plants.unit_acts(n)                  # (on a hook or a belt: there is getting it off, or not)
        if ad.get("rig") and self.m.rigs.wearer(n) is not None:
            return self.m.rigs.acts(n)                         # (it is on somebody: there is only talking to it, and having it off them)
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
            out.append(["follow", "Ask if [it] wants to come along", "main"])
        if not n.thing and not mine and ad.get("own") is not None:
            out.append(["take", "Take [im] for yourself", "take"])            # (somebody else's: whether it likes it or not)
        # (the switch is at the back of the neck, whoever they belong to)
        out.append(["power", "Switch On" if ad.get("off") else "Switch Off", "plain"] if not (dark and not ad.get("off")) else ["power", "Try the switch", "plain"])
        if ad.get("own") is None and near:
            out.append(["claim", "Take [im] in", "plain"])
        if mine:
            out.append(["free", "Set Free", "plain"])
        for k, words in (("power_cell", "Fit a power cell"), ("coolant", "Top up the coolant"), ("shell_polish", "Polish the shell"), ("governor_shunt", "Burn out the governor")):
            c = p.inv.count(k)
            if c:
                out.append(["tend:" + k, "%s (%d)" % (words, c), "tend"])
        out += self.m.rigs.acts(n)
        c = self.m.claims.get(n.id)
        if c and self.mgr.now() < c[1] and c[0] in self.mgr.active:
            out.append(["giveback", "Give %s back to %s" % (n.d["first"], self.mgr.name_of(c[0])), "tend"])
        if ad.get("at") and not dark:
            out += [["use:" + b[0], b[1], "use"] + b[2:] for b in self.m.devices.buttons(n)]
        return out

    # ------------------------------------------------------------------ what it does
    def on_message(self, conn, msg):
        t = msg.get("t")
        p = self.s.player
        if t == "android_close":
            n = self.mgr.active.get((self.m.open or {}).get("id"))
            self.m.open = None
            if n is not None and is_android(n):
                self.let_go(n)
            if (p.open or {}).get("kind") == "android":
                p.open = None
            return
        n = self.mgr.active.get(msg.get("id"))
        if n is None or not is_android(n) or not n.alive or not p.body.alive:
            return
        op = str(msg.get("op") or "")
        now = self.mgr.now()
        if msg.get("f6"):
            return self.overseer(conn, n, op, now)
        if not self._near(n):
            return
        if op == "pickup":
            if self.m.pick_up(conn, n):
                self.s.send(conn, {"t": "android_picked", "id": n.id})
        elif op == "putdown":
            self.put_down(conn, n)
        elif op == "rescue":
            self.m.plants.rescue(conn, n)
        elif op == "halt":
            self.m.plants.halt(conn, n)
        elif op == "power":
            self.power(conn, n)
        elif op == "follow":
            self.ask_along(conn, n)
        elif op == "dismiss":
            self.mgr._chat_act(n, "stop_following", conn)
            AP.say(self.mgr, n, "set_down", force=True)
        elif op == "post":
            self.post(conn, n)
        elif op in ("claim", "take"):
            self.take(conn, n)
        elif op.startswith("job:"):
            self.post(conn, n, op[4:])
        elif op.startswith("do:"):
            self.do(conn, n, op[3:], now)
        elif op.startswith("ask:"):
            self.m.errands.ask(conn, n, op[4:], now)
        elif op.startswith("rig:"):
            self.m.rigs.fit(conn, n, op[4:])
        elif op == "giveback":
            RC.give_back(self.m, conn, n)
        elif op == "unrig":
            self.m.rigs.unfit(conn, n)
        elif op.startswith("rigdo:"):
            self.m.rigs.do(conn, n, op[6:], now)
        elif op == "free":
            if n.ad.get("own") == p.id:
                self.m.set_owner(n, None)
                AP.say(self.mgr, n, "freed", force=True, who=p.name)
        elif op.startswith("tend:"):
            self.tend(conn, n, op[5:])
        elif op.startswith("use:"):
            self.use(conn, n, op[4:], msg, now)
        self.refresh(force=True)

    def overseer(self, conn, n, op, now):
        """The buttons of the F6 view: done, from anywhere, and nobody is asked."""
        if op == "power":
            if n.body.unconscious and not n.ad.get("off"):
                op = "mend"                                    # (dark for another reason: that is what is wanted, then)
            else:
                n.ad["off"] = not n.ad.get("off")
                n.body.unconscious, n.body.consciousness = bool(n.ad["off"]), 0.0 if n.ad["off"] else 1.0
                AP.say(self.mgr, n, "off" if n.ad["off"] else "on", force=True)
        if op == "mend":
            for s in SLOTS:
                q = n.part(s)
                if q is not None:
                    was, q["q"], q["hp"] = q["q"], 5, 1.0
                    if was < 5 and not n.body.unconscious:
                        AP.hist(n, now, "%s made as new" % SLOT_NAMES[s])
            n.body.glitch = n.body.heat = n.body.leak = 0.0
            n.body.coolant = 1.0
        if op in ("mend", "charge"):
            n.body.charge, n.body.reboot = 1.0, 0.0
            n.ad["off"] = False
            if n.body.unconscious:
                n.body.unconscious, n.body.consciousness = False, 1.0
                self.came_back(n, now)
            n.retune()
        if op == "window":
            self.show(conn, n)
            self.m.open["f6"] = True                           # (its window, from however far off)
            return
        self.m.look_changed(n)
        self.m._sync(n)
        self.s.send(conn, {"t": "npc_inspect", "data": self.mgr.detail(n.id)})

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
            if n.ad.get("dark_heard"):
                self.came_back(n, now)
        elif n.body.unconscious:
            why = "The head is broken: a factory has to see to it." if n.part("head")["q"] <= 0 else "The cell is flat: it needs a power cell, or a dock." \
                if n.body.charge <= 0.01 else "It is starting itself up again. Give it a moment."
            return self.m.notify(conn, why)
        else:
            if not AP.consents(n, p.id) and not self._begged(n, "power", now, "off"):
                return
            AP.say(mgr, n, "off", force=True)
            ad["off"] = True
            self.crime(n, AP.consents(n, p.id))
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

    def take(self, conn, n):
        """Made yours: a thumb on the plate at the back of its neck until the name on it changes.  Nobody's, or somebody's: it says what it
        thinks of that, once, and then it is done - and from then on it does not run (bond.py)."""
        p, mgr, ad = self.s.player, self.mgr, n.ad
        own, now = ad.get("own"), mgr.now()
        if own == p.id:
            return
        dark = n.body.unconscious
        yes = not dark and AP.will_come(mgr, n, p.id)[0]
        if not (yes or dark or p.gamemode == "creative" or K.CLASS[ad["cls"]]["feel"] < 0.2 and own is None) and not self._begged(n, "take", now, "take_no", "take me away"):
            return
        was_at = (ad.get("at") or {}).get("m")
        n.d["job_was"] = n.d.get("job") or n.d.get("job_was")
        n.d.pop("pod", None)
        if own is None and yes:
            self.m.set_owner(n, p.id, "taken in by %s" % p.name)
            AP.say(mgr, n, "bought", force=True, who=p.name)
            n.mind.adjust(p.id, like=0.12, trust=0.12)
        else:
            self.m.take_over(n, p.id, own, list(n.pos), how="won" if yes and own is not None else None, was_at=was_at)
        n.d["job"] = None
        ad.pop("post", None)
        ad["was"], ad["orders"] = None, []
        if not n.thing and not dark:
            mgr._chat_act(n, "follow", conn)
        self.m.notify(conn, "%s is yours now%s." % (n.d["first"], PN.say(", whether [it] likes it or not", n) if (ad.get("bond") or {}).get("sore", 0) > 0.25 else ""))
        self.m._sync(n)

    def do(self, conn, n, k, now):
        """One thing, now: it is seen to before anything else."""
        mgr, p = self.mgr, self.s.player
        if k not in DU.DU or n.ad.get("own") != p.id or n.thing or n.body.unconscious:
            return
        v = DU.willing(n, mgr, p.id, k)
        if v in ("no", "cant"):
            return AP.say(mgr, n, "r_no" if v == "no" else "r_cant", force=True, **DU.fill(what=DU.DU[k].label, hands=n.body.hands()))
        if n.id in p.party:
            n._pp = (list(p.pos), now - 60.0)
        DU.order(n, mgr, p.id, k, now)
        g, way = BD.grudge(n, mgr, k, now)
        AP.say(mgr, n, "g_" + way if g > 0.45 and way else "r_yes" if v == "yes" else "r_gov", force=True, **DU.fill(what=DU.DU[k].label))

    def post(self, conn, n, role=None):
        """Told to keep a place: it stays about here, day and night, and does what its kind does about a place - or what it is told to be
        there (`role`)."""
        mgr, p = self.mgr, self.s.player
        if n.ad.get("own") != p.id or n.thing:
            return
        if n.id in p.party:
            p.party.remove(n.id)
        n.d["party"] = False
        mgr.index[n.id]["party"] = False
        mgr.engaged[n.id] = 0
        if ER.chassis(n):
            # (a yard machine: it does here what it does anywhere)
            n.ad["post"], n.ad["role"] = [round(v, 2) for v in n.pos] + [round(n.yaw, 2)], "errand"
            n.d["job"] = None
            AP.say(mgr, n, "posted", force=True, place=mgr.place_desc(n))
            return self.m.notify(conn, "%s has its round here now: %s." % (n.d["first"], ER.JOBS[ER.chassis(n)].du.label))
        role = DU.assign(n, mgr, p.id, mgr.now(), role=role if role in dict(BD.JOBS) else None)
        pl = self.m.places.of(n)
        self.m.notify(conn, "%s will look after %s, as the %s." % (n.d["first"], pl.name() if pl is not None else "this place", DU.MK_LABEL(role)))
        return role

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
                return self.m.notify(conn, PN.say("There is nothing left of [its] governor to burn.", n))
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
        BD.treated(n, p.id, {"power_cell": 0.05, "coolant": 0.05, "shell_polish": 0.04 + 0.05 * AP.VANITY.get(n.ad["cls"], .3), "governor_shunt": 0.4}.get(k, 0.03), now, "seen to")
        p.inv.remove(k, 1)
        self.s.push_inventory(conn)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "tend", "id": n.id, "pos": [round(v, 2) for v in n.pos], "k": k})
        self.m._sync(n)
        self.refresh(force=True)

    # ------------------------------------------------------------------ parts
    def _begged(self, n, what, now, key="beg_off", means="take me apart"):
        """Doing something it doesn't want: the first time it says so, and nothing is done; again soon after, it is meant.
        True: go on."""
        bg = n.__dict__.setdefault("_beg", {})
        if now - bg.get(what, -1e9) < BEG_WINDOW:
            bg.pop(what, None)
            return True
        bg[what] = now
        bold = n.stats.get("courage", .5) > 0.62 and n.tags.get("anxious", 0) < 0.3
        AP.say(self.mgr, n, key if key == "take_no" else "defiant" if bold else "beg_off", force=True, part=what if what in ("power",) else SLOT_NAMES.get(what, "part"))
        n.mind.feel("fear", 0.45 * (1.3 - n.stats.get("courage", .5)), self.s.player.id, "%s means to %s" % (self.s.player.name, means), None, now)
        self.m.notify(None, "%s doesn't want you to. (Do it again if you mean it.)" % n.d["first"])
        return False

    def may_strip(self, n, slot, f6=False):
        """May the player take a part off it now?  (go, consent)  Always, in the end: one that minds is asked twice."""
        p, mgr = self.s.player, self.mgr
        now = mgr.now()
        if f6 or p.gamemode == "creative" or n.body.unconscious or AP.consents(n, p.id):
            return True, True
        if not self._begged(n, slot, now):
            return False, False
        if not n.thing:
            self._minds(n, now)
        return True, False

    def _minds(self, n, now):
        """On its feet, and it is being done all the same: what it does about it, once the hand is off it."""
        from ..ai import actions as A
        mgr, p = self.mgr, self.s.player
        courage = n.stats.get("courage", .5)
        n.mind.feel("fear", 0.5 * (1.3 - courage), p.id, "%s took me apart" % p.name, None, now)
        n.mind.feel("anger", 0.3 + 0.3 * courage, p.id, "%s took me apart" % p.name, None, now)
        n.mind.adjust(p.id, like=-0.25, trust=-0.35, fear=0.2)
        if n.ad.get("own") == p.id:
            n._after = ("flinch", now)                         # (it is theirs: it does not run, and it does not strike them)
            return
        fight = n.body.hands() and (courage > 0.6 and n.ad.get("gov", 1.0) < 0.4 or n.profession in ("guard", "soldier") and n.ad.get("own") != p.id)
        n._after = ("fight" if fight else "flee", now)

    def let_go(self, n):
        """The window is shut: the hand is off it."""
        aft = n.__dict__.pop("_after", None)
        mgr, p = self.mgr, self.s.player
        mgr.engaged[n.id] = min(mgr.engaged.get(n.id, 0.0), mgr.now() + (0.2 if aft else 2.5))
        if aft is None or n.thing or n.body.unconscious or mgr.now() - aft[1] > 90.0:
            return
        from ..ai import actions as A
        br = mgr.brains.get(n.id)
        if br is not None and n.body.gait() is not None:
            br.switch(BD.Flinch(who=p.id) if aft[0] == "flinch" else A.Fight(target=p.id) if aft[0] == "fight" else A.Flee(threat=p.id), mgr)

    def strip(self, conn, n, slot, to=None, f6=False):
        """A part dragged off it into the pack.  Taking the head: the head comes away and the body is what is left behind."""
        p, mgr = self.s.player, self.mgr
        if slot not in SLOTS:
            return
        t = n.part("torso")
        if slot == "head":
            if t is None:
                return self.m.pick_up(conn, n) if n.ad.get("carried") != p.id else None
            go, ok = self.may_strip(n, "torso", f6)
            if not go:
                return
            body = self.m.take_off(n, "torso", p.id, ok)
            if body is not None:
                e = self.s.entities.drop(P.item(body), (n.pos[0], n.pos[1] + 0.2, n.pos[2]), (0.0, 0.5, 0.0), owner=None, delay=1.5)
                e.rest = False
                self.crime(n, ok, f6)
            if n.ad.get("carried") != p.id and not (f6 and math.dist(n.pos, p.pos) > 5.0):
                self.m.pick_up(conn, n, willing=ok)
            return
        q = n.part(slot)
        if q is None:
            return
        go, ok = self.may_strip(n, slot, f6)
        if not go:
            return
        part = self.m.take_off(n, slot, p.id, ok)
        if part is None:
            return
        self.crime(n, ok, f6)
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

    def crime(self, n, ok, f6=False):
        own = n.ad.get("own")
        p = self.s.player
        if f6:
            return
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

    def fit(self, conn, n, frm, slot=None, f6=False):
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
            go, ok = self.may_strip(n, slot, f6)
            if not go:
                return
            old = self.m.take_off(n, slot, p.id, ok, quiet=ok)
            self.crime(n, ok, f6)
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
                # (a garment goes on - what was there comes back into the pack; the rest goes into its compartment)
                if n is not None and it and self._near(n) and it["k"].startswith("cloth:") and self.takes_on(n, it.get("slot")) and self.s.interact.xfer(a, "p:%s:%s" % (n.id, it["slot"])):
                    self.s.push_inventory(conn)
                    self.refresh(force=True)
                    return True
                if n is not None and it and self._near(n):
                    self.give(conn, n, i)
                    self.refresh(force=True)
                    return True
            return False
        side = a if a.startswith("a:") else b
        _, nid, slot, via = (side.split(":") + ["", "", ""])[:4]
        f6 = via == "f6"                                       # (from the overseer's view: anywhere, and nobody is asked)
        n = self.mgr.active.get(nid)
        if n is None or not is_android(n) or not f6 and not self._near(n) or not p.body.alive:
            return True
        if op == "quick" and a.startswith("a:"):
            b = None
        if a.startswith("a:"):
            if op == "drop_ref":
                before = [id(x) for x in p.inv.slots]
                self.strip(conn, n, slot, None, f6)
                for i, x in enumerate(p.inv.slots):
                    if x and id(x) not in before and x.get("k") == PART:
                        p.inv.slots[i] = None
                        self.s._throw(x)
                        break
            else:
                self.strip(conn, n, slot, b, f6)
        else:
            self.fit(conn, n, a, slot, f6)
        self.s.push_inventory(conn)
        if f6:
            self.s.send(conn, {"t": "npc_inspect", "data": self.mgr.detail(n.id)})
        self.refresh(force=True)
        return True

    def _near(self, n):
        op = self.m.open or {}
        return n.ad.get("carried") == self.s.player.id or math.dist(n.pos, self.s.player.pos) < 7.0 or bool(op.get("f6") and op.get("id") == n.id)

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

    @staticmethod
    def takes_on(n, slot):
        """Can it have that on?  Anything there is, on a body that is cut like a person's; on any other, what goes on a head."""
        return slot in ("hat", "face") or n.can_wear()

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
        if not at or n.body.unconscious:
            return
        if self.m.devices.use(conn, n, fn, msg, now):
            return                                            # (the second lot of machines: devices.py)
        if fn not in [a for a, _ in MC.FUNCTIONS.get(at["m"], ())]:
            return
        ops = self.m.devices.ops
        if ops.busy(n):
            return self.m.notify(conn, "It is in the middle of something.")
        ops.run(n, fn, lambda: self._use(conn, n, fn, msg, now), arg=str(msg.get("text") or "")[:80] or None, by=self.s.player.id)

    def _use(self, conn, n, fn, msg, now):
        at = n.ad["at"]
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
                return self.m.notify(conn, PN.say("[It] earns for whoever owns [im], and that isn't you.", n))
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
            return self.seen(n, sk)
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
            self.s.push_inventory(conn)
            self.m.devices.give(conn, I.make(key, 1))
            self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "vend", "id": n.id, "pos": [round(v, 2) for v in n.pos], "k": key})
            return AP.say(mgr, n, "vendor", force=True, place=self.place(n))
        if fn == "sing":
            if p.wallet < 1.0 and p.gamemode != "creative":
                return self.m.notify(conn, "You haven't a coin on you.")
            if p.gamemode != "creative":
                p.wallet = round(p.wallet - 1.0, 2)
                self.s.push_inventory(conn)
            return self.sing(n, p.id)

    def seen(self, n, sk):
        """What it has seen from up there."""
        mgr, rng = self.mgr, self.mgr.rng
        said = lambda text: mgr.say(n, X.garble(rng, text, n.body.glitch))
        flat = X.voice(n) == "flat"
        seen = [m for m in n.mind.recall(None, n=12) if m.get("kind") in ("witness", "crime", "seen", "help", "kicked", "death", "fight")]
        if seen and rng.random() < 0.35 + sk * 0.6:
            return said(("Record: %s." if flat else "%s. I had a very good view.") % seen[0]["text"])
        ppl = sorted(((a, w) for a, w in (n.d.get("called") or {}).items()), key=lambda x: -x[1])[:3]
        who = ", ".join(mgr.name_of(a) for a, _ in ppl)
        return said(("Passed: %s." % who if flat else "%s went by. Nobody looked up." % who) if who else ("Nothing to report." if flat else "Moths, mostly."))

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
