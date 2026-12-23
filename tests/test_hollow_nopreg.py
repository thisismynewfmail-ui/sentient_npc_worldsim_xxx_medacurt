"""The Hollow never takes a pregnant woman (decisions.md, "No pregnancy and no birth anywhere in the Hollow"; package
NOPREG) - on stand-ins: no world, a few seconds.

  ASK    hollow.takeable and takeable_id: an alive adult woman who is not pregnant - her body in the world, the index
         entry's "preg" or her record's body out of it; junk fails closed
  SHIPS  every way a harrow-ship takes or chooses someone: the launch, its target asked again on the way, the raid's two
         picks (in the world, out of it), the hover's last moment, the beam, the reckoned roll, the crew's unseen fetch
  CANTOR the pick of the raids and lures out of the world, for v1 missions and v2 ones, and whom it takes instead
  PUT    a device's put in the world and out of it, the Sorting Maw's intake, a woman set in from the player's canister
         (who stays in it) - and one a device holds already is still moved (never stranded by a refusal)
  LOAD   whoever an older save still holds is let go at the load, whatever holds her: free, before the hive's gate, what
         held her empty, her pregnancy put forward by the time she was held and by nothing else, the hive's alarm and
         everybody else as they were; one who is not pregnant stays exactly as she was
  ALIENS the units' own paths (alien_mind.py, alien_actions.py, holds.py: WP-23's files) and the manager's two takings

Every path is driven twice in a fresh hive: with an unpregnant adult, whom it must take or choose (else the check would
prove nothing), and with a pregnant one, whom it must leave exactly as she was.

SKIP: a path in a file of another package that does not use hollow.takeable yet.  Its control is driven all the same; the
refusal becomes a check by itself once that file imports takeable (runs/nopreg/for_wp23.md lists the lines).

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_nopreg.py [ask ships cantor put load aliens]
"""
import contextlib
import inspect
import json
import math
import os
import random
import sys
import time
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                                  # noqa: E402
from sentient import hollow as HOLLOW                                     # noqa: E402
from sentient.core import errors                                          # noqa: E402
from sentient.hollow import alien_actions as AA                           # noqa: E402
from sentient.hollow import alien_mind as AM                              # noqa: E402
from sentient.hollow import cantor as C                                   # noqa: E402
from sentient.hollow import dev_maw as MAW                                # noqa: E402
from sentient.hollow import devices as D                                  # noqa: E402
from sentient.hollow import holds as HOLDS                                # noqa: E402
from sentient.hollow import hooks as HOOKS                                # noqa: E402
from sentient.hollow import manager as M                                  # noqa: E402
from sentient.hollow import route as RT                                   # noqa: E402
from sentient.hollow import ufo as UFO                                    # noqa: E402
from sentient.life.memory import GAME_DAY as GD                           # noqa: E402

FAILS, SKIPS = [], []
TOWN = {"id": "t1", "x": 300.0, "z": 0.0, "r": 40, "h": 60, "name": "Tarn"}


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return bool(ok)


def skip(what, why):
    print("SKIP %s (%s)" % (what, why))
    SKIPS.append(what)


# ====================================================================== the stand-in
BOUND = ("take", "abduct_record", "_unparty", "_stow", "_favourite", "learn_explorer", "hive_at", "inside", "pen_at",
         "_heal_let_go", "_let_go_at_load")


def stand(v2=False):
    """A v1 hive with one device of each sort a taking ends in, two pens, a Pilot and a Reaper out of the world, its
    ship, a town; the manager's own takings and its let-go bound on the stand-in.  v2: a factory hive with its ledger, as
    a load has it before its plan is back (the extent's box for its walls)."""
    H = HS.stand_h()
    for name in BOUND:
        setattr(H, name, types.MethodType(getattr(M.HollowManager, name), H))
    H.strip = lambda n, by=None, why="contact", hive=None: STRIPPED.append((n.id, why)) or 1
    del STRIPPED[:]
    s = H.s
    s.clock.t, s.clock.hour = 40 * GD, 23.0
    s.npcs.convos, s.player.party, s.player.capsules = {}, [], []
    s.townreg = types.SimpleNamespace(room_at=lambda *a: (None, None), by_key={})
    s.town_by_id = {"t1": TOWN}
    s.npcs.by_town = {"t1": []}
    H.town = lambda tid: TOWN if tid == "t1" else None
    if v2:
        plan = HS.load_plan()
        hive = HS.v2_hive(H, plan)
        hive["a"].update({"gate_out": [plan["gate"]["outside"][0], 60 + plan["gate"]["outside"][1], plan["gate"]["outside"][2]],
                          "pad": [plan["pad"][0], 60 + plan["pad"][1], plan["pad"][2]]})
        hive.update({"bounds": plan["extent"], "half": plan["half"], "r": 90.0})
    else:
        hive = HS.v1_hive(H, a={"gate_out": [0, 61, -40], "pad": [20, 61, 0]}, bounds=[-34, -34, 34, 34], half=34)
        for kind in ("frame", "berth", "loom", "maw", "cradle"):
            HS.device(H, hive, kind)
        hive["pens"] = [{"id": "h1:p%d" % i, "cells": [[10 + 4 * i, 50, 10]], "door": None, "occ": []} for i in range(2)]
    for uid, caste in (("a_pilot", "pilot"), ("a_reaper", "reaper")):
        unit(H, hive, uid, caste)
    H.next_id = {"hive": 2, "ufo": 1}
    H.ships = UFO.Ships(H)
    H.ships._ensure_hive(hive)
    return H, hive


