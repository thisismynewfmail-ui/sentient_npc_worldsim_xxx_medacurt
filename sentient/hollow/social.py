"""Social life among the held (economy_minds.md 7.6; plan.md WP-24): ties between women held side by side, rumours that
pass between them in whispers - in the world and, as the unwatched hive goes on, in the background - the stand a woman
takes that steadies the women beside her, and escape plans that wait for their moment.

Nothing here moves a body or touches a device.  Social life changes what the held women DO only through their own minds:
a tie makes a whisper likelier and a neighbour's stand count for more (captive_mind's scores), what a woman knows moves
her drives (a door that goes slack gives her something to wait for, help on the way keeps despair off, a kin held here
too), and a plan whose window opens is offered to a loose member as her own escape (captive_mind.candidates and
_after_release: HollowEscape mode "plan", the others following the first).  The hive never reads any of it: nothing here
writes the Cantor's notes or a placement, so no rumour, whisper or shared stand ever brings a harsher answer down on
anyone (audit F2).

The records (bounded everywhere: economy_minds.md 9.6):
    hive["social"] = {"rum": {rid: rumour}, "plans": {pid: plan}, "n": beats, "seq": ids, "bt": a v1 hive's last step,
                      "said": in-world whispers passed, "bgp": background passes,
                      "slept": {"nid nid": hours two women of a pen lay beside each other while one of them slept}}
      rumour  {"k": door|route|help|kin|strike|count, "at": a cell or None, "deck": 1..3, "t": born, "src": nid,
               "true": bool, "until": clock or None, "sign": a tap's key (strike), "who": [kin ids] (kin)}   cap RUM_MAX
      plan    {"m": [nids], "rid": its rumour, "ready": 0..1, "trig": why its window opened (the best cause yet: RANK),
               "t": formed, "deck": d, "open": when the window opened or None, "lead": the member who went first, "loose":
               [the members who are out], "tried": {nid: when she found the way shut}}                    cap PLANS_MAX
    sm["soc"] (her index mirror: in and out of the world alike, so the background never loads a record)
              {"ties": {nid: w}, "tt": {nid: last together}, "know": {rid: s}, "kt": {rid: last heard}, "h": her hope,
               "res": [a resisting mode, when], "sent": [a watcher's passes], "seed": seeded at,
               "out_t": when she was last let out of a device (a plan's window by day)}
      ties {nid: w} (cap TIES_MAX, the strongest kept) is what the Cantor reads for the Yoke's pairs (5.7); a tie grows
      while the two are within their kinds' social range and awake - w += (1 - w)(1 - exp(-0.02 h)) - and fades 0.01 a
      game day apart, closed form both (tt: the last time they were together, so a fade never counts time together);
      know {rid: s} (cap KNOW_MAX) fades 0.05 a game day unless heard again (kt).

Transmission in the world: once a real second, from captive_mind.tick, for a woman in a whispering mode of her own kind
(WHISPER: talk, whisper, knock, sing, comfort, tap) to every awake woman within her kind's social range (at most
NEIGHBOURS): for each rumour she knows at s >= KNOW_PASS, p = P_WORLD x openness x (0.5 + tie) x (1 - 0.8 quell) a real
second (openness: the speaker's; quell: the listener's haze and drugs); the listener's s = max(s, 0.6 x the speaker's);
the line it was passed with goes into Devices.say at the speaker's device (integration G-9: the panels' whisper logs).
In the background (bg, each beat of a near or far hive: background.social_mode; a remote hive's social life is frozen;
a near hive's one-second beats are gathered into one pass every STEP_S clock seconds - all of it closed form): for each
kind with an adjacency (the kind's row, social.adjacent) the women held within its range of each other in one hall - by the
real distance between their places, in one machine or in two side by side, as in the world -, those who only hear each
other tap (knock codes along a whole tier at x0.3; the trunk, between all its kind's places in the hive: rumours, no tie)
and each pen, every pair (both awake; in a near hive not two women who whisper both held in the world - their minds do it; a pen's women always, watched or not, for their minds there only
comfort at the bars) grows its tie and passes each rumour with q = 1 - exp(-0.6 x tie x h), drawn from
random.Random(hash64(hive seed, "soc", beat)), so the unwatched hive whispers too, and a pen whispers at the same rate
watched or not - in the world aloud, and heard (_told), and never to a woman asleep: the hours one of them slept beside
the other are made up for once both are awake.  A v1 hive has no v2 beat: the minds in the world step it every V1_STEP
clock seconds (maybe_step), and with nobody in the world it rests.

Rumours are born of what women see: someone from outside (help), a kin among the held (kin), a door that stood open to
her or gave to her weight (door, by the door itself: true while it lets anybody through, or while sap is low in a
factory), the watchers' rounds counted from a device (count: true for a game day), the player's fixed words "help is
coming" and "your people are looking for you" (help), a tap on the Ganglion's plate passing on along the trunk (strike),
and the factory kinds' own sources (route, strike) through learn().

A plan forms between two women with a tie of PLAN_TIE or more who both know the same door or route rumour at PLAN_KNOW
(kin held here join it, up to PLAN_M); ready grows PLAN_RATE a game hour x the members' mean (courage + hope) / 2 (x1.5
when one of them has counted the watchers' rounds); at PLAN_FIRE it waits for its window - low sap at a door in a
factory (it goes slack), the deck's power in RELEASE or FAILED (the devices let go), night with a member loose, a member
let out (within PLAN_OPEN_S of her release) - and then each loose member is offered the plan's escape, the others
following the one who went first while she is near - and, once with her, for as long as they keep up.  The window stands
as long as its cause lasts, or until the one who went first is off her way (shut()).  Those who ran it and found it shut
do not run it again for PLAN_AGAIN_S, by themselves or behind another - unless a better cause has come since (RANK: the
sap, the power).  The plan dissolves when a member is moved off the deck (one who is loose runs where she likes) or one
who was out is caught again - a device, a pen, a cord -, and ends when they are all out.

    ensure(hive), soc_of(H, nid), social_of(kind), range_of(kind), tie(H, a, b, now)
    learn(H, hive, nid, k, ...)       a rumour born (or refreshed) and known to her; knows(H, nid, k)
    context(H, n, hive, dev, kd, c, now)     what her social life puts into her mind's context (captive_mind._context)
    held_tick(H, n, hive, dev, kd, ah, rt, cm, c, now)   her social second while held in the world: the line she
                                      whispers when a rumour passed, or None
    loose_tick(H, n, hive, cm, fel, now, pen=None)   a loose or penned woman's ties with the women about her
    comforted(H, a, b, now), on_enter(H, n, hive, dev), on_release(H, hive, nid, why, now)
    plan_for(H, hive, nid, now, beside=None)   (goal cell, the one to follow or None, pid) when her plan's window is
                                      open for her (beside: the one she keeps with already)
    started(H, hive, pid, nid, now)   she is on her way (the first of them leads)
    shut(H, hive, nid, now, pid, at)  ... and the way was shut to her (a door that held; turned back from it again)
    proved(H, hive, pid, nid, now)    ... or nothing was shut at the place it goes to; sap_out(hive): the doors go slack
    bg(H, hive, dtc, now), maybe_step(H, hive, now), stats(hive)
"""
import math
import random

