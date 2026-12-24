"""Repair, growth and decline of a v2 hive (economy_minds.md 3 with integration.md N-7, N-17, P-1, G-19, 3.5 and the
chore rows of R6; plan.md WP-16; audit A5): wear and faults, repair with clot-silk, breaking and regrowth with bloom,
growth into the plan's reserved alcoves, upgrades with designs, walls mended, decline and dormancy.

beat2.run calls step() once a beat (after the devices worked) with the beat's clock seconds - at most a game day: the
background tiers beat every 20 s or 120 s and catch up in one-day steps.  Everything here is in closed form over the
beat: each device is looked at over its own time since growth last looked at it (a round-robin slice a beat, every
device at least every 20 clock s, all of them in a far beat or a one-day step; every device bearing an event - a
fault, a break, a regrowth, a flaw - every beat), and the moments it faults, is repaired, breaks and is regrown are
worked out inside that time, in time order across the devices (one event queue) - so one beat of a game day and 1200
beats of a second give the same hive, scarce materials going to the chore due first.  Nothing here touches a body; a
woman in a device that breaks is let go and placed in the same call (never left alone in a broken machine), and a
hive whose crew is gone lets go of every woman it holds and stays awake until the last has walked out of it.

    step(H, hive, dtc, now)             one beat: wear, faults, repairs, breaks, regrowth, walls, the bottleneck's
                                        memory, the daily plan, the growth queue (payment, the grow chore, progress,
                                        the bud messages, completion), upgrades, decline and dormancy
    flush(H, hive, now=None)            every device's wear and chores brought up to now (a reader, the tests)
    repair(H, hive, dev, by, now=None)  the repair chore's effect (R6: clot-silk 1, plates 1, + a gem or neural silk)
    regrow_start(H, hive, dev, by, now=None)    the regrow chore's effect (bloom 1, clot-silk 2): 0.5 game day then
    grow_start(H, hive, dev, by, now=None, slot=None)   the grow chore's effect: a paid growth starts (1 game day)
    upgrade(H, hive, dev, by, now=None)  the apply chore's effect on an upgrade (designs 1, plates 1): dev["up"] + 1
    wall(H, hive, dev, by, now=None)     the wall chore's effect (plates 1): the oldest broken wall put back
    needs_of(job, dev=None)              the materials a chore takes (R6), for the chore index (WP-23)
    plan(H, hive, now=None)              what grows next (3.2): the persistent bottleneck, a design or the hive's plan
    on_block_broken(H, x, y, z, bid, meta, tile=None, cause=None, hive=None)   a hive block broken: a wall to mend
    view(hive)                           what a panel shows: the queue, the plan, faults, broken, walls, decline
    CHORES                               the ChoreSpecs of growth's jobs, for the chore index (WP-23)

The records.  A device: dev["wear"] 0..1, dev["fault"]/["fault_t"], dev["broken"]/["broken_t"], dev["regrow"] ({"t0",
"by"}: a regrowth under way; st.gr its progress on the tile - N-7), dev["up"] 0..2, dev["flaw"] ({"t", "by"}),
dev["ch_t"] ({job: clock time the chore opened}), dev["gt"] (clock time growth last looked at it).  The hive:
eco["growth"] = {"queue": [{"slot", "kind", "t", "paid", "paid_t", "t0", "w_s", "gr", "gr_t", "by", "design", "flaw",
"short"}] (at most QUEUE_MAX; w_s the clock seconds of work done, gr = w_s / a game day; "slot" and "gr" are what
manager.plan_msg's buds and send_bud read - ECONOMY 3.2's "alc" and "prog" renamed; "short": found unpayable at a
look, so paid at the end of the beat its materials came in), "up": [{"dev", "kind", "t", "by"}] (an upgrade planned),
"walls": [{"cell", "bid", "meta", "t"}] (at most WALLS_MAX), "flaws": [{"by", "t"}] (designs a designer spoiled - the
Mind's-Eye Lathe appends them), "need": {res: the bottleneck's memory}, "need_t", "can" (a plan could follow), "plan"
(the panel's summary), "plan_t", "cur" (the slices' cursor), "ev" (the devices bearing an event, looked at every
beat), "since" (growth keeps the hive's time from here), "wear_t" (the last beat worked)}; eco["decline"] = {"dark_t"
(economy.py's), "t", "idle_t", "low_t", "crew", "nocrew_t", "heart_t", "hungry", "stumble", "leaderless", "failing"
(the clock time its crew-less fall began), "out" ({nid: when her walk out of the world ends}), "led" ({nid: when an
open pen last started her for the gate}), "fell" (the seal-doors it let fall: [{"cell", "meta"}]), "off" (the ids of
the devices its fall stopped: a stir starts these again, no other), "dormant", "dormant_t", "why"};
hive["grown"] is the one list of grown devices (N-17: manager.grow_device appends to it; the cap counts it, and CAP_GROW
the queue's entries of a kind with it).

Rules that are this module's own (each written down where it is applied):
  * a chore near the player is a Wright's in the world (the chore index, WP-23); the hive does it itself only unseen -
    the place more than UNSEEN_R from the player or on another deck than hers (ECONOMY 6.1) - with a Wright in the
    hive, the chore's unseen_h after it opened (R6), the materials all at once or not at all;
  * the hive plans a growth only for a live kind (plan 0.4) it can hold the materials of (a stock's cap below the cost
    is no plan: without a Root Bloom the bloom cap is under three) and whose alcove is free; a growth completes, a
    regrown anchor is put back and a wall is mended only where nobody stands (a person is never walled in);
  * a device that breaks lets its occupants go and places each at once: out of the world into a free place (her own
    kind elsewhere, a store, recovery when she is failing) or a pen; in the world with a Keeper's order (prio 3);
  * a hive goes dormant with no units (an hour after its crew is gone) or with no captives and nothing at work for
    IDLE_DAYS - both only once its crew was seen (a record that never had a unit, a stand-in hive, never falls
    silent).  Holding women, it fails first: its machines stop and let go of every woman (a device, a pen, a gallery
    stand, a cord, a crown), its seal-doors fall from their frames, and each walks out - the captive mind's way to
    the gate in the world (free once out of its walls: nobody is left to bring her back; one standing in a pen whose
    door fell runs for the gate), her legs' time out of it (free before its gate, set down where a body can stand).
    It falls silent (dead: the beat skips it) only when none is left - a hive whose beat no longer runs never holds a
    woman.  No release is told as an escape: "got away" is logged once, when she does.
A bud is a chitin burl or a crystalline husk over the alcove that thickens as the growth runs and cracks open when the
device is there (audit A5) - the browser draws it (WP-25) from the plan message's buds and the bud messages.
"""
import heapq
import importlib
import math
import random

from ..core import errors
from ..core.rng import hash64
from ..world import blocks as B
from . import economy as ECO
from . import kindspec as K

GAME_HOUR = K.GAME_HOUR
GAME_DAY = K.GAME_DAY

# ====================================================================== constants (ECONOMY 3, R6, G-19)
WEAR_DAYS = 12.0                # active game days from new to a fault (~1 fault a device in 12 active days)
WEAR_IDLE = 0.3                 # the share of the wear an idle device takes (0.3 + 0.7 x its activity)
BREAK_DAYS = 2.0                # a fault left this long breaks the device
REGROW_DAYS = 0.5               # a regrowth's work in the device once the Wright started it
GROW_DAYS = 1.0                 # a growth's work at the alcove while the hive has a Wright
CAP = {"small": 4, "medium": 6, "large": 8}     # grown devices a hive (len(hive["grown"]): N-17)
CAP_GROW = 2                    # grown devices of one kind (grown and queued: _grown_of)
QUEUE_MAX = 2                   # growths queued at once
UP_MAX = 2                      # upgrades a device (x1.1 each)
FLAW_DAYS = (2.0, 5.0)          # a flawed design's device faults U(2, 5) game days after it is built or upgraded
DARK_WEAR = 2.0                 # wear x2 on a deck failed for a game day (damp, cold: 3.4)
DARK_DAY_H = 24.0
IDLE_DAYS = 3.0                 # no captives and nothing at work this long: dormant
NOCREW_H = 1.0                  # no units this long (its crew seen once): dormant
LOW_FRAC, LOW_DAYS = 0.1, 3.0   # captives under 10 % of capacity for 3 game days: the takings speed up (WP-22 reads)
HEART_DAY_H = 24.0              # a Heart left empty this long: the hive stumbles (WP-22 reads)
WALLS_MAX = 64                  # broken walls remembered
WALLS_BEAT = 8                  # walls mended unseen in one beat at most
NEED_TAU = 1.5 * GAME_DAY       # the bottleneck's memory: 3 game days (an exponential mean of age 1.5 days)
NEED_EVERY = 3.0 * GAME_HOUR    # the needs sampled at most once in 3 game hours (the vector costs ~1.5 ms on a large
                                # hive; 8 samples a game day are plenty for a memory of 3 days)
PLAN_EVERY = GAME_DAY           # the plan made once a game day (the Cantor's cadence for it, 3.2)
BOTTLENECK = 0.25               # a persistent need under this is no bottleneck: nothing grows for it
STALE_DAYS = 3.0                # an unpaid growth older than this is planned again
PLAN_X = 1.5                    # without a design the hive's own plan costs x1.5 plates and silk
GROW_COST = {"bloom": 3, "plates": 6, "silk": 2, "core": 1}     # + 1 design; "core": a gem or a geode
UNSEEN_R = 80.0                 # a place this far from the player is out of her sight (dev_cradle.UNSEEN_R)
FX_R = 128.0                    # effects for a browser within this (integration 3.5)
EPS = 1e-6                      # clock s: an event this close to the beat's end falls inside it (any beat length)
GROW_FULL = 20.0                # clock s: every device looked at at least this often (background.CURSOR_FULL's slice)
DECLINE_EVERY = 20.0            # clock s between two looks at the hive's decline (the time between summed)
_PER_GH = 1.0 / (WEAR_DAYS * 24.0)
_ORD = {}                       # hive id -> ((n, id(devices)), [device ids sorted], devices): the slices' stable order
_HEALED = {}                    # id(eco["growth"]) -> it: a growth record healed already (runtime only)
# the chores (R6 with G-19's wall): game hours open before the hive does one unseen; the materials each takes
UNSEEN_H = {"repair": 1.0, "regrow": 2.0, "grow": 4.0, "wall": 2.0, "apply": 2.0}
DUR = {"repair": 6.0, "regrow": 20.0, "grow": 20.0, "wall": 8.0, "apply": 10.0}       # clock s of a Wright in the world
NEEDS = {"repair": {"clotsilk": 1, "plates": 1}, "regrow": {"bloom": 1, "clotsilk": 2}, "wall": {"plates": 1},
         "apply": {"designs": 1, "plates": 1}}
