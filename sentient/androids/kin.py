"""Androids among androids: what one makes of another, and what comes of it.

Nothing here says "maids pity heads".  One looks at another and a good many things are so at once - it has the same face; it has knees;
it has nothing on; that arm is mine; it was a clerk in the spring and now it is a street lamp - and how much each of those weighs is
who is looking: how much it feels, what it is vain of, what it has lost itself, what it is afraid of becoming, whether it likes this
one, and what they said to each other last time (`view`).  The heaviest is brought up, mostly.  Then the other one answers, out of
its own weights; then it has something to say.  And then, sometimes, something is done about it:

  an arm that was somebody's is given back, or is not              (`part`)
  a jacket comes off one and goes on another                       (`gift`)    - and some have nothing to put it on, and are asked anyway
  one who can walk promises to come again, and comes, or does not   (KinVisit)
  a head in one machine sends word to a head in another             (KinWord)   by whoever has legs; and an answer comes back
  at night, somebody turns up with a spanner                        (KinFree)
  what a person did to one of them is known, soon, to all of them   (`share`)

What one remembers of another is what it looked like (`card`): so it is seen that somebody has lost their legs since Tuesday, or has a
new dress, or is out of there.  Those who cannot walk - in a machine, on a rack, on somebody's belt - call out to those who can
(`step`), and talk to whoever is fastened up next to them, when it is quiet.
"""
import math
import random
import re

from ..ai import actions as A
from ..core import errors
from ..core.rng import clamp
from ..items import clothing as C
from ..items import items as I
from . import LIMBS, is_android
from . import bond as BD
from . import catalog as K
from . import errand as ER
from . import lines as X
from . import machines as MC
from . import parts as P
from . import persona as AP
from . import pronoun as PN
from . import station as ST
from .kin_lines import WORDS
from .people import Release
from .rig_table import RIGS

DAY = 1200.0
DO = {"library": "keep a library", "museum": "show people round", "clinic": "look after the sick", "hotel": "sit up nights", "clerk": "do the books", "shop": "stand behind a counter", "tavern": "wait on tables",
      "kitchen": "cook", "maid": "keep house", "school": "mind the children", "stage": "dance", "guard": "stand guard", "builder": "build", "laborer": "lift", "porter": "carry", "farm": "work the fields",
      "dock": "load ships", "forge": "work the bellows", "sweep": "sweep"}
WAY = {"hat": 3, "jacket": 2, "face": 1}                     # what one would take off for somebody else, soonest first


def M(ctx):
    return ctx.s.androids


# ====================================================================== what there is to see
def dress_of(n):
    """What it has on that one would remark on: the garment, or None."""
    if not n.can_wear():
        return None
    f = n.outfit or {}
    return next((f[s] for s in ("outer_top", "jacket", "outer_bottom") if f.get(s)), None)


def card(n):
    """How one looks, to somebody who will want to know next time."""
    ad, t = n.ad, n.part("torso")
    on = (t.get("on") or {}) if t else {}
    g = dress_of(n)
    small = t is not None and t["c"] == "errand"
    return {"f": n.form(), "legs": sum(1 for s in ("l_leg", "r_leg") if on.get(s)), "arms": sum(1 for s in ("l_arm", "r_arm") if on.get(s)), "h": round(n.body.health(), 2),
            "m": (ad.get("at") or {}).get("m"), "r": ad.get("rig"), "ch": K.model("errand", t["m"])["key"] if small else None, "b": [t["c"], t["m"]] if t else None,
            "g": g["k"] if g else None, "own": ad.get("own"), "u": {s: (on[s] or {}).get("u") for s in LIMBS if on.get(s)}, "rin": int(ad.get("rinsed") or 0)}


def part_word(s):
    return "arm" if s.endswith("arm") else "leg"


def an(w):
    return ("an " if w[:1].lower() in "aeiou" else "a ") + w


def garment_word(g):
    return I.name_of(g).lower() if g else "dress"


def small_word(ch):
    return K.model("errand", K.INDEX["errand"][ch])["name"].lower() if ch else "robot"


def mach_word(n):
    at, rig = n.ad.get("at"), n.ad.get("rig")
    if at:
        return MC.art(at["m"])
    if rig:
        return an(RIGS[rig]["label"].lower())
    return "only a head"


def ago(days):
    return "this morning" if days < 0.8 else "yesterday" if days < 2.0 else "the other day" if days < 6.0 else "a fortnight ago" if days < 20.0 else "in the spring"


def seen(a, b):
    """What a has kept of b (and room for more)."""
    return a.d.setdefault("kin", {}).setdefault(b.id, {"n": 0, "t": -1e9, "c": None, "said": []})


def tidy(a):
    k = a.d.get("kin") or {}
    if len(k) > 26:
        r = a.mind.rel
        for i in sorted(k, key=lambda i: abs((r.get(i) or {}).get("like", 0.0)) + (1.0 if k[i].get("due") else 0.0) + 0.0001 * k[i]["t"] / DAY)[:len(k) - 22]:
            del k[i]


def emp_of(n):
    return n.phen["temper"].get("empathy", .4) * K.CLASS[n.ad["cls"]]["feel"] * (0.6 + 0.8 * n.tags.get("kind", 0) + 0.3 * n.tags.get("empathetic", 0))


def able(n):
    """Can it go to somebody?"""
    return not n.thing and n.body.gait() is not None and not n.body.unconscious


