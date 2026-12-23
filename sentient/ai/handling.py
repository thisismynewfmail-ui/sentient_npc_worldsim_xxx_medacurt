"""What people do with a weapon they are not using on anybody.

A weapon spends most of its life being carried about, looked at, cleaned, shown to a friend, fiddled with, misunderstood and
sold.  Which of that somebody does with theirs is them - how they carry it (carry), what they know of it (weaponmind.py
competence, gunpoint.py knows), what they feel about it (coolness, aversion), where they are and who is about:

  * come by it - picked up, bought, given - they look it over: whoever knows guns works the action, looks inside, sights along
    it; whoever knows blades weighs it, tries the edge; whoever has never seen the like turns it round and round, looks down the
    wrong end of it, shakes it by their ear, and gives up, or works it out - or has it go off in their hands;
  * at home of an evening they clean it, on a guard's round they check it, somebody with a new knife tosses it and catches it
    (mostly), somebody who is afraid practises until their arm aches, and is a little better for it;
  * they show it to a friend, who has their own taste (and their own memories of the last one held on them); they ask somebody
    who knows such things how it works, and are taught; what is no use to them, or what they will not have in the house, they
    hand on - to somebody who can use it, to a guard - or sell to the gunsmith, in whose window it then is;
  * a gun lying in the street is told of (a child never touches it: they run and tell somebody) and fetched;
  * a warning is louder with the action worked, a club slapped into a palm, a spear's butt struck on the ground, a prod let off;
    and when a fight is over it is held up, wiped, checked and filled again, or looked at with horror, as they are;
  * a shopkeeper has a piece of the stock in their hands between customers, and holds one up when you come to look.

A gun out in the street of a town is a guard's business: a word first, and only then their own drawn (at_ease, armed_stranger).

Doing is a string of such acts with one weapon (each with its word and what comes of it); it goes on by itself (tick), so an
action, a guard's pause on their round or a shopkeeper at the counter only have to start one.  An act is n.wact = [name, since,
how long, a number of its own], sent as "wa" (web/js/weapons/handling.js draws it); the way it is carried goes as "wc".
Nobody under fourteen has a hand in any of it (they get one of them into nobody's hands but a grown-up's), and the Hollow's castes
have their own ways.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..items import weapongen as WG
from . import actions as A
from . import gunpoint as GP
from . import gunpoint_lines as GL
from . import handling_lines as HL
from . import perception as P
from . import weaponmind as WM

GL.LINES.update(HL.LINES)

KIND = {"rifle": "long", "sniper": "long", "shotgun": "long", "blunderbuss": "long", "railgun": "long", "plasma": "long", "smg": "long", "minigun": "heavy",
        "projector": "heavy", "pistol": "pistol", "revolver": "pistol", "raygun": "pistol", "machete": "chop", "club": "club", "mace": "club", "baton": "club",
        "shockstick": "prod", "sword": "sword", "knife": "knife", "axe": "axe", "spear": "spear", "whip": "whip"}
GUNS = ("long", "pistol", "heavy")
EDGED = ("knife", "sword", "chop", "axe", "spear")
# what can be done with each kind (web/js/weapons/handling.js has the same names) and how long it takes (s)
_GUN = {"check": (1.9, 2.6), "sight": (2.6, 3.8), "admire": (2.8, 3.8), "puzzle": (4.6, 6.4), "polish": (5.0, 8.0), "show": (3.0, 4.0), "give": (2.3, 2.8),
        "jam": (1.6, 1.6), "dry": (1.1, 1.5), "rack": (0.7, 0.85), "aloft": (1.6, 2.2)}
_ARM = {"heft": (1.6, 2.2), "admire": (2.6, 3.6), "wipe": (2.4, 3.6), "point": (1.4, 1.9), "show": (3.0, 4.0), "give": (2.3, 2.8), "aloft": (1.6, 2.2),
        "puzzle": (3.4, 4.6), "practice": (2.4, 3.4)}
_EDGE = {**_ARM, "edge": (2.2, 3.0), "flourish": (1.3, 1.8), "toss": (1.3, 1.7), "palm": (1.8, 2.8)}
ACTS = {
    "long": {**_GUN, "breach": (2.2, 2.9)},
    "pistol": {**_GUN, "spin": (2.0, 2.6), "twirl": (1.3, 1.8), "blow": (1.3, 1.7)},
    "heavy": {k: v for k, v in _GUN.items() if k not in ("check", "sight", "admire")},
    "knife": _EDGE, "sword": _EDGE, "chop": _EDGE, "club": _EDGE, "axe": _EDGE,
    "spear": {**_EDGE, "stamp": (1.5, 2.0), "twirl": (1.5, 2.0)},
    "whip": {**{k: v for k, v in _ARM.items() if k != "wipe"}, "crack": (1.2, 1.5), "coil": (2.2, 3.0)},
    "prod": {**_EDGE, "crackle": (1.8, 2.4), "startle": (2.0, 2.4)},
}
UNIFORM = GP.UNIFORM
TRADE = ("gunsmith", "hunter", "soldier", "guard", "armorer")
# actions in which somebody may have a weapon out and mean nothing by it
EASY = ("handle", "showoff", "handover", "askabout", "tellof", "sellarm", "vend", "patrol", "pickup")


def kind_of(w):
    return KIND.get((w or {}).get("a"), "club")


def _T(n):
    return lambda *ks: GP.lean(n, *ks)


def _works(mgr, n, inst):
    """Is it something they can use - a gun they could fire, anything one simply hits with?"""
    w = WG.spec(inst)
    if kind_of(w) in GUNS:
        return WM.can_fire(n, inst, mgr)
    return GP.knows(mgr, n, w, w.get("a")) > 0.35


def mine(n, wid):
    """The weapon of that number among what they carry."""
    for s in n.inv.slots:
        w = WG.spec(s) if s else None
        if w is not None and w["id"] == wid:
            return s
    return None


# ================================================================== in the hand
def take_out(n, inst, loan=None):
    """Into their hand - looked at, not drawn on anybody (npcs.py draw_weapon is for that).  loan: the shop it belongs to."""
    n.held, n.hw, n.wdrawn, n.loan = inst["k"], inst, True, loan
    n.wact = None


def put_away(n):
    if getattr(n, "loan", None) is not None or getattr(n, "wdrawn", False):
        n.held, n.wdrawn = None, False
    if getattr(n, "loan", None) is not None:
        n.hw = None
    n.loan = n.wact = n.hd_over = None


def on_loan(mgr, n, inst):
    """Is that the shop's own, that they are minding: still on its shelves, and in their hand?"""
    if inst is not None and inst is getattr(n, "hd_over", None):
        return True                                     # (sold, and on its way across the counter: sold())
    key = getattr(n, "loan", None)
    st = mgr.s.economy.store(key) if key else None
    return st is not None and any(s is inst for s in st["inv"])


def act(mgr, n, name, secs=None, now=None, inst=None):
    """They do that with what is in their hand; how long it takes them (0: it cannot be done with such a thing)."""
    inst = inst if inst is not None else mgr._held_inst(n)
    w = WG.spec(inst)
    T = ACTS.get(kind_of(w), {}) if w is not None else {}
    if name not in T or not getattr(n, "wdrawn", False) or n.age < 14 or n.d.get("species"):
        return 0.0
    secs = float(secs or random.uniform(*T[name]))
    n.wact = [name, mgr.now() if now is None else now, secs, round(random.random(), 2)]
    return secs


def snap(n, now):
    """What the browser needs of it: [what, how long already, how long in all, its number]."""
    a = getattr(n, "wact", None)
    if a is None:
        return None
    t = now - a[1]
    if t > a[2]:
        n.wact = None
        return None
    return [a[0], round(max(0.0, t), 2), round(a[2], 2), a[3]]


def badness(comp):
    """0..1: how awkwardly somebody holds a gun they can hardly work."""
    return round(clamp(0.35 + 0.65 * (WM.CLUMSY - comp) / WM.CLUMSY), 2)


def carry(mgr, n, inst, k=None):
    """How they carry it when nothing is going on ("low", "port", "shoulder"...), and, after a stroke, how they aim it if that
    is not the ordinary way ("duel", "cant", "hip"): who they are, how well they know it, whether they are on duty with it."""
    w = WG.spec(inst)
    br = mgr.brains.get(n.id)
    cur = br.current.name if br is not None and br.current is not None else None
    uni = n.profession in UNIFORM
    duty = uni and cur in ("patrol", "investigate", "pursue", "brandish")
    k = WM.competence(n, inst, ctx=mgr) if k is None else k
    key = (w["id"], duty, int(k * 5))
    c = getattr(n, "wcarry", None)
    if c is not None and c[0] == key:
        return c[1]
    T, kd, a, prof = _T(n), kind_of(w), w["a"], n.profession
    good = k >= 0.55
    rough, show = T("rough", "rebellious", "punk"), T("flashy", "proud")
    land = 1.0 if prof in ("hunter", "farmer", "shepherd", "lumberjack", "explorer", "fisher") else 0.0
    aim = {}
    if kd == "long":
        o = {"low": 0.9 + 0.7 * good, "port": 0.25 + T("disciplined", "martial") * 0.7 + 0.7 * uni + 0.8 * duty, "shoulder": 0.3 + rough * 0.6 + show * 0.4 + land * 0.4,
             "cradle": 0.3 + T("gentle", "kind", "cautious") * 0.5 + land * 0.6 + (0.7 if k < WM.CLUMSY else 0.0), "trail": 0.2 + land * 0.5 + T("martial") * 0.2,
             "ground": 0.15 + (0.6 if n.age > 62 else 0.0) + T("lazy") * 0.4}
        if a == "smg":
            o = {x: o[x] for x in ("low", "port", "shoulder")}
        aim = {None: 1.0, "hip": (0.45 * rough + 0.25 * T("aggressive") + (0.3 if k < WM.CLUMSY else 0.0)) * (1.0 if a in ("shotgun", "blunderbuss", "smg") else 0.35) * (0.2 if uni else 1.0)}
    elif kd == "pistol":
        o = {"low": 0.8 + 0.7 * good, "sul": 0.1 + 0.9 * uni + T("disciplined") * 0.3 * good, "side": 0.9 + (0.4 if not good else 0.0), "high": 0.1 + show * 0.5 + T("impulsive") * 0.4}
        old = w.get("f") == "oldworld" and a == "pistol"
        aim = {None: 1.0, "duel": (1.4 if old else 0.1) + T("aristocratic", "elegant") * 0.9 + (0.5 if n.age > 60 else 0.0) - 0.6 * uni,
               "cant": (T("punk", "rebellious") * 0.8 + show * 0.25) * (1.0 if n.age < 38 and k < 0.62 and not uni else 0.0)}
    elif kd == "heavy":
        o = {"hang": 1.0}
    elif kd == "knife":
        o = {"side": 1.0, "reverse": T("menacing", "martial") * 0.8 + rough * 0.4 + 0.3 * good, "low": 0.2 + T("aggressive") * 0.7}
    elif kd == "sword":
        o = {"side": 0.9 + 0.3 * uni, "shoulder": 0.2 + rough * 0.6 + show * 0.5, "cane": T("aristocratic", "elegant") * 0.9 + (0.6 if n.age > 60 else 0.0) + T("calm") * 0.2}
    elif kd == "axe":
        o = {"across": 0.7 + 0.4 * good, "shoulder": 0.4 + (1.0 if prof == "lumberjack" else 0.0) + rough * 0.4, "side": 0.4}
    elif kd == "chop":
        o = {"side": 1.0, "shoulder": 0.3 + rough * 0.7}
    elif kd == "club":
        o = {"side": 0.9, "shoulder": 0.3 + rough * 0.7, "palm": 0.1 + T("aggressive", "menacing") * 0.8 + (0.5 if uni and a == "baton" else 0.0)}
    elif kd == "spear":
        o = {"stand": 1.0 + 0.5 * uni, "shoulder": 0.3 + land * 0.4 + rough * 0.3, "trail": 0.3 + 0.3 * good}
    elif kd == "prod":
        o = {"side": 1.0, "shoulder": 0.2 + rough * 0.4, "port": 0.25 + 0.7 * uni + (0.4 if prof in ("shepherd", "animal_trainer") else 0.0)}
    else:
        o = {"side": 1.0}
    pick = lambda d, tag: max(d, key=lambda x: d[x] * GP.steady(n, "c%s%s" % (tag, x)))
    s = pick(o, w["id"])
    m = pick(aim, "aim") if aim else None
    s = "%s/%s" % (s, m) if m and aim[m] > 0.3 else s
    n.wcarry = (key, s)
    return s