STRIPPED = []


def unit(H, hive, uid, caste, world=False):
    n = HS.woman(H, uid, seed=900 + len(uid) + len(caste))
    n.d.update({"species": HOLLOW.SPECIES, "hollow": {"hive": hive["id"], "caste": caste, "drives": {}}})
    H.s.npcs._write(n.d)
    H.s.npcs.index[uid].update({"ax": "unit", "hcaste": caste, "pos": [0.5, 61.0, 0.5], "pos_valid": True})
    if uid not in hive["units"]:
        hive["units"].append(uid)
    if world:
        H.s.npcs.active[uid] = n
        n.pos = [2.5, 61.0, 0.5]
        n.percepts = []
    return n


def adult(H, preg=None, nid="w1", world=False, pos=(301.0, 60.0, 1.0), seed=5):
    """An adult woman of the town, out of doors and alone.  preg: None, or where the game has it - "entry" (the index),
    "record" (her record; the entry behind it, as sync_record leaves it), "world" (her body, in the world)."""
    n = HS.woman(H, nid, seed=seed, age=30.0)
    n.pos = list(pos)
    n.d["pos"] = list(pos)
    n.inv.slots[0] = {"k": "apple", "n": 2}
    n.d["wallet"] = 12.0
    now = H.now()
    bp = {"father": None, "t0": round(now - 60 * GD, 1), "due": round(now + 20 * GD, 1)}
    if preg == "world":
        n.body.pregnant = dict(bp)
    d = n.to_json()
    if preg == "record":
        d["body"]["pregnant"] = dict(bp)
    H.s.npcs._write(d)
    H.s.npcs.index[nid].update({"town": "t1", "pos": list(pos), "pos_valid": True, "loc": {"kind": "street", "key": None},
                                "tags": {}, "wallet": 12.0, "state": "active" if world else "background",
                                "preg": dict(bp) if preg == "entry" else None})
    H.s.npcs.by_town["t1"].append(nid)
    if world:
        n.percepts = []
        H.s.npcs.active[nid] = n
    return n


def of_hive(H, hive, nid):
    """Is she the hive's in any way (her body, her record, the index, the hive's own lists)?"""
    sm = H.s.npcs.index[nid]
    n = H.s.npcs.active.get(nid)
    d = n.d if n is not None else H.s.npcs.records[nid]
    return bool(sm.get("ax") or sm.get("taken") or sm.get("tow") or nid in hive["captives"]
                or any(d.get(k) for k in ("taken", "ahold", "tether", "crown", "beam"))
                or any(nid in dev["occ"] for dev in hive["devices"].values())
                or any(nid in p["occ"] for p in hive["pens"])
                or any(nid in u["cargo"] or (u.get("beam") or {}).get("target") == nid for u in H.ships.ships.values()))


def herself(H, nid):
    """All there is of her, to compare: her record or her body, what she carries, the index."""
    n = H.s.npcs.active.get(nid)
    d = [n.d, n.inv.slots, n.wallet, n.body.pregnant, n.body.unconscious] if n is not None else H.s.npcs.records[nid]
    return json.dumps([d, H.s.npcs.index[nid]], sort_keys=True, default=str)


def drive(name, fn, world=False, skip_why=None):
    """One way of taking (or choosing) someone: fn(H, hive, nid) -> whether it did - for an unpregnant adult, who must be
    taken, and for a pregnant one by each place the game keeps it, whom it must leave as she was."""
    for preg in (None,) + (("world",) if world else ("entry", "record")):
        H, hive = stand()
        n = adult(H, preg, world=world)
        was = herself(H, n.id)
        did = bool(fn(H, hive, n.id)) or of_hive(H, hive, n.id)
        if preg is None:
            check(did, "%s: an unpregnant adult is taken (the path is real)" % name)
        elif skip_why and did:
            skip("%s: a pregnant woman is refused" % name, skip_why)
        else:
            check(not did and herself(H, n.id) == was,
                  "%s: a pregnant woman is refused, nothing of hers touched%s"
                  % (name, {"entry": " (by the index)", "record": " (by her record, the index behind it)"}.get(preg, "")))


@contextlib.contextmanager
def dice(value):
    """Every roll of the global dice comes out as value (the ships' own rolls)."""
    was = random.random
    random.random = lambda: value
    try:
        yield
    finally:
        random.random = was


# ====================================================================== ASK
def sec_ask():
    H, hive = stand()
    ask, by_id = HOLLOW.takeable, HOLLOW.takeable_id
    n = adult(H, None, "a", world=True)
    p = adult(H, "world", "b", world=True)
    check(ask(n) and not ask(p), "takeable: her body in the world decides")
    e = {"sex": "f", "age": 30.0, "alive": True}
    rec = dict(e, body={"alive": True, "pregnant": None})
    bp = {"t0": 0.0, "due": 1e9}
    check(ask(e) and ask(rec) and not ask(dict(e, preg=bp)) and not ask(dict(e, body={"pregnant": bp})),
          "takeable: an index entry's preg, a record's body")
    check(not ask(dict(e, age=17.9)) and not ask(dict(e, sex="m")) and not ask(dict(e, alive=False))
          and not ask(dict(e, state="dead")) and not ask(dict(e, body={"alive": False})),
          "takeable: nobody target_ok refuses (under 18, a man, the dead)")
    junk = (None, 7, "w1", [], {}, dict(e, sex=None), dict(e, age=None), dict(e, age="x"), dict(e, body=3),
            dict(e, body=[1]), dict(e, preg=True), dict(e, preg="?"), dict(e, body={"pregnant": 1}), types.SimpleNamespace(),
            types.SimpleNamespace(sex="f", age=30.0, alive=True), types.SimpleNamespace(sex="f", age=30.0, alive=True, body=None))
    bad = [j for j in junk if ask(j) is not False]
    check(not bad, "takeable: what cannot be read is refused (%d kinds of junk; let through: %r)" % (len(junk), bad))
    H, hive = stand()
    for preg, nid in ((None, "a"), ("entry", "b"), ("record", "c")):
        adult(H, preg, nid)
    got = [by_id(H.s.npcs, i) for i in ("a", "b", "c", "nobody")]
    check(got == [True, False, False, False], "takeable_id: out of the world the entry and her record both (%r)" % got)
    H.s.npcs.records.pop("a")
    check(not by_id(H.s.npcs, "a"), "takeable_id: no record to read, refused")


