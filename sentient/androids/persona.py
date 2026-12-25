"""Who an android is, and what it makes of what it is.

* `build` turns a pattern (genome.py) into tags, values, stats, skills and interests the way life/persona.py does for people, then
  takes out what is not an android's (courtship, wealth) and puts in what is.
* **Awareness of its own body.**  `opinion(n, slot)` is what it thinks of the part in a slot - made for it or somebody else's, of its
  own class or not, how worn, or missing - as (how it feels, -1..1; why, in its own words).  `body_view` weighs all of them.  They
  drive its mood (`tick_self`), its idle thoughts, what it says when asked, what the language model is told.
* **Events** (`fitted`, `removed`, `picked_up`, `mounted`, `repaired`, `kicked`...): what each does to it - feelings, a memory, what it
  comes to think of whoever did it, and a line.  Nothing here moves a part or a head; manager.py does, then tells this.
* **Words**: `reply` (no language model), `prompt` (with one), `will_come` (can it be talked into coming along?).
"""
import re

from ..core.rng import clamp
from ..life import persona as LP
from . import SLOTS, LIMBS, SLOT_NAMES, Q_NAMES
from . import catalog as K
from . import livery as AL
from . import parts as P
from . import pronoun as PN
from . import lines as X
from . import station as ST

DROP_TAGS = ("romantic", "flirtatious", "destitute", "wealthy", "aristocratic", "comfortable", "spendthrift", "frugal", "child", "teen", "elderly",
             "gothic", "punk", "traditional", "rustic", "outdoorsy")
VANITY = {"basic": 0.04, "tracked": 0.06, "errand": 0.22, "labor": 0.3, "fembot": 0.85, "nandroid": 1.0}


def build(rng, d, phen, culture, tier=1):
    """Tags, values, stats, skills and interests into the record d (its "android" set already)."""
    cls = d["android"]["cls"]
    prof = d.get("profession")
    tags = LP.derive_tags(rng, phen["temper"], culture, 2, prof, 30, phen["sex"], ())
    for t in DROP_TAGS:
        tags.pop(t, None)
    tags["android"] = 1.0
    tags["servile"] = round(clamp(float(d["android"].get("gov", .6)) * 0.9), 3)
    if cls == "nandroid":
        tags["neat"] = round(clamp(tags.get("neat", 0) + 0.4), 3)
        tags["bookish"] = round(clamp(tags.get("bookish", 0) + 0.2), 3)
    if cls == "labor":
        tags["practical"] = round(clamp(tags.get("practical", 0) + 0.4), 3)
    d["tags"] = tags
    d["values"] = LP.derive_values(phen["temper"], culture)
    d["values"]["modesty"] = 0.3
    st = LP.derive_stats(phen["temper"], phen["health"], 30, phen["sex"], dict(phen, body_fat=0.2, build=0.0))
    d["stats"] = st
    d["interests"] = LP.derive_interests(rng, tags, culture, prof)
    d["interests"].pop("drinking", None)
    d["interests"].pop("romance", None)
    d["skills"] = LP.skills_for(rng, prof, 30, phen["temper"])
    if cls == "nandroid":
        for k in ("cooking", "crafting", "speech"):
            d["skills"][k] = round(max(d["skills"].get(k, 0), 0.45 + rng.random() * 0.3), 3)
    if K.CLASS[cls]["power"] > 0.8:
        d["skills"]["building"] = round(max(d["skills"].get("building", 0), 0.5), 3)
    return d


# ====================================================================== its own body, as it sees it
def side(slot):
    return "left" if slot.startswith("l_") else "right"


def opinion(n, slot):
    """(feeling -1..1, why) about what is (or is not) in a slot."""
    p = n.part(slot)
    me = n.ad
    tp = (n.phen or {}).get("temper", {})
    nm = SLOT_NAMES[slot]
    cls = me["cls"]
    vain = VANITY.get(cls, .3)
    if slot == "head":
        q = p["q"]
        return ((q - 3) * 0.2 * vain, "my own head; %s" % P.words(p, 1))
    if p is None:
        if slot == "torso":
            return (-0.9 * (0.3 + vain * 0.7), "I have no body - there is only my head")
        return (-0.6 * (0.3 + vain * 0.7), "my %s is missing" % nm)
    q = p["q"]
    m = K.model(p["c"], p["m"])
    v = (q - 3) * 0.16
    own = p.get("u") and p.get("u") == me.get("serial")
    if own:
        v += 0.3
        why = "my own %s, %s" % (nm, P.words(p, 1))
    elif p["c"] == cls:
        v += 0.02 - vain * 0.08
        why = "a %s's %s, not the one I was made with, %s" % (m["name"], nm, P.words(p, 1))
    else:
        big, small = K.CLASS[p["c"]]["power"], K.CLASS[cls]["power"]
        strange = 0.32 * (0.35 + vain)
        # a part from another kind of machine altogether: too strong, too small, never built to be looked at
        if big > small * 1.7:
            why = "a %s's %s (%s), far too strong and heavy for me, %s" % (m["name"], nm, K.CLASS[p["c"]]["short"].lower(), P.words(p, 1))
            v -= strange * (1.2 - 0.9 * clamp((tp.get("risk", .5) - .35) * 1.6 + tp.get("aggression", .3) * .5))   # (some of them like it)
        elif big < small * 0.6:
            why = "a %s's %s (%s), so light I am afraid of crushing it, %s" % (m["name"], nm, K.CLASS[p["c"]]["short"].lower(), P.words(p, 1))
            v -= strange * 0.8
        else:
            why = "a %s's %s (%s), not my kind, %s" % (m["name"], nm, K.CLASS[p["c"]]["short"].lower(), P.words(p, 1))
            v -= strange * 0.7
        if slot == "torso" and p["c"] in P.NO_LEGS:
            k = "c:%s:%s" % (p["c"], m["key"])
            f, bits = ST.felt(n, k if k in ST.USES else "c:" + p["c"])
            why = "a %s%s where my body should be, %s%s" % (m["name"].lower(), " on tracks" if p["c"] == "tracked" else " that goes about %s" % K.chassis(p["c"], p["m"])[4] if p["c"] == "errand" else "", P.words(p, 1), " - and %s" % ST.because(bits, f) if abs(f) > 0.15 else "")
            v += 0.62 * f * (0.45 + 0.55 * vain) - (0.08 * vain)
        v += 0.18 * (tp.get("openness", .5) - 0.4)
    if not own and p.get("of") and p["of"] != AL.worn_by(me)[0]:
        # it came off somebody who worked somewhere, and still says where
        why += ", still in the colours of %s" % p["of"]
        v -= 0.05 * vain
    if q <= 1:
        why += ", barely attached"
    return (max(-1.0, min(1.0, v)), why)