# ================================================================== what is said
def say(mgr, n, key, inst=None, now=None, also=(), force=False, loud=False, by=None, them=None, **f):
    """A word that goes with it, or nothing (one voice at a time: gunpoint.py speak has the same measure)."""
    now = mgr.now() if now is None else now
    GP._state(mgr)
    if not force and (n.speech or now - mgr.gp_said < 0.8 or now - getattr(n, "gp_spoke", -1e9) < 2.6):
        return False
    w = WG.spec(inst) if inst is not None else None
    if w is not None and GP.knows(mgr, n, w, w["a"]) < 0.4:
        f.setdefault("w", "this thing")
        f.setdefault("gun", "thing")                    # (they have no name for it)
    elif w is not None:
        noun = WG.ARCH.get(w["a"], {}).get("noun", "weapon")
        f.setdefault("w", WG.describe(inst))
        f.setdefault("gun", noun if noun.isupper() else noun.lower())
        f.setdefault("maker", WG.FACTIONS.get(w["f"], {}).get("name"))
        f.setdefault("mag", NUMBERS.get(int(w["st"].get("mag") or 0)))
    r = n.mind.rel.get(by) if by else None
    text = GL.line(n, key, r, also=also, town=mgr.town_name(n), who=mgr.name_of(by) if by else None, them=mgr.name_of(them) if them else None, **f)
    if not text:
        return False
    n.gp_spoke = mgr.gp_said = now
    (mgr.shout if loud else mgr.say)(n, text)
    return True


NUMBERS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 12: "twelve", 15: "fifteen", 20: "twenty",
           24: "two dozen", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 100: "a hundred"}


# ================================================================== a string of things done with it
class Doing:
    """One thing after another with one weapon: steps [(what, the key of what they say with it or None, what comes of it or
    None, how long or None)].  Begun with begin(), taken along by tick(); .on is False when it is over (away: and then it goes
    back where it was by itself, no action having the care of it)."""
    __slots__ = ("inst", "steps", "i", "until", "out", "on", "how", "away")

    def __init__(self, inst, steps, now, how=None, wait=0.0, away=False):
        self.inst, self.steps, self.i, self.out, self.on, self.how, self.away = inst, list(steps), -1, None, True, how, away
        self.until = now + wait

    def go(self, mgr, n, now):
        if not n.alive or n.body.unconscious or mgr._held_inst(n) is not self.inst or (n.d.get("kd") is not None):
            return False                                # (dropped, handed on, sold; or they are in no state for it)
        rl = getattr(n, "reload_until", None)
        if now < self.until or (rl is not None and now < rl):
            return True
        if self.out:
            what, self.out = self.out, None
            more = OUT[what](mgr, n, self, now)
            if mgr._held_inst(n) is not self.inst:
                return False
            if more:
                self.steps[self.i + 1:self.i + 1] = more
        while True:
            self.i += 1
            if self.i >= len(self.steps):
                return False
            st = tuple(self.steps[self.i]) + (None, None, None)
            if st[0] == "load":
                secs = mgr._start_reload(n, self.inst, WM.competence(n, self.inst, ctx=mgr), now)
            elif st[0] == "wait":
                secs = st[3] or 0.6
            else:
                secs = act(mgr, n, st[0], st[3], now, self.inst)
            if secs:
                break
        if st[1]:
            say(mgr, n, st[1], self.inst, now, price=getattr(n, "hd_price", None), force=self.how in ("pitch", "sell", "sold", "given"))
        self.until, self.out = now + secs + random.uniform(0.1, 0.45), st[2]
        return True


def begin(mgr, n, inst, steps, how=None, loan=None, away=False):
    """They take it out (if it is not in their hand) and set about it.  Nobody under fourteen does."""
    if n.age < 14:
        return None
    now = mgr.now()
    have = getattr(n, "wdrawn", False) and mgr._held_inst(n) is inst
    if not have:
        take_out(n, inst, loan)
    D = Doing(inst, steps, now, how, 0.15 if have else 0.85, away)
    if getattr(mgr, "hd_live", None) is None:
        mgr.hd_live = {}
    mgr.hd_live[n.id] = D
    return D


def tick(mgr, now):
    """Everybody who is at it, a step further (npcs.py, once a step)."""
    live = getattr(mgr, "hd_live", None)
    if not live:
        return
    for nid in list(live):
        n, D = mgr.active.get(nid), live[nid]
        try:
            if n is not None and not getattr(n, "reel", None) and D.go(mgr, n, now):
                continue
        except Exception:
            errors.report("the arsenal: a weapon looked over", who=nid)
        D.on = False
        if live.get(nid) is D:
            live.pop(nid, None)
            if n is not None:
                n.wact = None
                if D.away and mgr._held_inst(n) is D.inst and not isinstance(n.combat, str):
                    put_away(n)


def busy_with(mgr, n):
    D = (getattr(mgr, "hd_live", None) or {}).get(n.id)
    return D if D is not None and D.on else None


# ---- what comes of it: (mgr, n, the Doing, now) -> more steps, or None
def _solve(mgr, n, D, now):
    """Did they work it out?"""
    inst, w, T = D.inst, WG.spec(D.inst), _T(n)
    k = WM.competence(n, inst, ctx=mgr)
    tr = n.d.setdefault("wtry", {})
    tried = tr[w["id"]] = int(tr.get(w["id"], 0)) + 1
    while len(tr) > 12:
        tr.pop(next(iter(tr)))
    cpr = float(w["st"].get("cpr", 0.4))
    p = 0.06 + T("curious", "intellectual", "bookish") * 0.16 + max(0.0, n.stats.get("intelligence", 0.5) - 0.5) * 0.5 + k * 1.3 + min(0.2, 0.05 * tried) \
        + (0.25 if n.profession in ("tinkerer", "gunsmith") else 0.0) - max(0.0, cpr - 0.5) * 0.3
    what = WG.describe(inst)
    if random.random() < p:
        WM.learn(n, inst, 7.0 + 6.0 * cpr)
        GP.learn_of(n, w["a"], 0.7)
        n.mind.feel("pride", 0.35, None, "I worked out how %s works" % what, None, now)
        n.mind.remember(now, "learned", "I worked out how %s works" % what, None, [round(v) for v in n.pos], 0.35, 0.4, tags=["weapon"])
        say(mgr, n, "h_gotit", inst, now, force=True)
        return [("check", None, None), ("sight", None, None)] if kind_of(w) in GUNS and kind_of(w) != "heavy" else [("aloft" if kind_of(w) == "heavy" else "heft", None, None)]
    if kind_of(w) in GUNS and WM.rounds(inst) > 0 and random.random() < 0.1 + T("impulsive") * 0.08 and goes_off(mgr, n, inst, now):
        return None
    say(mgr, n, "h_giveup", inst, now, force=True)
    n.mind.feel("boredom", 0.1, None, "that thing makes no sense", None, now)
    return None


def discharge(mgr, n, inst, eye, to, now):
    """One round out of it that is meant for nobody: seen, heard, and felt by whoever it goes close by."""
    w = WG.spec(inst)
    st = w["st"]
    noise = float(st.get("noise", 1.0) or 0.0)
    mgr.s.app.broadcast({"t": "fx", "kind": "shot", "from": [round(v, 2) for v in eye], "to": to, "hit": False, "by": n.id, "tid": None, "w": w["id"],
                         "pc": w.get("pc"), "dt": st.get("dt"), "pel": int(st.get("pel", 1) or 1), "a": w["a"], "el": w.get("el"), "beam": bool(st.get("beam")),
                         "smoke": bool(st.get("smoke"))})
    mgr.hear_noise(n.pos, noise, "gunshot" if noise > 0.45 else "twang", n.id)
    if noise > 0.2:
        GP.shot(mgr, n.id, eye, to, None, now)


def goes_off(mgr, n, inst, now):
    """It goes off in their hands: at the ground, a few steps off, where nobody is.  (False: there was no such place, and it
    did not.)"""
    w = WG.spec(inst)
    folk = [o.pos for o in mgr.active.values() if o is not n and o.alive and math.dist(o.pos, n.pos) < 7.0] + [mgr.s.player.pos]
    for off in (0.0, 0.7, -0.7, 1.3, -1.3):
        yaw = n.yaw + off
        ux, uz = -math.sin(yaw), -math.cos(yaw)
        if not any(abs((p[0] - n.pos[0]) * uz - (p[2] - n.pos[2]) * ux) < 1.2 and -0.5 < (p[0] - n.pos[0]) * ux + (p[2] - n.pos[2]) * uz < 7.0 for p in folk):
            break
    else:
        return False
    n.yaw = yaw
    inst["ld"] = max(0, WM.rounds(inst) - 1)
    r = random.uniform(2.4, 4.0)
    eye = (n.pos[0] + ux * 0.5, n.pos[1] + 1.05, n.pos[2] + uz * 0.5)
    to = [round(n.pos[0] + ux * r, 2), round(n.pos[1] + 0.05, 2), round(n.pos[2] + uz * r, 2)]
    what = WG.describe(inst)
    discharge(mgr, n, inst, eye, to, now)
    WM.learn(n, inst, 3.0)
    GP.learn_of(n, w["a"], 0.6)
    GP.overlay(n, "jolt", 1.2, 0.6, now)
    n.mind.feel("surprise", 0.7, None, "%s went off in my hands" % what, None, now)
    n.mind.feel("fear", 0.3, None, "%s went off in my hands" % what, None, now)
    n.mind.remember(now, "accident", "%s went off in my hands. It could have killed somebody" % what.capitalize(), None, [round(v) for v in n.pos], -0.4, 0.6, tags=["weapon"])
    say(mgr, n, "h_oops", inst, now, force=True)
    if random.random() < 0.35:
        mgr._drop_held(n, "fumble")
    return True


def _zapped(mgr, n, D, now):
    GP.learn_of(n, "shockstick", 0.8)
    WM.learn(n, D.inst, 2.0)
    n.body.sense(random.choice(["l_hand", "r_hand"]), "pain", 0.3)
    n.mind.feel("surprise", 0.5, None, "it bit me", None, now)
    say(mgr, n, "h_startle", D.inst, now, force=True)
    GP.overlay(n, "jolt", 0.9, 0.4, now)
    return [("crackle", None, None)] if _T(n)("curious") > 0.5 else None


