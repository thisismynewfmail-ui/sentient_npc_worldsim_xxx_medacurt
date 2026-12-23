"""The factory's ledger on stand-ins (economy_minds.md 11; plan.md WP-05's acceptance): no world, under 3 s.

  E1   closed form: one 1200 s settle = 1200 settles of 1 s = 20 of 60 s - every stock and stored line within 1 %, the
       banks too, every band on the same side (a steady ledger, and one whose banks cross from FULL into DIM)
  E2   the power bands: DIM (the power factor P / 0.6), SHED (shed <= 2 idle and drawing nothing; the doctrine's own kinds
       one band higher), RELEASE (one device every RELEASE_EVERY clock s at any step size, lowest shed first, care
       holding), FAILED (that deck only: its powered
       holders let go, the care kinds kept), the black start (charge 1.0 -> the bank at 0.2), the wheel's own climb and the
       trunk bringing decks 1 and 2 back; care-first allocation
  E3   lumen: discharge equal to the deficit and capped (0.10 + 0.05 a String), cells spent = dis x h / CELL_E exactly
       (the fraction kept), recharge from surplus only with a String, step-size independent
  E4   rationing: two consumers share a short stock in proportion; care first and in full; the debt booked, paid first
       from the next production, the need 1.0 while it stands
  E5   heat: made by labour and fevers, delivered by the Heart's flow, shared by need; the comfort lamps' power draw
  E6   stored lines: sap's uses (the leak, the rams, the alarm, an event), pneuma's (a trip), water's reserve (the
       processes stop in order, drinking never - a debt when dry), charge's leak; the fallbacks published
  E7   multipliers clamped to 0.6..1.4
  E9   every effect key of integration 3.9 on a stand-in device: its effect, its tags (audit F1(1)), no alarm (F-5)
  E10  no dead ends over the full design table (integration 2.3, a fixture until WP-31's rows exist; the registry after)
  E11  the v1 beat unchanged: a recorded beat on a stand-in v1 hive, field for field; the v2 code leaves v1 hives alone
  D3   the lumen care reserve: its size; every ward kept warm through a FAILED deck for N game hours; a dark deck's women
       moved to the other decks' wards within 1 gh; lumen loot refused at or below the reserve (gel, salt, haem too)
  F1   a tag shows its fallback and never a relaxed gate: care_critical names the hive's own droughts only
  P-2  the levels message; init_eco's every v2 key (ECONOMY 1.3); the API on v1 and deck-0 devices (F-7)

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_economy.py
"""
import contextlib
import copy
import io
import json
import re
import math
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402
from sentient.hollow import kindspec as KS                 # noqa: E402

FAILS = []
GH = ECO.GAME_HOUR


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def guarded(fn):
    def run(*a, **kw):
        try:
            return fn(*a, **kw)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (fn.__name__, type(e).__name__, e))
    run.__name__ = fn.__name__
    return run


def near(a, b, rel=0.01, ab=0.01):
    return abs(a - b) <= max(ab, rel * max(abs(a), abs(b)))


# ====================================================================== stand-in kinds (rates from ECONOMY R2)
REC = {"treats": ("blood", "water", "food", "cold", "heat", "plasma", "hb", "plt"), "prio": 1, "rates": {}}
STANDINS = {
    "sx_gen": dict(slots=0, holds=False, deck=(3,), shed=None, makes={"power": 0.4}, needs_power=False),
    "sx_stair": dict(slots=2, deck=(3,), shed=4, draw=0.005, makes={"torque": 0.15, "heat": 0.04},
                     mult=("rhythm", "tone", "grip")),
    "sx_galley": dict(slots=2, deck=(3,), shed=4, draw=0.005, makes={"sap": 0.055, "heat": 0.04},
                      mult=("rhythm", "tone", "grip")),
    "sx_lung": dict(slots=4, deck=(1,), shed=4, draw=0.004, idle=0.004, makes={"pneuma": 0.042, "rhythm": 1.0},
                    eats={"water": 0.05}, mult=("perfusion",)),
    "sx_yoke": dict(slots=2, deck=(3,), shed=None, makes={"water": 0.5, "heat": 0.08}, stores={"water": 20.0},
                    mult=("rhythm",), needs_power=False),
    "sx_orrery": dict(slots=1, deck=(2,), shed=3, draw=0.02, makes={"haem": 0.58}, eats={"salt": 0.01},
                      stores={"haem": 6.0}, heat=0.01, mult=("rhythm", "perfusion", "calm", "anatomy"), tray={"haem": 3}),
    "sx_orchard": dict(slots=2, deck=(2,), shed=5, care=True, draw=0.005, idle=0.004, eats={"gel": 0.05, "salt": 0.005,
                       "water": 0.1}, heat=0.004, recovery=REC),
    "sx_salter": dict(slots=2, deck=(2,), shed=3, draw=0.01, eats={"salt": 0.02}),
    "sx_heart": dict(slots=1, deck=(2,), shed=4, draw=0.02, makes={"flow": 1.0, "temper": 1.0, "lumen": 0.125},
                     mult=("perfusion", "calm")),
    "sx_fever": dict(slots=1, deck=(2,), shed=3, draw=0.01, makes={"serum": 1.0, "heat": 0.05}, eats={"towndust": 0.25}),
    "sx_ward": dict(slots=4, deck=(1,), shed=4, needs_power=False, heat=0.002, session={"kind": "hold"}),
    "sx_spark": dict(slots=2, deck=(1,), shed=2, draw=0.01, makes={"charge": 0.125}, eats={"torque": 0.3}),
    "sx_relay": dict(slots=1, deck=(2,), shed=3, draw=0.01, makes={"nerve": 1.0}),
    "sx_censer": dict(slots=0, holds=False, deck=(1,), shed=2, idle=0.005, makes={"calm": 0.3}, eats={"resin": 0.25},
                      stores={"resin": 6.0}),
    "galvanic": dict(slots=4, deck=(3,), shed=None, draw=0.0, makes={"power": 0.075, "heat": 0.05},
                     eats={"salt": 0.02, "water": 0.1}, stores={"lumen": 20.0}, mult=("rhythm", "grip")),
    "sx_heavy": dict(slots=2, deck=(1,), shed=4, draw=0.15),            # (a heavy powered holder: a deck soon starved)
    "sx_bellows": dict(slots=1, deck=(2,), shed=3, draw=0.005, makes={"ichor": 35.0}, eats={"water": 0.04}, heat=0.005,
                       mult=("rhythm", "perfusion", "anatomy")),
    "sx_climb": dict(slots=2, deck=(3,), shed=4, draw=0.005, makes={"torque": 0.15}, mult=("rhythm", "tone", "grip"),
                     doctrine={"wants": {"labor": 1.3}, "gate": None}),     # (a labour line the labor doctrine wants)
}
COMFORT_STANDINS = ("sx_ward", "sx_orchard")     # (the Shelf Ward's and the Orchard's stand-ins: comfort kinds, 2.6)
_COMFORT0 = []


def register_standins():
    for key, row in STANDINS.items():
        HS.standin_kind(key, **row)
    _COMFORT0[:] = [ECO.COMFORT_KINDS]
    ECO.COMFORT_KINDS = tuple(ECO.COMFORT_KINDS) + COMFORT_STANDINS


def forget_standins():
    for key in STANDINS:
        HS.forget_kind(key)
    if _COMFORT0:
        ECO.COMFORT_KINDS = _COMFORT0.pop()


def hive_with(devs, size="small", doctrine="labor", lumen=12, seed=1, H=None):
    """A v2 hive with only the devices named: [(kind, deck, n women out of the world)] -> (H, hive, {i: dev})."""
    H = H or HS.stand_h()
    hive = HS.v2_hive(H, kinds=[])
    hive["size"], hive["doctrine"], hive["lumen"] = size, doctrine, lumen
    out = {}
    k = 0
    from sentient.hollow import devices as D
    for i, (kind, deck, n) in enumerate(devs):
        kd = D.KINDS.get(kind)
        dev = HS.device(H, hive, kind, deck=deck, i=100 + i, slots=max(n, kd.slots if kd is not None else 1))
        for s in range(n):
            w = HS.woman(H, "e%d_%d" % (seed, k), seed=seed * 1000 + k)
            r = HS.hold_out(H, hive, dev, w, s)
            assert r is None, (kind, r)
            k += 1
        out[i] = dev
    return H, hive, out


def eco_state(hive):
    eco = hive["eco"]
    st = {k: float(v) for k, v in eco["stock"].items()}
    st["lumen"] = ECO.lumen_total(hive)
    st["water_u"] = float(eco["water_u"])
    for line in ("sap", "pneuma", "charge", "brine"):
        st["L." + line] = float(eco["line"][line])
    for d in range(3):
        st["bank%d" % (d + 1)] = float(eco["power"]["bank"][d])
    return st


def same(a, b):
    bad = [(k, round(a[k], 5), round(b[k], 5)) for k in a if not near(a[k], b[k])]
    return bad


# ====================================================================== E1
@guarded
def sec_e1():
    print("-- E1 closed form: one 1200 s settle = 1200 x 1 s = 20 x 60 s")
    devs = [("sx_gen", 3, 0), ("sx_galley", 3, 1), ("sx_lung", 1, 2), ("sx_yoke", 3, 2), ("sx_orrery", 2, 1),
            ("sx_orchard", 2, 2), ("vine", 1, 0), ("cradle", 2, 1), ("frame", 2, 1), ("berth", 1, 2), ("dynamo", 3, 0)]
    H, hive, d = hive_with(devs, lumen=12)
    eco = hive["eco"]
    eco["line"]["sap"] = 0.3
    eco["line"]["pneuma"] = 0.3
    eco["stock"]["salt"] = 9.0
    for i in range(60):                                     # (the instantaneous lines settled first: E1 is about steps)
        H.s.clock.t += 50.0
        ECO.settle(H, hive, 50.0, H.now())
    # a deficit the battery covers for a while: the banks move, inside FULL (the power factor stays 1)
    STANDINS_gen = KS.SPECS["sx_gen"]
    STANDINS_gen["makes"]["power"] = 0.2
    ECO._ROWS.clear()
    base = copy.deepcopy((H, hive))
    runs = {}
    for name, step, n in (("1 x 1200 s", 1200.0, 1), ("1200 x 1 s", 1.0, 1200), ("20 x 60 s", 60.0, 20)):
        H2, hv = copy.deepcopy(base)
        t = H2.now()
        for i in range(n):
            t += step
            ECO.settle(H2, hv, step, t)
        runs[name] = (eco_state(hv), list(hv["eco"]["power"]["band"]))
    a, ba = runs["1 x 1200 s"]
    s0 = eco_state(base[1])
    moved = [k for k in a if abs(a[k] - s0[k]) > 0.005]
    for name in ("1200 x 1 s", "20 x 60 s"):
        b, bb = runs[name]
        bad = same(a, b)
        check(not bad and ba == bb, "E1: %s = 1 x 1200 s - every stock, lumen, the cistern, the stored lines and the banks "
              "within 1 %% (%d values, %d moved: %s), bands %s%s" % (name, len(a), len(moved), ",".join(sorted(moved)[:9]),
                                                                    bb, (" - off: %s" % bad[:4]) if bad else ""))
    check(a["bank1"] < s0["bank1"] - 0.01 and min(a["bank1"], a["bank2"], a["bank3"]) >= 0.6 and a["lumen"] < s0["lumen"],
          "E1: the window moves the banks (%.3f -> %.3f) and spends cells (%.2f -> %.2f), inside FULL" % (
              s0["bank1"], a["bank1"], s0["lumen"], a["lumen"]))
    STANDINS_gen["makes"]["power"] = 0.4
    ECO._ROWS.clear()
    # banks crossing FULL into DIM: the same band on every step size
    H, hive, d = hive_with([("sx_gen", 3, 0), ("frame", 2, 1), ("berth", 1, 3), ("memory", 1, 1)], lumen=0)
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.0
    ECO._ROWS.clear()
    hive["eco"]["power"]["bank"] = [0.66, 0.64, 0.62]
    base = copy.deepcopy((H, hive))
    out = []
    for step, n in ((1200.0, 1), (1.0, 1200), (60.0, 20)):
        H2, hv = copy.deepcopy(base)
        t = H2.now()
        for i in range(n):
            t += step
            ECO.settle(H2, hv, step, t)
        out.append((eco_state(hv), list(hv["eco"]["power"]["band"])))
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.4
    ECO._ROWS.clear()
    (a, ba), (b, bb), (c, bc) = out
    check(ba == bb == bc and "dim" in ba and not same(a, b) and not same(a, c),
          "E1: banks crossing FULL into DIM end on the same side for every step (%s; banks %.3f %.3f %.3f)" % (
              ba, a["bank1"], a["bank2"], a["bank3"]))