GEM_KINDS = ("dynamo", "galvanic", "ignition", "vigil", "orrery")              # glass and coil: + 1 gem to repair
SILK_KINDS = ("ganglion", "lattice", "mindseye", "mirrorhands", "memory", "vigil")   # neural: + 1 neural silk
# kinds that make nothing and answer a persistent need all the same (ANSWERS: its name in the bottleneck's memory).  STORES:
# what a kind keeps - another is wanted when that lies full ("room:<stock>": 0 up to ROOM_FROM of its cap, 1 at the cap) and
# never when the hive is short of it: a wall of bays makes no plate.  The Shunt is wanted where ways stand (ways.need)
ROOM_FROM = 0.75
STORES = {"stacks": ("plates", "silk", "resin", "clotsilk"), "decanter": ("haem", "ichor", "serum", "gel")}
ANSWERS = dict({k: tuple("room:" + r for r in rs) for k, rs in STORES.items()}, shunt=("ways",))
CHORES = {
    # the ChoreSpecs of growth's jobs (ECONOMY 6.1's shape; WP-23's chore index evaluates "when" and calls fn through
    # chores.do, which takes the needs first: needs_of(job, dev)); every kind of a v2 hive carries repair and regrow
    "repair": {"job": "repair", "caste": ("wright",), "when": [["dev.fault", "==", True]], "w": 1.3,
               "dur": DUR["repair"], "anim": "work", "needs": NEEDS["repair"], "fn": "repair",
               "unseen_h": UNSEEN_H["repair"], "claim": "dev", "ttl": 60.0},
    "regrow": {"job": "regrow", "caste": ("wright",), "when": [["dev.broken", "==", True]], "w": 1.2,
               "dur": DUR["regrow"], "anim": "work", "needs": NEEDS["regrow"], "fn": "regrow_start",
               "unseen_h": UNSEEN_H["regrow"], "claim": "dev", "ttl": 60.0},
    "grow": {"job": "grow", "caste": ("wright",), "when": None, "w": 1.1, "dur": DUR["grow"], "anim": "work",
             "needs": {}, "fn": "grow_start", "unseen_h": UNSEEN_H["grow"], "claim": "hive:grow", "ttl": 60.0},
    "wall": {"job": "wall", "caste": ("wright",), "when": None, "w": 0.6, "dur": DUR["wall"], "anim": "work",
             "needs": NEEDS["wall"], "fn": "wall", "unseen_h": UNSEEN_H["wall"], "claim": "hive:wall", "ttl": 60.0},
    "apply": {"job": "apply", "caste": ("wright",), "when": None, "w": 1.0, "dur": DUR["apply"], "anim": "work",
              "needs": NEEDS["apply"], "fn": "upgrade", "unseen_h": UNSEEN_H["apply"], "claim": "hive:apply",
              "ttl": 60.0},
}
ORDINAL = (None, "a second", "a third", "a fourth", "a fifth", "a sixth")    # (the first: "a" or "an")


# ====================================================================== small helpers
def _fin(v, d=0.0):
    if isinstance(v, bool):
        return d
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return v if math.isfinite(v) else d


def _clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


def _v2(hive):
    return ECO.is_v2(hive) and not hive.get("dead")


def _g(hive):
    """eco["growth"] with every key this module keeps (an older or a junk record healed in place, once a record: the
    module keeps the shapes it wrote)."""
    eco = hive["eco"]
    g = eco.get("growth")
    if isinstance(g, dict) and _HEALED.get(id(g)) is g:
        return g
    if not isinstance(g, dict):
        g = eco["growth"] = {}
    for k in ("queue", "up", "walls", "flaws"):
        if not isinstance(g.get(k), list):
            g[k] = []
    g["queue"] = [e for e in g["queue"] if isinstance(e, dict) and isinstance(e.get("slot"), str)][:QUEUE_MAX]
    for e in g["queue"]:
        e["gr"] = _clamp(_fin(e.get("gr"), 0.0))
        e["w_s"] = max(0.0, _fin(e.get("w_s"), 0.0))
        for k in ("t", "paid_t", "t0", "gr_t"):
            if e.get(k) is not None and _time(e.get(k)) is None:
                e[k] = None
    g["up"] = [e for e in g["up"] if isinstance(e, dict) and e.get("dev")][:1]
    g["walls"] = [w for w in g["walls"] if isinstance(w, dict) and _cell(w.get("cell")) is not None][-WALLS_MAX:]
    g["ev"] = sorted({d for d in _ev_list(g)})
    if not isinstance(g.get("need"), dict):
        g["need"] = {}
    for k in ("wear_t", "need_t", "plan_t"):
        if k in g and _time(g[k]) is None:
            g.pop(k, None)                          # (a junk clock: started again)
    g.setdefault("plan", None)
    if len(_HEALED) > 512:
        _HEALED.clear()
    _HEALED[id(g)] = g
    return g


def _time(v):
    """A clock time read back from a record: a finite number, else None."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return float(v)


def _dec(hive):
    dec = hive["eco"].get("decline")
    if not isinstance(dec, dict):
        dec = hive["eco"]["decline"] = {}
    if not (isinstance(dec.get("dark_t"), list) and len(dec["dark_t"]) == 3):
        dec["dark_t"] = [0.0, 0.0, 0.0]
    for k in ("idle_t", "low_t", "nocrew_t", "heart_t"):
        dec[k] = max(0.0, _fin(dec.get(k), 0.0))
    dec.setdefault("dormant", False)
    return dec


def _cell(c):
    try:
        x, y, z = (int(v) for v in c)
        return [x, y, z]
    except (TypeError, ValueError):
        return None


def _stat(hive, key, n=1):
    s = hive["eco"].setdefault("stats", {}).setdefault("growth", {})
    s[key] = int(s.get(key, 0) or 0) + n


def _log(H, hive, text):
    try:
        H.log(text, hive.get("id"))
    except Exception:
        pass


def _hname(hive, cap=False):
    """The hive's name as a sentence reads it (cap: at its start)."""
    n = str(hive.get("name") or "the hive")
    return n[:1].upper() + n[1:] if cap else n


def _kname(kind):
    r = K.SPECS.get(kind)
    return r["name"] if r is not None else str(kind)


def _kinds():
    from . import devices as D
    return D.KINDS


def _hall_title(key):
    try:
        from .hive2 import ROOM_TITLES
        t = ROOM_TITLES.get(key)
        if t:
            return t[:1].lower() + t[1:] if t.startswith("The ") else t
    except Exception:
        pass
    return "the %s" % str(key or "hall").replace("_", " ")


def _deck_of(hive, pos):
    """0 the surface, 1-3 the decks below - by height alone (route.deck_of: layout.md 20.1)."""
    try:
        from . import route as RT
        return RT.deck_of(hive, pos)
    except Exception:
        return 1


def _view(H, hive):
    """Where the player is, for the sight rule: (x, z, deck) or None (no player: every place is unseen)."""
    try:
        p = H.s.player.pos
        return (float(p[0]), float(p[2]), _deck_of(hive, p))
    except Exception:
        return None


def _seen(hive, pv, pos):
    """The player sees this place: within UNSEEN_R of it, horizontally, and on its deck (ECONOMY 6.1)."""
    if pv is None or pos is None:
        return False
    try:
        dx, dz = float(pos[0]) + 0.5 - pv[0], float(pos[2]) + 0.5 - pv[1]
    except (TypeError, ValueError, IndexError):
        return False
    if dx * dx + dz * dz > UNSEEN_R * UNSEEN_R:
        return False
    return _deck_of(hive, pos) == pv[2]


def _wrights(H, hive):
    try:
        return sorted(H.units_of(hive, "wright"))
    except Exception:
        return []


def _fx(H, msg, pos):
    """An effect for the browsers that can see it (integration 3.5: within FX_R of the player)."""
    try:
        p = H.s.player.pos
        if (pos[0] - p[0]) ** 2 + (pos[2] - p[2]) ** 2 > FX_R * FX_R:
            return
        H.s.app.broadcast(msg)
    except Exception:
        errors.report("the Hollow: a growth effect")


def _touch(H, dev, now=True):
    try:
        H.devices.touch(dev, now=now)
    except Exception:
        pass


def _people_cells(H):
    """The cells someone stands in now (feet and head: the player and everyone in the world)."""
    out = set()
    try:
        bodies = [H.s.player.pos] + [n.pos for n in H.s.npcs.active.values()]
    except Exception:
        bodies = []
    for p in bodies:
        try:
            x, y, z = int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2]))
        except (TypeError, ValueError, IndexError):
            continue
        out.add((x, y, z))
        out.add((x, y + 1, z))
    return out


def _clear(H, cells):
    """Nobody stands in any of these cells (a block is never put on a person)."""
    who = _people_cells(H)
    return not any(tuple(c) in who for c in cells if c is not None)


# ---------------------------------------------------------------------- materials (all or nothing)
def _free(hive, res):
    """What a non-care hand may take of a stock: above its reserve, nothing while a care debt stands (as logistics'
    _free reads it)."""
    if _fin((hive["eco"].get("debt") or {}).get(res), 0.0) > 0:
        return 0.0
    return max(0.0, ECO.stock_of(hive, res) - ECO.reserve_of(hive, res))


def _whole(hive, res):
    return int(math.floor(_free(hive, res) + 1e-9))


def needs_of(job, dev=None):
    """The materials a chore takes (R6): repair 1 clot-silk + 1 chitin plate (+ 1 gem for the glass and coil kinds, + 1
    neural silk for the neural kinds), regrow 1 bloom + 2 clot-silk, wall 1 plate, apply (an upgrade) 1 design + 1
    plate, grow nothing (paid when queued)."""
    need = dict(NEEDS.get(job) or {})
    kind = (dev or {}).get("kind")
    if job == "repair" and kind in GEM_KINDS:
        need["gems"] = need.get("gems", 0) + 1
    if job == "repair" and kind in SILK_KINDS:
        need["silk"] = need.get("silk", 0) + 1
    return need


def _afford(hive, need):
    for res, n in need.items():
        if res == "core":
            if _whole(hive, "gems") + _whole(hive, "geodes") < n:
                return False
        elif _whole(hive, res) < n:
            return False
    return True


def _pay(hive, need, why):
    """Take every material at once (call _afford first): through the vault-read API, so the Vault Hall's mirror and the
    stones' mix follow (logistics.take)."""
    from . import logistics as LG
    for res, n in need.items():
        if n <= 0:
            continue
        if res == "core":
            got = LG.take(hive, "gems", n, why)
            if got < n:
                LG.take(hive, "geodes", n - got, why)
        else:
            LG.take(hive, res, n, why)


# ====================================================================== the beat
def step(H, hive, dtc, now):
    """One beat of a v2 hive's repair, growth and decline over the clock seconds since the last (dtc, at most a game
    day; never twice over the same time: eco["growth"]["wear_t"]).  Nothing for a v1 hive or a dormant one."""
    if not isinstance(hive, dict) or hive.get("gen") != 2 or not _v2(hive):
        return None
    now = _fin(now, 0.0)
    dtc = _clamp(_fin(dtc, 0.0), 0.0, GAME_DAY)
    g = _g(hive)
    dec = _dec(hive)
    t0 = now - dtc
    wt = _time(g.get("wear_t"))
    if wt is not None and t0 < wt <= now:
        t0 = wt                                     # (the time already worked is not worked again)
    g["wear_t"] = round(now, 3)
    if now - t0 <= 1e-9:
        return None
    if dec.get("failing") is not None:
        # (a failing hive: its crew dead, its women walking out - nothing else of growth's runs in it)
        _guard("a failing hive", hive, _failing_step, H, hive, now, dec)
        return None
    if _time(g.get("since")) is None or g["since"] > now:
        g["since"] = round(t0, 3)                   # (growth keeps this hive's time from here: nothing before it)
    ctx = _ctx(H, hive, t0, now)
    _guard("the devices' wear and repair", hive, _devices_step, ctx)
    _guard("walls", hive, _walls_step, ctx)
    if g.get("can", True):
        _guard("the bottleneck's memory", hive, _sample_needs, H, hive, now)
    pt = _time(g.get("plan_t"))
    if pt is None:
        g["plan_t"] = round(now, 1)                 # (the first plan a game day after the first beat: needs remembered)
    elif now - pt >= PLAN_EVERY:
        g["plan_t"] = round(now, 1)
        _guard("the plan", hive, plan, H, hive, now)
    _guard("the growth queue", hive, _queue_step, ctx)
    _guard("upgrades", hive, _upgrade_step, ctx)
    _guard("decline", hive, _decline_step, ctx, dec)
    return None


def _ctx(H, hive, t0, now):
    wrs = _wrights(H, hive)
    return {"H": H, "hive": hive, "t0": t0, "now": now, "pv": _view(H, hive), "wr": wrs[0] if wrs else None,
            "rhythm": ECO.level(hive, "rhythm"), "dark": _dark_decks(hive), "since": _time(hive["eco"]["growth"].get(
                "since"))}


def flush(H, hive, now=None):
    """Every device of the hive brought up to now (its wear and its chores to the moment, nothing else of the beat):
    for a reader that wants the whole hive at once, and the tests (as background.flush)."""
    if not isinstance(hive, dict) or hive.get("gen") != 2 or not _v2(hive):
        return
    now = _fin(now, _now(H))
    _g(hive)
    ctx = _ctx(H, hive, now, now)
    _devices_step(ctx, list((hive.get("devices") or {}).values()))


