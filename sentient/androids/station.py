"""What it is to be used for that: how one of them takes the work it is put to, the machine it is made part of, the legs it is given.

Nothing here says "a nandroid hates vending machines".  Every way of using somebody is described by what there is in it (USES: how far
it makes a tool of them, whether money goes in, who can see, how dirty, how still, whether it wants a mind, a gift, a kind heart, whose
joke it is...), and every one of them by what they mind and what they are glad of:

  TASTE     what its kind makes of each of those: a doll made for good houses, a hostess who has been looked at for a living, a lifter, a box
  SHIFT     bent by this unit's own temperament and tags: the proud, the greedy, the shy, the servile, the neat, the one who thinks it is funny
  fit       what its model was made for; the price of the ones that cost most; what it has got used to; and who has been kind about it

`felt` adds that up: -1 (mortified) .. 1 (proud), and which things in it weigh the most.  So most nandroids would rather be switched off
than sell tea out of a wall, a fembot shrugs, a labor robot minds only that it cannot turn round, a Basic has no opinion - and there is
a greedy, thick-skinned Marigold somewhere who thinks it is the best job she has ever had.

Everything that uses one asks here: the machines (persona.mounted, tick_self, machines.skill), other bodies (persona.opinion), the duties
(duty.weigh, bond.grudge), what is said about it (words) and what the others make of seeing it (kin.py, people.py).
"""
import math

from ..core.rng import clamp
from . import catalog as K

#               tool        a part of a machine, not somebody          still   it cannot leave the spot, or turn round
#               coin        they pay, and it does it                   wit     it wants a mind
#               show        everybody can see                          art     it wants something fine: a voice, an eye, a story
#               serve       at anybody's beck and call                 care    it does somebody good
#               dirt        soot, grease, what people drop             joke    it is somebody's idea of a joke
#               hurt        it is knocked about, heated, pricked       say     people do as it says
#               alone       nobody to talk to                          mind   it is done to who they are: something is taken out, or put in
#               harm        somebody else comes to harm by it
MEASURES = ("tool", "coin", "show", "serve", "dirt", "still", "wit", "art", "care", "joke", "hurt", "say", "alone", "mind", "harm")


def _t(*v):
    return dict(zip(MEASURES, v))