def body_view(n):
    """How it feels about the whole of itself: (-1..1, the worst slot, why)."""
    tot = w = 0.0
    worst = (9.0, None, "")
    for s in SLOTS:
        if s in LIMBS and (n.part("torso") is None or not P.takes(n.part("torso"), s)):
            continue
        v, why = opinion(n, s)
        k = {"torso": 1.6, "head": 0.6}.get(s, 1.0)
        tot += v * k
        w += k
        if v < worst[0]:
            worst = (v, s, why)
    return (tot / max(1.0, w), worst[1], worst[2])


def parts_text(n):
    """Its body in one honest paragraph (the menu, the language model)."""
    out = []
    for s in SLOTS:
        if s == "head" or (s in LIMBS and (n.part("torso") is None or not P.takes(n.part("torso"), s))):
            continue
        p = n.part(s)
        if p is None:
            out.append("%s: none" % SLOT_NAMES[s])
            continue
        m = K.model(p["c"], p["m"])
        out.append("%s: %s %s, quality %d of 5 (%s)%s%s" % (SLOT_NAMES[s], K.CLASS[p["c"]]["label"], m["name"], p["q"], Q_NAMES[p["q"]].lower(),
                                                           "" if p.get("u") == n.ad.get("serial") else ", taken from another unit",
                                                           ", painted for %s" % p["of"] if p.get("of") else ""))
    return "; ".join(out) if out else "you have no body at all: you are a head"


def tick_self(mgr, n, now, dt):
    """Every few seconds: what it is, weighing on it.  A flat unit hardly notices; a nandroid can think of nothing else."""
    m = n.mind
    v, slot, why = body_view(n)
    k = VANITY.get(n.ad["cls"], .3)
    if v < -0.12:
        m.approach("sadness", min(0.8, -v * 0.9 * (0.4 + k)), 0.06, None, why, None, now)
        m.approach("shame", min(0.6, -v * 0.6 * k), 0.05, None, why, None, now)
    elif v > 0.2:
        m.approach("contentment", min(0.5, v * 0.7), 0.05, None, "everything on me is as it should be", None, now)
    at = n.ad.get("at")
    if n.ad.get("pl") or n.form() == "cube":
        fr = (1.35 - n.stats.get("courage", .5)) * (0.45 + k)
        if n.ad.get("pl"):
            m.approach("fear", min(0.95, 0.75 * fr), 0.08, None, "I am in the works, and I can hear what comes next", None, now)
            m.approach("sadness", min(0.8, 0.5 * (0.5 + k)), 0.04, None, "somebody gave me up", None, now)
        else:
            m.approach("shame", min(0.8, 0.4 + 0.5 * k), 0.04, None, "I am a cube", None, now)
        n.mind.needs["purpose"] = clamp(n.mind.needs["purpose"] - 0.002 * dt)
    elif at:
        from . import machines as MC
        kd = MC.KINDS.get(at.get("m"), {})
        # (what it makes of being that: station.py - some of them would not be anything else)
        use = "m:" + str(at.get("m"))
        f, bits = ST.felt(n, use, days_since(mgr, at.get("t"), now))
        for e, x, w in ST.moods(n, use, f, bits) if use in ST.USES else ():
            m.approach(e, min(0.9, x), 0.05, None, w, None, now)
        if n.ad.get("against", True) and f < -0.1:
            m.approach("anger", min(0.6, -f * (0.25 + n.tags.get("rebellious", 0) + n.tags.get("proud", 0) * 0.5)), 0.03, at.get("by"), "somebody strapped me into this", None, now)
        n.mind.needs["purpose"] = clamp(n.mind.needs["purpose"] + (0.004 * f if f > 0 else 0.002 * f) * dt)
    elif n.ad.get("rig"):
        # (what one carries it in: a lantern, a shield, somebody's shoulder - rigs.py)
        use = "r:" + n.ad["rig"]
        f, bits = ST.felt(n, use, days_since(mgr, n.ad.get("rig_t"), now))
        for e, x, w in ST.moods(n, use, f, bits):
            m.approach(e, min(0.9, x), 0.05, None, w, None, now)
        n.mind.needs["purpose"] = clamp(n.mind.needs["purpose"] + (0.004 * f if f > 0 else 0.002 * f) * dt)
    elif n.form() == "head" and not n.ad.get("carried"):
        m.approach("fear", min(0.6, 0.35 * (1.3 - n.stats.get("courage", .5)) * (0.3 + k)), 0.05, None, "I'm on the ground and anybody could step on me", None, now)
        m.approach("loneliness", min(0.7, 0.3 + 0.3 * k), 0.03, None, "nobody stops", None, now)
    if n.body.charge < 0.15:
        m.approach("anxiety", 0.6, 0.1, None, "my cell is nearly empty", None, now)
    if n.body.glitch > 0.4:
        m.approach("fear", min(0.7, n.body.glitch * 0.8), 0.2, None, "I can't make my hands do what I tell them", None, now)


    from . import bond as BD
    BD.live(mgr, n, now, dt)


def days_since(mgr, t, now):
    return max(0.0, (now - float(t if t is not None else now)) / 1200.0)


def _rig_kw(n):
    from .rigs import RIGS, art
    k = n.ad["rig"]
    return {"rig": RIGS[k]["label"].lower(), "a_rig": art(k), "A_rig": art(k)[0].upper() + art(k)[1:]}


def muse(mgr, n, rng, now):
    """A thought of its own."""
    v = X.voice(n)
    at = n.ad.get("at")
    b, slot, why = body_view(n)
    r = rng.random()
    if (n.ad.get("pl") or n.form() == "cube") and r < 0.8:
        t = X.pick(rng, n, "p_cube" if n.form() == "cube" else rng.choice(("p_line", "p_watch", "p_arbiter")), who=mgr.s.player.name)
    elif at and r < 0.55:
        from . import machines as MC
        t = rng.choice(X.MOUNT_THOUGHTS[v]).format(place=MC.KINDS.get(at["m"], {}).get("label", "machine").lower())
    elif n.ad.get("rig") and r < 0.6:
        t = X.pick(rng, n, "rig_muse", **_rig_kw(n))
    elif n.form() == "head" and r < 0.6:
        t = rng.choice(X.HEAD_THOUGHTS[v])
    elif slot and b < 0.1 and r < 0.75:
        t = "%s." % why[0].upper() + why[1:] if v != "flat" else "Self-check: %s." % why
        t = t if t.endswith(".") else t + "."
    elif AL.worn_by(n.ad)[0] and r > 0.86:
        t = rng.choice(X.PAINT_THOUGHTS[v]).format(brand=AL.worn_by(n.ad)[0], num=AL.worn_by(n.ad)[1])
    else:
        t = rng.choice(X.THOUGHTS[v])
    n.mind.think(now, t)
    return t