def _guard(what, hive, fn, *args):
    try:
        return fn(*args)
    except Exception:
        errors.report("the Hollow (growth): %s" % what, who=(hive or {}).get("id"))
        return None


def _dark_decks(hive):
    """The deck indices (0..2) failed for a game day or more (economy's dark_t, ECONOMY 3.4)."""
    dt = ((hive.get("eco") or {}).get("decline") or {}).get("dark_t") or ()
    return {i for i, v in enumerate(list(dt)[:3]) if _fin(v, 0.0) >= DARK_DAY_H}


def _activity(dev):
    """0..1: how much the device works - its share of places held, or a fixture at its work (economy.V1_ACTIVE: the
    skin vat while a face grows, a rest niche while one mends; any other fixture while it runs)."""
    occ = dev.get("occ") or ()
    n = len(occ) if isinstance(occ, list) else 0
    if n:
        return sum(1 for o in occ if o) / float(n)
    fn = getattr(ECO, "V1_ACTIVE", {}).get(dev.get("kind"))
    if fn is not None:
        try:
            return _clamp(_fin(fn(dev), 0.0))
        except Exception:
            return 0.0
    return 1.0 if ECO.running(dev) else 0.0


def _rate(ctx, dev):
    """Wear a game hour (3.1): (0.3 + 0.7 x activity) x (1 + 0.5 x (1 - rhythm)) / (WEAR_DAYS x 24), x2 on a deck
    failed for a game day."""
    return _rate_f(dev, 1.0 + 0.5 * (1.0 - ctx["rhythm"]), ctx["dark"])


def _rate_f(dev, rhythm_f, dark):
    occ = dev.get("occ")
    if type(occ) is list and occ:
        act = sum(1 for o in occ if o) / float(len(occ))
    else:
        act = _activity(dev)
    r = (WEAR_IDLE + (1.0 - WEAR_IDLE) * act) * rhythm_f * _PER_GH
    if dark and K.deck_index(dev) in dark:
        r *= DARK_WEAR
    return r


def _opened(dev, job, t):
    """The clock time the device's chore opened (dev["ch_t"][job]), set to t the first time it is asked."""
    ch = dev.get("ch_t")
    if not isinstance(ch, dict):
        ch = dev["ch_t"] = {}
    v = ch.get(job)
    if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v):
        ch[job] = v = round(t, 3)
    return float(v)


def _closed(dev, job):
    ch = dev.get("ch_t")
    if isinstance(ch, dict):
        ch.pop(job, None)
        if not ch:
            dev.pop("ch_t", None)


def _slice(hive, dtc, g):
    """The devices this beat looks at (as background.cursor slices them): ceil(N x dtc / GROW_FULL) in the stable
    order of their ids from the hive's growth cursor - every device at least every GROW_FULL clock s, all of them at a
    beat that long or longer (every far and remote beat, every one-day step)."""
    devs = hive.get("devices") or {}
    key = (len(devs), id(devs))
    o = _ORD.get(hive.get("id"))
    if o is None or o[0] != key or o[2] is not devs:
        o = _ORD[hive.get("id")] = (key, sorted(devs), devs)
        if len(_ORD) > 256:
            _ORD.clear()
            _ORD[hive.get("id")] = o
    ids = o[1]
    n = len(ids)
    if n == 0:
        return []
    k = n if dtc >= GROW_FULL else min(n, int(math.ceil(n * dtc / GROW_FULL)))
    if k >= n:
        g["cur"] = 0
        return ids
    c = int(_fin(g.get("cur"), 0)) % n
    g["cur"] = (c + k) % n
    return ids[c:c + k] + (ids[:c + k - n] if c + k > n else [])


def _ev_list(g):
    """The ids of the devices bearing an event (g["ev"]: faulted, broken or regrowing, or a flaw waiting)."""
    v = g.get("ev")
    return [d for d in v if isinstance(d, str)] if isinstance(v, list) else []


def _devices_step(ctx, devs=None):
    """The beat's devices - a slice (_slice) and every device bearing an event (g["ev"]: faulted, broken, regrowing or
    a flaw waiting - few), each over its own time since growth last looked at it (dev["gt"]) - and their events in time
    order across them (one queue): wear runs until a device faults (or a design's flaw surfaces); an unseen fault is
    repaired UNSEEN_H after it opened when a Wright and the materials are there, else it breaks BREAK_DAYS after the
    fault; an unseen broken device is regrown (started UNSEEN_H after it broke, done REGROW_DAYS later) and runs new
    from that moment.  The slices find a device's fault within GROW_FULL of its moment, before its repair can come due
    (an hour later); from then on it is in the queue every beat - so the materials go to whichever chore came due first,
    whatever the beats' lengths.  devs: only these (a device grown this beat)."""
    hive, t0, now = ctx["hive"], ctx["t0"], ctx["now"]
    allv = hive.get("devices") or {}
    g = hive["eco"]["growth"]
    if devs is None:
        ids = _slice(hive, now - t0, g)
        evs = [d for d in _ev_list(g) if d in allv]
        if evs:
            have = set(ids)
            ids = ids + [d for d in evs if d not in have]
    else:
        ids = [d["id"] for d in devs]
    heap, clock = [], {}
    ctx.setdefault("blocked", set())
    rhythm_f = 1.0 + 0.5 * (1.0 - ctx["rhythm"])
    dark = ctx["dark"]
    for did in ids:
        dev = allv.get(did)
        if not isinstance(dev, dict):
            continue
        lt = dev.get("gt")
        if type(lt) is not float or not lt <= now:
            lt = _time(lt)
            if lt is None or lt > now:
                # (looked at for the first time: from its making, or from when growth began keeping the hive's time)
                since = ctx.get("since")
                since = t0 if since is None else since
                lt = min(now, max(since, _fin(dev.get("t"), since)))
        if not (dev.get("broken") or dev.get("fault") or dev.get("flaw")):
            # (the fast path: in working order and no event in its time - most devices, most beats)
            r = _rate_f(dev, rhythm_f, dark)
            w = dev.get("wear")
            w = w if type(w) is float and 0.0 <= w <= 1.0 else _clamp(_fin(w, 0.0))
            if w + r * (now - lt) / GAME_HOUR < 1.0 - EPS:
                if now > lt:
                    dev["wear"] = round(w + r * (now - lt) / GAME_HOUR, 9)
                dev["gt"] = now
                continue
            if ECO.row(dev.get("kind")) is None:
                continue
        elif ECO.row(dev.get("kind")) is None:
            continue
        clock[did] = lt
        ev = _next(ctx, dev, lt)
        if ev is not None and ev[0] <= now + EPS:
            heapq.heappush(heap, (min(ev[0], now), did, ev[1]))   # (one event a device at a time: (time, id) orders)
        else:
            _accrue(ctx, dev, lt, now)
            dev["gt"] = now
    n = 0
    while heap and n < 4 * len(ids) + 8:
        n += 1
        te, did, what = heapq.heappop(heap)
        dev = allv.get(did)
        if not isinstance(dev, dict):
            continue
        try:
            _accrue(ctx, dev, clock[did], te)
            clock[did] = te
            _apply(ctx, dev, what, te)
            ev = _next(ctx, dev, te)
        except Exception:
            errors.report("the Hollow (growth): a device's wear and repair", who=did)
            dev["gt"] = now
            continue
        if ev is not None and ev[0] <= now + EPS:
            heapq.heappush(heap, (min(max(ev[0], te), now), did, ev[1]))
        else:
            _accrue(ctx, dev, te, now)
            dev["gt"] = now
    for did in clock:                               # (a regrowth's progress on its tile, as the beat ends)
        dev = allv.get(did)
        rg = dev.get("regrow") if isinstance(dev, dict) else None
        if isinstance(rg, dict) and _time(rg.get("t0")) is not None:
            _show_gr(ctx["H"], dev, (now - _time(rg["t0"])) / (REGROW_DAYS * GAME_DAY))
    was = set(_ev_list(g))                          # (who bears an event now: looked at every beat until it is sound)
    ev = set(was)
    for did in ids:
        dev = allv.get(did)
        if isinstance(dev, dict) and (dev.get("fault") or dev.get("broken") or dev.get("flaw")):
            ev.add(did)
        else:
            ev.discard(did)
    ev = {d for d in ev if d in allv}
    if ev != was or not isinstance(g.get("ev"), list):
        g["ev"] = sorted(ev)


def _next(ctx, dev, t):
    """The device's next event from its time t: (time, what) - "fault" (wear through, or a flaw due), "repair" (the
    unseen hand, before the break), "break", "regrow" (the unseen hand starts it), "renew" (a regrowth done) - or
    None.  A chore the beat found it could not do (no materials, someone in the way) waits for the next beat."""
    did = dev.get("id")
    blocked = ctx["blocked"]
    if dev.get("broken"):
        bt = _time(dev.get("broken_t"))
        if bt is None:
            dev["broken_t"] = bt = round(t, 3)  # (broken by its anchor, v1's way: from the time it was found)
        rg = dev.get("regrow")
        if isinstance(rg, dict) and _time(rg.get("t0")) is not None:
            if (did, "renew") in blocked:
                return None
            return (max(t, _time(rg["t0"]) + REGROW_DAYS * GAME_DAY), "renew")
        if (did, "regrow") in blocked or not _unseen_hand(ctx, dev.get("a")):
            return None
        return (max(t, _opened(dev, "regrow", bt) + UNSEEN_H["regrow"] * GAME_HOUR), "regrow")
    if dev.get("fault"):
        ft = _time(dev.get("fault_t"))
        if ft is None:
            dev["fault_t"] = ft = round(t, 3)
        brk = max(t, ft + BREAK_DAYS * GAME_DAY)
        if (did, "repair") not in blocked and _unseen_hand(ctx, dev.get("a")):
            at = max(t, _opened(dev, "repair", ft) + UNSEEN_H["repair"] * GAME_HOUR)
            if at < brk:
                return (at, "repair")
        return (brk, "break")
    r = _rate(ctx, dev)
    w = _clamp(_fin(dev.get("wear"), 0.0))
    cross = t + (1.0 - w) / r * GAME_HOUR if r > 0 else float("inf")
    fl = dev.get("flaw")
    ft = _time(fl.get("t")) if isinstance(fl, dict) else None
    if ft is not None and ft <= cross:
        return (max(t, ft), "flaw")
    return (max(t, cross), "fault") if cross != float("inf") else None


def _accrue(ctx, dev, a, b):
    """A device in working order wears from a to b (clock s)."""
    if b <= a or dev.get("broken") or dev.get("fault"):
        return
    w = _clamp(_fin(dev.get("wear"), 0.0) + _rate(ctx, dev) * (b - a) / GAME_HOUR)
    dev["wear"] = round(w, 9)


def _apply(ctx, dev, what, t):
    """One event of the device's (see _next)."""
    H, hive = ctx["H"], ctx["hive"]
    did = dev.get("id")
    if what == "flaw":
        _fault(H, hive, dev, t, flaw=True)
    elif what == "fault":
        if _fin(dev.get("wear"), 0.0) >= 1.0 - 1e-6:
            dev["wear"] = 1.0
            _fault(H, hive, dev, t)
    elif what == "repair":
        need = needs_of("repair", dev)
        if _afford(hive, need):
            _pay(hive, need, "repair")
            repair(H, hive, dev, ctx["wr"], when=t)
        else:
            ctx["blocked"].add((did, "repair"))
    elif what == "break":
        _break(H, hive, dev, t, "neglect")
    elif what == "regrow":
        need = needs_of("regrow", dev)
        if _afford(hive, need):
            _pay(hive, need, "regrow")
            regrow_start(H, hive, dev, ctx["wr"], when=t)
        else:
            ctx["blocked"].add((did, "regrow"))
    elif what == "renew":
        if not _renew(ctx, dev, t):
            ctx["blocked"].add((did, "renew"))