TASTE = {
    #               tool   coin   show  serve  dirt  still   wit   art   care  joke   hurt   say  alone  mind   harm
    "nandroid": _t(-.78, -.70, -.34, +.30, -.62, -.36, +.30, +.55, +.85, -.72, -.90, +.08, -.42, -.95, -1.15),
    "fembot":   _t(-.36, -.10, +.06, -.16, -.32, -.34, +.28, +.42, +.28, -.42, -.70, +.36, -.24, -.80, -.75),
    "labor":    _t(-.22, -.10, -.30, -.26, +.10, -.46, +.08, +.12, +.42, -.24, -.14, +.30, +.04, -.42, -.62),
    "basic":    _t(-.05, +.00, +.00, +.08, -.02, -.04, +.10, +.02, +.05, +.00, -.12, +.04, +.00, -.14, -.10),
    "tracked":  _t(-.04, +.00, -.04, +.06, +.06, -.20, +.04, +.00, +.06, -.03, -.12, +.04, -.05, -.10, -.10),
    "errand":   _t(-.04, +.04, +.02, +.16, +.02, -.30, +.05, +.05, +.12, +.02, -.15, +.02, -.18, -.12, -.22),
}
# what bends that: a trait (how far above or below the middle it is), or a tag (how much of it there is)
SHIFT = {
    "tool": (("openness", .16), ("neuroticism", -.2), ("humor", .12), ("#proud", -.3), ("#servile", .22), ("#rebellious", -.2)),
    "coin": (("greed", .5), ("extraversion", .16), ("#proud", -.34), ("#servile", .14), ("#shy", -.1)),
    "show": (("extraversion", .5), ("neuroticism", -.22), ("#shy", -.55), ("#proud", .05)),
    "serve": (("agreeableness", .42), ("#servile", .3), ("#kind", .15), ("#proud", -.42), ("#rebellious", -.34)),
    "dirt": (("conscientiousness", -.14), ("#neat", -.42), ("#practical", .34), ("#hardworking", .16)),
    "still": (("openness", -.26), ("impulsivity", -.22), ("neuroticism", -.08), ("#lazy", .42), ("#calm", .22)),
    "wit": (("intellect", .62), ("#bookish", .3), ("#curious", .15), ("#lazy", -.2)),
    "art": (("musicality", .36), ("creativity", .4), ("humor", .08)),
    "care": (("empathy", .7), ("agreeableness", .15), ("#kind", .25)),
    "joke": (("humor", .6), ("neuroticism", -.3), ("#proud", -.45)),
    "hurt": (("risk", .26), ("neuroticism", -.26)),
    "say": (("aggression", .3), ("conscientiousness", .22), ("#proud", .3), ("#lawful", .18), ("#shy", -.3)),
    "alone": (("extraversion", -.5), ("neuroticism", -.16), ("#shy", .45)),
    "mind": (("openness", .12), ("neuroticism", -.3), ("#proud", -.25), ("#rebellious", -.3), ("#servile", .15)),
    "harm": (("empathy", -.6), ("aggression", .3), ("#kind", -.35), ("#aggressive", .28)),
}
# what one says is the matter with it - or the good of it
BAD = {"tool": "I'm a part of a machine", "coin": "they put coins in me", "show": "anybody can walk by and look", "serve": "anybody can snap their fingers at me", "dirt": "the dirt of it",
       "still": "I can't so much as turn round", "wit": "there's nothing in it for a mind", "art": "it asks for something I haven't got", "care": "I'm no good with people", "joke": "I'm somebody's joke",
       "hurt": "it hurts", "say": "I have to tell people what to do", "alone": "there's nobody to talk to", "mind": "it goes into my head, and there's less there when it comes out", "harm": "somebody gets hurt by it, and I am what does it"}
GOOD = {"tool": "it's good to be part of something that works", "coin": "it pays", "show": "people stop and look", "serve": "I like to be asked", "dirt": "it's honest dirt", "still": "I can be still",
        "wit": "it wants somebody who can think", "art": "it's a thing done well, and it's mine", "care": "it does somebody good", "joke": "it is quite funny", "hurt": "I can take it", "say": "people do as I say",
        "alone": "nobody bothers me"}


def use(label, fit=(), **m):
    return dict(label=label, fit=tuple(fit), m={k: float(v) for k, v in m.items() if v})


