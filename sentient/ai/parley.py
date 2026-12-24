"""A word with somebody, while the world holds its breath.

Opening the window on anyone - a stranger, a guard with a drawn sword, somebody running for their life, an android - stops
everything where it is: nobody moves, no blow lands, nothing in the air flies on, the clock stands (sim/session.py _tick
steps this instead of the world).  Only the one who is spoken to lives: they turn to the player, they answer, their face
says what they make of it.  Closing the window lets the world go on - and what was said has its effect then:

  who is against the player   at the opening everybody about is looked over: who is coming for them (fight), on account of the law
                 (law), who is afraid of them (fear).  Each has a heat, 0..1: how set they are on it.
  words          are weighed by what they are - calming, an apology, an explanation, giving oneself up, money, a threat, an insult -
                 and by who hears them: their temper, what they think of the player, what the player has done, whether there
                 is a weapon in the player's hand.  The same thing said again counts for half.  Whoever stands in earshot hears it
                 too, the less the further off, and through a wall not at all.
  at once        what is said has its effect as it is said, with the window still up: whoever hears it thinks the better or the worse of the
                 player from that moment, and it shows on them; the name the player has in the town moves with every word of that kind.
                 Whoever has cooled down (heat under DOWN) lowers the weapon there and then, and calls their friends off; insulted
                 again, they take it back.  Somebody who was only passing the time of day takes offence, or fright; an onlooker who is
                 fond of them says so.  And whoever is pushed too far (heat over ENOUGH) does not wait for the player to be done: they
                 strike, run, or turn their back - and the window shuts from their side.
  the scene      nobody is spoken to alone.  Whoever is in the same thing as they are - the same fight, on their side of it or the other;
                 the same walls going up; the same table, talk or trade - is known to them (scene), and speaks up in the same window
                 (chimes): eggs them on, tells them to let it be, and is listened to.  The player can turn from one to the next without the
                 world going on in between (turn_to).  What they feel over it stays with them for hours (life/mind.py linger).
  the closing    lets the world go on.  Nobody is struck the moment it does: whoever has not come round waits a breath - TRUCE - says so,
                 and comes on.
  the name for it   those who stood by remember what they heard.  To strike somebody after having talked them down is remembered longest.
"""
import math
import random
import re
import time

from ..core import errors
from ..core.rng import clamp
from . import gunpoint as GP
from . import law as LAW
from . import outofreach as OOR
from . import perception as P

EARSHOT, LOUD, DOWN, ENOUGH = 13.0, 26.0, 0.32, 0.985      # metres a talking voice carries, a shout; the heat under which they let it be, over which they have heard enough
TRUCE = (1.6, 2.6)                           # seconds they hold off after the window shuts, whatever came of it
KEEP = 180.0                                 # how long having been talked down is a promise (seconds of the clock)
UNIFORM = ("guard", "soldier")

WORDS = [
    ("yield", r"\bi (yield|surrender|give up|give myself up)\b|\barrest me\b|\btake me in\b|\bi'?ll come (quietly|with you)\b|\bdon'?t (shoot|kill me|hurt me)\b|\byou win\b|\bhands (are )?up\b"),
    ("threat", r"\b(i'?ll|i will|going to|gonna) (\w+ )?(kill|end|break|hurt|gut|shoot|burn|cut|bury)\b|\byou'?ll (die|regret|be sorry)\b|\bor else\b|\blast (chance|warning)\b|\bback off or\b|\btry me\b"),
    ("pay", r"\b(pay|coins?|money|gold|compensat\w*|make it worth|bribe|reimburse|settle this with)\b|\btake (this|my) (coin|purse|money)\b"),
    ("sorry", r"\b(sorry|apolog\w+|forgive|my fault|my mistake|didn'?t mean|an accident|i was wrong|regret what)\b"),
    ("explain", r"\b(misunderst\w+|self[- ]defen[cs]e|wasn'?t me|innocent|they started|(he|she|they) attacked|let me explain|i was (only )?(trying|helping|defending)|you'?ve got (it|the) wrong|not what it looks)\b"),
    ("calm", r"\b(calm|easy|peace|stand down|no harm|won'?t hurt|not (going to|gonna) hurt|put (it|that) (down|away)|lower (it|that|your)|no need (for|to)|don'?t want (to fight|trouble|any)|let'?s talk|just talk|wait|stop|hold on|listen|friend)\b"),
    ("insult", r"\b(stupid|idiot|ugly|hate you|shut up|moron|coward|scum|filth|pathetic|fool)\b"),
]
HOWS = {"pl_calm": ("calm", "Easy. Nobody has to get hurt here."), "pl_sorry": ("sorry", "I'm sorry. That was wrong of me."), "pl_explain": ("explain", "This is a misunderstanding. Let me explain."),
        "pl_yield": ("yield", "I yield. You win."), "pl_threat": ("threat", "Walk away. You won't like how this ends."), "pl_pay": ("pay", "Let me make it worth your while."), "pl_away": ("away", None)}

