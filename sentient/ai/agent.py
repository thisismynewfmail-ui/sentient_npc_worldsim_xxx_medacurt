"""True LLM Mode (Settings > AI / LLM; off until it is switched on): the language model is the mind of the people round the player.

Without it - and whenever the model does not answer - people live by ai/brain.py, which weighs what they could do every second or two.
With it they decide for themselves: the model is told who they are, what they feel and why, what they have on and what they lack, what is
in their pockets, who is there and what was just said, what they had planned and what they remember; and it answers with tools, each of
which really happens (TOOLS, run).  The body goes on by itself in between: hunger, fright and pain do not wait for a model (Brain.decide
lets go of what somebody has made up their mind to do only for something urgent).

  thinking    one person at a time, whoever has most reason to: spoken to, asked for an answer, done with what they were at, something seen
              or done to them (wake) - and now and then for no reason at all.  Only those near the player (REACH, at most true_people of
              them), and no more often than true_rate times a minute; the player's own conversations come before everything.
  a thought   a few rounds at most (STEPS): what comes back of a tool - what they find in their pockets, why something cannot be done - is
              told to the model, which goes on from there.  Somebody who cannot do a thing themselves asks, buys, sells to pay for it, or
              hires: to somebody's face, by a notice on the board, or over the telephone where people carry one (econ/hire.py).
  talking     to the player (talk): the same mind, the same tools, in the dialog window while the world waits (ai/parley.py); and to one
              another (turn): a whole exchange at once, said line by line, and what is agreed in it is done.
  memory      n.d["agent"]: what they want and the steps to it, a journal of what they chose to keep (JOURNAL), what they think of whom in
              their own words.  It is part of the person: saved with them, gone over at night (reflect), and still there when the mode is
              switched off - the ordinary mind and the ordinary prompts read it too (clause).
  weighing    without True LLM Mode, a model that is there still tips the scales: when two things pull at somebody about equally hard it is
              asked what each is worth to this person, and the answer is a weight on their choice for a while (weigh, Brain.decide).

What the model may not do is held here, whatever it is told: nothing sexual, ever (clean), and children speak and act as children.
Androids, the Hollow and their like keep the minds they have.
"""
import json
import math
import random
import re
import time
from collections import deque

from ..core import errors
from ..core.rng import clamp
from ..econ import hire as HIRE
from ..items import items as I
from ..life import memory as MEM
from . import actions as A
from . import society as SOCIETY

REACH = 42.0                        # metres round the player within which people think with the model
STEPS = 3                           # rounds one thought may take
JOURNAL = 320                       # things kept in a journal
EAR = 10.0                          # metres a talking voice is made out
ANSWER = 26.0                       # seconds of the clock somebody has to answer an offer before they answer as they would anyway

FEELINGS = ("joy", "contentment", "affection", "gratitude", "hope", "pride", "curiosity", "surprise", "sadness", "grief", "loneliness", "anger", "jealousy", "fear", "anxiety", "disgust", "discomfort", "shame", "embarrassment", "guilt", "boredom", "trust")
DOINGS = ("eat", "drink", "sleep", "wash", "work", "build", "change_clothes", "sit", "pray", "stroll", "patrol", "warm_up", "be_alone", "find_company", "rest", "hide", "travel")
ACTS = ("fight", "stand_down", "flee", "hide", "call_for_help", "leave", "wait_here", "wave", "nod", "shake_hands", "hug", "laugh", "cry", "dance", "cheer", "rage", "sulk", "sit_down", "show_wares")

EXPLICIT = re.compile(r"\b(sex(ual|ually)?|orgasm\w*|penis|vagina\w*|genital\w*|clitoris|blow ?job|hand ?job|intercourse|masturbat\w*|erection|nude|naked bod\w+|porn\w*|cum(ming)?|fuck (me|you) (hard|now|good))\b", re.I)


def clean(text, n=400):
    """What the model writes, fit to be said: no stage quotes, no labels, nothing explicit."""
    t = re.sub(r"\s+", " ", str(text or "")).strip().strip('"').strip()
    return "" if EXPLICIT.search(t) else t[:n]


# ====================================================================== what they can do
def _s(d, *enum):
    return {"type": "string", "description": d, **({"enum": list(enum)} if enum else {})}


def _n(d):
    return {"type": "number", "description": d}


def _tool(name, desc, need, **props):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {"type": "object", "properties": props, "required": list(need)}}}


SAY = _tool("say", "Say something out loud, in your own voice (1-3 sentences).", ["text"], text=_s("The words"), to=_s("Whom you say it to"), feeling=_s("What you feel as you say it", *FEELINGS), strength=_n("0..1"),
            warmth=_n("-0.2..0.2: how what they said changes how much you like them"),
            others={"type": "array", "description": "What somebody else who is in this with you puts in, if they would (at most two)", "items": {"type": "object", "properties": {"name": {"type": "string"}, "say": {"type": "string"}}}})
INNER = [
    _tool("feel", "Something moves you, whether you show it or not.", ["feeling"], feeling=_s("Which feeling", *FEELINGS), strength=_n("0..1"), why=_s("Why")),
    _tool("plan", "Make or change your plan. Call it again when a step is done, or to drop it (empty goal).", ["goal"], goal=_s("What you are after"), steps={"type": "array", "items": {"type": "string"}, "description": "What has to be done for it, in order"}, done=_n("How many of the steps are done"), why=_s("Why it matters to you")),
    _tool("remember", "Keep something for good: a promise, a debt, a secret, what somebody is really like.", ["text"], text=_s("In your own words"), about=_s("Whom it is about"), weight=_n("0..1: how much it matters")),
    _tool("recall", "Think back: what do you know about somebody or something?", ["about"], about=_s("Whom or what")),
    _tool("look", "Take a closer look.", ["at"], at=_s("'around', 'me', 'my things', 'the board', 'the shops', or somebody's name")),
]
OUTER = [
    _tool("go", "Go somewhere.", ["where"], where=_s("'home', 'work', 'the board', somebody's name, or a building or shop")),
    _tool("do", "Set about something ordinary.", ["what"], what=_s("What", *DOINGS), where=_s("For travel: which town")),
    _tool("act", "Do something with your body, to somebody or for yourself.", ["how"], how=_s("What", *ACTS), who=_s("To or against whom")),
    _tool("talk_to", "Go up to somebody and talk with them.", ["who"], who=_s("Whom"), about=_s("What you want to talk about"), by=_s("To their face, or by telephone if you carry one", "person", "phone")),
    _tool("follow", "Go along with somebody.", ["who"], who=_s("Whom"), hours=_n("For how long")),
    _tool("give", "Give somebody something of yours, or money.", ["who", "what"], who=_s("Whom"), what=_s("The thing, or 'money'"), n=_n("How many, or how much")),
    _tool("sell", "Offer something that is yours for sale - belongings, clothes, an android you own. They can say no.", ["what", "price"], what=_s("The thing, or the android's name"), price=_n("Coins"), who=_s("To whom; 'the board' for a notice to everybody")),
    _tool("buy", "Buy something: in a shop, or from somebody who has it (even their android).", ["what"], what=_s("The thing"), n=_n("How many"), who=_s("From whom; leave out for a shop"), price=_n("What you offer somebody for it")),
    _tool("hire", "Pay somebody to do something you cannot or will not do yourself.", ["kind", "pay"], kind=_s("guard: keep you safe; company: walk with you; watch: stand guard where you are; fetch: bring something; gather: wood or stone; word: carry a message", *HIRE.KINDS), pay=_n("Coins, when it is done"),
          who=_s("Whom you ask"), via=_s("To their face, by a notice on the board for anybody, or by telephone", "person", "board", "phone"), hours=_n("How long (guard, company, watch)"), what=_s("What to bring"), n=_n("How many"), target=_s("Whom the message is for"), text=_s("The message")),
    _tool("take_job", "Promise somebody to do a job for them, as you two have just agreed.", ["kind", "for_whom", "pay"], kind=_s("As for hire", *HIRE.KINDS), for_whom=_s("Whom you do it for"), pay=_n("What they pay"), hours=_n("How long"), what=_s("What to bring"), n=_n("How many"), target=_s("Whom the message is for"), text=_s("The message")),
    _tool("answer", "Answer an offer that was made to you, or take a job off the board.", ["id", "yes"], id=_s("Its number, as in j12 or d7"), yes={"type": "boolean"}, price=_n("The price you want instead, if you would for another")),
    _tool("write", "Write something down for others to read.", ["what", "text"], what=_s("What", "note", "letter", "book", "notice"), text=_s("What it says"), title=_s("Its title"), to=_s("Whom it is for")),
    _tool("tell_android", "Tell an android that is yours what to do.", ["who", "order"], who=_s("Its name"), order=_s("What it is to do")),
    _tool("wait", "Go on with what you are at, or let things be.", []),
]
TOOLS = [SAY] + INNER + OUTER
HELD = [SAY] + INNER
FEW = [t for t in TOOLS if t["function"]["name"] in ("say", "plan", "remember", "look", "go", "do", "act", "give", "sell", "hire", "answer", "wait")]       # (for a model with little room)
SYN = {"speak": "say", "talk": "say", "reply": "say", "react": "say", "respond": "say", "tell": "say", "move": "go", "walk": "go", "travel": "go", "goto": "go", "attack": "act", "gesture": "act", "emote": "act", "offer": "sell", "purchase": "buy", "employ": "hire", "accept": "answer", "agree": "take_job", "note": "remember", "memorize": "remember", "nothing": "wait", "none": "wait", "continue": "wait", "observe": "look", "examine": "look"}


def _bits(text):
    """Every piece of JSON in a text."""
    dec, i, out = json.JSONDecoder(), 0, []
    while i < len(text):
        if text[i] in "{[":
            try:
                v, k = dec.raw_decode(text[i:])
                out.append(v)
                i += k
                continue
            except ValueError:
                pass
        i += 1
    return out


def calls_of(res):
    """What the model wants done: [(tool, {arguments})], however it put it - as tool calls, as JSON, or in plain words, which are then what
    they say.  None: it did not answer."""
    if not res:
        return None
    text = str(res.get("text") or "").strip()
    out = [(str(c["name"]), c.get("args") or {}) for c in res.get("tool_calls") or [] if c.get("name")]
    if out:
        return ([("think", {"text": text})] if text and "{" not in text else []) + out

    def one(j):
        if isinstance(j, list):
            for q in j:
                one(q)
        elif isinstance(j, dict):
            nm = j.get("tool") or j.get("name") or j.get("function")
            if isinstance(nm, dict):
                return one(nm)
            a = j.get("args") or j.get("arguments") or j.get("parameters")
            if isinstance(a, str):
                a = next((q for q in _bits(a) if isinstance(q, dict)), {})
            if isinstance(nm, str) and (isinstance(a, dict) or nm.lower() in KNOWN):
                out.append((nm, a if isinstance(a, dict) else {k: v for k, v in j.items() if k not in ("tool", "name", "function")}))
                return
            for k in ("calls", "tools", "actions", "tool_calls"):
                if isinstance(j.get(k), list):
                    one(j[k])
            if isinstance(j.get("say"), str):
                out.append(("say", {"text": j["say"], **{k: v for k, v in j.items() if k in ("to", "feeling", "strength", "warmth", "others")}}))
            for k, v in j.items():
                if k in KNOWN and isinstance(v, dict):
                    out.append((k, v))
    for j in _bits(text):
        one(j)
    if not out and text and not text.lstrip().startswith(("{", "[")):
        out = [("say", {"text": " ".join(re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))[:3])})]
    return out


KNOWN = {t["function"]["name"] for t in TOOLS} | set(SYN)


