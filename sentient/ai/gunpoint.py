"""A weapon seen from the other end of it - and from the side, and heard round the corner.

npcs.py calls tick() once a step; it knows who has a weapon out (the player, anyone whose own is drawn), whom it bears on and
for how long, and what has been done with it.  What somebody makes of that (appraise) is three questions:

  * do they know what it is?  Anyone knows a blade.  A gun is known where there are guns, an energy weapon where there is
    that kind of machine, and nobody knows what comes out of a Hollow raygun until they have seen it: n.d["wknow"], learnt
    from being hit and from watching it fired.  Someone who does not know is curious where another would be terrified.
  * could it kill them?  What it is, how far off - a knife is nothing across a square - whether it has just clicked on
    nothing, whether the magazine is out of it; and what one like it has done to them before (n.d["wfear"], ai/trauma.py).
  * is it meant?  Carried at the hip and swept across them, held on them, sighted; what was just done with it; who holds it:
    a friend, a guard, a child, an enemy, somebody who has done this to them five times and never yet fired.

The answer is weighed against their nerve (nerve), and the person they are does the rest (weigh): hands up, backing off, on
their knees, turned away with their eyes shut, talking it down, standing up to it, in front of their child, behind their
mother, reaching for their own, or laughing it off.  It is judged again as things change - a step closer, a shot, a reload,
an empty click, the muzzle wandering off them - for as long as it lasts, and when it is over it is not over at once: the
breath goes out of them, the hands shake, they cry, they shout after whoever it was.  It is remembered, it costs trust, it is
told to a guard, and it stays a little (trauma "threatened").

Everyone else who sees it has their own part (Bystander): they stare, back off, take their child away, shout at whoever it
is, get a guard, hold up a telephone.  A shot makes people start, each as they are (Startle), once a shot; one that went
close by puts them on the ground and has them feeling themselves for a hole.  A weapon merely carried in the open is
admired, disapproved of, asked out of the shop, or walked round.

The player's side of it (menu, order, hears): with a weapon on someone, E offers orders and typed words are heard as such -
hands up, drop it, get down, your money, go, "I'm putting it away".  They are answered as the person is and as frightened as
they are.  Nobody under sixteen is ordered about or robbed: a child cries, or runs to someone.

What is drawn: n.wp = [pose, since, until or None, fear, side], sent as "wp" (web/js/weapons/poses.js).
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..items import items as I
from ..items import weapongen as WG
from . import actions as A
from . import gunpoint_lines as GL
from . import nav
from . import perception as P
from . import society as SOCIETY
from . import weaponmind as WM
from .society import ROBBERY, THREAT

HIP = 9.0                    # carried at the hip a gun bears on someone this near (m); sighted, as far as it is seen
FAR = 36.0
SERIOUS = 0.3                # from here on it is answered with everything they have; below it, with a look and a word
UNIFORM = ("guard", "soldier")
MOVES = {"away", "run", "go", "leave", "behind", "shield", "with"}          # (their feet are in it: the rest stand where they are)
LOW = {"beg", "pray", "cower", "kneel", "flat", "sob", "sink", "hide", "peek", "duck", "dive"}      # (a head lower than standing)
GIVEN_UP = {"up", "kneel", "flat", "beg", "drop"}
CHILD = {"freeze", "away", "run", "behind", "sob", "cower", "wonder", "laugh"}          # all a child does: get away, hide, cry

# mode: (pose, label, face, how strongly, at the least), what they say, how long before they think again (s), how often they speak
MODES = {
    "freeze": ("freeze", "frozen to the spot", ("scared", 0.7), "freeze", (0.8, 2.4), 5.0),
    "up": ("up", "holding their hands up", ("scared", 0.45), "up", (4.0, 9.0), 8.0),
    "blind": ("up", "holding their hands up", ("scared", 0.6), "blind", (3.0, 5.5), 6.0),
    "away": ("away", "backing away", ("scared", 0.4), "away", (3.0, 7.0), 5.0),
    "beg": ("beg", "begging for their life", ("crying", 0.75), "beg", (5.0, 10.0), 4.0),
    "pray": ("pray", "praying", ("scared", 0.5), "pray", (5.0, 9.0), 6.0),
    "cower": ("cower", "cowering", ("scared", 0.9), "cower", (5.0, 10.0), 5.0),
    "ward": ("ward", "turning away from it", ("scared", 0.9), "ward", (2.5, 5.0), 4.0),
    "wall": ("wall", "backed against the wall", ("scared", 0.8), "wall", (4.0, 8.0), 5.0),
    "run": ("hunch", "running for it", ("scared", 0.9), "run", (30.0, 40.0), 9.0),
    "hide": ("peek", "hiding", ("scared", 0.7), None, (6.0, 13.0), 99.0),
    "talk": ("talk", "trying to talk them down", ("worried", 0.45), "talk", (5.0, 9.0), 4.5),
    "defy": ("defy", "standing up to it", ("angry", 0.6), "defy", (4.0, 7.5), 4.5),
    "scold": ("scold", "telling them off", ("angry", 0.35), "scold", (3.0, 4.5), 6.0),
    "laugh": ("laugh", "laughing it off", ("happy", 0.7), "laugh", (2.4, 4.0), 5.0),
    "wonder": ("wonder", "wondering what that is", ("curious", 0.75), "wonder", (4.0, 7.0), 6.0),
    "shield": ("shield", "shielding someone", ("angry", 0.35), "shield", (5.0, 9.0), 4.5),
    "behind": ("behind", "hiding behind someone", ("scared", 0.8), "behind", (6.0, 12.0), 7.0),
    "sob": ("sob", "crying", ("crying", 1.0), "cower", (6.0, 12.0), 6.0),
    "drop": ("drop", "putting their weapon down", ("worried", 0.5), "drop", (2.0, 2.4), 9.0),
    "kneel": ("kneel", "on their knees, hands behind their head", ("scared", 0.5), "kneel", (8.0, 15.0), 9.0),
    "flat": ("flat", "face down on the ground", ("scared", 0.6), "flat", (8.0, 16.0), 9.0),
    "purse": ("purse", "handing over their money", ("scared", 0.5), "purse", (2.5, 3.0), 9.0),
    "go": ("go", "leaving as they were told", ("scared", 0.5), "go", (30.0, 40.0), 9.0),
    "leave": ("leave", "getting away from there", ("worried", 0.4), None, (30.0, 40.0), 9.0),
}
# when it is over: (pose, label, face, what they say, seconds)
AFTER = {
    "relief": ("relief", "getting their breath back", ("content", 0.4), "relief", (2.4, 3.6)),
    "sag": ("sag", "getting their breath back", ("worried", 0.5), "relief", (3.0, 4.6)),
    "brow": ("brow", "wiping their brow", ("worried", 0.3), "relief", (2.2, 3.0)),
    "sink": ("sink", "sitting where their legs gave out", ("worried", 0.7), "after_tears", (4.0, 7.0)),
    "sob": ("sob", "crying", ("crying", 1.0), "after_tears", (5.0, 9.0)),
    "shake": ("shake", "looking at their shaking hands", ("worried", 0.6), "relief", (3.0, 4.6)),
    "nervous": ("nervous", "laughing it off, badly", ("happy", 0.35), "relief", (2.2, 3.4)),
    "shout": ("shout", "shouting after them", ("angry", 0.9), "after_anger", (3.0, 4.4)),
    "comfort": ("comfort", "holding someone close", ("worried", 0.4), "after_kin", (4.0, 6.5)),
    "pat": ("pat", "feeling themselves for a wound", ("worried", 0.8), "pat", (2.6, 3.4)),
    "thanks": ("thanks", "giving thanks", ("content", 0.4), "relief", (3.0, 4.5)),
}
LABEL_ORDER = {"gp_hands": "Hands up!", "gp_drop": "Drop your weapon!", "gp_flat": "Get down on the ground!", "gp_kneel": "On your knees!",
               "gp_money": "Your money. Now.", "gp_go": "Go. Get out of here.", "gp_ease": "Easy - I'm putting it away"}
SAID_ORDER = {"hands": "Hands up!", "drop": "Drop your weapon!", "flat": "Get down on the ground!", "kneel": "On your knees!",
              "money": "Hand over your money!", "go": "Go. Get out of here.", "ease": "Easy. I'm putting it away."}
WILL = {"hands": 0.2, "kneel": 0.42, "flat": 0.46, "drop": 0.4, "money": 0.5, "go": 0.1}        # how much fear each takes


def ramp(x, a, b):
    return clamp((x - a) / (b - a))


def steady(n, key):
    """This person's own leaning towards something (0.7..1.3): the same every time they are asked."""
    return 0.7 + 0.6 * ((hash64(n.id, "gp", key) % 1000) / 1000.0)


# how a trait lies among people at large: (where it begins to show in them, where hardly anyone has more of it)
SPAN = {"calm": (0, 0.28), "disciplined": (0.05, 0.47), "anxious": (0, 0.47), "shy": (0, 0.4), "cautious": (0, 0.29), "proud": (0.27, 0.56),
        "aristocratic": (0, 1.4), "aggressive": (0, 0.38), "rough": (0, 0.6), "rude": (0, 0.22), "rebellious": (0, 0.27), "punk": (0, 0.16),
        "menacing": (0, 0.2), "kind": (0.2, 0.66), "gentle": (0, 0.22), "empathetic": (0, 0.44), "pious": (0, 0.34), "spiritual": (0, 0.21),
        "curious": (0.05, 0.55), "funny": (0, 0.4), "cheerful": (0, 0.17), "impulsive": (0, 0.43), "outgoing": (0, 0.48), "bookish": (0, 0.3),
        "intellectual": (0.05, 0.5), "greedy": (0, 0.49), "flashy": (0, 0.27), "trendy": (0.15, 0.62), "martial": (0, 0.6), "lawful": (0, 0.6),
        "community": (0.25, 0.58), "loner": (0, 0.27), "adventurous": (0, 0.63), "serious": (0, 0.23)}


def lean(n, *keys):
    """0..1: how far somebody is that way, as people go (the most of the traits named)."""
    t, best = n.tags, 0.0
    for k in keys:
        v = t.get(k)
        if v:
            a, b = SPAN.get(k, (0.0, 1.0))
            best = max(best, (v - a) / (b - a))
    return min(1.0, best)


# ================================================================== who has a weapon out
class Holder:
    """Somebody with a weapon in their hand: what it is, which way it points, what has been done with it."""
    __slots__ = ("id", "n", "inst", "w", "arch", "gun", "reach", "thr", "pos", "yaw", "pitch", "eye", "ads", "since", "out", "gone", "shot", "hurt",
                 "swing", "open", "open_k", "ease", "told", "at", "on", "look")

    def __init__(self, eid, now):
        self.id, self.n, self.inst, self.w, self.arch = eid, None, None, None, None
        self.gun, self.reach, self.thr = False, 2.0, 0.4
        self.pos, self.yaw, self.pitch, self.eye, self.ads = (0.0, 0.0, 0.0), 0.0, 0.0, 1.62, False
        self.since, self.out, self.gone = now, True, -1e9
        self.shot = self.hurt = self.swing = self.open = self.ease = self.told = -1e9
        self.open_k = None
        self.at = None                       # (an NPC's: whom they hold it on)
        self.on = []                         # who has it on them now
        self.look = 0.0

    def take(self, inst, now):
        if inst is self.inst or (self.inst is not None and inst.get("w") is None and self.inst.get("w") is None and inst["k"] == self.inst["k"]):
            return
        self.inst = inst
        self.w = w = WG.spec(inst)
        self.since = now
        self.open = -1e9
        if w is not None:
            self.arch = w.get("a")
            self.gun = WG.ARCH.get(self.arch, {}).get("kind") in ("gun", "energy")
            self.reach = float(w["st"].get("reach") or 2.2)
            self.thr = WG.threat(inst)
        else:
            d = (I.get(inst["k"]) or {}).get("weapon") or {}
            self.arch = inst["k"]
            self.gun = bool(d.get("ranged"))
            self.reach = float(d.get("reach") or 2.2)
            self.thr = 0.7 if self.gun else 0.42

    def words(self):
        return WG.describe(self.inst) if self.w is not None else "a " + str(I.name_of(self.inst)).lower()

    def noun(self):
        if self.w is None:
            return str(I.name_of(self.inst)).lower()
        n = WG.ARCH.get(self.arch, {}).get("noun", "weapon")
        return n if n.isupper() else n.lower()


def _armed(inst):
    if inst is None:
        return False
    if WG.spec(inst) is not None:
        return True
    d = I.get(inst["k"])
    return bool(d and d.get("weapon") and d.get("cat") == "weapon")


def _state(mgr):
    if getattr(mgr, "gp_h", None) is None:
        mgr.gp_h, mgr.gp_live, mgr.gp_q, mgr.gp_said = {}, set(), [], -1e9
    return mgr.gp_h


def _holders(mgr, now):
    hs = _state(mgr)
    seen = set()
    p = mgr.s.player
    if (p.weapon_drawn or p.aiming) and p.body.alive and not p.sleeping and not p.body.unconscious:
        inst = p.held()
        if _armed(inst):
            h = hs.get(p.id)
            if h is None:
                h = hs[p.id] = Holder(p.id, now)
            h.take(inst, now)
            h.pos, h.yaw, h.pitch, h.eye, h.ads = p.pos, p.yaw, p.pitch, 1.25 if p.crouch else 1.62, bool(p.aiming)
            seen.add(p.id)
    for o in mgr.active.values():
        if not o.held or not getattr(o, "wdrawn", False) or not o.alive or o.body.unconscious:
            continue
        inst = mgr._held_inst(o)
        if not _armed(inst):
            continue
        h = hs.get(o.id)
        if h is None:
            h = hs[o.id] = Holder(o.id, now)
        h.n = o
        h.take(inst, now)
        br = mgr.brains.get(o.id)
        cur = br.current if br is not None else None
        busy = cur is not None and cur.name in ("brandish", "fight")
        h.at = getattr(cur, "target", None) if busy else (o.combat if isinstance(o.combat, str) else None)
        h.pos, h.yaw, h.ads = o.pos, o.yaw, o.anim in ("aim", "reload", "fight_stance")
        seen.add(o.id)
    if len(hs) > len(seen):
        for eid in [e for e in hs if e not in seen]:
            h = hs[eid]
            if h.out:
                h.out, h.gone, h.on, h.ads = False, now, [], False
            elif now - h.gone > 30.0:
                del hs[eid]
    for eid in seen:
        h = hs[eid]
        if not h.out:
            h.out, h.since = True, now
    return [hs[e] for e in seen]


