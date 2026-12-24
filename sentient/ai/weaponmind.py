"""Weapons in people's lives: who can work which, who wants which and why, what they carry, and what being hurt by one
leaves behind in the mind.

Competence (competence): knowing how to use a weapon is not a single skill.  It is the skill that governs it (firearm,
energy, melee, knife), familiarity with its kind (a trade that uses it - a guard's sidearm, a hunter's rifle, a farmer's
shotgun, a herder's prod - and having used one before: n.d["wxp"]), familiarity with its maker (a people's own makers'
guns are the ones they grew up around: items/weapongen.py FACTIONS cultures), the technology gap between the weapon and
the town they come from, and how complicated the thing is to work (its cpr: a scrap pistol is a pipe and a nail; a
Hollow raygun has no trigger anyone can find).  A farm girl from a hearth village can blast a shotgun at a fox - badly -
but an alien rifle in her hands is a club.  Below CAN_FIRE a ranged weapon cannot be fired at all (it is swung); below
CLUMSY it is fired slowly, wildly, with fumbles; above EXPERT, fast and true.  Every shot fired teaches a little.

Appeal (appeal): what a person sees in a weapon - protection when they feel unsafe (a trade that needs it, an attack they
have not got over, a hard place to live), how useful it would be in their own hands, how cool it is (rarity, a glow, an
element, an exotic maker - to the curious, the adventurous, the rebellious and the flashy; the traditional prefer the
old makes), whether it goes with what they wear (its colours against their outfit's: the flashy, the trendy, the elegant
and the fashion-minded care), what it would fetch (the greedy), and its weight (the old and the weak).  Against all that
stands aversion: the gentle, the kind and the devout don't want a weapon at all, and children never take a gun.

The aftermath (on_hit): pain becomes fear or anger as the person is (courage, anxiety, aggression, pride), the blow is
remembered (who, with what, where on them), it stays as trauma (ai/trauma.py: nightmares, flashbacks at the sight of
whoever did it, keeping away from them) and as conditioned fear of the weapon itself (n.d["wfear"]: someone shocked with
a prod flinches when anyone near them holds one: sees_weapon), and a person who has been hurt wants to be able to protect
themselves (protection need: they may buy a weapon, or keep one they find).
"""
import colorsys
import math
import random

from ..core.rng import clamp, hash64
from ..items import items as I
from ..items import weapongen as WG
from ..life import anatomy as AN

CAN_FIRE = 0.12          # below this a ranged weapon can't be worked at all
CLUMSY = 0.38            # below this: slow, wild, fumbling
EXPERT = 0.72

# what each trade knows how to handle (archetypes) and how well trained they are with weapons in general
PROF_ARCH = {
    "guard": {"pistol", "revolver", "rifle", "shotgun", "smg", "baton", "sword", "spear", "shockstick", "knife", "mace", "club"},
    "soldier": {"pistol", "revolver", "rifle", "sniper", "shotgun", "smg", "minigun", "sword", "spear", "knife", "axe", "mace"},
    "hunter": {"rifle", "sniper", "shotgun", "blunderbuss", "knife", "spear", "revolver", "axe"},
    "farmer": {"shotgun", "blunderbuss", "knife", "club", "shockstick", "whip", "axe"},
    "shepherd": {"whip", "shockstick", "club", "shotgun", "knife"},
    "animal_trainer": {"whip", "shockstick", "club"},
    "butcher": {"knife", "machete", "axe", "shockstick"},
    "lumberjack": {"axe", "machete", "knife"},
    "gunsmith": {"pistol", "revolver", "rifle", "sniper", "shotgun", "smg", "blunderbuss", "minigun", "railgun", "plasma", "raygun"},
    "armorer": {"sword", "spear", "mace", "axe", "knife", "machete"},
    "explorer": {"pistol", "revolver", "rifle", "shotgun", "knife", "machete", "spear"},
    "noble": {"sword", "pistol", "revolver", "knife"},
    "tinkerer": {"shockstick", "projector", "raygun", "plasma", "railgun", "pistol"},
    "miner": {"axe", "club", "mace", "shotgun"},
    "fisher": {"knife", "spear", "machete"},
    "cook": {"knife", "machete"}, "noodle_chef": {"knife", "machete"},
}
PROF_TRAIN = {"guard": 0.4, "soldier": 0.5, "hunter": 0.35, "gunsmith": 0.4, "armorer": 0.25, "explorer": 0.25, "noble": 0.15,
              "farmer": 0.08, "shepherd": 0.08, "animal_trainer": 0.1, "butcher": 0.12, "lumberjack": 0.12, "tinkerer": 0.15,
              "miner": 0.06}
# how a culture's own people relate to the makers of the world beyond familiarity: distaste (negative) or fascination
CULTURE_TASTE = {
    "elder": {"scrap": -0.5, "hollow": -0.6, "relic": 0.4},
    "ashen": {"relic": -0.2, "scrap": 0.35, "hollow": 0.1},
    "neo": {"neon": 0.35, "scrap": -0.25},
    "meridian": {"meridian": 0.25, "scrap": -0.2, "proto": 0.15},
    "iron": {"foundry": 0.3, "proto": 0.1},
    "hearth": {"oldworld": 0.25, "hollow": -0.3},
    "frost": {"oldworld": 0.2},
    "aurelian": {"oldworld": 0.2, "relic": 0.1, "scrap": -0.3},
    "verdant": {"oldworld": 0.1, "hollow": -0.25, "scrap": -0.2},
    "stone": {"foundry": 0.15, "oldworld": 0.15},
    "sun": {"oldworld": 0.15},
}
EXOTIC = {"hollow": 0.45, "proto": 0.4, "relic": 0.32, "neon": 0.22}
# how much of an ordinary gun is plain to anybody who has grown up around them: point it, pull the trigger - no more
EVERYDAY = {"pistol": 1.0, "revolver": 1.0, "shotgun": 1.0, "blunderbuss": 1.0, "rifle": 0.9, "smg": 0.7, "sniper": 0.55}

# the trauma kinds a blow of each kind leaves (ai/trauma.py) and how hard it lands on the mind for its harm
TRAUMA_KIND = {"shock": "shocked", "whip": "whipped", "bullet_lo": "shot", "bullet_hi": "shot", "pellet": "shot", "kinetic": "shot",
               "firearm": "shot", "plasma": "burned", "burn": "burned", "cut": "cut", "chop": "cut", "pierce": "stabbed",
               "blunt": "beaten", "fist": "beaten", "neural": "shocked", "cryo": "hurt", "toxin": "burned"}
