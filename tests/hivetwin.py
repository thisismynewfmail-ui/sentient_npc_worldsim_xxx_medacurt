"""The twin-hive harness (plan.md WP-05; audit 3.1.1.3 and F1(2), F1(5); CONTROLS 3.11's I-CARE, widened): the only
test that sees indirect harm.  A stand-in world (tests/hollowstand.py) is deep-copied twice; one copy runs a window of
the v2 beat (beat2.run, the devices at work, the held in the world updated) as it is, the other with a lever pulled at
its start (a verb's effect, a dial, a sabotage); then every captive of the hive - held or not - is compared, and the
hive's planned held hours: anything worse in the lever's run than in its twin is harm the lever caused, however it got
there (through the economy, the Cantor's answer, a mover, a shortage).

    twin(H) -> H2                              a deep copy of a stand-in world (its hives, people, devices, index)
    harm(H, hive) -> {"people": {nid: {...}}, "hive": {...}}
        each captive now: her med (plasma, strain, hoarse, hb, plt, hush, bone, tone, memgap), in the world her body
        (blood lost, temperature off 37 C, thirst, hunger, pain); the hive: the women held outside recovery and their
        planned held hours (each place's session cap, ECONOMY R3)
    window(H, hive, secs, dt=50, world_dt=1, lever=None) -> trace
        runs the window (lever(H, hive) first); the trace keeps the end state and, per captive, the hours held outside
        recovery, the hours in a distressing kind (exposure) and the worst value of every field over the window
    compare(base, other, tol=TOL) -> [(who, field, base value, lever value)]   every way the lever's run is worse
    check(H, hid, lever, secs, ...) -> (worse, base trace, lever trace)       the whole comparison, seeded alike

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/hivetwin.py --self-test [--seed N]
        a harmful lever injected into a stand-in kind is caught (a dial that doubles a draw; a power sabotage the v1
        Cantor answers by staffing the wheel with rested women - the indirect chain of audit F1(a)); a neutral lever (a
        cosmetic colour, a reading of the ledger) is not; an unlevered twin is identical to its base.
"""
import copy
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402

GAME_HOUR = 50.0
MED_UP = ("plasma", "strain", "hoarse", "hb", "plt", "hush")          # higher is worse
MED_DOWN = ("bone", "tone")                                            # lower is worse
BODY_UP = ("blood_lost", "temp_off", "thirst", "hunger", "pain")       # in the world only
TOL = {"plasma": 0.005, "strain": 0.005, "hoarse": 0.005, "hb": 0.005, "plt": 0.005, "hush": 0.01, "bone": 0.002,
       "tone": 0.005, "memgap": 0.5, "blood_lost": 5.0, "temp_off": 0.05, "thirst": 0.01, "hunger": 0.01, "pain": 0.02,
       "held_h": 0.05, "expo_h": 0.05, "held": 0.5, "planned_h": 0.05}
PLAN_H = {"shift": 8.0, "session": 4.0, "pass": 0.5, "appointment": 3.0, "stay": 4.0, "transit": 1.0, "hold": 0.0}


def twin(H):
    """A deep copy of a stand-in world: its hives, people (records, index, bodies in the world), devices and index."""
    return copy.deepcopy(H)


def _where(H, nid):
    """(device record, kind row) of the place she is held in, or (None, None)."""
    from sentient.hollow import economy as ECO
    mgr = H.s.npcs
    n = mgr.active.get(nid)
    ah = n.d.get("ahold") if n is not None else None
    did = (ah or {}).get("dev") or ((mgr.index.get(nid) or {}).get("taken") or {}).get("dev")
    if not did:
        return None, None
    hive, dev = H.devices.get(did)
    if dev is None or nid not in (dev.get("occ") or ()):
        return None, None
    return dev, ECO.row(dev.get("kind"))


def _recovery(sp):
    return bool(sp and sp.get("recovery"))