class Under:
    """Someone with a weapon on them, and what they make of it."""
    __slots__ = ("h", "aim", "d", "dwell", "t0", "last", "off", "f", "F", "nerve", "know", "dead", "mean", "wf", "peak", "next", "resp", "resp_t", "shots",
                 "blind", "los", "los_t", "harm", "like", "kin", "times", "poke", "order", "refused", "react", "robbed", "wins", "slow", "did", "mild", "said", "was")

    def __init__(self, h, now, n):
        self.h, self.aim, self.d, self.dwell, self.t0, self.last, self.off = h, 0, 9.0, 0.0, now, now, 0.0
        self.f = self.F = self.peak = 0.0
        self.nerve, self.know, self.dead, self.mean, self.wf = 0.4, 1.0, 0.0, 0.0, 0.0
        self.next, self.resp, self.resp_t, self.shots, self.blind = 0.0, False, -1e9, 0, False
        self.los, self.los_t, self.harm, self.like, self.kin, self.times = True, 0.0, 0, 0.0, None, 0
        self.poke, self.order, self.refused, self.robbed, self.wins = None, None, 0, False, 0
        self.was = None                               # (what they were in the middle of when it was put on them: a fight, running)
        self.did, self.mild, self.said = False, 0.0, 0         # (have they answered it at all; when they say something about it again)
        # how quickly they take it in: the trained at once, the old, the drunk and the dreamy later
        self.react = clamp(0.32 + random.uniform(0.0, 0.22) + (0.16 if n.age > 65 else 0.0) + min(0.5, n.body.bac * 2.5)
                           - (0.16 if n.profession in UNIFORM else 0.06 if n.profession == "hunter" else 0.0), 0.12, 1.1)
        self.slow = random.uniform(1.1, 1.9)          # (and how long one merely carried at the hip gets the benefit of the doubt)

    def opening(self, now):
        """Has it just clicked on nothing, jammed, or lost its magazine?"""
        return now < self.h.open


def _can(n):
    d = n.d
    return n.alive and not n.sleeping and not n.body.unconscious and n.age >= 3.0 and not d.get("species") and not d.get("display") \
        and not d.get("breeder") and not d.get("ahold") and not d.get("beam") and not d.get("tether") and d.get("kd") is None and not d.get("fire")


def _aware(n, eid):
    return (n.d.get("aware") or {}).get(eid, 0.0)


# ================================================================== every step
def tick(mgr, dt, now):
    hs = _holders(mgr, now)
    live, q = mgr.gp_live, mgr.gp_q
    if not hs and not live and not q:
        return
    on = {}
    pid = mgr.s.player.id
    for h in hs:
        h.on = []
        if h.id == pid:
            _line_of_fire(mgr, h, on, now)
        elif h.at in mgr.active and h.n is not None:
            n = mgr.active[h.at]
            if _can(n):
                _bear(on, n, h, 2 if h.ads else 1, math.dist(n.pos, h.pos))
    for nid, (h, aim, d) in on.items():
        n = mgr.active[nid]
        try:
            _held(mgr, n, h, aim, d, dt, now)
        except Exception:
            errors.report("the arsenal: a weapon held on someone", who=nid)
    for nid in list(live):
        n = mgr.active.get(nid)
        if n is None or not n.alive or getattr(n, "gp", None) is None:
            live.discard(nid)
            if n is not None:
                n.gp = None
            continue
        if nid not in on:
            _off(mgr, n, dt, now)
        _keep(mgr, n, now)
    for h in hs:
        if now >= h.look:
            h.look = now + 0.3
            try:
                _around(mgr, h, now)
            except Exception:
                errors.report("the arsenal: who sees a weapon", who=h.id)
    if q:
        due = [e for e in q if e[0] <= now]
        if due:
            mgr.gp_q = [e for e in q if e[0] > now]
            for _, nid, what, kw in due:
                n = mgr.active.get(nid)
                # (lying: somebody knocked down can say something too)
                if n is not None and (_can(n) or (kw.pop("lying", False) and n.alive and not n.body.unconscious and not n.sleeping and not n.d.get("species"))):
                    kw.pop("lying", None)
                    try:
                        what(mgr, n, now, **kw)
                    except Exception:
                        errors.report("the arsenal: a bystander", who=nid)


def _bear(on, n, h, aim, d):
    b = on.get(n.id)
    if b is None or (aim, -d) > (b[1], -b[2]):
        on[n.id] = (h, aim, d)


def _line_of_fire(mgr, h, on, now):
    """Whom the player's weapon bears on: whoever is in the line of it - not everybody they look towards: the muzzle has to
    pass between somebody's feet and the top of their head."""
    fx, fz = -math.sin(h.yaw), -math.cos(h.yaw)
    ey, slope = h.pos[1] + h.eye, math.tan(clamp(h.pitch, -1.4, 1.4))
    hot = now - h.shot < 6.0
    got = []
    for n in mgr.active.values():
        dx, dz = n.pos[0] - h.pos[0], n.pos[2] - h.pos[2]
        if abs(dx) > FAR or abs(dz) > FAR:
            continue
        d = math.hypot(dx, dz)
        if d > FAR or d < 0.05 or not _can(n):
            continue
        c = (dx * fx + dz * fz) / d
        if h.gun:
            if c < 0.8 or (not h.ads and not hot and d > HIP) or math.acos(min(1.0, c)) > math.atan(0.5 / d) + 0.03:
                continue
            y = ey + slope * d
            wp = getattr(n, "wp", None)
            tall = (n.phen or {}).get("height", 1.7) * (0.62 if n.crouch or (wp and wp[0] in LOW) else 1.0)
            if not n.pos[1] - 0.35 <= y <= n.pos[1] + tall + 0.35:
                continue
            aim = 2 if h.ads or now - h.shot < 1.5 else 1
        else:
            if d > h.reach + 1.7 or c < 0.8:
                continue
            aim = 2 if now - h.swing < 3.0 else 1
        got.append((d, n, aim))
    got.sort(key=lambda g: g[0])
    for i, (d, n, aim) in enumerate(got[:6]):
        _bear(on, n, h, aim if i == 0 else 1, d)


def _held(mgr, n, h, aim, d, dt, now):
    """It is on them: how long, whether they have seen it, what they make of it - and, when they have taken it in, what they do."""
    g = getattr(n, "gp", None)
    if g is None:
        g = n.gp = Under(h, now, n)
        mgr.gp_live.add(n.id)
    elif g.h is not h:
        if g.aim > 0 and g.off < 1.0 and aim <= g.aim:
            return                                     # (they already have somebody else's on them)
        g.h, g.dwell, g.t0 = h, 0.0, now
        g.poke = "another"
    if now >= g.los_t:
        g.los_t = now + 0.4
        g.los = P.raycast_visibility(mgr.s.world, (h.pos[0], h.pos[1] + 1.5, h.pos[2]), (n.pos[0], n.pos[1] + 1.2, n.pos[2])) > 0.2
    if not g.los:
        return _off(mgr, n, dt, now)
    g.blind = _aware(n, h.id) < 0.5
    if g.blind and not g.resp and not (h.gun and aim == 2 and d < 3.4):
        g.dwell = min(g.dwell, 0.1)                    # (behind their back: they don't know - unless it clicks right there)
        return _off(mgr, n, dt, now)
    g.off = 0.0
    g.last, g.d = now, d
    if aim > g.aim and g.resp and g.aim < 1:
        g.poke = "aimed"
    g.aim = aim
    if aim == 2 or g.dwell < g.slow + 0.4 or mgr.engaged.get(n.id, 0) <= now:
        g.dwell += dt                                  # (someone who is talking to them while it hangs there means nothing by it)
    h.on.append(n.id)
    if now >= g.next:
        g.next = now + 0.4
        appraise(mgr, n, g, now)
    if g.resp:
        return
    br = mgr.brains.get(n.id)
    if br is not None and br.current is not None and br.current.name in ("fight", "brandish"):
        g.resp, g.did, g.resp_t = True, True, now      # (weapon against weapon, or fists: no time for looks and remarks)
        return
    if aim == 1 and 0.45 < g.dwell < 0.45 + dt * 1.5 and g.f > 0.12 and d < 7.0:
        overlay(n, "wary", 1.6, g.f, now)              # (an eye on it, a little away from it: is that...?)
    if g.dwell >= (g.react if aim == 2 else g.slow + g.react) + (0.7 if g.blind else 0.0):
        if g.f >= SERIOUS:
            respond(mgr, n, now)
        elif now >= g.mild and not g.blind:
            mild(mgr, n, g, now)


def _off(mgr, n, dt, now):
    """It is not on them just now."""
    g = getattr(n, "gp", None)
    if g is None:
        return
    if g.off == 0.0 and g.aim > 0 and not g.resp and 0.1 < g.dwell < 1.2 and g.d < 8.0 and g.f > 0.2:
        # swept across them on its way somewhere else
        overlay(n, "jolt", 0.9, g.f, now)
        if g.d < 5.0 and now - getattr(n, "gp_wince", -1e9) > 25.0:
            n.gp_wince = now
            speak(mgr, n, "wince", g, now)
    g.off += dt
    g.aim = 0
    if g.off > 0.25:
        g.dwell = max(0.0, g.dwell - dt * 1.5)
    if now >= g.next:
        g.next = now + 0.4
        appraise(mgr, n, g, now)


def _keep(mgr, n, now):
    """Those it was on: an answer interrupted (a blow, a fall) is taken up again; the rest is over when it has been over a while."""
    g = n.gp
    if g is None:
        return
    br = mgr.brains.get(n.id)
    cur = br.current.name if br is not None and br.current is not None else None
    if cur == "gunpoint":
        return
    if g.resp:
        if cur in ("fight", "brandish", "flee", "shelter") and g.off < 8.0:
            g.was = cur
            return
        if g.was in ("fight", "brandish") and g.aim > 0 and g.off < 0.5 and _can(n):
            g.was = None                               # (out of the fight, and it is still on them)
            respond(mgr, n, now)
            return
        if g.off > 5.0 or not g.h.out:
            close(mgr, n, now)
        elif g.aim > 0 and now - g.resp_t > 2.5 and _can(n):
            respond(mgr, n, now)
    elif g.off > 4.0:
        close(mgr, n, now)


def respond(mgr, n, now, mode=None):
    """They have taken it in."""
    g = n.gp
    br = mgr.brains.get(n.id)
    if br is None or g is None:
        return False
    cur = br.current
    if cur is not None:
        if getattr(cur, "pinned", False):
            return False                               # (held still by a harness or from F6)
        foe = getattr(cur, "target", None) if cur.name in ("fight", "brandish") else None
        if foe is not None and mode is None:
            g.resp, g.did, g.resp_t = True, True, now  # (weapon against weapon, or fists: a stand-off, or a fight)
            return False
        if cur.name in ("flee", "shelter") and mode is None and g.d > 4.0:
            g.resp, g.did, g.resp_t = True, True, now  # running from it already
            return False
    if n.d.get("collar") and n.d["collar"].get("hook"):
        mode = mode or "cower"
    mgr.engaged[n.id] = 0
    g.resp, g.did, g.resp_t = True, True, now
    ok = br.switch(AtGunpoint(by=g.h.id, mode=mode), mgr)
    if not ok:
        g.resp_t = now + 3.0
    return ok


def mild(mgr, n, g, now):
    """It bothers them more than it frightens them - a weapon carried carelessly, a friend's, a thing they take for a toy: a
    look, a word, and they go on with what they were at (and will say so again, less and less often)."""
    g.mild = now + random.uniform(9.0, 15.0) * (1.0 + g.said)
    g.said += 1
    w = weigh(mgr, n, g, now)
    pick = {k: w.get(k, 0.0) for k in ("wonder", "laugh", "scold")}
    pick["wary"] = 0.4 + g.f * 1.5 + lean(n, "anxious") * 0.4
    k = max(pick, key=lambda k: pick[k] * steady(n, k) * random.uniform(0.85, 1.15))
    secs, key, fc = {"wonder": (3.4, "wonder", ("curious", 0.7)), "laugh": (2.4, "laugh", ("happy", 0.6)),
                     "scold": (2.6, "again" if g.times >= 3 and random.random() < 0.5 else "scold", ("angry", 0.3)),
                     "wary": (2.8, "uneasy", ("uneasy", 0.5))}[k]
    overlay(n, k, secs, g.f, now)
    n.gp_face = (fc, now + secs)
    n.look, n.look_t = ("ent", g.h.id), now
    speak(mgr, n, key, g, now)


# ================================================================== what they make of it
def child(n):
    return n.age < 13


def nerve(n):
    """0..1: how much it takes to frighten them.  (Nobody knows quite how they will be until it happens: part of it is just theirs.)"""
    st, b = n.stats, n.body
    v = 0.46 + (st.get("courage", 0.62) - 0.62) * 1.5 + (st.get("willpower", 0.65) - 0.65) * 0.6 + (steady(n, "nerve") - 1.0) * 0.35 \
        + lean(n, "aggressive", "rebellious") * 0.09 + lean(n, "proud") * 0.06 + lean(n, "calm", "disciplined") * 0.1 + lean(n, "martial") * 0.1 \
        - lean(n, "anxious") * 0.2 - lean(n, "shy", "gentle") * 0.06
    v += {"soldier": 0.28, "guard": 0.2, "hunter": 0.1, "gunsmith": 0.1, "explorer": 0.1, "doctor": 0.05}.get(n.profession, 0.0)
    v += min(0.2, b.bac * 1.5) - b.pain * 0.15 - (1.0 - b.health()) * 0.2
    if child(n):
        v -= 0.3
    elif n.age < 17:
        v -= 0.07
    elif n.age > 68:
        v -= 0.04
    return clamp(v)


def knows(mgr, n, w, arch):
    """0..1: how well they know what that thing is, and what it does to people."""
    if w is None:
        return 1.0
    kind = WG.ARCH.get(arch, {}).get("kind", "melee")
    learnt = float((n.d.get("wknow") or {}).get(arch, 0.0))
    fam = WM.familiarity(n, w)
    tech = WM._town_tech(n, mgr)
    if kind == "melee":
        k = clamp(0.2 + tech) if arch == "shockstick" else 0.85 if arch == "whip" else 1.0
    elif kind == "gun":
        k = clamp(0.45 + tech * 1.6)
    else:
        k = clamp((tech - 0.3) * 1.7)
    if w.get("f") == "hollow":
        k = min(k, 0.22)                               # (nobody has seen the like - or lived to tell of it)
    k += fam * 0.8 + (0.3 if n.profession in ("gunsmith", "soldier", "tinkerer") and kind != "melee" else 0.0)
    if n.age < 8:
        k *= 0.6
    return clamp(max(k, learnt))


def learn_of(n, arch, k):
    """They have seen what it does."""
    if not arch:
        return
    r = n.d.setdefault("wknow", {})
    r[arch] = round(max(float(r.get(arch, 0.0)), k), 2)