SAY = {
    "calm": {"good": ["...All right. All right. I'm listening.", "You'd better mean that.", "Fine. Talk, then. Slowly.", "I don't want this either."],
             "bad": ["Calm? After that?", "Don't tell me to be calm.", "You should have thought of that before.", "Save your breath."],
             "down": ["...Fine. It's over. Go on, before I change my mind.", "All right. No more of this.", "You've got a way with words. We're done here.", "I'm putting it away. Don't make me sorry for it."]},
    "sorry": {"good": ["Sorry doesn't mend it. ...But it's something.", "At least you can say it.", "Hm. Go on."], "bad": ["Sorry? You're sorry?", "Keep your sorry.", "It's a bit late for that."],
              "down": ["...I believe you. Leave it at that, then.", "All right. We all do things. Don't do it again.", "Apology taken. Now let me be."]},
    "explain": {"good": ["...Go on. I hadn't seen it that way.", "Is that so?", "Maybe. Keep talking."], "bad": ["I know what I saw.", "A likely story.", "Tell it to somebody else."],
                "down": ["If that's how it was... then I've no quarrel with you.", "All right. I had it wrong, then."]},
    "pay": {"good": ["That's a start.", "Hm. Coin talks, I suppose."], "bad": ["You think you can buy your way out of this?", "Keep your money.", "That's an insult, is what that is."], "down": ["...That'll do. We never saw each other.", "Coin's coin. Off you go."], "poor": ["With what? Your purse is empty."]},
    "threat": {"good": ["You... you wouldn't.", "There's no call for that!", "Stay back!"], "bad": ["Try it.", "Is that all you've got?", "Now you've done it."], "down": ["All right! All right, I'm going!", "Please - it isn't worth it. I'm done.", "Just... just don't. I'll leave you be."]},
    "insult": {"bad": ["Say that again. I dare you.", "Right. That does it.", "You'll eat those words."]},
    "yield": {"down": ["...Good. Hands where I can see them.", "Smart. Now stay where you are.", "That's the first sensible thing you've done."], "law": ["Then you'll come along quietly, and we'll settle what you owe.", "Good. Weapon down, and no tricks: we'll do this properly."]},
    "away": {"good": ["Better. Leave it where it is.", "...All right. That helps."]},
    "chat": {"good": ["What do you want?", "Make it quick."], "bad": ["I'm not here to chat.", "Is that all you have to say?"]},
    "fear": {"calm": ["You... you mean that? You won't?", "Then why are you standing so close?", "Please. Just let me go."], "down": ["...Thank you. Thank you. I thought...", "All right. I'm all right. Just give me a moment.", "You frightened me half to death."], "worse": ["Please, no!", "Somebody help me!", "I didn't do anything!"]},
    "open": {"fight": ["You've got something to say? Say it.", "Last words, are they?", "What? Now you want to talk?"], "law": ["You there. You have some explaining to do.", "Talk fast.", "Well? I'm listening - for now."], "fear": ["Don't... don't come any closer!", "What do you want from me?", "Please, I haven't got anything!"],
             "cross": ["I've nothing to say to you.", "You again. What now?", "Come to finish what you were saying?"],
             "busy": ["Can't you see I'm - what is it?", "Not the best moment. What?"], "ashamed": ["Don't look at me! ...What do you want?"], "need": ["Make it short, I'm in a bad way.", "Later would be - oh, what is it?"]},
    "cross": {"sorry": ["...Fine. Let's leave it at that.", "At least you know it."], "down": ["All right. Forgotten.", "Let's say it never happened."]},
    "breaks": {"fight": ["That does it!", "Right. You asked for it!", "I've heard enough!"], "fear": ["Help! Somebody, help!", "Get away from me!"], "cross": ["We're done here.", "I don't have to listen to this.", "Talk to somebody else."]},
    "butts_in": {"threat": ["Hey! Leave %s alone!", "You heard yourself just now? Leave %s be!", "Lay a hand on %s and you'll deal with me."], "insult": ["There's no call for that.", "Mind your tongue.", "Pick on somebody else."],
                 "peace": ["There. Was that so hard?", "Good. That's how it should be.", "Thank the gods for that."], "sorry": ["He said he's sorry. Let it go, %s.", "Come on, %s. Let it be."]},
    "chime": {"cool": ["Hear them out, {a}.", "Maybe that's true, {a}.", "{a}... they've got a point.", "Let them talk, {a}."], "hot": ["Don't listen to that, {a}!", "Did you hear that, {a}?", "They're stalling, {a}!", "Enough talk, {a}!"],
              "down": ["Leave it, {a}. It isn't worth it.", "I'm out of this. You should be, too, {a}.", "Come on, {a}. It's over."], "aside": ["Go on, {a}. I'll wait.", "Who's this, {a}?", "Don't mind me."],
              "work": ["We've work to do, {a}.", "Tell them we could use another pair of hands.", "Mind your feet round the site!"], "against": ["Don't believe a word {a} says!", "{a} started it!", "Tell {a} to back off!"]},
    "back": ["No. No, I take that back.", "And to think I'd let it go!", "Forget what I said."],
    "more": ["That's enough talk.", "I've heard you out. Now -", "Talking's done.", "Your time's up."], "off": ["Leave them be! It's settled!", "Stand down, all of you!", "Enough! We're done here!"],
}


class Side:
    """Somebody with something between them and the player, as it stood when the talking began."""
    __slots__ = ("n", "how", "heat", "first", "hears", "told", "down", "gave", "worst")

    def __init__(self, n, how, heat, hears):
        self.n, self.how, self.heat, self.first, self.hears = n, how, heat, heat, hears
        self.told, self.down, self.gave, self.worst = {}, False, None, None


def kind_of(text):
    t = " " + text.lower() + " "
    for k, rx in WORDS:
        if re.search(rx, t):
            return k
    return "chat"