def _unseen_hand(ctx, pos):
    """The hive's own hand may do a chore at pos now: out of the player's sight and a Wright in the hive."""
    return ctx["wr"] is not None and not _seen(ctx["hive"], ctx["pv"], pos)


def _show_gr(H, dev, gr):
    """A regrowth's progress on the tile (st.gr, N-7), pushed when it crosses a 0.05 step."""
    if not isinstance(dev.get("st"), dict):
        dev["st"] = {}
    st = dev["st"]
    gr = round(_clamp(gr), 3)
    old = _fin(st.get("gr"), -1.0)
    st["gr"] = gr
    if int(old / 0.05 + 1e-9) != int(gr / 0.05 + 1e-9):
        _touch(H, dev, now=False)


# ---------------------------------------------------------------------- faults, repairs, breaks, regrowth (3.1)
def _fault(H, hive, dev, t, flaw=False):
    """Worn through, or a flawed design's fault surfacing: output halved (economy.mult x0.5), shown on the tile
    (st.fault, published from the record) and a Wright's repair chore open."""
    dev["fault"] = True
    dev["fault_t"] = round(t, 3)
    _opened(dev, "repair", t)
    fl = dev.pop("flaw", None) if flaw else None
    if isinstance(fl, dict) and fl.get("by"):
        notes = hive.setdefault("notes", {})
        nn = notes.get(fl["by"])
        if not isinstance(nn, dict):
            nn = notes[fl["by"]] = {}
        nn["flaw"] = int(_fin(nn.get("flaw"), 0.0)) + 1     # (the device's history names her design: 5.11)
    _stat(hive, "faults")
    _touch(H, dev)
    _log(H, hive, "%s's %s faulted: %s." % (_hname(hive, True), _kname(dev.get("kind")),
                                            "a flaw in its design came through" if fl else "worn past use"))


def repair(H, hive, dev, by=None, now=None, when=None):
    """The repair chore's effect (R6: chores.do takes needs_of("repair", dev) first; growth's unseen path pays the
    same): the fault cleared, the wear back to 0.  True when there was a fault to mend."""
    if not isinstance(dev, dict) or not dev.get("fault") or dev.get("broken"):
        return False
    t = _fin(when, _fin(now, _now(H)))
    dev["fault"] = False
    dev.pop("fault_t", None)
    dev["wear"] = 0.0
    dev["rep_t"] = round(t, 3)
    dev["gt"] = round(t, 3)                         # (it wears again from now)
    _closed(dev, "repair")
    _stat(hive, "repairs")
    _touch(H, dev)
    _log(H, hive, "A Wright mended %s's %s." % (_hname(hive), _kname(dev.get("kind"))))
    return True


def _now(H):
    try:
        return float(H.now())
    except Exception:
        return 0.0


def _break(H, hive, dev, t, why):
    """A fault left BREAK_DAYS (or the anchor broken, v1): the device broken and off; every woman in it let go and
    placed at once (never left alone in a broken machine); the regrow chore open."""
    _rehome(H, hive, dev, t)
    dev["broken"] = True
    dev["broken_t"] = round(t, 3)
    dev["on"] = False
    dev["fault"] = False
    dev.pop("fault_t", None)
    _closed(dev, "repair")
    _opened(dev, "regrow", t)
    _stat(hive, "breaks")
    _touch(H, dev)
    _log(H, hive, "%s's %s broke: %s." % (_hname(hive, True), _kname(dev.get("kind")),
                                          "a fault left two days" if why == "neglect" else why))


def _dest_kinds(kind, failing):
    """Where a woman goes from a broken device: recovery when she is failing; else her own kind elsewhere, then a store
    (never a recovery kind she does not need)."""
    if failing:
        return K.mend_kinds(2) or K.recovery_for(None, 2)
    return (kind,) + tuple(k for k in K.store_kinds(2) if k != kind)


def _dest(H, hive, kinds, avoid, nid):
    """A free place (dev, slot) of the first of `kinds` that has one: usable, not faulted or broken, not on a dark
    deck, the slot free and not reserved for anyone else."""
    from . import background as BG
    failed = ((hive.get("eco") or {}).get("power") or {}).get("failed") or (False, False, False)
    for kind in kinds:
        for dev in sorted((hive.get("devices") or {}).values(), key=lambda d: d.get("id", "")):
            if dev.get("kind") != kind or dev is avoid or dev.get("broken") or dev.get("fault"):
                continue
            if not ECO.usable(dev):
                continue
            d = K.deck_index(dev)
            if 0 <= d < len(failed) and failed[d]:
                continue
            slot = BG.free_slot(dev, nid)
            if slot is not None:
                return dev, slot
    return None, None


def _rehome(H, hive, dev, t):
    """Every woman in a device that breaks: let go (why "gone", v1's) and placed - out of the world at once into a free
    place or a pen, in the world by a Keeper's order (prio 3, why "broken")."""
    mgr = H.s.npcs
    try:
        occupants = list(H.devices.occupants(dev))
    except Exception:
        occupants = [(i, o) for i, o in enumerate(dev.get("occ") or ()) if o]
    for slot, nid in occupants:
        sm = mgr.index.get(nid) or {}
        kinds = _dest_kinds(dev.get("kind"), bool(sm.get("failing")))
        to, to_slot = _dest(H, hive, kinds, dev, nid)
        n = mgr.active.get(nid)
        try:
            if n is not None:
                H.devices.release(n, "gone")
                orders = hive.setdefault("orders", [])
                orders[:] = [o for o in orders if not (isinstance(o, dict) and o.get("id") == nid)]
                orders.append({"id": nid, "to": to["id"] if to is not None else "pen", "why": "broken",
                               "t": round(t, 1), "prio": 3})
                continue
            H.devices.release_record(nid, "gone")
            if to is not None and H.devices.put_record(nid, to["id"], to_slot, by=hive.get("cantor"),
                                                       how="keeper") is None:
                continue
            pen = H.pen_for(hive)
            if pen is not None:
                H.pen_put_record(hive, pen, nid)
        except Exception:
            errors.report("the Hollow (growth): a woman out of a broken device", who=nid)


def regrow_start(H, hive, dev, by=None, now=None, when=None):
    """The regrow chore's effect (R6: bloom 1 + clot-silk 2 taken first): the broken device starts to regrow -
    REGROW_DAYS of work in it from now (st.gr 0 -> 1).  True when it started (a broken device not regrowing already)."""
    if not isinstance(dev, dict) or not dev.get("broken") or isinstance(dev.get("regrow"), dict):
        return False
    t = _fin(when, _fin(now, _now(H)))
    dev["regrow"] = {"t0": round(t, 3), "by": by}
    _closed(dev, "regrow")
    _show_gr(H, dev, 0.0)
    _touch(H, dev)
    _stat(hive, "regrowths")
    _log(H, hive, "A Wright packed bloom and clot-silk into the broken %s of %s: it regrows." %
         (_kname(dev.get("kind")).lower(), _hname(hive)))
    return True


def _anchor(H, hive, dev):
    """The anchor block's write for a regrown device: the plan's own block and meta (its spec's first part), else the
    kind's block facing as the record does.  None: no block for the kind."""
    kind = dev.get("kind")
    bid = B.HOLLOW_DEVICE.get(kind)
    a = _cell(dev.get("a"))
    if bid is None or a is None:
        return None
    from . import stamp as ST
    rot = int(hive.get("rot", 0) or 0) & 3
    meta = None
    plan = (getattr(H, "plans", None) or {}).get(hive.get("id")) if hasattr(H, "plans") else None
    if isinstance(plan, dict):
        try:
            from . import hive_gen2 as G2
            sid = str(dev.get("id", "")).split(":", 1)[-1]
            spec = next((s for s in G2.specs_of(plan) if s.get("id") == sid), None)
            if spec and spec.get("parts"):
                meta = ST.world_meta(bid, int(spec["parts"][0][4]), rot)
        except Exception:
            meta = None
    if meta is None:
        meta = ST.world_meta(bid, (int(dev.get("f", 0) or 0) - rot) & 3, rot)
    return {"cell": a, "bid": bid, "meta": int(meta), "tile": None}


def _renew(ctx, dev, t):
    """The regrowth done: the device new from t (broken False, on, wear 0, its upgrades and flaw gone, its tile state
    fresh), its anchor put back where it is missing (manager.place_blocks: a tracked write now, or queued for its
    chunk), index_hive refreshed, the hollow_grow effect.  False while someone stands where the anchor goes."""
    H, hive = ctx["H"], ctx["hive"]
    wr = _anchor(H, hive, dev)
    if wr is not None and not _clear(H, [wr["cell"]]):
        return False
    rg = dev.pop("regrow", None) or {}
    by = rg.get("by") or ctx["wr"]
    for k in ("broken", "broken_t", "fault", "fault_t", "flaw", "jam", "ch_t"):
        dev.pop(k, None)
    dev["broken"] = False
    dev["fault"] = False
    dev["on"] = True
    dev["wear"] = 0.0
    dev["up"] = 0
    dev["t"] = round(t, 3)
    dev["gt"] = round(t, 3)
    dev["proc"] = {}
    k = _kinds().get(dev.get("kind"))
    try:
        dev["st"] = k.st0(dev) if k is not None else {}
    except Exception:
        dev["st"] = {}
    if wr is not None and hasattr(H, "place_blocks"):
        try:
            H.place_blocks(hive, [wr], by)
        except Exception:
            errors.report("the Hollow (growth): a regrown anchor", who=dev.get("id"))
    try:
        H.devices.index_hive(hive)
    except Exception:
        pass
    _touch(H, dev)
    _stat(hive, "regrown")
    a = dev.get("a") or [hive.get("x", 0), hive.get("y", 0), hive.get("z", 0)]
    _fx(H, {"t": "fx", "kind": "hollow_grow", "pos": [a[0] + 0.5, a[1] + 0.5, a[2] + 0.5], "k": dev.get("kind"),
            "dev": dev.get("id"), "regrow": True}, a)
    _log(H, hive, "The %s of %s has regrown: its husk cracked open." % (_kname(dev.get("kind")).lower(), _hname(hive)))
    return True


# ---------------------------------------------------------------------- walls (3.1, G-19)
def on_block_broken(H, x, y, z, bid, meta, tile=None, cause=None, hive=None):
    """A block of a v2 hive broken (the manager's on_block_broken hands it here): remembered as a wall to mend
    ({"cell", "bid", "meta", "t"} in eco["growth"]["walls"], at most WALLS_MAX, the oldest forgotten) - a seal-door's
    other half with it.  Device anchors are the devices' (broken -> regrowth); the hive's own edits are not walls.
    True when remembered."""
    try:
        bid = int(bid)
    except (TypeError, ValueError):
        return False
    if bid in B.DEVICE_KIND or bid not in B.HOLLOW_BLOCKS:
        return False
    if isinstance(cause, (tuple, list)) and cause and cause[0] == "hollow":
        return False
    if hive is None:
        try:
            hive = H.hive_at((x, y, z), pad=8.0)
        except Exception:
            hive = None
    if not isinstance(hive, dict) or hive.get("gen") != 2 or not _v2(hive):
        return False
    g = _g(hive)
    t = round(_now(H), 1)
    cells = [([int(x), int(y), int(z)], int(meta or 0))]
    if B.SHAPE[bid] == "door":
        m = int(meta or 0)
        cells.append(([int(x), int(y) - 1 if m & 16 else int(y) + 1, int(z)], m ^ 16))
    have = {tuple(w["cell"]) for w in g["walls"]}
    for c, m in cells:
        if tuple(c) not in have:
            g["walls"].append({"cell": c, "bid": bid, "meta": m, "t": t})
    del g["walls"][:max(0, len(g["walls"]) - WALLS_MAX)]
    return True