# ---- every way there is of using one: "m:" a machine (machines.py), "c:" a body that is no body, "d:" a duty (duty.py), "r:" a rig that
#      is carried (rigs.py), "x:" the rest
USES = {
    # the first twelve machines
    "m:android_rack": use("a head on a shelf", tool=.5, coin=.5, show=.6, still=1, alone=.3),
    "m:cortex_terminal": use("a computer's processor", ("clerk", "library"), tool=.7, wit=.9, still=1, serve=.3, alone=.3),
    "m:cortex_server": use("a mind rented by the hour", ("clerk",), tool=1, coin=.5, wit=.4, still=1, alone=.9, hurt=.4),
    "m:head_lamp": use("a street lamp", ("road", "guard"), tool=.8, show=.5, still=1, alone=.6, care=.2),
    "m:head_harness": use("a head on a wall", tool=.6, show=.8, still=1, joke=.7, hurt=.3),
    "m:head_plinth": use("an exhibit", ("museum", "manor", "stage"), tool=.3, show=1, still=1, wit=.3, art=.2),
    "m:head_sign": use("an advertisement", ("shop", "station"), tool=.7, coin=.6, show=1, serve=.3, still=1),
    "m:head_turnstile": use("a gate post", ("guard", "station"), tool=.7, show=.5, still=1, say=.7, wit=.2),
    "m:head_vendor": use("a vending machine", ("shop", "arcade"), tool=.9, coin=1, show=.6, serve=.5, still=1, joke=.25),
    "m:head_jukebox": use("a jukebox", ("stage", "music", "club"), tool=.6, coin=.5, show=.6, still=1, art=1),
    "m:head_scarecrow": use("a scarecrow", ("farm", "park"), tool=.6, still=1, alone=1, joke=.5, dirt=.3),
    "m:head_intercom": use("a doorbell", ("porter", "hotel", "guard"), tool=.7, still=1, say=.3, serve=.3, alone=.3),
    # what else one may be put to
    "x:pod": use("goods in a window", tool=.2, coin=.7, show=.9, still=.7),
    "x:follow": use("somebody's shadow", ("escort", "porter"), serve=.4, care=.2),
    "x:kept": use("kept", serve=.4),
    # the duties (duty.py)
    "d:gather": use("picking up after people", ("maid", "sweep"), dirt=.35, serve=.4), "d:putaway": use("putting things away", ("maid", "library"), serve=.2, wit=.1), "d:return": use("running after somebody's things", serve=.5, care=.4),
    "d:sweep": use("sweeping floors", ("maid", "sweep", "clean"), dirt=.5, serve=.35, tool=.1, alone=.15), "d:dust": use("dusting", ("maid", "museum", "library"), dirt=.25, serve=.25),
    "d:wipe": use("wiping down tables", ("maid", "tavern", "kitchen"), dirt=.4, serve=.35), "d:seats": use("straightening chairs", ("maid",), serve=.25), "d:beds": use("making beds", ("maid", "hotel", "clinic"), serve=.4, dirt=.15),
    "d:lamps": use("trimming lamps", ("maid", "road"), serve=.15, dirt=.2), "d:plants": use("watering plants", ("park", "maid"), care=.4), "d:hearth": use("minding a fire", ("maid", "forge"), dirt=.35, serve=.2),
    "d:wash": use("washing up", ("kitchen", "maid", "tavern"), dirt=.6, serve=.4), "d:trough": use("filling a trough", ("farm",), dirt=.5, care=.3), "d:desk": use("paperwork", ("clerk", "library"), wit=.45, alone=.1),
    "d:bench": use("standing at a bench", ("laborer", "builder", "workshop", "forge"), tool=.45, dirt=.45), "d:stove": use("cooking", ("kitchen", "maid"), art=.3, serve=.35, dirt=.2), "d:stock": use("carrying stock", ("porter", "shop"), tool=.4, dirt=.3),
    "d:crops": use("field work", ("farm",), dirt=.7, tool=.4), "d:doors": use("shutting doors after people", serve=.25), "d:round": use("keeping watch", ("guard", "soldier"), say=.5, alone=.25), "d:mend": use("mending what somebody broke", ("builder", "workshop"), care=.2, dirt=.3, wit=.2),
    "d:clear": use("clearing things away", ("scrap", "builder"), dirt=.4, tool=.2), "d:greet": use("saying hello", ("hotel", "shop", "station"), serve=.35, show=.2), "d:recommend": use("finding somebody a book", ("library",), wit=.6, care=.4),
    "d:guide": use("showing people round", ("museum", "hotel"), wit=.5, show=.5, say=.2), "d:read_to": use("reading aloud", ("library", "school"), art=.6, care=.6), "d:comfort": use("sitting with somebody", ("clinic", "school"), care=1),
    "d:serve_table": use("waiting on tables", ("tavern", "kitchen", "club"), serve=.8, show=.3, coin=.2), "d:loans": use("asking after a book", ("library",), say=.3), "d:machine": use("seeing to one of my own", care=.7), "d:mind": use("minding a place", ("shop", "clerk", "guard", "library"), say=.25, wit=.15),
    "d:rehearse": use("performing", ("stage", "music", "club"), art=.8, show=.7), "d:haul": use("hauling", ("porter", "dock", "laborer", "builder"), tool=.6, dirt=.35),
    # other bodies
    "c:tracked": use("a box on tracks", ("sweep", "road"), tool=.8, show=.5, dirt=.4, joke=.35), "c:errand": use("a body made of other people", tool=.7, show=.5, mind=.3, hurt=.15), "c:head": use("only a head", tool=.3, still=.9, alone=.3),
}