# ====================================================================== E2
@guarded
def sec_e2():
    print("-- E2 the power bands, per deck")
    devs = [("memory", 1, 1), ("maw", 1, 1), ("frame", 1, 1), ("berth", 1, 1), ("sx_gen", 3, 0), ("frame", 2, 1),
            ("cradle", 2, 1), ("organ", 2, 1), ("cocoon", 3, 1), ("dynamo", 3, 0), ("loom", 3, 1)]
    H, hive, d = hive_with(devs, lumen=0)
    mem, maw, fr1, be1, gen, fr2, cr2, org2, coc3, dyn, loom3 = (d[i] for i in range(11))
    pw = hive["eco"]["power"]

    def at(bank_d, d_, dtc=0.5):
        pw["bank"][d_] = bank_d
        H.s.clock.t += dtc
        ECO.settle(H, hive, dtc, H.now())
    # DIM: the power factor is P / 0.6; care runs in full
    at(0.45, 1)
    check(pw["band"][1] == "dim" and near(ECO.power_factor(hive, fr2), pw["bank"][1] / 0.6, ab=1e-6)
          and ECO.power_factor(hive, cr2) == 1.0,
          "E2 DIM: deck 2 at %.3f: the frame at P / 0.6 (%.3f), the cradle (care) at 1" % (
              pw["bank"][1], ECO.power_factor(hive, fr2)))
    # SHED: shed <= 2 idle (no draw), the rest at P / 0.6; the doctrine's own kinds one band higher
    for x in (mem, maw):
        x["st"]["on"] = True                            # (running: a stopped device draws nothing, as in v1)
    at(0.7, 0)
    need_full = pw["need"][0]
    at(0.2, 0)
    at(0.2, 0)
    idle = [ECO.shed_now(hive, x) for x in (mem, maw, fr1, be1)]
    drop = need_full - pw["need"][0]
    check(pw["band"][0] == "shed" and idle == [True, True, False, False] and near(drop, 0.03 + 0.01, ab=1e-6),
          "E2 SHED: deck 1 at 0.2 - the Memory Loom (shed 1) and the Maw (2) idle, drawing nothing (need %.3f -> %.3f), "
          "the frame (3) at P / 0.6, the berth (care) on (%s)" % (need_full, pw["need"][0], idle))
    sp_frame = ECO.row("frame")
    hive["doctrine"] = "harvest"
    up = ECO.eff_shed(hive, sp_frame)
    hive["doctrine"] = "archive"
    up_mem = ECO.eff_shed(hive, ECO.row("memory"))
    hive["doctrine"] = "labor"
    check(up == 4 and up_mem == 2 and ECO.eff_shed(hive, sp_frame) == 3,
          "E2: the doctrine's own WANTS kinds count one band higher (harvest's frame %s, archive's Memory Loom %s)" % (
              up, up_mem))
    # RELEASE: one device every RELEASE_EVERY clock s while the deck stays there (2.5's "one device a beat" at the near
    # cadence, a rate in clock time: the same releases at the same times whatever the beat), lowest shed first; care
    # holds.  The same hive once in beats of 0.5 s and once in one window of 2.5 s: releases at 0, 1 and 2 s
    base_rel = copy.deepcopy((H, hive))
    order = []
    for i in range(6):
        at(0.1, 0)
        order.append([x["kind"] for x in (mem, maw, fr1, be1) if not any(x["occ"])])
    H5, hv5 = copy.deepcopy(base_rel)
    pw5 = hv5["eco"]["power"]
    pw5["bank"][0] = 0.1
    H5.s.clock.t += 2.5
    ECO.settle(H5, hv5, 2.5, H5.now())
    one = sorted(dv["kind"] for dv in hv5["devices"].values() if dv["deck"] == 1 and dv["kind"] != "berth"
                 and not any(dv["occ"]) and dv["kind"] in ("memory", "maw", "frame"))
    check(pw["band"][0] == "release" and order[0] == ["memory"] and order[1] == ["memory", "maw"]
          and order[2] == ["memory", "maw"] and order[3] == ["memory", "maw", "frame"]
          and order[5] == ["memory", "maw", "frame"] and any(be1["occ"]) and one == ["frame", "maw", "memory"]
          and ECO.RELEASE_EVERY == 1.0,
          "E2 RELEASE: one device every %g clock s, lowest shed first - after beats of 0.5 s %s - the berth (care) "
          "holds; one window of 2.5 s lets the same three go (%s)" % (ECO.RELEASE_EVERY, [o[-1:] for o in order[:4]],
                                                                     one))
    check(any(fr2["occ"]) and any(org2["occ"]) and any(loom3["occ"]),
          "E2 RELEASE: only that deck lets go (deck 2's frame and organ, deck 3's loom held)")
    # RELEASE goes by the kind's own shed: a doctrine's WANTS kind of shed 4 is let go too, last within its band (2.5:
    # "they shed last within their band") - never working on through the brown-out
    H2, hive2, d2 = hive_with([("sx_gen", 3, 0), ("sx_climb", 3, 2), ("sx_heavy", 3, 2), ("frame", 3, 1)], lumen=0)
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.0
    ECO._ROWS.clear()
    pw2 = hive2["eco"]["power"]
    pw2["bank"][2] = 0.12
    order2, seen = [], set()
    for i in range(12):
        H2.s.clock.t += 0.25
        ECO.settle(H2, hive2, 0.25, H2.now())
        for x in (d2[3], d2[2], d2[1]):
            if not any(x["occ"]) and x["kind"] not in seen:
                seen.add(x["kind"])
                order2.append((x["kind"], round(i * 0.25, 2)))
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.4
    ECO._ROWS.clear()
    check(pw2["band"][2] == "release" and ECO.eff_shed(hive2, ECO.row("sx_climb")) == 5
          and [k for k, _ in order2] == ["frame", "sx_heavy", "sx_climb"] and [t for _, t in order2] == [0.0, 0.75, 1.75],
          "E2 RELEASE in a labor hive: the frame (3), then the shed-4 kinds - the labour line the doctrine wants last "
          "- one a clock second (%s)" % order2)
    # FAILED: that deck only; its powered holders let go, the care kinds kept (the reserve)
    hive["lumen"] = 20
    at(0.04, 1)
    check(pw["failed"][1] and pw["band"][1] == "failed" and not any(fr2["occ"]) and not any(org2["occ"])
          and any(cr2["occ"]) and not pw["failed"][0] and not pw["failed"][2] and any(loom3["occ"]) and any(coc3["occ"]),
          "E2 FAILED: deck 2 dark - its frame and organ let go, its cradle (care, on the reserve) kept; decks 1 and 3 "
          "untouched (care_f %.2f)" % pw["care_f"][1])
    late = HS.woman(H, "e2_late", seed=777)
    HS.hold_out(H, hive, fr2, late, 0)
    for i in range(3):
        at(0.3, 1, dtc=5.0)
    check(not any(fr2["occ"]) and any(cr2["occ"]),
          "E2 FAILED: dark all along - a woman put into a powered device there meanwhile is let go at the next beat")
    check(pw["failed"][1] and pw["bank"][1] < ECO.FAIL_AT, "E2: a dark deck's bank never climbs past 0.05 by itself "
          "(%.3f)" % pw["bank"][1])
    # the black start: charge 1.0 -> the bank at 0.2
    hive["eco"]["line"]["charge"] = 0.6
    no = ECO.black_start(hive, 2, H.now())
    hive["eco"]["line"]["charge"] = 1.0
    yes = ECO.black_start(hive, 2, H.now(), by="wright")
    check(not no and yes and not pw["failed"][1] and near(pw["bank"][1], 0.2, ab=1e-9)
          and hive["eco"]["line"]["charge"] < 1e-9,
          "E2 black start: refused on 0.6 of charge; on 1.0 the bank is set to 0.2 and the charge spent")
    # the wheel's own climb (deck 3), and the trunk bringing decks 1 and 2 back after an hour
    for dv in (mem, maw, fr1):
        dv["occ"] = [None] * len(dv["occ"])
    pw["failed"] = [True, False, True]
    pw["fail_t"] = [H.now(), None, H.now()]
    pw["bank"] = [0.0, 0.8, 0.0]
    for s in range(3):
        w = HS.woman(H, "walker%d" % s, seed=70 + s)
        HS.hold_out(H, hive, dyn, w, s)
    dyn["st"]["spin"] = 0.75
    t_climb = None
    t_one = None
    for i in range(80):
        H.s.clock.t += 10.0
        ECO.settle(H, hive, 10.0, H.now())
        if t_climb is None and not pw["failed"][2]:
            t_climb = i
        if t_one is None and not pw["failed"][0]:
            t_one = i
    check(t_climb is not None and t_one is not None and t_one > t_climb,
          "E2: the wheel's walkers lift dark deck 3 by themselves (after %s beats of 10 s), and deck 1 lights again "
          "through the trunk once deck 3 has stood lit an hour (after %s)" % (t_climb, t_one))
    # care first
    need, care, w = [0.5, 0.4, 0.3], [0.1, 0.2, 0.0], [1.0, 1.2, 1.0]
    a = ECO.care_first(1.0, need, care, w)            # (no deck reaches its need: in proportion to (need - care) x w)
    want = [(n_ - c_) * w_ for n_, c_, w_ in zip(need, care, w)]
    pa = [c_ + 0.7 * x / sum(want) for c_, x in zip(care, want)]
    b = ECO.care_first(0.15, need, care, [1.0, 1.0, 1.0])
    c = ECO.care_first(1.15, need, care, [1.0, 3.0, 1.0])     # (deck 2's weight would give it past its need: capped)
    check(all(near(x, y, ab=1e-9) for x, y in zip(a, pa)) and all(near(x, y, ab=1e-9) for x, y in
                                                                 zip(b, [0.05, 0.10, 0.0]))
          and near(sum(c), 1.15, ab=1e-9) and near(c[1], 0.4, ab=1e-9) and all(x <= n_ + 1e-9 for x, n_ in zip(c, need))
          and near((c[0] - 0.1) / 0.4, (c[2] - 0.0) / 0.3, ab=1e-9),
          "E2 care first: care in full, the rest in proportion to need - care (capped at each deck's need); short of "
          "care, care shared by care and nothing else fed (%s; %s; %s)" % (
              [round(x, 3) for x in a], [round(x, 3) for x in b], [round(x, 3) for x in c]))


# ====================================================================== E3
@guarded
def sec_e3():
    print("-- E3 lumen: the battery")
    H, hive, d = hive_with([("sx_gen", 3, 0), ("frame", 2, 2), ("berth", 1, 1)], lumen=30)
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.05
    ECO._ROWS.clear()
    pw = hive["eco"]["power"]
    ECO.settle(H, hive, 0.001, H.now())
    reserve = ECO.care_reserve(hive)
    before = ECO.lumen_total(hive)
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    need = sum(pw["need"])
    supply = pw["supply"]
    lack = need - supply
    spent = before - ECO.lumen_total(hive)
    check(lack > 0 and near(pw["dis"], min(lack, ECO.DIS_BASE), ab=1e-9) and near(spent, pw["dis"] * 1.0 / ECO.CELL_E,
                                                                                    ab=1e-6),
          "E3: the discharge is the deficit (%.4f pu, under the cap) and the cells spent are dis x h / CELL_E exactly "
          "(%.4f)" % (pw["dis"], spent))
    check(isinstance(hive["lumen"], int) and 0.0 <= pw["lumen_f"] < 1.0 and near(hive["lumen"] + pw["lumen_f"],
                                                                               before - spent, ab=1e-6),
          "E3: whole cells in hive['lumen'] (v1's int), the fraction in lumen_f (%d + %.4f)" % (hive["lumen"],
                                                                                              pw["lumen_f"]))
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.0
    ECO._ROWS.clear()
    for dv in range(6):
        HS.device(H, hive, "frame", deck=2, i=300 + dv)
    ws = [HS.woman(H, "e3x%d" % i, seed=3000 + i) for i in range(6)]
    for i, w in enumerate(ws):
        HS.hold_out(H, hive, hive["devices"]["%s:frame:%d" % (hive["id"], 300 + i)], w, 0)
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    check(near(pw["dis"] - pw["dis_c"], ECO.DIS_BASE, ab=1e-9) and sum(pw["need"]) - pw["supply"] > ECO.DIS_BASE
          and near(pw["dis_c"], sum(pw["care"]) - pw["supply"], ab=1e-9),
          "E3: a deficit past the cap draws the cap (%.3f of a %.3f lack; no String) - and care's own share besides, "
          "never capped (%.3f)" % (pw["dis"] - pw["dis_c"], sum(pw["need"]) - pw["supply"], pw["dis_c"]))
    st = HS.device(H, hive, "galvanic", deck=3, i=399)
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    check(near(pw["dis"] - pw["dis_c"], ECO.DIS_BASE + ECO.DIS_STRING, ab=1e-9),
          "E3: each String raises the cap by 0.05 (%.3f)" % (pw["dis"] - pw["dis_c"]))
    # the reserve: nothing but care draws it (the generator covers care, not the rest)
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.1
    ECO._ROWS.clear()
    hive["lumen"], pw["lumen_f"] = int(reserve) + 1, 0.0
    for i in range(10):
        H.s.clock.t += 50.0
        ECO.settle(H, hive, 50.0, H.now())
    check(ECO.lumen_total(hive) >= ECO.care_reserve(hive) - 1e-6,
          "E3: a deficit with no care short stops at the care reserve (%.3f cells left, the reserve %.3f)" % (
              ECO.lumen_total(hive), ECO.care_reserve(hive)))
    # recharge from surplus, only with a String
    KS.SPECS["sx_gen"]["makes"]["power"] = 2.0
    ECO._ROWS.clear()
    hive["lumen"], pw["lumen_f"] = 5, 0.0
    hive["devices"].pop(st["id"])
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    no_string = ECO.lumen_total(hive)
    hive["devices"][st["id"]] = st
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    sur = pw["supply"] - sum(pw["need"])
    got = ECO.lumen_total(hive) - no_string
    check(no_string == 5.0 and got > 0 and near(got, sur * 1.0 * ECO.CHG_EFF / ECO.CELL_E, ab=1e-4),
          "E3: the pile charges cells from the surplus only with a String (%.3f cells = %.3f pu x 0.6 / 0.05)" % (got, sur))
    # step-size independent
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.1
    ECO._ROWS.clear()
    hive["lumen"], pw["lumen_f"] = 34, 0.0
    hive["devices"].pop(st["id"])
    base = copy.deepcopy((H, hive))
    ends = []
    for step, n in ((600.0, 1), (1.0, 600), (25.0, 24)):
        H2, hv = copy.deepcopy(base)
        t = H2.now()
        for i in range(n):
            t += step
            ECO.settle(H2, hv, step, t)
        ends.append(ECO.lumen_total(hv))
    check(max(ends) - min(ends) < 1e-6 and ends[0] < 34.0, "E3: the same cells spent whatever the step (%s)" % [
        round(e, 6) for e in ends])
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.4
    ECO._ROWS.clear()
    # care's draw on the cells is not held to the pile's rate (D3): 30 stasis pods and nothing generating
    H, hive, d = hive_with([("sx_gen", 3, 0), ("berth", 1, 30)], lumen=40)
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.0
    ECO._ROWS.clear()
    pw = hive["eco"]["power"]
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.4
    ECO._ROWS.clear()
    check(pw["dis_c"] > ECO.DIS_BASE + ECO.DIS_STRING and pw["care_f"][0] >= 0.999,
          "E3: care past the pile's cap still draws in full from the cells (%.3f pu of care, fed %.3f)" % (pw["dis_c"],
                                                                                                 pw["care_f"][0]))
    # a non-care consumer of lumen (the skin vat growing a face) never eats into the care reserve
    H, hive, d = hive_with([("sx_gen", 3, 0), ("skinvat", 1, 0), ("berth", 1, 2)], lumen=0)
    vat = d[1]
    vat["mask"] = "a_mask"
    res = ECO.care_reserve(hive)
    hive["lumen"], hive["eco"]["power"]["lumen_f"] = int(res), res - int(res)
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    check(hive["eco"]["share"].get("lumen") == 0.0 and vat["sat"]["lumen"] == 0.0
          and ECO.lumen_total(hive) >= res - 1e-6,
          "E3/D3: a non-care consumer of lumen (the skin vat) gets nothing at the reserve, the reserve kept (%.3f)" %
          ECO.lumen_total(hive))