class Parley:
    def __init__(self, session):
        self.s = session
        self.on, self.id, self.conn, self.sides, self.near, self.said, self.t0 = False, None, None, {}, {}, [], 0.0
        self.act, self.kept, self.paid = None, {}, 0.0
        self.live, self.felt, self.news, self.named = {}, {}, [], {}     # who may move for a moment (they react); what each has made of it so far; ... for the window; what the town has
        self.word = random.Random()

    @property
    def mgr(self):
        return self.s.npcs

    # ------------------------------------------------------------------ opening
    def how(self, n):
        """What there is between this one and the player: 'fight', 'law', 'fear' - or None."""
        mgr, pid = self.mgr, self.s.player.id
        br = mgr.brains.get(n.id)
        cur = br.current if br is not None else None
        at = getattr(cur, "target", None) if cur is not None else None
        if cur is not None and cur.group == "combat" and at == pid:
            return "law" if n.profession in UNIFORM and (isinstance(cur, LAW.Arrest) or LAW.case(mgr, pid, mgr.now())) else "fight"
        runs = cur is not None and (cur.group == "safety" or cur.name in ("flee", "hide", "shelter", "escape", "cower", "gunpoint"))
        if runs and (mgr.threat_of(n) == pid or getattr(cur, "threat", None) == pid):
            return "fear"
        if n.combat == pid:
            return "fight"
        if mgr.snub.get(n.id, 0.0) > mgr.now():
            return "cross"
        if n.mind.emotions.get("fear", 0.0) > 0.45 and any(x.get("src") == pid for x in (n.mind.sources.get("fear") or [])[-4:]):
            return "fear"
        return None

    # ------------------------------------------------------------------ what they are in the middle of, and with whom
    def scene(self, n):
        """-> (what, [(somebody, 'with' | 'against' | 'beside')]): the fight, the work, the talk, the table they share."""
        mgr, pid = self.mgr, self.s.player.id
        cur = lambda o: mgr.brains[o.id].current if o.id in mgr.brains else None                          # noqa: E731
        foe = lambda o: getattr(cur(o), "target", None) if cur(o) is not None and cur(o).group == "combat" else o.combat if isinstance(o.combat, str) else None     # noqa: E731
        round_ = [o for o in mgr.active.values() if o is not n and o.alive and not o.body.unconscious and not o.sleeping and math.dist(o.pos, n.pos) < 26.0 and not o.d.get("species")]
        c, f, out = cur(n), foe(n), []
        if f is not None:
            for o in round_:
                g = foe(o)
                if g == f and g != n.id:
                    out.append((o, "with"))
                elif o.id == f or g == n.id:
                    out.append((o, "against"))
            return ("a fight with %s" % ("you" if f == pid else mgr.name_of(f))), out[:7]
        near = [o for o in round_ if math.dist(o.pos, n.pos) < 11.0]
        if c is not None and c.name == "build" and getattr(c, "proj", None):
            key = c.proj.get("key")
            out = [(o, "with") for o in round_ if cur(o) is not None and cur(o).name == "build" and (getattr(cur(o), "proj", None) or {}).get("key") == key]
            return "raising the %s" % str(c.proj.get("label") or c.proj.get("kind") or "new building").replace("_", " ").lower(), out[:7]
        with_ = [v["with"] for k, v in mgr.convos.items() if k == n.id] + [k for k, v in mgr.convos.items() if v.get("with") == n.id]
        if with_:
            return "talking", [(o, "with") for o in near if o.id in with_][:4]
        if c is not None and c.name == "hired":
            j = getattr(c, "job", None) or {}
            return c.label, [(o, "with") for o in near if o.id == j.get("by")]
        if n.d.get("party"):
            return "travelling with you", [(o, "with") for o in round_ if o.d.get("party")][:5]
        if c is not None:
            e = self.s.townreg.building_at(n.pos[0], n.pos[2])
            same = [o for o in near if cur(o) is not None and cur(o).name == c.name and self.s.townreg.building_at(o.pos[0], o.pos[2]) is e]
            return c.label, [(o, "beside") for o in same][:4]
        return None, []

    def scene_words(self, n):
        """How they would put it themselves."""
        what, who = self.scene(n)
        if not what:
            return "Nothing much. Just standing here."
        names = [o.d["first"] for o, h in who if h != "against"]
        and_ = "" if not names else names[0] if len(names) == 1 else "%s and %s" % (", ".join(names[:-1]), names[-1])
        foes = [o.d["first"] for o, h in who if h == "against"]
        if what.startswith("a fight"):
            if "you" in what.split(" ")[-1:]:
                return ("It isn't only me you have to answer to. %s %s had enough of you as well." % (and_, "has" if len(names) == 1 else "have")) if names else "What does it look like? You and I aren't finished."
            return "I'm settling something with %s.%s" % (foes[0] if foes else what[13:], " %s %s with me." % (and_, "is" if len(names) == 1 else "are") if names else "")
        if what.startswith("raising"):
            return "We're %s, %s and I." % (what, and_) if names else "I'm %s. Single-handed, by the look of it." % what
        if what == "talking":
            return "%s and I were talking." % and_ if names else "Talking. To myself, it seems."
        return "I'm %s%s." % (what, ". So %s %s" % ("is" if len(names) == 1 else "are", and_) if names else "")

    def _chimes(self, kind, v, now):
        """Somebody else who is in it with them has something to say to that - and is heard."""
        n = self.mgr.active.get(self.id)
        if n is None:
            return
        first, pool = n.d["first"], []
        side, mates = self.sides.get(n.id), dict((o.id, h) for o, h in self.scene(n)[1])
        for oid in {**mates, **{i: 1 for i in self.sides}}:
            o, x = self.mgr.active.get(oid), self.sides.get(oid)
            h = x.hears if x is not None else self.near.get(oid, 0.0)
            if o is None or o is n or h < 0.2 or o.age < 8 or self.felt.get(oid, {}).get("last") == len(self.said) - 1 or x is not None and x.how in ("fear", "cross"):
                continue
            pool.append((h * (1.3 if x is not None else 0.8) * self.word.uniform(0.6, 1.4), o, x, mates.get(oid)))
        if not pool or self.word.random() > (0.85 if side is not None else 0.5 if kind in ("threat", "insult") else 0.3):
            return
        _, o, x, how = max(pool, key=lambda q: q[0])
        if how == "against":
            bank, push = "against", 0.0
        elif x is not None:
            bank, push = ("down", -0.07) if x.down else ("cool", -0.05) if v < 0 else ("hot", 0.05)
        elif kind in ("threat", "insult"):
            bank, push = "hot", 0.03
        else:
            bank, push = "work" if (self.scene(n)[0] or "").startswith("raising") else "aside", 0.0
        self.speaks(o, self.word.choice(SAY["chime"][bank]).format(a=first), now)
        if side is not None and push:
            side.heat = clamp(side.heat + push * (1.0 + max(0.0, (n.mind.rel.get(o.id) or {}).get("like", 0.0))))
            self._turns(side, now)

    def speaks(self, o, line, now=None):
        """One of the others says something in the same conversation: over their head, and in the window."""
        self.felt.setdefault(o.id, {})["last"] = len(self.said)
        self.mgr.say(o, line)
        self._stir(o)
        n = self.mgr.active.get(self.id)
        if n is not None:
            self.mgr._chat_log(n, "other", "%s: %s" % (o.name, line))
        self.s.app.broadcast({"t": "parley_say", "id": o.id, "name": o.name, "text": line})

    def turn_to(self, conn, n):
        """From one to the next, and the world still waits: who has what against the player, and what has been said, stays as it is."""
        self.id, self.conn, self.act = n.id, conn, None
        self.near = {}
        for o in self.mgr.active.values():
            if o is n or not o.alive or o.d.get("species"):
                continue
            h = self._hears(o, n.pos)
            if o.id in self.sides:
                self.sides[o.id].hears = max(h, self.sides[o.id].hears * 0.6)
            if h > 0.0:
                self.near[o.id] = h
        if n.id in self.sides:
            self.sides[n.id].hears = 1.0
        n.look = ("ent", self.s.player.id)
        self.tell()
        return self.sides.get(n.id)

    def heat_of(self, n, how):
        pid, em, T = self.s.player.id, n.mind.emotions, lambda *k: GP.lean(n, *k)
        r = n.mind.rel_of(pid)
        if how == "cross":
            return clamp(0.5 + 0.3 * em.get("anger", 0.0) + 0.3 * max(0.0, -r["like"]), 0.4, 0.85)
        if how == "fear":
            return clamp(0.45 + 0.45 * em.get("fear", 0.0) + 0.15 * T("anxious"), 0.4, 1.0)
        k = 0.52 + 0.3 * em.get("anger", 0.0) + 0.25 * max(0.0, -r["like"]) - 0.2 * max(0.0, r["like"]) + 0.14 * T("aggressive", "menacing") - 0.14 * T("kind", "calm", "gentle") - 0.12 * em.get("fear", 0.0)
        if how == "law":
            k += 0.09 * LAW.GRAVE.get(LAW.case(self.mgr, pid, self.mgr.now()), 0)
        return clamp(k, 0.36, 1.0)

    def _hears(self, n, at):
        """0..1: how much of what is said at that place gets to them."""
        d = math.dist(n.pos, at)
        if n.body.unconscious or n.sleeping or d > EARSHOT:
            return 0.0
        k = 1.0 - (d / EARSHOT) ** 1.6
        a, b = (at[0], at[1] + 1.4, at[2]), (n.pos[0], n.pos[1] + 1.3, n.pos[2])
        return clamp(k * (1.0 if d < 2.5 else 0.35 + 0.65 * P.raycast_visibility(self.s.world, b, a)))

    def open(self, conn, n):
        """The window is opened on somebody: everything stops.  (Already talking to them: it stays as it was.)"""
        if self.on and self.id == n.id:
            self.conn = conn
            return self.sides.get(n.id)
        if self.on and (n.id in self.near or n.id in self.sides):
            return self.turn_to(conn, n)
        if self.on:
            self.close()
        mgr, p = self.mgr, self.s.player
        self.on, self.id, self.conn, self.t0, self.said, self.act, self.paid = True, n.id, conn, time.time(), [], None, 0.0
        self.sides, self.near, self.live, self.felt, self.news, self.named = {}, {}, {}, {}, [], {}
        for o in mgr.active.values():
            if not o.alive or o.d.get("species") and o is not n or math.dist(o.pos, p.pos) > 48.0:
                continue
            h = 1.0 if o is n else self._hears(o, n.pos)
            how = self.how(o) if not o.d.get("species") else None
            if how:
                self.sides[o.id] = Side(o, how, self.heat_of(o, how), h)
            if h > 0.0 and o is not n:
                self.near[o.id] = h
        n.look = ("ent", p.id)
        self.tell()
        return self.sides.get(n.id)

    def view(self):
        """What the browser is told: that the world is held, and who has what against the player."""
        me = self.sides.get(self.id)
        rest = sorted((x for x in self.sides.values() if x.n.id != self.id), key=lambda x: -x.hears)[:8]
        row = lambda x: {"id": x.n.id, "name": x.n.name, "how": x.how, "heat": round(x.heat, 2), "hears": round(x.hears, 2), "down": x.heat <= DOWN}       # noqa: E731
        n = self.mgr.active.get(self.id)
        what, who = self.scene(n) if n is not None and not n.d.get("species") else (None, [])
        scene = {"what": what, "who": [{"id": o.id, "name": o.name, "how": h, "hears": round(self.near.get(o.id, 0.0), 2)} for o, h in who]} if what else None
        return {"t": "parley", "scene": scene, "on": self.on, "id": self.id, "me": row(me) if me else None, "others": [row(x) for x in rest], "ears": len(self.near),
                "armed": bool(self.s.player.weapon_drawn and self.s.player.armed() > 0), "news": self.news}

    def tell(self):
        self.s.app.broadcast(self.view())
        self.news = []

    def awake(self, oid):
        """Whoever has just heard something that moves them moves for a moment, where they stand; nobody else does."""
        return self.live.get(oid, 0.0) > time.time()

    def _stir(self, o, secs=3.2):
        self.live[o.id] = time.time() + secs
        o.look, o.look_t = ("ent", self.id if o.id != self.id else self.s.player.id), self.mgr.now()

    def menu(self, side):
        """What can be done about it, besides talking."""
        if side is None:
            return []
        p = self.s.player
        m = ["pl_calm", "pl_sorry", "pl_explain", "pl_yield"] if side.how in ("fight", "law") else ["pl_sorry", "pl_explain"] if side.how == "cross" else ["pl_calm", "pl_sorry"]
        if side.how != "fear" and p.wallet >= 5:
            m.append("pl_pay")
        if p.weapon_drawn and p.armed() > 0:
            m.append("pl_away")
        return m + ["pl_threat"]

    def greeting(self, n, side, why=None):
        k = side.how if side else {"hide": "ashamed", "need": "need"}.get(why, "busy")
        return self.word.choice(SAY["open"][k])

    # ------------------------------------------------------------------ what is said
    def weigh(self, side, kind, amount=0.0):
        """How much these words move this one: less than nothing cools them, more heats them."""
        n, p, pid = side.n, self.s.player, self.s.player.id
        T, em, r = lambda *k: GP.lean(n, *k), n.mind.emotions, n.mind.rel_of(pid)
        skill = p.skills.get("speech", 0.15)
        way = 1.0 + 0.7 * (skill - 0.15)
        goodwill = 0.5 * r["trust"] + 0.4 * r["like"]
        armed = p.weapon_drawn and p.armed() > 0
        guilt = (n.id in (getattr(p, "wronged", None) or {})) or bool(LAW.case(self.mgr, pid, self.mgr.now()))
        if side.how == "fear":
            v = {"calm": -0.24, "sorry": -0.22, "explain": -0.12, "yield": -0.4, "pay": -0.12, "away": -0.34, "chat": -0.05, "threat": 0.35, "insult": 0.15}.get(kind, 0.0)
            return v * (0.55 if armed and v < 0 and kind != "away" else 1.0) * (0.75 + 0.5 * goodwill + 0.3 * T("trusting", "kind") - 0.25 * T("anxious") if v < 0 else 1.0) * way
        soft = 0.6 if armed else 1.0
        if kind == "calm":
            v = -0.17 * (0.75 + 0.6 * T("kind", "empathetic", "calm") + goodwill - 0.45 * T("aggressive", "menacing") - 0.3 * em.get("anger", 0.0)) * soft
        elif kind == "sorry":
            v = -0.2 * (1.25 if guilt else 0.7) * (0.75 + 0.6 * T("kind", "empathetic") + goodwill - 0.3 * T("proud", "vain")) * soft
        elif kind == "explain":
            v = -0.2 * (0.6 if guilt else 1.25) * (0.75 + 0.5 * T("lawful", "disciplined", "curious") + goodwill - 0.3 * T("aggressive"))
        elif kind == "yield":
            v = -0.9 if side.how == "law" else -0.62 * (1.0 - 0.4 * T("aggressive", "menacing"))
        elif kind == "pay":
            worth = amount / (12.0 + 0.25 * max(0.0, n.wallet) + (30.0 * LAW.GRAVE.get(LAW.case(self.mgr, pid, self.mgr.now()), 0) if side.how == "law" else 0.0))
            v = -0.5 * clamp(worth, 0.0, 1.6) * (0.55 + 0.9 * T("greedy") - (0.5 * T("lawful", "disciplined") if side.how == "law" else 0.0)) + (0.1 if amount <= 0 else 0.0)
        elif kind == "threat":
            mates = sum(1 for x in self.sides.values() if x is not side and x.how != "fear" and x.hears > 0.2 and x.heat > DOWN)
            scare = (0.38 if armed else 0.1) + 0.25 * (p.body.health() - n.body.health()) + 0.35 * em.get("fear", 0.0) + 0.2 * r["fear"] - 0.45 * n.stats.get("courage", 0.5) - 0.3 * T("aggressive", "menacing") - 0.12 * mates - (0.3 if side.how == "law" else 0.0)
            v = -1.1 * scare if scare > 0.04 else 0.2
            if scare > 0.04:
                n.mind.feel("fear", 0.25 + scare * 0.5, pid, "%s threatened me" % p.name, None, self.mgr.now())
        else:
            v = {"away": -0.2, "insult": 0.24, "chat": -0.03}.get(kind, 0.0)
        return v * way if v < 0 else v

    def _lands(self, side, kind, amount, k):
        n = side.told.get(kind, 0)
        side.told[kind] = n + 1
        v = self.weigh(side, kind, amount) * k * 0.5 ** n
        side.heat = clamp(side.heat + v)
        if v < -0.01 and (side.gave is None or kind in ("yield", "threat", "pay")):
            side.gave = kind
        if v > 0.05:
            side.worst = kind
        return v

    def hears(self, n, text, conn, kind=None, amount=0.0):
        """Something said to whoever the window is on.  None: there is nothing between them and the player, and it is a conversation like any
        other; else what they make of it: {say, kind, down} - and everybody in earshot has heard it as well, and makes something of it."""
        if not self.on or n.id != self.id:
            return None
        kind = kind or kind_of(text)
        self.said.append((kind, text[:160]))
        p, now = self.s.player, self.mgr.now()
        side = self.sides.get(n.id)
        if side is None and kind in ("threat", "insult"):
            # (it was only talk, until that)
            timid = kind == "threat" and n.stats.get("courage", 0.5) + 0.4 * GP.lean(n, "aggressive", "proud") < 0.62
            side = self.sides[n.id] = Side(n, "fear" if timid else "cross", 0.36, 1.0)
        for x in list(self.sides.values()):
            if x is not side and x.hears > 0.08:
                self._lands(x, kind, 0.0, 0.55 * x.hears)
                self._turns(x, now)
        self._named(kind)
        for oid, h in self.near.items():
            if oid not in self.sides:
                self._stood_by(self.mgr.active.get(oid), n, h, kind, now)
        if side is None:
            self._feels(n, kind, 0.0, 1.0, now)
            self._chimes(kind, 0.0, now)
            self.tell()
            return None
        if kind == "pay":
            amount = min(amount or self._sum_in(text) or max(10.0, round(p.wallet * 0.2)), p.wallet)
            if amount < 1.0:
                return self._answer(side, {"say": self.word.choice(SAY["pay"]["poor"]), "kind": kind, "down": False})
        was = side.heat
        v = self._lands(side, kind, amount, 1.0)
        self._feels(n, kind, v, 1.0, now)
        if kind == "pay" and v < 0:
            p.wallet = round(p.wallet - amount, 2)
            n.wallet = n.wallet + amount
            self.paid += amount
            self.s.app.broadcast({"t": "hud", "hud": p.hud(), "clock": self.s.clock.state(), "weather": self.s.weather.state(p.pos)})
        self._chimes(kind, v, now)
        if side.heat >= ENOUGH and v > 0:
            return self._breaks(side, now)
        down = side.heat <= DOWN
        if down and not side.down:
            self._turns(side, now)
        elif side.down and not down:
            self._turns(side, now)
            return self._answer(side, {"say": self.word.choice(SAY["back"]), "kind": kind, "down": False, "v": round(v, 3)})
        if side.how in ("fear", "cross"):
            bank = SAY[side.how].get("down") if down and was > DOWN else SAY["fear"]["calm" if v < 0 else "worse"] if side.how == "fear" else SAY["cross"]["sorry"] if kind in ("sorry", "explain") and v < 0 else SAY.get(kind, SAY["chat"]).get("good" if v < 0 else "bad")
        elif kind == "yield":
            bank = SAY["yield"]["law" if side.how == "law" else "down"]
        else:
            q = SAY.get(kind, SAY["chat"])
            bank = q.get("down") if down and was > DOWN and q.get("down") else q.get("good" if v < 0 else "bad") or q.get("bad") or q.get("good")
        return self._answer(side, {"say": self.word.choice(bank or SAY["chat"]["bad"]), "kind": kind, "down": down, "v": round(v, 3)})

    # ------------------------------------------------------------------ at once: what it does while the window is still up
    FEELS = {  # like, trust, fear, respect; and what they feel, how much
        "threat": (-0.09, -0.1, 0.1, 0.0, "fear", 0.35), "insult": (-0.1, -0.04, 0.0, -0.05, "anger", 0.32), "sorry": (0.03, 0.03, -0.05, 0.03, None, 0), "calm": (0.01, 0.02, -0.04, 0.02, None, 0),
        "explain": (0.01, 0.02, -0.02, 0.01, None, 0), "yield": (0.0, 0.04, -0.12, -0.04, None, 0), "pay": (0.02, 0.0, 0.0, 0.0, None, 0), "away": (0.02, 0.05, -0.12, 0.02, None, 0)}

    def _feels(self, n, kind, v, k, now):
        """What it does to them, this moment: what they think of the player, and what they feel."""
        f = self.FEELS.get(kind)
        if f is None:
            return
        pid = self.s.player.id
        done = self.felt.setdefault(n.id, {})
        k *= 0.6 ** done.get(kind, 0) * (0.0 if v > 0.02 and f[0] > 0 else 1.0)
        done[kind] = done.get(kind, 0) + 1
        n.mind.adjust(pid, like=f[0] * k, trust=f[1] * k, fear=f[2] * k, respect=f[3] * k)
        if f[4]:
            e = "anger" if f[4] == "fear" and n.stats.get("courage", 0.5) > 0.6 else f[4]
            why = "%s %s me" % (self.s.player.name, "threatened" if kind == "threat" else "insulted")
            n.mind.feel(e, f[5] * k, pid, why, None, now)
            n.mind.linger(e, 0.62 * n.mind.emotions.get(e, 0.0), 700.0, pid, why)        # (it does not pass with the end of the conversation)
        elif kind in ("sorry", "calm", "explain", "away") and v < 0.02:
            n.mind.let_go("anger", 0.7, pid)
            n.mind.let_go("fear", 0.75, pid)
        n.expression = n.mind.expression()

    def _turns(self, x, now):
        """Have they come round, or gone back on it?  It happens there and then: the weapon comes down, or up again."""
        down = x.heat <= DOWN
        if down == x.down:
            return
        x.down = down
        n, first = x.n, x.n.d["first"]
        self._stir(n)
        if down:
            self._stands_down(x, now)
            if x.gave != "threat":
                self._rep(1.0, "peacemaker")
                self.s.player.skills["speech"] = min(1.0, self.s.player.skills.get("speech", 0.15) + 0.012)
            if x.n.id != self.id:
                self.news.append("%s lets it be." % n.name)
            else:
                self._calls_off(x, now)
        else:
            self.kept.pop(n.id, None)
            if x.how in ("fight", "law"):
                n.combat = self.s.player.id
                br = self.mgr.brains.get(n.id)
                if br is not None and (br.current is None or br.current.group != "combat"):
                    from . import actions as A
                    br.switch(A.Fight(target=self.s.player.id), self.mgr)
            self.news.append("%s has changed their mind." % first)

    def _breaks(self, side, now):
        """They have heard enough: it is they who end it, and not with a word."""
        from . import actions as A
        mgr, n, pid = self.mgr, side.n, self.s.player.id
        T = lambda *k: GP.lean(n, *k)                                                                     # noqa: E731
        fights = side.how in ("fight", "law") or side.how == "cross" and n.age >= 16 and 0.5 * T("aggressive", "menacing") + 0.35 * n.stats.get("courage", 0.5) + 0.35 * n.mind.emotions.get("anger", 0.0) > 0.55
        how = "fight" if fights else side.how if side.how == "fear" else "cross"
        line = self.word.choice(SAY["breaks"][how])
        br = mgr.brains.get(n.id)
        side.heat, side.down = 1.0, False
        conn = self.conn
        self.close(final=False)
        if br is not None:
            if how == "fight":
                n.combat = pid
                br.switch(A.Fight(target=pid), mgr)
                mgr.truce[n.id] = now + 0.5
            elif how == "fear":
                n.combat = pid
                br.switch(A.Flee(threat=pid), mgr)
                mgr.hear_noise(tuple(n.pos), 1.0, "scream", n.id)
            else:
                mgr.snub[n.id] = now + 200.0
                mgr.engaged[n.id] = 0
                br.switch(A.Wander(), mgr)
        act = {"fight": "attack", "fear": "flee", "cross": "leave"}[how]
        self.s.send(conn, {"t": "parley_over", "id": n.id, "why": act})
        return {"say": line, "kind": "breaks", "down": False, "action": act}

    def breaks_off(self, n, how):
        """They end it themselves (their own mind did: ai/agent.py): how 'fight', 'fear' or 'cross'."""
        if not self.on or n.id != self.id:
            return
        side = self.sides.get(n.id)
        if side is None:
            side = self.sides[n.id] = Side(n, how, 1.0, 1.0)
        side.how = how if how != "fight" or side.how != "law" else "law"
        self._breaks(side, self.mgr.now())

    def _rep(self, v, tag, w=0.06):
        """The name the player has here, moved a little - by one kind of thing less each time in one conversation."""
        p = self.s.player
        k = self.named[tag] = self.named.get(tag, 0) + 1
        town = self.s.townreg.town_at(p.pos[0], p.pos[2])
        p.add_rep([town["id"] if town else None, (town or {}).get("civ")], v * 0.7 ** (k - 1), tag, w)

    def _named(self, kind):
        """What the town will say of it, as it is said."""
        ears = sum(1 for h in self.near.values() if h > 0.15)
        if kind == "threat":
            self._rep(-(0.7 + 0.25 * min(6, ears)), "bully")
        elif kind == "insult" and ears:
            self._rep(-0.25 * min(6, ears), "rude", 0.04)

    def _answer(self, side, res):
        self.tell()
        return res

    @staticmethod
    def _sum_in(text):
        m = re.search(r"(\d+(?:\.\d+)?)", text)
        return float(m.group(1)) if m else 0.0

    def settled(self, n):
        """(a language model's own word for it: they let it be - or will not)"""
        side = self.sides.get(n.id)
        if side is not None:
            side.heat, side.gave = min(side.heat, DOWN * 0.5), side.gave or "calm"
            self._turns(side, self.mgr.now())
            self.tell()

    def round_about(self, n):
        """... who is in it with them, who hears it, and how each of those stands: for a language model as well."""
        what, who = self.scene(n)
        name = lambda o, h: "%s (%s%s)" % (o.name, {"with": "with you in this", "against": "on the other side of it", "beside": "beside you"}[h],     # noqa: E731
                                          ", has let it be" if o.id in self.sides and self.sides[o.id].down else ", still set on it" if o.id in self.sides else "")
        out = "You are in the middle of %s." % what if what else ""
        if who:
            out += " In it as well: %s." % ", ".join(name(o, h) for o, h in who)
        ears = [self.mgr.active[i].name for i, h in sorted(self.near.items(), key=lambda q: -q[1])[:6] if h > 0.2 and i in self.mgr.active and i not in [o.id for o, _ in who]]
        if ears:
            out += " Others who can hear every word: %s." % ", ".join(ears)
        return out.strip()

    def brief(self, n):
        """What a language model has to know to speak for them: how things stand between them and the player this moment."""
        side = self.sides.get(n.id)
        round_ = self.round_about(n)
        if side is None:
            return round_
        what = {"fight": "You were about to attack %s", "law": "You are here to arrest %s for what they did", "fear": "You are frightened of %s and were getting away from them", "cross": "You have taken offence at %s"}[side.how] % self.s.player.name
        mood = "and you have made up your mind to let it be" if side.heat <= DOWN else "and you are wavering" if side.heat < 0.55 else "and you are dead set on it"
        return "%s, %s. Everything has stopped for a moment while you two talk. If their words truly change your mind, use the action stand_down; if they make it worse, attack or flee. %s" % (what, mood, round_)

    # ------------------------------------------------------------------ each tick, instead of the world's
    def step(self, dt):
        mgr, p = self.mgr, self.s.player
        n = mgr.active.get(self.id)
        if n is None or not n.alive or not p.body.alive:
            return self.close()
        n.look, n.look_t = ("ent", p.id), mgr.now()
        if not (n.sitting or n.sleeping or n.d.get("display") or n.d.get("ahold") or n.d.get("android") and getattr(n, "thing", False) or n.body.unconscious):
            want = math.atan2(-(p.pos[0] - n.pos[0]), -(p.pos[2] - n.pos[2]))
            d = (want - n.yaw + math.pi) % math.tau - math.pi
            n.yaw += max(-3.4 * dt, min(3.4 * dt, d))
            if n.anim in ("walk", "run", "sneak"):
                n.anim = "idle"
        mgr._feel_all(n, mgr.now())
        n.expression = n.mind.expression()
        for oid in list(self.live):
            o = mgr.active.get(oid)
            if o is None or self.live[oid] < time.time():
                del self.live[oid]
            elif not (o.sitting or o.sleeping or o.d.get("display") or o.d.get("ahold")):
                o.expression = o.mind.expression()             # (they turn to it, where they stand)
                to = p.pos if o.look and o.look[1] == p.id else n.pos
                d = (math.atan2(-(to[0] - o.pos[0]), -(to[2] - o.pos[2])) - o.yaw + math.pi) % math.tau - math.pi
                if abs(d) > 0.9:
                    o.yaw += max(-2.6 * dt, min(2.6 * dt, d))
                if o.anim in ("walk", "run", "sneak", "fight_stance", "aim") and self.sides.get(oid) is not None and self.sides[oid].down:
                    o.anim = "idle"
        if self.act is not None:
            n.anim, till = self.act
            if time.time() > till:
                self.act, n.anim = None, "idle"

    def show(self, anim, secs=2.6):
        self.act = (anim, time.time() + secs)

    # ------------------------------------------------------------------ closing
    def close(self, broken=False, final=True):
        """The window is shut: the world goes on.  What was said has been felt already; what is left is the breath before whoever has not come
        round comes on.  broken: by a blow, a shove - then nothing that was said holds."""
        if not self.on:
            return
        self.on = False
        mgr, now = self.mgr, self.mgr.now()
        n = mgr.active.get(self.id)
        try:
            if not broken:
                for x in list(self.sides.values()):
                    if x.n.alive:
                        mgr.truce[x.n.id] = now + random.uniform(*TRUCE)
                        if x.heat > DOWN and x.hears > 0.25 and final:
                            self._goes_on(x, now)
            if n is not None and mgr.engaged.get(n.id, 0) > now + 2.0 and self.act is None:
                mgr.engaged[n.id] = now + 1.2          # (a moment to turn back to what they were at)
        except Exception:
            errors.report("the end of a conversation")
        self.sides, self.near, self.act, self.live, self.felt = {}, {}, None, {}, {}
        self.s.app.broadcast({"t": "parley", "on": False, "id": self.id})

    def _calls_off(self, me, now):
        """The one who has come round tells the others, and they leave it at that as well - all but somebody beside themselves with rage."""
        n, k = me.n, 0
        lead = 0.62 if n.profession in UNIFORM else 0.5
        for x in self.sides.values():
            if x is me or x.how == "fear" or x.n.town != n.town and x.n.d.get("civ") != n.d.get("civ"):
                continue
            d = math.dist(x.n.pos, n.pos)
            if d < LOUD:
                near = 1.0 if x.n.d.get("last") == n.d.get("last") else 0.8 + 0.4 * max(0.0, (x.n.mind.rel.get(n.id) or {}).get("like", 0.0))
                x.heat, x.hears, k = clamp(x.heat - lead * near), max(x.hears, 1.0 - d / LOUD), k + 1
                x.gave = x.gave or "calm"
                self._turns(x, now)
        if k:
            self.mgr.say(n, self.word.choice(SAY["off"]))
            self.news.append("%s calls the others off." % n.d["first"])

    def _stands_down(self, x, now):
        """They let it be: the weapon away, the chase off, the fear gone out of it - and they will remember who did that."""
        mgr, n, p = self.mgr, x.n, self.s.player
        pid, br, em = p.id, mgr.brains.get(n.id), n.mind.emotions
        if x.how == "law" and x.gave == "yield" and LAW.case(mgr, pid, now):
            # given themselves up: it is seen to as it should be, and nobody is hurt over it (ai/law.py)
            n.combat = None if n.combat == pid else n.combat
            if br is not None and br.switch(LAW.Arrest(target=pid, crime=LAW.case(mgr, pid, now), calm=True), mgr):
                return
        if br is not None and br.current is not None and (br.current.group in ("combat", "safety") or br.current.name == "gunpoint"):
            br.finish(mgr, interrupted=True)
        if n.combat == pid:
            n.combat = None
        OOR.letbe(n, pid, p.pos, now, random.uniform(120.0, 220.0), ran=now)
        mgr.snub.pop(n.id, None)
        for k, f in (("anger", 0.45), ("fear", 0.4 if x.how == "fear" else 0.7)):
            if em.get(k, 0.0) > 0.0:
                em[k] *= f
        for k in ("anger", "fear"):
            n.mind.let_go(k, 0.3, pid)
        if x.gave != "threat":
            n.mind.feel("contentment", 0.18, pid, "it came to nothing after all", None, now)
            n.mind.linger("contentment", 0.16, 260.0, pid, "it came to nothing after all")
        src = n.mind.sources.get("fear")
        if src:
            n.mind.sources["fear"] = [s for s in src if s.get("src") != pid]
        if x.how == "law":
            LAW.dealt_with(mgr, pid, now)              # (its books are open)
            mgr.law_done[pid] = now
            LAW.closed(mgr, pid, n.pos, now)
        else:
            for it in list(n.mind.intents.of("pursue")):
                if it.get("target") == pid:
                    n.mind.intents.drop(it)
        n.gp_want = ("rest", (pid, False, False))
        scared = x.gave == "threat"
        n.mind.adjust(pid, like=-0.12 if scared else 0.06, trust=-0.12 if scared else 0.07, fear=0.2 if scared else -0.1, respect=0.05)
        how = {"calm": "talked me down", "sorry": "said they were sorry, and I let it be", "explain": "explained themselves, and I believed them", "yield": "gave up, and I let them", "pay": "paid me to let it be",
               "threat": "threatened me until I backed off", "away": "put their weapon away, and I let it be"}.get(x.gave, "talked me out of it")
        n.mind.remember(now, "chat", "%s %s" % (p.name, how), pid, [round(v) for v in n.pos], -0.3 if scared else 0.25, 0.55, tags=["player", "truce"])
        self.kept[n.id] = now + KEEP
        GP.overlay(n, "nervous" if scared or x.how == "fear" else random.choice(("relief", "disapprove", "sag")), random.uniform(1.8, 2.8), 0.15, now)

    def _goes_on(self, x, now):
        """Not enough: they wait a breath, say so, and it goes on."""
        mgr, n = self.mgr, x.n
        if x.how == "cross":
            mgr.snub[n.id] = now + 120.0
        elif x.how != "fear" and n.id == self.id:
            mgr.say(n, self.word.choice(SAY["more"]))

    def _stood_by(self, o, n, h, kind, now):
        """Somebody who is only standing there: what they catch of it, what they think of the player for it - and whether they keep it to
        themselves."""
        if o is None or not o.alive or h < 0.15 or o.sleeping or o.body.unconscious:
            return
        p, me = self.s.player, self.sides.get(self.id)
        dear = (o.mind.rel.get(n.id) or {}).get("like", 0.0)
        got = self.felt.setdefault(o.id, {})
        done = got[kind] = got.get(kind, 0) + 1
        k = h * (1.0 + max(0.0, dear)) * 0.6 ** (done - 1)
        first = n.d["first"]
        if kind in ("threat", "insult"):
            o.mind.adjust(p.id, like=(-0.07 if kind == "threat" else -0.05) * k, trust=-0.06 * k, fear=0.06 * k if kind == "threat" else 0.0)
            o.mind.feel("anger" if dear > 0.2 or o.stats.get("courage", 0.5) > 0.6 else "fear", 0.22 * k, p.id, "what %s said to %s" % (p.name, first), None, now)
            e = max(("anger", "fear"), key=lambda q: o.mind.emotions.get(q, 0.0))
            o.mind.linger(e, 0.5 * o.mind.emotions.get(e, 0.0), 420.0, p.id, "what %s said to %s" % (p.name, first))
            text = "I heard %s %s %s" % (p.name, "threaten" if kind == "threat" else "insult", n.name)
            if done == 1:
                o.mind.remember(now, "witness", text, p.id, [round(v) for v in o.pos], -0.35, 0.3 + 0.3 * h, tags=["player", "overheard"], about=n.id)
                self.news.append("%s heard that, and thinks the less of you for it." % o.name)
            self._stir(o)
            GP.overlay(o, "disapprove" if o.stats.get("courage", 0.5) > 0.4 else "nervous", 2.4, 0.05, now)
            if done == 1 and o.age >= 12 and not got.get("spoke") and (dear > 0.25 or GP.lean(o, "lawful", "kind") > 0.6) and self.word.random() < 0.35 + 0.5 * max(0.0, dear):
                got["spoke"] = 1
                line = self.word.choice(SAY["butts_in"][kind])
                self.speaks(o, line % first if "%s" in line else line)
            if kind == "threat" and p.weapon_drawn and p.armed() > 0 and o.profession in UNIFORM and not got.get("law"):
                got["law"] = 1                                 # (a guard who hears that, with a weapon out, has the end of this conversation to look forward to)
                LAW.answer(self.mgr, o, p.id, LAW.SOCIETY.THREAT, now)
        elif me is not None and (me.down or kind in ("sorry", "yield", "away")):
            o.mind.adjust(p.id, like=0.03 * k, trust=0.04 * k, respect=0.04 * k)
            if me.down and not got.get("peace"):
                got["peace"] = 1
                o.mind.remember(now, "witness", "I heard %s talk %s down" % (p.name, n.name), p.id, [round(v) for v in o.pos], 0.25, 0.3 + 0.3 * h, tags=["player", "overheard"], about=n.id)
                self.news.append("%s saw that, and thinks the better of you." % o.name)
                self._stir(o)
                GP.overlay(o, "relief", 2.2, 0.0, now)
                if self.word.random() < 0.3:
                    self.speaks(o, self.word.choice(SAY["butts_in"]["peace"]))
        elif done == 1 and me is not None:
            self._stir(o, 2.0)
        elif me is None and done == 1:
            o.mind.adjust(p.id, familiarity=0.01 * h)

    # ------------------------------------------------------------------ a promise broken
    def struck(self, n, now):
        """The player has raised a hand against somebody.  In the middle of a word with them the talk is over; within KEEP of having talked
        them down it is treachery, and everybody who sees it knows."""
        if self.on:
            self.close(broken=True)
        till = self.kept.pop(n.id, 0.0)
        if till <= now:
            return False
        p = self.s.player
        n.mind.adjust(p.id, like=-0.4, trust=-0.6)
        n.mind.remember(now, "betrayal", "%s talked me down, and then struck me" % p.name, p.id, [round(v) for v in n.pos], -0.8, 0.85, tags=["player", "violence"])
        town = self.s.townreg.town_at(p.pos[0], p.pos[2])
        p.add_rep([town["id"] if town else None, (town or {}).get("civ")], -9.0, "oathbreaker", 0.35)
        self.kept.clear()                              # (and nobody else counts on it any longer)
        return True


def words(kind):
    """What the player says for one of the window's buttons."""
    return HOWS.get(kind)