from .device_table import DEVICES as _DEVICES                                       # noqa: E402  (the second lot of machines says it for itself)
for _k, _d in _DEVICES.items():
    USES["m:" + _k] = use(_d["label"].lower() if _d["label"].startswith("The ") else ("an " if _d["label"][0] in "AEIOU" else "a ") + _d["label"].lower(), _d["fit"], **_d["use"])


# the yard machines, each its own (catalog.CHASSIS, errand.py).  They are all of them made of somebody (mind), and to carry people home in the dark is
# still not the same as to eat what is lying in the road
for _k, _m in {
        "gibbet": dict(tool=.4, show=.6, alone=.4, care=.35, hurt=.2, mind=.15), "glazier": dict(tool=.55, dirt=.3, show=.4, joke=.15, mind=.3), "scour": dict(tool=.6, dirt=1, show=.3, mind=.3, alone=.2),
        "feeder": dict(serve=.6, care=.6, show=.3, tool=.4, mind=.25), "courier": dict(tool=.4, serve=.35, show=.4, care=.3, mind=.45), "maw": dict(tool=.9, dirt=1, show=.4, harm=.35, joke=.3, mind=.25),
        "vigil": dict(tool=.3, alone=.55, care=.35, wit=.2, show=.2, mind=.25), "lung": dict(show=1, say=.5, art=.2, hurt=.3, mind=.4), "bearer": dict(care=.65, alone=.4, art=.2, tool=.2, mind=.2),
        "scaffold": dict(tool=.7, show=.3, serve=.2, mind=.25), "gullet": dict(tool=.75, dirt=.8, harm=.45, alone=.45, mind=.25), "reaper": dict(tool=.55, art=.15, harm=.3, mind=.3),
        "knacker": dict(tool=.4, wit=.25, harm=1, mind=.6, dirt=.4), "pall": dict(serve=.55, care=.6, show=.3, tool=.35, mind=.45), "larder": dict(serve=.7, tool=.6, show=.2, alone=.15, mind=.3),
        "wheel": dict(tool=.6, hurt=.7, alone=.6, show=.4, mind=.3), "clinker": dict(tool=.5, dirt=1, hurt=.35, mind=.2), "choir": dict(art=1, show=.8, coin=.5, mind=.4, tool=.2),
        "paviour": dict(tool=.6, dirt=.55, alone=.2, art=.15, harm=.1, mind=.2), "courser": dict(care=.55, serve=.3, show=.25, tool=.25, mind=.15),
        # the twelve of the great works (errand2.py).  Two of them were made to like it
        "overseer": dict(wit=.35, show=.35, harm=.3, tool=.2, alone=.25, mind=.2), "stoker": dict(tool=.55, dirt=.6, care=.3, hurt=.25, mind=.25), "gibbon": dict(tool=.4, joke=.35, show=.35, alone=.2, mind=.2),
        "shears": dict(art=.35, harm=.55, tool=.35, show=.25, mind=.35), "hod": dict(tool=.85, serve=.4, mind=.45, hurt=.2), "looker": dict(wit=.55, care=.35, tool=.35, mind=.3, alone=.15),
        "scribe": dict(wit=.6, say=.3, alone=.2, mind=.35, serve=.2), "mastiff": dict(harm=.55, tool=.4, joke=.2, show=.2, mind=.3), "maestro": dict(art=1, show=.9, mind=.5, tool=.15),
        "gleaner": dict(dirt=.7, tool=.35, alone=.3, joke=.15, mind=.1), "milliner": dict(art=.6, show=.75, harm=.35, mind=.65), "drayman": dict(tool=.7, say=.35, coin=.35, show=.3, mind=.2)}.items():
    _x = K.MODELS["errand"][K.INDEX["errand"][_k]]
    USES["c:errand:" + _k] = use("%s %s, going about %s" % ("an" if _x["name"][0] in "AEIOU" else "a", _x["name"].lower(), K.CHASSIS[_k][4]), _x["roles"], **_m)