def _loaded(mgr, n, D, now):
    """Not full, and they have what goes in it."""
    w = WG.spec(D.inst)
    if (kind_of(w) in GUNS or w["a"] == "shockstick") and WM.rounds(D.inst) < int(w["st"].get("mag") or 1) and WM.ammo_for(n, D.inst) > 0 \
            and WM.competence(n, D.inst, ctx=mgr) >= WM.CAN_FIRE and not any(s[0] == "load" for s in D.steps[D.i + 1:]):
        return [("load", "h_load", None)]
    return None


def _cared(mgr, n, D, now):
    """Cleaned, oiled, sharpened: some of the wear out of it."""
    top = int(WG.spec(D.inst)["st"].get("dur") or 0)
    d = D.inst.get("d")
    if d is not None and top and d < top:
        D.inst["d"] = min(top, int(d + top * 0.03 + 1))
    n.mind.feel("contentment", 0.08, None, "my %s, cleaned and seen to" % WG.describe(D.inst, article=False), None, now)
    return None


def _learnt(mgr, n, D, now):
    """Practice."""
    WM.learn(n, D.inst, 1.6)
    n.body.energy = max(0.0, n.body.energy - 0.004)
    for k, v in (("fun", 0.02), ("purpose", 0.015)):
        n.mind.needs[k] = min(1.0, n.mind.needs[k] + v)
    return None


def _slip(mgr, n, D, now):
    """Thrown up in the air, it has to be caught."""
    k = WM.competence(n, D.inst, ctx=mgr)
    if random.random() < 0.02 + (1.0 - k) * 0.16 + min(0.4, n.body.bac * 4.0):
        n.hd_want = ("mine", WG.spec(D.inst)["id"], now + random.uniform(0.7, 1.4))
        mgr._drop_held(n, "fumble")
        n.mind.feel("shame", 0.12, None, "I dropped it", None, now)
        say(mgr, n, "h_slipped", D.inst, now, force=True)
    return None


OUT = {"solve": _solve, "zapped": _zapped, "loaded": _loaded, "cared": _cared, "learnt": _learnt, "slip": _slip}


# ---- which acts, for what reason
def breaks(w):
    """A gun that opens at the breech (web/js/weapons/guns.js breech has the same measure)."""
    return w["a"] == "shotgun" and (w.get("pt") or {}).get("mag") in (None, "", "none")


def plan(mgr, n, inst, how):
    """[(what, what they say, what comes of it, how long)]: what this person does with this weapon for that reason."""
    w = WG.spec(inst)
    a, kd, T = w["a"], kind_of(w), _T(n)
    gun = kd in GUNS
    k = WM.competence(n, inst, ctx=mgr)
    cool = WM.coolness(n, w)
    R = random.random
    look = "spin" if a == "revolver" else "breach" if breaks(w) else "check" if kd != "heavy" else "polish"
    if how not in ("counter", "pitch", "care") and not _works(mgr, n, inst):
        if kd == "prod":
            return [("puzzle", "h_puzzle", None), ("startle", None, "zapped", 2.2)]
        return ([("admire", None, None)] if cool > 0.5 and R() < 0.5 and kd != "heavy" else []) + [("puzzle", "h_puzzle", "solve")]
    if how == "care":
        if gun:
            return [(look, None, None), ("polish", "h_polish", "cared"), (look if R() < 0.5 or kd == "heavy" else "check", "h_check", "loaded")]
        first = {"prod": ("crackle", "h_crackle", None), "club": ("heft", None, None), "whip": ("coil", None, None)}.get(kd, ("edge", "h_edge", None))
        return [first, ("coil" if kd == "whip" else "wipe", "h_polish", "cared"), ("heft", None, "loaded")]
    if how == "practice":
        if kd == "whip":
            return [("crack", None, "learnt"), ("practice", "h_practice", "learnt"), ("crack", "h_practised", "learnt")]
        if kd == "heavy":
            return [("polish", None, "cared"), ("aloft", "h_practised", "learnt")]
        if gun:
            return [("sight", "h_sight", "learnt"), (look, None, None), ("sight", None, "learnt"), ("sight", "h_practised", "learnt")][:4 if R() < 0.5 else 3]
        o = [("practice", "h_practice", "learnt"), ("practice", None, "learnt"), ("practice", "h_practice", "learnt")][:random.choice([2, 3, 3])]
        return o + ([("twirl" if kd == "spear" else "flourish", None, None)] if k > 0.45 and kd not in ("prod", "axe") else []) + [("wait", "h_practised", None, 1.2)]
    if how == "fidget":
        o = {"pistol": [("spin", 1.0 if a == "revolver" else 0.0, None), ("twirl", (0.4 + T("flashy", "rebellious")) * (1.0 if k > 0.35 else 0.0), None), ("check", 0.5, "loaded"), ("sight", 0.3, None)],
             "long": [(look, 0.8, "loaded"), ("sight", 0.6, None), ("admire", cool, None)], "heavy": [("polish", 1.0, None)],
             "knife": [("toss", 1.0, "slip"), ("flourish", 0.7, None), ("edge", 0.4, None)], "sword": [("flourish", 0.9, None), ("edge", 0.5, None), ("heft", 0.4, None)],
             "chop": [("heft", 0.6, None), ("flourish", 0.6, None), ("edge", 0.5, None)], "club": [("palm", 1.0, None), ("toss", 0.4, "slip"), ("heft", 0.4, None)],
             "axe": [("heft", 0.7, None), ("edge", 0.6, None)], "spear": [("twirl", 0.7 * (1.0 if k > 0.35 else 0.0), None), ("heft", 0.5, None), ("edge", 0.4, None)],
             "whip": [("coil", 0.9, None), ("crack", 0.7, None)], "prod": [("crackle", 0.9, None), ("palm", 0.5, None)]}[kd]
        x, _, out = max(o, key=lambda q: q[1] * random.uniform(0.6, 1.4))
        s = (x, {"sight": "h_sight", "crackle": "h_crackle"}.get(x, "h_fidget"), out)
        return [s, (x, None, out)] if x in ("toss", "twirl", "flourish") and R() < 0.6 else [s]
    if how == "duty":
        if gun:
            return [(look, "h_check", "loaded")] + ([("sight", None, None)] if kd != "heavy" and R() < 0.5 else [])
        return [({"club": "palm", "prod": "crackle", "whip": "coil"}.get(kd, "heft"), None, "loaded" if kd == "prod" else None)]
    if how == "counter":
        o = [("polish" if gun else "coil" if kd == "whip" else "wipe", "h_counter", None), (look if gun else "heft", None, None), ("admire" if kd != "heavy" else "polish", "h_counter", None)]
        random.shuffle(o)
        return o[:random.choice([1, 2])]
    if how == "pitch":
        more = look if gun else {"whip": "crack", "prod": "crackle", "spear": "twirl", "club": "heft", "axe": "heft"}.get(kd, "flourish")
        return [("show", "h_pitch" if gun else "h_pitch_m", None), (more, None, None)]
    # come by it: found, bought, given, fetched, their own again
    word = {"bought": "h_bought", "given": "h_given", "fetched": "h_fetched", "own": None, "stolen": None, "liked": None, "dead": "sp_mine"}.get(how, "h_mine")
    if how == "own":
        return [("heft", None, None)] if not gun else [("check", None, None)] if kd != "heavy" else [("polish", None, None)]
    if gun:
        fill = "loaded" if how != "fetched" else None      # (somebody else's, only looked after: nobody puts their own rounds into that)
        if k < WM.CLUMSY:
            return [(look, "h_check_low", fill), ("sight", word, None)] if kd != "heavy" else [("polish", word, None)]
        o = [("admire", "h_admire", None)] if cool > 0.45 and kd != "heavy" else []
        o += [(look, word or "h_check", fill)] + ([("sight", "h_sight", None)] if kd != "heavy" and R() < 0.7 else [])
        return o + ([("twirl", None, None)] if kd == "pistol" and k > 0.4 and T("flashy", "rebellious") * R() > 0.3 else [])
    o = [("admire", "h_admire", None)] if cool > 0.45 else []
    o.append(("crackle", word or "h_crackle", None) if kd == "prod" else ("coil", word, None) if kd == "whip" else ("heft", word or "h_heft", None))
    if kd in EDGED and R() < 0.7:
        o.append(("edge", "h_edge", None))
    if k > 0.45 and kd not in ("axe", "prod") and R() < 0.5:
        o.append(({"whip": "crack", "spear": "twirl"}.get(kd, "flourish"), None, None))
    return o