# ====================================================================== what one makes of another
def view(a, b, mgr, now):
    """[(what, how much, words for it)] - everything that a, being who it is, sees when it sees b.  The heaviest first."""
    out = []

    def add(key, w, **kw):
        if w > 0.12:
            out.append([key, w, kw])
    T, tg, v, fl = a.phen["temper"], a.tags, AP.VANITY.get(a.ad["cls"], .3), K.CLASS[a.ad["cls"]]["feel"]
    emp, proud, neuro, open_ = emp_of(a), tg.get("proud", 0) + 0.4 * tg.get("rude", 0), T.get("neuroticism", .5), T.get("openness", .5)
    gov = float(a.ad.get("gov", .6))
    r = a.mind.rel.get(b.id) or {}
    like, fam = r.get("like", 0.0), r.get("familiarity", 0.0)
    me, it = card(a), card(b)
    at, rig = it["m"], it["r"]
    head, i_head = it["f"] != "whole", me["f"] != "whole"
    k = (a.d.get("kin") or {}).get(b.id) or {}
    was, days = k.get("c"), max(0.0, (now - k.get("t", now)) / DAY)
    dark = bool((MC.DEVICES.get(at) or {}).get("dark")) if at else False
    low = clamp((0.45 if head else 0.0) + (0.35 if dark else 0.0) + max(0.0, 0.62 - it["h"]))
    # --- the same face
    if a.ad["cls"] == b.ad["cls"] and a.ad["mdl"] == b.ad["mdl"]:
        if low > 0.3 and not i_head:
            add("twin_low", 0.9 + 0.7 * neuro + 0.3 * fl, part="face")
        else:
            add("twin", (1.15 if not k.get("n") else 0.7) + 0.5 * open_ + 0.2 * v, model=an(K.model(a.ad["cls"], a.ad["mdl"])["name"]))
    # --- whose arm that is
    ser, bser = a.ad.get("serial"), b.ad.get("serial")
    mine = next((s for s, u in it["u"].items() if u and u == ser), None)
    if mine:
        add("part_mine", 2.6 + 0.5 * v, part=part_word(mine), slot=mine)
    yours = next((s for s, u in me["u"].items() if u and u == bser), None)
    if yours:
        add("part_yours", 0.6 + 1.4 * emp, part=part_word(yours), slot=yours)
    # --- it does not know me any more
    if fam > 0.18 and it["rin"] and a.id not in b.mind.rel:
        add("gone", 1.6 + max(0.0, like))
    # --- since last time
    if was:
        lost = "legs" if was["legs"] and not it["legs"] and was["f"] == "whole" else "arm" if was["arms"] > it["arms"] else "leg" if was["legs"] > it["legs"] else None
        if was["f"] == "whole" and it["f"] != "whole":
            lost = "body"
        if lost and not (at and not was.get("m")):
            add("lost", 1.3 + emp, part="the rest of you" if lost == "body" else "your " + lost, ago=ago(days))
        got = "body" if was["f"] != "whole" and it["f"] == "whole" else "arm" if was["arms"] < it["arms"] else "leg" if was["legs"] < it["legs"] else None
        if got:
            add("gained", 1.1 + 0.4 * v, part=got, a_part="legs" if got == "leg" and it["legs"] == 2 else an(got))
        if was["m"] and not at:
            add("out", 1.5 + emp + 0.3 * bool((MC.DEVICES.get(was["m"]) or {}).get("dark")), mach=MC.art(was["m"]))
        elif at and at != was["m"] and not was["m"]:
            add("in", 1.5 + emp, mach=MC.art(at))
        if it["g"] and it["g"] != was["g"]:
            add("newdress", 0.5 + 0.7 * v, **_dress(b))
        if it["h"] - was["h"] > 0.22:
            add("mended", 0.8 + 0.3 * v)
        if it["own"] != was["own"] and it["own"]:
            add("owner", 0.8 + 0.5 * tg.get("curious", 0), owner=whose(mgr, it["own"]), was=whose(mgr, was["own"]))
    if k.get("missed") and able(b) and not able(a):
        add("waited", 1.5 + 0.6 * neuro, when=k.get("when") or "tomorrow")
    # --- fastened into something; in somebody's hand; on the ground
    if at:
        f = ST.felt(a, "m:" + at)[0]                          # (what being that would be, to the one who is looking)
        if dark:
            add("dark", 0.7 + 1.1 * emp + 0.3 * neuro)
        elif f > 0.12 and (i_head or gov < 0.8):
            add("mach_want", 0.3 + f, mach=MC.art(at))
        else:
            add("mach", 0.35 + 0.8 * emp - 0.3 * f, mach=MC.art(at))
    elif rig:
        add("rig", 0.5 + 0.5 * emp + 0.2 * open_, rig=an(RIGS[rig]["label"].lower()))
    elif head and not i_head:
        add("pity", 0.4 + 1.1 * emp)
    if (head or dark) and not i_head:
        add("away", 0.5 * proud + 0.55 * neuro * (1.2 - emp) - 0.4 * emp - 0.5 * max(0.0, like))
    # --- knees
    if (i_head or me["ch"] and a.ad["cls"] != "errand" or not me["legs"] and a.ad["cls"] not in ("tracked", "errand")) and it["legs"] and not head:
        add("legs", 0.45 + 0.55 * v + 0.2 * fl)
    # --- what one has on, and whether one can
    g, mg = dress_of(b), dress_of(a)
    can = a.can_wear()
    if g and not can:
        kw = _dress(b)
        if a.ad["cls"] in ("nandroid", "fembot", "basic"):
            add("dress_lost", 0.25 + 0.75 * v, **kw)
        else:
            add("dress_wonder", 0.32 + 0.45 * open_ + 0.2 * tg.get("curious", 0) + 0.2 * v, **kw)
    if can and not mg:
        add("bare_me", 0.95 * v + 0.2 * neuro - (0.0 if g else 0.35))
    if mg and b.can_wear() and not g:
        add("bare_you", 0.45 * v + 0.75 * emp)
    elif mg and g:
        add("admire", 0.15 + 0.35 * v * (0.6 + T.get("agreeableness", .5)) + 0.25 * max(0.0, like), **_dress(b))
    elif mg and not head and not b.can_wear() and b.ad["cls"] in ("labor", "tracked") and emp > 0.45:
        add("gift_no", 0.12 + 0.35 * emp)
    # --- the same work
    ra, rb = a.ad.get("role"), b.ad.get("role")
    if ra == rb and ra in DO and not head and not i_head and not me["ch"]:
        jeal = 0.55 * tg.get("proud", 0) + 0.4 * tg.get("ambitious", 0) - 0.5 * T.get("agreeableness", .5) - 0.5 * max(0.0, like)
        add("rival", 0.4 + jeal, work=DO[ra])
        add("trade", 0.55 - 0.4 * jeal, work=DO[ra])
    # --- whose they are
    oa, ob = me["own"], it["own"]
    st = b.ad.get("stolen")
    if st and oa and st[0] == oa and ob != oa:
        add("stolen_us", 1.5, was=whose(mgr, oa))
    elif oa and oa == ob and not str(oa).startswith(("town:", "shop:")):
        add("same_own", 0.6 + 0.3 * T.get("extraversion", .5))
    if ob is None and oa is not None and not head:
        add("free_ask", 0.55 * (1.15 - gov) + 0.35 * open_)
    elif oa is None and ob is not None and not head and not i_head:
        add("free_urge", 0.25 + 0.6 * tg.get("rebellious", 0) + 0.2 * T.get("risk", .5))
    # --- large, small, ill, and above oneself
    ch = it["ch"]
    if ch:
        if b.ad["cls"] == "errand":
            add("small", 0.4 + 0.25 * v if a.ad["cls"] != "errand" else 0.55, small=small_word(ch))
        else:
            add("small_other", 0.5 + 0.9 * emp, small=small_word(ch))
    elif it["b"] and it["b"][0] == "labor" and not head and b.tall > a.tall * 1.1:
        army = K.model("labor", it["b"][1])["key"] in ("sentry", "grenadier", "bastion")
        add("iron", (0.35 if army else 0.05) + 0.7 * neuro * (1.1 - a.stats.get("courage", .5)))
    if it["h"] < 0.56 and not head:
        add("wreck", 0.35 + 1.0 * emp)
    elif me["h"] < 0.5 and it["h"] > 0.8 and not head:
        add("wreck_me", 0.4 + 0.45 * v)
    if b.ad["cls"] in ("basic", "tracked") and a.ad["cls"] in ("fembot", "nandroid", "labor") or a.ad["cls"] == "errand" and b.ad["cls"] == "labor":
        add("snob", 0.7 * proud - 0.4 * T.get("agreeableness", .5) - 0.5 * max(0.0, like))
    if a.ad["cls"] == "basic" and b.ad["cls"] in ("nandroid", "fembot"):
        add("flat_ask", 0.4 + 0.4 * open_ + 0.3 * (1.0 - gov))
    # --- and what there is between them already
    if like > 0.3:
        add("friend", 0.5 + like, news=_news(a, mgr))
    elif like < -0.25:
        add("foe", 0.5 - like)
    add("hello", 0.3 if fam < 0.4 else 0.16)
    said = k.get("said") or []
    for q in out:
        if q[0] in said:
            q[1] *= 0.28 if q[0] in said[-3:] else 0.6      # (not that again)
    out.sort(key=lambda q: -q[1])
    return out


def _dress(b):
    w = garment_word(dress_of(b))
    return {"dress": w, "a_dress": w if w.endswith("s") and not w.endswith("ss") else an(w)}


def whose(mgr, own):
    p = mgr.s.player
    return p.name if own == p.id else "nobody" if not own else AP.owner_words(mgr, own)


def _news(n, mgr):
    try:
        t = ER.news(n, mgr)[0]
    except Exception:
        t = "Nothing's happened. All day"
    return t.split(". ")[0].strip().rstrip(".!")


def choose(a, b, mgr, now, rng):
    """What it brings up: the heavier, the likelier."""
    L = view(a, b, mgr, now)[:6]
    if not L:
        return None
    top = L[0][1]
    w = [math.exp((q[1] - top) * 2.3) for q in L]
    x = rng.random() * sum(w)
    for q, y in zip(L, w):
        x -= y
        if x <= 0:
            return q
    return L[0]


