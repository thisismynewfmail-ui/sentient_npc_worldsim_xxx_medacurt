"""The Cantor: the hive's will (docs/hollow.md "The hive economy and the Cantor").

Every CANTOR_EVERY clock seconds (manager.py) the Cantor looks at its hive and decides - from what the hive knows and
needs, never from a script:

1. stock - who is drained, broken, hoarse or spent is rotated to a Hush Cradle; who has rested goes where the doctrine
   wants stock; the pens are emptied into free stations; the unread are sent to the Memory Loom, a voice is taken for the
   lures.  An order for someone in the world is left for a Keeper (hive["orders"], carried out live by alien_mind.py); an
   order for someone out of the world is carried out at once (nobody is there to see it).  Which kinds these are, and
   when she is moved, is the KindSpec registry's (kindspec.py: each kind's v1 exit rules, the recovery kinds, the
   doctrine's wants, the stores, the staffed kinds and their gates - economy_minds.md 4.5); the decisions are v1's,
   unchanged (tests/test_hollow_registry.py R-11 runs them against a frozen copy of the v1 code).
2. missions - with no town known, Seekers go out (they find whatever town comes into their sight first: usually the
   nearest, not always); with towns known and room in the hive, a ship (night, enough reach, a Pilot), a Reaper's raid
   (night) or a Mask's lure (any evening, a quiet town); never more than the hive can spare.
3. masks - a worn Mask comes home and grows a new face in the skin vat.

The abstract missions (advance, every beat) move the hive's people over the land while they are out of the world, and
resolve what they find there by the same factors the live world uses (the hour, the town's alert, the hive's reach).
When a mission's unit is in the world the live mind (alien_mind.py) carries it on; this module only waits.

A factory hive (generator 2, with its ledger: economy.is_v2) is decided by the Cantor v2 instead (decide dispatches;
economy_minds.md 5, plan.md WP-22): needs-driven, through alloc.py's pure allocator - the need vector from the ledger
and the goods in transit, the wants, every woman's fit through her gates, the movers' budget - plus the special
allocations (the Heart's handover and its replacement through the full gate, the Yoke's pairs from ties, the Thorn's
press, the Bloom's tonic plan, the Consoler's prep seats, the Carousel's order), orders v2 for Keepers, pending moves
through the background out of the world, missions v2 (the takings from the fill, a dose at departure, the launch on
the charge, a lure's bait, a false sum) and the hive's notes on each woman (never a harsher answer: alloc.ANSWERS).
Its API besides decide: snapshot, needs_of, specials, order, note, parted, cross_check, heart_stop, heart_flow,
heart_released, mend_rate, mend, view, verdict, ask (the v2 floor's asks: ask_v2).
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..life.memory import GAME_HOUR, GAME_DAY
from . import target_ok, takeable, takeable_id, is_hollow
from . import kindspec as KS
from .devices import KINDS, failing

SEEK_SPEED = 1.1           # blocks per clock second over the land (a Seeker's lope, stopping often to look and listen)
SEEK_FAR = 520.0           # ... and never farther out than this from its hive on one trip
WALK_SPEED = 1.8           # a Reaper or a Mask on the road
SEE_TOWN = 190.0           # a Seeker sees a town this far (its edge), with a clear line of sight
SEEK_TRIP = (0.4, 1.0)     # game days out
MISSIONS_MAX = {"small": 2, "medium": 3, "large": 4}
RAID_P = 0.10              # chance per night hour that a raid finds a lone woman (scaled by alert, reach)
LURE_P = 0.05              # chance per evening hour that a lure works
TAKE_GAP = (0.8, 2.2)      # game days between two missions sent to take someone (a hive is patient: it must not be found)


def _units(H, hive, caste, free=True):
    mgr = H.s.npcs
    busy = {m.get("unit") for m in hive.get("missions") or ()}
    out = []
    for nid in hive.get("units") or ():
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive") or sm.get("hcaste") != caste:
            continue
        if free and nid in busy:
            continue
        out.append(nid)
    return out


def _face_ok(H, nid):
    """A Mask with a face worth wearing on a lure: the index's mask_i (alien_mind keeps it; 0 for a true form) - not
    known yet: the face it was grown with."""
    mi = (H.s.npcs.index.get(nid) or {}).get("mask_i")
    try:
        return mi is None or float(mi) >= 0.5
    except (TypeError, ValueError):
        return True


def _night(H, now=None):
    try:
        h = H.s.clock.hour if not callable(getattr(H.s.clock, "hour", None)) else H.s.clock.hour()
    except Exception:
        h = 12
    return h >= 21 or h < 5, h


def _evening(h):
    return 17 <= h < 22


# ====================================================================== decisions
def decide(H, hive, now, near):
    if _v2(hive):
        return decide_v2(H, hive, now, near)         # (a factory hive with its ledger: the Cantor v2, below)
    rng = random.Random(hash64(hive["seed"], "cantor", int(now // 30)))
    if not hive.get("cantor") or not (H.s.npcs.index.get(hive["cantor"]) or {}).get("alive"):
        _succession(H, hive)
    try:
        _stock(H, hive, now, rng)
    except Exception:
        errors.report("the Cantor: the stock", who=hive.get("id"))
    try:
        _staff(H, hive, now, rng)
    except Exception:
        errors.report("the Cantor: staffing the wheel and the looms", who=hive.get("id"))
    try:
        _missions(H, hive, now, rng)
    except Exception:
        errors.report("the Cantor: missions", who=hive.get("id"))


def _succession(H, hive):
    """The Cantor is dead: the eldest Keeper takes up the chord (a little of the hive's reach is lost)."""
    keepers = _units(H, hive, "keeper", free=False)
    if not keepers:
        hive["cantor"] = None
        return
    nid = keepers[0]
    hive["cantor"] = nid
    sm = H.s.npcs.index.get(nid)
    if sm is not None:
        sm["hcaste"] = "cantor"
    rec = H.s.npcs.load_record(nid)
    if rec is not None and rec.get("hollow"):
        rec["hollow"]["caste"] = "cantor"
        rec["hollow"]["rank"] = 5
        n = H.s.npcs.active.get(nid)
        if n is None:
            H.s.npcs._write(rec)
    hive["reach"] = clamp(hive.get("reach", 0.5) - 0.2)
    H.log("A new Cantor took up the chord in %s." % hive["name"], hive["id"])


def _order(H, hive, nid, to_dev, why):
    """Move someone to a device: at once if she is out of the world, else an order for a Keeper."""
    mgr = H.s.npcs
    n = mgr.active.get(nid)
    feeders = KS.kinds_with_hook("serve")         # (the Nutrient Vine: the crown walks her to eat there)
    if n is not None and n.d.get("crown") and not n.d.get("ahold") and to_dev["kind"] in KS.CROWNED + feeders:
        try:
            from . import holds as HOLDS
            HOLDS.crown_task(H, n, {"k": "vine" if to_dev["kind"] in feeders else "device", "dev": to_dev["id"]})
            return                                  # (the crown walks her there itself)
        except Exception:
            errors.report("the Cantor: a crowned worker's task", who=nid)
    if nid in mgr.active:
        orders = hive.setdefault("orders", [])
        if not any(o.get("id") == nid for o in orders):
            orders.append({"id": nid, "to": to_dev["id"], "why": why, "t": round(H.now(), 1)})
        return
    if H.devices.put_record(nid, to_dev["id"], None, by=hive.get("cantor"), how="keeper") is None:
        H.log("%s was moved to %s (%s)." % (H.name_of(nid), KINDS[to_dev["kind"]].noun, why), hive["id"])


def _free_dev(H, hive, kinds, avoid=None):
    for kind in kinds:
        devs = H.devices.devices_of(hive, kind)
        random.shuffle(devs)
        for dev in devs:
            if dev.get("broken") or not dev.get("on", True) or dev["id"] == avoid:
                continue
            if H.devices.free_slot(dev) is not None:
                return dev
    return None


def ask(H, hive, dev, nid, why="failing"):
    """The vital floor asks (devices.Devices._floor: her body is failing in a device): to recovery - a free Hush Cradle,
    else a free berth - by an order for a Keeper (she is in the world), in place of any other order for her.  Asked again
    every 30 clock s while it lasts: an order already given for it stands (only its time is renewed) while its place is
    still there to take her or a Keeper is already bringing her - never dropped from under a Keeper on its way, never
    sent somewhere else.  False when no place is free: the Cantor's own decisions keep trying (_stock: "failing").
    The recovery kinds are the registry's (kindspec.recovery_for: v1 the Hush Cradle, then the berth).  A factory hive
    is asked through ask_v2 (the recovery kinds treating her vital, gen 2; the movers it needs)."""
    if _v2(hive):
        return ask_v2(H, hive, dev, nid, why)
    rec = KS.recovery_for(None, 1)
    if dev.get("kind") in rec:
        return False
    orders = hive.setdefault("orders", [])
    mine = [o for o in orders if isinstance(o, dict) and o.get("id") == nid]
    for o in mine:
        if o.get("why") != why:
            continue
        hv, d2 = H.devices.get(str(o.get("to") or ""))
        usable = d2 is not None and d2["kind"] in rec and not d2.get("broken") and d2.get("on", True)
        claimed = bool(o.get("by")) and H.now() - float(o.get("bt", 0.0) or 0.0) < 90.0
        if usable and (claimed or H.devices.free_slot(d2) is not None):
            o["t"] = round(H.now(), 1)
            return True
    dest = _free_dev(H, hive, [k for k in rec if k != dev.get("kind")], avoid=dev.get("id"))
    if dest is None:
        return False
    hive["orders"] = [o for o in orders if not (isinstance(o, dict) and o.get("id") == nid)]
    _order(H, hive, nid, dest, why)
    return True


def _num(v, d=0.0):
    """A finite number, else d (a junk med field reads as its default, as the registry's rules read it)."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return v if math.isfinite(v) else d


def _wants(hive):
    """Where the hive wants its rested stock (kindspec.doctrine_wants, v1: the doctrine's kinds, a kind twice tried
    twice), else the store (kindspec.store_kinds: the berth) - v1's DOCTRINE_WANTS.get(doctrine, ("berth",))."""
    return KS.resolve_to(("@wants",) + KS.store_kinds(1), hive.get("doctrine"), 1)


def exit_of(H, kind, nid, sm, n, med, ah, doctrine, rng, now=None):
    """Where the Cantor moves one occupant of a `kind` device, and why: (to_kinds, why), or (None, None) - her body
    failing first (the framework's: to recovery, never to more work; the berth only stops her clock, a Hush Cradle
    mends her; in a recovery kind that mends, she stays until clear), then the kind's v1 exit rules in order (the
    registry's: kindspec.exit_rules(kind, gen=1) - the drained, the leached, the voiceless, the spent, the rested, the
    read, a voice kept, the store's draw, which rolls rng exactly as v1 did).  sm: her index mirror; n: her NPC in the
    world, else None; med: her med (the record's in the world, the index's out of it); ah: her hold."""
    rec = KS.recovery_for(None, 1)
    fail = failing(H, nid)                       # (the vital floor's: in the world her body, out of it its flag)
    if (ah.get("ease") or fail) and kind not in rec:
        return rec, "failing"                    # (her body is failing: to recovery, never to more work)
    if fail:
        better = rec[:rec.index(kind)] if kind in rec else ()
        # (a berth only stops her clock: a Hush Cradle mends her; in a cradle, mending: not rested, not moved, until clear)
        return (better, "failing") if better else (None, None)
    if kind not in KS.SPECS:
        return None, None                        # (a kind without a row - a test's own: nobody is moved out of it)
    ctx = {"med": med, "idx": sm.get("taken") or {}, "rng": rng, "now": now,
           # (read - by the index, or by her record while she is in the world: the Memory Loom's exit)
           "taken": (n.d.get("taken") or {}) if n is not None else None,
           "ah": ah}
    for rule, to, why in KS.exit_rules(kind, 1):
        if KS.compile_rule(rule)(ctx):
            return KS.resolve_to(to, doctrine, 1), why
    return None, None


def _orders(H, hive, now):
    """Orders left for Keepers: stale ones (a day old) dropped; for someone who has left the world meanwhile, carried out
    at once (nobody is there to see it)."""
    mgr = H.s.npcs
    keep = []
    for o in hive.get("orders") or ():
        nid = o.get("id")
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive") or now - float(o.get("t", now)) > GAME_DAY:
            continue
        if nid in mgr.active:
            keep.append(o)
            continue
        to = str(o.get("to") or "")
        hv, dev = H.devices.get(to)
        if dev is not None and H.devices.free_slot(dev) is not None:
            H.devices.put_record(nid, dev["id"], None, by=hive.get("cantor"), how="keeper")
        elif to == "pen" or to == "maw" or dev is not None:
            if to == "maw":
                H.intake_record(hive, nid)
            else:
                pen = H.pen_for(hive)
                if pen is not None:
                    H.pen_put_record(hive, pen, nid)
        # (a gallery order "stand:x,y,z" needs her in the world: dropped)
    hive["orders"] = keep


def _stock(H, hive, now, rng):
    mgr = H.s.npcs
    _orders(H, hive, now)
    # who is where: each occupant against her kind's exits (the registry's v1 rules, her failing body first)
    doctrine = hive.get("doctrine")
    for dev in list((hive.get("devices") or {}).values()):
        kind = dev["kind"]
        for slot, nid in H.devices.occupants(dev):
            sm = mgr.index.get(nid) or {}
            n = mgr.active.get(nid)
            med = (n.d.get("med") if n is not None else sm.get("med")) or {}
            ah = (n.d.get("ahold") if n is not None else None) or {}
            to, why = exit_of(H, kind, nid, sm, n, med, ah, doctrine, rng, now)
            if to:
                dest = _free_dev(H, hive, [k for k in to if k != kind] or to, avoid=dev["id"])
                if dest is not None:
                    _order(H, hive, nid, dest, why)
    # the pens: rested stock waiting for a station
    for pen in hive.get("pens") or ():
        for nid in list(pen.get("occ") or ()):
            sm = mgr.index.get(nid)
            if sm is None or not sm.get("alive") or ((sm.get("taken") or {}).get("stage") != "pen"):
                pen["occ"].remove(nid)
                continue
            if nid in mgr.active or rng.random() > 0.3:
                continue
            # (failing - the floor's flag: only to a recovery kind that mends her - a Hush Cradle -, never to a station)
            dest = _free_dev(H, hive, KS.mend_kinds(1) if failing(H, nid) else _wants(hive))
            if dest is not None and H.devices.put_record(nid, dest["id"], None, by=hive.get("cantor"), how="keeper") is None:
                pen["occ"].remove(nid)


def _staff(H, hive, now, rng):
    """The wheel must turn: while the hive needs power, every empty walker slot of a dynamo is filled with a rested woman
    (from a berth, a cradle she has recovered in, or a pen); a labour hive keeps its looms worked the same way.  The
    kinds and when each is staffed: the registry's (kindspec.staff_v1 - the wheel while power or lumen is short, the
    looms in a labour hive or on a roll, drawn as v1 drew it)."""
    want = KS.staff_v1(hive, rng)
    for kind in want:
        for dev in H.devices.devices_of(hive, kind):
            if dev.get("broken") or (dev.get("st") or {}).get("jam"):
                continue
            slot = H.devices.free_slot(dev)
            if slot is None:
                continue
            nid = _rested(H, hive)
            if nid is None:
                return
            _order(H, hive, nid, dev, "staff")


def _rested(H, hive):
    """A woman fit to work: out of the world (the world's are moved by Keepers), in a berth, a recovered cradle or a pen,
    not drained, not spent, not failing (the vital floor's flag).  Where she is looked for, best first, and her limits
    are the registry's (kindspec.staff_sources - the stores, then the menders; kindspec.rested(med, ("staff",)) - the
    staffed kinds' entry gates)."""
    mgr = H.s.npcs
    src = KS.staff_sources(1)
    best = None
    for dev in (hive.get("devices") or {}).values():
        if dev["kind"] not in src:
            continue
        for slot, nid in H.devices.occupants(dev):
            if nid in mgr.active:
                continue
            sm = mgr.index.get(nid) or {}
            med = sm.get("med") or {}
            if not KS.rested(med, ("staff",)):
                continue                            # (drained, spent or leached)
            if sm.get("failing"):
                continue                            # (the vital floor's flag: not fit for work until she is clear)
            score = src.index(dev["kind"]) + _num(med.get("strain", 0.0) if isinstance(med, dict) else 0.0)
            if best is None or score < best[0]:
                best = (score, nid)
    if best is None:
        for pen in hive.get("pens") or ():
            for nid in pen.get("occ") or ():
                sm = mgr.index.get(nid) or {}
                if nid not in mgr.active and sm.get("alive") and not sm.get("failing"):
                    return nid
        return None
    return best[1]


def _capacity_left(H, hive):
    """Room for more: the hive's capacity (its devices' places and its pens' room, PEN_ROOM a pen - manager.capacity_of,
    the same number the prefill reads) less everyone it holds but the gallery's."""
    mgr = H.s.npcs
    held = [nid for nid in H.captives_of(hive) if ((mgr.index.get(nid) or {}).get("taken") or {}).get("stage") != "gallery"]
    return H.capacity_of(hive) - len(held)


def _missions(H, hive, now, rng):
    ms = hive.setdefault("missions", [])
    if len(ms) >= MISSIONS_MAX.get(hive.get("size"), 3):
        return
    known = hive.get("known") or {}
    # no town known: the Seekers go out (two at most at once)
    if len([m for m in ms if m["kind"] == "seek"]) < (2 if not known else 1):
        if not known or rng.random() < 0.015:          # (known towns: a new trip now and then - every game day or two)
            s = _units(H, hive, "seeker")
            if s:
                _launch(H, hive, "seek", s[0], None, rng)
                return
    if not known:
        return
    left = _capacity_left(H, hive)
    if left <= 0 or now < float(hive.get("next_take", 0.0)) or now < float(hive.get("lulled", 0.0) or 0.0):
        return                                               # (lulled: a herald has told it that there is nobody up there)
    night, h = _night(H, now)
    # the nearest known towns first, a quiet one rather than an alert one
    tids = sorted(known.keys(), key=lambda tid: math.hypot(known[tid]["x"] - hive["x"], known[tid]["z"] - hive["z"])
                  * (1.0 + 2.0 * (H.watch.alert(tid) if H.watch else 0.0)))
    if not tids:
        return
    tid = tids[0] if rng.random() < 0.7 or len(tids) == 1 else rng.choice(tids[:4])
    if any(m.get("tid") == tid and m["kind"] in ("raid", "lure", "ufo") for m in ms):
        return
    if night and hive.get("reach", 0.5) > 0.35 and H.ships is not None and _units(H, hive, "pilot") and rng.random() < 0.35:
        u = H.ships.launch(hive, {"kind": "raid", "tid": tid, "by": hive.get("cantor")})
        if u:
            ms.append({"id": "m%d" % int(now), "kind": "ufo", "unit": None, "ship": u.get("id"), "tid": tid, "state": "out",
                       "t0": round(now, 1)})
            hive["stats"]["missions"] = hive["stats"].get("missions", 0) + 1
            hive["next_take"] = round(now + rng.uniform(*TAKE_GAP) * GAME_DAY, 1)
            return
    reapers = _units(H, hive, "reaper")
    masks = [m for m in _units(H, hive, "mask") if _face_ok(H, m)]
    if night and reapers and rng.random() < 0.6:
        _launch(H, hive, "raid", reapers[0], tid, rng)
        hive["next_take"] = round(now + rng.uniform(*TAKE_GAP) * GAME_DAY, 1)
    elif masks and rng.random() < 0.4:
        _launch(H, hive, "lure", masks[0], tid, rng)
        hive["next_take"] = round(now + rng.uniform(*TAKE_GAP) * GAME_DAY, 1)


def _launch(H, hive, kind, unit, tid, rng):
    now = H.now()
    m = {"id": "m%d%03d" % (int(now), rng.randrange(1000)), "kind": kind, "unit": unit, "tid": tid, "state": "out",
         "t0": round(now, 1), "t": round(now, 1), "cargo": []}
    if kind == "seek":
        # a direction the hive knows least about (an unexplored eighth of the compass), not one chosen for a town
        seen = [0] * 8
        for k in (hive.get("known") or {}).values():
            a = math.atan2(k["z"] - hive["z"], k["x"] - hive["x"])
            seen[int(((a + math.pi) / math.tau) * 8) % 8] += 1
        best = min(range(8), key=lambda i: seen[i] + rng.random() * 1.5)
        m["dir"] = round((best + rng.random()) / 8.0 * math.tau - math.pi, 3)
        m["until"] = round(now + rng.uniform(*SEEK_TRIP) * GAME_DAY, 1)
        m["out_until"] = round(now + (m["until"] - now) * 0.5, 1)
    hive.setdefault("missions", []).append(m)
    hive["stats"]["missions"] = hive["stats"].get("missions", 0) + 1
    rec = H.s.npcs.active.get(unit)
    task = {"k": kind, "mission": m["id"], "tid": tid}
    if rec is not None:
        rec.d.setdefault("hollow", {})["task"] = task
    else:
        r = H.s.npcs.load_record(unit)
        if r is not None:
            r.setdefault("hollow", {})["task"] = task
            H.s.npcs._write(r)
    H.log("%s sent %s out (%s%s)." % (hive["name"][:1].upper() + hive["name"][1:], H.name_of(unit), kind,
                                      (" to " + (H.town(tid) or {}).get("name", "?")) if tid else ""), hive["id"])
    return m


# ====================================================================== the abstract missions
def advance(H, hive, dtc, now, near):
    """Move the missions of a hive's people who are out of the world (every beat)."""
    mgr = H.s.npcs
    keep = []
    for m in hive.get("missions") or ():
        try:
            done = _advance_one(H, hive, m, dtc, now)
        except Exception:
            errors.report("the Hollow: a mission", who=m.get("id"))
            done = True
        if not done:
            keep.append(m)
    hive["missions"] = keep


def _home_pos(hive):
    a = hive.get("a") or {}
    g = a.get("gate_out")
    if g:
        return [g[0] + 0.5, g[1] + 0.01, g[2] + 0.5]
    return [hive["x"] + 0.5, hive["y"] + 1.01, hive["z"] + 0.5]


def _ground(H, x, z):
    try:
        from ..ai import routes as R
        return float(R.landmap(H.s.wm).column(x, z)[0]) + 1.01
    except Exception:
        return 65.0


def _carry(H, unit, sm):
    """Whoever the unit carries on its tether goes where it goes."""
    for nid in _towed(H, unit):
        s2 = H.s.npcs.index.get(nid)
        if s2 is not None and sm.get("pos"):
            s2["pos"] = list(sm["pos"])
            s2["pos_valid"] = True


def _move(H, sm, to, speed, dtc):
    pos = sm.get("pos") or to
    dx, dz = to[0] - pos[0], to[2] - pos[2]
    d = math.hypot(dx, dz)
    step = speed * dtc
    if d <= step or d < 1e-6:
        npos = [to[0], to[1], to[2]]
        arrived = True
    else:
        x = pos[0] + dx / d * step
        z = pos[2] + dz / d * step
        npos = [x, _ground(H, x, z), z]
        arrived = False
    sm["pos"] = [round(v, 3) for v in npos]
    sm["pos_valid"] = True
    return arrived


def _advance_one(H, hive, m, dtc, now):
    mgr = H.s.npcs
    if m.get("state") == "wait":
        return False                           # (a v2 mission waiting at home for its dose: the Cantor sends it)
    if m["kind"] == "ufo":
        return not (H.ships is not None and H.ships.alive(m.get("ship")))
    unit = m.get("unit")
    sm = mgr.index.get(unit)
    if sm is None or not sm.get("alive"):
        return True                            # (whoever it took was put through the intake when it took her)
    if unit in mgr.active:
        m["t"] = round(now, 1)
        return False                           # in the world: the live mind carries it (alien_mind.py)
    v2 = bool(m.get("v2")) and _v2(hive)
    rnd = _rng(hive, "adv", m.get("id"), int(now // 30)).random if v2 else random.random
    odds = _odds_v2(hive) if v2 else (1.0, 1.0)
    home = _home_pos(hive)
    m["t"] = round(now, 1)
    try:
        _carry(H, unit, sm)
    except Exception:
        errors.report("the Hollow: a woman carried home", who=unit)
    if m["kind"] == "seek":
        if m["state"] == "out" and now < m.get("out_until", now):
            ang = m.get("dir", 0.0)
            far = min(SEEK_FAR, SEEK_SPEED * (m.get("out_until", now) - m.get("t0", now)))
            tgt = [hive["x"] + math.cos(ang) * far, 0, hive["z"] + math.sin(ang) * far]
            tgt[1] = _ground(H, tgt[0], tgt[2])
            _move(H, sm, tgt, SEEK_SPEED, dtc)
            _look_for_towns(H, hive, sm, unit)
            return False
        m["state"] = "back"
        if _move(H, sm, home, SEEK_SPEED, dtc):
            if v2:
                _home_v2(H, hive, unit, m)
            _home(H, hive, unit, sm)
            return True
        _look_for_towns(H, hive, sm, unit)
        return False
    t = H.town(m.get("tid"))
    if t is None:
        m["state"] = "back"
    if m["state"] == "out":
        edge = [t["x"] + (hive["x"] - t["x"]) * 0.0, 0, t["z"]]
        ang = math.atan2(hive["z"] - t["z"], hive["x"] - t["x"])
        r = float(t.get("r", 40)) * (1.05 if m["kind"] == "raid" else 0.4)
        edge = [t["x"] + math.cos(ang) * r, 0, t["z"] + math.sin(ang) * r]
        edge[1] = _ground(H, edge[0], edge[2])
        if _move(H, sm, edge, WALK_SPEED, dtc):
            m["state"] = "work"
            m["work_t"] = round(now, 1)
        return False
    if m["state"] == "work":
        night, h = _night(H, now)
        alert = H.watch.alert(t["id"]) if H.watch is not None else 0.0
        hours = dtc / GAME_HOUR
        took = None
        if m["kind"] == "raid":
            if night:
                p = 1.0 - (1.0 - RAID_P * (1.0 - 0.8 * alert) * (0.6 + 0.6 * hive.get("reach", 0.5)) * odds[0]) \
                    ** max(0.0, hours)
                if rnd() < p and not (v2 and m.get("false")):
                    took = _pick_victim(H, t, lone=True, rnd=rnd)
            if not night and now - m.get("work_t", now) > GAME_DAY * 0.6:
                m["state"] = "back"             # a night without luck: home before the day finds it
        else:                                    # a Mask's lure: evenings, a quiet town
            if _evening(h):
                p = 1.0 - (1.0 - LURE_P * (1.0 - 0.9 * alert) * odds[1]) ** max(0.0, hours)
                if rnd() < p and not (v2 and m.get("false")):
                    took = _pick_victim(H, t, lone=False, rnd=rnd)
            if now - m.get("work_t", now) > GAME_DAY * 3.0:
                m["state"] = "back"
        if took:
            if H.abduct_record(hive, took, how=m["kind"], by=unit):
                m.setdefault("cargo", []).append(took)
                m["state"] = "back"
                # (abduct_record put her through the intake: she is held already; the unit walks home)
        return False
    if _move(H, sm, home, WALK_SPEED, dtc):
        if v2:
            _home_v2(H, hive, unit, m)
        _home(H, hive, unit, sm)
        return True
    return False


def _towed(H, unit):
    """Who a unit out of the world is carrying on its tether (the index mirror sm["tow"], set by holds.tether_on)."""
    mgr = H.s.npcs
    return [nid for nid, s in mgr.index.items() if s.get("tow") == unit and s.get("alive") and nid not in mgr.active]


def _home(H, hive, unit, sm):
    mgr = H.s.npcs
    for nid in _towed(H, unit):
        rec = mgr.load_record(nid)
        if rec is not None:
            rec.pop("tether", None)
            rec["pos"] = list(sm.get("pos") or rec.get("pos") or [hive["x"], hive["y"], hive["z"]])
            mgr._write(rec)
        s2 = mgr.index.get(nid) or {}
        s2.pop("tow", None)
        H.intake_record(hive, nid)                 # (home with her: through the Maw, to her first station)
    rec = H.s.npcs.load_record(unit)
    if rec is not None and rec.get("hollow"):
        rec["hollow"]["task"] = {"k": "idle"}
        haul = rec["hollow"].get("haul") or []
        if haul or rec["hollow"].get("haul_money"):
            H.deposit(hive, haul, rec["hollow"].get("haul_money", 0.0), why="haul")
            rec["hollow"]["haul"] = []
            rec["hollow"]["haul_money"] = 0.0
        hm = rec["hollow"].get("home")
        if hm:
            sm["pos"] = [hm[0] + 0.5, hm[1] + 0.01, hm[2] + 0.5]
            rec["pos"] = list(sm["pos"])
        H.s.npcs._write(rec)


def _look_for_towns(H, hive, sm, unit):
    pos = sm.get("pos")
    if not pos:
        return
    try:
        from ..ai import routes as R
        from ..ai import landscape as L
        lm = R.landmap(H.s.wm)
    except Exception:
        lm = None
    for t in H.s.towns:
        if t.get("destroyed") or t["id"] in (hive.get("known") or {}):
            continue
        d = math.hypot(t["x"] - pos[0], t["z"] - pos[2]) - float(t.get("r", 40))
        if d > SEE_TOWN:
            continue
        ok = True
        if lm is not None and d > 60:
            try:
                eye = L.ground(lm, pos[0], pos[2]) + 2.2
                ok = L.line_of_sight(lm, pos[0], eye, pos[2], t["x"], L.ground(lm, t["x"], t["z"]) + 8.0, t["z"], skip_end=20.0)
            except Exception:
                ok = True
        if ok:
            H.learn_town(hive, t, how="seeker", by=unit)


def _pick_victim(H, t, lone=True, rnd=None):
    """A woman of town t out of the world, alone at that hour by the background's reckoning (not in the player's party,
    not held, not on an expedition): None if nobody fits.  rnd: the dice (v1 the global random; a v2 mission its own
    seeded ones)."""
    mgr = H.s.npcs
    pool = []
    for nid in mgr.by_town.get(t["id"], ()):
        sm = mgr.index.get(nid)
        if sm is None or nid in mgr.active or not sm.get("alive") or sm.get("ax") or sm.get("party") or sm.get("exp"):
            continue
        if sm.get("state") == "capsule" or sm.get("pinned") or sm.get("display"):
            continue
        if not takeable(sm):
            continue
        loc = (sm.get("loc") or {}).get("kind")
        w = 1.0
        if lone:
            w *= 2.5 if loc in ("street", "work", "travel") else (0.6 if loc == "home" else 1.0)
        else:
            w *= 1.0 + float((sm.get("tags") or {}).get("kind", 0.0)) + float((sm.get("tags") or {}).get("adventurous", 0.0))
        pool.append((w, nid))
    while pool:
        r = (rnd or random.random)() * sum(w for w, _ in pool)
        got = pool[-1]
        for e in pool:
            r -= e[0]
            if r <= 0:
                got = e
                break
        if takeable_id(mgr, got[1]):
            return got[1]
        pool.remove(got)                        # (her record says no where the entry did not yet: another, or nobody)
    return None


# ====================================================================== the Cantor v2 (a factory hive with its ledger)
# economy_minds.md 5 (5.1-5.12) with integration F-1, F-3, F-10, G-18 and the audit's F1(1)-(4), F1(6), F2, F3, D6;
# plan.md WP-22.  A hive of generator 2 with its ledger (economy.is_v2) is decided here; any other hive keeps the v1
# decisions above, unchanged (tests/test_hollow_holds.py, R-11).  The pure parts are alloc.py's: this half reads the
# hive into alloc's snapshot, adds the special allocations (5.7) as appointments, runs one decision and carries the
# moves out - in the world an order for a Keeper (5.8), out of it a pending move through the background
# (background.move, within background.io_moves: never an instant put) - then the missions (5.9).  Its own record is
# hive["eco"]["cantor"] (saved, bounded): the last decision, the moves it made (mv: nid -> [clock, kind]; a session
# renewed where she is: [clock, kind, device]), the asks waiting (ask), the exits due and not made yet (due: nid ->
# {t, why, kind}), the shift's moves waiting (shq), the prep seats' next devices (after), the Hearts (heart), each
# woman's last draw (draw: nid -> clock), the view of the last decision (view).
#
# Rules that are this half's own (each written down where it is applied):
#   * decisions per unit of time (WP-17's finding): every rate a decision rolls is a rate a clock second, scaled by the
#     time since the last decision (a far hive deciding every 40 s rolls 40 s worth, not 30 s worth), and the
#     background's budget is background.io_moves (the beats between two decisions at the hive's tier);
#   * a heart stop (the Heart's woman gone without a handover) makes the Choir stumble: its decisions x1.2 slower for
#     1 gh (a decision clock running at 1/1.2 of the game's), every unit in the world freezes 3 s, the Heart idles at
#     flow 0.1 until a new heart beats - and the new heart is chosen at the next decision through the full gate only;
#   * the Cantor's own session clock: a session's end is the framework's ah["end_t"] (F-1) when it is there, else her
#     put time plus the kind's cap_h (the same rule F-1 states) - a session past its end is a finished one; out of the
#     world one that ends before the next decision or soon after it too (snap["ahead"]: a hive nobody watches decides
#     every 40 or 120 s, the restraints open 25 s past the end, audit F3) - her move lands at her end, never before it;
#   * an exit that came due is kept until she has been moved (eco["cantor"]["due"]), and ends in a pen when every place
#     it leads to is full: nobody is held past it because the hive is full (audit F1(2), H8);
#   * the draw clock (audit D6): her med.draw_t, or the Cantor's own draw record of her (eco["cantor"]["draw"]: a move
#     into or out of a draw kind and every decision that sees her in one), whichever is later - kept apart from its
#     other moves (the next move of her never overwrites it) and dropped only when she leaves the hive, so a draw kind
#     that forgot to stamp draw_t still counts for the whole day;
#   * a woman with a move standing (an order, a pending move) is not moved again for a need; only a higher prio
#     replaces it (5.8);
#   * notes (5.11) only lower fit, bar a kind for days, part a pair or send her to rest (F2, alloc.ANSWERS); they are
#     dropped when she leaves the hive;
#   * the wounded aliens mend more slowly when ichor is short, and the ichor target never rises with wounds (F1(6),
#     PD-2's default): mend_rate() is the factor, the economy's ichor target reads no wound, and mend() draws only the
#     ichor the hive has no use for (above the level where it would want more: its need and the ichor maker's identity
#     floor) - wounds never raise what the hive wants of the women.
V2_STEP = 30.0                  # clock s: the span the per-time rates are written for (one v1 decision, CANTOR_EVERY)
STUMBLE_H = 1.0                 # a heart stop: the Cantor's decisions x1.2 slower for this many game hours
STUMBLE_X = 1.2
FREEZE_S = 3.0                  # ... every unit in the world freezes this long (interrupt "heart")
IDLE_FLOW = 0.25                # a handover: the Heart idles on its own beat at this flow ...
HANDOVER_S = 60.0               # ... for this many clock s
STOP_FLOW = 0.1                 # a heart cut down (or a handover overrun): this flow until a new heart beats
HEART_LEAD_H = 1.0              # the next heart is chosen this long before the session cap
LOOK_X = 1.5                    # the look-ahead out of the world, in times the wait until the next decision (_ahead)
PREP_H = 2.0                    # ... and keeps her prep seat at most this long (the Consoler's own cap: 5.7)
GUARD_ALARM = 0.6               # a heart stop with the alarm at least this: a Sentinel is posted at the column
STALE_H = 24.0                  # an order is stale after a game day ...
STALE_PRIO_H = 2.0              # ... or after 2 gh at prio >= 2 (re-decided at the next decision)
CAPSULE_WAIT_H = 1.0            # audit F3: a docked capsule's wait re-opens the decision at 1 gh (C4: 2 gh -> 1 gh)
AFTER_TRIES = 4                 # a prep seat's next device booked this many decisions without taking her: it lapses
NOTE_KEYS = ("strike", "open", "defy_with", "collude", "falter", "lie", "flaw", "scream", "escape", "best",
             "restless_h", "sus_t")            # 5.11's twelve - the record is bounded by its keys
NOTE_COUNT_MAX = 99
DEFY_MAX = 12
MV_MAX = 1024                   # the Cantor's own record of the moves it made (one a woman; the gone dropped)
PRESS_WINDOW_H = 12.0           # the Thorn's press: an appointment at her titre's peak +- 12 gh
TITRE_PEAK_H = (120.0, 72.0)    # the peak a first dose reaches (day 5), a booster (day 3) - when dose.peak is unset
TONIC_H = 0.2                   # the Bloom's tonic visit (a prick through the sleeve) ...
MOB_H = 48.0                    # ... marrow ready 48 gh after it (the collection appointment)
BLOOM_HORIZON_D = 3.0           # the tonic plan looks at the bed cycles of the next 3 days
BLOOM_CYCLE_H = 52.0            # a bed's cycle: 48 gh mobilising + 4 gh collecting
FRANTIC = 0.6                   # a woman in the world this afraid near an alcove: a Consoler order (5.7, 6.5)
HUSH_CALL = 0.35                # hushed at least this and knowing a call: the Carillon calls her (5.8)
TAKE_FILL = (0.3, 1.5)          # 5.9: the takings gap x (0.5 + 0.5 fill), fill clamped to these
ROSTER_SHORT = 0.8              # a roster short by 20 % ...
ROSTER_SHORT_H = 24.0           # ... for a game day: the takings come x0.7 sooner
LAUNCH_CHARGE = 0.6             # a ship's launch spends this much charge (and needs it)
LAUNCH_PLAN_H = (12.0, 13.0)    # the Cantor plans a launch at noon ...
LAUNCH_DUSK_H = 19.0            # ... for dusk
LAUNCH_REACH = 0.35
LURE_COINS = (2, 6)             # a lure spends this many coins (hive["money"])
DOSE_WAIT_H = 24.0              # a unit without a dose waits up to a game day for the press ...
UNDOSED_NEED = 0.6              # ... unless the mission's need is at least this (it goes undosed, comes home blighted)
BLIGHT_H = 24.0                 # blighted for a game day (mends x0.5, decisions x1.2 slower; 2.3)
TOWNDUST = 0.5                  # a unit home from a town brings this much towndust
RAID_FOOD = (2, 4)              # a raid's carts: food items into the hoard
RAID_FOOD_KEYS = ("bread", "rye_bread", "cheddar", "cooked_beef", "cooked_pork", "porridge", "meat_pie")
MEND_FAST, MEND_SLOW = 1.6, 1.0     # 2.3: a wounded unit mends x1.6 with ichor, x1.0 when it is short
MEND_ICHOR = 10.0               # ichor a mend-hour (x2 blighted)
MEND_BLIGHT = 0.5
NEED_FULL = 0.9                 # the economy's: a stock at 90 % of its cap needs nothing (economy.needs, ECONOMY 5.2)
VERDICTS = (                    # G-18: the hive's verdict on her, fixed phrases (word-scanned), worst first
    ("collude", "barred from the reckoning ring for now"),
    ("scream", "kept from the knot"),
    ("strike", "kept from the breath masks"),
    ("open", "kept off the string"),
    ("defy_with", "never yoked again with those she defied beside"),
    ("restless_h", "kept from the murmur"),
    ("lie", "her answers doubted"),
    ("flaw", "her designs doubted"),
    ("falter", "her grades trusted less"),
    ("escape", "caught loose before"),
)
VERDICT_NONE = "nothing marked against her"


def _v2(hive):
    """A factory hive the Cantor v2 decides: generator 2 with its ledger (economy.is_v2)."""
    return isinstance(hive, dict) and hive.get("gen") == 2 and isinstance(hive.get("eco"), dict)


def _fnum(v, d=None):
    """A finite float (bools are no numbers here), else d."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return d
    v = float(v)
    return v if math.isfinite(v) else d


def _cs(hive):
    """The Cantor v2's own record (hive["eco"]["cantor"]): every key there with its type (a saved record's junk is
    read as empty)."""
    eco = hive["eco"]
    cs = eco.get("cantor")
    if not isinstance(cs, dict):
        cs = eco["cantor"] = {}
    for k in ("mv", "heart", "ask", "after", "view", "draw", "due"):
        if not isinstance(cs.get(k), dict):
            cs[k] = {}
    for did in [d for d, h in cs["heart"].items() if not isinstance(h, dict)]:
        cs["heart"].pop(did, None)                  # (a junk Heart entry in a saved record: read as none)
    for nid in [n for n, a in cs["after"].items() if not isinstance(a, dict) or not isinstance(a.get("dev"), str)]:
        cs["after"].pop(nid, None)                  # (a prep seat's next device that names none)
    for nid in [n for n, t in cs["draw"].items() if not isinstance(n, str) or _fnum(t) is None]:
        cs["draw"].pop(nid, None)
    if _fnum(cs.get("t")) is None:
        cs["t"] = None
    if _fnum(cs.get("dc")) is None:
        cs["dc"] = 0.0
    return cs


def _shift_rec(eco):
    """The shift's record (eco["shift"]: n, t, cut, roster), a saved record's junk read as empty."""
    sh = eco.get("shift")
    if not isinstance(sh, dict):
        sh = eco["shift"] = {"n": 0, "t": 0.0, "cut": False, "roster": {}}
    if not isinstance(sh.get("roster"), dict):
        sh["roster"] = {}
    return sh


def _rate_p(p, dt):
    """A chance p a V2_STEP turned into the chance over dt clock s (decisions per unit of time, not per decision)."""
    p = min(1.0, max(0.0, float(p)))
    if p >= 1.0:
        return 1.0
    return 1.0 - (1.0 - p) ** (max(0.0, dt) / V2_STEP)


def _rng(hive, *salt):
    return random.Random(hash64(hive.get("seed", 0), "cantor2", *salt))


# ---------------------------------------------------------------------- the decision
def decide_v2(H, hive, now, near=False):
    """One decision of the Cantor v2 (economy_minds.md 5): the stumble's cadence, the orders' housekeeping, the Hearts,
    the snapshot, the shift change, the special allocations, alloc.allocate, the moves carried out, what could not be
    made yet kept for the next one (the shift's waiting list, the exits due), the missions."""
    from . import alloc as A
    eco = hive["eco"]
    cs = _cs(hive)
    now = float(now)
    last = _fnum(cs.get("t"))
    # the stumble (5.7: a heart stop): the decision clock runs at 1/1.2 of the game's for 1 gh - a decision only when
    # it has moved V2_STEP since the last; beat2 is told to ask again at its next beat (its clock put back)
    seen = _fnum(cs.get("seen"), now if last is None else last)
    rate = 1.0 / STUMBLE_X if now < _fnum(eco.get("stumble_t"), -1e18) else 1.0
    cs["dc"] = round(_fnum(cs.get("dc"), 0.0) + max(0.0, now - seen) * rate, 3)
    cs["seen"] = round(now, 3)
    if last is not None and cs["dc"] < V2_STEP - 1e-6:
        if _fnum(eco.get("cantor_t")) is not None:
            eco["cantor_t"] = round(last, 1)            # (not yet: beat2 asks again at its next beat)
        return None
    cs["dc"] = 0.0
    dt = V2_STEP if last is None else max(0.0, min(GAME_DAY, now - last))
    cs["t"] = round(now, 1)
    rng = random.Random(hash64(hive["seed"], "cantor", int(now // 30)))
    if not hive.get("cantor") or not (H.s.npcs.index.get(hive["cantor"]) or {}).get("alive"):
        try:
            _succession(H, hive)
        except Exception:
            errors.report("the Cantor v2: the succession", who=hive.get("id"))
    try:
        _housekeep(H, hive, cs, now)
    except Exception:
        errors.report("the Cantor v2: its records", who=hive.get("id"))
    try:
        _orders_v2(H, hive, cs, now)
    except Exception:
        errors.report("the Cantor v2: the orders", who=hive.get("id"))
    snap = None
    try:
        snap = snapshot(H, hive, now, cs)
        snap["dt"] = dt                                 # (the roll clauses' chances over the time since the last)
        snap["ahead"] = _ahead(H, hive, now)            # (out of the world: the sessions that end about the next one)
        _hearts_seen(H, hive, cs, snap, now)
        _shift(H, hive, cs, snap, now, rng)
        D = A._Decision(snap, now, rng)                # (read once: the special allocations and the allocation)
        snap["appointments"] = specials(snap, cs, now, rng, D=D)
        moves = A.allocate(snap, now, rng, D=D)
        moved = _carry_out(H, hive, cs, snap, moves, now)
        _shift_left(cs, D, moved)
        _dues(cs, D, now)
        cs["view"] = A.view(snap, moves)
        cs["view"]["t"] = round(now, 1)
    except Exception:
        errors.report("the Cantor v2: the allocation", who=hive.get("id"))
    try:
        _missions_v2(H, hive, cs, now, rng, dt, snap)
    except Exception:
        errors.report("the Cantor v2: missions", who=hive.get("id"))
    return snap


def _ahead(H, hive, now):
    """How far a decision looks ahead for the women out of the world, clock s: to the hive's next decision, at the cadence
    its tier is run at (background.CANTOR_AT; a stumbling Choir's: 5.7), and half as long again (LOOK_X) - the next one
    may find its movers spent, and she has the legs of her way to walk before the restraints open."""
    from . import background as BG
    try:
        t = float(BG.CANTOR_AT[BG.tier(H, hive)])
    except Exception:
        t = V2_STEP
    return LOOK_X * max(t, V2_STEP * STUMBLE_X) if now < _fnum(hive["eco"].get("stumble_t"), -1e18) else LOOK_X * t


def _dues(cs, D, now):
    """The exits due, kept until they are made (eco["cantor"]["due"]: nid -> {"t": since, "why", "kind"}): an exit rule
    that held for a woman at work stays due while she is at that kind, whatever her readings do before a mover or a
    place is free (the longest due is served first) - and while she waits in a pen for the recovery she is owed
    (alloc._still_owed).  Seen anywhere else, it is done with."""
    due = cs["due"]
    kinds = D.plan.kinds
    asked = {e[1]: (e[3], e[4]) for e in D.exits if isinstance(e[1], str)}
    for nid in list(due):
        c, d = D.by_nid.get(nid), due[nid]
        at = c.get("kind") if c is not None else None
        if c is None or not isinstance(d, dict) or not (at == d.get("kind") if at is not None else
                                                        nid in asked and asked[nid][0] == d.get("why")):
            due.pop(nid, None)
    for nid, (why, c) in asked.items():
        kd = kinds.get(c.get("kind"))
        if kd is not None and kd.work and any(why == w for _, _, w in kd.exit_rules) \
                and (due.get(nid) or {}).get("why") != why:
            due[nid] = {"t": round(now, 1), "why": why, "kind": kd.key}


def _housekeep(H, hive, cs, now):
    """The records kept bounded: notes, the moves record, asks and prep seats of women no longer the hive's dropped
    (5.11: notes go when she leaves - escape, rescue, death)."""
    mgr = H.s.npcs
    ours = set(hive.get("captives") or ())

    def keep(nid):
        sm = mgr.index.get(nid)
        return nid in ours and sm is not None and sm.get("alive") and \
            ((sm.get("taken") or {}).get("hive") in (None, hive.get("id")))
    notes = hive.get("notes")
    if isinstance(notes, dict):
        for nid in [n for n in notes if not keep(n)]:
            notes.pop(nid, None)
    for key in ("mv", "ask", "after", "draw", "due"):
        rec = cs[key]
        for nid in [n for n in rec if not keep(n)]:
            rec.pop(nid, None)
    for nid in [n for n, v in cs["mv"].items() if not (isinstance(v, (list, tuple)) and len(v) > 1
                                                       and _fnum(v[0]) is not None and isinstance(v[1], str))]:
        cs["mv"].pop(nid, None)                     # (a move that names no time or no kind: junk in a save)
    from . import alloc as A
    for nid in [n for n, t in cs["draw"].items() if now - _fnum(t, now) > (A.DRAW_GAP_H + 1.0) * GAME_HOUR]:
        cs["draw"].pop(nid, None)                   # (a draw over a day ago bars nothing any more)
    if len(cs["mv"]) > MV_MAX:
        for nid in sorted(cs["mv"], key=lambda n: _fnum((cs["mv"][n] or [0])[0], 0.0))[:len(cs["mv"]) - MV_MAX]:
            cs["mv"].pop(nid, None)


# ---------------------------------------------------------------------- the snapshot (alloc's input)
def _place_of(hive):
    """Who is where: {nid: (dev, slot)} for every device's occupants, {nid: pen} for the pens'."""
    held, pens = {}, {}
    for dev in (hive.get("devices") or {}).values():
        for slot, nid in enumerate(dev.get("occ") or ()):
            if nid:
                held[nid] = (dev, slot)
    for pen in hive.get("pens") or ():
        if isinstance(pen, dict):
            for nid in pen.get("occ") or ():
                pens[nid] = pen
    return held, pens


def _dev_usable(hive, dev):
    from . import economy as ECO
    return ECO.usable(dev)


def _deck_failed(hive, dev):
    pw = ((hive.get("eco") or {}).get("power") or {})
    failed = pw.get("failed")
    if not isinstance(failed, list) or len(failed) < 3:
        return False
    return bool(failed[KS.deck_index(dev)])


def _devices_snap(H, hive):
    """alloc's device list: id, kind, deck, hall, slots and the free places (empty and reserved for nobody - the
    background's reservations count; none on a dark deck, D3), and whether the hive may put someone there (`on`:
    economy.usable - a loom nobody works yet is a place like any)."""
    from . import background as BG
    from . import economy as ECO
    out = []
    for dev in (hive.get("devices") or {}).values():
        occ = dev.get("occ") or ()
        free = 0
        if not _deck_failed(hive, dev):
            for i, o in enumerate(occ):
                if not o and BG.reserved(dev, i) is None:
                    free += 1
        out.append({"id": dev["id"], "kind": dev.get("kind"), "deck": dev.get("deck", 1),
                    "hall": dev.get("hall") or dev.get("room"), "slots": len(occ), "free": free,
                    "on": ECO.usable(dev), "jam": ECO.jammed(dev), "fault": bool(dev.get("fault")),
                    "broken": bool(dev.get("broken"))})
    return out


def _standing(H, hive, to=None):
    """{nid: prio} of the moves already standing - the orders for Keepers and the background's pending moves.  to: a
    dict filled with {nid: the highest of them, its record}."""
    out = {}
    for lst in (hive.get("orders"), hive.get("moves")):
        for o in lst if isinstance(lst, list) else ():
            if isinstance(o, dict) and isinstance(o.get("id"), str):
                p = _fnum(o.get("prio"), 1.0)
                if p > out.get(o["id"], -1.0):
                    out[o["id"]] = p
                    if to is not None:
                        to[o["id"]] = o
    return out


def _stands(hive, o, now):
    """What alloc reads of the move standing for her (o, its record): the device it goes to, why, and whether she has her
    place there already - the slot kept for her (a pending move), or a Keeper on the order this moment."""
    from . import background as BG
    to = o.get("to") if isinstance(o.get("to"), str) else None
    dev, slot = (hive.get("devices") or {}).get(to), o.get("slot")
    held = bool(o.get("by")) and now - _fnum(o.get("bt"), -1e18) < 90.0
    if not held and dev is not None and isinstance(slot, int):
        held = BG.reserved(dev, slot) == o.get("id")
    return {"appt_to": to, "appt_why": o.get("why") if isinstance(o.get("why"), str) else None, "appt_held": held}


def _pens_snap(hive):
    """alloc's list of pens: id, deck, the room left (who is in it and who is on her way there counted) and whether its
    deck has power - a dark deck is nowhere to send anyone (D3)."""
    from . import pen_room
    going = {}
    for lst in (hive.get("orders"), hive.get("moves")):
        for o in lst if isinstance(lst, list) else ():
            to = o.get("to") if isinstance(o, dict) else None
            if isinstance(to, str) and to.startswith("pen:"):
                going[to] = going.get(to, 0) + 1
    out = []
    for pen in hive.get("pens") or ():
        if isinstance(pen, dict) and pen.get("id") is not None:
            room = pen_room(pen) - len(pen.get("occ") or ()) - going.get("pen:%s" % pen["id"], 0)
            out.append({"id": pen["id"], "deck": KS.deck_index(pen) + 1, "free": max(0, room),
                        "lit": not _deck_failed(hive, pen)})
    return out


def _injured(med):
    """Has she a broken bone that does not hold yet (the breaks labour raises: WP-28's med["inj"], read through its
    dev_cradle.breaks where that is merged - without it nobody breaks one)?  The rosters drop her until it does (5.6)."""
    from . import dev_cradle
    fn = getattr(dev_cradle, "breaks", None)
    return bool(fn(med)) if callable(fn) else False


def _session_end(kd, since, ah, tk):
    """Her session's end (clock s): the framework's ah["end_t"] / the index's taken end_t (F-1) when set, else her put
    time plus the kind's cap_h for a working session (the same rule), else None (no time-based end)."""
    for src in (ah, tk):
        e = _fnum((src or {}).get("end_t")) if isinstance(src, dict) else None
        if e is not None:
            return e
    if kd is not None and kd.cap_h is not None and kd.skind in ("session", "pass", "appointment") and since is not None:
        return since + kd.cap_h * GAME_HOUR
    return None


def _cand(H, hive, cs, plan, nid, sm, where, pen, now, roster_of, standing, standing_to=None):
    """One woman as alloc reads her (alloc.py's snapshot contract; appt_p, appt_to, appt_why, appt_held: the priority of
    the move standing for her, the device it goes to, why, and whether her place there is hers already)."""
    mgr = H.s.npcs
    n = mgr.active.get(nid)
    tk = sm.get("taken") or {}
    world = n is not None
    med = (n.d.get("med") if world else sm.get("med")) or {}
    med = dict(med) if isinstance(med, dict) else {}
    ah = (n.d.get("ahold") if world else None) or None
    dev, slot = where if where else (None, None)
    kind = dev.get("kind") if dev is not None else None
    kd = plan.kinds.get(kind) if kind is not None else None
    mv = cs["mv"].get(nid)
    mv_t = _fnum(mv[0]) if isinstance(mv, (list, tuple)) and mv else None
    mv_k = mv[1] if isinstance(mv, (list, tuple)) and len(mv) > 1 and isinstance(mv[1], str) else None
    taken_t = _fnum(tk.get("t"), now)
    since = _fnum((ah or {}).get("t")) if world else None
    if since is None:
        since = mv_t if (mv_t is not None and mv_k == kind) else taken_t
    elif mv_t is not None and mv_t > since and dev is not None and list(mv[1:3]) == [kind, dev.get("id")]:
        since = mv_t                                    # (her session renewed where she is: it began then)
    # the draw clock (D6): her stamp (med.draw_t) or the Cantor's own record of her last draw (cs["draw"]: kept apart
    # from its other moves - the next move of her never overwrites it - and dropped only when she leaves the hive),
    # whichever is later.  The record is the Cantor's move of her into a draw kind (_carry_out) and every decision
    # that sees her in one: then her draw is now (the clock runs from her draw's end, as a device stamping as it draws)
    rec_t = _fnum(cs["draw"].get(nid))
    seen = now if kd is not None and kd.draw else None
    put = mv_t if mv_k is not None and mv_k in plan.kinds and plan.kinds[mv_k].draw else None
    for t in (seen, put):
        if t is not None and (rec_t is None or t > rec_t):
            rec_t = t
            cs["draw"][nid] = round(t, 1)
    if rec_t is not None:
        dt0 = _fnum(med.get("draw_t"))
        if dt0 is None or rec_t > dt0:
            med["draw_t"] = rec_t
    c = {"nid": nid, "sex": sm.get("sex"), "age": sm.get("age"), "alive": bool(sm.get("alive")), "med": med,
         "body": n.body if world else None, "mind": (getattr(getattr(n, "mind", None), "emotions", None) or {})
         if world else None, "ah": ah, "ledger": (hive.get("ledger") or {}).get(nid),
         "notes": (hive.get("notes") or {}).get(nid), "skills": (n.d.get("skills") if world else sm.get("skills")),
         "town": tk.get("town") or sm.get("town"), "world": world,
         # (what the hive has had from her - read, heard out: the index's mirror, and her own record while she is in the
         # world; the rows' idx.* and taken.* rules, as _next_stop gives them)
         "idx": tk, "taken": (n.d.get("taken") if world else None) or None,
         "held_h": max(0.0, (now - taken_t) / GAME_HOUR), "moved_t": mv_t,      # (the Cantor's own moves only)
         "ties": ((sm.get("soc") or {}).get("ties") if isinstance(sm.get("soc"), dict) else None),
         "kin": [k for k in (sm.get("kin_held") or ()) if isinstance(k, str)]}
    if _injured(med):
        c["injured"] = True
    due = cs["due"].get(nid)
    if isinstance(due, dict):
        c["due"] = due                                  # (her exit came due before and could not be made: it stands)
    hush = _fnum(med.get("hush"), 0.0)
    c["call"] = bool(world and hush >= HUSH_CALL and med.get("calls"))
    if dev is not None:
        c.update({"dev": dev["id"], "kind": kind, "deck": int(_fnum(dev.get("deck"), 1.0)),
                  "hall": dev.get("hall") or dev.get("room"), "since": since})
        if kd is not None and kd.skind == "hold":
            c["st"] = "hold"
        else:
            c["st"] = "sess"
            end = _session_end(kd, since, ah, tk)
            if end is not None:
                c["end_t"] = end
            if kd is not None and kd.skind == "transit" and now - since >= CAPSULE_WAIT_H * GAME_HOUR:
                c["ask"] = "done"                       # (F3: a capsule's wait re-opens the decision at 1 gh)
        pr = dev.get("proc") or {}
        pt = _fnum(pr.get("purged_t"))
        if pt is not None and pt >= since:
            c["waive"] = ["med.hush"]                   # (F-11: her cradle vapour purged during this stay)
    elif pen is not None:
        c.update({"dev": None, "kind": None, "deck": int(_fnum(pen.get("deck"), 1.0)), "hall": None,
                  "st": "new" if not isinstance(c["ledger"], dict) else "pen"})
    ask = cs["ask"].get(nid)
    if isinstance(ask, str) and ask:
        if ask in ("replaced", "parted") and (kd is None or kind in plan.rest or kd.skind == "hold"):
            cs["ask"].pop(nid, None)                    # (she rests already: the answer is spent, no shuffle)
        else:
            c["ask"] = ask
    fl = sm.get("failing")
    if fl:
        v = fl.get("v") if isinstance(fl, dict) else (fl if isinstance(fl, str) else None)
        c["ask"] = "failing" + (":" + v if isinstance(v, str) else "")
        c["failing"] = True
    k_of = roster_of.get(nid)
    if k_of is not None:
        c["roster"], c["group"] = k_of
    if nid in standing:
        c["appt"] = True                                # (a move stands: no need moves her; only a higher prio)
        c["appt_p"] = standing[nid]
        if standing_to and standing_to.get(nid) is not None:
            c.update(_stands(hive, standing_to[nid], now))
    return c


def _prep_seats(hive, cs):
    """The women waiting at a prep seat for a Heart (5.7: its `next`), a Heart that still beats or can."""
    devs = hive.get("devices") or {}
    return {h["next"] for did, h in cs["heart"].items()
            if isinstance(h.get("next"), str) and did in devs and not devs[did].get("broken")}


def _roster_of(roster, n):
    """{nid: (kind, "work" | "sleep" | "off")} at shift n (5.6: group n % 3 works, the one before it sleeps)."""
    out = {}
    for k, gs in roster.items() if isinstance(roster, dict) else ():
        if not isinstance(gs, (list, tuple)) or len(gs) != 3:
            continue
        for i, g in enumerate(gs):
            grp = "work" if i == n % 3 else "sleep" if i == (n - 1) % 3 else "off"
            for nid in g if isinstance(g, (list, tuple)) else ():
                if isinstance(nid, str):
                    out[nid] = (k, grp)
    return out


def _scope(hive, opened=None):
    """The economy's settle-scoped cache (its device list, every stock's cap, what the hive makes) held over a
    snapshot, as the background's cursor holds it over its turn (background._eco_scope): without it every economy
    read the snapshot makes - the need vector's 'is it made here', the caps, the reserves - walks every device of the
    hive.  Nothing it caches changes within a decision.  opened: close the scope this call opened.  Read leniently:
    a ledger without the cache is simply not cached."""
    try:
        from . import economy as ECO
        sc = getattr(ECO, "_SCOPE", None)
        if not isinstance(sc, dict):
            return None
        if opened is not None:
            if opened:
                sc.pop(id(hive), None)
            return None
        if id(hive) in sc:
            return False
        sc[id(hive)] = {"devs": ECO._devs(hive)}
        return True
    except Exception:
        return None


def snapshot(H, hive, now, cs=None):
    """alloc's snapshot of a v2 hive at clock time now (alloc.py's docstring is the contract): the women it holds -
    in devices and pens, in the world and out of it, never a loose one, the gallery's or one in transit - the devices
    with their free places, the levels and the need vector, the movers, the tags, the hive's own droughts, the shift,
    the study, the ledger's mean.  Read inside the economy's per-hive scope: its public economy.scope(hive) (the I-C
    closer's) where the ledger has it, else the settle cache (_scope) - so the snapshot is cheap on either."""
    from . import economy as ECO
    sc = getattr(ECO, "scope", None)
    if isinstance(sc, type):
        with sc(hive):
            return _snapshot(H, hive, now, cs)
    tok = _scope(hive)
    try:
        return _snapshot(H, hive, now, cs)
    finally:
        _scope(hive, tok)


def _snapshot(H, hive, now, cs=None):
    from . import alloc as A
    from . import economy as ECO
    from . import background as BG
    cs = cs if cs is not None else _cs(hive)
    eco = hive["eco"]
    plan = A.plan_of(None)
    mgr = H.s.npcs
    held, pens = _place_of(hive)
    standing_to = {}
    standing = _standing(H, hive, standing_to)
    sh = _shift_rec(eco)
    roster_of = _roster_of(sh["roster"], A.shift_n(now))
    preps, calm = _prep_seats(hive, cs), A.role(plan, "calm")
    cands = []
    for nid in list(hive.get("captives") or ()):
        sm = mgr.index.get(nid)
        if sm is None or not sm.get("alive") or not isinstance(nid, str):
            continue
        where, pen = held.get(nid), pens.get(nid)
        if where is None and pen is None:
            continue                                    # (loose, the gallery's, in the Maw's passage: not the allocator's)
        if sm.get("state") == "capsule":
            continue
        try:
            c = _cand(H, hive, cs, plan, nid, sm, where, pen, now, roster_of, standing, standing_to)
            if nid in preps and c.get("kind") in calm and now - _fnum(c.get("since"), now) < PREP_H * GAME_HOUR:
                c["prep"] = True                        # (the next Heart at her prep seat: she keeps it until fetched)
            cands.append(c)
        except Exception:
            errors.report("the Cantor v2: reading a woman", who=nid)
    devs = _devices_snap(H, hive)
    levels = levels_of(H, hive, now, cands)
    needs = needs_of(H, hive, now, levels)
    keepers = 0
    busy = {o.get("by") for o in hive.get("orders") or () if isinstance(o, dict) and o.get("by")
            and now - _fnum(o.get("bt"), -1e18) < 90.0}
    for uid in hive.get("units") or ():
        u = mgr.active.get(uid)
        if u is not None and (mgr.index.get(uid) or {}).get("hcaste") == "keeper" and getattr(u, "alive", True) \
                and uid not in busy:
            keepers += 1
    callers = A.role(plan, "call")
    caller = any(d.get("kind") in callers and _dev_usable(hive, d) for d in (hive.get("devices") or {}).values())
    calls = A.CALL_MAX if caller and _fnum(((eco.get("line") or {}).get("sap")), 0.0) >= A.CALL_SAP else 0
    try:
        bg = BG.io_moves(H, hive)
    except Exception:
        bg = A.IO_MOVES
    snap = {"now": now, "doctrine": hive.get("doctrine"), "size": hive.get("size"), "cands": cands, "devices": devs,
            "pens": _pens_snap(hive), "levels": levels, "needs": needs,
            "movers": A.movers({"world": keepers, "calls": calls, "bg": bg}),
            "tags": dict(eco.get("sab") or {}), "care_critical": ECO.care_critical(hive, now),
            "shift": {"n": sh.get("n"), "cut": bool(sh.get("cut")), "roster": dict(sh["roster"])},
            "study": dict(eco.get("study") or {}), "hive": hive, "stale_alloc": bool(eco.get("stale_alloc")),
            "orders": list(hive.get("orders") or ())}
    return snap


def levels_of(H, hive, now, cands=()):
    """The levels alloc's need vector and shift targets read (alloc.need_vector's inputs), from the ledger and what
    only the Cantor knows: the goods in transit (logistics.pipeline: trays, belts, gullets, capsules - WP-15) and the
    sessions scheduled (the Thorn's primed titre x 3 serum, the Bloom's mobilising women x 1 bloom), a planned launch,
    the deck's disquiet, the crowned work per deck, the newcomers, the knowledge needs."""
    from . import economy as ECO
    from . import logistics as LOGI
    eco = hive["eco"]
    pw = eco.get("power") or {}
    line = dict(eco.get("line") or {})
    line["reach"] = _fnum(hive.get("reach"), 0.5)
    stock = {r: ECO.stock_of(hive, r) for r in (eco.get("stock") or {})}
    stock["lumen"] = ECO.lumen_total(hive)
    occ = ECO.occupancy(H, hive)
    try:
        target = ECO._targets(hive, occ)                # (the ledger's own targets: one formula, ECONOMY 2.2)
    except Exception:
        target = {}
    pipe = {}
    try:
        for r, x in LOGI.pipeline(hive).items():
            pipe[r] = pipe.get(r, 0.0) + float(x)
    except Exception:
        pass
    titres = 0.0
    mob = 0
    for c in cands:
        med = c.get("med") or {}
        dose = med.get("dose") if isinstance(med.get("dose"), dict) else {}
        if _fnum(dose.get("t")) is not None and not dose.get("press") and not dose.get("bar"):
            titres += max(0.0, min(1.0, _fnum(med.get("titre"), 0.0)))     # (primed: her titre x 3 serum to come)
        mb = med.get("mob") if isinstance(med.get("mob"), dict) else {}
        if _fnum(mb.get("t")) is not None and not mb.get("bar") and now - mb["t"] < (MOB_H + 4.0) * GAME_HOUR:
            mob += 1                                                            # (mobilising: a bloom to come)
    if titres:
        pipe["serum"] = pipe.get("serum", 0.0) + 3.0 * titres
    if mob:
        from . import alloc as A
        plan = A.plan_of(None)
        for k in A.role(plan, "tonic"):             # (the Bloom's product: its row's main make)
            res = plan.kinds[k].main
            if res:
                pipe[res] = pipe.get(res, 0.0) + 1.0 * mob
    hearts = [d for d in (hive.get("devices") or {}).values()
              if "flow" in ((ECO.row(d.get("kind")) or {}).get("makes") or {}) and not d.get("broken")]
    heart = None if not hearts else any(any(d.get("occ") or ()) for d in hearts)
    plan = (eco.get("missions_v2") or {}).get("launch_plan")
    launch_h = None
    if isinstance(plan, dict) and _fnum(plan.get("t")) is not None:
        launch_h = (plan["t"] - now) / GAME_HOUR
    amb = eco.get("amb") if isinstance(eco.get("amb"), list) else [{}, {}, {}]
    disquiet = [(_fnum((a or {}).get("disquiet"), 0.0) if isinstance(a, dict) else 0.0) for a in amb[:3]]
    crowned = [False, False, False]
    for d in (hive.get("devices") or {}).values():
        r = ECO.row(d.get("kind"))
        if r is not None and r.get("crowned") and any(d.get("occ") or ()):
            crowned[KS.deck_index(d)] = True
    modelled = set()
    for d in (hive.get("devices") or {}).values():
        if d.get("broken"):
            continue
        r = ECO.row(d.get("kind"))
        if r is not None:
            modelled.update(k for k in (r.get("makes") or {}) if k != "_how")
    modelled.add("lumen")
    newcomers = sum(1 for c in cands if c.get("st") == "new")
    stale = [c for c in cands if isinstance(c.get("ledger"), dict)]
    stale_d = 0.0
    if stale:
        ages = [(now - _fnum(c["ledger"].get("t"), now)) / GAME_DAY for c in stale]
        stale_d = max(0.0, max(ages))
    know = {"missions_2d": sum(1 for m in hive.get("missions") or () if m.get("state") in ("out", "work", "wait")),
            "masks_2d": sum(1 for m in hive.get("missions") or () if m.get("kind") == "lure"),
            "target_towns": bool(hive.get("known")), "newcomer": newcomers > 0, "stale_d": stale_d}
    return {"stock": stock, "cap": dict(ECO.caps(hive)), "debt": dict(eco.get("debt") or {}), "target": target,
            "pipeline": pipe, "bank": list(pw.get("bank") or [1.0] * 3), "band": list(pw.get("band") or []),
            "need_pu": sum(_fnum(x, 0.0) for x in pw.get("need") or ()), "gen_pu": _fnum(pw.get("gen"), 0.0),
            "lumen": _fnum(stock.get("lumen"), 0.0), "line": line, "now": now, "alarm": _fnum(hive.get("alarm"), 0.0),
            "heart": heart, "launch_h": launch_h, "disquiet": disquiet, "crowned": crowned,
            "newcomers": newcomers, "growth_queued": bool(((eco.get("growth") or {}).get("queue"))),
            "know": know, "modelled": sorted(modelled)}


def needs_of(H, hive, now, levels=None):
    """The Cantor's need vector (5.2): the ledger's own (economy.needs - its targets, its power anticipation, its
    brown-out rule) with what only the Cantor knows folded in through alloc.need_vector over the same targets: the goods
    in transit and the sessions scheduled lower a stock's need (never raise it), a planned launch raises the charge's,
    and the calm, light and knowledge needs.  The ichor target reads no wound (F1(6))."""
    from . import alloc as A
    from . import economy as ECO
    base = ECO.needs(H, hive)
    lv = levels if levels is not None else levels_of(H, hive, now)
    nv = A.need_vector(lv)
    out = dict(base)
    target = lv.get("target") or {}
    for k, x in nv.items():
        if k in target:
            out[k] = min(_fnum(base.get(k), x), x) if k in base else x
        elif k == "charge":
            out[k] = max(_fnum(base.get(k), 0.0), x)
        elif k not in out:
            out[k] = x
    waiting = any(m.get("state") == "wait" for m in hive.get("missions") or () if isinstance(m, dict))
    if waiting:
        out["serum"] = max(_fnum(out.get("serum"), 0.0), 0.6)     # (a unit waits for its dose: the press is wanted)
    return {k: round(_fnum(x, 0.0), 4) for k, x in out.items()}


# ---------------------------------------------------------------------- the special allocations (5.7)
def specials(snap, cs, now, rng=None, D=None):
    """The special allocations (economy_minds.md 5.7) as appointments for alloc.allocate's step 1, each through the
    gates there (the full gate; the Heart's F1(3) gate; never while a tag lasts unless a swap): the Heart (the next
    heart 1 gh before the cap, a prep seat at a Consoler, the handover; a vacant or stopped heart refilled), the Yoke's
    pairs from ties, the Thorn's press at her peak, the Bloom's tonic plan and collections, the Consoler's frantic and
    prep seats, the Carousel's newcomers then the stalest ledgers, and the prep seats' next devices (`after`).
    Pure over the snapshot and the Cantor's record (cs, updated with what it planned).  D: the decision already read
    from this snapshot (alloc._Decision; read here when not given) - only read, never a place taken."""
    from . import alloc as A
    if D is None or D.snap is not snap:
        D = A._Decision(snap, now, rng)
    out = []
    taken = set()
    for fn in (_plan_hearts, _plan_after, _plan_pairs, _plan_thorn, _plan_bloom, _plan_consoler, _plan_carousel):
        try:
            for ap in fn(D, snap, cs, now) or ():
                if ap.get("nid") in taken:
                    continue
                taken.add(ap.get("nid"))
                if ap.get("pair") is not None:
                    taken.add(ap["pair"])
                out.append(ap)
        except Exception:
            errors.report("the Cantor v2: a special allocation (%s)" % fn.__name__)
    return out


def _ready(D, c):
    """A woman the hive may plan for now: an adult woman (target_ok), alive, with no move standing, holding or
    finished (never pulled out of a session early), not failing."""
    if not target_ok(c.get("sex"), c.get("age")) or not c.get("alive", True) or c.get("appt") or c.get("failing"):
        return False
    st = c.get("st")
    if st == "sess" and not (c.get("ask") == "done" or _fnum(c.get("end_t"), D.now + 1.0) <= D.now):
        return False
    return st in ("hold", "pen", "new", "sess", "done")


def _devs_of(D, kinds):
    return [d for d in D.devs if d.get("kind") in kinds]


def _plan_hearts(D, snap, cs, now):
    """The Heart (5.7 with F1(3)): each heart device's occupant against its cap - 1 gh before it (or at once when the
    floor asks, her session is done or she is eased) the next heart is chosen, best nerve x calm x rested among those
    through the Heart's one gate (alloc.heart_fit: heart_ok and the Heart row's own entry - the gate allocate holds
    too, so the woman chosen is one it will move), never relaxed; she is sent to a Consoler's prep seat first when one
    is free (prio 3, `after` = the heart, the seat's own gate: the Consoler's entry is for the frantic), then the
    handover: the outgoing woman out ("handover", to rest) and the new one in (a swap, prio 3).  A vacant heart
    (after a stop or a handover's release) takes the chosen woman at once - through the same gate.  A handover under
    way is never planned again: while the outgoing woman's move out stands, or the next heart's move to the Heart or
    to her prep seat stands, the Cantor waits (the same move made again would reset her Keeper's order, or push her
    pending move back every decision; out of the world the next heart's move follows once the Heart is empty - the
    background cannot reserve a place still held).  Nobody through the gate: nothing - the heat main's consumers run
    on the comfort lamps (economy.py)."""
    from . import alloc as A
    plan = D.plan
    hearts = [d for d in D.devs if d.get("kind") in plan.hearts and not d.get("broken")]
    if not hearts:
        return []
    by_dev = {}
    for c in D.women:
        if c.get("kind") in plan.hearts and c.get("dev") is not None:
            by_dev.setdefault(c.get("dev"), []).append(c)
    rec = cs["heart"]
    out = []
    used = set()
    calm = A.role(plan, "calm")
    consolers = [d for d in D.devs if d.get("kind") in calm and d.get("free", 0) > 0 and _usable_rec(d)]
    seats = {d.get("id") for d in D.devs if d.get("kind") in calm}
    ranked = []
    fits = {}

    def pick(kd, cur):
        """The best woman by nerve x calm x rested through the Heart's gate, not already used: the ready women ranked
        once a decision, the gate tested lazily in that order (cached a kind and a woman)."""
        if not ranked:
            ws = [c for c in D.women if c.get("kind") not in plan.hearts and _ready(D, c)]
            ranked.extend(sorted(ws, key=lambda c: (-_heart_score(D, c), D.shuf_rank.get(id(c), 0))))
            ranked.append(None)                         # (ranked once, even when nobody is ready)
        for c in ranked:
            if c is None:
                break
            if c.get("nid") in used or c is cur:
                continue
            key = (kd.key, id(c))
            ok = fits.get(key)
            if ok is None:
                ok = fits[key] = A.heart_fit(D, kd, c)
            if ok:
                return c
        return None
    for d in hearts:
        did = d.get("id")
        kd = plan.kinds[d.get("kind")]
        h = rec.setdefault(did, {})
        occ = by_dev.get(did) or []
        cur = occ[0] if occ else None
        nxt = D.by_nid.get(h.get("next"))
        if nxt is not None and nxt.get("appt") and not nxt.get("failing") and (
                nxt.get("appt_to") == did or nxt.get("appt_to") in seats or
                (nxt.get("appt_to") is None and _fnum(h.get("prepped")) is not None
                 and now - h["prepped"] < STALE_PRIO_H * GAME_HOUR)):
            used.add(nxt.get("nid"))
            continue                                    # (the next heart on her way to the Heart or her seat)
        if cur is not None and cur.get("appt"):
            if nxt is not None:
                used.add(nxt.get("nid"))
            continue                                    # (her move out stands: the Heart empties, then the next)
        due = cur is None
        if cur is not None:
            end = _fnum(cur.get("end_t"))
            ask = cur.get("ask") or ""
            due = (end is not None and now >= end - HEART_LEAD_H * GAME_HOUR) or ask.startswith("failing") \
                or ask == "done" or bool((cur.get("ah") or {}).get("ease")) or cur.get("st") == "done"
        if not due:
            continue
        if nxt is None or nxt.get("nid") in used or not _heart_pick_ok(D, kd, nxt):
            nxt = pick(kd, cur)
            if nxt is None:
                h.pop("next", None)
                continue                                # (nobody passes: the Heart waits; the comfort lamps warm)
            h["next"] = nxt.get("nid")
            h["chosen_t"] = round(now, 1)
        used.add(nxt.get("nid"))
        at_prep = nxt.get("kind") in calm
        if cur is not None and consolers and not at_prep and not h.get("prepped"):
            out.append({"nid": nxt.get("nid"), "kind": consolers[0].get("kind"), "why": "prep", "prio": 3,
                        "after": did, "gate": []})
            h["prepped"] = round(now, 1)
            continue
        if cur is None:
            out.append({"nid": nxt.get("nid"), "dev": did, "why": "heart", "prio": 3})
        else:
            end = _fnum(cur.get("end_t"))
            ask = cur.get("ask") or ""
            go = end is None or now >= end - 0.25 * GAME_HOUR or ask.startswith("failing") or ask == "done" \
                or bool((cur.get("ah") or {}).get("ease")) or cur.get("st") == "done"
            if go:
                out.append({"nid": nxt.get("nid"), "dev": did, "why": "handover", "prio": 3,
                            "swap": cur.get("nid"), "swap_why": "handover"})
    return out


def _usable_rec(d):
    return not (d.get("broken") or d.get("jam") or d.get("fault") or d.get("on", True) is False)


def _heart_pick_ok(D, kd, c):
    """The chosen next heart still fit to go: ready (or at her prep seat), and still through the Heart's one gate
    (alloc.heart_fit - the gate allocate holds: a woman it would refuse is never kept as the next)."""
    from . import alloc as A
    at_seat = c.get("kind") in A.role(D.plan, "calm") and target_ok(c.get("sex"), c.get("age")) \
        and c.get("alive", True) and not c.get("failing")
    return (_ready(D, c) or at_seat) and A.heart_fit(D, kd, c)


def _heart_score(D, c):
    """nerve x calm x rested (5.7): her nerve as the ledger knows it, her calm (1 - fear; 0.5 unseen), rested."""
    gd, led = D.known_of(c)
    nerve = _fnum((gd or {}).get("nerve"), 0.0) if isinstance(gd, dict) else 0.0
    mind = c.get("mind")
    calm = 0.5 if mind is None else 1.0 - max(0.0, min(1.0, _fnum(KS._get(mind, "fear", 0.0), 0.0)))
    med = c.get("med") or {}
    body = c.get("body")
    e = _fnum(KS._get(body, "energy", 1.0), 1.0) if body is not None else 1.0
    rested = max(0.0, min(1.0, e)) * (1.0 - max(0.0, min(1.0, _fnum(med.get("strain"), 0.0))))
    return nerve * calm * rested


def _plan_after(D, snap, cs, now):
    """The prep seats' next devices (5.8 `after`): a woman sat at a Consoler for her prep (or calm there, or done)
    goes on to the device she was prepared for - a Heart's handover comes from _plan_hearts; any other after is an
    appointment (prio 2) through that device's gates."""
    from . import alloc as A
    out = []
    plan = D.plan
    calm = A.role(plan, "calm")
    for nid, a in list(cs["after"].items()):
        c = D.by_nid.get(nid)
        if c is None or not isinstance(a, dict):
            cs["after"].pop(nid, None)
            continue
        dev = D.dev_by_id.get(a.get("dev"))
        if dev is None or dev.get("kind") in plan.hearts:
            if dev is None:
                cs["after"].pop(nid, None)
            continue
        if c.get("kind") not in calm or c.get("appt"):
            if now - _fnum(a.get("t"), now) > STALE_H * GAME_HOUR:
                cs["after"].pop(nid, None)              # (she never reached her seat: the plan lapses)
            continue
        fear = _fnum(KS._get(c.get("mind"), "fear", 0.0), 0.0) if c.get("mind") is not None else 0.0
        if c.get("st") == "done" or fear < 0.25 or now - _fnum(c.get("since"), now) >= 0.5 * GAME_HOUR:
            kd = plan.kinds.get(dev.get("kind"))
            tries = int(_fnum(a.get("n"), 0.0))
            if kd is None or tries >= AFTER_TRIES or not D.take_at(kd.key, dev["id"], take=False) \
                    or not A._gate_ok(D, kd, c):
                cs["after"].pop(nid, None)              # (her device would refuse her - full, her gate - or never
                continue                                #  took her: the plan lapses, her own exits take her on)
            a["n"] = tries + 1
            why = a.get("why") if isinstance(a.get("why"), str) else None
            out.append({"nid": nid, "dev": dev["id"], "why": why or "after", "prio": 2})
    return out


def _plan_pairs(D, snap, cs, now):
    """The Yoke's pairs from ties (5.7): while the rosters do not staff it, each beam with both ends free takes the
    best pair - both rested (its gate), a tie >= 0.5 or kin, never a parted pair, by bond x mean tone - when the
    Yoke is wanted.  A pair defiant together for 1 gh of a shift is parted for good (parted(): the notes both ways,
    both to rest): the device reports it (dev proc.defy = {"pair": [a, b], "s": clock s, "shift": n})."""
    from . import alloc as A
    plan = D.plan
    out = []
    if not plan.pairs:
        return out
    # the defiant pairs parted (their devices' reports)
    for d in snap.get("devices") or ():
        if d.get("kind") not in plan.pairs:
            continue
        rd = (snap.get("hive") or {}).get("devices", {}).get(d.get("id")) if isinstance(snap.get("hive"), dict) else None
        defy = ((rd or {}).get("proc") or {}).get("defy") if isinstance(rd, dict) else None
        if isinstance(defy, dict) and _fnum(defy.get("s"), 0.0) >= GAME_HOUR and \
                defy.get("shift") in (None, A.shift_n(now)) and isinstance(defy.get("pair"), (list, tuple)) \
                and len(defy["pair"]) == 2 and not defy.get("parted"):
            a, b = defy["pair"]
            if isinstance(a, str) and isinstance(b, str):
                _part(snap.get("hive"), cs, a, b, now)
                defy["parted"] = round(now, 1)
    if D.rosters or D.tagged:
        return out
    want = A.wants(snap.get("needs") or {}, snap)
    for k in plan.pairs:
        if _fnum(want.get(k), 0.0) < A.THRESHOLD:
            continue
        beams = [p for p in D.free.get(k) or () if p[3] >= 2]
        if not beams:
            continue
        kd = plan.kinds[k]
        ctxs = {}

        def ok(c, kd=kd):
            if not _ready(D, c) or c.get("kind") in plan.pairs:
                return False
            ctx = ctxs.get(id(c)) or D.ctx(c)
            return A._work_ok(D, kd, c, ctx)
        for a, b, sc in A.pairs(D.women, ok=ok, n=len(beams)):
            out.append({"nid": a.get("nid"), "pair": b.get("nid"), "kind": k, "why": "pair", "prio": 1})
    return out


def _plan_thorn(D, snap, cs, now):
    """The Thorn's press (5.7): an appointment at her titre's peak +- 12 gh (med.dose.peak, else the dose's time plus
    the peak a first dose or a booster reaches), never pressed twice for one dose (dose.press), never barred."""
    from . import alloc as A
    out = []
    kinds = list(A.role(D.plan, "press"))
    if not kinds or not _devs_of(D, kinds):
        return out
    for c in D.women:
        if not _ready(D, c) or c.get("kind") in kinds:
            continue
        dose = (c.get("med") or {}).get("dose")
        if not isinstance(dose, dict) or dose.get("press") or dose.get("bar") or _fnum(dose.get("t")) is None:
            continue
        peak = _fnum(dose.get("peak"))
        if peak is None:
            n = int(_fnum(dose.get("n"), 1.0))
            peak = dose["t"] + (TITRE_PEAK_H[0] if n <= 1 else TITRE_PEAK_H[1]) * GAME_HOUR
        if abs(now - peak) <= PRESS_WINDOW_H * GAME_HOUR:
            out.append({"nid": c.get("nid"), "kind": kinds[0], "why": "press", "prio": 2})
    return out


def _plan_bloom(D, snap, cs, now):
    """The Bloom's tonic plan (5.7): while the hive needs bloom and fewer women mobilise than the free bed cycles of the
    next 3 days, the best marrow grade among the eligible gets a tonic visit (0.2 gh: the prick through the sleeve -
    a draw on the daily budget, D6) and returns; at marrow >= 0.8 (48 gh after) the collection appointment."""
    from . import alloc as A
    out = []
    kinds = list(A.role(D.plan, "tonic"))
    devs = _devs_of(D, kinds)
    if not kinds or not devs:
        return out
    k = kinds[0]
    mobilising = []
    for c in D.women:
        mob = (c.get("med") or {}).get("mob")
        if isinstance(mob, dict) and _fnum(mob.get("t")) is not None and not mob.get("bar"):
            mobilising.append(c)
            if _ready(D, c) and c.get("kind") != k and now - mob["t"] >= MOB_H * GAME_HOUR:
                out.append({"nid": c.get("nid"), "kind": k, "why": "collect", "prio": 2})
    need = _fnum((snap.get("needs") or {}).get(D.plan.kinds[k].main), 0.0)
    cycles = sum(int(_fnum(d.get("slots"), 1.0)) for d in devs if _usable_rec(d)) * \
        max(1, int(BLOOM_HORIZON_D * 24.0 / BLOOM_CYCLE_H))
    live = [c for c in mobilising if now - _fnum(c["med"]["mob"]["t"], now) < (MOB_H + 4.0) * GAME_HOUR]
    if need <= 0.0 or len(live) >= cycles:
        return out
    gate = [["med.plasma", "<", 0.2], ["med.mob.n", "<", 3], ["med.mob.days", ">=", 20],
            ["med.mob.bar", "is", False]] + list(A.DRAW_RULE)
    fn = KS.compile_rule(gate)
    best = None
    for c in D.women:
        if not _ready(D, c) or c.get("kind") == k or c in mobilising:
            continue
        med = c.get("med") or {}
        if not fn(D.ctx(c)):
            continue
        body = c.get("body")
        if body is not None and _fnum(KS._get(body, "temp", 37.0), 37.0) >= 37.5:
            continue                                    # (no fever)
        gd, led = D.known_of(c)
        mg = _fnum((led or {}).get("marrow"), D.mean("ledger.marrow")) if isinstance(led, dict) else D.mean("ledger.marrow")
        key = (mg, -D.shuf_rank.get(id(c), 0))
        if best is None or key > best[0]:
            best = (key, c)
    if best is not None:
        out.append({"nid": best[1].get("nid"), "kind": k, "why": "tonic", "prio": 1, "gate": gate})
    return out


def _plan_consoler(D, snap, cs, now):
    """The Consoler (5.7, 6.5): the frantic (fear >= 0.6) in the world near a free alcove - one a decision an alcove -
    with `after` = the device she leaves (back to it, through its gates, once calm)."""
    from . import alloc as A
    out = []
    calm = A.role(D.plan, "calm")
    alcoves = [d for d in D.devs if d.get("kind") in calm and d.get("free", 0) > 0 and _usable_rec(d)]
    if not alcoves:
        return out
    free = sum(int(d.get("free", 0)) for d in alcoves)
    frantic = []
    for c in D.women:
        if not c.get("world") or c.get("kind") in calm or c.get("appt") or c.get("failing"):
            continue
        if not target_ok(c.get("sex"), c.get("age")):
            continue
        fear = _fnum(KS._get(c.get("mind"), "fear", 0.0), 0.0) if c.get("mind") is not None else 0.0
        if fear >= FRANTIC and any(d.get("deck") == c.get("deck") for d in alcoves):
            frantic.append((-fear, D.shuf_rank.get(id(c), 0), c))
    frantic.sort(key=lambda e: e[:2])
    for _, _, c in frantic[:free]:
        ap = {"nid": c.get("nid"), "kind": alcoves[0].get("kind"), "why": "frantic", "prio": 1}
        if c.get("dev") is not None and c.get("st") == "sess":
            ap["after"] = c.get("dev")
        out.append(ap)
    return out


def _plan_carousel(D, snap, cs, now):
    """The Grading Carousel (5.7): newcomers first, then the stalest ledgers (over 3 game days; 2 in an archive hive),
    as its cradles free up - a light pass (prio 0)."""
    from . import alloc as A
    out = []
    kinds = list(A.role(D.plan, "grade"))
    devs = _devs_of(D, kinds)
    if not kinds or not devs:
        return out
    free = sum(int(d.get("free", 0)) for d in devs if _usable_rec(d))
    if free <= 0:
        return out
    pool = []
    for c in D.women:
        if not _ready(D, c) or c.get("kind") in kinds or c.get("st") == "sess":
            continue
        led = c.get("ledger")
        if c.get("st") == "new" or not isinstance(led, dict):
            pool.append((0, 0.0, D.shuf_rank.get(id(c), 0), c))
        elif not D.fresh(led):
            pool.append((1, _fnum(led.get("t"), 0.0), D.shuf_rank.get(id(c), 0), c))
    pool.sort(key=lambda e: e[:3])
    for _, _, _, c in pool[:free]:
        out.append({"nid": c.get("nid"), "kind": kinds[0], "why": "grade", "prio": 0})
    return out


# ---------------------------------------------------------------------- the shift change (5.6)
def _shift(H, hive, cs, snap, now, rng):
    """At a shift change (with the rosters running: a Somnarium built, its clock not cut) the new roster (alloc.rosters)
    is kept in eco["shift"] and its moves join the shift's waiting list, eco["cantor"]["shq"]: {"n", "q": [[nid, kind,
    why, fallback kinds]], "pairs": {nid: her partner}, "pool": [the women taken from the pool]}.  alloc.allocate serves
    the list at this decision and at every one after it (snap["shift_wait"], alloc._waiting): behind the exits and the
    appointments, before the needs, within the movers' budget (out of the world background.io_moves: WP-17's routed
    rule), each woman looked at again as she is by then.  A "to work" entry ends with its shift; a "to sleep" one stays
    until she is off the line - a whole shift passed over is no reason to leave her there."""
    from . import alloc as A
    sh = _shift_rec(hive["eco"])
    n = A.shift_n(now)
    if not A.rosters_run(snap):
        sh["n"] = n
        cs.pop("shq", None)
        return
    if sh.get("n") != n or not sh["roster"]:
        ro = A.rosters(snap, rng, now)
        sh["n"], sh["t"], sh["roster"] = n, round(now, 1), ro.get("roster") or {}
        q = [[m.nid, m.kind, m.why, [k for k in (m.fb or ()) if isinstance(k, str)]]
             for m in list(ro.get("moves") or ()) + list(ro.get("wait") or ())]
        listed = {e[0] for e in q}
        of = _roster_of(sh["roster"], n)
        late = [e for e in _shift_q(cs) if e[2] == "to sleep" and e[0] not in listed
                and (of.get(e[0]) or (None, None))[1] != "work"]
        cs["shq"] = {"n": n, "q": late + q, "pairs": dict(ro.get("pairs") or {}), "pool": list(ro.get("pool") or ())}
        for c in snap["cands"]:                         # (this decision reads the new roster: a woman waiting for her
            c.pop("roster", None)                       #  seat is no need's)
            c.pop("group", None)
            if c.get("nid") in of:
                c["roster"], c["group"] = of[c["nid"]]
        snap["shift"] = {"n": n, "cut": bool(sh.get("cut")), "roster": dict(sh["roster"])}
    if _shift_q(cs):
        snap["shift_wait"] = cs["shq"]
    else:
        cs.pop("shq", None)


def _shift_q(cs):
    """The entries of the shift's waiting list ([nid, kind, why, fallback kinds]), a saved record's junk left out."""
    q = cs["shq"].get("q") if isinstance(cs.get("shq"), dict) else None
    return [e for e in q if isinstance(e, (list, tuple)) and len(e) == 4 and all(isinstance(x, str) for x in e[:3])] \
        if isinstance(q, (list, tuple)) else []


def _shift_left(cs, D, moved):
    """The shift's waiting list after a decision: whoever was moved (by it or by anything else) and whoever's entry is
    over (alloc: gone, off the line, no longer fit for it) leaves it; the rest wait on."""
    if not isinstance(cs.get("shq"), dict):
        return
    left = [list(e) for e in _shift_q(cs) if e[0] not in moved and e[0] not in D.shift_over]
    if left:
        cs["shq"]["q"] = left
    else:
        cs.pop("shq", None)


# ---------------------------------------------------------------------- carrying the moves out (5.8, 9.4)
def order(hive, o):
    """An order for a Keeper (5.8): {"id", "to", "why", "t", "prio", "fb", "after", "call", "legs", ...} - a higher
    prio replaces a lower one for the same woman (v1 kept the first: a stale gallery order blocked a rotation); a
    higher one standing refuses it.  Returns the order or a refusal."""
    orders = hive.get("orders")
    if not isinstance(orders, list):
        orders = hive["orders"] = []
    prio = _fnum(o.get("prio"), 1.0)
    mine = [x for x in orders if isinstance(x, dict) and x.get("id") == o.get("id")]
    if any(_fnum(x.get("prio"), 1.0) > prio for x in mine):
        return "an order stands"
    orders[:] = [x for x in orders if not (isinstance(x, dict) and x.get("id") == o.get("id"))]
    orders.append(o)
    return o


def _carry_out(H, hive, cs, snap, moves, now):
    """The moves of a decision carried out: a renewal in place (no mover) restarts her session where she is, her clock
    with it; in the world an order for a Keeper (5.8: prio, fb, after, call); out of it a pending move through the
    background (background.move: its ETA the legs' time, the slot reserved - never an instant put), landing no sooner
    than the end of a session planned ahead (_lands_from); a pen (alloc.PEN) likewise (_to_pen); a woman the hive may
    not keep ("not ours": target_ok failed - the framework's G4 makes it unreachable) is let go.  The appointments'
    `after` rides on the order and is remembered for the prep seat.  Returns the nids moved."""
    from . import background as BG
    from . import alloc as A
    mgr = H.s.npcs
    plan = A.plan_of(None)
    apps = {(a.get("nid"), a.get("why")): a for a in snap.get("appointments") or () if isinstance(a, dict)}
    by_nid = {c.get("nid"): c for c in snap.get("cands") or ()}
    moved = set()
    for m in moves:
        nid = m.nid
        c = by_nid.get(nid) or {}
        try:
            if m.dest is None:
                if m.why == "not ours":
                    errors.report("the Cantor v2: a woman the hive may not hold was let go", who=nid)
                    if mgr.active.get(nid) is not None:
                        H.devices.release(mgr.active[nid], "admin")
                    else:
                        H.devices.release_record(nid, "admin")
                    moved.add(nid)
                continue
            if m.via is None and m.dest == c.get("dev"):
                cs["mv"][nid] = [round(now, 1), m.kind, m.dest]  # (her session renewed where she is)
                _renewed(H, hive, nid, m.dest)
                if m.kind in plan.kinds and plan.kinds[m.kind].draw:
                    cs["draw"][nid] = round(max(now, _fnum(cs["draw"].get(nid), now)), 1)
                moved.add(nid)
                continue
            ap = apps.get((nid, m.why)) or {}
            fb = [k for k in (m.fb or ()) if isinstance(k, str)]
            if m.kind == A.PEN and nid not in mgr.active:
                got = _to_pen(H, hive, nid, m, now)
                ok = isinstance(got, dict)
            elif nid in mgr.active:
                o = {"id": nid, "to": m.dest, "why": m.why, "t": round(now, 1), "prio": int(m.prio), "fb": fb,
                     "after": ap.get("after"), "call": (c.get("hall") or "call") if m.via == "calls" else None,
                     "legs": None}
                if m.end_t is not None:
                    o["end_t"] = round(float(m.end_t), 1)
                got = order(hive, o)
                ok = isinstance(got, dict)
            else:
                got = BG.move(H, hive, nid, m.dest, why=m.why, prio=int(m.prio), fb=fb, now=now, end_t=m.end_t)
                ok = isinstance(got, dict) and "eta" in got
                if ok:
                    _lands_from(got, _ends_ahead(c, m, now, bool(ap)))
            if ok:
                t = _fnum(got.get("eta"), now) if isinstance(got, dict) else now
                cs["mv"][nid] = [round(t, 1), m.kind]
                cs["ask"].pop(nid, None)
                if (m.kind in plan.kinds and plan.kinds[m.kind].draw) or \
                        (c.get("kind") in plan.kinds and plan.kinds[c["kind"]].draw):
                    # (D6: her draw clock - moved into a draw kind, or out of one: there until the move lands)
                    cs["draw"][nid] = round(max(t, _fnum(cs["draw"].get(nid), t)), 1)
                if c.get("kind") in plan.hearts and isinstance(c.get("dev"), str):
                    # (the Cantor's own order to lead the Heart's woman out - a handover, her exit, the floor's ask,
                    #  her session's end - stands since now.  It is no handover yet: that is the hive's own hand
                    #  leading her away, _hearts_seen and the Heart's on_free; whoever else takes her first stops it)
                    cs["heart"].setdefault(c["dev"], {})["released"] = round(now, 1)
                if ap.get("after"):
                    cs["after"][nid] = {"dev": ap["after"], "why": "after", "t": round(now, 1)}
                else:
                    cs["after"].pop(nid, None)          # (a prep seat's plan is spent: carried out, or she went on)
                moved.add(nid)
        except Exception:
            errors.report("the Cantor v2: carrying out a move", who=nid)
    return moved


def _ends_ahead(c, m, now, booked=False):
    """The end of a session that was still running when her move was planned (alloc's look-ahead: out of the world a
    session that ends before the next decision is planned for at this one), for the moves that wait for it - to rest, to
    a need, to an appointment or a shift, a handover; None for whatever takes her out of it at once (an exit rule, the
    floor, an answer, the shift's end)."""
    end = _fnum(c.get("end_t"))
    if c.get("st") != "sess" or end is None or end <= now or c.get("failing"):
        return None
    why = m.why if isinstance(m.why, str) else ""
    return end if booked or why in ("done", "to work", "handover") or why.startswith("need:") else None


def _lands_from(mv, t):
    """A pending move begun later, so that it lands at t and no sooner (its legs with it): she is at work until then."""
    late = 0.0 if t is None else t - _fnum(mv.get("eta"), t)
    if late <= 0:
        return
    mv["eta"] = round(mv["eta"] + late, 1)
    for lg in mv.get("legs") or ():
        for k in ("t0", "t1"):
            lg[k] = round(_fnum(lg.get(k), 0.0) + late, 1)


def _to_pen(H, hive, nid, m, now):
    """Out of the world, a woman to a pen: a pending move by the legs of the way there where the background makes one
    (background.to_pen: WP-30's), else an order the hive's background carries out at its next beat
    (alien_mind._bg_orders).  Returns the move, the order, or a refusal."""
    from . import background as BG
    fn = getattr(BG, "to_pen", None)
    if callable(fn):
        return fn(H, hive, nid, why=m.why, prio=int(m.prio), now=now)
    BG.cancel(H, hive, nid)                             # (her pending move of a lower prio, if she has one)
    return order(hive, {"id": nid, "to": m.dest, "why": m.why, "t": round(now, 1), "prio": int(m.prio), "fb": []})


def _renewed(H, hive, nid, dev_id):
    """Her session renewed where she is: her clock runs afresh (Devices.new_session, F-1: her end was the old session's,
    and half a game hour past it the restraints open, audit F3)."""
    fn = getattr(H.devices, "new_session", None)
    dev = (hive.get("devices") or {}).get(dev_id)
    if not callable(fn) or dev is None or nid not in (dev.get("occ") or ()):
        return
    n = H.s.npcs.active.get(nid)
    med = n.d.get("med") if n is not None else (H.s.npcs.index.get(nid) or {}).get("med")
    fn(hive, dev, dev["occ"].index(nid), med)


# ---------------------------------------------------------------------- orders kept (5.8) and asks
def _orders_v2(H, hive, cs, now):
    """The orders for Keepers kept honest (5.8): stale after a game day, or 2 gh at prio >= 2 (re-decided at the next
    decision); dropped for a woman dead, gone or no longer the hive's; for a woman who left the world the background
    adopts them as pending moves (background.adopt, at the beat).  F3: a woman docked in a capsule (a transit kind)
    past 1 gh has her decision re-opened (snapshot: asked "done")."""
    from . import alloc as A
    mgr = H.s.npcs
    plan = A.plan_of(None)
    docked = set()
    for dev in (hive.get("devices") or {}).values():
        kd = plan.kinds.get(dev.get("kind"))
        if kd is None or kd.skind != "transit":
            continue
        for slot, w in enumerate(dev.get("occ") or ()):
            if not w:
                continue
            n = mgr.active.get(w)
            t0 = _fnum(((n.d.get("ahold") or {}) if n is not None else {}).get("t"))
            mv = cs["mv"].get(w)
            if t0 is None and isinstance(mv, (list, tuple)) and mv and mv[1:2] == [dev.get("kind")]:
                t0 = _fnum(mv[0])
            if t0 is not None and now - t0 >= CAPSULE_WAIT_H * GAME_HOUR:
                docked.add(w)
    keep = []
    for o in hive.get("orders") or ():
        if not isinstance(o, dict):
            continue
        nid = o.get("id")
        sm = mgr.index.get(nid) if isinstance(nid, str) else None
        if sm is None or not sm.get("alive"):
            continue
        age = now - _fnum(o.get("t"), now)
        lim = STALE_PRIO_H if _fnum(o.get("prio"), 1.0) >= 2 else STALE_H
        if age > lim * GAME_HOUR and not (o.get("by") and now - _fnum(o.get("bt"), -1e18) < 90.0):
            continue                                    # (stale and nobody on it: decided again)
        if _fnum(o.get("prio"), 1.0) < 3 and nid in docked:
            continue                                    # (F3: her capsule's wait passed 1 gh - decided again)
        keep.append(o)
    hive["orders"] = keep


def ask_v2(H, hive, dev, nid, why="failing"):
    """The framework asks (a v2 hive): the vital floor ("failing", "failing:<vital>") - a prio-3 move at once to the
    recovery kinds treating her worst vital (alloc.place_one over the hive's devices, her deck first), as the order
    or pending move the mover needs; anything else ("done": her session's end, F-1) is remembered for the next
    decision.  Asked again while it lasts: a standing prio-3 order or move that leads her to that care is kept (and kept
    fresh); one that does not - the Heart's, a dark deck's, to a cradle that broke or filled - is replaced
    (alloc.care_stands: the rule the exits hold to)."""
    from . import alloc as A
    cs = _cs(hive)
    if not isinstance(nid, str):
        return False
    why = why if isinstance(why, str) and why else "failing"
    if not why.startswith("failing"):
        cs["ask"][nid] = why
        return True
    now = H.now()
    vital = why.split(":", 1)[1] if ":" in why else None
    if vital is None:
        v = failing(H, nid)
        vital = v if isinstance(v, str) else None
    stand = {}
    if _standing(H, hive, stand).get(nid, -1.0) >= 3:
        o = _stands(hive, stand[nid], now)
        dev = (hive.get("devices") or {}).get(o["appt_to"])
        row = _devices_snap(H, dict(hive, devices={dev["id"]: dev}))[0] if dev is not None else None
        if A.care_stands(o, row, A.plan_of(None).care_for(vital)):
            for o in hive.get("orders") or ():
                if isinstance(o, dict) and o.get("id") == nid:
                    o["t"] = round(now, 1)
            return True
    snap = snapshot(H, hive, now, cs)
    c = next((x for x in snap["cands"] if x.get("nid") == nid), None)
    if c is None:
        return False
    mv = A.place_one(snap, c, "failing" + (":" + vital if vital else ""), now=now)
    if mv is None:
        cs["ask"][nid] = why
        return False
    via = "world" if c.get("world") else "bg"
    moved = _carry_out(H, hive, cs, snap, [mv._replace(via=via, prio=3)], now)
    return nid in moved


# ---------------------------------------------------------------------- the notes (5.11 with F2's answers)
def note(hive, nid, key, n=1, now=None, partner=None, kind=None):
    """What the hive learns of a woman (hive["notes"][nid], 5.11's twelve keys): a count (strike, open, collude,
    falter, lie, flaw, scream, escape) or hours (restless_h) added, a partner parted (defy_with), the kind she
    yielded best in (best).  The answers are alloc.ANSWERS (F2: lower fit, a bar of days, a parted pair, rest - never
    a harsher kind, a longer session or a crown): collude bars her from the Lattice for its bar_h (sus_t); scream and
    restless_h send her to rest at the next decision (asked "replaced").  Returns her notes, or None (no such key,
    a junk id, not a v2 hive)."""
    from . import alloc as A
    if not _v2(hive) or not isinstance(nid, str) or key not in NOTE_KEYS or key == "sus_t":
        return None
    notes = hive.setdefault("notes", {})
    if not isinstance(notes, dict):
        notes = hive["notes"] = {}
    rec = notes.get(nid)
    if not isinstance(rec, dict):
        rec = notes[nid] = {}
    for k in [k for k in rec if k not in NOTE_KEYS]:
        rec.pop(k, None)                                # (bounded by 5.11's keys: nothing else is kept)
    now = _fnum(now, _fnum((hive.get("eco") or {}).get("t"), 0.0))
    if key == "defy_with":
        if not isinstance(partner, str) or partner == nid:
            return rec
        lst = [p for p in (rec.get("defy_with") or []) if isinstance(p, str)]
        if partner not in lst:
            lst.append(partner)
        rec["defy_with"] = lst[-DEFY_MAX:]
    elif key == "best":
        if isinstance(kind, str):
            rec["best"] = kind
    elif key == "restless_h":
        rec["restless_h"] = round(min(999.0, _fnum(rec.get("restless_h"), 0.0) + max(0.0, _fnum(n, 0.0))), 3)
    else:
        rec[key] = int(min(NOTE_COUNT_MAX, int(_fnum(rec.get(key), 0.0)) + max(0, int(_fnum(n, 1.0)))))
    a = A.answer(key)
    if a is not None:
        if a.get("bar") and a.get("bar_h"):
            rec[a["bar"]] = round(max(_fnum(rec.get(a["bar"]), -1e18), now + a["bar_h"] * GAME_HOUR), 1)
        if A.rests(key) and key != "defy_with":
            _cs(hive)["ask"][nid] = "replaced"          # (she is replaced at once: to rest, no harsher than her kind)
    return rec


def _part(hive, cs, a, b, now):
    """A Yoke pair defiant together a shift is parted for good (5.7): defy_with both ways (never paired again), both to
    rest at the next decision ("parted"); the empty beam is what raises the water need - the cascade."""
    if not isinstance(hive, dict):
        return
    note(hive, a, "defy_with", partner=b, now=now)
    note(hive, b, "defy_with", partner=a, now=now)
    cs["ask"][a] = "parted"
    cs["ask"][b] = "parted"


def parted(H, hive, a, b, now=None):
    """The Yoke's device reports a pair defiant for 1 gh of a shift (D2.1 may call this instead of proc.defy)."""
    if _v2(hive):
        _part(hive, _cs(hive), a, b, _fnum(now, H.now()))


def cross_check(H, hive, dev, colluders, now=None, rng=None):
    """The Lattice's cross-check of a sum (5.7, 5.11): with p = 0.15 x colluders / 6 the hive finds the ring's false
    sum - each colluder noted (collude: barred 3 game days, fit x0.65), the sum discarded (no false sum flies);
    unfound, a false sum makes the next mission fail (eco["missions_v2"]["false_sum"]).  colluders: the women of the
    ring who colluded on this sum (the device's report).  Returns True when found."""
    if not _v2(hive):
        return False
    ring = [c for c in (colluders or ()) if isinstance(c, str)]
    if not ring:
        return False
    now = _fnum(now, H.now())
    r = rng or _rng(hive, "check", (dev or {}).get("id") if isinstance(dev, dict) else dev, int(now))
    found = r.random() < 0.15 * len(ring) / 6.0
    mv2 = hive["eco"].setdefault("missions_v2", {"serum_need": 0.0, "launch_plan": None})
    if found:
        for nid in ring:
            note(hive, nid, "collude", now=now)
    else:
        mv2["false_sum"] = True
    return found


# ---------------------------------------------------------------------- the Heart (5.7 with F1(3))
def _hearts_seen(H, hive, cs, snap, now):
    """Each heart device's occupant against the last decision's: led out by the hive itself, as the Cantor ordered - a
    handover (_led_out); gone in any other way -> heart_stop (the player's release, a rescue, a power cut, the floor's
    hard mark - an order of the Cantor's standing for her makes none of them a handover); a new heart in -> the stop and
    the handover end."""
    from . import alloc as A
    plan = A.plan_of(None)
    standing = {c.get("nid") for c in (snap or {}).get("cands") or () if isinstance(c, dict) and c.get("appt")}
    for dev in (hive.get("devices") or {}).values():
        if dev.get("kind") not in plan.hearts:
            continue
        h = cs["heart"].setdefault(dev["id"], {})
        occ = next((o for o in dev.get("occ") or () if o), None)
        was = h.get("occ")
        if occ is not None:
            if occ != was:
                h.pop("stop_t", None)
                h.pop("handover_t", None)
                h.pop("next", None)
                h.pop("prepped", None)
                h.pop("released", None)
            elif h.get("released") and occ not in standing:
                h.pop("released", None)                 # (her arranged departure lapsed - she is still the Heart)
            h["occ"] = occ
            continue
        if was and not _led_out(H, h, was):
            heart_stop(H, hive, dev, was, why="cut", now=now)
        elif was:
            if _fnum(h.get("handover_t")) is None or _fnum(h.get("handover_t")) < _fnum(h.get("released"), now):
                h["handover_t"] = round(now, 1)         # (first seen empty after the handover's release)
            _stamp_handover(dev, h["handover_t"])
        h["occ"] = None
        h.pop("released", None)


def _led_out(H, h, nid):
    """Did the hive lead the Heart's woman out, as the Cantor ordered?  h["released"] says only that its order stands
    since then: she was led out when the Heart itself reported it (heart_released), or when the hive has her now - on a
    lead, in another place or a pen of its own (the index's stage: a Keeper's fetch, a pending move landed).  Loose, or
    not the hive's any more: another hand was quicker."""
    rel = _fnum(h.get("released"))
    if rel is None:
        return False
    if _fnum(h.get("handover_t"), -1e18) >= rel:
        return True
    tk = (H.s.npcs.index.get(nid) or {}).get("taken")
    return isinstance(tk, dict) and tk.get("stage") not in (None, "loose")


def _stamp_handover(dev, t):
    """The handover's time on the Heart's own record (proc.handover_t): the economy's flow reads it there - 0.25 for
    60 clock s after a handover, else 0.1 while the Heart is empty (economy.py, ECONOMY 1.3's flow row)."""
    pr = dev.get("proc")
    if not isinstance(pr, dict):
        pr = dev["proc"] = {}
    pr["handover_t"] = t


def heart_stop(H, hive, dev, nid=None, why="cut", now=None):
    """The Heart's woman cut down without a handover (5.7): every unit of the hive in the world freezes 3 s (interrupt
    "heart": its mind holds still while rt["freeze_t"] lies ahead), the Cantor's decisions x1.2 slower for 1 gh
    (eco["stumble_t"]), the Heart idles at flow 0.1 until a new heart beats (heart_flow), and with the alarm >= 0.6 a
    Sentinel is posted at the column (eco["cantor"]["guard"]).  The new heart is chosen at the next decision through
    the full gate only (F1(3)).  Idempotent within a stop; a v1 hive has no Heart."""
    if not _v2(hive) or not isinstance(dev, dict):
        return False
    now = _fnum(now, H.now())
    eco = hive["eco"]
    cs = _cs(hive)
    h = cs["heart"].setdefault(dev["id"], {})
    if _fnum(h.get("stop_t")) is not None and now - h["stop_t"] < HANDOVER_S:
        return False
    h["stop_t"] = round(now, 1)
    h.pop("handover_t", None)
    if isinstance(dev.get("proc"), dict):
        dev["proc"].pop("handover_t", None)             # (a stop is no handover: the economy's flow falls to 0.1)
    h["occ"] = None
    eco["stumble_t"] = round(now + STUMBLE_H * GAME_HOUR, 1)
    mgr = H.s.npcs
    try:
        from . import alien_actions as AA
    except Exception:
        AA = None
    for uid in hive.get("units") or ():
        u = mgr.active.get(uid)
        if u is None or not getattr(u, "alive", True):
            continue
        if AA is not None:
            try:
                AA.rt_of(u)["freeze_t"] = round(now + FREEZE_S, 2)
            except Exception:
                pass
        br = mgr.brains.get(uid)
        if br is not None:
            br.interrupt = "heart"
    if _fnum(hive.get("alarm"), 0.0) >= GUARD_ALARM:
        cs["guard"] = {"dev": dev["id"], "t": round(now, 1)}
    amb = eco.get("amb")
    if isinstance(amb, list):
        for a in amb[:3]:
            if isinstance(a, dict):
                a["stop_t"] = round(now, 1)             # (the beat everyone hears stops: the ambient record, 7.5)
    try:
        H.log("The heart of %s stopped." % hive.get("name", "the hive"), hive.get("id"))
    except Exception:
        pass
    return True


def heart_flow(hive, dev, now):
    """The flow an empty Heart gives on its own (5.7; the Heart's device - D1.1 - reads it): IDLE_FLOW within
    HANDOVER_S of a handover (heart_released: an order that only stands is none), STOP_FLOW after a stop or an overrun
    handover until a new heart beats; None while a woman is in it (her own beat) or for a heart that never beat."""
    if not _v2(hive) or not isinstance(dev, dict) or any(dev.get("occ") or ()):
        return None
    h = (_cs(hive)["heart"]).get(dev.get("id")) or {}
    now = _fnum(now, 0.0)
    ht = _fnum(h.get("handover_t"))
    if ht is not None and now - ht <= HANDOVER_S:
        return IDLE_FLOW
    if ht is not None or _fnum(h.get("stop_t")) is not None:
        return STOP_FLOW
    return None


def heart_released(hive, dev, nid, now):
    """The handover's outgoing woman has left the Heart (the device's on_free in a handover, or the Cantor's own move
    landing): the release time, from which the Heart idles on its own beat for HANDOVER_S."""
    if _v2(hive) and isinstance(dev, dict):
        h = _cs(hive)["heart"].setdefault(dev.get("id"), {})
        h["released"] = round(_fnum(now, 0.0), 1)
        h["handover_t"] = h["released"]
        _stamp_handover(dev, h["handover_t"])


# ---------------------------------------------------------------------- the aliens' mending (2.3, F1(6))
# F1(6), PD-2's default (decisions.md: "wounded aliens mend slower when ichor is short; the ichor target never rises
# with wounds"): the point of the default is the audit's chain (d) - combat must never raise what the hive wants of the
# women (the Bellows' sessions).  A fixed target is not enough: mending that drew the stock under it would raise the
# need all the same.  So a wound mends fast only on ichor the hive has no use for - the surplus above the level at
# which it would want more (_ichor_floor) - and a hive without that surplus is "short": it mends x1.0 and draws nothing.
def _ichor_floor(hive):
    """The ichor level mending never draws under (F1(6)): below it the hive would want more of the women's ichor.  The
    economy needs ichor under its target (or under 90 % of the cap when that is lower: at either the need is 0); in a
    doctrine whose own kind makes ichor, that kind wants at least 0.3 while the stock is under 90 % of the cap (alloc's
    identity floor) - so with the stock at or above that line, the line is the floor (a draw never turns the floor on);
    never under the ichor's reserve.  None when the target cannot be read: nothing is drawn (fail closed)."""
    from . import economy as ECO
    from . import alloc as A
    try:
        T = _fnum(ECO._targets(hive, {}).get("ichor"))      # (the ichor target reads no wound and no occupancy)
        cap = _fnum(ECO.cap_of(hive, "ichor"))
        s = _fnum(ECO.stock_of(hive, "ichor"), 0.0)
        reserve = _fnum(ECO.reserve_of(hive, "ichor"), 0.0)
    except Exception:
        return None
    if T is None or cap is None or cap <= 0.0:
        return None
    lo = min(T, NEED_FULL * cap)
    doctrine = hive.get("doctrine")
    if s >= A.FLOOR_FILL * cap and isinstance(doctrine, str):
        plan = A.plan_of(None)
        if any(plan.kinds[k].main == "ichor" and _fnum(plan.kinds[k].dw.get(doctrine), 1.0) > 1.0
               for k in plan.order):
            lo = max(lo, A.FLOOR_FILL * cap)
    return max(lo, reserve)


def _ichor_surplus(hive):
    """The ichor mending may take now (F1(6)): what lies above _ichor_floor - none while a debt on ichor stands or the
    floor cannot be read."""
    from . import economy as ECO
    floor = _ichor_floor(hive)
    if floor is None or _fnum(((hive.get("eco") or {}).get("debt") or {}).get("ichor"), 0.0) > 0.0:
        return 0.0
    return max(0.0, _fnum(ECO.stock_of(hive, "ichor"), 0.0) - floor)


def _blighted(unit, now):
    """Is the unit blighted now (a mission home without a dose, 2.3): {"until": clock} in its record's hollow or its
    index mirror."""
    if not isinstance(unit, dict):
        return False
    hv = unit.get("hollow")
    for bl in ((hv.get("blight") if isinstance(hv, dict) else None), unit.get("blight")):
        if isinstance(bl, dict) and _fnum(bl.get("until"), -1e18) > now:
            return True
    return False


def _mend_x(hive, unit, now):
    """The mending factor's parts other than the ichor: x0.5 blighted, x (0.6 + 0.4 heat) at its deck."""
    f = MEND_BLIGHT if _blighted(unit, now) else 1.0
    heat = ((hive["eco"].get("line") or {}).get("heat") or [0.8] * 3)
    deck = int(_fnum((unit or {}).get("deck"), 1.0)) if isinstance(unit, dict) else 1
    hd = _fnum(heat[max(1, min(3, deck)) - 1] if isinstance(heat, list) and len(heat) >= 3 else 0.8, 0.8)
    return f * (0.6 + 0.4 * max(0.0, min(1.0, hd)))


def mend_rate(hive, unit=None, now=None):
    """How fast a wounded unit of the hive mends now (economy_minds.md 2.3 with the audit's F1(6), PD-2's default):
    x1.6 while the hive holds ichor it has no use for (above _ichor_floor), x1.0 when it is short (at or under it);
    x0.5 while blighted (a mission without a dose); x (0.6 + 0.4 heat) at its deck in a v2 hive.  A v1 hive mends as
    it always has (1.0).  The ichor target never rises with wounds - the economy's target reads none.  unit: its index
    mirror or record (blight: {"until": clock})."""
    if not _v2(hive):
        return 1.0
    now = _fnum(now, _fnum(hive["eco"].get("t"), 0.0))
    f = MEND_FAST if _ichor_surplus(hive) > 1e-9 else MEND_SLOW
    return round(f * _mend_x(hive, unit, now), 4)


def mend(H, hive, unit, secs, now=None):
    """A wounded unit's mending over secs clock s in a v2 hive (the castes' HollowRest and the activation's mending
    call this, WP-23): 10 ml of ichor a mend-hour (x2 blighted), drawn only from the surplus above _ichor_floor - so
    wounds never lower the ichor under what the hive wants and never raise its need or the Bellows' want (F1(6)).  The
    part of the span the surplus covers mends x1.6, the rest x1.0 (short: nothing drawn); x0.5 blighted and the deck's
    heat as mend_rate.  Returns the span's mean factor."""
    if not _v2(hive):
        return 1.0
    now = _fnum(now, _fnum(H.now(), _fnum(hive["eco"].get("t"), 0.0)))
    secs = _fnum(secs, 0.0)
    if secs <= 0.0:
        return mend_rate(hive, unit, now)
    from . import economy as ECO
    want = MEND_ICHOR * secs / GAME_HOUR * (2.0 if _blighted(unit, now) else 1.0)
    got = 0.0
    free = _ichor_surplus(hive)
    if free > 1e-9:
        try:
            got = _fnum(ECO.draw(hive, "ichor", min(want, free)), 0.0)
        except Exception:
            got = 0.0
    share = max(0.0, min(1.0, got / want)) if want > 0.0 else 0.0
    return round((MEND_SLOW + (MEND_FAST - MEND_SLOW) * share) * _mend_x(hive, unit, now), 4)


# ---------------------------------------------------------------------- the view and the verdict (5.12, G-18)
def view(hive):
    """The Cantor's view for panels (5.12): {"needs": top 6, "decks": {d: {P, band, staffed, short, keepers}}, "shift",
    "queue", "plan"} - the last decision's, from the record (pure); a v1 hive or one never decided: {}."""
    if not _v2(hive):
        return {}
    v = _cs(hive).get("view")
    return dict(v) if isinstance(v, dict) else {}


def verdict(hive, nid, now=None):
    """The hive's verdict on her (integration G-18; CONTROLS' "Read her"): a short fixed phrase from her notes - the
    two weightiest marks against her, or that nothing is marked."""
    notes = (hive.get("notes") or {}).get(nid) if isinstance(hive, dict) and isinstance(hive.get("notes"), dict) else None
    if not isinstance(notes, dict) or not notes:
        return VERDICT_NONE
    now = _fnum(now, _fnum((hive.get("eco") or {}).get("t"), 0.0))
    out = []
    for key, phrase in VERDICTS:
        v = notes.get(key)
        if key == "collude":
            if _fnum(notes.get("sus_t"), -1e18) <= now and not _fnum(v, 0.0):
                continue
            if _fnum(notes.get("sus_t"), -1e18) <= now:
                phrase = "once found false at the reckoning ring"
        elif key == "defy_with":
            if not (isinstance(v, list) and v):
                continue
        elif key == "strike":
            if _fnum(v, 0.0) < 1:
                continue
            if _fnum(v, 0.0) < 2:
                phrase = "watched at the breath masks"
        elif not _fnum(v, 0.0):
            continue
        out.append(phrase)
        if len(out) >= 2:
            break
    return "; ".join(out) if out else VERDICT_NONE


# ---------------------------------------------------------------------- missions v2 (5.9)
def _fill(H, hive):
    """5.9's fill: held / (0.7 x capacity), clamped to TAKE_FILL."""
    try:
        cap = max(1.0, float(H.capacity_of(hive)))
    except Exception:
        cap = 1.0
    held = len([n for n in H.captives_of(hive)]) if hasattr(H, "captives_of") else len(hive.get("captives") or ())
    return max(TAKE_FILL[0], min(TAKE_FILL[1], held / (0.7 * cap)))


def _take_gap(H, hive, cs, now, rng, snap=None):
    """The gap to the next taking (5.9): TAKE_GAP x (0.5 + 0.5 x fill), x0.7 while a roster has been short by 20 % for a
    game day, + a game day while a care debt is older than a day."""
    eco = hive["eco"]
    gap = rng.uniform(*TAKE_GAP) * GAME_DAY * (0.5 + 0.5 * _fill(H, hive))
    short = False
    since = _fnum(cs.get("short_t"))
    if since is not None and now - since >= ROSTER_SHORT_H * GAME_HOUR:
        short = True
    if short:
        gap *= 0.7
    for res, t0 in (eco.get("debt_t") or {}).items():
        if _fnum((eco.get("debt") or {}).get(res), 0.0) > 0 and now - _fnum(t0, now) >= GAME_DAY:
            gap += GAME_DAY
            break
    return gap


def _roster_short(H, hive, cs, now, snap):
    """Is a roster short by 20 % (its working group under 0.8 x the shift's target)?  The record keeps since when."""
    from . import alloc as A
    try:
        if snap is None or not A.rosters_run(snap):
            cs.pop("short_t", None)
            return
        tg = A.shift_targets(snap, now)
        sh = hive["eco"].get("shift") or {}
        n = A.shift_n(now)
        short = False
        for k, want in tg.items():
            gs = (sh.get("roster") or {}).get(k)
            have = len(gs[n % 3]) if isinstance(gs, (list, tuple)) and len(gs) == 3 and isinstance(gs[n % 3], list) else 0
            if want > 0 and have < ROSTER_SHORT * want:
                short = True
        if short:
            cs.setdefault("short_t", round(now, 1))
        else:
            cs.pop("short_t", None)
    except Exception:
        errors.report("the Cantor v2: the rosters' count", who=hive.get("id"))


def _lulled(hive, now):
    """Does the hive believe a herald (sentient/androids/dark.py) that there is nobody up there?  Then no ship, raid or lure
    leaves it, as in v1 (_missions); its seekers still go."""
    return now < _fnum(hive.get("lulled"), 0.0)


def _launch_plan(H, hive, cs, now):
    """5.9's launch: planned at noon for dusk when reach > 0.35, a Pilot is free and a town is known (the plan raises
    the need for charge); at dusk the ship goes when the spire holds 0.6 (spent at launch) and the hive is not lulled - else
    no launch tonight."""
    from . import alloc as A
    from . import economy as ECO
    eco = hive["eco"]
    mv2 = eco.setdefault("missions_v2", {"serum_need": 0.0, "launch_plan": None})
    plan = mv2.get("launch_plan")
    h = A.hive_hour(now)
    day = int((now / GAME_HOUR + A.DAY0_H) // 24.0)
    known = hive.get("known") or {}
    if plan is None and LAUNCH_PLAN_H[0] <= h < LAUNCH_PLAN_H[1] and cs.get("plan_day") != day and known \
            and _fnum(hive.get("reach"), 0.5) > LAUNCH_REACH and H.ships is not None and _units(H, hive, "pilot"):
        tid = sorted(known, key=lambda t: math.hypot(known[t]["x"] - hive["x"], known[t]["z"] - hive["z"]))[0]
        dusk = now + (LAUNCH_DUSK_H - h) * GAME_HOUR
        mv2["launch_plan"] = {"t": round(dusk, 1), "town": tid}
        cs["plan_day"] = day
        return None
    if not isinstance(plan, dict) or now < _fnum(plan.get("t"), 1e18):
        return None
    mv2["launch_plan"] = None
    if ECO.level(hive, "charge") < LAUNCH_CHARGE or H.ships is None or not _units(H, hive, "pilot") or _lulled(hive, now):
        return None                                     # (no launch tonight)
    tid = plan.get("town")
    u = H.ships.launch(hive, {"kind": "raid", "tid": tid, "by": hive.get("cantor")})
    if not u:
        return None
    ECO.draw_line(hive, "charge", LAUNCH_CHARGE)
    ms = hive.setdefault("missions", [])
    m = {"id": "m%d" % int(now), "kind": "ufo", "unit": None, "ship": u.get("id"), "tid": tid, "state": "out",
         "t0": round(now, 1)}
    ms.append(m)
    hive["stats"]["missions"] = hive["stats"].get("missions", 0) + 1
    return m


def _mission_need(H, hive, kind):
    """How badly the hive needs this mission (5.9's undosed rule): a taking - 1 - fill; a seeker with no town known 0.7."""
    if kind == "seek":
        return 0.7 if not hive.get("known") else 0.2
    return max(0.0, min(1.0, 1.0 - _fill(H, hive)))


def _depart(H, hive, m, now):
    """A v2 mission leaves (5.9): with a dose when the stock holds one (taken at departure; stats.dosed), else - when its
    need is >= 0.6 - undosed (it will come home blighted), else it waits for the press up to a game day."""
    from . import economy as ECO
    if ECO.stock_of(hive, "serum") >= 1.0 and ECO.draw(hive, "serum", 1.0) >= 1.0 - 1e-9:
        m["dosed"] = True
        st = hive["eco"].setdefault("stats", {})
        st["dosed"] = int(_fnum(st.get("dosed"), 0.0)) + 1
        return True
    if _mission_need(H, hive, m.get("kind")) >= UNDOSED_NEED:
        m["dosed"] = False
        return True
    return False


def _lure_bait(H, hive, m, rng):
    """A lure takes a valuable as bait and spends 2-6 coins (5.9; O-4: the bait leaves the hoard with its identity,
    the town records nothing).  False when there is no bait or no coin."""
    from . import logistics as LOGI
    coins = rng.randint(*LURE_COINS)
    if _fnum(hive.get("money"), 0.0) < coins:
        return False
    out = []
    got = LOGI.take(hive, "bait", 1, why="lure", out=out)
    if not got:
        got = LOGI.take(hive, "gems", 1, why="lure", out=out)
        if got and not out:
            out = [{"k": "gems", "n": 1}]
    if not got:
        return False
    hive["money"] = round(_fnum(hive.get("money"), 0.0) - coins, 2)
    m["bait"] = [dict(it) for it in out if isinstance(it, dict)]
    m["coins"] = coins
    return True


def _missions_v2(H, hive, cs, now, rng, dt, snap=None):
    """The missions of a v2 hive (5.9): v1's choices (seekers, the nearest quiet town, the night's raid, a Mask's lure)
    with v2's rules - per unit of time (dt), the takings gap from the fill, the rosters and the care debts, a dose at
    departure or the wait for the press, a launch on the plan and the charge, a lure's bait and coins, and a false sum
    failing the next mission."""
    _roster_short(H, hive, cs, now, snap)
    _launch_plan(H, hive, cs, now)
    ms = hive.setdefault("missions", [])
    mv2 = hive["eco"].setdefault("missions_v2", {"serum_need": 0.0, "launch_plan": None})
    # missions waiting for a dose: off with one when the press made it, undosed when the need is great, else in time
    for m in list(ms):
        if m.get("state") != "wait":
            continue
        unit = m.get("unit")
        lives = isinstance(unit, str) and bool((H.s.npcs.index.get(unit) or {}).get("alive"))
        if lives and (m.get("kind") == "seek" or not _lulled(hive, now)) and _depart(H, hive, m, now):
            _go(H, hive, m, now)
        elif not lives or now >= _fnum(m.get("until"), now):
            _bait_back(H, hive, m, coins=True)          # (a lure that never left: its bait and coins kept)
            ms.remove(m)                                # (its unit died waiting: nobody goes, no dose is spent; or no
            #                                              dose within the day: the hive is patient)
    mv2["serum_need"] = 1.0 if any(m.get("state") == "wait" for m in ms) else 0.0
    if len(ms) >= MISSIONS_MAX.get(hive.get("size"), 3):
        return
    known = hive.get("known") or {}
    if len([m for m in ms if m.get("kind") == "seek"]) < (2 if not known else 1):
        if not known or rng.random() < _rate_p(0.015, dt):
            s = _units(H, hive, "seeker")
            if s:
                _launch_v2(H, hive, "seek", s[0], None, rng, now)
                return
    if not known:
        return
    left = _capacity_left(H, hive)
    if left <= 0 or now < _fnum(hive.get("next_take"), 0.0) or _lulled(hive, now):
        return
    night, h = _night(H, now)
    tids = sorted(known.keys(), key=lambda tid: math.hypot(known[tid]["x"] - hive["x"], known[tid]["z"] - hive["z"])
                  * (1.0 + 2.0 * (H.watch.alert(tid) if H.watch else 0.0)))
    if not tids:
        return
    tid = tids[0] if rng.random() < 0.7 or len(tids) == 1 else rng.choice(tids[:4])
    if any(m.get("tid") == tid and m.get("kind") in ("raid", "lure", "ufo") for m in ms):
        return
    reapers = _units(H, hive, "reaper")
    masks = [u for u in _units(H, hive, "mask") if _face_ok(H, u)]
    if night and reapers and rng.random() < _rate_p(0.6, dt):
        if _launch_v2(H, hive, "raid", reapers[0], tid, rng, now) is not None:
            hive["next_take"] = round(now + _take_gap(H, hive, cs, now, rng, snap), 1)
    elif masks and rng.random() < _rate_p(0.4, dt):
        if _launch_v2(H, hive, "lure", masks[0], tid, rng, now) is not None:
            hive["next_take"] = round(now + _take_gap(H, hive, cs, now, rng, snap), 1)


def _launch_v2(H, hive, kind, unit, tid, rng, now):
    """A v2 mission planned: a lure takes its bait first (none: no lure); then off at once with a dose, undosed for a
    great need, or waiting at home for the press (state "wait", up to a game day).  A false sum standing makes this
    mission fail (consumed)."""
    if kind == "lure":
        probe = {}
        if not _lure_bait(H, hive, probe, rng):
            return None
    else:
        probe = {}
    m = {"id": "m%d%03d" % (int(now), rng.randrange(1000)), "kind": kind, "unit": unit, "tid": tid, "state": "wait",
         "t0": round(now, 1), "t": round(now, 1), "cargo": [], "until": round(now + DOSE_WAIT_H * GAME_HOUR, 1),
         "v2": True}
    m.update(probe)
    mv2 = hive["eco"].setdefault("missions_v2", {"serum_need": 0.0, "launch_plan": None})
    if kind != "seek" and mv2.pop("false_sum", None):
        m["false"] = True                               # (a false sum: the unit returns empty, the town unalarmed)
    hive.setdefault("missions", []).append(m)
    if _depart(H, hive, m, now):
        _go(H, hive, m, now)
    return m


def _go(H, hive, m, now):
    """A v2 mission leaves: v1's launch (the seeker's direction, the unit's task) on the planned record."""
    rng = _rng(hive, "go", m.get("id"))
    m["state"] = "out"
    m["t0"] = round(now, 1)
    m["t"] = round(now, 1)
    m.pop("until", None)
    if m.get("kind") == "seek":
        seen = [0] * 8
        for k in (hive.get("known") or {}).values():
            a = math.atan2(k["z"] - hive["z"], k["x"] - hive["x"])
            seen[int(((a + math.pi) / math.tau) * 8) % 8] += 1
        best = min(range(8), key=lambda i: seen[i] + rng.random() * 1.5)
        m["dir"] = round((best + rng.random()) / 8.0 * math.tau - math.pi, 3)
        m["until"] = round(now + rng.uniform(*SEEK_TRIP) * GAME_DAY, 1)
        m["out_until"] = round(now + (m["until"] - now) * 0.5, 1)
    hive["stats"]["missions"] = hive["stats"].get("missions", 0) + 1
    unit = m.get("unit")
    rec = H.s.npcs.active.get(unit)
    task = {"k": m["kind"], "mission": m["id"], "tid": m.get("tid")}
    if rec is not None:
        rec.d.setdefault("hollow", {})["task"] = task
    else:
        r = H.s.npcs.load_record(unit)
        if r is not None:
            r.setdefault("hollow", {})["task"] = task
            H.s.npcs._write(r)
    H.log("%s sent %s out (%s%s)." % (hive["name"][:1].upper() + hive["name"][1:], H.name_of(unit), m["kind"],
                                      (" to " + (H.town(m.get("tid")) or {}).get("name", "?")) if m.get("tid") else ""),
          hive["id"])


def _home_v2(H, hive, unit, m):
    """A v2 mission's unit home (5.9): from a town +0.5 towndust; a raid's carts of food into the hoard (none for a
    false sum's empty return); a lure's unspent bait back to the hoard; undosed - blighted for a game day (2.3)."""
    from . import economy as ECO
    from . import logistics as LOGI
    now = H.now()
    if m.get("kind") in ("raid", "lure") and m.get("tid"):
        ECO.put(hive, "towndust", TOWNDUST)
    if m.get("kind") == "raid" and not m.get("false"):
        r = _rng(hive, "carts", m.get("id"))
        n = r.randint(*RAID_FOOD)
        items = [{"k": r.choice(RAID_FOOD_KEYS), "n": 1} for _ in range(n)]
        try:
            LOGI.hoard_add(hive, items, why="raid")
        except Exception:
            errors.report("the Cantor v2: a raid's carts", who=m.get("id"))
    if m.get("kind") == "lure" and not m.get("cargo"):
        _bait_back(H, hive, m)
    if m.get("dosed") is False:
        rec = H.s.npcs.load_record(unit)
        if rec is not None and isinstance(rec.get("hollow"), dict):
            rec["hollow"]["blight"] = {"until": round(now + BLIGHT_H * GAME_HOUR, 1)}
            H.s.npcs._write(rec)
        sm = H.s.npcs.index.get(unit)
        if sm is not None:
            sm["blight"] = {"until": round(now + BLIGHT_H * GAME_HOUR, 1)}


def _bait_back(H, hive, m, coins=False):
    """A lure's unspent bait back into the hoard with its identity (gems to the stock) - and, for a lure that never
    left (dropped while it waited for its dose), the coins it had set aside.  Once only (the record's bait and coins
    are cleared)."""
    from . import economy as ECO
    from . import logistics as LOGI
    bait = [it for it in (m.get("bait") or ()) if isinstance(it, dict)]
    m.pop("bait", None)
    try:
        if bait:
            rest = [it for it in bait if it.get("k") != "gems"]
            if rest:
                LOGI.hoard_add(hive, rest, why="bait")
            if any(it.get("k") == "gems" for it in bait):
                ECO.put(hive, "gems", 1.0)
        n = _fnum(m.pop("coins", None), 0.0) if coins else 0.0
        if n > 0:
            hive["money"] = round(_fnum(hive.get("money"), 0.0) + n, 2)
    except Exception:
        errors.report("the Cantor v2: a lure's bait back", who=m.get("id"))


def _odds_v2(hive):
    """5.9's reckon: (raid odds x (1 + 0.5 reckon), lure odds x (1 + 0.3 reckon))."""
    from . import economy as ECO
    try:
        rk = max(0.0, min(1.0, float(ECO.study(hive, "reckon"))))
    except Exception:
        rk = 0.0
    return 1.0 + 0.5 * rk, 1.0 + 0.3 * rk