from ..core import errors
from ..core.rng import hash64
from . import kindspec as KS

GAME_HOUR = KS.GAME_HOUR
GAME_DAY = KS.GAME_DAY

# ====================================================================== constants (economy_minds.md 7.6, Appendix A)
TIES_MAX = 12                   # ties a captive (the strongest kept)
KNOW_MAX = 8                    # rumours she knows (the strongest kept)
RUM_MAX = 32                    # rumours a hive (the oldest dropped)
PLANS_MAX = 8                   # plans a hive
STEP_S = 5.0                    # clock s: the background pass (pairs, fades, plans) runs at most this often, its seconds
                                # gathered - closed form, so a near hive's one-second beats come to what one pass gives
PLAN_M = 4                      # members a plan
TIE_GROW = 0.02                 # a game hour together: w += (1 - w)(1 - exp(-0.02 h))
TIE_FADE = 0.01                 # a game day apart
TIE_KIN = 0.8                   # seeded: kin and friends held here
TIE_TOWN = 0.3                  # seeded: a woman of her town held here
TIE_COMFORT = 0.1               # a comfort given at the bars
TIE_SHARED = 0.2                # a stand shared (a strike, a stillness, a carried shift: the kinds call bond())
KNOW_FADE = 0.05                # a game day, unless heard again
KNOW_PASS = 0.3                 # she passes on what she knows at s >= this
KNOW_GIVE = 0.6                 # the listener's s = max(s, KNOW_GIVE x the speaker's)
P_WORLD = 0.05                  # a real second in the world, x openness x (0.5 + tie) x (1 - 0.8 quell)
Q_BG = 0.6                      # the background: q = 1 - exp(-Q_BG x tie x h) a pair a beat
PLAN_TIE = 0.5                  # a plan forms between women tied this strongly ...
PLAN_KNOW = 0.6                 # ... who both know a door or a route this well
PLAN_RATE = 0.1                 # ready a game hour, x the members' mean (courage + hope) / 2
PLAN_FIRE = 0.7                 # ready enough: it waits for its window
PLAN_OPEN_S = GAME_HOUR         # a member let out is a window for this long
PLAN_AGAIN_S = 300.0            # clock s: a way run and found shut is not run again sooner (as her own run for the gate)
RANK = {"sap": 3, "power": 2, "night": 1, "release": 1}     # a window's causes: a better one is a new chance
LEAD_R = 24.0                   # the others follow the one who went first while she is this near (on their deck: LEAD_DY
LEAD_DY = 5.0                   # up or down); farther, each goes the way they planned by herself
SEEN_R = 8.0                    # those of a plan this near the one who found its way shut have seen it too
PLAN_BOOST = 0.6                # the plan's escape over her own run for the gate (captive_mind)
SLACK = 0.25                    # a factory's sap under this: the seal-doors it holds go slack (a rumour true, a window open)
CONTAGION = 0.4                 # a neighbour's stand: + this x tie on the same mode's score ...
CONTAGION_S = 60.0              # ... for this long (clock s)
NEIGHBOURS = 9                  # women a whisper reaches at once
V1_STEP = 20.0                  # clock s between a v1 hive's social steps (pulled by the minds in the world)
SLEPT_MAX = 24.0                # game hours a pen's sleep is made up for at once, at most
PEN_RANGE = 4.0                 # women in one pen whisper to each other within this
SENT_GAP = 30.0                 # clock s: two sightings of a watcher this far apart are two of its rounds
SENT_ROUND = 60.0               # a round counted: two passes at least this far apart
HELP_LIFE = 3 * GAME_DAY        # a help rumour lives this long
STRIKE_LIFE = 2 * GAME_HOUR     # a strike's time and sign hold this long
COUNT_LIFE = GAME_DAY           # the watchers' rounds change: a count is true for a game day
WHISPER = ("talk", "whisper", "knock", "sing", "comfort", "tap")
RUMOURS = ("door", "route", "help", "kin", "strike", "count")
PLAN_RUMOURS = ("door", "route")
RATE = {"knock": 0.3, "tap": 0.5, "trunk": 0.5, "facing": 2.0}      # a channel's rate factor (the kind's social.channel)
# The ten kinds of the first hives declare no social adjacency in their rows (kspec/<key>.py, WP-03's); their minds whisper
# all the same - the Labor Loom's workers to the worker at the next bench (captive_mind's "whisper": a fellow within 3.6 m)
V1_SOCIAL = {"loom": {"adjacent": "row", "range": 3.6, "channel": "whisper"}}
NONE = {"adjacent": None, "range": 0.0, "channel": None}

TRUNK_TIE = 0.1                 # what a stranger's taps along the trunk are worth: rumours pass, no tie grows of them

_GROUPS = {}                    # hive id -> (key, [pairs who can whisper], [pairs who only tap]) of places (dev id, slot) (runtime)


def forget(hid=None):
    """The table of places of hive hid (a hive dropped) - or of every hive (None: a world unloaded) - let go.  Runtime
    only, and rebuilt when next asked for; a hive nothing is kept of is no error."""
    if hid is None:
        _GROUPS.clear()
    else:
        _GROUPS.pop(hid, None)


# ====================================================================== small helpers
def _f(v, d=0.0):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return d
    return float(v) if math.isfinite(v) else d


def _clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def _idx(H):
    return getattr(getattr(getattr(H, "s", None), "npcs", None), "index", None) or {}


def _active(H):
    return getattr(getattr(getattr(H, "s", None), "npcs", None), "active", None) or {}


def _scale(H):
    try:
        return max(1e-6, float(H.s.clock.scale))
    except Exception:
        return 1.0


def ensure(hive):
    """hive["social"], made whole (economy.init_eco makes it for a factory hive; a v1 hive gets it here)."""
    s = hive.get("social")
    if not isinstance(s, dict):
        s = hive["social"] = {}
    for k, v in (("rum", {}), ("plans", {}), ("n", 0), ("seq", 0)):
        if not isinstance(s.get(k), type(v)):
            s[k] = v
    return s


def soc_of(H, nid, make=True):
    """Her social record in her index mirror (sm["soc"]) - None for nobody the index knows."""
    sm = _idx(H).get(nid)
    if not isinstance(sm, dict):
        return None
    s = sm.get("soc")
    if not isinstance(s, dict):
        if not make:
            return None
        s = sm["soc"] = {}
    for k in ("ties", "tt", "know", "kt"):
        if not isinstance(s.get(k), dict):
            s[k] = {}
    return s


def social_of(kind):
    """A kind's social adjacency, range and channel (its row's social; the v1 loom's from V1_SOCIAL)."""
    row = KS.SPECS.get(kind) if isinstance(kind, str) else None
    s = (row or {}).get("social") or NONE
    if s.get("adjacent") is None and kind in V1_SOCIAL:
        return V1_SOCIAL[kind]
    return s


def range_of(kind):
    s = social_of(kind)
    return _f(s.get("range"), 0.0) if s.get("adjacent") is not None else 0.0


def _stasis(kind):
    row = KS.SPECS.get(kind) if isinstance(kind, str) else None
    return bool(((row or {}).get("body") or {}).get("stasis"))


