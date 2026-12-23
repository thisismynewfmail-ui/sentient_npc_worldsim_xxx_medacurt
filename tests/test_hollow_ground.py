"""The devices' shared ground, server side (package KITS): the rules every kind of the Hollow's factory stands on in the
shared server code (the Cantor, the allocator, the ledger, the panels, the minds) - each with the check that failed
before the rule held.  Found by the first readers of the thirty-three device packages; one section a rule:

  * usable     a place to work at rest is a place: the loom, the memory loom and the echo rest with their tile's `on`
               off (nobody works there yet) - only a stop, a jam of the whole machine, a break or the switch bars it;
               a number at st.jam is the kind's own mask or count of places, never "jammed as a whole";
  * unseen     the same rules watched or not: a kind's entry rule reads a woman out of the world - nobody sees her body
               or her feelings - as a body at rest (the DSL's documented defaults), a care-critical relaxation too;
               never an exit, never a stop; nobody is taken for foul or frantic whom nobody saw;
  * days       a small, a medium and an archive hive, nobody near, four game days: the wheel and the looms staffed, the
               power never failing (--days, or by name; several minutes on a busy machine).

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_ground.py [--unit | --days] [section ...] [--seed n]

--unit: everything but the days.  Without arguments: every section.  The last line is "N failure(s)".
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
        return P._v_state(P.Ctx(H, hive, lm, k, P.kind_of(lm, H, hive)[1], 0, H.devices), None)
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


# ====================================================================== the same rules watched or not
@guarded
def unseen(seed=1):
    plan = A.plan_of(MODEL)
    body = [k for k in plan.order if plan.kinds[k].world_paths]
    gates = {}
    for seen in (True, False):
        s = snap([])
        dec = A._Decision(s)
        c = cand("w", seen=seen, med={"tone": 0.5, "marrow": 0.0, "mob": {"n": 1, "t": NOW - 60 * GH, "last": NOW - 30 * GD}})
        N = A._Need(dec, [c])
        gates[seen] = {k: bool(N.gate_mask(plan.kinds[k])[0]) for k in plan.order if plan.kinds[k].wantable
                       or plan.kinds[k].shift}
    diff = sorted(k for k in gates[True] if gates[True][k] != gates[False][k])
    passed = sorted(k for k in body if gates[False].get(k))
    check(not diff and len(passed) >= 18,
          "unseen: a woman at rest out of the world passes the same gates as the same woman seen, in all 47 kinds "
          "(%d kinds whose rule reads her body let her in: %s; different: %r)" % (len(passed), ", ".join(passed), diff))
    # nobody is taken for foul or frantic whom nobody saw
    led = cand("w", seen=False)["ledger"]
    foul = A.fit(cand("w", body={"hygiene": 0.2}), "lavage", snap([])), A.fit(cand("w", seen=False), "lavage", snap([])), \
        A.fit(dict(cand("w", seen=False), ledger=None, st="new"), "lavage", snap([]))
    fran = A.fit(cand("w", mind={"fear": 0.8}), "consoler", snap([])), A.fit(cand("w", seen=False), "consoler", snap([]))
    check(led and foul[0] > 0 and foul[1] == 0 and foul[2] > 0 and fran[0] > 0 and fran[1] == 0,
          "unseen: a complaint is never made up - the Lavage's wash for the foul (seen %.2f, unseen %.2f; a newcomer "
          "%.2f), the Consoler for the frantic (seen %.2f, unseen %.2f)" % (foul + fran))
    # what the hive does know of her still counts: strain, the draw clock, her tone, a stop on her med
    tired = A.fit(cand("w", seen=False, med={"strain": 0.4}), "dynamo", snap([]))
    drawn = A.fit(cand("w", seen=False, med={"draw_t": NOW - 5 * GH}), "orrery", snap([]))
    walked = A.fit(cand("w", seen=False, med={"tone": 0.8}), "drover", snap([])), \
        A.fit(cand("w", seen=False, med={"tone": 0.3}), "drover", snap([]))
    seenlow = A.fit(cand("w", med={"tone": 0.3}, body={"energy": 0.2}), "drover", snap([]))
    check(tired == 0 and drawn == 0 and walked[0] == 0 and walked[1] > 0 and seenlow == 0,
          "unseen: her strain (0.4: %.2f at the wheel), her last draw (5 h ago: %.2f at the Orrery) and her tone (0.8: "
          "%.2f, 0.3: %.2f at the Drover's Ring) still decide; seen and spent she is refused (%.2f)"
          % (tired, drawn, walked[0], walked[1], seenlow))
    rows = {"sx_a": {"key": "sx_a", "slots": 1, "holds": True, "session": {"kind": "session"}, "deck": [1],
                     "entry": [["body.energy", ">", 0.7]], "stops": [[["med.strain", ">=", 0.5]], [["body.temp", ">=", 38]]],
                     "exit": [[[["body.energy", ">", 0.5]], ["sx_b"], "body"], [[["med.strain", ">=", 0.5]], ["sx_b"], "med"]]},
            "sx_b": {"key": "sx_b", "slots": 4, "holds": True, "capacity": True, "session": {"kind": "hold"}, "deck": [1]}}
    s = snap([], kinds=rows)
    stop = A.fit(cand("w", seen=False, med={"strain": 0.6}, kind="sx_b", dev="d_sx_b"), "sx_a", s), \
        A.fit(cand("w", seen=False, kind="sx_b", dev="d_sx_b"), "sx_a", s)
    out = {}
    for name, c in (("seen", cand("w", kind="sx_a", dev="d_sx_a", st="sess", since=NOW - GH)),
                    ("unseen", cand("w", seen=False, kind="sx_a", dev="d_sx_a", st="sess", since=NOW - GH)),
                    ("unseen, strained", cand("w", seen=False, kind="sx_a", dev="d_sx_a", st="sess", since=NOW - GH,
                                              med={"strain": 0.6}))):
        out[name] = [e[3] for e in A.exits(snap([c], kinds=rows), random.Random(1), NOW)]
    check(stop[0] == 0 and stop[1] > 0 and out == {"seen": ["body"], "unseen": [], "unseen, strained": ["med"]},
          "unseen: the entry rule only - a stop on her med refuses her (%.2f, else %.2f), an exit on her body never fires "
          "unseen, one on her med does (%r)" % (stop[0], stop[1], out))
    # a care-critical line's relaxation (rested-lite: energy, strain, no draw within a day) reads her the same way
    s = snap([], care_critical={"deck:3": True})
    lite = [A.fit(cand("w", seen=x, med={"strain": z}), "dynamo", s) > 0 for x in (True, False) for z in (0.35, 0.45)]
    dec = A._Decision(s)
    kd = plan.kinds["dynamo"]
    shift = [A._rested_for(dec, cand("w", seen=x, med={"strain": z}), kd) for x in (True, False) for z in (0.35, 0.45)]
    check(lite == [True, False, True, False] and shift == lite,
          "unseen: a care-critical line takes strain to 0.4 and no more, seen or not - the needs (%r), the shift's roster "
          "(%r)" % (lite, shift))
    dest = [A._work_ok(dec, plan.kinds["loom"], c, dec.ctx(c)) for c in (cand("w"), cand("w", seen=False),
                                                                         cand("w", body={"energy": 0.5}))]
    check(dest == [True, True, False], "unseen: a working destination of an exit, an appointment or the roster asks the "
                                       "same gate (seen, unseen, seen and tired: %r)" % (dest,))


# ====================================================================== four days alone
def occ_by_kind(hive):
    out = {}
    for d in hive["devices"].values():
        n = sum(1 for o in d.get("occ") or () if o)
        if n:
            out[d["kind"]] = out.get(d["kind"], 0) + n
    out["pens"] = sum(len(p.get("occ") or ()) for p in hive.get("pens") or ())
    return out


def alone(doctrine, size, seed=3, days=4.0, fill=0.45, dt=20.0):
    """A hive as hive_gen2 grows it, nobody near, for `days` game days: every two game hours who is where and the banks."""
    from sentient.hollow.hive_gen2 import build_hive2
    random.seed(seed)
    H = HS.stand_h()
    hive = HS.v2_hive(H, HS.trim_plan(build_hive2(seed, doctrine, size)))
    HS.fill(H, hive, max(8, int(H.capacity_of(hive) * fill)), seed=seed)
    rows = []
    for i in range(int(days * 12)):
        HS.run(H, hive, 2 * GH, dt=dt)
        rows.append(((i + 1) * 2, occ_by_kind(hive), [round(x, 3) for x in hive["eco"]["power"]["bank"]]))
    return H, hive, rows


@guarded
def days(seed=3):
    for doctrine, size in (("labor", "small"), ("harvest", "medium"), ("archive", "medium")):
        n0 = sum(errors.counts().values()) if isinstance(errors.counts(), dict) else 0
        t0 = time.time()
        H, hive, rows = alone(doctrine, size, seed=seed)
        late = [r for r in rows if r[0] >= 24]
        low = min(min(r[2]) for r in late)
        wheel = sum(1 for r in late if r[1].get("dynamo"))
        looms = sum(1 for r in late if r[1].get("loom"))
        for h, occ, bank in rows[5::6]:
            print("     %s %s h%-3d %s  banks %s" % (doctrine, size, h, bank and occ, bank))
        n1 = sum(errors.counts().values()) if isinstance(errors.counts(), dict) else 0
        name = "days: a %s %s hive (%d devices, %d women), nobody near, 4 game days" \
            % (size, doctrine, len(hive["devices"]), len(hive.get("captives") or ()))
        check(low >= 0.6, "%s: from the second day on no deck's bank ever falls under 0.6 (lowest %.2f)" % (name, low))
        check(wheel >= 0.5 * len(late), "%s: somebody at the wheel at %d of %d looks" % (name, wheel, len(late)))
        check(looms >= 0.4 * len(late) or not H.devices.devices_of(hive, "loom"),
              "%s: somebody at the looms at %d of %d looks" % (name, looms, len(late)))
        check(n1 == n0, "%s: no error reported (%d; %.0f s)" % (name, n1 - n0, time.time() - t0))


UNIT = (usable, jam_mask, unseen)
DAYS = (days,)


def main():
    args = sys.argv[1:]
    seed = 1
    if "--seed" in args:
        i = args.index("--seed")
        seed = int(args[i + 1])
        del args[i:i + 2]
    names = [a for a in args if not a.startswith("--")]
    todo = UNIT if "--unit" in args else DAYS if "--days" in args else UNIT + DAYS
    if names:
        todo = [f for f in UNIT + DAYS if f.__name__ in names]
    t0 = time.time()
    for fn in todo:
        print("== %s" % fn.__name__)
        fn(seed) if fn is not days else fn()
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