from .rig_table import RIGS as _RIGS                                              # noqa: E402  (what one is carried about in: rigs.py)
for _k, _d in _RIGS.items():
    USES["r:" + _k] = use(_d["words"], _d["fit"], **_d["use"])


def body_use(n):
    """What it is to go about on what it goes about on, when that is no body: "c:errand:courier", "c:tracked" - or None."""
    t = n.part("torso")
    if t is None or t["c"] not in ("tracked", "errand"):
        return None
    k = "c:%s:%s" % (t["c"], K.model(t["c"], t["m"])["key"])
    return k if k in USES else "c:" + t["c"]


def add(key, label, fit=(), **m):
    """Another way of using one (machines, chassis and rigs put theirs here as they are defined)."""
    USES[key] = use(label, fit, **m)


def _made(n):
    return K.model(n.ad["cls"], n.ad["mdl"])


def taste(n):
    """This unit's own: what each measure is worth to it, -1..1.  (Worked out once, and again when anything about it has changed.)"""
    ad = n.ad
    tp = (n.phen or {}).get("temper") or {}
    key = (ad["cls"], ad["mdl"], round(float(ad.get("gov", .6)), 1), id(n.tags), len(n.tags))
    c = n.__dict__.get("_taste")
    if c is not None and c[0] == key:
        return c[1]
    base = TASTE.get(ad["cls"]) or TASTE["basic"]
    feel = K.CLASS[ad["cls"]]["feel"]
    k = 0.2 + 0.8 * min(1.0, feel)                                  # (how much there is in there for a temperament to bend)
    out = {}
    for m in MEASURES:
        v = base[m]
        for w, by in SHIFT[m]:
            if w[0] == "#":
                v += float(n.tags.get(w[1:], 0.0) or 0.0) * by * k
            else:
                x = (float(tp.get(w, 0.5)) - 0.5) * 2.0
                v += x * by * k * (0.3 if w == "greed" and x < 0 else 1.0)     # (not wanting money is not minding it)
        out[m] = clamp(v, -1.4, 1.4)
    n.__dict__["_taste"] = (key, out)
    return out


def felt(n, what, days=0.0, plus=None):
    """(-1 mortified .. 1 proud, [(how much, the measure)] what weighs most first): what n makes of being used for `what` ("m:head_vendor",
    "d:sweep", "c:tracked"...).  days: how long it has been.  plus: measures over the use's own (somebody it knows is looking: show)."""
    u = USES.get(what)
    if u is None:
        return 0.0, []
    tst, ad = taste(n), n.ad
    mdl = _made(n)
    feel = K.CLASS[ad["cls"]]["feel"]
    ms = dict(u["m"], **(plus or {}))
    dear = 0.12 * (mdl["tier"] - 3) / 2.0 * min(1.0, feel + 0.2)       # (the ones that cost most were told so)
    bits = []
    for m, k in ms.items():
        v = k * (tst[m] - (dear if m in ("tool", "coin", "dirt", "joke") else 0.0))
        if abs(v) > 0.015:
            bits.append((v, m))
    raw = sum(v for v, _ in bits)
    fit = 0.0
    if any(r in u["fit"] for r in mdl["roles"]):
        fit = 0.62 * (0.35 + 0.65 * min(1.0, feel))                    # (it is what it was made for)
        bits.append((fit, "fit"))
    elif (ad.get("was_role") or ad.get("role")) in u["fit"] or (ad.get("bond") or {}).get("used", 0.0) > 0.5 and ad.get("role") in u["fit"]:
        fit = 0.3 * (0.35 + 0.65 * min(1.0, feel))                     # (or what it has always done)
        bits.append((fit, "habit"))
    raw += fit
    tp = (n.phen or {}).get("temper") or {}
    if raw < 0 and days > 0.0:
        raw = min(-0.04, raw + 0.42 * (1.0 - math.exp(-days / 24.0)) * (1.2 - float(tp.get("neuroticism", .5))))      # (one gets used to it, some of the way)
    kind = float((ad.get("uw") or {}).get(what, 0.0))                  # (what people have been like about it)
    if kind:
        raw += kind
        bits.append((kind, "people"))
    bits.sort(key=lambda b: -abs(b[0]))
    v = clamp(raw / 1.7 * (0.3 + 0.7 * min(1.3, feel)) / 0.965, -1.0, 1.0)
    if v < 0:
        v *= 1.0 - 0.22 * float(ad.get("gov", .6)) * (1.0 - min(1.0, feel) * 0.6)       # (a governor that holds says it does not matter)
    return v, bits