def tie(H, a, b, now=None):
    """The bond between two women: the stronger of her tie to the other and the other's to her (0..1)."""
    sa, sb = soc_of(H, a, make=False), soc_of(H, b, make=False)
    return max(_f(((sa or {}).get("ties") or {}).get(b), 0.0), _f(((sb or {}).get("ties") or {}).get(a), 0.0))


def _cap(d, n, extra=()):
    """Keep the n strongest entries of {key: value} (and drop the same keys from the parallel dicts)."""
    if len(d) <= n:
        return
    for k in sorted(d, key=lambda x: _f(d[x], 0.0))[:len(d) - n]:
        d.pop(k, None)
        for e in extra:
            e.pop(k, None)


def _set_tie(s, other, w, now):
    s["ties"][other] = round(_clamp(w), 6)                # (six places: a second's growth, a pass's fade, kept)
    s["tt"][other] = round(now, 1)
    _cap(s["ties"], TIES_MAX, (s["tt"],))


def _grow(s, other, h, now):
    """Together for h game hours (closed form)."""
    w = _f(s["ties"].get(other), 0.0)
    _set_tie(s, other, w + (1.0 - w) * (1.0 - math.exp(-TIE_GROW * max(0.0, h))), now)


def bond(H, a, b, amount, now):
    """A shared moment strengthens a tie both ways (a comfort: TIE_COMFORT; a stand shared: TIE_SHARED - the factory
    kinds call this for a strike, a shared stillness, a carried shift at the Yoke)."""
    for x, y in ((a, b), (b, a)):
        s = soc_of(H, x)
        if s is not None:
            _set_tie(s, y, _f(s["ties"].get(y), 0.0) + amount, now)


def _know(s, rid, val, now):
    k = s["know"]
    if val > _f(k.get(rid), 0.0):
        k[rid] = round(_clamp(val), 6)
    s["kt"][rid] = round(now, 1)
    _cap(k, KNOW_MAX, (s["kt"],))


def knows(H, nid, k, smin=0.0, hive=None):
    """Her strongest knowledge of a rumour of kind k in this hive (0 if none at smin or above)."""
    s = soc_of(H, nid, make=False)
    if not s or not isinstance(hive, dict):
        return 0.0
    rum = ensure(hive)["rum"]
    best = 0.0
    for rid, v in s["know"].items():
        r = rum.get(rid)
        if r is not None and r.get("k") == k and _f(v) >= smin:
            best = max(best, _f(v))
    return best


# ====================================================================== rumours
def _new_id(soc, pre, hive=None):
    """A rumour's or a plan's id, unique across hives (a woman moved to another hive keeps no stranger's rumour)."""
    soc["seq"] = int(soc.get("seq", 0) or 0) + 1
    return "%s.%s%d" % ((hive or {}).get("id", "h"), pre, soc["seq"])


def _cell(at):
    if isinstance(at, (list, tuple)) and len(at) == 3:
        try:
            return [int(math.floor(float(v))) for v in at]
        except (TypeError, ValueError):
            return None
    return None


def learn(H, hive, nid, k, at=None, deck=None, s=0.8, true=True, until=None, sign=None, who=None, now=None, src=None):
    """A rumour of kind k born of what she saw or heard (or, when she knows one like it already, refreshed) and known to
    her at s.  Returns its id, or None (an unknown kind, no hive, nobody)."""
    if k not in RUMOURS or not isinstance(hive, dict):
        return None
    try:
        now = float(H.now()) if now is None else float(now)
    except Exception:
        now = 0.0
    sh = ensure(hive)
    me = soc_of(H, nid)
    if me is None:
        return None
    cell = _cell(at)
    rid = None
    for r_id, r in sh["rum"].items():
        if r.get("k") == k and r.get("at") == cell and (k != "kin" or sorted(r.get("who") or ()) == sorted(who or ())):
            rid = r_id
            break
    if until is None:
        until = {"help": now + HELP_LIFE, "strike": now + STRIKE_LIFE, "count": now + COUNT_LIFE}.get(k)
    if rid is None:
        rid = _new_id(sh, "r", hive)
        sh["rum"][rid] = {"k": k, "at": cell, "deck": int(deck) if isinstance(deck, int) else None, "t": round(now, 1),
                          "src": src or nid, "true": bool(true), "until": None if until is None else round(until, 1)}
        if sign is not None:
            sh["rum"][rid]["sign"] = str(sign)
        if who:
            sh["rum"][rid]["who"] = [str(x) for x in who][:2]
        while len(sh["rum"]) > RUM_MAX:
            old = min(sh["rum"], key=lambda x: _f(sh["rum"][x].get("t"), 0.0))
            sh["rum"].pop(old, None)
    else:
        r = sh["rum"][rid]
        r["true"] = bool(true) or bool(r.get("true"))
        if until is not None:
            r["until"] = round(max(_f(r.get("until"), 0.0), until), 1)
    _know(me, rid, s, now)
    return rid


def _alive_rumour(r, now):
    u = r.get("until")
    return u is None or _f(u, 0.0) >= now


def sap_out(hive):
    """Does the factory's sap run so low that its seal-doors go slack (SLACK)?  Never in a hive of the first kind."""
    try:
        from . import economy as ECO
        return bool(ECO.is_v2(hive) and ECO.level(hive, "sap") < SLACK)
    except Exception:
        return False


def _truth(H, hive, r, now):
    """Is a rumour still true?  A door: while one of its leaves lets anybody through - unlocked, standing open, gone - or
    while the factory's sap runs low; a count: for its game day; the rest as heard."""
    if r.get("k") != "door" or sap_out(hive):
        return True
    c = r.get("at")
    if c is None:
        return bool(r.get("true"))
    try:
        from . import captive_mind as CM
        w = H.s.world
        if w.get(c[0], c[1], c[2]) is None:
            return bool(r.get("true"))                     # (its chunk is not loaded: as last known)
        return CM.way_open(w, CM.door_leaves(hive, w, c[0], c[1], c[2]))
    except Exception:
        return bool(r.get("true"))


def proved(H, hive, pid, nid, now):
    """She has been to the place a plan goes and nothing shut her out there: what the plan goes by is as good as seen.
    False: no such plan."""
    sh = ensure(hive)
    p = sh["plans"].get(pid) or {}
    r = sh["rum"].get(p.get("rid"))
    me = soc_of(H, nid)
    if r is None or me is None:
        return False
    r["true"] = True
    _know(me, p["rid"], 0.9, now)
    return True


# ====================================================================== her context and her social second
def _neighbours(H, kd, fel, n):
    """The women within her kind's social range among those she sees (c["fel"]: (id, dist, kin, town)), nearest
    first, at most NEIGHBOURS."""
    rng = range_of(kd)
    if rng <= 0.0:
        return []
    return [f for f in (fel or ()) if f[1] <= rng][:NEIGHBOURS]