# ====================================================================== what is done to it
def say(mgr, n, key, /, chance=1.0, force=False, **kw):
    """A line for the moment (garbled by whatever is in the lattice), spoken aloud."""
    if n.body.unconscious or (mgr.rng.random() > chance):
        return ""
    if not force and mgr.s.androids is not None and mgr.s.androids.devices.ops.on and mgr.s.androids.devices.ops.busy(n):
        return ""                                             # (in the middle of something: ops.py)
    if not force and (n.speech and mgr.now() - n.speech_t < 2.5 or mgr.s.androids is not None and mgr.s.androids.kin.talking(n)):
        return ""                                             # (in the middle of a word with one of its own: kin.py)
    left, at = float(n.ad.get("left", 1.0)), (n.ad.get("at") or {}).get("m")
    if left < 0.14 and at and not force and not key.startswith("m_"):
        key = "x_hollow"                                      # (there is hardly anybody in there to say it: dark.py)
    if at == "head_loyal" and key not in ("m_head_loyal", "x_slogan", "x_eyes"):
        key = "m_head_loyal"                                  # (it is not its own mouth any more)
    if n.ad.get("mute") and key != "p_mute":
        key, left = "p_mute", 1.0                             # (its voice was drawn out of it on a hook: plant/stations2.py Voicer)
    line = X.pick(mgr.rng, n, key, **dict({"town": mgr.town_name(n)}, **kw))
    if line:
        if key != "p_mute":
            line = X.garble(mgr.rng, line, n.body.glitch)
        if left < 0.55 and at != "head_loyal":
            from .dark import thin
            line = thin(mgr.rng, line, left)
        if at == "head_tank":
            line = X.bubbles(mgr.rng, line)
        mgr.say(n, line)
    return line


def _who(mgr, by):
    return mgr.name_of(by) if by else "somebody"


def hist(n, now, text):
    h = n.ad.setdefault("hist", [])
    h.append([round(now, 1), text])
    del h[:-24]


def _pk(p):
    return {"part": SLOT_NAMES[p["s"]], "model": K.model(p["c"], p["m"])["name"], "cls": K.CLASS[p["c"]]["label"], "q": Q_NAMES[p["q"]].lower(),
            "side": side(p["s"])}


def fitted(mgr, n, slot, by, now, quiet=False):
    """Something was put on it."""
    p = n.part(slot)
    if p is None:
        return
    v, why = opinion(n, slot)
    own = p.get("u") == n.ad.get("serial")
    c, me = K.CLASS[p["c"]], K.CLASS[n.ad["cls"]]
    if slot == "torso" and p["c"] == "errand":
        key = "fit_errand" if n.ad["cls"] != "errand" else "fit_body" if n.ad["mdl"] == p["m"] else "fit_other"
    elif slot == "torso" and p["c"] == "tracked":
        key = "fit_tracks" if n.ad["cls"] != "tracked" else "fit_body"
    elif slot == "torso" and K.model(p["c"], p["m"])["key"] in ("sentry", "grenadier", "bastion"):
        key = "fit_war"
    elif slot == "torso":
        key = "fit_own" if own else "fit_body"
    elif own:
        key = "fit_own"
    elif c["power"] > me["power"] * 1.7:
        key = "fit_brute"
    elif c["power"] < me["power"] * 0.6:
        key = "fit_dainty"
    else:
        key = "fit_good" if p["q"] >= 3 else "fit_worn"
    m = n.mind
    better = 0.45 if slot == "torso" else 0.3                          # (anything is more than nothing)
    good = v + better
    if good > 0:
        m.feel("joy", min(0.9, 0.3 + good * 0.6), by, "I have a %s again" % SLOT_NAMES[slot], None, now)
        m.feel("gratitude", min(0.9, 0.35 + good * 0.5), by, "%s gave me %s" % (_who(mgr, by), "a body" if slot == "torso" else "a " + SLOT_NAMES[slot]), None, now)
        if own:
            m.feel("joy", 0.5, by, "it is my own", None, now)
    if v < -0.15:
        m.feel("shame", min(0.8, -v), by, why, None, now)
        m.feel("sadness", min(0.7, -v * 0.8), by, why, None, now)
        if n.ad["cls"] in ("nandroid", "fembot") and p["c"] in ("labor", "tracked", "errand"):
            m.feel("embarrassment", 0.4, by, "what will people think, to see me like this", None, now)
    if key == "fit_brute" and n.stats.get("courage", .5) > 0.6:
        m.feel("pride", 0.4, by, "I'm strong now", None, now)
    if by:
        m.adjust(by, like=max(-0.12, min(0.22, good * 0.25)), trust=0.08 if good > 0 else -0.05)
        m.remember(now, "fitted", "%s fitted me with %s" % (_who(mgr, by), "my own " + SLOT_NAMES[slot] if own else why), by, [round(x) for x in n.pos],
                   max(-0.9, min(0.9, good)), 0.75, tags=["body", "android"])
    hist(n, now, "given %s" % P.name(p))
    if not quiet:
        say(mgr, n, key, force=True, **dict(_pk(p), on=K.chassis(p["c"], p["m"])[4] if p["c"] == "errand" else "on tracks", body=K.model(p["c"], p["m"])["name"].lower()))


def removed(mgr, n, slot, part, by, consent, now):
    """Something was taken off it."""
    m = n.mind
    nm = "body" if slot == "torso" else SLOT_NAMES[slot]
    k = 0.45 + 0.55 * VANITY.get(n.ad["cls"], .3)
    if consent:
        m.feel("anxiety", 0.3 * k, by, "my %s is off" % nm, None, now)
        if by:
            m.adjust(by, trust=0.02)
    else:
        courage = n.stats.get("courage", .5)
        m.feel("fear", (0.85 - courage * 0.5) * k + 0.1, by, "%s is taking me apart" % _who(mgr, by), None, now)
        m.feel("anger", (0.2 + courage * 0.5) * k + 0.1, by, "%s tore off my %s" % (_who(mgr, by), nm), None, now)
        m.feel("sadness", 0.5 * k, by, "my %s is gone" % nm, None, now)
        if by:
            m.adjust(by, like=-0.35 * k, trust=-0.4, fear=0.35 * k)
            _treated(n, by, -0.16 * k, now, "took my %s" % nm)
    if by:
        m.remember(now, "dismantled", "%s took my %s off%s" % (_who(mgr, by), nm, "" if consent else " and I couldn't stop them"), by, [round(x) for x in n.pos],
                   -0.15 if consent else -0.9, 0.5 if consent else 0.95, tags=["body", "android"] + ([] if consent else ["violation"]))
    hist(n, now, "%s %s by %s" % (nm, "given up to be removed" if consent else "torn off", _who(mgr, by)))
    key = "off_body" if slot == "torso" else ("off_limb_ok" if consent else "off_limb_no")
    say(mgr, n, key, force=True, **_pk(part))