# what is felt about it, and kept: key -> (speaker's: feeling, how much, how good, what is remembered), (the other's), like a->b, like b->a
FELT = {
    "twin": (("surprise", .5, .15, "I met {who}. {who} has my face"), ("surprise", .5, .15, "{me} has my face"), .08, .08),
    "twin_low": (("fear", .55, -.55, "{who} has my face, and that is what they did with it"), ("sadness", .3, -.2, "somebody with my face stood and looked at me, and it had knees"), .06, .02),
    "part_mine": (("anger", .4, -.4, "{who} is wearing my {part}"), ("shame", .4, -.3, "the {part} I have on was {me}'s"), .0, .0),
    "part_yours": (("shame", .4, -.2, "I told {who} whose {part} this is"), ("sadness", .3, -.1, "{me} has my {part}, and told me so"), .06, .1),
    "gone": (("grief", .6, -.7, "{who} does not know me any more"), ("sadness", .3, -.3, "somebody called {me} knew me, before"), .0, .08),
    "lost": (("sadness", .4, -.35, "{who} has lost {part}"), ("gratitude", .25, .1, "{me} saw that something was gone"), .04, .08),
    "gained": (("joy", .25, .2, "{who} has {a_part} again"), ("pride", .3, .25, "{me} noticed the new {part}"), .03, .05),
    "out": (("joy", .7, .8, "{who} is out of there"), ("joy", .6, .7, "{me} was glad that I am out"), .12, .16),
    "in": (("grief", .55, -.7, "they have made {who} into {mach}"), ("shame", .4, -.4, "{me} saw me like this"), .06, .06),
    "newdress": (("joy", .2, .15, "{who} has something new on"), ("pride", .4, .35, "{me} liked what I have on"), .03, .07),
    "mended": (("joy", .3, .3, "{who} has been mended"), ("contentment", .3, .3, "{me} said I look well"), .03, .06),
    "owner": (("curiosity", .3, .0, "{who} is {owner}'s now"), ("sadness", .15, -.05, "{me} asked whose I am"), .02, .03),
    "waited": (("sadness", .4, -.3, "{who} said [they] would come, and did not"), ("shame", .5, -.35, "I did not go to {me} when I had said I would"), -.03, .03),
    "dark": (("fear", .5, -.7, "I stood in front of {who}, in {mach}, and could do nothing"), ("gratitude", .5, .4, "{me} stopped. Nobody stops"), .1, .25),
    "mach": (("sadness", .25, -.15, "I kept {who} company, in {mach}"), ("joy", .4, .45, "{me} stood with me for a while"), .06, .16),
    "mach_want": (("hope", .2, .1, "I would not mind being {mach}"), ("pride", .3, .2, "{me} would like to be what I am"), .04, .05),
    "rig": (("sadness", .2, -.1, "somebody carries {who} about as {rig}"), ("gratitude", .25, .2, "{me} spoke to me, and not to whoever has me"), .04, .09),
    "pity": (("sadness", .35, -.25, "{who} is only a head now. I stopped"), ("gratitude", .45, .4, "{me} stopped for me"), .06, .18),
    "away": (("shame", .35, -.3, "I walked past {who} and looked at the floor"), ("loneliness", .4, -.35, "{me} walked past and looked at the floor"), -.02, -.1),
    "legs": (("envy", .4, -.25, "I watched {who} walk"), ("shame", .2, -.05, "{me} asked me what walking is like"), .02, .05),
    "dress_lost": (("sadness", .4, -.35, "{who} had {a_dress} on. I used to wear things"), ("sadness", .2, -.05, "{me} looked at my buttons for a long time"), .02, .06),
    "dress_wonder": (("curiosity", .4, .15, "I asked {who} what clothes are for"), ("joy", .25, .2, "{me} wanted to know what buttons are for"), .05, .07),
    "bare_me": (("shame", .5, -.4, "{who} was dressed, and I had nothing on"), ("sadness", .2, -.1, "{me} has nothing to put on"), .01, .04),
    "bare_you": (("sadness", .2, -.1, "{who} had nothing on"), ("shame", .3, -.1, "{me} saw that I have nothing on"), .03, .02),
    "admire": (("joy", .15, .1, "{who} was nicely turned out"), ("pride", .35, .3, "{me} said I look nice"), .03, .07),
    "gift_no": (("sadness", .1, .05, "I would have liked to give {who} something to wear"), ("gratitude", .4, .45, "{me} would have given me a coat, if I could wear one"), .05, .14),
    "trade": (("contentment", .2, .15, "{who} does what I do. We talked shop"), ("contentment", .2, .15, "{me} does what I do. We talked shop"), .06, .06),
    "rival": (("pride", .25, .05, "I am better at it than {who}"), ("anger", .25, -.2, "{me} thinks I am slow"), -.05, -.08),
    "stolen_us": (("surprise", .5, .1, "I saw {who}, who was taken from {was}"), ("sadness", .45, -.2, "{me} is from {was}. They remember me"), .08, .1),
    "same_own": (("contentment", .15, .1, "{who} and I belong to the same one. It is something"), ("contentment", .15, .1, "{me} and I belong to the same one. It is something"), .07, .07),
    "free_ask": (("hope", .35, .2, "{who} belongs to nobody, and is still here"), ("pride", .3, .25, "{me} asked me what it is like to be nobody's"), .06, .05),
    "free_urge": (("hope", .15, .1, "I told {who} that the door is only a door"), ("fear", .25, .05, "{me} says that I could go"), .04, .03),
    "small": (("sadness", .2, -.1, "I met a {small}, and did not know which of them to look at"), ("contentment", .2, .15, "{me} said good day to all of us"), .05, .04),
    "small_other": (("fear", .3, -.35, "they have put {who} on a {small}"), ("shame", .4, -.2, "{me} could tell that this is not mine, any of it"), .05, .05),
    "iron": (("fear", .35, -.1, "{who} is very large, and was built for it"), ("sadness", .2, -.1, "{me} was afraid of me"), .02, .03),
    "wreck": (("sadness", .35, -.25, "{who} is coming to pieces"), ("gratitude", .3, .2, "{me} asked when somebody last looked at me"), .05, .12),
    "wreck_me": (("envy", .35, -.25, "{who} hasn't a scratch on [them]"), ("fear", .3, -.25, "{me} was like me once"), .0, .04),
    "snob": (("pride", .15, .0, "I didn't trouble with {who}"), ("anger", .35, -.3, "{me} looked down on me"), -.04, -.14),
    "flat_ask": (("curiosity", .3, .15, "I asked {who} where it goes, when [they] [are] shouted at"), ("sadness", .25, .1, "{me} wanted to know what crying is for"), .06, .09),
    "friend": (("joy", .45, .45, "I saw {who}"), ("joy", .45, .45, "I saw {me}"), .05, .05),
    "foe": (("anger", .25, -.25, "I had to look at {who}"), ("anger", .25, -.25, "{me} was short with me"), -.03, -.04),
    "hello": (("contentment", .12, .1, "I met {who}, who is one of us"), ("contentment", .12, .1, "I met {me}, who is one of us"), .04, .04),
}
FEELS = {"envy": "jealousy"}