def _walls_step(ctx):
    """The walls the hive mends itself, unseen: the oldest first, UNSEEN_H after each broke, a plate each, where
    nobody stands and nothing else was put since."""
    H, hive, now = ctx["H"], ctx["hive"], ctx["now"]
    g = hive["eco"]["growth"]
    n = 0
    for w in list(g["walls"]):
        if n >= WALLS_BEAT:
            break
        if _fin(w.get("t"), now) + UNSEEN_H["wall"] * GAME_HOUR > now or not _unseen_hand(ctx, w["cell"]):
            continue
        if not _afford(hive, needs_of("wall")):
            break
        if _mend(H, hive, w, ctx["wr"]):
            _pay(hive, needs_of("wall"), "wall")
            n += 1


def _mend(H, hive, w, by):
    """One wall put back (manager.place_blocks): False while someone stands in it; dropped when its chunk is loaded and
    something else stands there now."""
    g = hive["eco"]["growth"]
    cell = _cell(w.get("cell"))
    if cell is None or not _clear(H, [cell]):
        return False
    world = getattr(getattr(H, "s", None), "world", None)
    chunks = getattr(world, "chunks", None)
    if isinstance(chunks, dict) and (cell[0] >> 4, cell[2] >> 4) in chunks:
        have = world.get(*cell)
        if have not in (0, None) and have != int(w["bid"]) and B.SOLID[have]:
            g["walls"][:] = [x for x in g["walls"] if x is not w]
            return False
    if not hasattr(H, "place_blocks"):
        return False
    H.place_blocks(hive, [{"cell": cell, "bid": int(w["bid"]), "meta": int(w.get("meta", 0) or 0), "tile": None}], by)
    g["walls"][:] = [x for x in g["walls"] if x is not w]
    if B.SHAPE[int(w["bid"])] == "door":
        try:
            from . import route as RT
            RT.doors_changed(H, hive)
        except Exception:
            pass
    _stat(hive, "walls")
    return True


def wall(H, hive, dev=None, by=None, now=None):
    """The wall chore's effect (G-19: hosted on the nexus, claim hive:wall; chores.do takes the plate first): the oldest
    wall in the list put back.  True when one was."""
    if not _v2(hive):
        return False
    g = _g(hive)
    for w in list(g["walls"]):
        if _mend(H, hive, w, by):
            _log(H, hive, "A Wright mended a wall of %s." % _hname(hive))
            return True
    return False


# ---------------------------------------------------------------------- the bottleneck's memory and the plan (3.2, 3.3)
def _answered(hive):
    """The needs the ledger's vector has no word for (it says what the hive is short of): how little room is left for what
    a kind of STORES keeps, and the ways that stand with goods on them - each while the hive may grow the kind that
    answers it."""
    out = {}
    for kind, stocks in STORES.items():
        if K.live(kind):
            for res in stocks:
                cap = ECO.cap_of(hive, res)
                full = ECO.stock_of(hive, res) / cap if cap > 0 else 0.0
                out["room:" + res] = round(_clamp((full - ROOM_FROM) / (1.0 - ROOM_FROM)), 4)
    if K.live("shunt"):
        try:                                        # (by its name: a tree may not have the living ways yet)
            WAYS = importlib.import_module(__package__ + ".ways")
        except ImportError:
            return out
        out["ways"] = WAYS.need(hive)
    return out


def _sample_needs(H, hive, now):
    """The need vector (economy.needs, and _answered's) folded into an exponential mean of NEED_TAU - closed form in the
    time since the last sample, taken at most once in NEED_EVERY."""
    g = hive["eco"]["growth"]
    last = _time(g.get("need_t"))
    if last is not None and 0.0 <= now - last < NEED_EVERY:
        return
    nv = dict(ECO.needs(H, hive), **_answered(hive))
    mem = g["need"]
    if last is None or not mem:
        g["need"] = {k: round(_clamp(_fin(v)), 4) for k, v in nv.items()}
    else:
        a = 1.0 - math.exp(-max(0.0, now - last) / NEED_TAU)
        for k in set(mem) | set(nv):
            m = _clamp(_fin(mem.get(k), 0.0))
            mem[k] = round(m + (_clamp(_fin(nv.get(k), 0.0)) - m) * a, 4)
    g["need_t"] = round(now, 1)


def _makes(kind):
    mk = K.field(kind, "makes", 2) or {}
    return [r for r in mk if not str(r).startswith("_")]


def _need_for(mem, res, deck):
    """The remembered need of a resource the kind makes: a deck's own for heat, nerve and calm (at the alcove's
    deck)."""
    if res in ("heat", "nerve", "calm"):
        return _fin(mem.get("%s:%d" % (res, max(1, min(3, int(deck or 1))))), 0.0)
    return _fin(mem.get(res), 0.0)


def _score(hive, kind, deck):
    """The persistent bottleneck a kind would answer (3.2): the mean remembered need of what it makes (of what it answers,
    for a kind of ANSWERS), x1.5 when the hive's doctrine wants it."""
    res = _makes(kind) or ANSWERS.get(kind)
    if not res:
        return 0.0
    mem = hive["eco"]["growth"]["need"]
    s = sum(_need_for(mem, r, deck) for r in res) / len(res)
    wants = (K.field(kind, "doctrine", 2) or {}).get("wants") or {}
    if _fin(wants.get(hive.get("doctrine")), 1.0) > 1.0:
        s *= 1.5
    return s


def _cost(hive, design):
    """A growth's materials: 3 bloom, 6 plates, 2 silk, a core (a gem or a geode) and a design - without a design the
    hive's own plan, x1.5 plates and silk."""
    if design:
        return dict(GROW_COST, designs=1)
    c = dict(GROW_COST)
    c["plates"] = int(math.ceil(c["plates"] * PLAN_X))
    c["silk"] = int(math.ceil(c["silk"] * PLAN_X))
    return c


def _holds(hive, cost):
    """The hive can hold what a growth costs (each stock's cap at least the amount): a growth it can never pay for is no
    plan."""
    for res, n in cost.items():
        if res == "core":
            if max(ECO.cap_of(hive, "gems"), ECO.cap_of(hive, "geodes")) < n:
                return False
        elif ECO.cap_of(hive, res) < n:
            return False
    return True


def _growable(kind):
    """A kind a hive may grow: live (plan 0.4), a device kind of the game with its block (manager.grow_device's own
    test)."""
    return K.live(kind) and kind in _kinds() and B.HOLLOW_DEVICE.get(kind) is not None


def _plan_meta(H, hive):
    plans = getattr(H, "plans", None)
    p = plans.get(hive.get("id")) if isinstance(plans, dict) else None
    return p if isinstance(p, dict) else None


def _built(hive, kind):
    return sum(1 for d in (hive.get("devices") or {}).values() if d.get("kind") == kind)


def _nth(hive, kind):
    """'a second', 'a third' ... for the next device of a kind (those built and those already queued counted)."""
    q = (hive["eco"].get("growth") or {}).get("queue") or ()
    n = _built(hive, kind) + sum(1 for e in q if isinstance(e, dict) and e.get("kind") == kind)
    if n == 0:
        return "an" if _kname(kind)[:1].lower() in "aeiou" else "a"
    return ORDINAL[n] if n < len(ORDINAL) else "another"


def _grown_of(hive, kind):
    """The devices of a kind grown here and those of it queued to grow (CAP_GROW counts both: a growth queued is one
    the hive has committed to)."""
    q = ((hive.get("eco") or {}).get("growth") or {}).get("queue") or ()
    return (sum(1 for x in hive.get("grown") or () if isinstance(x, dict) and x.get("kind") == kind) +
            sum(1 for e in q if isinstance(e, dict) and e.get("kind") == kind))


def plan(H, hive, now=None):
    """What grows next (3.2; the Cantor's daily plan): the alcove and kind with the highest persistent bottleneck -
    live kinds an alcove can take, fewer than CAP_GROW grown or queued of the kind, the hive under its cap - with a
    design in stock any such kind (the design names it), without one only kinds the hive has built already (its own
    plan, x1.5 plates and silk); queued while the hive can hold the materials and the queue has room.  When the
    bottleneck's kind cannot grow and a design waits, the device of that kind with the most use is upgraded instead
    (3.3).  Unpaid entries older than STALE_DAYS are planned again.  Returns the new queue entry or upgrade, or None."""
    if not _v2(hive):
        return None
    now = _fin(now, _now(H))
    g = _g(hive)
    g["queue"] = [e for e in g["queue"] if e.get("paid") or now - _fin(e.get("t"), now) < STALE_DAYS * GAME_DAY]
    pm = _plan_meta(H, hive)
    g["can"] = _plannable(hive, pm)                 # (the bottleneck's memory is kept only while a plan could follow)
    design = _whole(hive, "designs") >= 1
    best = None                                     # (score, kind order, alcove id, kind, alcove)
    queued = {e["slot"] for e in g["queue"]}
    room = len(hive.get("grown") or ()) + len(g["queue"]) < CAP.get(hive.get("size"), CAP["medium"])
    for al in (pm or {}).get("alcoves") or ():
        if al.get("id") in queued:
            continue
        spec = al.get("spec")
        kinds = [spec.get("kind")] if isinstance(spec, dict) else list(al.get("kinds") or ())
        for kind in kinds:
            if not _growable(kind) or _grown_of(hive, kind) >= CAP_GROW:
                continue
            if not design and not _built(hive, kind):
                continue
            s = _score(hive, kind, al.get("deck"))
            key = (-s, K.BLOCK_ORDER.index(kind), str(al.get("id")))
            if best is None or key < best[0]:
                best = (key, kind, al, s)
    top = _bottleneck_kind(hive)
    if best is not None and best[3] >= BOTTLENECK and room and len(g["queue"]) < QUEUE_MAX and \
            (top is None or best[3] >= top[0] - 1e-9 or not design):
        kind, al, s = best[1], best[2], best[3]
        if not _holds(hive, _cost(hive, design or False)) and not _holds(hive, _cost(hive, True)):
            g["plan"] = {"what": "wait", "kind": kind, "slot": al["id"], "t": round(now, 1), "score": round(s, 3),
                         "text": "next: %s %s - when the bloom can be held" % (_nth(hive, kind), _kname(kind))}
            return None
        nth = _nth(hive, kind)
        e = {"slot": al["id"], "kind": kind, "t": round(now, 1), "paid": False, "paid_t": None, "t0": None, "gr": 0.0,
             "gr_t": None, "by": None, "design": bool(design), "flaw": None}
        g["queue"].append(e)
        g["plan"] = {"what": "grow", "kind": kind, "slot": al["id"], "hall": al.get("hall"), "deck": al.get("deck"),
                     "t": round(now, 1), "score": round(s, 3),
                     "text": "next: %s %s, %s" % (nth, _kname(kind), _hall_title(al.get("hall")))}
        _log(H, hive, "%s plans %s %s in %s." % (_hname(hive, True), nth, _kname(kind), _hall_title(al.get("hall"))))
        return e
    if design and top is not None and top[0] >= BOTTLENECK and not g["up"]:
        dev = _most_used(hive, top[1])
        if dev is not None:
            u = {"dev": dev["id"], "kind": dev["kind"], "t": round(now, 1), "by": None}
            g["up"].append(u)
            g["plan"] = {"what": "upgrade", "kind": dev["kind"], "dev": dev["id"], "t": round(now, 1),
                         "score": round(top[0], 3), "text": "next: the %s upgraded" % _kname(dev["kind"]).lower()}
            return u
    return None


def _plannable(hive, pm):
    """Could a plan follow at all: a design waits (an upgrade, a named growth), or the hive is under its cap, can hold
    a growth's materials and has a free alcove of a kind it may grow."""
    if _whole(hive, "designs") >= 1:
        return True
    g = hive["eco"]["growth"]
    if len(hive.get("grown") or ()) + len(g["queue"]) >= CAP.get(hive.get("size"), CAP["medium"]):
        return False
    if not (_holds(hive, _cost(hive, False)) or _holds(hive, _cost(hive, True))):
        return False
    for al in (pm or {}).get("alcoves") or ():
        spec = al.get("spec")
        for kind in ([spec.get("kind")] if isinstance(spec, dict) else list(al.get("kinds") or ())):
            if _growable(kind) and _grown_of(hive, kind) < CAP_GROW and _built(hive, kind):
                return True
    return False