# ====================================================================== SHIPS
def ship(H, hive, nid=None, **m):
    u = H.ships._of(hive)[0]
    u.update({"state": "cruise", "crew": ["a_pilot", "a_reaper"], "out": ["a_pilot", "a_reaper"], "cargo": [],
              "pos": [301.0, 74.0, 1.0], "busy_set": True, "live": False,
              "mission": dict({"kind": "abduct", "target": nid, "tid": "t1", "phase": "out", "t0": 0.0, "hover_h": 14.0}, **m)})
    return u


def sec_ships():
    def launch(H, hive, nid):
        return H.ships.launch(hive, {"kind": "abduct", "target": nid}) is not None
    drive("a ship's launch", launch)
    drive("a ship's launch at someone in the world", launch, world=True)

    def on_the_way(H, hive, nid):
        return H.ships._still_ok(ship(H, hive, nid), nid)
    drive("a ship on its way to someone in the world", on_the_way, world=True)
    H, hive = stand()
    adult(H, "entry")
    check(not on_the_way(H, hive, "w1"), "a ship on its way: turned from her by the index, out of the world")

    def raid_far(H, hive, nid):                     # (the background's pick handed over as it was before it asked: the ship's own)
        u = ship(H, hive, None, kind="raid", search_t0=0.0)
        was, C._pick_victim = C._pick_victim, lambda *a, **k: nid
        try:
            H.ships._raid_search(u, 1.0, False)
        finally:
            C._pick_victim = was
        return u["mission"].get("target") == nid
    drive("a ship's raid on a town out of the world", raid_far)

    def raid_live(H, hive, nid):
        return H.ships._pick_live(ship(H, hive, None, kind="raid"), TOWN) == nid
    drive("a ship's raid on a town in the world", raid_live, world=True)

    def hover(H, hive, nid):                        # (its own last look, whatever it was told on the way)
        u = ship(H, hive, nid, settle=0.0)
        u["state"] = "hover"
        H.ships._still_ok, H.ships._open_sky = (lambda u_, i: True), (lambda u_, n_: True)
        began = []
        H.ships._beam_start = lambda u_, n_: began.append(n_.id)
        H.ships._st_hover(u, 0.05, True)
        return began == [nid]
    drive("a ship over her head", hover, world=True)

    def beam(H, hive, nid):
        H.ships._beam_start(ship(H, hive, nid), H.s.npcs.active[nid])
        return bool(H.s.npcs.active[nid].d.get("beam"))
    drive("a ship's beam", beam, world=True)

    def roll(H, hive, nid):
        with dice(0.0):
            H.ships._roll(ship(H, hive, nid))
        return False
    drive("a ship's beam out of the world", roll)

    def fetch(H, hive, nid):
        with dice(0.0):
            H.ships._fetch(ship(H, hive, nid, fetch={"by": "a_reaper", "t0": 0.0, "give_up": None}), 1.0, False)
        return False
    drive("a ship's crew sent in, unseen", fetch)


# ====================================================================== CANTOR
def mission(H, hive, kind, v2=False):
    m = {"id": "m1", "kind": kind, "unit": "a_reaper", "tid": "t1", "state": "work", "work_t": H.now(), "t": H.now()}
    if v2:
        m["v2"] = True
    hive["missions"] = [m]
    H.s.clock.hour = 23.0 if kind == "raid" else 19.0
    return m


def sec_cantor():
    for kind in ("raid", "lure"):
        def go(H, hive, nid, kind=kind):
            m = mission(H, hive, kind)
            for _ in range(60):                      # (sixty nights: the odds alone never save her)
                C._advance_one(H, hive, m, 2 * GD, H.now())
                if m["state"] != "work":
                    m.update({"state": "work", "work_t": H.now()})
                if m.get("cargo"):
                    break
            return False
        drive("a %s out of the world" % kind, go)
    # among others: the refused are passed over, whoever is left is taken, and nobody when nobody is
    H, hive = stand()
    for i in range(6):
        adult(H, ("entry", "record")[i % 2], "p%d" % i, seed=20 + i)
    dice_ = random.Random(3)
    alone = [C._pick_victim(H, TOWN, lone=True, rnd=dice_.random) for _ in range(40)]
    adult(H, None, "c0", seed=40)
    adult(H, None, "c1", seed=41)
    got = [C._pick_victim(H, TOWN, lone=lone, rnd=dice_.random) for lone in (True, False) for _ in range(60)]
    check(set(alone) == {None} and set(got) == {"c0", "c1"},
          "the pick of a town of eight, six of them refused: only ever the other two (%r), nobody when they are away"
          % sorted(set(got), key=str))
    # the pick itself is as it was: the same dice, the same woman (nobody refused)
    H, hive = stand()
    for i in range(7):
        adult(H, None, "c%d" % i, seed=60 + i)
        H.s.npcs.index["c%d" % i]["loc"] = {"kind": ("street", "home", "work")[i % 3], "key": None}
    a, b, weights = random.Random(9), random.Random(9), _weights(H)
    same = [C._pick_victim(H, TOWN, rnd=a.random) == first_by_weight(weights, b.random()) for _ in range(200)]
    check(all(same), "the pick where nobody is refused: one roll, the choice it always made (%d of 200)" % sum(same))