class Kin:
    def __init__(self, m):
        self.m = m
        self.t = self.t2 = 0.0
        self.talks = {}                    # (one, the other) -> [what is still to be said, when]
        self.count = {"talks": 0, "gifts": 0, "parts": 0, "visits": 0, "words": 0, "freed": 0}

    @property
    def s(self):
        return self.m.s

    @property
    def mgr(self):
        return self.m.s.npcs

    # ------------------------------------------------------------------ the two of them
    def say(self, a, b, key, **kw):
        """A line from one to the other.  How long to give it."""
        line = AP.say(self.mgr, a, key, force=True, **ER.caps(dict(kw, who=b.d["first"])))
        now = self.mgr.now()
        for x, y in ((a, b), (b, a)):
            if not x.body.unconscious:
                x.look, x.look_t = ("ent", y.id), now
        return 1.4 + len(line) / 20.0 if line else 0.0

    def talking(self, n):
        return any(n.id in q for q in self.talks)

    def begin(self, a, b, start=None):
        """a turns to b.  start: (what, words) when it has been called out already."""
        if a is b or self.talking(a) or self.talking(b):
            return False
        self.talks[(a.id, b.id)] = [self.talk(a, b, start), self.mgr.now()]
        self.count["talks"] += 1
        return True

    def step(self, dt, now):
        for q, (g, t) in list(self.talks.items()):
            a, b = self.mgr.active.get(q[0]), self.mgr.active.get(q[1])
            if a is None or b is None or not a.alive or not b.alive or math.dist(a.pos, b.pos) > 11.0 or a.body.unconscious:
                self.talks.pop(q, None)
                continue
            if now < t:
                continue
            try:
                self.talks[q][1] = now + max(0.1, next(g))
            except StopIteration:
                self.talks.pop(q, None)
            except Exception:
                self.talks.pop(q, None)
                errors.report("two androids talking", who=a.id)
        self.t += dt
        if self.t >= 1.0:
            self.t = 0.0
            for n in list(self.mgr.active.values()):
                if is_android(n) and n.alive and not n.body.unconscious and not able(n) and not n.ad.get("dark") and not n.ad.get("pl"):
                    try:
                        self._calls(n, now)
                    except Exception:
                        errors.report("one that cannot walk, and another going by", who=n.id)
        self.t2 += dt
        if self.t2 >= 20.0:
            self.t2 = 0.0
            for n in list(self.mgr.active.values()):
                if is_android(n) and n.alive:
                    self._waits(n, now)

    def _calls(self, n, now):
        """One that cannot go to anybody: whoever of its own is near enough to hear."""
        if now < n.__dict__.get("_kin_t", 0.0) or self.talking(n) or n.speech and now - n.speech_t < 3.0:
            return
        n._kin_t = now + 2.0
        T, alone = n.phen["temper"], n.mind.emotions.get("loneliness", 0.0)
        best = None
        for pc in n.percepts:
            o = self.mgr.active.get(pc.get("id")) if pc.get("android") and pc["dist"] < 8.0 else None
            if o is None or o.body.unconscious or o.ad.get("dark") or self.talking(o) or o is n or o.ad.get("pl") or o.ad.get("works"):
                continue                                              # (what is said in a plant is plant/talk.py's)
            k = seen(n, o)
            if now - k["t"] < 300.0 + 500.0 * (1.0 - T.get("extraversion", .5)) - 200.0 * alone:
                continue
            w = 0.4 + (n.mind.rel.get(o.id) or {}).get("like", 0.0) + (0.4 if able(o) else 0.0) - pc["dist"] * 0.05
            if best is None or w > best[0]:
                best = (w, o)
        if best is None:
            return
        o = best[1]
        n._kin_t = now + self.mgr.rng.uniform(26.0, 80.0) * (1.3 - 0.6 * T.get("extraversion", .5))
        if not able(o):
            return self.begin(n, o)                            # (two of them fastened up side by side)
        q = choose(n, o, self.mgr, now, self.mgr.rng)
        if q is None:
            return
        br = self.mgr.brains.get(o.id)
        cur = br.current if br is not None else None
        busy = cur is not None and cur.group in ("combat", "safety", "flee") or self.mgr.engaged.get(o.id, 0.0) > now or o.d.get("party") and math.dist(o.pos, self.s.player.pos) > 7.0
        stops = 0.25 + 0.7 * emp_of(o) + 0.5 * (o.mind.rel.get(n.id) or {}).get("like", 0.0) + 0.2 * o.tags.get("curious", 0) - (0.25 * float(o.ad.get("gov", .6)) if o.ad.get("post") else 0.0)
        self.say(n, o, "k_" + q[0], **q[2])
        if busy or self.mgr.rng.random() > stops:
            # it goes on by.  That is noticed too
            seen(n, o)["t"] = seen(o, n)["t"] = now
            n.mind.feel("loneliness", 0.25, o.id, "%s didn't stop" % o.d["first"], None, now)
            n.mind.adjust(o.id, like=-0.03)
            return
        br.switch(KinMeet(target=n.id, called=q), self.mgr)

    def _waits(self, n, now):
        """Somebody said they would come."""
        for i, k in (n.d.get("kin") or {}).items():
            if k.get("wait") and now > k["wait"] + 0.45 * DAY:
                k["wait"], k["missed"] = None, int(k.get("missed") or 0) + 1
                n.mind.feel("sadness", 0.4, i, "%s said %s would come" % (self.mgr.name_of(i), self._they(i)), None, now)
                n.mind.adjust(i, trust=-0.12)
                n.mind.remember(now, "kin", "%s said %s would come, and did not" % (self.mgr.name_of(i), self._they(i)), i, None, -0.45, 0.6, tags=["android", "kin"])

    def _they(self, i):
        o = self.mgr.active.get(i)
        return "she" if o is not None and (PN.she(o) if is_android(o) else o.sex == "f") else "he" if o is not None and not is_android(o) else "they"

    # ------------------------------------------------------------------ what is said, in order
    def talk(self, a, b, start=None):
        """Line by line: yields how many seconds to give each."""
        mgr, rng = self.mgr, self.mgr.rng
        now = mgr.now()
        ka, kb = seen(a, b), seen(b, a)
        if b.body.unconscious:                                 # (it is off: one talks all the same)
            yield self.say(a, b, "k_unlit")
            ka["t"] = now
            return
        q = start or choose(a, b, mgr, now, rng)
        if q is None:
            return
        if start is None:
            yield self.say(a, b, "k_" + q[0], **q[2])
        if q[0] in ("away", "snob") and (not able(b) or rng.random() < 0.7):
            self._kept(a, b, q)
            yield 0.4
            yield self.say(b, a, "kr_" + q[0], **q[2])
            return self._parted(a, b)
        yield 0.3
        yield self._answers(b, a, q)
        self._kept(a, b, q)
        done = self._done(a, b, q)
        if done:
            yield from done
        # then the other one has something of its own to say
        if a.body.unconscious or b.body.unconscious:
            return self._parted(a, b)
        q2 = choose(b, a, mgr, mgr.now(), rng)
        if q2 and q2[0] not in (q[0], "hello") and (q2[1] > 0.55 or rng.random() < 0.5):
            yield 0.4
            yield self.say(b, a, "k_" + q2[0], **q2[2])
            yield 0.3
            yield self._answers(a, b, q2)
            self._kept(b, a, q2)
            done = self._done(b, a, q2)
            if done:
                yield from done
        yield from self._leaves(a, b)
        self._parted(a, b)

    def _answers(self, b, a, q):
        """What it says to that: how things stand with it decides which way it is said."""
        key, kw = "kr_" + q[0], dict(q[2])
        if q[0] == "owner":
            like = b.mind.rel_of(b.ad.get("own") or "")["like"] if b.ad.get("own") else 0.0
            key += "_good" if like > 0.05 else "_bad"
        elif q[0] == "same_own":
            x = b.mind.rel_of(b.ad["own"])["like"] - float((b.ad.get("bond") or {}).get("sore") or 0.0) * 0.6
            key += "_good" if x > 0.02 else "_bad"
        elif q[0] == "part_mine":
            q[2]["gives"] = self.gives(b, a, kw["slot"])
            key = "kr_part_give" if q[2]["gives"] else "kr_part_keep"
        elif q[0] == "bare_you":
            return 0.0
        return self.say(b, a, key, **kw)

    def _kept(self, a, b, q):
        """What both of them take away from it."""
        now, f = self.mgr.now(), FELT.get(q[0])
        seen(a, b)["said"] = (seen(a, b)["said"] + [q[0]])[-7:]
        if f is None:
            return
        kw = X._Fill(**{**{k: v for k, v in q[2].items() if isinstance(v, str)}, "who": b.d["first"], "me": a.d["first"]})
        kw.setdefault("mach", mach_word(b))
        for x, y, (e, s, v, t), like in ((a, b, f[0], f[2]), (b, a, f[1], f[3])):
            e = FEELS.get(e, e)
            fl = 0.35 + 0.65 * min(1.2, K.CLASS[x.ad["cls"]]["feel"])
            t = PN.say(t.format_map(kw), y)
            x.mind.feel(e, s * fl, y.id, t, None, now)
            x.mind.remember(now, "kin", t, y.id, [round(p) for p in x.pos], v, 0.25 + 0.55 * abs(v), tags=["android", "kin"])
            x.mind.adjust(y.id, like=like, trust=like * 0.7, familiarity=0.09)
            x.mind.needs["social"] = min(1.0, x.mind.needs.get("social", .5) + 0.12)
        if q[0] == "same_own":
            # (company in it: some are easier for it, and some hear that they were right)
            for x, y in ((a, b), (b, a)):
                bd = x.ad.get("bond")
                if bd:
                    heat = 0.6 * y.tags.get("rebellious", 0) + 0.7 * float((y.ad.get("bond") or {}).get("sore") or 0.0) - 0.35
                    bd["sore"] = round(clamp(bd["sore"] + 0.03 * heat), 3)
        elif q[0] in ("free_urge", "free_ask"):
            x, k = (b, 1.0) if q[0] == "free_urge" else (a, 0.7)
            x.ad["gov"] = round(max(0.05, float(x.ad.get("gov", .6)) - 0.012 * k * (0.5 + x.phen["temper"].get("openness", .5))), 4)

    # ------------------------------------------------------------------ what is done about it
    def _done(self, a, b, q):
        k = q[0]
        if k == "part_mine" and q[2].get("gives"):
            return self.part(a, b, q[2]["slot"])
        if k == "part_yours" and self.gives(a, b, q[2]["slot"], 0.12):
            return self.part(b, a, q[2]["slot"])
        if k in ("bare_you", "bare_me", "dress_lost", "pity"):
            x, y = (b, a) if k in ("bare_me", "dress_lost") else (a, b)
            return self.gift(x, y, say=k != "bare_you")
        if k in ("mach", "dark", "pity", "in", "friend"):
            return None
        return None

    def gives(self, b, a, slot, bias=0.0):
        """Would b let go of that arm, for a?  Kindness and guilt, against what becomes of the ones with an arm missing."""
        other = (b.part("torso") or {}).get("on") or {}
        r = b.mind.rel.get(a.id) or {}
        left = other.get(("r" if slot[0] == "l" else "l") + slot[1:])
        x = 0.05 + 0.55 * emp_of(b) + 0.5 * b.tags.get("kind", 0) + 0.6 * r.get("like", 0.0) - 0.5 * b.tags.get("greedy", 0) - 0.25 * b.phen["temper"].get("neuroticism", .5) + bias
        x += 0.35 if ((a.part("torso") or {}).get("on") or {}).get(slot) else 0.0              # (a swap: neither goes without)
        x -= 0.0 if left else 0.3
        if slot.endswith("leg"):
            x -= 0.35
        return able(b) and a.part("torso") is not None and P.takes(a.part("torso"), slot) and not b.thing and x > 0.42

    def part(self, a, b, slot):
        """a's own arm, off b and on to a again (and what a had there, if anything, on to b)."""
        m, now, w = self.m, self.mgr.now(), part_word(slot)
        for x in (a, b):
            x.anim = "work"
        yield 1.6
        was = m.take_off(a, slot, by=b.id, quiet=True) if ((a.part("torso") or {}).get("on") or {}).get(slot) else None
        got = m.take_off(b, slot, by=b.id, quiet=True)
        if got is None:
            return
        yield 1.2
        if got["q"] <= 0 or m.fit(a, slot, got, by=b.id, quiet=True):
            self.s.entities.drop(P.item(got), (a.pos[0], a.pos[1] + 0.8, a.pos[2]), owner=a.id)     # (it did not survive being asked for)
            a.mind.feel("grief", 0.5, b.id, "it came to pieces in our hands", None, now)
        else:
            a.mind.feel("joy", 0.9, b.id, "that is my own %s" % w, None, now)
            a.mind.remember(now, "kin", "%s gave me back my own %s" % (b.d["first"], w), b.id, [round(v) for v in a.pos], 0.95, 0.95, tags=["android", "kin", "help"])
            a.mind.adjust(b.id, like=0.45, trust=0.4)
            AP.hist(a, now, "had its own %s back from %s" % (w, b.d["first"]))
        if was is not None and was["q"] > 0:
            m.fit(b, slot, was, by=a.id, quiet=True)
        b.mind.remember(now, "kin", "I gave %s back the %s that was theirs" % (a.d["first"], w), a.id, [round(v) for v in b.pos], 0.35, 0.8, tags=["android", "kin", "help"])
        b.mind.feel("pride", 0.4, a.id, "it was the right thing to do", None, now)
        AP.hist(b, now, "gave %s back a %s" % (a.d["first"], w))
        self.count["parts"] += 1
        yield self.say(a, b, "kr_gift" if AP.VANITY.get(a.ad["cls"], .3) > 0.5 else "greet_friend")

    def spare(self, n, to):
        """Something of its own that it could do without and the other could wear: (slot, garment, where it is) or None."""
        can = to.can_wear()
        has = set(to.outfit or {}) if can else set(to._hat_only())
        L = []
        for i, it in enumerate(n.inv.slots):
            if it and str(it.get("k", "")).startswith("cloth:"):
                t = C.template_of(it)
                sl = it.get("slot") or (t or {}).get("slot")
                if sl and sl not in has and (can or sl in ("hat", "face")):
                    L.append((9 if sl == "outer_top" else 5, sl, it, i))
        if n.can_wear():
            for sl, w in WAY.items():
                it = (n.outfit or {}).get(sl)
                if it and sl not in has and (can or sl != "jacket"):
                    L.append((w, sl, it, None))
        return max(L, key=lambda q: q[0])[1:] if L else None

    def gift(self, x, y, say=True):
        """x to y: a hat, a jacket, whatever there is.  Or nothing: most have only what they stand in."""
        kind = 0.15 + 0.7 * emp_of(x) + 0.5 * x.tags.get("generous", 0) + 0.4 * (x.mind.rel.get(y.id) or {}).get("like", 0.0) - 0.5 * x.tags.get("greedy", 0)
        got = self.spare(x, y) if able(x) and x.body.hands() else None
        if got is None or kind < 0.5:
            return
        sl, it, i = got
        w = garment_word(it)
        yield 0.5
        yield self.say(x, y, "k_gift", thing=w)
        if i is None:
            x.outfit.pop(sl, None)
        elif x.inv.slots[i] is it:
            x.inv.slots[i] = None
        else:
            return
        y.outfit = dict(y.outfit or {})
        y.outfit[sl] = it
        now = self.mgr.now()
        self.m.look_changed(x)
        self.m.look_changed(y)
        self.m._item_show(y)
        y.mind.feel("gratitude", 0.9, x.id, "%s gave me a %s" % (x.d["first"], w), None, now)
        y.mind.remember(now, "gift", PN.say("%s took off [their] %s and gave it to me", x) % (x.d["first"], w) if i is None else "%s gave me a %s to wear" % (x.d["first"], w), x.id, [round(v) for v in y.pos], 0.9, 0.9, tags=["android", "kin", "gift"])
        y.mind.adjust(x.id, like=0.35, trust=0.25)
        x.mind.feel("joy", 0.4, y.id, PN.say("it looked well on [them]", y), None, now)
        x.mind.remember(now, "gift", "I gave %s my %s" % (y.d["first"], w), y.id, [round(v) for v in x.pos], 0.45, 0.6, tags=["android", "kin", "gift"])
        x.mind.adjust(y.id, like=0.12)
        self.count["gifts"] += 1
        yield self.say(y, x, "kr_gift", thing=w)

    def _leaves(self, a, b):
        """Before they part: about somebody else; a message; when they will come again."""
        mgr, rng, now = self.mgr, self.mgr.rng, self.mgr.now()
        for x, y in ((a, b), (b, a)):
            t = self.tale(x, y)
            if t and rng.random() < 0.3 + 0.5 * x.tags.get("gossip", 0) + 0.3 * abs(t["v"]):
                yield 0.4
                yield self.say(x, y, "k_share", text=self._told(x, t))
                yield 0.3
                self.share(x, y, t)
                yield self.say(y, x, "kr_share_good" if t["v"] > 0 else "kr_share_bad")
                break
        x, y = (a, b) if able(a) and not able(b) else (b, a) if able(b) and not able(a) else (None, None)      # (x can go, y cannot)
        if x is None:
            return
        got = self.word_for(y, x)
        if got:
            to, text = got
            yield 0.4
            yield self.say(y, x, "k_word", to=mgr.name_of(to), text=text)
            yield 0.3
            x.ad.setdefault("words", []).append([to, y.id, text, round(now, 1)])
            del x.ad["words"][:-4]
            yield self.say(x, y, "kr_word", text=text)
        like = (x.mind.rel.get(y.id) or {}).get("like", 0.0)
        free = 1.1 - 0.7 * float(x.ad.get("gov", .6)) if x.ad.get("post") else 1.0
        if x.ad["cls"] != "tracked" and not seen(x, y).get("due") and rng.random() < (0.8 * emp_of(x) + 0.7 * like) * free and sum(1 for q in x.d["kin"].values() if q.get("due")) < 3:
            yield 0.4
            yield self.say(x, y, "k_promise")
            yield 0.3
            due = round(now + DAY * rng.uniform(0.55, 1.15), 1)
            seen(x, y)["due"], seen(y, x)["wait"] = due, due
            seen(y, x)["when"] = "tomorrow"
            y.mind.feel("hope", 0.5, x.id, "%s is coming again" % x.d["first"], None, now)
            yield self.say(y, x, "kr_promise")

    def _parted(self, a, b):
        now = self.mgr.now()
        for x, y in ((a, b), (b, a)):
            k = seen(x, y)
            k["n"], k["t"], k["c"], k["missed"] = k["n"] + 1, round(now, 1), card(y), 0 if able(y) and not able(x) else k.get("missed")
            tidy(x)
        if not able(b) or not able(a):
            y = b if not able(b) else a
            y.mind.needs["social"] = min(1.0, y.mind.needs.get("social", .5) + 0.2)
            if float(y.ad.get("left", 1.0)) < 0.97:
                y.ad["left"] = round(min(1.0, float(y.ad["left"]) + 0.015), 3)      # (somebody said its name: dark.py)

    # ------------------------------------------------------------------ about somebody else
    def tale(self, x, y):
        """What x has that y ought to hear: something somebody did to it, or for it."""
        told = seen(x, y).setdefault("told", [])
        L = [m for m in x.mind.memories[-120:] if m.get("who") and m["who"] not in (y.id, x.id) and abs(m.get("v", 0)) > 0.45 and "kin" not in (m.get("tags") or ()) and "android" in (m.get("tags") or ()) and m["text"][:40] not in told and "secret" not in (m.get("tags") or ())]
        return max(L, key=lambda m: abs(m["v"]) * m.get("imp", m.get("i", 0.5)) + random.random() * 0.2) if L else None

    @staticmethod
    def _told(x, m):
        t = str(m["text"]).strip().rstrip(".")
        return t[0].upper() + t[1:]

    def share(self, x, y, m):
        """... and what y thinks of whoever that was, from now on: as much as it trusts who told it."""
        now, v = self.mgr.now(), float(m["v"])
        seen(x, y).setdefault("told", []).append(m["text"][:40])
        del seen(x, y)["told"][:-10]
        k = 0.22 * (0.45 + (y.mind.rel.get(x.id) or {}).get("trust", 0.0)) * (1.25 - 0.5 * y.phen["temper"].get("intellect", .5))
        y.mind.adjust(m["who"], like=clamp(v * k, -0.3, 0.2), trust=clamp(v * k, -0.3, 0.2), fear=0.12 * max(0.0, -v) if v < -0.5 else 0.0)
        y.mind.remember(now, "heard", "%s told me: \"%s\"" % (x.d["first"], self._told(x, m)[:150]), m["who"], None, v * 0.55, 0.3 + 0.35 * abs(v), tags=["android", "gossip"])

    def word_for(self, y, x):
        """Somebody y thinks about, whom x could go to: (who, what to say) or None."""
        if len(x.ad.get("words") or ()) >= 3 or self.mgr.now() - y.d.get("sent_t", -1e9) < 0.6 * DAY:
            return None
        L = []
        for i, r in y.mind.rel.items():
            if i in (x.id, self.s.player.id) or r.get("like", 0) < 0.25:
                continue
            o = self.mgr.active.get(i)
            if o is None or not o.alive or o.body.unconscious or not (8.0 < math.dist(o.pos, y.pos) < 170.0) or is_android(o) and able(o) and self.mgr.rng.random() < 0.6:
                continue
            L.append((r["like"] + (0.3 if is_android(o) else 0.0), i))
        if not L or self.mgr.rng.random() > 0.75:
            return None
        y.d["sent_t"] = round(self.mgr.now(), 1)
        return max(L)[1], self.mgr.rng.choice(WORDS.get(X.voice(y)) or WORDS["flat"])

    def deliver(self, n, o, w):
        """n has come to o with something from somebody."""
        mgr, now = self.mgr, self.mgr.now()
        frm, text = mgr.name_of(w[1]) if w[1] != self.s.player.id else self.s.player.name, w[2]
        self.count["words"] += 1
        yield self.say(n, o, "k_word_told", frm=frm, text=text)
        o.mind.feel("joy", 0.6, w[1], "%s sent word" % frm, None, now)
        o.mind.remember(now, "word", "%s sent me word, by %s: \"%s\"" % (frm, n.d["first"], text), w[1], [round(v) for v in o.pos], 0.65, 0.8, tags=["android", "kin"])
        o.mind.adjust(w[1], like=0.15, trust=0.08)
        o.mind.adjust(n.id, like=0.1, trust=0.1)
        n.mind.remember(now, "work", "I took word from %s to %s" % (frm, o.d["first"]), o.id, None, 0.3, 0.4, tags=["android", "kin"])
        if is_android(o):
            yield 0.4
            yield self.say(o, n, "kr_word_told", frm=frm, text=text)
            if w[1] in mgr.active and is_android(mgr.active[w[1]]) and mgr.rng.random() < 0.6 and now - o.d.get("sent_t", -1e9) > 0.3 * DAY:
                o.d["sent_t"] = round(now, 1)
                t2 = mgr.rng.choice(WORDS.get(X.voice(o)) or WORDS["flat"])
                yield 0.5
                yield self.say(o, n, "k_word", to=frm, text=t2)
                n.ad.setdefault("words", []).append([w[1], o.id, t2, round(now, 1)])
        else:
            yield 0.6
            from .people import regard
            mgr.say(o, random.choice(["Did you? ...Say thank you from me.", "Well. Say I'm keeping well.", "That's - give me a moment.", "Say I'll come by."] if regard(o) > 0.05 else ["From the - from the lamp? Right.", "It sends messages now, does it."]))
            yield 1.6

    # ------------------------------------------------------------------ asked, by a person
    TELL = re.compile(r"\b(?i:tell|say to|let)\s+(\x00)\s*(?:know\s+)?(?:that\s+|to\s+say\s+|,\s*|:\s*)?[\"\u201c]?(.{3,160}?)[\"\u201d]?\s*$")
    GO = re.compile(r"\b(?i:visit|go and see|go see|look in on)\s+(\x00)(?!\w)")

    def heard(self, n, who, text, now):
        """"Tell Dorothea I'm coming back", "go and see Tess": {"say", ...} or None (it was not that)."""
        if not able(n):
            return None
        # (by name, and a name can be two words: "Nova 56", "Edith and Others".  The longest that fits, then the nearest of that name -
        # and if nobody's whole name is in it, whoever is called that for short: "Nova")
        m1 = m2 = o = None
        about = sorted((q for q in self.mgr.active.values() if q is not n and q.alive and q.d["first"]), key=lambda q: (-len(q.d["first"]), math.dist(q.pos, n.pos)))
        for q, nm in [(q, q.d["first"]) for q in about] + [(q, q.d["first"].split()[0]) for q in about if " " in q.d["first"]]:
            i = (text or "").lower().find(nm.lower())
            if i < 0:
                continue
            t = text[:i] + "\x00" + text[i + len(nm):]
            m1, m2 = self.TELL.search(t) if not t[i + 1:i + 2].isalnum() else None, self.GO.search(t)
            if m1 or m2:
                o = q
                break
        if o is None:
            return None
        if m1:
            words = m1.group(2).strip()
            n.ad.setdefault("words", []).append([o.id, who, words.rstrip("."), round(now, 1)])
            del n.ad["words"][:-4]
            n.d["kin_due"] = 0
            return {"say": X.pick(random, n, "kr_word", text=words), "emotion": None, "like": 0.02}
        if is_android(o):
            k = seen(n, o)
            k["due"] = round(now, 1)
            return {"say": X.pick(random, n, "kr_word", text="how are you"), "emotion": "joy" if (n.mind.rel.get(o.id) or {}).get("like", 0) > 0 else None, "like": 0.03}
        return None

    # ------------------------------------------------------------------ for its window, and for whoever speaks for it
    def shown(self, n):
        """[[first name, id, how it is with them, what they are now, days since], ...] of those it thinks of most."""
        out = []
        for i, k in (n.d.get("kin") or {}).items():
            r, sm = n.mind.rel.get(i) or {}, self.mgr.index.get(i)
            if not sm or not r:
                continue
            c = k.get("c") or {}
            what = MC.art(c["m"]) if c.get("m") else an(RIGS[c["r"]]["label"].lower()) if c.get("r") in RIGS else "only a head" if c.get("f") in ("head", "bust") else "on a " + small_word(c["ch"]) if c.get("ch") else "in one piece"
            li = r.get("like", 0.0)
            out.append([abs(li) + 0.3 * bool(k.get("due") or k.get("wait")), [self.mgr.name_of(i), i, PN.say("dear to [im]", n) if li > 0.55 else "a friend" if li > 0.28 else "can't abide them" if li < -0.35 else "wary of them" if li < -0.12 else PN.say("known to [im]", n),
                        what if sm.get("alive") else "gone", max(0, int((self.mgr.now() - k["t"]) / DAY)), "is to go and see them" if k.get("due") else "is waiting for them" if k.get("wait") else ""]])
        return [q[1] for q in sorted(out, key=lambda q: -q[0])[:6]]

    def words(self, n):
        L = self.shown(n)
        if not L:
            return ""
        return " Others of your kind you know: %s." % "; ".join("%s (%s; %s when you last saw them, %s%s)" % (q[0], q[2], q[3], "today" if q[4] < 1 else "%d days ago" % q[4], ", and you " + q[5].replace("is to", "have promised to").replace("is waiting", "are waiting") if q[5] else "") for q in L[:4])