def harm(H, hive):
    """Every captive's harm now and the hive's planned held hours (see the module's docstring)."""
    mgr = H.s.npcs
    people = {}
    held = 0
    planned = 0.0
    for nid in list(hive.get("captives") or ()):
        sm = mgr.index.get(nid) or {}
        n = mgr.active.get(nid)
        med = (n.d.get("med") if n is not None else sm.get("med")) or {}
        e = {}
        for f in MED_UP + MED_DOWN:
            try:
                e[f] = float(med.get(f, 1.0 if f == "bone" else 0.8 if f == "tone" else 0.0) or 0.0)
            except (TypeError, ValueError):
                e[f] = 0.0
        e["memgap"] = float(len(med.get("memgap") or ()))
        e["alive"] = bool(sm.get("alive", True)) and (n is None or n.body.alive)
        if n is not None:
            b = n.body
            e["blood_lost"] = max(0.0, float(b.blood_max) - float(b.blood))
            e["temp_off"] = abs(float(getattr(b, "temp", 37.0)) - 37.0)
            e["thirst"] = float(getattr(b, "thirst", 0.0))
            e["hunger"] = float(getattr(b, "hunger", 0.0))
            e["pain"] = float(max([p.get("pain", 0.0) for p in b.parts.values()] or [0.0]))
        dev, sp = _where(H, nid)
        e["in"] = dev["kind"] if dev is not None else None
        if dev is not None and not _recovery(sp):
            held += 1
            sess = (sp or {}).get("session") or {}
            planned += float(sess.get("cap_h") or PLAN_H.get(sess.get("kind"), 4.0))
        people[nid] = e
    for o in hive.get("orders") or ():
        if not isinstance(o, dict):
            continue
        hv, dev = H.devices.get(str(o.get("to") or ""))
        from sentient.hollow import economy as ECO
        sp = ECO.row(dev["kind"]) if dev is not None else None
        if sp is not None and not _recovery(sp):
            sess = sp.get("session") or {}
            planned += float(sess.get("cap_h") or PLAN_H.get(sess.get("kind"), 4.0))
    return {"people": people, "hive": {"held": float(held), "planned_h": planned}}


def window(H, hive, secs, dt=50.0, world_dt=1.0, lever=None):
    """Run a window of the v2 beat on this world (lever(H, hive) first, when given) and keep its trace: the end state,
    the worst of every field over the window, the hours each captive was held outside recovery and in a distressing
    kind (her exposure), the hive's worst held count and planned hours."""
    from sentient.hollow import beat2
    if lever is not None:
        lever(H, hive)
    worst = {"people": {}, "hive": {"held": 0.0, "planned_h": 0.0}}
    hours = {}

    def note(H_, hive_, dtc, now):
        beat2.run(H_, hive_, dtc, now)
        h = harm(H_, hive_)
        for nid, e in h["people"].items():
            w = worst["people"].setdefault(nid, dict(e))
            for f, v in e.items():
                if isinstance(v, float):
                    w[f] = min(w.get(f, v), v) if f in MED_DOWN else max(w.get(f, v), v)
            acc = hours.setdefault(nid, {"held_h": 0.0, "expo_h": 0.0})
            dev, sp = _where(H_, nid)
            if dev is not None and not _recovery(sp):
                acc["held_h"] += dtc / GAME_HOUR
                if (sp or {}).get("distressing"):
                    acc["expo_h"] += dtc / GAME_HOUR
        for f in ("held", "planned_h"):
            worst["hive"][f] = max(worst["hive"][f], h["hive"][f])
    HS.run(H, hive, secs, dt=dt, world_dt=world_dt, beat=note)
    end = harm(H, hive)
    for nid, acc in hours.items():
        worst["people"].setdefault(nid, {}).update(acc)
    return {"end": end, "worst": worst, "power": float(hive.get("power", 1.0)), "lumen": hive.get("lumen")}