def _bottleneck_kind(hive):
    """(score, kind) of the built live kind answering the highest persistent bottleneck, or None - of the kinds that make
    something: this is what an upgrade is given to, and it lifts what a device makes (a store or a Shunt gains nothing)."""
    best = None
    for kind in sorted({d.get("kind") for d in (hive.get("devices") or {}).values() if d.get("kind")}):
        if not K.live(kind) or not _makes(kind):
            continue
        decks = [d.get("deck") for d in (hive.get("devices") or {}).values() if d.get("kind") == kind]
        s = max(_score(hive, kind, dk) for dk in decks) if decks else 0.0
        if best is None or s > best[0] + 1e-12:
            best = (s, kind)
    return best


def _most_used(hive, kind):
    """The device of a kind with the most use (its output count, then the places held), still upgradable and sound."""
    cands = [d for d in (hive.get("devices") or {}).values() if d.get("kind") == kind and not d.get("broken")
             and not d.get("fault") and int(_fin(d.get("up"), 0)) < UP_MAX]
    if not cands:
        return None
    return max(cands, key=lambda d: (_fin(d.get("out"), 0.0), sum(1 for o in d.get("occ") or () if o),
                                     str(d.get("id"))))


# ---------------------------------------------------------------------- the growth queue (3.2)
def _alcove(pm, slot):
    return next((a for a in (pm or {}).get("alcoves") or () if a.get("id") == slot), None)


def _alcove_world(hive, pm, al):
    """The alcove's anchor in the world (stamp.transform), and every cell its device's parts will fill."""
    from . import stamp as ST
    to_world, _rot = ST.transform(hive, pm)
    a = list(to_world(*al["a"]))
    spec = al.get("spec")
    parts = spec.get("parts") if isinstance(spec, dict) else None
    cells = [list(to_world(int(p[0]), int(p[1]), int(p[2]))) for p in parts or ()] or [a]
    return a, cells


def _queue_step(ctx):
    """Every queued growth: paid when all its materials are there (taken at once); started by a Wright's grow chore -
    the hive's own hand UNSEEN_H after it was paid when the alcove is out of sight; its work (gr) running while the
    hive has a Wright, GROW_DAYS to the end, the browsers told on 0.05 steps (manager.send_bud); at 1 the device
    grown (manager.grow_device), the hollow_grow effect, the entry gone."""
    H, hive, now = ctx["H"], ctx["hive"], ctx["now"]
    g = hive["eco"]["growth"]
    pm = _plan_meta(H, hive)
    for e in list(g["queue"]):
        al = _alcove(pm, e["slot"])
        if pm is not None and al is None:
            g["queue"].remove(e)                    # (grown already, some other way - or no such slot: a junk entry)
            continue
        if not e.get("paid"):
            design = _whole(hive, "designs") >= 1
            if not design and not _built(hive, e.get("kind")):
                e["short"] = True
                continue                            # (a design named a kind the hive has not built: it waits for one)
            cost = _cost(hive, design)
            if not _afford(hive, cost):
                e["short"] = True
                continue
            _pay(hive, cost, "growth")
            # (found short at an earlier look: what it waited for came within this beat - when, the beat cannot tell -
            # so it is paid at the beat's end, never before the materials were there; else from when it was queued)
            paid = now if e.pop("short", False) else max(ctx["t0"], min(now, _fin(e.get("t"), ctx["t0"])))
            e["paid"], e["paid_t"], e["design"] = True, round(paid, 3), design
            if design:
                e["flaw"] = _take_flaw(hive, now)
            _stat(hive, "paid")
        if e.get("t0") is None:
            if al is None:
                continue
            a, _cells = _alcove_world(hive, pm, al)
            due = _fin(e.get("paid_t"), now) + UNSEEN_H["grow"] * GAME_HOUR
            if due > now or not _unseen_hand(ctx, a):
                continue
            grow_start(H, hive, None, ctx["wr"], slot=e["slot"], when=max(due, ctx["t0"]))
        if ctx["wr"] is not None:
            since = max(_fin(e.get("gr_t"), _fin(e["t0"])), _fin(e["t0"]), ctx["t0"])
            e["w_s"] = round(max(0.0, _fin(e.get("w_s"), 0.0)) + max(0.0, now - since), 3)
            e["gr_t"] = round(now, 3)
        e["gr"] = round(min(1.0, _fin(e.get("w_s"), 0.0) / (GROW_DAYS * GAME_DAY)), 6)
        if hasattr(H, "send_bud"):
            try:
                H.send_bud(hive, e["slot"], min(1.0, e["gr"]))
            except Exception:
                errors.report("the Hollow (growth): a bud message", who=hive.get("id"))
        if _fin(e.get("w_s"), 0.0) >= GROW_DAYS * GAME_DAY - EPS and al is not None:
            _grow_now(ctx, e, al, pm)


def grow_start(H, hive, dev=None, by=None, now=None, slot=None, when=None):
    """The grow chore's effect (a Wright at the alcove; R6 hosts it on the Root Bloom): the first paid growth not
    started (or the one at `slot`) starts its GROW_DAYS of work.  True when one started."""
    if not _v2(hive):
        return False
    g = _g(hive)
    t = _fin(when, _fin(now, _now(H)))
    for e in g["queue"]:
        if not e.get("paid") or e.get("t0") is not None or (slot is not None and e["slot"] != slot):
            continue
        e["t0"] = round(t, 3)
        e["gr_t"] = round(t, 3)
        e["w_s"] = 0.0
        e["by"] = by
        _log(H, hive, "A chitin burl starts to thicken over an alcove of %s, where %s %s grows." % (
            _hname(hive), "a" if _built(hive, e["kind"]) == 0 else "another", _kname(e["kind"])))
        return True
    return False


def _grow_now(ctx, e, al, pm):
    """A growth done: the device made (manager.grow_device: the record, the blocks through place_blocks, the tile) once
    nobody stands where its parts go; its flaw, if its design carried one, on the new record; the husk cracks open."""
    H, hive, now = ctx["H"], ctx["hive"], ctx["now"]
    g = hive["eco"]["growth"]
    a, cells = _alcove_world(hive, pm, al)
    if not _clear(H, cells) or not hasattr(H, "grow_device"):
        return False
    done = _fin(e.get("gr_t"), now) - (_fin(e.get("w_s"), 0.0) - GROW_DAYS * GAME_DAY)
    dev = H.grow_device(hive, e["slot"], e.get("kind"), by=e.get("by") or ctx["wr"])
    if dev is None:
        if any(isinstance(x, dict) and x.get("slot") == e["slot"] for x in hive.get("grown") or ()):
            g["queue"][:] = [x for x in g["queue"] if x is not e]
        return False
    g["queue"][:] = [x for x in g["queue"] if x is not e]
    dev["t"] = round(min(now, max(ctx["t0"], done)), 3)
    dev["gt"] = dev["t"]
    dev.setdefault("wear", 0.0)
    fl = e.get("flaw")
    if isinstance(fl, dict) and fl.get("by"):
        dev["flaw"] = _flaw_at(fl, dev["t"])
    if dev["t"] < now:
        _devices_step(dict(ctx, t0=dev["t"]), [dev])     # (the new device's own share of the beat: from its making)
    _stat(hive, "grown")
    _fx(H, {"t": "fx", "kind": "hollow_grow", "pos": [a[0] + 0.5, a[1] + 0.5, a[2] + 0.5], "k": dev.get("kind"),
            "dev": dev.get("id"), "regrow": False}, a)
    _log(H, hive, "The husk over an alcove of %s cracked open on a new %s." % (_hname(hive), _kname(dev.get("kind"))))
    return True


def _take_flaw(hive, now):
    """The flaw a spent design carries (a designer's spoiled design: eco["growth"]["flaws"], oldest first): {"by": her,
    "d": U(2, 5) game days} - the device built or upgraded from it faults that long after it is (3.3).  None for a sound
    design (none spoiled waiting)."""
    g = _g(hive)
    while g["flaws"]:
        f = g["flaws"].pop(0)
        if isinstance(f, dict) and f.get("by"):
            rng = random.Random(hash64(int(_fin(hive.get("seed"), 0)), "growth:flaw", str(f.get("by")), int(now)))
            return {"by": f["by"], "d": round(rng.uniform(*FLAW_DAYS), 4)}
    return None


def _flaw_at(fl, t):
    """A spent design's flaw as the record it leaves on its device: {"t": due, "by": her}."""
    return {"t": round(t + _fin(fl.get("d"), FLAW_DAYS[0]) * GAME_DAY, 1), "by": fl["by"]}


# ---------------------------------------------------------------------- upgrades (3.3)
def upgrade(H, hive, dev, by=None, now=None):
    """The apply chore's effect on an upgrade (R6: designs 1 + plates 1 taken first): dev["up"] + 1 (at most UP_MAX:
    output x1.1 each, economy.mult); a spoiled design leaves its flaw on the device.  True when upgraded."""
    if not _v2(hive) or not isinstance(dev, dict) or dev.get("broken") or int(_fin(dev.get("up"), 0)) >= UP_MAX:
        return False
    t = _fin(now, _now(H))
    g = _g(hive)
    dev["up"] = int(_fin(dev.get("up"), 0)) + 1
    fl = _take_flaw(hive, t)
    if fl is not None:
        dev["flaw"] = _flaw_at(fl, t)
    g["up"] = [u for u in g["up"] if u.get("dev") != dev.get("id")]
    _stat(hive, "upgrades")
    _touch(H, dev)
    _log(H, hive, "A Wright worked a design into %s's %s." % (_hname(hive), _kname(dev.get("kind"))))
    return True


def _upgrade_step(ctx):
    """A planned upgrade done by the hive's own hand, unseen, UNSEEN_H after it was planned (the design and the plate
    taken at once)."""
    H, hive, now = ctx["H"], ctx["hive"], ctx["now"]
    g = hive["eco"]["growth"]
    for u in list(g["up"]):
        dev = (hive.get("devices") or {}).get(u.get("dev"))
        if dev is None or dev.get("broken") or int(_fin(dev.get("up"), 0)) >= UP_MAX:
            g["up"].remove(u)
            continue
        if _fin(u.get("t"), now) + UNSEEN_H["apply"] * GAME_HOUR > now or not _unseen_hand(ctx, dev.get("a")):
            continue
        need = needs_of("apply", dev)
        if not _afford(hive, need):
            continue
        _pay(hive, need, "upgrade")
        at = max(ctx["t0"], _fin(u.get("t"), ctx["t0"]) + UNSEEN_H["apply"] * GAME_HOUR)
        upgrade(H, hive, dev, ctx["wr"], now=at)


# ---------------------------------------------------------------------- decline and dormancy (3.4)
def _working(dev):
    """A device at work for the idle rule: someone in it, or a fixture at its work (the skin vat's face, a rest niche
    mending one of the hive's own) - a fixture that only serves captives (a vine) is not work for nobody."""
    if any(dev.get("occ") or ()):
        return True
    fn = getattr(ECO, "V1_ACTIVE", {}).get(dev.get("kind"))
    try:
        return bool(fn is not None and _fin(fn(dev), 0.0) > 0 and ECO.running(dev))
    except Exception:
        return False


