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
  the closing    whoever has cooled down (heat under DOWN) stands down: the weapon goes away, the chase is off, the fear eases, and
                 they remember who talked them out of it.  One who gives way calls off those who look to them.  The rest wait a breath -
                 TRUCE, so that nobody is struck the moment the window shuts - say so, and come on.
  the name for it   those who stood by know what was said, as far as they heard it: they remember it and think the better or the worse
                 of the player for it, and so does the town.  To strike somebody after having talked them down is remembered longest.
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

EARSHOT, LOUD, DOWN = 13.0, 26.0, 0.32       # metres a talking voice carries, a shout; the heat under which they let it be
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
             "busy": ["Can't you see I'm - what is it?", "Not the best moment. What?"], "ashamed": ["Don't look at me! ...What do you want?"], "need": ["Make it short, I'm in a bad way.", "Later would be - oh, what is it?"]},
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
        if n.mind.emotions.get("fear", 0.0) > 0.45 and any(x.get("src") == pid for x in (n.mind.sources.get("fear") or [])[-4:]):
            return "fear"
        return None

    def heat_of(self, n, how):
        pid, em, T = self.s.player.id, n.mind.emotions, lambda *k: GP.lean(n, *k)
        r = n.mind.rel_of(pid)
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
        if self.on:
            self.close()
        mgr, p = self.mgr, self.s.player
        self.on, self.id, self.conn, self.t0, self.said, self.act, self.paid = True, n.id, conn, time.time(), [], None, 0.0
        self.sides, self.near = {}, {}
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
        return {"t": "parley", "on": self.on, "id": self.id, "me": row(me) if me else None, "others": [row(x) for x in rest], "ears": len(self.near),
                "armed": bool(self.s.player.weapon_drawn and self.s.player.armed() > 0)}

    def tell(self):
        self.s.app.broadcast(self.view())

    def menu(self, side):
        """What can be done about it, besides talking."""
        if side is None:
            return []
        p = self.s.player
        m = ["pl_calm", "pl_sorry", "pl_explain", "pl_yield"] if side.how != "fear" else ["pl_calm", "pl_sorry"]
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
        other; else what they make of it: {say, kind, down} - and everybody in earshot has heard it as well."""
        if not self.on or n.id != self.id:
            return None
        kind = kind or kind_of(text)
        self.said.append((kind, text[:160]))
        side = self.sides.get(n.id)
        for x in self.sides.values():
            if x is not side and x.hears > 0.08:
                self._lands(x, kind, 0.0, 0.55 * x.hears)
        if side is None:
            self.tell()
            return None
        p = self.s.player
        if kind == "pay":
            amount = min(amount or self._sum_in(text) or max(10.0, round(p.wallet * 0.2)), p.wallet)
            if amount < 1.0:
                return self._answer(side, {"say": self.word.choice(SAY["pay"]["poor"]), "kind": kind, "down": False})
        was = side.heat
        v = self._lands(side, kind, amount, 1.0)
        if kind == "pay" and v < 0:
            p.wallet = round(p.wallet - amount, 2)
            n.wallet = n.wallet + amount
            self.paid += amount
            self.s.app.broadcast({"t": "hud", "hud": p.hud(), "clock": self.s.clock.state(), "weather": self.s.weather.state(p.pos)})
        down = side.heat <= DOWN
        if side.how == "fear":
            bank = SAY["fear"]["down" if down else "calm" if v < 0 else "worse"]
        elif kind == "yield":
            bank = SAY["yield"]["law" if side.how == "law" else "down"]
        else:
            b = SAY.get(kind, SAY["chat"])
            bank = b.get("down") if down and was > DOWN and b.get("down") else b.get("good" if v < 0 else "bad") or b.get("bad") or b.get("good")
        return self._answer(side, {"say": self.word.choice(bank), "kind": kind, "down": down, "v": round(v, 3)})

    def _answer(self, side, res):
        side.down = side.heat <= DOWN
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
            side.heat, side.down = min(side.heat, DOWN * 0.5), True
            side.gave = side.gave or "calm"
            self.tell()

    def brief(self, n):
        """What a language model has to know to speak for them: how things stand between them and the player this moment."""
        side = self.sides.get(n.id)
        if side is None:
            return ""
        what = {"fight": "You were about to attack %s", "law": "You are here to arrest %s for what they did", "fear": "You are frightened of %s and were getting away from them"}[side.how] % self.s.player.name
        mood = "and you have made up your mind to let it be" if side.heat <= DOWN else "and you are wavering" if side.heat < 0.55 else "and you are dead set on it"
        return "%s, %s. Everything has stopped for a moment while you two talk. If their words truly change your mind, use the action stand_down; if they make it worse, attack or flee." % (what, mood)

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
        if self.act is not None:
            n.anim, till = self.act
            if time.time() > till:
                self.act, n.anim = None, "idle"

    def show(self, anim, secs=2.6):
        self.act = (anim, time.time() + secs)

    # ------------------------------------------------------------------ closing
    def close(self, broken=False):
        """The window is shut: the world goes on.  broken: by a blow, a shove - then nothing that was said holds."""
        if not self.on:
            return
        self.on = False
        mgr, now = self.mgr, self.mgr.now()
        me = self.sides.get(self.id)
        n = mgr.active.get(self.id)
        try:
            if not broken:
                if me is not None and me.heat <= DOWN:
                    self._calls_off(me, now)
                peace = 0
                for x in list(self.sides.values()):
                    if not x.n.alive:
                        continue
                    mgr.truce[x.n.id] = now + random.uniform(*TRUCE)
                    if x.heat <= DOWN and x.hears > 0.0:
                        self._stands_down(x, now)
                        peace += 1
                    elif x.hears > 0.25:
                        self._goes_on(x, now)
                self._named(me, peace, now)
                for oid, h in self.near.items():
                    if oid not in self.sides:
                        self._stood_by(mgr.active.get(oid), n, h, now)
            if n is not None and mgr.engaged.get(n.id, 0) > now + 2.0 and self.act is None:
                mgr.engaged[n.id] = now + 1.2          # (a moment to turn back to what they were at)
        except Exception:
            errors.report("the end of a conversation")
        self.sides, self.near, self.act = {}, {}, None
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
        if k:
            self.mgr.say(n, self.word.choice(SAY["off"]))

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
        for k, f in (("anger", 0.45), ("fear", 0.4 if x.how == "fear" else 0.7)):
            if em.get(k, 0.0) > 0.0:
                em[k] *= f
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
        if x.how != "fear" and x.n.id == self.id:
            mgr.say(n, self.word.choice(SAY["more"]))
        if x.worst in ("threat", "insult"):
            n.mind.adjust(self.s.player.id, like=-0.08, trust=-0.05)
            n.mind.feel("anger", 0.2, self.s.player.id, "what they said to me", None, now)

    def _named(self, me, peace, now):
        """What the town makes of it."""
        p, kinds = self.s.player, {k for k, _ in self.said}
        town = self.s.townreg.town_at(p.pos[0], p.pos[2])
        keys = [town["id"] if town else None, (town or {}).get("civ")]
        ears = len(self.near)
        if peace and "threat" not in kinds:
            p.add_rep(keys, min(4.0, 1.0 + 0.8 * peace) * (0.6 if "yield" in kinds else 1.0), "peacemaker", 0.08)
            p.skills["speech"] = min(1.0, p.skills.get("speech", 0.15) + 0.012 * peace)
        elif "threat" in kinds and (ears or me is not None):
            p.add_rep(keys, -min(3.0, 0.8 + 0.3 * ears), "bully", 0.08)
        elif "insult" in kinds and ears:
            p.add_rep(keys, -min(1.5, 0.3 * ears), "rude", 0.05)
        if peace:
            self.s.notify("system", "%s let it be." % (self.sides[self.id].n.d["first"] if peace == 1 and self.id in self.sides and self.sides[self.id].heat <= DOWN else "%d of them" % peace if peace > 1 else "One of them"))

    def _stood_by(self, o, n, h, now):
        """Somebody who was only standing there: what they caught of it, and what they think of the player for it."""
        if o is None or not o.alive or n is None or not self.said or h < 0.15:
            return
        p = self.s.player
        kinds = [k for k, _ in self.said]
        worst = next((k for k in ("threat", "insult") if k in kinds), None)
        me = self.sides.get(self.id)
        peace = me is not None and me.heat <= DOWN and worst is None
        dear = (o.mind.rel.get(n.id) or {}).get("like", 0.0)
        o.look, o.look_t = ("ent", n.id), now
        if worst or me is not None:
            what = "threaten" if worst == "threat" else "insult" if worst else "talk %s down" % n.d["first"] if peace else "argue with"
            text = "I heard %s %s" % (p.name, what if peace else "%s %s" % (what, n.d["first"]))
            o.mind.remember(now, "witness", text, p.id, [round(v) for v in o.pos], -0.3 if worst else 0.2 if peace else -0.05, 0.25 + 0.3 * h, tags=["player", "overheard"], about=n.id)
            k = h * (1.0 + max(0.0, dear))
            if worst:
                o.mind.adjust(p.id, like=-0.07 * k, trust=-0.06 * k, fear=0.06 * k if worst == "threat" else 0.0)
            elif peace:
                o.mind.adjust(p.id, like=0.04 * k, trust=0.05 * k, respect=0.05 * k)
            if h > 0.35 and me is not None:
                GP.overlay(o, "disapprove" if worst else "relief" if peace else "nervous", random.uniform(1.4, 2.4), 0.05, now)
        else:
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
