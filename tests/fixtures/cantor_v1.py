"""A frozen copy of the v1 Cantor's and the manager's decisions as they were before the KindSpec registry (the factory
branch at 2ace123): cantor._stock, _staff (with _orders, _order, _free_dev, _rested and DOCTRINE_WANTS) and
manager.first_station and _prefill (methods of HollowManager there: `self` is `H` here).  economy_minds.md 4.6 R-11
compares them with the registry-driven sites on recorded fixture hives (seeded): the same orders and choices.

Frozen: the tables they read are copied here too (RECOVERY, PREFILL, _cap), so a later change to the live modules never
moves this copy.  What they call that is behaviour, not a table (devices.failing, the Devices, the index, units), is the
live game's.  Nothing here imports sentient/hollow/kindspec.py.

Below the copies, the same decisions as pure functions of plain values (verbatim conditions, no world) - what
tests/test_hollow_registry.py checks the registry's rows and accessors against on thousands of seeded inputs.
"""
import math
import random

from sentient.core import errors
from sentient.core.rng import clamp
from sentient.life.memory import GAME_DAY
from sentient.hollow import target_ok
from sentient.hollow import units as U
from sentient.hollow.devices import KINDS, failing

RECOVERY = ("cradle", "berth")      # devices.RECOVERY at 2ace123
PREFILL = (0.20, 0.40)              # manager.PREFILL at 2ace123


def _cap(s):
    return s[:1].upper() + s[1:] if s else s


# ====================================================================== the frozen copies (verbatim)
DOCTRINE_WANTS = {
    "harvest": ("frame", "cocoon", "frame", "organ", "memory", "loom", "berth"),
    "labor": ("loom", "dynamo", "frame", "organ", "memory", "berth"),
    "archive": ("memory", "echo", "frame", "organ", "berth"),
    "transport": ("berth", "frame", "organ", "memory", "loom"),
    "choir": ("organ", "frame", "memory", "cradle", "berth"),
}


def _order(H, hive, nid, to_dev, why):
    """Move someone to a device: at once if she is out of the world, else an order for a Keeper."""
    mgr = H.s.npcs
    n = mgr.active.get(nid)
    if n is not None and n.d.get("crown") and not n.d.get("ahold") and to_dev["kind"] in ("loom", "dynamo", "vine"):
        try:
            from sentient.hollow import holds as HOLDS
            HOLDS.crown_task(H, n, {"k": "vine" if to_dev["kind"] == "vine" else "device", "dev": to_dev["id"]})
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
    # who is where
    for dev in list((hive.get("devices") or {}).values()):
        kind = dev["kind"]
        for slot, nid in H.devices.occupants(dev):
            sm = mgr.index.get(nid) or {}
            n = mgr.active.get(nid)
            med = (n.d.get("med") if n is not None else sm.get("med")) or {}
            ah = (n.d.get("ahold") if n is not None else None) or {}
            since = float(ah.get("t", now)) if ah else float((sm.get("taken") or {}).get("t0", now) or now)
            to = None
            why = None
            fail = failing(H, nid)                       # (the vital floor's: in the world her body, out of it its flag)
            if (ah.get("ease") or fail) and kind not in RECOVERY:
                to, why = RECOVERY, "failing"            # (her body is failing: to recovery, never to more work)
            elif fail and kind == "berth":
                to, why = ("cradle",), "failing"         # (the berth only stops her clock: a Hush Cradle mends her)
            elif fail:
                pass                                     # (in a cradle, mending: not rested, not moved, until clear)
            elif kind == "frame" and med.get("plasma", 0.0) >= 0.55:
                to, why = ("cradle", "berth"), "drained"
            elif kind == "cocoon" and med.get("bone", 1.0) <= 0.72:
                to, why = ("cradle", "berth"), "leached"
            elif kind == "organ" and med.get("hoarse", 0.0) >= 0.85:
                to, why = ("cradle", "berth"), "voiceless"
            elif kind in ("loom", "dynamo") and med.get("strain", 0.0) >= 0.85:
                to, why = ("cradle", "berth"), "spent"
            elif kind == "cradle" and med.get("plasma", 0.0) < 0.12 and med.get("bone", 1.0) > 0.85 and med.get("strain", 0.0) < 0.2 \
                    and med.get("hoarse", 0.0) < 0.3 and med.get("hush", 0.0) >= 0.35:
                to, why = DOCTRINE_WANTS.get(hive.get("doctrine"), ("berth",)), "rested"
            elif kind == "memory" and ((sm.get("taken") or {}).get("read")
                                       or (n is not None and (n.d.get("taken") or {}).get("read"))):
                # (read - by the index, or by her record while she is in the world: only out of the Memory Loom, never
                #  out of whatever other device a read woman happens to be in)
                to, why = DOCTRINE_WANTS.get(hive.get("doctrine"), ("berth",)), "read"
            elif kind == "echo" and med.get("voice"):
                to, why = DOCTRINE_WANTS.get(hive.get("doctrine"), ("berth",)), "voice kept"
            elif kind == "berth" and rng.random() < 0.15:
                # the racks are the store: now and then someone is taken out for work, the unread first
                read = (sm.get("taken") or {}).get("read")
                to, why = (("memory",) if not read else DOCTRINE_WANTS.get(hive.get("doctrine"), ("frame",))), "needed"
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
            # (failing - the floor's flag: only to a Hush Cradle, never to a station)
            dest = _free_dev(H, hive, ("cradle",) if failing(H, nid) else DOCTRINE_WANTS.get(hive.get("doctrine"), ("berth",)))
            if dest is not None and H.devices.put_record(nid, dest["id"], None, by=hive.get("cantor"), how="keeper") is None:
                pen["occ"].remove(nid)