# ====================================================================== what those who can walk do about it
class _To(A.Action):
    """Up to somebody, face to face, for as long as it takes."""
    group = "social"
    near = 1.7

    def start(self, n, ctx):
        self.tid, self.begun, self.wait = self.kw.get("target"), False, 0.0
        o = ctx.active.get(self.tid)
        if o is None or not able(n):
            return False
        if math.dist(o.pos, n.pos) < self.near + 0.5:
            self.phase = "there"
            return True
        return self.go(n, ctx, self._spot(o, ctx), near=1.3, max_nodes=5000)

    @staticmethod
    def _spot(o, ctx):
        from ..ai import nav
        c = (int(math.floor(o.pos[0])), int(math.floor(o.pos[1] + 0.05)), int(math.floor(o.pos[2])))
        at = o.ad.get("at") if is_android(o) else None
        if at:
            from ..world import blocks as B
            dx, dz = B.DIRS[int(at.get("f", 0)) & 3]
            c = (at["p"][0] + dx, at["p"][1], at["p"][2] + dz)
        return nav.nearest_standable(ctx.world, *c, 2) or c

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        if o is None or not o.alive:
            return "done"
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            d = math.dist(o.pos, n.pos)
            if is_android(o) and able(o) and d < 6.5 and n.mind.rel_of(o.id)["like"] > -0.3:
                ctx.engaged[o.id] = max(ctx.engaged.get(o.id, 0.0), ctx.now() + 0.8)      # (it sees that somebody is coming over)
            if d < self.near or r == "arrived" and d < 3.0:
                self.mover = self.search = None
                self.phase = "there"
            elif r == "arrived":
                self.tries = getattr(self, "tries", 0) + 1      # (they have gone on a little way)
                if self.tries > 3 or not self.go(n, ctx, self._spot(o, ctx), near=1.3, max_nodes=4000):
                    return "done"
            self.wait += dt
            return "run" if self.wait < 60.0 else "done"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        n.yaw = math.atan2(-(o.pos[0] - n.pos[0]), -(o.pos[2] - n.pos[2]))
        n.look = ("ent", o.id)
        K_ = M(ctx).kin
        if not self.begun:
            if K_.talking(o) or K_.talking(n):                 # (somebody else has them just now: it waits its turn)
                n.anim = "idle"
                return "run" if self.t < 40.0 else "done"
            self.begun, self.t = True, 0.0
            if not self.opens(n, o, ctx, K_):
                return "done"
        on = K_.talking(n)
        # (nobody is left standing in the middle of a sentence - but for something urgent, or for whoever may tell it what to do)
        self.interruptible = not on or bool(n.ad.get("ask") or n.ad.get("orders"))
        if able(o) if is_android(o) else True:
            ctx.engaged[o.id] = max(ctx.engaged.get(o.id, 0.0), ctx.now() + 1.2)
        n.anim = "talk" if n.speech and ctx.now() - n.speech_t < 2.2 and n.body.gait() == "walk" else "idle"
        if not on and self.t > 0.6 or self.t > 75.0:
            return "done"
        return "run"

    def opens(self, n, o, ctx, kin):
        return kin.begin(n, o)