def appraise(mgr, n, g, now):
    """How frightened of it they are now: what it is, whether it is meant, and their nerve (see the module's notes)."""
    h = g.h
    g.know = know = knows(mgr, n, h.w, h.arch)
    g.wf = wf = float((n.d.get("wfear") or {}).get(h.arch, 0.0))
    r = n.mind.rel.get(h.id) or {}
    g.like = like = float(r.get("like", 0.0))
    d = g.d
    if h.gun:
        real = h.thr * (1.0 if d < 16.0 else clamp(1.0 - (d - 16.0) / 40.0, 0.35, 1.0))
    else:
        real = h.thr * 1.4 * clamp(1.12 - max(0.0, d - h.reach * 0.6) * 0.24, 0.1, 1.12)
    dead = real * know + (0.4 if h.gun else 0.3) * (1.0 - know) + wf * 0.35
    if g.opening(now):
        dead *= {"dry": 0.4, "jam": 0.5, "reload": 0.55}.get(h.open_k, 0.6)
    g.dead = clamp(dead)
    # is it meant?
    if h.gun:
        mean = (0.06, 0.3, 0.95)[g.aim]
    else:
        mean = (0.05, 0.42 if d < h.reach + 0.7 else 0.28, 0.95)[g.aim]
    if g.aim == 1:
        mean += min(0.3, max(0.0, g.dwell - g.slow) * 0.045)       # (kept on them: it is no accident)
        if mgr.engaged.get(n.id, 0) > now:
            mean -= 0.12                               # (they are talking)
    hot = max(0.0, 1.0 - (now - h.shot) / 10.0) if h.gun else 0.0
    mean += hot * 0.3 + (0.35 if now - h.hurt < 40.0 else 0.0)
    if now - h.hurt > 40.0:
        mean -= max(0.0, like) * 0.5 + max(0.0, r.get("trust", 0.3) - 0.45) * 0.3
        if r.get("kin"):
            mean -= 0.35
        if n.d.get("party") and (h.id == mgr.s.player.id or (h.n is not None and h.n.d.get("party"))):
            mean -= 0.45
    mean += max(0.0, -like) * 0.25 + r.get("fear", 0.0) * 0.2
    if h.n is not None:
        if h.n.age < 13:
            mean -= 0.35
        elif h.n.profession in UNIFORM and h.n.town == n.town and like > -0.3:
            mean -= 0.3
    else:
        t = mgr.s.townreg.town_at(n.pos[0], n.pos[2])
        if t and mgr.s.player.standing(t["id"]) in ("hated", "hunted"):
            mean += 0.15
    if now - h.told < 30.0:
        mean += 0.25                                   # (told what to do at the point of it)
    if now - h.ease < 12.0:
        mean -= 0.25
    was = (n.d.get("gpn") or {}).get(h.id) or (0, 0)
    g.times = was[0]
    mean += was[1] * 0.12 - min(0.35, was[0] * 0.06) + g.harm * 0.3
    g.mean = clamp(mean, 0.02, 1.0)
    from . import trauma as TR
    g.F = clamp(g.dead * g.mean * (1.0 + 0.7 * wf + 0.6 * TR.level(n, None, h.id)), 0.0, 1.3)
    g.nerve = N = nerve(n)
    to = clamp(g.F * (1.38 - 0.85 * N), 0.0, 1.35)
    g.f += (to - g.f) * (0.65 if to > g.f else 0.14)
    g.peak = max(g.peak, g.f)
    if g.aim == 0 and not g.resp:
        return
    # the mind's side of it: it rises toward what this calls for, as long as it lasts
    m, what = n.mind, h.words() if know > 0.4 else "some strange thing"
    who = mgr.name_of(h.id)
    m.approach("fear", min(1.0, g.f * 0.95), 0.3, h.id, "%s is pointing %s at me" % (who, what), None, now)
    if know < 0.45 and g.f < 0.5:
        m.approach("curiosity", 0.5 * (1.0 - know), 0.25, h.id, "what is that thing %s has?" % who, None, now)
    hot_blood = lean(n, "aggressive") * 0.6 + lean(n, "proud") * 0.4 + min(0.3, was[0] * 0.08) + max(0.0, N - 0.5)
    if hot_blood > 0.15 and g.mean > 0.3:
        m.approach("anger", min(0.85, hot_blood * g.mean), 0.2, h.id, "being threatened", None, now)
    n.body.adrenaline = max(n.body.adrenaline, min(0.8, g.f * 0.6))


def _kin_here(mgr, n, h):
    """(whoever of theirs is close by, what they are to them): their child first, then a partner; for a child, their grown-up."""
    fam = n.d.get("family") or {}
    kids, best = set(fam.get("children") or ()), None
    par = {fam.get("mother"), fam.get("father")} - {None}
    for o in mgr.active.values():
        if o is n or o.id == h.id or not o.alive or math.dist(o.pos, n.pos) > 7.5:
            continue
        if n.age < 14:
            if o.age < 17:
                continue
            r = n.mind.rel.get(o.id) or {}
            k = 3.0 if o.id in par else 2.0 if r.get("kin") else 1.2 if r.get("like", 0.0) > 0.25 else 0.6 if o.profession in UNIFORM else 0.0
            tag = "adult"
        elif o.id in kids:
            k, tag = (3.0 if o.age < 16 else 1.5), "child"
        elif o.age < 9 and o.town == n.town and n.age > 17 and lean(n, "kind") > 0.35:
            k, tag = 0.8, "child"
        elif o.id == fam.get("spouse") or (n.mind.rel.get(o.id) or {}).get("romance", 0.0) > 0.55:
            k, tag = 1.6, "partner"
        else:
            continue
        k -= math.dist(o.pos, n.pos) * 0.12
        if k > 0.2 and (best is None or k > best[0]):
            best = (k, o, tag)
    return (best[1], best[2]) if best else None


def _own(mgr, n):
    """The weapon they would draw, if they have one they can work: (instance, how well)."""
    if n.age < 16 or n.d.get("collar"):
        return None
    _, inst = WM.best_weapon(n, None, mgr)
    if inst is None or WG.spec(inst) is None:
        return None
    return inst, WM.competence(n, inst, ctx=mgr)


def weigh(mgr, n, g, now):
    """{what they might do: how much it is them, here and now}."""
    t, h = n.tags, g.h
    T = lambda *ks: lean(n, *ks)
    f, N, d, aim = g.f, g.nerve, g.d, g.aim
    gun, opening = h.gun or g.know < 0.5, g.opening(now) or aim == 0
    kid, grown = child(n), n.age >= 16
    calm, anx = min(1.0, T("calm") + T("disciplined") * 0.4), min(1.0, T("anxious") + T("shy") * 0.3)
    proud, rough = T("proud", "aristocratic"), T("rough", "aggressive", "rebellious", "punk", "menacing")
    warm, drunk = T("kind", "gentle", "empathetic"), min(1.0, n.body.bac * 7.0)
    meek = clamp(1.25 - N * 1.6 + anx * 0.5 - proud * 0.25 - rough * 0.35)        # (how soon they go to pieces)
    near, far = clamp(1.0 - (d - 1.5) / 6.0), clamp((d - 5.0) / 9.0)
    lawful_hold = h.n is not None and h.n.profession in UNIFORM and h.n.town == n.town
    old = 1.0 if n.age > 64 else 0.0
    w = {}
    w["freeze"] = 0.32 + anx * 0.55 + ramp(f, 0.7, 1.15) * 0.35 + (0.15 if g.dwell < 1.5 else 0.0)
    w["up"] = (0.35 + 1.1 * ramp(f, 0.2, 0.6) - 0.35 * ramp(f, 1.0, 1.3)) if gun else 0.18 + 0.4 * ramp(f, 0.3, 0.8)
    w["away"] = (0.35 + 0.6 * ramp(f, 0.1, 0.45) * (1.0 - 0.6 * ramp(f, 0.8, 1.15))) * (0.8 if gun else 1.1) * (1.0 + near * 0.25)
    w["beg"] = 1.5 * ramp(f, 0.42, 0.95) * (0.3 + meek * 0.9 + old * 0.2)
    w["pray"] = (T("pious", "spiritual") + (0.4 if n.profession == "priest" else 0.0)) * 1.3 * ramp(f, 0.5, 0.95)
    w["cower"] = 1.5 * ramp(f, 0.5, 1.05) * (0.25 + meek * 0.9 + (0.5 if kid else 0.0)) * (1.0 if gun else 1.35) + g.shots * 0.25
    w["ward"] = 1.15 * ramp(f, 0.25, 0.7) * (0.35 + anx * 0.4 + near * 0.35) * (1.0 + 2.4 * g.wf) * (1.0 if gun else 1.35)
    w["run"] = (0.15 + 0.95 * ramp(f, 0.22, 0.7)) * (0.3 + far * 0.9 + (1.6 if opening else 0.0) + (0.0 if gun else 0.4) + T("impulsive") * 0.4) \
        * (0.6 if near > 0.6 and aim == 2 and gun and not opening else 1.0)
    w["talk"] = 0.0 if kid else (0.12 + calm * 0.8 + warm * 0.4 + T("outgoing") * 0.3 + T("intellectual", "bookish") * 0.25 + old * 0.2
                                   + (0.3 if n.profession in ("priest", "doctor", "teacher", "guard") else 0.0)) \
        * (1.0 - ramp(f, 0.85, 1.15)) * (0.6 + 0.3 * min(aim, 1) + 0.1 * (aim == 2))
    w["defy"] = 0.0 if kid else (proud * 0.45 + rough * 0.65 + drunk * 0.9 + max(0.0, N - 0.5) * 1.8 + (0.35 if n.profession in UNIFORM else 0.0)) \
        * (1.0 - ramp(f, 0.55, 1.0)) * (0.35 if lawful_hold else 0.95)
    if kid:
        w["sob"] = 0.9 * ramp(f, 0.25, 0.7)
    if g.kin is not None:
        if n.age < 14:
            w["behind"] = 2.6
        elif grown:
            w["shield"] = (2.7 if g.kin[1] == "child" else 1.5) * (0.6 + N * 0.6) * (1.0 - 0.5 * ramp(f, 1.0, 1.3))
    if g.know < 0.5 and g.wf < 0.1 and not g.shots and not g.harm:
        w["wonder"] = (0.6 - g.know) * (0.8 + T("curious") * 1.8 + (0.8 if kid else 0.0)) * 1.7 * (1.0 - ramp(f, 0.45, 0.75))
    if g.like > 0.3 and not g.shots and not g.harm:
        w["laugh"] = (g.like + 0.25) * (1.0 + T("funny", "cheerful") * 0.8) * 1.6 * (1.0 - ramp(f, 0.3, 0.6))
    if aim >= 1:
        w["scold"] = 0.0 if n.age < 10 else (0.32 + old * 0.4 + (0.55 if n.profession in ("gunsmith", "hunter") + UNIFORM else 0.0) + proud * 0.3 + calm * 0.2
                                             + min(0.6, g.times * 0.12)) * (1.0 - ramp(f, 0.3, 0.6)) * (1.35 if aim == 1 else 0.7)
    if grown and not lawful_hold and f < N + 0.55:
        own = _own(mgr, n)
        if own is not None and own[1] >= WM.CAN_FIRE:
            w["draw"] = max(0.0, (N - 0.4) * 1.7 + rough * 0.45 + T("martial") * 0.45 + (0.75 if n.profession in UNIFORM else 0.0) + (0.5 if opening else 0.0)
                            - (0.55 if aim == 2 and gun and d < 12.0 and not opening else 0.0)) * min(1.0, own[1] * 1.6) * (1.0 if g.mean > 0.3 else 0.2)
        if d < 3.4 and not n.d.get("collar"):
            w["rush"] = max(0.0, (N - 0.62) * 1.7 + rough * 0.35 + (0.9 if opening else 0.0) + (0.4 if n.profession in UNIFORM else 0.0)
                            - (0.35 if aim == 2 and not opening else 0.0)) * (1.0 if g.mean > 0.4 else 0.15)
    if anx > 0.55 and f > 0.95:
        w["faint"] = 0.16
    if g.wins:
        w["up"] *= 1.35                                # (they did as they were told, and they are still alive)
    if aim < 2:
        # carried on them rather than aimed: they would sooner be elsewhere than on their knees
        for k, x in (("up", 0.6), ("beg", 0.5), ("cower", 0.6), ("ward", 0.7), ("away", 1.2), ("talk", 1.2)):
            w[k] *= x
    if kid:
        w = {k: v for k, v in w.items() if k in CHILD}
    return w


def choose(mgr, n, g, now, but=None):
    """One of them: the more it is them the likelier, but nobody is the same every time."""
    w = weigh(mgr, n, g, now)
    if but in w:
        w[but] *= 0.72 if but not in ("up", "behind", "shield") else 1.05
    ks = [k for k in w if w[k] > 0.02]
    return random.choices(ks, [(w[k] * steady(n, k)) ** 1.9 for k in ks])[0] if ks else "away"


# ================================================================== what is seen of it
def overlay(n, pose, secs, fear, now, side=None):
    """A moment's gesture on top of whatever they are doing."""
    wp = getattr(n, "wp", None)
    if wp is not None and wp[2] is None:
        return
    n.wp = [pose, now, now + secs, clamp(fear), side or (1 if hash64(n.id, "side", int(now)) & 1 else -1)]


def show(n, pose, fear, now, side=1):
    wp = getattr(n, "wp", None)
    if wp is None or wp[0] != pose or wp[2] is not None:
        n.wp = [pose, now, None, clamp(fear), side]
    else:
        wp[3] = clamp(fear)


def snap(n, now):
    """What the browser needs of it: [pose, how long already, how frightened, which side]."""
    wp = getattr(n, "wp", None)
    if wp is None:
        return None
    if wp[2] is not None and now > wp[2]:
        n.wp = None
        return None
    out = [wp[0], round(max(0.0, now - wp[1]), 2), round(wp[3], 2), wp[4]]
    on = getattr(n, "wp_on", None)                     # (on whom, and where on them: ai/aftermath.py)
    return out + list(on[1:]) if on is not None and on[0] == wp[0] else out


def face(n, now):
    """The face that goes with it, or None (their own feelings')."""
    fc = getattr(n, "gp_face", None)
    return fc[0] if fc is not None and now < fc[1] else None


LOUD = {"fetch", "bang_down", "protest", "after_anger", "draw", "rush", "plead_for"}


def speak(mgr, n, key, g=None, now=None, also=(), force=False, by=None, them=None, kin=None):
    """Something they would say here (gunpoint_lines.py) - not all at once: one voice at a time in a crowd."""
    now = mgr.now() if now is None else now
    if not force and (now - mgr.gp_said < 0.8 or now - getattr(n, "gp_spoke", -1e9) < 2.6):
        return False
    h = g.h if g is not None else mgr.gp_h.get(by)
    hid = h.id if h is not None else by
    plain = g is None or g.know > 0.4
    known = (n.mind.rel.get(hid) or {}).get("familiarity", 0.0) > 0.12
    f = {"who": mgr.name_of(hid) if hid and known else None,
         "w": (h.words() if plain else "that thing") if h is not None and h.inst is not None else "that",
         "gun": (h.noun() if plain else "thing") if h is not None and h.inst is not None else "weapon",
         "kin": kin or (_kin_word(mgr, n, g) if g is not None else None), "trade": (n.profession or "").replace("_", " ") or None, "them": them}
    text = GL.line(n, key, n.mind.rel.get(hid) if hid and known else None, also=also, **f)
    if not text:
        return False
    n.gp_spoke = mgr.gp_said = now
    if key in ("run", "shot"):
        mgr.shout(n, text, "scream")                   # (heard a long way: it brings the guards, and frightens people)
    elif key in LOUD:
        mgr.shout(n, text, "shout")
    else:
        mgr.say(n, text)
    return True


def _kin_word(mgr, n, g):
    """Whom they would name: the one beside them, else one of their own at home."""
    if g.kin is not None and n.age >= 14:
        return mgr.name_of(g.kin[0].id)
    fam = n.d.get("family") or {}
    for k in list(fam.get("children") or ()) + [fam.get("spouse")]:
        sm = mgr.index.get(k) if k else None
        if sm and sm.get("alive"):
            return mgr.name_of(k)
    return None