# ====================================================================== E4
@guarded
def sec_e4():
    print("-- E4 rationing, care first, debts")
    H, hive, d = hive_with([("sx_gen", 3, 0), ("sx_salter", 2, 2), ("sx_orrery", 2, 1), ("sx_orchard", 2, 2)])
    sal, orr, och = d[1], d[2], d[3]
    eco = hive["eco"]
    eco["stock"]["salt"] = 0.03
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    care = 0.005 * 2
    other = 0.02 * 2 + 0.01
    share = (0.03 - care) / other
    check(near(eco["share"]["salt"], share, ab=1e-3) and near(sal["sat"]["salt"], orr["sat"]["salt"], ab=1e-9)
          and och["sat"]["salt"] == 1.0 and eco["stock"]["salt"] < 1e-9 and not eco["debt"].get("salt"),
          "E4: two consumers share a short stock in proportion (%.3f each), care first and in full (the Orchard's "
          "%.3f), nothing left" % (eco["share"]["salt"], care))
    check(near(ECO.rate(hive, sal), eco["share"]["salt"] * ECO.power_factor(hive, sal) * sal["mx"], ab=1e-6),
          "E4: rate() = satisfaction x power factor x multiplier (%.3f)" % ECO.rate(hive, sal))
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    debt = eco["debt"].get("salt", 0.0)
    check(near(debt, care, ab=1e-9) and eco["share"]["salt"] == 0.0 and ECO.needs(H, hive).get("salt") == 1.0,
          "E4: with none left care still gets it: a debt booked (%.4f), every other consumer gets nothing, the need 1.0"
          % debt)
    paid = ECO.put(hive, "salt", 0.004)
    check(near(eco["debt"]["salt"], care - 0.004, ab=1e-9) and eco["stock"]["salt"] == 0.0 and near(paid, 0.004, ab=1e-9),
          "E4: production pays the debt first (%.4f left owed, nothing banked)" % eco["debt"]["salt"])
    ECO.put(hive, "salt", 1.0)
    check("salt" not in eco["debt"] and near(eco["stock"]["salt"], 1.0 - (care - 0.004), ab=1e-9),
          "E4: then into the bank (%.4f)" % eco["stock"]["salt"])
    have = eco["stock"]["salt"]
    res = ECO.reserve_of(hive, "salt")
    got = ECO.draw(hive, "salt", 5.0)
    eco["stock"]["gel"] = 0.0
    g = ECO.draw(hive, "gel", 0.1, care=True)
    check(res > 0 and near(got, have - res, ab=1e-9) and near(eco["stock"]["salt"], res, ab=1e-9) and g == 0.1
          and near(eco["debt"].get("gel", 0.0), 0.1, ab=1e-9),
          "E4: draw() outside the settle - anything but care takes only what lies above the reserve (%.3f of 5, the "
          "reserve %.3f kept); care in full, a debt for what is not there" % (got, res))


# ====================================================================== E5
@guarded
def sec_e5():
    print("-- E5 heat: made, delivered by the Heart, shared by need; the comfort lamps")
    H, hive, d = hive_with([("sx_gen", 3, 0), ("sx_stair", 3, 2), ("sx_fever", 2, 1), ("sx_heart", 2, 1),
                            ("cocoon", 3, 1), ("sx_ward", 1, 3), ("cradle", 2, 1)])
    stair, fever, heart, coc, ward, cr = (d[i] for i in range(1, 7))
    for sm in H.s.npcs.index.values():              # (nobody's session ends within the scene's 50 game hours: past its end
        if (sm.get("taken") or {}).get("end_t"):    #  a woman's machine does nothing more with her, and asks no heat for it)
            sm["taken"]["end_t"] = H.now() + 1e6
    eco = hive["eco"]
    L = eco["line"]
    for i in range(40):
        H.s.clock.t += 50.0
        ECO.settle(H, hive, 50.0, H.now())
    made = eco["heat_made"]
    exp_made = 0.04 * 2 * (0.7 + 0.3 * 0.8) * 1.0 * ECO.rate(hive, stair) + 0.05 * ECO.rate(hive, fever)
    need = [0.0, 0.0, 0.0]
    need[0] += 0.002 * 3
    need[1] += 0.004
    need[2] += 0.02 * 1
    flow = L["flow"]
    want = min(1.0, made * min(1.0, flow / 0.6) / sum(need))
    check(near(made, exp_made, ab=1e-4) and all(near(L["heat"][x], want, ab=2e-3) for x in range(3)),
          "E5: heat made by the climbers and the fever (%.4f), delivered by the flow %.2f, shared by need: every deck "
          "%.3f" % (made, flow, L["heat"][0]))
    heart["occ"] = [None]
    for i in range(10):
        H.s.clock.t += 50.0
        ECO.settle(H, hive, 50.0, H.now())
    check(L["flow"] < 0.15 and L["heat"][0] < want - 0.05,
          "E5: a heart left empty stops the flow (%.3f) and the halls cool (%.3f)" % (L["flow"], L["heat"][0]))
    pw = eco["power"]
    cold = L["heat"][0] < ECO.COMFORT_HEAT
    check(cold and near(pw["care"][0], 0.002 * 3, ab=1e-9) and near(pw["care"][1], 0.005 + 0.004, ab=1e-9),
          "E5: the comfort lamps draw power when the halls are cold - as care (deck 1 %.4f: the ward's three; deck 2 "
          "%.4f: the cradle's draw and lamp)" % (pw["care"][0], pw["care"][1]))
    L["heat"] = [0.95, 0.95, 0.95]
    ECO.power_settle(H, hive, ECO.occupancy(H, hive), 0.001, H.now())
    check(near(pw["care"][0], 0.0, ab=1e-9) and near(pw["care"][1], 0.005, ab=1e-9),
          "E5: warm halls: no lamps (%s)" % pw["care"])


# ====================================================================== E6
@guarded
def sec_e6():
    print("-- E6 stored lines, the cisterns, fallbacks")
    H, hive, d = hive_with([("sx_gen", 3, 0), ("sx_galley", 3, 1), ("sx_lung", 1, 1), ("sx_spark", 1, 1),
                            ("sx_yoke", 3, 0), ("vine", 1, 0), ("sx_orchard", 2, 1), ("berth", 1, 3)])
    gal, lung, spark, yoke, vine, och, be = (d[i] for i in range(1, 8))
    eco = hive["eco"]
    L = eco["line"]
    held = 1 + 1 + 1 + 1 + 3
    L["sap"] = 0.5
    s0 = L["sap"]
    r0 = ECO.rate(hive, gal)
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    exp = s0 + 0.055 * (0.7 + 0.3 * 0.8) * r0 - (0.025 + 0.0004 * held)
    check(near(L["sap"], exp, ab=1e-4), "E6 sap: a rower's make less the leak and the rams (%.4f -> %.4f)" % (s0, L["sap"]))
    hive["alarm"] = 0.5
    s1 = L["sap"]
    r1 = ECO.rate(hive, gal)
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    hive["alarm"] = 0.0
    check(near(s1 - L["sap"], (0.025 + 0.0004 * held + 0.02) - 0.055 * (0.7 + 0.3 * 0.8) * r1, ab=1e-4),
          "E6 sap: +0.02 a game hour while the alarm holds the doors (%.4f)" % L["sap"])
    s2 = L["sap"]
    got = ECO.draw_line(hive, "sap", 0.003)
    check(got == 0.003 and near(L["sap"], s2 - 0.003, ab=1e-9), "E6 sap: a seal-door cycle is an event (draw_line)")
    p0 = L["pneuma"]
    ECO.draw_line(hive, "pneuma", 0.02)
    check(near(L["pneuma"], p0 - 0.02, ab=1e-9), "E6 pneuma: a capsule's trip, 0.02")
    c0 = L["charge"]
    rs = ECO.rate(hive, spark)
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    up = L["charge"] - c0
    L["torque"] = 0.1                                   # (no Stair built: the line holds what it is given)
    H.s.clock.t += 1.0
    ECO.settle(H, hive, 1.0, H.now())
    c1 = L["charge"]
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    check(near(up, 0.125 * rs - 0.02, ab=1e-4) and spark["sat"]["torque"] == 0.0 and near(c1 - L["charge"], 0.02,
                                                                                         ab=1e-6),
          "E6 charge: a Spark woman's 0.125 less the leak (%+.4f); with torque under 0.3 no charge, the leak alone "
          "(%.4f)" % (up, c1 - L["charge"]))
    L["torque"] = 0.5
    # the cisterns: processes stop at the reserve in order (the vines first), drinking never
    cap = ECO.cap_of(hive, "water")
    eco["water_u"] = 0.15 * cap + 0.03 * held + 0.09        # (drinking first, then 0.09 over the reserve)
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    served = 0.05 * lung["sat"].get("water", 1.0) + 0.1 * och["sat"].get("water", 1.0) + 0.05 * vine["sat"]["water"]
    check(vine["sat"]["water"] == 0.0 and near(served, 0.09, ab=1e-6) and near(eco["water_u"], 0.15 * cap, ab=1e-6)
          and lung["sat"]["water"] >= och["sat"]["water"] > 0.0,
          "E6 water: 0.09 units over the reserve - the processes served in their order down to it, the vines (the first "
          "to stop) dry (lung %.2f, Orchard %.2f, vines %.2f)" % (lung["sat"]["water"], och["sat"]["water"],
                                                                  vine["sat"]["water"]))
    eco["water_u"] = 0.0
    yoke["occ"] = [None, None]
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now())
    drink = 0.03 * held
    check(near(eco["debt"].get("water", 0.0), drink, ab=1e-6) and vine["sat"]["water"] == 0.0 and och["sat"]["water"]
          == 0.0, "E6 water: dry cisterns - every process stops, drinking does not (a debt of %.3f units)" % drink)
    fb = ECO.fallbacks(hive)
    check("water" in fb and fb["water"]["tag"] is False,
          "E6: the fallback published - Drones carry water (%s)" % fb.get("water"))
    L["torque"], L["pneuma"], L["sap"] = 0.1, 0.1, 0.1
    HS.device(H, hive, "sx_stair", deck=3, i=777)
    H.s.clock.t += 1.0
    ECO.settle(H, hive, 1.0, H.now())
    fb = ECO.fallbacks(hive)
    check({"wheel", "trays", "walk", "crank"} <= set(fb),
          "E6: torque, pneuma and sap short - a Keeper hand-turns the wheel, Drones carry trays, Keepers walk the legs, "
          "Wrights crank the grilles (%s)" % sorted(fb))


# ====================================================================== E7
@guarded
def sec_e7():
    print("-- E7 multipliers")
    H, hive, d = hive_with([("sx_gen", 3, 0), ("sx_orrery", 2, 1), ("sx_lung", 1, 1)])
    orr = d[1]
    eco = hive["eco"]
    eco["line"]["rhythm"] = 1.0
    eco["line"]["calm"] = [1.0, 1.0, 1.0]
    eco["study"]["anatomy"] = 1.0
    eco["stock"]["haem"] = 12.0
    m = ECO.mult(hive, orr)
    raw = (0.85 + 0.25) * (0.85 + 0.3) * 1.0 * (1.1)
    orr["up"] = 2
    KS.SPECS["sx_orrery"]["mult"] = ("rhythm", "perfusion", "calm", "anatomy", "upgrade")
    ECO._ROWS.clear()
    hi = ECO.mult(hive, orr)
    eco["line"]["rhythm"] = 0.0
    eco["line"]["calm"] = [0.0, 0.0, 0.0]
    eco["study"]["anatomy"] = 0.0
    eco["stock"]["haem"] = 0.0
    orr["up"] = 0
    orr["fault"] = True
    lo = ECO.mult(hive, orr)
    KS.SPECS["sx_orrery"]["mult"] = ("rhythm", "perfusion", "calm", "anatomy")
    ECO._ROWS.clear()
    check(near(m, min(1.4, raw), ab=1e-9) and hi == 1.4 and lo == 0.6,
          "E7: the product of the row's factors (%.3f), clamped to 1.4 above (%.3f) and 0.6 below (a fault: %.3f)" % (
              m, hi, lo))