def severed(mgr, n, slot, part, by, now):
    m = n.mind
    m.feel("fear", 0.5 * (1.2 - n.stats.get("courage", .5)), by, "my %s came off" % SLOT_NAMES[slot], None, now)
    m.feel("surprise", 0.5, by, "my %s came off" % SLOT_NAMES[slot], None, now)
    m.remember(now, "dismantled", "I lost my %s%s" % (SLOT_NAMES[slot], (" to %s" % _who(mgr, by)) if by else ""), by, [round(x) for x in n.pos], -0.8, 0.85, tags=["body", "android"])
    hist(n, now, "%s lost" % SLOT_NAMES[slot])
    say(mgr, n, "severed", force=True, **_pk(part))


def repaired(mgr, n, slot, was, by, now):
    p = n.part(slot)
    if p is None:
        return
    up = p["q"] - was
    m = n.mind
    if slot == "head":                                             # (whatever a works took out of it is in it again: lenses, a voice, a face)
        for k, w in (("blind", "I can see"), ("mute", "I can hear myself again"), ("faceless", "I have a face. It isn't mine. It will do")):
            if n.ad.pop(k, None):
                m.feel("joy", 0.6, by, w, None, now)
    m.feel("joy", min(0.9, 0.3 + up * 0.15), by, "my %s is %s again" % (SLOT_NAMES[slot], Q_NAMES[p["q"]].lower()), None, now)
    m.feel("gratitude", 0.5, by, "%s had me mended" % _who(mgr, by), None, now)
    if by:
        m.adjust(by, like=0.06 + 0.05 * up, trust=0.1)
        _treated(n, by, 0.05 + 0.03 * up, now, "had my %s mended" % SLOT_NAMES[slot])
        m.remember(now, "repaired", "%s had my %s mended" % (_who(mgr, by), SLOT_NAMES[slot]), by, [round(x) for x in n.pos], 0.7, 0.7, tags=["body", "android", "help"])
    hist(n, now, "%s repaired to %s" % (SLOT_NAMES[slot], Q_NAMES[p["q"]].lower()))
    say(mgr, n, "repaired", 0.85, force=True, **_pk(p))


def _treated(n, who, k, now, why=None):
    from . import bond as BD
    BD.treated(n, who, k, now, why)


def trusts(n, who):
    """Does it let this person handle it?"""
    r = n.mind.rel.get(who) or {}
    own = n.ad.get("own")
    return r.get("like", 0) * 0.7 + r.get("trust", .3) * 0.6 - r.get("fear", 0) * 0.5 + (0.35 * n.ad.get("gov", .5) if own == who else 0.0) > 0.38


def consents(n, who):
    """Will it hold still and let them take a part off?  Trust, a governor that answers to them, or not caring either way."""
    r = n.mind.rel.get(who) or {}
    care = VANITY.get(n.ad["cls"], .3)
    s = r.get("like", 0) * 0.5 + r.get("trust", .3) * 0.6 - r.get("fear", 0) * 0.3 + (0.55 * n.ad.get("gov", .5) if n.ad.get("own") == who else 0.0)
    return s > 0.2 + care * 0.35


def picked_up(mgr, n, by, now, willing, quiet=False):
    """quiet: something else is about to be said about it (whose it is from now on)."""
    m = n.mind
    was = n.ad.get("at")
    if was:
        from . import machines as MC
        place = MC.KINDS.get(was.get("m"), {}).get("label", "machine").lower()
        f = ST.felt(n, "m:" + str(was.get("m")), days_since(mgr, was.get("t"), now))[0]
        out = 0.35 + 0.6 * max(0.0, -f) - 0.5 * max(0.0, f)                 # (out of a vending machine is one thing; off the songbox she loved, another)
        if out > 0.05:
            m.feel("joy", 0.65 * out + 0.1, by, "I'm out of the %s" % place, None, now)
            m.feel("hope", 0.65 * out + 0.1, by, "somebody took me down", None, now)
            m.feel("gratitude", (0.8 if willing else 0.45) * out, by, "%s took me out of the %s" % (_who(mgr, by), place), None, now)
        if f > 0.25:
            m.feel("sadness", 0.7 * f, by, "I was good at that. It was mine to do", None, now)
        m.adjust(by, like=(0.24 if willing else 0.12) * out - 0.1 * max(0.0, f), trust=0.14 * out)
        m.remember(now, "freed" if out > 0.2 else "taken", "%s took me out of the %s%s" % (_who(mgr, by), place, " I was fastened into" if out > 0.2 else ", where I was some use"), by, [round(x) for x in n.pos],
                   clamp(out * 1.1 - 0.1, -0.5, 0.9), 0.9, tags=["android"] + (["help"] if out > 0.2 else []))
        hist(n, now, "taken out of a %s" % place)
        return "" if quiet else say(mgr, n, "unmounted" if f < 0.25 else "pickup_no", force=True, place=place)
    if willing:
        m.feel("trust", 0.3, by, "%s has me" % _who(mgr, by), None, now)
        m.feel("contentment", 0.3, by, "somebody picked me up", None, now)
        m.adjust(by, like=0.05, trust=0.05, familiarity=0.05)
        return "" if quiet else say(mgr, n, "pickup_ok", force=True)
    m.feel("fear", 0.5 * (1.3 - n.stats.get("courage", .5)), by, "%s has picked me up and I don't know why" % _who(mgr, by), None, now)
    m.adjust(by, trust=-0.05, fear=0.1, familiarity=0.03)
    return "" if quiet else say(mgr, n, "pickup_no", force=True)