# ================================================================== standing there
def _slide(mgr, n, ux, uz, v):
    """A step or two that way without turning round (the step itself is npcs.py's): False if there is no floor to step onto
    or something in the way."""
    x, z = n.pos[0] + ux * 0.75, n.pos[2] + uz * 0.75
    cx, cz, cy = int(math.floor(x)), int(math.floor(z)), int(math.floor(n.pos[1] + 0.05))
    for dy in (0, -1, 1):
        ok = nav.node_ok(mgr.s.world, cx, cy + dy, cz)
        if ok and -1.05 < ok[0] - n.pos[1] < 0.62 and ok[1] >= nav.DUCK_H:
            n.vel[0], n.vel[2] = ux * v * 2.0, uz * v * 2.0        # (halved again before it is moved)
            return True
    return False


def _turn(n, yaw, rate=1.0):
    d = (yaw - n.yaw + math.pi) % math.tau - math.pi
    n.yaw += d * min(1.0, rate)


def cover_from(mgr, n, frm, lo=5.0, hi=15.0):
    """Somewhere to run to where whoever is at frm cannot see them; else simply away."""
    dx, dz = n.pos[0] - frm[0], n.pos[2] - frm[2]
    a0 = math.atan2(dz, dx)
    y = int(math.floor(n.pos[1] + 0.05))
    eye, best = (frm[0], frm[1] + 1.6, frm[2]), None
    for i in range(14):
        a = a0 + random.uniform(-1.5, 1.5)
        r = random.uniform(lo, hi)
        c = nav.nearest_standable(mgr.s.world, int(math.floor(n.pos[0] + math.cos(a) * r)), y, int(math.floor(n.pos[2] + math.sin(a) * r)), 2)
        if c is None:
            continue
        d1, d0 = math.dist(c, frm), math.dist(c, n.pos)
        if d1 < 4.0:
            continue
        hid = P.raycast_visibility(mgr.s.world, eye, (c[0] + 0.5, c[1] + 0.9, c[2] + 0.5)) < 0.2
        k = (3.0 if hid else 0.0) + min(d1, 18.0) * 0.09 - d0 * 0.06 - abs(a - a0) * 0.25
        if best is None or k > best[0]:
            best = (k, c, hid)
    return (tuple(best[1]), best[2]) if best else (None, False)


@A.register
class AtGunpoint(A.Action):
    """Somebody has a weapon on them.  by: whose; mode: what they do first, if it has been settled already (an order)."""
    name = "gunpoint"
    label = "at gunpoint"
    group = "safety"
    interruptible = False

    def start(self, npc, ctx):
        g = getattr(npc, "gp", None)
        if g is None:
            return False
        now = ctx.now()
        self.stage, self.mode, self.mt, self.until, self.talk, self.did, self.dest = "held", None, 0.0, 0.0, 0.0, False, None
        self.side = 1 if hash64(npc.id, "side") & 1 else -1
        self.left, self.easy, self.gone, self.near_d = 0, 0.0, False, None
        npc.vel[0] = npc.vel[2] = 0.0
        npc.pose = None
        g.kin = _kin_here(ctx, npc, g.h)
        npc.mind.feel("surprise", 0.35, g.h.id, "%s has a weapon on me" % ctx.name_of(g.h.id), None, now)
        m = self.kw.get("mode")
        if m is None and g.blind and now - getattr(npc, "struck_t", -1e9) < 3.0:
            m = "cower" if child(npc) else random.choice(["run", "run", "flat"])      # (hit from behind: no standing there for more)
        if m is None:
            m = "blind" if g.blind and not child(npc) else "freeze" if g.f > 0.3 and random.random() < 0.75 else choose(ctx, npc, g, now)
            if m == "freeze":
                self._set(npc, ctx, g, m, now, say=False)
                self.until = random.uniform(0.35, 0.95) + lean(npc, "anxious") * 0.8
                if random.random() < 0.6:
                    speak(ctx, npc, "jolt", g, now)
                return True
        self._set(npc, ctx, g, m, now)
        return True

    # ---- what they do now
    def _set(self, npc, ctx, g, mode, now, say=True):
        if mode == "faint":
            from ..sim import struck as STRUCK
            ctx.shout(npc, "Oh...", "gasp")
            STRUCK.down(ctx, npc, now, random.uniform(5.0, 8.0))
            mode = "sob"
        if mode in ("draw", "rush"):
            npc.gp_want = ("brandish" if mode == "draw" else "fight", g.h.id)
            if say:
                speak(ctx, npc, mode, g, now, force=True)
            self.stage = "done"
            return
        if mode in ("run", "go", "leave"):
            self.dest = None
            if not self._route(npc, ctx, g, mode):
                npc.d["flee_fail"] = now
                mode = "wall" if g.aim else "cower"
        elif mode == "behind" and g.kin is None:
            mode = "sob"
        elif mode == "shield" and g.kin is None:
            mode = "defy"
        if mode not in MOVES:
            if self.mover is not None:
                self.mover.release_doors(ctx.world, npc)
            self.mover = self.search = None
        pose, label, fc, line, secs, gap = MODES[mode]
        fresh = mode != self.mode
        self.mode, self.mt, self.did = mode, 0.0 if fresh else self.mt, False
        self.until = self.mt + random.uniform(*secs)
        self.label = label
        npc.d["activity"] = label
        npc.crouch = False
        npc.anim = "idle"
        show(npc, pose, g.f, now, self.side)
        if say and line and (fresh or random.random() < 0.5):
            key, also = line, []
            if mode == "up" and not g.h.gun:
                key = "up_blade"
            elif mode == "scold" and g.times >= 3:
                key = "again"
            elif g.wf > 0.25 and mode in ("ward", "cower"):
                also.append("feared")
            if speak(ctx, npc, key, g, now, also=also):
                self.talk = now + gap * random.uniform(0.8, 1.5)
        if now >= self.talk:
            self.talk = now + gap * random.uniform(0.5, 1.2)

    def _route(self, npc, ctx, g, mode):
        frm = ctx.known_pos(npc, g.h.id, 20.0) or g.h.pos
        if npc.age < 13 and g.kin is not None and mode == "run":
            o = g.kin[0]
            self.dest = (A.feet_cell(o), True)
        else:
            sp = ctx.shelter_spot(npc, g.h.id) if hasattr(ctx, "shelter_spot") and not ctx.indoors(npc) and npc.town else None
            if sp is not None and math.dist(sp, npc.pos) < 22.0 and math.dist(sp, frm) > 5.0:
                self.dest = (tuple(int(v) for v in sp), True)
            else:
                self.dest = cover_from(ctx, npc, frm)
        c = self.dest[0]
        return c is not None and self.go(npc, ctx, c, near=0.8, run=mode == "run", max_nodes=2500)

    def step(self, npc, ctx, dt):
        now = ctx.now()
        self.t += dt
        self.mt += dt
        if self.stage == "done":
            return "done"
        g = getattr(npc, "gp", None)
        if self.stage == "after":
            return self._after(npc, ctx, dt, now)
        if g is None:
            return "done"
        end = self._over(npc, ctx, g, now)
        if end is not None:
            return self._ends(npc, ctx, g, end, now)
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        # something has happened: they judge it again
        poke, g.poke = g.poke, None
        if g.order is not None:
            m, g.order = g.order, None
            self._set(npc, ctx, g, m, now)
        elif poke is not None and self.mode not in ("run", "purse", "drop"):
            self._poked(npc, ctx, g, poke, now)
        elif self.mt >= self.until:
            self._think(npc, ctx, g, now)
        if self.stage == "done":
            return "done"
        self._do(npc, ctx, g, dt, now)
        if self.stage == "done":
            return "done"
        npc.wp[3] = clamp(g.f)
        if self.talk and now >= self.talk:
            _, _, _, line, _, gap = MODES[self.mode]
            self.talk = now + gap * random.uniform(0.8, 1.7)
            if line and g.off < 3.0:
                speak(ctx, npc, "tired" if self.mode in ("up", "blind") and self.mt > 13.0 and random.random() < 0.5 else line, g, now,
                      also=("feared",) if g.wf > 0.25 else ())
        fc = MODES[self.mode][2]
        npc.gp_face = ((fc[0], round(clamp(fc[1] + g.f * 0.45), 2)), now + 0.3)
        # it has turned out to be nothing much: back to what they were doing, with half an eye on it
        self.easy = self.easy + dt if g.f < 0.2 and self.mode not in MOVES else 0.0
        if self.easy > 3.0:
            g.resp, g.mild = False, now + random.uniform(10.0, 20.0)
            return "done"
        return "run"

    def _over(self, npc, ctx, g, now):
        h = g.h
        if self.gone:
            return "gone"
        if not h.out and now - h.gone > 0.7:
            return "lowered"
        pos = ctx.entity_pos(h.id)
        if pos is None or not ctx.entity_alive(h.id) or (h.n is not None and h.n.body.unconscious):
            return "fell"
        d = math.dist(pos, npc.pos)
        if self.mode == "hide":
            return "gone" if self.mt > self.until and g.off > 3.0 else None
        if g.off > 3.0 and (_aware(npc, h.id) < 0.1 or d > 30.0):
            return "gone"
        if g.off > 4.5 + g.peak * 3.5 + (3.0 if self.mode in GIVEN_UP and d < 6.0 else 0.0) and self.mode not in ("run", "go", "leave"):
            return "off"
        return None

    def _ends(self, npc, ctx, g, why, now):
        if why == "off" and math.dist(g.h.pos, npc.pos) < 12.0 and self.mode != "leave" and g.peak > 0.25 and not g.like > 0.4:
            # it is off them, but it is still there: they do not wait for it to come round again
            self._set(npc, ctx, g, "leave", now)
            if self.mode == "leave":
                return "run"
        self.over_by = g.h.id
        self.peak, self.shots, self.was_kin, self.low = g.peak, g.shots, g.kin, g.like
        self.gone_d = math.dist(g.h.pos, npc.pos)
        self.why = why
        close(ctx, npc, now)
        if self.peak < 0.22 or self.mode in ("laugh", "scold", "wonder"):
            return "done"
        self.stage = "after"
        self.left = 1 + (1 if self.peak > 0.75 and random.random() < 0.6 else 0)
        return self._after(npc, ctx, 0.0, now, first=True)

    def _poked(self, npc, ctx, g, why, now):
        """A shot, a step closer, the magazine out of it, someone else's weapon..."""
        if why in ("shot", "hurt"):
            m = choose(ctx, npc, g, now, but=self.mode)
            if m in ("talk", "defy", "scold", "laugh", "wonder", "freeze", "up", "away") and random.random() < 0.75:
                m = "flat" if g.h.gun and not child(npc) and random.random() < 0.35 + 0.3 * (npc.profession in UNIFORM) else \
                    "run" if random.random() < 0.5 else "cower"
            self._set(npc, ctx, g, m, now, say=False)
            speak(ctx, npc, "shot", g, now, force=random.random() < 0.5)
            return
        if why in ("dry", "jam", "reload"):
            w = weigh(ctx, npc, g, now)
            m = max(("run", "rush", "draw", self.mode), key=lambda k: w.get(k, 0.0) * steady(npc, k) * random.uniform(0.8, 1.2))
            if m != self.mode:
                self._set(npc, ctx, g, m, now, say=False)
                if why == "dry" and m != "run":
                    speak(ctx, npc, "dry", g, now)
            return
        if why == "closer":
            if self.mode in ("talk", "up", "wonder", "scold", "freeze") and random.random() < 0.7:
                self._set(npc, ctx, g, "away", now, say=False)
                speak(ctx, npc, "closer", g, now)
            return
        self._think(npc, ctx, g, now)

    def _think(self, npc, ctx, g, now):
        g.kin = _kin_here(ctx, npc, g.h)
        if self.mode in ("run", "leave", "go"):
            self.until = self.mt + 10.0
            return
        if self.mode == "blind" and g.blind:
            self.until = self.mt + 3.0
            return
        if self.mode in ("kneel", "flat") and g.aim == 2 and random.random() < 0.7:
            self.until = self.mt + random.uniform(4.0, 9.0)       # (told to, with it still on them: they stay there)
            return
        self._set(npc, ctx, g, choose(ctx, npc, g, now, but=self.mode), now)

    def _do(self, npc, ctx, g, dt, now):
        m = self.mode
        hp = (ctx.known_pos(npc, g.h.id, 8.0) if not g.blind else None) or g.h.pos
        dx, dz = npc.pos[0] - hp[0], npc.pos[2] - hp[2]
        d = math.hypot(dx, dz) or 1e-3
        ux, uz = dx / d, dz / d
        at = math.atan2(ux, uz)                        # (facing them)
        k = 1.0 - math.exp(-dt * 7.0)
        if m not in ("run", "go", "leave", "blind", "ward", "flat"):
            _turn(npc, at, k)
            npc.look = ("ent", g.h.id)
        if self.near_d is None or d > self.near_d:
            self.near_d = d
        elif d < self.near_d - 1.6 and d < 5.0 and g.aim:
            g.poke, self.near_d = g.poke or "closer", d
        if m == "away":
            want = (13.0 if g.h.gun else 7.0)
            if d < want and self.mt > 0.25:
                v = 0.55 + g.f * 0.55 + (0.25 if d < 2.5 else 0.0)
                for a in (0.0, 0.6 * self.side, -0.6 * self.side, 1.2 * self.side, -1.2 * self.side):
                    if _slide(ctx, npc, ux * math.cos(a) - uz * math.sin(a), uz * math.cos(a) + ux * math.sin(a), v):
                        break
                else:
                    self._set(npc, ctx, g, "wall", now)
            elif d >= want and g.f > 0.25:
                self._set(npc, ctx, g, "run" if g.f > 0.55 else "leave", now)
        elif m == "ward":
            _turn(npc, at + self.side * 1.05, k)
            npc.look = None
            if d < 3.0:
                _slide(ctx, npc, ux, uz, 0.35)
        elif m == "blind":
            npc.look = ("yaw", npc.yaw + self.side * 1.1) if self.mt > 3.2 else None
            if not g.blind:
                self._think(npc, ctx, g, now)
        elif m == "flat":
            npc.look = None
        elif m in ("run", "go", "leave"):
            r = self.move(npc, ctx, dt)
            fast = m == "run" or (m == "go" and d > 7.0)
            npc.anim = ("run" if fast else "walk") if self.mover is not None else "idle"
            if fast and self.mover is not None:
                self.mover.speed = npc.walk_speed() * 2.3
            npc.look = ("ent", g.h.id) if m != "run" and int(self.mt * 0.7) % 3 == 0 else None
            if m == "run":
                r = _chase().flight(self, npc, ctx, dt, r, g.h.id, now)       # (on, if whoever it is comes after them)
            if r in ("arrived", "stuck", "away"):
                if r == "stuck":
                    npc.d["flee_fail"] = now
                if m == "leave" or (npc.age < 13 and g.kin is not None):
                    self._set(npc, ctx, g, "behind" if g.kin is not None and npc.age < 13 else "hide", now)
                elif m == "go" and d > 10.0:
                    self.gone = True
                else:
                    self._set(npc, ctx, g, "hide" if d > 4.0 else "cower", now)
        elif m == "hide":
            npc.crouch = True
            npc.look = ("pos", (hp[0], hp[1] + 1.5, hp[2])) if int(self.mt * 0.5) % 2 else None
        elif m == "behind":
            o = g.kin[0]
            ox, oz = o.pos[0] - hp[0], o.pos[2] - hp[2]
            od = math.hypot(ox, oz) or 1.0
            tx, tz = o.pos[0] + ox / od * 0.72 - npc.pos[0], o.pos[2] + oz / od * 0.72 - npc.pos[2]
            self._to(npc, ctx, tx, tz, 2.6 if math.hypot(tx, tz) > 1.4 else 1.3)
        elif m == "shield":
            o = g.kin[0]
            ox, oz = hp[0] - o.pos[0], hp[2] - o.pos[2]
            od = math.hypot(ox, oz) or 1.0
            tx, tz = o.pos[0] + ox / od * 0.85 - npc.pos[0], o.pos[2] + oz / od * 0.85 - npc.pos[2]
            if od > 1.6:
                self._to(npc, ctx, tx, tz, 2.4 if math.hypot(tx, tz) > 1.4 else 1.2)
        elif m == "defy" and d > 1.7 and g.nerve > 0.7 and 0.6 < self.mt < 1.5:
            _slide(ctx, npc, -ux, -uz, 0.6)            # (a step towards it)
        elif m == "wonder" and d > 1.8 and self.mt > 1.0 and lean(npc, "curious") > 0.45:
            _slide(ctx, npc, -ux, -uz, 0.45)
        elif m == "drop":
            if self.mt > 1.0 and not self.did:
                self.did = True
                lay_down(ctx, npc)
        elif m == "purse":
            if self.mt > 1.5 and not self.did:
                self.did = True
                hand_over(ctx, npc, g, now)

    def _to(self, npc, ctx, tx, tz, v):
        """A short way over there, keeping their face to it."""
        td = math.hypot(tx, tz)
        if td > 0.18:
            _slide(ctx, npc, tx / td, tz / td, min(v, td * 4.0))

    # ---- it is over
    def _after(self, npc, ctx, dt, now, first=False):
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        npc.crouch = False
        if getattr(npc, "gp", None) is not None and npc.gp.dwell > 0.3 and npc.gp.aim:
            npc.gp.resp = False                        # (it has come round again)
            return "done"
        if first or self.mt >= self.until:
            if self.left <= 0:
                return "done"
            self.left -= 1
            a = self._how(npc, ctx)
            pose, self.label, fc, line, secs = AFTER[a]
            self.mt, self.until, self.amode, self.fc = 0.0, random.uniform(*secs), a, fc
            npc.d["activity"] = self.label
            if a == "comfort" and self.was_kin is not None and getattr(self.was_kin[0], "age", 30) < 10:
                pose = "cradle"                        # (down on a knee to hold a little one)
            show(npc, pose, self.peak, now, self.side)
            kin = ctx.name_of(self.was_kin[0].id) if self.was_kin is not None else None
            speak(ctx, npc, line, None, now, by=self.over_by, kin=kin, force=a in ("shout", "comfort"))
        a = self.amode
        if a == "shout":
            p = ctx.known_pos(npc, self.over_by, 8.0)
            if p is not None:
                _turn(npc, math.atan2(-(p[0] - npc.pos[0]), -(p[2] - npc.pos[2])), dt * 6.0)
                npc.look = ("ent", self.over_by)
        elif a == "comfort" and self.was_kin is not None:
            o = self.was_kin[0]
            tx, tz = o.pos[0] - npc.pos[0], o.pos[2] - npc.pos[2]
            td = math.hypot(tx, tz) or 1.0
            _turn(npc, math.atan2(-tx, -tz), dt * 6.0)
            npc.look = ("ent", o.id)
            if td > 0.62:
                _slide(ctx, npc, tx / td, tz / td, min(1.6, td * 2.0))
        else:
            npc.look = None
        npc.gp_face = ((self.fc[0], round(clamp(self.fc[1] + self.peak * 0.2), 2)), now + 0.3)
        return "run"

    def _how(self, npc, ctx):
        t, k = npc.tags, self.peak
        T = lambda *ks: lean(npc, *ks)
        N = nerve(npc)
        w = {"relief": 0.9, "sag": 1.1 * ramp(k, 0.35, 0.8), "brow": 0.6, "sink": 1.0 * ramp(k, 0.65, 1.1) * (0.6 + T("anxious") * 0.6),
             "sob": ramp(k, 0.5, 1.0) * (0.3 + T("anxious", "gentle", "shy") * 0.9 + (1.4 if npc.age < 14 else 0.0)),
             "shake": 1.0 * ramp(k, 0.4, 0.9), "nervous": 0.35 + T("funny", "outgoing") * 0.5, "thanks": T("pious", "spiritual") * 0.9,
             "shout": (T("proud", "aggressive", "rough") * 1.3 + max(0.0, N - 0.5) * 1.5 + npc.mind.emotions.get("anger", 0.0) * 0.5)
             * (1.0 if self.gone_d > 4.0 or N > 0.6 else 0.35) * (1.0 if npc.age > 11 else 0.0)}
        if npc.id in getattr(ctx, "law_done", ()) and ctx.now() - ctx.law_done[npc.id] < 60.0:
            w["shout"] *= 0.2                           # (they had it coming, and they know it: ai/law.py)
            w["nervous"] *= 0.5
        if self.shots:
            w["pat"] = 2.2
        if self.was_kin is not None and npc.age >= 16:
            w["comfort"] = 2.8 if self.was_kin[1] == "child" else 1.4
        last = getattr(self, "amode", None)
        w.pop(last, None)
        return max(w, key=lambda x: w[x] * steady(npc, "a" + x) * random.uniform(0.75, 1.25))

    def stop(self, npc, ctx):
        super().stop(npc, ctx)
        npc.crouch = False
        npc.wp = None
        npc.gp_face = None