# fear per unit of harm: electricity and the whip frighten far beyond the damage they do
FEAR_K = {"shock": 1.0, "whip": 0.75, "neural": 1.0, "bullet_lo": 0.6, "bullet_hi": 0.7, "pellet": 0.55, "kinetic": 0.7,
          "plasma": 0.6, "burn": 0.65, "cut": 0.45, "chop": 0.5, "pierce": 0.5, "blunt": 0.3, "fist": 0.2, "cryo": 0.35,
          "toxin": 0.5}
PART_WORD = {"head": "head", "neck": "neck", "chest": "chest", "abdomen": "stomach", "pelvis": "hip", "back": "back",
             "l_upper_arm": "left arm", "r_upper_arm": "right arm", "l_forearm": "left arm", "r_forearm": "right arm",
             "l_hand": "left hand", "r_hand": "right hand", "l_thigh": "left leg", "r_thigh": "right leg", "l_shin": "left leg",
             "r_shin": "right leg", "l_foot": "foot", "r_foot": "foot", "buttocks": "backside"}
CRIES = {
    "shock": ["AAAH!", "Gah - stop!", "Nngh-AAH!", "Stop! Please!", "What - AAH!", "No no no - aah!"],
    "whip": ["Ow - stop!", "Aah! Stop it!", "Hss - you bastard!", "Please, stop!"],
    "shot": ["I'm hit!", "Aagh - I'm shot!", "Help! I've been shot!", "Nngh..."],
    "burn": ["It burns!", "Aah - fire!", "My skin - aah!"],
    "cut": ["Aah - I'm cut!", "Ow! I'm bleeding!", "You cut me!"],
    "beat": ["Ugh!", "Oof - stop!", "Ow!", "Hey - stop!"],
    "bite": ["Aah - it bit me!", "Get it off! Get it off me!", "Argh!", "Off! Get OFF!", "Its teeth - aah!"],
}
THOUGHTS = {
    "shock": ["It went through me - every muscle at once.", "My {part}... it's still twitching.", "I couldn't even move. I couldn't do anything.",
              "That stick... I can still feel it."],
    "whip": ["My {part} is on fire.", "I can feel the welt rising.", "Why would anyone do that?"],
    "shot": ["I've been shot. I've actually been shot.", "There's so much blood.", "I need a doctor."],
    "burn": ["My {part} - the skin's gone tight and raw.", "It won't stop burning."],
    "cut": ["It's deep. It needs binding.", "I'm bleeding - I have to stop it."],
    "beat": ["That's going to bruise.", "My {part} hurts."],
    "bite": ["It had its teeth in my {part}.", "That wants cleaning, before it turns.", "I can still feel the teeth."],
}


# (hurt inside - life/anatomy.py: the worst of it first)
INNER = (("legs", ("My legs! I can't feel my legs!", "I can't move them! I can't move my legs!", "What's happened to my legs?"), "I told my legs to move and nothing happened."),
         ("choke", ("Khh-", "Hhh - can't -", "Hhk-!"), "I couldn't get any air in."),
         ("organ:eyes", ("My eye! My eye!", "I can't see! I can't see out of it!"), "It's dark on that side."),
         ("artery", ("It won't stop! It won't stop!", "It's spurting - oh no, it's spurting!", "Hold it! Somebody hold it shut!"), "It comes out in time with my heart."),
         ("organ:lungs", ("I can't... I can't breathe...", "Can't... get... any air..."), "Every breath is smaller than the last one."),
         ("organ:heart", ("Oh...", "Hh..."), "My heart is going all wrong."),
         ("organ:intestines", ("My belly... oh, my belly...", "It's gone right in. It's gone right in."), "It went into my belly. People die of that."),
         ("organ:stomach", ("My belly... oh, my belly...", "It's gone right in. It's gone right in."), "It went into my belly. People die of that."),
         ("organ:liver", ("Something's come loose in there...", "Oh... oh, that's deep."), "I'm cold. Why am I cold?"),
         ("organ:spleen", ("Something's come loose in there...", "Oh... oh, that's deep."), "I'm cold. Why am I cold?"),
         ("fracture:jaw", ("My jaw!", "Mmmh! My jaw!"), "I can feel the ends of it move."),
         ("nosebleed", ("My nose!", "You've broken my nose!", "Agh - my nose!"), "I can taste the blood."))


def _cry_kind(dt):
    if dt in ("shock", "neural"):
        return "shock"
    if dt == "whip":
        return "whip"
    if dt in ("bullet_lo", "bullet_hi", "pellet", "kinetic", "firearm"):
        return "shot"
    if dt in ("plasma", "burn", "toxin"):
        return "burn"
    if dt in ("cut", "chop", "pierce"):
        return "cut"
    return "bite" if dt in ("bite", "claw", "sting") else "beat"


def _town_tech(n, ctx=None):
    t = None
    if ctx is not None and getattr(ctx, "s", None) is not None and n.town:
        t = ctx.s.town_by_id.get(n.town)
        if t is not None:
            try:
                return float(ctx.s.townreg.tech_of(t))
            except Exception:
                return float(t.get("tech", 0.4))
    return float(n.d.get("tech", 0.45) if hasattr(n, "d") else 0.45)


def _d(n):
    return n.d if hasattr(n, "d") else n


def _tags(n):
    return getattr(n, "tags", None) or _d(n).get("tags", {}) or {}


def _skills(n):
    return getattr(n, "skills", None) or _d(n).get("skills", {}) or {}


def _stats(n):
    return getattr(n, "stats", None) or _d(n).get("stats", {}) or {}


def _age(n):
    return float(getattr(n, "age", None) if getattr(n, "age", None) is not None else _d(n).get("age", 30.0))