# ====================================================================== E9
@guarded
def sec_e9():
    print("-- E9 every effect key of integration 3.9, its tags (F1(1)), no alarm (F-5)")
    from sentient.hollow import alien_mind as AM
    calls = []
    saved = AM.on_alarm
    AM.on_alarm = lambda *a, **kw: calls.append(a[2:3])
    try:
        H, hive, d = hive_with([("sx_gen", 3, 0), ("sx_orrery", 2, 1), ("sx_relay", 2, 1), ("sx_censer", 1, 0),
                                ("sx_lung", 1, 1), ("sx_salter", 2, 0), ("berth", 1, 1)])
        orr, relay, cen, lung, sal, be = (d[i] for i in range(1, 7))
        eco = hive["eco"]
        a0 = hive["alarm"]
        now = H.now()
        r = ECO.sabotage(H, hive, lung, "stop", "p", now)
        check(r["ok"] and lung["st"]["on"] is False and lung["proc"]["stopped"] and ECO.tagged(hive, "line:pneuma")
              and ECO.tagged(hive, "deck:1") and ECO.tagged(hive, "line:pneuma")["by"] == "p",
              "E9 stop: st.on False, pr.stopped; tagged line:pneuma and deck:1, by the player (%s)" % r["tags"])
        r = ECO.sabotage(H, hive, orr, "jam", "p", now)
        check(r["ok"] and orr["jam"] and not ECO.running(orr) and ECO.tagged(hive, "stock:haem"),
              "E9 jam: as stop and dev['jam']; tagged stock:haem (%s)" % r["tags"])
        orr2 = dict(orr, st=dict(orr["st"]), proc=dict(orr.get("proc") or {}))
        back = ECO.resume(orr2)
        check(back and ECO.running(orr2) and not orr2.get("jam") and not orr2["proc"].get("stopped"),
              "E9: resume() undoes a stop or a jam - every mark it left (the restart and unjam paths call it)")
        r = ECO.sabotage(H, hive, orr, "break", "p", now)
        r2 = ECO.sabotage(H, hive, sal, "break", "p", now)
        check(not r["ok"] and r["why"] == "occupied" and r2["ok"] and sal["broken"],
              "E9 break: refused on an occupied device (%s), done on an empty one" % r["why"])
        r = ECO.sabotage(H, hive, lung, "line_zero:pneuma:2", "p", now)
        H.s.clock.t += 50.0
        ECO.settle(H, hive, 50.0, H.now())
        held = eco["line"]["pneuma"]
        check(r["ok"] and near(held, 0.0, ab=1e-9) and ECO.tagged(hive, "line:pneuma")["until"] >= now + 2 * GH,
              "E9 line_zero:pneuma:2 - held at its floor (%.3f) for 2 gh, tagged to the window" % held)
        eco["line"]["sap"] = 0.7
        r = ECO.sabotage(H, hive, lung, "line_zero:sap:0", "p", now)
        check(r["ok"] and near(eco["line"]["sap"], 0.2, ab=1e-9), "E9 line_zero:sap:0 - emptied now to its floor 0.2")
        before = eco["line"]["calm"][0]
        r = ECO.sabotage(H, hive, cen, "line_zero:calm@dev:0", "p", now)
        for i in range(8):
            H.s.clock.t += 50.0
            ECO.settle(H, hive, 50.0, H.now())
        cut = eco["line"]["calm"][0]
        ECO.mend(hive, cen)
        for i in range(8):
            H.s.clock.t += 50.0
            ECO.settle(H, hive, 50.0, H.now())
        check(r["ok"] and cut < 0.05 and eco["line"]["calm"][0] > 0.2,
              "E9 line_zero:calm@dev:0 - the Censer's share gone until a Wright's service mends it (%.3f -> %.3f -> "
              "%.3f)" % (before, cut, eco["line"]["calm"][0]))
        r = ECO.sabotage(H, hive, relay, "nerve_zero:@deck:1", "p", H.now())
        H.s.clock.t += 1.0
        ECO.settle(H, hive, 1.0, H.now())
        check(r["ok"] and eco["line"]["nerve"][1] == 0.0 and ECO.tagged(hive, "line:nerve") and ECO.tagged(hive, "deck:2"),
              "E9 nerve_zero:@deck:1 - nerve on deck 2 at 0 for the hour, tagged")
        eco["stock"]["haem"] = 6.0
        r = ECO.sabotage(H, hive, orr, "stock_spoil:haem:2", "p", H.now())
        check(r["ok"] and near(eco["stock"]["haem"], 4.0, ab=1e-6) and ECO.tagged(hive, "stock:haem")["lvl"] == 6.0,
              "E9 stock_spoil:haem:2 - two units lost, tagged until the bank is back where it was")
        orr["tray"] = {"haem": 2}
        r = ECO.sabotage(H, hive, orr, "stock_spoil:haem:tray", "p", H.now())
        eco["stock"]["resin"] = 5.0
        r2 = ECO.sabotage(H, hive, cen, "stock_spoil:resin:all", "p", H.now())
        check(r["ok"] and orr["tray"]["haem"] == 0 and r2["ok"] and near(eco["stock"]["resin"], 0.0, ab=1e-6)
              and ECO.tagged(hive, "stock:resin"),
              "E9 stock_spoil: the tray, and 'all' - the device's own store (the Censer's six: %.1f left)" %
              eco["stock"]["resin"])
        eco["stock"]["haem"] = 3.0
        orr.setdefault("proc", {})["yield"] = {"haem": 1.5}
        r = ECO.sabotage(H, hive, orr, "stock_spoil:haem:session", "p", H.now())
        r2 = ECO.sabotage(H, hive, orr, "stock_spoil:haem:flask", "p", H.now())
        check(r["ok"] and r2["ok"] and near(eco["stock"]["haem"], 0.0, ab=1e-6),
              "E9 stock_spoil: the session's yield so far and the current flask")
        hive["ledger"]["e1_0"] = {"t": 999.0}
        eco["study"]["lexicon"] = {"t1": 0.5}
        eco["study"]["designs_p"] = 0.7
        eco["study"]["hands"] = {"crafting": 0.4}
        eco["study"]["home"] = {"t1": 0.3}
        whats = ("ledger", "lexicon", "designs", "hands", "reel", "home", "reading", "voice", "face", "alloc")
        oks = [ECO.sabotage(H, hive, orr if w == "ledger" else lung, "stale:" + w, "p", H.now())["ok"] for w in whats]
        st = eco["study"]
        check(all(oks) and hive["ledger"]["e1_0"]["t"] == 0 and near(st["lexicon"]["t1"], 0.42, ab=1e-9)
              and st["designs_p"] == 0.0 and near(st["hands"]["crafting"], 0.15, ab=1e-9) and near(st["home"]["t1"], 0.25,
                                                                                                  ab=1e-9)
              and eco.get("stale_alloc") and ECO.tagged(hive, "stock:ledger") and ECO.tagged(hive, "stock:known"),
              "E9 stale: every what (%s) - knowledge made stale, tagged; a stale reading or voice never brings her back "
              "to a device" % ", ".join(whats))
        r = ECO.sabotage(H, hive, be, "lockout:2", "p", H.now())
        check(r["ok"] and ECO.locked_out(hive, be, H.now() + GH) and not ECO.locked_out(hive, be, H.now() + 3 * GH),
              "E9 lockout:2 - refused for two game hours")
        r = ECO.sabotage(H, hive, relay, "false_sum", "p", H.now())
        r2 = ECO.sabotage(H, hive, relay, "freeze:census:1", "p", H.now())
        r3 = ECO.sabotage(H, hive, be, "shift_cut", "p", H.now())
        check(r["ok"] and eco["missions_v2"]["false_sum"] and r2["ok"] and eco["freeze"]["census"] > H.now()
              and r3["ok"] and eco["shift"]["cut"] and ECO.tagged(hive, "stock:reckon") and ECO.tagged(hive, "stock:census"),
              "E9 false_sum, freeze:census:1, shift_cut - applied and tagged")
        r = ECO.sabotage(H, hive, be, "-", "p", H.now())
        r2 = ECO.sabotage(H, hive, be, "(step)", "p", H.now())
        r3 = ECO.sabotage(H, hive, be, "melt_her", "p", H.now())
        r4 = ECO.sabotage(H, hive, be, "take:salt:1", "p", H.now())
        check(r["ok"] and not r["tags"] and r2["ok"] and not r3["ok"] and not r4["ok"],
              "E9 '-' and '(step)' change nothing; an unknown key or a loot key is refused (%s; %s)" % (r3["why"],
                                                                                                    r4["why"]))
        eco["stock"]["haem"] = 3.0
        t1 = ECO.take_loot(H, hive, orr, "take:haem_flask:1", "p")
        orr["tray"] = {"clotsilk": 2}
        t1b = ECO.take_loot(H, hive, orr, "take:clot_silk:1", "p")
        eco["stock"]["ichor"] = 120.0
        t2 = ECO.take_loot(H, hive, orr, "take:ichor_vial:n", "p")
        lung["tray"] = {"plates": 2, "silk": 1, "lumen": 1.5}
        t3 = ECO.take_loot(H, hive, lung, "take:tray", "p")
        be.setdefault("proc", {})["item"] = {"k": "ring", "n": 1, "owner": "e1_9"}
        t4 = ECO.take_loot(H, hive, be, "take:hoard", "p")
        t5 = ECO.take_loot(H, hive, be, "take:thrall_crown:1", "p")
        check(t1["ok"] and t1["items"] == [{"k": "haem_flask", "n": 1}] and near(eco["stock"]["haem"], 2.0, ab=1e-9)
              and t1b["ok"] and orr["tray"]["clotsilk"] == 1
              and t2["ok"] and t2["n"] == 2 and near(eco["stock"]["ichor"], 20.0, ab=1e-6)
              and t3["ok"] and {i["k"] for i in t3["items"]} == {"chitin_plate", "neural_silk", "lumen_cell"}
              and near(lung["tray"]["lumen"], 0.5, ab=1e-9) and t4["ok"] and t4["items"][0]["owner"] == "e1_9"
              and t5["ok"] and t5["items"] == [{"k": "thrall_crown", "n": 1}],
              "E9 take: a Haem Flask from the bank (the flask is its view), a bobbin from the tray, every ready vial "
              "(two of 50 ml), the whole tray, the hoard's thing by identity, her own crown")
        check(hive["alarm"] == a0 and not calls, "E9: no effect raised an alarm (F-5: the panel's raise_alarm is the "
              "one door) - %d calls" % len(calls))
        nows = H.now()
        live = {w: t for w, t in eco["sab"].items()}
        check(all(set(("until", "by", "dev", "eff", "t", "of")) <= set(t) for t in live.values()) and len(live) >= 10
              and all(set(("until", "by", "dev", "eff", "t")) <= set(e) for t in live.values() for e in t["of"]),
              "E9: every tag carries until, by, dev, eff and t, and every effect behind it the same (%d tags)"
              % len(live))
        p1 = [e["eff"] for e in ECO.tagged(hive, "line:pneuma")["of"]]
        check(p1 == ["stop", "line_zero:pneuma:2"],
              "F1(1): a second effect on the same line keeps the first's - line:pneuma stands behind %s" % p1)
        H.s.clock.t = nows + 30 * GH
        ECO.settle(H, hive, 1.0, H.now())
        left = sorted(eco["sab"])
        want = ["deck:1", "deck:2", "line:pneuma", "line:rhythm", "line:sap", "stock:haem", "stock:ichor",
                "stock:reckon", "stock:resin"]
        check(left == want and all(ECO.tagged(hive, w) for w in left),
              "E9: 30 gh on, the tags whose effect is over are gone (the lockout's, the freeze's, the stale "
              "knowledge's, the mended Censer's, the hour's grounding, the looted trays') and those whose effect "
              "stands last: the Lung still stopped (deck 1, pneuma, rhythm), the Orrery jammed and the salter broken "
              "(deck 2), sap and pneuma not refilled, haem, ichor and resin not back, the false sum not flown, the "
              "shift still cut (%s)" % left)
        for dv in (lung, orr, be):
            ECO.resume(dv, hive=hive)
        eco["line"]["sap"], eco["line"]["pneuma"] = 0.7, 0.7
        eco["stock"].update({"haem": 7.0, "ichor": 130.0, "resin": 6.0})
        eco["missions_v2"]["false_sum"] = False
        H.s.clock.t += 1.0
        ECO.settle(H, hive, 1.0, H.now())
        mid = sorted(eco["sab"])
        H.s.clock.t += GH
        ECO.settle(H, hive, 1.0, H.now())
        left = sorted(eco["sab"])
        check(not eco["shift"]["cut"] and mid == want and left == ["deck:2"] and sal["broken"],
              "E9: once undone (the Lung and the Orrery restarted, the shift clock restarted - resume(dev, hive=) - "
              "the lines and stocks back, the mission flown) every tag lapses its margin later; the broken salter's "
              "deck stays the player's until it regrows (%s -> %s)" % (mid, left))
    finally:
        AM.on_alarm = saved