def first_by_weight(weights, r):
    """The pick's own reckoning before this package: one roll over the weights in the town's order."""
    r *= sum(w for w, _ in weights)
    for w, nid in weights:
        r -= w
        if r <= 0:
            return nid
    return weights[-1][1]


def _weights(H):
    """Each one's weight as the pick has it (asked of it one at a time: alone in the town her share is the whole, beside
    a known other it is the roll at which the choice changes)."""
    ids = list(H.s.npcs.by_town["t1"])
    base = ids[0]
    out = []
    for nid in ids:
        if nid == base:
            out.append((1.0, nid))
            continue
        H.s.npcs.by_town["t1"] = [base, nid]
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2.0
            if C._pick_victim(H, TOWN, rnd=lambda: mid) == base:
                lo = mid
            else:
                hi = mid
        out.append(((1.0 - lo) / max(lo, 1e-9), nid))
    H.s.npcs.by_town["t1"] = ids
    return out


# ====================================================================== PUT
def dev_of(H, hive, kind):
    return H.devices.devices_of(hive, kind)[0]


def sec_put():
    for kind in ("frame", "berth", "cradle"):
        drive("a device's put (%s) in the world" % kind,
              lambda H, hive, nid, k=kind: H.devices.put(H.s.npcs.active[nid], dev_of(H, hive, k)["id"], None, "a1") is None,
              world=True)
        drive("a device's put (%s) out of the world" % kind,
              lambda H, hive, nid, k=kind: H.devices.put_record(nid, dev_of(H, hive, k)["id"], None, by="a1") is None)
    drive("the Sorting Maw's intake",
          lambda H, hive, nid: MAW.intake(H, hive, dev_of(H, hive, "maw"), H.s.npcs.active[nid], "a1") is None, world=True)
    H, hive = stand()                               # (brought in on a cord, not in a device yet: the Maw refuses her too)
    n = adult(H, "world", world=True)
    H.mark_taken(n.d, hive, "a1", how="grab", stage="taken")
    why = MAW.intake(H, hive, dev_of(H, hive, "maw"), n, "a1")
    check(why == "not one it takes" and not n.d.get("ahold") and why in D.Devices.REFUSALS,
          "the Sorting Maw refuses one brought to it already (%r)" % why)

    def canister(H, hive, nid):
        """J at a device with her in the player's canister."""
        s, mgr = H.s, H.s.npcs
        dev = dev_of(H, hive, "frame")
        s.player.pos = [dev["a"][0] + 0.5, dev["a"][1], dev["a"][2] - 0.5]
        s.player.capsules = [{"id": nid}]
        mgr.index[nid]["state"] = "capsule"
        H.devices.at = lambda cell: (hive, dev)
        mgr.activate = lambda i, at=None: mgr.active.setdefault(i, HS.npc_of(H, i))
        H.devices.place_from_capsule("conn", dev["a"], nid)
        mgr.index[nid]["state"] = "background"
        got = nid in mgr.active or not s.player.capsules
        CANISTER.append((len(s.player.capsules), s.sent[-1][1].get("text")))
        return got
    CANISTER = []
    drive("a woman set in from the player's canister", canister)
    check(CANISTER[0][0] == 0 and [c[0] for c in CANISTER[1:]] == [1, 1]
          and {c[1] for c in CANISTER[1:]} == {D.Devices.REFUSALS["not one it takes"]},
          "the canister keeps her, and the player is told in a word (%r)" % CANISTER[1][1])

    # one a device holds already is moved as ever: a refusal in mid-move would leave her nowhere
    H, hive = stand()
    n = adult(H, None, world=True)
    a, b = dev_of(H, hive, "frame"), dev_of(H, hive, "cradle")
    first = H.devices.put(n, a["id"], None, "a1")
    n.body.pregnant = {"t0": H.now(), "due": H.now() + 9 * GD}
    why = H.devices.put(n, b["id"], None, "a1")
    check(first is None and why is None and (n.d.get("ahold") or {}).get("dev") == b["id"] and n.id in b["occ"] and n.id not in a["occ"],
          "one held already is moved to another device, never let fall between them (%r)" % why)
    H, hive = stand()
    n = adult(H, None)
    a, b = dev_of(H, hive, "frame"), dev_of(H, hive, "cradle")
    first = H.devices.put_record(n.id, a["id"], None, by="a1")
    rec = H.s.npcs.load_record(n.id)
    rec["body"]["pregnant"] = {"t0": H.now(), "due": H.now() + 9 * GD}
    H.s.npcs._write(rec)
    why = H.devices.put_record(n.id, b["id"], None, by="a1")
    check(first is None and why is None and n.id in b["occ"] and n.id not in a["occ"], "and out of the world (%r)" % why)