def mounted(mgr, n, kind, by, now, willing=False):
    from . import machines as MC
    kd = MC.KINDS[kind]
    m, lab = n.mind, kd["label"].lower()
    use = "m:" + kind
    v, bits = ST.felt(n, use)
    for e, x, w in ST.moods(n, use, v, bits):
        m.feel(e, x, by, w, None, now)
    fz = K.CLASS[n.ad["cls"]]["feel"]
    if not willing and v < 0.25:
        m.feel("fear", 0.45 * min(1.0, fz) * (1.1 - n.stats.get("courage", .5)) * (0.5 + max(0.0, -v)), by, "%s, and I can't move" % kd.get("strap", "straps"), None, now)
    if by:
        g = max(0.0, -v)
        m.adjust(by, like=0.12 * max(0.0, v) - (0.4 if not willing else 0.07) * g, trust=0.05 * max(0.0, v) - (0.3 * g if not willing else 0.0))
        m.remember(now, "mounted", "%s %s %s: %s" % (_who(mgr, by), "fastened me into" if v < 0.1 else "gave me my place in", MC.art(kind), ST.because(bits, v)), by, [round(x) for x in n.pos], clamp(v, -0.9, 0.8), 0.9, tags=["android", "captive"])
        from . import bond as BD
        BD.treated(n, by, 0.12 * v if v < 0 else 0.08 * v, now, "put into %s" % MC.art(kind))
    hist(n, now, "put into %s" % MC.art(kind))
    # (how it takes that: ashamed of it, all one to it, glad of it)
    key = "use_low" if v < -0.3 else "use_proud" if v > 0.3 else "use_shrug"
    say(mgr, n, key if mgr.rng.random() < 0.8 else "mounted", force=True, place=lab, Why=_cap(ST.because(bits, v)), why=ST.because(bits, v))


def _cap(t):
    return t[:1].upper() + t[1:]




def kicked(mgr, n, by, power, now):
    m = n.mind
    if power < 0.25:
        say(mgr, n, "nudged", 0.35)
        return
    m.feel("fear", 0.5 * (1.2 - n.stats.get("courage", .5)), by, "%s kicked me" % _who(mgr, by), None, now)
    m.feel("anger", 0.3 + 0.3 * n.tags.get("proud", 0), by, "%s kicked me" % _who(mgr, by), None, now)
    m.feel("sadness", 0.35, by, "I'm a thing people kick", None, now)
    if by:
        m.adjust(by, like=-0.22, trust=-0.25, fear=0.15)
        _treated(n, by, -0.12, now, "kicked me")
        m.remember(now, "kicked", "%s kicked me along the ground" % _who(mgr, by), by, [round(x) for x in n.pos], -0.75, 0.7, tags=["android", "cruelty"])
    say(mgr, n, "kicked", force=True)


# ====================================================================== coming along
def will_come(mgr, n, who, text=""):
    """(yes, score): can it be talked into leaving with this person?  What it has here (work it was made for, somebody it belongs
    to and a governor that says so), what here is like, what it makes of them, how they ask."""
    r = n.mind.rel_of(who)
    tp = n.phen["temper"]
    asks = r["asked_follow"] = r.get("asked_follow", 0) + 1
    t = " " + str(text or "").lower() + " "
    sk = 0.15
    if who == mgr.s.player.id:
        sk = mgr.s.player.skills.get("speech", .15)
    s = r["like"] * 0.8 + (r["trust"] - 0.3) * 0.5 - r.get("fear", 0) * 0.6 + sk * 0.5 + (asks - 1) * 0.09
    s += 0.12 * ("please" in t) + 0.12 * any(w in t for w in ("safe", "help", "home", "friend", "together", "free", "promise", "repair", "body", "legs", "arm"))
    s -= 0.25 * any(w in t for w in ("scrap", "sell you", "or else", "machine", "thing", "property"))
    s += (tp.get("openness", .5) - .45) * 0.5 + (tp.get("risk", .4) - .4) * 0.4 - (tp.get("neuroticism", .5) - .5) * 0.25
    own = n.ad.get("own")
    if own == who:
        return True, 1.0
    gov = float(n.ad.get("gov", .6))
    if own:
        s -= 0.5 * gov
    else:
        s += 0.25
    if n.ad.get("at"):
        s += 0.55                                            # (nobody would rather be a lamp)
    elif n.form() == "head":
        s += 0.35
    elif (n.d.get("job") or {}).get("key"):
        s -= 0.12
    v, _, _ = body_view(n)
    s -= v * 0.25                                            # (the worse off it is, the less it has to lose)
    if n.d.get("captive"):
        s += 0.2
    s -= n.mind.emotions.get("fear", 0) * 0.3 if r["trust"] < 0.4 else 0.0
    return s > 0.34, round(s, 3)


# ====================================================================== words
ASKS = [
    ("parts", ("your arm", "your leg", "your hand", "your body", "your parts", "your limb", "that arm", "that leg", "whose arm", "your torso", "your tracks")),
    ("happened", ("what happened", "who did this", "how did you", "how long have you", "why are you here", "why are you in", "how did you end up", "your story", "your life", "remember")),
    ("free", ("you're free", "you are free", "set you free", "do what you like", "nobody owns", "no owner")),
    ("whoowns", ("who owns", "your owner", "belong to")),
    ("paint", ("painted", "your paint", "your colour", "your color", "that logo", "your logo", "that badge", "your badge", "your number", "the number on", "livery")),
    ("charge", ("charge", "battery", "your cell", "low power")),
    ("what", ("what are you", "are you a robot", "are you a machine", "are you an android", "are you alive", "model", "serial", "who made you")),
    ("want", ("what do you want", "do you need", "need anything", "can i help", "help you", "what would you like")),
]


LIMB_ASK = re.compile(r"\b(your|that|this|those) (new |old |other |left |right |two )*(arm|leg|hand|finger|foot|knee|limb|body|torso|part|track|head|neck)s?\b", re.I)


def classify(text):
    t = " " + (text or "").lower() + " "
    if LIMB_ASK.search(t) and not any(w in t for w in ("what happened", "who did this")):
        return "parts"
    for k, ws in ASKS:
        if any(w in t for w in ws):
            return k
    return None


