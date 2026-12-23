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
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..life.memory import GAME_HOUR, GAME_DAY
from . import target_ok, is_hollow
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
    The recovery kinds are the registry's (kindspec.recovery_for: v1 the Hush Cradle, then the berth)."""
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
    if m["kind"] == "ufo":
        return not (H.ships is not None and H.ships.alive(m.get("ship")))
    unit = m.get("unit")
    sm = mgr.index.get(unit)
    if sm is None or not sm.get("alive"):
        return True                            # (whoever it took was put through the intake when it took her)
    if unit in mgr.active:
        m["t"] = round(now, 1)
        return False                           # in the world: the live mind carries it (alien_mind.py)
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
                p = 1.0 - (1.0 - RAID_P * (1.0 - 0.8 * alert) * (0.6 + 0.6 * hive.get("reach", 0.5))) ** max(0.0, hours)
                if random.random() < p:
                    took = _pick_victim(H, t, lone=True)
            if not night and now - m.get("work_t", now) > GAME_DAY * 0.6:
                m["state"] = "back"             # a night without luck: home before the day finds it
        else:                                    # a Mask's lure: evenings, a quiet town
            if _evening(h):
                p = 1.0 - (1.0 - LURE_P * (1.0 - 0.9 * alert)) ** max(0.0, hours)
                if random.random() < p:
                    took = _pick_victim(H, t, lone=False)
            if now - m.get("work_t", now) > GAME_DAY * 3.0:
                m["state"] = "back"
        if took:
            if H.abduct_record(hive, took, how=m["kind"], by=unit):
                m.setdefault("cargo", []).append(took)
                m["state"] = "back"
                # (abduct_record put her through the intake: she is held already; the unit walks home)
        return False
    if _move(H, sm, home, WALK_SPEED, dtc):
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


def _pick_victim(H, t, lone=True):
    """A woman of town t out of the world, alone at that hour by the background's reckoning (not in the player's party,
    not held, not on an expedition): None if nobody fits."""
    mgr = H.s.npcs
    pool = []
    for nid in mgr.by_town.get(t["id"], ()):
        sm = mgr.index.get(nid)
        if sm is None or nid in mgr.active or not sm.get("alive") or sm.get("ax") or sm.get("party") or sm.get("exp"):
            continue
        if sm.get("state") == "capsule" or sm.get("pinned") or sm.get("display"):
            continue
        if not target_ok(sm.get("sex"), sm.get("age")):
            continue
        loc = (sm.get("loc") or {}).get("kind")
        w = 1.0
        if lone:
            w *= 2.5 if loc in ("street", "work", "travel") else (0.6 if loc == "home" else 1.0)
        else:
            w *= 1.0 + float((sm.get("tags") or {}).get("kind", 0.0)) + float((sm.get("tags") or {}).get("adventurous", 0.0))
        pool.append((w, nid))
    if not pool:
        return None
    tot = sum(w for w, _ in pool)
    r = random.random() * tot
    for w, nid in pool:
        r -= w
        if r <= 0:
            return nid
    return pool[-1][1]
