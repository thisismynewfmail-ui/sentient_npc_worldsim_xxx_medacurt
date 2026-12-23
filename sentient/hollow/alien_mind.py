"""The minds of the Hollow's castes (docs/hollow.md "Castes, drives and the alien mind").

Interface (every call guarded by its caller):
    candidates(brain, ctx, n, out, add, sch)   the brain's candidates for an alien in the world (ai/brain.py hands aliens
                                                here, before the human emergencies); returns `out`
    on_activate(H, n)                           an alien came into the world: resume its task at once
    bg_hive(H, hive, dtc, now, near)            the hive's people out of the world over dtc clock seconds
    on_alarm(H, hive, why, nid, by, pos=None)   something is wrong in the hive (a captive freed, a door broken, a screech)
    shed(H, n, why="torn")                      a Mask's face comes away (town_watch: a guard's grapple tore it through)
    percept(mgr, n, o, pc)                      what a person sees of an alien (fields on the percept)
    persona_clause(n, ctx)                      the language model's clause for one of them
    reply(rng, n, text, ctx, player)            a template answer (no language model)

An alien decides like anyone (ai/brain.py: scored candidates, habits, hysteresis) from what it perceives - by light and
line of sight, as people do (npcs._perceive) - sorted the hive's way: specimens (adult women free of the hive: takeable),
threats (armed, a guard, the player), cover (anyone else), the hive's captives loose or held; from its drives (acquire,
strip, conceal, obey, aggress, preserve, explore, tend: each unit's own, around its caste's), from what the hive needs
and knows (orders, missions, alarm, power) and from chance.  The actions are in alien_actions.py.

The human reactions an alien's body would otherwise set off (a flinch, running off screaming at a blow, a touch read as
welcome) are numbed on activation: what hurt it, its own mind sees (_wounds) - and a blow also tears a Mask's face.

A harrow-ship's crew follows the ship's tasks (ufo.py): "board" (to the ship before it lifts, or back to it), "fetch"
(set down near a woman under a roof: in after her, the lash or the sting, and out to the ship with her), "ufo" (aboard).

A factory hive (generator 2) works from its chore index (chores.py; economy_minds.md 6): no unit looks through the
hive's machines - each caste is offered the best open chores of its deck (_wright2, _drone2, _keeper2).  Its Keepers take
the vital floor's asks before anything else (chores.floor_watch), then the Cantor's orders by weight and by the way,
their own deck's first; they meet capsules, play the Carillon, and answer what they see in the women they hold - never
with a new harm: a terror that will not pass brings a seat at a Consoler, or a breath of the Censer.  When its heart is
stopped every one of them stands still for three seconds.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..ai import actions as A
from ..life.memory import GAME_DAY, GAME_HOUR
from . import is_hollow, masked, target_ok, takeable, player_hidden, pen_room
from . import alien_actions as AA

ALARM_FRESH = 60.0          # clock seconds an alarm keeps the hive's people turned toward it
SCREECH_EVERY = 25.0        # a unit screeches at most this often
FOE_FRESH = 14.0            # a blow is answered this long after
VAT_BG = GAME_DAY * 0.25    # a worn Mask at home out of the world has a new face after this long
LURE_EVENING = (17.0, 22.0)
# (v2) which of the Cantor's orders a free Keeper takes in a v2 hive: its halls lie far apart and a fetch and a lead take
# minutes, so "the nearest captive first" (v1's rule) leaves a far order waiting for good behind the ones that keep coming
# near.  The vital floor's orders ("failing": her body failing in a device, to recovery - boundary 4) come before every
# other, always, whatever the others have waited.  Among the rest - and among the floor's own - an order counts
# ORDER_DECK metres farther a deck between them and ORDER_AGE metres nearer a second it has waited since it was first
# posted ("t0": the floor renews a failing order's "t" each time it asks again, never "t0"), at most ORDER_AGE_MAX
# seconds' worth - enough for any order waiting that long to come before every fresh one of its class (a hive's spread of
# distance, decks and class is under 500 m), so none waits for good; a recovery's a little sooner, and setting someone on
# show in the gallery waits behind the hive's work.
ORDER_DECK = 30.0
ORDER_AGE = 1.0
ORDER_AGE_MAX = 600.0
ORDER_CLASS = {"drained": -30.0, "leached": -30.0, "voiceless": -30.0, "spent": -30.0, "gallery": 150.0}
ORDER_AWAY = 3.0            # (6.4) a metre off a Keeper's own decks counts so many: he leaves them only for prio 2 and up
CALL_WAIT = 120.0           # clock s an order the Carillon may answer is left to the bells before a Keeper leads her by hand
FRANTIC_S = 20.0            # (6.5) a held woman's terror seen going on this long: something is done for her
UNEASY_S = 60.0             # ... a woman fighting a crowned machine this long: a Wright looks it over
TOLD_S = 100.0              # what was done for her is given this long to help before anything else is
SETTLE_FRESH = 100.0        # a crown that slipped this long ago has long been its own again: nobody goes to her for it now
SEEN_FRESH = 60.0           # a Vigil's sighting is answered while it is this fresh
GUARD_S = 100.0             # the column is watched this long after its rhythm was stopped
FALSE_WAIT = 4.0 * GAME_HOUR    # how long a raider waits where a false sum sent it
SAP_SLACK = 0.25            # the sap at which the seal-doors sag (economy_minds.md 2)


# ====================================================================== the nerves
class _Numb(list):
    """An alien's nerves: no sensation reaches the human reactions (npcs._feel)."""

    def append(self, x):
        pass

    def extend(self, x):
        pass


# ====================================================================== thoughts that are not its own
_HUMAN = None


def _human_lines():
    """The brain's human group thoughts (brain.THOUGHTS), as (prefix, suffix) around their placeholders."""
    global _HUMAN
    if _HUMAN is None:
        out = []
        try:
            from ..ai import brain as BR
            for lines in BR.THOUGHTS.values():
                for ln in lines:
                    if "{" in ln:
                        out.append((ln[:ln.index("{")], ln[ln.rindex("}") + 1:]))
                    else:
                        out.append((ln, ""))
        except Exception:
            out = []
        _HUMAN = out
    return _HUMAN


def _scrub(n, ctx):
    """A true form thinks no human thought (the brain fills in a group's stock thought now and then): its own instead."""
    if masked(n):
        return
    th = n.mind.thoughts
    if not th:
        return
    t, text = th[-1]
    for pre, suf in _human_lines():
        if text.startswith(pre) and text.endswith(suf) and len(text) >= len(pre) + len(suf):
            s = AA.thought_text(n, ctx)
            if s:
                th[-1] = (t, s)
            else:
                th.pop()
            return


# ====================================================================== what it sees, the hive's way
def _look(ctx, H, hive, n):
    """The unit's percepts sorted: spec (adult women free of the hive) with down (those lying senseless), threat (armed,
    a guard or soldier, the player), cover (anyone else), loose (the hive's captives loose - not in a device, a pen, on a
    tether or under a crown), taken (any captive at all), intr (intruders inside the walls: the player, any person not
    a captive)."""
    pid = ctx.s.player.id
    hid = hive["id"]
    see = {"spec": [], "down": [], "threat": [], "cover": [], "loose": [], "taken": [], "intr": [], "player": None, "people": 0}
    for pc in getattr(n, "percepts", None) or ():
        kind = pc.get("kind")
        if kind != "person" and not (kind == "weapon_aimed" and pc.get("id") == pid):
            continue                                # (the player aiming a drawn weapon at it is seen as that: npcs._percept)
        oid = pc.get("id")
        if oid == n.id:
            continue
        if pc.get("player") or oid == pid:
            if player_hidden(ctx.s):
                continue                            # (creative mode: the player is not there for it - seen or aiming)
            see["player"] = pc
            see["threat"].append(pc)
            if H.inside(hive, ctx.s.player.pos):
                see["intr"].append((pc, None))
            continue
        if pc.get("hollow") or pc.get("mask") is not None:
            continue                                # one of them (this hive's, or another's)
        o = ctx.active.get(oid)
        if o is None or not o.alive:
            continue
        if o.d.get("taken"):
            see["taken"].append((pc, o))
            if (o.d["taken"] or {}).get("hive") == hid and AA.stage_of(H, o) == "loose" and _hunted(o):
                see["loose"].append((pc, o))
            continue
        if o.d.get("ahold") or o.d.get("tether") or o.d.get("crown") or o.d.get("display"):
            continue
        see["people"] += 1
        armed = bool(pc.get("armed")) or o.profession in ("guard", "soldier")
        if armed:
            see["threat"].append(pc)
        if takeable(o):
            see["spec"].append((pc, o))
            if o.body.unconscious:
                see["down"].append((pc, o))
        elif not armed:
            see["cover"].append(pc)
        if H.inside(hive, o.pos):
            see["intr"].append((pc, o))
    return see


def _hunted(o):
    """Is this loose captive one to be caught again?  Not one who walks a call of theirs, nor one the vital floor let out
    and still watches over: an order fetches her."""
    return not AA.tended(o) and not AA.CH().called_of(o)


def _wounds(H, ctx, n, rt, now, struck=False):
    """What hurt it since it last looked (each part's loss over its maximum); a blow tears a Mask's face as much.  Whoever
    struck it (n.combat) is its foe only when the loss came with a blow (struck: the brain told "attacked" - npcs.attack),
    never for a fall or a bleed long after."""
    parts = n.body.parts
    cur = {k: p["hp"] for k, p in parts.items()}
    last = rt.get("hp")
    rt["hp"] = cur
    if last is None:
        return 0.0
    tear = 0.0
    for k, hp in cur.items():
        d = last.get(k, hp) - hp
        if d > 1e-6:
            tear += d / max(1.0, float(parts[k].get("max", 1.0)))
    if tear <= 0:
        return 0.0
    foe = n.combat if struck and isinstance(n.combat, str) and n.combat != n.id else None
    if foe and foe == ctx.s.player.id and player_hidden(ctx.s):
        foe = None                                  # (creative mode: a blow from nobody it can perceive)
    if foe:
        rt["hit_t"] = now
        rt["foe"] = foe
    if masked(n):
        m = AA.hv(n).setdefault("mask", {})
        m["integrity"] = round(clamp(float(m.get("integrity", 1.0)) - tear), 4)
        sm = H.s.npcs.index.get(n.id)
        if sm is not None:
            sm["mask_i"] = m["integrity"]
    return tear


def _ship_task(H, ctx, n, h, task, add, health=1.0):
    """ufo.py's tasks: "board" (to the ship before it lifts, or back to it), "fetch" (set down near a woman under a roof:
    go in, stun her, take her and carry her out to the ship, which takes her aboard; then aboard itself).  Gravely hurt,
    it lets her go and makes for the ship.  False when the ship is gone or no longer waiting (the task is dropped: the
    unit goes its own way home)."""
    u = AA.ship_of(H, task.get("ufo"))
    waiting = u is not None and (u.get("state") == "landed" or (u.get("state") == "docked" and u.get("mission")))
    if not waiting:
        h["task"] = {"k": "idle"}
        return False
    if task.get("k") == "fetch":
        nid = task.get("target")
        her = ctx.active.get(nid) if nid else None
        if her is not None and AA.holder_of(her) == n.id:
            if health >= 0.22:
                add(6.0, AA.HollowLead, "Out. The ship.", target=her.id, to="ship:" + u["id"])
                return True
            AA.untether(H, her, "holder_hurt")      # (too hurt to carry her: preserve itself)
            h.pop("lead", None)
        elif her is not None and health >= 0.35 and nid not in (u.get("cargo") or ()) and \
                takeable(her) and AA.HollowSubdue._ok(her, n.id):
            add(6.0, AA.HollowSubdue, "Under their roof. Bring her out.", target=her.id, how="stun",
                lash=AA.caste_of(n) != "keeper", known=True, to="ship:" + u["id"])   # (a Keeper stings, a Reaper lashes)
            return True
    add(6.0, AA.HollowBoard, "The ship. Aboard.", ufo=u["id"])
    return True