def context(H, n, hive, dev, kd, c, now):
    """What her social life puts into her mind's context (economy_minds.md 7.3): her ties within her kind's social
    range (count, strongest), the strongest rumour she knows (s, kind), a kin of hers held here and known to her, the
    tie-weighted share of her neighbours standing against the machine (nres) and the boost each of their stands gives
    the same mode of hers for CONTAGION_S (boost), whether she holds a door or a route at PLAN_KNOW (door) and help on
    its way at 0.5 (help)."""
    out = {"ties": (0, 0.0), "know": (0.0, None), "kin_here": False, "nres": 0.0, "door": False, "help": False, "boost": {}}
    s = soc_of(H, n.id, make=False)
    if hive is not None:
        sh = ensure(hive)
        rum = sh["rum"]
    else:
        rum = {}
    if s:
        best = (0.0, None)
        for rid, v in s["know"].items():
            r = rum.get(rid)
            if r is None:
                continue
            v = _f(v)
            if v > best[0]:
                best = (v, r.get("k"))
            k = r.get("k")
            if k in PLAN_RUMOURS and v >= PLAN_KNOW and r.get("true"):
                out["door"] = True
            elif k == "help" and v >= 0.5:
                out["help"] = True
            elif k == "kin" and n.id in (r.get("who") or ()):
                out["kin_here"] = True
        out["know"] = best
    nb = _neighbours(H, kd, c.get("fel"), n)
    if nb:
        idx = _idx(H)
        cnt, strong, wsum, wres = 0, 0.0, 0.0, 0.0
        boost = {}
        for fid, dist, kin, town in nb:
            w = tie(H, n.id, fid)
            if w > 0.3:
                cnt += 1
            strong = max(strong, w)
            fs = (idx.get(fid) or {}).get("soc")
            res = (fs or {}).get("res") if isinstance(fs, dict) else None
            wsum += w
            if isinstance(res, list) and len(res) == 2 and now - _f(res[1], -1e9) <= CONTAGION_S:
                wres += w
                if w > 0.0:
                    boost[res[0]] = max(boost.get(res[0], 0.0), CONTAGION * w)
        out["ties"] = (cnt, round(strong, 3))
        out["nres"] = round(wres / wsum, 3) if wsum > 0 else 0.0
        out["boost"] = boost
    return out


def _openness(sm):
    tags = (sm or {}).get("tags") or {}
    return _clamp(0.3 + 0.4 * _f(tags.get("outgoing"), 0.0) + 0.2 * _f(tags.get("kind"), 0.0)
                  + 0.2 * _f((sm or {}).get("courage"), 0.5) - 0.3 * _f(tags.get("shy"), 0.0), 0.1, 1.0)


def _quell(o):
    """A listener's haze and drugs (an NPC in the world): what keeps a whisper from sinking in."""
    try:
        hush = _f((o.d.get("med") or {}).get("hush"), 0.0)
        return _clamp(hush * 0.8 + _f(getattr(o.body, "sedation", 0.0), 0.0))
    except Exception:
        return 0.0


def p_whisper(openness, tie_w, quell):
    """A rumour's chance of passing to one listener in one real second of whispering."""
    return P_WORLD * _clamp(openness) * (0.5 + _clamp(tie_w)) * (1.0 - 0.8 * _clamp(quell))


def held_tick(H, n, hive, dev, kd, ah, rt, cm, c, now, rng=None):
    """Her social second while held in the world (captive_mind.tick, after her mode and will): her ties grow with the
    women within her kind's social range who are awake; a stand she takes (a resisting mode) is marked for the women
    beside her to feel; watching from her device she may count the watchers' rounds; and in a whispering mode of her
    own kind she may pass what she knows to each woman in range (Devices.say keeps the line).  Returns the line key she
    whispers with (the first rumour that passed), or None."""
    rng = rng or random
    s = soc_of(H, n.id)
    if s is None or hive is None:
        return None
    try:
        from . import background as BG
        if BG.social_mode(H, hive) == "off":
            return None
    except Exception:
        pass
    maybe_step(H, hive, now)
    if not s.get("seed"):
        on_enter(H, n, hive, dev)
    s["h"] = round(_f(c.get("hope"), 0.5), 3)
    last = _f(cm.get("soc_t"), now - 1.0)
    cm["soc_t"] = now
    dt = max(0.0, min(5.0 * _scale(H), now - last))
    rs = dt / _scale(H)                                    # real seconds since her last social second
    m = rt.get("cm")
    from . import captive_mind as CM
    if m and CM._cls(kd, m) == "resisting":
        s["res"] = [m, round(now, 1)]
    nb = _neighbours(H, kd, c.get("fel"), n)
    act = _active(H)
    awake = [f for f in nb if _awake_npc(act.get(f[0]))]
    for fid, dist, kin, town in awake:
        _grow(s, fid, dt / GAME_HOUR, now)
    _count(H, hive, n, kd, rt, cm, c, s, now, rng)
    if not awake or not m or m not in WHISPER or m not in CM._modes(kd) or c.get("fog"):
        return None
    sh = ensure(hive)
    mine = [(rid, _f(v)) for rid, v in s["know"].items() if _f(v) >= KNOW_PASS and rid in sh["rum"]]
    if not mine:
        return None
    op = _openness(_idx(H).get(n.id))
    said = None
    for fid, dist, kin, town in awake:
        o = act.get(fid)
        fs = soc_of(H, fid)
        if o is None or fs is None:
            continue
        p = p_whisper(op, tie(H, n.id, fid), _quell(o)) * min(5.0, rs)
        for rid, v in mine:
            if rng.random() < p:
                _know(fs, rid, KNOW_GIVE * v, now)
                sh["said"] = int(sh.get("said", 0) or 0) + 1
                key = "soc.%s" % sh["rum"][rid]["k"]
                _say_at(H, dev, n, key, now)
                if said is None:
                    said = key
                _heard(H, hive, o, rid, now)
    return said


def _awake_npc(o):
    try:
        return o is not None and o.alive and not o.body.unconscious and not _stasis((o.d.get("ahold") or {}).get("kind"))
    except Exception:
        return False


def _say_at(H, dev, n, key, now):
    if not isinstance(dev, dict):
        return
    try:
        from . import devices as D
        D.say_at(H.devices, dev["id"], n.d.get("first") or getattr(n, "name", None) or n.id, key, now)
    except Exception:
        errors.report("the Hollow: a whisper heard at a device", who=getattr(n, "id", None))


def _heard(H, hive, o, rid, now):
    """A rumour has reached her (in the world): what it is to her - help on the way is hope once (economy_minds.md
    7.3: +0.1 once a rumour), and a thought."""
    try:
        r = ensure(hive)["rum"].get(rid) or {}
        cm = getattr(o, "hollow_cm", None)
        if cm is None:
            return
        got = cm.setdefault("rum_heard", [])
        if rid in got:
            return
        got.append(rid)
        if len(got) > 16:
            del got[:len(got) - 16]
        if r.get("k") == "help":
            h = cm.get("hope")
            cm["hope"] = _clamp((0.5 if h is None else h) + 0.1)
        from . import captive_mind as CM
        CM._think(H, o, "soc.%s" % r.get("k"), now)
    except Exception:
        errors.report("the Hollow: a whisper heard", who=getattr(o, "id", None))


