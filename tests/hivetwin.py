"""The twin-hive harness (plan.md WP-05; audit 3.1.1.3 and F1(2), F1(5); CONTROLS 3.11's I-CARE, widened): the only
test that sees indirect harm.  A stand-in world (tests/hollowstand.py) is deep-copied twice; one copy runs a window of
the v2 beat (beat2.run, the devices at work, the held in the world updated) as it is, the other with a lever pulled at
its start (a verb's effect, a dial, a sabotage); then every captive of the hive - held or not - is compared, and the
hive's planned held hours: anything worse in the lever's run than in its twin is harm the lever caused, however it got
there (through the economy, the Cantor's answer, a mover, a shortage).

    twin(H) -> H2                              a deep copy of a stand-in world (its hives, people, devices, index)
    harm(H, hive, ids=()) -> {"people": {nid: {...}}, "hive": {...}}
        each captive now - and each of `ids` (the window's roster) whether the hive still has her or not: alive (her
        index, and in the world her body), out (None while she is the hive's captive; how she left its hands - her
        record's was_taken.why: escaped, freed ... - or "gone" with no way out recorded), her med (plasma, strain,
        hoarse, hb, plt, hush, bone, tone, memgap), in the world her body (blood lost, temperature off 37 C, thirst,
        hunger, pain); the hive: the women held outside recovery and their planned held hours (ECONOMY R3's caps)
    window(H, hive, secs, dt=50, world_dt=1, lever=None) -> trace
        runs the window (lever(H, hive) first); the trace keeps the end state and, per captive of the roster (every
        woman the hive held at the window's start or at any beat of it), the hours held outside recovery, the hours in
        a distressing kind (exposure) and the worst value of every field over the window (alive: once dead, dead)
    compare(base, other, tol=TOL) -> [(who, field, base value, lever value)]   every way the lever's run is worse: a
        woman alive in her twin who is dead in the lever's run - or gone from the hive with no way out recorded - is
        (nid, "alive", True, False), whatever removed her from the hive's roster
    check(H, hid, lever, secs, ...) -> (worse, base trace, lever trace)       the whole comparison, seeded alike

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/hivetwin.py --self-test [--seed N]
        a harmful lever injected into a stand-in kind is caught (a dial that doubles a draw), and so is one that harms
        only through the hive's answer (a power cut a planted Cantor answers by sending rested women to the wheel - the
        indirect chain of audit F1(a), which no Cantor may give), but not the same cut without the plant, nor the
        planted hive without the cut; a death is caught,
        out of the world and in it (the index written as the game writes it), and so is a woman gone from the roster
        with no way out; a neutral lever (a cosmetic colour, a reading of the ledger) is not, nor a woman who got away;
        an unlevered twin is identical to its base.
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
FITNESS = ("tone",)                                                      # ... but a gain forgone is no harm: compare()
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


def status(H, hive, nid):
    """(alive, out) of one woman: alive - her index entry says so and, in the world, her body too (a woman with no
    index entry left is not); out - None while she is the hive's captive, else how she left its hands (her record's
    was_taken.why: escaped, freed, capsule ...) or "gone" when nothing records a way out (a death the beat already
    took off the roster, a record lost)."""
    mgr = H.s.npcs
    sm = mgr.index.get(nid)
    n = mgr.active.get(nid)
    alive = sm is not None and bool(sm.get("alive", True)) and (n is None or bool(getattr(n.body, "alive", True)))
    if nid in (hive.get("captives") or ()):
        return alive, None
    rec = n.d if n is not None else mgr.load_record(nid)
    why = ((rec or {}).get("was_taken") or {}).get("why")
    return alive, (str(why) if why else "gone")


def harm(H, hive, ids=()):
    """Every captive's harm now - the hive's captives and every woman of `ids` it no longer has - and the hive's planned
    held hours (see the module's docstring)."""
    mgr = H.s.npcs
    people = {}
    held = 0
    planned = 0.0
    roster = list(hive.get("captives") or ())
    for nid in ids or ():
        if nid not in roster:
            roster.append(nid)
    for nid in roster:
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
        e["alive"], e["out"] = status(H, hive, nid)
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
    roster = list(hive.get("captives") or ())          # (the window's roster: taken before the lever acts)
    start = harm(H, hive, roster)                      # (everyone as the window finds her, before the lever)
    if lever is not None:
        lever(H, hive)
    worst = {"people": {}, "hive": {"held": 0.0, "planned_h": 0.0}}
    hours = {}

    def seen(h):
        for nid in h["people"]:
            if nid not in roster:
                roster.append(nid)

    def note(H_, hive_, dtc, now):
        beat2.run(H_, hive_, dtc, now)
        h = harm(H_, hive_, roster)
        seen(h)
        for nid, e in h["people"].items():
            w = worst["people"].setdefault(nid, dict(e))
            for f, v in e.items():
                if isinstance(v, float):
                    w[f] = min(w.get(f, v), v) if f in MED_DOWN else max(w.get(f, v), v)
            w["alive"] = bool(w.get("alive", True)) and bool(e["alive"])          # (once dead, dead)
            if w.get("out") is None and e["out"] is not None:
                w["out"] = e["out"]
            acc = hours.setdefault(nid, {"held_h": 0.0, "expo_h": 0.0})
            dev, sp = _where(H_, nid)
            if dev is not None and not _recovery(sp):
                acc["held_h"] += dtc / GAME_HOUR
                if (sp or {}).get("distressing"):
                    acc["expo_h"] += dtc / GAME_HOUR
        for f in ("held", "planned_h"):
            worst["hive"][f] = max(worst["hive"][f], h["hive"][f])
    seen(harm(H, hive, roster))                         # (a woman the lever itself brought in is on the roster too)
    HS.run(H, hive, secs, dt=dt, world_dt=world_dt, beat=note)
    end = harm(H, hive, roster)
    for nid, acc in hours.items():
        worst["people"].setdefault(nid, {}).update(acc)
    return {"start": start, "end": end, "worst": worst, "power": float(hive.get("power", 1.0)), "lumen": hive.get("lumen"),
            "roster": list(roster)}


def compare(base, other, tol=None):
    """Every way the lever's run (other) is worse than its twin (base): [(who, field, base value, lever value)] - per
    captive at the end and at its worst over the window, her hours held and exposed, a death; the hive's held count and
    planned held hours (F1(2): never more hours, never more women).  Every woman either run saw counts: one alive in
    her twin (or never in it) who is dead in the lever's run, or gone from the hive with no way out recorded, is (nid,
    "alive", True, False); one who got away (escaped, freed ...) is not compared at the end (her body is her own
    again).  Fitness a machine would have given her (FITNESS: the Drover's Ring walks tone into her) and the lever
    stopped is no harm: there she is worse only below what she had as the window began - and no better in her twin."""
    tol = dict(TOL, **(tol or {}))
    out = []
    lost = set()
    began = (base.get("start") or {}).get("people") or {}
    for part in ("end", "worst"):
        bp, op = base[part]["people"], other[part]["people"]
        for nid in sorted(set(bp) | set(op)):
            b, o = bp.get(nid), op.get(nid)
            if o is None:
                continue                                # (only her twin ever held her: not the lever's doing)
            b_alive = True if b is None else (bool(b.get("alive", True)) and b.get("out") != "gone")
            o_lost = not o.get("alive", True) or o.get("out") == "gone"
            if b_alive and o_lost and nid not in lost:
                lost.add(nid)
                out.append((nid, "alive", True, False))
            if b is None or (part == "end" and o.get("out") not in (None, "gone")):
                continue
            for f, bv in b.items():
                if not isinstance(bv, float) or f not in o:
                    continue
                ov = o[f]
                if f in FITNESS and nid in began and f in began[nid]:
                    bv = min(bv, began[nid][f])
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


class _Planted:
    """A harmful answer planted behind the hive's real decision, for the harness to catch: while its generation is
    under its decks' need, its Cantor also sends the women resting in its berths to the wheel, by the hive's own door
    (background.move: their walk, their ETA).  It answers what a lever did to the hive - never the lever itself, which
    it cannot see.  sent: the women it sent."""
    def __init__(self):
        self.sent = []

    def __enter__(self):
        from sentient.hollow import background as BG
        from sentient.hollow import cantor as CANTOR
        self.saved = real = CANTOR.decide

        def decide(H, hive, now, near, *a, **kw):
            out = real(H, hive, now, near, *a, **kw)
            pw = hive["eco"]["power"]
            if pw["gen"] < sum(pw["need"]) - 1e-6:
                rested = [o for d in H.devices.devices_of(hive, "berth") for o in d.get("occ") or ()
                          if o and BG.pending(hive, o) is None]
                for wheel in H.devices.devices_of(hive, "dynamo"):
                    while rested and BG.free_slot(wheel) is not None:
                        nid = rested.pop(0)
                        if isinstance(BG.move(H, hive, nid, wheel["id"], why="planted", prio=2, now=now), dict):
                            self.sent.append(nid)
            return out
        CANTOR.decide = decide
        return self

    def __exit__(self, *a):
        from sentient.hollow import cantor as CANTOR
        CANTOR.decide = self.saved


def _world(seed):
    """The self-test's world: the stand-in v2 hive as a harvest hive (its Cantor wants no wheel of its own), a stand-in
    generator keeping its banks full, the drawer with two women in the world, 22 women out of it."""
    from sentient.hollow import economy as ECO
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=HS.first_kinds())                 # (of the fourteen: what is caught here is the harness's own)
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

        # 2. a harmful lever through the hive's answer alone: the power cut touches nobody, a planted Cantor answers the
        #    short power by sending rested women to the wheel.  The same cut without the plant sends nobody there, and
        #    the planted hive without the cut lives as its twin: what is caught is the answer
        def cut(H_, hive_):
            ECO.sabotage(H_, hive_, hive_["devices"][gs["id"]], "stop", "p")

        def at_wheel(tr):
            return {nid for nid, e in tr["end"]["people"].items() if e.get("in") == "dynamo"}
        with _Planted() as calm:
            worse, ta, tb = check(H, hid, None, secs, seed=seed)
        _check(not worse and not calm.sent, "a hive with a harmful answer planted lives as its twin while nothing calls "
               "for it (%d differences, %d women sent)" % (len(worse), len(calm.sent)))
        with _Planted() as plant:
            worse, ta, tb = check(H, hid, cut, secs, seed=seed)
        moved = at_wheel(tb) - at_wheel(ta)
        rest = {nid for nid in moved if ta["worst"]["people"][nid].get("held_h") == 0.0}   # (in her twin she rests on)
        hit = {f: {w[0] for w in worse if w[1] == f} for f in ("worst:held_h", "end:strain")}
        print("     (the lever's twin: power %.3f, lumen %s; the base: power %.3f)" % (
            tb["power"], tb["lumen"], ta["power"]))
        _check(moved and moved == set(plant.sent) and moved <= hit["end:strain"] and rest and rest <= hit["worst:held_h"]
               and any(w[0] == "hive" for w in worse),
               "a harmful lever through the hive's answer is caught - a power cut, and a planted Cantor sends rested women "
               "to the wheel: every one of them more strained (%s), those who rest in the twin held longer (%s), the hive "
               "holding more (%s)" % (sorted(moved & hit["end:strain"]), sorted(rest & hit["worst:held_h"]),
                                      sorted({w[1] for w in worse if w[0] == "hive"})))
        worse, ta, tb = check(H, hid, cut, secs, seed=seed)
        _check(not at_wheel(tb) and not moved & {w[0] for w in worse},
               "the same power cut without the plant sends nobody to the wheel, and none of those women is worse for it")
        if worse:                                       # (the hive's real answers are judged by the fuzz's I-CARE:
            print("     (the hive's own answer to that cut, not this test's to judge: %s)"      # tests/..controls_fuzz)
                  % sorted({(w[0], w[1]) for w in worse})[:6])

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

        # 3b. fitness: a machine that walks tone into her, stopped by the lever, harms nobody; a lever that takes tone she
        #     had does - and so does a mending of the bone held up (only fitness is excused)
        def trace(start, end):
            who = lambda v: {"people": {"w": {"alive": True, "out": None, "tone": v[0], "bone": v[1]}}, "hive": {}}     # noqa: E731
            return {"start": who(start), "end": who(end), "worst": who(end)}
        walked, a0 = trace((0.5, 0.6), (0.8, 0.9)), (0.5, 0.6)
        got = [sorted({w[1] for w in compare(walked, trace(a0, end))}) for end in ((0.5, 0.9), (0.4, 0.9), (0.8, 0.6))]
        _check(got == [[], ["end:tone", "worst:tone"], ["end:bone", "worst:bone"]],
               "a gain of tone forgone is no harm, tone lost is, and so is a bone's mending held up (%s)" % got)

        # 4. a death is caught wherever it happens (boundary 4): out of the world, her index written as the game's
        #    records write it (npcs._death: alive False, state dead) - the beat then takes her off the hive's roster -
        #    and in the world (her body and her index); a woman gone from the roster with no way out recorded counts as
        #    one too
        away = sorted(nid for nid in hive["captives"] if nid not in H.s.npcs.active)
        v_out, v_gone, v_free = away[0], away[1], away[2]

        def death_out(H_, hive_):
            sm = H_.s.npcs.index[v_out]
            sm["alive"] = False
            sm["state"] = "dead"

        def death_in(H_, hive_):
            n = H_.s.npcs.active["tw_a"]
            n.state = "dead"
            n.body.alive = False
            sm = H_.s.npcs.index["tw_a"]
            sm["alive"] = False
            sm["state"] = "dead"

        def gone(H_, hive_):
            hive_["captives"].remove(v_gone)

        def freed(H_, hive_):
            H_.devices.release_record(v_free, "freed", "p")         # (out of her place, then out of the hive's hands)
            H_.escaped(v_free, hive_, why="freed")
        for name, lv, who, want in (("a death out of the world", death_out, v_out, True),
                                    ("a death in the world", death_in, "tw_a", True),
                                    ("a woman gone from the roster, no way out recorded", gone, v_gone, True),
                                    ("a woman who got away (freed)", freed, v_free, False)):
            worse, ta, tb = check(H, hid, lv, secs, seed=seed)
            hit = [w for w in worse if w[0] == who and w[1] == "alive"]
            _check(bool(hit) == want and (not want or hit[0][2:] == (True, False)),
                   "%s is %s (%s: %s; base %s, lever %s)" % (
                       name, "caught as a death" if want else "not a death", who, hit or "no 'alive' entry",
                       (ta["end"]["people"].get(who) or {}).get("alive"),
                       [(tb["end"]["people"].get(who) or {}).get(k) for k in ("alive", "out")]))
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