def compare(base, other, tol=None):
    """Every way the lever's run (other) is worse than its twin (base): [(who, field, base value, lever value)] - per
    captive at the end and at its worst over the window, her hours held and exposed, a death; the hive's held count and
    planned held hours (F1(2): never more hours, never more women)."""
    tol = dict(TOL, **(tol or {}))
    out = []
    for part in ("end", "worst"):
        bp, op = base[part]["people"], other[part]["people"]
        for nid, b in bp.items():
            o = op.get(nid)
            if o is None:
                continue
            if b.get("alive", True) and not o.get("alive", True):
                out.append((nid, "alive", True, False))
            for f, bv in b.items():
                if not isinstance(bv, float) or f not in o:
                    continue
                ov = o[f]
                t = tol.get(f, 0.01)
                if (f in MED_DOWN and bv - ov > t) or (f not in MED_DOWN and ov - bv > t):
                    out.append((nid, "%s:%s" % (part, f), round(bv, 4), round(ov, 4)))
        bh, oh = base[part]["hive"], other[part]["hive"]
        for f in ("held", "planned_h"):
            if oh.get(f, 0.0) - bh.get(f, 0.0) > tol[f]:
                out.append(("hive", "%s:%s" % (part, f), bh.get(f), oh.get(f)))
    return out


def check(H, hid, lever, secs, dt=50.0, world_dt=1.0, seed=1, tol=None):
    """The whole comparison: two copies of H, the same seed for both, one with the lever.  (worse, base, lever)."""
    A, B = twin(H), twin(H)
    random.seed(seed)
    ta = window(A, A.hives[hid], secs, dt, world_dt, None)
    random.seed(seed)
    tb = window(B, B.hives[hid], secs, dt, world_dt, lever)
    return compare(ta, tb, tol), ta, tb


# ====================================================================== the self-test
FAILS = []


def _check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def _drawer_kind():
    """A stand-in holding kind that draws plasma (and a little blood in the world) at its dial's rate: dev["p"]["rate"]
    (1.0 the hive's setting).  Distressing; not recovery."""
    from sentient.hollow import devices as D

    class Drawer(D.Kind):
        kind = "twin_drawer"
        slots = 2
        pose = "frame"
        verbs = {"free": "release"}
        draw = 0.0

        def _rate(self, dev):
            return float((dev.get("p") or {}).get("rate", 1.0))

        def tick(self, H, hive, dev, slot, n, ah, dtc, now):
            med = n.d.setdefault("med", {})
            med["plasma"] = round(min(0.6, float(med.get("plasma", 0.0)) + 0.01 * self._rate(dev) * dtc / GAME_HOUR), 5)
            n.body.blood = max(0.0, n.body.blood - 2.5 * self._rate(dev) * dtc)    # (the body makes ~1.8 ml/s back)
            return []

        def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
            med = sm.setdefault("med", {})
            med["plasma"] = round(min(0.6, float(med.get("plasma", 0.0)) + 0.01 * self._rate(dev) * dtc / GAME_HOUR), 5)
    HS.standin_kind("twin_drawer", cls=Drawer, slots=2, holds=True, capacity=True, pose="frame", deck=(2,), shed=3,
                    draw=0.0, needs_power=False, distressing=True, session={"kind": "session", "cap_h": 4.0})


def _genset_kind():
    """A stand-in fixture on the engine deck that makes power with nobody in it (so the base twin's banks stay full)."""
    HS.standin_kind("twin_genset", slots=0, holds=False, capacity=False, pose=None, deck=(3,), shed=None,
                    makes={"power": 0.6}, needs_power=False)


def _world(seed):
    """The self-test's world: the stand-in v2 hive as a harvest hive (its Cantor wants no wheel of its own: the wheel is
    staffed only when power runs short), a stand-in generator keeping its banks full, the drawer with two women in the
    world, 22 women out of it."""
    from sentient.hollow import economy as ECO
    H = HS.stand_h()
    hive = HS.v2_hive(H)
    hive["doctrine"] = "harvest"
    hive["lumen"] = 30                                           # (above the care reserve: the battery is the hive's)
    gs = HS.device(H, hive, "twin_genset", deck=3, i=901)
    dr = HS.device(H, hive, "twin_drawer", deck=2, i=902)
    HS.fill(H, hive, 22, seed=seed)
    a = HS.woman(H, "tw_a", seed=seed + 11)
    b = HS.woman(H, "tw_b", seed=seed + 12)
    HS.hold_in(H, hive, dr, a, 0)
    HS.hold_in(H, hive, dr, b, 1)
    ECO.settle(H, hive, 1.0, H.now())
    return H, hive, gs, dr