# ================================================================== where, and before whom
def _open_way(mgr, n, want=3.0):
    """The way they would turn to have room for it and nobody in front of it: (heading, how far it is clear)."""
    x, y, z = n.pos[0], n.pos[1] + 1.2, n.pos[2]
    folk = [(o.pos[0] - x, o.pos[2] - z) for o in mgr.active.values() if o is not n and o.alive and abs(o.pos[0] - x) < 6 and abs(o.pos[2] - z) < 6]
    p = mgr.s.player.pos
    folk.append((p[0] - x, p[2] - z))
    best = None
    for i in range(10):
        yaw = n.yaw + (i // 2 + i % 2) * (0.63 if i % 2 else -0.63)
        ux, uz = -math.sin(yaw), -math.cos(yaw)
        r = 0.0
        for d in (1.0, 2.0, 3.0):
            if P.raycast_visibility(mgr.s.world, (x, y, z), (x + ux * d, y, z + uz * d)) < 0.5:
                break
            r = d
        crowd = sum(1.0 for dx, dz in folk if 0.2 < dx * ux + dz * uz < 6.0 and abs(dx * uz - dz * ux) < 0.9)
        v = min(r, want) - crowd * 2.5 - i * 0.12
        if best is None or v > best[0]:
            best = (v, yaw, r)
    return best[1], best[2]


def street(mgr, n):
    """Are they out in a town's streets with it?"""
    return mgr.privacy_of(n) == "outdoors" and mgr.s.townreg.town_at(n.pos[0], n.pos[2]) is not None


def at_ease(mgr, o, g=None):
    """Somebody who has a weapon out only to look at it, clean it, show it, sell it: a guard (g) has a word with them before
    anything else (told_off) - unless they have had it and it is still out, or it has gone off."""
    h = (getattr(mgr, "gp_h", None) or {}).get(o.id)
    if h is not None and mgr.now() - h.shot < 12.0:
        return False
    br = mgr.brains.get(o.id)
    cur = br.current if br is not None else None
    if g is not None and g.id in (getattr(cur, "other", None), getattr(cur, "who", None)):
        return True                                     # (it is them it is being handed to, or who has just put it in their hand)
    if getattr(cur, "stubborn", False):
        return False
    return busy_with(mgr, o) is not None or (cur is not None and cur.name in EASY)


def told_off(mgr, n, act_, now):
    """A guard who sees a gun out in the street says so.  True: it is put away."""
    st = getattr(act_, "law", None)
    if st is None:
        if now < getattr(act_, "law_t", 0.0) or n.profession in UNIFORM:
            return False
        act_.law_t = now + 0.7
        w = WG.spec(mgr._held_inst(n)) if n.held else None
        if w is None or kind_of(w) not in GUNS or not street(mgr, n):
            return False
        for o in mgr.active.values():
            if o.id == getattr(act_, "other", None):
                return False                            # (it is a guard they have come to with it)
            if o.profession in UNIFORM and o.age >= 18 and o is not n and math.dist(o.pos, n.pos) < 13.0 and GP._can(o) and GP._aware(o, n.id) > 0.5 and not GP._busy(mgr, o):
                r = o.mind.rel.get(n.id) or {}
                if r.get("kin") or r.get("like", 0.0) > 0.6:
                    continue
                act_.law = (o.id, now + random.uniform(1.4, 2.2))
                o.look, o.look_t = ("ent", n.id), now
                say(mgr, o, "h_ease", None, now, force=True, by=n.id)
                GP.overlay(o, "scold", 2.6, 0.1, now)
                return False
        return False
    if now < st[1] or getattr(act_, "stubborn", False):
        return False
    T = _T(n)
    n.look = ("ent", st[0])
    if T("rebellious", "rude", "proud", "aggressive") * 0.8 - T("lawful", "shy", "anxious", "gentle") * 0.6 + min(0.4, n.body.bac * 3.0) + random.uniform(-0.25, 0.25) > 0.4:
        act_.stubborn = True                            # (and now it is out against a guard's word: they are covered)
        say(mgr, n, "h_ease_no", None, now, force=True, by=st[0])
        g = mgr.active.get(st[0])
        if g is not None:
            g.mind.adjust(n.id, like=-0.06, trust=-0.08)
        return False
    say(mgr, n, "h_ease_ok", None, now, force=True, by=st[0])
    n.mind.feel("shame", 0.12, st[0], "told off in the street", None, now)
    return True


# ================================================================== by themselves
@A.register
class Handle(A.Action):
    """A weapon of their own taken out and seen to, for one reason or another (plan)."""
    name = "handle"
    label = "looking over a weapon"
    group = "leisure"
    LABEL = {"care": "cleaning a weapon", "practice": "practising with a weapon", "fidget": "toying with a weapon", "won": "catching their breath"}

    def start(self, npc, ctx):
        self.how = self.kw.get("how", "found")
        inst = mine(npc, self.kw.get("wid")) if npc.age >= 14 else None
        if inst is None or getattr(npc, "clinging", False):
            return False
        new = getattr(npc, "hd_new", None)
        if new is not None and new[0] == self.kw.get("wid"):
            npc.hd_new = None
        self.label = self.LABEL.get(self.how, "looking over a weapon") if _works(ctx, npc, inst) else "puzzling over a strange thing"
        self.yaw, room = _open_way(ctx, npc)
        steps = self.kw.get("steps") or plan(ctx, npc, inst, self.how)
        if room < 1.6:                                  # (no room to swing anything, or throw it about)
            gun = kind_of(WG.spec(inst)) in GUNS
            steps = [s for s in steps if s[0] not in ("practice", "flourish", "toss", "crack", "twirl", "sight")] or [("polish" if gun else "heft", None, None)]
        npc.vel[0] = npc.vel[2] = 0.0
        self.doing = begin(ctx, npc, inst, steps, self.how)
        self.mark(npc, ctx)
        return self.doing is not None

    @staticmethod
    def mark(npc, ctx):
        """They have done something with a weapon: not again for a while."""
        T = _T(npc)
        npc.d["hd_at"] = round(ctx.now() + random.uniform(120.0, 340.0) / (0.75 + T("martial", "aggressive", "flashy") * 0.8 + (0.7 if npc.profession in TRADE else 0.0)), 1)
        npc.hd_offer = None

    def step(self, npc, ctx, dt):
        self.t += dt
        if not self.doing.on or self.t > 60.0:
            return "done"
        if npc.mind.emotions.get("fear", 0.0) > (0.75 if self.how == "won" else 0.55) or isinstance(npc.combat, str):
            return "done"
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim, npc.pose = "idle", None
        GP._turn(npc, self.yaw, min(1.0, dt * 5.0))
        npc.look = ("yaw", npc.yaw)
        if told_off(ctx, npc, self, ctx.now()):
            return "done"
        npc.mind.needs["fun"] = min(1.0, npc.mind.needs["fun"] + dt * 0.003)
        return "run"

    def stop(self, npc, ctx):
        put_away(npc)
        super().stop(npc, ctx)


# ================================================================== with somebody else
@A.register
class Attend(A.Action):
    """Somebody has something to show them, or to say: they stop and look (called=True: they were walking off, and somebody has
    called after them - they turn round, and come back a few steps)."""
    name = "attend"
    label = "looking at what someone has"
    group = "social"
    interruptible = False                               # (a few seconds, and whatever else there is to do can wait; a blow cannot)

    def start(self, npc, ctx):
        self.who = self.kw.get("who")
        self.secs = float(self.kw.get("secs", 6.0))
        self.take = None                                # (when their hand comes out for it)
        self.called, self.turns, self.re = bool(self.kw.get("called")), random.uniform(0.7, 1.3), 0.0
        npc.vel[0] = npc.vel[2] = 0.0
        return bool(self.who)

    def step(self, npc, ctx, dt):
        self.t += dt
        p = ctx.entity_pos(self.who)
        d = math.dist(p, npc.pos) if p is not None else 99.0
        if self.t > self.secs or d > (14.0 if self.called else 5.0):
            return "done"
        npc.look = ("ent", self.who)
        if self.called and self.t > self.turns and d > 1.9:
            if self.mover is None and self.search is None and self.t > self.re:
                self.re = self.t + 1.5
                self.go(npc, ctx, (int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2]))), near=1.6, max_nodes=900)
            if self.move(npc, ctx, dt) == "moving":
                npc.anim = "walk"
                return "run"
        if self.mover is not None or self.search is not None:
            if self.mover is not None:
                self.mover.release_doors(ctx.world, npc)
            self.mover = self.search = None
        npc.vel[0] = npc.vel[2] = 0.0
        GP._turn(npc, math.atan2(-(p[0] - npc.pos[0]), -(p[2] - npc.pos[2])), min(1.0, dt * 7.0))
        npc.anim = "reach" if self.take is not None and self.take[0] <= self.t <= self.take[1] else "idle"
        return "run"


def _free(mgr, o, pressing=False):
    """In a state to be spoken to about it (pressing: also somebody on their way to a fire)."""
    br = mgr.brains.get(o.id)
    cur = br.current if br is not None else None
    if br is None or not GP._can(o) or o.sitting or getattr(o, "wp", None) is not None or getattr(o, "bout", None) is not None or mgr.engaged.get(o.id, 0) > mgr.now():
        return False
    if pressing and cur is not None and cur.name == "warm_up" and cur.phase != "do":
        return not o.d.get("collar") and not mgr.threat_of(o) and o.mind.emotions.get("fear", 0.0) <= 0.6
    if cur is not None and (not cur.interruptible or getattr(cur, "pinned", False) or cur.group in ("sleep", "safety", "combat", "hygiene") or cur.name == "attend" or cur.name in EASY[:6]
                            or (cur.name == "socialize" and cur.phase == "talk")):
        return False
    return not o.d.get("collar") and mgr.wont_stop_for_player(o) is None


class You:
    """The player, as far as somebody with something to show is concerned."""
    alive, sleeping, age, profession = True, False, 30, None

    def __init__(self, p):
        self.p, self.id, self.d, self.pos = p, p.id, {"first": p.name}, p.pos


def _whom(ctx, oid):
    p = ctx.s.player
    return You(p) if oid == p.id else ctx.active.get(oid)


class WithSomebody(A.Action):
    """Up to somebody, face to face, a weapon in hand; then one thing after another: beats() -> [(how long after, what)]."""
    group = "social"
    secs = 6.0
    gap = 1.75                                          # (how near they come)
    out = True                                          # (they have it in their hand for this)
    haste = False
    calls = None                                        # (what they call after somebody who is walking off; None: they let them go)
    at = doing = inst = other = None

    def start(self, npc, ctx):
        self.was, self.ov, self.lag, self.re, self.called = None, 0.0, 0.0, 0.0, False
        self.other = self.kw.get("other")
        self.inst = mine(npc, self.kw.get("wid")) if self.kw.get("wid") else None
        self.doing = self.at = None
        self.tries = 0
        o = _whom(ctx, self.other)
        if o is None or (self.out and self.inst is None) or npc.age < (14 if self.out else 4):
            return False
        if self.out:
            Handle.mark(npc, ctx)
        return self._after(npc, ctx, o)

    def _after(self, npc, ctx, o):
        p = o.pos
        return self.go(npc, ctx, (int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2]))), near=max(0.8, self.gap - 0.4), run=self.haste, max_nodes=1800)

    def step(self, npc, ctx, dt):
        self.t += dt
        o = _whom(ctx, self.other)
        now = ctx.now()
        if o is None or not o.alive or o.sleeping or isinstance(npc.combat, str) or npc.mind.emotions.get("fear", 0.0) > (0.8 if self.haste else 0.5):
            return "fail"
        d = math.hypot(o.pos[0] - npc.pos[0], o.pos[2] - npc.pos[2])
        you = isinstance(o, You)
        if self.phase == "go":
            r = self.move(npc, ctx, dt)
            if d < self.gap and abs(o.pos[1] - npc.pos[1]) < 1.2:
                if self.at is not None and ctx.brains[o.id].current is self.at:
                    self.at.called, self.at.secs = False, self.at.t + self.secs + 1.0           # (they have been waiting)
                elif not you:
                    self.at = Attend(who=npc.id, secs=self.secs + 1.0)
                    if not _free(ctx, o, bool(self.calls)) or not ctx.brains[o.id].switch(self.at, ctx):
                        self.at = None
                        return "fail"
                if not you:
                    if self.out:
                        GP._saw(o, (npc.id, WG.spec(self.inst)["id"]), now, 0.0)      # (it is being shown to them: no need to stop and stare)
                if self.mover:
                    self.mover.release_doors(ctx.world, npc)
                self.mover = self.search = None
                npc.vel[0] = npc.vel[2] = 0.0
                self.phase, self.t, self.i = "with", 0.0, 0
                if self.out:
                    self.doing = begin(ctx, npc, self.inst, [("wait", None, None, 40.0)], "with")
                self.plan = self.beats(npc, ctx, o)
            elif r in ("arrived", "stuck") or self.t > 22.0:
                self.tries += 1
                if self.tries > 3 or self.t > 22.0 or not self._after(npc, ctx, o):
                    return "fail"
            elif not self._catches_up(npc, ctx, o, d, dt, now, you):
                return "fail"
            return "run"
        if d > 4.0 or (self.doing is not None and not self.doing.on):
            return "done"
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim, npc.pose = "idle", None
        GP._turn(npc, math.atan2(-(o.pos[0] - npc.pos[0]), -(o.pos[2] - npc.pos[2])), min(1.0, dt * 7.0))
        npc.look = ("ent", self.other)
        if self.out and told_off(ctx, npc, self, now):
            return "done"
        while self.i < len(self.plan) and self.t >= self.plan[self.i][0]:
            b = self.plan[self.i][1]
            self.i += 1
            if b(npc, ctx, o, now) is False:
                return "done"
        return "done" if self.t >= self.secs else "run"

    def _catches_up(self, npc, ctx, o, d, dt, now, you):
        """The other one is on their way somewhere: the way to them thought over again, a brisker step - and a word after them, or
        it isn't worth it.  False: they let them go."""
        p = o.pos
        if self.was is not None and dt > 0.0:
            self.ov += (min(math.hypot(p[0] - self.was[0], p[2] - self.was[1]) / dt, 6.0) - self.ov) * min(1.0, dt * 4.0)
        self.was = (p[0], p[2])
        if self.ov > 0.6:
            self.lag += dt
        if self.mover is not None and not self.haste:
            self.mover.speed = npc.walk_speed() * (1.5 if self.ov > 0.6 and self.lag > 0.5 and d > self.gap + 0.4 else 1.0)
        if now >= self.re and self.goal and math.hypot(p[0] - self.goal[0] - 0.5, p[2] - self.goal[2] - 0.5) > 1.6:
            self.re = now + 0.9
            self._after(npc, ctx, o)
        if self.calls is None:
            return self.lag < 5.0
        if not self.called and d < 11.0 and (self.lag > 0.9 or self.t > 7.0):
            self.called = True
            say(ctx, npc, self.calls, self.inst, now, force=True, by=o.id)
            if not you and _free(ctx, o, True):
                self.at = Attend(who=npc.id, secs=9.0, called=True)
                if not ctx.brains[o.id].switch(self.at, ctx):
                    self.at = None
        return True

    def beats(self, npc, ctx, o):
        return []

    def stop(self, npc, ctx):
        put_away(npc)
        if self.at is not None:
            self.at.secs = min(self.at.secs, self.at.t + 0.7)
        super().stop(npc, ctx)