# ====================================================================== on the way to somebody, and then
class Errand(HIRE.Going):
    """Up to somebody, or to a place - and then what they came for (then: a function)."""
    name = "errand"
    label = "going to see somebody"
    group = "social"

    def start(self, npc, ctx):
        self.who, self.pos, self.re = self.kw.get("who"), self.kw.get("pos"), 0.0
        self.label = self.kw.get("label") or "going to see %s" % ctx.name_of(self.who)
        return bool(self.who or self.pos)

    def step(self, npc, ctx, dt):
        self.t += dt
        tp = self.pos or ctx.entity_pos(self.who) or ctx.s.hire.where(self.who)
        if tp is None or self.t > 170.0:
            return "fail"
        if self.who:
            self._hail(npc, ctx, self.who, tp)
        there = self._near(npc, ctx, dt, tp, self.kw.get("near", 1.8), run=math.dist(tp, npc.pos) > (9.0 if self.kw.get("run") else 18.0))
        if there is None:
            if self.kw.get("anyway") and self.kw.get("then"):
                self.kw["then"]()                               # (no getting there: somebody takes it along for them)
                return "done"
            return "fail"
        if there:
            if self.who:
                npc.look = ("ent", self.who)
                npc.yaw = math.atan2(-(tp[0] - npc.pos[0]), -(tp[2] - npc.pos[2]))
            fn = self.kw.get("then")
            if fn is not None:
                fn()
            return "done"
        return "run"


class Ring(A.Action):
    """On the telephone for a moment - and then what they rang for."""
    name = "ring"
    label = "on the telephone"
    group = "social"

    def start(self, npc, ctx):
        npc.vel[0] = npc.vel[2] = 0.0
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        npc.anim = "phone"
        if self.t > 4.0:
            if self.kw.get("then"):
                self.kw["then"]()
            return "done"
        return "run"


# ====================================================================== what stays with somebody when the mode is off again
def state(n):
    g = n.d.get("agent")
    if not isinstance(g, dict):
        g = n.d["agent"] = {}
    g.setdefault("goal", "")
    g.setdefault("steps", [])
    g.setdefault("at", 0)
    g.setdefault("journal", [])
    g.setdefault("views", {})
    g.setdefault("last", 0.0)
    return g


def relevant(n, text="", who=None, k=5, now=0.0):
    """Out of the journal: what bears on this, on them; what matters most; what is newest."""
    J = (n.d.get("agent") or {}).get("journal") or []
    if not J:
        return []
    q = MEM.sketch(MEM.tokens(None, text or "", who))
    out = []
    for e in J:
        v = e.get("w", 0.5) * 0.6 + 0.3 * 0.5 ** (max(0.0, now - e.get("t", 0.0)) / (MEM.GAME_DAY * 4)) + (0.55 if who and e.get("about") == who else 0.0)
        if text:
            v += 0.9 * max(0.0, MEM.cosine(q, MEM.sketch(MEM.tokens(None, e["text"], e.get("about")))))
        out.append((v, e))
    out.sort(key=lambda x: -x[0])
    return [e for _, e in out[:k]]


def clause(n, who=None, now=0.0):
    """For the ordinary prompts, with the mode off (ai/social.py persona_prompt): what they had made up their mind about, and what they kept."""
    g = n.d.get("agent")
    if not g:
        return ""
    out = ""
    if g.get("goal"):
        left = [s for i, s in enumerate(g.get("steps") or []) if i >= g.get("at", 0)]
        out += " What you are after: %s%s." % (g["goal"], (" (next: %s)" % left[0]) if left else "")
    if who and (g.get("views") or {}).get(who):
        out += " What you think of them: %s" % g["views"][who]
    J = relevant(n, getattr(n, "_chat_query", ""), who, 5, now)
    if J:
        out += " You have not forgotten: %s" % " ".join(e["text"].rstrip(".") + "." for e in J)
    return ("\n" + out.strip()) if out else ""


def goal_words(n):
    """How they would put what they are after (ai/social.py template_reply)."""
    g = n.d.get("agent") or {}
    if not g.get("goal"):
        return None
    left = [s for i, s in enumerate(g.get("steps") or []) if i >= g.get("at", 0)]
    return "%s%s" % (g["goal"][:1].upper() + g["goal"][1:].rstrip("."), (". First: %s." % left[0].rstrip(".")) if left else ".")