def lay_down(mgr, n):
    """Their weapon on the ground at their feet."""
    if n.held and mgr._drop_held(n, "surrender"):
        n.wdrawn = False
        return True
    _, inst = WM.best_weapon(n, None, mgr)
    for i, s in enumerate(n.inv.slots):
        if s is not None and s is inst and WG.spec(s) is not None:
            part = n.inv.take_slot(i, 1)
            if part:
                mgr._let_fall(n, part, "surrender", n.id)
                return True
    return False


# ================================================================== afterwards
def close(mgr, n, now):
    """It is over: what stays of it - a memory, the relation, a little fear of the thing, something to tell a guard."""
    g = getattr(n, "gp", None)
    n.gp = None
    mgr.gp_live.discard(n.id)
    if g is None or not g.did:
        return
    h, k = g.h, g.peak
    pid = mgr.s.player.id
    was = n.d.setdefault("gpn", {})
    r = was.get(h.id) or [0, 0]
    was[h.id] = [r[0] + (0 if g.harm else 1), r[1] + (1 if g.harm else 0)]
    if len(was) > 12:
        was.pop(next(iter(was)))
    if k < 0.2:
        return
    who, what = mgr.name_of(h.id), h.words() if g.know > 0.4 else "some strange thing"
    m, t = n.mind, n.tags
    guard = h.n is not None and h.n.profession in UNIFORM and h.n.town == n.town
    s = 0.35 if guard or g.like > 0.5 else 1.0
    text = ("%s robbed me with %s" if g.robbed else "%s pointed %s at me" if h.gun else "%s came at me with %s") % (who, what)
    where = [round(v) for v in n.pos]
    mem = m.remember(now, "threat", text, h.id, where, -(0.25 + 0.6 * min(1.0, k)) * s, min(1.0, 0.3 + 0.55 * k) * (0.6 + 0.4 * s),
                     tags=["crime", ROBBERY if g.robbed else THREAT, "weapon", str(h.arch)])
    m.adjust(h.id, like=-(0.05 + 0.3 * k) * s, trust=-(0.08 + 0.35 * k) * s, fear=(0.06 + 0.35 * k) * s)
    if k > 0.4 and not guard and g.like < 0.6:
        from . import trauma as TR
        TR.add(n, "threatened", h.id, 0.05 + 0.14 * k, now, cue=h.words())
        wf = n.d.setdefault("wfear", {})
        wf[h.arch] = round(min(0.55, float(wf.get(h.arch, 0.0)) + 0.03 + 0.06 * k), 3)
    if guard or n.profession in UNIFORM or n.age < 10 or k < 0.3:
        return
    duty = lean(n, "lawful") * 0.8 + lean(n, "community") * 0.4 + 0.35 + k * 0.4 - lean(n, "rebellious") * 0.4 - max(0.0, g.like) * 1.2 \
        - (m.rel_of(h.id).get("fear", 0.0) * 0.35)
    if duty > 0.45:
        m.intents.add("report", min(1.3, 0.4 + duty * 0.8), now, target=h.id, about=mem["id"],
                      data={"crime": ROBBERY if g.robbed else THREAT, "pos": where, "victim": n.id}, ttl=1200.0)
    if h.id == pid and g.like < 0.4:
        town = mgr.s.townreg.town_at(n.pos[0], n.pos[2])
        if town is not None:
            mgr.s.player.add_rep([town["id"]], -1.5 - 2.5 * k, "menace", 0.08)


# ================================================================== everyone else who sees it
def _saw(n, key, now, gap):
    rec = getattr(n, "gp_seen", None)
    if rec is None:
        rec = n.gp_seen = {}
    if now - rec.get(key, -1e9) < gap:
        return False
    rec[key] = now
    if len(rec) > 40:
        for k in sorted(rec, key=rec.get)[:20]:
            rec.pop(k, None)
    return True


def _around(mgr, h, now):
    """Those who see it, and are not the one it is on."""
    on = [mgr.active[i] for i in h.on if i in mgr.active]
    bad = [v for v in on if v.gp is not None and v.gp.dwell > 0.7 and v.gp.F > 0.2]
    guard = h.n is not None and h.n.profession in UNIFORM
    fighting = h.n is not None and h.at is not None and h.at not in mgr.active and h.at != mgr.s.player.id       # (a beast)
    if fighting or (h.n is not None and h.at == mgr.s.player.id):
        return
    out = now - h.since > 1.2
    for n in mgr.active.values():
        if n.id == h.id or n in on or not _can(n):
            continue
        d = math.dist(n.pos, h.pos)
        if d > 24.0 or _aware(n, h.id) < 0.5:
            continue
        g = getattr(n, "gp", None)
        if g is not None and g.resp:
            continue
        if bad:
            v = min(bad, key=lambda v: math.dist(v.pos, n.pos))
            if _saw(n, (h.id, "threat"), now, 45.0):
                mgr.gp_q.append((now + random.uniform(0.2, 1.7), n.id, _bystand, {"hid": h.id, "vid": v.id, "guard": guard}))
        elif out and d < 13.0 and not guard and not (n.profession in UNIFORM and h.gun):
            if _saw(n, (h.id, h.w["id"] if h.w else h.arch), now, 120.0):
                mgr.gp_q.append((now + random.uniform(0.3, 3.0), n.id, _notice, {"hid": h.id}))


def _busy(mgr, n):
    """Something that is not dropped for a look."""
    br = mgr.brains.get(n.id)
    if br is None:
        return True
    cur = br.current
    return cur is not None and (getattr(cur, "pinned", False) or cur.group in ("combat", "safety") or cur.name in ("sleep", "leashed", "displayed"))


def _notice(mgr, n, now, hid):
    """A weapon carried in the open, on nobody: some look, some mind, most walk on."""
    h = mgr.gp_h.get(hid)
    if h is None or not h.out or _busy(mgr, n) or getattr(n, "wp", None) is not None:
        return
    d = math.dist(n.pos, h.pos)
    if d > 13.0 or getattr(mgr.brains[n.id].current, "name", None) in ("attend", "handle", "vend"):
        return                                         # (they are being shown it; they have one of their own in their hands; they sell them)
    t = n.tags
    T = lambda *ks: lean(n, *ks)
    know = knows(mgr, n, h.w, h.arch)
    like = (n.mind.rel.get(hid) or {}).get("like", 0.0)
    wf = float((n.d.get("wfear") or {}).get(h.arch, 0.0))
    cool = WM.coolness(n, h.w) if h.w is not None else 0.0
    av = WM.aversion(n)
    N = nerve(n)
    kid = n.age < 13
    own = (mgr.index.get(n.id) or {}).get("job")
    here = mgr.s.townreg.building_at(h.pos[0], h.pos[2])
    shop = here is not None and here.get("key") == own and here.get("store") and here.get("store") not in ("gunsmith", "armory", "armorer", "weapons")
    w = {None: 0.9, "admire": max(0.0, cool * 1.2 - av * 0.5) + (0.7 if n.profession in ("gunsmith", "hunter", "armorer") else 0.0) + (0.5 if kid else 0.0),
         "disapprove": max(0.0, av * 0.9 + 0.15) + (0.35 if n.age > 64 else 0.0) - T("rough", "martial") * 0.5,
         "tense": max(0.0, 0.8 - N) * WG.threat(h.inst) if h.w is not None else 0.2, "envy": max(0.0, cool * 0.5) * T("greedy", "flashy")}
    if know < 0.45:
        w["wonder"] = (0.7 - know) * (1.0 + T("curious") * 1.5 + (0.6 if kid else 0.0))
    if shop:
        w["shop"] = 2.2
    if n.profession in UNIFORM:
        w = {"watchful": 2.0, None: 0.8}               # (a blade or a prod: their eye on it - a gun they see to themselves)
    elif wf > 0.2:
        w = {"tense": 1.0 + wf}
    if like > 0.5:
        for k in ("disapprove", "tense", "watchful"):
            if k in w:
                w[k] *= 0.4
    a = max(w, key=lambda k: w[k] * steady(n, "n%s" % k) * random.uniform(0.7, 1.3))
    if a is None:
        return
    n.look = ("ent", hid)
    n.look_t = now
    f = {"tense": 0.4 + wf * 0.5}.get(a, 0.1)
    pose, secs = {"admire": ("admire", 3.2), "disapprove": ("disapprove", 3.4), "tense": ("wary", 2.4), "envy": ("admire", 2.4), "wonder": ("wonder", 3.8),
                  "shop": ("scold", 3.6), "watchful": ("ready", 3.0)}[a]
    moving = math.hypot(n.vel[0], n.vel[2]) > 0.5
    speak(mgr, n, a, None, now, by=hid, also=("kid_near",) if any(o.age < 12 and math.dist(o.pos, n.pos) < 6 for o in mgr.active.values() if o is not n) else ())
    br = mgr.brains.get(n.id)
    if a in ("shop", "wonder", "admire") and not moving and br is not None and br.current is not None and br.current.interruptible and d < 8.0:
        br.switch(Bystander(kind=a, by=hid, victim=None), mgr)
    else:
        overlay(n, pose, secs, f, now)
        fc = {"admire": ("curious", 0.6), "disapprove": ("disgusted", 0.45), "tense": ("worried", 0.5), "envy": ("curious", 0.4), "wonder": ("curious", 0.8),
              "watchful": ("angry", 0.2)}.get(a)
        if fc:
            n.gp_face = (fc, now + secs)