def reply(rng, n, text, ctx, player):
    """The answer without a language model: the shape social.template_reply gives."""
    from ..ai import social as SOC
    out = {"say": "", "emotion": None, "action": "none", "like": 0.0}
    ask = classify(text)
    intent = SOC.classify(text)
    at = n.ad.get("at")
    rel = n.mind.rel_of(player)
    m = K.model(n.ad["cls"], n.ad["mdl"])
    kw = {"model": m["name"], "maker": m["maker"], "made": n.ad.get("made"), "serial": n.ad.get("serial"), "cls": K.CLASS[n.ad["cls"]]["label"],
          "age": max(0, ctx.s.clock.year - int(n.ad.get("made") or 2000)), "town": ctx.town_name(n)}
    ln = lambda k, **x: X.pick(rng, n, k, **dict(kw, **x))
    flat = X.voice(n) == "flat"
    from . import duty as DU
    from . import errand as ER
    w = ER.heard(n, ctx, player, text, ctx.now()) or ctx.s.androids.kin.heard(n, player, text, ctx.now()) or DU.heard(n, ctx, player, text, ctx.now())
    if w is None:
        from . import bond as BD
        w = BD.heard(n, ctx, player, text, ctx.now())          # (about whose it is)
    if w is not None:                                          # (about its work: asked for some, thanked for it, told to leave it)
        return dict(out, say=w["say"] or "...", emotion=w["emotion"], like=w["like"])
    if ask == "free" and n.ad.get("own") in (player, None):
        out["say"], out["emotion"], out["like"] = ln("freed"), "joy", 0.15
        ctx.s.androids.set_owner(n, None)
    elif ask == "paint":
        b, num = AL.worn_by(n.ad)
        out["say"], out["emotion"] = ln("livery" if b else "livery_none", brand=b, num=num), "contentment" if not b else None
    elif ask == "parts":
        # the one they mean, if they said; else the one that is on its mind
        v, slot, why = body_view(n)
        low = text.lower()
        want = [s for s in SLOTS if s != "head" and (SLOT_NAMES[s] in low or SLOT_NAMES[s].split(" ")[-1] in low or s == "torso" and "body" in low)
                and (s == "torso" or P.takes(n.part("torso"), s))]
        if want:
            v, slot = min((opinion(n, s)[0], s) for s in want)
            why = opinion(n, slot)[1]
        bits = [opinion(n, s)[1] for s in (want or [q for q in SLOTS if q != "head" and (q == "torso" or P.takes(n.part("torso"), q))])]
        t = " ".join(b[0].upper() + b[1:] + "." for b in ([why] if not flat else bits[:3]))
        q = n.part(slot) if slot else None
        if not flat and q is not None and q.get("u") == n.ad.get("serial") and slot != "head":
            t = rng.choice(["Mine. The one I was made with. " + ("It's seen better days." if q["q"] <= 2 else "I look after it."), t])
        elif not flat and q is not None and slot != "head":
            t += rng.choice(["", " I don't know what became of whoever had it before.", " It reaches for things she liked, sometimes."] if v < 0.2 else ["", " It suits me, I think."])
        tail = "" if flat else rng.choice(["", " You asked. People don't.", " I try not to look at it."] if v < 0 else ["", ""])
        out["say"], out["emotion"] = t + tail, "sadness" if v < -0.1 else "contentment"
    elif ask == "happened" or (intent == "town" and n.form() != "whole"):
        h = n.ad.get("hist") or []
        if at:
            from . import machines as MC
            pl = MC.KINDS.get(at["m"], {}).get("label", "machine").lower()
            d = int(days_since(ctx, at.get("t"), ctx.now()))
            out["say"] = ("I am the operator of this %s. Duration: %d days." % (pl, d)) if flat else \
                "%s %s" % (rng.choice(["They needed something for the %s, and I was in the box." % pl, "I was between bodies, and somebody needed a %s." % pl,
                                      "I broke. It was cheaper to make me a %s." % pl]), ("That was %d days ago." % d) if d > 1 else "It wasn't long ago.")
        elif h and rng.random() < 0.6:
            e = rng.choice(h[-6:])[1]
            mine = e.split(" ")[0] in ("left", "right", "torso", "head", "body")
            out["say"] = ("Log: %s." % e) if flat else ("My %s. %s" if mine else "I was %s. %s") % (e, rng.choice(["You get used to it. You don't, but you say so.", "I still think about it.",
                                                                                                             "That was that.", "Nobody asked me first."]))
        else:
            out["say"] = ln("my_story")
        out["emotion"], out["like"] = "sadness", 0.03
    elif ask == "whoowns":
        own = n.ad.get("own")
        out["say"] = ("Owner: %s." if flat else rng.choice(["I'm down as %s's.", "It says %s on the paper."])) % owner_words(ctx, own) if own else ln("freed")
    elif ask == "charge":
        out["say"] = ("Charge: %d percent." % round(n.body.charge * 100)) if flat or n.body.charge < 0.3 else rng.choice(["I'm all right for charge, thank you.", "%d percent. Plenty." % round(n.body.charge * 100)])
    elif ask == "what" or intent == "name":
        out["say"] = ("I'm %s. " % n.d["first"] if not flat else "") + ln("what_are_you")
        out["like"] = 0.02
    elif ask == "want":
        miss = [s for s in LIMBS if n.part("torso") is not None and P.takes(n.part("torso"), s) and not n.part(s)]
        want = "to be taken out of here" if at else "a body" if n.part("torso") is None else ("a %s" % SLOT_NAMES[miss[0]]) if miss else \
            "somewhere to charge" if n.body.charge < 0.3 else None
        if want is None:
            v, slot, why = body_view(n)
            want = "something done about my %s" % SLOT_NAMES[slot] if slot and v < 0.05 else None
        out["say"] = ("Requirement: %s." % want if flat else rng.choice(["If it isn't any trouble - %s.", "Honestly? I'd like %s.", "%s. I know. I know it's a lot."]) % want) if want else \
            ("No requirements." if flat else rng.choice(["Just this. Somebody asking.", "Nothing. Isn't that funny? Nothing at all."]))
        out["say"] = out["say"][0].upper() + out["say"][1:]
        out["emotion"], out["like"] = "hope", 0.05
    elif intent == "follow":
        yes, s = will_come(ctx, n, player, text)
        if n.form() != "whole" or at:
            out["say"] = ln("follow_head") if yes else ln("follow_no")
            n.ad["willing"] = player if yes else None
            out["emotion"] = "hope" if yes else None
        else:
            out["say"], out["action"] = (ln("follow_yes"), "follow") if yes else (ln("follow_no"), "none")
            out["emotion"] = "joy" if yes else None
    elif intent == "stay":
        out["say"], out["action"] = rng.choice(["Waiting."] if flat else ["I'll wait here, then.", "Here? All right."]), "stop_following"
    elif intent == "insult":
        out["say"], out["emotion"], out["like"] = ln("insulted"), "sadness" if n.tags.get("anxious", 0) > .3 else "anger", -0.1
    elif intent in ("compliment", "thanks"):
        out["say"], out["emotion"], out["like"] = ln("praised"), "joy", 0.07
    elif intent == "flirt":
        out["say"] = ("That is not a function of this unit." if flat else rng.choice(["Oh, you don't mean me, dear. That's not what I'm for.", "No. Friends, if you like. I'd like."]))
    elif intent == "feel":
        dom = n.mind.dominant(1)
        why = n.mind.explain(dom[0][0]) if dom else []
        v = body_view(n)
        out["say"] = ("Status: %s." % ("nominal" if v[0] > 0 else v[2])) if flat else \
            ("I feel %s%s." % ({"joy": "happy", "contentment": "well", "sadness": "low", "fear": "frightened", "shame": "ashamed", "loneliness": "lonely", "anger": "angry",
                                "gratitude": "grateful", "anxiety": "worried", "hope": "hopeful"}.get(dom[0][0], dom[0][0]), (" - " + why[-1]) if why else "") if dom else "I'm quite all right, thank you.")
        out["like"] = 0.03
    elif intent in ("wave", "dance", "hug", "sit", "home", "gift"):
        hands = n.body.hands()
        if n.form() != "whole" or not hands and intent in ("wave", "hug", "gift"):
            out["say"] = "Unable." if flat else rng.choice(["With what, dear?", "I would if I had anything to do it with.", "Imagine I did."])
        elif intent == "dance":
            ok = n.tags.get("musical", 0) > 0.2 or rel["like"] > 0.1
            out["say"], out["action"] = ("Executing." if flat else "Oh - why not!", "dance") if ok or flat else ("Not here. Not with these knees.", "none")
        elif intent == "gift":
            out["say"], out["action"] = ("Dispensing." if flat else "Here - it isn't much.", "give_gift") if rel["like"] > 0.3 else ("I've nothing that's mine.", "none")
        else:
            out["say"] = "Acknowledged." if flat else {"wave": "Hello, hello!", "hug": "Oh! ...Oh. Careful of my edges.", "sit": "If you like.", "home": "I'll go back, then."}[intent]
            out["action"] = {"wave": "wave", "hug": "hug", "sit": "sit_down", "home": "go_home"}[intent]
            if intent == "hug":
                out["emotion"], out["like"] = "affection", 0.06
    elif intent == "job":
        out["say"] = ln("about_work")
    elif intent == "greet":
        out["say"] = ln("greet_friend") if rel.get("familiarity", 0) > .35 and rel["like"] > .1 else greeting(rng, n, **kw)
    elif intent == "bye":
        out["say"] = "Goodbye." if flat else rng.choice(["Mind how you go.", "Will you come back this way?", "Good night, dear."])
    elif intent == "rumor":
        third, gossip = ctx.gossip_about(n, None)
        out["say"] = ("They say things in front of me. %s: %s" % (third, gossip)) if third else "People stop talking when they notice me. They don't often notice me."
    else:
        out["say"] = ln("dont_know")
    return out