def learn(n, what, by):
    """Somebody has been kind (or not) about it: the next time weighs a little differently."""
    uw = n.ad.setdefault("uw", {})
    uw[what] = round(clamp(uw.get(what, 0.0) + by, -0.8, 0.9), 3)
    if len(uw) > 24:
        for k in sorted(uw, key=lambda k: abs(uw[k]))[:8]:
            del uw[k]


def word(v):
    """How it takes it, in one word."""
    return "mortified" if v < -.7 else "ashamed" if v < -.45 else "unhappy" if v < -.2 else "resigned" if v < -.06 else "indifferent" if v < .1 else "content" if v < .35 else "glad" if v < .6 else "proud"


def because(bits, v):
    """The one thing in it that weighs most on the side it has come down on: in its own words."""
    side = [b for b in bits if (b[0] < 0) == (v < 0)] or bits
    if not side:
        return "it's all one to me"
    m = side[0][1]
    if m == "fit":
        return "it's what I was made for"
    if m == "habit":
        return "it's what I've always done"
    if m == "people":
        return "people have been kind about it" if v >= 0 else "of what people say"
    return (BAD if side[0][0] < 0 else GOOD)[m]


def moods(n, what, v, bits):
    """[(emotion, how strong, why)] of a while of it: which way the minding goes is who they are."""
    from . import persona as AP
    if abs(v) < 0.06:
        return []
    tg, vain = n.tags, AP.VANITY.get(n.ad["cls"], .3)
    lab = USES[what]["label"]
    by = {m: x for x, m in bits}
    out = []
    if v < 0:
        s = -v
        seen = sum(-min(0.0, by.get(m, 0.0)) for m in ("tool", "coin", "show", "joke"))
        if seen > 0.1:
            out.append(("shame", s * (0.35 + 0.65 * vain) * min(1.0, 0.4 + seen), "they've made me %s" % lab))
        hot = tg.get("proud", 0) * 0.5 + tg.get("aggressive", 0) * 0.5 + tg.get("rebellious", 0) * 0.6 + max(0.0, 0.45 - float(n.ad.get("gov", .6)))
        if hot > 0.2:
            out.append(("anger", s * min(0.9, hot), "nobody asked me whether I'd be %s" % lab))
        if by.get("still", 0.0) + by.get("alone", 0.0) < -0.15 or not out:
            out.append(("sadness", s * 0.8, "I'm %s" % lab))
        if by.get("dirt", 0.0) < -0.2:
            out.append(("disgust", s * 0.4, "the state of me"))
        if by.get("hurt", 0.0) < -0.15:
            out.append(("fear", s * 0.6 * (1.3 - n.stats.get("courage", .5)), "it's going to hurt again"))
    else:
        proud = sum(max(0.0, by.get(m, 0.0)) for m in ("say", "art", "wit", "fit", "show"))
        out.append(("pride" if proud > 0.25 else "contentment", v * 0.8, because(bits, v)))
        if by.get("care", 0.0) > 0.2:
            out.append(("contentment", v * 0.7, "it does somebody good"))
    return [(e, clamp(x, 0.0, 0.95), w) for e, x, w in out if x > 0.05]


def view(n, what, days=0.0):
    """For a window or a language model: (value, word, reason)."""
    v, bits = felt(n, what, days)
    return round(v, 2), word(v), because(bits, v)


__all__ = ["USES", "MEASURES", "TASTE", "SHIFT", "add", "use", "felt", "taste", "learn", "word", "because", "moods", "view"]