def _decline_step(ctx, dec):
    """The decline the hive's shortfalls add up to (3.4) - the flags other modules read (hungry: the takings speed up;
    stumble: a Heart left empty a game day; leaderless: no Cantor and no Keeper to succeed it) - and dormancy: no units
    an hour after its crew was seen, or no captives and nothing at work for IDLE_DAYS."""
    H, hive, now = ctx["H"], ctx["hive"], ctx["now"]
    last = _time(dec.get("t"))
    if last is not None and 0.0 <= now - last < DECLINE_EVERY:
        return
    since = last if last is not None and ctx["t0"] - GAME_DAY <= last <= now else ctx["t0"]
    h = (now - since) / GAME_HOUR
    dec["t"] = round(now, 3)
    try:
        units = H.units_of(hive)
    except Exception:
        units = []
    try:
        caps = H.captives_of(hive)
    except Exception:
        caps = list(hive.get("captives") or ())
    if units:
        dec["crew"] = True
    dec["nocrew_t"] = round(dec["nocrew_t"] + h, 4) if (dec.get("crew") and not units) else 0.0
    devs = list((hive.get("devices") or {}).values())
    idle = bool(dec.get("crew")) and not caps and not any(_working(d) for d in devs)
    dec["idle_t"] = round(dec["idle_t"] + h, 4) if idle else 0.0
    try:
        capacity = int(H.capacity_of(hive))
    except Exception:
        capacity = 0
    low = capacity > 0 and len(caps) < LOW_FRAC * capacity
    dec["low_t"] = round(dec["low_t"] + h, 4) if low else 0.0
    dec["hungry"] = dec["low_t"] >= LOW_DAYS * 24.0
    hearts = [d for d in devs if d.get("kind") == "inmost"]
    empty = bool(hearts) and not any(any(d.get("occ") or ()) for d in hearts)
    dec["heart_t"] = round(dec["heart_t"] + h, 4) if empty else 0.0
    dec["stumble"] = dec["heart_t"] >= HEART_DAY_H
    try:
        keepers = H.units_of(hive, "keeper")
    except Exception:
        keepers = []
    cantor = hive.get("cantor")
    try:
        alive = bool(cantor) and bool((H.s.npcs.index.get(cantor) or {}).get("alive"))
    except Exception:
        alive = bool(cantor)
    dec["leaderless"] = bool(dec.get("crew")) and not alive and not keepers
    why = None
    if dec["nocrew_t"] >= NOCREW_H:
        why = "no units"
    elif dec["idle_t"] >= IDLE_DAYS * 24.0:
        why = "no captives and nothing at work"
    if why is not None:
        _go_dormant(H, hive, now, why)


def _women(H, hive):
    """The living women the hive still counts as its own (its captives)."""
    try:
        return list(H.captives_of(hive))
    except Exception:
        return list(hive.get("captives") or ())


def _go_dormant(H, hive, now, why):
    """The hive goes dormant (3.4).  With nobody of its own left in it, it falls silent at once (_silent).  Holding
    women, it fails first (_fail): it lets go of every one of them, its seal-doors fall open and each walks out (the
    captive mind's way to the gate in the world, _walk_out's out of it); it falls silent once the last has gone - a
    hive whose beat no longer runs never keeps a woman inside it."""
    if _women(H, hive):
        _fail(H, hive, now, why)
    else:
        _silent(H, hive, now, why)


def _fail(H, hive, now, why):
    """The crew is gone: the hive fails.  Its machines stop (devices off; dec["off"] remembers which were on, should a
    crew come back: _stir), the work it had planned is dropped (no Wright to do it)
    and so are its Keepers' orders (no Keeper), every woman it holds is let go of whatever held her
    (_let_go_all: a device, a gallery stand, a cord, a crown, a pen) and its seal-doors fall from their frames
    (_unseal).  The women are loose in it now - it is alive but crewless (dec["failing"]) until the last of them has
    walked out."""
    dec = _dec(hive)
    dec["failing"] = round(now, 1)
    dec["why"] = why
    dec["out"] = {}
    g = _g(hive)
    g["queue"] = []
    g["up"] = []
    _no_orders(hive)
    dec["off"] = []
    for did, dev in (hive.get("devices") or {}).items():
        if dev.get("on", True) and not dev.get("broken"):
            dec["off"].append(did)
        dev["on"] = False
        _touch(H, dev)
    _log(H, hive, "%s falters: its crew is dead, its machines go still and let go of everyone they held, and its "
                  "seal-doors sag and fall from their frames." % _hname(hive, True))
    _let_go_all(H, hive, now)
    _unseal(H, hive)
    hive["alarm"] = 0.0


def _failing_step(H, hive, now, dec):
    """A beat of a failing hive: nothing in it is worked, grown or mended any more.  Its Keepers' orders are dropped
    again and anyone put back in its holds is let go again (the old beat's Cantor and background still run without a
    crew), every seal-door a chunk brings into the world falls, its women leave it (_walk_out: free out of its walls;
    out of the world, walked out) and it raises no alarm (nobody is left to raise one).  When none of its women is left
    it falls silent; if its crew is somehow back, it stirs again (_stir)."""
    try:
        units = H.units_of(hive)
    except Exception:
        units = []
    if units:
        _stir(H, hive, now, dec)
        return
    _no_orders(hive)
    _let_go_all(H, hive, now, recheck=True)
    _unseal(H, hive)
    _walk_out(H, hive, now, dec)
    hive["alarm"] = 0.0
    if not _women(H, hive):
        _silent(H, hive, now, dec.get("why") or "no units")


def _silent(H, hive, now, why):
    """The hive falls silent: hive["dead"] = True (the beat skips it from now on), its devices off, its queue empty, its
    marker greyed on the map.  Only ever with none of its women left in it (_go_dormant, _failing_step)."""
    for dev in (hive.get("devices") or {}).values():
        dev["on"] = False
        _touch(H, dev)
    dec = _dec(hive)
    dec["dormant"] = True
    dec["dormant_t"] = round(now, 1)
    dec["why"] = why
    dec.pop("failing", None)
    dec.pop("out", None)
    dec.pop("led", None)
    dec.pop("off", None)
    _no_orders(hive)
    hive["dead"] = True
    hive["eco"]["growth"]["queue"] = []
    _log(H, hive, "%s fell silent: dormant (%s)." % (_hname(hive, True), why))
    try:
        H.broadcast_hives()
    except Exception:
        pass


def _stir(H, hive, now, dec):
    """Units of the hive alive again in a failing hive (none is ever revived by the game; an admin's): it is no longer
    failing - the machines its fall stopped run again (dec["off"]: one that was off before it stays off, one broken
    meanwhile waits for its regrowth), the doors it let fall are walls to mend (its Wrights put them back, G-19), its
    women stay loose (its Keepers' to find)."""
    ctx = _ctx(H, hive, now, now)
    devs = hive.get("devices") or {}
    for dev in devs.values():
        # (the time it stood still wore it as a machine standing still, and no hand was there to mend it: growth's
        # clock goes on from now)
        lt = _time(dev.get("gt"))
        if lt is not None:
            _accrue(ctx, dev, lt, now)
        dev["gt"] = now
    for did in dec.pop("off", None) or []:
        dev = devs.get(did)
        if isinstance(dev, dict) and not dev.get("broken"):
            dev["on"] = True
            _touch(H, dev)
    fell = dec.pop("fell", None) or []
    dec.pop("failing", None)
    dec.pop("out", None)
    dec.pop("led", None)
    dec["nocrew_t"] = 0.0
    for st in (hive.get("doors") or {}).values():
        if isinstance(st, dict) and st.pop("fell", None):
            st.pop("slack", None)
    g = _g(hive)
    have = {tuple(w["cell"]) for w in g["walls"]}
    for f in fell:
        c = _cell((f or {}).get("cell"))
        if c is not None and tuple(c) not in have:
            g["walls"].append({"cell": c, "bid": B.bid("hollow_door"), "meta": int(_fin(f.get("meta"), 0)),
                               "t": round(now, 1)})
    del g["walls"][:max(0, len(g["walls"]) - WALLS_MAX)]
    _log(H, hive, "%s stirs again: its crew is back." % _hname(hive, True))


def _let_go_all(H, hive, now, recheck=False):
    """Every woman of a failing hive let go of whatever holds her - in the world and out of it (recheck: a beat's
    check - everyone in the world, and out of it only one the index shows held again, put back by something of the
    old beat that still runs without a crew: the v1 Cantor's staffing, a Keeper's order made before the crew died): a
    device (release "power": its machines went dead), a gallery stand (the stands' own
    release, "gone"), a cord (tether_off "holder_dead": the cord falls slack), a crown (crown_off "power": no chord, it
    goes slack) and a pen (its door has fallen: out of the world she steps out of it).  Each stays the hive's loose
    captive (taken, stage "loose") until she is out of it: the captive mind takes her to the gate through its fallen
    doors (the router reads her hive from her record) and _walk_out frees her once she is out of its walls - out of the
    world, it walks her out."""
    mgr = H.s.npcs
    disp = getattr(H.s, "displays", None)
    from . import holds as HOLDS
    for nid in list(hive.get("captives") or ()):
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive"):
            continue
        n = mgr.active.get(nid)
        if n is None and recheck and not _held_again(sm):
            continue
        try:
            if n is not None:
                if n.d.get("ahold"):
                    H.devices.release(n, "power")
                if n.d.get("display") and disp is not None:
                    disp.release(n, "gone")
                if n.d.get("tether"):
                    HOLDS.tether_off(H, n, "holder_dead")
                if n.d.get("crown"):
                    HOLDS.crown_off(H, n, "power")
                _unpen(hive, nid)
                _loose(n.d, sm)
                continue
            rec = mgr.load_record(nid) or {}
            if rec.get("ahold"):
                H.devices.release_record(nid, "power")
            if rec.get("display") and disp is not None:
                disp.release_record(nid, "gone")
            rec = mgr.load_record(nid)
            if not isinstance(rec, dict):
                continue
            if rec.get("crown"):
                HOLDS.crown_off_record(H, rec, "power")
            rec.pop("tether", None)                 # (a cord out of the world: its holder is dead - escaped's way)
            pen = _unpen(hive, nid)
            out = _cell((pen or {}).get("outside"))
            if out is not None:
                pos = [out[0] + 0.5, out[1] + 0.01, out[2] + 0.5]       # (out of the world: out of its fallen door)
                rec["pos"] = pos
                sm["pos"] = list(pos)
                sm["pos_valid"] = True
            _loose(rec, sm)
            mgr._write(rec)
        except Exception:
            errors.report("the Hollow (growth): a woman let go by a failing hive", who=nid)


def _held_again(sm):
    """Out of the world, does the index show her held (a device, a pen, a stand - not loose) or pinned?"""
    tk = sm.get("taken")
    return bool(sm.get("pinned")) or (isinstance(tk, dict) and tk.get("stage") not in (None, "loose"))


def _no_orders(hive, nid=None):
    """A failing hive's Keepers' orders are dropped - nobody is left to carry them out (the old beat's background
    would otherwise do it out of the world: put a woman back into a device, a free one too) - all, or only hers."""
    orders = hive.get("orders")
    if isinstance(orders, list):
        orders[:] = [o for o in orders if nid is not None and not (isinstance(o, dict) and o.get("id") == nid)]


def _unpen(hive, nid):
    """She is in no pen of the hive any more (its door has fallen): the pen she was in, or None."""
    was = None
    for p in hive.get("pens") or ():
        occ = p.get("occ")
        if isinstance(occ, list) and nid in occ:
            occ.remove(nid)
            was = p
    return was


def _loose(d, sm):
    """Her abduction record (and the index's): loose in the hive - no device, stand or pen holds her."""
    for rec in (d, sm):
        tk = rec.get("taken") if isinstance(rec, dict) else None
        if not isinstance(tk, dict):
            continue
        tk = dict(tk)
        tk["stage"] = "loose"
        for k in ("dev", "slot", "stand", "pen"):
            tk.pop(k, None)
        rec["taken"] = tk
    if isinstance(sm, dict):
        sm.pop("pinned", None)


def _door_cells(hive):
    """Every cell of the hive's seal-doors (both halves): the gate's, the pens', the halls' sap doors
    (hive["a"]["doors"], its gate doors and its pens' doors: the lower halves recorded, the upper over each)."""
    a = hive.get("a") or {}
    out = []
    seen = set()
    lows = [c for d in a.get("doors") or () if isinstance(d, dict) for c in d.get("cells") or ()]
    lows += list(a.get("gate_doors") or ())
    lows += [p.get("door") for p in hive.get("pens") or () if isinstance(p, dict)]
    for c in lows:
        c = _cell(c)
        if c is None:
            continue
        for cc in ((c[0], c[1], c[2]), (c[0], c[1] + 1, c[2])):
            if cc not in seen:
                seen.add(cc)
                out.append(cc)
    return out