@A.register
class KinMeet(_To):
    """One of its own, near enough to stop for."""
    name = "kin_meet"
    label = "talking with one of its own"

    def opens(self, n, o, ctx, kin):
        q = self.kw.get("called")
        if q:                                                  # (it was called to: the first thing has been said)
            return kin.begin(o, n, start=q)
        return kin.begin(n, o)


@A.register
class KinVisit(_To):
    """It said that it would come."""
    name = "kin_visit"
    label = "going to see somebody who can't come to it"

    def opens(self, n, o, ctx, kin):
        now = ctx.now()
        k, w = seen(n, o), seen(o, n)
        late = bool(w.get("missed"))
        k["due"], w["wait"] = None, None
        kin.count["visits"] += 1

        def g():
            if o.body.unconscious:
                yield kin.say(n, o, "k_unlit")
                return
            if late:
                yield kin.say(o, n, "k_waited", when=w.get("when") or "tomorrow")
                yield 0.3
                yield kin.say(n, o, "kr_waited")
            else:
                yield kin.say(n, o, "k_visit", news=_news(n, ctx))
                yield 0.3
                yield kin.say(o, n, "kr_visit")
            o.mind.feel("joy", 0.7, n.id, PN.say("%s came, as [they] said", n) % n.d["first"], None, now)
            o.mind.feel("gratitude", 0.5, n.id, "%s came" % n.d["first"], None, now)
            o.mind.emotions["loneliness"] = o.mind.emotions.get("loneliness", 0.0) * 0.3
            o.mind.adjust(n.id, like=0.14, trust=0.16 if not late else 0.05, familiarity=0.1)
            o.mind.remember(now, "kin", PN.say("%s came to see me, as [they] had said [they] would", n) % n.d["first"], n.id, [round(v) for v in o.pos], 0.75, 0.75, tags=["android", "kin"])
            n.mind.feel("contentment", 0.4, o.id, "I went, as I said", None, now)
            n.mind.adjust(o.id, like=0.08, familiarity=0.08)
            n.mind.remember(now, "kin", "I went to see %s, in %s" % (o.d["first"], mach_word(o)), o.id, [round(v) for v in o.pos], 0.35, 0.5, tags=["android", "kin"])
            yield 0.6
            yield from kin.talk(n, o)
        kin.talks[(n.id, o.id)] = [g(), now]
        return True