# ====================================================================== LOAD
def hold(H, hive, nid, how):
    """She is held `how`, as a save has her (records and the index).  Returns where, for the messages."""
    mgr = H.s.npcs
    if how in ("frame", "berth", "loom", "cradle"):
        dev = dev_of(H, hive, how)
        why = H.devices.put_record(nid, dev["id"], None, by="a_reaper")
        assert why is None, why
        return
    if how == "cut short":                          # (a save cut short: her record is from after she was let out, the hive's
        hold(H, hive, nid, "frame")                 #  file from before - the device alone still has her, manager._heal)
        rec = mgr.load_record(nid)
        rec.pop("ahold")
        rec["taken"]["stage"] = "loose"
        mgr._write(rec)
        return
    rec = mgr.load_record(nid)
    H.mark_taken(rec, hive, "a_reaper", how="raid", stage="taken")
    mgr._write(rec)
    sm = mgr.index[nid]
    sm.update({"ax": "captive", "taken": {"hive": hive["id"], "stage": "taken"}, "pos": [4.5, 50.0, 4.5], "pos_valid": True})
    if how == "pen":
        H.pen_put_record(hive, hive["pens"][0], nid)
        return
    rec["taken"]["stage"] = {"rack": "ufo"}.get(how, "loose")
    sm["taken"]["stage"] = rec["taken"]["stage"]
    if how == "cord":
        rec["tether"] = {"by": "a_reaper", "t": H.now(), "len": 2.5, "sling": True, "hive": hive["id"], "m": "limp"}
        sm["tow"] = "a_reaper"
    elif how == "crown":
        rec["crown"] = {"hive": hive["id"], "by": "a_reaper", "t": H.now(), "grip": 0.85, "task": {"k": "idle"}, "will": 0.2, "n": 4}
    elif how == "rack":
        H.ships._of(hive)[0]["cargo"].append(nid)
        sm["pos_valid"] = False
    elif how == "beam":                             # (saved in the middle of the lift)
        u, at = H.ships._of(hive)[0], [round(v, 2) for v in rec["pos"]]
        rec["taken"]["stage"] = sm["taken"]["stage"] = "taken"
        rec["beam"] = {"ufo": u["id"], "lift": 0.4}
        u.update({"state": "beam", "crew": ["a_pilot"], "pos": [at[0], at[1] + 14.0, at[2]],
                  "beam": {"on": True, "target": nid, "lift": 0.4, "from": at, "t": H.now()},
                  "mission": {"kind": "abduct", "target": nid, "phase": "take", "t0": H.now(), "hover_h": 14.0}})
    elif how == "pad":                              # (off a ship, on the pad, nobody come for her yet)
        rec["taken"]["stage"] = sm["taken"]["stage"] = "taken"
        H.ships.pending[nid] = [hive["id"], H.now()]
    elif how == "order":
        hive["orders"].append({"id": nid, "to": dev_of(H, hive, "berth")["id"], "t": H.now(), "why": "newcomer"})
    elif how == "move":
        dev = dev_of(H, hive, "berth")
        hive["moves"] = [{"id": nid, "to": dev["id"], "slot": 0, "eta": H.now() + 500.0, "t": H.now()}]
    mgr._write(rec)


HOLDS_OF = ("frame", "berth", "loom", "cradle", "cut short", "pen", "loose", "cord", "crown", "rack", "beam", "pad", "order",
            "move")
HELD_D = 3.5                                        # game days she is held before the load


def everything(H, hive, but=()):
    """The hive, its ships and everybody but `but`, to compare."""
    mgr = H.s.npcs
    ships = {k: dict(u, cargo=[x for x in u["cargo"] if x not in but]) for k, u in H.ships.ships.items()}
    return json.dumps([hive, ships, {k: v for k, v in mgr.records.items() if k not in but},
                       {k: v for k, v in mgr.index.items() if k not in but}], sort_keys=True, default=str)


def lists_of(H, hive, nid):
    """Every list of the hive's and its ships' that still has her."""
    out = [k for k in ("captives", "orders", "moves") if nid in json.dumps(hive.get(k) or [])]
    out += [d["id"] for d in hive["devices"].values() if nid in json.dumps([d["occ"], d.get("res")])]
    out += [p["id"] for p in hive["pens"] if nid in p["occ"]]
    return out + [u["id"] for u in H.ships.ships.values() if nid in u["cargo"]]


def next_steps(H, hive):
    """What the game does next with whoever it still has by name: a beam's lift, the wait on the pad, a unit's walk home."""
    for u in H.ships.ships.values():
        if u["state"] == "beam":
            H.ships._st_beam(u, 1.0, False)
    H.ships._pending_intake(H.now() + GD)
    C._home(H, hive, "a_reaper", H.s.npcs.index["a_reaper"])


KEPT_KEYS = ("units", "money", "power", "alarm", "missions", "stands")