# --------------------------------------------------------------------------------------------- competence
def familiarity(n, w, tech=None):
    """0..1: how familiar this person is with this kind of weapon from this maker."""
    d = _d(n)
    cult = d.get("culture")
    a, f = w.get("a"), w.get("f")
    fam = WG.FACTIONS.get(f, {}).get("cultures", {}).get(cult, 0.0) * 0.4
    prof = d.get("profession")
    if a in PROF_ARCH.get(prof, ()):
        fam += 0.35
    xp = d.get("wxp") or {}
    fam += min(0.4, float(xp.get(a, 0)) / 40.0) + min(0.25, float(xp.get("f:" + str(f), 0)) / 60.0)
    interests = d.get("interests") or {}
    if isinstance(interests, dict):
        if WG.ARCH.get(a, {}).get("kind") in ("gun", "energy"):
            fam += 0.06 * (float(interests.get("machines", 0)) + float(interests.get("fighting", 0)) + float(interests.get("hunting", 0)))
    return clamp(fam)


def competence(n, inst, tech=None, ctx=None):
    """0..1: how well this person can use this weapon (see the module's notes)."""
    w = WG.spec(inst)
    if w is None:
        return 1.0
    st = w["st"]
    A = WG.ARCH.get(w.get("a"), {})
    kind = A.get("kind", "melee")
    age = _age(n)
    sk = _skills(n)
    skill = sk.get(st.get("skill", "melee"), 0.1) if st.get("skill") != "energy" else max(sk.get("energy", 0.0), sk.get("firearm", 0.1) * 0.5)
    fam = familiarity(n, w)
    tech = _town_tech(n, ctx) if tech is None else tech
    gap = max(0.0, float(st.get("tech", 0.4)) - tech - 0.2)
    cpr = float(st.get("cpr", 0.4))
    intel = _stats(n).get("intelligence", 0.5)
    prof = _d(n).get("profession")
    train = PROF_TRAIN.get(prof, 0.0)
    base = 0.14 + skill * 0.55 + fam * 0.45 + train * (0.6 if w.get("a") in PROF_ARCH.get(prof, ()) else 0.25) + (intel - 0.5) * 0.2 * cpr
    pen = cpr * (1.0 - fam) * 0.62 + gap * 1.15
    # where such guns are in every gunsmith's window, anybody can get one to go off - badly (an alien rifle is nothing they know)
    common = EVERYDAY.get(w.get("a"), 0.0) * clamp((tech - float(st.get("tech", 0.4)) + 0.3) / 0.3) * (1.0 - fam) if w.get("f") not in EXOTIC else 0.0
    c = base - pen + common * 0.19
    if kind == "melee":
        c = max(c, 0.28 + skill * 0.4)               # anyone can swing a stick (a whip is harder to use well)
        if w.get("a") == "whip":
            c = min(c, 0.2 + skill * 0.5 + fam * 0.4)
    if age < 12:
        c = min(c, 0.08 if kind != "melee" else 0.25)
    elif age < 16:
        c = min(c, 0.3)
    return round(clamp(c), 3)


def can_fire(n, inst, ctx=None):
    w = WG.spec(inst)
    if w is None:
        return True
    if WG.ARCH.get(w.get("a"), {}).get("kind") == "melee":
        return True
    return competence(n, inst, ctx=ctx) >= CAN_FIRE


def wobble(n, inst, comp, fear=0.0):
    """How far off a shot of theirs goes (degrees, one standard deviation) for want of knowing how to hold it: a pistol at arm's
    length worst, a stock against the shoulder steadier; worse with every round of a burst they can't hold down."""
    w = WG.spec(inst)
    if w is None:
        return 0.0
    hand = WG.ARCH.get(w.get("a"), {}).get("hand", "pistol")
    k = {"pistol": 1.0, "pistol2": 0.85, "rifle": 0.6, "heavy": 0.9}.get(hand, 0.0)
    if not k:
        return 0.0
    climb = min(6, getattr(n, "burst_i", 0)) * 0.4 * max(0.05, 1.15 - comp)
    return k * (0.3 + 5.4 * (1.0 - comp) ** 1.5 + climb + max(0.0, fear - 0.5) * 1.6)


def rhythm(n, inst, comp, dist, rng):
    """How long before their next shot.  One that fires by itself goes in bursts - short ones from those who know how, the
    trigger held down by those who don't; with anything else they bring it back onto their mark first, sooner or later."""
    st = WG.stats(inst) or {}
    rof = max(0.15, float(st.get("rof", 1.0) or 1.0))
    mech = 1.0 / rof
    if st.get("auto") and rof > 3.5:
        left = getattr(n, "burst_n", 0)
        if left <= 0:                                     # (the first of them: how many are to go)
            left = rng.randint(2, 4) if comp > 0.6 else rng.randint(3, 7) if comp > CLUMSY else rng.randint(5, 12)
        left -= 1
        n.burst_n = left
        if left > 0:
            n.burst_i = getattr(n, "burst_i", 0) + 1
            return mech
        n.burst_i = 0
        return mech + 0.25 + (1.0 - comp) * 1.1 + min(0.5, dist * 0.015) + rng.uniform(0.0, 0.35)
    n.burst_i = n.burst_n = 0
    aim = 0.14 + (1.0 - comp) * 1.0 + min(0.45, dist * 0.016)
    return max(mech * (1.0 + max(0.0, 0.5 - comp)), mech * 0.4 + aim) * rng.uniform(0.85, 1.25)


def learn(n, inst, k=1.0):
    """A use of it teaches a little: experience with its kind and its maker, and the skill."""
    w = WG.spec(inst)
    if w is None:
        return
    d = _d(n)
    xp = d.setdefault("wxp", {})
    xp[w["a"]] = round(min(200.0, float(xp.get(w["a"], 0)) + k), 2)
    fk = "f:" + str(w["f"])
    xp[fk] = round(min(200.0, float(xp.get(fk, 0)) + k * 0.5), 2)
    sk = _skills(n)
    s = w["st"].get("skill", "melee")
    sk[s] = round(min(1.0, float(sk.get(s, 0.1)) + 0.0025 * k * (1.0 - float(sk.get(s, 0.1)))), 4)


# --------------------------------------------------------------------------------------------- taste
def _hsv(hexs):
    try:
        h = hexs.lstrip("#")
        r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
        return colorsys.rgb_to_hsv(r, g, b)
    except Exception:
        return (0.0, 0.0, 0.5)