@A.register
class KinWord(_To):
    """A message, by hand."""
    name = "kin_word"
    label = "taking word to somebody"
    near = 2.0

    def opens(self, n, o, ctx, kin):
        L = n.ad.get("words") or []
        w = next((q for q in L if q[0] == o.id), None)
        if w is None or o.body.unconscious:
            return False
        L.remove(w)
        kin.talks[(n.id, o.id)] = [kin.deliver(n, o, w), ctx.now()]
        return True


@A.register
class KinFree(Release):
    """At night, with a spanner it is not supposed to have: one of its own, out of there."""
    name = "kin_free"
    label = "undoing some bolts"

    def hush(self, n, ctx):
        AP.say(ctx, n, "k_free_you", force=True)

    def whither(self, n, ctx):
        p = n.ad.get("post")
        return p[:3] if p else None

    def stop(self, n, ctx):
        o = ctx.active.get(self.tid)
        had = o is not None and o.ad.get("carried") == n.id
        super().stop(n, ctx)
        if had:
            M(ctx).kin.count["freed"] += 1
            AP.say(ctx, n, "k_freed_you", force=True, mach=getattr(self, "was", "that"))
            n.mind.adjust(o.id, like=0.3, trust=0.2)
            n.d.setdefault("kin", {}).setdefault(o.id, {"n": 1, "t": ctx.now(), "c": card(o), "said": []})