def let_go_from(how, places, v2=False):
    """She is held `how`, made pregnant where the save has it (`places`), HELD_D days pass, the hive is loaded: what is
    not as it should be ({} when all is)."""
    H, hive = stand(v2)
    adult(H, None, "w1")
    adult(H, None, "w2", seed=6, pos=(302.0, 60.0, 1.0))
    mgr, t = H.s.npcs, H.now()
    hold(H, hive, "w1", how)
    if how != "cradle":
        H.devices.put_record("w2", dev_of(H, hive, "cradle")["id"], None, by="a_reaper")
    hive["alarm"] = 0.3
    bp = {"father": "m1", "t0": round(t - 60 * GD, 1), "due": round(t + 20 * GD, 1)}
    rec = mgr.load_record("w1")
    rec["ctx"] = {"act": "hollow_held", "kw": {}}
    rec["captive"] = {"b": 0.9, "frantic": 0.7}
    if "record" in places:
        rec["body"]["pregnant"] = dict(bp, paused=round(t, 1)) if rec.get("ahold") else dict(bp)
    mgr._write(rec)
    mgr.index["w1"]["preg"] = dict(bp) if "entry" in places else None
    H.s.clock.t += HELD_D * GD
    others = everything(H, {k: hive.get(k) for k in KEPT_KEYS}, but=("w1",))
    H._heal_let_go()
    bad = {}
    if everything(H, {k: hive.get(k) for k in KEPT_KEYS}, but=("w1",)) != others:
        bad["the hive or somebody else"] = True
    once = everything(H, hive)
    H._heal_let_go()
    if everything(H, hive) != once:
        bad["a second load"] = True
    next_steps(H, hive)                             # (nobody takes her back by a name left somewhere)
    rec, sm = mgr.records["w1"], mgr.index["w1"]
    if HOOKS.kept(sm) or of_hive(H, hive, "w1") or lists_of(H, hive, "w1") or any(sm.get(k) for k in ("pinned", "display", "tow")):
        bad["still the hive's"] = (sm.get("ax"), sm.get("taken"), lists_of(H, hive, "w1"))
    if (rec.get("was_taken") or {}).get("why") != "let go":
        bad["how she got out"] = rec.get("was_taken")
    gate = RT.gate_spot(H, hive)
    if rec["pos"] != sm["pos"] or sm["pos_valid"] is not True or math.hypot(rec["pos"][0] - gate[0], rec["pos"][2] - gate[2]) > 0.1 \
            or H.inside(hive, rec["pos"], RT.MINOR_PAD) or abs(rec["pos"][1] - H.ships._ground(*gate[::2]) - 1.01) > 0.01:
        bad["where"] = (rec["pos"], sm["pos"], gate)
    now = rec["body"].get("pregnant") or sm.get("preg") or {}
    if abs(now.get("t0", 0) - bp["t0"] - HELD_D * GD) > 0.3 or abs(now.get("due", 0) - bp["due"] - HELD_D * GD) > 0.3 \
            or set(now) != {"father", "t0", "due"} or sm.get("preg") not in (None, now) or rec["body"].get("pregnant") != now:
        bad["the clock"] = (now, sm.get("preg"), bp)
    if rec.get("ctx"):
        bad["what she was doing"] = rec["ctx"]
    if how == "crown" and (rec["captive"]["b"] > 0.45 or rec["captive"]["frantic"]):
        bad["the crown's hold on her"] = rec["captive"]     # (off by its own release, not only gone from her record)
    if (rec.get("med") or {}).get("mark") or (rec.get("med") or {}).get("scars") or (rec.get("med") or {}).get("band"):
        bad["a mark"] = rec["med"]
    return bad


def sec_load():
    for v2 in (False, True):
        for how in HOLDS_OF:
            bad = {}
            for where in (("entry",), ("record",), ("entry", "record")):
                got = let_go_from(how, where, v2)
                if got:
                    bad["by " + " and ".join({"entry": "the index", "record": "her record"}[w] for w in where)] = got
            check(not bad, "at a load (%s%s): free, before the gate, put forward the %.1f days she was held, no alarm, no mark, "
                  "nobody else touched%s" % (how, ", a factory hive" if v2 else "", HELD_D, " - %r" % bad if bad else ""))
    # nobody else is let go: held every one of those ways, not pregnant, nothing at all changes - and the game's next steps
    # do go on with her
    same, on = [], {}
    for how in HOLDS_OF:
        H, hive = stand()
        adult(H, None, "w1")
        hold(H, hive, "w1", how)
        H.s.clock.t += HELD_D * GD
        was = everything(H, hive)
        H._heal_let_go()
        same.append(everything(H, hive) == was)
        if how in ("cord", "beam", "pad"):
            next_steps(H, hive)
            on[how] = [x for x in lists_of(H, hive, "w1") if x not in ("captives", "orders", "moves")]
    check(all(same), "one who is not pregnant is left exactly as she was, held any of those %d ways (%r)" % (len(same), same))
    check(all(on.values()), "and the steps that follow a load do bring her in, had she not been let go (%r)" % on)
    # the dead, a pregnant woman who is nobody's captive, a hive that is gone, junk
    H, hive = stand()
    for nid in ("dead", "free", "orphan"):
        adult(H, "entry", nid, seed=len(nid))
    mgr = H.s.npcs
    mgr.index["dead"].update({"alive": False, "ax": "captive", "taken": {"hive": "h1"}})
    mgr.index["orphan"].update({"ax": "captive", "taken": {"hive": "h9", "stage": "loose"}})
    was = {k: json.dumps([mgr.records[k], mgr.index[k]], sort_keys=True) for k in ("dead", "free")}
    H._heal_let_go()
    check(all(json.dumps([mgr.records[k], mgr.index[k]], sort_keys=True) == v for k, v in was.items())
          and not HOOKS.kept(mgr.index["orphan"]), "the dead and the free are left alone; one of a hive that is gone is free")
    seen = len(errors._seen)
    res = []
    for bp in (True, 1, "yes", {"t0": None}, {"t0": "x", "due": 3}, {"due": 1e9}, {"t0": 1.0, "due": 2.0, "paused": "x"},
               {"t0": 1.0, "due": 1e12, "paused": None}, {"t0": 1.0, "due": "x"}, {"t0": 1.0, "due": [3]}, {"t0": 1.0, "due": float("nan")}):
        H, hive = stand()
        adult(H, None, "w1")
        hold(H, hive, "w1", "frame")
        rec = H.s.npcs.load_record("w1")
        rec["body"]["pregnant"] = bp
        H.s.npcs._write(rec)
        H._heal_let_go()
        res.append(not of_hive(H, hive, "w1") and bool(H.s.npcs.records["w1"]["body"]["pregnant"]))
    check(all(res) and len(errors._seen) == seen, "a damaged record of it lets her go all the same (%r)" % res)
    H, hive = stand()                               # (and a damaged note of whose she is: the hive's own list still has her)
    adult(H, "record", "w1")
    hold(H, hive, "w1", "pen")
    rec = H.s.npcs.load_record("w1")
    rec["taken"] = H.s.npcs.index["w1"]["taken"] = "x"
    H.s.npcs._write(rec)
    H._heal_let_go()
    back = H.s.npcs.records["w1"].get("was_taken") or {}
    check(not of_hive(H, hive, "w1") and back.get("why") == "let go" and len(errors._seen) == seen,
          "a damaged note of whose she is lets her go all the same (%r)" % back)
    # what moved her clock already is not counted again: out of a berth two days ago, in a pen since
    H, hive = stand()
    adult(H, None, "w1")
    hold(H, hive, "w1", "pen")
    t = H.now()
    rec = H.s.npcs.load_record("w1")
    rec["taken"]["t"] = t - 9 * GD
    rec["placed"] = {"t": t - 2 * GD, "by": "a_reaper", "how": "hollow"}
    rec["body"]["pregnant"] = {"t0": t - 30 * GD, "due": t + 40 * GD}
    H.s.npcs._write(rec)
    H._heal_let_go()
    got = H.s.npcs.records["w1"]["body"]["pregnant"]
    check(abs(got["due"] - (t + 42 * GD)) < 0.3 and abs(got["t0"] - (t - 28 * GD)) < 0.3,
          "a stay that has moved it already is not counted twice (%.1f days on, 2.0 wanted)" % ((got["due"] - t - 40 * GD) / GD))