def _bystand(mgr, n, now, hid, vid, guard):
    """Someone has a weapon on somebody else, and they have seen it."""
    h, v = mgr.gp_h.get(hid), mgr.active.get(vid)
    if h is None or not h.out or v is None or _busy(mgr, n):
        return
    if getattr(n, "gp", None) is not None and n.gp.resp:
        return
    t = n.tags
    T = lambda *ks: lean(n, *ks)
    d, N = math.dist(n.pos, h.pos), nerve(n)
    know = knows(mgr, n, h.w, h.arch)
    r, rv = n.mind.rel.get(hid) or {}, n.mind.rel.get(vid) or {}
    fam = n.d.get("family") or {}
    close_ = 1.2 if (rv.get("kin") or vid == fam.get("spouse") or vid in (fam.get("children") or ())) else max(0.0, rv.get("like", 0.0)) + rv.get("romance", 0.0)
    f = clamp((h.thr * know + 0.35 * (1 - know)) * (0.55 if h.gun else 0.35) * (1.4 - N) * (1.0 if d < 14 else 0.7) + float((n.d.get("wfear") or {}).get(h.arch, 0.0)) * 0.4)
    who = mgr.name_of(hid)
    n.mind.feel("fear", f * 0.5, hid, "%s has %s on %s" % (who, h.words() if know > 0.4 else "something", mgr.name_of(vid)), None, now)
    if not guard and n.age >= 8 and know > 0.35:
        SOCIETY.witnessed(mgr, n, THREAT, hid, vid, v.pos, now)
        n.mind.adjust(hid, like=-0.12 - 0.25 * close_, trust=-0.2)
    if n.profession in UNIFORM:
        return                                         # (a guard covers them: ai/brain.py, armed_stranger)
    kid = n.age < 13
    mine = None
    if n.age >= 18:
        for cid in fam.get("children") or ():
            c = mgr.active.get(cid)
            if c is not None and c.age < 12 and c.alive and math.dist(c.pos, n.pos) < 9.0 and cid != vid and _can(c):
                mine = cid
                break
    w = {"stare": 0.5 + T("curious") * 0.35, "gasp": 0.4 + T("anxious") * 0.5, "back": 0.35 + f, "leave": 0.45 + f * 0.6 + T("loner", "shy") * 0.25,
         "run": 1.5 * ramp(f, 0.3, 0.7) + (0.4 if kid else 0.0)}
    if n.age >= 14:
        w["protest"] = max(0.0, T("kind", "empathetic") * 0.5 + T("lawful") * 0.4 + T("proud") * 0.2 + N * 0.8 - 0.75 + (0.3 if n.age > 64 else 0.0)) * (0.3 if guard else 1.0) \
            + min(1.2, close_) * 0.5
    if close_ > 0.55:
        w["plead_for"] = 1.0 + close_ * 0.8
    if n.age >= 10 and not guard:
        w["fetch"] = T("lawful") * 0.8 + T("community") * 0.4 + T("kind") * 0.25 + 0.15 + (0.2 if mgr.has_phone(n) else 0.0) + close_ * 0.3
    if 12 <= n.age < 34 and mgr.has_phone(n):
        w["film"] = 0.35 + T("flashy", "trendy", "rebellious") * 0.9
    if mine is not None:
        w["take_kid"] = 2.4
    if kid and _kin_here(mgr, n, h) is not None:
        w["behind"] = 1.8
    if n.age >= 18 and not guard and (close_ > 0.8 or N > 0.72):
        own = _own(mgr, n)
        if own is not None and own[1] > WM.CLUMSY:
            w["cover"] = (N - 0.45) * 1.6 + min(1.2, close_) * 0.7 + T("martial", "aggressive") * 0.3
    if r.get("like", 0.0) > 0.5:
        w["stare"] += 0.6                              # (a friend's quarrel)
        w.pop("fetch", None)
        w.pop("cover", None)
    a = max(w, key=lambda k: w[k] * steady(n, "b" + k) * random.uniform(0.75, 1.25))
    br = mgr.brains.get(n.id)
    if a == "cover":
        speak(mgr, n, "draw", None, now, by=hid, force=True)
        n.gp_want = ("brandish", hid)
        return
    mgr.engaged[n.id] = 0
    br.switch(Bystander(kind=a, by=hid, victim=vid, kid=mine), mgr)


# what each of them does: (pose, label, face, what they say, seconds)
STANDS = {
    "stare": ("stare", "staring", ("surprised", 0.7), "stare", (3.0, 6.0)),
    "gasp": ("gasp", "shocked", ("scared", 0.7), "gasp", (1.4, 2.4)),
    "back": ("away", "backing off", ("worried", 0.6), "leave", (2.0, 3.6)),
    "protest": ("protest", "shouting at them to stop", ("angry", 0.7), "protest", (3.4, 6.0)),
    "plead_for": ("pleadfor", "pleading for someone", ("crying", 0.7), "plead_for", (5.0, 9.0)),
    "fetch": ("callout", "shouting for the guard", ("scared", 0.6), "fetch", (1.8, 2.6)),
    "film": ("film", "filming it", ("curious", 0.6), "film", (6.0, 11.0)),
    "admire": ("admire", "admiring someone's weapon", ("curious", 0.7), None, (3.0, 4.6)),
    "wonder": ("wonder", "wondering what that is", ("curious", 0.8), None, (3.4, 5.4)),
    "shop": ("scold", "asking for that to be put away", ("angry", 0.3), None, (3.0, 4.5)),
}


@A.register
class Bystander(A.Action):
    """Someone else has a weapon on them - or has one out - and this is what whoever sees it does about that."""
    name = "bystander"
    label = "seeing trouble"
    group = "safety"
    interruptible = False

    def start(self, npc, ctx):
        self.by, self.vid, self.kid = self.kw.get("by"), self.kw.get("victim"), self.kw.get("kid")
        self.side = 1 if hash64(npc.id, "side") & 1 else -1
        npc.vel[0] = npc.vel[2] = 0.0
        npc.pose = None
        return self._set(npc, ctx, self.kw.get("kind", "stare"), ctx.now())

    def _set(self, npc, ctx, kind, now):
        self.kind, self.mt = kind, 0.0
        self.mover = self.search = None
        if kind in ("leave", "run", "take_kid", "with", "behind"):
            self.until = random.uniform(10.0, 16.0)
            self.label = {"leave": "getting away from there", "run": "running from it", "take_kid": "getting a child away", "with": "being taken away",
                          "behind": "hiding behind someone"}[kind]
            pose = {"leave": "leave", "run": "hunch", "take_kid": "hunch", "with": "leave", "behind": "behind"}[kind]
            frm = ctx.known_pos(npc, self.by, 20.0) or ctx.entity_pos(self.by)
            if frm is None:
                return False
            if kind in ("leave", "run"):
                c, _ = cover_from(ctx, npc, frm, 8.0, 18.0)
                if c is None or not self.go(npc, ctx, c, near=1.0, run=kind == "run", max_nodes=2000):
                    return False
                speak(ctx, npc, kind, None, now, by=self.by)
            elif kind == "take_kid":
                o = ctx.npc(self.kid)
                if o is None:
                    return False
                self.got = False
                speak(ctx, npc, "take_kid", None, now, by=self.by, kin=ctx.name_of(self.kid), force=True)
            elif kind == "behind":
                h = ctx.gp_h.get(self.by)
                k = _kin_here(ctx, npc, h) if h is not None else None
                if k is None:
                    return False
                self.lead = k[0].id
            show(npc, pose, 0.5, now, self.side)
            self.face = ("scared", 0.6)
            return True
        pose, self.label, self.face, line, secs = STANDS[kind]
        self.until = random.uniform(*secs)
        show(npc, pose, 0.45, now, self.side)
        npc.d["activity"] = self.label
        if line:
            speak(ctx, npc, line, None, now, by=self.by, them=ctx.name_of(self.vid) if self.vid else None, force=kind in ("plead_for", "fetch"))
        return True

    def step(self, npc, ctx, dt):
        now = ctx.now()
        self.t += dt
        self.mt += dt
        npc.gp_face = (self.face, now + 0.3)
        npc.anim = "idle"
        npc.vel[0] = npc.vel[2] = 0.0
        g = getattr(npc, "gp", None)
        if g is not None and g.aim and g.dwell > g.react:
            g.resp = False                              # (it is on them now)
            respond(ctx, npc, now)
            return "done"
        p = ctx.known_pos(npc, self.by, 8.0)
        k = self.kind
        if k in ("leave", "run"):
            r = self.move(npc, ctx, dt)
            npc.anim = ("run" if k == "run" else "walk") if self.mover is not None else "idle"
            npc.look = ("ent", self.by) if k == "leave" and int(self.mt) % 4 == 1 else None
            return "done" if r in ("arrived", "stuck") or self.mt > self.until else "run"
        if k == "take_kid":
            return self._take(npc, ctx, dt, now, p)
        if k == "with":
            o = ctx.npc(self.kw.get("lead"))
            if o is None or self.mt > self.until:
                return "done"
            tx, tz = o.pos[0] - npc.pos[0], o.pos[2] - npc.pos[2]
            td = math.hypot(tx, tz)
            if td > 0.9:
                _turn(npc, math.atan2(-tx, -tz), dt * 8.0)
                _slide(ctx, npc, tx / td, tz / td, min(3.4, td * 1.6))
                npc.anim = "run" if td > 1.6 else "walk"
            return "run"
        if k == "behind":
            o = ctx.npc(self.lead)
            if o is None or p is None or self.mt > self.until:
                return "done"
            ox, oz = o.pos[0] - p[0], o.pos[2] - p[2]
            od = math.hypot(ox, oz) or 1.0
            tx, tz = o.pos[0] + ox / od * 0.72 - npc.pos[0], o.pos[2] + oz / od * 0.72 - npc.pos[2]
            td = math.hypot(tx, tz)
            if td > 0.2:
                _slide(ctx, npc, tx / td, tz / td, min(2.6, td * 4.0))
        if p is not None:
            _turn(npc, math.atan2(-(p[0] - npc.pos[0]), -(p[2] - npc.pos[2])), dt * 6.0)
            npc.look = ("ent", self.by)
        if k == "back" and p is not None and self.mt > 0.3:
            dx, dz = npc.pos[0] - p[0], npc.pos[2] - p[2]
            d = math.hypot(dx, dz) or 1.0
            _slide(ctx, npc, dx / d, dz / d, 0.8)
        if k in ("admire", "wonder") and p is not None and math.dist(p, npc.pos) > 2.4 and lean(npc, "curious") > 0.4 and 0.8 < self.mt < 2.4:
            dx, dz = p[0] - npc.pos[0], p[2] - npc.pos[2]
            d = math.hypot(dx, dz) or 1.0
            _slide(ctx, npc, dx / d, dz / d, 0.7)
        if self.mt < self.until:
            return "run"
        # and then
        h = ctx.gp_h.get(self.by)
        still = h is not None and h.out and self.vid in h.on
        if k == "gasp":
            nxt = "run" if npc.mind.emotions.get("fear", 0.0) > 0.55 else random.choice(["back", "stare", "leave"])
            return "run" if self._set(npc, ctx, nxt, now) else "done"
        if k == "back" or (k in ("stare", "film") and random.random() < 0.6):
            return "run" if self._set(npc, ctx, "leave", now) else "done"
        if k == "fetch":
            it = npc.mind.intents.top("report")
            if it is not None:
                npc.gp_want = ("report", it)
            return "done"
        if k in ("protest", "plead_for") and still and self.t < 22.0:
            return "run" if self._set(npc, ctx, k, now) else "done"
        return "done"

    def _take(self, npc, ctx, dt, now, p):
        o = ctx.npc(self.kid)
        if o is None or self.t > 26.0:
            return "done"
        if not self.got:
            tx, tz = o.pos[0] - npc.pos[0], o.pos[2] - npc.pos[2]
            td = math.hypot(tx, tz)
            if td > 1.1:
                if self.mover is None and self.search is None and not self.go(npc, ctx, A.feet_cell(o), near=0.9, run=True, max_nodes=900):
                    return "done"
                if self.move(npc, ctx, dt) != "moving":
                    self.mover = self.search = None
                npc.anim = "run"
                return "run"
            self.got = True
            self.mover = self.search = None
            br = ctx.brains.get(o.id)
            if br is not None and _can(o) and not getattr(br.current, "pinned", False):
                br.switch(Bystander(kind="with", by=self.by, victim=self.vid, lead=npc.id), ctx)
            c, _ = cover_from(ctx, npc, p or ctx.entity_pos(self.by) or npc.pos, 9.0, 18.0)
            if c is None or not self.go(npc, ctx, c, near=1.0, run=False, max_nodes=2000):
                return "done"
            show(npc, "lead", 0.4, now, self.side)
        r = self.move(npc, ctx, dt)
        npc.anim = "walk"
        if self.mover is not None:
            self.mover.speed = npc.walk_speed() * 1.35
        return "done" if r in ("arrived", "stuck") else "run"

    def stop(self, npc, ctx):
        super().stop(npc, ctx)
        npc.wp = None
        npc.gp_face = None


# ================================================================== a shot
# (pose, label, face, seconds)
STARTS = {
    "jump": ("jump", "startled", ("surprised", 0.9), (0.9, 1.4)),
    "duck": ("duck", "ducking", ("scared", 0.8), (1.3, 2.6)),
    "dive": ("dive", "down on the ground", ("scared", 0.9), (3.0, 6.5)),
    "ears": ("ears", "covering their ears", ("scared", 0.7), (1.6, 3.0)),
    "look": ("lookout", "looking round for the shot", ("worried", 0.6), (1.8, 3.4)),
    "ready": ("ready", "looking for the shooter", ("angry", 0.4), (1.6, 3.0)),
    "miss": ("duck", "ducking", ("scared", 1.0), (0.9, 1.6)),
    "pat": ("pat", "feeling themselves for a wound", ("worried", 0.9), (2.2, 3.2)),
}


@A.register
class Startle(A.Action):
    """A shot, or one that went right by: what the body does before the head has caught up - and a look round after it."""
    name = "startle"
    label = "startled"
    group = "safety"
    interruptible = False

    def start(self, npc, ctx):
        self.by, self.pos = self.kw.get("by"), self.kw.get("pos")
        self.side = 1 if hash64(npc.id, "side") & 1 else -1
        npc.vel[0] = npc.vel[2] = 0.0
        npc.pose = None
        self._set(npc, self.kw.get("kind", "jump"), ctx.now())
        return True

    def _set(self, npc, kind, now):
        self.kind, self.mt = kind, 0.0
        pose, self.label, self.face, secs = STARTS[kind]
        self.until = random.uniform(*secs)
        npc.d["activity"] = self.label
        show(npc, pose, self.kw.get("k", 0.6), now, self.side)

    def step(self, npc, ctx, dt):
        self.t += dt
        self.mt += dt
        now = ctx.now()
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        npc.gp_face = (self.face, now + 0.3)
        if self.pos and self.kind in ("look", "ready", "jump") and self.mt > 0.25:
            npc.look = ("pos", (self.pos[0], self.pos[1] + 1.4, self.pos[2]))
            if self.kind != "jump":
                _turn(npc, math.atan2(-(self.pos[0] - npc.pos[0]), -(self.pos[2] - npc.pos[2])), dt * 4.0)
        if self.mt < self.until:
            return "run"
        if self.kind == "miss":
            self._set(npc, "pat", now)
            speak(ctx, npc, "pat", None, now, by=self.by)
            return "run"
        if self.kind in ("jump", "ears", "duck") and random.random() < 0.55 and self.t < 5.0:
            self._set(npc, "look", now)
            return "run"
        if self.kind == "dive" and self.t < 12.0 and now - getattr(npc, "gp_bang", (0.0, -1e9))[1] < 4.0:
            self.until = self.mt + random.uniform(1.5, 3.5)       # (it is still going on: they stay down)
            return "run"
        return "done"

    def stop(self, npc, ctx):
        super().stop(npc, ctx)
        npc.wp = None
        npc.gp_face = None


