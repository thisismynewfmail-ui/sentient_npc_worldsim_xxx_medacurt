"""The devices' shared ground, server side (package KITS): the rules every kind of the Hollow's factory stands on in the
shared server code (the Cantor, the allocator, the ledger, the panels, the minds) - each with the check that failed
before the rule held.  Found by the first readers of the thirty-three device packages; one section a rule:

  * usable     a place to work at rest is a place: the loom, the memory loom and the echo rest with their tile's `on`
               off (nobody works there yet) - only a stop, a jam of the whole machine, a break or the switch bars it;
               a number at st.jam is the kind's own mask or count of places, never "jammed as a whole";
  * unseen     the same rules watched or not: a kind's entry rule reads a woman out of the world - nobody sees her body
               or her feelings - as a body at rest (the DSL's documented defaults), a care-critical relaxation too;
               never an exit, never a stop; nobody is taken for foul or frantic whom nobody saw;
  * locks      a lock per place is one lock a place: its own pattern, clue, tries, lock-out, open state and re-key (an
               old save's count stands); where nobody can work it - nobody held there, its verb's own `when` - it says
               `none` and is not offered; the hive's re-key from a kind's own work();
  * chosen     what the player picked reaches the verb's lasting effect: the deck whose vein he cut, not the machine's;
  * standing   a move under way: not turned round to rest by the next decision; a new session's clock from her arrival;
  * hooks      a kind's own answers to the ledger (eco_units, eco_power, eco_reach): asked of a machine that runs, and
               a hook that breaks is said and counted, the row's rule standing in - never swallowed;
  * spent      a woman past one of her machine's own stops, or past her session's end, makes nothing more: one reading
               (economy.at_stop) for every kind, the same at every cadence;
  * undone     a stop or a jam undone leaves the machine's tile as it was: no key its kind does not keep;
  * stray      what no bank keeps - a line of the moment, a knowledge kept by town or skill, a name that is no resource -
               is refused and said, once a kind, never dropped in silence and never banked under a stray key;
  * trays      a tray no hand can empty is no chore: the validator refuses a `collect` on a fluid (they go by vein) without
               the kind's own, and every live kind's collect finds something to carry;
  * hoard      the hoard's unsorted things: counted by the ledger and the rules, fetched (never the Masks' bait first),
               taken in hand by identity and put where the router would;
  * called     the Cantor counts on the Carillon only for a woman who knows a pattern well enough to answer it;
  * arc        the spire is asked before its pile is spent on a bolt (a launch, a black start), the asking bounded; and
               whoever fills the pile is not shed with a launch planned;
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
import types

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
from sentient.hollow.manager import HollowManager  # noqa: E402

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


# ====================================================================== the panels' ground (stand-in kinds)
def panel_rig(controls, slots=3, women=(0,), name="tk_ground", pack=(), **attrs):
    """One device of a throwaway kind with a panel v2 table on the panel suite's stand-in session, the player beside it:
    (H, hive, dev, conn, TP).  women: the places filled, in the world."""
    import test_hollow_panel as TP
    from sentient.hollow import panel as P
    cls = type("Ground", (D.Kind,), dict({"kind": name, "label": "Ground", "describe": "A test kind.", "slots": slots,
                                          "holds": slots > 0, "capacity": slots > 0, "controls": controls,
                                          "st0": lambda self, dev: {"on": True}}, **attrs))
    P.compile_controls(cls, write_spec=False)
    D.KINDS[name] = cls()
    H = TP.fake_h()
    hive = TP.a_hive(H)
    dev = TP.a_device(H, hive, name, slots=slots)
    for i in women:
        TP.put_in(H, hive, dev, TP.a_woman(H, "w%d" % i), i)
    H.s.player.pos = [dev["a"][0] + 0.5, dev["a"][1] + 1.0, dev["a"][2] + 1.5]
    from sentient.items import items as I
    for k in pack:
        H.s.player.inv.add(I.make(k, 1))
    return H, hive, dev, TP.Conn(name), TP


@guarded
def locks(seed=1):
    from sentient.hollow import alarm as AL
    from sentient.hollow import panel as P
    from sentient.hollow import panel_math as PM
    V, L = P.Verb, P.Lock
    done, st = [], {"halt": False}

    def turn(self, H, hive, dev, slot, arg, by, conn):
        done.append((slot, arg))

    def vals(self, H, hive, dev, slot, n, sm):
        return {"halt": st["halt"]}
    table = P.Controls(
        verbs=[V("turn", "release", on="slot", label="Turn the tumblers"),
               V("sig", "release", on="slot", label="Show it a sigil", needs="sigil", hold=1.0, opens="grille", do="do_turn"),
               V("pad", "care", on="slot", label="Set the pad", do="do_turn"),
               V("pin", "sabotage", on="slot", label="Set the pins", do="do_turn"),
               V("bolt", "sabotage", label="Draw the bolt", do="do_turn",
                 when=lambda c: "Not while it runs." if c.v["halt"] else None)],
        locks=[L("grille", "match", on="slot", verb="turn", sigil="sig"), L("cuff", "align", on="slot", verb="pad"),
               L("cam", "pins", on="slot", verb="pin", rows=1, cols=4, pins=lambda c: [[c.slot == 0, True, False, True]]),
               L("bolt", "order", verb="bolt")])
    rig = dict(do_turn=turn, vals=vals, name="tk_locks", pack=("hive_sigil",))
    try:
        H, hive, dev, conn, TP = panel_rig(table, women=(0, 1), **rig)
        C_ = P.compiled("tk_locks")
        g = C_.locks["grille"]
        pos = list(dev["a"])

        def at(i, tab="tamper"):
            return TP.open_panel(H, conn, dev, focus=i, tab=tab)["vals"]

        def turn_at(i, arg, a="turn", rid=1):
            return TP.go(H, conn, t="hdev_act", pos=pos, a=a, slot=i, arg=arg, rid=rid)["code"]
        # one pattern a place, the panel's clue and the device's own the same
        pats = [P.lock_answer(hive, dev, g, place=i) for i in range(3)]
        shown = [at(i)["lk.grille"] for i in range(3)]
        clue = dev["st"]["clue"]
        check(len({tuple(p) for p in pats}) == 3 and pats[1] == PM.lock_pattern(7741, dev["id"], "grille:1", 0, "match")
              and [v["clue"] for v in shown] == [pats[0], pats[1], None] and clue["grille"] == pats
              and clue["cam"] == [[[True, True, False, True]], [[False, True, False, True]], [[False, True, False, True]]],
              "locks: a lock per place has its own pattern; its panel's clue and the one cut into the device (st.clue, one "
              "a place) agree (%r, %r)" % (clue["grille"], [v["clue"] for v in shown]))
        check(clue["bolt"] == PM.lock_pattern(7741, dev["id"], "bolt", 0, "order", 3)
              and P.lock_answer(hive, dev, g) == pats[0], "locks: a device's own lock keeps its pattern (%r); a place's "
              "asked without a place is the first's" % (clue["bolt"],))
        # nobody there: none, not offered - and everywhere exactly the shut locks' inputs are offered
        bad = []
        for halt in (False, True):
            st["halt"] = halt
            for i in range(3):
                vals_ = at(i)
                got = {k for k in TP.offers(H, conn).entries if k[0] in ("turn", "pad", "pin", "bolt")}
                want = {(C_.locks[w[3:]].verb, i if C_.locks[w[3:]].on == "slot" else None)
                        for w, v in vals_.items() if w.startswith("lk.") and v["st"] == "shut"}
                if got != want or (i == 2 and any(vals_["lk." + l]["st"] != "none" for l in ("grille", "cuff", "cam"))) \
                        or (vals_["lk.bolt"]["st"] == "none") != halt:
                    bad.append((halt, i, sorted(got, key=str), {w: v["st"] for w, v in vals_.items() if w[:3] == "lk."}))
        empty, halted = at(2)["lk.grille"], at(0)["lk.bolt"]
        st["halt"] = False
        check(not bad and empty == {"st": "none", "tries": 0, "until": 0.0, "clue": None, "t0": None,
                                    "why": "Nobody is held there."}
              and halted["why"] == "Not while it runs." and halted["clue"] == clue["bolt"],
              "locks: a lock is shut exactly where its input is offered - at an empty place, or while its verb is refused, "
              "it says none and why (%r)" % (bad,))
        # opened at one place, locked out at another: the third untouched
        at(0)
        codes = [turn_at(0, [(x + 1) % 6 for x in pats[0]], rid=i) for i in range(3)]
        at(1)
        ok1 = turn_at(1, pats[1])
        states = [at(i)["lk.grille"]["st"] for i in range(2)]
        rec = (dev.get("sab") or {}).get("turn") or {}
        check(codes == ["wrong", "wrong", "locked_out"] and ok1 == "ok" and done == [(1, pats[1])]
              and states == ["out", "open"], "locks: three wrong shut one place's lock, the right answer opens another's "
              "(%r, then %s: %r)" % (codes, ok1, states))
        check(rec.get("lk") == ["grille:1"], "locks: the record names the place's lock that was forced (%r)" % (rec,))
        opens = [P.lock_is_open(H, dev, "grille", i) for i in range(3)] + [P.lock_is_open(H, dev, "grille:1"),
                                                                         P.lock_is_open(H, dev, "grille"),
                                                                         P.lock_is_open(H, dev, "bolt")]
        check(opens == [False, True, False, True, True, False],
              "locks: a kind may ask whether a place's lock stands open (%r)" % (opens,))
        # a sigil past a lock that will not turn: open at once, no lock-out left
        at(0)
        TP.go(H, conn, t="hdev_act", pos=pos, a="sig", slot=0, ph="down", rid=5)
        TP.real_advance(H, 1.0)
        r = TP.go(H, conn, t="hdev_act", pos=pos, a="sig", slot=0, ph="up", rid=5)
        v0 = at(0)["lk.grille"]
        check(r["code"] == "ok" and v0["st"] == "open" and v0["until"] == 0.0,
              "locks: a sigil opens the lock of its own place, locked out or not (%s, %r)" % (r["code"], v0))
        # found: that place's lock re-keyed and shut, the other's as it was
        AL.found(H, hive, dev, "turn", "u1")
        v1, v0 = at(1)["lk.grille"], at(0)["lk.grille"]
        new1 = PM.lock_pattern(7741, dev["id"], "grille:1", 1, "match")
        check(dev["locks"] == {"grille:1": 1} and v1["st"] == "shut" and v1["clue"] == new1 == dev["st"]["clue"]["grille"][1]
              and not P.lock_is_open(H, dev, "grille", 1) and P.lock_is_open(H, dev, "grille", 0)
              and v0["st"] == "open" and v0["clue"] == pats[0],
              "locks: the hive finds it: that lock re-keyed (epoch %r), its new clue on the panel and the device, the other "
              "place's untouched (%s)" % (dev["locks"], v0["st"]))
        # a hive saved when the places shared one lock: its count holds for every place
        H2, hive2, dev2, conn2, _ = panel_rig(table, women=(0, 1), **rig)
        dev2["locks"] = {"grille": 2, "bolt": 1}
        ok = [P.lock_answer(hive2, dev2, g, place=i) == PM.lock_pattern(7741, dev2["id"], "grille:%d" % i, 2, "match")
              for i in range(3)]
        P.rekey(H2, hive2, dev2, "grille:1")
        eps = [P.lock_epoch(dev2, "grille:%d" % i) for i in range(3)]
        P.rekey(H2, hive2, dev2, "grille")
        eps2 = [P.lock_epoch(dev2, "grille:%d" % i) for i in range(3)]
        check(all(ok) and eps == [2, 3, 2] and eps2 == [3, 4, 3] and P.lock_epoch(dev2, "bolt") == 1,
              "locks: an old save's one count holds for every place (%r); one place re-keyed (%r), then all (%r)"
              % (ok, eps, eps2))
        # the hive's own hand: a kind re-keys in its work() as a new round begins, the panel open
        TP.open_panel(H2, conn2, dev2, focus=0, tab="tamper")
        before = TP.offers(H2, conn2)
        n0 = len(TP.msgs(H2, conn2))
        clue2 = clue1 = dev2["st"]["clue"]["bolt"]
        want = 1
        while clue2 == clue1:                       # (three pieces have six orders: the next may be the same again)
            got, want = P.rekey(H2, hive2, dev2, "bolt"), want + 1
            clue2 = dev2["st"]["clue"]["bolt"]
        P.tick_live(H2.devices, force=True)
        live = {}
        for m in TP.msgs(H2, conn2)[n0:]:
            live.update(m.get("vals") or {})
        TP.go(H2, conn2, t="hdev_act", pos=list(dev2["a"]), a="bolt", slot=None, arg=clue2, rid=9)
        check(got == want and before is not None and (live.get("lk.bolt") or {}).get("clue") == clue2 and done[-1] == (None, clue2)
              and P.rekey(H2, hive2, dev2, "nosuch") is None and "nosuch" not in dev2["locks"],
              "locks: re-keyed from the kind's own work() with its panel open - the browser hears the new clue (%r) and its "
              "answer is right; a lock the kind has not is refused, not made up" % (live.get("lk.bolt"),))
        check(not errors.note(("panel-rekey", "tk_locks", "nosuch"), "?"), "locks: ... and said once")
        # in the far hive nobody has opened a panel in: the device shows its clue all the same
        H3, hive3, dev3, _, _ = panel_rig(table, women=(), **rig)
        tile = H3.devices.tile(hive3, dev3)
        check((tile["st"].get("clue") or {}).get("bolt") == PM.lock_pattern(7741, dev3["id"], "bolt", 0, "order", 3),
              "locks: a device's clue is cut into it whether or not its panel was ever opened (%r)" % (tile["st"],))
        try:
            P.compile_controls(type("BadSigil", (D.Kind,), {"kind": "tk_bad", "slots": 2, "do_turn": turn, "controls": P.Controls(
                verbs=[V("turn", "release", on="slot", label="Turn"), V("sig", "release", label="Sigil", needs="sigil", hold=1.0,
                                                                        do="do_turn")],
                locks=[L("grille", "match", on="slot", verb="turn", sigil="sig")])}), write_spec=False)
            why = None
        except ValueError as e:
            why = str(e)
        check(why is not None and "sigil" in why, "locks: a sigil's verb for a lock per place acts on her place (%r)" % why)
    finally:
        D.KINDS.pop("tk_locks", None)


@guarded
def chosen(seed=1):
    """The player's pick on its way to the verb's lasting effect: the vein he cut is the one that is cut (d5-murmur)."""
    from sentient.hollow import panel as P
    V, key = P.Verb, "line_zero:calm@deck:0"
    table = P.Controls(verbs=[
        V("cut", "sabotage", label="Cut a vein", arg=P.ArgSpec.pick(lambda c: [1, 2, 3]), effect=key),
        V("snip", "sabotage", label="Cut the vein here", effect=key),
        V("tune", "sabotage", label="Turn the pitch down", arg=P.ArgSpec.num(0, 3, 1), effect=key)])
    try:
        H, hive, dev, conn, TP = panel_rig(table, women=(), name="tk_veins")
        ECO.init_eco(hive, now=H.now())
        dev["deck"] = 2
        got = []
        for i, (a, arg) in enumerate((("cut", 3), ("cut", 1), ("snip", None), ("tune", 3), ("cut", 4))):
            n = len(hive["eco"]["hold"])
            TP.open_panel(H, conn, dev, tab="tamper")
            r = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a=a, slot=None, arg=arg, rid=20 + i)
            got.append((a, arg, r["code"], [h.get("deck") for h in hive["eco"]["hold"][n:]]))
            TP.real_advance(H, 1.0)
        check([g[2:] for g in got[:4]] == [("ok", [2]), ("ok", [0]), ("ok", [1]), ("ok", [1])] and got[4][3] == [],
              "chosen: a verb's pick is the deck its effect falls on; with none, or a number that names no deck, the "
              "machine's own (%r)" % (got,))
    finally:
        D.KINDS.pop("tk_veins", None)


# ====================================================================== on her way
def keeper(H, hive, uid="k0", at=None):
    """A living Keeper of the hive, out of the world where his record left him (the hive's centre, or `at`); the hive's
    Cantor with him (without one the eldest Keeper takes up the chord)."""
    pos = list(at) if at is not None else [hive["x"] + 0.5, hive["y"] + 1.0, hive["z"] + 0.5]
    for u, caste in (("c0", "cantor"), (uid, "keeper")):
        if u not in hive["units"]:
            H.s.npcs.index[u] = {"id": u, "name": u, "first": u, "sex": "m", "age": 900.0, "alive": True, "ax": "hollow",
                                 "species": "hollow", "hcaste": caste, "pos": list(pos)}
            hive["units"].append(u)
    hive["cantor"] = "c0"
    if not hive.get("bounds"):                                  # (its walls, as the manager keeps them: the plan's extent)
        at_ = [d["a"] for d in hive["devices"].values()] + [c for p in hive.get("pens") or () for c in p.get("cells") or ()]
        hive["bounds"] = [min(a[0] for a in at_) - 6, min(a[2] for a in at_) - 6,
                          max(a[0] for a in at_) + 6, max(a[2] for a in at_) + 6]
    if not hasattr(H, "inside"):                                # (the manager's own, for the castes' background)
        H.inside = types.MethodType(HollowManager.inside, H)
    return uid


def standing(seed=1):
    """A move under way: no later decision turns her round to rest because her session is over, and her new session's
    clock starts when she arrives, whatever the beat that lands her."""
    from sentient.hollow import background as BG

    # the plan: a woman whose session is over and whom a need took; an exit rule of her place goes before it
    over = cand("a", seen=False, st="done", kind="organ", dev="d_organ", appt=True, appt_p=1.0, appt_to="d_loom")
    worn = cand("b", seen=False, st="done", kind="organ", dev="d_organ", appt=True, appt_p=1.0, appt_to="d_loom",
                med={"hoarse": 0.95})
    free = cand("c", seen=False, st="done", kind="organ", dev="d_organ")
    ex = {x[1]: (x[0], x[3]) for x in A.exits(snap([over, worn, free]), random.Random(1))}
    check("a" not in ex and ex.get("c") == (2, "done") and ex.get("b", (0, ""))[0] == 2,
          "standing: a finished woman already on her way to work is not turned round to rest by the next decision; one with "
          "no move goes to rest, and an exit rule of her place still goes before a move (%s)" % (ex,))

    # a hive: she is in a bed, a move to another machine lands in a long beat
    H, hive, _ = world(0)
    keeper(H, hive)
    n = HS.woman(H, "w0", seed=3)
    HS.hold_out(H, hive, one(H, hive, "berth"), n)
    t0 = H.now()
    kept = {}
    for name, kind, end in (("kept", "loom", t0 + 330.0), ("none", "dynamo", None)):
        dev = one(H, hive, kind)
        m = BG.move(H, hive, "w0", dev["id"], why="reassign:loom", now=H.now(), end_t=end)
        eta = m["eta"]
        hive["eco"]["cantor_t"] = t0 + 1e6                      # (no decision within the look)
        HS.run(H, hive, 120.0 * (1 + int((eta - H.now()) // 120.0)), dt=120.0)
        tk = H.s.npcs.index["w0"].get("taken") or {}
        kept[name] = (tk.get("end_t"), eta, D.session_s(H, hive, dev, 0, H.s.npcs.index["w0"].get("med")), tk.get("dev") == dev["id"])
    e, eta, cap, there = kept["kept"]
    check(there and e == round(t0 + 330.0, 1), "standing: moved to go on with a session another place cut short, she keeps its end "
          "(%s, not %s)" % (e, round(eta + (cap or 0), 1)))
    e, eta, cap, there = kept["none"]
    check(there and cap and abs(e - (eta + cap)) < 0.2, "standing: a new session's clock starts as she arrives (%s), not at the beat "
          "that lands her: its end %s, %s s on" % (eta, e, cap))


def _d(t, t0):
    return (t - t0) if isinstance(t, (int, float)) else float("nan")


# ====================================================================== what the ledger counts as work
def bench(key, women=1, hooks=None, deck=3, secs=None, near=False, **row):
    """A hive with nothing but a power plant and one device of a throwaway kind holding `women` (out of the world, or in
    it): (H, hive, dev).  hooks: {name: fn or value} on its Kind; secs: the clock seconds left of every session."""
    f = dict(slots=max(1, women), deck=(deck,), shed=None, needs_power=False)
    f.update(row)
    HS.standin_kind("tk_plant", slots=0, holds=False, deck=(3,), shed=None, makes={"power": 2.0}, needs_power=False)
    HS.standin_kind(key, **f)
    ECO.forget()
    for name, v in (hooks or {}).items():
        setattr(type(D.KINDS[key]), name, v)
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=[])
    hive["size"], hive["doctrine"], hive["lumen"] = "small", "labor", 40
    HS.device(H, hive, "tk_plant", deck=3, i=90)
    dev = HS.device(H, hive, key, deck=deck, i=91, slots=f["slots"])
    for i in range(women):
        w = HS.woman(H, "b%d" % i, seed=70 + i)
        if near:
            HS.hold_in(H, hive, dev, w, i)
        else:
            assert HS.hold_out(H, hive, dev, w, i) is None
        if secs is not None:
            end = round(H.now() + secs, 1)
            H.s.npcs.index[w.id]["taken"]["end_t"] = end
            if near:
                w.d["ahold"]["end_t"] = end
    return H, hive, dev


def unbench(*keys):
    for k in keys + ("tk_plant",):
        HS.forget_kind(k)
    ECO.forget()


def said():
    c = errors.counts()
    return sum(c.values()) if isinstance(c, dict) else 0


def quiet(fn):
    """fn() with stderr kept: (what it returned, what it said)."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stderr(buf), contextlib.redirect_stdout(buf):
        got = fn()
    return got, buf.getvalue()


@guarded
def hooks(seed=1):
    """A kind's own answers to the ledger: only of a machine that runs, and a broken one is heard."""
    held = lambda self, hive, dev, res, occ: float(len(occ))                                    # noqa: E731
    try:
        # goods: a kind that counts its women itself makes nothing while it is stopped, jammed or broken
        H, hive, dev = bench("tk_salter", 2, hooks={"eco_units": held}, makes={"salt": 1.0}, st={"on": 0})
        runs = ECO.made(H, hive, dev, "salt", 1.0)
        dev["st"]["on"] = False
        off = ECO.made(H, hive, dev, "salt", 1.0)
        dev["st"].update(on=True, jam=True)
        jam = ECO.made(H, hive, dev, "salt", 1.0)
        dev["st"]["jam"] = False
        type(D.KINDS["tk_salter"]).eco_idle = True
        dev["st"]["on"] = False
        own = ECO.made(H, hive, dev, "salt", 1.0)
        check(runs > 0 and off == 0.0 and jam == 0.0 and own == runs,
              "hooks: a kind that answers eco_units with its women: %.2f of salt an hour running, %.2f stopped, %.2f jammed; "
              "a kind that says it answers for the machine at rest too (eco_idle) is asked: %.2f" % (runs, off, jam, own))
        type(D.KINDS["tk_salter"]).eco_idle = False
        dev["st"]["on"] = True

        # ... and what breaks inside it is said and counted, the row's rule standing in
        def broken(self, *a):
            raise ValueError("a kind's own arithmetic")

        def broken_power(self, *a):                             # (an error is told once for the line that raised it)
            raise ValueError("a kind's own power")

        def broken_reach(self, *a):
            raise ValueError("a kind's own reach")
        type(D.KINDS["tk_salter"]).eco_units = broken
        n0 = said()
        v, text = quiet(lambda: [ECO.made(H, hive, dev, "salt", 1.0) for _ in range(5)])
        n1 = said()
        del type(D.KINDS["tk_salter"]).eco_units
        row_ = ECO.made(H, hive, dev, "salt", 1.0)
        check(n1 - n0 == 5 and len(set(v)) == 1 and v[0] == row_ > 0 and text.count("tk_salter.eco_units") == 1,
              "hooks: an eco_units that raises: the row's rule stands in (%.2f an hour, the row's own %.2f), the fault named "
              "once and counted every time (%d of 5; %r)" % (v[0], row_, n1 - n0, text.strip().splitlines()[:1]))
        unbench("tk_salter")

        # power: the same two rules for a maker of power
        watts = lambda self, hive, dev, occ: 0.4 * len(occ)                                      # noqa: E731
        H, hive, dev = bench("tk_strides", 2, hooks={"eco_power": watts}, makes={"power": 0.3}, st={"on": 0})
        g = ECO.power_of(H, hive, dev)
        dev["st"]["on"] = False
        g_off = ECO.power_of(H, hive, dev)
        dev["st"]["on"] = True
        type(D.KINDS["tk_strides"]).eco_power = broken_power
        n0 = said()
        g_br, text = quiet(lambda: ECO.power_of(H, hive, dev))
        n1 = said()
        del type(D.KINDS["tk_strides"]).eco_power
        g_row = ECO.power_of(H, hive, dev)
        check(abs(g - 0.8) < 1e-9 and g_off == 0.0 and n1 - n0 == 1 and g_br == g_row > 0 and "tk_strides.eco_power" in text,
              "hooks: eco_power: %.2f pu running, %.2f stopped; raising, the row's %.2f stands in (%.2f) and the fault is "
              "said and counted (%d)" % (g, g_off, g_row, g_br, n1 - n0))
        unbench("tk_strides")

        # calm: the decks a kind reaches - junk and exceptions alike
        H, hive, dev = bench("tk_hum", 1, hooks={"eco_reach": lambda self, hive, dev: [1, 2]}, deck=2,
                             makes={"calm": 0.5}, st={"on": 0})

        def calm():
            hive["eco"]["line"]["calm"] = [0.0, 0.0, 0.0]
            H.s.clock.t += 20.0
            ECO.settle(H, hive, 20.0, H.now())
            return [round(x, 4) for x in hive["eco"]["line"]["calm"]]
        a = calm()
        type(D.KINDS["tk_hum"]).eco_reach = broken_reach
        n0 = said()
        b, text = quiet(calm)
        n1 = said()
        del type(D.KINDS["tk_hum"]).eco_reach
        c = calm()
        check(a[0] > 0 and a[1] > 0 and a[2] == 0.0 and b[0] == b[2] == 0.0 and b[1] == c[1] > 0 and n1 > n0
              and "tk_hum.eco_reach" in text,
              "hooks: eco_reach: calm on the decks it names %s; raising, on its own deck alone %s (as a kind without it: %s), "
              "said and counted (%d)" % (a, b, c, n1 - n0))
        unbench("tk_hum")

        # who sits where: a kind that weighs its seats is told the seat of a woman who has left within the beat, too
        from sentient.hollow import background as BG
        heard = []

        def seats(self, hive, dev, res, occ):
            heard.extend(o for o in occ)
            return float(sum(3.0 if o["slot"] == 1 else 1.0 for o in occ))
        for how in ("fetched", "set down"):
            out = {}
            for dt in (1.0, 20.0, 120.0):
                H, hive, dev = bench("tk_seats", 1, hooks={"eco_units": seats}, slots=2, makes={"charge": 0.2}, st={"on": 0})
                HS.standin_kind("tk_seat", slots=1, deck=(1,), shed=None, needs_power=False)
                seat = HS.device(H, hive, "tk_seat", deck=1, i=95, slots=1)
                dev["occ"] = [None, "b0"]                       # (the seat that counts three times)
                tk = H.s.npcs.index["b0"]["taken"]
                tk["slot"] = 1
                t0 = H.now()
                hive["eco"]["line"]["charge"] = 0.0
                hive["eco"]["cantor_t"] = t0 + 1e6
                if how == "fetched":
                    m = BG.move(H, hive, "b0", seat["id"], why="needed", now=t0)
                    m["eta"] = round(t0 + 200.0, 1)
                else:
                    tk["end_t"] = round(t0 + 200.0 - D.HELD_BOUND, 1)
                m0 = hive["eco"]["stats"]["made"].get("charge", 0.0)
                HS.run(H, hive, 240.0, dt=dt)
                out[dt] = round(hive["eco"]["stats"]["made"].get("charge", 0.0) - m0, 4)
                if any(dev["occ"]) or (how == "fetched" and seat["occ"][0] != "b0"):
                    out[dt] = "she never left"
                unbench("tk_seats", "tk_seat")
            ok = all(isinstance(v, float) for v in out.values()) and max(out.values()) - min(out.values()) <= 2e-3 * max(out.values())
            per = 3.0 * 0.2 * (200.0 if how == "fetched" else 200.0 - D.HELD_BOUND) / GH
            check(ok and abs(out[1.0] / per - 1.0) <= 0.02, "hooks: a woman in the seat that counts three times, %s after 200 s of "
                  "240%s: %s at beats of 1, 20 and 120 s (%.3f)" % (how, "" if how == "fetched" else ", her session over %d s before"
                                                                    % D.HELD_BOUND, out, per))
        odd = [o for o in heard if o["slot"] != 1 or not {"slot", "nid", "med", "ah", "world", "failing", "stop", "w"} <= set(o)]
        check(heard and not odd, "hooks: every occupant a kind's eco_units is given has her seat and the other keys (%d looks, %s)"
              % (len(heard), odd[:1] or "all whole"))

        # a kind that knows neither of its row's stops nor of a session's end is asked with the women who work alone
        count = lambda self, hive, dev, *a: 0.5 * len(a[-1])                                      # noqa: E731
        for what, mk, read in (("eco_units", {"salt": 1.0}, lambda: ECO.made(H, hive, dev, "salt", 1.0)),
                               ("eco_power", {"power": 0.3}, lambda: ECO.power_of(H, hive, dev))):
            H, hive, dev = bench("tk_seats", 3, hooks={what: count}, makes=mk, st={"on": 0}, stops=((("med.strain", ">=", 0.8),),))
            idx = H.s.npcs.index
            a = read()
            idx["b0"]["med"] = dict(idx["b0"].get("med") or {}, strain=0.9)
            b = read()
            idx["b1"]["taken"]["end_t"] = round(H.now() - 60.0, 1)     # (before the hour asked for began)
            dev["wt"] = round(H.now(), 3)
            c = read()
            check(a > 0 and abs(b / a - 2.0 / 3.0) < 1e-9 and abs(c / a - 1.0 / 3.0) < 1e-9,
                  "hooks: %s of a kind that counts everyone it is given: %.3f with three women, %.3f with one past the row's stop, "
                  "%.3f with another's session over" % (what, a, b, c))
            unbench("tk_seats")
    finally:
        unbench("tk_salter", "tk_strides", "tk_hum", "tk_seats", "tk_seat")


@guarded
def spent(seed=1):
    """A woman past her machine's own stop, or past her session's end, is no worker any more."""
    from sentient.hollow import background as BG
    stops = ((("med.strain", ">=", 0.8),), (("body.energy", "<", 0.3),))
    try:
        # out of the world: her strain is known there, her tiredness is not (nobody sees it)
        H, hive, dev = bench("tk_loomy", 3, makes={"salt": 1.0, "calm": 0.2}, stops=stops, st={"on": 0})
        idx = H.s.npcs.index
        full = ECO.made(H, hive, dev, "salt", 1.0)
        idx["b1"]["med"] = dict(idx["b1"].get("med") or {}, strain=0.9)
        two = ECO.made(H, hive, dev, "salt", 1.0)
        got = [ECO.at_stop(H, hive, dev, w) for w in ("b0", "b1", idx["b1"], "b2", None, "nobody")]
        check(full > 0 and abs(two - full * 2.0 / 3.0) < 1e-9 and got == [False, True, True, False, False, False],
              "spent: three women, one past the row's own stop (strain): %.3f of salt an hour, then %.3f; at_stop says so of "
              "her alone, by her id or her index entry (%s)" % (full, two, got))
        for w in ("b0", "b2"):
            idx[w]["med"] = dict(idx[w].get("med") or {}, strain=0.9)
        none = ECO.made(H, hive, dev, "salt", 1.0)
        check(none == 0.0, "spent: all three past it: %.3f (the machine waits for its next women)" % none)
        unbench("tk_loomy")

        # in the world: what her body shows counts too
        H, hive, dev = bench("tk_loomy", 2, near=True, makes={"salt": 1.0}, stops=stops, st={"on": 0})
        n = H.s.npcs.active["b0"]
        full = ECO.made(H, hive, dev, "salt", 1.0)
        n.body.energy = 0.2
        half = ECO.made(H, hive, dev, "salt", 1.0)
        check(full > 0 and abs(half - full / 2.0) < 1e-9 and ECO.at_stop(H, hive, dev, n) and ECO.at_stop(H, hive, dev, "b0")
              and not ECO.at_stop(H, hive, dev, "b1"),
              "spent: in the world a woman worn out past the row's stop (her energy) makes nothing: %.3f, then %.3f; at_stop "
              "takes her NPC as well" % (full, half))
        unbench("tk_loomy")

        # a maker of power
        H, hive, dev = bench("tk_strides", 2, makes={"power": 0.3}, stops=stops, st={"on": 0})
        g = ECO.power_of(H, hive, dev)
        H.s.npcs.index["b0"]["med"] = dict(H.s.npcs.index["b0"].get("med") or {}, strain=0.85)
        g1 = ECO.power_of(H, hive, dev)
        check(g > 0 and abs(g1 - g / 2.0) < 1e-9, "spent: two at a maker of power, one past its stop: %.3f pu, then %.3f" % (g, g1))
        unbench("tk_strides")

        # her session over: nothing more is done to her and nothing more is made of her
        H, hive, dev = bench("tk_loomy", 1, secs=30.0, makes={"salt": 1.0}, st={"on": 0})
        rate_ = ECO.made(H, hive, dev, "salt", 1.0)
        t0 = H.now()
        H.s.clock.t = t0 + 40.0
        dev["wt"] = round(H.now(), 3)
        last = ECO.made(H, hive, dev, "salt", 40.0 / GH)
        H.s.clock.t = t0 + 60.0
        dev["wt"] = round(H.now(), 3)
        after = ECO.made(H, hive, dev, "salt", 20.0 / GH)
        check(rate_ > 0 and abs(last - rate_ * 30.0 / GH) < 1e-6 and after == 0.0,
              "spent: her session ends 30 s into a turn of 40 s: %.4f (30 s of it: %.4f), and %.4f in the next turn while she "
              "waits for her Keeper" % (last, rate_ * 30.0 / GH, after))
        unbench("tk_loomy")

        # the same at every cadence: a line's make and a stock's, her session over 70 s in; her Keeper there 200 s in or never
        for res in ("charge", "sap", "salt"):
            for fetched in (False, True):
                out = {}
                for dt in (1.0, 20.0, 120.0):
                    H, hive, dev = bench("tk_loomy", 2, makes={res: 0.5}, st={"on": 0},
                                         hooks={"work": _bank(res)} if res == "salt" else None)
                    HS.standin_kind("tk_seat", slots=1, deck=(1,), shed=None, needs_power=False)
                    seat = HS.device(H, hive, "tk_seat", deck=1, i=95, slots=1)
                    t0 = H.now()
                    H.s.npcs.index["b0"]["taken"]["end_t"] = round(t0 + 70.0, 1)
                    for k_ in ("charge",):
                        hive["eco"]["line"][k_] = 0.0
                    hive["eco"]["cantor_t"] = t0 + 1e6
                    if fetched:
                        m = BG.move(H, hive, "b0", seat["id"], why="done", now=t0)
                        m["eta"] = round(t0 + 200.0, 1)
                    m0 = hive["eco"]["stats"]["made"].get(res, 0.0)
                    HS.run(H, hive, 240.0, dt=dt)
                    BG.work_one(H, hive, dev, H.now())          # (near, the cursor's last turn at it is a second or two back)
                    out[dt] = round(hive["eco"]["stats"]["made"].get(res, 0.0) - m0, 4)
                    if fetched and (dev["occ"][0] is not None or seat["occ"][0] != "b0"):
                        out[dt] = "she never came to the seat"
                    unbench("tk_loomy", "tk_seat")
                per = 0.5 * (240.0 + 70.0) / GH
                ok = all(isinstance(v, float) for v in out.values()) and max(out.values()) - min(out.values()) <= 2e-3
                check(ok and abs(out[1.0] / per - 1.0) <= 0.05,
                      "spent: two women at a maker of %s over 240 s, one session over after 70 s%s: %s at beats of 1, 20 and "
                      "120 s (310 s of work: %.3f)" % (res, ", her Keeper there after 200 s" if fetched else "", out, per))
    finally:
        unbench("tk_loomy", "tk_strides", "tk_seat")

    # no slower: the ledger's reading of forty women, with stops and without
    try:
        H, hive, dev = bench("tk_loomy", 40, makes={"salt": 1.0}, stops=stops, st={"on": 0}, slots=40)
        row_ = ECO.row("tk_loomy")
        fn, t = row_["stop"], {}
        for name, f in (("with", fn), ("without", None), ("with ", fn), ("without ", None)):
            row_["stop"] = f
            best = 1e9
            for _ in range(60):
                a = time.perf_counter()
                ECO.occupancy(H, hive)
                best = min(best, time.perf_counter() - a)
            t[name.strip()] = min(best, t.get(name.strip(), 1e9))
        row_["stop"] = fn
        check(t["with"] - t["without"] < 0.4e-3, "spent: forty women read by the ledger in %.3f ms with the row's stops, "
              "%.3f ms without" % (t["with"] * 1e3, t["without"] * 1e3))
    finally:
        unbench("tk_loomy")


def _bank(res):
    """A Kind.work that banks what made() says for the step - as the stock-making kinds do."""
    def work(self, H, hive, dev, dtc, now):
        q = ECO.made(H, hive, dev, res, dtc / GH)
        if q > 0:
            ECO.put(hive, res, q, dev=dev)
        return False
    return work


# ====================================================================== what an effect leaves, what a bank keeps
@guarded
def undone(seed=1):
    """Every row's kind stopped, jammed and set going again: its tile's keys as they were, and it runs."""
    H, hive, _ = world(0)
    some = one(H, hive, "berth")
    bad, dead, still, shown = [], [], [], []
    for kind, r in sorted(K.SPECS.items()):
        for eff in ("stop", "jam"):
            st0 = {k: (True if k == "on" else 0) for k in (r.get("st") or {})}
            dev = dict(some, id="u_%s" % kind, kind=kind, st=dict(st0), proc={}, occ=[None] * max(1, len(some["occ"])))
            dev.pop("jam", None)
            hive["devices"][dev["id"]] = dev
            told = D.published(dev)
            ECO.sabotage(H, hive, dev, eff, "someone", now=H.now())
            if ECO.usable(dev) or ECO.running(dev):
                still.append((kind, eff))
            ECO.resume(dev, "a Wright", hive=hive)
            if set(dev["st"]) != set(st0):
                bad.append((kind, eff, sorted(set(dev["st"]) ^ set(st0))))
            if not ECO.running(dev) or not ECO.usable(dev):
                dead.append((kind, eff))
            if set(D.published(dev)) != set(told):
                shown.append((kind, eff))
            del hive["devices"][dev["id"]]
    ECO.invalidate(hive)
    check(not still, "undone: a stopped or jammed machine is off for all %d kinds %s" % (len(K.SPECS), still[:4]))
    check(not bad, "undone: set going again, no kind's tile has a key more or less than before (%d of %d have: %s)"
          % (len(bad), 2 * len(K.SPECS), bad[:3]))
    check(not dead, "undone: ... and it runs %s" % dead[:4])
    check(not shown, "undone: ... and the browser is shown the same keys %s" % shown[:4])


@guarded
def stray(seed=1):
    """What a kind's work() puts by that nothing keeps: refused, said, counted - and what is kept goes in as before."""
    H, hive, _ = world(0)
    dev = one(H, hive, "organ")
    eco = hive["eco"]
    n = dict(eco["stock"])
    lines = [x for x in K.LINES if x not in ECO.EVENT_LINES and x != "water"]
    kept = [x for x in lines if quiet(lambda: ECO.put(hive, x, 0.5, dev))[0]]
    check(not kept and set(eco["stock"]) == set(n), "stray: a line of the moment (%s) is not banked, and no stock of its name "
          "comes to be (%s, %s)" % (", ".join(lines), kept, sorted(set(eco["stock"]) - set(n))))
    ways = [("torque", None), ("hands", None), ("lexicon", None), ("home", None), ("census", None), ("ledger", None),
            ("no_such_thing", None)]
    mute, twice = [], []
    for res, _ in ways:
        kind = dict(dev, kind="tk_%s" % res)                    # (a kind of its own each: said once a kind)
        c0 = said()
        got, out = quiet(lambda: ECO.put(hive, res, 0.5, kind))
        if got or said() != c0 + 1 or ("tk_%s" % res) not in out or repr(res) not in out:
            mute.append((res, got, said() - c0, out[:80]))
        got, out = quiet(lambda: ECO.put(hive, res, 0.5, kind))
        if out or said() != c0 + 2:
            twice.append((res, said() - c0, out[:80]))
    check(not mute, "stray: a kind that puts by what nothing keeps is named, with the thing, and it counts as an error %s" % mute[:3])
    check(not twice, "stray: ... once in the log, and counted from then on %s" % twice[:3])
    c0 = said()
    got = quiet(lambda: (ECO.learn(hive, "hands", 0.2), ECO.learn(hive, "nosuch", 0.2)))[0]
    check(got == (0.0, 0.0) and said() == c0 + 2, "stray: learn() without the town or the skill, or of a study the hive has "
          "not, is said too (%s, %d errors)" % (got, said() - c0))
    c0 = said()
    was = {r: ECO.stock_of(hive, r) for r in ("medicine", "salt", "faces")}
    eco["water_u"], eco["line"]["sap"], eco["line"]["charge"] = 1.0, 0.2, 0.2
    got = {r: ECO.put(hive, r, 1.0 if r in ("medicine", "salt", "faces", "water") else 0.1, dev)
           for r in ("medicine", "salt", "faces", "water", "sap", "charge", "mimic", "gel_q")}
    skill = ECO.learn(hive, "hands", 0.2, sub="crafting")
    check(all(v > 0 for v in got.values()) and skill == 0.2 and said() == c0
          and all(ECO.stock_of(hive, r) > was[r] for r in ("medicine", "salt", "faces")),
          "stray: stocks, the stored lines, the water, the hive's own counters and the studies go in as they did (%s)" % (got,))


@guarded
def trays(seed=1):
    """What a `collect` chore may ask for: goods a hand carries, or the kind's own collect."""
    from sentient.hollow import logistics as LG
    from sentient.hollow.kspec import organ
    chore = {"job": "collect", "caste": ("drone",), "w": 0.9, "fn": "collect", "unseen_h": 2.0}
    base = dict(organ.ROW, key="tk_bowl")                       # (a live row: checked strictly)

    def refused(when, **kw):
        try:
            K._K(**dict(base, chores=[dict(chore, when=when)], **kw))
        except ValueError as e:
            return str(e)
        return None
    for name, when in (("one clause", [["dev.tray.haem", ">=", 3]]),
                       ("either of two", {"any": [[["dev.tray.salt", ">=", 3]], [["hive.line.torque", "<", 0.3], ["dev.tray.ichor", ">=", 1]]]}),
                       ("gel", [["dev.tray.gel", ">=", 1]]),
                       ("a choice among other clauses", [["dev.broken", "is", False],
                                                         {"any": [[["dev.tray.haem", ">=", 1]], [["dev.jam", "is", True]]]}])):
        why = refused(when)
        check(why is not None and "by vein" in why and "hooks" in why, "trays: a collect on a fluid (%s) without the kind's "
              "own is refused, and says what to write (%s)" % (name, (why or "accepted")[:90]))
        check(refused(when, hooks=("collect",)) is None, "trays: ... with its own collect it stands (%s)" % (refused(when, hooks=("collect",)),))
    for when in ([["dev.tray.salt", ">=", 3]], [["dev.broken", "is", False], {"any": [[["dev.tray.salt", ">=", 1]], [["dev.jam", "is", True]]]}]):
        check(refused(when) is None, "trays: ... a collect of goods a hand carries needs none (%s)" % (refused(when),))
    # every live kind as it stands: its collect chore finds something to carry
    H, hive, _ = world(0)
    idle = []
    for kind in K.live_kinds():
        for gen in (1, 2):
            for c in K.field(kind, "chores", gen) or ():
                if c["fn"] != "collect":
                    continue
                k = D.KINDS.get(kind)
                own = callable(getattr(k, "collect", None)) or callable(getattr(sys.modules.get(type(k).__module__), "collect", None))
                goods = {r: 2.0 for r in K.field(kind, "tray", gen) or {}}
                dev = {"id": "u_%s" % kind, "kind": kind, "tray": dict(goods)}
                if not own and not (goods and LG.collect(hive, dev) and not any(v >= 1 for v in dev["tray"].values())):
                    idle.append((kind, gen, dev["tray"]))
    check(not idle, "trays: every live kind's collect empties its tray %s" % idle[:4])


@guarded
def hoard(seed=1):
    """The things taken from people, by identity: what a chore may ask for, take and put away."""
    from sentient.hollow import logistics as LG
    from sentient.items import items as I

    def fresh():
        H, hive, _ = world(0)
        hive["vault_q"] = []
        LG.hoard_add(hive, [I.make("ring_gold", 1)], "strip", owner="w1", frm="strip")
        LG.hoard_route(hive, 9)                                  # (her ring: kept, the Masks' bait)
        LG.hoard_add(hive, [I.make("bread", 2)], "raid", owner="t2", frm="raid")
        LG.hoard_add(hive, [I.make("wood_pickaxe", 1)], "raid", owner="t3", frm="raid")
        LG.hoard_add(hive, [I.make("gem_ruby", 1)], "raid", owner="t4", frm="raid")
        return H, hive

    def keys(hive):
        return [(s["k"], int(s.get("n", 1)), s.get("owner")) for s in hive["vault_q"]]

    def reads(hive, res, n):
        return K.compile_rule([["hive.stock.%s" % res, ">=", n]])({"hive": hive})
    H, hive = fresh()
    left = ECO.stock_of(hive, "hoard")
    check(left == 4 and LG._free(hive, "hoard") == 4 and reads(hive, "hoard", 4) and not reads(hive, "hoard", 5),
          "hoard: a chore's need of it can be met: the ledger and the rules count its unsorted things (%s of %d)"
          % (left, LG.stock_items(hive, "hoard")))
    odd = []
    hive.update(faces=2, money=7.0, reach=0.6)
    for res in K.STOCKS:
        v = ECO.stock_of(hive, res)
        if v > 0 and res != "lumen" and not (reads(hive, res, v) and not reads(hive, res, v + 0.01)):
            odd.append((res, v))
    check(not odd, "hoard: a rule reads every stock as the ledger does, the hive's own counters too (faces, money, reach) %s" % odd)
    out = []
    got = LG.take(hive, "hoard", 2, "use", out)
    check(got == 2 and [(s["k"], s["n"], s["owner"]) for s in out] == [("bread", 2, "t2")] and LG.stock_items(hive, "bait") == 1,
          "hoard: a load fetched is the oldest unsorted things, by identity (%s); the bait stays" % ([s["k"] for s in out],))
    got = LG.take(hive, "hoard", 9, "use", out)
    check(got == 3 and out[-1]["k"] == "ring_gold" and not hive["vault_q"] and LG._st(hive)["sorted"] == 0,
          "hoard: ... the bait goes last (%s)" % ([s["k"] for s in out],))
    n0 = dict(hive["eco"]["stock"])
    check(ECO.draw(hive, "hoard", 3.0) == 0.0 and hive["eco"]["stock"] == n0, "hoard: no number of nobody's things is drawn from it")

    # taken in hand, and put away
    H, hive = fresh()
    look = LG.unsorted(hive, 2)
    check([(i, s["k"]) for i, s in look] == [(1, "bread"), (2, "wood_pickaxe")] and look[0][1] is hive["vault_q"][1],
          "hoard: a look at its oldest unsorted things takes nothing")
    hand = []
    n = LG.lift(hive, 1, hand) + LG.lift(hive, 1, hand, only=lambda s: s["k"] == "gem_ruby") + LG.lift(hive, 1, hand,
                                                                                                      only=lambda s: s["k"] == "ring_gold")
    check(n == 2 and [(s["k"], s["n"], s["owner"], s["from"]) for s in hand] == [("bread", 1, "t2", "raid"), ("gem_ruby", 1, "t4", "raid")]
          and keys(hive) == [("ring_gold", 1, "w1"), ("bread", 1, "t2"), ("wood_pickaxe", 1, "t3")],
          "hoard: lifted by identity, a chosen one too, never one of the sorted (%s)" % (keys(hive),))
    food = ECO.stock_of(hive, "food")
    recs = LG.route_items(hive, hand, by="lexicon")
    check([(r["k"], r["to"], r["owner"], r["by"]) for r in recs] == [("bread", "food", "t2", "lexicon")]
          and ECO.stock_of(hive, "food") == food + 1 and hive["eco"]["stats"]["routed"][-1] == recs[-1]
          and keys(hive)[:2] == [("ring_gold", 1, "w1"), ("gem_ruby", 1, "t4")] and LG._st(hive)["sorted"] == 2
          and LG.stock_items(hive, "bait") == 2,
          "hoard: put away where the router would put them: the bread to the food, remembered as t2's; the ruby, a person's, "
          "kept sorted as bait (%s)" % (keys(hive),))
    check(LG.keep(hive, 1) == 1 and LG._st(hive)["sorted"] == 3 and [s["k"] for _, s in LG.unsorted(hive)] == ["wood_pickaxe"]
          and LG.keep(hive, 5) == 1 and LG.keep(hive, 1) == 0 and ECO.stock_of(hive, "hoard") == 0,
          "hoard: a thing kept as it is counts as sorted, and the next is the oldest then")


@guarded
def called(seed=1):
    """Whom a round of the bells can move: hushed, and a pattern known to 0.3."""
    H, hive, _ = world(0)
    dev = one(H, hive, "berth")
    n = HS.woman(H, "w0", seed=3)
    HS.hold_in(H, hive, dev, n)

    def seen(hush, calls):
        n.d.setdefault("med", {}).update(hush=hush, calls=calls)
        return next(c for c in C._snapshot(H, hive, H.now())["cands"] if c["nid"] == "w0")["call"]
    got = {k: seen(*v) for k, v in {
        "none": (0.6, {}), "barely": (0.6, {"work": 0.04, "sleep": 0.29}), "one": (0.6, {"work": 0.04, "sleep": 0.3}),
        "awake": (0.2, {"work": 0.9}), "junk": (0.6, {"work": None}), "list": (0.6, ["work"])}.items()}
    check(got == {"none": False, "barely": False, "one": True, "awake": False, "junk": False, "list": False},
          "called: a woman is the Carillon's to call when she is hushed and knows one pattern to %.1f, never for having heard "
          "them once (%s)" % (C.CALL_MIN, got))


@guarded
def arc(seed=1):
    """A kind that keeps the spire's bolt answers may_arc(H, hive, dev, now): asked by the launch and the black start."""
    say, asked = {"arc": True}, []

    def may(self, H, hive, dev, now):
        asked.append(dev["id"])
        if say["arc"] == "boom":
            raise RuntimeError("a pile that breaks")
        return say["arc"]

    class Ships:
        def __init__(self):
            self.gone = []

        def launch(self, hive, plan):
            self.gone.append(plan)
            return {"id": "ship%d" % len(self.gone)}

    def ready():
        H, hive, dev = bench("tk_pile", 1, hooks={"may_arc": may}, makes={"charge": 0.125}, st={"on": 0}, shed=2)
        del asked[:]
        H.ships = Ships()
        H.s.npcs.index["p0"] = {"id": "p0", "alive": True, "hcaste": "pilot", "pos": [0.5, 60.0, 0.5], "first": "p0"}
        hive["units"].append("p0")
        hive["known"] = {"t1": {"x": 300, "z": 0}}
        hive["reach"], hive["eco"]["line"]["charge"] = 0.6, 1.0
        hive["eco"]["missions_v2"] = {"serum_need": 0.0, "launch_plan": {"t": H.now() - 1.0, "town": "t1"}}
        C._cs(hive)["plan_day"] = int((H.now() / GH + A.DAY0_H) // 24.0)       # (planned at noon: one plan a day)
        return H, hive, dev

    def dusk(H, hive, n):
        """n decisions from dusk on: which of them launched."""
        cs = C._cs(hive)
        return [C._launch_plan(H, hive, cs, H.now() + 30.0 * i) is not None for i in range(n)]
    try:
        H, hive, dev = ready()
        got = dusk(H, hive, 2)
        check(got == [True, False] and asked == [dev["id"]] and len(H.ships.gone) == 1
              and abs(ECO.level(hive, "charge") - 0.4) < 1e-6, "arc: the gallery says yes: the ship goes at once (%s)" % got)
        H, hive, dev = ready()
        say["arc"] = False
        first = dusk(H, hive, 1)
        held = dict(hive["eco"]["missions_v2"]["launch_plan"] or {})
        say["arc"] = True
        got = first + dusk(H, hive, 1)
        check(got == [False, True] and held.get("town") == "t1" and len(H.ships.gone) == 1,
              "arc: not now - nothing spent, nobody gone, and the next decision asks again and launches (%s)" % got)
        H, hive, dev = ready()
        say["arc"] = False
        got = dusk(H, hive, 6)
        check(not any(got) and len(asked) == ECO.ARC_TRIES and hive["eco"]["missions_v2"]["launch_plan"] is None
              and ECO.level(hive, "charge") == 1.0, "arc: told no %d times, tonight goes without a launch, the charge kept (asked %d "
              "times)" % (ECO.ARC_TRIES, len(asked)))
        H, hive, dev = ready()
        dev["st"]["on"] = False
        check(dusk(H, hive, 1) == [True] and not asked, "arc: a gallery that stands still is not asked")
        H, hive, dev = ready()
        say["arc"] = "boom"
        c0 = said()
        got, out = quiet(lambda: dusk(H, hive, 6))
        check(not any(got) and said() - c0 == ECO.ARC_TRIES and "tk_pile.may_arc" in out,
              "arc: a hook that breaks is a no, said and counted (%d)" % (said() - c0))

        # the black start: bounded too, but a dark deck is lit in the end
        def dark(H, hive):
            pw = hive["eco"]["power"]
            pw["failed"][1], pw["bank"][1], pw["fail_t"][1] = True, 0.0, H.now()
            return pw
        H, hive, dev = ready()
        say["arc"] = False
        pw = dark(H, hive)
        hive["eco"]["line"]["charge"] = 1.0
        got = [ECO.black_start(hive, 2, H.now() + 8.0 * i, by="w", H=H) for i in range(3)]
        check(got == [False, False, True] and not pw["failed"][1] and "arc_no" not in pw,
              "arc: a black start waits for the spire twice, and the third time lights the deck all the same (%s)" % got)
        H, hive, dev = ready()
        say["arc"] = True
        dark(H, hive)
        hive["eco"]["line"]["charge"] = 1.0
        check(ECO.black_start(hive, 2, H.now(), by="w", H=H) and asked == [dev["id"]], "arc: told yes, he strikes it at once")

        # not shed before a planned launch
        H, hive, dev = ready()
        sp = ECO.row("tk_pile")
        eco = hive["eco"]
        eco["t"] = H.now()
        bands = {}
        for name, plan in (("none", None), ("tomorrow", {"t": H.now() + 20 * GH}), ("tonight", {"t": H.now() + 5 * GH})):
            eco["missions_v2"]["launch_plan"] = plan
            bands[name] = ECO.eff_shed(hive, sp)
        check(bands == {"none": 2, "tomorrow": 2, "tonight": 3}, "arc: whoever fills the pile is shed with the herd's keepers, but "
              "not within %g game hours of a planned launch (%s)" % (ECO.LAUNCH_NEAR_H, bands))
        eco["missions_v2"]["launch_plan"] = {"t": "soon"}
        check(ECO.eff_shed(hive, sp) == 2, "arc: a plan that is no plan changes nothing")
    finally:
        unbench("tk_pile")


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
    for i in range({"small": 2, "medium": 3}.get(size, 4)):
        keeper(H, hive, "k%d" % i)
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


UNIT = (usable, jam_mask, unseen, locks, chosen, standing, hooks, spent, undone, stray, trays, hoard, called, arc)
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