def _count(H, hive, n, kd, rt, cm, c, s, now, rng):
    """Watching from her device she may count the watchers' rounds: a Sentinel passing in view, and passing again a
    round later - then she knows when nobody looks (a count rumour, true for a game day)."""
    al = c.get("al")
    if not al or al[2] != "sentinel" or al[1] > 16.0:
        return
    from . import captive_mind as CM
    m = rt.get("cm")
    if not m or CM._hm(kd, m) not in ("watch", "count", "listen"):
        return
    sent = s.get("sent")
    if not isinstance(sent, list):
        sent = s["sent"] = []
    if sent and now - _f(sent[-1], -1e9) < SENT_GAP:
        sent[-1] = round(now, 1)                           # (the same pass, still in view)
        return
    sent.append(round(now, 1))
    del sent[:-4]
    if len(sent) >= 2 and sent[-1] - sent[-2] >= SENT_ROUND:
        p = 0.3 + 0.4 * _f(c.get("intellectual"), 0.0) + 0.2 * _f(c.get("curious"), 0.0)
        if rng.random() < p:
            deck = KS.deck_index(dev_of(H, n) or {}) + 1
            learn(H, hive, n.id, "count", deck=deck, s=0.7, now=now)
            s["sent"] = []


def dev_of(H, n):
    try:
        return H.devices.get((n.d.get("ahold") or {}).get("dev"))[1]
    except Exception:
        return None


def loose_tick(H, n, hive, cm, fel, now, pen=None):
    """A loose or penned woman (captive_mind.candidates): her ties grow with the women about her within PEN_RANGE - but
    for the women of her own pen, whose ties grow and whose rumours pass in the pen's own pass (_step), watched or not -
    and a v1 hive's social step is pulled."""
    s = soc_of(H, n.id)
    if s is None or hive is None:
        return
    maybe_step(H, hive, now)
    if not s.get("seed"):
        on_enter(H, n, hive, None)
    if cm.get("hope") is not None:
        s["h"] = round(_f(cm["hope"], 0.5), 3)             # (what ripens a plan of hers, as while she is held)
    last = _f(cm.get("soc_t"), now)
    cm["soc_t"] = now
    dt = max(0.0, min(30.0 * _scale(H), now - last))
    act = _active(H)
    mates = set((pen or {}).get("occ") or ()) if isinstance(pen, dict) else ()
    for fid, dist, kin, town in (fel or ())[:NEIGHBOURS]:
        if fid in mates:
            continue                                       # (her pen's own pass grows it: never twice)
        if dist <= PEN_RANGE and _awake_npc(act.get(fid)):
            _grow(s, fid, dt / GAME_HOUR, now)


def comforted(H, a, b, now, rng=None):
    """a came to the bars and comforted b (HollowComfort): their tie grows, and comfort is a whisper - for the while it
    lasts, what a knows may pass to b."""
    rng = rng or random
    bond(H, a.id, b.id, TIE_COMFORT, now)
    hive = None
    try:
        hid = (a.d.get("taken") or {}).get("hive")
        hive = H.hives.get(hid) if hid else None
    except Exception:
        hive = None
    sa, sb = soc_of(H, a.id), soc_of(H, b.id)
    if hive is None or sa is None or sb is None:
        return
    sh = ensure(hive)
    op = _openness(_idx(H).get(a.id))
    p1 = p_whisper(op, tie(H, a.id, b.id), _quell(b))
    p = 1.0 - (1.0 - p1) ** 10.0                          # (some ten seconds at the bars)
    for rid, v in list(sa["know"].items()):
        if _f(v) >= KNOW_PASS and rid in sh["rum"] and rng.random() < p:
            _know(sb, rid, KNOW_GIVE * _f(v), now)
            sh["said"] = int(sh.get("said", 0) or 0) + 1
            _heard(H, hive, b, rid, now)


def on_enter(H, n, hive, dev):
    """Her ties seeded the first time she is held here (economy_minds.md 7.6): kin and friends among the hive's
    captives at TIE_KIN, women of her own town at TIE_TOWN - both ways."""
    if hive is None:
        return
    s = soc_of(H, n.id if not isinstance(n, str) else n)
    if s is None or s.get("seed"):
        return
    nid = n.id if not isinstance(n, str) else n
    try:
        now = float(H.now())
    except Exception:
        now = 0.0
    s["seed"] = round(now, 1)
    idx = _idx(H)
    me = idx.get(nid) or {}
    kin = set(me.get("kin") or ())
    if me.get("partner"):
        kin.add(me["partner"])
    rel = me.get("rel") or {}
    town = me.get("town")
    for oid in list(hive.get("captives") or ()):
        if oid == nid:
            continue
        o = idx.get(oid) or {}
        if not o.get("alive", True):
            continue
        r = rel.get(oid)
        friend = isinstance(r, (list, tuple)) and r and _f(r[0], 0.0) > 0.45
        w = TIE_KIN if (oid in kin or nid in (o.get("kin") or ()) or friend) else TIE_TOWN if (town and o.get("town") == town) else 0.0
        if w <= 0.0:
            continue
        so = soc_of(H, oid)
        if _f(s["ties"].get(oid), 0.0) < w:
            _set_tie(s, oid, w, now)
        if so is not None and _f(so["ties"].get(nid), 0.0) < w:
            _set_tie(so, nid, w, now)


def on_release(H, hive, nid, why, now):
    """She is out of her device (freed, set down by the floor, let go when the power failed) or out of a pen that stood
    open: a plan of hers that is ready finds its window in her - and one that ripens within PLAN_OPEN_S of it still does
    (her soc record's "out_t")."""
    if hive is None or why in ("death", "transfer", "capture", "intake"):
        return                                             # (the Sorting Maw's intake hands her on: nobody is let out)
    s = soc_of(H, nid)
    if s is not None:
        s["out_t"] = round(now, 1)
    trig = "power" if why == "power" else "release"
    for p in ensure(hive)["plans"].values():
        if nid not in p.get("m", ()):
            continue
        _out(p, nid)
        if _f(p.get("ready"), 0.0) >= PLAN_FIRE:
            _open(p, trig, now)


def _open(p, why, now):
    """The plan's window opens for `why` - or stands open already, and why is a better cause than it has had (RANK: the
    doors slack, the light out): a new chance, even for those who found the way shut."""
    if p.get("open") and RANK.get(why, 0) <= RANK.get(p.get("trig"), 0):
        return
    p["open"] = round(now, 1)
    p["trig"] = why
    p["tried"] = {}


def _close(p):
    """The window's cause is gone and nobody is on her way: the plan waits for the next."""
    p.update({"open": None, "trig": None, "lead": None, "tried": {}})


def _out(p, nid):
    """She is out of her device, loose: caught again, the plan falls apart (_plans)."""
    lo = p.get("loose")
    if not isinstance(lo, list):
        lo = p["loose"] = []
    if nid not in lo:
        lo.append(nid)


def _tried(p, nid, now):
    """Has she found the way they planned shut (shut()), less than PLAN_AGAIN_S ago?"""
    tr = p.get("tried")
    t = _f(tr.get(nid), None) if isinstance(tr, dict) else None
    return t is not None and now - t < PLAN_AGAIN_S


def _leads(H, p, now, nid=None, beside=None):
    """Is the one who went first still on her way - in the world, loose, on her feet, the way not found shut - and, for
    nid, near enough to go with (beside: the one she keeps with already: how far off she loses her is for her own walk)?"""
    lead = p.get("lead")
    o = _active(H).get(lead) if lead else None
    if o is None or lead == nid or lead not in p.get("m", ()) or not _awake_npc(o) or o.d.get("ahold") \
            or (o.d.get("taken") or {}).get("stage") != "loose" or _tried(p, lead, now):
        return False
    if nid is None or lead == beside:
        return True
    me = _active(H).get(nid)
    return me is not None and abs(me.pos[1] - o.pos[1]) <= LEAD_DY and math.dist(me.pos, o.pos) <= LEAD_R