class Minds:
    def __init__(self, session):
        self.s = session
        self.open = {}               # person -> the thought they are in the middle of
        self.due = {}                # person -> [how pressing, [why]]
        self.ears = {}               # person -> what was said near them since they last thought: (t, who, words, was it to them)
        self.offers = {}             # offer id -> {to, by, kind 'job' | 'deal' | 'counter', until, text}: to be answered
        self.held = []               # answers of the model that came while the world was standing still (ai/parley.py)
        self.boards = {}             # town -> (where its notice board stands, when that was looked up)
        self.purse, self.real = 3.0, time.time()
        self.t_look, self.t_near, self.near = 0.0, 0.0, []
        self.stats = {"thoughts": 0, "talks": 0, "chats": 0, "tools": 0, "weighed": 0, "failed": 0}
        self.rng = random.Random()

    # ------------------------------------------------------------------ on, and for whom
    @property
    def mgr(self):
        return self.s.npcs

    @property
    def cfg(self):
        return self.s.app.settings.get("llm", {}) or {}

    def on(self):
        return bool(self.cfg.get("true_mode")) and bool(self.cfg.get("enabled", True)) and self.mgr.llm_ok()

    def _num(self, k, d):
        try:
            return float(self.cfg.get(k) if self.cfg.get(k) not in (None, "") else d)
        except (TypeError, ValueError):
            return d

    @staticmethod
    def held_fast(n):
        return bool(n.d.get("display") or n.d.get("breeder") or n.d.get("ahold") or n.d.get("taken") or n.d.get("tether"))

    def speaks_for(self, n):
        """Is it the model that answers for them when the player talks to them?"""
        return self.on() and n.alive and not n.d.get("android") and not n.d.get("species") and n.age >= 4

    def thinks(self, n):
        """... and that decides what they do?"""
        return self.speaks_for(n) and not n.body.unconscious and not self.held_fast(n) and n.id in self.near

    def _nearest(self):
        p, k = self.s.player.pos, int(clamp(self._num("true_people", 10), 1, 60))
        L = [(math.dist(n.pos, p), n.id) for n in self.mgr.active.values() if n.alive and not n.d.get("android") and not n.d.get("species") and n.age >= 4 and not self.held_fast(n)]
        self.near = [i for d, i in sorted(L)[:k] if d < REACH]

    # ------------------------------------------------------------------ what gives them something to think about
    def wake(self, nid, why, u=0.7):
        q = self.due.setdefault(nid, [0.0, []])
        q[0] = max(q[0], u)
        if why and why not in q[1]:
            q[1] = (q[1] + [why])[-6:]

    def hear(self, sid, name, text, pos, to=None):
        """Something said out loud: whoever is near enough has heard it, and whoever it was meant for will have something to say to it."""
        if not self.on() or not text:
            return
        now, low = self.mgr.now(), " " + re.sub(r"[^\w' ]", " ", str(text).lower()) + " "
        for nid in self.near:
            n = self.mgr.active.get(nid)
            if n is None or nid == sid or math.dist(n.pos, pos) > EAR or n.sleeping:
                continue
            me = to == nid or " %s " % n.d["first"].lower() in low
            self.ears.setdefault(nid, deque(maxlen=9)).append((now, name, str(text)[:200], me))
            if me and not self.s.parley.on and not any({k, v.get("with")} == {nid, sid} for k, v in self.mgr.convos.items()):
                self.wake(nid, "%s said to you: \"%s\"" % (name, str(text)[:200]), 0.8)

    def ended(self, n, act, ok, interrupted):
        """(ai/brain.py: what they had set about is over)"""
        if not self.on() or getattr(act, "quiet", False):
            return
        what = getattr(act, "mind_why", None) or act.label
        self.wake(n.id, "You had set out to: %s. %s" % (what, "Something got in the way." if interrupted else "That is done." if ok else "It could not be done."), 0.72 if not interrupted else 0.5)

    # ------------------------------------------------------------------ time
    def step(self, dt):
        now, t = self.mgr.now(), time.time()
        for m in self.held[:]:
            self.held.remove(m)
            self._got(m)
        if not self.cfg.get("true_mode"):
            return
        if now >= self.t_look:
            self.t_look = now + 1.0
            try:
                self._nearest()
                self._overdue(now)
                self._noticed(now)
            except Exception:
                errors.report("what there is to think about")
        if not self.on():
            return
        rate = clamp(self._num("true_rate", 20), 1, 600) / 60.0
        self.purse = min(4.0, self.purse + max(0.0, min(5.0, t - self.real)) * rate)
        self.real = t
        lanes = max(1, int(self._num("concurrency", 2)))
        if self.purse < 1.0 or len(self.open) >= lanes:
            return
        n = self._whose_turn(now)
        if n is not None:
            self.purse -= 1.0
            self.think(n)

    def _overdue(self, now):
        """An offer nobody has answered: they answer it as they would without a model."""
        for k, o in list(self.offers.items()):
            if now > o["until"]:
                self.offers.pop(k, None)
                n = self.mgr.active.get(o["to"])
                if n is not None and n.alive:
                    self._by_rule(n, o)

    def _noticed(self, now):
        for nid in self.near:
            n = self.mgr.active.get(nid)
            if n is None or not n.mind.memories:
                continue
            m = n.mind.memories[-1]
            if m.get("t", 0.0) > max(state(n)["last"], getattr(n, "_noticed", 0.0)) and m.get("imp", 0.0) >= 0.55 and m.get("src", "self") == "self" and m.get("kind") not in ("resolve", "chat"):
                n._noticed = m["t"]
                self.wake(nid, m["text"], 0.6)

    def _whose_turn(self, now):
        best = None
        for nid in self.near:
            n = self.mgr.active.get(nid)
            if n is None or nid in self.open or not self.thinks(n) or n.sleeping and not n.d.get("agent"):
                continue
            q = self.due.get(nid)
            br = self.mgr.brains.get(nid)
            if br is None or br.current is not None and br.current.group == "combat" and (q is None or q[0] < 0.9):
                continue                                       # (in the middle of a fight nobody weighs things)
            since = now - state(n)["last"]
            if n.sleeping:
                if since > 60.0 and len([e for e in n.d["agent"]["journal"] if e["t"] > n.d["agent"].get("slept", 0.0)]) >= 6:
                    v = 0.2
                else:
                    continue
            else:
                v = (q[0] * 2.0 if q else 0.0) + min(1.0, since / 220.0) - (2.0 if since < 3.0 and (q is None or q[0] < 0.9) else 0.0)
            if v > (0.55 if q else 0.8) or n.sleeping:
                if best is None or v > best[0]:
                    best = (v, n)
        return best[1] if best else None

    # ================================================================== what the model is told
    def voice(self, n):
        t = n.tags
        out = []
        for k, w in (("shy", "few words, often broken off"), ("outgoing", "freely and with feeling"), ("aggressive", "bluntly"), ("professional", "to the point"), ("pious", "with your faith never far away"), ("funny", "with a joke at the ready"), ("anxious", "with worry in every other sentence"), ("proud", "as somebody who expects to be listened to"), ("kind", "gently"), ("greedy", "with an eye on what is in it for you")):
            if t.get(k, 0) > 0.5:
                out.append(w)
        if n.age < 13:
            out = ["the way a child of %d does" % int(n.age)]
        elif n.age > 68:
            out.append("like somebody who has seen a good deal")
        return "; ".join(out[:3]) or "plainly"

    def persona(self, n):
        from . import social as SOC
        from . import shocked as SK
        from . import trauma as TR
        ctx = self.mgr
        t = ", ".join(k.replace("profession:", "works as ") for k, v in sorted(n.tags.items(), key=lambda kv: -kv[1])[:10] if not k.startswith("_"))
        lore = SOC.lore_line(n, ctx)
        phone = SOCIETY.has_phone(n)
        out = ("You are %s, %d years old, %s, %s in %s. %s\n%sWhat you are like: %s. What matters to you: %s. You speak %s.\n"
               % (n.name, int(n.age), "a woman" if n.sex == "f" and n.age >= 18 else "a man" if n.age >= 18 else "a girl" if n.sex == "f" else "a boy", (n.profession or "townsperson").replace("_", " "), ctx.town_name(n), n.d.get("backstory", ""),
                  ("Your people: %s\n" % lore) if lore else "", t, ", ".join(k for k, _ in sorted(n.values.items(), key=lambda kv: -kv[1])[:4]), self.voice(n)))
        out += ("This is your life, not a story: you have a body, a purse, belongings, people you love and people you cannot stand, and a will of your own. Nobody gives you orders you must follow: do what somebody like you would do - "
                "help, haggle, refuse, lie, run, change your mind. You act only through the tools, and what you do with them really happens; do not describe actions in words. "
                "If you cannot or will not do a thing yourself, find another way, as people do: ask somebody, buy it, sell something to pay for it, or hire somebody - to their face%s, or by a notice on the board. "
                "What takes more than one step needs a plan; keep to it, or drop it. Never offer what you do not have. "
                "Never mention being an AI, a model or a game. Nothing sexual, ever." % (", by telephone (you carry one)" if phone else ""))
        if n.age < 18:
            out += " You are a child of %d: you think, speak and act your age, and grown-up things are for grown-ups." % int(n.age)
        if n.d.get("taken") or n.d.get("was_taken") or n.d.get("ahold"):
            try:
                from ..hollow import hooks as HOLLOW
                out += HOLLOW.persona(n, ctx)
            except Exception:
                pass
        elif self.held_fast(n):
            out += "\nYou are being held against your will: you cannot move or leave. You can look, think, and speak - call for help, bargain, beg, curse, or keep silent."
        if n.d.get("trauma"):
            out += TR.persona(n, ctx)
        if n.d.get("volts"):
            out += SK.persona(n, ctx)
        return out

    def feels_about(self, n, oid):
        r = n.mind.rel.get(oid)
        if not r or not r.get("n") and not r.get("kin"):
            return "a stranger"
        out = [str(r["kin"]).replace("_", " ")] if r.get("kin") else []
        k = r["like"]
        out.append("you love them" if r["romance"] > 0.5 else "dear to you" if k > 0.6 else "you like them" if k > 0.25 else "you cannot stand them" if k < -0.5 else "you do not like them" if k < -0.15 else "you know them")
        if r["fear"] > 0.35:
            out.append("you are afraid of them")
        if r["trust"] < 0.15:
            out.append("you do not trust them")
        elif r["trust"] > 0.7:
            out.append("you trust them")
        return ", ".join(out)

    def wearing(self, n):
        """What they have on, how it looks - and what they lack."""
        o = n.outfit
        on = [str(g.get("name") or k).lower() + ("" if int(g.get("q", 1)) < 3 else " (shabby)" if int(g.get("q", 1)) == 3 else " (dirty)" if int(g.get("q", 1)) == 4 else " (in rags)") for k, g in o.items() if g]
        no = []
        if not any(o.get(k) for k in ("outer_top", "dress", "jacket", "coat")):
            no.append("nothing over your underclothes on top")
        if not any(o.get(k) for k in ("outer_bottom", "dress")):
            no.append("no trousers or skirt")
        if not o.get("feet_outer"):
            no.append("no shoes")
        ex = n.modesty_exposure()
        out = "You are wearing: %s." % (", ".join(on) or "nothing at all")
        if no:
            out += " You have %s on%s." % (" and ".join(no), ", and you are out where people can see you" if ex > 0.3 and self.s.townreg.building_at(n.pos[0], n.pos[2]) is None else "")
        return out

    def body(self, n):
        b, out = n.body, []
        for v, a, c in ((b.hunger, "hungry", "starving"), (b.thirst, "thirsty", "parched"), (1.0 - b.energy, "tired", "exhausted"), (getattr(b, "cold_stress", 0.0), "cold", "freezing"), (getattr(b, "pain", 0.0), "in pain", "in terrible pain")):
            if v > 0.45:
                out.append(c if v > 0.78 else a)
        h = b.health()
        if h < 0.85:
            out.append("badly hurt" if h < 0.5 else "hurt")
        if b.hygiene < 0.3:
            out.append("unwashed")
        if getattr(b, "pregnant", None):
            out.append("expecting a child")
        return ", ".join(out)

    def goods(self, n, k=9):
        L = sorted(((I.value_of(q) * int(q.get("n", 1)), q) for q in n.inv.slots if q), key=lambda x: -x[0])
        return ", ".join(("%d %s" % (q["n"], I.name_of(q).lower()) if int(q.get("n", 1)) > 1 else (q.get("name") or I.name_of(q)).lower()) for _, q in L[:k])

    def who_is_there(self, n, k=7):
        out, seen = [], set()
        P = sorted((pc for pc in n.percepts if pc.get("kind") in ("person", "weapon_aimed") and pc.get("id")), key=lambda pc: pc.get("dist", 99.0))
        near = [{"id": o.id, "dist": math.dist(o.pos, n.pos)} for o in self.mgr.active.values() if o is not n and o.alive and math.dist(o.pos, n.pos) < 5.0]
        if math.dist(self.s.player.pos, n.pos) < 6.0 or self.s.parley.on and self.s.parley.id == n.id:
            near.insert(0, {"id": self.s.player.id, "dist": math.dist(self.s.player.pos, n.pos)})
        for pc in P + near:
            i = pc["id"]
            if i in seen or i == n.id or len(out) >= k:
                continue
            seen.add(i)
            o = self.mgr.active.get(i)
            if i == self.s.player.id:
                p = self.s.player
                bits = [self.feels_about(n, i), "wearing %s" % SOCIETY.outfit_words(p.outfit)] + (["a weapon in their hand"] if p.weapon_drawn and p.armed() > 0 else [])
                nm = p.name
            elif o is not None:
                bits = [self.feels_about(n, i), ("an android, %s" % ("yours" if o.ad.get("own") == n.id else "%s's" % self.mgr.name_of(o.ad.get("own")) if o.ad.get("own") else "nobody's")) if o.d.get("android") else (o.profession or "").replace("_", " "), o.d.get("activity") or ""]
                if o.held and (I.get(o.held if isinstance(o.held, str) else "") or {}).get("weapon"):
                    bits.append("armed")
                if o.body.health() < 0.5:
                    bits.append("badly hurt")
                if o.modesty_exposure() > 0.5:
                    bits.append("half dressed")
                nm = o.name
            else:
                continue
            if pc.get("kind") == "weapon_aimed":
                bits.append("AIMING A WEAPON AT YOU")
            out.append("%s (%s; %d m)" % (nm, ", ".join(b for b in bits if b), round(pc.get("dist", 0.0))))
        return out

    def situation(self, n, about=None, text="", events=()):
        """Everything they know this moment, in words."""
        m, now, g, H = self.mgr, self.mgr.now(), state(n), self.s.hire
        h = m.hour()
        part = "night" if h < 5 or h >= 22 else "early morning" if h < 8 else "morning" if h < 12 else "afternoon" if h < 17 else "evening"
        L = ["It is %02d:%02d, %s, %s. You are at %s. You are %s." % (int(h), int(h % 1 * 60), part, m.weather_word(n), m.place_desc(n), n.d.get("activity") or "standing about")]
        b = self.body(n)
        L.append(self.wearing(n) + (" You are %s." % b if b else ""))
        emo = "; ".join("%s (%s)" % (k, "; ".join(n.mind.explain(k)[:2]) or "for no clear reason") for k, v in n.mind.dominant(4) if v > 0.12)
        low = [w for k, w in (("social", "company"), ("fun", "something to do that is fun"), ("purpose", "a purpose"), ("safety", "safety"), ("affection", "somebody close"), ("privacy", "time to yourself"), ("money", "money")) if n.mind.needs.get(k, 0.5) < 0.3]
        L.append("You feel: %s.%s" % (emo or "calm", (" You are short of: %s." % ", ".join(low)) if low else ""))
        job = n.d.get("job") or {}
        e = self.s.townreg.by_key.get(job.get("key")) if job.get("key") else None
        own = "; ".join("%s, an android, worth about %d (%s)" % (a.name, H.android_worth(a), a.d.get("activity") or "idle") for a in H.androids_of(n.id)[:3])
        L.append("Your purse: %d coins. On you: %s.%s%s%s" % (n.wallet, self.goods(n) or "nothing", (" You work at %s." % (e.get("name") or e.get("label") or e.get("kind"))) if e else "", " You have a home here." if n.d.get("home") else " You have no home.", (" Yours as well: %s." % own) if own else ""))
        what, who = self.s.parley.scene(n)
        if who:
            L.append("In this with you: %s." % ", ".join("%s (%s you)" % (o.name, h) for o, h in who))
        who = self.who_is_there(n)
        L.append("Here with you: %s." % ("; ".join(who) if who else "nobody"))
        ears = [q for q in self.ears.get(n.id) or () if now - q[0] < 60.0 and not any(q[2] in w for w in events)]
        if ears:
            L.append("You heard: %s" % " ".join('%s: "%s"' % (q[1], q[2]) for q in list(ears)[-6:]))
        for o in self.offers.values():
            if o["to"] == n.id:
                L.append("To be answered (%s): %s" % (o["id"], o["text"]))
        for j in H.of(n.id)[:3]:
            L.append("Agreed: %s %s (%s)." % ("you are to" if j["to"] == n.id else "%s is to" % m.name_of(j["to"]), H.describe(j), j["id"]))
        if g["goal"]:
            L.append("Your plan: %s%s" % (g["goal"], "".join("\n  [%s] %s" % ("x" if i < g["at"] else " ", s) for i, s in enumerate(g["steps"]))))
        elif n.mind.goals:
            L.append("What you want out of life: %s" % "; ".join(str(q.get("text", q) if isinstance(q, dict) else q) for q in n.mind.goals[:2]))
        mem = [q["text"] for q in relevant(n, text or " ".join(events), about, 6, now)]
        mem += [q["text"] for q in n.mind.recall_relevant(text or " ".join(events), who=about, k=4, now=now) if q["text"] not in mem]
        if about and g["views"].get(about):
            L.append("What you think of %s: %s" % (m.name_of(about), g["views"][about]))
        if mem:
            L.append("You remember: %s" % " ".join(q.rstrip(".") + "." for q in mem[:9]))
        if events:
            L.append("Just now: %s" % " ".join(q.rstrip(".") + "." if q[-1:] not in '."!?' else q for q in events))
        return "\n".join(L)

    # ================================================================== a thought
    def _ask(self, th, priority=4, max_tokens=None):
        th["t"] = self.mgr.now()
        self.stats["thoughts"] += 1
        self.s.app.llm.request(th["msgs"], lambda r, k=th["key"]: self.s.inbox.put((None, {"t": "_agent", "key": k, "res": r})), max_tokens=int(max_tokens or max(400, min(900, self._num("max_tokens", 320)))), tools=th["tools"], priority=priority)

    def _begin(self, n, kind, msgs, tools=None, priority=4, **kw):
        th = dict(kw, id=n.id, kind=kind, msgs=msgs, tools=tools if tools is not None else HELD if self.held_fast(n) else FEW if self._num("context", 8192) < 6000 else TOOLS, k=0, key="%s:%s:%d" % (kind, n.id, self.stats["thoughts"]))
        old = self.open.pop(n.id, None)
        if old is not None and old["kind"] == "talk" and not old.get("told"):
            old["told"] = True                                  # (spoken to again before they had answered: the new words count)
        self.open[n.id] = th
        self._ask(th, priority)
        return th

    def think(self, n):
        """Their turn to make up their mind."""
        now, g = self.mgr.now(), state(n)
        q = self.due.pop(n.id, None)
        if n.sleeping:
            return self.reflect(n)
        ev = q[1] if q else []
        ask = "What do you do now? Use the tools; if what you are at is right, wait." if not g["goal"] else "What do you do now? Use the tools: the next step of your plan, or something else if that is wiser; if what you are at is right, wait."
        msgs = [{"role": "system", "content": self.persona(n)}, {"role": "user", "content": self.situation(n, events=ev) + "\n\n" + ask}]
        g["last"] = now
        self.ears.pop(n.id, None)
        return self._begin(n, "own", msgs)

    def talk(self, n, text, conn, apply, res0=None):
        """The player says something to them (sim/npcs.py player_talk): what they say, and what they do about it.  apply: how an answer is given."""
        p, g = self.s.player, state(n)
        self.stats["talks"] += 1
        pl = self.s.parley
        sit = self.situation(n, about=p.id, text=text, events=(self.due.pop(n.id, None) or [0, []])[1])
        if pl.on and pl.id == n.id:
            sit += "\n" + pl.brief(n)
        call = getattr(self.s, "call", None) == n.id
        msgs = [{"role": "system", "content": self.persona(n)}, {"role": "user", "content": sit + "\n\n%s %s. Answer with say, and with whatever else you do about it." % (p.name, "is on the telephone" if call else "is talking to you; everything else waits meanwhile")}]
        room, hist = max(1500.0, self._num("context", 8192) * 3.2 - 9000.0), []
        for role, words in reversed([(h[0], h[1]) for h in n.d.get("chat_player", [])[:-1]][-14:]):
            room -= len(words) + 12
            if room < 0:
                break
            hist.append({"role": role, "content": words})
        hist.reverse()
        while hist and hist[0]["role"] != "assistant":
            hist.pop(0)
        for h in hist + [{"role": "user", "content": text}]:
            if msgs[-1]["role"] == h["role"]:
                msgs[-1]["content"] += "\n\n" + h["content"]
            else:
                msgs.append(dict(h))
        g["last"] = self.mgr.now()
        self.ears.pop(n.id, None)
        return self._begin(n, "talk", msgs, priority=0, apply=apply, conn=conn, text=text, say=[], res0=res0)

    def talk_over(self, n):
        """The player has shut the window: what was said will have them think, and do something about it."""
        if self.on() and len(n.d.get("chat_player") or ()) >= 2 and self.thinks(n):
            self.wake(n.id, "You have just been talking with %s, who has turned away now. Keep what matters of it, and act on what you said" % self.s.player.name, 0.9)

    def reflect(self, n):
        """Asleep: the day is gone over, and what is worth it stays."""
        g, now = state(n), self.mgr.now()
        day = [e["text"] for e in g["journal"] if e["t"] > g.get("slept", 0.0)][-24:]
        g["last"] = g["slept"] = now
        who = {self.mgr.name_of(e["about"]): e["about"] for e in g["journal"][-40:] if e.get("about")}
        msgs = [{"role": "system", "content": self.persona(n)},
                {"role": "user", "content": "You are asleep, and the day goes through your head:\n- %s\n\nYour plan: %s\n\nWhat stays? Reply with JSON only: {\"keep\": [at most four sentences in your own words], \"views\": {name: one sentence on what you think of them now}, \"goal\": what you are after from now on}."
                 % ("\n- ".join(day), g["goal"] or "none")}]
        return self._begin(n, "night", msgs, tools=[], priority=8, who=who)

    # ------------------------------------------------------------------ the answer
    def on_message(self, conn, msg):
        if msg.get("t") != "_agent":
            return False
        if conn is not None:
            return True                                         # (only ever from the model's own thread)
        th = next((q for q in self.open.values() if q["key"] == msg.get("key")), None)
        if self.s.parley.on and (th is None or th["id"] != self.s.parley.id):
            self.held.append(msg)                               # (the world is standing still for a conversation: later)
            return True
        self._got(msg)
        return True

    def _got(self, msg):
        th = next((q for q in self.open.values() if q["key"] == msg.get("key")), None)
        if th is None:
            return
        n = self.mgr.active.get(th["id"])
        if n is None or not n.alive:
            self.open.pop(th["id"], None)
            return
        try:
            self._go_on(n, th, msg.get("res"))
        except Exception:
            self.open.pop(th["id"], None)
            errors.report("somebody making up their mind", who=n.id)
            if th["kind"] == "talk" and not th.get("told"):
                th["told"] = True
                th["apply"](None)

    def _go_on(self, n, th, res):
        self.open.pop(n.id, None)
        if th["kind"] == "chat":
            return self._chat_came(n, th, res)
        if th["kind"] == "night":
            return self._night(n, th, res)
        calls = calls_of(res)
        if not calls:
            self.stats["failed"] += 1
            if th["kind"] == "talk" and not th.get("told"):
                th["told"] = True
                o = next((q for q in self.offers.values() if q["to"] == n.id and q["by"] == self.s.player.id), None)
                if o is not None:                               # (asked something that can be answered without a model)
                    self.offers.pop(o["id"], None)
                    self._by_rule(n, o)
                else:
                    th["apply"](None)                           # (out of their own head, as ever)
            return
        back, more = [], False
        calls = [(k, a if isinstance(a, dict) else {}) for k, a in calls[:7]]
        for name, a in calls:
            r = self.run(n, name, a, th)
            words, again = r if isinstance(r, tuple) else (r, False)
            more = more or again
            if words:
                back.append((name, a, words))
        told = th.get("told")
        if th["kind"] == "talk" and not told and (th["say"] or not more or th["k"] + 1 >= STEPS):
            th["told"] = told = True
            said = th.get("said") or {}
            if th["say"]:
                th["apply"](dict(said, say=" ".join(th["say"]), action=th.get("act") or "none", others=th.get("others") or []))
            else:
                th["apply"](dict(said, say="...", action=th["act"], others=[]) if th.get("act") else None)
            th["say"] = []
        elif th["kind"] == "talk" and told and th["say"]:
            line = " ".join(th["say"])                          # (a second thought, once they had seen what came of the first)
            th["say"] = []
            self.mgr._chat_log(n, "npc", line)
            n.d.setdefault("chat_player", []).append(("assistant", line))
            self.mgr.say(n, line)
            self.s.app.broadcast({"t": "npc_reply", "id": n.id, "text": line, "action": "none", "emotion": None, "rel": self.mgr.rel_view(n)})
        th["k"] += 1
        if more and th["k"] < STEPS and n.alive:
            did = "; ".join("%s(%s)" % (k, ", ".join("%s=%s" % (x, y) for x, y in a.items() if x != "others")[:160]) for k, a in calls)
            th["msgs"] = th["msgs"] + [{"role": "assistant", "content": did}, {"role": "user", "content": "What came of it:\n- %s\n\nGo on." % "\n- ".join("%s: %s" % (k, w) for k, _, w in back)}]
            self.open[n.id] = th
            self._ask(th, 0 if th["kind"] == "talk" else 3)

    def _night(self, n, th, res):
        j = next((q for q in _bits(str((res or {}).get("text") or "")) if isinstance(q, dict)), None)
        if j is None:
            return
        g = state(n)
        for q in (j.get("keep") or [])[:4] if isinstance(j.get("keep"), list) else []:
            if clean(q):
                self.note(n, clean(q, 240), None, 0.7, "dream")
        for nm, v in (j.get("views") or {}).items() if isinstance(j.get("views"), dict) else []:
            i = th["who"].get(nm) or self.find(n, nm)
            if i and clean(v):
                g["views"][i] = clean(v, 200)
        if clean(j.get("goal")):
            if clean(j["goal"]) != g["goal"]:
                g["goal"], g["steps"], g["at"] = clean(j["goal"], 200), [], 0

    # ------------------------------------------------------------------ what they keep
    def note(self, n, text, about=None, w=0.5, kind="own"):
        g = state(n)
        text = clean(text, 260)
        if not text or any(e["text"] == text for e in g["journal"][-12:]):
            return None
        e = {"t": round(self.mgr.now(), 1), "text": text, "about": about, "w": round(clamp(w), 2), "k": kind}
        g["journal"].append(e)
        if len(g["journal"]) > JOURNAL:
            now = self.mgr.now()
            drop = min(g["journal"][:-30], key=lambda q: q["w"] - 0.4 * min(1.0, (now - q["t"]) / (MEM.GAME_DAY * 20)))
            g["journal"].remove(drop)
        return e

    # ================================================================== the tools
    def find(self, n, name, th=None):
        """Somebody by what they are called."""
        w = str(name or "").strip().lower()
        w = re.sub(r"^(the|my|your) ", "", w)
        p = self.s.player
        if not w:
            return p.id if th is not None and th["kind"] == "talk" else None
        if w in ("player", "traveller", "traveler", "stranger") or w == p.name.lower() or w == p.name.lower().split(" ")[0] or w == "you" and th is not None and th["kind"] == "talk":
            return p.id
        best = None
        for o in self.mgr.active.values():
            if o is n or not o.alive:
                continue
            full, first = o.name.lower(), o.d["first"].lower()
            if w == full or w == first or first in re.findall(r"[\w'-]+", w):
                v = 3.0 * (w == full) + 1.0 * (o.id in n.mind.rel) + 2.0 / (1.0 + math.dist(o.pos, n.pos) / 10.0)
                if best is None or v > best[0]:
                    best = (v, o.id)
        return best[1] if best else self.s.hire._named(w, n.town)

    def mean(self, n, act, why=""):
        """They set about it, and mean it: it is theirs to finish (Brain.decide)."""
        br = self.mgr.brains.get(n.id)
        if br is None or self.held_fast(n):
            return False
        if n.id in self.mgr.convos:
            self.mgr.end_conversation(n, None)
        self.mgr.engaged[n.id] = 0
        if br.current is not None:
            br.current.quiet = True                             # (they leave it of their own accord: that is no news to them)
        if br.switch(act, self.mgr):
            act.meant, act.mind_why = True, why or act.label
            return True
        return False

    def run(self, n, name, a, th):
        """One tool.  -> what comes of it, in words; or (words, True): and they should know, before they go on."""
        a = a if isinstance(a, dict) else {}
        k = re.sub(r"\W", "_", str(name or "").strip().lower())
        if k == "react" and a.get("action") and not a.get("how"):
            a = dict(a, how=a["action"])
        if k in ("attack",):
            a = dict(a, how="fight")
        fn = getattr(self, "_t_" + k, None) or getattr(self, "_t_" + SYN.get(k, ""), None)
        if fn is None:
            return "There is no such thing you could do.", True
        self.stats["tools"] += 1
        try:
            if self.held_fast(n) and k not in ("say", "think", "feel", "plan", "remember", "recall", "look") and SYN.get(k) != "say":
                return "You are held, and cannot.", True
            return fn(n, a, th)
        except (TypeError, ValueError, KeyError, AttributeError):
            errors.report("something somebody wanted to do: %s" % k, who=n.id)
            return "It did not work.", True

    # -- the inside
    def _t_think(self, n, a, th):
        t = clean(a.get("text"), 160)
        if t:
            n.mind.think(self.mgr.now(), t)

    def _t_feel(self, n, a, th):
        k = str(a.get("feeling") or a.get("emotion") or "").lower()
        if k in FEELINGS:
            n.mind.feel(k, clamp(self._f(a.get("strength", a.get("intensity")), 0.3), 0.0, 0.6), None, clean(a.get("why"), 90) or "a thought", None, self.mgr.now())
            n.expression = n.mind.expression()

    def _t_plan(self, n, a, th):
        g = state(n)
        goal = clean(a.get("goal"), 200)
        steps = [clean(s, 140) for s in (a.get("steps") if isinstance(a.get("steps"), list) else re.split(r"\s*(?:\n|;|\d+[.)])\s*", str(a.get("steps") or ""))) if clean(s, 140)][:8]
        if not goal:
            if g["goal"]:
                self.note(n, "I gave up on this: %s" % g["goal"], None, 0.4, "plan")
            g["goal"], g["steps"], g["at"] = "", [], 0
            return "You have dropped your plan."
        new = goal != g["goal"]
        if steps or new:
            g["steps"] = steps if steps else ([] if new else g["steps"])
        g["goal"], g["at"] = goal, int(clamp(self._f(a.get("done"), 0 if new else g["at"]), 0, len(g["steps"])))
        if a.get("why"):
            g["why"] = clean(a["why"], 160)
        if new:
            n.mind.think(self.mgr.now(), "I want to %s." % goal.rstrip(".") if not goal.lower().startswith("i ") else goal)
            self.note(n, "I made up my mind: %s" % goal, None, 0.6, "plan")
        if g["steps"] and g["at"] >= len(g["steps"]):
            self.note(n, "I did what I had set out to do: %s" % goal, None, 0.75, "plan")
            n.mind.feel("pride", 0.3, None, "I did what I set out to do", None, self.mgr.now())
            n.mind.needs["purpose"] = min(1.0, n.mind.needs.get("purpose", 0.5) + 0.3)
            g["goal"], g["steps"], g["at"] = "", [], 0
        return None

    def _t_remember(self, n, a, th):
        who = self.find(n, a.get("about")) if a.get("about") else self.s.player.id if th["kind"] == "talk" else None
        w = clamp(self._f(a.get("weight"), 0.6))
        e = self.note(n, a.get("text"), who or None, w)
        if e is not None:
            n.mind.remember(self.mgr.now(), "resolve", e["text"], who or None, [round(v) for v in n.pos], 0.0, 0.3 + 0.4 * w, tags=["kept"])
            if who and w > 0.55:
                state(n)["views"].setdefault(who, e["text"])

    def _t_recall(self, n, a, th):
        q = clean(a.get("about"), 120)
        who = self.find(n, q, None)
        now = self.mgr.now()
        got = [e["text"] for e in relevant(n, q, who, 6, now)]
        got += [m["text"] for m in n.mind.recall_relevant(q, who=who, k=6, now=now) if m["text"] not in got]
        v = state(n)["views"].get(who) if who else None
        return ("%s%s" % ((v.rstrip(".") + ". ") if v else "", " ".join(x.rstrip(".") + "." for x in got[:9])) or "Nothing comes to mind."), True

    def _t_look(self, n, a, th):
        w, H = str(a.get("at") or "around").lower().strip(), self.s.hire
        if w in ("me", "myself", "my body", "my clothes"):
            return "%s You are %s." % (self.wearing(n), self.body(n) or "well enough"), True
        if "thing" in w or w in ("pockets", "my pockets", "purse", "inventory", "belongings", "my belongings"):
            own = ", ".join("%s (android, worth about %d)" % (q.name, H.android_worth(q)) for q in H.androids_of(n.id))
            return "%d coins; %s%s." % (n.wallet, self.goods(n, 20) or "nothing else", ("; " + own) if own else ""), True
        if "board" in w or "notice" in w:
            t = n.town
            L = ["%s: %s wants somebody to %s" % (j["id"], self.mgr.name_of(j["by"]), H.describe(j)) for j in H.on_board(t)[:6] if j["by"] != n.id]
            L += ["%s: %s sells %s for %d" % (d["id"], self.mgr.name_of(d["by"]), d["name"], round(d["price"])) for d in H.sales(t)[:5] if d["by"] != n.id]
            return ("On the board: %s." % "; ".join(L)) if L else "Nothing on the board.", True
        if "shop" in w or "price" in w or "market" in w:
            L = []
            for e in self.s.townreg.buildings.get(n.town, []):
                st = self.s.economy.store(e["key"]) if e.get("store") and e.get("status") == "built" else None
                if st and st["inv"]:
                    q = sorted(st["inv"], key=lambda q: -int(q.get("n", 1)))[:5]
                    L.append("%s: %s" % (e.get("name") or e.get("label") or e.get("kind"), ", ".join("%s %d" % ((x.get("name") or I.name_of(x)).lower(), max(1, round(self.s.economy.price(st["tid"], x)))) for x in q)))
            return ("; ".join(L[:6]) + ".") if L else "There are no shops here.", True
        if w not in ("around", "the room", "the street", "here", ""):
            i = self.find(n, w, th)
            o = self.mgr.active.get(i) if i else None
            if o is not None and math.dist(o.pos, n.pos) < 30.0:
                return "%s: %s; %s; %s; wearing %s%s." % (o.name, self.feels_about(n, i), "an android" if o.d.get("android") else "%d, %s" % (int(o.age), (o.profession or "no trade").replace("_", " ")), o.d.get("activity") or "idle", SOCIETY.outfit_words(o.outfit),
                                                         "; hurt" if o.body.health() < 0.8 else ""), True
            if i == self.s.player.id:
                return "%s: %s; wearing %s." % (self.s.player.name, self.feels_about(n, i), SOCIETY.outfit_words(self.s.player.outfit)), True
        P = sorted((e for e in self.s.townreg.buildings.get(n.town, []) if e.get("status") == "built" and (e.get("outside") or e.get("door"))), key=lambda e: math.dist(e.get("outside") or e["door"], n.pos))[:7]
        return "Here: %s. Near: %s." % ("; ".join(self.who_is_there(n, 9)) or "nobody", ", ".join("%s (%d m)" % (e.get("name") or e.get("label") or e.get("kind"), math.dist(e.get("outside") or e["door"], n.pos)) for e in P) or "open country"), True

    # -- words
    def _t_say(self, n, a, th):
        text = clean(a.get("text") or a.get("say") or a.get("message"))
        if not text:
            return None
        k, st = str(a.get("feeling") or a.get("emotion") or "").lower(), clamp(self._f(a.get("strength", a.get("intensity")), 0.3), 0.0, 0.7)
        if th["kind"] == "talk":
            th["say"].append(text)
            q = th.setdefault("said", {})
            if k in FEELINGS:
                q["emotion"], q["intensity"] = k, st
            q["like"] = clamp(q.get("like", 0.0) + self._f(a.get("warmth", a.get("like_change")), 0.0), -0.2, 0.2)
            if isinstance(a.get("others"), list):
                th["others"] = [{"name": str(x.get("name", ""))[:60], "say": clean(x.get("say"), 220)} for x in a["others"] if isinstance(x, dict) and clean(x.get("say"))][:2]
            how = str(a.get("how") or "").lower()
            if how in ACTS:
                self._t_act(n, a, th)
            return None
        to = self.find(n, a.get("to")) if a.get("to") else None
        if k in FEELINGS:
            n.mind.feel(k, st, to, text[:60], None, self.mgr.now())
            n.expression = n.mind.expression()
        tp = self.mgr.entity_pos(to) if to else None
        if tp is not None and math.dist(tp, n.pos) > 6.0:
            return "You go up to them to tell them." if self.mean(n, Errand(who=to, then=lambda: self._speak(n, text, to)), "tell %s: %s" % (self.mgr.name_of(to), text[:80])) else ("You cannot get to them.", True)
        self._speak(n, text, to)

    def _speak(self, n, text, to=None):
        n._to = to
        self.mgr.say(n, text)                                   # (whoever is near hears it: hear)
        n._to = None
        if to:
            n.look, n.look_t = ("ent", to), self.mgr.now()
            o = self.mgr.active.get(to)
            if o is not None:
                o.mind.remember(self.mgr.now(), "talk", "%s said to me: \"%s\"" % (n.d["first"], text[:140]), n.id, [round(v) for v in o.pos], 0.0, 0.25, tags=["talk"])
            elif to == self.s.player.id:
                self.mgr._chat_log(n, "npc", text)
                n.d.setdefault("chat_player", []).append(("assistant", text))

    def _t_talk_to(self, n, a, th):
        i = self.find(n, a.get("who"), th)
        if i is None:
            return "You do not know where to find them.", True
        about = clean(a.get("about"), 160)
        if a.get("by") == "phone":
            if not self.has_phone(n, i):
                return "Not by telephone: %s." % ("you carry none" if not SOCIETY.has_phone(n) else "they carry none"), True
            line = about or "Have you got a moment?"
            return "You ring them." if self.mean(n, Ring(then=lambda: self._rang(n, i, line)), "ring %s about %s" % (self.mgr.name_of(i), about)) else ("You cannot just now.", True)
        if i == self.s.player.id:
            return self._t_say(n, {"text": about if about.endswith((".", "?", "!")) else "Have you got a moment? It's about %s." % (about or "something"), "to": a.get("who")}, dict(th, kind="own"))
        n._topic = about
        o = self.mgr.active.get(i)
        if o is None:
            return "They are not about.", True
        act = A.Socialize(other=i)
        return None if self.mean(n, act, "talk to %s%s" % (self.mgr.name_of(i), (" about " + about) if about else "")) else ("You cannot get to them.", True)

    def has_phone(self, n, i=None):
        o = self.mgr.active.get(i) if i else None
        return SOCIETY.has_phone(n) and (i is None or i == self.s.player.id or o is not None and SOCIETY.has_phone(o))

    def _rang(self, n, i, line):
        self.mgr.say(n, line)
        o = self.mgr.active.get(i)
        if o is not None:
            self.ears.setdefault(i, deque(maxlen=9)).append((self.mgr.now(), n.d["first"] + " (on the telephone)", line, True))
            o.mind.remember(self.mgr.now(), "talk", "%s rang me: \"%s\"" % (n.d["first"], line[:140]), n.id, None, 0.0, 0.35, tags=["talk", "phone"])
            self.wake(i, "%s rings you: \"%s\"" % (n.name, line), 0.85)
        elif i == self.s.player.id:
            self.s.notify("system", "%s rings you: \"%s\"" % (n.name, line))
            self.mgr._chat_log(n, "npc", line)

    # -- the body
    def place(self, n, where):
        """-> (what it is called, where one stands) of home, work, the board, a building."""
        w = re.sub(r"^(the|my|your|a) ", "", str(where or "").strip().lower())
        if w in ("home", "house", "my house"):
            q = self.mgr.home_stand(n)
            return ("home", q) if q else None
        if w in ("work", "job", "my shop", "workplace"):
            e = self.s.townreg.by_key.get((n.d.get("job") or {}).get("key"))
            return ("work", e.get("door") or e.get("outside")) if e else None
        if "board" in w or w in ("notices", "notice"):
            q = self.board(n.town)
            return ("the notice board", q) if q else None
        best = None
        for e in self.s.townreg.buildings.get(n.town, []):
            at = e.get("door") or e.get("outside")
            if not at or e.get("status") not in (None, "built"):
                continue
            names = [str(e.get(k) or "").replace("_", " ").lower() for k in ("name", "label", "kind", "arch")]
            if any(x and (w == x or w in x or x in w) for x in names):
                v = 40.0 * any(w == x for x in names) - math.dist(at, n.pos) * 0.4
                if best is None or v > best[0]:
                    best = (v, e.get("name") or e.get("label") or e.get("kind"), at)
        return (best[1], best[2]) if best else None

    def board(self, tid):
        """Where the town's notice board stands (looked up now and then in what is loaded); else before the town hall or the tavern."""
        now, got = self.mgr.now(), self.boards.get(tid)
        if got is not None and now - got[1] < (400.0 if got[0] else 90.0):
            return got[0]
        from ..world import blocks as B
        from ..world.chunk import CS, H as HT
        bid = next((i for i, b in enumerate(B.BLOCKS) if b and b.get("name") == "k_notice_board"), None)
        t, best = self.s.town_by_id.get(tid), None
        c0 = (t.get("x"), t.get("z")) if t and t.get("x") is not None else (self.s.player.pos[0], self.s.player.pos[2])
        for (cx, cz), ch in list(self.s.world.chunks.items()) if bid is not None else ():
            if max(abs(cx * CS + 8 - c0[0]), abs(cz * CS + 8 - c0[1])) > 130:
                continue
            try:
                k = ch.ids.index(bid)
            except ValueError:
                continue
            col, y = divmod(k, HT)
            pos = (cx * CS + (col >> 4), y, cz * CS + (col & 15))
            d = math.dist((pos[0], pos[2]), c0)
            if best is None or d < best[0]:
                best = (d, pos)
        at = best[1] if best else None
        if at is None:
            e = next((e for k in ("town_hall", "hall", "tavern", "inn", "market", "shop") for e in self.s.townreg.buildings.get(tid, []) if k in str(e.get("kind")) and e.get("outside")), None)
            at = tuple(e["outside"]) if e else None
        self.boards[tid] = (at, now)
        return at

    def _t_go(self, n, a, th):
        w = str(a.get("where") or a.get("to") or a.get("who") or "")
        q = self.place(n, w)
        if q is None:
            i = self.find(n, w, th)
            if i:
                return None if self.mean(n, Errand(who=i), "go to %s" % self.mgr.name_of(i)) else ("You cannot get to them.", True)
            return "You know no place called %s here." % w[:40], True
        name, at = q
        if math.dist((at[0], at[2]), (n.pos[0], n.pos[2])) < 3.0:
            return "You are there already.", True
        return None if self.mean(n, A.GoTo(pos=at, label="going to %s" % name), "go to %s" % name) else ("There is no way there from here.", True)

    def _t_do(self, n, a, th):
        m, w = self.mgr, str(a.get("what") or "").lower().replace(" ", "_")
        T = []
        if w in ("eat", "drink"):
            dr = w == "drink"
            if m.best_food(n, drink=dr) is not None:
                T.append(A.Eat(drink=True) if dr else A.Eat())
            pan = m.home_pantry(n, drink=dr)
            if pan:
                T.append(A.FetchFood(anchor=pan, drink=dr))
            src = m.find_water(n) if dr else None
            if src:
                T.append(A.DrinkAt(anchor=src))
            v = m.find_vendor(n, "drink" if dr else "food")
            if v and n.wallet > 1:
                T.append(A.BuyAt(anchor=v[1], building=v[0], want="drink" if dr else "food"))
        elif w == "sleep":
            bed = m.my_bed(n)
            T = ([A.Sleep(anchor=bed)] if bed else []) + [A.SleepRough()]
        elif w == "wash":
            fx = m.find_fixture(n, "bath") or m.find_fixture(n, "sink")
            T = [A.UseFixture(anchor=fx)] if fx else []
        elif w == "work":
            j = m.job_target(n)
            T = [j[0](**j[1])] if j and n.age >= 14 else []
        elif w == "build":
            pr = m.swarm_project(n)
            T = [A.Build(project=pr[1], town=pr[0], joined="their own idea")] if pr and n.age >= 16 else []
        elif w == "change_clothes":
            wd, wr = m.my_wardrobe(n), n.d.get("wardrobe") or {}
            at_work = wr.get("work") and all(n.outfit.get(k, {}).get("name") == v.get("name") for k, v in wr["work"].items())
            T = [A.ChangeClothes(anchor=wd, outfit="casual" if at_work or not wr.get("work") else "work")] if wd else []
        elif w in ("sit", "rest", "pray"):
            s = m.find_seat(n, "worship" if w == "pray" else "any")
            T = ([A.SitAt(anchor=s[1], building=s[0], what="pray" if w == "pray" else "rest")] if s else []) + ([A.Idle(dur=25.0)] if w != "pray" else [])
        elif w == "stroll":
            T = [A.Wander()]
        elif w == "patrol":
            T = [A.Patrol()] if n.age >= 16 else []
        elif w == "warm_up":
            sp = m.warm_spot(n)
            T = [A.WarmUp(anchor=sp)] if sp else []
        elif w == "be_alone":
            T = [A.SeekSolitude()]
        elif w == "find_company":
            T = [A.SeekCompany()]
        elif w == "hide":
            T = [A.Hide(reason="shame" if n.modesty_exposure() > 0.4 else "fear")]
        elif w == "travel":
            tr = m.travel_wish(n)
            t = next((q for q in self.s.town_by_id.values() if str(a.get("where") or "").lower().strip() and str(a["where"]).lower().strip() in q["name"].lower()), None)
            T = [A.Travel(dest=[t["x"], t.get("y", 0), t["z"]], dest_town=t["id"])] if t is not None and t.get("x") is not None and n.age >= 16 else [A.Travel(dest=tr[2], dest_town=tr[3])] if tr else []
        elif w in ACTS:
            return self._t_act(n, dict(a, how=w), th)
        for act in T:
            if self.mean(n, act, w.replace("_", " ")):
                return None
        return "You cannot %s just now%s." % (w.replace("_", " "), {"eat": ": there is nothing to eat on you or at home, and no shop you could pay", "work": ": you have no work", "build": ": nothing is being built", "wash": ": there is nowhere to", "change_clothes": ": your clothes are not here"}.get(w, "")), True

    def _t_act(self, n, a, th):
        m, how = self.mgr, str(a.get("how") or a.get("what") or a.get("action") or "").lower().replace(" ", "_")
        how = {"attack": "fight", "stop": "wait_here", "run": "flee", "run_away": "flee", "calm_down": "stand_down", "go_home": "leave", "handshake": "shake_hands"}.get(how, how)
        if how not in ACTS:
            return "You would not know how.", True
        i = self.find(n, a.get("who"), th) if a.get("who") or th["kind"] == "talk" else None
        pl, talk = self.s.parley, th["kind"] == "talk"
        if how == "fight":
            if n.age < 14:
                return "You are too small for that.", True
            if i is None:
                return "Fight whom?", True
            if talk and i == self.s.player.id and pl.on and pl.id == n.id:
                th["act"] = "attack"
                pl.breaks_off(n, "fight")
                return None
            n.combat = i
            return None if self.mean(n, A.Fight(target=i), "fight %s" % m.name_of(i)) else ("You cannot.", True)
        if how == "stand_down":
            pl.settled(n) if pl.on else None
            br = m.brains.get(n.id)
            n.combat = None
            if br is not None and br.current is not None and br.current.group == "combat":
                br.finish(m, interrupted=True)
            if talk:
                th["act"] = "stand_down"
            return None
        if how in ("flee", "leave") and talk and pl.on and pl.id == n.id:
            th["act"] = how
            pl.breaks_off(n, "fear" if how == "flee" else "cross")
            return None
        if talk:
            th["act"] = "trade" if how == "show_wares" else how
            return None
        if how == "show_wares":
            return self._t_do(n, {"what": "work"}, th)
        if how == "flee":
            return None if self.mean(n, A.Flee(threat=i or m.threat_of(n) or self.s.player.id), "get away") else ("There is nowhere to run.", True)
        T = {"hide": lambda: A.Hide(reason="fear"), "call_for_help": lambda: A.CallForHelp(), "leave": lambda: A.Wander(), "wait_here": lambda: A.Idle(dur=40.0), "cry": lambda: A.Emote(kind="cry"), "cheer": lambda: A.Emote(kind="joy"), "rage": lambda: A.Emote(kind="rage"), "sulk": lambda: A.Emote(kind="sulk"), "dance": lambda: A.Dance(here=True)}
        if how in T:
            if how in ("cry", "cheer", "rage", "sulk"):
                n.last_emote_t = -1e9
            return None if self.mean(n, T[how](), how.replace("_", " ")) else ("You cannot just now.", True)
        if how == "sit_down":
            return self._t_do(n, {"what": "sit"}, th)
        from . import gunpoint as GP
        n.anim = {"hug": "embrace", "shake_hands": "reach", "laugh": "clap"}.get(how, how)
        GP.overlay(n, {"wave": "wave", "nod": "nod", "hug": "reach", "shake_hands": "reach", "laugh": "laugh"}.get(how, how), 2.4, 0.0, m.now())
        if i:
            n.look = ("ent", i)
            o = m.active.get(i)
            if o is not None and how in ("hug", "shake_hands") and math.dist(o.pos, n.pos) < 3.0:
                o.mind.adjust(n.id, like=0.02, familiarity=0.02)

    def _t_follow(self, n, a, th):
        i = self.find(n, a.get("who"), th)
        if i is None:
            return "Follow whom?", True
        if i == self.s.player.id:
            if th["kind"] == "talk":
                th["act"] = "follow"
            else:
                self.mgr._chat_act(n, "follow", None)
            return None
        return None if self.mean(n, A.Follow(target=i, until=clamp(self._f(a.get("hours"), 2.0), 0.2, 24.0) * HIRE.HOUR), "go along with %s" % self.mgr.name_of(i)) else ("You cannot.", True)

    def _t_wait(self, n, a, th):
        return None

    # -- goods and money
    def _to(self, n, who, then, why, near=1.8):
        """Up to somebody first, if they are not at arm's length."""
        tp = self.mgr.entity_pos(who)
        if tp is not None and math.dist(tp, n.pos) < 3.2 or self.s.parley.on and self.s.parley.id == n.id and who == self.s.player.id:
            then()
            return True
        return self.mean(n, Errand(who=who, then=then, near=near), why)

    def _t_give(self, n, a, th):
        i, H = self.find(n, a.get("who"), th), self.s.hire
        if i is None:
            return "Give it to whom?", True
        what, k = str(a.get("what") or "").lower(), max(1, int(self._f(a.get("n"), 1)))
        money = re.search(r"(\d+)\s*(coin|money|gold)", what) or ("money" in what or "coin" in what) and True
        if money:
            v = float(money.group(1)) if money is not True else self._f(a.get("n", a.get("amount")), 0)
            if v <= 0 or n.wallet < 1:
                return "You have %d coins." % n.wallet, True

            def pay():
                got = H.money(n.id, i, v)
                self._gave(n, i, "%d coins" % round(got))
            return None if self._to(n, i, pay, "give %s money" % self.mgr.name_of(i)) else ("You cannot get to them.", True)
        th_ = H.find_thing(n.id, what)
        if th_ is None or th_.get("android"):
            return "You have no %s. On you: %s." % (what[:40], self.goods(n) or "nothing"), True

        def hand():
            q = H.take(n.inv, th_["item"]["k"], k)
            for it in q:
                if i == self.s.player.id:
                    left = self.s.player.inv.add(it)
                    if left:
                        n.inv.add(left)
                        self.mgr.say(n, "Your hands are full. Never mind.")
                        return
                    self.s.push_inventory()
                    self.s.notify("gift", "%s gave you %s." % (n.d["first"], H.name({"item": it})))
                else:
                    o = self.mgr.active.get(i)
                    if o is None or o.inv.add(it):
                        n.inv.add(it)
                        return
            self._gave(n, i, H.name({"item": th_["item"]}))
        return None if self._to(n, i, hand, "give %s %s" % (self.mgr.name_of(i), what)) else ("You cannot get to them.", True)

    def _gave(self, n, i, what):
        now, o = self.mgr.now(), self.mgr.active.get(i)
        n.anim = "reach"
        n.mind.remember(now, "gift", "I gave %s %s" % (self.mgr.name_of(i), what), i, None, 0.2, 0.45, tags=["gift"])
        if o is not None:
            o.mind.remember(now, "gift", "%s gave me %s" % (n.d["first"], what), n.id, None, 0.35, 0.55, tags=["gift"])
            o.mind.adjust(n.id, like=0.08, trust=0.05)
            o.mind.feel("gratitude", 0.3, n.id, "%s gave me %s" % (n.d["first"], what), None, now)

    def _t_sell(self, n, a, th):
        H, price = self.s.hire, self._f(a.get("price"), -1.0)
        thing = H.find_thing(n.id, a.get("what"))
        if thing is None:
            own = ", ".join(q.name for q in H.androids_of(n.id))
            return "You have no %s to sell. On you: %s%s." % (str(a.get("what"))[:40], self.goods(n) or "nothing", ("; your android %s" % own) if own else ""), True
        if price < 0:
            price = H.worth(thing)
        who = str(a.get("who") or "").lower()
        if not who and th["kind"] == "talk":
            who = self.s.player.name.lower()
        if not who or "board" in who or who in ("anybody", "anyone", "everybody", "everyone"):
            def pin():
                d = H.for_sale(n, thing, price)
                self.note(n, "I put up a notice: %s for sale, %d coins" % (d["name"], round(price)), None, 0.5)
            return self._pin(n, pin, "put %s up for sale" % H.name(thing))
        i = self.find(n, who, th)
        if i is None:
            return "Sell it to whom?", True

        def off():
            d = H.propose(n.id, i, thing, price)
            self.offer(i, "deal", d, "%s offers you %s for %d coins" % (n.name, d["name"], round(price)))
            if th["kind"] != "talk":
                self.mgr.say(n, "Would you want %s? %d, and it's yours." % (("my android, " + d["name"].split(",")[0]) if thing.get("android") else d["name"], round(price)))
        return None if self._to(n, i, off, "sell %s %s" % (self.mgr.name_of(i), H.name(thing))) else ("You cannot get to them.", True)

    def _t_buy(self, n, a, th):
        H, what, k = self.s.hire, str(a.get("what") or "").lower().strip(), max(1, int(self._f(a.get("n"), 1)))
        who = str(a.get("who") or a.get("from") or "").lower()
        i = self.find(n, who, th) if who and "shop" not in who and "store" not in who and "market" not in who else None
        if i is not None:
            thing = H.find_thing(i, what)
            if thing is None:
                return "%s has no %s, as far as you can see." % (self.mgr.name_of(i), what[:40]), True
            price = self._f(a.get("price"), 0.0) or round(H.worth(thing))
            if price > n.wallet:
                return "You have only %d coins." % n.wallet, True

            def off():
                d = H.propose(i, n.id, thing, price)
                self.offer(i, "deal", d, "%s wants to buy %s from you, for %d coins" % (n.name, d["name"], round(price)))
                if th["kind"] != "talk":
                    self.mgr.say(n, "I'd give you %d for %s." % (round(price), "your android" if thing.get("android") else d["name"]))
            return None if self._to(n, i, off, "buy %s from %s" % (what, self.mgr.name_of(i))) else ("You cannot get to them.", True)
        for d in H.sales(n.town):
            if what and what in d["name"].lower() and d["by"] != n.id:
                if d["price"] > n.wallet:
                    return "It is on the board for %d, and you have only %d." % (round(d["price"]), n.wallet), True
                why = H.strike(dict(d, to=n.id))
                return ("Bought: %s." % d["name"]) if why is None else (why, True)
        shop = H.shop_with(n, what)
        if shop is None:
            return "No shop here has any %s." % what[:40], True
        if n.wallet < 1:
            return "You have no money.", True

        def get():
            ok = H.buy_for(n, shop[0], {"by": n.id, "what": what, "n": H.count(n.inv, what) + k})
            n.anim = "reach"
            if ok:
                self.note(n, "I bought %s" % what, None, 0.3)
            else:
                self.wake(n.id, "You could not get %s after all: it cost too much, or they had run out" % what, 0.8)
        return None if self.mean(n, Errand(pos=shop[1], then=get, label="buying %s" % what), "buy %s" % what) else ("You cannot get to the shop.", True)

    def _pin(self, n, fn, why):
        at = self.board(n.town)
        if at is None or math.dist(at, n.pos) < 3.0 or math.dist(at, n.pos) > 160.0:
            fn()
            return None

        def then():
            n.anim = "reach"
            fn()
        return None if self.mean(n, Errand(pos=(at[0] + 0.5, at[1], at[2] + 0.5), then=then, anyway=True, label="going to the notice board"), why) else (fn(), None)[1]

    # -- work
    def _job(self, a, by):
        return dict(kind=str(a.get("kind") or ""), pay=max(0.0, self._f(a.get("pay"), 0.0)), hours=self._f(a.get("hours"), 0.0) or None, what=a.get("what"), n=int(self._f(a.get("n"), 1) or 1), text=clean(a.get("text"), 240))

    def _t_hire(self, n, a, th):
        H, q = self.s.hire, self._job(a, n.id)
        if q["kind"] not in HIRE.KINDS:
            return "Nobody would know what to do for that. What can be hired: %s." % ", ".join(HIRE.KINDS), True
        if q["pay"] > n.wallet:
            return "You have only %d coins." % n.wallet, True
        tgt = self.find(n, a.get("target"), th) if q["kind"] == "word" else None
        if q["kind"] == "word" and tgt is None:
            return "A message for whom?", True
        via = str(a.get("via") or ("person" if a.get("who") else "board")).lower()
        i = self.find(n, a.get("who"), th) if a.get("who") else self.s.player.id if th["kind"] == "talk" and via == "person" else None
        if via == "board" or i is None and via != "phone":
            def pin():
                j = H.post(n.id, n.town, target=tgt, **q)
                if j is not None:
                    self.note(n, "I put up a notice for somebody to %s" % H.describe(j), None, 0.55)
            return self._pin(n, pin, "put up a notice for somebody to help")
        if i is None:
            return "Hire whom?", True
        if via == "phone" and not self.has_phone(n, i):
            return "Not by telephone: %s." % ("you carry none" if not SOCIETY.has_phone(n) else "they carry none"), True
        j = H.make(n.id, target=tgt, via=via if via in ("person", "phone") else "person", town=n.town, **q)
        if j is None:
            return "That needs saying more exactly: what, how many, for whom.", True

        def ask():
            self.offer(i, "job", j, "%s asks you to %s" % (n.name, H.describe(j)))
            if th["kind"] != "talk":
                self.mgr.say(n, "I'd pay you %d to %s." % (round(j["pay"]), (HIRE.KINDS[j["kind"]]["says"] % (("me",) + (str(j.get("what") or "").replace("_", " ") if j["kind"] in ("fetch", "gather") else self.mgr.name_of(tgt) if tgt else "a while",)))))
        if via == "phone":
            return None if self.mean(n, Ring(then=ask), "ring %s about a job" % self.mgr.name_of(i)) else ("You cannot just now.", True)
        return None if self._to(n, i, ask, "ask %s to work for you" % self.mgr.name_of(i)) else ("You cannot get to them.", True)

    def _t_take_job(self, n, a, th):
        H, by = self.s.hire, self.find(n, a.get("for_whom") or a.get("for"), th)
        if by is None:
            return "For whom?", True
        q = self._job(a, by)
        if q["kind"] not in HIRE.KINDS:
            return "That is not a job you could promise. There are: %s." % ", ".join(HIRE.KINDS), True
        for o in list(self.offers.values()):
            if o["to"] == n.id and o["by"] == by and o["kind"] == "job":
                return self._t_answer(n, {"id": o["id"], "yes": True}, th)
        if n.age < HIRE.KINDS[q["kind"]]["age"]:
            return "You are too young for that.", True
        j = H.make(by, target=self.find(n, a.get("target"), None) if q["kind"] == "word" else None, pos=list(self.mgr.entity_pos(by) or n.pos), **q)
        if j is None:
            return "That needs saying more exactly: what, how many, for whom.", True
        if by == self.s.player.id:
            named = [float(x) for x in re.findall(r"\d+", th.get("text") or "")] + [0.0]
            if j["pay"] > max(named) + 0.5:                    # (more than was said: that is for the player to agree to)
                j["ask"], j["askto"] = j["pay"], n.id
                self.s.app.broadcast({"t": "npc_reply", "id": n.id, "text": "", "answer": "ask", "ask": round(j["pay"]), "job": j["id"], "action": "none", "rel": self.mgr.rel_view(n)})
                return None
            if j["pay"] > self.s.player.wallet:
                return "They have not got that much on them.", True
        H.agree(j, n.id)
        return None

    def _t_answer(self, n, a, th):
        H, k = self.s.hire, str(a.get("id") or "").strip().lower()
        yes = a.get("yes") in (True, 1, "true", "yes", "True")
        o = self.offers.get(k) or (next((q for q in self.offers.values() if q["to"] == n.id), None) if k not in H.jobs and k not in H.deals else None)
        if o is None:
            j = H.jobs.get(k)
            if j is not None and j["status"] == "open" and yes:
                H.agree(j, n.id)
                return None
            d = next((q for q in H.sales(n.town) if q["id"] == k), None)
            if d is not None and yes:
                why = H.strike(dict(d, to=n.id))
                return ("Bought.") if why is None else (why, True)
            return "There is nothing of that number to answer.", True
        if o["to"] != n.id:
            return "That was not put to you.", True
        self.offers.pop(o["id"], None)
        self.answered(n, o, yes, self._f(a.get("price"), 0.0), th)
        return None

    def _t_write(self, n, a, th):
        what, text, title = str(a.get("what") or "note").lower(), str(a.get("text") or "").strip()[:1800], clean(a.get("title"), 60)
        if not text or EXPLICIT.search(text):
            return "You find no words for it.", True
        if what == "notice":
            def pin():
                self.s.hire.pin_text(n, text[:300])
            return self._pin(n, pin, "put up a notice")
        k = what if what in ("letter", "book") else "note"
        left = n.inv.add(I.make(k, 1, text=(title + "\n" if title else "") + "%s\n\n- %s" % (text, n.name), name=title or ("Letter from %s" % n.d["first"] if k == "letter" else "Note from %s" % n.d["first"] if k == "note" else "A book by %s" % n.name)))
        if left:
            return "You have no room for it.", True
        n.anim = "write"
        self.note(n, "I wrote a %s%s: %s" % (k, (" to %s" % a["to"]) if a.get("to") else "", text[:90]), self.find(n, a.get("to"), None) if a.get("to") else None, 0.4)
        if a.get("to"):
            return self._t_give(n, {"who": a["to"], "what": k}, th)
        return "It is written, and in your pocket."

    def _t_tell_android(self, n, a, th):
        L = self.s.hire.androids_of(n.id)
        w = str(a.get("who") or "").lower()
        q = next((x for x in L if w and (w in x.name.lower() or x.d["first"].lower() in w)), L[0] if len(L) == 1 else None)
        if q is None:
            return "You own no such android.", True
        text = clean(a.get("order"), 200)
        now, low = self.mgr.now(), text.lower()
        self.mgr.say(n, "%s: %s" % (q.d["first"], text))
        br = self.mgr.brains.get(q.id)
        if br is None or q.body.unconscious:
            return "It does not answer.", True
        if any(x in low for x in ("follow", "come with", "come along")):
            br.switch(A.Follow(target=n.id, until=HIRE.HOUR * 6), self.mgr)
        elif any(x in low for x in ("wait", "stay", "stop")):
            br.switch(A.Idle(dur=120.0), self.mgr)
        else:
            from ..androids import duty as DUTY
            key = DUTY.asked_for("please " + text) or DUTY.asked_for(text)
            if key is None:
                return "It does not know how to do that.", True
            if DUTY.willing(q, self.mgr, n.id, key) in ("no", "cant"):
                return "It will not, or cannot.", True
            DUTY.order(q, self.mgr, n.id, key, now)
        q.mind.remember(now, "order", "%s told me: %s" % (n.d["first"], text), n.id, None, 0.0, 0.4, tags=["order"])

    @staticmethod
    def _f(v, d=0.0):
        try:
            return float(v)
        except (TypeError, ValueError):
            q = re.search(r"-?\d+(\.\d+)?", str(v or ""))
            return float(q.group(0)) if q else d

    # ================================================================== offers, and the answers to them
    def offer(self, to, kind, obj, text):
        """Something put to somebody: the player answers in the window, whoever thinks for themselves when they have thought about it, and
        everybody else at once, as such people do."""
        o = {"id": obj["id"], "to": to, "by": obj["by"] if kind == "job" or obj["by"] != to else obj["to"], "kind": kind, "text": text, "until": self.mgr.now() + ANSWER}
        if to == self.s.player.id:
            self.s.hire.put_to_player(kind, obj, text)
            return
        n = self.mgr.active.get(to)
        if n is None:
            return
        n.look, n.look_t = ("ent", o["by"]), self.mgr.now()
        if self.thinks(n):
            self.offers[o["id"]] = o
            self.wake(to, "%s (%s) - what do you say?" % (text, o["id"]), 1.0)
        else:
            self._by_rule(n, o)

    def _by_rule(self, n, o):
        H = self.s.hire
        if o["kind"] == "job":
            j = H.jobs.get(o["id"])
            if j is None or j["status"] != "asked":
                return
            r = H.weigh(n, j)
            self.answered(n, o, r[0] == "yes", r[1] if r[0] == "ask" else 0.0, None, True)
        else:
            d = H.deals.get(o["id"])
            if d is None:
                return
            ok, v = (H.would_buy(n, d["thing"], d["price"], d["by"]) if d["to"] == n.id else H.would_sell(n, d["thing"], d["price"], d["to"]))
            self.answered(n, o, ok, v if not ok else 0.0, None, True)

    def answered(self, n, o, yes, price, th, aloud=False):
        """Yes, no, or another price - and whoever asked hears it."""
        H, by, now = self.s.hire, o["by"], self.mgr.now()
        talk = th is not None and th["kind"] == "talk"
        line = None
        if o["kind"] == "job":
            j = H.jobs.get(o["id"])
            if j is None or j["status"] != "asked":
                return
            if yes and price <= j["pay"] + 0.5:
                H.agree(j, n.id)
                line = self.rng.choice(HIRE.YES)
                self.wake(by, "%s has agreed to %s" % (n.name, H.describe(j)), 0.7)
            elif price > j["pay"]:
                line = self.rng.choice(HIRE.ASK) % round(price)
                j["ask"], j["askto"] = round(price), n.id
                self._counter(n, by, j, "job", price)
            else:
                j["status"] = "off"
                line = self.rng.choice(HIRE.NO["pay"])
                self.wake(by, "%s will not do it: %s" % (n.name, H.describe(j, short=True)), 0.8)
        else:
            d = H.deals.get(o["id"])
            if d is None:
                return
            if yes and price <= 0 or yes and abs(price - d["price"]) < 0.5:
                why = H.strike(d)
                line = why or self.rng.choice(("Done.", "It's a bargain.", "All right. Here."))
                self.wake(by, ("%s has agreed: %s for %d" % (n.name, d["name"], round(d["price"]))) if why is None else why, 0.7)
            elif price > 0 and price != d["price"]:
                line = "I'd say %d." % round(price)
                self._counter(n, by, d, "deal", price)
            else:
                H.deals.pop(d["id"], None)
                line = self.rng.choice(("No, thank you.", "Not for that.", "I'll pass."))
                self.wake(by, "%s does not want it: %s" % (n.name, d["name"]), 0.75)
        if line and (aloud or not talk):
            if by == self.s.player.id and self.s.parley.on and self.s.parley.id == n.id:
                self.mgr._chat_log(n, "npc", line)
                self.s.app.broadcast({"t": "npc_reply", "id": n.id, "text": line, "action": "none", "emotion": None, "rel": self.mgr.rel_view(n)})
            self.mgr.say(n, line)

    def _counter(self, n, by, obj, kind, price):
        """Another price named: back to whoever asked."""
        H = self.s.hire
        if by == self.s.player.id:
            if kind == "job":
                self.s.app.broadcast({"t": "npc_reply", "id": n.id, "text": "", "answer": "ask", "ask": round(price), "job": obj["id"], "action": "none", "rel": self.mgr.rel_view(n)})
            else:
                obj["price"] = round(price, 1)
                H.put_to_player("deal", obj, "%s would do it for %d: %s" % (n.name, round(price), obj["name"]))
            return
        o = self.mgr.active.get(by)
        if o is None:
            return
        if kind == "job":
            if price <= min(o.wallet, max(obj["pay"] * 1.6, H.fair(obj) * 1.5)):       # (haggled out, as such things are)
                obj["pay"] = round(price, 1)
                H.agree(obj, n.id)
            else:
                obj["status"] = "off"
                self.wake(by, "%s wants %d for it, not %d" % (n.name, round(price), round(obj["pay"])), 0.85)
        else:
            seller = obj["by"] == by
            ok = (H.would_sell(o, obj["thing"], price, n.id) if seller else H.would_buy(o, obj["thing"], price, n.id))[0]
            if ok:
                obj["price"] = round(price, 1)
                H.strike(obj)
            else:
                H.deals.pop(obj["id"], None)
                self.wake(by, "%s would only do it for %d: %s" % (n.name, round(price), obj["name"]), 0.85)

    # ================================================================== among themselves
    CHAT = [_tool("conversation", "What the two of them say to each other, and what comes of it.", ["lines"],
                  lines={"type": "array", "description": "4 to 7 short lines, in turn", "items": {"type": "object", "properties": {"who": {"type": "string"}, "say": {"type": "string"}, "feeling": {"type": "string", "enum": list(FEELINGS)}}, "required": ["who", "say"]}},
                  closer=_n("-0.2..0.2: how much the more or the less they like each other after it"),
                  keep={"type": "array", "description": "What each will remember of it", "items": {"type": "object", "properties": {"who": {"type": "string"}, "text": {"type": "string"}}}},
                  agreed={"type": "array", "description": "What they really agreed on, if anything: each a tool one of them uses now (hire, sell, buy, give, follow, go, plan) with its arguments", "items": {"type": "object", "properties": {"who": {"type": "string"}, "tool": {"type": "string"}, "args": {"type": "object"}}}})]

    def turn(self, a, b, c):
        """A turn of a conversation between two people near the player (sim/npcs.py conversation_turn).  -> None: as ever, without a model;
        else whether they go on."""
        now = self.mgr.now()
        L = c.get("lines")
        if L:
            q = L.pop(0)
            c.setdefault("said", []).append(q)
            o = a if q["who"] == a.id else b
            self.mgr.say(o, q["say"])
            o.look = ("ent", b.id if o is a else a.id)
            if q.get("feeling"):
                o.mind.feel(q["feeling"], 0.16, (b if o is a else a).id, "talking with %s" % (b if o is a else a).d["first"], None, now)
                o.expression = o.mind.expression()
            c["turn"] = c.get("turn", 0) + 1
            if L:
                return True
            self._parted(a, b, c)
            return False
        if "asked" in c:
            if c.get("dead") or now - c["asked"] > 14.0:
                return None
            return True                                         # (they look at each other for a moment, before it comes to them)
        if not (self.thinks(a) and self.thinks(b)) or self.purse < 1.0 or a.id in self.open or len(self.open) > max(1, int(self._num("concurrency", 2))):
            return None
        self.purse -= 1.0
        self.stats["chats"] += 1
        c["asked"] = now
        br = self.mgr.brains.get(b.id)
        if br is not None and (br.current is None or br.current.interruptible and not getattr(br.current, "meant", False)):
            br.switch(HIRE.Heed(secs=46.0, face=a.id, label="talking with %s" % a.d["first"]), self.mgr)      # (and the other one stays for it)
        topic = getattr(a, "_topic", None)
        a._topic = None
        sys = "Two people meet. You write what they say to each other, each in their own voice, true to who they are and how things stand between them, and what comes of it. Nothing sexual, ever; children speak as children. No narration."
        user = "A. %s\nB. %s\n\n%s\n\n%s went up to %s%s. Use the conversation tool." % (self.persona(a).split("This is your life")[0].strip() + "\n" + self.situation(a, about=b.id), self.persona(b).split("This is your life")[0].strip() + "\n" + self.situation(b, about=a.id),
                                                                                "What they last said to each other: %s" % " / ".join((a.d.get("agent") or {}).get("talks", {}).get(b.id, [])[-6:]) if (a.d.get("agent") or {}).get("talks", {}).get(b.id) else "They have not talked much before.", a.name, b.name, (" to talk about %s" % topic) if topic else "")
        self._begin(a, "chat", [{"role": "system", "content": sys}, {"role": "user", "content": user}], tools=self.CHAT, other=b.id, convo=c)
        return True

    def _chat_came(self, a, th, res):
        c, b = th["convo"], self.mgr.active.get(th["other"])
        got = calls_of(res)
        j = next((x for k, x in got or () if k == "conversation"), None) or next((q for q in _bits(str((res or {}).get("text") or "")) if isinstance(q, dict) and isinstance(q.get("lines"), list)), None)
        lines = []
        for q in (j or {}).get("lines") or []:
            if isinstance(q, dict) and clean(q.get("say"), 220):
                w = str(q.get("who") or "").lower()
                who = a.id if a.d["first"].lower() in w or w == "a" else b.id if b is not None and (b.d["first"].lower() in w or w == "b") else (a.id if len(lines) % 2 == 0 else th["other"])
                lines.append({"who": who, "say": clean(q["say"], 220), "feeling": q.get("feeling") if q.get("feeling") in FEELINGS else None})
        if b is None or not lines:
            c["dead"] = True
            return
        c["lines"], c["after"] = lines[:8], j

    def _parted(self, a, b, c):
        """It is said: what they keep of it, and what they agreed on is done."""
        j, now = c.get("after") or {}, self.mgr.now()
        br = self.mgr.brains.get(b.id)
        if br is not None and br.current is not None and br.current.name == "heed":
            br.finish(self.mgr, ok=True)
        v = clamp(self._f(j.get("closer"), 0.0), -0.2, 0.2)
        for x, y in ((a, b), (b, a)):
            x.mind.adjust(y.id, like=v, familiarity=0.04, trust=max(-0.05, min(0.05, v * 0.5)))
            x.mind.needs["social"] = min(1.0, x.mind.needs.get("social", 0.5) + 0.12)
            g = state(x)
            T = g.setdefault("talks", {})
            T[y.id] = (T.get(y.id, []) + ["%s: %s" % ((a if q["who"] == a.id else b).d["first"], q["say"]) for q in c.get("said", [])])[-10:]
            g["last"] = now
            if len(T) > 14:
                T.pop(next(iter(T)))
        for q in j.get("keep") or [] if isinstance(j.get("keep"), list) else []:
            if isinstance(q, dict) and q.get("text"):
                x = b if b.d["first"].lower() in str(q.get("who") or "").lower() else a
                self.note(x, q["text"], (a if x is b else b).id, 0.5, "talk")
        for q in (j.get("agreed") or [])[:3] if isinstance(j.get("agreed"), list) else []:
            if isinstance(q, dict) and q.get("tool"):
                x = b if b.d["first"].lower() in str(q.get("who") or "").lower() else a
                self.run(x, q["tool"], q.get("args") if isinstance(q.get("args"), dict) else {k: w for k, w in q.items() if k not in ("who", "tool")}, {"kind": "own", "id": x.id, "say": []})

    # ================================================================== the scales, tipped (with or without the mode)
    def weigh(self, n, br, cands):
        """Two things pull at them about equally hard: what is each worth to this person?  Asked now and then, of whoever is near the player."""
        now = self.mgr.now()
        if self.cfg.get("weigh") is False or not self.mgr.llm_ok() or now < getattr(n, "_weighed", 0.0):
            return
        q = getattr(self.s.app.llm, "q", None)
        if q is not None and q.qsize() > 1:
            return                                              # (others are waiting for an answer that matters more)
        if len(cands) < 2 or cands[0][0] < 0.35 or cands[0][0] - cands[1][0] > 0.14 or math.dist(n.pos, self.s.player.pos) > REACH or n.d.get("android") or n.d.get("species") or self.held_fast(n) or now < self.t_near:
            return
        n._weighed, self.t_near = now + 240.0, now + 9.0
        L, seen = [], set()
        for c in cands[:5]:
            if c[1].name not in seen:
                seen.add(c[1].name)
                L.append((c[1].name, str(c[2] or c[1].label)))
        if len(L) < 2:
            return
        self.stats["weighed"] += 1
        msgs = [{"role": "system", "content": self.persona(n)},
                {"role": "user", "content": "%s\n\nThese pull at you at the same time:\n%s\n\nWeigh them against who you are, what you feel and what others would think. Reply with JSON only: {%s} - each a number from 0 (never) to 1 (this, now)."
                 % (self.situation(n), "\n".join("- %s: %s" % q for q in L), ", ".join('"%s": number' % k for k, _ in L))}]

        def got(r, nid=n.id, names=tuple(k for k, _ in L)):
            j = next((q for q in _bits(str((r or {}).get("text") or "")) if isinstance(q, dict)), None)
            if j:
                self.s.inbox.put((None, {"t": "_weights", "id": nid, "w": {k: j.get(k) for k in names}}))
        self.s.app.llm.request(msgs, got, max_tokens=90, json_mode=False, priority=9)

    def weights(self, msg):
        br, now = self.mgr.brains.get(msg.get("id")), self.mgr.now()
        if br is None:
            return
        W = {k: clamp(self._f(v, 0.5)) for k, v in (msg.get("w") or {}).items() if v is not None}
        if W:
            mid = sum(W.values()) / len(W)
            br.tilt = {k: (clamp(1.0 + 0.7 * (v - mid), 0.55, 1.45), now + 240.0) for k, v in W.items()}
            br.npc.debug["weighed"] = {k: round(v, 2) for k, v in W.items()}

    # ------------------------------------------------------------------ to be looked at (F2)
    def view(self, n):
        g = n.d.get("agent")
        if not g:
            return {"on": self.on(), "thinks": self.thinks(n)} if self.cfg.get("true_mode") else None
        return {"on": self.on(), "thinks": self.thinks(n), "busy": n.id in self.open, "goal": g.get("goal"), "steps": g.get("steps"), "at": g.get("at"), "why": g.get("why"), "journal": [[e["t"], e["text"], self.mgr.name_of(e["about"]) if e.get("about") else None, e.get("w")] for e in g.get("journal", [])[-14:]],
                "views": [[self.mgr.name_of(k), v] for k, v in list((g.get("views") or {}).items())[-8:]], "kept": len(g.get("journal") or [])}
