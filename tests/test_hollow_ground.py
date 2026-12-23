"""The devices' shared ground, server side (package KITS): the rules every kind of the Hollow's factory stands on in the
shared server code (the Cantor, the allocator, the ledger, the panels, the minds) - each with the check that failed
before the rule held.  Found by the first readers of the thirty-three device packages; one section a rule:

  * usable     a place to work at rest is a place: the loom, the memory loom and the echo rest with their tile's `on`
               off (nobody works there yet) - only a stop, a jam of the whole machine, a break or the switch bars it;
               a number at st.jam is the kind's own mask or count of places, never "jammed as a whole".

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_ground.py [--unit] [section ...] [--seed n]

--unit: every section too (the pure ones).  The last line is "N failure(s)".
"""
import json
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                           # noqa: E402
from sentient.core import errors                   # noqa: E402
from sentient.hollow import alloc as A             # noqa: E402
from sentient.hollow import cantor as C            # noqa: E402
from sentient.hollow import devices as D           # noqa: E402
from sentient.hollow import economy as ECO         # noqa: E402
from sentient.hollow import kindspec as K          # noqa: E402

FAILS = []
GH = K.GAME_HOUR
GD = K.GAME_DAY
NOW = 400000.0                                     # clock s: hive hour 0 of day 4, as in test_hollow_cantor2.py
MODEL = json.load(open(os.path.join(ROOT, "tests", "data", "registry47_model.json"), encoding="utf-8"))["kinds"]


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def guarded(fn):
    """A section that fails as a whole (an exception) is one FAIL, not a crash."""
    def run(*a, **kw):
        try:
            return fn(*a, **kw)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (fn.__name__, type(e).__name__, e))
    run.__name__ = fn.__name__
    run.__doc__ = fn.__doc__
    return run


# ====================================================================== fixtures
def world(n=0, seed=5, kinds=None):
    """A stand-in small labour hive (tests/data/plan_meta_small.json) with n women held out of the world."""
    H = HS.stand_h()
    hive = HS.v2_hive(H)
    return H, hive, (HS.fill(H, hive, n, seed=seed, kinds=kinds) if n else [])


def one(H, hive, kind):
    """The hive's first device of a kind (one is added when the plan has none)."""
    devs = sorted(H.devices.devices_of(hive, kind), key=lambda d: d["id"])
    return devs[0] if devs else HS.device(H, hive, kind)


def rec_of(H, hive, dev):
    """The device as the Cantor's snapshot shows it to the allocator."""
    return next(d for d in C._devices_snap(H, hive) if d["id"] == dev["id"])


def cand(nid, seen=True, **kw):
    """A woman rested, fed and calm as the allocator reads her (alloc's snapshot contract) - seen: in the world (her
    body and feelings read), else out of it (nobody sees them: None)."""
    c = {"nid": nid, "sex": "f", "age": 30.0, "alive": True,
         "med": {"plasma": 0.02, "hb": 0.02, "plt": 0.02, "strain": 0.1, "hoarse": 0.05, "tone": 0.8, "bone": 1.0,
                 "hush": 0.1, "grade": {"build": 0.5, "stamina": 0.6, "voice": 0.6, "nerve": 0.7, "mind": 0.6},
                 "dose": {}, "mob": {}, "draw_t": None},
         "body": {k: v for k, v in K.BODY_DEFAULTS.items()} if seen else None, "mind": {"fear": 0.1} if seen else None,
         "ah": None, "ledger": {"t": NOW - GD, "hb": 0.02, "plt": 0.02, "plasma": 0.02, "titre": 0.4, "marrow": 0.0,
                                "g": {"build": 0.5, "stamina": 0.6, "voice": 0.6, "nerve": 0.7, "mind": 0.6, "c": 1.0}},
         "notes": {}, "skills": {"cooking": 0.5}, "town": "t1", "deck": 2, "hall": "sanguine", "world": seen,
         "call": False, "st": "hold", "kind": "shelfward", "dev": "shelf1", "moved_t": NOW - 10 * GH, "held_h": 100.0}
    for k, v in kw.items():
        c[k] = dict(c[k], **v) if isinstance(v, dict) and isinstance(c.get(k), dict) else v
    return c