def _my_captive(ctx, n):
    """Whoever is on its tether, and where she is going: (NPC, to) or (None, None)."""
    h = AA.hv(n)
    lead = h.get("lead")
    if isinstance(lead, dict):
        o = ctx.active.get(lead.get("id"))
        if o is not None and o.alive and AA.holder_of(o) == n.id:
            return o, lead.get("to") or "home"
        if o is not None or lead.get("id") not in ctx.index:
            h.pop("lead", None)
    for o in ctx.active.values():
        if o.alive and AA.holder_of(o) == n.id:
            to = "maw" if AA.H_of(ctx).inside(AA.hive_of(AA.H_of(ctx), n), n.pos) else "home"
            h["lead"] = {"id": o.id, "to": to, "t": round(ctx.now(), 1)}
            return o, to
    return None, None


def _reflex(H, ctx, n, hive, see, inside):
    """The strip reflex (any captive, or a woman lying senseless, within arm's reach - felt there, whichever way it
    faces - who still carries anything: all of it, at once, unless a Mask would be seen doing it); and a haul put away
    when it passes a vault."""
    for o in ctx.active.values():
        if o is n or not o.alive or abs(o.pos[0] - n.pos[0]) > AA.REACH or abs(o.pos[2] - n.pos[2]) > AA.REACH:
            continue
        if AA.hd(o.pos, n.pos) > AA.REACH or abs(o.pos[1] - n.pos[1]) > 2.0 or is_hollow(o):
            continue
        if not (o.d.get("taken") or (o.body.unconscious and takeable(o))) or not AA.carries(o):
            continue
        if masked(n) and AA.watchers(ctx, o.pos, exclude=(n.id, o.id)):
            continue
        AA.strip(H, ctx, n, o)
    if AA.burdened(n) and inside and AA.near_vault(hive, n.pos):
        AA.deposit(H, n, hive)


# ====================================================================== the candidates
def candidates(brain, ctx, n, out, add, sch):
    H = AA.H_of(ctx)
    hive = AA.hive_of(H, n)
    if H is None or hive is None or hive.get("dead"):
        add(0.3, A.Wander, "...")
        add(0.2, A.Idle, "...")
        return out
    now = ctx.now()
    h = AA.hv(n)
    caste = h.get("caste") or "drone"
    dr = h.get("drives") or {}
    rt = AA.rt_of(n)
    v2 = AA.factory(hive)
    if v2 and now < float(rt.get("freeze_t") or 0.0):
        add(9.0, AA.HollowStill, "...", until=float(rt["freeze_t"]))     # (its heart has stopped: cantor.heart_stop)
        return out
    if not isinstance(n.body.sensations, _Numb):
        n.body.sensations = _Numb()
    _scrub(n, ctx)
    see = _look(ctx, H, hive, n)
    _wounds(H, ctx, n, rt, now, struck=getattr(brain, "interrupt", None) == "attacked")
    inside = H.inside(hive, n.pos)
    _reflex(H, ctx, n, hive, see, inside)
    AA.shut_left(H, ctx)                            # (a seal-door left open with someone in it: shut once it is clear)
    health = n.body.health()
    task = h.get("task") or {}
    k = task.get("k") or "idle"
    ag = float(dr.get("aggress", 0.5))
    pre = float(dr.get("preserve", 0.5))

    # -- a face spent: it comes away where it stands, and it makes for home
    if h.get("form") == "mask" and float((h.get("mask") or {}).get("integrity", 1.0)) <= 0.0:
        shed(H, n, "spent")
    # -- never in a town's streets in its true form by day (nor, a face gone, at any hour) - unless a ship set it down
    #    there to fetch someone: then its way out is the ship
    if h.get("form") != "mask" and AA.town_at(ctx, n.pos) is not None and (k == "lure" or AA.daylight(ctx) >= 0.35) \
            and k not in ("board", "fetch"):
        add(3.0, AA.HollowRetreat, "Seen. Home. Now.")

    # -- a harrow-ship's crew (ufo.py): aboard, back aboard, or sent in under a roof after the woman it came for
    if k in ("crew", "ufo"):
        add(6.0, AA.HollowCrew, "The ship. Hold.")
        return out
    if k in ("board", "fetch") and _ship_task(H, ctx, n, h, task, add, health):
        return out

    # -- gravely hurt: home to mend (preserve), letting go of a captive it cannot keep
    her, to = _my_captive(ctx, n)
    if health < 0.3:
        if her is not None and health < 0.22:
            AA.untether(H, her, "holder_hurt")
            AA.hv(n).pop("lead", None)
            her = None
        if inside:
            add(1.8 + pre, AA.HollowRest, "Damaged. Mend.")
        else:
            add(2.2 + pre, AA.HollowRetreat, "Damaged. The hive.")

    # -- struck: answer it (or, hurt enough, not)
    foe = rt.get("foe")
    if foe and foe == ctx.s.player.id and player_hidden(ctx.s):
        foe = None                                  # (creative mode: no grudge against someone it cannot perceive)
    fo = ctx.active.get(foe) if foe else None
    if fo is not None and is_hollow(fo) and AA.hv(fo).get("hive") == h.get("hive"):
        foe = None                                  # (one of its own, in the press: no grudge)
    elif fo is not None and AA.spared(fo):
        foe = None                                  # (a child, or a woman the hive never takes: no blow back - it shrugs it off)
    if foe and now - rt.get("hit_t", -1e9) < FOE_FRESH and ctx.entity_alive(foe) and health >= 0.35:
        fp = ctx.known_pos(n, foe, 20.0)
        if fp is not None and AA.hd(fp, n.pos) < 24.0:
            fight = 1.5 + 0.8 * ag + (0.4 if caste in ("sentinel", "reaper") else 0.0) - (0.6 if health < 0.5 else 0.0)
            add(fight, AA.HollowFight, "It strikes at the Choir.", target=foe)

    # -- a captive on its tether: on to where she goes
    if her is not None:
        o = AA.order_of(hive, her.id) if v2 and caste == "keeper" else None
        if o is not None and o.get("by") in (None, n.id):
            add(3.0, AA.HollowOrder, "The specimen. Onward.", target=her.id)      # (what the order says now)
        else:
            add(3.0, AA.HollowLead, "The specimen. Onward.", target=her.id, to=to)

    # -- the alarm
    al = rt.get("alarm")
    if al and now - float(al.get("t", -1e9)) > ALARM_FRESH:
        rt.pop("alarm", None)
        al = None

    fn = (_CASTE2.get(caste) if v2 else None) or _CASTE.get(caste)
    if fn is not None:
        try:
            fn(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task)
        except Exception:
            errors.report("the Hollow: a caste's mind (%s)" % caste, who=n.id)

    # -- what every one of them does
    if not masked(n) or inside:
        if AA.burdened(n) and inside:
            add(0.45 + min(0.5, 0.08 * _load(h)), AA.HollowDeposit, "Carry. The ossuary.")
        for pc, o in see["loose"] + see["down"]:
            if pc.get("dist", 99.0) < 7.0 and AA.carries(o) and not (masked(n) and not inside):
                add(0.6 + 0.6 * float(dr.get("strip", 0.5)), AA.HollowStrip, "It still carries things. Take them.", target=o.id)
                break
    if inside and health < 0.85:
        add(0.35 + (1.0 - health) * 1.6, AA.HollowRest, "Mend.")
    if inside:
        add(0.18, AA.HollowPost, AA.thought_text(n, ctx) or "...", spot=AA.home_cell(hive, n), post="home",
            dur=random.uniform(8.0, 20.0))
    else:
        add(0.12, A.Idle, AA.thought_text(n, ctx) or "...")
    return out


def _load(h):
    """How many things it carries for the stores."""
    return len(h.get("haul") or ()) + sum(int(v) for v in (h.get("goods") or {}).values())


# ---------------------------------------------------------------------- the castes
def _intruder(H, ctx, n, hive, see):
    """The nearest intruder in the walls it can see: (pc, o-or-None)."""
    best = None
    for pc, o in see["intr"]:
        d = pc.get("dist", 99.0)
        if best is None or d < best[0]:
            best = (d, pc, o)
    return (best[1], best[2]) if best else (None, None)


def _screech_ok(rt, now, hive=None):
    """Its own screech not too soon after its last - nor right after another of the hive's (one alarm is heard)."""
    if hive is not None and now - float(hive.get("screech_t", -1e9)) < 10.0:
        return False
    return now - float(rt.get("screech_t", -1e9)) > SCREECH_EVERY