def _staff(H, hive, now, rng):
    """The wheel must turn: while the hive needs power, every empty walker slot of a dynamo is filled with a rested woman
    (from a berth, a cradle she has recovered in, or a pen); a labour hive keeps its looms worked the same way."""
    mgr = H.s.npcs
    want = []
    if hive.get("power", 1.0) < 0.95 or hive.get("lumen", 0) < 8:
        want.append("dynamo")
    if hive.get("doctrine") == "labor" or rng.random() < 0.25:
        want.append("loom")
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
    not drained, not spent, not failing (the vital floor's flag)."""
    mgr = H.s.npcs
    best = None
    for dev in (hive.get("devices") or {}).values():
        if dev["kind"] not in ("berth", "cradle"):
            continue
        for slot, nid in H.devices.occupants(dev):
            if nid in mgr.active:
                continue
            sm = mgr.index.get(nid) or {}
            med = sm.get("med") or {}
            if med.get("plasma", 0.0) > 0.25 or med.get("strain", 0.0) > 0.3 or med.get("bone", 1.0) < 0.8:
                continue
            if sm.get("failing"):
                continue                            # (the vital floor's flag: not fit for work until she is clear)
            score = (0 if dev["kind"] == "berth" else 1) + med.get("strain", 0.0)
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


def first_station(H, hive, rec_or_n):
    """Where the Cantor sends someone first: the frantic and the hurt to a Hush Cradle, the rest where the doctrine
    wants stock (a free slot), else a stasis berth; None: a pen.  A body failing (devices.failing: the vital floor's)
    goes to recovery only - a free Hush Cradle, else a berth, else a pen: no working device would take her."""
    d = rec_or_n if isinstance(rec_or_n, dict) else rec_or_n.d
    med = d.get("med") or {}
    fail = None
    try:
        from sentient.hollow import devices as DEV
        fail = DEV.failing(H, rec_or_n)
    except Exception:
        errors.report("the Hollow: is she failing", who=d.get("id"))
    if fail:
        order = list(RECOVERY)              # (her body failing: a Hush Cradle, a berth - else a pen; never a machine)
    else:
        order = ["cradle"] if med.get("hush", 0.0) < 0.3 else []
        order += {"harvest": ["frame", "cocoon", "berth"], "labor": ["berth", "frame"], "archive": ["memory", "echo", "berth"],
                  "transport": ["berth", "frame"], "choir": ["organ", "berth"]}.get(hive.get("doctrine"), ["berth"])
    for kind in order:
        for dev in H.devices.devices_of(hive, kind):
            if dev.get("on", True) and not dev.get("broken") and H.devices.free_slot(dev) is not None:
                return dev
    return None


def _prefill(H, hive, rng, town):
    """A hive found already holding people (20-40% of its capacity): women taken on the roads before anyone knew it
    was there, spread over its devices and pens in every state."""
    mgr = H.s.npcs
    cap = H.capacity_of(hive)
    want = int(round(cap * rng.uniform(*PREFILL)))
    if want <= 0:
        return
    towns = sorted([t for t in H.s.towns if not t.get("destroyed")],
                   key=lambda t: math.hypot(t["x"] - hive["x"], t["z"] - hive["z"]))[:12]
    if not towns:
        return
    by_kind = {}
    for dev in hive["devices"].values():
        k = KINDS.get(dev["kind"])
        if k is None or not k.holds or not k.capacity:
            continue
        for s_ in range(int(dev.get("slots", 1))):
            by_kind.setdefault(dev["kind"], []).append((dev, s_))
    for lst in by_kind.values():
        rng.shuffle(lst)
    # every kind of device has someone in it, the doctrine's twice as often (a harvest hive's frames, a choir hive's
    # alcoves...): a round over the kinds, the doctrine's kinds coming up twice in each round
    fav = {"harvest": ("frame", "cocoon"), "labor": ("loom", "dynamo"), "archive": ("memory", "echo", "berth"),
           "transport": ("berth",), "choir": ("organ", "cradle")}.get(hive.get("doctrine"), ())
    kinds = sorted(by_kind.keys(), key=lambda k_: rng.random())
    slots = []
    while any(by_kind.values()):
        for k_ in kinds:
            for _ in range(2 if k_ in fav else 1):
                if by_kind.get(k_):
                    slots.append(by_kind[k_].pop())
    hist = getattr(H.s, "hist", None)
    pens = list(hive.get("pens") or [])
    made = 0
    for i in range(want):
        t = towns[min(len(towns) - 1, int(abs(rng.gauss(0, 3))))]
        nid = mgr.new_id()
        d = U.make_traveller(rng, nid, t, hist)
        if not target_ok(d.get("sex"), d.get("age")):
            continue
        d["state"] = "background"
        d["pos"] = [hive["x"] + 0.5, hive["y"] + 1.01, hive["z"] + 0.5]
        items, money = U.strip_items(d)
        H._stow(hive, items, money)
        held_days = rng.uniform(0.5, 12.0)
        d["taken"] = {"hive": hive["id"], "by": None, "t": round(H.now() - held_days * GAME_DAY, 1), "how": "road",
                      "from": None, "town": t["id"], "mark": True, "stage": "loose", "items": len(items), "known": {}}
        d["med"] = {"plasma": 0.0, "bone": 1.0, "hush": clamp(held_days / 12.0 * 0.6), "strain": 0.0, "hoarse": 0.0,
                    "memgap": [], "mark": True}
        mgr._register(d)
        sm = mgr.index[nid]
        sm.update({"ax": "captive", "pos": list(d["pos"]), "pos_valid": True, "loc": {"kind": "street", "key": None},
                   "taken": {"hive": hive["id"], "stage": "loose"}, "wallet": 0.0, "med": dict(d["med"])})
        mgr._write(d)
        hive["captives"].append(nid)
        hive["stats"]["taken"] += 1
        placed = False
        # most in devices, some in the pens (rested stock waiting for a station)
        if slots and (rng.random() < 0.8 or not pens):
            while slots and not placed:
                dev, s_ = slots.pop(0)
                if dev["occ"][s_]:
                    continue
                placed = H.devices.put_record(nid, dev["id"], s_, by=hive.get("cantor"), how="road") is None
        if not placed and pens:
            placed = H.pen_put_record(hive, H.pen_for(hive), nid)
        made += 1
        try:
            if H.watch is not None:
                H.watch.missing_old(t["id"], nid, held_days)
        except Exception:
            errors.report("the Hollow: an old disappearance")
    H.log("%s already holds %d people." % (_cap(hive["name"]), made), hive["id"])


# ====================================================================== the same decisions, pure (verbatim conditions)
def stock_choice(kind, med, fail, ease, read_idx, read_rec, doctrine, rng):
    """_stock's choice for one occupant of a `kind` device: (to, why), or (None, None).  fail: devices.failing for her;
    ease: her hold's ah["ease"]; read_idx / read_rec: taken.read in the index / in her record (in the world only);
    rng: the decision's Random (drawn exactly where _stock draws)."""
    to = None
    why = None
    if (ease or fail) and kind not in RECOVERY:
        to, why = RECOVERY, "failing"
    elif fail and kind == "berth":
        to, why = ("cradle",), "failing"
    elif fail:
        pass
    elif kind == "frame" and med.get("plasma", 0.0) >= 0.55:
        to, why = ("cradle", "berth"), "drained"
    elif kind == "cocoon" and med.get("bone", 1.0) <= 0.72:
        to, why = ("cradle", "berth"), "leached"
    elif kind == "organ" and med.get("hoarse", 0.0) >= 0.85:
        to, why = ("cradle", "berth"), "voiceless"
    elif kind in ("loom", "dynamo") and med.get("strain", 0.0) >= 0.85:
        to, why = ("cradle", "berth"), "spent"
    elif kind == "cradle" and med.get("plasma", 0.0) < 0.12 and med.get("bone", 1.0) > 0.85 and med.get("strain", 0.0) < 0.2 \
            and med.get("hoarse", 0.0) < 0.3 and med.get("hush", 0.0) >= 0.35:
        to, why = DOCTRINE_WANTS.get(doctrine, ("berth",)), "rested"
    elif kind == "memory" and (read_idx or read_rec):
        to, why = DOCTRINE_WANTS.get(doctrine, ("berth",)), "read"
    elif kind == "echo" and med.get("voice"):
        to, why = DOCTRINE_WANTS.get(doctrine, ("berth",)), "voice kept"
    elif kind == "berth" and rng.random() < 0.15:
        read = read_idx
        to, why = (("memory",) if not read else DOCTRINE_WANTS.get(doctrine, ("frame",))), "needed"
    return to, why


def staff_want(hive, rng):
    """_staff's kinds to fill, in order."""
    want = []
    if hive.get("power", 1.0) < 0.95 or hive.get("lumen", 0) < 8:
        want.append("dynamo")
    if hive.get("doctrine") == "labor" or rng.random() < 0.25:
        want.append("loom")
    return want


def rested_staff(med):
    """_rested's limits on a woman's med (the failing flag and her place are the caller's)."""
    return not (med.get("plasma", 0.0) > 0.25 or med.get("strain", 0.0) > 0.3 or med.get("bone", 1.0) < 0.8)


def rested_show(med):
    """gallery._rested's limits on her med (the body's checks are the caller's)."""
    return (float(med.get("plasma", 0.0) or 0.0) < 0.2 and float(med.get("strain", 0.0) or 0.0) < 0.3
            and float(med.get("hoarse", 0.0) or 0.0) < 0.5 and float(med.get("bone", 1.0) or 1.0) > 0.8)


def first_order(med, doctrine, fail):
    """first_station's order of kinds (before the free-slot search)."""
    if fail:
        order = list(RECOVERY)
    else:
        order = ["cradle"] if med.get("hush", 0.0) < 0.3 else []
        order += {"harvest": ["frame", "cocoon", "berth"], "labor": ["berth", "frame"], "archive": ["memory", "echo", "berth"],
                  "transport": ["berth", "frame"], "choir": ["organ", "berth"]}.get(doctrine, ["berth"])
    return order


def prefill_fav(doctrine):
    """_prefill's favourite kinds (two a round)."""
    return {"harvest": ("frame", "cocoon"), "labor": ("loom", "dynamo"), "archive": ("memory", "echo", "berth"),
            "transport": ("berth",), "choir": ("organ", "cradle")}.get(doctrine, ())


def work_order(power):
    """holds._work_devs at 2ace123: the crowned kinds in the order the crown fills them."""
    low = float(power or 0.0) < 0.6
    return ("dynamo", "loom") if low else ("loom", "dynamo")


def held_flags(pose):
    """devices.Devices._update_held at 2ace123: the situation flags of a held woman, by her kind's pose."""
    return {"sitting": pose in ("loom", "memory"), "working": pose in ("loom", "wheel")}


CROWNED = ("loom", "dynamo")        # devices.CROWNED at 2ace123
CROWN_WALKS = ("loom", "dynamo", "vine")   # cantor._order's crowned destinations at 2ace123


# ====================================================================== the other kind-naming sites, pure (verbatim)
# What the rest of the game read of a kind at 2ace123 (economy_minds.md 4.5's sites), as plain functions and tables:
# the conditions, numbers and kind names exactly as the live code had them (each names its site).

def beat_power(kind, occ, st, broken):
    """manager._hive_beat's power: what one device makes (the dynamo's walkers on their feet; a jammed axle nothing)."""
    made = 0.0
    if kind == "dynamo" and not (st or {}).get("jam") and not broken:
        occ = sum(1 for o in occ or () if o)
        walking = int(round(float((st or {}).get("spin", 0.25 * occ)) / 0.25))
        made += 0.35 * max(0, min(occ, walking))   # (the walkers on their feet: a jammed axle, a collapsed one, nothing)
    return made


def beat_reach(voices, cantor):
    """manager._hive_beat's reach: what the hive's reach tends toward (the Choir Organ's voices, the Cantor alive)."""
    return clamp(0.25 + 0.15 * voices) if cantor else 0.1


POWER_KINDS = ("dynamo",)           # manager._hive_beat: dev["kind"] == "dynamo"
REACH_KINDS = ("organ",)            # manager._hive_beat: devices_of(hive, "organ")


def pen_choice(failing, doctrine):
    """cantor._stock's pens: where rested stock waiting in a pen goes (failing - the floor's flag: only a Hush Cradle)."""
    return ("cradle",) if failing else DOCTRINE_WANTS.get(doctrine, ("berth",))


RESTED_FROM = {"berth": 0, "cradle": 1}     # cantor._rested: the kinds a worker is taken from, the score each adds
SHOW_FROM = ("berth",)              # gallery._stock: a specimen from a berth (or a pen: not a kind)
STORE_LINE = ("berth",)             # alien_actions.HollowLead._arrive: "choir_store" for these, "choir_assign" else
NOT_MACHINES = ("rest", "nexus")    # alien_mind._wright: "a machine looked over" - every device with a stand but these
FEEDERS = ("vine",)                 # holds._assign/_task_ok/_serve, devices.Devices._feed (a held woman's meal), cantor._order


def held_idle(pose):
    """devices.Devices._update_held: an unconscious woman's anim is "idle" in these poses ("unconscious" in the rest)."""
    return pose in ("berth", "cradle", "beam")


def wright_jobs(kind, st, occupied, power, plasma, tend, can=True):
    """alien_mind._wright's machine jobs for one device: [(score, job)] (can: the kinds' hooks exist - dev_cocoon's
    crack and ripe, dev_loom's collect; the device has a stand, is whole and unclaimed: the caller's)."""
    jobs = []
    can_crack = can_collect = can
    if kind == "frame" and st.get("on") is False and occupied and power > 0.15:
        if float(plasma) < 0.5:
            jobs.append((1.25 * (0.6 + tend * 0.6), "restart"))
    elif kind == "cocoon" and can_crack:
        ripe = clamp(_f_((st or {}).get("grow"))) >= 0.95              # (dev_cocoon.Cocoon.ripe: FULL)
        if ripe:
            jobs.append((1.0 * (0.6 + tend * 0.6), "crack"))
    elif kind == "loom" and can_collect and float(st.get("tray", 0) or 0) > 0:
        jobs.append((0.9 * (0.6 + tend * 0.6), "collect"))
    elif kind == "dynamo" and st.get("jam"):
        jobs.append((1.6 * (0.6 + tend * 0.6), "unjam"))
    return jobs


def _f_(v, d=0.0):
    """dev_cradle.f_ (what dev_cocoon.ripe reads the shell's growth with): a finite float, or d."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return d if v != v or v in (float("inf"), float("-inf")) else v


SKIN_W = 1.1                        # alien_mind._skin_jobs: a worn Mask's face, 1.1 x (0.6 + 0.6 tend)


def drone_jobs(kind, st, tend, can=True):
    """alien_mind._drone's device job: a loom's tray carried to the vaults, [(score, job)]."""
    if kind == "loom" and can and float((st or {}).get("tray", 0) or 0) > 0:
        return [(0.8 + 0.3 * tend, "collect")]
    return []


# alien_actions.HollowTend.begin: a job's seconds at the machine, and the jobs worked with the "work" anim (step)
TEND_DUR = {"restart": 4.0, "unjam": 5.0, "crack": 6.0, "collect": 4.0, "skin": 10.0}
TEND_WORK = ("restart", "unjam", "crack", "collect", "skin")