def _unseal(H, hive):
    """The failing hive's seal-doors fall from their frames - the gate's, the pens' and the halls' - wherever their
    chunks are in the world (a chunk loaded later: the next beat's; out of the world nobody walks through them).
    Through manager.place_blocks, a tracked write the hive itself answers for, so a chunk is saved with its doors gone.
    Each door's state is slack from then on (the warden leaves it be; a captive may force a sap door still standing in
    a chunk not in the world) and the routes are planned afresh.  Returns the number of door blocks that fell."""
    w = getattr(getattr(H, "s", None), "world", None)
    chunks = getattr(w, "chunks", None)
    if w is None or not isinstance(chunks, dict) or not hasattr(H, "place_blocks"):
        return 0
    door = B.bid("hollow_door")
    dec = _dec(hive)
    fell = dec.get("fell")
    if not isinstance(fell, list):
        fell = dec["fell"] = []
    writes = []
    for (x, y, z) in _door_cells(hive):
        if (x >> 4, z >> 4) not in chunks:
            continue
        try:
            if w.get(x, y, z) != door:
                continue
            meta = int(w.get_meta(x, y, z) or 0)
        except Exception:
            continue
        writes.append({"cell": [x, y, z], "bid": 0, "meta": 0, "tile": None})
        if len(fell) < 4 * WALLS_MAX:
            fell.append({"cell": [x, y, z], "meta": meta | B.DOOR_LOCKED})
    state = hive.setdefault("doors", {}) if isinstance(hive.get("doors", {}), dict) else None
    if state is not None:
        for d in (hive.get("a") or {}).get("doors") or ():
            did = (d or {}).get("id")
            if did:
                st = state.get(did) if isinstance(state.get(did), dict) else {}
                if not st.get("slack"):
                    st["slack"] = True
                    st["fell"] = True
                state[did] = st
    if not writes:
        return 0
    try:
        H.place_blocks(hive, writes, hive.get("id"))
    except Exception:
        errors.report("the Hollow (growth): a failing hive's seal-doors", who=hive.get("id"))
        return 0
    try:
        from . import route as RT
        RT.doors_changed(H, hive)
    except Exception:
        pass
    return len(writes)


WALK_OUT = {"key": True, "slack_ok": True, "capsule": False}    # (every door of a failing hive is open to her: walking)


def _out_spot(H, hive):
    """Where a woman walking out of a failing hive stands once out of it - always a place a body can stand: before its
    gate, clear of its walls (the router's gate spot) where its land is in the world and she can stand there, else the
    ground nearest it (nav.nearest_ground); out of the world (nothing to stand on known there) the gate's own outside,
    a floor of the hive's plan (before the gate: never up in the air nor in the ground); else south of the compound."""
    w = getattr(getattr(H, "s", None), "world", None)
    p = None
    try:
        from . import route as RT
        p = RT.gate_spot(H, hive)
    except Exception:
        p = None
    if p and w is not None and isinstance(getattr(w, "chunks", None), dict):
        try:
            from ..ai import nav as NAV
            x, y, z = (int(math.floor(float(v))) for v in p)
            if (x >> 4, z >> 4) in w.chunks:
                ok = NAV.node_ok(w, x, y, z)
                if ok and ok[1] >= NAV.STAND_H:
                    return [x + 0.5, float(ok[0]) + 0.02, z + 0.5]
                c = NAV.nearest_ground(w, float(p[0]), float(p[2]), y_ref=y, radius=8)
                if c is not None:
                    sy = NAV.surface(w, c[0], c[1], c[2])
                    q = [c[0] + 0.5, float(sy if sy is not None else c[1]) + 0.02, c[2] + 0.5]
                    if not _within(H, hive, q):
                        return q
        except Exception:
            errors.report("the Hollow (growth): the ground before a failing hive's gate", who=hive.get("id"))
    a = hive.get("a") or {}
    c = _cell(a.get("gate_out"))
    if c is None:
        if p:
            return [float(p[0]), float(p[1]), float(p[2])]
        c = [int(hive.get("x", 0)), int(hive.get("y", 64)) + 1, int(hive.get("z", 0)) - int(hive.get("half", 34)) - 4]
    return [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5]


def _walk_s(H, hive, frm, to):
    """The clock seconds of a walk out of a failing hive from frm to to: the router's legs at a walking pace through its
    fallen doors, else (no plan, no way found) one and a half times the way there, a climb counted three times."""
    try:
        from . import route as RT
        t = RT.route_time(H, hive, frm, [int(math.floor(v)) for v in to], who=WALK_OUT)
        if t is not None and math.isfinite(t) and t > 0:
            return float(t)
    except Exception:
        pass
    try:
        hd = math.hypot(float(to[0]) - float(frm[0]), float(to[2]) - float(frm[2]))
        dy = abs(float(to[1]) - float(frm[1]))
    except (TypeError, ValueError, IndexError):
        hd, dy = 60.0, 20.0
    return (1.5 * hd + 3.0 * dy) / 1.35


def _within(H, hive, pos):
    """Is pos within the hive's walls (H.inside with the captive mind's pad: its compound or a hall on any deck)?  In
    doubt - no position, no answer - within."""
    if not isinstance(pos, (list, tuple)) or len(pos) != 3:
        return True
    try:
        return bool(H.inside(hive, pos, 3.0))
    except Exception:
        return True


def _walk_out(H, hive, now, dec):
    """The women of a failing hive leave it.  Out of its walls - on her own feet in the world, or set down there - she
    is free at once (H.escaped "dormant": the band off her wrist, the town watch told she is on her way home): nobody of
    the hive is left to bring her back, so its 140 m is no longer the measure.  In the world inside its walls she walks
    (the captive mind's way to the gate through its fallen doors).  Out of the world she walks out the way ECONOMY 9.4
    walks anyone out of it - her walk takes its legs' time (_walk_s) from where she is to before the gate, and then she
    stands there, free; one who comes into the world first walks on in it, one who leaves it again starts afresh from
    where she is."""
    mgr = H.s.npcs
    out = dec.get("out")
    if not isinstance(out, dict):
        out = dec["out"] = {}
    spot = None
    women = _women(H, hive)
    for nid in women:
        n = mgr.active.get(nid)
        if n is not None:
            out.pop(nid, None)
            if not _within(H, hive, n.pos):
                _set_free(H, hive, nid)
            else:
                _from_pen(H, hive, n, now, dec)
            continue
        sm = mgr.index.get(nid) or {}
        pos = sm.get("pos") if sm.get("pos_valid") else None
        if isinstance(pos, (list, tuple)) and len(pos) == 3 and not _within(H, hive, pos):
            _set_free(H, hive, nid)                   # (set down out of its walls, or carried off far from it)
            out.pop(nid, None)
            continue
        eta = _time(out.get(nid))
        if eta is None:
            spot = spot or _out_spot(H, hive)
            frm = pos if isinstance(pos, (list, tuple)) and len(pos) == 3 else [hive.get("x", 0), hive.get("y", 64),
                                                                               hive.get("z", 0)]
            out[nid] = round(now + _walk_s(H, hive, frm, spot), 1)
            continue
        if now + EPS < eta:
            continue
        spot = spot or _out_spot(H, hive)
        try:
            _walked_out(H, hive, nid, spot)
        except Exception:
            errors.report("the Hollow (growth): a woman walking out of a failing hive", who=nid)
        out.pop(nid, None)
    for nid in list(out):
        if nid not in women:
            out.pop(nid, None)
    led = dec.get("led")
    if isinstance(led, dict):
        for nid in list(led):
            if nid not in women:
                led.pop(nid, None)


LEAD_EVERY = 30.0       # clock s between two of a woman's runs from an open pen (her own mind may choose otherwise)


def _from_pen(H, hive, n, now, dec):
    """She stands in one of the failing hive's pens in the world and its seal-door has fallen: the open door is her way
    out - she runs for the gate (the captive mind's own HollowEscape: out through the fallen doors, then on as anyone
    escaping does).  The captive mind reads a woman standing in a pen's cells as penned and looks for no way out of it
    (a living hive's pens never stand open), so the fallen door is what starts her; at most once every LEAD_EVERY, and
    never while she is already on her way."""
    try:
        pen = H.pen_at(hive, n.pos)
    except Exception:
        pen = None
    door = _cell((pen or {}).get("door"))
    w = getattr(getattr(H, "s", None), "world", None)
    if door is None or w is None:
        return False
    try:
        bid = B.bid("hollow_door")
        if w.get(door[0], door[1], door[2]) == bid or w.get(door[0], door[1] + 1, door[2]) == bid:
            return False                                # (its door still stands: shut in, the way she was)
    except Exception:
        return False
    led = dec.get("led")
    if not isinstance(led, dict):
        led = dec["led"] = {}
    if now - _fin(led.get(n.id), -1e9) < LEAD_EVERY:
        return False
    mgr = H.s.npcs
    br = (getattr(mgr, "brains", None) or {}).get(n.id)
    if br is None or getattr(getattr(br, "current", None), "name", None) in ("hollow_escape", "escape"):
        return False
    led[n.id] = round(now, 1)
    try:
        from . import captive_mind as CM
        return bool(br.switch(CM.HollowEscape(mode="away"), mgr))
    except Exception:
        errors.report("the Hollow (growth): a woman out of an open pen", who=n.id)
        return False


def _set_free(H, hive, nid):
    _no_orders(hive, nid)
    try:
        H.escaped(nid, hive, why="dormant")
    except Exception:
        errors.report("the Hollow (growth): a woman freed from a failing hive", who=nid)


def _walked_out(H, hive, nid, spot):
    """She is out of the failing hive, before its gate: her record there, then free (H.escaped "dormant" - the band off
    her wrist, the town watch told she is on her way home)."""
    mgr = H.s.npcs
    sm = mgr.index.get(nid)
    rec = mgr.load_record(nid)
    if sm is None or not isinstance(rec, dict):
        return
    pos = [round(float(spot[0]), 2), round(float(spot[1]), 2), round(float(spot[2]), 2)]
    rec["pos"] = pos
    mgr._write(rec)
    sm["pos"] = list(pos)
    sm["pos_valid"] = True
    try:
        mgr._note_loose(nid, pos)
    except Exception:
        pass
    _set_free(H, hive, nid)


# ====================================================================== reading
def view(hive):
    """What a panel shows of growth (the Root Bloom's "next: ..."): the queue with its progress, the planned upgrade,
    the plan's summary, the faulted, broken and regrowing devices, the walls waiting, the grown count and cap, decline
    (a failing hive: "failing", and how many of its women are walking out of the world).  {} for a v1 hive."""
    if not ECO.is_v2(hive):
        return {}
    g = (hive.get("eco") or {}).get("growth") or {}
    dec = (hive.get("eco") or {}).get("decline") or {}
    devs = list((hive.get("devices") or {}).values())
    return {
        "queue": [{"slot": e.get("slot"), "kind": e.get("kind"), "paid": bool(e.get("paid")),
                   "gr": round(_clamp(_fin(e.get("gr"), 0.0)), 3), "started": e.get("t0") is not None}
                  for e in g.get("queue") or () if isinstance(e, dict)],
        "up": [dict(u) for u in g.get("up") or () if isinstance(u, dict)],
        "plan": dict(g["plan"]) if isinstance(g.get("plan"), dict) else None,
        "faults": sorted(d["id"] for d in devs if d.get("fault")),
        "broken": sorted(d["id"] for d in devs if d.get("broken")),
        "regrowing": sorted(d["id"] for d in devs if isinstance(d.get("regrow"), dict)),
        "walls": len(g.get("walls") or ()),
        "grown": len(hive.get("grown") or ()), "cap": CAP.get(hive.get("size"), CAP["medium"]),
        "decline": {k: v for k, v in dec.items() if k not in ("out", "fell", "led", "off")},
        "women_out": len(dec.get("out") or {}) if isinstance(dec.get("out"), dict) else 0,
    }