def _sentinel(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    ag = float(dr.get("aggress", 0.5))
    pc, o = _intruder(H, ctx, n, hive, see)
    if pc is not None:
        if _screech_ok(rt, now, hive) and float(hive.get("alarm", 0.0)) < 0.95:
            add(3.2, AA.HollowScreech, "Intruder. The Choir must hear.", by=pc["id"], at=list(pc["pos"]))   # (first the alarm)
        if o is not None and takeable(o):
            add(1.8 + 0.6 * float(dr.get("acquire", 0.5)), AA.HollowSubdue, "It walked in. Stock.", target=o.id,
                how="intruder", lash=True, to="maw")
        elif o is None or not AA.spared(o):
            add(1.7 + 0.8 * ag, AA.HollowFight, "Intruder. Remove it.", target=pc["id"])     # (whom it spares: the alarm only)
    if al is not None and al.get("pos"):
        add(1.55 + 0.2 * float(dr.get("obey", 0.5)), AA.HollowConverge, "The alarm. There.", pos=al["pos"], by=al.get("by"))
    # heard inside the walls: someone who is not of the hive (nor its stock) making a noise
    for hp in getattr(n, "heard", None) or ():
        try:
            pos, lvl, kind, src = hp[0], hp[1], hp[2], hp[3]
        except (TypeError, IndexError):
            continue
        if lvl < 0.15 or not src or kind in ("screech", "voice"):
            continue
        if src == ctx.s.player.id and player_hidden(ctx.s):
            continue                                # (creative mode: no noise of the player's reaches it)
        o = ctx.active.get(src)
        if src != ctx.s.player.id and (o is None or is_hollow(o) or o.d.get("taken")):
            continue
        if H.inside(hive, pos) and AA.hd(pos, n.pos) > 3.0:
            add(1.35, AA.HollowConverge, "Footsteps. Heavy. Watch.", pos=list(pos), by=src)
            break
    for pc2, o2 in see["loose"]:
        if inside and pc2.get("dist", 99.0) < 18.0:
            add(1.1, AA.HollowSubdue, "Loose. Back to the pens.", target=o2.id, how="recapture", lash=False, to=_dest_for(H, hive, o2))
            break
    add(0.75 + 0.2 * float(dr.get("obey", 0.5)), AA.HollowPatrol, AA.thought_text(n, ctx) or "Perimeter. Walk it.")
    post = _guard_spot(hive, n)
    if post:
        add(0.5, AA.HollowPost, "The pens are quiet. Quiet is correct.", spot=post, post="guard", dur=random.uniform(15.0, 40.0))


def _guard_spot(hive, n):
    a = hive.get("a") or {}
    spots = [p.get("outside") for p in hive.get("pens") or () if p.get("outside")]
    if a.get("gate_in"):
        spots.append(a["gate_in"])
    if a.get("posts") and int(hive.get("gen", 1) or 1) >= 2:
        # (v2) the Sentinels' posts and the pens of its own deck - where its home is (the gate's inside is the surface's
        # first post): one that went down to an alarm goes back up to its own
        from . import route as ROUTE
        dk = ROUTE.deck_of(hive, AA.home_cell(hive, n))
        here = [p.get("outside") for p in hive.get("pens") or () if p.get("outside") and ROUTE.deck_of(hive, p["outside"]) == dk]
        here += [q["p"] for q in a["posts"] if q.get("k") == "sentinel" and q.get("deck") == dk and q.get("p")]
        if here:
            spots = here
    if not spots:
        return None
    rnd = random.Random(hash(n.id) & 0xffff)
    return list(spots[rnd.randrange(len(spots))])


def _of_kind(H, hive, kind):
    """The hive's devices of a kind: a factory's from its table, never by a look through them all."""
    return AA.CH().of_kind(H, hive, kind) if AA.factory(hive) else H.devices.devices_of(hive, kind)


def _dest2(H, hive, o):
    """Where a captive taken back goes in a factory hive: one who got away before - its notes say so - to a berth, if one
    is free (6.5); a failing body to the healing halls; else a lit pen with room, else the place her body asks for."""
    C = AA.CH()
    failing = False
    try:
        from .devices import failing as _failing
        failing = bool(_failing(H, o))
    except Exception:
        errors.report("the Hollow: is a captive failing", who=o.id)
    if not failing:
        note = (hive.get("notes") or {}).get(o.id)
        if isinstance(note, dict) and note.get("escape"):
            from . import kindspec as KS
            free = [d for k in KS.store_kinds(2) for d in C.of_kind(H, hive, k)
                    if C.usable(d) and d.get("stand") and AA.lit(hive, d) and H.devices.free_slot(d, o.id) is not None]
            if free:
                return min(free, key=lambda d: (AA.way(hive, o.pos, AA.centre(d["stand"])), d["id"]))["id"]
        for p in hive.get("pens") or ():
            if len(p.get("occ") or ()) < pen_room(p) and p.get("inside") and AA.lit(hive, p):
                return "pen"
    dev = AA.station_for(H, hive, o)
    return dev["id"] if dev is not None else "maw"


def _dest_for(H, hive, o):
    """Where a captive taken back goes: a pen with room, else a free station."""
    if AA.factory(hive):
        return _dest2(H, hive, o)
    for p in hive.get("pens") or ():
        if len(p.get("occ") or ()) < pen_room(p) and p.get("inside"):
            return "pen"
    dev = H.first_station(hive, o)
    return dev["id"] if dev is not None else "maw"


def _keeper(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    obey = float(dr.get("obey", 0.5))
    tend = float(dr.get("tend", 0.5))
    # an alarm for a captive freed: after her
    if al is not None and al.get("nid"):
        o = ctx.active.get(al["nid"])
        if o is not None and o.alive and AA.stage_of(H, o) == "loose":
            add(2.0, AA.HollowSubdue, "Freed. Take her back.", target=o.id, how="recapture", lash=False, to=_dest_for(H, hive, o))
        elif al.get("pos"):
            add(1.4, AA.HollowConverge, "Something is wrong with the stock.", pos=al["pos"], by=al.get("by"))
    elif al is not None and al.get("pos") and AA.hd(al["pos"], n.pos) < 40.0:
        add(1.2, AA.HollowConverge, "The alarm.", pos=al["pos"], by=al.get("by"))
    # loose stock in sight
    for pc, o in see["loose"]:
        if (inside or H.inside(hive, o.pos, pad=20.0)) and not AA.claimed(H, o.id, n.id, now):
            add(1.4 + 0.4 * tend, AA.HollowSubdue, "Loose stock. Back.", target=o.id, how="recapture", lash=False,
                to=_dest_for(H, hive, o))
            break
    # the Cantor's orders
    best = None
    orders = hive.get("orders") or ()
    if AA.factory(hive):
        best = _best_order(H, ctx, n, hive, now)
        orders = ()
    # (one Keeper to a captive: an order for her taken by another of them keeps every other order for her for it, never two
    # Keepers pulling her two ways)
    theirs = {o.get("id") for o in orders if o.get("by") and o.get("by") != n.id and o.get("by") in ctx.active
              and now - float(o.get("bt", 0.0)) < 90.0}
    for o in orders:
        nid = o.get("id")
        her = ctx.active.get(nid)
        if her is None or not her.alive:
            continue
        if nid in theirs:
            continue
        holder = AA.holder_of(her)
        if holder and holder != o.get("holder") and holder != n.id and holder in ctx.active:
            continue                                # (someone else has her on a tether already)
        d = AA.hd(her.pos, n.pos)
        if best is None or d < best[0]:             # (the nearest captive first)
            best = (d, o)
    if best is not None:
        _add_order(add, best, obey, weigh=AA.factory(hive))
    # the caged fed (the hungrier, the sooner: before the Cantor's routine moves)
    pen, hunger = _hungry_pen(H, ctx, hive)
    if pen is not None and not AA.claimed(H, "feed:" + pen["id"], n.id, now, ttl=120.0):
        add(0.55 + 0.5 * tend + 2.0 * max(0.0, hunger - 0.45), AA.HollowFeed, "Gel. Hunger thins the yield.", pen=pen["id"])
    # a round among the stock
    stand = _stock_spot(ctx, hive)
    if stand:
        add(0.35, AA.HollowPost, AA.thought_text(n, ctx) or "Count the stock.", spot=stand, post="stock",
            dur=random.uniform(6.0, 14.0))


def _add_order(add, best, obey, weigh=True):
    """The order he would take, by his obedience and the way there (weigh: and by what it weighs)."""
    d, o = best
    heavy = 0.2 * max(0.0, min(3.0, _order_prio(o)) - 1.0) if weigh else 0.0
    add(0.9 + 0.8 * obey - min(0.4, d / 150.0) + (0.4 if o.get("to") == "maw" else 0.0) + heavy,
        AA.HollowOrder, "%s. The Cantor wills it." % ("To the Maw" if o.get("to") == "maw" else "Move her"), target=o["id"])


def _order_prio(o):
    """What an order weighs (economy_minds.md 5.8): 3 the vital floor's, 2 a shift's or a seat's, 1 a need, 0 routine; an
    older order, which says nothing of it, by what it is for."""
    p = o.get("prio")
    if isinstance(p, (int, float)) and not isinstance(p, bool):
        return float(p)
    return 3.0 if str(o.get("why") or "").startswith("failing") else 1.0


def _best_order(H, ctx, n, hive, now, mine=None, bells=False):
    """The order a free Keeper of a factory hive takes next: (the way to her, the order), or None.  By what it weighs,
    then by the way to her - his own decks' first (mine: all of them when it is None), others' only for prio 2 and up -,
    a metre nearer for every second it has waited: none waits for good.  Never one another of them is on, a captive on
    another's cord, one who walks a call or rides the tube, or - while the bells can sound (bells) - one they may bring by
    herself, unless it has waited too long for them."""
    C = AA.CH()
    best = None
    orders = [o for o in hive.get("orders") or () if isinstance(o, dict)]
    theirs = {o.get("id") for o in orders if o.get("by") and o.get("by") != n.id and o.get("by") in ctx.active
              and now - float(o.get("bt", 0.0) or 0.0) < 90.0}      # (one Keeper to a captive, whatever else is asked for her)
    for o in orders:
        nid = o.get("id")
        her = ctx.active.get(nid)
        if her is None or not her.alive or nid in theirs or C.called_of(her):
            continue
        if o.get("via"):
            if now - float(o.get("ride") or 0.0) < AA.RIDE_S:
                continue                            # (in the tube: whoever was promised for her opens it)
            for k in ("via", "ride", "legs", "far"):
                o.pop(k, None)                      # (that ride went wrong: an order like any other)
        holder = AA.holder_of(her)
        if holder and holder != o.get("holder") and holder != n.id and holder in ctx.active:
            continue
        prio = _order_prio(o)
        t0 = o.get("t0")
        if t0 is None:
            t0 = o["t0"] = float(o.get("t", now) or now)       # (first posted: ask() renews "t", never "t0")
        waited = max(0.0, now - float(t0))
        if bells and o.get("call") and her.d.get("ahold") and prio < 3 and waited < CALL_WAIT:
            continue
        away = mine is not None and C.deck_at(hive, her.pos) not in mine
        if away and prio < 2:
            continue
        d = AA.way(hive, her.pos, n.pos)
        key = (-prio, d * (ORDER_AWAY if away else 1.0) - ORDER_AGE * min(ORDER_AGE_MAX, waited)
               + ORDER_CLASS.get(o.get("why"), 0.0))
        if best is None or key < best[0]:
            best = (key, d, o)
    return best[1:] if best is not None else None


def _hungry_pen(H, ctx, hive, decks=None):
    """A pen (of these decks) whose people (in the world) are hungry and have no bowl lying by them, and how hungry: (pen,
    hunger) or (None, 0)."""
    for p in hive.get("pens") or ():
        if decks is not None and p.get("inside") and AA.CH().deck_at(hive, p["inside"]) not in decks:
            continue
        occ = [ctx.active.get(nid) for nid in p.get("occ") or ()]
        occ = [o for o in occ if o is not None and o.alive and not o.body.unconscious]
        hunger = max((o.body.hunger for o in occ), default=0.0)
        if hunger < 0.45:
            continue
        cells = p.get("cells") or []
        if not cells or not p.get("inside"):
            continue
        mid = cells[len(cells) // 2]
        if any(e.item.get("k") == "hollow_gel" for e in ctx.s.entities.near((mid[0] + 0.5, mid[1] + 0.5, mid[2] + 0.5), 3.0)):
            continue
        return p, hunger
    return None, 0.0


def _stock_spot(ctx, hive):
    devs = [d for d in (hive.get("devices") or {}).values() if any(d.get("occ") or ()) and d.get("stand")]
    if not devs:
        return None
    return list(random.choice(devs)["stand"])


def _wright(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    tend = float(dr.get("tend", 0.5))
    jobs = []
    power = float(hive.get("power", 1.0))
    can_crack = AA.ext("dev_cocoon", "crack") or AA.kind_ext("cocoon", "crack")
    can_collect = AA.ext("dev_loom", "collect") or AA.kind_ext("loom", "collect")
    ripe_fn = AA.ext("dev_cocoon", "ripe") or AA.kind_ext("cocoon", "ripe")
    for dev in (hive.get("devices") or {}).values():
        kind = dev["kind"]
        st = dev.get("st") or {}
        if dev.get("broken") or not dev.get("stand"):
            continue
        if AA.claimed(H, "dev:" + dev["id"], n.id, now, ttl=60.0):
            continue
        occupied = any(dev.get("occ") or ())
        if kind == "frame" and st.get("on") is False and occupied and power > 0.15:
            nid = next((x for x in dev.get("occ") or () if x), None)
            o = ctx.active.get(nid) if nid else None
            med = (o.d.get("med") if o is not None else (ctx.index.get(nid) or {}).get("med")) or {}
            if float(med.get("plasma", 0.0)) < 0.5:
                jobs.append((1.25 * (0.6 + tend * 0.6), dev, "restart"))
        elif kind == "cocoon" and can_crack:
            ripe = False
            if ripe_fn is not None:
                ok, r = AA.call(ripe_fn, dev, what="the Hollow: a cocoon's ripeness")
                ripe = bool(ok and r)
            else:
                ripe = float(st.get("grow", 0.0)) >= 0.95       # (fully grown, as dev_cocoon.ripe has it)
            if ripe:
                jobs.append((1.0 * (0.6 + tend * 0.6), dev, "crack"))
        elif kind == "loom" and can_collect and float(st.get("tray", 0) or 0) > 0:
            jobs.append((0.9 * (0.6 + tend * 0.6), dev, "collect"))
        elif kind == "dynamo" and st.get("jam"):
            jobs.append((1.6 * (0.6 + tend * 0.6), dev, "unjam"))      # (the hive's power stands still with the wheel)
    # a worn Mask at home: its new face from the vat
    jobs += _skin_jobs(H, ctx, hive, tend)
    jobs.sort(key=lambda j: -j[0])
    for sc, dev, job in jobs[:2]:
        if job.startswith("skin:"):
            add(sc, AA.HollowTend, "A face for the Mask.", dev=dev["id"], job="skin", mask=job[5:])
        else:
            occ = next((x for x in dev.get("occ") or () if x), None)     # (whom it works over: captive_mind._for_me)
            add(sc - min(0.3, AA.hd(AA.centre(dev["stand"]), n.pos) / 200.0), AA.HollowTend,
                {"restart": "The frame is still. The hive wants it drawing.", "crack": "Geodes. Ripe. Crack them.",
                 "collect": "Parts in the tray. Carry them.", "unjam": "The wheel is still. Free it."}[job],
                dev=dev["id"], job=job, occ=occ)
    # the gallery's specimens studied
    shown = _stands_held(ctx, hive)
    if shown:
        add(0.4, AA.HollowTend, "Pulse quick. Eyes wide. Note it.", job="study", cell=random.choice(shown))
    # a machine looked over
    devs = [d for d in (hive.get("devices") or {}).values() if d.get("stand") and d["kind"] not in ("rest", "nexus")]
    if devs:
        dev = random.choice(devs)
        add(0.38, AA.HollowTend, AA.thought_text(n, ctx) or "Look it over.", dev=dev["id"], job="inspect")


def _worn(h):
    return h.get("form") != "mask" or float((h.get("mask") or {}).get("integrity", 1.0)) < 0.5


def _skin_jobs(H, ctx, hive, tend):
    """A face to start for a worn Mask at home.  Where the vat grows faces itself (alien_actions.skin_start) it needs a
    face the Memory Loom read out (hive["faces"]) and an idle vat, and the Mask need not be by it; where it is only a
    fixture, the Mask waits at it and the face is grown there and then."""
    vats = H.devices.devices_of(hive, "skinvat")
    if not vats:
        return []
    real = AA.skin_start() is not None
    if real:
        vat = AA.vat_for(H, hive)
        if vat is None or int(hive.get("faces", 0) or 0) <= 0 or not vat.get("stand"):
            return []
    else:
        vat = vats[0]
    for mid in H.units_of(hive, "mask"):
        m = ctx.active.get(mid)
        if m is None or (AA.hv(m).get("task") or {}).get("k") not in (None, "idle") or not _worn(AA.hv(m)):
            continue
        if real and AA.vat_for(H, hive, mid) is not None:
            continue                                # (its face is growing already)
        if real or (H.inside(hive, m.pos) and AA.hd(m.pos, AA.centre(vat.get("stand") or vat["a"])) < 6.0):
            return [(1.1 * (0.6 + tend * 0.6), vat, "skin:" + mid)]
    return []


def _stands_held(ctx, hive):
    cells = [tuple(c) for c in hive.get("stands") or () if c]
    if not cells:
        return []
    held = []
    for o in ctx.active.values():
        dsp = o.d.get("display")
        if dsp and o.alive:
            at = dsp.get("at") if isinstance(dsp, dict) else None
            if at and tuple(int(v) for v in at[:3]) in cells:
                held.append(list(at[:3]))
    return held


def _drone(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    tend = float(dr.get("tend", 0.5))
    if inside or H.inside(hive, n.pos, pad=6.0):
        items = AA.loose_items(H, ctx, hive, n.pos)
        for e in items:
            if not AA.claimed(H, "item:" + e.id, n.id, now, ttl=30.0):
                add(0.95 + 0.3 * tend - min(0.3, AA.hd(e.pos, n.pos) / 200.0), AA.HollowHaul, "Carry. Carry. Carry.", item=e.id)
                break
        haul = h.get("haul") or []
        if haul:
            add(0.85 + min(0.6, 0.1 * len(haul)), AA.HollowDeposit, "Gems to the ossuary. Trinkets to the ossuary.")
        if AA.ext("dev_loom", "collect") or AA.kind_ext("loom", "collect"):
            for dev in H.devices.devices_of(hive, "loom"):     # (a full tray: carried to the vaults, dev_loom.collect)
                if dev.get("stand") and not dev.get("broken") and float((dev.get("st") or {}).get("tray", 0) or 0) > 0 \
                        and not AA.claimed(H, "dev:" + dev["id"], n.id, now, ttl=60.0):
                    add(0.8 + 0.3 * tend, AA.HollowTend, "Parts in the tray. Carry them.", dev=dev["id"], job="collect")
                    break
        for uid in H.units_of(hive):
            if uid == n.id or uid not in ctx.active:
                continue
            u = ctx.active[uid]
            uh = AA.hv(u)
            # (goods to carry off its hands - money alone it puts away itself: HollowDeposit, or passing a vault)
            if uh.get("haul") and H.inside(hive, u.pos) and (uh.get("task") or {}).get("k") in (None, "idle") \
                    and not uh.get("lead"):
                add(0.6, AA.HollowHaul, "It carries for the stores. Take it.", frm=uid)
                break
    a = hive.get("a") or {}
    spot = a.get("gullet") or (random.choice(a["vaults"]) if a.get("vaults") else None)
    if spot:
        c = AA.nav.nearest_standable(ctx.world, int(spot[0]), int(spot[1]), int(spot[2]), 3)
        if c:
            add(0.3, AA.HollowPost, AA.thought_text(n, ctx) or "Heavy. Good.", spot=list(c), post="belts", dur=random.uniform(8.0, 18.0))


def _cantor(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    if al is not None and _screech_ok(rt, now, hive) and al.get("why") != "screech":
        add(2.2, AA.HollowScreech, "The chord breaks. All of you - there.", by=al.get("by"), at=al.get("pos"))
    pc, o = _intruder(H, ctx, n, hive, see)
    if pc is not None and _screech_ok(rt, now, hive) and float(hive.get("alarm", 0.0)) < 0.6 and pc.get("dist", 99.0) < 20.0:
        add(1.9, AA.HollowScreech, "An intruder before the Choir.", by=pc["id"], at=list(pc["pos"]))
    a = hive.get("a") or {}
    devs = H.devices.devices_of(hive, "nexus")
    spot = (devs[0].get("stand") if devs else None) or a.get("nexus")
    if spot:
        add(0.8, AA.HollowPost, AA.thought_text(n, ctx) or "The chord.", spot=list(spot), post="dais", dur=random.uniform(30.0, 70.0))
    pts = [p for p in a.get("patrol") or () if p]
    if pts:
        add(0.25, AA.HollowPost, "Walk the halls. Hear them.", spot=list(random.choice(pts)), post="walk", dur=random.uniform(4.0, 10.0))


def _pilot(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    pad = (hive.get("a") or {}).get("pad")
    if pad:
        c = AA.nav.nearest_standable(ctx.world, int(pad[0]) + random.randint(-3, 3), int(pad[1]), int(pad[2]) + random.randint(-3, 3), 2)
        add(0.7, AA.HollowPost, AA.thought_text(n, ctx) or "The pad. Wait.", spot=list(c or pad), post="pad",
            dur=random.uniform(20.0, 45.0))


def _seeker(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    if task.get("k") == "seek":
        m = AA.mission_of(hive, n)
        if m is not None:
            add(1.5 + 0.3 * float(dr.get("explore", 0.5)), AA.HollowSeek, AA.thought_text(n, ctx) or "Out. Look.")
            return
        AA.hv(n)["task"] = {"k": "idle"}
    g = (hive.get("a") or {}).get("gate_in")
    if g and inside:
        add(0.25, AA.HollowPost, "The gate. The land beyond it.", spot=list(g), post="gate", dur=random.uniform(10.0, 25.0))


def _reaper(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    acq = float(dr.get("acquire", 0.5))
    if task.get("k") == "raid":
        m = AA.mission_of(hive, n)
        t = H.town(task.get("tid"))
        if m is None or t is None:
            AA.hv(n)["task"] = {"k": "idle"}
        else:
            _raid(H, ctx, n, hive, m, t, acq, now, add)
            return
    pc, o = _intruder(H, ctx, n, hive, see)
    if pc is not None and inside:
        if o is not None and takeable(o):
            add(1.5 + 0.5 * acq, AA.HollowSubdue, "It walked in. Stock.", target=o.id, how="intruder", lash=True, to="maw")
        elif pc.get("dist", 99.0) < 10.0 and (o is None or not AA.spared(o)):
            add(1.3 + 0.6 * float(dr.get("aggress", 0.5)), AA.HollowFight, "Intruder.", target=pc["id"])
    if al is not None and al.get("pos") and AA.hd(al["pos"], n.pos) < 30.0:
        add(1.2, AA.HollowConverge, "The alarm.", pos=al["pos"], by=al.get("by"))
    if inside:
        add(0.3, AA.HollowPatrol, AA.thought_text(n, ctx) or "Walk. Wait for dark.")


def _raid(H, ctx, n, hive, m, t, acq, now, add):
    """A Reaper's raid, live: to the town's edge by night (by day it waits out of sight beyond it), then the hunt; home
    with her - or home when a night passes empty."""
    st = m.get("state")
    dark = AA.night(ctx)
    if st == "back":
        add(1.5, AA.HollowTravel, "Home before the light.", to=AA.home_cell(hive, n), arrive="home", run=True)
        return
    hide = _hide_spot(ctx, hive, t, n)
    if st == "out":
        if dark:
            add(1.5, AA.HollowTravel, "To the edge of their lights.", to=AA.town_edge(ctx, hive, t, k=1.05), arrive="work", run=True)
        else:
            add(1.4, AA.HollowTravel, "Not by day. Wait beyond their sight.", to=hide, near=3.0)
            add(0.8, AA.HollowPost, "Wait for dark.", spot=hide, post="lurk", dur=40.0)
        return
    # work: at the town
    if m.get("false"):
        # (the women at the reckoning ring said a false sum - cantor.collude: it waits where the number sent it, and nobody
        #  comes; it goes home with nothing, and the town never knows)
        if hide is None or now - float(m.get("work_t", now)) > FALSE_WAIT:
            m["state"] = "back"
            add(1.5, AA.HollowTravel, "The sum was false. Home.", to=AA.home_cell(hive, n), arrive="home", run=True)
        elif AA.hd(AA.centre(hide), n.pos) > 6.0:
            add(1.6, AA.HollowTravel, "Here. The number says here.", to=hide, near=3.0, run=dark)
        else:
            add(1.5, AA.HollowPost, "She should be here. The sum says she is here.", spot=hide, post="lurk", dur=40.0)
        return
    if dark:
        add(1.6 + 0.4 * acq, AA.HollowStalk, AA.thought_text(n, ctx) or "Alone. Unlit. Good.", tid=t["id"])
        return
    if now - float(m.get("work_t", now)) > GAME_DAY * 0.6:
        m["state"] = "back"
        add(1.5, AA.HollowTravel, "Empty. Home.", to=AA.home_cell(hive, n), arrive="home", run=True)
        return
    if AA.town_at(ctx, n.pos) is not None:
        add(2.2, AA.HollowTravel, "Daylight. Out of their streets.", to=hide, near=3.0, run=True)
    add(1.0, AA.HollowPost, "Wait for dark.", spot=hide, post="lurk", dur=40.0)


def _hide_spot(ctx, hive, t, n):
    rt = AA.rt_of(n)
    c = rt.get("hide")
    if c and rt.get("hide_t") == t["id"]:
        return c
    c = AA.town_edge(ctx, hive, t, k=1.45)
    rt["hide"] = c
    rt["hide_t"] = t["id"]
    return c


def _mask(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    acq = float(dr.get("acquire", 0.5))
    integ = float((h.get("mask") or {}).get("integrity", 1.0))
    if task.get("k") == "lure":
        m = AA.mission_of(hive, n)
        t = H.town(task.get("tid"))
        if m is None or t is None:
            AA.hv(n)["task"] = {"k": "idle"}
        else:
            _lure_mission(H, ctx, n, hive, h, m, t, acq, integ, now, add)
            return
    sm = ctx.index.get(n.id)
    mi = integ if h.get("form") == "mask" else 0.0
    if sm is not None and sm.get("mask_i") != mi:
        sm["mask_i"] = mi                           # (the face as bg_hive will find it: worn, torn, or new from the vat)
    if _worn(h) and inside:
        vats = _of_kind(H, hive, "skinvat")
        if AA.skin_start() is not None:
            # the vat grows the face itself: wait by it only to start it where no Wright of the hive is about to
            vat = AA.vat_for(H, hive)
            if AA.vat_for(H, hive, n.id) is not None or vat is None or int(hive.get("faces", 0) or 0) <= 0 or \
                    any(u in ctx.active for u in H.units_of(hive, "wright")):
                vats = []
            else:
                vats = [vat]
        if vats:
            add(0.9, AA.HollowPost, "The skin itches. A new one.", spot=list(vats[0].get("stand") or vats[0]["a"]), post="vat",
                dur=random.uniform(60.0, 120.0))


def _lure_mission(H, ctx, n, hive, h, m, t, acq, integ, now, add):
    st = m.get("state")
    if h.get("form") != "mask" and st in ("out", "work"):
        m["state"] = st = "back"                    # (no face to wear: no lure - home, to the vat)
    in_town = AA.hd(n.pos, (t["x"], 0.0, t["z"])) < float(t.get("r", 40)) * 1.05   # (its own town's streets, whichever is nearer)
    if st == "work" and h.get("form") == "mask":
        # she is walking after it already (it was called away a moment - a blow, a word): on out of the town with her, never
        # back into the streets with her behind it
        with_it = next((o for o in ctx.active.values() if AA.hd(o.pos, n.pos) < 12.0 and AA.following(ctx, o, n)
                        and not is_hollow(o) and takeable(o)), None)
        if with_it is not None:
            add(1.9, AA.HollowLure, AA.thought_text(n, ctx, "mask") or "She comes. A little further.", target=with_it.id, tid=t["id"])
    if st == "out":
        if in_town:
            AA.mission_state(ctx, hive, n, "work")
            st = "work"
        else:
            add(1.5, AA.HollowTravel, AA.thought_text(n, ctx, "mask_cover") or "On to the town.", to=_town_spot(ctx, hive, t),
                arrive="work")
            return
    if st == "work":
        # the face wears in town; when it runs thin, or the days are up, home
        last = float(AA.rt_of(n).get("mask_t", now))
        AA.rt_of(n)["mask_t"] = now
        mk = h.setdefault("mask", {})
        if in_town and now > last:
            mk["integrity"] = round(clamp(float(mk.get("integrity", 1.0)) - AA.MASK_DAY * (now - last) / GAME_DAY), 4)
            sm = H.s.npcs.index.get(n.id)
            if sm is not None:
                sm["mask_i"] = mk["integrity"]
        if float(mk.get("integrity", 1.0)) < 0.15 or now - float(m.get("work_t", now)) > GAME_DAY * 3.0:
            m["state"] = "back"
            st = "back"
        else:
            if not in_town:
                add(1.3, AA.HollowTravel, AA.thought_text(n, ctx, "mask_cover") or "Back into the streets.",
                    to=_town_spot(ctx, hive, t))
                return
            add(0.7, AA.HollowMingle, AA.thought_text(n, ctx) or "Walk among them.", tid=t["id"])
            if m.get("false"):
                # (the name it was given is nobody's here: it asks no one, and goes home when the evening is over)
                if now - float(m.get("work_t", now)) > GAME_DAY * 0.5:
                    m["state"] = "back"
                return
            her, v = _lure_target(H, ctx, n, hive, t, now)
            if her is not None:
                add(1.1 + 0.6 * acq * v, AA.HollowLure, AA.thought_text(n, ctx, "mask") or "This one. Alone. Kind.",
                    target=her.id, tid=t["id"])
            return
    if st == "back":
        add(1.5, AA.HollowTravel, AA.thought_text(n, ctx, "mask_cover") or "Home, now.", to=AA.home_cell(hive, n), arrive="home")


def _town_spot(ctx, hive, t):
    ang = math.atan2(hive["z"] - t["z"], hive["x"] - t["x"]) + random.uniform(-0.6, 0.6)
    r = float(t.get("r", 40)) * random.uniform(0.2, 0.5)
    return AA.ground_cell(ctx, t["x"] + math.cos(ang) * r, t["z"] + math.sin(ang) * r, y_ref=t.get("h"))


def _lure_target(H, ctx, n, hive, t, now):
    """Whom to try: by vulnerability - an evening, a quiet town, a woman alone out of doors, kind or curious, not one
    who said no lately nor one who already distrusts it.  (her, 0..1) or (None, 0)."""
    h = AA.hv(n)
    hr = ctx.s.clock.hour
    if not (LURE_EVENING[0] <= hr < LURE_EVENING[1]) or now < float(h.get("lure_next", 0.0) or 0.0):
        return None, 0.0
    alert = 0.0
    try:
        if H.watch is not None:
            alert = float(H.watch.alert(t["id"]))
    except Exception:
        alert = 0.0
    if alert > 0.75:
        return None, 0.0
    ref = h.get("refused") or {}
    best = None
    # whom it has an eye on: in view now, or seen a moment ago (it keeps track of the people about it)
    ids = [pc.get("id") for pc in getattr(n, "percepts", None) or ()
           if pc.get("kind") == "person" and not pc.get("player") and not pc.get("hollow") and pc.get("mask") is None]
    for oid, e in (n.d.get("lkp") or {}).items():
        if e and e[2] and now - float(e[1]) < 15.0 and oid not in ids:
            ids.append(oid)
    for oid in ids:
        o = ctx.active.get(oid)
        if o is None or o is n or not o.alive or o.sleeping or o.body.unconscious or is_hollow(o):
            continue
        if not takeable(o) or o.d.get("taken") or o.d.get("ahold") or o.d.get("tether") or o.d.get("display"):
            continue
        if now - float(ref.get(o.id, -1e9)) < GAME_DAY * 2.0 or AA.claimed(H, o.id, n.id, now):
            continue
        if AA.hd(o.pos, n.pos) > 30.0:
            continue
        try:
            if ctx.privacy_of(o) not in ("outdoors", "public"):
                continue
        except Exception:
            pass
        if AA.watchers(ctx, o.pos, exclude=(o.id, n.id), r=12.0):
            continue                                # not alone
        tags = o.tags
        s_ = AA.suspicion(o, n.id)                  # (what she already makes of it: the town watch's look by look)
        v = clamp(0.35 + tags.get("kind", 0.0) * 0.3 + tags.get("curious", 0.0) * 0.2 + tags.get("adventurous", 0.0) * 0.1
                  - o.mind.emotions.get("fear", 0.0) * 0.3 - s_ * 0.6 - alert * 0.4)
        if best is None or v > best[0]:
            best = (v, o)
    if best is None or best[0] < 0.15:
        return None, 0.0
    return best[1], best[0]


# ---------------------------------------------------------------------- the castes of a factory hive (economy_minds.md 6.2)
def _chores(H, ctx, n, caste, now, add, top=2):
    """The best open chores of its deck for this unit (chores.offer), as candidates."""
    for o in AA.CH().offer(H, ctx, n, caste, now, top=top):
        if o["job"] == "goods":
            if not AA.burdened(n):
                add(o["score"], AA.HollowGoods, o["why"], deck=o["kw"].get("deck"), key=o["key"])
        else:
            add(o["score"], AA.HollowTend, o["why"], chore=o, occ=o["occ"])


def _keeper2(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    """A Keeper of a factory hive.  Before anything else a body that is failing, whatever deck it is on (audit D1(b)); then
    a captive freed or loose; a capsule he is promised to; the Cantor's orders; the bells, for those they may bring; the
    hungry; the chores of a Keeper's hand; and what he sees in the women the hive holds (6.5)."""
    C = AA.CH()
    obey = float(dr.get("obey", 0.5))
    tend = float(dr.get("tend", 0.5))
    mine = C.decks_of(H, hive, n, "keeper") | {C.deck_at(hive, n.pos)}
    who = C.floor_of(H, hive, n.id)
    if who is not None:
        add(3.4, AA.HollowOrder, "Her body is failing. To the healing halls. Now.", target=who)
    # an alarm for a captive freed: after her - the nearer the sooner (a hive of four decks does not empty for one)
    if al is not None and al.get("pos"):
        d = AA.way(hive, al["pos"], n.pos)
        o = ctx.active.get(al.get("nid")) if al.get("nid") else None
        if o is not None and o.alive and AA.stage_of(H, o) == "loose":
            if _hunted(o):
                add(2.0 - min(0.9, d / 120.0), AA.HollowSubdue, "Freed. Take her back.", target=o.id, how="recapture",
                    lash=False, to=_dest_for(H, hive, o))
        elif al.get("why") == "seen":
            pass                                    # (a Vigil's sighting is the Sentinels' to answer)
        elif d < 40.0:
            add(1.4 if al.get("nid") else 1.2, AA.HollowConverge,
                "Something is wrong with the stock." if al.get("nid") else "The alarm.", pos=al["pos"], by=al.get("by"))
    # loose stock in sight
    for pc, o in see["loose"]:
        if (inside or H.inside(hive, o.pos, pad=20.0)) and not AA.claimed(H, o.id, n.id, now):
            add(1.4 + 0.4 * tend, AA.HollowSubdue, "Loose stock. Back.", target=o.id, how="recapture", lash=False,
                to=_dest_for(H, hive, o))
            break
    _distress(H, ctx, n, hive, see, now, add)
    # a capsule on its way with somebody in it: he who is promised for it - or, nobody left to keep that promise, any of the deck
    for o in hive.get("orders") or ():
        if not isinstance(o, dict) or not o.get("via") or now - float(o.get("ride") or 0.0) >= AA.RIDE_S:
            continue
        by = C.reserved_keeper(H, hive, o.get("id"), now)
        st = (hive.get("devices") or {}).get(o["via"])
        if by == n.id or (by is None and st is not None and C.deck_of(hive, st) in mine):
            add(3.4 if AA.urgent(o) else 1.2 + 0.4 * obey, AA.HollowHandoff, "A capsule is coming down. Meet it.", target=o["id"])
            break
    # the Cantor's orders, and the bells for those who may come by themselves
    bells = AA.callers(H, hive)
    best = _best_order(H, ctx, n, hive, now, mine=mine, bells=bool(bells))
    if best is not None:
        _add_order(add, best, obey)
    for dev in bells:
        if C.deck_of(hive, dev) in mine and not AA.claimed(H, "dev:" + dev["id"], n.id, now, ttl=60.0):
            k = len(AA.may_call(H, ctx, hive, dev))
            if k:
                add(1.1 + 0.4 * obey + 0.05 * min(6, k), AA.HollowCall, "The bells. Let them come by themselves.", dev=dev["id"])
    # the caged fed (the hungrier, the sooner: before the Cantor's routine moves), and the chores of his hand
    pen, hunger = _hungry_pen(H, ctx, hive, mine)
    if pen is not None and not AA.claimed(H, "feed:" + pen["id"], n.id, now, ttl=120.0):
        add(0.55 + 0.5 * tend + 2.0 * max(0.0, hunger - 0.45), AA.HollowFeed, "Gel. Hunger thins the yield.", pen=pen["id"])
    _slipped(H, ctx, n, hive, mine, tend, now, add)
    _chores(H, ctx, n, "keeper", now, add)
    # a round among the stock
    stand = _round_spot(H, hive, mine)
    if stand:
        add(0.35, AA.HollowPost, AA.thought_text(n, ctx) or "Count the stock.", spot=stand, post="stock",
            dur=random.uniform(6.0, 14.0))


def _round_spot(H, hive, decks):
    """The stand of a machine of these decks with somebody in it (by the table: a few looked at, never all)."""
    devs = hive.get("devices") or {}
    tab = AA.CH().ids(H, hive)["deck"]
    pool = [d for k in sorted(decks) for d in tab.get(k, ())]
    for _ in range(min(8, len(pool))):
        dev = devs.get(random.choice(pool))
        if dev is not None and dev.get("stand") and any(dev.get("occ") or ()):
            return list(dev["stand"])
    return None


def _in_terror(o):
    """Is this held woman in terror to look at (an urgent mode of her kind's: captive_mind)?"""
    from . import captive_mind as CM
    rt = getattr(o, "ahold_rt", None)
    m = (rt.get("cm") or rt.get("mode")) if isinstance(rt, dict) else None
    return m is not None and not o.body.unconscious and CM._cls((o.d.get("ahold") or {}).get("kind"), m) == "urgent"


def _distress(H, ctx, n, hive, see, now, add):
    """What a Keeper sees in the women the hive holds (6.5): one in terror that does not pass - his cold answer is a seat at
    the nearest free Consoler (and back to her machine when she is calm: the Cantor's `after`), or, with none to be had,
    a breath of the Censer over her hall.  A move or a machine's breath; never a harder hold."""
    C = AA.CH()
    tab, told = C.table(H, hive, "frantic"), C.table(H, hive, "told")
    for pc, o in see["taken"]:
        if not o.d.get("ahold") or not _in_terror(o):
            continue
        if C.since(tab, o.id, now) < FRANTIC_S or now - float(told.get(o.id, -1e9)) < TOLD_S:
            continue
        h2, dev = H.devices.get(o.d["ahold"].get("dev"))
        if dev is None or h2 is not hive or AA.order_of(hive, o.id) is not None or C.floor_of(H, hive, n.id):
            continue
        seat = _calm_seat(H, hive, o, dev)
        if seat is not None:
            from . import cantor as CT
            got = CT.order(hive, {"id": o.id, "to": seat["id"], "why": "frantic", "t": round(now, 1), "prio": 1, "fb": [],
                                  "after": dev["id"], "call": None, "legs": None})
            if isinstance(got, dict):
                told[o.id] = now
                cs = (hive.get("eco") or {}).get("cantor")
                if isinstance(cs, dict) and isinstance(cs.get("after"), dict):
                    cs["after"][o.id] = {"dev": dev["id"], "why": "after", "t": round(now, 1)}
                AA.think(n, ctx, "keeper")
                continue
        censer = _censer(H, hive, dev)
        if censer is not None:
            for c in C.offer(H, ctx, n, "keeper", now, top=1, jobs=("breathe",), ask=(censer, "breathe", {"nid": o.id})):
                add(max(0.8, c["score"]), AA.HollowTend, "She will not stop. Let the hall breathe out.", chore=c, occ=o.id)
            return


def _calm_seat(H, hive, her, dev):
    """The nearest free Consoler for her: standing, lit, a seat in it, and not the one she is in - or None."""
    C = AA.CH()
    best = None
    for k in C.role_kinds("calm"):
        if k == dev.get("kind"):
            return None                             # (she is at one: it has her)
        for d in C.of_kind(H, hive, k):
            if not C.usable(d) or not d.get("stand") or not AA.lit(hive, d) or H.devices.free_slot(d, her.id) is None:
                continue
            w = AA.way(hive, her.pos, AA.centre(d["stand"]))
            if best is None or w < best[0]:
                best = (w, d)
    return best[1] if best else None


def _censer(H, hive, dev):
    """The Censer that breathes over her hall - the nearest that stands (a kind with a breath to give: the chore
    `breathe`), on her deck, near enough for its smoke - or None."""
    C = AA.CH()
    best = None
    for k in C.kinds_doing("breathe"):
        for d in C.of_kind(H, hive, k):
            if not C.usable(d) or not d.get("stand") or C.deck_of(hive, d) != C.deck_of(hive, dev):
                continue
            w = AA.hd(AA.centre(d["a"]), AA.centre(dev["a"]))
            if w < 28.0 and (best is None or w < best[0]):
                best = (w, d)
    return best[1] if best else None


def _slipped(H, ctx, n, hive, mine, tend, now, add):
    """A woman whose crown slipped on a scream (holds._screamed): the nearest Keeper of her deck goes and settles her."""
    C = AA.CH()
    tab = C.table(H, hive, "slipped")
    for nid in sorted(tab, key=tab.get):
        o = ctx.active.get(nid)
        if now - float(tab[nid]) > SETTLE_FRESH or (o is not None and not o.d.get("crown")):
            del tab[nid]
        elif o is not None and C.deck_at(hive, o.pos) in mine and not AA.claimed(H, "settle:" + nid, n.id, now, ttl=60.0) \
                and (AA.rt_of(n).get("ch_no") or {}).get("settle:" + nid, -1.0) <= now:
            add(0.95 + 0.3 * tend - min(0.4, AA.way(hive, o.pos, n.pos) / 200.0), AA.HollowSettle,
                "A crown slipped. Settle her.", target=nid)
            return


def _wright2(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    """A Wright of a factory hive: the best two chores of its deck; the gallery's specimens; a machine looked over - one
    where a woman has fought her crown for a minute before any other (6.5: it looks; the crown's own grip answers)."""
    C = AA.CH()
    _chores(H, ctx, n, "wright", now, add)
    shown = _stands_held(ctx, hive)
    if shown:
        add(0.4, AA.HollowTend, "Pulse quick. Eyes wide. Note it.", job="study", cell=random.choice(shown))
    tab = C.table(H, hive, "uneasy")
    for pc, o in see["taken"]:
        ah = o.d.get("ahold")
        if ah and o.d.get("crown") and float(ah.get("resist") or 0.0) > 0.5 and C.since(tab, o.id, now) >= UNEASY_S:
            add(0.5, AA.HollowTend, "It strains against the crown. Look at the crown.", dev=ah.get("dev"), job="inspect", occ=o.id)
            break
    devs = [d for k in sorted(C.decks_of(H, hive, n, "wright")) for d in C.ids(H, hive)["machines"].get(k, ())]
    if devs:
        add(0.38, AA.HollowTend, AA.thought_text(n, ctx) or "Look it over.", dev=random.choice(devs), job="inspect")


def _drone2(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    """A Drone of a factory hive: what lies loose; its load to the gullet; the chores of its deck - trays, carries, water,
    a crate up the stairs when the tube has no breath, the queue sorted; a load off another's hands; and its deck's gullet."""
    C = AA.CH()
    tend = float(dr.get("tend", 0.5))
    if inside or H.inside(hive, n.pos, pad=6.0):
        for e in AA.loose_items(H, ctx, hive, n.pos):
            if not AA.claimed(H, "item:" + e.id, n.id, now, ttl=30.0):
                add(0.95 + 0.3 * tend - min(0.3, AA.hd(e.pos, n.pos) / 200.0), AA.HollowHaul, "Carry. Carry. Carry.", item=e.id)
                break
        if AA.burdened(n):
            add(0.85 + min(0.6, 0.1 * _load(h)), AA.HollowDeposit, "To the gullet. The hive swallows.")
        _chores(H, ctx, n, "drone", now, add)
        for uid in H.units_of(hive):
            if uid == n.id or uid not in ctx.active:
                continue
            u = ctx.active[uid]
            uh = AA.hv(u)
            if uh.get("haul") and uh.get("caste") != "drone" and H.inside(hive, u.pos) and \
                    (uh.get("task") or {}).get("k") in (None, "idle") and not uh.get("lead"):
                add(0.6, AA.HollowHaul, "It carries for the stores. Take it.", frm=uid)
                break
    a = hive.get("a") or {}
    deck = C.home_deck(H, hive, n)
    gl = [g for g in a.get("gullets") or () if isinstance(g, dict) and g.get("s")]
    own = next((g for g in gl if int(g.get("deck") or 1) == max(1, deck)), gl[0] if gl else None)
    if own is not None:
        add(0.3, AA.HollowPost, AA.thought_text(n, ctx) or "Heavy. Good.", spot=list(own["s"]), post="belts",
            dur=random.uniform(8.0, 18.0))


def _sentinel2(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    """A Sentinel of a factory hive: v1's watch, and three things more - what a Vigil saw on its deck (it goes and looks);
    the seal-doors of its deck when their sap runs low (it stands by one); and the column, when the alarm is high or its
    rhythm was stopped."""
    C = AA.CH()
    obey = float(dr.get("obey", 0.5))
    home, here = C.home_deck(H, hive, n), C.deck_at(hive, n.pos)
    if al is not None and al.get("why") == "seen" and al.get("pos") and C.deck_at(hive, al["pos"]) not in (home, here):
        al = None                                   # (seen on another deck: that deck's Sentinels go)
    _sentinel(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task)
    eco = hive.get("eco") if isinstance(hive.get("eco"), dict) else {}
    done = float(rt.get("seen_t", -1e9))
    last = None
    for x in eco.get("seen") or ():
        if not isinstance(x, dict) or not x.get("pos"):
            continue
        t = float(x.get("t") or 0.0)
        if now - t > SEEN_FRESH or t <= done or C.deck_at(hive, x["pos"]) not in (home, here):
            continue
        if x.get("id") == ctx.s.player.id and player_hidden(ctx.s):
            continue                                # (creative mode: nothing was seen)
        if last is None or t > last[0]:
            last = (t, x)
    if last is not None:
        t, x = last
        if AA.way(hive, x["pos"], n.pos) < 4.0:
            rt["seen_t"] = t                        # (it stands where that was: looked at)
        else:
            add(1.55 + 0.2 * obey, AA.HollowConverge, "The lanterns saw. There.", pos=list(x["pos"]), by=x.get("id"))
    if float(hive.get("alarm", 0.0) or 0.0) >= 0.6 or _guarded(eco, now):
        spot = _column_post(H, ctx, hive, n, eco)
        if spot is not None:
            add(1.3, AA.HollowPost, "The column. Nobody comes near it.", spot=spot, post="guard", near=2.5,
                dur=random.uniform(15.0, 30.0))
    if float((eco.get("line") or {}).get("sap", 1.0) or 0.0) < SAP_SLACK or hive.get("doors"):
        spot = _slack_door(H, ctx, hive, n, home, eco)
        if spot is not None:
            add(0.9, AA.HollowPost, "The seal sags. Stand by it.", spot=spot, post="guard", dur=random.uniform(15.0, 40.0))


def _guarded(eco, now):
    g = (eco.get("cantor") or {}).get("guard") if isinstance(eco.get("cantor"), dict) else None
    return isinstance(g, dict) and now - float(g.get("t") or -1e9) < GUARD_S


def _column_post(H, ctx, hive, n, eco):
    """Where the one Sentinel nearest the hive's heart stands: before it - the stand of the column whose rhythm was stopped
    (cantor.heart_stop's guard), else of the first that stands.  None for every other Sentinel."""
    C = AA.CH()
    devs = hive.get("devices") or {}
    g = (eco.get("cantor") or {}).get("guard") if isinstance(eco.get("cantor"), dict) else None
    dev = devs.get((g or {}).get("dev"))
    if dev is None:
        from . import alloc as AL
        dev = next((d for k in AL.plan_of(None).hearts for d in C.of_kind(H, hive, k) if d.get("stand")), None)
    if dev is None or not dev.get("stand"):
        return None
    at = AA.centre(dev["stand"])
    near = min((u for u in (ctx.active.get(x) for x in H.units_of(hive, "sentinel")) if u is not None and u.alive),
               key=lambda u: (AA.way(hive, u.pos, at), u.id), default=None)
    return list(dev["stand"]) if near is n else None


def _slack_door(H, ctx, hive, n, deck, eco):
    """Where this Sentinel stands by a seal-door of its deck gone slack (each of them by another), or None."""
    low = float((eco.get("line") or {}).get("sap", 1.0) or 0.0) < SAP_SLACK
    state = hive.get("doors") if isinstance(hive.get("doors"), dict) else {}
    slack = [d for d in (hive.get("a") or {}).get("doors") or ()
             if isinstance(d, dict) and d.get("role") != "pen" and d.get("cells") and int(d.get("deck", 0) or 0) == deck
             and ((low and d.get("sap")) or (state.get(d.get("id")) or {}).get("slack"))]
    if not slack:
        return None
    C = AA.CH()
    crew = [u for u in H.units_of(hive, "sentinel") if C.home_deck(H, hive, u) == deck]
    d = slack[(crew.index(n.id) if n.id in crew else 0) % len(slack)]
    c = d["cells"][0]
    from .devices import DIRS
    dx, dz = DIRS[int(d.get("f", 0) or 0) & 3]
    best = None
    for k in (1, -1):
        p = AA.nav.nearest_standable(ctx.world, int(c[0]) + 2 * k * dx, int(c[1]), int(c[2]) + 2 * k * dz, 1)
        if p is not None and (best is None or AA.hd(AA.centre(p), n.pos) < best[0]):
            best = (AA.hd(AA.centre(p), n.pos), list(p))
    return best[1] if best else None


def _cantor2(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    """The Cantor's body: v1's, and the one chore that is its own - a finished reckoning read out at the Lattice."""
    _cantor(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task)
    _chores(H, ctx, n, "cantor", now, add, top=1)


def _mask2(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task):
    """A Mask: v1's, and its seat at the glass - while its face still holds, somebody sits before the glass and the hive
    means to send it to a town within two days."""
    _mask(H, ctx, n, hive, h, dr, rt, see, inside, now, add, al, task)
    if not inside or h.get("form") != "mask" or (h.get("task") or {}).get("k") not in (None, "idle") or \
            float((h.get("mask") or {}).get("integrity", 1.0)) < 0.5 or not _lure_soon(hive, n, now):
        return
    C = AA.CH()
    best = None
    for dev in C.of_kind(H, hive, "mimic"):
        spot = AA.seat_of(dev)
        if spot is None or not C.usable(dev) or not any(dev.get("occ") or ()) or \
                AA.claimed(H, "seat:" + dev["id"], n.id, now, ttl=60.0):
            continue
        w = AA.way(hive, AA.centre(spot), n.pos)
        if best is None or w < best[0]:
            best = (w, dev)
    if best is not None:
        add(0.8, AA.HollowSeat, "How does she do it. The mouth first. Then the eyes.", dev=best[1]["id"],
            occ=next((x for x in best[1].get("occ") or () if x), None))


def _lure_soon(hive, n, now):
    """Does the hive mean to send this Mask to a town within two days: a lure of its own waiting for its dose, or a town
    known and the next taking due by then?"""
    for m in hive.get("missions") or ():
        if m.get("unit") == n.id:
            return m.get("kind") == "lure" and m.get("state") == "wait"
    return bool(hive.get("known")) and float(hive.get("next_take") or 0.0) - now < 2.0 * GAME_DAY


_CASTE = {"sentinel": _sentinel, "keeper": _keeper, "wright": _wright, "drone": _drone, "cantor": _cantor, "pilot": _pilot,
          "seeker": _seeker, "reaper": _reaper, "mask": _mask}
_CASTE2 = {"sentinel": _sentinel2, "keeper": _keeper2, "wright": _wright2, "drone": _drone2, "cantor": _cantor2,
           "mask": _mask2}


# ====================================================================== into the world
def on_activate(H, n):
    """It came into the world: the face worn while it was away, the mending done at home, the human nerves numbed, and
    its task taken up at once."""
    mgr = H.s.npcs
    h = AA.hv(n)
    sm = mgr.index.get(n.id)
    if sm is not None:
        m = h.setdefault("mask", {})
        if h.get("form") == "mask" and sm.get("mask_i") is not None:
            m["integrity"] = round(clamp(float(sm["mask_i"])), 4)
        else:
            sm["mask_i"] = round(float(m.get("integrity", 1.0)), 4)
        rest = float(sm.pop("hv_rest", 0.0) or 0.0)
        if rest > 0:
            hive = AA.hive_of(H, n)
            AA.mend(n, AA.mend_secs(H, hive, n, rest, H.now()) if AA.factory(hive) else rest)
    h["cloak"] = 0.0
    n.hv_rt = None
    n.body.sensations = _Numb()
    br = mgr.brains.get(n.id)
    if br is not None:
        br.interrupt = "task"


def shed(H, n, why="torn"):
    """Its face comes away where it stands - town_watch's guard tore it through (`_tear`), or anyone else who calls it:
    alien_actions.shed does it all once (its words, the index's mask_i, fx hollow_shed, the log, its brain told), and a
    Mask out on a mission turns for home.  True when it shed (False: it wore no face)."""
    if n is None or not masked(n):
        return False
    if not AA.shed(H, H.s.npcs, n, why):
        return False
    hive = AA.hive_of(H, n)
    m = AA.mission_of(hive, n) if hive is not None else None
    if m is not None and m.get("state") != "wait":
        m["state"] = "back"
    return True


def on_alarm(H, hive, why, nid, by, pos=None):
    """The hive's people in the world turn toward trouble: Sentinels to the place or the intruder, Keepers after a
    freed captive, the Cantor screeches (alien_actions: each by its caste's mind, from rt["alarm"]).  Out of the world
    nothing happens."""
    if by is not None and by == getattr(getattr(H.s, "player", None), "id", None) and player_hidden(H.s):
        return                                      # creative mode: nothing the player does reaches the hive's minds
    mgr = H.s.npcs
    now = H.now()
    where = list(pos) if pos else None
    if where is None and nid:
        p = mgr.entity_pos(nid)
        where = list(p) if p else None
    if where is None and by:
        p = mgr.entity_pos(by)
        where = list(p) if p else None
    al = {"why": why, "nid": nid, "by": by, "pos": where, "t": round(now, 1)}
    for uid in hive.get("units") or ():
        u = mgr.active.get(uid)
        if u is None or not u.alive:
            continue
        c = AA.caste_of(u)
        if c in ("sentinel", "keeper", "cantor") or (where is not None and AA.hd(where, u.pos) < 30.0):
            AA.rt_of(u)["alarm"] = al
            br = mgr.brains.get(uid)
            if br is not None:
                br.interrupt = "alarm"


def bg_hive(H, hive, dtc, now, near):
    """The hive's people out of the world: at home (where it put them) and mending, unless on a mission or aboard a ship
    in flight (cantor.py, ufo.py move those); Masks in town wearing their faces down (kept on the index: sm["mask_i"]),
    worn ones at home growing new ones; captives in transit with a holder out of the world carried along and taken in
    when it is home; orders for captives no longer in the world carried out (nobody is there to see it)."""
    mgr = H.s.npcs
    v2 = AA.factory(hive)
    if v2:
        try:
            AA.CH().beat(H, hive, dtc, now, near)
            AA.CH().floor_watch(H, hive, now)
        except Exception:
            errors.report("the Hollow: the chore index", who=hive.get("id"))
    ms = {m.get("unit"): m for m in hive.get("missions") or () if m.get("unit") and m.get("state") != "wait"}
    crew = _crews(H, hive)
    for nid in list(hive.get("units") or ()):
        if nid in mgr.active:
            continue
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive"):
            continue
        m = ms.get(nid)
        if sm.get("hcaste") == "mask":
            try:
                _bg_mask(H, hive, nid, sm, m, dtc, now)
            except Exception:
                errors.report("the Hollow: a Mask away", who=nid)
        if m is not None or nid in crew:
            continue                                # (out on a mission, or aboard a ship in flight: not at home)
        sm["hv_rest"] = round(min(GAME_DAY, float(sm.get("hv_rest", 0.0) or 0.0) + dtc), 1)
        pos = sm.get("pos")
        if not pos or not H.inside(hive, pos, pad=4.0):
            home = _home_of(H, nid, sm)
            if home:
                sm["pos"] = AA.centre(home)
                sm["pos_valid"] = True
                try:
                    mgr._note_loose(nid, sm["pos"])
                except Exception:
                    pass
    try:
        (_bg_orders2 if v2 else _bg_orders)(H, hive)
    except Exception:
        errors.report("the Hollow: orders in the background", who=hive.get("id"))
    try:
        (_bg_carried2 if v2 else _bg_carried)(H, hive)
    except Exception:
        errors.report("the Hollow: captives carried in the background", who=hive.get("id"))


def _crews(H, hive):
    """The crews of the hive's harrow-ships in flight (ufo.py moves their index places with the ship; the Pilot is no
    mission's unit)."""
    out = set()
    ships = getattr(getattr(H, "ships", None), "ships", None)
    if isinstance(ships, dict):
        for u in ships.values():
            if isinstance(u, dict) and u.get("hive") == hive.get("id") and u.get("mission"):
                out.update(u.get("crew") or ())
    return out


def _home_of(H, nid, sm):
    c = sm.get("hhome")
    if c:
        return c
    rec = H.s.npcs.load_record(nid)
    c = ((rec or {}).get("hollow") or {}).get("home")
    if c:
        sm["hhome"] = [int(c[0]), int(c[1]), int(c[2])]
    return sm.get("hhome")


def _bg_mask(H, hive, nid, sm, m, dtc, now):
    mgr = H.s.npcs
    start = AA.skin_start()
    mi = sm.get("mask_i")
    if mi is None or (start is not None and sm.get("vat") and AA.vat_for(H, hive, nid) is None):
        # (not known yet - or its face was growing in the vat and is done: dev_fixtures wrote it on its record)
        rec = mgr.load_record(nid) or {}
        hh = rec.get("hollow") or {}
        mi = float((hh.get("mask") or {}).get("integrity", 1.0)) if hh.get("form") == "mask" else 0.0
        sm.pop("vat", None)
    mi = float(mi)
    if m is not None and m.get("kind") == "lure" and m.get("state") == "work":
        mi -= AA.MASK_DAY * dtc / GAME_DAY
        if mi <= 0.1:
            m["state"] = "back"                     # (out of town before the face fails)
    sm["mask_i"] = round(clamp(mi), 4)
    if m is None and mi < 0.5 and start is not None:
        # the hive's vat grows it a face over a game day, from one the Memory Loom read out (none read: it waits)
        if AA.vat_for(H, hive, nid) is not None:
            sm["vat"] = True
        else:
            vat = AA.vat_for(H, hive)
            if vat is not None and int(hive.get("faces", 0) or 0) > 0:
                ok, began = AA.call(start, H, hive, vat, nid, what="the Hollow: the skin vat")
                if ok and began:
                    sm["vat"] = True
        return
    if m is None and mi < 0.5:
        sm["vat_t"] = float(sm.get("vat_t", 0.0) or 0.0) + dtc
        if sm["vat_t"] >= VAT_BG:
            rec = mgr.load_record(nid)
            if rec is not None and rec.get("hollow"):
                from . import units as U
                t = H.town(hive.get("near")) or {}
                U.remask(random.Random(), rec, t.get("culture") or "hearth", H.s.seed, now)
                rec["hollow"]["form"] = "mask"
                rec["hollow"].setdefault("mask", {})["integrity"] = 1.0
                rec["app_v"] = rec.get("app_v", 0) + 1
                mgr._write(rec)
                sm["mask_i"] = 1.0
                for k in ("name", "first", "last"):
                    if rec.get(k):
                        sm[k] = rec[k]
                H.log("A Mask of %s grew a new face." % hive.get("name", "the hive"), hive["id"])
            sm.pop("vat_t", None)
    else:
        sm.pop("vat_t", None)


def _bg_orders(H, hive):
    mgr = H.s.npcs
    orders = hive.get("orders")
    if not orders:
        return
    for o in list(orders):
        nid = o.get("id")
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive"):
            orders.remove(o)
            continue
        if nid in mgr.active:
            continue
        to = str(o.get("to") or "")
        if to.startswith("stand:"):
            orders.remove(o)                        # (a gallery stand needs her in the world: dropped, as the Cantor does)
            continue
        stage = (sm.get("taken") or {}).get("stage")
        rec = mgr.load_record(nid)
        if rec is not None and rec.pop("tether", None) is not None:
            mgr._write(rec)
        sm.pop("tow", None)                         # (off whoever's cord it was: cantor's background no longer carries her)
        if to == "maw":
            if stage != "held":
                H.intake_record(hive, nid)
        elif to == "pen" or to.startswith("pen:"):
            pen = H.pen_of(hive, to[4:]) if to.startswith("pen:") else None
            pens = [p for p in hive.get("pens") or () if len(p.get("occ") or ()) < pen_room(p)]
            pen = pen or (min(pens, key=lambda p: len(p.get("occ") or ())) if pens else None)
            if pen is not None:
                if stage == "held":
                    H.devices.release_record(nid, "transfer")
                H.pen_put_record(hive, pen, nid)
        else:
            dev_id = to
            if dev_id and H.devices.put_record(nid, dev_id, None, by=hive.get("cantor"), how="keeper") is not None:
                dev = H.first_station(hive, rec or {})
                if dev is not None:
                    H.devices.put_record(nid, dev["id"], None, by=hive.get("cantor"), how="keeper")
        orders.remove(o)


def _queued(H, hive, key, fn, *args, loads=1, writes=1):
    """A record operation of a factory hive's background, run within the beat's budget (background.io); a hive with no
    ledger yet has no such beat: at once."""
    from . import background as BG
    from . import economy as ECO
    if ECO.is_v2(hive):
        BG.io(H, hive, key, fn, *args, loads=loads, writes=writes)
    else:
        fn(*args)


def _bg_orders2(H, hive):
    """A factory hive's orders for women out of the world.  To a machine: hers by the legs of the way there
    (background.adopt; a hive with no ledger: at once).  To the Maw or a pen: within the beat's budget, looked at again at
    that moment.  Nothing is carried out for one who is dead, no longer the hive's, or let go since the order was given -
    out of the world as in it she is the Keepers' to find; the vital floor moves its own."""
    from . import background as BG
    from . import economy as ECO
    orders = hive.get("orders")
    if not orders:
        return
    mgr = H.s.npcs
    ledger = ECO.is_v2(hive)
    if ledger:
        BG.adopt(H, hive, H.now())
    for o in list(orders):
        if not isinstance(o, dict):
            orders.remove(o)
            continue
        nid = o.get("id")
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive") or not BG._ours(hive, nid, sm):
            orders.remove(o)
            continue
        if nid in mgr.active:
            continue
        to = str(o.get("to") or "")
        dev = (hive.get("devices") or {}).get(to)
        if to.startswith(("stand:", "ship:")):
            orders.remove(o)                        # (that needs her in the world)
        elif AA.urgent(o):
            continue
        elif (sm.get("taken") or {}).get("stage") == "loose" or (dev is not None and nid in (dev.get("occ") or ())):
            orders.remove(o)                        # (let go since; or there already)
        elif dev is not None and ledger:
            continue                                # (no place in it now: it waits, or the Cantor thinks again)
        else:
            _queued(H, hive, ("order", nid), _bg_carry_out, H, hive, o, loads=4, writes=4)


def _bg_carry_out(H, hive, o):
    """An order for a woman out of the world carried out: into the Maw's hands, a lit pen, or a place that has one."""
    mgr = H.s.npcs
    orders = hive.get("orders") or []
    nid = o.get("id")
    sm = mgr.index.get(nid)
    tk = (sm or {}).get("taken") or {}
    if o not in orders or sm is None or not sm.get("alive") or nid in mgr.active or tk.get("stage") == "loose":
        return 0, 0
    to = str(o.get("to") or "")
    rec = mgr.load_record(nid)
    if rec is None:
        return 1, 0
    pen = None
    if to == "pen" or to.startswith("pen:"):
        pen = AA.pen_for(hive, sm.get("pos") or rec.get("pos") or [hive["x"], hive["y"], hive["z"]],
                         H.pen_of(hive, to[4:]) if to.startswith("pen:") else None)
        if pen is None:
            return 1, 0                             # (no lit pen has room: the order stands, the Cantor thinks again)
    if rec.pop("tether", None) is not None:
        mgr._write(rec)
    sm.pop("tow", None)                             # (off whoever's cord it was)
    if pen is not None:
        if tk.get("stage") == "held":
            H.devices.release_record(nid, "transfer")
        H.pen_put_record(hive, pen, nid)
    elif to == "maw":
        if tk.get("stage") != "held":
            H.intake_record(hive, nid)
    elif H.devices.put_record(nid, to, None, by=hive.get("cantor"), how="keeper") is not None:
        dev = H.first_station(hive, rec)
        if dev is not None:
            H.devices.put_record(nid, dev["id"], None, by=hive.get("cantor"), how="keeper")
    if o in orders:
        orders.remove(o)
    return None


def _bg_brought_in(H, hive, nid, hp):
    """One carried home by a unit out of the world: off its cord and through the intake."""
    mgr = H.s.npcs
    sm = mgr.index.get(nid)
    tk = (sm or {}).get("taken") or {}
    if sm is None or not sm.get("alive") or nid in mgr.active or tk.get("stage") != "taken" or tk.get("hive") != hive.get("id"):
        return 0, 0
    rec = mgr.load_record(nid)
    if rec is not None:
        rec.pop("tether", None)
        rec["pos"] = list(hp)
        mgr._write(rec)
    sm.pop("tow", None)
    hive["orders"] = [o for o in hive.get("orders") or () if not (isinstance(o, dict) and o.get("id") == nid)]
    H.intake_record(hive, nid)
    return None


def _bg_let_fall(H, hive, nid):
    """Whoever had her on a cord out of the world is gone: the cord is off her."""
    mgr = H.s.npcs
    rec = mgr.load_record(nid) if nid not in mgr.active else None
    if rec is not None and rec.pop("tether", None) is not None:
        mgr._write(rec)
        return 1, 1
    return 1, 0


def _bg_carried2(H, hive):
    """A factory hive's captives on the cord of a unit out of the world: along with it, and through the intake when it is
    home - but one who has an order, or a way of her own by now (background.move), goes where that says."""
    from . import background as BG
    mgr = H.s.npcs
    going = {o.get("id") for o in hive.get("orders") or () if isinstance(o, dict)}
    for nid in list(hive.get("captives") or ()):
        sm = mgr.index.get(nid)
        tk = (sm or {}).get("taken") or {}
        if nid in mgr.active or not sm or not sm.get("alive") or tk.get("stage") != "taken" or not tk.get("by") or \
                tk["by"] in mgr.active:
            continue
        hs = mgr.index.get(tk["by"])
        if hs is None or not hs.get("alive"):
            sm.pop("tow", None)                     # (whoever had her is gone: she is loose where she lies)
            sm["taken"] = dict({k: v for k, v in tk.items() if k != "by"}, stage="loose")
            _queued(H, hive, ("fall", nid), _bg_let_fall, H, hive, nid)
            continue
        hp = hs.get("pos")
        if not hp:
            continue
        sm["pos"] = list(hp)
        sm["pos_valid"] = True
        if H.inside(hive, hp) and nid not in going and BG.pending(hive, nid) is None:
            _queued(H, hive, ("intake", nid), _bg_brought_in, H, hive, nid, list(hp), loads=4, writes=4)


def _bg_carried(H, hive):
    mgr = H.s.npcs
    for nid in list(hive.get("captives") or ()):
        if nid in mgr.active:
            continue
        sm = mgr.index.get(nid)
        tk = (sm or {}).get("taken") or {}
        if not sm or not sm.get("alive") or tk.get("stage") != "taken" or not tk.get("by"):
            continue
        holder = tk["by"]
        if holder in mgr.active:
            continue
        hs = mgr.index.get(holder)
        rec = mgr.load_record(nid)
        if hs is None or not hs.get("alive"):
            # whoever had her is gone: she is loose where she lies
            if rec is not None and rec.pop("tether", None) is not None:
                mgr._write(rec)
            sm.pop("tow", None)
            tk = dict(tk)
            tk.pop("by", None)
            tk["stage"] = "loose"
            sm["taken"] = tk
            continue
        hp = hs.get("pos")
        if hp:
            sm["pos"] = list(hp)
            sm["pos_valid"] = True
        if hp and H.inside(hive, hp):
            if rec is not None:
                rec.pop("tether", None)
                rec["pos"] = list(hp)
                mgr._write(rec)
            sm.pop("tow", None)
            for o in list(hive.get("orders") or ()):
                if o.get("id") == nid:
                    hive["orders"].remove(o)
            H.intake_record(hive, nid)


# ====================================================================== what people see of one
def percept(mgr, n, o, pc):
    """Fields on a person percept of an alien: its cloak (a Stalker's, 0..0.85: it is seen that much less - npcs
    perception scales its sight by it) and, for a Mask, whom it is leading off (`luring`: the town watch's business)."""
    h = o.d.get("hollow") or {}
    try:
        cl = float(h.get("cloak") or 0.0)
    except (TypeError, ValueError):
        cl = 0.0
    if cl > 0.0:
        pc["cloak"] = round(clamp(cl), 2)
    lure = h.get("lure")
    if h.get("form") == "mask" and isinstance(lure, dict) and lure.get("id"):
        pc["luring"] = lure["id"]


# ====================================================================== words
def persona_clause(n, ctx):
    """The language model's clause: a Mask conceals what it is and answers as the man it pretends to be; a true form
    speaks rarely, coldly, in the Choir's layered way.  Both keep their words plain: no flirting, no innuendo, no talk
    of bodies (the faction's hard rule, docs/hollow.md)."""
    h = n.d.get("hollow") or {}
    H = AA.H_of(ctx)
    hive = AA.hive_of(H, n) if H is not None else None
    hname = (hive or {}).get("alien_name") or "its hive"
    desig = h.get("desig") or n.name
    if h.get("form") == "mask":
        return ("\nYou are not human. You are %s, a Mask of %s, wearing a grown human face; conceal it: answer as the man you"
                " pretend to be (%s, a %s) - plausibly, evasively, never revealing what you are, where you come from or what"
                " you want; you know nothing of feelings but imitate them, a little stiffly. You never flirt, never court"
                " anyone, never touch anyone, and your words stay plain and decent."
                % (desig, hname, n.name, (n.profession or "traveller").replace("_", " ")))
    caste = h.get("caste") or "drone"
    return ("\nYou are not human. You are %s, a %s of %s, one voice of the Hollow Choir: a cold biomechanical being. You speak"
            " rarely and coldly, in a few short layered words, as if many voices said them at once and they echoed after;"
            " you regard people as stock to be kept, never as persons; you never explain the hive or its purpose. You never"
            " flirt and never speak of affection or of anyone's body; your words stay plain and cold." % (desig, caste, hname))


MASK_DEFLECT = ["I would rather not. Forgive me.", "No, thank you. I am only passing through.", "That is kind. But no.",
                "I have work to see to. Another time."]
MASK_FOLLOW = ["I have things to do here. In this town.", "No. I stay here for now.", "Perhaps later. Not now."]
MASK_INSULT = ["That is unkind. People here are... unkind.", "I see. Good day, then.", "You are angry. I will go."]
MASK_BYE = ["Good evening.", "Yes. Goodbye. Until we meet again.", "Farewell. I will be here."]


def reply(rng, n, text, ctx, player):
    """A template answer: a Mask by what was asked (its alien_lines mask_* lines - plausible, careful, a little off; a
    slip now and then as the face wears); a true form in the Choir's words (a threat to an intruder in its hive)."""
    h = n.d.get("hollow") or {}
    rng = rng or random
    try:
        from ..ai import social as SOC
        intent = SOC.classify(text or "")
    except Exception:
        intent = "chat"
    out = {"say": "", "emotion": None, "action": "none", "like": 0.0}
    if h.get("form") == "mask":
        t = AA.town_at(ctx, n.pos)
        integ = float((h.get("mask") or {}).get("integrity", 1.0))
        tl = (text or "").lower()
        key = None
        say = None
        if integ < 0.35 and rng.random() < 0.3:
            key = "mask_slip"
        elif intent == "greet":
            key = "mask_greet"
        elif intent == "name":
            key = "mask_name"
        elif intent == "job":
            key = "mask_job"
        elif intent == "town" or ("where" in tl and ("from" in tl or "live" in tl)):
            key = "mask_where"
        elif intent in ("flirt", "hug", "dance", "compliment"):
            say = rng.choice(MASK_DEFLECT)
        elif intent in ("follow",):
            say = rng.choice(MASK_FOLLOW)
        elif intent == "insult":
            say = rng.choice(MASK_INSULT)
        elif intent == "bye":
            say = rng.choice(MASK_BYE)
        else:
            key = "mask_small_talk"
        if key:
            say = AA.line(ctx, key, n, town=t.get("name") if t else None)
        out["say"] = say or rng.choice(["Yes. Quite.", "I see. Yes.", "That is how it is, here."])
        out["emotion"] = "contentment" if intent in ("greet", "thanks") else None
        return out
    caste = h.get("caste") or "drone"
    H = AA.H_of(ctx)
    hive = AA.hive_of(H, n) if H is not None else None
    intruder = hive is not None and player is not None and H.inside(hive, getattr(ctx.s.player, "pos", n.pos)) \
        and not player_hidden(ctx.s)
    if caste == "cantor" and rng.random() < 0.7:
        key = "choir_cantor"
    elif intruder and rng.random() < 0.6:
        key = "choir_threat"
    else:
        key = rng.choice(("choir_study", "choir_threat", "choir_soothe"))
    out["say"] = AA.line(ctx, key, n) or "...Hhhh..."
    return out