# ====================================================================== ALIENS (another package's files)
class Ctx:
    """The game as a unit's mind reads it: the stand-in's people, everybody out of doors, nobody watching."""

    def __init__(self, H):
        self.H, self.s = H, H.s
        self.active, self.index, self.brains, self.world = H.s.npcs.active, H.s.npcs.index, H.s.npcs.brains, H.s.world
        self.rng = random.Random(1)

    def now(self):
        return self.H.now()

    def privacy_of(self, o):
        return "outdoors"

    def entity_alive(self, i):
        return True

    def __getattr__(self, name):
        return lambda *a, **k: None


def by_file(mod, name):
    """None when that file asks takeable (its refusals are checks), else why they are only printed."""
    if "takeable" in vars(mod):
        return None
    return "%s does not use hollow.takeable yet: %s" % (os.path.basename(mod.__file__), name)


def wants(H, hive, uid, fn, *a, **kw):
    """The candidates a caste's mind adds: [(action class, its target)]."""
    out = []

    def add(score, cls, *args, **k):
        out.append((cls, k.get("target")))
    fn(H, Ctx(H), H.s.npcs.active[uid], hive, *a, add=add, **kw)
    return out


def sec_aliens():
    wp23 = "WP-23's merge"

    def near(H, hive, nid, caste="reaper"):
        """A unit in the world beside her, she inside the hive's walls."""
        u = unit(H, hive, "a_near", caste, world=True)
        n = H.s.npcs.active[nid]
        n.pos = [3.2, 61.0, 0.5]
        u.percepts = [{"kind": "person", "id": nid, "dist": 0.7, "pos": list(n.pos)}]
        return u, n

    why = by_file(AA, wp23)

    def stun(H, hive, nid):
        u, n = near(H, hive, nid, "keeper")
        return AA.stun(Ctx(H), u, n, lash=False)[0]
    drive("a unit's sting", stun, world=True, skip_why=why)

    def take(H, hive, nid):
        u, n = near(H, hive, nid)
        return AA.take(H, Ctx(H), u, n, "grab")
    drive("a unit's grab", take, world=True, skip_why=why)
    drive("a unit setting about her", lambda H, hive, nid: AA.HollowSubdue._ok(near(H, hive, nid)[1], "a_near"), world=True, skip_why=why)

    def lead(H, hive, nid):
        u, n = near(H, hive, nid)
        me = types.SimpleNamespace(kw={"target": nid, "to": "home", "fetch": True}, H=H, hive=hive)
        return AA.HollowLead.begin(me, u, Ctx(H))
    drive("a unit's carry", lead, world=True, skip_why=why)
    H, hive = stand()                               # (one already the hive's: its unit must be able to bring her somewhere)
    adult(H, "world", world=True)
    H.mark_taken(H.s.npcs.active["w1"].d, hive, "a1", how="grab", stage="taken")
    check(lead(H, hive, "w1"), "a unit's carry: one already the hive's is still led on (never left lying)")
    drive("a raid's stalk", lambda H, hive, nid: AA.HollowStalk._target_ok(None, H.s.npcs.active[nid]), world=True, skip_why=why)
    drive("a Mask's lure", lambda H, hive, nid: AA.HollowLure._ok(None, H.s.npcs.active[nid]), world=True, skip_why=why)

    def turn(H, hive, nid):
        u, n = near(H, hive, nid, "mask")
        me = types.SimpleNamespace(stand=lambda a: None, face=lambda a, b: None, turn_t=1.0, spoke=True, H=H, hive=hive, kw={}, tid=nid)
        return AA.HollowLure._turn(me, u, Ctx(H), 0.1, n) != "fail"
    drive("a lure sprung", turn, world=True, skip_why=why)

    why = by_file(AM, wp23)

    def look(H, hive, nid):
        u, n = near(H, hive, nid)
        return any(o is n for _, o in AM._look(Ctx(H), H, hive, u)["spec"])
    drive("whom a unit looks for", look, world=True, skip_why=why)

    def reflex(H, hive, nid):
        u, n = near(H, hive, nid)
        n.body.unconscious = True
        AM._reflex(H, Ctx(H), u, hive, {}, False)
        n.body.unconscious = False
        return (nid, "contact") in STRIPPED
    drive("a unit's strip reflex on one lying senseless", reflex, world=True, skip_why=why)

    def intruder(caste):
        def go(H, hive, nid):
            u, n = near(H, hive, nid, caste)
            see = {"intr": [(u.percepts[0], n)], "loose": [], "down": [], "spec": [], "threat": [], "taken": [], "cover": []}
            got = wants(H, hive, "a_near", getattr(AM, "_" + caste), AA.hv(u), {}, {}, see, True, H.now(), al=None, task={})
            FOUGHT.extend(cls for cls, tgt in got if tgt == nid and issubclass(cls, AA.HollowFight))
            return any(tgt == nid and issubclass(cls, AA.HollowSubdue) for cls, tgt in got)
        return go
    for caste in ("sentinel", "reaper"):
        FOUGHT = []
        drive("a %s's intruder" % caste, intruder(caste), world=True, skip_why=why)
        check(not FOUGHT, "a %s's intruder: she is not fought instead (%d)" % (caste, len(FOUGHT)))

    def eye(H, hive, nid):
        u, n = near(H, hive, nid, "mask")
        H.s.clock.hour = 19.0
        return AM._lure_target(H, Ctx(H), u, hive, TOWN, H.now())[0] is n
    drive("whom a Mask has its eye on", eye, world=True, skip_why=why)

    def after_it(H, hive, nid):                     # (she agreed, it was called away a moment: on with her where she walks)
        u, n = near(H, hive, nid, "mask")
        H.s.npcs.brains[nid] = types.SimpleNamespace(current=AA.A.Follow(target=u.id))
        got = wants(H, hive, u.id, AM._lure_mission, {"form": "mask"}, {"state": "work", "false": "Wren"},
                    dict(TOWN, x=0.0, z=0.0), 0.5, 1.0, H.now())
        return (AA.HollowLure, nid) in got
    if "following(" in inspect.getsource(AM._lure_mission):     # (WP-23's own step: a tree without it has nothing to drive)
        drive("a Mask she walks after already", after_it, world=True, skip_why=why)

    def crew(H, hive, nid):
        u, n = near(H, hive, nid)
        sh = ship(H, hive, nid)
        sh["state"] = "landed"
        out = []
        AM._ship_task(H, Ctx(H), u, AA.hv(u), {"k": "fetch", "target": nid, "ufo": sh["id"]},
                      lambda score, cls, *a, **k: out.append((cls, k.get("target"))))
        return (AA.HollowSubdue, nid) in out
    drive("a ship's crew at her door", crew, world=True, skip_why=why)

    why = by_file(HOLDS, wp23)

    def cord(H, hive, nid):
        u, n = near(H, hive, nid)
        return HOLDS.tether_on(H, n, u.id, True)
    drive("a unit's cord", cord, world=True, skip_why=why)

    def crown(H, hive, nid):
        u, n = near(H, hive, nid)
        return HOLDS.crown_on(H, n, hive, u.id)
    drive("a crown", crown, world=True, skip_why=why)

    why = by_file(M, "every caller of it in this package's files asks first")
    drive("the manager's taking in the world", lambda H, hive, nid: H.take(H.s.npcs.active[nid], None, "grab", hive=hive) is not None,
          world=True, skip_why=why)
    drive("the manager's taking out of the world", lambda H, hive, nid: H.abduct_record(hive, nid, how="raid"), skip_why=why)


# ====================================================================== main
SECTIONS = (sec_ask, sec_ships, sec_cantor, sec_put, sec_load, sec_aliens)


def main():
    t0 = time.time()
    seen = len(errors._seen)
    only = sys.argv[1:]
    for sec in SECTIONS:
        if only and sec.__name__[4:] not in only:
            continue
        print("\n== " + sec.__name__[4:])
        t1 = time.process_time()
        sec()
        print("   (%.1f s of work)" % (time.process_time() - t1))
    check(len(errors._seen) == seen, "nothing went wrong on the way (%s)" % list(errors._seen)[seen:][:3])
    print("\n%.1f s" % (time.time() - t0))
    if SKIPS:
        print("%d SKIPPED (another package's files, runs/nopreg/for_wp23.md)" % len(SKIPS))
    if FAILS:
        print("%d FAILED" % len(FAILS))
        for f in FAILS:
            print("  - " + f)
        sys.exit(1)
    print("ALL OK")


if __name__ == "__main__":
    main()