@guarded
def sec_windows():
    print("-- E9 the effects' windows and undo paths (integration 3.9, 2.2; CONTROLS 3.5, 8.1)")
    from sentient.hollow import devices as D

    class Murmur(D.Kind):                               # (a voice whose veins reach every deck: eco_reach)
        kind = "sx_murmur"
        slots = 1
        pose = "frame"
        verbs = {"free": "release"}
        draw = 0.0

        def eco_reach(self, hive, dev):
            return [1, 2, 3]
    HS.standin_kind("sx_murmur", cls=Murmur, slots=1, deck=(2,), shed=1, draw=0.005, makes={"calm": 0.4})
    HS.standin_kind("sx_shelf", slots=4, deck=(1,), shed=4, needs_power=False, st={"w": 0.1},
                    makes={"mainspring": 0.004})
    HS.standin_kind("sx_som", slots=2, deck=(3,), shed=5, care=True, draw=0.005)
    try:
        H, hive, d = hive_with([("sx_gen", 3, 0), ("sx_murmur", 2, 1), ("sx_shelf", 1, 0), ("sx_som", 3, 0),
                                ("sx_yoke", 3, 2), ("berth", 1, 2), ("sx_lung", 1, 4), ("sx_heart", 2, 1)])
        mur, shelf, som, yoke, lung = d[1], d[2], d[3], d[4], d[6]
        eco = hive["eco"]
        L = eco["line"]

        def run(n, dt=GH / 2):
            for _ in range(n):
                H.s.clock.t += dt
                ECO.settle(H, hive, dt, H.now())
        run(8)
        calm0 = list(L["calm"])
        # the Murmur's cut vein (line_zero:calm@deck:0, the verb's argument a vein's deck): that deck's share gone
        # until a Wright's service; the other decks keep theirs
        r = ECO.sabotage(H, hive, mur, "line_zero:calm@deck:0", "p", H.now(), arg=1)
        run(8)
        cut = list(L["calm"])
        long_tag = bool(ECO.tagged(hive, "line:calm"))
        ECO.mend(hive, mur)
        run(8)
        check(r["ok"] and min(calm0) > 0.3 and cut[0] < 0.02 and cut[1] > 0.3 and cut[2] > 0.3 and long_tag
              and L["calm"][0] > 0.3,
              "3.9 line_zero:calm@deck:0 - the Murmur's vein to deck 1 cut: deck 1's calm %.3f -> %.3f, decks 2 and 3 "
              "kept (%.2f, %.2f), tagged 4 gh on; mended, it comes back (%.3f)" % (calm0[0], cut[0], cut[1], cut[2],
                                                                                 L["calm"][0]))
        # a bled pawl (line_zero:mainspring@dev:0): the tier's mainspring emptied now and held there until service
        shelf["st"]["w"] = 0.8
        r = ECO.sabotage(H, hive, shelf, "line_zero:mainspring@dev:0", "p", H.now())
        w0 = shelf["st"]["w"]
        shelf["st"]["w"] = 0.5                          # (women moving wind it: the kind's own work)
        run(1)
        held = shelf["st"]["w"]
        ECO.mend(hive, shelf)
        shelf["st"]["w"] = 0.5
        run(1)
        check(r["ok"] and w0 == 0.0 and held == 0.0 and shelf["st"]["w"] == 0.5 and ECO.tagged(hive, "line:mainspring"),
              "3.9 line_zero:mainspring@dev:0 - the bled pawl empties the tier's mainspring (st.w 0.8 -> %.1f), holds "
              "it there whatever winds it (%.1f) until a Wright's service; then it winds again (%.1f), the tag "
              "standing until it is back where it was" % (w0, held, shelf["st"]["w"]))
        # a stored line emptied (line_zero:pneuma:0, a capsule's bleed): its tag lasts until production refills it
        L["pneuma"] = 0.6
        r = ECO.sabotage(H, hive, lung, "line_zero:pneuma:0", "p", H.now())
        low = L["pneuma"]
        run(4)
        mid = bool(ECO.tagged(hive, "line:pneuma")) and L["pneuma"] < 0.6
        back = None
        for i in range(60):
            run(1, GH)
            if back is None and L["pneuma"] >= 0.6 - 1e-6:
                back = i + 1
            if back is not None and not ECO.tagged(hive, "line:pneuma"):
                break
        check(r["ok"] and low == 0.0 and mid and back is not None and ECO.tagged(hive, "line:pneuma") is None,
              "3.9 line_zero:pneuma:0 - emptied now (%.2f), tagged while the Lung refills it (back at 0.6 after %s "
              "gh), then the tag lapses - not a fixed hour and a half" % (low, back))
        # water: never under the drinking reserve (CONTROLS 3.5: nothing sabotages the cisterns' reserve)
        cap = ECO.cap_of(hive, "water")
        eco["water_u"] = 0.8 * cap
        r0 = ECO.sabotage(H, hive, yoke, "line_zero:water:0", "p", H.now())
        u0 = eco["water_u"]
        r1 = ECO.sabotage(H, hive, yoke, "line_zero:water:3", "p", H.now())
        lows = []
        for i in range(5):                              # (the hold's 3 gh: six half-hours, the sixth its end)
            run(1)
            lows.append(eco["water_u"])
        run(2)
        floor = ECO.WATER_RESERVE * cap
        check(r0["ok"] and r1["ok"] and near(u0, floor, ab=1e-6) and min(lows) >= floor - 1e-6
              and max(lows) <= floor + 1e-6 and not eco["debt"].get("water") and eco["water_u"] > floor,
              "3.9 line_zero:water - emptied or held, the cisterns stop at their drinking reserve (%.2f of %.0f "
              "units), drinking never cut, no debt; the hold over, the Yoke fills them again (%.2f)" % (
                  floor, cap, eco["water_u"]))
        # the shift clock cut (shift_cut): tagged while it stands, undone by a restart at the Somnarium
        r = ECO.sabotage(H, hive, som, "shift_cut", "p", H.now())
        run(60, GH)
        stood = eco["shift"]["cut"] and bool(ECO.tagged(hive, "deck:3"))
        ECO.resume(som)                                 # (no hive: the ledger's part is not undone)
        still = eco["shift"]["cut"]
        ECO.resume(som, hive=hive)
        run(2, GH)
        check(r["ok"] and stood and still and not eco["shift"]["cut"] and not ECO.tagged(hive, "deck:3"),
              "3.9 shift_cut - the shift clock cut and tagged for as long as it stands (60 gh, not a fixed day); "
              "resume(dev, hive=) at the Somnarium restarts it and the tag lapses")
        # a grounded nerve: undone by time or by a restart at the Ganglion (resume with the hive)
        relay = HS.device(H, hive, "sx_relay", deck=2, i=150)
        r = ECO.sabotage(H, hive, relay, "nerve_zero:@deck:10", "p", H.now())
        n_before = len(eco["hold"])
        ECO.resume(relay, hive=hive)
        check(r["ok"] and n_before >= 1 and not any(x.get("src") == relay["id"] for x in eco["hold"]),
              "3.9 nerve_zero - a restart at the Ganglion lifts the grounding before its hours are out")
    finally:
        for k in ("sx_murmur", "sx_shelf", "sx_som"):
            HS.forget_kind(k)


# ====================================================================== E10
# integration 2.3 (makes / eats, resource keys; the tiers of 2.1) - the full design table, until WP-31's rows exist.
# With the errata (docs/factory-design/design/errata.md, audit B1/B2): the Lavage and the Thorn eat no water.
DESIGN = {
    "carousel": ("A", "ledger grade towndust reflex anatomy census", "torque power"),
    "tally": ("A", "census", "power"),
    "shelfward": ("A", "mainspring", "sap gel water heat"),
    "censer": ("A", "calm", "resin"),
    "carillon": ("B", "", "sap power"),
    "lavage": ("B", "", "torque power heat"),
    "drover": ("B", "", "torque power"),                       # (her tone is her body's, not a hive resource)
    "consoler": ("C", "calm", "voices power heat"),
    "mimic": ("C", "mimic", "lexicon power"),
    "lexicon": ("C", "lexicon food tools medicine money", "hoard power"),
    "ignition": ("A", "charge", "torque power"),
    "lung": ("A", "pneuma rhythm", "water power"),
    "orrery": ("A", "haem", "salt power heat"),
    "spinneret": ("A", "clotsilk", "ichor power"),
    "thorn": ("A", "serum heat", "towndust power"),            # (no water: the leaves fan air - errata B2)
    "bellows": ("A", "ichor lumen", "water power heat"),
    "bloom": ("A", "bloom", "ichor power heat"),
    "orchard": ("A", "", "gel salt water haem power heat"),
    "arbour": ("A", "medicine", "geodes clotsilk ichor medicine power heat"),
    "inmost": ("A", "flow temper lumen", "heat power"),
    "lattice": ("C", "reckon", "known known_places power"),
    "murmur": ("C", "calm", "power"),
    "galvanic": ("A", "power lumen heat", "salt water charge"),
    "stepmill": ("A", "torque heat", "crowns power"),
    "galley": ("A", "sap heat", "crowns power"),
    "yoke": ("A", "water heat", ""),
    "palate": ("A", "gel salt gel_q home", "food water power"),
    "somnarium": ("A", "", "power heat"),
    "mindseye": ("C", "designs", "tools power"),
    "mirrorhands": ("C", "hands", "power"),
    "throatway": ("A", "", "pneuma sap plates power"),          # (its idle 0.002)
    "vigil": ("A", "light seen lumen", "water heat"),
    "ganglion": ("A", "nerve", "power"),
    "berth": ("old", "", "power"), "frame": ("old", "gems lumen", "power"), "cocoon": ("old", "geodes", "power heat"),
    "loom": ("old", "plates silk lumen", "crowns power"), "memory": ("old", "known known_places lures faces", "power"),
    "cradle": ("old", "resin", "power heat"), "organ": ("old", "reach", ""), "dynamo": ("old", "power heat", "crowns"),
    "maw": ("old", "hoard", "power"), "vine": ("old", "gel", "water heat"), "echo": ("old", "voices", "power"),
    "skinvat": ("old", "", "faces lumen heat"), "rest": ("old", "", "ichor heat"), "nexus": ("old", "", ""),
}
# who else makes or uses a resource (2.3, 2.12): the hive's units, the castes, the Cantor and its missions, the Masks,
# the Wrights' chores (crowns, repairs, growth, brine), the browser
READERS = {
    "serum": ("units",), "ichor": ("units",), "charge": ("launches", "black start"), "towndust": ("missions",),
    "rhythm": ("every output",), "temper": ("castes",), "nerve": ("crowns",), "calm": ("minds", "yields"),
    "heat": ("growth",), "light": ("sight",), "seen": ("sentinels",), "mainspring": ("grilles",),
    "brine": ("trunk",), "power": ("every powered kind",), "reach": ("missions",), "money": ("masks",),
    "ledger": ("cantor",), "grade": ("cantor",), "census": ("keepers",), "reflex": ("reapers",), "anatomy": ("yields",),
    "mimic": ("masks",), "lexicon": ("masks",), "reckon": ("missions",), "hands": ("looms",), "gel_q": ("feeding",),
    "home": ("feeding",), "designs": ("growth",), "plates": ("repairs", "growth"), "silk": ("crowns", "repairs"),
    "gems": ("repairs", "growth", "bait"), "geodes": ("growth",), "crowns": ("crowned work",), "clotsilk": ("repairs",),
    "bloom": ("growth", "regrowth"), "lures": ("masks",), "known_places": ("lattice", "raids"), "known": ("raids",),
    "faces": ("masks",), "voices": ("lures",), "medicine": ("arbour",), "tools": ("mindseye",), "food": ("palate",),
    "hoard": ("lexicon",), "gel": ("feeding",), "water": ("drinking",), "lumen": ("battery",),
    "salt": ("brine",), "resin": ("censer",), "haem": ("perfusion",), "pneuma": ("capsules",), "sap": ("doors",),
    "flow": ("heat",), "torque": ("belts",),
}
# who else makes a resource (2.2, 2.8): the Wrights' chores, the missions and what the hive takes from people
PRODUCERS = {"crowns": ("a Wright's crown chore",), "brine": ("a Wright's brine chore",),
             "food": ("raids", "pockets the Maw searched"), "hoard": ("pockets the Maw searched", "raids"),
             "money": ("pockets the Maw searched",), "tools": ("the hoard",), "medicine": ("the hoard",),
             "towndust": ("missions home",), "designs": ("the Cantor's own plan",)}
SMALL_FALLBACK = {"gel": "vine", "salt": "palate", "designs": "the Cantor's own plan"}


@guarded
def sec_e10():
    print("-- E10 no dead ends (ECONOMY 2.12)")
    have = [k for k in KS.FACTORY_KEYS if k in KS.SPECS]
    use_registry = len(have) == len(KS.FACTORY_KEYS)
    if use_registry:
        g = KS.flow_graph(tier=None, gen=2)
        table = {k: (KS.SPECS[k]["tier"], [r for r in KS.field(k, "makes", 2) if r != "_how"],
                     list(KS.field(k, "eats", 2))) for k in KS.BLOCK_ORDER}
        src = "the registry (%d rows)" % len(table)
    else:
        table = {k: (t, m.split(), e.split()) for k, (t, m, e) in DESIGN.items()}
        src = "integration 2.3's table (a fixture: %d of the 33 factory rows exist)" % len(have)
    check(len(table) == 47 and set(KS.FACTORY_KEYS) <= set(table), "E10: the full table, 47 kinds, from %s" % src)
    makes, eats = {}, {}
    for k, (tier, m, e) in table.items():
        for r in m:
            makes.setdefault(r, []).append((k, tier))
        for r in e:
            eats.setdefault(r, []).append((k, tier))
    res = set(makes) | set(eats)
    unknown = sorted(r for r in res if r not in KS.RESOURCES)
    check(not unknown, "E10: every key is a resource of integration 3.6 (%s)" % unknown)
    tierA = ("A", "old")
    dead = []
    for r in sorted(res):
        usedA = [k for k, t in eats.get(r, ()) if t in tierA]
        madeA = [k for k, t in makes.get(r, ()) if t in tierA]
        if usedA and not (madeA or PRODUCERS.get(r) or r in SMALL_FALLBACK or r == "power"):
            dead.append((r, "used by %s, made by no tier-A kind" % usedA[:2]))
        if madeA and not (eats.get(r) or READERS.get(r)):
            dead.append((r, "made by %s, used by nobody" % madeA[:2]))
    check(not dead, "E10: every resource a tier-A kind uses is made by a tier-A kind or the hive's own hands, and "
          "every one it makes is used (by a kind, the units, the castes, the Cantor) - %d resources%s" % (
              len(res), (": %s" % dead[:4]) if dead else ""))
    bc = []
    for k, (tier, m, e) in table.items():
        if tier not in ("B", "C"):
            continue
        for r in m:
            if not (eats.get(r) or READERS.get(r)):
                bc.append((k, r, "no consumer"))
        for r in e:
            if not (makes.get(r) or PRODUCERS.get(r) or r == "power"):
                bc.append((k, r, "no producer"))
    check(not bc, "E10: every tier-B and tier-C kind's resources are made and used within a large hive (%s)" % bc[:3])
    small_only = []
    for r, ps in makes.items():
        if ps and all(t in ("B", "C") for _, t in ps) and any(t in tierA for _, t in eats.get(r, ())):
            if r not in SMALL_FALLBACK and not PRODUCERS.get(r):
                small_only.append(r)
    check(not small_only, "E10: no resource a tier-A kind needs is made only by kinds a small hive may not build, but "
          "with a fallback (%s; the fallbacks: %s)" % (small_only, dict(SMALL_FALLBACK, **{
              k: v[0] for k, v in PRODUCERS.items() if k in ("food",)})))
    old = {"gems": ("repairs", "growth", "bait"), "geodes": ("arbour",), "plates": ("repairs",), "silk": ("crowns",),
           "money": ("masks",), "hoard": ("lexicon",), "known_places": ("lattice",)}
    sinks = {r: [k for k, t in eats.get(r, ())] + list(READERS.get(r, ())) for r in old}
    check(all(sinks[r] for r in old), "E10: every old dead end has a sink now (%s)" % {
        r: sinks[r][:2] for r in sorted(sinks)})
    live = KS.flow_graph(tier=None, gen=2)
    lm = [r for r in live["makes"] if r not in res]
    le = [r for r in live["eats"] if r not in res]
    check(not lm and not le, "E10: the live registry's makes and eats are all in the table (%s %s)" % (lm, le))