def opinion(mgr, o, n, inst):
    """What somebody makes of a weapon another shows them: 'feared', 'odd', 'like', 'meh', 'dislike'."""
    w = WG.spec(inst)
    if float((o.d.get("wfear") or {}).get(w["a"], 0.0)) > 0.22:
        return "feared"
    if GP.knows(mgr, o, w, w["a"]) < 0.35:
        return "odd"
    v = WM.coolness(o, w) * 1.1 + (0.3 if o.profession in TRADE else 0.0) + ((o.mind.rel.get(n.id) or {}).get("like", 0.0) - 0.2) * 0.35 - max(0.0, WM.aversion(o)) * 0.9 \
        + (GP.steady(o, "op" + str(w["id"])) - 1.0) * 0.5
    return "like" if v > 0.42 else "dislike" if v < 0.0 else "meh"


# how it looks on them: (pose, seconds, face)
SEEN = {"feared": ("wary", 2.6, ("scared", 0.6)), "odd": ("wonder", 3.2, ("curious", 0.8)), "like": ("admire", 3.0, ("happy", 0.7)), "meh": (None, 0, None),
        "dislike": ("disapprove", 2.8, ("disgusted", 0.4))}


@A.register
class ShowOff(WithSomebody):
    """Look what I've got."""
    name = "showoff"
    label = "showing off a weapon"
    secs = 8.6

    def beats(self, npc, ctx, o):
        kd = kind_of(WG.spec(self.inst))
        k = WM.competence(npc, self.inst, ctx=ctx)
        encore = {"pistol": "twirl" if k > 0.35 else "check", "long": "check", "heavy": "aloft", "spear": "twirl", "whip": "crack", "prod": "crackle", "axe": "heft", "club": "palm"}.get(kd, "flourish")
        what = WG.describe(self.inst, article=False)
        you = isinstance(o, You)

        def show(n, mgr, o, now):
            act(mgr, n, "show", 3.8, now, self.inst)
            say(mgr, n, "h_show", self.inst, now, force=True, by=o.id)

        def answer(n, mgr, o, now):
            if you:
                # (nobody answers for the player: whether they are looking at it says enough)
                p = o.p
                dx, dz = n.pos[0] - p.pos[0], n.pos[2] - p.pos[2]
                L = math.hypot(dx, dz) or 1.0
                self.kind = "like" if (-math.sin(p.yaw) * dx - math.cos(p.yaw) * dz) / L > 0.8 else "dislike"
                return
            v = self.kind = opinion(mgr, o, n, self.inst)
            pose, secs, face = SEEN[v]
            if pose:
                GP.overlay(o, pose, secs, 0.45 if v == "feared" else 0.1, now)
                o.gp_face = (face, now + secs)
            say(mgr, o, "h_" + v, self.inst, now, force=True, by=n.id)
            GP.learn_of(o, WG.spec(self.inst)["a"], 0.4)
            if v == "like":
                n.mind.adjust(o.id, like=0.04)
                o.mind.adjust(n.id, like=0.03)
            elif v in ("dislike", "feared"):
                o.mind.adjust(n.id, like=-0.02 if v == "dislike" else -0.05, trust=-0.02 if v == "dislike" else -0.06)
                if v == "feared":
                    o.mind.feel("fear", 0.35, n.id, "%s with %s, right there" % (n.d["first"], WG.describe(self.inst)), None, now)
            o.mind.remember(now, "shown", "%s showed me %s" % (n.d["first"], WG.describe(self.inst)), n.id, [round(x) for x in o.pos],
                            {"like": 0.25, "feared": -0.35, "dislike": -0.1}.get(v, 0.05), 0.25, tags=["weapon"])

        def back(n, mgr, o, now):
            v = self.kind
            say(mgr, n, "h_pleased" if v == "like" else "h_hurt" if v in ("dislike", "feared") else "h_fidget", self.inst, now, force=v != "meh", by=o.id)
            if v == "like":
                for e in ("joy", "pride"):
                    n.mind.feel(e, 0.3, o.id, "%s liked my %s" % (o.d["first"], what), None, now)
            elif v in ("dislike", "feared"):
                n.mind.feel("sadness", 0.12, o.id, "%s didn't care for my %s" % (o.d["first"], what), None, now)
            for q in (n, o):
                if not isinstance(q, You):
                    q.mind.needs["social"] = min(1.0, q.mind.needs["social"] + 0.08)
            if v in ("dislike", "feared"):
                return False                            # (away with it)
            if v == "like":
                act(mgr, n, encore, None, now, self.inst)
        self.kind = "meh"
        return [(0.9, show), (2.6 + random.uniform(0.0, 0.5), answer), (5.6, back)]


@A.register
class AskAbout(WithSomebody):
    """You know about these things. How does this work?"""
    name = "askabout"
    label = "asking about a weapon"
    secs = 9.0
    gap = 1.55

    def beats(self, npc, ctx, o):
        w = WG.spec(self.inst)
        self.knew = False

        def ask(n, mgr, o, now):
            act(mgr, n, "show", 3.4, now, self.inst)
            say(mgr, n, "h_ask", self.inst, now, force=True, by=o.id)

        def answer(n, mgr, o, now):
            self.knew = WM.competence(o, self.inst, ctx=mgr) >= 0.3
            say(mgr, o, "h_teach" if self.knew else "h_teach_no", self.inst, now, force=True, by=n.id)
            GP.overlay(o, "point" if self.knew else "wonder", 2.8, 0.05, now)

        def lesson(n, mgr, o, now):
            if not self.knew:
                tr = n.d.setdefault("wtry", {})
                tr[w["id"]] = int(tr.get(w["id"], 0)) + 1
                return False
            act(mgr, n, "check" if kind_of(w) in GUNS else "heft", 2.4, now, self.inst)
            WM.learn(n, self.inst, 9.0)
            GP.learn_of(n, w["a"], 0.8)
            say(mgr, n, "h_ah", self.inst, now, force=True, by=o.id)
            for q, p in ((n, o), (o, n)):
                q.mind.adjust(p.id, like=0.05, trust=0.05)
                q.mind.needs["social"] = min(1.0, q.mind.needs["social"] + 0.08)
            n.mind.remember(now, "learned", "%s showed me how %s works" % (o.d["first"], WG.describe(self.inst)), o.id, [round(x) for x in n.pos], 0.35, 0.4, tags=["weapon"])
        return [(0.9, ask), (3.0, answer), (6.0, lesson)]


def pass_on(mgr, a, b, inst, how, now):
    """From one to the other, with what goes in it (if nothing else they have takes that)."""
    w = WG.spec(inst)
    i = next((i for i, s in enumerate(a.inv.slots) if s is inst), None)
    if i is None or None not in b.inv.slots or b.age < 18:
        return False
    am = w["st"].get("ammo")
    part = a.inv.take_slot(i, 1)
    if part is None:
        return False
    if b.inv.add(part) is not None:
        a.inv.add(part)
        return False
    if am and not any((WG.spec(s) or {}).get("st", {}).get("ammo") == am for s in a.inv.slots if s):
        for j, s in enumerate(a.inv.slots):
            if s and s.get("k") == am:
                left = b.inv.add(a.inv.take_slot(j, s["n"]))
                if left is not None:
                    a.inv.add(left)
                    break
    put_away(a)
    a.hw = None
    kept = (getattr(mgr, "law_kept", None) or {}).get(w["id"])
    if kept is not None:
        kept["by"] = b.id                               # (somebody else has it in keeping now)
    got = mine(b, w["id"])
    if got is not None:
        take_out(b, got)                                # (out of one hand into the other)
        received(mgr, b, got, how, a.id, now)
    return True


@A.register
class HandOver(WithSomebody):
    """It is no use to them, or they won't have it: somebody else's now."""
    name = "handover"
    label = "handing something over"
    secs = 7.0
    gap = 1.3
    calls = "h_wait"

    def beats(self, npc, ctx, o):
        what = WG.describe(self.inst)
        law = o.profession in UNIFORM
        self.yes = False

        def offer(n, mgr, o, now):
            act(mgr, n, "give", 3.6, now, self.inst)
            say(mgr, n, "h_offer_law" if law and self.kw.get("found") else "h_offer", self.inst, now, force=True, by=o.id)

        def take(n, mgr, o, now):
            self.yes = o.age >= 18 and None in o.inv.slots and (law or WM.appeal(o, self.inst, mgr, now=now) > 0.02
                                                                or (o.mind.rel.get(n.id) or {}).get("like", 0.0) > 0.45 and WM.aversion(o) < 0.4)
            say(mgr, o, "h_take" if self.yes else "h_no_take", self.inst, now, force=True, by=n.id)
            if self.yes:
                self.at.take = (self.at.t, self.at.t + 1.4)
            else:
                GP.overlay(o, "disapprove", 2.2, 0.1, now)

        def over(n, mgr, o, now):
            if not self.yes or not pass_on(mgr, n, o, self.inst, "given", now):
                return False
            for q, p, t in ((n, o, "I gave %s %s" % (o.d["first"], what)), (o, n, "%s gave me %s" % (n.d["first"], what))):
                q.mind.adjust(p.id, like=0.05, trust=0.07)
                q.mind.remember(now, "gave" if q is n else "given", t, p.id, [round(x) for x in q.pos], 0.25, 0.4, tags=["weapon"])
            n.mind.feel("relief", 0.3, o.id, "it's out of my hands", None, now)
            return False
        return [(0.9, offer), (2.5, take), (3.4, over)]