def plan_for(H, hive, nid, now, beside=None):
    """(goal cell, the member to follow or None, pid) when a plan of hers has its window open and the way is still hers to
    try: with the one who went first while she is near and on her way (beside: the one she keeps with already, up a flight
    of stairs or not), else by herself - but not again at once where she found it shut.  None otherwise."""
    if hive is None:
        return None
    sh = ensure(hive)
    for pid, p in sh["plans"].items():
        if nid not in p.get("m", ()) or not p.get("open"):
            continue
        goal = (sh["rum"].get(p.get("rid")) or {}).get("at")
        if goal is None:
            continue
        if _tried(p, nid, now):
            continue                                       # (behind somebody else no more than by herself)
        return list(goal), p.get("lead") if _leads(H, p, now, nid, beside) else None, pid
    return None


def shut(H, hive, nid, now, pid=None, at=None):
    """The way a plan goes was shut to her - a door that held, or she was turned back from it time and again: she ran plan
    pid's, or (at: the door's cell) one that goes there.  Those of it who are loose beside her have seen it too; none of
    them runs it again for PLAN_AGAIN_S, unless a better cause comes (_open)."""
    if not isinstance(hive, dict):
        return
    sh = ensure(hive)
    act = _active(H)
    me = act.get(nid)
    cell = _cell(at)
    for q, p in sh["plans"].items():
        if nid not in p.get("m", ()) or not p.get("open"):
            continue
        if q != pid:
            goal = (sh["rum"].get(p.get("rid")) or {}).get("at")
            if cell is None or goal is None or math.dist(goal, cell) > 3.0:
                continue
        if not isinstance(p.get("tried"), dict):
            p["tried"] = {}
        for x in p["m"]:
            o = act.get(x)
            if x == nid or (me is not None and o is not None and math.dist(o.pos, me.pos) <= SEEN_R and _state(H, hive, x)[1]):
                p["tried"][x] = round(now, 1)


def started(H, hive, pid, nid, now):
    """She is on her way, the way they planned: the first of them leads (one still on her way keeps the lead)."""
    p = ensure(hive)["plans"].get(pid) if hive is not None else None
    if p is None:
        return
    if not _leads(H, p, now):
        p["lead"] = nid
    _out(p, nid)


# ====================================================================== the background (and a v1 hive's step)
def maybe_step(H, hive, now):
    """A v1 hive has no v2 beat: while women of it are in the world their minds step its social life every V1_STEP
    clock seconds (the background's own pass, social mode "full")."""
    if not isinstance(hive, dict) or hive.get("gen") == 2:
        return
    sh = ensure(hive)
    bt = _f(sh.get("bt"), None)
    if bt is None:
        sh["bt"] = round(now, 1)
        return
    if now - bt >= V1_STEP:
        sh["bt"] = round(now, 1)
        try:
            _step(H, hive, min(now - bt, GAME_DAY), now, "full")
        except Exception:
            errors.report("the Hollow: social life (a v1 hive)", who=hive.get("id"))


def bg(H, hive, dtc, now):
    """Social life over dtc clock seconds (beat2's step 8; economy_minds.md 7.6): near ("full") and far ("bg") the
    pairs of each device group and pen grow their ties and whisper (q = 1 - exp(-0.6 x tie x h)) - near, two women held
    in the world whisper by their minds instead (held_tick), a pen's by this pass, aloud -, ties and what women know fade
    apart, rumours die or stop being true, plans form, ripen, find their windows and dissolve; remote ("off"): nothing
    moves (frozen)."""
    if not isinstance(hive, dict):
        return None
    try:
        from . import background as BG
        mode = BG.social_mode(H, hive)
    except Exception:
        mode = "bg"
    if mode == "off":
        return None
    sh = ensure(hive)
    acc = _f(sh.get("acc"), 0.0) + max(0.0, _f(dtc, 0.0))
    if acc < STEP_S:
        sh["acc"] = round(acc, 3)                          # (a near beat of a second: gathered, stepped every STEP_S)
        return None
    sh["acc"] = 0.0
    return _step(H, hive, min(acc, GAME_DAY), now, mode)


def _place_nid(hive, place):
    if place[0] == "pen":
        return place[2]
    dev = (hive.get("devices") or {}).get(place[0])
    if dev is None:
        return None
    occ = dev.get("occ") or ()
    return occ[place[1]] if 0 <= place[1] < len(occ) else None


def _places(dev):
    """Where each of its women is held (dev["body"], as Kind.body_at gave it): [[x, y, z], ...], or None for a record without."""
    body = dev.get("body")
    n = len(dev.get("occ") or ())
    if isinstance(body, list) and len(body) >= n and all(isinstance(b, (list, tuple)) and len(b) >= 3 for b in body[:n]):
        got = [tuple(b[:3]) for b in body[:n]]
        if len(set(got)) == n:                             # (one spot for them all: a record without its layout)
            return got
    return None


def _pairs(hive):
    """(the pairs of places who can whisper to each other, those who only hear each other tap), each (place a, place b,
    rate), a place (dev id, slot); cached on the devices.  Whispering is what it is in the world (_neighbours): two women
    of a kind with an adjacency, in one hall, held within its range of each other - in one machine or in two side by
    side.  A tap carries further: along a tier (its knock codes, x RATE["knock"]) and, on a trunk, between all its kind's
    places in the hive.  A pen's women are paired as they are found each beat."""
    devs = hive.get("devices") or {}
    key = (id(devs), len(devs))
    got = _GROUPS.get(hive.get("id"))
    if got is not None and got[0] == key:
        return got[1], got[2]
    near, taps = [], []
    kinds = {}
    for did in sorted(devs):
        if social_of(devs[did].get("kind")).get("adjacent") is not None:
            kinds.setdefault(devs[did].get("kind"), []).append((did, devs[did], _places(devs[did])))
    for kind, lst in kinds.items():
        s = social_of(kind)
        adj, rng, trunk = s.get("adjacent"), range_of(kind), s.get("channel") == "trunk"
        base = RATE.get(s.get("channel"), 1.0)
        for x, (da, a, pa) in enumerate(lst):
            for db, b, pb in lst[x:]:
                hall = (a.get("hall") or a.get("room"), KS.deck_index(a)) == (b.get("hall") or b.get("room"), KS.deck_index(b))
                if not (hall or trunk):
                    continue
                for i in range(len(a.get("occ") or ())):
                    for j in range(i + 1 if da == db else 0, len(b.get("occ") or ())):
                        if pa and pb:
                            close = math.dist(pa[i], pb[j]) <= rng
                        elif da == db:                         # (no places on the record: by their order, or the anchors)
                            close = adj in ("ring", "pair") or j == i + 1
                        else:
                            close = math.dist(a.get("a") or (0, 0, 0), b.get("a") or (0, 0, 0)) <= rng + 1.0
                        if hall and rng > 0.0 and close:
                            near.append(((da, i), (db, j), base))
                        elif trunk:
                            taps.append(((da, i), (db, j), base))
                        elif adj == "tier" and da == db:
                            taps.append(((da, i), (db, j), base * RATE["knock"]))
    _GROUPS[hive.get("id")] = (key, near, taps)
    return near, taps