# ====================================================================== E11
V1_RECORD = json.loads("""
{"beats": [{"alarm": 0.6983, "calls": [["work", 1.0], ["advance", 1.0, false], ["bg_hive", 1.0, false], ["decide", false]],
 "lumen": 1, "power": 0.7232, "reach": 0.498},
 {"alarm": 0.665, "calls": [["work", 20.0], ["advance", 20.0, true], ["bg_hive", 20.0, true], ["gallery"]], "lumen": 1,
 "power": 0.7879, "reach": 0.4582},
 {"alarm": 0.165, "calls": [["work", 300.0], ["advance", 300.0, true], ["bg_hive", 300.0, true], ["decide", true],
 ["gallery"]], "lumen": 1, "power": 1.0, "reach": 0.1},
 {"alarm": 0.0, "calls": [["work", 1200.0], ["advance", 1200.0, false], ["bg_hive", 1200.0, false], ["decide", false]],
 "lumen": 0, "power": 1.0, "reach": 0.1},
 {"alarm": 0.0, "calls": [["work", 1200.0], ["advance", 1200.0, false], ["bg_hive", 1200.0, false], ["decide", false]],
 "lumen": 0, "power": 0.68, "reach": 0.1},
 {"alarm": 0.0, "calls": [["work", 1200.0], ["advance", 1200.0, false], ["bg_hive", 1200.0, false], ["decide", false]],
 "lumen": 0, "power": 0.36, "reach": 0.1},
 {"alarm": 0.0, "calls": [["work", 1200.0], ["advance", 1200.0, false], ["bg_hive", 1200.0, false], ["decide", false]],
 "lumen": 0, "power": 0.04, "reach": 0.1},
 {"alarm": 0.0, "calls": [["work", 50.0], ["advance", 50.0, true], ["bg_hive", 50.0, true], ["decide", true],
 ["gallery"]], "lumen": 0, "power": 0.0367, "reach": 0.1}],
 "captives": ["v0", "v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8"], "held": [], "lost": 1,
 "events": ["got away from the stand-in hive h1.", "The power failed in the stand-in hive h1."],
 "med": {"v0": {"hoarse": 0.0, "hush": 0.0, "plasma": 0.0, "strain": 0.0},
 "v1": {"hoarse": 0.0, "hush": 0.0, "plasma": 0.0, "strain": 0.0},
 "v2": {"hoarse": 0.0, "hush": 0.0, "plasma": 0.0, "strain": 0.0},
 "v3": {"hoarse": 0.0, "hush": 0.0, "plasma": 0.039583, "strain": 0.0},
 "v4": {"hoarse": 0.0, "hush": 0.0, "plasma": 0.0, "strain": 0.0},
 "v5": {"hoarse": 0.0, "hush": 0.0, "plasma": 0.0, "strain": 0.041667},
 "v6": {"hoarse": 0.0, "hush": 0.0, "plasma": 0.0, "strain": 0.091667},
 "v7": {"hoarse": 0.0, "hush": 0.0, "plasma": 0.0, "strain": 0.0},
 "v8": {"hoarse": 0.0, "hush": 0.0, "plasma": 0.0, "strain": 0.0}}}
""")


def v1_scenario(beat_fn=None):
    """A stand-in v1 hive through eight beats of manager's v1 beat (the wheel jammed from the fourth: the lumen burns, the
    power fails): the beat's own arithmetic and order - the device work, the missions, the minds, the Cantor and the
    gallery are recorded calls - with the real drift, escapes and power_fail."""
    from sentient.hollow.manager import HollowManager
    from sentient.hollow import cantor as CANTOR, alien_mind as AM, gallery as GAL
    H = HS.stand_h()
    H._cantor, H._gal = {}, {}
    hive = HS.v1_hive(H, doctrine="labor", lumen=1, power=0.72, reach=0.5, alarm=0.5)
    dyn = HS.device(H, hive, "dynamo", deck=3, i=1)
    fr1, fr2 = HS.device(H, hive, "frame", i=2), HS.device(H, hive, "frame", i=3)
    be = HS.device(H, hive, "berth", i=4)
    cr = HS.device(H, hive, "cradle", i=5)
    org = HS.device(H, hive, "organ", i=6)
    loom = HS.device(H, hive, "loom", i=7)
    k = 0
    for dev, n in ((dyn, 3), (fr1, 1), (fr2, 1), (be, 1), (cr, 1), (org, 1), (loom, 1)):
        for s in range(n):
            w = HS.woman(H, "v%d" % k, seed=100 + k, med={"plasma": 0.1 * (k % 4), "strain": 0.05 * k, "hoarse": 0.2,
                                                         "hush": 0.1})
            HS.hold_out(H, hive, dev, w, s)
            k += 1
    dyn["st"]["spin"] = 0.75
    HS.woman(H, "v_loose", seed=999)
    H.mark_taken(H.s.npcs.records["v_loose"], hive, "a1", stage="loose")
    H.s.npcs.index["v_loose"].update({"ax": "captive", "taken": {"hive": hive["id"], "stage": "loose"},
                                      "pos": [hive["x"] + 300.5, 60.0, hive["z"] + 0.5]})
    calls = []
    saved = (H.devices.work, CANTOR.advance, CANTOR.decide, AM.bg_hive, GAL.stock)
    H.devices.work = lambda hv, dtc, now: calls.append(["work", round(dtc, 3)])
    CANTOR.advance = lambda H_, hv, dtc, now, near: calls.append(["advance", round(dtc, 3), bool(near)])
    CANTOR.decide = lambda H_, hv, now, near: calls.append(["decide", bool(near)])
    AM.bg_hive = lambda H_, hv, dtc, now, near: calls.append(["bg_hive", round(dtc, 3), bool(near)])
    GAL.stock = lambda H_, hv: calls.append(["gallery"])
    beat = beat_fn or getattr(HollowManager, "_hive_beat_v1", None) or HollowManager._hive_beat
    out = {"beats": []}
    try:
        random.seed(1234)
        for i, (dtc, nr) in enumerate(((1.0, False), (20.0, True), (300.0, True), (1200.0, False), (1200.0, False),
                                       (1200.0, False), (1200.0, False), (50.0, True))):
            if i == 3:
                dyn["st"]["jam"] = True
            H.s.clock.t += dtc
            calls.clear()
            beat(H, hive, dtc, H.now(), nr)
            out["beats"].append({"power": hive["power"], "lumen": hive["lumen"], "reach": hive["reach"],
                                 "alarm": hive["alarm"], "calls": [list(c) for c in calls]})
    finally:
        H.devices.work, CANTOR.advance, CANTOR.decide, AM.bg_hive, GAL.stock = saved
    out["held"] = sorted([dev["id"].split(":", 1)[1], o] for dev in hive["devices"].values() for o in dev["occ"] if o)
    out["captives"] = sorted(hive["captives"])
    out["med"] = {nid: {f: round(float((H.s.npcs.index[nid].get("med") or {}).get(f, 0.0) or 0.0), 6)
                        for f in ("plasma", "strain", "hoarse", "hush")} for nid in sorted(H.s.npcs.index)
                  if nid.startswith("v") and nid != "v_loose"}
    out["events"] = [e["text"] for e in H.events]
    out["lost"] = hive["stats"].get("lost", 0)
    out["eco"] = "eco" in hive or hive.get("gen") == 2
    return out


@guarded
def sec_e11():
    print("-- E11 the v1 beat unchanged (a recorded beat on a stand-in v1 hive, field for field)")
    from sentient.hollow.manager import HollowManager
    from sentient.hollow import beat2
    got = v1_scenario()
    bad = []
    for i, (g, w) in enumerate(zip(got["beats"], V1_RECORD["beats"])):
        for f in ("power", "lumen", "reach", "alarm", "calls"):
            if g[f] != w[f]:
                bad.append((i, f, g[f], w[f]))
    for f in ("held", "captives", "lost", "med"):
        if got[f] != V1_RECORD[f]:
            bad.append((f, got[f], V1_RECORD[f]))
    ev_ok = len(got["events"]) == len(V1_RECORD["events"]) and all(w in g for g, w in zip(got["events"],
                                                                                          V1_RECORD["events"]))
    which = "_hive_beat_v1" if getattr(HollowManager, "_hive_beat_v1", None) else "_hive_beat"
    check(not bad and ev_ok and len(got["beats"]) == 8 and not got["eco"],
          "E11: manager.%s on a v1 hive = the recording, field for field (8 beats: power, lumen, reach, alarm, the "
          "calls in order; the drift, the escape, the power failure and its releases)%s" % (which, (": %s" % bad[:3])
                                                                                              if bad else ""))
    H = HS.stand_h()
    hive = HS.v1_hive(H, lumen=4, power=0.5)
    dev = HS.device(H, hive, "frame", i=1)
    snap = json.dumps(hive, sort_keys=True, default=str)
    r = beat2.run(H, hive, 50.0, H.now())
    s = ECO.settle(H, hive, 50.0, H.now())
    check(r is None and s is None and json.dumps(hive, sort_keys=True, default=str) == snap
          and ECO.power_at(hive, dev) == 0.5 and ECO.band(hive, dev) == "dim" and ECO.levels_msg(hive) is None
          and ECO.needs(H, hive) == {} and ECO.view(hive) == {} and ECO.put(hive, "salt", 1) == 0.0,
          "E11: the v2 beat and the settle refuse a v1 hive and change nothing; the API reads it as v1 does (its power "
          "0.5, band dim, no levels message, no ledger)")


# ====================================================================== the v2 beat (2.4)
@guarded
def sec_beat2():
    print("-- the v2 beat: 2.4's order, a game day on the plan's hive")
    from sentient.hollow import beat2, growth, background, ambient, social, cantor as CANTOR, alien_mind as AM
    from sentient.hollow import gallery as GAL
    from sentient.core import errors
    H = HS.stand_h()
    hive = HS.v2_hive(H)
    HS.fill(H, hive, 20, seed=5)
    H.s.player.pos = [hive["x"] + 5.5, hive["y"] + 1.0, hive["z"] + 5.5]     # (near: the gallery's turn too)
    calls = []
    names = [(ECO, "settle"), (ECO, "dark_moves"), (beat2, "reach"), (background, "cursor"), (growth, "step"),
             (CANTOR, "advance"), (AM, "bg_hive"), (background, "moves"), (CANTOR, "decide"), (ambient, "update"),
             (social, "bg"), (GAL, "stock"), (beat2, "drift_and_escapes")]
    saved = [(m, n, getattr(m, n)) for m, n in names]

    def rec(label, fn):
        def f(*a, **kw):
            calls.append(label)
            return fn(*a, **kw)
        return f
    try:
        for m, n, fn in saved:
            setattr(m, n, rec(n, fn))
        H.s.clock.t += 50.0
        beat2.run(H, hive, 50.0, H.now())
    finally:
        for m, n, fn in saved:
            setattr(m, n, fn)
    want = ["settle", "dark_moves", "reach", "cursor", "step", "advance", "bg_hive", "moves", "decide", "update", "bg",
            "stock", "drift_and_escapes"]
    check(calls == want, "the v2 beat runs in ECONOMY 2.4's order: %s" % " > ".join(calls))
    nerr = len(errors._seen)
    H.s.player.pos = [4000.5, 61.0, 4000.5]
    t0 = H.now()
    decided = []
    for i in range(24):
        H.s.clock.t += 50.0
        beat2.run(H, hive, 50.0, H.now())
        decided.append(hive["eco"].get("cantor_t"))
    check(len(errors._seen) == nerr and hive["eco"]["t"] == round(H.now(), 1) and len(set(decided)) == 24
          and all(e["text"] for e in H.events), "a game day of the v2 beat on the plan's hive: nothing went wrong, "
          "the ledger settled every beat, the Cantor decided every beat of 50 s (%d events)" % len(H.events))
    snap = json.dumps(hive, sort_keys=True, default=str)
    check(beat2.run(H, hive, float("nan"), H.now()) is not None and json.loads(snap)["id"] == hive["id"]
          and beat2.run(H, {"id": "x", "gen": 1}, 50.0, H.now()) is None,
          "the v2 beat takes a junk dtc as none, and refuses a v1 hive")