@A.register
class TellOf(WithSomebody):
    """There's one lying over there! - to somebody who will see to it."""
    name = "tellof"
    label = "telling somebody what they saw"
    secs = 4.6
    out = False

    def start(self, npc, ctx):
        self.haste = npc.age < 14
        return super().start(npc, ctx)

    def beats(self, npc, ctx, o):
        eid = self.kw.get("item")
        it = ctx.s.entities.items.get(eid)
        if it is None:
            return []

        def tell(n, mgr, o, now):
            _told(n)[eid] = now
            say(mgr, n, "h_tell", it.item, now, force=True, by=o.id)
            GP.overlay(n, "point", 2.6, 0.3, now)
            n.look = ("pos", tuple(it.pos))

        def told(n, mgr, o, now):
            r = o.mind.rel.get(n.id) or {}
            say(mgr, o, "h_told_child" if n.age < 14 else "h_told", it.item, now, force=True, by=n.id)
            if o.age >= 18:
                o.hd_want = ("fetch", eid, now + 1.2)
            n.mind.adjust(o.id, trust=0.05)
            if n.age < 14:
                n.mind.feel("relief", 0.4, o.id, "%s will see to it" % o.d["first"], None, now)
                n.mind.feel("pride", 0.2 if r.get("kin") else 0.1, o.id, "I did the right thing", None, now)
            o.mind.remember(now, "told", "%s told me there was %s lying about" % (n.d["first"], WG.describe(it.item)), n.id, [round(x) for x in it.pos], -0.1, 0.4, tags=["weapon"])
        return [(0.35, tell), (2.0, told)]


@A.register
class SellArm(A.AtAnchor):
    """To the gunsmith (or the pawnshop) with something they have no use for."""
    name = "sellarm"
    label = "selling a weapon"
    group = "shop"
    dur = (6.5, 8.5)

    def anchor_target(self, npc, ctx):
        a = self.kw.get("anchor")
        self.inst = mine(npc, self.kw.get("wid"))
        self.doing = None
        if self.inst is None or npc.age < 18:
            return None
        Handle.mark(npc, ctx)
        if a and a.get("c"):
            a = dict(a)
            a["s"] = a["c"]
        return a

    def perform(self, npc, ctx, dt):
        now = ctx.now()
        npc.anim, npc.pose = "idle", None
        key = self.kw.get("building")
        if self.doing is None:
            self.doing = begin(ctx, npc, self.inst, [("show", "h_sell", None, 4.0), ("wait", None, None, 30.0)], "sell")
            self.said = False
        st = ctx.s.economy.store(key)
        v = ctx.active.get(ctx.vendors.get(key))
        if v is not None and not self.said and self.t > 3.0 and st is not None and GP._can(v):
            self.said = True
            pay = ctx.s.economy.price(st["tid"], self.inst) * (0.35 if st["type"] == "pawnshop" else 0.5)
            say(ctx, v, "h_buying" if st["cash"] >= pay else "h_not_buying", self.inst, now, force=True, by=npc.id, price="%d coins" % round(pay))
            GP.overlay(v, "wonder" if st["cash"] >= pay else "disapprove", 2.4, 0.05, now)
        if self.t < self.d:
            return "run"
        i = next((i for i, s in enumerate(npc.inv.slots) if s is self.inst), None)
        got = ctx.s.economy.npc_sell(npc, key, i) if i is not None else 0.0
        put_away(npc)
        if not got:
            return "fail"
        npc.hw = None
        what = WG.describe(self.inst)
        say(ctx, npc, "h_sold", None, now, force=True)
        npc.mind.feel("contentment", 0.15, None, "%.0f coins for something I had no use for" % got, None, now)
        npc.mind.remember(now, "sold", "I sold %s for %.0f coins" % (what, got), None, [round(v) for v in npc.pos], 0.15, 0.3, tags=["weapon", "money"])
        return "done"

    def stop(self, npc, ctx):
        put_away(npc)
        super().stop(npc, ctx)


# ================================================================== what they have in mind to do with one (ai/brain.py)
def received(mgr, n, inst, how, by, now):
    """A weapon has come to them (picked up, bought, given): they look at it as soon as they have a moment."""
    w = WG.spec(inst)
    if w is None or n.age < 14 or how == "back":        # (their own again, out of a guard's hand, in the street: that goes on their belt)
        return
    n.hd_new = (w["id"], now, how, by)
    if how != "stolen":
        n.hd_want = ("look", w["id"], now, how)


def candidates(mgr, n, add, sch, fear):
    """What they might do with a weapon now.  Called every time they think: next to nothing unless it has been a while."""
    now = mgr.now()
    g = getattr(n, "gp", None)
    if n.sleeping or fear > 0.4 or n.d.get("species") or n.d.get("collar") or isinstance(n.combat, str) or (g is not None and g.resp):
        return
    _lying(mgr, n, add, now)
    if n.age < 14:
        return
    if getattr(mgr, "law_kept", None):
        from . import law as LAW
        LAW.returns(mgr, n, add, now)
    new = getattr(n, "hd_new", None)
    if new is not None:
        if now - new[1] > 90.0 or mine(n, new[0]) is None:
            n.hd_new = None
        elif now > new[1] + (2.0 if new[2] != "stolen" else 25.0):
            add(1.25, Handle, "Let's have a look at it", wid=new[0], how=new[2])
    t = n.d.get("hd_at")
    if t is None or t > now + 1500.0:
        n.d["hd_at"] = round(now + random.uniform(15.0, 380.0), 1)
        return
    if now < t or sch["night"] or n.id in mgr.convos or any(c.get("with") == n.id for c in mgr.convos.values()):
        return                                          # (nor in the middle of a conversation)
    o = getattr(n, "hd_offer", None)
    if o is not None and now > o[4]:                    # (the moment for that has passed)
        n.hd_offer = None
        n.d["hd_at"] = round(now + random.uniform(40.0, 120.0), 1)
        return
    if o is None:
        o = n.hd_offer = _idea(mgr, n, sch, now)
        if o is None:
            n.d["hd_at"] = round(now + random.uniform(50.0, 160.0), 1)
            return
    if o[3].get("other"):
        q = _whom(mgr, o[3]["other"])
        if q is None or math.dist(q.pos, n.pos) > 18.0:
            return
    add(o[0], o[1], o[2], **o[3])


def _company(mgr, n):
    """The people they can see: [(distance, person, how they get on)]."""
    out = []
    for pc in n.percepts:
        if pc.get("kind") == "person" and pc.get("dist", 99) < 15.0:
            o = mgr.active.get(pc["id"])
            if o is not None and o.alive and not o.sleeping:
                out.append((pc["dist"], o, n.mind.rel.get(o.id) or {}))
    return out


def _idea(mgr, n, sch, now):
    """(score, action, the thought, its arguments, good until): something this person would do with a weapon, here and now."""
    arms = [s for _, s in WM.weapon_slots(n) if WG.spec(s) is not None]
    if not arms:
        return None
    T, prof = _T(n), n.profession
    uni = prof in UNIFORM
    odd = [s for s in arms if not _works(mgr, n, s)]
    good = [s for s in arms if not any(s is x for x in odd)]
    where = mgr.location_kind(n)
    out = street(mgr, n)
    folk = _company(mgr, n)
    near = sum(1 for d, _, _ in folk if d < 4.0)
    loud = T("flashy", "rebellious", "rough", "aggressive")
    opts = []

    def opt(w, cls, thought, **kw):
        if w > 0.05:
            opts.append((w, cls, thought, kw))
    if good:
        s = max(good, key=lambda s: WM.coolness(n, WG.spec(s)) * 0.6 + WM.competence(n, s, ctx=mgr) * 0.7 + random.uniform(0.0, 0.3))
        w = WG.spec(s)
        kd, wid, k, cool, name = kind_of(w), w["id"], WM.competence(n, s, ctx=mgr), WM.coolness(n, w), WG.describe(s, article=False)
        gun = kd in GUNS
        seemly = 1.0 if not (out and gun) else 0.8 if uni else 0.08 + loud * 0.45      # (one doesn't, in the street)
        worn = 1.0 - min(1.0, float(s.get("d") or 1) / max(1.0, float(w["st"].get("dur") or 1)))
        opt((0.3 + T("disciplined", "serious") * 0.45 + n.tags.get("neat", 0) * 0.4 + (0.35 if prof in TRADE else 0.0) + worn * 0.6) * (1.0 if where in ("home", "work") else 0.7 if not out else 0.15),
            Handle, "I should clean my %s" % name, wid=wid, how="care")
        if n.age < 76 and n.body.energy > 0.3 and n.body.health() > 0.6 and near == 0 and not (gun and where == "home"):
            opt((0.12 + T("martial", "disciplined") * 0.5 + (0.35 if uni or prof == "hunter" else 0.0) + WM.protection_need(n) * 0.6 * (1.0 - k)) * seemly, Handle, "A little practice won't hurt", wid=wid, how="practice")
        opt((0.2 + T("impulsive", "flashy", "cheerful") * 0.4 + n.mind.emotions.get("boredom", 0.0) * 0.6) * seemly, Handle, "My hands want something to do", wid=wid, how="fidget")
        opt(cool * 0.7 * seemly, Handle, "I do like this %s" % name, wid=wid, how="liked")
        pals = [(d, o, o.d["first"]) for d, o, r in folk if o.age >= 14 and (r.get("like", 0.0) > 0.12 or r.get("kin")) and _free(mgr, o)]
        p = mgr.s.player
        r = n.mind.rel.get(p.id) or {}
        if r.get("like", 0.0) > 0.25 and any(pc["id"] == p.id and pc.get("dist", 99) < 10.0 for pc in n.percepts if pc.get("kind") == "person") and not p.sleeping:
            pals.append((math.dist(p.pos, n.pos), You(p), p.name))
        if pals:
            d, o, first = min(pals, key=lambda q: q[0] * random.uniform(0.6, 1.4))
            opt((0.3 + T("outgoing", "flashy", "proud") * 0.9 + cool * 0.7 - T("shy", "loner") * 0.4) * (0.7 if out and gun and not uni else 1.0), ShowOff, "%s has to see this" % first, wid=wid, other=o.id)
    law = next((o for d, o, r in folk if o.profession in UNIFORM and o is not n and _free(mgr, o)), None)
    if odd:
        s = random.choice(odd)
        w = WG.spec(s)
        wid, cool = w["id"], WM.coolness(n, w)
        tried = int((n.d.get("wtry") or {}).get(wid, 0))
        opt((0.5 + T("curious", "intellectual") * 0.8 + cool * 0.4) / (1.0 + tried * 0.6), Handle, "What is this thing, anyway?", wid=wid, how="liked")
        wise = max(((WM.competence(o, s, ctx=mgr), o.id, o) for d, o, r in folk if o.age >= 18 and r.get("like", 0.0) > -0.1 and _free(mgr, o)), default=None)
        if wise is not None:
            first = wise[2].d["first"]
            opt((0.25 + 0.3 * min(2, tried) + T("curious", "outgoing") * 0.3 - T("shy") * 0.2) * (0.3 + wise[0] * 1.6), AskAbout, "%s might know what this is" % first, wid=wid, other=wise[1])
            if wise[0] > WM.CLUMSY and cool < 0.45:
                opt(0.1 + 0.25 * min(3, tried) + T("kind", "community") * 0.3 - T("greedy") * 0.5, HandOver, "%s would have more use for it" % first, wid=wid, other=wise[1])
    av = WM.aversion(n)
    if law is not None and not uni and av > 0.25:
        opt(av * 1.3, HandOver, "I don't want this. %s can have it" % law.d["first"], wid=WG.spec(max(arms, key=WG.threat))["id"], other=law.id, found=True)
    # what they can't use, or have too many of: money, at the gunsmith's
    spare = odd[0] if odd else min(good, key=lambda s: WM.coolness(n, WG.spec(s)) + WM.competence(n, s, ctx=mgr)) if len(good) > 1 else good[0] if av > 0.3 else None
    if spare is not None and n.age >= 18 and not uni and not spare.get("fav") and not (sch["working"] and prof):
        v = mgr.find_vendor(n, "weapon")
        if v is not None:
            opt(0.15 + T("greedy") * 0.6 + (0.35 if n.wallet < 40.0 else 0.0) + max(0.0, av) * 0.5 + (0.25 if odd else 0.0) - WM.coolness(n, WG.spec(spare)) * 0.4, SellArm, "Somebody will pay for this",
                wid=WG.spec(spare)["id"], building=v[0], anchor=v[1])
    if not opts:
        return None
    r = random.random() * sum(o[0] for o in opts)
    for o in opts:
        r -= o[0]
        if r <= 0:
            break
    return (0.62 + 0.3 * min(1.0, o[0]) + (0.1 if sch["evening"] else 0.0), o[1], o[2], o[3], now + 40.0)