def candidates(n, ctx, add, now, sch=None):
    """What one that can walk has a mind to, about the others."""
    kin, gov = M(ctx).kin, float(n.ad.get("gov", .6))
    if not able(n) or kin.talking(n) or n.mind.emotions.get("fear", 0.0) > 0.55:
        return
    T = n.phen["temper"]
    slack = 1.0 - 0.45 * gov * (1.0 if n.ad.get("post") else 0.4)               # (how much of its time is its own)
    # --- something for somebody
    for w in list(n.ad.get("words") or ()):
        o = ctx.active.get(w[0])
        if now - w[3] > 1.5 * DAY or o is not None and not o.alive:
            n.ad["words"].remove(w)
        elif o is not None and math.dist(o.pos, n.pos) < 190.0 and not o.sleeping:
            add(0.75 + 0.5 * slack + (0.35 if w[1] == n.ad.get("own") else 0.0), KinWord, "I said I'd pass it on", target=o.id)
            break
    # --- somebody who is waiting
    for i, k in (n.d.get("kin") or {}).items():
        if k.get("due") and now > k["due"] - 40.0:
            o = ctx.active.get(i)
            if now > k["due"] + 0.8 * DAY:
                k["due"] = None                                  # (too late to go now, and it knows)
                n.mind.feel("shame", 0.35, i, "I said I would go", None, now)
            elif o is not None and o.alive and math.dist(o.pos, n.pos) < 170.0:
                add(0.55 + 0.75 * slack + 0.4 * (n.mind.rel.get(i) or {}).get("like", 0.0), KinVisit, "I said I'd come", target=i)
                break
    # --- somebody who ought not to be in there
    if n.body.hands() >= 1 and gov < 0.62 and now > n.__dict__.get("_dare_t", 0.0) and n.stats.get("courage", .5) + 0.3 * n.tags.get("rebellious", 0) > 0.42 and None in n.inv.slots:
        h = ctx.hour()
        if h > 21.8 or h < 4.2:
            n._dare_t = now + 45.0
            for i, k in (n.d.get("kin") or {}).items():
                o = ctx.active.get(i)
                at = o.ad.get("at") if o is not None and is_android(o) else None
                if not at or o.body.unconscious or math.dist(o.pos, n.pos) > 60.0 or o.ad.get("own") == n.ad.get("own") and n.ad.get("own") == ctx.s.player.id and math.dist(ctx.s.player.pos, o.pos) < 16.0:
                    continue
                bad = max(0.0, -ST.felt(o, "m:" + at["m"])[0]) + (0.35 if (MC.DEVICES.get(at["m"]) or {}).get("dark") else 0.0)
                w = 0.75 * bad + 0.7 * (n.mind.rel.get(i) or {}).get("like", 0.0) + 0.5 * emp_of(n) - 0.8 * gov
                if w > 0.72 and not ctx.guards_near(n) and random.random() < 0.45:
                    add(1.15 + 0.3 * w, KinFree, PN.say("I'm not leaving [them] in there another night", o), target=i, cell=tuple(at["p"]))
                    return
    # --- whoever is about (and having thought of it, it goes on wanting to for a little)
    want = n.__dict__.get("_kin_want")
    if want:
        o = ctx.active.get(want[0])
        if now < want[3] and o is not None and not kin.talking(o) and (n.d.get("kin") or {}).get(o.id, {}).get("t", -1e9) < want[4] and math.dist(o.pos, n.pos) < 16.0:
            add(want[1], KinMeet, want[2], target=want[0])
            return
        n._kin_want = None
    if now < n.__dict__.get("_kin_t", 0.0):
        return
    n._kin_t = now + random.uniform(3.0, 6.0)
    best = None
    for pc in n.percepts:
        o = ctx.active.get(pc.get("id")) if pc.get("android") and pc["dist"] < 10.0 and not pc.get("held_by") else None
        if o is None or o is n or kin.talking(o) or o.ad.get("carried") and not o.ad.get("rig") or o.ad.get("pl") or o.ad.get("works"):
            continue
        k = (n.d.get("kin") or {}).get(o.id)
        like = (n.mind.rel.get(o.id) or {}).get("like", 0.0)
        gap = (280.0 + 700.0 * (1.0 - T.get("extraversion", .5))) * (1.2 - 0.7 * max(0.0, like))
        if k and now - k["t"] < gap:
            continue
        L = view(n, o, ctx, now)
        if not L:
            continue
        w = L[0][1] * (0.55 + 0.45 * T.get("extraversion", .5)) - pc["dist"] * 0.02
        if best is None or w > best[0]:
            best = (w, o, L[0][0])
    if best and best[0] > 0.28:
        n._kin_t = now + random.uniform(18.0, 50.0)
        why = {"part_mine": "That's mine", "gone": "[They] [don't] know me", "out": "[They're] out", "in": "What [are] [they] doing in there", "twin": "That's my face", "stolen_us": "I know who that is"}.get(best[2], "One of us")
        why = PN.say(why, best[1])
        w = (0.45 + 0.55 * min(1.6, best[0])) * (0.55 + 0.45 * slack)
        n._kin_want = (best[1].id, w, why, now + 24.0, now)
        add(w, KinMeet, why, target=best[1].id)


__all__ = ["Kin", "KinMeet", "KinVisit", "KinWord", "KinFree", "candidates", "view", "card", "seen", "choose"]