# ====================================================================== D3, F1, P-2, the record
@guarded
def sec_d3():
    print("-- D3 the lumen care reserve")
    H, hive, d = hive_with([("sx_gen", 3, 0), ("cradle", 2, 1), ("cradle", 2, 1), ("berth", 1, 1), ("sx_ward", 2, 2),
                            ("frame", 2, 1)], lumen=0)
    gen, cr1, cr2, be, ward, fr = (d[i] for i in range(6))
    load = 2 * (0.005 + 0.004) + 0.01 + 2 * 0.002
    check(near(ECO.care_reserve(hive), ECO.RESERVE_H * load / ECO.CELL_E, ab=1e-9) and ECO.RESERVE_H == 6.0,
          "D3: the reserve is N = 6 game hours of every deck's care load as if the halls were cold (%.3f pu -> %.2f "
          "cells)" % (load, ECO.care_reserve(hive)))
    reserve = ECO.care_reserve(hive)
    hive["lumen"] = int(math.ceil(reserve)) + 1
    hive["eco"]["power"]["lumen_f"] = 0.0
    hive["eco"]["line"]["heat"] = [0.2, 0.2, 0.2]
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.0                  # (a deep failure: nothing generates, no black start)
    ECO._ROWS.clear()
    pw = hive["eco"]["power"]
    pw["bank"] = [0.04, 0.04, 0.04]
    H.s.clock.t += 1.0
    ECO.settle(H, hive, 1.0, H.now())
    warm, held = [], []
    for i in range(int(ECO.RESERVE_H)):
        H.s.clock.t += GH
        ECO.settle(H, hive, GH, H.now())
        warm.append(min(pw["care_f"]))
        held.append(sum(1 for dv in (cr1, cr2, be, ward) for o in dv["occ"] if o))
    check(all(pw["failed"]) and not any(fr["occ"]) and min(warm) >= 0.999 and min(held) == 5
          and ECO.lumen_total(hive) >= 0.0,
          "D3: every deck dark for %d game hours, nothing generating: the frame let go; the cradles, the berth and the "
          "spring-held ward kept their women, every ward warm on the reserve all along (care fed %.3f at worst; "
          "%.2f of %.2f cells left)" % (len(warm), min(warm), ECO.lumen_total(hive), reserve + 1))
    hive["lumen"], pw["lumen_f"] = 0, 0.0
    ward_women = [o for o in ward["occ"] if o]
    H.s.clock.t += GH
    ECO.settle(H, hive, GH, H.now())
    lit_pens = {p["id"] for p in hive["pens"] if int(p.get("deck", 1)) - 1 < 0}     # (the surface pens: always lit)
    stages = [((H.s.npcs.index.get(n) or {}).get("taken") or {}) for n in ward_women]
    check(not any(cr1["occ"]) and not any(be["occ"]) and not any(ward["occ"]) and max(pw["care"]) <= 1e-9
          and len(ward_women) == 2 and all(tk.get("stage") == "pen" and tk.get("pen") in lit_pens for tk in stages),
          "D3: the reserve spent, the powered care kinds let go at last (v1's semantics) - and the spring-held ward's "
          "women too, its halls cold with no cell left for its lamps (audit D3, plan WP-ECONZ (c)): none left in a cold "
          "care or comfort place on a dark deck (the dark decks' care load %s), each in a lit pen (%s)"
          % (pw["care"], [tk.get("pen") for tk in stages]))
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.4
    ECO._ROWS.clear()
    # a dark deck's women moved to the other decks' wards within 1 gh: a berth's to a berth, never a healthy woman to
    # a Hush Cradle (ECONOMY 3.4: wards; the recovery places for those who need them), a failing one to recovery
    H, hive, d = hive_with([("sx_gen", 3, 0), ("berth", 1, 2), ("frame", 1, 1), ("cradle", 2, 0), ("cradle", 2, 0),
                            ("berth", 2, 0), ("berth", 1, 0), ("berth", 2, 0), ("berth", 3, 0), ("frame", 1, 1)],
                           lumen=40)
    gen, be1, fr1, c1, c2, be2a, be1b, be2b, be3, fx = (d[i] for i in range(10))
    healthy = [o for o in be1["occ"] if o]
    loose = fr1["occ"][0]
    sick = fx["occ"][0]
    H.s.npcs.index[sick]["failing"] = "water"
    w_in = HS.woman(H, "d3_world", seed=4242)
    HS.hold_in(H, hive, be1b, w_in, 0)
    pw = hive["eco"]["power"]
    pw["bank"][0] = 0.04
    t0 = H.now()
    moved_at = None
    dark_then = None
    for i in range(40):
        H.s.clock.t += 2.5
        ECO.settle(H, hive, 2.5, H.now())
        ECO.dark_moves(H, hive, H.now())
        if moved_at is None and not any(o for o in be1["occ"] if o and o != "d3_world"):
            moved_at = H.now() - t0
            dark_then = pw["failed"][0]
    order = [o for o in hive.get("orders") or () if o.get("id") == "d3_world"]
    where = {nid: [dv["kind"] + "@%d" % dv["deck"] for dv in hive["devices"].values() if nid in (dv.get("occ") or ())]
             for nid in healthy + [loose, sick]}
    in_pen = [p["deck"] for p in hive["pens"] if loose in p["occ"]]
    to = H.devices.get(order[0]["to"])[1] if order else None
    hush = [(H.s.npcs.index[n].get("med") or {}).get("hush", 0.0) for n in healthy]
    check(dark_then and moved_at is not None and moved_at <= GH and all(where[n] and where[n][0] == "berth@2"
                                                                         for n in healthy)
          and where[sick] == ["cradle@2"] and not where[loose] and in_pen and in_pen[0] != 1
          and sum(1 for dv in (c1, c2) for o in dv["occ"] if o) == 1 and max(hush) == 0.0
          and order and order[0]["why"] == "dark" and order[0].get("prio") == 3 and to and to["kind"] == "berth",
          "D3: deck 1 dark - within %.1f clock s (1 gh at most) its two healthy women in a berth went to the lit "
          "decks' berths (%s; hush %s - never a Hush Cradle with a berth free), the failing one set down by the frame "
          "to a cradle (%s), the frame's other woman to a lit pen when no ward was left (deck %s), and the one in "
          "the world given a Keeper's order to a berth (%s)" % (moved_at or -1, [where[n] for n in healthy], hush,
                                                                where[sick], in_pen, order[:1]))
    # only care draws the reserve: production's heat is never comfort (R2: the Orrery's 0.01, the Bellows' 0.005; 2.6's
    # growth consumers read heat as a factor) - no care-first power for it, no cell of the reserve
    H, hive, d = hive_with([("sx_gen", 3, 0), ("sx_orrery", 2, 1), ("sx_bellows", 2, 1), ("berth", 1, 1)], lumen=0)
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.0
    ECO._ROWS.clear()
    eco, pw = hive["eco"], hive["eco"]["power"]
    eco["line"]["heat"] = [0.2, 0.2, 0.2]
    comfort = {k: ECO._comfort(ECO.row(k)) for k in ("sx_orrery", "sx_bellows", "vine", "cocoon", "cradle", "sx_ward")}
    res = ECO.care_reserve(hive)
    ECO._set_lumen(hive, res)
    H.s.clock.t += GH
    ECO.settle(H, hive, GH, H.now())
    spent = res - ECO.lumen_total(hive)
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.4
    ECO._ROWS.clear()
    check(comfort == {"sx_orrery": False, "sx_bellows": False, "vine": False, "cocoon": False, "cradle": True,
                      "sx_ward": True}
          and near(res, ECO.RESERVE_H * 0.01 / ECO.CELL_E, ab=1e-9) and pw["care"] == [0.01, 0.0, 0.0]
          and near(spent, 0.01 / ECO.CELL_E, ab=1e-6),
          "D3: only the comfort kinds' warmth is care (%s): in cold halls with the cells at the reserve (%.2f, the "
          "berth's alone) the Orrery's and the Bellows' heat get no care-first power and no cell - %.3f cells spent, "
          "the berth's care" % (sorted(k for k, v in comfort.items() if v), res, spent))
    # lumen loot refused at or below the reserve; gel, salt, haem only above theirs and with no care debt
    H, hive, d = hive_with([("sx_gen", 3, 0), ("cradle", 2, 2), ("berth", 1, 2), ("sx_orchard", 2, 2)], lumen=0)
    cr = d[1]
    res = ECO.care_reserve(hive)
    hive["lumen"], hive["eco"]["power"]["lumen_f"] = int(math.floor(res)), res - math.floor(res)
    r0 = ECO.take_loot(H, hive, cr, "take:lumen_cell:1", "p")
    hive["eco"]["power"]["lumen_f"] += 0.5
    r1 = ECO.take_loot(H, hive, cr, "take:lumen_cell:1", "p")
    hive["lumen"] += 3
    before = ECO.lumen_total(hive)
    dry = ECO.take_loot(H, hive, cr, "take:lumen_cell:n", "p", n=5, dry=True)
    kept = near(ECO.lumen_total(hive), before, ab=1e-12)
    one = ECO.take_loot(H, hive, cr, "take:lumen_cell:1", "p", n=5, dry=True)
    r2 = ECO.take_loot(H, hive, cr, "take:lumen_cell:n", "p", n=5)
    check(not r0["ok"] and r0["why"] == "reserve" and not r1["ok"] and dry["n"] == 3 and kept and one["n"] == 1
          and r2["ok"] and r2["n"] == 3 and ECO.lumen_total(hive) >= res - 1e-9,
          "D3: lumen loot refused at the reserve and half a cell above it; above, only what lies over it (%d of 5; "
          "%.2f cells left, the reserve %.2f) - and never more than the verb's own count (take:lumen_cell:1 gives 1)" % (
              r2["n"], ECO.lumen_total(hive), res))
    eco = hive["eco"]
    eco["stock"]["gel"] = ECO.reserve_of(hive, "gel") + 0.1
    g0 = ECO.take_loot(H, hive, cr, "take:hollow_gel:1", "p")
    eco["stock"]["gel"] = ECO.reserve_of(hive, "gel") + 1.0
    g1 = ECO.take_loot(H, hive, cr, "take:hollow_gel:1", "p")
    eco["debt"]["salt"] = 0.1
    eco["stock"]["salt"] = 5.0
    s0 = ECO.take_loot(H, hive, cr, "take:salt:1", "p")
    v = ECO.view(hive)
    check(not g0["ok"] and g1["ok"] and not s0["ok"] and v["above"]["salt"] is False and "reserve" in v,
          "D3/CONTROLS 3.8: gel only above its reserve (%.2f), salt never while a care debt stands; view() shows "
          "above/reserve (%s)" % (ECO.reserve_of(hive, "gel"), v["above"]))


@guarded
def sec_f1():
    print("-- F1(1) a tag shows its fallback and never a relaxed gate")
    H, hive, d = hive_with([("sx_gen", 3, 0), ("sx_yoke", 3, 2), ("berth", 1, 2), ("sx_heart", 2, 1)])
    yoke, be, heart = d[1], d[2], d[3]
    eco = hive["eco"]
    eco["water_u"] = 2.0
    eco["line"]["water"] = 0.05
    H.s.clock.t += 1.0
    ECO.settle(H, hive, 1.0, H.now())
    own = ECO.care_critical(hive)
    fb_own = ECO.fallbacks(hive).get("water")
    ECO.sabotage(H, hive, yoke, "line_zero:water:2", "p", H.now())
    H.s.clock.t += 1.0
    ECO.settle(H, hive, 1.0, H.now())
    tagged = ECO.care_critical(hive)
    fb_tag = ECO.fallbacks(hive).get("water")
    check("water" in own and fb_own and fb_own["tag"] is False and "water" not in tagged and fb_tag
          and fb_tag["tag"] is True and fb_tag["by"] == "p",
          "F1: a drought of the hive's own is care-critical (%s); the same drought under the player's tag is not - its "
          "fallback flag says so instead (Drones carry water: %s)" % (sorted(own), fb_tag))
    t = ECO.tagged(hive, "line:water")
    H.s.clock.t = float(t["until"]) + 1.0
    ECO.settle(H, hive, 1.0, H.now())
    check(ECO.tagged(hive, "line:water") is None and not eco["hold"] and "water" in ECO.care_critical(hive),
          "F1: a tag ends with its window (and the hold with it): the drought is the hive's own again")
    # a dark deck (its own hive: the water's sabotage above tagged deck 3)
    H2, hive2, d2 = hive_with([("sx_gen", 3, 0), ("sx_galley", 3, 1), ("berth", 1, 2)])
    gal = d2[1]
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.0
    ECO._ROWS.clear()
    pw = hive2["eco"]["power"]
    pw["bank"][2] = 0.04
    H2.s.clock.t += 1.0
    ECO.settle(H2, hive2, 1.0, H2.now())
    cc = ECO.care_critical(hive2)
    fb = ECO.fallbacks(hive2).get("blackstart")
    ECO.sabotage(H2, hive2, gal, "stop", "p", H2.now())
    cc2 = ECO.care_critical(hive2)
    H2.s.clock.t += 1.0
    ECO.settle(H2, hive2, 1.0, H2.now())
    fb2 = ECO.fallbacks(hive2).get("blackstart")
    KS.SPECS["sx_gen"]["makes"]["power"] = 0.4
    ECO._ROWS.clear()
    check("deck:3" in cc and "deck:3" not in cc2 and fb and fb["decks"] == [3] and fb["tag"] is False and fb2["tag"],
          "F1: a dark deck is care-critical until a tag stands behind it; a Wright's black start is its fallback either "
          "way, flagged as the player's work once tagged (%s)" % fb2)
    heart["occ"] = [None]
    H.s.clock.t += 1.0
    ECO.settle(H, hive, 1.0, H.now())
    h_own = "heart" in ECO.care_critical(hive)
    ECO.sabotage(H, hive, heart, "line_zero:flow:2", "p", H.now())
    h_tag = "heart" in ECO.care_critical(hive)
    eco["debt"]["gel"] = 1.0
    eco["debt_t"]["gel"] = H.now() - ECO.GAME_DAY - 1.0
    d_own = "debt:gel" in ECO.care_critical(hive)
    ECO.tag(hive, "stock:gel", 4.0, "p", None, "stock_spoil:gel:4", H.now())
    d_tag = "debt:gel" in ECO.care_critical(hive)
    check(h_own and not h_tag and d_own and not d_tag,
          "F1: a stopped heart and a care debt older than a day are care-critical, never under the player's tag")