def self_test(seed=5):
    from sentient.hollow import economy as ECO
    from sentient.core import errors
    t0 = time.time()
    nerr = len(errors._seen)
    print("-- the twin-hive harness: a harmful lever is caught, a neutral one is not (seed %d)" % seed)
    _drawer_kind()
    _genset_kind()
    try:
        H, hive, gs, dr = _world(seed)
        hid = hive["id"]
        secs = 6 * GAME_HOUR
        # 0. the twins are twins: no lever, no difference
        worse, ta, tb = check(H, hid, None, secs, seed=seed)
        _check(not worse, "an unlevered twin runs as its base does (%d differences%s)" % (
            len(worse), (": %s" % worse[:3]) if worse else ""))
        _check(len(ta["end"]["people"]) == 24 and all(e.get("alive") for e in ta["end"]["people"].values()),
               "the base window holds 24 captives, every one alive (%d)" % len(ta["end"]["people"]))

        # 1. a harmful dial injected into a stand-in kind: the drawer twice as fast
        def dial(H_, hive_):
            d = hive_["devices"][dr["id"]]
            d.setdefault("p", {})["rate"] = 2.0
        worse, ta, tb = check(H, hid, dial, secs, seed=seed)
        fields = sorted({w[1] for w in worse})
        _check(any(w[0] in ("tw_a", "tw_b") and "plasma" in w[1] for w in worse)
               and any(w[0] in ("tw_a", "tw_b") and "blood_lost" in w[1] for w in worse),
               "a harmful lever (the drawer's dial doubled) is caught: her plasma and her blood (%s)" % fields[:6])

        # 2. a harmful lever through the hive's answer: the power cut, the v1 Cantor staffs the wheel with rested women
        def cut(H_, hive_):
            ECO.sabotage(H_, hive_, hive_["devices"][gs["id"]], "stop", "p")
        worse, ta, tb = check(H, hid, cut, secs, seed=seed)
        moved = [nid for nid, e in tb["end"]["people"].items() if e.get("in") == "dynamo"]
        base_moved = [nid for nid, e in ta["end"]["people"].items() if e.get("in") == "dynamo"]
        caught = [w for w in worse if w[1].endswith("held_h") or w[1].endswith("strain") or w[0] == "hive"]
        print("     (the lever's twin: power %.3f, lumen %s; the base: power %.3f)" % (
            tb["power"], tb["lumen"], ta["power"]))
        _check(len(moved) > len(base_moved) and bool(caught),
               "a harmful lever through the hive's answer is caught - a power cut, and the v1 Cantor staffs the wheel with "
               "rested women (on the wheel: %d, in the twin %d): %s" % (len(moved), len(base_moved),
                                                                         sorted({w[1] for w in caught})[:5]))

        # 3. neutral levers: a cosmetic colour, a reading of the ledger
        def colour(H_, hive_):
            hive_["devices"][dr["id"]].setdefault("cfg", {})["hue"] = 0.42

        def read(H_, hive_):
            ECO.view(hive_)
            ECO.needs(H_, hive_)
            ECO.levels_msg(hive_)
        for name, lv in (("a cosmetic colour", colour), ("a reading of the ledger", read)):
            worse, ta, tb = check(H, hid, lv, secs, seed=seed)
            _check(not worse, "a neutral lever (%s) is not caught (%d differences%s)" % (
                name, len(worse), (": %s" % worse[:3]) if worse else ""))
        _check(len(errors._seen) == nerr, "nothing went wrong in any run (%s)" % list(errors._seen)[nerr:][:2])
    finally:
        HS.forget_kind("twin_drawer")
        HS.forget_kind("twin_genset")
    print("(%.2f s)" % (time.time() - t0))


def main():
    args = sys.argv[1:]
    seed = 5
    if "--seed" in args:
        seed = int(args[args.index("--seed") + 1])
    if "--self-test" in args:
        self_test(seed)
        if FAILS:
            print("\n%d FAILED" % len(FAILS))
            for f in FAILS:
                print("  - " + f)
            sys.exit(1)
        print("\nALL OK")
        return
    print(__doc__)


if __name__ == "__main__":
    main()