def _groups(hive):
    """The pairs of places whose women are within each other's social range: _pairs' first."""
    return _pairs(hive)[0]


def _pen_pairs(hive):
    out = []
    for pen in hive.get("pens") or ():
        occ = [x for x in (pen.get("occ") or ()) if isinstance(x, str)]
        for i in range(len(occ)):
            for j in range(i + 1, len(occ)):
                out.append((("pen", pen.get("id"), occ[i]), ("pen", pen.get("id"), occ[j]), 1.0))
    return out


def _in_world(H, nid):
    return nid in _active(H)


def _asleep(H, nid):
    """Asleep, or out cold, in the world (out of it nobody's sleep is known)."""
    o = _active(H).get(nid)
    return o is not None and bool(getattr(o, "sleeping", False) or o.body.unconscious)


def _told(H, hive, x, y, rid, now):
    """In a pen, something x knows was news to y: what it is to y (_heard), and what x whispered - whoever of them is in the
    world."""
    act = _active(H)
    if y in act:
        _heard(H, hive, act[y], rid, now)
    if x in act:
        try:
            from . import captive_mind as CM
            CM.whispered(H, act[x], "soc.%s" % ensure(hive)["rum"][rid].get("k"), now)
        except Exception:
            errors.report("the Hollow: a whisper in a pen", who=x)


def _awake_idx(H, hive, nid):
    """Out of the world: awake unless held in a stasis kind (in the world: as the body says)."""
    o = _active(H).get(nid)
    if o is not None:
        return _awake_npc(o)
    sm = _idx(H).get(nid) or {}
    if not sm.get("alive", True):
        return False
    dev = (sm.get("taken") or {}).get("dev")
    if dev:
        d = (hive.get("devices") or {}).get(dev)
        if d is not None and _stasis(d.get("kind")):
            return False
    return True


def _step(H, hive, dtc, now, mode):
    sh = ensure(hive)
    sh["n"] = int(sh.get("n", 0) or 0) + 1
    h = dtc / GAME_HOUR
    rng = random.Random(hash64(int(_f(hive.get("seed"), 0.0)), "soc", sh["n"]))
    # 1. the rumours: dead ones dropped, a door's truth looked at
    for rid in list(sh["rum"]):
        r = sh["rum"][rid]
        if not _alive_rumour(r, now):
            sh["rum"].pop(rid, None)
            continue
        if r.get("k") == "door":
            r["true"] = bool(_truth(H, hive, r, now))
    # 2. the pairs: ties grow, rumours pass
    t0 = now - dtc
    together = set()
    passes = 0
    slept, sleep = sh.get("slept") or {}, {}
    if h > 0.0:
        near, taps = _pairs(hive)
        for pa, pb, rate, tap in [p + (False,) for p in near + _pen_pairs(hive)] + [p + (True,) for p in taps]:
            a, b = _place_nid(hive, pa), _place_nid(hive, pb)
            if not a or not b or a == b:
                continue
            hh = h
            if pa[0] == "pen":
                # nobody is told anything in her sleep: the hours one of them slept beside the other are kept and made up
                # for once both are awake - so a pen passes on as much watched as unwatched, where nobody's sleep is known
                k = "%s %s" % ((a, b) if a < b else (b, a))
                hh = min(SLEPT_MAX, h + _f(slept.get(k)))
                if _asleep(H, a) or _asleep(H, b):
                    sleep[k] = round(hh, 5)
                    together.add((a, b))
                    together.add((b, a))
                    continue
            if not (_awake_idx(H, hive, a) and _awake_idx(H, hive, b)):
                continue
            met = not tap or pa[0] == pb[0]                # (a stranger's taps on the trunk make nobody known to her)
            if met:
                together.add((a, b))
                together.add((b, a))
            if mode == "full" and pa[0] != "pen" and not tap and _in_world(H, a) and _in_world(H, b):
                continue                                   # (held in the world, their minds whisper and grow their ties;
                #                                            a pen's women whisper by this pass, watched or not - their
                #                                            minds there only comfort - so the tiers change cost only;
                #                                            so do the women who only hear each other tap)
            sa, sb = soc_of(H, a), soc_of(H, b)
            if sa is None or sb is None:
                continue
            if met:
                _grow(sa, b, hh, now)
                _grow(sb, a, hh, now)
            w = tie(H, a, b) if met else max(TRUNK_TIE, tie(H, a, b))
            q = 1.0 - math.exp(-Q_BG * w * hh * rate)
            for x, y, sx, sy in ((a, b, sa, sb), (b, a, sb, sa)):
                for rid, v in list(sx["know"].items()):
                    if _f(v) >= KNOW_PASS and rid in sh["rum"] and rng.random() < q:
                        news = rid not in sy["know"]
                        _know(sy, rid, KNOW_GIVE * _f(v), now)
                        passes += 1
                        if news and pa[0] == "pen":
                            _told(H, hive, x, y, rid, now)
        if sleep:
            sh["slept"] = sleep
        else:
            sh.pop("slept", None)
    sh["bgp"] = int(sh.get("bgp", 0) or 0) + passes
    # 3. the fades: ties apart, what she knows unheard (closed form: from the beat's start or the last time together)
    idx = _idx(H)
    for nid in list(hive.get("captives") or ()):
        s = (idx.get(nid) or {}).get("soc")
        if not isinstance(s, dict):
            continue
        for k in ("ties", "tt", "know", "kt"):
            if not isinstance(s.get(k), dict):
                s[k] = {}
        for oid in list(s["ties"]):
            if (nid, oid) in together:
                continue
            since = max(t0, _f(s["tt"].get(oid), t0))
            fade = TIE_FADE * max(0.0, now - since) / GAME_DAY
            if fade > 0.0:
                w = _f(s["ties"][oid]) - fade
                if w <= 0.001:
                    s["ties"].pop(oid, None)
                    s["tt"].pop(oid, None)
                else:
                    s["ties"][oid] = round(w, 6)
                    s["tt"][oid] = round(now, 1)
        for rid in list(s["know"]):
            if rid not in sh["rum"]:
                s["know"].pop(rid, None)
                s["kt"].pop(rid, None)
                continue
            since = max(t0, _f(s["kt"].get(rid), t0))
            v = _f(s["know"][rid]) - KNOW_FADE * max(0.0, now - since) / GAME_DAY
            if v <= 0.001:
                s["know"].pop(rid, None)
                s["kt"].pop(rid, None)
            else:
                s["know"][rid] = round(v, 6)
                s["kt"][rid] = round(now, 1)
    # 4. the plans
    try:
        _plans(H, hive, sh, now, h)
    except Exception:
        errors.report("the Hollow: the held women's plans", who=hive.get("id"))
    return {"passes": passes, "rumours": len(sh["rum"]), "plans": len(sh["plans"])}