def snap(cands=(), kinds=None, **kw):
    """A decision's snapshot over the 47-kind model: one device of every kind that holds anyone."""
    rows = kinds if kinds is not None else MODEL
    devs = [{"id": "shelf1" if k == "shelfward" else "d_" + k, "kind": k, "deck": (r.get("deck") or [1])[0],
             "hall": (r.get("hall") or ["hall"])[0], "slots": r["slots"], "free": r["slots"], "on": True}
            for k, r in rows.items() if r.get("slots")]
    s = {"now": NOW, "doctrine": "harvest", "size": "medium", "kinds": rows, "cands": list(cands), "devices": devs,
         "movers": {"world": 20, "calls": 6, "bg": 6}}
    s.update(kw)
    return s


# ====================================================================== a place at rest is a place
@guarded
def usable(seed=1):
    H, hive, _ = world()
    kinds = [k for k in K.live_kinds() if D.KINDS.get(k) is not None and D.KINDS[k].holds]
    devs = {k: one(H, hive, k) for k in kinds}
    bad = [k for k, d in devs.items() if not A._usable(rec_of(H, hive, d))]
    rests_off = [k for k in kinds if D.KINDS[k].st0(devs[k]).get("on") is False]
    check(not bad and len(rests_off) >= 3,
          "usable: an empty place at rest is a place the allocator may use, in every live kind - those that rest with "
          "st.on off too (%s) (not usable: %r)" % (", ".join(rests_off), bad))
    marks, back = {}, {}
    for k, d in devs.items():
        for eff in ("stop", "jam"):
            ECO.sabotage(H, hive, d, eff, "p", now=H.now())
            if A._usable(rec_of(H, hive, d)) or C._dev_usable(hive, d):
                marks.setdefault(eff, []).append(k)
            ECO.resume(d, hive=hive)
            D.KINDS[k].work(H, hive, d, 1.0, H.now())
            if not A._usable(rec_of(H, hive, d)):
                back.setdefault(eff, []).append(k)
        for flag, on, off in (("on", False, True), ("broken", True, False)):
            d[flag] = on
            if A._usable(rec_of(H, hive, d)):
                marks.setdefault(flag, []).append(k)
            d[flag] = off
    check(not marks, "usable: stopped, jammed, switched off or broken, no live kind's place is offered (offered all the "
                     "same: %r)" % marks)
    check(not back, "usable: a stop and a jam undone (economy.resume), each is a place again - the kind's own work() "
                    "run once (not: %r)" % back)
    # worked, then left: the loom is a place again for the next one
    lm = devs["loom"]
    w = HS.woman(H, "nA", seed=3)
    why = HS.hold_out(H, hive, lm, w)
    k = D.KINDS["loom"]
    k.work(H, hive, lm, 60.0, H.now())
    on1 = (lm["st"] or {}).get("on")
    H.devices.release_record("nA", "freed", by="p")
    k.work(H, hive, lm, 60.0, H.now())
    check(why is None and on1 is True and lm["st"].get("on") is False and A._usable(rec_of(H, hive, lm)),
          "usable: a loom worked (st.on %r) and left (st.on %r) is offered again" % (on1, lm["st"].get("on")))
    # the panel's lamp says the same: a loom at rest is idle, a stopped one halted, a worked one runs
    from sentient.hollow import panel as P

    def lamp():
        return P._v_state(P.Ctx(H, hive, lm, k, P.compiled("loom"), 0, H.devices), None)
    lamps = [lamp()]
    ECO.sabotage(H, hive, lm, "stop", "p", now=H.now())
    lamps.append(lamp())
    ECO.resume(lm, hive=hive)
    k.work(H, hive, lm, 1.0, H.now())
    lamps.append(lamp())
    w2 = HS.woman(H, "nB", seed=4)
    HS.hold_out(H, hive, lm, w2)
    k.work(H, hive, lm, 60.0, H.now())
    lamps.append(lamp())
    H.devices.release_record("nB", "freed", by="p")
    k.work(H, hive, lm, 60.0, H.now())
    check(lamps == ["idle", "halted", "idle", "run"], "usable: the panel's lamp - a loom at rest idle, stopped halted, "
                                                      "started again idle, worked run (%r)" % (lamps,))
    # the same reading wherever a woman is moved: off a broken loom, off a dark deck, and an effect's tag ends
    fresh = HS.device(H, hive, "loom", deck=2)
    from sentient.hollow import growth as G
    to, slot = G._dest(H, hive, ("loom",), lm, "nA")
    check(to is not None and to["kind"] == "loom", "usable: off a broken loom she is taken to another at rest (%r)"
          % ((to or {}).get("id"),))
    free = ECO._free_places(hive, [True, False, True], ("loom",))
    check([d["id"] for d, s in free.get("loom") or ()] == [fresh["id"]],
          "usable: off a dark deck a woman of the looms finds the loom at rest on the lit one (%r)"
          % ([d["id"] for d, s in free.get("loom") or ()],))
    ECO.sabotage(H, hive, fresh, "stop", "p", now=H.now())
    e = {"eff": "stop", "dev": fresh["id"]}
    st1 = ECO._stands(hive, "deck:2", e, [], hive["devices"])
    ECO.resume(fresh, hive=hive)
    k.work(H, hive, fresh, 1.0, H.now())
    st2 = ECO._stands(hive, "deck:2", e, [], hive["devices"])
    check(st1 and not st2, "usable: the tag of a stopped loom stands while it is stopped (%r) and ends when a Wright has "
                           "started it - a loom nobody works yet is not a stopped one (%r)" % (st1, st2))