def _told(n):
    r = getattr(n, "hd_told", None)
    if r is None:
        r = n.hd_told = {}
    while len(r) > 8:
        r.pop(next(iter(r)))
    return r


def _lying(mgr, n, add, now):
    """A weapon on the ground that is not theirs to want: a guard takes it in; whoever will not touch one tells somebody who
    will; a child stops short of it, and runs to tell."""
    kid, uni = n.age < 14, n.profession in UNIFORM and n.age >= 18
    if n.age < 4 or not (kid or uni or (n.age >= 16 and WM.aversion(n) > 0.2 and max(_T(n)("lawful"), _T(n)("community") * 0.8, _T(n)("kind") * 0.7) > 0.3)):
        return
    for pc in n.percepts:
        inst = pc.get("item") if pc.get("kind") == "item" else None
        w = WG.spec(inst)
        if w is None or math.dist(pc["pos"], n.pos) > 12.0 or pc.get("owner") == n.id:
            continue
        eid = pc["id"]
        if uni:
            o = mgr.entity_pos(pc["owner"]) if pc.get("owner") and mgr.entity_alive(pc["owner"]) else None      # (still there: they will see to it themselves)
            if mgr.s.townreg.town_at(pc["pos"][0], pc["pos"][2]) is not None and (o is None or math.dist(o, pc["pos"]) > 6.0):
                from . import spoils as SP
                e = mgr.s.entities.items.get(eid)
                v = SP.body_by(mgr, e) if e is not None and hasattr(mgr, "gp_h") else None
                if v is not None:                       # (beside somebody dead: not as one picks up a hat - ai/spoils.py)
                    add(1.05, SP.FromTheDead, "That can't be left lying about", item=eid, body=v.id, qualm=0.0)
                    return
                n.hd_fetch = eid
                add(1.05, A.PickUp, "That can't be left lying about", item=eid)
                return
            continue
        if now - _told(n).get(eid, -1e9) < 600.0:
            continue
        if kid:
            if GP._saw(n, ("lying", eid), now, 600.0):
                GP.overlay(n, "wonder", 2.6, 0.3, now)
                say(mgr, n, "h_kid_no", inst, now)
            o = _grown(mgr, n)
        else:
            if kind_of(w) not in GUNS:
                continue
            o = next((o for d, o, r in _company(mgr, n) if o.profession in UNIFORM and _free(mgr, o)), None)
        if o is not None:
            add(1.15 if kid else 0.85, TellOf, "I have to tell somebody" if kid else "Someone should pick that up", other=o.id, item=eid)
        return


def _grown(mgr, n):
    """A grown-up for a child to run to: their own first, a guard, anybody they know, anybody."""
    fam = n.d.get("family") or {}
    own = {x for x in (fam.get("mother"), fam.get("father")) if x} | set(fam.get("parents") or ())
    best = None
    for o in mgr.active.values():
        if o.age < 18 or o is n:
            continue
        d = math.dist(o.pos, n.pos)
        if d > 26.0 or not _free(mgr, o):
            continue
        r = n.mind.rel.get(o.id) or {}
        v = (2.0 if o.id in own else 1.0 if r.get("kin") else 0.7 if o.profession in UNIFORM else 0.0) + r.get("like", 0.0) - d * 0.05
        if best is None or v > best[0]:
            best = (v, o)
    return best[1] if best else None


# ================================================================== what follows from something else
def after_fight(mgr, n, act_):
    """It is over, and they are the one still standing."""
    tid = getattr(act_, "target", None)
    if n.d.get("species") or n.age < 16 or not n.alive or n.body.unconscious or tid is None or getattr(n, "gp_want", None) is not None:
        return
    from . import melee as ML
    live = mgr.entity_alive(tid)
    beast = mgr.s.creatures.get(tid) is not None
    if live and (beast or ML.is_down(mgr, tid) != 2):
        return                                          # (gone, or given up: that is another matter)
    if n.combat == tid:
        n.combat = None
    n.hd_beat = (tid, mgr.now())
    if n.body.health() < 0.45 or n.body.bleeding() > 0.6 or n.mind.emotions.get("fear", 0.0) > 0.8:
        return
    n.hd_want = ("won", tid, mgr.now(), beast, not live)


CAN_WAIT = ("warm_up", "report", "investigate", "treat_wounds", "ask_clothes", "put_on")     # (all that can wait until their own knife is off the ground)


def wants(mgr, n, now):
    """What they had set their mind on: a look at what they have just come by, their own thing up off the ground again, the one
    they were told of, a moment to themselves after a fight.  (npcs.py, after they have done what they were doing.)"""
    w = n.hd_want
    if now < w[2]:
        return
    n.hd_want = None
    br = mgr.brains.get(n.id)
    cur = br.current if br is not None else None
    if br is None or not GP._can(n) or (cur is not None and (cur.group == "combat" or getattr(cur, "pinned", False) or (
            cur.group == "safety" and w[0] != "fetch" and not (w[0] == "mine" and cur.name in CAN_WAIT)))):
        return
    if w[0] == "look":
        inst = mine(n, w[1])
        if inst is not None and n.age >= 14 and n.mind.emotions.get("fear", 0.0) < 0.45 and not mgr.threat_of(n) and now - getattr(n, "struck_t", -1e9) > 12.0:
            br.switch(Handle(wid=w[1], how=w[3]), mgr)
    elif w[0] == "mine":
        for eid, e in mgr.s.entities.items.items():
            s = WG.spec(e.item)
            if s is not None and s["id"] == w[1] and math.dist(e.pos, n.pos) < 6.0:
                if not (cur is not None and cur.name == "pickup" and getattr(cur, "eid", None) == eid) and not br.switch(A.PickUp(item=eid), mgr):
                    return
                br.current.interruptible = False       # (their own, right there at their feet: that first, whatever comes to mind)
                return
    elif w[0] == "fetch":
        if w[1] in mgr.s.entities.items:
            n.hd_fetch = w[1]
            br.switch(A.PickUp(item=w[1]), mgr)
    elif w[0] == "won":
        _won(mgr, n, br, w[1], w[3], w[4], now)


@A.register
class Stricken(A.Action):
    """What they have just done to somebody sinks in: they stand there shaking, or their knees go, beside whoever it was - and
    then they call for somebody, or cannot get away from there fast enough, or only stay."""
    name = "stricken"
    label = "in shock at what they have done"
    group = "safety"
    interruptible = False

    def start(self, npc, ctx):
        T = _T(npc)
        self.tid, self.secs = self.kw.get("target"), random.uniform(6.5, 11.0)
        o = {"shake": 0.6 + T("anxious") * 0.4, "sink": 0.35 + T("empathetic", "kind") * 0.5, "sob": 0.25 + T("gentle", "anxious") * 0.6, "gasp": 0.35}
        self.pose = max(o, key=lambda k: o[k] * GP.steady(npc, "after" + k) * random.uniform(0.7, 1.3))
        self.said = 0
        npc.vel[0] = npc.vel[2] = 0.0
        if npc.mind.emotions.get("anger", 0.0) > 0.0:
            npc.mind.emotions["anger"] *= 0.25                 # (there is nothing left of that)
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        now = ctx.now()
        if self.t > self.secs or not GP._can(npc) or isinstance(npc.combat, str) and self.t > 1.0:
            return "done"
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim, npc.pose = "idle", None
        p = ctx.entity_pos(self.tid) if self.tid else None
        if p is not None and math.dist(p, npc.pos) < 12.0:
            GP._turn(npc, math.atan2(-(p[0] - npc.pos[0]), -(p[2] - npc.pos[2])), min(1.0, dt * 4.0))
            npc.look = ("ent", self.tid)
        pose = "gasp" if self.t < 1.3 and self.pose != "gasp" else "shake" if self.pose == "gasp" and self.t > 1.6 else self.pose
        GP.show(npc, pose, clamp(0.85 - self.t * 0.03), now)
        npc.gp_face = (("scared" if self.t < 1.3 else "crying", 0.85), now + 1.0)
        if self.said == 0 and self.t > 0.7:
            self.said = 1
            say(ctx, npc, "h_regret", None, now, force=True)
            if self.kw.get("dead"):
                npc.mind.feel("guilt", 0.5, self.tid, "I killed %s" % ctx.name_of(self.tid), None, now)
                npc.mind.feel("sadness", 0.4, self.tid, "I killed %s" % ctx.name_of(self.tid), None, now)
        elif self.said == 1 and self.t > self.secs - 2.6 and not self.kw.get("dead"):
            self.said = 2
            say(ctx, npc, "h_get_help", None, now, force=True, loud=True)
        return "run"

    def stop(self, npc, ctx):
        npc.wp = None
        super().stop(npc, ctx)


def _won(mgr, n, br, tid, beast, dead, now):
    T = _T(n)
    uni = n.profession in UNIFORM
    inst = getattr(n, "hw", None)
    inst = inst if inst is not None and any(s is inst for s in n.inv.slots) and WG.spec(inst) is not None else None
    soft = T("gentle", "kind", "empathetic") - T("aggressive", "rough", "menacing") * 0.8 - (0.6 if uni else 0.0) - (0.7 if beast else 0.0)
    if tid and not beast:
        from . import chase as CH
        CH.enough(n, tid, now, random.uniform(200.0, 420.0))       # (that is fought out: no going for them again over the same old thing)
    if soft > 0.35 or (T("anxious") > 0.7 and not uni and not beast):
        # (it was them or whoever it was; it doesn't feel like that)
        if inst is not None and random.random() < 0.4:
            take_out(n, inst)
            mgr._drop_held(n, "horror")                 # (they cannot have it in their hand a moment longer)
        br.switch(Stricken(target=tid, dead=dead), mgr)
        return
    word = "h_won_beast" if beast else "h_won"
    if inst is None:
        say(mgr, n, word, None, now)
        return
    kd = kind_of(WG.spec(inst))
    hard, show = T("aggressive", "rough", "menacing"), T("flashy", "proud")
    o = {"aloft": hard * 0.7 + show * 0.6 - (0.8 if uni else 0.0), "heft": 0.25, "flourish": show * 0.7, "wipe": 0.45 + T("calm", "disciplined") * 0.5, "palm": hard * 0.5,
         "stamp": 0.4, "twirl": show * 0.6, "crack": 0.3, "crackle": 0.3 + hard * 0.3, "blow": 0.15 + show * 0.9, "check": 0.45 + T("calm", "disciplined") * 0.6 + (0.6 if uni else 0.0)}
    if kd not in EDGED and kd != "club":
        o.pop("wipe")
    o = {x: v for x, v in o.items() if x in ACTS[kd] and v > 0.05} or {"polish": 1.0}
    x = max(o, key=lambda k: o[k] * random.uniform(0.6, 1.4))
    steps = [("wait", None, None, random.uniform(0.1, 0.6)), (x, word, "loaded" if kd in GUNS else None)]
    if x in ("aloft", "flourish", "twirl", "blow") and "check" in ACTS[kd]:
        steps.append(("check", None, "loaded"))
    elif x != "wipe" and "wipe" in o:
        steps.append(("wipe", None, None))
    br.switch(Handle(wid=WG.spec(inst)["id"], how="won", steps=steps), mgr)