def bang(mgr, n, nz, lvl, now, count=1):
    """A shot (or a blast, or so many of them since they last listened) heard: the fright of it, less for those whose trade it
    is and as it goes on, and what the body does about it."""
    _state(mgr)
    c, last = getattr(n, "gp_bang", (0.0, -1e9))
    c = c * 0.5 ** ((now - last) / 40.0) + min(4.0, 0.6 + 0.4 * count)
    n.gp_bang = (c, now)
    used = 1.0 / (1.0 + 0.3 * max(0.0, c - 3.0))
    trade = {"guard": 0.5, "soldier": 0.4, "hunter": 0.55, "gunsmith": 0.5}.get(n.profession, 1.0)
    N = nerve(n)
    blast = nz.kind == "explosion"
    n.mind.feel("fear", (0.7 if blast else 0.5) * lvl * (1.25 - n.stats.get("courage", 0.5)) * used * trade, nz.src, "I heard a %s" % nz.kind, None, now)
    br = mgr.brains.get(n.id)
    if br is None:
        return
    g = getattr(n, "gp", None)
    if g is not None and g.resp and br.current is not None and br.current.name == "gunpoint":
        if g.h.id == nz.src:
            return                                     # (shot(): it was theirs)
        g.poke = "shot"
        return
    if not _can(n):
        return
    cur = br.current
    h = mgr.gp_h.get(nz.src)
    if h is not None and _aware(n, nz.src) >= 0.5:
        learn_of(n, h.arch, 0.7)
    if cur is None or cur.name not in ("fight", "brandish"):
        br.interrupt = "noise"
    if n.sleeping or nz.src == n.id or (cur is not None and (getattr(cur, "pinned", False) or cur.group in ("combat", "safety"))):
        if cur is not None and cur.name in ("flee", "bystander") and lvl > 0.5:
            overlay(n, "jolt", 0.8, 0.8, now)
        return
    d = math.dist(nz.pos, n.pos)
    s = min(1.3, lvl * (1.4 if blast else 1.0)) * used * (1.3 - N) * (0.75 + 0.5 * trade)
    if s < 0.16:
        if lvl > 0.2 and random.random() < 0.25:
            speak(mgr, n, "bang_used" if c > 5 else "bang_what", None, now, by=nz.src)
        return
    kind = None
    if n.profession in UNIFORM and n.age > 16:
        kind = "ready" if d > 8.0 or random.random() < 0.6 else "duck"
    elif s > 0.75 and d < 16.0 and random.random() < 0.5 + (0.2 if blast else 0.0):
        kind = "dive"
    elif s > 0.5 and d < 24.0:
        kind = random.choice(["duck", "ears", "duck", "jump"] if n.age > 12 else ["ears", "ears", "duck"])
    elif s > 0.3:
        kind = "jump" if random.random() < 0.6 or n.sitting else "look"
    moving = cur is not None and cur.mover is not None
    if kind is None or (n.sitting and s < 0.6) or (moving and s < 0.55):
        overlay(n, "jolt", 1.0, s, now)
    else:
        mgr.engaged[n.id] = 0
        br.switch(Startle(kind=kind, by=nz.src, pos=[round(v, 1) for v in nz.pos], k=min(1.0, s)), mgr)
    if random.random() < 0.3:
        known = h is not None and h.w is not None and n.profession in ("hunter", "gunsmith", "soldier", "guard") and random.random() < 0.6
        speak(mgr, n, "bang_known" if known else "bang_down" if kind in ("dive", "duck") and s > 0.55 else "bang_what", None, now, by=nz.src)


def shot(mgr, by, frm, to, hit, now):
    """A shot has been fired: everyone it went close by knows it."""
    h = _state(mgr).get(by)
    if h is not None:
        h.shot = now
    ax, ay, az = to[0] - frm[0], to[1] - frm[1], to[2] - frm[2]
    L2 = ax * ax + ay * ay + az * az
    if L2 < 0.01:
        return
    for n in mgr.active.values():
        if n.id == by or n.id == hit or not _can(n):
            continue
        px, py, pz = n.pos[0] - frm[0], n.pos[1] + 1.1 - frm[1], n.pos[2] - frm[2]
        g = getattr(n, "gp", None)
        if g is not None and g.h.id == by and g.resp:
            g.shots += 1
            g.poke = "shot"
        u = (px * ax + py * ay + pz * az) / L2
        if not 0.0 < u <= 1.02:
            continue
        off = math.sqrt((px - ax * u) ** 2 + ((py - ay * u) * 0.75) ** 2 + (pz - az * u) ** 2)
        if off < 1.15 and u * u * L2 > 1.0:
            near_miss(mgr, n, by, off, now)


def near_miss(mgr, n, by, off, now):
    """It went right past them."""
    if now - getattr(n, "gp_miss", -1e9) < 1.4:
        return
    n.gp_miss = now
    N = nerve(n)
    n.mind.feel("fear", (0.55 - off * 0.2) * (1.35 - N), by, "a shot went right past me", None, now)
    n.body.adrenaline = min(1.0, n.body.adrenaline + 0.3)
    g = getattr(n, "gp", None)
    br = mgr.brains.get(n.id)
    if g is not None and g.resp or br is None:
        return
    cur = br.current
    if cur is not None and (getattr(cur, "pinned", False) or cur.group == "combat"):
        return
    if cur is not None and cur.name in ("flee", "shelter"):
        overlay(n, "jolt", 0.7, 1.0, now)
        return
    mgr.engaged[n.id] = 0
    br.switch(Startle(kind="dive" if random.random() < 0.3 + (0.2 if n.profession in UNIFORM else 0.0) else "miss", by=by, k=1.0), mgr)


def swung(mgr, by, now):
    h = _state(mgr).get(by)
    if h is not None:
        h.swing = now


def hurt(mgr, by, tid, arch, now):
    """Somebody has been hurt with it: whoever sees that knows now what it does, and that it is meant."""
    h = _state(mgr).get(by)
    if h is not None:
        h.hurt = now
        for n in mgr.active.values():
            if n.id not in (by, tid) and n.alive and math.dist(n.pos, h.pos) < 24.0 and _aware(n, by) >= 0.5:
                learn_of(n, arch, 0.9)
    n = mgr.active.get(tid)
    if n is None or n.d.get("species"):
        return
    learn_of(n, arch, 1.0)
    g = getattr(n, "gp", None)
    if g is not None and g.h.id == by:
        g.harm += 1
        g.poke = "hurt"


def opening(mgr, by, kind, secs, now):
    """The magazine out of it, a jam, a click on nothing: for so long it is not much of a weapon - and those it is on see that."""
    h = _state(mgr).get(by)
    if h is None or not h.gun:
        return
    h.open, h.open_k = now + secs, kind
    for nid in list(mgr.gp_live):
        n = mgr.active.get(nid)
        g = getattr(n, "gp", None) if n is not None else None
        if g is not None and g.h is h and g.resp and g.d < 14.0 and not g.blind:
            g.poke = g.poke or kind


# ================================================================== giving up, and being let
def gives_up(n, mgr, foe, now):
    """In a fight they are losing, the other's weapon on them: enough?  (Fight asks, now and then.)"""
    if n.age < 14 or n.d.get("species") or now < getattr(n, "gp_yield_t", 0.0):
        return False
    n.gp_yield_t = now + 2.5
    h = _state(mgr).get(foe)
    if h is None or not h.out:
        return False
    hp, N = n.body.health(), nerve(n)
    d = math.dist(h.pos, n.pos)
    if d > (16.0 if h.gun else 3.5):
        return False
    fear = n.mind.emotions.get("fear", 0.0)
    p = max(0.0, 0.6 - hp) * 1.2 + max(0.0, fear - N) * 0.8 + (0.15 if h.gun and not n.held else 0.0) + (0.15 if n.body.pain > 0.5 else 0.0) \
        - lean(n, "proud") * 0.2 - lean(n, "aggressive") * 0.2 - (0.25 if n.profession in UNIFORM else 0.0)
    if random.random() >= p:
        return False
    n.gp_want = ("yield", foe)
    return True


def _given_up(mgr, v):
    br = mgr.brains.get(v.id)
    cur = br.current if br is not None else None
    return cur is not None and cur.name == "gunpoint" and cur.stage == "held" and cur.mode in GIVEN_UP and cur.mt > 1.2


def spares(n, mgr, foe, now):
    """Whoever they are fighting has given up: do they let them?"""
    if getattr(n, "gp_law", None) == foe:
        # a guard who opened fire because a weapon would not be put away: it is put away now
        h = _state(mgr).get(foe)
        if h is not None and h.out:
            n.gp_low = now
        elif now - getattr(n, "gp_low", now) > 0.9:
            n.gp_law, n.gp_want = None, ("law", foe)
            return True
        else:
            cur = mgr.brains[n.id].current if n.id in mgr.brains else None
            if cur is not None and cur.name == "fight":
                cur.cool = max(cur.cool, 0.3)            # (there: it is out of their hand - no more shots)
        return False
    v = mgr.active.get(foe)
    if v is None or n.d.get("species") or v.held or not (now < getattr(v, "gp_yield", 0.0) or _given_up(mgr, v)):
        return False
    rec = getattr(n, "gp_spare", None)
    if rec is None or rec[0] != foe or now - rec[1] > 25.0:
        t = n.tags
        cruel = lean(n, "aggressive") * 0.5 + lean(n, "menacing") * 0.45 + max(0.0, -(n.mind.rel.get(foe) or {}).get("like", 0.0)) * 0.6 \
            + n.mind.emotions.get("anger", 0.0) * 0.3 - lean(n, "kind") * 0.5 - lean(n, "disciplined") * 0.25 - (0.35 if n.profession in UNIFORM else 0.0)
        rec = n.gp_spare = (foe, now, cruel + random.uniform(-0.15, 0.15) < 0.55)
    if not rec[2]:
        return False
    n.gp_want = ("cover", foe)
    return True


def wants(mgr, n, now):
    """What they had settled on doing next (one action cannot start another in the middle of its own step)."""
    w, n.gp_want = n.gp_want, None
    br = mgr.brains.get(n.id)
    if br is None or not _can(n):
        return
    what, x = w
    g = getattr(n, "gp", None)
    if what == "brandish":
        br.switch(A.Brandish(target=x, secs=random.uniform(18.0, 30.0), say=False, standoff=True), mgr)
        n.combat = None if n.combat is True else n.combat
    elif what == "fight":
        n.combat = x
        br.switch(A.Fight(target=x), mgr)
    elif what == "shoot":                              # (a guard: it was said three times, or somebody was about to be shot)
        n.combat, n.gp_law, n.gp_low = x, x, now
        br.switch(A.Fight(target=x), mgr)
    elif what == "law":
        n.combat = None
        if settled(mgr, x):                            # (they are lying there: nobody to tell to stay where they are)
            n.hd_want = ("won", x, now, False, not mgr.entity_alive(x))
            return
        if not _law().takes_in(mgr, n, x, now):        # (it is down; if there is still what they did with it: ai/law.py)
            br.switch(A.Brandish(target=x, secs=random.uniform(6.0, 9.0), say=False, holstered=True), mgr)
        mgr.shout(n, random.choice(LAW_DOWN), "shout")
    elif what == "assault":
        if not _law().answer(mgr, n, x, "assault", now):
            n.combat, n.gp_law, n.gp_low = x, x, now
            br.switch(A.Fight(target=x), mgr)
    elif what == "report":
        br.switch(A.ReportCrime(intent=x), mgr)
    elif what == "aid":                                # (somebody lies there: ai/aftermath.py)
        br.switch(_after().Aid(target=x[0], role=x[1]), mgr)
    elif what == "halt":
        _after().halt(mgr, n, x, now)
    elif what == "rest":                               # (it is over, one way or the other: ai/chase.py)
        br.switch(_chase().Breather(who=x[0], fled=x[1], puffed=x[2]), mgr)
    elif what == "run":
        br.switch(A.Flee(threat=x), mgr)
    elif what == "enough":
        br.switch(_chase().GiveGround(who=x, gave=True), mgr)
    elif what == "back":
        n.combat = None                                # (their own put away again, and out of there)
        if g is not None:
            respond(mgr, n, now, mode="away")
    elif what == "dive":
        n.combat = None                                # (a gun on them, and nothing they could do about it: out of the way of it)
        if g is not None:
            respond(mgr, n, now, mode="run")
        else:
            br.switch(A.Flee(threat=x), mgr)
    elif what == "cover":
        if not _law().takes_in(mgr, n, x, now):
            br.switch(A.Brandish(target=x, secs=random.uniform(9.0, 14.0), say=False, captive=True), mgr)
        speak(mgr, n, "spare", None, now, by=n.id, force=True)
        n.combat = None
    elif what == "yield":
        h = mgr.gp_h.get(x)
        if h is None:
            return
        if g is None:
            g = n.gp = Under(h, now, n)
            mgr.gp_live.add(n.id)
        g.h, g.d, g.aim, g.last = h, math.dist(h.pos, n.pos), 2, now
        appraise(mgr, n, g, now)
        g.f = max(g.f, 0.7)
        g.peak = max(g.peak, g.f)
        n.gp_yield = now + 25.0
        n.combat = None
        respond(mgr, n, now, mode="drop" if n.held or _own(mgr, n) is not None else random.choice(["up", "up", "kneel", "beg"]))


def menacing(mgr, h, n):
    """Is that weapon being held on somebody - or on n, the guard who has told them to put it away?"""
    for i in h.on:
        v = mgr.active.get(i)
        g = getattr(v, "gp", None) if v is not None else None
        if v is not n and g is not None and g.h is h and (g.aim == 2 or g.f >= SERIOUS):
            return True
    return h.gun and h.ads and _toward(h, n)


def _toward(h, n):
    dx, dz = n.pos[0] - h.pos[0], n.pos[2] - h.pos[2]
    d = math.hypot(dx, dz) or 1.0
    return d < 30.0 and (dx * -math.sin(h.yaw) + dz * -math.cos(h.yaw)) / d > 0.985


LAW_DOWN = ["Hands where I can see them! Don't move!", "Hold your fire - they've put it down!", "That's it. Leave it there. Easy.",
            "Keep it down. Keep your hands out.", "Now stay exactly where you are."]
GUARD_AGAIN = (["I said put it away!", "Did you not hear me? Weapon away!", "I won't ask again!"],
               ["Last warning!", "Drop it, or I use this!", "Last chance. Put it down!"],
               ["That's a fine. Keep it up and it'll be a cell.", "You're making this worse for yourself."])