@guarded
def sec_f1_power():
    print("-- F1(1) an effect on the trunk's power tags every deck it starves, for as long as it starves it")
    H, hive, d = hive_with([("sx_gen", 3, 0), ("berth", 1, 2), ("sx_heavy", 1, 2), ("sx_heavy", 2, 2),
                            ("cradle", 2, 1)], lumen=0)
    gen = d[0]
    pw = hive["eco"]["power"]
    for _ in range(3):
        H.s.clock.t += 10.0
        ECO.settle(H, hive, 10.0, H.now())
    r = ECO.sabotage(H, hive, gen, "stop", "p", H.now())
    bands0 = [((ECO.tagged(hive, "deck:%d" % (i + 1)) or {}).get("of") or [{}])[0].get("band") for i in range(3)]
    check(sorted(r["tags"]) == ["deck:1", "deck:2", "deck:3", "line:power"] and bands0 == ["full"] * 3,
          "F1(1): the generator (deck 3) stopped by the player tags every deck the trunk feeds and line:power, each "
          "with the band it had (%s, %s)" % (r["tags"], bands0))
    crit, worst = [], set()
    for i in range(30):
        H.s.clock.t += GH
        ECO.settle(H, hive, GH, H.now())
        crit += [k for k in ECO.care_critical(hive) if k.startswith("deck:")]
        worst |= {pw["band"][x] for x in (0, 1)}
    check(not crit and worst & {"release", "failed"} and ECO.tagged(hive, "deck:1") and ECO.tagged(hive, "deck:2"),
          "F1(1): 30 gh with the stop standing - decks 1 and 2 starved (%s) and never once the hive's own drought "
          "(care-critical: %s)" % (sorted(worst), crit[:2]))
    ECO.resume(gen, hive=hive)
    crit, low_tagged, lapsed = [], 0, None
    for i in range(60):
        H.s.clock.t += GH
        ECO.settle(H, hive, GH, H.now())
        crit += [k for k in ECO.care_critical(hive) if k.startswith("deck:")]
        below = [x for x in range(3) if pw["band"][x] != "full"]
        low_tagged += sum(1 for x in below if ECO.tagged(hive, "deck:%d" % (x + 1)))
        if not below and lapsed is None and not any(ECO.tagged(hive, "deck:%d" % (x + 1)) for x in range(3)):
            lapsed = i + 1
        if lapsed is None and below and not all(ECO.tagged(hive, "deck:%d" % (x + 1)) for x in below):
            break
    check(not crit and low_tagged > 0 and lapsed is not None and pw["band"] == ["full"] * 3,
          "F1(1): after the restart every deck the stop left below its band stays tagged (%d deck-hours) until it is "
          "back, then the tag lapses (%s gh on); no deck was care-critical meanwhile (%s)" % (low_tagged, lapsed,
                                                                                         crit[:2]))
    # a second effect on the same deck never ends the first's window: the Dynamo jammed (until a Wright's unjam), then
    # a short lockout of the loom on the same deck
    H, hive, d = hive_with([("sx_gen", 3, 0), ("dynamo", 3, 3), ("loom", 3, 1)])
    dyn, loom = d[1], d[2]
    now = H.now()
    ECO.sabotage(H, hive, dyn, "jam", "p", now)
    ECO.sabotage(H, hive, loom, "lockout:0.2", "p", now)
    both = sorted(e["eff"] for e in ECO.tagged(hive, "deck:3")["of"])
    for i in range(6):
        H.s.clock.t += GH / 2
        ECO.settle(H, hive, GH / 2, H.now())
    t3 = ECO.tagged(hive, "deck:3")
    still = [e["eff"] for e in (t3 or {}).get("of") or ()]
    ECO.resume(dyn, hive=hive)
    for i in range(3):
        H.s.clock.t += GH / 2
        ECO.settle(H, hive, GH / 2, H.now())
    check(both == ["jam", "lockout:0.2"] and still == ["jam"]
          and ECO.tagged(hive, "deck:3") is None,
          "F1(1): a jam and a lockout on one deck both stand behind its tag (%s); 3 gh on, the lockout over and the "
          "Dynamo still jammed, deck 3 is still the player's (%s); unjammed, the tag lapses" % (both, still))


@guarded
def sec_plan():
    print("-- the harness skeleton reads build_hive2's plan (its tuple-keyed grid, tiles and columns, its sets)")
    import importlib.util
    spec = importlib.util.spec_from_file_location("hollow_economy_tool",
                                                  os.path.join(ROOT, "tools", "hollow_economy.py"))
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    fix = HS.load_plan()

    class Gen:                                          # (build_hive2's shape: the fixture's keys and what it trimmed)
        @staticmethod
        def build_hive2(seed, doctrine, size, blocks=True):
            plan = copy.deepcopy(fix)
            plan.pop("_source", None)
            plan["columns"] = {(-6, -6): {"top": -2}, (4, 8): {"top": -14}}
            plan["tiles"] = {(58, -8, 3): "door", (1, -14, 2): "floor"}
            plan["grid"] = [[0, 1], [1, 0]]
            plan["rooms"] = {"hall": {"cells": {(1, 2), (3, 4)}}}
            plan["counts"] = dict(plan.get("counts") or {}, kinds={"berth", "frame"})
            return plan
    try:
        plan, src = tool.plan_for("small", "labor", 7, G=Gen)
        err = None
    except Exception as e:
        plan, src, err = None, None, "%s: %s" % (type(e).__name__, e)
    same = plan is not None and all(plan.get(k) == fix.get(k) for k in HS.PLAN_KEYS if k != "counts")
    H = HS.stand_h()
    hive = HS.v2_hive(H, plan) if plan is not None else None
    want = HS.v2_hive(HS.stand_h(), fix)
    check(err is None and src == "build_hive2" and json.loads(json.dumps(plan)) == plan
          and set(plan) <= set(HS.PLAN_KEYS) and same and plan["counts"]["kinds"] == ["berth", "frame"]
          and hive is not None and sorted(hive["devices"]) == sorted(want["devices"]),
          "the tool's plan_for takes build_hive2's plan as the fixture keeps it - plain JSON, the tuple-keyed grid, "
          "tiles, columns and rooms dropped, sets sorted - and grows the same hive (%s; %d devices)" % (
              err or src, len((hive or {}).get("devices") or ())))
    import tempfile
    scratch = tempfile.mkdtemp(prefix="eco_out_")
    other = os.path.join(scratch, "a_checkout")
    os.makedirs(os.path.join(other, "sub"))
    open(os.path.join(other, ".git"), "w").close()      # (a worktree's .git is a file)
    refused = [tool.refuse_inside(p) for p in (os.path.join(ROOT, "out"), ROOT, os.path.join(other, "sub", "eco"),
                                               other)]
    taken = tool.refuse_inside(os.path.join(scratch, "eco"))
    import shutil
    shutil.rmtree(scratch, ignore_errors=True)
    check(refused == [True, True, True, True] and not taken,
          "the tool refuses an --out in its own checkout or in any other git work tree (a .git on the way up: the "
          "main checkout, a worktree), and takes a scratch folder (%s)" % refused)


@guarded
def sec_record():
    print("-- the v2 record (ECONOMY 1.3), the levels message (P-2), deck 0 (F-7)")
    H = HS.stand_h()
    hive = HS.v2_hive(H)
    eco = hive["eco"]
    keys = {"v", "line", "power", "water_u", "stock", "debt", "study", "amb", "shift", "growth", "decline",
            "missions_v2", "stats"}
    lines = {"torque", "sap", "water", "pneuma", "rhythm", "flow", "temper", "charge", "brine", "heat", "nerve", "calm"}
    stocks = {"haem", "clotsilk", "ichor", "serum", "towndust", "bloom", "salt", "resin", "designs", "gel", "food",
              "plates", "silk", "gems", "geodes", "crowns", "tools", "medicine"}
    check(hive["gen"] == 2 and keys <= set(eco) and lines == set(eco["line"]) and stocks == set(eco["stock"])
          and all(k in hive for k in ("ledger", "census", "social", "moves", "notes"))
          and len(eco["decks"]) == 3 and set(eco["power"]) >= {"bank", "band", "need", "gen", "lumen_f", "failed",
                                                               "fail_t"},
          "init_eco: every v2 key of the hive record (ECONOMY 1.3), the decks from the plan")
    snap = json.dumps(hive["eco"], sort_keys=True)
    ECO.init_eco(hive, HS.load_plan(), now=H.now())
    check(json.loads(json.dumps(hive["eco"], sort_keys=True))["stock"] == json.loads(snap)["stock"],
          "init_eco keeps what a record already has (a reload)")
    HS.fill(H, hive, 20, seed=9)
    for i in range(4):
        H.s.clock.t += GH
        ECO.settle(H, hive, GH, H.now())
    m = ECO.levels_msg(hive)
    from sentient.hollow import logistics as LG
    ok = m["t"] == "hollow" and m["kind"] == "levels" and m["hive"] == hive["id"] and len(m["pw"]) == 3 \
        and len(m["band"]) == 3 and all(abs(v * 20 - round(v * 20)) < 1e-6 and 0.0 <= v <= 1.0
                                        for v in m["pw"] + [m[k] for k in ("tq", "sap", "water", "pneuma", "haem",
                                                                           "gel", "serum", "resin")]) \
        and abs(m["belt"] * 20 - round(m["belt"] * 20)) < 1e-6 and abs(m["belt"] - LG.belt_speed(hive)) <= 0.025 + 1e-9
    check(ok and set(m) == {"t", "kind", "hive", "pw", "band", "tq", "sap", "water", "pneuma", "haem", "gel", "serum",
                            "resin", "belt"}, "P-2: the levels message - every field, 0..1 in steps of 0.05, and the "
          "belts' speed in blocks a second (logistics.belt_speed, steps of 0.05) (%s)" % m)
    maw = [dv for dv in hive["devices"].values() if dv["kind"] == "maw"][0]
    eco["power"]["bank"] = [0.33, 0.9, 0.9]
    check(maw["deck"] == 0 and ECO.deck_index(maw) == 0 and ECO.power_at(hive, maw) == 0.33
          and ECO.level(hive, "heat", maw) == ECO.level(hive, "heat", {"deck": 1})
          and ECO.deck_index({"deck": float("inf")}) == 0 and ECO.deck_index({"deck": "x"}) == 0,
          "F-7: a surface device (the Maw, deck 0) reads deck 1's bank and lines; junk reads deck 1")
    n = ECO.needs(H, hive)
    check(all(0.0 <= v <= 1.0 for v in n.values()) and "power" in n and "reach" in n,
          "needs(): the need vector, every value 0..1 (%d entries)" % len(n))
    # the torque need's day (06-22 h) is the clock's day: sim/clock.py starts day 0 at 06:00
    from sentient.sim.clock import Clock
    H2, hive2, d2 = hive_with([("sx_gen", 3, 0), ("sx_stair", 3, 1)])
    hive2["eco"]["line"]["torque"] = 0.0
    seen = []
    for t in (0.0, 50.0, 800.0, 850.0, 950.0, 1150.0, 1200.0 + 50.0, 5 * 1200.0 + 830.0):
        hive2["eco"]["t"] = t
        hr = Clock(t).hour
        seen.append((round(hr, 2), ECO.needs(H2, hive2)["torque"], 1.0 if 6.0 <= hr < 22.0 else 0.2))
    check(all(abs(got - want) < 1e-9 for _, got, want in seen),
          "needs(): the torque need is full by the clock's day (06-22 h) and a fifth by night - (hour, need, want) %s"
          % seen)
    rec = json.loads(json.dumps(hive))
    check(rec["eco"] == hive["eco"], "the v2 record is plain JSON (it saves and loads as it is)")
    junk = json.loads(re.sub(r"(?<![\d.])0\.9\d*(?![\d.])", "NaN", json.dumps(hive["eco"]), count=3))  # (whole
    #                                                                       numbers 0.9.. made NaN, wherever they are)
    junk["power"]["bank"] = [float("nan"), float("inf"), -3.0]
    junk["line"]["heat"] = [float("nan"), 2.0, 0.5]
    junk["stock"]["gel"] = float("-inf")
    junk["debt"] = {"salt": float("nan"), "gel": 0.4}
    hive["eco"] = junk
    H.s.clock.t += GH
    ECO.settle(H, hive, GH, H.now())
    e = hive["eco"]
    nums = e["power"]["bank"] + e["line"]["heat"] + list(e["stock"].values()) + list(e["debt"].values())
    check(all(math.isfinite(x) for x in nums) and all(0.0 <= b <= 1.0 for b in e["power"]["bank"])
          and "salt" not in e["debt"] and e["power"]["band"][0] in KS.BANDS,
          "a saved ledger with NaN and Infinity in it is made sane on the next beat (banks %s)" % e["power"]["bank"])
    hive["faces"] = 2
    ECO.put(hive, "faces", 1)
    got = ECO.draw(hive, "faces", 1)
    ECO.put(hive, "mimic", 0.3)
    ECO.learn(hive, "lexicon", 0.2, sub="t9")
    from sentient.core import errors
    seen, buf = set(errors._seen), io.StringIO()
    with contextlib.redirect_stderr(buf):
        stray = ECO.put(hive, "no_such_thing", 5.0)
    told = [k for k in errors._seen if k not in seen]
    for k in told:                                  # (asked for: not one of the suite's own errors)
        del errors._seen[k]
    check(hive["faces"] == 2 and isinstance(hive["faces"], int) and got == 1 and near(ECO.study(hive, "mimic"), 0.3,
                                                                                    ab=1e-9)
          and near(ECO.study(hive, "lexicon", "t9"), 0.2, ab=1e-9) and stray == 0.0 and len(told) == 1
          and "no_such_thing" in buf.getvalue() and "no_such_thing" not in hive["eco"]["stock"]
          and "faces" not in hive["eco"]["stock"],
          "the hive's own counters (faces) stay its v1 keys; knowledge goes to study (study/learn); a stray key banks "
          "nothing, and is said (%d)" % len(told))


def main():
    # (the game's own modules first, outside the clock: every live kind's, and the captive mind, whose tables read the live
    # rows as it is imported - before the stand-ins take some of their places)
    from sentient.hollow import captive_mind, devices  # noqa: F401
    devices.load_kinds()
    t0, c0, pace = time.time(), time.process_time(), HS.Pace(8)
    from sentient.core import errors
    nerr = len(errors._seen)
    register_standins()
    try:
        for sec in (sec_e1, sec_e2, sec_e3, sec_e4, sec_e5, sec_e6, sec_e7, sec_e9, sec_windows, sec_e10, sec_e11,
                    sec_beat2, sec_d3, sec_f1, sec_f1_power, sec_plan, sec_record):
            sec()
    finally:
        forget_standins()
    check(len(errors._seen) == nerr, "nothing went wrong (%s)" % list(errors._seen)[nerr:][:2])
    dt, dc = time.time() - t0, time.process_time() - c0
    pace.tick(8)
    check(dc < pace.bound(3.0), "the suite ran in %.2f s of the processor (< 3 s on a quiet machine, this one %.2f times as slow; %.2f s by the "
          "clock on the wall)" % (dc, pace.slow(), dt))
    if FAILS:
        print("\n%d FAILED" % len(FAILS))
        for f in FAILS:
            print("  - " + f)
        sys.exit(1)
    print("\nALL OK")


if __name__ == "__main__":
    main()