@guarded
def jam_mask(seed=1):
    """A tile's st.jam: True is the whole machine jammed; a number is the kind's own mask or count of places."""
    H, hive, _ = world()
    HS.standin_kind("sx_tier", slots=10, holds=True, capacity=True, makes={"mainspring": 0.004}, st={"jam": 0, "w": 0.1})
    HS.standin_kind("sx_wheel", slots=2, holds=True, capacity=False, makes={"torque": 0.15}, st={"jam": 0})
    try:
        tier, wheel = HS.device(H, hive, "sx_tier"), HS.device(H, hive, "sx_wheel")
        got = {}
        for m in (0, 1, 5, 1023):
            tier["st"]["jam"] = m
            got[m] = (A._usable(rec_of(H, hive, tier)), ECO.running(tier))
        check(all(v == (True, True) for v in got.values()),
              "jam: a mask of jammed niches (1, 5, 1023) never stops the tier or closes its other places (%r)" % got)
        ECO.sabotage(H, hive, tier, "stop", "p", now=H.now())
        tier["st"]["jam"] = 5
        ECO.resume(tier, hive=hive)
        check(tier["st"].get("jam") == 5 and ECO.running(tier),
              "jam: a restart starts the tier and leaves its jammed niches as they are (jam %r)" % tier["st"].get("jam"))
        ECO.sabotage(H, hive, wheel, "jam", "p", now=H.now())
        j = (wheel["st"].get("jam"), wheel.get("jam"), ECO.running(wheel), A._usable(rec_of(H, hive, wheel)))
        wheel.pop("jam", None)
        wheel["st"]["on"] = True
        j2 = (ECO.running(wheel), A._usable(rec_of(H, hive, wheel)))
        ECO.resume(wheel, hive=hive)
        check(j == (True, True, False, False) and j2 == (False, False) and wheel["st"].get("jam") is False
              and ECO.running(wheel),
              "jam: the jam effect stops the whole wheel (%r), its own flag True alone does too (%r), an unjam frees it "
              "(%r)" % (j, j2, wheel["st"].get("jam")))
    finally:
        HS.forget_kind("sx_tier")
        HS.forget_kind("sx_wheel")


UNIT = (usable, jam_mask)


def main():
    args = sys.argv[1:]
    seed = 1
    if "--seed" in args:
        i = args.index("--seed")
        seed = int(args[i + 1])
        del args[i:i + 2]
    names = [a for a in args if not a.startswith("--")]
    todo = UNIT
    if names:
        todo = [f for f in UNIT if f.__name__ in names]
    t0 = time.time()
    for fn in todo:
        print("== %s" % fn.__name__)
        fn(seed)
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