def _handling():
    from . import handling                             # (it is written on top of this one)
    return handling


def _law():
    from . import law                                  # (and so is that)
    return law


def _melee():
    from . import melee
    return melee


def _after():
    from . import aftermath                            # (and that)
    return aftermath


def _chase():
    from . import chase
    return chase


def covering(n, mgr, act, tp, dt, now):
    """Someone with their own weapon on somebody (actions.py Brandish): what comes of it.  A guard who has told them to put
    theirs away says so again, comes closer, and in the end does what they said they would; somebody who drew because one was
    on them lowers it when that is over, thinks better of it, or fires; one who has beaten somebody lets them go.
    None (they keep at it) or "done" (gp_want: what they do next)."""
    tid, kw = act.target, act.kw
    h = _state(mgr).get(tid)
    out = h is not None and h.out
    if getattr(act, "warn", None) is None:
        act.warn, act.warn_t, act.low = 0, now + random.uniform(3.8, 5.6), 0.0
    d = math.hypot(tp[0] - n.pos[0], tp[2] - n.pos[2])
    hot = out and now - max(h.shot, h.hurt) < 2.5
    if kw.get("captive"):
        v = mgr.active.get(tid)
        if v is None or not v.alive:
            return "done"
        if out and v.held:
            n.gp_want = ("fight", tid)                 # (they have picked it up again)
            return "done"
        if now >= act.warn_t:
            act.warn, act.warn_t = act.warn + 1, now + random.uniform(4.0, 7.0)
            speak(mgr, n, "spare", None, now, by=tid)
        if act.t > act.secs - 1.4 and act.low == 0.0:
            act.low = 1.0
            speak(mgr, n, "off", None, now, by=tid, force=True)
            g = getattr(v, "gp", None)
            if g is not None and g.h.id == n.id:
                g.order = "go"
            if n.profession in UNIFORM and v.wallet > 1.0:
                fee = round(min(v.wallet * 0.5, 40.0), 2)
                v.wallet = round(v.wallet - fee, 2)
                v.mind.remember(now, "fined", "%s took %.0f coins off me and let me go" % (mgr.name_of(n.id), fee), n.id, [round(x) for x in v.pos], -0.4,
                                0.5, tags=["law"])
        return None
    if kw.get("standoff"):
        me = out and ((h.on and n.id in h.on) or _toward(h, n) or (tid != mgr.s.player.id and h.at == n.id))
        if hot and me:
            n.gp_want = ("fight", tid)
            return "done"
        act.low = 0.0 if me else act.low + dt * (1.0 if not out else 0.5)
        if act.low > 1.6:
            speak(mgr, n, "off", None, now, by=tid, force=True)
            return "done"
        if now >= act.warn_t:
            act.warn, act.warn_t = act.warn + 1, now + random.uniform(3.4, 5.4)
            speak(mgr, n, "draw", None, now, by=tid, force=True)
            _handling().warns(mgr, n, now, 0.0)
            if act.warn >= 2:
                k = nerve(n) + lean(n, "aggressive") * 0.35 + (0.25 if n.profession in UNIFORM else 0.0) + random.uniform(-0.2, 0.2)
                if k > 0.85 or k < 0.5:
                    n.gp_want = ("fight" if k > 0.85 else "back", tid)
                    return "done"
        return None
    if kw.get("holstered") and out:
        on_somebody = menacing(mgr, h, n)
        deadly = h.gun or _melee().harm_of(h.inst) > 1
        if hot and on_somebody:
            # (a shot fired at somebody, or a blade used although they have been told: that is met with the same.  What was
            # done before anybody said a word, and a club or a prod: an arrest - ai/law.py)
            fired, told = h.shot >= h.hurt, now - act.t + 0.8
            n.gp_want = ("shoot" if deadly and (fired or h.hurt > told) else "assault", tid)
            return "done"
        if now >= act.warn_t:
            act.warn, act.warn_t = act.warn + 1, now + random.uniform(3.4, 5.0)
            mgr.shout(n, random.choice(GUARD_AGAIN[min(act.warn, 3) - 1]), "shout")
            if act.warn >= 2:
                _handling().warns(mgr, n, now, 0.0)        # (the action worked: they will not say it a fourth time)
            if act.warn >= 3:
                if on_somebody:
                    n.gp_want = ("shoot" if deadly else "assault", tid)
                    return "done"
                if tid == mgr.s.player.id:
                    SOCIETY.fine(mgr, SOCIETY.DRAWN, now)
        if d > 4.0 and act.t > 1.5:
            ux, uz = (tp[0] - n.pos[0]) / d, (tp[2] - n.pos[2]) / d
            _slide(mgr, n, ux, uz, 0.85)               # (step by step nearer, their own weapon on them all the while)
    return None


def settled(mgr, foe):
    """Is there nothing more to be had from whoever it was - dead, or out cold?"""
    if foe is None or foe is True:
        return False
    v = mgr.active.get(foe)
    return not mgr.entity_alive(foe) or (v is not None and v.body.unconscious)


def lapse(mgr, n, now):
    """A fight is over some time: whoever struck them is gone, or down, or has left it at that for a good while.  (What is left
    of it is in what they feel about whoever it was - not in being at war with them for good.)"""
    if not n.combat or n.d.get("species"):
        return
    if settled(mgr, n.combat):
        n.combat, n.combat_t = None, None
        return
    br = mgr.brains.get(n.id)
    cur = br.current if br is not None else None
    t = getattr(n, "combat_t", None)
    if t is None or (cur is not None and (cur.group == "combat" or cur.name == "flee")):
        n.combat_t = now
        return
    foe = n.combat if isinstance(n.combat, str) else None
    gone = foe is None or not mgr.entity_alive(foe) or mgr.known_pos(n, foe, 12.0) is None or math.dist(mgr.entity_pos(foe) or n.pos, n.pos) > 16.0
    if now - t > (20.0 if gone else 60.0):
        n.combat, n.combat_t = None, None


def alarming(mgr, eid, n):
    """Would a guard draw their own over it?  A gun in the open, yes; a blade or a prod only when it is being held on somebody."""
    h = _state(mgr).get(eid)
    return h is None or h.gun or menacing(mgr, h, n) or _after().on_scene(n, h, mgr.now())


def on_me(n, eid):
    """How much it is on them, as far as they are concerned (0: not, or not so that it matters)."""
    g = getattr(n, "gp", None)
    return g.f if g is not None and g.h.id == eid and g.aim > 0 and not g.blind and (g.aim == 2 or g.f >= SERIOUS) else 0.0


# ================================================================== the player's side of it
def holding(mgr, n, by=None):
    """Is this person answering a weapon on them (of `by`)?"""
    g = getattr(n, "gp", None)
    if g is None or not g.resp or (by is not None and g.h.id != by):
        return False
    br = mgr.brains.get(n.id)
    return br is not None and br.current is not None and br.current.name == "gunpoint"


def handled(n, eid):
    """Is this one's weapon on them already being dealt with here (so nothing else runs from it)?"""
    g = getattr(n, "gp", None)
    return g is not None and g.h.id == eid


def menu(mgr, n):
    """(menu, labels) for someone the player has a weapon on, or None."""
    pid = mgr.s.player.id
    g = getattr(n, "gp", None)
    if g is None or not g.h.out or g.h.id != pid or not holding(mgr, n, pid):
        return None
    if n.age < 16:
        acts = ["gp_ease", "gp_go"]
    else:
        acts = ["gp_hands", "gp_drop", "gp_kneel", "gp_flat", "gp_money", "gp_go", "gp_ease"]
        if not (n.held or any(WG.spec(s) is not None for s in n.inv.slots if s)):
            acts.remove("gp_drop")
    lab = dict(LABEL_ORDER)
    if n.age < 16:
        lab["gp_go"] = "Go on, go home"
    return ["talk"] + acts + ["thoughts", "inventory"], {a: lab[a] for a in acts}


def order(mgr, n, key, now, conn=None, said=None):
    """The player has told somebody what to do at the point of a weapon: they do it, or they don't."""
    g = getattr(n, "gp", None)
    pid = mgr.s.player.id
    if g is None or g.h.id != pid:
        return False
    h = g.h
    text = said or SAID_ORDER[key]
    mgr._chat_log(n, "you", text)
    if key == "ease":
        h.ease = now
        g.mean = max(0.0, g.mean - 0.25)
        speak(mgr, n, "eased", g, now, force=True)
        return _answered(mgr, n)
    if n.age < 16 and key != "go":
        # no child is made to do anything at the point of a weapon: they cry, or they run to someone
        g.order = "behind" if g.kin is not None else random.choice(["sob", "run"])
        speak(mgr, n, "cower", g, now, force=True)
        return _answered(mgr, n)
    h.told = now
    appraise(mgr, n, g, now)
    t = n.tags
    stubborn = lean(n, "proud") * 0.22 + lean(n, "rebellious") * 0.2 + lean(n, "aggressive") * 0.15 + max(0.0, g.nerve - 0.45) * 0.7 \
        + (0.15 if n.profession in UNIFORM else 0.0) + (0.2 * lean(n, "greedy") if key == "money" else 0.0)
    will = g.f * 1.15 + (0.12 if g.aim == 2 else 0.0) + g.shots * 0.2 + g.harm * 0.25 + g.wins * 0.05 - stubborn
    if will + random.uniform(-0.1, 0.1) < WILL[key]:
        g.refused += 1
        speak(mgr, n, "no", g, now, force=True)
        g.order = "defy" if g.f < 0.75 else "freeze"
        if g.refused >= 2 and g.nerve > 0.6 and g.d < 3.2 and random.random() < 0.4:
            g.order = "rush"
        return _answered(mgr, n)
    g.wins += 1
    if key == "drop":
        g.order = "drop" if n.held or _own(mgr, n) is not None else "up"
    elif key == "money":
        g.order = "purse"
    else:
        g.order = {"hands": "up", "kneel": "kneel", "flat": "flat", "go": "go"}[key]
    return _answered(mgr, n)


def _answered(mgr, n):
    line = n.speech if n.speech and mgr.now() - n.speech_t < 1.0 else "..."
    mgr._chat_log(n, "npc", line)
    mgr.s.app.broadcast({"t": "npc_reply", "id": n.id, "text": line, "action": "none", "emotion": None, "rel": mgr.rel_view(n)})
    return True


def hears(mgr, n, text, conn, now):
    """The player says something to someone they have a weapon on: an order if it is one, else an answer from where they stand."""
    pid = mgr.s.player.id
    if not holding(mgr, n, pid):
        return False
    key = GL.order_in(text)
    if key is not None:
        return order(mgr, n, key, now, conn, said=text)
    mgr._chat_log(n, "you", text)
    cur = mgr.brains[n.id].current
    line = MODES.get(cur.mode or "up", MODES["up"])[3] or "up"
    speak(mgr, n, line if random.random() < 0.6 else "talk" if n.age >= 13 and n.gp.f < 0.8 else "beg", n.gp, now, force=True)
    return _answered(mgr, n)


def hand_over(mgr, n, g, now):
    """Their money - most of it, all of it, or what they say is all of it."""
    p = mgr.s.player
    h = g.h
    if n.wallet < 0.5:
        speak(mgr, n, "purse_none", g, now, force=True)
        return
    lie = lean(n, "greedy") * 0.5 + lean(n, "proud") * 0.2 + (g.nerve - g.f) * 0.5 > 0.35
    amt = round(n.wallet * (random.uniform(0.25, 0.5) if lie else random.uniform(0.85, 1.0)), 2)
    n.wallet = round(n.wallet - amt, 2)
    if lie:
        speak(mgr, n, "purse_lie", g, now, force=True)
    g.robbed = True
    if h.id == p.id:
        p.wallet = round(p.wallet + amt, 2)
        mgr.s.notify("money", "%s hands over %.2f." % (n.d["first"], amt))
        mgr.s.app.broadcast({"t": "fx", "kind": "purse", "id": n.id, "to": p.id, "n": min(12, 3 + int(amt / 12))})
        town = mgr.s.townreg.town_at(n.pos[0], n.pos[2])
        p.add_rep([town["id"] if town else None], -8.0, "robber", 0.2)
    elif h.n is not None:
        h.n.wallet = round(h.n.wallet + amt, 2)
        mgr.s.app.broadcast({"t": "fx", "kind": "purse", "id": n.id, "to": h.id, "n": min(12, 3 + int(amt / 12))})
    n.mind.feel("anger", 0.35 * (0.5 + lean(n, "proud")), h.id, "I was robbed", None, now)
    mgr.witness(n.pos, ROBBERY, h.id, n.id)


# ================================================================== whose was that?
def seen_with(mgr, n, pc, inst, now):
    """Weapons are known by those who are used to seeing them carried: somebody else with a friend's - above all a dead
    friend's - is noticed."""
    w = WG.spec(inst)
    hid = pc["id"]
    if w is None or n.age < 8:
        return
    wid = w["id"]
    rec = n.d.get("wof") or {}
    e = rec.get(wid)
    r = n.mind.rel.get(hid) or {}
    if e is None or e[0] == hid:
        if hid != mgr.s.player.id and (r.get("kin") or r.get("familiarity", 0.0) > 0.25 or r.get("like", 0.0) > 0.3):
            rec = n.d.setdefault("wof", {})
            rec[wid] = [hid, round(now, 1)]
            if len(rec) > 10:
                rec.pop(min(rec, key=lambda k: rec[k][1]), None)
        return
    if len(e) > 2 and e[2] == hid:
        return                                         # (asked about it already)
    owner = e[0]
    ro = n.mind.rel.get(owner) or {}
    sm = mgr.index.get(owner) or {}
    gone = not sm.get("alive", True)
    e[:] = [owner, round(now, 1), hid]
    if not (ro.get("kin") or ro.get("like", 0.0) > 0.25) or hid == owner:
        return
    who, whose_ = mgr.name_of(hid), mgr.name_of(owner)
    what = WG.describe(inst, article=False)
    n.mind.feel("grief" if gone else "surprise", 0.45 if gone else 0.3, owner, "%s has %s's %s" % (who, whose_, what), None, now)
    n.mind.feel("anger", 0.35 if gone else 0.15, hid, "%s has %s's %s" % (who, whose_, what), None, now)
    n.mind.adjust(hid, like=-0.25 if gone else -0.1, trust=-0.35 if gone else -0.15)
    mem = n.mind.remember(now, "suspicion", "%s was carrying %s's %s%s" % (who, whose_, what, " - and %s is dead" % whose_ if gone else ""), hid,
                          [round(v) for v in n.pos], -0.6 if gone else -0.3, 0.75 if gone else 0.45, tags=["weapon", "suspicion"], about=owner)
    if n.age >= 12 and not _busy(mgr, n):
        n.look = ("ent", hid)
        speak(mgr, n, "whose", None, now, by=hid, them=whose_, also=("kin",) if ro.get("kin") else ())
        overlay(n, "point", 2.8, 0.4, now)
    if gone and n.profession not in UNIFORM and lean(n, "lawful") + lean(n, "community") * 0.5 + (0.5 if ro.get("kin") else 0.2) > 0.4:
        n.mind.intents.add("report", 0.9, now, target=hid, about=mem["id"],
                           data={"crime": "theft", "pos": [round(v) for v in n.pos], "victim": owner}, ttl=1200.0)