def warns(mgr, n, now, word=0.45):
    """Held on somebody, and now this: the last thing before it is used."""
    w = WG.spec(mgr._held_inst(n)) if n.held else None
    if w is None or n.d.get("species"):
        return
    kd = kind_of(w)
    if kd in GUNS:
        x = "rack" if WG.ARCH.get(w["a"], {}).get("kind") == "gun" or kd == "heavy" else None
        if WM.competence(n, mgr._held_inst(n), ctx=mgr) < WM.CAN_FIRE:
            x = None
    else:
        x = {"club": "palm", "spear": "stamp", "whip": "crack"}.get(kd, "point")
    if x is None or getattr(n, "wact", None) is not None or not act(mgr, n, x, None, now):
        return
    if random.random() < word:
        say(mgr, n, {"prod": "h_warn_prod", "whip": "h_warn_whip"}.get(kd, "h_warn"), None, now)


TAUNT = {"knife": ("flourish", "point"), "sword": ("flourish", "point"), "chop": ("point", "heft"), "club": ("palm", "point"), "axe": ("heft", "point"), "spear": ("stamp", "twirl", "point"),
         "whip": ("crack",), "prod": ("point", "crackle")}


def taunts(mgr, n, now, secs=1.5):
    """Circling, out of each other's reach: some let the other know what they think of them."""
    if now < getattr(n, "hd_taunt", 0.0) or getattr(n, "wact", None) is not None or not n.held or n.age < 14:
        return
    T = _T(n)
    n.hd_taunt = now + 1.0
    if random.random() > 0.05 + T("aggressive", "flashy", "proud", "rebellious") * 0.28 + min(0.2, n.body.bac * 2.0):
        return
    w = WG.spec(mgr._held_inst(n))
    if w is None or kind_of(w) not in TAUNT:
        return
    if act(mgr, n, random.choice(TAUNT[kind_of(w)]), secs, now):
        n.hd_taunt = now + random.uniform(5.0, 11.0)
        if not mgr.is_creature(n.combat):                    # (nobody tells a hound it is out of its depth)
            say(mgr, n, "h_taunt", None, now)


def pause(mgr, n, secs):
    """A guard stops on their round: now and then a look at what they carry.  Returns how long that takes (0: not this time)."""
    now = mgr.now()
    if n.profession not in UNIFORM or n.age < 18 or getattr(n, "gp", None) is not None or isinstance(n.combat, str) or now < getattr(n, "hd_duty", 0.0) or random.random() > 0.35:
        return 0.0
    _, inst = WM.best_weapon(n, None, mgr)
    if inst is None or WG.spec(inst) is None or not _works(mgr, n, inst):
        return 0.0
    n.hd_duty = now + random.uniform(60.0, 160.0)
    begin(mgr, n, inst, plan(mgr, n, inst, "duty"), "duty", away=True)
    return max(secs, 7.0)


# ================================================================== behind the counter
def _wares(mgr, key):
    st = mgr.s.economy.store(key) if key else None
    return [s for s in st["inv"] if s and WG.spec(s) is not None] if st else []


def counter(mgr, n, act_, dt):
    """Between customers a shopkeeper who sells such things has one of them in their hands.  True while they are at it."""
    D = getattr(act_, "doing", None)
    if D is not None:
        if D.on:
            n.pose, n.anim = None, "idle"
            at = mgr.entity_pos(act_.to) if getattr(act_, "to", None) else None
            if at is not None and math.dist(at, n.pos) < 9.0:
                GP._turn(n, math.atan2(-(at[0] - n.pos[0]), -(at[2] - n.pos[2])), dt * 6.0)      # (to whoever they are serving)
            return True
        act_.doing = act_.to = None
        n.pose = "hands_on_counter"
        p = act_.a["p"]
        n.yaw = math.atan2(-(p[0] + 0.5 - n.pos[0]), -(p[2] + 0.5 - n.pos[2]))                   # (and back to the counter)
        return False
    if random.random() < dt * 0.013 and n.age >= 18 and getattr(n, "gp", None) is None:
        key = act_.kw.get("building")
        arms = _wares(mgr, key)
        if arms:
            s = random.choice(arms)
            act_.doing = begin(mgr, n, s, plan(mgr, n, s, "counter"), "counter", loan=key, away=True)
    return False


def pitch(mgr, key):
    """The player is looking at what is for sale: whoever is behind the counter takes one down to show them."""
    n = mgr.active.get(mgr.vendors.get(key))
    br = mgr.brains.get(n.id) if n is not None else None
    cur = br.current if br is not None else None
    if cur is None or cur.name != "vend" or n.age < 18 or not GP._can(n) or getattr(n, "gp", None) is not None or math.dist(n.pos, mgr.s.player.pos) > 7.0:
        return False
    now = mgr.now()
    if now < getattr(n, "hd_pitch", 0.0):
        return False
    arms = _wares(mgr, key)
    if not arms:
        return False
    n.hd_pitch = now + 40.0
    s = max(arms, key=lambda s: (int(WG.spec(s).get("r", 0)) + 1.0) * random.uniform(0.4, 1.0) * (0.3 if WG.spec(s)["id"] == getattr(n, "hd_last", None) else 1.0))
    n.hd_last = WG.spec(s)["id"]
    cost = next((x["price"] for x in (mgr.s.economy.store_view(key) or {}).get("items", ()) if x["item"] is s), None)
    n.hd_price = "%d coins" % round(cost) if cost else None
    n.look, n.look_t = ("ent", mgr.s.player.id), now
    n.pose = None
    cur.to = mgr.s.player.id
    cur.doing = begin(mgr, n, s, plan(mgr, n, s, "pitch"), "pitch", loan=key, away=True)
    return True


def sold(mgr, key, inst, by=None):
    """A weapon has been bought (by: an NPC's id, or the player): whoever is behind the counter hands it over, with a word -
    that it is empty and wants rounds, how to hold it if it is strange to them, or that they should mind the edge."""
    w = WG.spec(inst)
    n = mgr.active.get(mgr.vendors.get(key))
    br = mgr.brains.get(n.id) if n is not None else None
    cur = br.current if br is not None else None
    p = mgr.s.player
    by = by or p.id
    at = mgr.entity_pos(by)
    if w is None or cur is None or cur.name != "vend" or n.id == by or n.age < 18 or not GP._can(n) or getattr(n, "gp", None) is not None \
            or at is None or math.dist(n.pos, at) > 7.0:
        return False
    now = mgr.now()
    who = mgr.active.get(by)
    inv = who.inv if who is not None else p.inv
    knows = WM.competence(who, inst, ctx=mgr) if who is not None else mgr.player_comp(inst) - 0.12
    kd, am = kind_of(w), w["st"].get("ammo")
    if kd in GUNS:
        key_ = "h_over_rounds" if am and not inv.count(am) and random.random() < 0.75 else "h_over_new" if knows < 0.45 else "h_over"
    else:
        key_ = {"prod": "h_over_prod"}.get(kd, "h_over_m")
    # (the thing itself is in the buyer's pack already: what goes across the counter is its likeness)
    n.hd_over = dict(inst, n=1)
    n.hd_pitch = max(getattr(n, "hd_pitch", 0.0), now + 25.0)
    n.look, n.look_t = ("ent", by), now
    n.pose = None
    put = n.hd_over
    if getattr(n, "wdrawn", False):
        n.wdrawn, n.held, n.hw = False, None, None      # (whatever they were showing goes back)
    cur.to = by
    cur.doing = begin(mgr, n, put, [("give", key_, None)], "sold", loan=key, away=True)
    return True


def off_the_shelf(mgr, n, inst):
    """Something that was the shop's falls out of a shopkeeper's hand: it is no longer on the shelf."""
    if inst is getattr(n, "hd_over", None):
        n.hd_over = None                                # (that one is the buyer's, and has it)
        return False
    if not on_loan(mgr, n, inst):
        return False
    st = mgr.s.economy.store(n.loan)
    st["inv"] = [s for s in st["inv"] if s is not inst]
    n.loan = None
    return True


# ================================================================== from the player's hand
def refuses(mgr, n, inst):
    """Offered a weapon: do they want it at all?  A child never takes one."""
    if n.age < 14 or (n.age < 18 and kind_of(WG.spec(inst)) in GUNS):
        return True
    return WM.aversion(n) - max(0.0, WM.protection_need(n) - 0.3) * 0.8 > 0.55


def unwanted(mgr, n, p, slot, now):
    """What the player is holding out to them is a weapon, and they won't have it."""
    inst = p.inv.slots[slot] if 0 <= slot < len(p.inv.slots) else None
    if inst is None or WG.spec(inst) is None or n.d.get("species") or not refuses(mgr, n, inst):
        return False
    say(mgr, n, "h_refuse", inst, now, force=True, by=p.id)
    if n.age >= 14:
        GP.overlay(n, "disapprove", 2.8, 0.1, now)
    n.mind.adjust(p.id, trust=-0.03 if n.age >= 14 else -0.06)
    n.mind.remember(now, "offered", "%s tried to give me %s. I didn't take it" % (mgr.name_of(p.id), WG.describe(inst)), p.id, [round(v) for v in n.pos], -0.15, 0.4, tags=["weapon"])
    return True


def gift(mgr, n, inst, by, now):
    """Given to them by the player: a word, and a good look at it there and then.  (False: it is no weapon.)"""
    w = WG.spec(inst)
    inst = mine(n, w["id"]) if w is not None else None
    if inst is None or n.d.get("species"):
        return False
    from . import spoils as SP
    odd = not _works(mgr, n, inst)
    like = WM.coolness(n, WG.spec(inst))
    back = SP.given_back(mgr, n, inst, by, now)              # (it was somebody's of theirs, who is dead: that is another matter)
    if back is None:
        say(mgr, n, "h_given_odd" if odd else "h_given", inst, now, force=True, by=by)
        n.mind.feel("joy", 0.15 + like * 0.4, by, "%s gave me %s" % (mgr.name_of(by), WG.describe(inst)), None, now)
        n.mind.adjust(by, like=0.03 + like * 0.08, trust=0.04)
        n.mind.remember(now, "given", "%s gave me %s" % (mgr.name_of(by), WG.describe(inst)), by, [round(v) for v in n.pos], 0.35 + like * 0.3, 0.55, tags=["weapon", "gift"])
    steps = back or [("wait", None, None, 1.6)] + [(s[0], None if s[1] == "h_given" else s[1]) + tuple(s[2:]) for s in plan(mgr, n, inst, "given")]
    if GP._can(n) and not GP._busy(mgr, n):
        if mgr.engaged.get(n.id, 0) > now and not n.sitting:
            begin(mgr, n, inst, steps, "gift", away=True)       # (standing there talking to whoever gave it to them)
        else:
            mgr.brains[n.id].switch(Handle(wid=w["id"], how="given", steps=steps), mgr)
    return True