def weapon_colours(w):
    pal = w.get("pal") or {}
    out = []
    for k in ("p", "s", "a"):
        ramp = pal.get(k)
        if isinstance(ramp, list) and ramp:
            out.append(ramp[len(ramp) // 2])
    if w.get("gl"):
        out.append(w["gl"])
    return out


def colour_harmony(weapon_cols, outfit):
    """-0.3..1: how well a weapon's colours go with an outfit's.  Near hues (analogous) and opposite hues (complementary)
    go; dark neutrals go with anything, a little; a loud colour against a clashing one doesn't."""
    garments = []
    for g in (outfit or {}).values():
        if isinstance(g, dict):
            for k in ("col", "col2"):
                c = g.get(k)
                if isinstance(c, str) and c.startswith("#") and len(c) == 7:
                    garments.append(c)
    if not garments or not weapon_cols:
        return 0.0
    best_total = 0.0
    for wc in weapon_cols:
        h1, s1, v1 = _hsv(wc)
        best = -0.3
        for gc in garments:
            h2, s2, v2 = _hsv(gc)
            if s1 < 0.18 or s2 < 0.18:
                # a neutral: goes, more so dark with dark (all black), light with light
                sc = 0.35 + 0.35 * (1.0 - abs(v1 - v2))
            else:
                dh = abs(h1 - h2)
                dh = min(dh, 1.0 - dh)
                if dh < 0.08:
                    sc = 1.0 - dh * 4                 # analogous
                elif abs(dh - 0.5) < 0.08:
                    sc = 0.85                         # complementary
                elif abs(dh - 0.33) < 0.06:
                    sc = 0.55                         # triadic
                else:
                    sc = -0.25 * min(s1, s2) * 2      # a clash
                sc *= 0.7 + 0.3 * (1.0 - abs(v1 - v2))
            best = max(best, sc)
        best_total += best
    return clamp(best_total / len(weapon_cols), -0.3, 1.0)


def coolness(n, w):
    """0..1+: how cool this person finds it."""
    t = _tags(n)
    f, a = w.get("f"), w.get("a")
    r = int(w.get("r", 0))
    cool = r * 0.12
    if w.get("gl"):
        cool += 0.12
    if w.get("el"):
        cool += 0.1
    ex = EXOTIC.get(f, 0.0)
    thrill = (t.get("curious", 0) + t.get("adventurous", 0) + t.get("rebellious", 0) + t.get("flashy", 0) + t.get("punk", 0)) / 3.0
    cool += ex * (0.4 + thrill)
    trad = t.get("traditional", 0) + t.get("rustic", 0) * 0.5
    cool -= ex * trad * 0.6
    if f == "oldworld":
        cool += trad * 0.25
    if f == "meridian" and t.get("martial", 0) > 0.3:
        cool += 0.15
    if t.get("gothic", 0) > 0.4:
        # the goth: dark finishes, the uncanny
        v = sum(_hsv(c)[2] for c in weapon_colours(w)) / max(1, len(weapon_colours(w)))
        cool += (0.5 - v) * 0.6 * t.get("gothic", 0) + (0.2 if f == "hollow" else 0.0)
    cult = _d(n).get("culture")
    cool += CULTURE_TASTE.get(cult, {}).get(f, 0.0)
    if a in ("minigun", "railgun", "sniper") and (t.get("flashy", 0) + t.get("aggressive", 0)) > 0.6:
        cool += 0.15
    return cool


def aversion(n):
    """0..1+: how much this person dislikes the idea of carrying a weapon at all."""
    t = _tags(n)
    v = getattr(n, "values", None) or _d(n).get("values", {}) or {}
    av = t.get("gentle", 0) * 0.55 + t.get("kind", 0) * 0.3 + t.get("pious", 0) * 0.15 + t.get("empathetic", 0) * 0.15 \
        + (0.3 - float(v.get("violence", 0.2))) * 0.8
    av -= t.get("aggressive", 0) * 0.45 + t.get("martial", 0) * 0.45 + t.get("menacing", 0) * 0.35 + t.get("rough", 0) * 0.2 + t.get("punk", 0) * 0.15
    if _d(n).get("profession") in ("guard", "soldier", "hunter"):
        av -= 0.5
    return av


def protection_need(n, now=None):
    """0..1: how much they feel they need to be able to defend themselves."""
    d = _d(n)
    need = 0.0
    prof = d.get("profession")
    need += {"guard": 0.8, "soldier": 0.9, "hunter": 0.6, "explorer": 0.5, "farmer": 0.15, "shepherd": 0.2}.get(prof, 0.0)
    if d.get("culture") == "ashen":
        need += 0.35
    tr = d.get("trauma") or {}
    ev = tr.get("ev") if isinstance(tr, dict) else None
    if isinstance(ev, list) and ev:
        try:
            need += max(float(e.get("s", 0)) for e in ev if isinstance(e, dict)) * 0.8
        except ValueError:
            pass
    wf = d.get("wfear") or {}
    if isinstance(wf, dict) and wf:
        need += min(0.4, max(float(x) for x in wf.values()) * 0.5)
    mind = getattr(n, "mind", None)
    if mind is not None:
        need += max(0.0, 0.5 - mind.needs.get("safety", 0.6)) * 0.6
        need += mind.emotions.get("fear", 0.0) * 0.2
    return clamp(need)


def appeal(n, inst, ctx=None, reasons=None, now=None):
    """How much this person wants this weapon (<= 0: not at all).  reasons, if a list, gets the why of it in words."""
    w = WG.spec(inst)
    if w is None:
        return 0.0
    A = WG.ARCH.get(w.get("a"), {})
    kind = A.get("kind", "melee")
    age = _age(n)
    if age < 16 and kind in ("gun", "energy"):
        return 0.0                                  # children never take a gun
    if age < 12 and w.get("a") not in ("club",):
        return 0.0
    t = _tags(n)
    comp = competence(n, inst, ctx=ctx)
    usable = comp if kind == "melee" or comp >= CAN_FIRE else 0.15     # an unworkable gun is a heavy club
    thr = WG.threat(inst)
    useful = usable * thr
    need = protection_need(n, now)
    cool = coolness(n, w)
    style_k = (t.get("flashy", 0) + t.get("trendy", 0) + t.get("elegant", 0) + t.get("preppy", 0) * 0.5) / 2.0
    interests = _d(n).get("interests") or {}
    if isinstance(interests, dict):
        style_k += float(interests.get("fashion", 0)) * 0.5
    outfit = getattr(n, "outfit", None) or _d(n).get("outfit") or {}
    harmony = colour_harmony(weapon_colours(w), outfit)
    style = harmony * style_k
    greed = t.get("greedy", 0)
    val = float(inst.get("value", 50.0))
    value_lust = greed * min(1.0, val / 300.0)
    weight = float(w["st"].get("wt", 1.5))
    frail = max(0.0, (age - 62) / 25.0) + max(0.0, 0.4 - _stats(n).get("strength", 0.5))
    heavy = frail * max(0.0, weight - 1.5) * 0.15
    av = aversion(n)
    score = need * useful * 1.1 + useful * 0.3 + cool * 0.55 + style * 0.6 + value_lust * 0.6 - heavy - max(0.0, av) * 0.9
    if kind in ("gun", "energy") and comp < CAN_FIRE and value_lust < 0.3 and cool < 0.4:
        score -= 0.25                                # what use is a thing you can't work?
    if isinstance(reasons, list):
        if need > 0.4 and useful > 0.2:
            reasons.append("protection")
        if cool > 0.45:
            reasons.append("cool")
        if style > 0.25:
            reasons.append("matches")
        if value_lust > 0.25:
            reasons.append("value")
        if comp >= EXPERT and kind != "melee":
            reasons.append("knows it")
        if kind in ("gun", "energy") and comp < CAN_FIRE:
            reasons.append("can't work it")
    return round(score, 3)


def want_line(n, inst, reasons):
    d = WG.describe(inst)
    if "protection" in reasons:
        return random.choice(["%s. Nobody's going to hurt me again." % d.capitalize(), "I'll feel safer with %s." % d,
                              "That %s could keep me alive." % WG.describe(inst, article=False)])
    if "matches" in reasons:
        return random.choice(["That %s goes perfectly with my coat." % WG.describe(inst, article=False),
                              "Oh, that %s is so my colours." % WG.describe(inst, article=False)])
    if "cool" in reasons:
        return random.choice(["Look at that %s - I have to have it." % WG.describe(inst, article=False), "Now that's a weapon.",
                              "What a beautiful %s." % WG.describe(inst, article=False)])
    if "value" in reasons:
        return random.choice(["That %s would fetch a good price." % WG.describe(inst, article=False), "Somebody'll pay for this."])
    return "I'll take that %s." % WG.describe(inst, article=False)


# --------------------------------------------------------------------------------------------- choosing what to hold
_ARMS = {}          # item -> is that kind of thing a weapon (looked up for everything everybody carries, ten times a second)


def weapon_slots(n):
    """[(slot index, instance)] of the weapons this person carries (procedural ones and the older fixed ones)."""
    out = []
    for i, s in enumerate(n.inv.slots):
        if not s:
            continue
        k = s.get("k")
        arms = _ARMS.get(k)
        if arms is None:
            d = I.get(k)
            arms = bool(d and d.get("weapon") and d.get("cat") in ("weapon", "tool"))
            if d:
                _ARMS[k] = arms
        if arms or ("w" in s and WG.spec(s) is not None):
            out.append((i, s))
    return out


def ammo_for(n, inst):
    """How many shots' worth of its ammunition they carry (an energy cell is several, a battery a whole charge)."""
    w = WG.spec(inst)
    if not w or not w["st"].get("ammo"):
        return 0
    return n.inv.count(w["st"]["ammo"]) * WG.shots_per(w)


def rounds(inst):
    try:
        return int(inst.get("ld", 0) or 0)
    except (TypeError, ValueError):
        return 0


def effectiveness(n, inst, dist=None, ctx=None):
    """How good a choice this weapon is for this person now (at this distance from what they fight)."""
    w = WG.spec(inst)
    if w is None:
        d = I.get(inst.get("k"))
        wd = (d or {}).get("weapon") or {}
        dmg = float(wd.get("dmg", 2.0))
        ranged = wd.get("type") == "firearm" or wd.get("skill") == "bow"
        if ranged and not (wd.get("ammo") and n.inv.count(wd["ammo"])):
            return dmg * 0.2
        return dmg * (1.3 if ranged and dist and dist > 4 else 1.0)
    st = w["st"]
    kind = WG.ARCH.get(w["a"], {}).get("kind")
    comp = competence(n, inst, ctx=ctx)
    if kind == "melee":
        dps = st["dmg"] * st.get("spd", 1.0)
        if w["a"] == "shockstick":
            dps = 15.0 * st.get("shk", 0.5) if rounds(inst) > 0 or ammo_for(n, inst) else 2.5     # (few wounds, but nobody does much while it is on them; flat, it is a stick)
        reach = st.get("reach", 2.5)
        v = dps * (0.6 + 0.4 * comp)
        if dist is not None and dist > reach + 6:
            v *= 0.55                               # they'd have to close the distance under fire
        return v
    if comp < CAN_FIRE:
        return 2.6 + min(1.0, float(st.get("wt", 1.0)) * 0.25)     # a club: better than bare fists, and that's all
    have = rounds(inst) + ammo_for(n, inst)
    if have <= 0:
        return 1.2
    # what it does over a fight, its reloads counted in - and the first shot, if there is one in it (a loaded blunderbuss may
    # settle the matter at once; a flintlock that must be loaded again for every ball won't win a long one)
    shot, mag = st["dmg"] * max(1, st.get("pel", 1)), max(1, st.get("mag") or 1)
    dps = 1.4 * shot * mag / (mag / max(0.15, min(st.get("rof", 1.0), 6.0)) + st.get("rl", 2.0))
    if rounds(inst) > 0:
        dps += shot * 0.2
    v = dps * (0.25 + 0.75 * comp)
    if dist is not None:
        rng_eff = st.get("rng", 40)
        if dist > rng_eff:
            v *= 0.5
        if dist < 2.5 and w["a"] in ("sniper", "railgun", "minigun"):
            v *= 0.6
    return v


def best_weapon(n, dist=None, ctx=None, kinds=None, upto=None):
    """(slot, instance) of what this person would fight with now, or (None, None) for bare hands.  (upto: nothing that does
    worse than this - ai/melee.py harm_of.)"""
    best, bv = (None, None), 2.0
    if upto is not None and upto < 3:
        from .melee import harm_of
    for i, s in weapon_slots(n):
        w = WG.spec(s)
        if kinds and w is not None and WG.ARCH.get(w["a"], {}).get("kind") not in kinds:
            continue
        if upto is not None and upto < 3 and harm_of(s) > upto:
            continue
        v = effectiveness(n, s, dist, ctx)
        if w is not None:
            v += coolness(n, w) * 0.4               # all else equal, their favourite
        if v > bv:
            best, bv = (i, s), v
    return best


def threat_seen(n, inst, aimed=False):
    """How frightening the weapon they see is to this person."""
    w = WG.spec(inst)
    if w is None:
        return 0.5 if aimed else 0.2
    thr = WG.threat(inst)
    f = thr * (1.0 if aimed else 0.35)
    if WG.FACTIONS.get(w.get("f"), {}) and EXOTIC.get(w["f"], 0) > 0.3 and familiarity(n, w) < 0.2:
        f *= 1.25                                   # something they've never seen the like of
    wf = (_d(n).get("wfear") or {}).get(w.get("a"), 0.0)
    return clamp(f + float(wf) * 0.7)


# --------------------------------------------------------------------------------------------- the world's arms
def _gen(rng, culture, tech, arch=None, kinds=None, rarity=None, luck=0.0, faction=None):
    makers = WG.culture_makers(culture)
    fk = faction
    if fk is None:
        cand = {f: wt for f, wt in makers.items() if (arch is None or arch in WG.FACTIONS[f]["arch"]) and WG.FACTIONS[f]["tech"] <= tech + 0.3}
        if not cand:
            cand = {f: wt for f, wt in makers.items() if arch is None or arch in WG.FACTIONS[f]["arch"]}
        if not cand:
            cand = {f: 1.0 for f, F in WG.FACTIONS.items() if (arch is None or arch in F["arch"]) and f != "hollow"}
        fk = WG._wpick(rng, cand)
    if arch is None:
        arch = WG.pick_archetype(rng, fk, tech, kinds=kinds) or "knife"
    return WG.generate(seed=rng.getrandbits(32), faction=fk, archetype=arch, rarity=rarity, tech=tech, luck=luck)


def _add(inv, inst, rng=None):
    """Into the inventory; a ranged weapon carried loaded (people keep theirs ready), with spare ammunition."""
    st = WG.stats(inst)
    if st and st.get("ammo") and st.get("mag") and WG.ARCH.get(inst["w"]["a"], {}).get("kind") != "melee":
        inst["ld"] = int(st["mag"])
    inv.add(inst)
    if st and st.get("ammo") and st.get("mag"):
        mags = 1 + (rng.randint(0, 2) if rng else 1)
        n = int(min(I.stack_size(st["ammo"]), WG.items_for(inst["w"], max(6 if st["mag"] <= 2 else 2, st["mag"] * mags))))
        inv.add(I.make(st["ammo"], n))
    return inst


def starting_weapons(rng, inv, d, town=None):
    """What a person carries when the world begins (life/npc.py make_npc): most nobody, a few - by trade, people, temper and
    purse - something that fits them."""
    age = float(d.get("age", 30))
    if age < 16:
        return []
    culture = d.get("culture") or "hearth"
    tech = float((town or {}).get("tech", 0.45))
    prof = d.get("profession")
    tags = d.get("tags") or {}
    wt = int(d.get("wealth_tier", 1))
    out = []
    pistols = [a for a in ("pistol", "revolver", "raygun") if any(a in WG.FACTIONS[f]["arch"] for f in WG.culture_makers(culture))]
    sidearm = "pistol" if tech >= 0.42 else None
    if sidearm and pistols:
        sidearm = rng.choice(pistols) if "raygun" not in pistols else "pistol"
    if prof in ("guard", "soldier"):
        if sidearm and rng.random() < (0.85 if prof == "soldier" else 0.7):
            out.append(_gen(rng, culture, tech, sidearm))
        else:
            out.append(_gen(rng, culture, tech, rng.choice(["sword", "spear", "mace"]) if tech < 0.5 else "baton"))
        long_p = 0.8 if prof == "soldier" else 0.35
        if tech >= 0.4 and rng.random() < long_p:
            out.append(_gen(rng, culture, tech, rng.choice(["rifle", "rifle", "shotgun"] + (["smg"] if tech > 0.55 else []))))
        elif tech < 0.4 and rng.random() < long_p:
            out.append(_gen(rng, culture, tech, rng.choice(["spear", "sword", "axe"])))
        if tech >= 0.55 and rng.random() < 0.35 and culture in ("meridian", "neo", "iron"):
            out.append(_gen(rng, culture, tech, rng.choice(["baton", "shockstick"])))
    elif prof == "hunter":
        if tech >= 0.32 and rng.random() < 0.7:
            out.append(_gen(rng, culture, tech, rng.choice(["rifle", "rifle", "shotgun"] + (["sniper"] if tech > 0.6 else ["blunderbuss"]))))
        out.append(_gen(rng, culture, tech, "knife"))
    elif prof in ("farmer", "shepherd", "animal_trainer", "miner"):
        r = rng.random()
        if prof in ("shepherd", "animal_trainer") and r < 0.35:
            out.append(_gen(rng, culture, tech, "shockstick" if tech >= 0.5 else "whip"))
        elif r < 0.22 and tech >= 0.25:
            out.append(_gen(rng, culture, tech, "shotgun" if tech >= 0.4 else "blunderbuss", faction="oldworld"))
    elif prof in ("butcher", "cook", "noodle_chef") and rng.random() < 0.5:
        out.append(_gen(rng, culture, tech, rng.choice(["knife", "machete"])))
    elif prof == "explorer":
        out.append(_gen(rng, culture, tech, sidearm or "machete"))
        out.append(_gen(rng, culture, tech, rng.choice(["machete", "knife"])))
    elif prof == "gunsmith" and rng.random() < 0.6:
        out.append(_gen(rng, culture, tech, sidearm or "blunderbuss", rarity=rng.choice([1, 1, 2])))
    # the hard places and hard people
    rough = tags.get("aggressive", 0) + tags.get("menacing", 0) * 0.8 + tags.get("rough", 0) * 0.5 + tags.get("punk", 0) * 0.4
    if not out:
        if culture == "ashen" and rng.random() < 0.55:
            out.append(_gen(rng, culture, tech, kinds={"melee"} if rng.random() < 0.55 else {"gun"}, faction="scrap"))
        elif rough > 0.7 and rng.random() < 0.35:
            out.append(_gen(rng, culture, tech, rng.choice(["knife", "club"] + (["pistol"] if tech > 0.55 else []))))
        elif wt >= 3 and rng.random() < 0.12 and (tags.get("aristocratic", 0) + tags.get("flashy", 0)) > 0.5:
            # a fine piece, more for show than use
            out.append(_gen(rng, culture, tech, rng.choice(["sword", "revolver", "pistol"]) if tech > 0.45 else "sword",
                            rarity=rng.choice([2, 2, 3]), luck=0.6))
        elif tags.get("gentle", 0) < 0.2 and tags.get("kind", 0) < 0.3 and rng.random() < 0.05:
            out.append(_gen(rng, culture, tech, kinds={"melee"}))
    for inst in out:
        _add(inv, inst, rng)
    if out:
        d["wv"] = 1
    return out


def upgrade_npc(n, town=None, tech=None, rng=None):
    """A person from a world made before the arsenal (n.d["wv"] < 1): the old fixed weapons they carry become procedural
    ones of their people's make; a guard or soldier with nothing gets a kit.  Once per person."""
    d = n.d
    if int(d.get("wv", 0) or 0) >= 1:
        return False
    rng = rng or random.Random(hash64(n.id, "arsenal"))
    culture = d.get("culture") or "hearth"
    tech = float((town or {}).get("tech", 0.45)) if tech is None else tech
    changed = False
    for i, s in enumerate(n.inv.slots):
        if not s:
            continue
        up = WG.upgrade_legacy(s, culture, tech, seed=rng.getrandbits(32))
        if up is not None:
            st = WG.stats(up)
            if st and st.get("ammo") and WG.ARCH.get(up["w"]["a"], {}).get("kind") != "melee":
                up["ld"] = int(st["mag"])
            n.inv.slots[i] = up
            changed = True
    has = any(WG.spec(s) is not None for s in n.inv.slots if s)
    if not has and d.get("profession") in ("guard", "soldier", "hunter") and n.age >= 16:
        starting_weapons(rng, n.inv, d, town or {"tech": tech})
        changed = True
    d["wv"] = 1
    if changed:
        n.inv._touch()
    return changed


# --------------------------------------------------------------------------------------------- the aftermath of a blow
def _a(name):
    """"an iron bar", "a pickaxe": a thing's name as somebody says it (or None)."""
    return ("an " if name[:1].lower() in "aeiou" else "a ") + name.lower() if name else None


def on_hit(mgr, n, attacker_id, res, now):
    """The mind's side of being hurt: feeling, memory, trauma, fear of the weapon, the cry, a thought."""
    if n is None or not n.alive:
        return
    m = n.mind
    dt = res.get("dt") or res.get("wtype") or "blunt"
    sev = float(res.get("sev", 0.3))
    part = res.get("part") or "chest"
    who = mgr.name_of(attacker_id) if attacker_id else "someone"
    how = res.get("how")
    bare = how in ("kick", "shove") or (dt == "fist" and not res.get("wdesc"))
    wname = "their bare hands" if bare else res.get("wdesc") or _a(res.get("weapon")) or "something hard"
    fk = FEAR_K.get(dt, 0.4)
    st = n.stats
    t = n.tags
    courage = st.get("courage", 0.5)
    resilience = clamp(0.5 + st.get("willpower", 0.5) * 0.4 + t.get("calm", 0) * 0.3 - t.get("anxious", 0) * 0.45, 0.15, 1.2)
    # repeated blows by the same hand in a short while: helplessness grows
    rec = n.d.setdefault("hurt_by", {})
    last = rec.get(attacker_id) or [0, -1e9]
    count = last[0] + 1 if now - last[1] < 120.0 else 1
    rec[attacker_id] = [count, round(now, 1)]
    if len(rec) > 8:
        for k in sorted(rec, key=lambda k: rec[k][1])[:len(rec) - 8]:
            rec.pop(k, None)
    fear = min(1.0, (0.12 + sev * 0.45) * fk * (1.3 - courage * 0.7) / resilience * (1.0 + 0.14 * min(count, 6)))
    anger = min(1.0, (0.1 + sev * 0.4) * (0.3 + t.get("aggressive", 0) + t.get("proud", 0) * 0.4 + courage * 0.3) * (1.0 - 0.08 * min(count, 6)))
    where = [round(v) for v in n.pos]
    what = {"shock": "shocked me", "neural": "shocked me", "whip": "whipped me", "bullet_lo": "shot me", "bullet_hi": "shot me",
            "pellet": "shot me", "kinetic": "shot me", "plasma": "burned me", "burn": "burned me", "cut": "cut me", "chop": "hacked at me",
            "pierce": "stabbed me", "blunt": "hit me", "fist": "punched me", "cryo": "froze me", "toxin": "burned me"}.get(dt, "hurt me")
    what = {"kick": "kicked me", "shove": "shoved me", "butt": "drove the butt of a gun into me", "ram": "rammed me with their gun", "maul": "beat me with a gun"}.get(how, what)
    why = "%s %s" % (who, what)
    if attacker_id:
        m.feel("fear", fear, attacker_id, why, where, now)
        if anger > 0.08:
            m.feel("anger", anger, attacker_id, why, where, now)
        m.adjust(attacker_id, like=-0.15 - sev * 0.3, trust=-0.2 - sev * 0.3, fear=min(0.6, fear * 0.6))
    if count >= 3 and dt in ("shock", "whip", "neural", "blunt", "fist"):
        # it keeps coming and they can't stop it: despair and shame begin to set in
        m.feel("sadness", min(0.6, 0.08 * count * (1.3 - resilience)), attacker_id, "I can't make it stop", where, now)
    if dt in ("whip",) and mgr.privacy_of(n) in ("outdoors", "public"):
        m.feel("embarrassment", 0.25, attacker_id, "being whipped in front of everyone", where, now)
    # remembered: who, with what, where on them
    text = "%s %s - my %s" % (who, what, PART_WORD.get(part, "body")) if bare or how else "%s %s with %s - my %s" % (who, what, wname, PART_WORD.get(part, "body"))
    ev = res.get("events") or ()
    deep = AN.tells(ev, own=True)
    if deep:
        text += "; " + deep
    imp = min(1.0, 0.45 + sev * 0.5)
    try:
        m.remember(now, "assault", text, attacker_id, where, -0.6 - sev * 0.4, imp, tags=["violence", dt, "hurt"])
    except TypeError:
        pass
    # trauma (ai/trauma.py): it stays - nightmares, flashbacks at the sight of them, keeping away from them
    from . import trauma as TR
    kind = TRAUMA_KIND.get(dt, "hurt")
    tsev = min(0.5, sev * fk * 0.45 / resilience)
    if tsev > 0.01 and attacker_id:
        TR.add(n, kind, attacker_id, tsev, now, cue=wname)
    # conditioned fear of the weapon itself
    wa = res.get("warch")
    if wa:
        wf = n.d.setdefault("wfear", {})
        wf[wa] = round(min(1.0, float(wf.get(wa, 0.0)) + min(0.35, sev * fk * 0.5 / resilience)), 3)
        n.d["wfear_t"] = round(now, 1)
    # the cry, and a thought
    ck = _cry_kind(dt)
    inner = next((q for q in INNER if q[0] in ev), None) if deep else None
    if not n.body.unconscious and n.age >= 3 and (sev > 0.25 or inner or dt in ("shock", "whip", "neural")) and "death" not in ev:
        if not n.speech or inner or dt in ("shock", "neural"):
            mgr.say(n, random.choice(inner[1] if inner and random.random() < 0.8 else CRIES.get(ck, CRIES["beat"])))
    if inner and random.random() < 0.8:
        m.think(now, inner[2])
    elif random.random() < 0.6:
        m.think(now, random.choice(THOUGHTS.get(ck, THOUGHTS["beat"])).format(part=PART_WORD.get(part, "body")))


def tick_fear(n, now):
    """Conditioned fear of weapons fades slowly (by about half in four game days, faster with company)."""
    wf = n.d.get("wfear")
    if not isinstance(wf, dict) or not wf:
        return
    last = n.d.get("wfear_tk")
    n.d["wfear_tk"] = round(now, 1)
    if last is None:
        return
    dt = max(0.0, now - float(last))
    if dt <= 0:
        return
    f = 0.5 ** (dt / (4 * 1200.0))
    for k in list(wf):
        wf[k] = round(float(wf[k]) * f, 4)
        if wf[k] < 0.02:
            wf.pop(k, None)


def sees_weapon(mgr, n, holder_id, inst, aimed, now):
    """Someone with a weapon out, in view: fear as the weapon is (and as they are), a flinch if it is the kind that was used
    on them; curiosity at an exotic one carried peaceably."""
    if n.sleeping or n.body.unconscious or holder_id == n.id:
        return 0.0
    w = WG.spec(inst)
    thr = threat_seen(n, inst, aimed)
    m = n.mind
    courage = n.stats.get("courage", 0.5)
    seen = n.d.setdefault("wseen", {})
    key = "%s:%s" % (holder_id, (w or {}).get("id", inst.get("k") if isinstance(inst, dict) else "?"))
    last = seen.get(key, -1e9)
    if now - last < 25.0:
        return thr
    seen[key] = round(now, 1)
    if len(seen) > 16:
        for k in sorted(seen, key=lambda k: seen[k])[:len(seen) - 16]:
            seen.pop(k, None)
    desc = WG.describe(inst) if w else "a weapon"
    who = mgr.name_of(holder_id)
    wf = float((n.d.get("wfear") or {}).get((w or {}).get("a"), 0.0))
    if wf > 0.2:
        # the very thing: the body remembers before the mind does
        m.approach("fear", min(1.0, wf * 0.9 + (0.25 if aimed else 0.0)), 0.5, holder_id, "%s has %s - like the one that was used on me" % (who, desc),
                   None, now)
        m.approach("anxiety", min(1.0, wf * 0.7), 0.4, holder_id, "%s - not again" % desc, None, now)
        n.d["flinch_t"] = round(now, 1)
        m.think(now, random.choice(["Not that thing. Not again.", "Keep it away from me...", "My skin crawls just looking at it."]))
        return thr
    if aimed or thr > 0.5:
        # (those whose trade is weapons - a guard, a soldier, a hunter - are steadier at the sight of one)
        trade = 0.45 if n.profession in ("guard", "soldier") else 0.7 if n.profession in ("hunter", "gunsmith") else 1.0
        m.feel("fear", thr * (1.1 - courage * 0.6) * (0.6 if not aimed else 1.0) * trade, holder_id, "%s is pointing %s at me" % (who, desc)
               if aimed else "%s has %s out" % (who, desc), None, now)
    elif w and EXOTIC.get(w.get("f"), 0) > 0.3 and familiarity(n, w) < 0.2 and n.tags.get("curious", 0) > 0.3:
        m.feel("curiosity", 0.25, holder_id, "what is that thing %s is carrying?" % who, None, now)
    return thr


def flinching(n, now):
    """Within a moment of a conditioned flinch (the browser plays it)."""
    t = n.d.get("flinch_t")
    try:
        return t is not None and now - float(t) < 1.6
    except (TypeError, ValueError):
        return False


# --------------------------------------------------------------------------------------------- the brain's options
NONE = {}


def loot_target(mgr, n):
    """(score, item entity id, instance, reasons) of the most wanted weapon lying in view (on the ground: dropped, or by a
    body), or None.  Never while in danger, never a child's gun."""
    if n.age < 14 or n.sleeping or n.body.unconscious or n.d.get("collar") or n.d.get("display"):
        return None
    best = None
    now = mgr.now()
    held = [s for _, s in weapon_slots(n)]
    have = max([appeal(n, s, mgr, now=now) for s in held if WG.spec(s)] + [0.0])
    for pc in n.percepts:
        if pc.get("kind") != "item":
            continue
        inst = pc.get("item")
        if WG.spec(inst) is None:
            continue
        if math.dist(pc["pos"], n.pos) > 14 or getattr(n, "sp_not", NONE).get(WG.spec(inst)["id"], -1e9) > now:
            continue                                    # (nor one they have thought better of: ai/spoils.py)
        reasons = []
        a = appeal(n, inst, mgr, reasons, now)
        # someone with something as good already isn't going to bother, the honest leave others' things where they are
        a -= have * 0.6
        if pc.get("owner") and pc.get("owner") != n.id:
            a -= n.values.get("honesty", 0.5) * 0.45 * (0.4 if n.tags.get("greedy", 0) > 0.5 else 1.0)
        if a > 0.18 and (best is None or a > best[0]):
            best = (a, pc["id"], inst, reasons)
    return best