def _state(H, hive, nid):
    """(held, loose, deck) of a captive of the hive: held in a device, loose in its halls, its deck (1..3)."""
    o = _active(H).get(nid)
    if o is not None:
        ah = o.d.get("ahold")
        tk = o.d.get("taken") or {}
        if ah:
            dev = (hive.get("devices") or {}).get(ah.get("dev")) or {}
            return True, False, KS.deck_index(dev) + 1
        stage = tk.get("stage")
        pos = o.pos
    else:
        sm = _idx(H).get(nid) or {}
        tk = sm.get("taken") or {}
        if tk.get("dev"):
            dev = (hive.get("devices") or {}).get(tk.get("dev")) or {}
            return True, False, KS.deck_index(dev) + 1
        stage = tk.get("stage")
        pos = sm.get("pos")
    deck = 1
    try:
        from . import economy as ECO
        d = ECO.deck_of_pos(hive, pos) if pos else None
        deck = (d + 1) if d is not None else 1
    except Exception:
        pass
    for pen in hive.get("pens") or ():
        if nid in (pen.get("occ") or ()):
            return False, False, int(_f(pen.get("deck"), 1.0) or 1)
    return False, stage == "loose", deck


def _night(H):
    try:
        return bool(H.s.npcs.is_night())
    except Exception:
        return False


def _window(H, hive, p, r, states, now=None):
    """Why the plan's window is open now (None: shut), the best cause first (RANK).  The sap low at a door (a factory's: it
    goes slack), the deck's power in RELEASE or FAILED (the devices let go), night with a member loose, a member let out
    (loose within PLAN_OPEN_S of her release: economy_minds.md 7.6's "a member released" - by day a member long loose is
    not a window)."""
    if r.get("k") == "door" and sap_out(hive):
        return "sap"
    try:
        from . import economy as ECO
        band = ECO.band(hive, {"deck": p.get("deck") or 1})
        if band in ("release", "failed"):
            return "power"
    except Exception:
        pass
    loose = [x for x, st in states.items() if st[1]]
    if not loose:
        return None
    if _night(H):
        return "night"
    if now is None:
        try:
            now = float(H.now())
        except Exception:
            return None
    idx = _idx(H)
    for x in loose:
        s = (idx.get(x) or {}).get("soc")
        out = _f((s or {}).get("out_t"), None) if isinstance(s, dict) else None
        if out is not None and 0.0 <= now - out <= PLAN_OPEN_S:
            return "release"
    return None


def _plans(H, hive, sh, now, h):
    plans = sh["plans"]
    rum = sh["rum"]
    idx = _idx(H)
    caps = set(hive.get("captives") or ())
    # dissolve, end
    for pid in list(plans):
        p = plans[pid]
        m = [x for x in p.get("m", ()) if x in caps and (idx.get(x) or {}).get("alive", True)]
        r = rum.get(p.get("rid"))
        if r is None or not m:
            plans.pop(pid, None)
            continue
        p["m"] = m
        states = {x: _state(H, hive, x) for x in m}
        out = [x for x in p.get("loose") or () if x in states]
        moved = [x for x, st in states.items() if not st[1] and st[2] != p.get("deck")]
        caught = [x for x in out if not states[x][1]]
        if moved or caught or (len(m) < 2 and not p.get("open")):
            plans.pop(pid, None)                           # (moved off the deck, or caught again: it falls apart)
            continue
        p["loose"] = out + [x for x in m if states[x][1] and x not in out]
        if not p.get("open"):
            continue
        why = _window(H, hive, p, r, states, now)
        if why:
            _open(p, why, now)                             # (a better cause than it had: a new chance)
        elif not _leads(H, p, now):
            _close(p)                                      # (its cause gone and nobody on her way: it waits for the next)
    # form (and kin join)
    for a in sorted(caps):
        sa = (idx.get(a) or {}).get("soc")
        if not isinstance(sa, dict):
            continue
        for b, w in list((sa.get("ties") or {}).items()):
            if b <= a or b not in caps or _f(w) < PLAN_TIE:
                continue
            sb = (idx.get(b) or {}).get("soc")
            if not isinstance(sb, dict):
                continue
            for rid, v in (sa.get("know") or {}).items():
                r = rum.get(rid)
                if r is None or r.get("k") not in PLAN_RUMOURS or not r.get("true") or _f(v) < PLAN_KNOW:
                    continue
                if _f((sb.get("know") or {}).get(rid), 0.0) < PLAN_KNOW:
                    continue
                sta, stb = _state(H, hive, a), _state(H, hive, b)
                if sta[2] != stb[2]:
                    continue
                _join(sh, rid, (a, b), sta[2], now, H, hive)
                break
    # ready, the window
    for pid, p in plans.items():
        m = p["m"]
        r = rum.get(p.get("rid")) or {}
        mean = 0.0
        counted = False
        for x in m:
            sm = idx.get(x) or {}
            s = sm.get("soc") if isinstance(sm.get("soc"), dict) else {}
            mean += (_f(sm.get("courage"), 0.5) + _f(s.get("h"), 0.5)) / 2.0
            if not counted:
                for rid, v in (s.get("know") or {}).items():
                    if (rum.get(rid) or {}).get("k") == "count" and _f(v) >= 0.5:
                        counted = True
                        break
        mean /= max(1, len(m))
        p["ready"] = round(_clamp(_f(p.get("ready"), 0.0) + PLAN_RATE * h * mean * (1.5 if counted else 1.0)), 4)
        if p["ready"] >= PLAN_FIRE and not p.get("open"):
            states = {x: _state(H, hive, x) for x in m}
            why = _window(H, hive, p, r, states, now)
            if why:
                _open(p, why, now)


def _join(sh, rid, pair, deck, now, H, hive):
    plans = sh["plans"]
    for p in plans.values():
        if p.get("rid") == rid and p.get("deck") == deck and (pair[0] in p["m"] or pair[1] in p["m"]):
            for x in pair:
                if x not in p["m"] and len(p["m"]) < PLAN_M:
                    p["m"].append(x)
            return p
    if any(x in p.get("m", ()) for p in plans.values() for x in pair):
        return None                                        # (one plan at a time)
    if len(plans) >= PLANS_MAX:
        return None
    pid = _new_id(sh, "p", hive)
    p = plans[pid] = {"m": list(pair), "rid": rid, "ready": 0.0, "trig": None, "t": round(now, 1), "deck": deck,
                      "open": None, "lead": None, "loose": [], "tried": {}}
    # a kin held here (known: a kin rumour naming her) joins the plan
    idx = _idx(H)
    for x in list(pair):
        s = (idx.get(x) or {}).get("soc") if isinstance((idx.get(x) or {}).get("soc"), dict) else {}
        for r_id in (s.get("know") or {}):
            r = sh["rum"].get(r_id) or {}
            if r.get("k") == "kin" and x in (r.get("who") or ()):
                for y in r.get("who") or ():
                    if y != x and y not in p["m"] and len(p["m"]) < PLAN_M and y in (hive.get("captives") or ()) \
                            and _state(H, hive, y)[2] == deck:
                        p["m"].append(y)
    return p


def stats(hive):
    sh = ensure(hive)
    return {"rumours": len(sh["rum"]), "plans": len(sh["plans"]), "said": int(sh.get("said", 0) or 0),
            "bgp": int(sh.get("bgp", 0) or 0), "beats": int(sh.get("n", 0) or 0)}