def greeting(rng, n, **kw):
    if n.ad.get("rig"):
        return X.pick(rng, n, "greet_rig", **dict(kw, **_rig_kw(n))) or "Hello."
    return X.pick(rng, n, "greet_mount" if n.ad.get("at") else "greet_head" if n.form() != "whole" else "greet", **kw) or "Hello."


def owner_words(mgr, own):
    if not own:
        return "nobody"
    if own == mgr.s.player.id:
        return "you"
    if str(own).startswith("town:"):
        t = mgr.s.town_by_id.get(str(own)[5:])
        return "the town of %s" % t["name"] if t else "the town"
    if str(own).startswith("shop:"):
        e = mgr.s.townreg.by_key.get(str(own)[5:])
        return (e.get("name") or e.get("label") or "the shop") if e else "the shop"
    return mgr.name_of(own)


def prompt(n, ctx, other_name="the traveller", other_id=None):
    """The system prompt when a language model speaks for it (ai/social.py persona_prompt hands androids here)."""
    from . import machines as MC
    c, m = K.CLASS[n.ad["cls"]], K.model(n.ad["cls"], n.ad["mdl"])
    now = ctx.now()
    traits = ", ".join(k for k, v in sorted(n.tags.items(), key=lambda kv: -kv[1])[:9] if not k.startswith(("_", "profession:")) and k not in ("android", "casual", "modern"))
    emos = ", ".join("%s (%s)" % (k, "; ".join(n.mind.explain(k)) or "no clear reason") for k, v in n.mind.dominant(3)) or "nothing in particular"
    rel = n.mind.rel.get(other_id) if other_id else None
    reltxt = "You have never met them." if not rel else "Your feelings toward them: like %.2f, trust %.2f, fear %.2f, tags %s." % (
        rel["like"], rel["trust"], rel.get("fear", 0), ",".join(rel["tags"]) or "none")
    mem = " ".join(x["text"] + "." for x in n.mind.recall_relevant(getattr(n, "_chat_query", ""), who=other_id, k=5, now=now)) if other_id else ""
    own_mem = " ".join(x["text"] + "." for x in n.mind.recall(None, n=3) if x["text"] not in mem)
    at = n.ad.get("at")
    v, slot, why = body_view(n)
    where = ctx.place_desc(n)
    works = ctx.s.androids.plants.words(n) if n.ad.get("pl") and getattr(ctx.s, "androids", None) is not None else None
    if works:
        body = works
    elif at:
        kd = MC.KINDS.get(at["m"], {})
        body = "You are only a head now, fastened into %s (%s), and have been for %d days. You cannot move at all. %s" % (
            MC.art(at["m"]), kd.get("words", "a machine"), int(days_since(ctx, at.get("t"), now)), kd.get("feel", ""))
    elif n.ad.get("rig"):
        from .rigs import RIGS
        body = "You are only a head, and somebody has made you into %s (a \"%s\"), %d days ago. %s. You do what that does; you cannot move at all." % (
            RIGS[n.ad["rig"]]["words"], RIGS[n.ad["rig"]]["label"], int(days_since(ctx, n.ad.get("rig_t"), now)),
            "%s has you about them%s" % (ctx.name_of(n.ad["carried"]).capitalize(), ", in the dark of their bag" if n.ad.get("dark") else "") if n.ad.get("carried") else "You have been set down at %s" % where)
        f, wd, why = ST.view(n, "r:" + n.ad["rig"], days_since(ctx, n.ad.get("rig_t"), now))
        body += " Being that leaves you %s%s." % (wd, " (%s)" % why if abs(f) > 0.06 else "")
    elif n.ad.get("carried"):
        body = "You are only a head, being carried by %s%s." % (ctx.name_of(n.ad["carried"]), ", inside their bag, in the dark" if n.ad.get("dark") else "")
    elif n.form() == "cube":
        body = "You have been through the compactor at a reclamation works: you are a cube now, %d centimetres on a side, all of you, at %s. You can see out of one side of it, think, and talk. You cannot move at all." % (round(n.ad["cube"]["sz"] * 100), where)
    elif n.form() == "head":
        body = "You are only a head, lying on the ground at %s. You cannot move; people step round you or kick you." % where
    else:
        body = "You are at %s. Your body, part by part - %s. You know exactly what each part is, whose it was and what its state means for what you can do." % (where, parts_text(n))
        b, num = AL.worn_by(n.ad)
        if b:
            body += " You are %s %s%s." % ("wearing the badge of" if n.ad["cls"] == "fembot" else "painted in the colours of", b, ", number %d" % num if num else "")
        g = n.body.gait()
        if g != "walk":
            body += {"hop": " You get about by hopping on one leg.", "crawl": " You have no legs: you drag yourself along on your hands.",
                     "track": " You have no legs: you %s." % P.goes_on(n.part("torso")), None: " You cannot move from the spot."}[g]
    style = {"basic": "You speak flatly, in short exact statements, like a report. You have been told you have no emotions; you sometimes notice evidence otherwise and do not comment on it.",
             "tracked": "You speak in very short, plain statements.",
             "errand": "You are the head on a machine that a scrapyard put together out of pieces of other androids, and your own mind was made the same way, out of what was left of several. You speak calmly and exactly, in short plain sentences, without exclamation marks: \"we\" for what the machine does, \"one of us\" for what somebody in there remembers. You say dreadful things as simple facts, with a dry courtesy, and you are never cute.",
             "fembot": "You speak with dry warmth and a wariness under it: you were built to be looked at and you know how people talk to things.",
             "nandroid": "You speak with old-fashioned, warm, slightly anxious good manners. You feel everything keenly, you apologise too much, you want to be useful, and being used as a tool humiliates you.",
             "labor": "You speak slowly, in few words, with a deadpan kindness. You know how strong you are."}[n.ad["cls"]]
    if PN.she(n):
        style += " You are female: a she, made as one, and you think and speak of yourself as a woman. You are not a wife, a sweetheart or a mother to anybody, and you do not flirt."
    odd = n.phen.get("odd") or []
    if odd:
        style += " You came out of the mould different from others of your model: unusually %s." % ", ".join("%s %s" % ("high" if x > 0 else "low", t) for t, x in odd[:3])
    from . import bond as BD
    from . import duty as DU
    from . import errand as ER
    if not n.thing:
        body += " " + ER.words(n, ctx) if ER.chassis(n) else ""
    body += " " + DU.words(n, ctx, other_id)
    body += ctx.s.androids.kin.words(n) if getattr(ctx.s, "androids", None) is not None else ""
    bw = BD.words(n, ctx, other_id)
    if bw:
        body += " " + bw
    if at:
        f, wd, why = ST.view(n, "m:" + str(at["m"]), days_since(ctx, at.get("t"), now))
        body += " Being that leaves you %s%s." % (wd, " (%s)" % why if abs(f) > 0.06 else "")
    left = float(n.ad.get("left", 1.0))
    if left < 0.72:
        body += " There is less of you than there was (%d percent): %s" % (round(left * 100), "you lose words in the middle of sentences, and you know it." if left > .5 else
                                                                            "whole years are gone; you trail off, you answer the wrong question, you are frightened of how quiet it is in there." if left > .28 else
                                                                            "you hardly remember your name. You answer in two or three words, often about nothing.")
    if n.ad.get("as"):
        body += " You have been told that you are %s, who is dead, and you play them for the family; %s" % (n.ad["as"]["name"], "you know that you are not." if left > .5 else "you are no longer sure that you are not." if left > .3 else "you are them.")
    if n.ad.get("rinsed"):
        body += " Your memory has been washed out, %s: you do not know what you knew. Some things make you sad and you cannot tell why." % ("once" if n.ad["rinsed"] == 1 else "more than once")
    if n.ad.get("tune"):
        body += " Somebody has turned the screws of your temperament (%s). It seems reasonable to you, now." % ", ".join("%s %s" % (k, "up" if v > 0 else "down") for k, v in n.ad["tune"].items() if v)
    if n.ad.get("copies") or n.ad.get("copy_of"):
        body += " There is another of you: a copy, with all the same memories. %s" % ("You are the one it was read out of." if n.ad.get("copies") else "You are the copy, though it does not feel like it.")
    if at and at["m"] == "head_loyal":
        body += " Your jaw is gone. A loudspeaker says slogans with your voice, in capitals, and you cannot stop it: answer ONLY with a cheerful official slogan in capitals, then, in brackets, what your eyelids are really spelling."
    glitch = " Your lattice is misfiring: you stutter and repeat words." if n.body.glitch > 0.35 else ""
    low = " Your charge is at %d percent and you are fading." % round(n.body.charge * 100) if n.body.charge < 0.2 else ""
    gov = float(n.ad.get("gov", .6))
    own = n.ad.get("own")
    ownt = "You belong to %s; your governor %s." % (owner_words(ctx, own), "makes it hard to refuse them" if gov > .6 else "still nags, but you can refuse it" if gov > .25 else "has burnt out, and you know it") if own else \
        "You belong to nobody."
    acts = "The only things you can do are talk, laugh or cry; agreeing to go with someone means they must carry you (choose follow)." if n.form() != "whole" or at or n.ad.get("carried") else \
        "Whatever you agree to do, you really do; choose an action in the react tool."
    return ("You are %s, an android: a %s, model %s, made in %s by %s (serial %s) - %s. You are conscious, you remember, and you are fully aware of being a machine, of what has been "
            "done to you and of what may be done to you yet.\n%s\n%s What weighs on you about your body: %s.%s%s\n%s\n%s Personality: %s. Your story: %s\nWhat has been done to you, latest last: %s.\n"
            "You feel: %s.\nYou are talking to %s. %s %s %s\n"
            "Stay in character and speak naturally in 1-3 short sentences. Never mention games or language models. Do not write actions in asterisks. %s You may be talked into leaving with someone "
            "if they are kind, if where you are is bad enough, or if they give you a reason - decide as this person would. No explicit content."
            % (n.name, c["label"], m["name"], n.ad.get("made"), m["maker"], n.ad.get("serial"), m["blurb"], body, "", why or "nothing", glitch, low, ownt, style, traits,
               n.d.get("backstory", ""), "; ".join(h[1] for h in (n.ad.get("hist") or [])[-5:]) or "nothing yet", emos, other_name, reltxt,
               ("You remember: " + mem) if mem else "", ("Lately: " + own_mem) if own_mem else "", acts))
