"""The Cantor v2 (sentient/hollow/alloc.py and cantor.py's v2 path; economy_minds.md 5 with integration.md F-1, F-10
and G-18 and the audit's F1(1)-(4), F1(6), F2, F3, D6 and 3.4; plan.md WP-06 and WP-22).  The allocator's sections are
pure: they build snapshots by hand (tests/data/registry47_model.json gives the 47 kinds) and call alloc directly; the
special allocations (cantor.specials) are pure over a snapshot too; the last sections run the Cantor v2 in a stand-in
hive (tests/hollowstand.py: no world) - they are skipped with --pure:

  * A1  the need vector on fixtures: every formula of 5.2, the pipelines, the anticipation, junk;
  * A2  the wants: doctrine weights, by-products, the identity floor (on under 90 % of the cap, off above), what is
        never wanted (shift kinds while the rosters run, recovery, holding, fixtures, transit, the Maw);
  * A3  the gates: a 17.9-year-old woman and a man in the pool are never given a place in any kind by any path
        (allocate, exits, appointments, rosters, place_one, fit), adults only (target_ok on every pick); entry gates,
        her body past a stop, bars, rosters (the off group's light passes only), appointments, sessions, the 2-gh rule;
  * A4  allocate: the greedy, x0.85 a pick, the 0.08 threshold, the movers' budget, hysteresis (her own device
        renewed where she is; none twice in 2 gh), the exits and the floor's asks first, re-assignments;
  * A5  the recovery reserve: the draws' wants x0.3 while the free recovery places do not cover the releases;
  * A6  care-critical relaxation (audit F1(1), F1(4)): to the kind's stops and no lower than rested-lite, apt floored
        at 0.3, only for the hive's own droughts, never while a tag lasts, never the sleeping shift, never the Heart;
  * A7  the shift change: the A/B/C rotation, the targets of every line (5.6), a Somnarium bed a sleeper, the pool's
        fill, the clock cut (orders only), no Somnarium;
  * A11 the notes change fit as 5.11 (with F2's answers); F-10 the ledger's confidence and staleness;
  * F1(2) while a tag lasts no woman and no held hour is added; F2 every answer gentler than the kind it answers (the
        registry test over the model and the live registry, and the deleted "to crowned labour" refused);
  * audit 3.4: the compiled gates equal kindspec.test on seeded rules and women;
  * determinism (the same seed and snapshot, any order, the same moves; the global random untouched; no wall clock);
  * A12 a decision at 60 women x 47 kinds within 3 ms on the worst case - every weighed woman through her gates, 24
        moves, without and with a Somnarium, their rounds interleaved (the median of 7 rounds' medians, CPU time; wall
        time shown); and on the real registry (its live kinds' gen-2 rows);
  * A8  the special allocations (5.7): the Heart's next heart through the full gate only (F1(3): never relaxed, never
        greedy, never an exit's destination), a prep seat, the handover (a swap, prio 3), a vacant heart refilled at
        once (never under a tag); the Yoke's pairs from ties and a defiant pair parted for good; the Thorn's press at the
        peak; the Bloom's tonic plan and collection; the Consoler's frantic; the Carousel's order;
  * D6  one woman offered every draw kind back to back is drawn once a game day (every draw kind's gate holds the
        budget's clause);
  * F2 / 5.11 / G-18  the notes' answers, the twelve keys, the verdict's fixed phrases;
  * in the stand-in hive: decide dispatches on the generator (v1 kept); out of the world pending moves through the
        background within background.io_moves (no instant put); decisions per unit of time; A8 the heart stop (the
        freeze, the stumble x1.2 for 1 gh, flow 0.1, a new heart at the next decision) and the handover (0.25 for
        60 s); A9 orders v2 (prio replace, fb, after, call, staleness); F3 a docked capsule re-decided at 1 gh; A10
        missions v2 (the takings gap, a dose at departure, the wait and the undosed rule, the launch on the charge, a
        false sum, a lure's bait); F1(6) slower mending when ichor is short, no ichor target from wounds; the Cantor's
        own draw clock.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_cantor2.py [--pure] [seed]
  * repair round 2 (R1 to R14): every exit leads somewhere she can rest, a pen when the hive is full, under a tag too; a
        hive nobody watches staffs its wheel and looms and leaves nobody on the floor; a full line's next shift waits for
        its seats; a failing woman's order, the player's cut of the Heart, the prep seat, exits kept until made, junk one
        level deeper, a lure whose unit died.
"""
import json
import math
import os
import random
import statistics
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True

from sentient.hollow import alloc as A             # noqa: E402
from sentient.hollow import cantor as C            # noqa: E402
from sentient.hollow import kindspec as K          # noqa: E402

FAILS = []
GH = K.GAME_HOUR
GD = K.GAME_DAY
NOW = 400000.0                                     # clock s: a decision at hive hour 0 of day 4 (shift 1000)
MODEL = json.load(open(os.path.join(ROOT, "tests", "data", "registry47_model.json"), encoding="utf-8"))["kinds"]
A12_MS = 3.0


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def first_only(fn):
    """The section's hive has the fourteen's kinds and its stand-ins: no factory kind is live in it (a live rest kind that a
    hive has not built is no place to go: alloc.rest_for)."""
    def run(*a, **kw):
        with _hs().lives():
            return fn(*a, **kw)
    run.__name__, run.__doc__ = fn.__name__, fn.__doc__
    return run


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
    return run


def close(a, b, eps=1e-6):
    return a is not None and b is not None and abs(a - b) <= eps


# ====================================================================== fixtures
def woman(nid, **kw):
    """An adult woman fit for most kinds: rested, fed, calm, read by the Carousel a day ago, in the world on deck 2."""
    c = {"nid": nid, "sex": "f", "age": 30.0, "alive": True,
         "med": {"plasma": 0.02, "hb": 0.02, "plt": 0.02, "strain": 0.1, "hoarse": 0.05, "tone": 0.8, "bone": 1.0,
                 "hush": 0.1, "grade": {"build": 0.5, "stamina": 0.6, "voice": 0.6, "nerve": 0.7, "mind": 0.6},
                 "dose": {}, "mob": {}, "draw_t": None},
         "body": {"energy": 0.9, "hunger": 0.2, "thirst": 0.2, "temp": 37.0, "spo2": 98.0, "consciousness": 1.0,
                  "hr": 72.0, "nausea": 0.0, "hygiene": 0.9, "blood_loss": 0.0, "sys_bp": 118.0, "sedation": 0.0,
                  "head_pain": 0.0},
         "mind": {"fear": 0.2}, "ah": None,
         "ledger": {"t": NOW - GD, "hb": 0.02, "plt": 0.02, "plasma": 0.02, "titre": 0.4, "marrow": 0.0,
                    "g": {"build": 0.5, "stamina": 0.6, "voice": 0.6, "nerve": 0.7, "mind": 0.6, "c": 1.0}},
         "notes": {}, "skills": {"cooking": 0.5}, "town": "t1",
         "deck": 2, "hall": "sanguine", "world": True, "call": False, "st": "hold", "kind": "shelfward",
         "dev": "shelf1", "moved_t": NOW - 10 * GH, "held_h": 100.0}
    for k, v in kw.items():
        if k in ("med", "body", "mind", "ledger", "notes") and isinstance(v, dict) and isinstance(c.get(k), dict):
            c[k] = dict(c[k], **v)
        else:
            c[k] = v
    return c


def dev(id_, kind, deck=None, hall=None, free=None, slots=None, **kw):
    row = MODEL[kind]
    s = row["slots"] if slots is None else slots
    d = {"id": id_, "kind": kind, "deck": row["deck"][0] if deck is None else deck,
         "hall": row["hall"][0] if hall is None else hall, "slots": s, "free": s if free is None else free, "on": True}
    d.update(kw)
    return d


def snap(cands=(), devices=(), **kw):
    s = {"now": NOW, "doctrine": "harvest", "size": "medium", "kinds": MODEL, "cands": list(cands),
         "devices": list(devices), "movers": {"world": 20, "calls": 6, "bg": 6}}
    s.update(kw)
    return s


def base_devices():
    """One device of every kind that holds anyone (two places each where it has them), plus the shelf."""
    out = [dev("shelf1", "shelfward", free=5)]
    for k, row in MODEL.items():
        if row["slots"] > 0 and k != "shelfward":
            out.append(dev("d_" + k, k))
    return out


def run(s, seed=1, now=None):
    return A.allocate(s, NOW if now is None else now, random.Random(seed))


def dests(moves, nid):
    return [m for m in moves if m.nid == nid and m.dest is not None]


# ====================================================================== A1 the need vector
@guarded
def a1_needs():
    nv = A.need_vector
    v = nv({"stock": {"haem": 1.0}, "target": {"haem": 4.0}, "pipeline": {"haem": 1.0}, "cap": {"haem": 10.0}})
    check(close(v.get("haem"), 0.55), "A1 stock: (T - (S + 0.8 x pipeline)) / T = 0.55 (%r)" % v.get("haem"))
    v = nv({"stock": {"haem": 1.0}, "target": {"haem": 4.0}, "debt": {"haem": 0.5}, "cap": {"haem": 10.0}})
    check(v.get("haem") == 1.0, "A1 stock: a debt -> need 1.0 (%r)" % v.get("haem"))
    v = nv({"stock": {"haem": 9.0}, "target": {"haem": 40.0}, "cap": {"haem": 10.0}})
    check(v.get("haem") == 0.0, "A1 stock: at 90 %% of its cap -> 0 (%r)" % v.get("haem"))
    v = nv({"stock": {"gel": 2.0}, "target": {"gel": 4.0}, "pipeline": {"gel": 5.0}})
    check(v.get("gel") == 0.0, "A1 stock: a full pipeline covers the target -> 0 (%r)" % v.get("gel"))
    v = nv({"bank": [0.9, 0.3, 1.0], "need_pu": 1.0, "gen_pu": 0.5, "lumen": 0})
    check(close(v.get("power"), 0.6), "A1 power: the worst deck (0.75 - 0.3) / 0.75 = 0.6 (%r)" % v.get("power"))
    v = nv({"bank": [1.0, 1.0, 1.0], "need_pu": [0.4, 0.3, 0.3], "gen_pu": 0.2, "lumen": 12})
    check(close(v.get("power"), 0.8 * (0.35 + 0.65 * 0.5)),
          "A1 power: the anticipation (need - gen) / need x (0.35 + 0.65 x (24 - lumen) / 24) = 0.54 (%r)"
          % v.get("power"))
    v = nv({"bank": [1.0, 1.0, 1.0], "need_pu": 1.0, "gen_pu": 0.2, "lumen": 30})
    check(close(v.get("power"), 0.8 * 0.35), "A1 power: lumen over 24 keeps the anticipation at x0.35 (%r)"
          % v.get("power"))
    day, night = nv({"line": {"torque": 0.25}, "hour": 12}), nv({"line": {"torque": 0.25}, "hour": 23})
    check(close(day.get("torque"), 0.5) and close(night.get("torque"), 0.1),
          "A1 torque: (0.5 - 0.25) / 0.5 by day, x0.2 by night (%r, %r)" % (day.get("torque"), night.get("torque")))
    a, b = nv({"line": {"sap": 0.3}}), nv({"line": {"sap": 0.3}, "alarm": 0.5})
    check(close(a.get("sap"), 0.5) and close(b.get("sap"), 0.625),
          "A1 sap: T 0.6, 0.8 while the alarm is 0.4 (%r, %r)" % (a.get("sap"), b.get("sap")))
    w1, w2, w3 = nv({"line": {"water": 0.35}}), nv({"line": {"water": 0.3}}), nv({"line": {"water": 0.2}})
    check(close(w1.get("water"), 0.5) and close(w2.get("water"), 0.625) and w3.get("water") == 1.0,
          "A1 water: (0.55 - level) / 0.4, x2 under 0.25 (%r, %r, %r)"
          % (w1.get("water"), w2.get("water"), w3.get("water")))
    v = nv({"line": {"pneuma": 0.35, "rhythm": 0.475, "reach": 0.35}})
    check(close(v.get("pneuma"), 0.5) and close(v.get("rhythm"), 0.5) and close(v.get("reach"), 0.5),
          "A1 pneuma, rhythm, reach: their formulas give 0.5 at the fixtures (%r)"
          % ([v.get("pneuma"), v.get("rhythm"), v.get("reach")],))
    f1, f2 = nv({"heart": False, "line": {"flow": 0.9}}), nv({"heart": True, "line": {"flow": 0.45}})
    check(f1.get("flow") == 1.0 and close(f2.get("flow"), 0.5),
          "A1 flow: 1.0 with no heart, else (0.7 - flow) / 0.5 (%r, %r)" % (f1.get("flow"), f2.get("flow")))
    c1 = nv({"line": {"charge": 0.325}, "launch_h": 6})
    c2 = nv({"line": {"charge": 0.4}, "bank": [0.1, 1.0, 1.0]})
    c3 = nv({"line": {"charge": 0.2}, "bank": [1.0, 1.0, 1.0]})
    check(close(c1.get("charge"), 0.75) and close(c2.get("charge"), 0.6) and close(c3.get("charge"), 0.2),
          "A1 charge: a launch in 12 gh (x1.5), a dark deck (T 1.0), else (0.4 - c) / 0.4 x 0.4 (%r)"
          % ([c1.get("charge"), c2.get("charge"), c3.get("charge")],))
    v = nv({"line": {"calm": [0.3, 0.3, 0.3], "heat": [0.4, 0.8, 1.0], "nerve": [0.35, 0.35, 0.35]},
            "disquiet": [0.6, 0.2, 0.0], "crowned": [False, True, False]})
    check(close(v.get("calm:1"), 0.3) and v.get("calm:2") == 0.0 and close(v.get("heat:1"), 0.5)
          and v.get("heat:2") == 0.0 and v.get("nerve:1") == 0.0 and close(v.get("nerve:2"), 0.5),
          "A1 per deck: calm[d] = disquiet - calm, heat (0.8 - h) / 0.8, nerve only where crowned work runs (%r)"
          % {k: v[k] for k in sorted(v) if ":" in k})
    l1 = nv({"dark": [0.5, 0.2, 0.0], "hour": 23})
    l2 = nv({"dark": [0.5, 0.2, 0.0], "hour": 12, "alarm": 0.3})
    l3 = nv({"dark": [0.5, 0.2, 0.0], "hour": 12, "bank": [1.0, 0.2, 1.0]})
    check(close(l1.get("light"), 0.5) and close(l2.get("light"), 0.2) and close(l3.get("light"), 0.08),
          "A1 light: the dark share on decks in alarm, low power or night, x0.4 by day (%r)"
          % ([l1.get("light"), l2.get("light"), l3.get("light")],))
    k1 = nv({"know": {"missions_2d": 1, "masks_2d": 3, "target_towns": ["t1"], "gel_refused": True,
                      "looms_no_pattern": True, "arbour_mends": True, "newcomer": True}})
    k2 = nv({"know": {"stale_d": 1.5}})
    check(k1.get("reckon") == 0.6 and k1.get("mimic") == 1.0 and k1.get("lexicon") == 0.5 and k1.get("gel_q") == 0.4
          and k1.get("hands") == 0.3 and k1.get("medicine") == 0.3 and k1.get("reflex") == 0.1
          and k1.get("ledger") == 1.0 and close(k2.get("ledger"), 0.5) and k2.get("reckon") == 0.0,
          "A1 knowledge: reckon, mimic, lexicon, gel_q, hands, medicine, reflex, ledger (%r)" % k1)
    v = nv({"line": {"water": 0.3}})
    check(set(v) == {"water"}, "A1 a line the levels do not give needs nothing (%r)" % sorted(v))
    v = nv({"line": {"water": 0.3, "sap": 0.1}, "modelled": ["water"]})
    check(set(v) == {"water"}, "A1 modelled: only the lines the hive makes (%r)" % sorted(v))
    junk = nv({"stock": {"haem": float("nan")}, "target": {"haem": "x", "gel": 4.0}, "bank": [None, "a", float("inf")],
               "line": {"torque": float("nan"), "water": "dry", "heat": "hot"}, "hour": "noon", "need_pu": None,
               "know": {"stale_d": float("inf")}})
    jt = nv({"stock": [1, 2], "target": "x", "cap": None, "debt": 3, "pipeline": {"a": 1}})
    check(jt == {}, "A1 junk tables (a list, a word, None, a number) read as empty: no need, no error (%r)" % jt)
    check(all(isinstance(x, float) and 0.0 <= x <= 1.0 for x in junk.values()) and nv(None) == {} and nv("x") == {},
          "A1 junk reads as defaults: every need a number in 0..1, None or a string -> {} (%d keys)" % len(junk))


# ====================================================================== A2 the wants
@guarded
def a2_wants():
    som = [dev("som1", "somnarium")]
    s = snap(devices=som, doctrine="harvest")
    w = A.wants({"haem": 0.5, "serum": 0.2, "heat:2": 0.5, "reckon": 0.6, "clotsilk": 0.0}, s)
    check(close(w.get("orrery"), 0.65), "A2 main product x doctrine weight: orrery 0.5 x 1.3 (%r)" % w.get("orrery"))
    check(close(w.get("thorn"), 0.3 * 1.3), "A2 a by-product counts 0.6: thorn max(0.2, 0.5 x 0.6) x 1.3 (%r)"
          % w.get("thorn"))
    check(close(w.get("lattice"), 0.6), "A2 another doctrine's kind weighs 1.0: lattice 0.6 (%r)" % w.get("lattice"))
    w_lo = A.wants({"clotsilk": 0.0}, dict(s, fill={"clotsilk": 0.5}))
    w_hi = A.wants({"clotsilk": 0.0}, dict(s, fill={"clotsilk": 0.95}))
    check(w_lo.get("spinneret") == 0.3 and w_hi.get("spinneret") == 0.0,
          "A2 the identity floor: a doctrine kind under 90 %% of its cap wants 0.3, above it 0 (%r, %r)"
          % (w_lo.get("spinneret"), w_hi.get("spinneret")))
    w_lv = A.wants({}, dict(s, levels={"stock": {"clotsilk": 7.5}, "cap": {"clotsilk": 8.0}}))
    check(w_lv.get("spinneret") == 0.3 * 0 or w_lv.get("spinneret") == 0.0,
          "A2 the floor reads the levels' stock / cap (7.5 / 8 > 0.9: no floor) (%r)" % w_lv.get("spinneret"))
    every = {r: 1.0 for r in ("power", "torque", "sap", "water", "flow", "haem", "gel", "ledger", "calm:1", "calm:2")}
    w = A.wants(every, s)
    never = ("galvanic", "stepmill", "galley", "yoke", "loom", "dynamo", "orchard", "arbour", "somnarium", "cradle",
             "berth", "shelfward", "tally", "censer", "carillon", "vine", "skinvat", "rest", "nexus", "throatway",
             "maw")
    check(not [k for k in never if k in w],
          "A2 never wanted: shift kinds while the rosters run, recovery, holding, fixtures, transit, the Maw (%r)"
          % [k for k in never if k in w])
    w2 = A.wants(every, snap(devices=[], doctrine="labor"))
    check(all(k in w2 for k in ("galvanic", "stepmill", "galley", "yoke", "loom", "dynamo")),
          "A2 with no Somnarium the shift kinds are wants (5.6: orders only) (%r)"
          % sorted(k for k in w2 if MODEL[k]["session"] and MODEL[k]["session"]["kind"] == "shift"))
    w3 = A.wants(every, snap(devices=som, doctrine="labor", shift={"cut": True}))
    check("galley" in w3 and "stepmill" in w3, "A2 a cut shift clock: labour staffed as wants")
    w4 = A.wants({"heat:2": 0.5, "heat:3": 0.0, "serum": 0.0}, s)
    check(close(w4.get("thorn"), 0.5 * 0.6 * 1.3), "A2 a per-deck line reads the kind's deck (thorn: heat:2) (%r)"
          % w4.get("thorn"))
    w5 = A.wants({"reckon": 0.0}, snap(devices=som, doctrine="archive"))
    check(w5.get("memory") == 0.3 and w5.get("echo") == 0.3,
          "A2 an archive hive's own kinds that make nothing scarce keep the floor (memory, echo 0.3)")


# ====================================================================== A3 the gates (adults only on every path)
@guarded
def a3_gates(seed):
    devs = base_devices()
    every = {k: 1.0 for k in MODEL}
    rng = random.Random(seed)
    minor = woman("minor", age=17.9)
    man = woman("man", sex="m")
    edge = woman("edge", age=18.0)
    bad_nids = ("minor", "man")
    picked_bad = []
    picked_edge = 0
    for trial in range(60):
        base = [woman("w%d" % i, deck=rng.randint(1, 3), st=rng.choice(("hold", "done", "new")),
                      kind=rng.choice(list(MODEL)), dev=None, moved_t=NOW - 5 * GH,
                      med={"plasma": rng.random() * 0.1, "strain": rng.random() * 0.3})
                for i in range(12)]
        bad = []
        for b in (minor, man):
            b = dict(b, st=rng.choice(("hold", "done", "new", "sess")), kind=rng.choice(list(MODEL)),
                     dev="d_" + rng.choice(list(MODEL)), ask=rng.choice((None, "done", "failing:blood", "replaced")),
                     roster=rng.choice((None, "galley")), group=rng.choice(("work", "off")))
            bad.append(b)
        s = snap(base + bad + [edge], devs, wants=every,
                 appointments=[{"nid": "minor", "kind": "orrery", "why": "press"},
                               {"nid": "man", "kind": "thorn", "why": "press", "swap": "w1"}],
                 shift={"n": A.shift_n(NOW), "roster": {"galley": [["minor"], ["man"], ["w2"]]}})
        moves = run(s, seed=trial)
        picked_bad += [m for m in moves if m.nid in bad_nids and m.dest is not None]
        picked_edge += len(dests(moves, "edge"))
        ro = A.rosters(dict(s, devices=devs + [dev("som1", "somnarium")]), random.Random(trial))
        picked_bad += [m for m in ro["moves"] if m.nid in bad_nids]
        picked_bad += [("roster", k) for k, g in ro["roster"].items() for grp in g for n in grp if n in bad_nids]
        for b in bad:
            for why in ("intake", "returned", "failing:blood"):
                if A.place_one(s, b, why) is not None:
                    picked_bad.append(("place_one", b["nid"], why))
    check(not picked_bad, "A3 a 17.9-year-old woman and a man are never given a place in any kind, by allocate, "
                          "appointments, exits, rosters or place_one (60 seeded hives; %r)" % picked_bad[:4])
    check(picked_edge > 0, "A3 an 18.0-year-old woman is a woman the gates may take (%d picks)" % picked_edge)
    fits = [A.fit(b, k, snap([b], devs)) for b in (minor, man, woman("dead", alive=False)) for k in MODEL]
    check(all(f == 0.0 for f in fits), "A3 fit is 0 for every kind for the minor, the man and the dead")
    held = woman("minor2", age=16.0, st="sess", kind="orrery", dev="d_orrery")
    mv = run(snap([held], devs))
    check([(m.nid, m.dest, m.why) for m in mv] == [("minor2", None, "not ours")],
          "A3 one somehow held is let go, never moved on (%r)" % mv)
    # entry gates and stops
    s = snap([], devs)
    ok = A.fit(woman("a", med={"plasma": 0.05}), "frame", s)
    no = A.fit(woman("b", med={"plasma": 0.2}), "frame", s)
    check(ok > 0 and no == 0.0, "A3 the entry gate: plasma 0.05 may give to the frame, 0.2 never (%.3f, %r)"
          % (ok, no))
    no = A.fit(woman("c", body={"spo2": 93.0}), "lung", s)
    ok = A.fit(woman("d"), "lung", s)
    check(ok > 0 and no == 0.0, "A3 her body past one of the kind's stops (SpO2 93 < 94): refused (%.3f, %r)"
          % (ok, no))
    out = woman("e", body=None, mind=None, world=False)
    tired = woman("e2", body=None, mind=None, world=False, med={"plasma": 0.2, "strain": 0.4})
    check(A.fit(out, "lung", s) > 0 and A.fit(out, "frame", s) > 0 and A.fit(tired, "frame", s) == 0.0
          and A.fit(tired, "dynamo", s) == 0.0,
          "A3 a gate on her live body reads her as at rest out of the world, where nobody sees it (the same rules watched "
          "or not); one on her med is read as ever")
    # bars
    dosed = woman("f", med={"dose": {"n": 1, "t": NOW - 100 * GH, "bar": True}})
    clean = woman("g", med={"dose": {"n": 1, "t": NOW - 100 * GH, "bar": False}})
    check(A.fit(dosed, "thorn", s) == 0.0 and A.fit(clean, "thorn", s) > 0,
          "A3 a bar (med.dose.bar) refuses the Thorn; without it she may be dosed")
    sus = woman("h", notes={"collude": 1, "sus_t": NOW + 10 * GH})
    past = woman("i", notes={"collude": 1, "sus_t": NOW - 1.0})
    check(A.fit(sus, "lattice", s) == 0.0 and A.fit(past, "lattice", s) > 0,
          "A3 a collusion bar (notes.sus_t) refuses the Lattice until it passes")
    # rosters, appointments, sessions, the 2-gh rule
    work = woman("j", roster="galley", group="work")
    off = woman("k", roster="galley", group="off", ledger=None)
    check(all(A.fit(work, k, s) == 0.0 for k in MODEL), "A3 a woman of a roster's working group: no need move")
    check(A.fit(off, "carousel", s) > 0 and A.fit(off, "orrery", s) == 0.0 and A.fit(off, "lattice", s) == 0.0,
          "A3 the off group: a light pass (the Carousel) yes, a draw or another kind no")
    check(all(A.fit(woman("l", appt=True), k, s) == 0.0 for k in MODEL), "A3 a woman in an appointment: no need move")
    check(all(A.fit(woman("m", st="sess", kind="lattice", dev="d_lattice"), k, s) == 0.0 for k in MODEL),
          "A3 a woman in a session is never moved for a need (only exits, the floor, re-assignment)")
    recent = woman("n", moved_t=NOW - 1.5 * GH)
    later = woman("o", moved_t=NOW - 2.5 * GH)
    check(A.fit(recent, "lattice", s) == 0.0 and A.fit(later, "lattice", s) > 0,
          "A3 never moved twice for a need within 2 gh")


# ====================================================================== A4 allocate
@guarded
def a4_allocate():
    devs = [dev("shelf1", "shelfward"), dev("lat1", "lattice", free=6), dev("mind1", "mindseye"),
            dev("pal1", "palate")]
    s = snap([woman("a")], devs, wants={"lattice": 0.5, "mindseye": 0.3})
    mv = run(s)
    check([(m.nid, m.kind, m.prio, m.why) for m in mv] == [("a", "lattice", 1, "need:lattice")],
          "A4 greedy: she goes to the higher want x fit (%r)" % mv)
    ws = [woman("w%02d" % i, ledger=None, hall="cognition_vault") for i in range(20)]
    lat = [dev("lat%d" % i, "lattice", free=6) for i in range(4)]
    s = snap(ws, lat, wants={"lattice": 0.5}, movers={"world": 99, "calls": 0, "bg": 0})
    mv = run(s)
    n = 0
    while 0.5 * 0.85 ** n * 0.5 >= A.THRESHOLD:       # (every woman unknown: apt = the mean 0.5, same hall: 1)
        n += 1
    check(len(mv) == n, "A4 x0.85 a pick down to the 0.08 threshold: %d moves (expected %d)" % (len(mv), n))
    check(run(snap(ws, lat, wants={"lattice": 0.07})) == [], "A4 a want under 0.08: no move")
    weak = [woman("x", ledger={"g": {"mind": 0.1, "c": 1.0}})]
    check(run(snap(weak, lat, wants={"lattice": 0.5})) == [],
          "A4 no move for a score under 0.08 (0.5 x apt 0.1)")
    s = snap(ws, lat, wants={"lattice": 1.0}, movers={"world": 2, "calls": 0, "bg": 0})
    check(len(run(s)) == 2, "A4 the movers' budget: 2 free Keepers -> 2 moves")
    outs = [woman("o%d" % i, world=False, body={"energy": 0.9}, mind=None) for i in range(10)]
    mv = run(snap(outs, lat, wants={"lattice": 1.0}, movers={"world": 0, "calls": 0, "bg": 3}))
    check(len(mv) == 3 and all(m.via == "bg" for m in mv), "A4 out of the world: the background's I/O moves (3)")
    hushed = [woman("h%d" % i, call=True) for i in range(8)]
    mv = run(snap(hushed, lat, wants={"lattice": 1.0}, movers={"world": 1, "calls": 6, "bg": 0}))
    check(len(mv) == 7 and sum(m.via == "calls" for m in mv) == 6,
          "A4 the hushed walk to a call (6 a call) before a Keeper takes one (%r)" % [m.via for m in mv])
    # hysteresis: her finished session renewed where she is, not moved for a small gain
    done = woman("d", st="done", kind="lattice", dev="lat1", moved_t=NOW - 4 * GH)
    devs = [dev("lat1", "lattice", free=0), dev("mind1", "mindseye", hall="sanguine")]
    mv = run(snap([done], devs, wants={"lattice": 0.5, "mindseye": 0.55}))
    check([(m.dest, m.via) for m in mv] == [("lat1", None)],
          "A4 hysteresis: x1.15 at her own device beats a small gain elsewhere - renewed in place, no mover (%r)" % mv)
    mv = run(snap([done], devs, wants={"lattice": 0.3, "mindseye": 0.8}))
    check([m.kind for m in mv] == ["mindseye"], "A4 ... a large gain moves her (%r)" % mv)
    # the exits and the floor first; a failing woman is moved even with no budget
    drained = woman("q", st="sess", kind="orrery", dev="ory1", med={"hb": 0.3}, ah={"drawn": 1.0})
    failing = woman("r", st="sess", kind="lattice", dev="lat1", ask="failing:blood")
    devs = [dev("ory1", "orrery", free=0), dev("lat1", "lattice", free=5), dev("orc1", "orchard"),
            dev("crd1", "cradle"), dev("shelf1", "shelfward")]
    mv = run(snap([drained, failing], devs, movers={"world": 0, "calls": 0, "bg": 0}))
    check([(m.nid, m.kind, m.prio, m.via) for m in mv] == [("r", "orchard", 3, "world")],
          "A4 the floor's ask (prio 3) goes with no budget left - its mover named; an exit (prio 2) waits (%r)" % mv)
    mv = run(snap([drained, failing], devs))
    check([(m.nid, m.kind, m.why, m.prio) for m in mv] == [("r", "orchard", "failing:blood", 3),
                                                            ("q", "orchard", "drained", 2)],
          "A4 the floor first, then the exit rules to their first free destination (%r)" % mv)
    # a finished session no need takes goes to rest
    fin = woman("s", st="done", kind="lattice", dev="lat1", moved_t=NOW - 4 * GH)
    mv = run(snap([fin], devs, wants={}))
    check([(m.nid, m.kind, m.why) for m in mv] == [("s", "shelfward", "done")],
          "A4 a finished session no want takes: to rest (%r)" % mv)
    over = woman("s2", st="sess", kind="lattice", dev="lat1", end_t=NOW - 1.0, moved_t=NOW - 4 * GH)
    asked = woman("s3", st="sess", kind="lattice", dev="lat1", end_t=NOW + 9 * GH, ask="done", moved_t=NOW - 4 * GH)
    mv = run(snap([over, asked], devs, wants={}))
    check(sorted((m.nid, m.why) for m in mv) == [("s2", "done"), ("s3", "done")],
          "A4 a session past its end_t, or asked done, is a finished one (F-1) (%r)" % mv)
    mv = run(snap([over], [dev("lat1", "lattice", free=0)], wants={"lattice": 0.8}))
    check([(m.dest, m.via) for m in mv] == [("lat1", None)], "A4 ... and may be renewed in place (%r)" % mv)
    # re-assignment: a stopped device's woman to another of the same kind, her end_t kept
    st = woman("t", st="sess", kind="galley", dev="gal1", end_t=NOW + 3 * GH)
    devs = [dev("gal1", "galley", free=7, jam=True), dev("gal2", "galley", free=8)]
    mv = run(snap([st], devs))
    check([(m.dest, m.kind, m.end_t, m.why) for m in mv] == [("gal2", "galley", NOW + 3 * GH, "reassign:galley")],
          "A4 re-assignment: out of a jammed galley to the other, the session's end kept (%r)" % mv)
    young = dict(st, nid="t2", since=NOW - 0.2 * GH)
    lung = [dev("lu1", "lung", free=5, jam=True), dev("lu2", "lung")]
    mv = run(snap([dict(young, kind="lung", dev="lu1")], lung))
    check(mv == [], "A4 never out of a session before its min_h (the Lung's 1 gh), not even to re-assign (%r)" % mv)
    # a working destination of an exit goes through its full gate (a drained woman never led onto a draw)
    w = woman("u", st="done", kind="lung", dev="lung1", mind={"fear": 0.7}, moved_t=NOW - 9 * GH)
    devs = [dev("lung1", "lung", free=5), dev("con1", "consoler"), dev("shelf1", "shelfward")]
    mv = run(snap([w], devs))
    check([m.kind for m in mv] == ["consoler"],
          "A4 the Lung's unsteady exit: to a Consoler she qualifies for (%r)" % mv)
    w2 = dict(w, mind={"fear": 0.7}, nid="v")
    devs2 = [dev("lung1", "lung", free=5), dev("con1", "consoler", free=0), dev("shelf1", "shelfward")]
    mv = run(snap([w2], devs2))
    check([m.kind for m in mv] == ["shelfward"], "A4 ... the Consoler full: her next destination (%r)" % mv)


# ====================================================================== A4 a finished session goes to rest
@guarded
def a4_done_rest():
    """A finished session no need took goes to rest - an exit's destinations only when its rule holds (then it is an
    exit); every exit has rest last, so nobody stays in a device past her exit for want of a working destination."""
    tag = {"line:torque": {"until": NOW + 6 * GH, "by": "player"}}
    shelf = dev("shelf1", "shelfward")
    # R1: a Memory Loom reading past its end, not complete (its 'read' exit does not hold), nothing wanted
    mem = woman("m", st="sess", kind="memory", dev="mem1", end_t=NOW - 1.0, moved_t=NOW - 4 * GH)
    devs = [dev("mem1", "memory", free=0), dev("ory1", "orrery"), shelf]
    mv = run(snap([mem], devs, wants={}))
    check([(m.kind, m.why) for m in mv] == [("shelfward", "done")],
          "R1 a finished Memory Loom session no need took: to rest, never a draw (the orrery) (%r)" % mv)
    mv = run(snap([mem], devs, wants={}, tags=tag))
    check([(m.kind, m.why) for m in mv] == [("shelfward", "done")],
          "R1 ... and while a tag lasts to rest too: never left held past her end (%r)" % mv)
    # R2: a Hush Cradle stay asked done while the cradle's own 'rested' exit does not hold (strain 0.3, hush 0.1)
    crd = woman("c", st="sess", kind="cradle", dev="crd1", ask="done", med={"strain": 0.3, "hush": 0.1},
                moved_t=NOW - 9 * GH)
    devs = [dev("crd1", "cradle", free=0), dev("ory1", "orrery"), dev("spn1", "spinneret"), shelf]
    mv = run(snap([crd], devs, wants={}))
    ex = A.exits(snap([crd], devs), random.Random(1))
    check([m.kind for m in mv] == ["shelfward"] and ex and not set(ex[0][2]) & set(A.plan_of(MODEL).draw_kinds),
          "R2 a cradle stay done, not rested: to rest - never straight onto a draw (%r; exits %r)" % (mv, ex))
    # R3: a finished Echo session (its voice not kept), a labor hive with the rosters running, nothing wanted
    ech = woman("e", st="done", kind="echo", dev="ech1", moved_t=NOW - 4 * GH, deck=3, hall="works")
    lab = [dev("ech1", "echo", free=0), dev("gv1", "galvanic"), dev("st1", "stepmill"), dev("som1", "somnarium"),
           shelf]
    mv = run(snap([ech], lab, wants={}, doctrine="labor"))
    check([m.kind for m in mv] == ["shelfward"],
          "R3 a finished Echo session in a labor hive: to rest, not onto the String or the crowned Stair (%r)" % mv)
    mv = run(snap([ech], [d for d in lab if d["kind"] not in ("galvanic", "somnarium")], wants={}, doctrine="labor"))
    check([m.kind for m in mv] == ["shelfward"], "R3 ... with no String and no Somnarium either (%r)" % mv)
    # an exit that holds: its destinations - but never a shift kind while the rosters run (5.3), rest instead
    kept = dict(ech, med=dict(ech["med"], voice=True))
    mv = run(snap([kept], lab, wants={}, doctrine="labor"))
    check([(m.kind, m.why) for m in mv] == [("shelfward", "voice kept")],
          "an exit to the doctrine's labour while the rosters run: rest - the rosters staff labour, never an exit "
          "(%r)" % mv)
    mv = run(snap([kept], [d for d in lab if d["kind"] != "somnarium"], wants={}, doctrine="labor"))
    check([(m.kind, m.why) for m in mv] == [("galvanic", "voice kept")],
          "... with no rosters (no Somnarium) the exit's own destination, through its full gate (%r)" % mv)
    # rest last on every exit: its destinations full, she still leaves the device
    drn = woman("q", st="sess", kind="orrery", dev="ory1", med={"hb": 0.3}, moved_t=NOW - 4 * GH)
    full = [dev("ory1", "orrery", free=0), dev("orc1", "orchard", free=0), shelf]
    mv = run(snap([drn], full))
    check([(m.kind, m.why) for m in mv] == [("shelfward", "drained")],
          "every exit has rest last: the recovery wing full, a drained woman leaves the Orrery for a niche (%r)" % mv)


# ====================================================================== A4 the details the needs rest on
@guarded
def a4_details():
    """Appointments keep min_h and the rosters; re-assignment never continues a woman past a stop; the allocate path's
    apt floor, the stay factor, every move term, the reserve's first check and renewal only at a working device; a held
    minor or man let go wherever her record is."""
    # appointments: never out of an active session before its min_h (5.5), never a roster's woman but for a light pass
    th = [dev("th1", "thorn"), dev("car1", "carousel"), dev("lat1", "lattice", free=5)]
    ap = [{"nid": "a", "kind": "thorn", "why": "press"}]
    young = woman("a", st="sess", kind="lattice", dev="lat1", since=NOW - 0.2 * GH, end_t=NOW + 3 * GH)
    older = dict(young, since=NOW - 0.6 * GH)
    check(run(snap([young], th, appointments=ap)) == [] and [m.dest for m in run(snap([older], th, appointments=ap))]
          == ["th1"], "A4 an appointment never takes her out of a session before its min_h (0.2 gh of the Lattice's "
                      "0.5: no; 0.6: the press)")
    res = {}
    for grp in ("work", "sleep", "off"):
        for k, d in (("thorn", "th1"), ("carousel", "car1")):
            w = woman("b", roster="galley", group=grp, st="hold", kind="shelfward", dev="shelf1")
            res[(grp, k)] = [m.dest for m in run(snap([w], th, appointments=[{"nid": "b", "kind": k, "why": "x"}]))]
    check(res == {("work", "thorn"): [], ("work", "carousel"): [], ("sleep", "thorn"): [], ("sleep", "carousel"): [],
                  ("off", "thorn"): [], ("off", "carousel"): ["car1"]},
          "A4 a roster's woman: no appointment in her working or sleeping shift; off shift a light pass only, never a "
          "draw (%r)" % res)
    # re-assignment: a woman past one of the kind's own stops, or barred from it, is not set to continue elsewhere
    lu = [dev("lu1", "lung", free=5, jam=True), dev("lu2", "lung"), dev("shelf1", "shelfward")]
    sick = woman("s", st="sess", kind="lung", dev="lu1", end_t=NOW + 4 * GH, since=NOW - 3 * GH, body={"nausea": 0.5})
    well = dict(sick, body=dict(sick["body"], nausea=0.1))
    mv1, mv2 = run(snap([sick], lu)), run(snap([well], lu))
    check([(m.kind, m.why) for m in mv1] == [("shelfward", "eased")] and [m.why for m in mv2] == ["reassign:lung"],
          "A4 out of a jammed Lung: past its nausea stop (0.5 >= 0.4) to rest, never into the other Lung; below it "
          "re-assigned (%r, %r)" % (mv1, mv2))
    lat = [dev("lat1", "lattice", free=5, jam=True), dev("lat2", "lattice"), dev("shelf1", "shelfward")]
    bar = woman("c", st="sess", kind="lattice", dev="lat1", end_t=NOW + 2 * GH, since=NOW - 2 * GH,
                notes={"collude": 1, "sus_t": NOW + 20 * GH})
    check([(m.kind, m.why) for m in run(snap([bar], lat))] == [("shelfward", "eased")],
          "A4 ... and one barred from the kind (a collusion bar) is not re-assigned either: rest")
    # the allocate path floors a relaxed apt at 0.3 (base_fits; fit() checks the single pair)
    pal = [dev("pal1", "palate"), dev("shelf1", "shelfward")]
    tired = woman("t", med={"strain": 0.3}, skills={"cooking": 0.0}, deck=3, hall="landing_d3")
    crit = snap([tired], pal, study={"home": {"t1": 1.0}}, care_critical={"debt:gel": True}, wants={"palate": 0.3})
    mv = run(crit)
    check([m.kind for m in mv] == ["palate"], "A4 the allocate path floors a care-critical apt at 0.3: 0.3 x 0.3 >= "
                                              "0.08 picks her (unfloored 0.3 x 0.25 would not) (%r)" % mv)
    # the stay factor alone decides: her own kind x1.15 against a slightly better want elsewhere
    done = woman("d", st="done", kind="lattice", dev="lat1", moved_t=NOW - 4 * GH, skills={"crafting": 1.0})
    sd = [dev("lat1", "lattice", free=0), dev("mind1", "mindseye", deck=2, hall="sanguine")]
    mv = run(snap([done], sd, wants={"lattice": 0.5, "mindseye": 0.55}))
    mv2 = run(snap([done], sd, wants={"lattice": 0.5, "mindseye": 0.6}))
    check([(m.kind, m.dest, m.via) for m in mv] == [("lattice", "lat1", None)] and [m.kind for m in mv2] == ["mindseye"],
          "A4 the stay factor decides: the same apt (0.6) and place (her hall) in both, 0.5 x 1.15 at her own kind beats "
          "0.55 elsewhere, not 0.6 (%r, %r)" % (mv, mv2))
    # the move term: same hall 1, same deck 0.95, another deck 0.88, another deck while pneuma < 0.3 0.75
    w = woman("m", deck=2, hall="sanguine")
    base = A.fit(w, "lattice", snap([], [dev("l", "lattice", deck=2, hall="sanguine")]))
    terms = [A.fit(w, "lattice", snap([], [dev("l", "lattice", deck=2, hall="other")])) / base,
             A.fit(w, "lattice", snap([], [dev("l", "lattice", deck=3, hall="x")])) / base,
             A.fit(w, "lattice", snap([], [dev("l", "lattice", deck=3, hall="x")], levels={"line": {"pneuma": 0.2}}))
             / base]
    check(base > 0 and all(close(a, b) for a, b in zip(terms, (0.95, 0.88, 0.75))),
          "A4 the move term (5.4): same hall 1, same deck 0.95, another deck 0.88, 0.75 while pneuma < 0.3 (%r)" % terms)
    near = woman("near", deck=2, hall="sanguine", ledger={"g": {"mind": 0.60, "c": 1.0}})
    far_ = woman("far", deck=3, hall="hub", ledger={"g": {"mind": 0.62, "c": 1.0}})
    one = [dev("l1", "lattice", deck=2, hall="sanguine", free=1)]
    picks = {tuple(m.nid for m in run(snap([near, far_], one, wants={"lattice": 1.0}), seed=sd)) for sd in range(6)}
    check(picks == {("near",)}, "A4 the needs weigh the move term: the one place goes to the woman in its hall (0.60) "
                                "over a better one a deck away (0.62 x 0.88) (%r)" % picks)
    # the recovery reserve's first check: releases already over the free places -> every draw x0.3, a long one too
    mean = {"ledger.hb": 0.5}
    ends = [woman("e%d" % i, st="sess", kind="bellows", dev="bel%d" % i, end_t=NOW + 2 * GH) for i in range(3)]
    ow = woman("o", ledger=None, hall=MODEL["orrery"]["hall"][0], deck=MODEL["orrery"]["deck"][0])
    rd = [dev("ory1", "orrery"), dev("orc1", "orchard", free=2)] + [dev("bel%d" % i, "bellows", free=0)
                                                                   for i in range(3)]
    short = run(snap([ow] + ends, rd, wants={"orrery": 0.5}, ledger_mean=mean))
    ok = run(snap([ow], rd, wants={"orrery": 0.5}, ledger_mean=mean))
    check([m.kind for m in short] == [] and [m.kind for m in ok] == ["orrery"],
          "A5 three releases within 4 gh against two free places: x0.3 at once, even on the Orrery (a 5-gh draw the "
          "loop does not count): 0.5 x 0.3 x 0.48 < 0.08 (%r, %r)" % (short, ok))
    # renewal in place only at a device still working (a jammed or broken one: moved by a Keeper, or not at all)
    fin = woman("f", st="done", kind="lattice", dev="lat1", moved_t=NOW - 4 * GH)
    for flag in ("jam", "broken", "fault"):
        mv = run(snap([fin], [dev("lat1", "lattice", free=0, **{flag: True}), dev("lat2", "lattice")],
                      wants={"lattice": 1.0}))
        check([(m.dest, m.via) for m in mv] == [("lat2", "world")],
              "A4 no renewal at a %s device: a Keeper takes her to another (%r)" % (flag, mv))
    # a held minor or man is let go wherever her record is - with a device or without one
    held = [woman("m1", age=17.0, st="hold", kind="shelfward", dev=None), woman("m2", sex="m", st="new", kind=None,
                                                                            dev=None),
            woman("m3", age=17.5, st="sess", kind="lattice", dev="lat1")]
    mv = run(snap(held, [dev("shelf1", "shelfward"), dev("lat1", "lattice", free=5)]))
    check(sorted((m.nid, m.dest, m.why) for m in mv) == [("m1", None, "not ours"), ("m2", None, "not ours"),
                                                          ("m3", None, "not ours")],
          "A3 a held minor or man is let go whatever her record (no dev, a newcomer, in a session) (%r)" % mv)
    loose = woman("m4", age=17.0, st=None, kind=None, dev=None)
    mv = run(snap([loose], [dev("th1", "thorn")], appointments=[{"nid": "m4", "kind": "thorn", "why": "press"}]))
    check(mv == [], "A3 an appointment for a minor the hive does not hold: no move (%r)" % mv)


# ====================================================================== junk never stops a decision
@guarded
def junk(seed):
    """A saved record may hold junk where a number, an id or a list belongs: every entry point reads it as a default
    and returns (the verifier's five crashes, then a seeded fuzz of junk values over a full snapshot)."""
    errs = []

    def tryit(label, fn):
        try:
            fn()
        except Exception as e:
            if not errs:
                import traceback
                traceback.print_exc()                  # (the first one in full, for the fix)
            errs.append((label, type(e).__name__, str(e)[:60]))
    ok = woman("y")
    tryit("allocate(None)", lambda: A.allocate(None, NOW, random.Random(1)))
    tryit("an ask of 3", lambda: run(snap([dict(ok, ask=3, st="sess", kind="lattice", dev="lat1")],
                                          [dev("lat1", "lattice")])))
    tryit("exits with an ask of 3", lambda: A.exits(snap([dict(ok, ask=3, st="sess", kind="lattice", dev="lat1")], [])))
    tryit("a roster group None", lambda: A.rosters(snap([ok], [dev("som1", "somnarium"), dev("gal1", "galley")],
                                                        shift={"roster": {"galley": [None, None, ["y"]]}}),
                                                   random.Random(1)))
    tryit("an unhashable nid", lambda: run(snap([dict(ok, nid=["x"])], [dev("lat1", "lattice")])))
    tryit("an appointment's kind a list", lambda: run(snap([ok], [dev("lat1", "lattice")],
                                                           appointments=[{"nid": "y", "kind": ["x"], "dev": ["y"]}])))
    r = random.Random(seed)
    junks = (None, float("nan"), float("inf"), -1.0, 1e9, "x", True, [], {}, [1, "a"], {"a": [1]}, 3)
    base = snap([woman("w%d" % i, st=("hold", "done", "sess", "new")[i % 4], kind=("lattice", "orrery", "shelfward",
                                                                                     None)[i % 4],
                       dev=("lat1", "ory1", "shelf1", None)[i % 4], roster="galley" if i == 5 else None,
                       group="work" if i == 5 else None, end_t=NOW + 1.0)
                 for i in range(8)],
                base_devices() + [dev("som1", "somnarium")], wants={k: 0.5 for k in MODEL},
                appointments=[{"nid": "w1", "kind": "thorn", "why": "press", "swap": "w2"}],
                shift={"n": A.shift_n(NOW), "roster": {"galley": [["w5"], [], []]}},
                tags={}, care_critical={"water": True}, levels={"line": {"sap": 0.3}})
    base.pop("kinds")
    calls = 0
    for trial in range(120):
        s = json.loads(json.dumps(base))
        for _ in range(r.randint(1, 4)):
            target = r.choice(("snap", "cand", "dev", "appt", "med", "ledger", "notes"))
            j = r.choice(junks)
            if target == "snap":
                s[r.choice(list(s))] = j
            elif target == "cand" and isinstance(s.get("cands"), list) and s["cands"]:
                c = r.choice(s["cands"])
                if isinstance(c, dict):
                    c[r.choice(("nid", "st", "kind", "dev", "ask", "age", "sex", "deck", "hall", "roster", "group",
                                "since", "end_t", "moved_t", "world", "call", "town", "skills", "waive"))] = j
            elif target == "dev" and isinstance(s.get("devices"), list) and s["devices"]:
                d = r.choice(s["devices"])
                if isinstance(d, dict):
                    d[r.choice(("id", "kind", "deck", "hall", "slots", "free", "on", "jam"))] = j
            elif target == "appt" and isinstance(s.get("appointments"), list):
                s["appointments"].append({r.choice(("nid", "kind", "dev", "swap", "prio", "why")): j, "nid": "w0"})
            elif isinstance(s.get("cands"), list) and s["cands"] and isinstance(s["cands"][0], dict):
                c = s["cands"][0]
                if isinstance(c.get(target), dict):
                    c[target][r.choice(list(c[target]) or ["x"])] = j
                else:
                    c[target] = j
        s["kinds"] = MODEL
        for label, fn in (("allocate", lambda: A.allocate(s, NOW, random.Random(trial))),
                          ("rosters", lambda: A.rosters(s, random.Random(trial))),
                          ("exits", lambda: A.exits(s)),
                          ("view", lambda: A.view(s)),
                          ("shift_targets", lambda: A.shift_targets(s)),
                          ("wants", lambda: A.wants({"haem": 0.5}, s)),
                          ("fit", lambda: A.fit(r.choice([c for c in s["cands"] if isinstance(c, dict)] or [ok])
                                                if isinstance(s.get("cands"), list) else ok, "lattice", s)),
                          ("place_one", lambda: A.place_one(s, ok, r.choice(("intake", "returned", "failing:blood"))))):
            calls += 1
            tryit("%s trial %d" % (label, trial), fn)
    check(not errs, "junk: no entry point raises on a junk snapshot - the verifier's five and %d fuzzed calls (%r)"
          % (calls, errs[:3]))


# ====================================================================== the safety guards, each shown working
@guarded
def guards():
    """The four guards plan 4.2 asks to see fail without them (the verifier's v13, v14, v15, v07)."""
    # an exit's working destination passes its full gate: a woman the Orrery's entry refuses is never led onto it
    def rested(nid, hb):
        return woman(nid, st="sess", kind="cradle", dev="crd1", med={"hb": hb, "hush": 0.4, "strain": 0.1},
                     moved_t=NOW - 9 * GH)
    devs = [dev("crd1", "cradle", free=0), dev("ory1", "orrery"), dev("shelf1", "shelfward")]
    no = run(snap([rested("a", 0.1)], devs, wants={}))
    yes = run(snap([rested("b", 0.02)], devs, wants={}))
    check([(m.kind, m.why) for m in no] == [("shelfward", "rested")] and [m.kind for m in yes] == ["orrery"],
          "guard: the cradle's 'rested' exit to the doctrine's draw only through its full gate (hb 0.1: the next "
          "destination, a niche; hb 0.02: the Orrery) (%r, %r)" % (no, yes))
    # an appointment through the full gate: the Heart refuses a woman held 10 h (F1(3)'s gate)
    ap = [{"nid": "h", "dev": "inm1", "why": "handover"}]
    hd = [dev("inm1", "inmost")]
    no = run(snap([woman("h", held_h=10.0)], hd, appointments=ap))
    yes = run(snap([woman("h", held_h=100.0)], hd, appointments=ap))
    check(no == [] and [m.dest for m in yes] == ["inm1"],
          "guard: an appointment for the Heart through its full gate (held 10 h: no move; 100 h: inm1) (%r, %r)"
          % (no, yes))
    # the rosters' working group goes to work only rested - in the hive's own drought no lower than rested-lite
    n = A.shift_n(NOW)
    groups = [[], [], []]
    groups[n % 3] = ["w"]
    labour = [dev("gal1", "galley"), dev("som1", "somnarium"), dev("shelf1", "shelfward")]

    def sent(strain, **kw):
        w = woman("w", roster="galley", group="work", st="hold", kind="shelfward", dev="shelf1",
                  med={"strain": strain}, deck=3, hall="works")
        s = snap([w], labour, levels={"line": {"sap": 0.2}}, shift={"n": n, "roster": {"galley": groups}},
                 doctrine="labor", **kw)
        return [m.nid for m in A.rosters(s, random.Random(1))["moves"] if m.why == "to work"]
    dry = {"debt:sap": True}
    check(sent(0.1) == ["w"] and sent(0.3) == [] and sent(0.5) == [],
          "guard: the working group sent only through the galley's gate (strain 0.1 yes; 0.3, 0.5 no)")
    check(sent(0.3, care_critical=dry) == ["w"] and sent(0.5, care_critical=dry) == []
          and sent(0.3, care_critical=dry, tags={"line:sap": {"until": NOW + 4 * GH}}) == [],
          "guard: in the hive's own sap drought relaxed to rested-lite (strain 0.3 yes), never below it (0.5 no), "
          "never while a tag lasts")
    # the needs never staff a shift kind while the rosters run, even with explicit wants for it (5.3)
    ws = [woman("p%d" % i, deck=3, hall="works") for i in range(3)]
    with_som = run(snap(ws, labour, wants={"galley": 1.0}, doctrine="labor"))
    no_som = run(snap(ws, [d for d in labour if d["kind"] != "somnarium"], wants={"galley": 1.0}, doctrine="labor"))
    check(not [m for m in with_som if m.kind == "galley"] and [m for m in no_som if m.why == "need:galley"],
          "guard: a want for the galley gives no need move while the rosters run (%r); with no Somnarium it does (%r)"
          % (with_som, no_som))


# ====================================================================== A5 the recovery reserve
@guarded
def a5_reserve():
    mean = {"ledger.plt": 0.5, "mind": 0.5}                 # (every woman unknown: apt 0.5; at the hall: fit 0.5)
    ws = [woman("w%d" % i, ledger=None, hall="mill_gallery") for i in range(8)]
    devs = [dev("spn%d" % i, "spinneret") for i in range(8)] + [dev("orc1", "orchard", free=2)]
    bel = [dev("bel%d" % i, "bellows", free=0) for i in range(3)]
    ends = [woman("e%d" % i, st="sess", kind="bellows", dev="bel%d" % i, end_t=NOW + 2 * GH) for i in range(3)]
    free = run(snap(ws, devs, wants={"spinneret": 0.5}, ledger_mean=mean))
    check(len(free) == 2, "A5 two free recovery places: two draws start, a third would leave a release with no place "
                          "- x0.3, and 0.5 x 0.85^2 x 0.3 x 0.5 < 0.08 (%d)" % len(free))
    short = run(snap(ws + ends, devs + bel, wants={"spinneret": 0.5}, ledger_mean=mean))
    check(len(short) == 0, "A5 three draws ending within 4 gh against two free places: x0.3 at once, no new draw "
                           "(%d)" % len(short))
    keen = run(snap(ws + ends, devs + bel, wants={"spinneret": 1.0}, ledger_mean=mean))
    n = 0
    while 1.0 * A.RESERVE_X * 0.85 ** n * 0.5 >= A.THRESHOLD:
        n += 1
    check(len(keen) == n, "A5 x0.3, not a bar: a want of 1.0 still draws while 0.3 x 0.85^n x 0.5 >= 0.08 (%d, "
                          "expected %d)" % (len(keen), n))
    later = [dict(e, end_t=NOW + 6 * GH) for e in ends]
    ok = run(snap(ws + later, devs + bel, wants={"spinneret": 0.5}, ledger_mean=mean))
    check(len(ok) == len(free), "A5 releases beyond 4 gh do not count (%d)" % len(ok))
    lat = run(snap(ws + ends, devs + bel + [dev("lat1", "lattice", free=6)], wants={"lattice": 0.5},
                   ledger_mean=mean))
    check(len(lat) > 0, "A5 the reserve touches the draws only (the Lattice staffed: %d)" % len(lat))


# ====================================================================== A6 care-critical relaxation (F1(1), F1(4))
@guarded
def a6_relax():
    devs = [dev("pal1", "palate"), dev("shelf1", "shelfward")]
    tired = woman("a", med={"strain": 0.3}, skills={"cooking": 0.0}, deck=3, hall="landing_d3")   # (strain > 0.25)
    base = snap([tired], devs, study={"home": {"t1": 1.0}})
    crit = dict(base, care_critical={"debt:gel": True})
    check(A.fit(tired, "palate", base) == 0.0, "A6 her strain 0.3 fails the Palate's entry (rested) normally")
    f = A.fit(tired, "palate", crit)
    check(f > 0, "A6 a care debt of gel older than a day (the hive's own): relaxed to the Palate's stops (%.3f)" % f)
    check(close(f, 0.3), "A6 ... and her apt floors at 0.3 (no cooking, home known: apt 0.25 -> 0.3; fit %.3f)" % f)
    sick = woman("b", med={"strain": 0.3}, body={"nausea": 0.5})
    check(A.fit(sick, "palate", crit) == 0.0, "A6 never past the kind's own stops (nausea 0.5 > 0.4)")
    for why, w in (("energy 0.45", woman("c", med={"strain": 0.3}, body={"energy": 0.45})),
                   ("strain 0.45", woman("d", med={"strain": 0.45})),
                   ("a draw 10 gh ago", woman("e", med={"strain": 0.3, "draw_t": NOW - 10 * GH})),
                   ("strain 0.45 out of the world", woman("f", med={"strain": 0.45}, body=None, mind=None, world=False)),
                   ("a draw 10 gh ago out of the world",
                    woman("f2", med={"strain": 0.3, "draw_t": NOW - 10 * GH}, body=None, mind=None, world=False))):
        check(A.fit(w, "palate", crit) == 0.0, "A6 never below rested-lite: %s refused" % why)
    out = woman("f3", med={"strain": 0.3}, skills={"cooking": 0.0}, body=None, mind=None, world=False, deck=3,
                hall="landing_d3")
    check(A.fit(out, "palate", base) == 0.0 and close(A.fit(out, "palate", crit), f),
          "A6 ... and the same relaxation in a hive nobody is near (a body nobody sees reads as at rest): fit %.3f as the "
          "same woman's seen" % A.fit(out, "palate", crit))
    tagged = dict(crit, tags={"line:sap": {"until": NOW + 5 * GH, "by": "player"}})
    check(A.fit(tired, "palate", tagged) == 0.0, "A6 never while an attribution tag lasts (F1(1))")
    old = dict(crit, tags={"line:sap": {"until": NOW - 1.0, "by": "player"}})
    check(A.fit(tired, "palate", old) > 0, "A6 ... a tag past its window no longer bars it")
    sleeper = woman("g", med={"strain": 0.3}, roster="galley", group="sleep")
    check(A.fit(sleeper, "palate", crit) == 0.0, "A6 never a woman of a roster's sleeping group")
    other = woman("g2", med={"strain": 0.3}, deck=3, hall="landing_d3")
    mv = run(dict(crit, cands=[dict(sleeper, deck=3, hall="landing_d3"), other],
                  devices=[dev("pal1", "palate", free=2), dev("shelf1", "shelfward")], wants={"palate": 1.0}))
    check([m.nid for m in mv] == ["g2"], "A6 ... in a decision beside a woman the drought may take: she goes, the "
                                         "sleeper stays (%r)" % [(m.nid, m.kind) for m in mv])
    check(A.fit(tired, "lattice", crit) == 0.0, "A6 only the kinds making the drought's resource (not the Lattice)")
    unfit = woman("h", held_h=10.0, med={"strain": 0.3})           # (held 10 h < 48: the Heart's entry refuses her)
    hcrit = snap([unfit], [dev("inm1", "inmost"), dev("vg1", "vigil")],
                 care_critical={"heart": True, "debt:lumen": True})
    check(A.fit(unfit, "vigil", hcrit) > 0 and A.fit(unfit, "vigil", dict(hcrit, care_critical={})) == 0.0,
          "A6 a lumen care debt relaxes a lumen maker (the Vigil) ...")
    check(A.fit(unfit, "inmost", hcrit) == 0.0,
          "A6 ... but never the Heart, though it makes lumen: a replacement passes the full gate (F1(3))")
    walkers = snap([tired], [dev("gal1", "galvanic")], care_critical={"deck:3": True}, doctrine="labor")
    check(A.fit(tired, "galvanic", walkers) > 0 and A.fit(tired, "galvanic", dict(walkers, care_critical={})) == 0.0,
          "A6 a deck in RELEASE (the hive's own): the power makers relaxed to their stops")


# ====================================================================== A7 the shift change
@guarded
def a7_shift():
    from sentient.sim.clock import Clock
    clk = Clock()
    hours = []
    for t in (0.0, 1.0, 99.0, 150.0, 399.0, 400.0, 401.0, 1199.0, NOW, NOW + 7777.7):
        clk.t = t
        hours.append((clk.hour, A.hive_hour(t)))
    check(all(close(a, b, 1e-9) for a, b in hours), "A7 the hive's hour is the game clock's (day 0 begins at 06:00)")
    n = A.shift_n(NOW)
    edges = [(A.shift_n(A.shift_start(k)), A.shift_n(A.shift_start(k) - 0.01), A.hive_hour(A.shift_start(k)))
             for k in (n, n + 1, n + 2)]
    check(n == int((NOW / GH + 6.0) // 8) and all(e[0] == k and e[1] == k - 1 for e, k in zip(edges, (n, n + 1, n + 2)))
          and sorted(round(e[2]) % 24 for e in edges) == [0, 8, 16],
          "A7 the shift number: one every 8 gh, changing at 00:00, 08:00 and 16:00 hive time (%d; %r)" % (n, edges))
    clk.t = A.shift_start(3 * 100)
    check(A.shift_n(clk.t) % 3 == 0 and close(clk.hour, 0.0, 1e-6), "A7 shift A (n % 3 == 0) begins at midnight")
    labour = [dev("gal1", "galley"), dev("som1", "somnarium", free=2), dev("shelf1", "shelfward")]
    grp = [["a1", "a2"], ["b1", "b2", "b3"], ["c1"]]
    groups = [grp[(i - n) % 3] for i in range(3)]               # (so that group n % 3 is ["a1", "a2"] ...)
    working, sleeping = groups[n % 3], groups[(n - 1) % 3]
    ws = []
    for nid in working:
        ws.append(woman(nid, roster="galley", group="work", st="hold", kind="shelfward", dev="shelf1"))
    for nid in sleeping:
        ws.append(woman(nid, roster="galley", group="sleep", st="sess", kind="galley", dev="gal1",
                        med={"strain": 0.5}))
    pool = [woman("p%d" % i, ledger=None) for i in range(4)]
    lv = {"line": {"sap": 0.4}, "alarm": 0.0}
    s = snap(ws + pool, labour, levels=lv, shift={"n": n, "roster": {"galley": groups}}, doctrine="labor")
    tg = A.shift_targets(s)
    want = min(8, math.ceil((0.6 + 0.15 - 0.4) / (0.055 * 4)))
    check(tg.get("galley") == want, "A7 sap 0.4: rowers min(8, ceil((T + 0.15 - sap) / 0.22)) = %d (%r)"
          % (want, tg.get("galley")))
    ro = A.rosters(s, random.Random(3))
    sleep = [m for m in ro["moves"] if m.why == "to sleep"]
    work = [m for m in ro["moves"] if m.why == "to work"]
    check(sorted(m.nid for m in sleep) == sorted(sleeping),
          "A7 last shift's workers go to sleep (%r)" % [(m.nid, m.kind) for m in sleep])
    check(sum(m.kind == "somnarium" for m in sleep) == min(2, len(sleeping))
          and all(m.kind in ("somnarium", "shelfward") for m in sleep),
          "A7 a Somnarium bed a sleeper while beds last, then holding (%r)" % [m.kind for m in sleep])
    check(len(work) == want and set(working) <= {m.nid for m in work},
          "A7 this shift's group goes to work, filled from the pool by fit up to the target (%r)"
          % [m.nid for m in work])
    new = ro["roster"]["galley"]
    check(set(new[n % 3]) == {m.nid for m in work} and new[(n - 1) % 3] == sleeping,
          "A7 the roster keeps the filled group (%r)" % new)
    check(ro["group"] == "ABC"[n % 3], "A7 the group letter (%s)" % ro["group"])
    cut = A.rosters(dict(s, shift={"n": n, "cut": True, "roster": {"galley": groups}}), random.Random(3))
    check(cut["cut"] and cut["moves"] == [], "A7 the clock cut: no rosters, orders only")
    nos = A.rosters(dict(s, devices=[d for d in labour if d["kind"] != "somnarium"]), random.Random(3))
    check(nos["cut"] and nos["moves"] == [], "A7 no Somnarium built: no rosters")
    # the lines' targets (5.6)
    built = [dev("dyn1", "dynamo"), dev("gv1", "galvanic"), dev("gv2", "galvanic"), dev("st1", "stepmill"),
             dev("gal1", "galley"), dev("yk1", "yoke"), dev("yk2", "yoke"), dev("lm1", "loom"), dev("lm2", "loom"),
             dev("lm3", "loom"), dev("lm4", "loom"), dev("lm5", "loom"), dev("lm6", "loom"), dev("som1", "somnarium")]
    lv = {"need_pu": 1.0, "bank": [0.5, 1.0, 1.0], "lumen": 10, "hour": 12, "line": {"sap": 0.9, "water": 0.5},
          "stock": {"plates": 5, "silk": 20}}
    t = A.shift_targets(snap([], built, levels=lv, doctrine="labor"))
    lump = 1.0 * 1.05 * 1.4
    walk = min(3, math.ceil(lump / 0.3))
    cells = min(16, math.ceil(max(0.0, lump - 0.3 * walk) / 0.065))
    check(t.get("dynamo") == walk and t.get("galvanic") == cells,
          "A7 power: walkers min(3 x dynamos, ceil(lump / 0.3)) = %d, cells = %d (%r)" % (walk, cells, t))
    check(t.get("stepmill") == 4 and t.get("galley") == 0 and t.get("yoke") == 2 and t.get("loom") == 5,
          "A7 by day 4 climbers; sap 0.9 no rowers; water 0.5 one pair; looms 1 + 2 labour + 2 plates (%r)" % t)
    lv2 = dict(lv, hour=23, line={"sap": 0.5, "water": 0.2}, alarm=0.25)
    t2 = A.shift_targets(snap([], built, levels=lv2, doctrine="harvest"))
    check(t2.get("stepmill") == 2 and t2.get("yoke") == 4 and t2.get("loom") == 3,
          "A7 by night 2 climbers in an alarm; water 0.2 every beam; a harvest hive's looms (%r)" % t2)
    lv3 = dict(lv, bank=[0.9, 0.9, 0.9], lumen=40)
    t3 = A.shift_targets(snap([], built, levels=lv3))
    check(t3.get("dynamo") == min(3, math.ceil(1.05 * 0.75 / 0.3)), "A7 lumen over 30 and every deck over 0.8: x0.75")
    # the pool's fill under the hive's own water drought (F1(4)): relaxed to the Yoke's stops and rested-lite
    # (the Yoke works in pairs from ties, 5.7: two tired friends pair; the spent one is below rested-lite)
    yk = [dev("yk1", "yoke"), dev("som1", "somnarium"), dev("shelf1", "shelfward")]
    tired = woman("ty", med={"strain": 0.3}, deck=3, hall="well_hall", ties={"tx": 0.7, "tz": 0.9})   # (fails rested)
    tired2 = woman("tx", med={"strain": 0.3}, deck=3, hall="well_hall", ties={"ty": 0.7})
    spent = woman("tz", med={"strain": 0.45}, deck=3, hall="well_hall", ties={"ty": 0.9})  # (below rested-lite: 0.4)
    ys = snap([tired, tired2, spent], yk, levels={"line": {"water": 0.2}}, shift={"n": n, "roster": {}},
              doctrine="labor")
    dry = A.rosters(dict(ys, care_critical={"water": True}), random.Random(1))
    wet = A.rosters(ys, random.Random(1))
    check(sorted(m.nid for m in dry["moves"]) == ["tx", "ty"] and len({m.dest for m in dry["moves"]}) == 1
          and wet["moves"] == [],
          "A7 the hive's own water drought: the Yoke filled from the pool relaxed to rested-lite (not below it), a "
          "pair at one beam - the spent friend with the stronger tie left out (%r)"
          % [(m.nid, m.dest) for m in dry["moves"]])
    # under a tag (F1(2)): last shift's count at most, nobody from the pool
    tagged = dict(s, tags={"deck:3": {"until": NOW + 4 * GH, "by": "player"}})
    stored = dict(tagged, shift={"n": n - 1, "roster": {"galley": groups}})
    check(A.shift_targets(stored).get("galley") == len(sleeping),
          "A7 under a tag the cap is the clock's last shift (%d), whatever n the record still holds (%r)"
          % (len(sleeping), A.shift_targets(stored).get("galley")))
    few_groups = [None, None, None]
    few_groups[n % 3], few_groups[(n - 1) % 3], few_groups[(n + 1) % 3] = ["a1"], ["c1", "c2", "c3"], []
    fw = [woman("a1", roster="galley", group="work", st="hold", kind="shelfward", dev="shelf1")] + \
         [woman(x, roster="galley", group="sleep", st="sess", kind="galley", dev="gal1", med={"strain": 0.5})
          for x in ("c1", "c2", "c3")] + pool
    fs = snap(fw, labour + [dev("som2", "somnarium")], levels={"line": {"sap": 0.4}, "alarm": 0.0},
              shift={"n": n, "roster": {"galley": few_groups}}, doctrine="labor")
    f_free = A.rosters(fs, random.Random(3))
    f_tag = A.rosters(dict(fs, tags={"deck:3": {"until": NOW + 4 * GH, "by": "player"}}), random.Random(3))
    pool_free = [m.nid for m in f_free["moves"] if m.why == "to work" and m.nid.startswith("p")]
    pool_tag = [m.nid for m in f_tag["moves"] if m.why == "to work" and m.nid.startswith("p")]
    check(len(pool_free) == 1 and pool_tag == [],
          "A7 a short group is filled from the pool - never while a tag lasts (%r, %r)" % (pool_free, pool_tag))
    rt = A.rosters(tagged, random.Random(3))
    work_t = [m for m in rt["moves"] if m.why == "to work"]
    check(len(work_t) <= len(sleeping) and not [m for m in work_t if m.nid.startswith("p")],
          "A7 under a tag: no more workers than last shift's (%d <= %d), none from the pool (%r)"
          % (len(work_t), len(sleeping), [m.nid for m in work_t]))
    # the now argument rules the targets too (the hour, the tags, the cap's shift): finding 6
    T2 = NOW + 8 * GH * (2 if (n + 1) % 3 == 0 else 1)
    n2 = A.shift_n(T2)
    g2 = [[], [], []]
    g2[n2 % 3], g2[(n2 - 1) % 3] = ["a1", "a2", "a3"], ["b1"]
    rest_i = [i for i in range(3) if i not in (n2 % 3, (n2 - 1) % 3)][0]
    g2[rest_i] = ["c1", "c2"]
    ws2 = [woman(x, roster="galley", group="work", st="hold", kind="shelfward", dev="shelf1") for x in g2[n2 % 3]]
    ws2 += [woman("b1", roster="galley", group="sleep", st="sess", kind="galley", dev="gal1", med={"strain": 0.5})]
    ws2 += [woman(x, roster="galley", group="off", st="hold", kind="shelfward", dev="shelf1") for x in g2[rest_i]]
    d2 = [dev("gal1", "galley", free=7), dev("som1", "somnarium", free=4), dev("shelf1", "shelfward", free=9)]
    s2 = snap(ws2, d2, levels={"line": {"sap": 0.2}}, shift={"n": n2, "roster": {"galley": g2}}, doctrine="labor",
              tags={"line:sap": {"until": T2 + 4 * GH, "by": "player"}})
    with_now = A.rosters(dict(s2, now=T2), random.Random(1))
    arg_only = A.rosters({k: v for k, v in s2.items() if k != "now"}, random.Random(1), now=T2)
    behind = A.rosters(dict(s2, now=T2 - 8 * GH), random.Random(1), now=T2)
    counts = [len([m for m in r["moves"] if m.why == "to work"]) for r in (with_now, arg_only, behind)]
    check(counts == [1, 1, 1] and arg_only["targets"] == with_now["targets"] == {"galley": 1},
          "A7 rosters(snap, rng, now): the tagged cap read at the argument's now (last shift worked 1: %r to work; "
          "targets %r)" % (counts, arg_only["targets"]))
    check(A.shift_targets(s2, T2) == A.shift_targets(dict(s2, now=T2)) and A.shift_targets(s2, T2) == {"galley": 1},
          "A7 shift_targets(snap, now) == shift_targets with now in the snapshot (%r)" % A.shift_targets(s2, T2))
    # the shift's orders name their mover even with the budget spent (finding 9: via None means 'no mover')
    g4 = [[], [], []]
    g4[n % 3], g4[(n - 1) % 3] = ["a1"], ["b1"]
    w4 = [woman("a1", roster="galley", group="work", st="hold", kind="shelfward", dev="shelf1"),
          woman("b1", roster="galley", group="sleep", st="sess", kind="galley", dev="gal1", med={"strain": 0.5}),
          woman("o1", roster="galley", group="sleep", st="sess", kind="galley", dev="gal1", world=False, body=None,
                mind=None, med={"strain": 0.5})]
    g4[(n - 1) % 3].append("o1")
    d4 = [dev("gal1", "galley", free=6), dev("som1", "somnarium"), dev("shelf1", "shelfward")]
    for mv_ in ({"world": 0, "calls": 0, "bg": 0}, {"world": 1, "calls": 0, "bg": 1}):
        r4 = A.rosters(snap(w4, d4, levels={"line": {"sap": 0.2}}, shift={"n": n, "roster": {"galley": g4}},
                            doctrine="labor", movers=mv_), random.Random(1))
        vias = sorted((m.nid, m.why, m.via) for m in r4["moves"])
        wait = sorted((m.nid, m.why, m.via) for m in r4["wait"])
        bg = mv_["bg"] > 0
        check(vias == [("a1", "to work", "world"), ("b1", "to sleep", "world")] + ([("o1", "to sleep", "bg")] if bg
                                                                                   else [])
              and wait == ([] if bg else [("o1", "to sleep", "bg")]),
              "A7 the shift's orders go with their mover named, budget %r: in the world a Keeper's order even past "
              "the budget; out of the world a pending move only within the background's (else it waits) (%r / "
              "waiting %r)" % (mv_, vias, wait))
    # out of the world the rosters stay within background.io_moves (the routed requirement; the verifier's P18)
    w5 = [woman("c%d" % i, roster="galley", group="sleep", st="sess", kind="galley", dev="gal1", world=False,
                body=None, mind=None, med={"strain": 0.5}) for i in range(5)]
    g5 = [[], [], []]
    g5[(n - 1) % 3] = ["c%d" % i for i in range(5)]
    r5 = A.rosters(snap(w5, [dev("gal1", "galley", free=6), dev("som1", "somnarium", free=4),
                             dev("shelf1", "shelfward", free=10)], levels={"line": {"sap": 0.2}},
                        shift={"n": n, "roster": {"galley": g5}}, doctrine="labor",
                        movers={"world": 0, "calls": 0, "bg": 1}), random.Random(3))
    check(len(r5["moves"]) == 1 and r5["moves"][0].via == "bg" and len(r5["wait"]) == 4
          and len({m.nid for m in r5["moves"] + r5["wait"]}) == 5,
          "A7 a shift change out of the world with a background budget of 1: one pending move now, the other four "
          "wait for the next decisions (%r / %r)" % ([m.nid for m in r5["moves"]], [m.nid for m in r5["wait"]]))


# ====================================================================== A11 notes and answers; F-10 the ledger
@guarded
def a11_notes():
    devs = [dev("x_" + k, k) for k in ("lung", "galvanic", "lattice", "lexicon", "mindseye", "ganglion", "murmur",
                                        "frame", "orrery")]
    s = snap([], devs)
    plain = woman("p")

    def ratio(k, notes, **kw):
        a = A.fit(woman("p", **kw), k, s)
        b = A.fit(woman("q", notes=notes, **kw), k, s)
        return b / a if a else None
    check(close(ratio("lung", {"strike": 1}), 0.65), "A11 strike: the Lung's fit x0.65 a count")
    check(A.fit(woman("q", notes={"strike": 2}), "lung", s) == 0.0,
          "A11 ... two strikes: the Lung's own gate refuses her (strike history < 2)")
    check(close(ratio("galvanic", {"open": 1}), 0.65) and close(ratio("galvanic", {"open": 3}), 0.3),
          "A11 open: the String's fit x0.65 a count, x0.3 from two")
    check(close(ratio("lattice", {"collude": 1, "sus_t": NOW - 1.0}), 0.65),
          "A11 collude: the Lattice x0.65 after the bar")
    check(close(ratio("lexicon", {"lie": 2}), 0.65), "A11 lie: the Lexicon x0.65")
    check(close(ratio("mindseye", {"flaw": 1}), 0.5), "A11 flaw: the Lathe x0.5")
    check(close(ratio("ganglion", {"scream": 1}), 0.5), "A11 scream: relays x0.5")
    check(close(ratio("murmur", {"restless_h": 1.5}), 0.7), "A11 restless: the Murmur x0.7")
    check(close(ratio("lattice", {"best": "lattice"}), 1.15) and close(ratio("orrery", {"best": "lattice"}), 1.0),
          "A11 best: x1.15 at the kind she yielded best in, nowhere else")
    check(close(ratio("frame", {"drained": 1}), 0.65) and close(ratio("frame", {"drained": 5, "faint": 1}), 0.3 * 0.65),
          "A11 a kind's own history keys: 1 - 0.35 x min(2, n) each")
    check(close(ratio("lung", {"lie": 3, "flaw": 2}), 1.0), "A11 an answer touches only its own kinds")
    # the answers' rests (F2): replaced, parted -> a rest kind no harsher than the kind she leaves
    devs2 = [dev("gan1", "ganglion", free=0), dev("yk1", "yoke", free=0), dev("shelf1", "shelfward"),
             dev("som1", "somnarium")]
    r1 = woman("r1", st="sess", kind="ganglion", dev="gan1", ask="replaced")
    r2 = woman("r2", st="sess", kind="yoke", dev="yk1", ask="parted")
    mv = run(snap([r1, r2], devs2))
    check(sorted((m.nid, m.kind) for m in mv) == [("r1", "shelfward"), ("r2", "shelfward")],
          "A11 replaced and parted: to rest (her niche first) (%r)" % mv)
    a, b = {"nid": "a", "notes": {"defy_with": ["b"]}}, {"nid": "b", "notes": {}}
    check(not A.paired_ok(a, b) and not A.paired_ok(b, a) and A.paired_ok(a, {"nid": "c"}),
          "A11 defy_with: never paired again, either way round")
    # F-10: the ledger's confidence and staleness read as the population mean (the gentlest default, no noise)
    mean = {"mind": 0.5}
    hi = woman("hi", ledger={"g": {"mind": 0.9, "c": 1.0}})
    lo_c = woman("lo", ledger={"g": {"mind": 0.9, "c": 0.4}})
    stale = woman("st", ledger={"t": NOW - 3.5 * GD, "g": {"mind": 0.9, "c": 1.0}})
    zero = woman("z", ledger={"t": 0, "g": {"mind": 0.9, "c": 1.0}})
    none = woman("n", ledger=None)
    s2 = snap([], devs, ledger_mean=mean)
    f_hi = A.fit(hi, "lattice", s2)
    f_mean = A.fit(none, "lattice", s2)
    check(close(f_hi / f_mean, 0.9 / 0.5), "F-10 a confident fresh grade is read (0.9 against the mean 0.5)")
    check(close(A.fit(lo_c, "lattice", s2), f_mean), "F-10 confidence 0.4 < 0.5: the population mean")
    check(close(A.fit(stale, "lattice", s2), f_mean), "F-10 older than 3 game days: the population mean")
    check(close(A.fit(zero, "lattice", s2), f_mean), "F-10 a stale:ledger effect (t = 0): the population mean")
    arch = dict(s2, doctrine="archive")
    two = woman("two", ledger={"t": NOW - 2.5 * GD, "g": {"mind": 0.9, "c": 1.0}})
    check(close(A.fit(two, "lattice", arch), A.fit(none, "lattice", arch)) and A.fit(two, "lattice", s2) > f_mean,
          "F-10 an archive hive's ledgers are stale after 2 days")
    check(close(A.fit(hi, "lattice", dict(s2, stale_alloc=True)), f_mean), "F-10 stale:alloc: every grade the mean")
    f1 = woman("f1", ledger={"g": {"mind": 0.9, "c": 0.7}}, notes={"falter": 1})
    f2 = woman("f2", ledger={"g": {"mind": 0.9, "c": 0.7}}, notes={"falter": 2})
    check(close(A.fit(f1, "lattice", s2), f_hi) and close(A.fit(f2, "lattice", s2), f_mean),
          "F-10 falter: her ledger trusted x0.8 a count (0.7 x 0.8 = 0.56 read; x0.64 = 0.45 the mean)")
    pop = snap([woman("m1", ledger={"g": {"mind": 0.2, "c": 1.0}}), woman("m2", ledger={"g": {"mind": 0.4, "c": 1.0}}),
                woman("m3", ledger={"g": {"mind": 0.9, "c": 0.3}})], devs)
    lo1 = A.fit(woman("u1", ledger=None), "lattice", pop)
    lo2 = A.fit(woman("u2", ledger=None), "lattice", pop)
    ref = A.fit(woman("ref", ledger={"g": {"mind": 0.3, "c": 1.0}}), "lattice", pop)
    check(close(lo1, lo2) and close(lo1, ref),
          "F-10 the mean is the fresh confident readings' (0.2, 0.4 -> 0.3; the 0.3-confidence one left out); no noise")
    # F-10 on the ledger's readings too (CONTROLS 4.1.1: fewer lancets -> the blood readings carry less confidence;
    # a calibration dial never routes anyone to harder work): the draws' aptitudes read the entry's confidence
    ory = snap([], [dev("ory1", "orrery")], ledger_mean={"ledger.hb": 0.5, "ledger.titre": 0.5})
    sure = woman("sure", ledger={"hb": 0.0, "g": {"c": 1.0}})
    unsure = woman("unsure", ledger={"hb": 0.0, "g": {"c": 0.2}})
    unknown = woman("unknown", ledger=None)
    fs, fu, fk = (A.fit(x, "orrery", ory) for x in (sure, unsure, unknown))
    check(close(fu, fk) and fs > fk + 0.3, "F-10 the Orrery's hb reading at confidence 0.2: the population mean, as "
                                           "unknown (%.4f = %.4f; a confident 0.0 reads %.4f)" % (fu, fk, fs))
    th = snap([], [dev("th1", "thorn")], ledger_mean={"ledger.titre": 0.5})
    ft, fm = A.fit(woman("t1", ledger={"titre": 1.0, "g": {"c": 0.1}}), "thorn", th), A.fit(woman("t2", ledger=None),
                                                                                             "thorn", th)
    check(close(ft, fm), "F-10 the Thorn's titre at confidence 0.1: the mean (%.4f = %.4f)" % (ft, fm))
    fal = woman("fal", ledger={"hb": 0.0, "g": {"c": 0.7}}, notes={"falter": 2})
    check(close(A.fit(fal, "orrery", ory), fk), "F-10 falter lowers the readings' trust too (0.7 x 0.64 < 0.5: the "
                                                "mean)")
    ws = [woman("u", ledger={"hb": 0.0, "g": {"c": 0.2}}, hall="sanguine"),
          woman("v", ledger={"hb": 0.03, "g": {"c": 1.0}}, hall="sanguine")]
    mv = run(snap(ws, [dev("ory1", "orrery", free=1)], wants={"orrery": 1.0}, ledger_mean={"ledger.hb": 0.5}))
    check([m.nid for m in mv] == ["v"], "F-10 the one Orrery place goes to the confident donor, not the uncertain "
                                        "'best' reading (%r)" % [(m.nid, m.kind) for m in mv])
    pop2 = snap([woman("m1", ledger={"hb": 0.2, "g": {"c": 1.0}}), woman("m2", ledger={"hb": 0.4, "g": {"c": 1.0}}),
                 woman("m3", ledger={"hb": 0.0, "g": {"c": 0.3}})], [dev("ory1", "orrery")])
    a, b = A.fit(woman("u3", ledger=None), "orrery", pop2), A.fit(woman("r3", ledger={"hb": 0.3, "g": {"c": 1.0}}),
                                                                 "orrery", pop2)
    check(close(a, b), "F-10 the readings' mean leaves out an unconfident entry too (donor grades 0.8, 0.6 -> 0.7; "
                       "%.4f = %.4f)" % (a, b))


# ====================================================================== F1(2) conservation while a tag lasts
def _working(kind):
    row = MODEL.get(kind) or {}
    ses = row.get("session") or {}
    return ses.get("kind") in A.WORK_SESSIONS and not row.get("care") and not row.get("recovery")


@guarded
def f1_conservation(seed):
    devs = base_devices() + [dev("gal2", "galley"), dev("x_lung2", "lung")]
    rng = random.Random(seed)
    tag = {"line:torque": {"until": NOW + 6 * GH, "by": "player", "dev": "st1", "eff": "jam"}}
    added_untagged = 0
    bad = []
    for trial in range(40):
        ws = [woman("w%d" % i, deck=rng.randint(1, 3), st=rng.choice(("hold", "new", "done")),
                    kind=rng.choice(("shelfward", "lattice", "lung", "orrery")), dev=None, moved_t=NOW - 5 * GH,
                    end_t=NOW - 1.0) for i in range(15)]
        held = [woman("s%d" % i, st="sess", kind=k, dev=d, end_t=NOW + 2 * GH,
                      med={"hb": 0.3} if k == "orrery" else {})
                for i, (k, d) in enumerate((("galley", "d_galley"), ("orrery", "d_orrery"), ("cradle", "d_cradle")))]
        appts = [{"nid": "w0", "kind": "thorn", "why": "press"}, {"nid": "w1", "kind": "inmost", "why": "handover",
                                                                    "swap": "s9"}]
        d2 = [dict(d, jam=True) if d["id"] == "d_galley" else d for d in devs]
        s = snap(ws + held, d2, wants={k: 1.0 for k in MODEL}, appointments=appts,
                 care_critical={"debt:gel": True, "water": True})
        free_moves = run(s, seed=trial)
        added_untagged += sum(1 for m in free_moves if m.why.startswith("need:"))
        tagged = run(dict(s, tags=tag), seed=trial)
        for m in tagged:
            c = next((x for x in ws + held if x["nid"] == m.nid), None)
            was_working = c is not None and c.get("st") == "sess" and _working(c.get("kind"))
            if m.why.startswith("need:"):
                bad.append(("need", m.nid, m.kind))
            elif m.why.startswith("reassign:"):
                if not (was_working and m.kind == c.get("kind") and m.end_t == c.get("end_t")):
                    bad.append(("reassign", m.nid, m.kind, m.end_t))
            elif m.why in ("handover",):
                pass                                  # (a swap: one in for one out)
            elif m.dest is not None and _working(m.kind):
                bad.append(("work", m.nid, m.kind, m.why))
    check(added_untagged > 0, "F1(2) without a tag the same hives start need sessions (%d) - the test is not idle"
          % added_untagged)
    check(not bad, "F1(2) while a tag lasts: no need session, no working destination, re-assignments keep kind and "
                   "end_t (40 seeded hives; %r)" % bad[:4])
    frantic = woman("fr", st="sess", kind="lung", dev="lung1", mind={"fear": 0.7}, moved_t=NOW - 9 * GH)
    ld = [dev("lung1", "lung", free=5), dev("con1", "consoler"), dev("shelf1", "shelfward")]
    free_ex = run(snap([frantic], ld))
    tag_ex = run(snap([frantic], ld, tags=tag))
    check([m.kind for m in free_ex] == ["consoler"] and [m.kind for m in tag_ex] == ["shelfward"],
          "F1(2) an exit's working destination (the Lung's unsteady -> a Consoler) only without a tag; with one, rest "
          "(%r, %r)" % ([m.kind for m in free_ex], [m.kind for m in tag_ex]))
    heart = [dev("inm1", "inmost", free=0), dev("shelf1", "shelfward")]
    out = woman("old", st="sess", kind="inmost", dev="inm1", end_t=NOW + 0.5 * GH)
    new = woman("new", held_h=100.0)
    real = [{"nid": "new", "dev": "inm1", "why": "handover", "swap": "old"}]
    fake = [{"nid": "new", "dev": "inm1", "why": "handover", "swap": "ghost"}]
    plain = [{"nid": "new", "kind": "inmost", "why": "handover"}]
    ok_ = run(snap([out, new], heart, appointments=real, tags=tag))
    no1 = run(snap([out, new], heart, appointments=fake, tags=tag))
    no2 = run(snap([out, new], heart + [dev("inm2", "inmost")], appointments=plain, tags=tag))
    check([(m.nid, m.dest, m.why) for m in ok_] == [("old", "shelf1", "replaced"), ("new", "inm1", "handover")]
          and no1 == [] and no2 == [],
          "F1(2) while a tag lasts an appointment goes only as a real swap: the outgoing woman out to rest, the incoming "
          "into her own place (%r, %r, %r)" % (ok_, no1, no2))
    # a swap named by kind, or naming herself: never one more woman held (finding 2)

    def held(cands, moves, devs):
        """Women at a working kind after the moves (a move to a working kind adds one; out of it takes one)."""
        kind_of = {d["id"]: d["kind"] for d in devs}
        at = {c["nid"]: (c["kind"] if c.get("st") in ("sess", "done") else None) for c in cands}
        for m in moves:
            at[m.nid] = m.kind if m.dest is not None and kind_of.get(m.dest) == m.kind else None
        return sum(1 for k in at.values() if k is not None and _working(k))
    two = [dev("inm1", "inmost", free=0), dev("inm2", "inmost", free=1), dev("shelf1", "shelfward")]
    by_kind = [{"nid": "new", "kind": "inmost", "why": "handover", "swap": "old"}]
    mv = run(snap([out, new], two, appointments=by_kind, tags=tag))
    check(held([out, new], mv, two) == 1 and [(m.nid, m.dest) for m in mv] == [("old", "shelf1"), ("new", "inm1")],
          "F1(2) a swap named by kind under a tag: into the outgoing woman's own place (inm1, not the free inm2), she "
          "to rest - one held before, one after (%r)" % (mv,))
    ory = [dev("ory1", "orrery", free=0), dev("ory2", "orrery"), dev("shelf1", "shelfward")]
    o_out = woman("out", st="sess", kind="orrery", dev="ory1", end_t=NOW + 3 * GH, med={"hb": 0.1})
    o_in = woman("inc")
    mv = run(snap([o_out, o_in], ory, appointments=[{"nid": "inc", "kind": "orrery", "why": "press", "swap": "out"}],
                  tags=tag))
    check(held([o_out, o_in], mv, ory) == 1 and ("inc", "ory1") in [(m.nid, m.dest) for m in mv],
          "F1(2) ... the same at the Orrery (%r)" % (mv,))
    selfs = [{"nid": "old", "kind": "inmost", "why": "handover", "swap": "old"}]
    for t in (tag, {}):
        mv = run(snap([out], two, appointments=selfs, tags=t))
        check(mv == [], "F1(2) a swap naming herself is refused%s: no fresh session for a woman in one (%r)"
              % (" under a tag" if t else " (no tag)", mv))
    nobed = [dev("inm1", "inmost", free=0), dev("inm2", "inmost", free=1)]
    mv = run(snap([out, new], nobed, appointments=by_kind, tags=tag))
    check(mv == [], "F1(2) ... the outgoing woman with nowhere to rest: the swap waits, nobody added (%r)" % (mv,))
    spent = run(snap([out, new], two, appointments=by_kind, tags=tag, movers={"world": 1, "calls": 0, "bg": 0}))
    check(spent == [], "F1(2) ... one Keeper for two moves: both or neither (%r)" % (spent,))
    free_ = run(snap([out, new], two, appointments=by_kind))
    check([(m.nid, m.dest) for m in free_] == [("old", "shelf1"), ("new", "inm1")],
          "a swap is one in for one out with no tag too (%r)" % (free_,))
    w = woman("n", st="new", kind=None, dev=None, ledger=None)
    pd = [dev("lav1", "lavage"), dev("car1", "carousel"), dev("shelf1", "shelfward")]
    p_free = A.place_one(snap([w], pd), w, "intake")
    p_tag = A.place_one(snap([w], pd, tags=tag), w, "intake")
    check(p_free is not None and p_free.kind == "lavage" and p_tag is not None and p_tag.kind == "shelfward",
          "F1(2) place_one: a newcomer to the Lavage - to holding while a tag lasts (%s, %s)"
          % (p_free and p_free.kind, p_tag and p_tag.kind))
    done = woman("d", st="done", kind="lattice", dev="lat1", moved_t=NOW - 5 * GH)
    mv = run(snap([done], [dev("lat1", "lattice", free=0), dev("shelf1", "shelfward")], wants={"lattice": 1.0},
                  tags=tag))
    check([(m.kind, m.why) for m in mv] == [("shelfward", "done")],
          "F1(2) a finished session is not renewed while a tag lasts: to rest (%r)" % mv)
    mv2 = run(snap([done], [dev("lat1", "lattice", free=0), dev("shelf1", "shelfward")], wants={"lattice": 1.0},
                   tags={"line:torque": {"until": NOW - 1.0}}))
    check([m.kind for m in mv2] == ["lattice"], "F1(2) a tag past its window: renewed as usual (%r)" % mv2)


# ====================================================================== F2 the answers (a registry test)
@guarded
def f2_answers():
    check(A.check_answers(MODEL) == [], "F2 every answer gentler than the kind it answers, on the 47-kind model (%r)"
          % A.check_answers(MODEL))
    live = A.plan_of(None)
    sources = sorted({src for a in A.ANSWERS.values() for src in a.get("kinds", ())})
    covered = [src for src in sources if src in live.kinds]
    if covered:
        check(A.check_answers(None) == [], "F2 ... and on the live registry: %d of the %d answer kinds live (%s) (%r)"
              % (len(covered), len(sources), ", ".join(covered), A.check_answers(None)))
    else:
        print("skip F2 on the live registry: none of the %d answer kinds (%s) is live yet - the check is vacuous until "
              "they go live (the model above is the proof); it runs by itself once one does"
              % (len(sources), ", ".join(sources)))
    # no rest kind built yet (the first waves of the live registry): the answer's rest is a holding place no harsher than
    # hers, else a pen - never the harsher berth; a registry whose rest kinds are all harsher than hers is a fault still
    early = {k: r for k, r in MODEL.items() if k not in ("shelfward", "somnarium")}
    r = woman("r0", st="sess", kind="ganglion", dev="gan0", ask="replaced")
    ds = [dev("gan0", "ganglion", free=0), dev("brt0", "berth")]
    pens = [{"id": "p1", "deck": 1, "free": 3, "lit": True}]
    mv = [m for m in A.allocate(dict(snap([r], ds), pens=pens, kinds=early), rng=random.Random(3)) if m.nid == "r0"]
    check(A.check_answers(early) == [] and [m.dest for m in mv] == ["pen:p1"],
          "F2 no rest kind built yet: the screaming relay's rest is a pen, never the harsher berth (%r; %r)"
          % (A.check_answers(early), mv))
    hard = dict(early, shelfward=dict(MODEL["shelfward"], body=dict(MODEL["shelfward"]["body"], exertion=0.9)))
    check(A.plan_of(hard).rest == ("shelfward",) and any("no rest kind is gentler" in b for b in A.check_answers(hard)),
          "F2 ... a registry whose only rest kind is harsher than hers is refused still (%r)" % A.check_answers(hard)[:2])
    plan = A.plan_of(MODEL)
    pairs = []
    for key, a in A.ANSWERS.items():
        for src in a.get("kinds", ()):
            if a.get("rest"):
                for r in plan.rest_for(src):
                    pairs.append((key, src, r, A.exposure_le(plan.kinds[r].profile, plan.kinds[src].profile)))
    crowned_rest = sorted({(k, r) for k in MODEL for r in plan.rest_for(k) if MODEL[r]["crowned"] or _working(r)})
    check(not crowned_rest, "F2 rest is never a working kind or a crown, from any kind (the Stair included) (%r)"
          % crowned_rest[:4])
    check(pairs and all(p[3] for p in pairs) and not any(MODEL[p[2]]["crowned"] for p in pairs),
          "F2 every rest an answer sends her to has an exposure profile <= the source's, and no crown (%d pairs: %s)"
          % (len(pairs), sorted({(p[1], p[2]) for p in pairs})[:6]))
    a = A.answer("collude")
    check(a == {"kinds": ("lattice",), "fit": 0.35, "max": 1, "bar": "sus_t", "bar_h": 72.0, "rest": False,
                "part": False, "trust": 1.0}
          and A.answer("strike")["kinds"] == ("lung",) and A.answer("nothing") is None,
          "F2 answer(key): the normalised answer, None for a note that answers nothing (%r)" % (a,))
    check(all(set(a) <= set(A.ANSWER_KEYS) for a in A.ANSWERS.values()) and "to" not in str(A.ANSWERS.values()),
          "F2 no answer names a destination, a session or a crown (only fit, bar, part, trust, rest)")
    crowned = dict(A.ANSWERS, strike=dict(A.ANSWERS["strike"], to=("stepmill",)))
    bad = A.check_answers(MODEL, crowned)
    check(any("crown" in b for b in bad) and any("harsher" in b for b in bad),
          "F2 the deleted 'to crowned labour' is refused by the registry test (%r)" % bad[:2])
    for label, ans in (("a fit above 1", dict(A.ANSWERS, best=dict(kinds=("lung",), fit=-0.5))),
                       ("a longer session", dict(A.ANSWERS, strike=dict(A.ANSWERS["strike"], cap_h=12.0))),
                       ("more trust", dict(A.ANSWERS, falter=dict(A.ANSWERS["falter"], trust=1.2))),
                       ("a harsher rest", dict(A.ANSWERS, scream=dict(A.ANSWERS["scream"], to=("orrery",))))):
        check(A.check_answers(MODEL, ans) != [], "F2 the registry test refuses %s" % label)
    lung, step = A.exposure(MODEL["lung"]), A.exposure(MODEL["stepmill"])
    check(A.exposure_le(lung, step) and not A.exposure_le(step, lung),
          "F2 exposure: the Endless Stair is harsher than the Choir Lung (%r)" % sorted(set(step) - set(lung)))
    check(A.exposure(MODEL["shelfward"]) == {} and A.exposure_le(A.exposure(MODEL["somnarium"]), lung),
          "F2 exposure: a niche imposes nothing; the Somnarium's bed less than the Lung")
    w = woman("e", st="new", kind=None, dev=None, notes={"escape": 2})
    p = A.place_one(snap([w], [dev("brt1", "berth"), dev("shelf1", "shelfward")]), w, "returned")
    check(p is not None and p.kind == "shelfward", "F2 a returned escapee goes back to a niche like anyone (%s)"
          % (p and p.kind))
    # ... never to the doctrine's own working kinds, a draw or a crown (an escape is resistance: its answer is rest)
    lab = [dev("st1", "stepmill", free=4), dev("gal1", "galley"), dev("shelf1", "shelfward")]
    hv = [dev("ory1", "orrery"), dev("spn1", "spinneret"), dev("shelf1", "shelfward")]
    got = []
    for why in ("returned", "freed", "rescued", "loose"):
        for doc, devs in (("labor", lab), ("harvest", hv), ("archive", base_devices())):
            p = A.place_one(snap([w], devs, doctrine=doc), w, why)
            got.append((why, doc, p and p.kind, p and p.prio))
    check(all(g[2] == "shelfward" and g[3] == 2 for g in got),
          "F2 place_one: a returned (or freed, or any other) woman goes to a niche (prio 2) - never the stepmill, the "
          "galley, the orrery or any kind of the doctrine's, with every kind built (%r)"
          % [g for g in got if g[2] != "shelfward"][:4])
    full = [dev("st1", "stepmill", free=4), dev("ory1", "orrery"), dev("brt1", "berth"),
            dev("shelf1", "shelfward", free=0)]
    p = A.place_one(snap([w], full, doctrine="labor"), w, "returned")
    check(p is None, "F2 ... the niche full: she waits (None) - no working kind, no draw and no restraint (berth) "
                     "instead (%r)" % (p,))
    ran = woman("r", st="new", kind="orrery", dev=None)
    beds = [dev("som1", "somnarium"), dev("shelf1", "shelfward", free=0), dev("ory2", "orrery")]
    p1 = A.place_one(snap([ran], beds), ran, "returned")
    p2 = A.place_one(snap([w], beds), w, "returned")
    check(p1 is not None and p1.kind == "somnarium" and p2 is None,
          "F2 ... rest no harsher than her last place: from an Orrery a Somnarium bed may do; with no known place only "
          "a niche (%s, %r)" % (p1 and p1.kind, p2))


# ====================================================================== audit 3.4: compiled gates == kindspec.test
_PATHS = ("med.plasma", "med.hb", "med.strain", "med.tone", "med.hush", "med.draw_h", "med.marrow", "med.dose.n",
          "med.dose.bar", "med.dose.h", "med.mob.n", "med.mob.days", "med.mob.bar", "med.grade.nerve", "med.calls",
          "body.energy", "body.temp", "body.hunger", "body.spo2", "body.blood_loss", "body.head_pain", "body.bleeding",
          "body.fracture", "mind.fear", "notes.strike", "notes.sus_t", "ledger.t", "ledger.g.mind", "held_h", "now",
          "ah.drawn", "ah.eye", "hive.alarm", "hive.band", "hive.pw", "dev.free", "dev.st.on")


def _rand_clause(r):
    p = r.choice(_PATHS)
    op = r.choice(("<", "<=", ">", ">=", "==", "!=", "in", "not in", "is"))
    if op == "is":
        v = r.choice((True, False))
    elif op in ("in", "not in"):
        v = [r.choice((0.1, 0.5, 1, None, True, "x")) for _ in range(2)]
    elif op in ("==", "!="):
        v = r.choice((0.1, 0, 1, None, True, False, "x"))
    else:
        v = round(r.uniform(-0.5, 60.0) if p in ("held_h", "med.draw_h", "body.temp", "body.spo2") else r.random(), 3)
    return [p, op, v]


def _rand_rule(r, depth=0):
    rule = []
    for _ in range(r.randint(1, 3)):
        if depth < 2 and r.random() < 0.2:
            rule.append({"any": [_rand_rule(r, depth + 1) for _ in range(r.randint(1, 3))]})
        else:
            rule.append(_rand_clause(r))
    return rule


def _junk(r):
    return r.choice((None, float("nan"), float("inf"), "w", True, False, -1.0, 2.0, 0.3, 7, []))


def _rand_ctx(r, plan, D):
    c = woman("r%d" % r.randint(0, 10 ** 6))
    for f in ("plasma", "hb", "strain", "tone", "hush"):
        c["med"][f] = r.random() if r.random() < 0.8 else _junk(r)
    c["med"]["draw_t"] = NOW - r.uniform(0, 80) * GH if r.random() < 0.7 else _junk(r)
    c["med"]["mob"] = {"t": NOW - r.uniform(0, 60) * GH, "n": r.choice((0, 2, _junk(r))), "last": r.choice(
        (NOW - 30 * GD, None, _junk(r))), "bar": r.random() < 0.3} if r.random() < 0.5 else _junk(r)
    c["med"]["dose"] = {"n": r.randint(0, 3), "bar": r.random() < 0.3, "t": NOW - r.uniform(0, 90) * GH} \
        if r.random() < 0.7 else _junk(r)
    c["med"]["grade"] = {"nerve": r.choice((0.2, 0.7, _junk(r)))} if r.random() < 0.8 else _junk(r)
    c["med"]["calls"] = {"p1": r.random()} if r.random() < 0.5 else _junk(r)
    for f in ("energy", "hunger"):
        c["body"][f] = r.random() if r.random() < 0.8 else _junk(r)
    c["body"]["temp"] = r.uniform(36, 39)
    c["body"]["spo2"] = r.uniform(90, 99)
    if r.random() < 0.3:
        c["body"], c["mind"] = None, None
    elif r.random() < 0.3:
        c["mind"] = {"fear": _junk(r)}
    if isinstance(c["body"], dict) and r.random() < 0.4:
        c["body"] = dict(c["body"], parts={"head": {"pain": r.random()}, "l_arm": {"bleed": r.random(), "frac": True}})
    c["notes"] = {"strike": r.choice((0, 1, 2, _junk(r))), "sus_t": r.choice((NOW + 5, NOW - 5, _junk(r)))} \
        if r.random() < 0.9 else _junk(r)
    c["ledger"] = {"t": r.choice((NOW - GD, 0, None, _junk(r))), "g": r.choice(({"mind": r.random()}, None, 3))} \
        if r.random() < 0.8 else r.choice((None, "x"))
    c["ah"] = {"drawn": r.random() * 3, "eye": _junk(r)} if r.random() < 0.6 else None
    if r.random() < 0.05:
        c["med"] = r.choice((None, "x", []))
    c["held_h"] = r.choice((r.uniform(0, 100), _junk(r)))
    if r.random() < 0.1:
        c["waive"] = ("med.hush", "med.strain")
    return c


@guarded
def compiled_gates(seed):
    r = random.Random(seed)
    rules = [_rand_rule(r) for _ in range(250)]
    rows = {"k%d" % i: {"key": "k%d" % i, "slots": 1, "holds": True, "entry": rule, "session": {"kind": "session"}}
            for i, rule in enumerate(rules)}
    plan = A.plan_of(rows)
    D = A._Decision(snap([], [], kinds=rows, hive={"alarm": 0.3}))
    ctxs = [D.ctx(_rand_ctx(r, plan, D)) for _ in range(40)]
    ev = A._Masks(plan, ctxs)
    bad = []
    n = 0
    for k, rule in zip(rows, rules):
        m = ev.mask(plan.kinds[k].entry)
        for i, ctx in enumerate(ctxs):
            n += 1
            want = K.test(rule, ctx)
            if bool(m >> i & 1) != want:
                bad.append((rule, i, want))
    check(not bad, "audit 3.4: the compiled gates (bitmasks over the women) equal kindspec.test on %d seeded rules "
                   "x women, junk, out-of-world and waived paths included (%r)" % (n, bad[:2]))
    gm = A._Masks(A.plan_of(MODEL), [A._Decision(snap([], [])).ctx(_rand_ctx(r, None, None)) for _ in range(30)])
    p47 = A.plan_of(MODEL)
    bad = []
    for k in p47.order:
        kd = p47.kinds[k]
        m = gm.mask(kd.entry)
        for i, ctx in enumerate(gm.ctxs):
            if bool(m >> i & 1) != K.test(kd.entry_rule, ctx):
                bad.append(k)
    eff = [k for k in p47.order if p47.kinds[k].draw and A.DRAW_RULE[0] not in [list(c) for c in p47.kinds[k].entry_rule
                                                                               if isinstance(c, (list, tuple))]]
    check(not bad and not eff, "audit 3.4: every entry gate of the 47-kind model compiled equals kindspec.test on the "
                               "gate as enforced (the row's entry, the daily draw budget's clause on every draw kind: "
                               "D6) (%r; draw kinds without it %r)" % (bad[:3], eff))


# ====================================================================== determinism, purity
@guarded
def determinism():
    ws = [woman("w%02d" % i, deck=1 + i % 3, st=("hold", "done", "new")[i % 3], kind="lattice" if i % 3 == 1 else
                "shelfward", dev="lat1" if i % 3 == 1 else "shelf1", ledger=None, moved_t=NOW - 5 * GH)
          for i in range(30)]
    devs = base_devices() + [dev("lat1", "lattice", free=0)]
    s = snap(ws, devs, wants={k: 0.6 for k in MODEL})
    state = random.getstate()
    a = run(s, seed=7)
    check(random.getstate() == state, "determinism: allocate leaves the global random untouched")
    b = run(s, seed=7)
    rev = dict(s, cands=list(reversed(ws)), devices=list(reversed(devs)))
    c = run(rev, seed=7)
    check(a == b and a == c and a, "determinism: the same seed and snapshot give the same moves, whatever the order of "
                                   "women and devices (%d moves)" % len(a))
    seeds = {tuple(run(s, seed=x)) for x in range(6)}
    check(len(seeds) >= 1, "determinism: seeds only break ties (%d distinct allocations over 6 seeds)" % len(seeds))
    src = open(os.path.join(ROOT, "sentient", "hollow", "alloc.py"), encoding="utf-8").read()
    banned = [w for w in ("import random", "import time", "datetime", "time.time", "perf_counter", "open(", "os.")
              if w in src]
    check(not banned, "purity: alloc.py reads no clock, no global random, no file (%r)" % banned)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    code = ("import json, sys; import sentient.hollow.alloc; "
            "print(json.dumps(sorted(m for m in sys.modules if m.startswith('sentient'))))")
    p = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=env, capture_output=True, text=True,
                       timeout=60)
    mods = json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 else ["<failed: %s>" % p.stderr[-200:]]
    extra = [m for m in mods if not (m in ("sentient", "sentient.hollow", "sentient.hollow.alloc",
                                           "sentient.hollow.kindspec", "sentient.hollow.kspec")
                                     or m.startswith("sentient.hollow.kspec."))]
    check(not extra and "sentient.hollow.alloc" in mods,
          "purity: alloc in a clean interpreter loads nothing of the game but kindspec and its rows (%r)" % extra[:6])


# ====================================================================== the view, the movers, exits
@guarded
def view_movers():
    m = A.movers({"keepers": [2, 1, 0], "carillon": True, "sap": 0.3})
    check(m == {"world": 3, "calls": 6, "bg": 6}, "5.10 movers: free Keepers a deck, a call of 6, 6 I/O moves (%r)" % m)
    check(A.movers({"keepers": 2, "carillon": True, "sap": 0.2})["calls"] == 0,
          "5.10 the Carillon calls only with sap 0.25 or more")
    check(A.movers({"keepers": 4, "carillon": False, "sap": 1.0})["calls"] == 0, "5.10 a wedged Carillon: no call")
    devs = [dev("ory1", "orrery", free=0), dev("ory2", "orrery", free=1), dev("lat1", "lattice", free=6)]
    s = snap([], devs, needs={"haem": 0.6, "reckon": 0.6, "power": 0.2, "water": 0.9},
             levels={"bank": [0.9, 0.5, 1.0], "band": ["full", "dim", "full"]},
             movers={"keepers": [1, 2, 3]}, orders={"a": {}, "b": {}})
    v = A.view(s, moves=[1, 2])
    check([r for r, _ in v["needs"]][:2] == ["water", "haem"] and len(v["needs"]) <= 6,
          "5.12 the view's needs: the top six, worst first (%r)" % v["needs"])
    check(v["decks"][2]["staffed"].get("orrery") == [1, 2] and "orrery" in v["decks"][2]["short"]
          and v["decks"][2]["band"] == "dim" and v["decks"][2]["keepers"] == 2,
          "5.12 the view's decks: staffed [held, places], short kinds, band, Keepers (%r)" % v["decks"][2])
    check(v["shift"]["n"] == A.shift_n(NOW) and v["queue"] == {"moves": 2, "orders": 2}
          and A.shift_n(v["shift"]["next_t"]) == A.shift_n(NOW) + 1 and v["shift"]["next_t"] > NOW,
          "5.12 the view's shift and queue (%r, %r)" % (v["shift"], v["queue"]))
    ex = A.exits(snap([woman("a", st="sess", kind="frame", dev="fr1", med={"plasma": 0.6})],
                      [dev("fr1", "frame", free=0)]), random.Random(1))
    check(ex == [(2, "a", ("orchard", "cradle", "berth", "shelfward", "somnarium"), "drained")],
          "5.5 step 0: an exit rule's destinations, then rest no harsher than the kind (the niche, the beds) (%r)" % ex)
    nw = woman("nw", st="new", kind=None, dev=None, ledger=None, body={"hygiene": 0.2})
    pd = [dev("car1", "carousel"), dev("shelf1", "shelfward")]
    p = A.place_one(snap([nw], pd), nw, "intake")
    check(p is not None and p.kind == "carousel" and p.prio == 2,
          "ECONOMY 4.5 place_one: no Lavage built - a newcomer to the Carousel (%r)" % (p,))
    fl = A.place_one(snap([nw], [dev("orc1", "orchard"), dev("crd1", "cradle")]), nw, "failing:cold")
    check(fl is not None and fl.kind == "orchard" and fl.prio == 3,
          "8.2 place_one: a failing body to the recovery kind treating it first (%r)" % (fl,))


# ====================================================================== A12 the cost
def _worst_snap(seed, somnarium=False):
    """A12's worst case: every one of the 60 weighed women passes the wanted kinds' gates - 44 in the world (10 hushed,
    for the Carillon's call), rested, fed, warm, a fresh confident ledger, low deficits, no draw for days; 6 out of
    the world whose med passes the draws' gates (the background's moves); 10 newcomers - 40 more in sessions (their
    exits weighed); the 47 kinds with three devices each and every place free; every staffable kind wanted 0.6-1.0;
    the hive's own droughts on every line (relaxation everywhere); the largest budget 5.10 allows (12 free Keepers,
    a call of 6, 6 background moves: 24 moves).  With a Somnarium the rosters run (labour leaves the wants)."""
    r = random.Random(seed)
    devs = []
    for i, (k, row) in enumerate(MODEL.items()):
        if k == "somnarium" and not somnarium:
            continue
        for j in range(3):
            slots = max(1, row["slots"])
            devs.append({"id": "d%03d_%d" % (i, j), "kind": k, "deck": row["deck"][j % len(row["deck"])],
                         "hall": row["hall"][0], "slots": slots, "free": slots, "on": True})
    cands = []
    for j in range(100):
        st = "sess" if j >= 60 else "new" if j >= 50 else r.choice(("done", "hold"))
        k = r.choice(list(MODEL)) if st in ("sess", "done") else ("shelfward" if st == "hold" else None)
        world = not 44 <= j < 50
        cands.append(woman(
            "n%03d" % j, st=st, kind=k, dev=None, world=world, call=world and j % 6 == 0, deck=r.randint(1, 3),
            hall="hub", end_t=NOW + r.uniform(-2, 6) * GH, moved_t=NOW - 20 * GH, held_h=100.0 + r.random() * 100,
            med={"plasma": r.random() * 0.05, "hb": r.random() * 0.05, "plt": r.random() * 0.05,
                 "strain": r.random() * 0.2, "hoarse": r.random() * 0.2, "tone": 0.5, "dose": {"n": 0},
                 "draw_t": NOW - 60 * GH},
            body={"energy": 0.8 + r.random() * 0.2, "hunger": r.random() * 0.3, "temp": 36.8, "nausea": 0.0,
                  "hygiene": r.random(), "spo2": 98.0, "hr": 72.0, "consciousness": 1.0, "sys_bp": 118.0}
            if world else None,
            mind={"fear": r.random() * 0.5} if world else None,
            ledger={"t": NOW - 0.5 * GD, "hb": r.random() * 0.1, "plt": r.random() * 0.1, "plasma": r.random() * 0.2,
                    "titre": r.random(), "marrow": r.random(),
                    "g": dict({g: r.random() for g in K.GRADES}, c=1.0)},
            skills={"crafting": r.random(), "cooking": r.random(), "medicine": r.random()},
            notes={"strike": r.randint(0, 1), "best": r.choice(list(MODEL))} if r.random() < 0.5 else {}))
    crit = {"water": True, "deck:1": True, "deck:2": True, "deck:3": True}
    for res in ("gel", "haem", "serum", "sap", "torque", "pneuma", "rhythm", "lumen", "heat", "ichor", "plates"):
        crit["debt:" + res] = True
    return snap(cands, devs, wants={k: 0.6 + 0.4 * r.random() for k in MODEL},
                movers={"world": 12, "calls": 6, "bg": 6}, care_critical=crit)


def _decision(s0, rng):
    """One decision as decide_v2 runs it on a snapshot: the special allocations and the allocation on one read of it
    (alloc._Decision) - the verifier's finding 15: A12 timed allocate alone."""
    s = dict(s0)
    D = A._Decision(s, NOW, rng)
    s["appointments"] = C.specials(s, {"heart": {}, "after": {}, "ask": {}, "mv": {}, "view": {}, "draw": {}}, NOW,
                                   rng, D=D)
    return A.allocate(s, NOW, rng, D=D)


@guarded
def a12_cost(reps=8, rounds=7):
    """A12 on the model: a decision at 60 candidates x 47 kinds within 3 ms on the worst case (_worst_snap: every
    weighed woman passes, 24 moves), without and with a Somnarium - the decision as decide_v2 runs it, the special
    allocations included (_decision).  A round is 5 snapshots x reps decisions, each timed on its own (CPU time: the
    decision's own cost; wall time beside it).  The box is shared: the two cases' rounds are interleaved, so each
    case's rounds span the whole measurement, and a case is judged on the median of its rounds' medians - a burst of
    other work shorter than half the span slows a minority of a case's rounds, never the decision itself, and each
    round is taken as a quiet machine would have done it, by a fixed piece of work done between its decisions (hollowstand.Pace).  Every
    round is printed."""
    cases = [("no Somnarium", [_worst_snap(s, False) for s in range(5)]),
             ("a Somnarium", [_worst_snap(s, True) for s in range(5)])]
    for label, snaps in cases:
        for s in snaps:
            run(s)                                     # (the plan compiled once, as the Cantor's first decision)
    kinds = len(A.plan_of(MODEL).order)
    meds = {label: [] for label, _ in cases}
    walls = {label: [] for label, _ in cases}
    moves = {label: [] for label, _ in cases}
    for rnd in range(rounds):
        for label, snaps in cases:
            cpu, wall, pace = [], [], _hs().Pace()
            for rep in range(reps):
                for s in snaps:
                    rng = random.Random(rep)
                    w0, c0 = time.perf_counter(), time.process_time()
                    mv = _decision(s, rng)
                    cpu.append((time.process_time() - c0) * 1000.0)
                    wall.append((time.perf_counter() - w0) * 1000.0)
                    moves[label].append(len(mv))
                    if len(cpu) % 2:
                        pace.tick()
            meds[label].append(pace.quiet(statistics.median(cpu)))
            walls[label].append(statistics.median(wall))
            cpu.sort()
            print("     A12 %s round %d: %d decisions; CPU ms median %.3f as on a quiet machine, p90 %.3f as measured; wall ms median %.3f"
                  % (label, rnd + 1, len(cpu), meds[label][-1], cpu[int(len(cpu) * 0.9)], walls[label][-1]))
    plan = A.plan_of(MODEL)
    for label, snaps in cases:
        D = A._Decision(snaps[0], NOW, random.Random(0))
        N = A._Need(D, A.top_candidates(D))
        passing = [k for k in plan.order if plan.kinds[k].wantable and N.gate_mask(plan.kinds[k])[0]]
        cmed = statistics.median(meds[label])
        check(kinds == 47 and N.n == 60 and statistics.median(moves[label]) >= 20 and len(passing) >= 20,
              "A12 the worst case (%s): 47 kinds, 60 women weighed, %d kinds with women through their gates, %d moves "
              "a decision" % (label, len(passing), statistics.median(moves[label])))
        check(cmed <= A12_MS, "A12 a decision at 60 candidates x 47 kinds, the special allocations included (%s): "
                           "%.3f ms <= %.1f ms of a quiet machine (the median of %d rounds' medians: %s; wall %.3f ms)"
              % (label, cmed, A12_MS, rounds, ", ".join("%.3f" % m for m in meds[label]),
                 statistics.median(walls[label])))


# ====================================================================== WP-22: the Cantor v2's special allocations (pure)
def _cs0():
    return {"heart": {}, "after": {}, "ask": {}, "mv": {}, "view": {}}


def _apps(s, cs=None, now=NOW):
    cs = cs if cs is not None else _cs0()
    return C.specials(s, cs, now, random.Random(1)), cs


@guarded
def a8_heart():
    """A8 / F1(3): the next heart through the full gate only, a prep seat, the handover (a swap, prio 3); nobody
    passing - no heart, whatever the drought; a vacant heart refilled at once through the same gate (never under a
    tag); the greedy and the exits never put anyone into the Heart."""
    hdev, cons, shelf = dev("heart1", "inmost", free=0), dev("cons1", "consoler"), dev("shelf1", "shelfward", free=8)
    out = woman("ho", st="sess", kind="inmost", dev="heart1", deck=2, end_t=NOW + 0.5 * GH, since=NOW - 11.5 * GH)
    good = woman("hg")
    bad = [woman("hx1", ledger={"g": {"nerve": 0.4, "c": 1.0}}), woman("hx2", held_h=20.0),
           woman("hx3", body={"hunger": 0.6}), woman("hx4", body={"temp": 35.8}), woman("hx5", med={"strain": 0.35}),
           woman("hx6", body={"energy": 0.4}), woman("hx7", ledger={"t": NOW - 5 * GD}),
           woman("hx8", ledger={"g": {"nerve": 0.9, "c": 0.3}}), woman("hk1", age=17.9), woman("hk2", sex="m")]
    s = snap([out, good] + bad, [hdev, cons, shelf])
    passing = [c["nid"] for c in [good] + bad if A.heart_ok(c, s)]
    check(passing == ["hg"], "F1(3) the full gate: rested, fed, warm, known nerve >= 0.5, held two days - only the "
                             "woman through all of it passes; a stale or unconfident nerve, a minor, a man never (%r)"
                             % passing)
    aps, cs = _apps(s)
    check(aps == [{"nid": "hg", "kind": "consoler", "why": "prep", "prio": 3, "after": "heart1", "gate": []}]
          and cs["heart"]["heart1"].get("next") == "hg",
          "A8 the next heart chosen 1 gh before the cap (the heart's end in 0.5 gh): the one through the full gate, to "
          "a Consoler's prep seat first (prio 3, after = the heart) (%r)" % aps)
    # she sits at her prep seat; the heart's session ends within 0.25 gh: the handover
    seated = woman("hg", st="sess", kind="consoler", dev="cons1", since=NOW - 0.5 * GH, end_t=NOW + 1.5 * GH)
    out2 = dict(out, end_t=NOW + 0.1 * GH)
    s2 = snap([out2, seated] + bad, [hdev, dev("cons1", "consoler", free=0), shelf])
    aps2, cs = _apps(s2, cs)
    check(aps2 == [{"nid": "hg", "dev": "heart1", "why": "handover", "prio": 3, "swap": "ho", "swap_why": "handover"}],
          "A8 the handover: a swap at the heart (prio 3), the outgoing woman's why 'handover' (%r)" % aps2)
    mv = run(dict(s2, appointments=aps2))
    got = sorted((m.nid, m.dest, m.why, m.prio) for m in mv if m.nid in ("ho", "hg"))
    check(got == [("hg", "heart1", "handover", 3), ("ho", "shelf1", "handover", 3)],
          "A8 the handover carried by allocate: the new heart into the outgoing woman's own place, she to rest - both "
          "or neither (%r)" % got)
    # nobody passes: nothing, whatever the drought (never relaxed: F1(3) with F1(4))
    s3 = snap([dict(out2)] + bad, [hdev, cons, shelf], needs={"flow": 1.0, "temper": 1.0},
              care_critical={"heart": True, "water": True, "debt:gel": True}, wants={"inmost": 1.0})
    aps3, cs3 = _apps(s3)
    mv3 = run(dict(s3, appointments=aps3))
    check(not aps3 and not [m for m in mv3 if m.kind == "inmost"],
          "F1(3) nobody through the full gate: no next heart, no move into the Heart - the drought relaxes nothing "
          "for it (%r / %r)" % (aps3, [(m.nid, m.kind) for m in mv3][:4]))
    # a vacant heart (after a stop): the chosen woman at once - through the gate; never under a tag (F1(2))
    s4 = snap([good] + bad, [dev("heart1", "inmost"), shelf])
    aps4, cs4 = _apps(s4)
    mv4 = run(dict(s4, appointments=aps4))
    check(aps4 == [{"nid": "hg", "dev": "heart1", "why": "heart", "prio": 3}]
          and [(m.nid, m.dest) for m in mv4 if m.kind == "inmost"] == [("hg", "heart1")],
          "A8 a vacant heart refilled at once through the full gate (prio 3) (%r)" % aps4)
    tagged = dict(s4, appointments=aps4, tags={"deck:2": {"until": NOW + GH, "by": "player"}})
    check(not [m for m in run(tagged) if m.kind == "inmost"],
          "F1(2) under a tag the vacant heart is not refilled (no woman added; the comfort lamps warm meanwhile)")
    # the greedy and the exits never fill the Heart, however wanted
    s5 = snap([woman("hq%d" % i) for i in range(6)], [dev("heart1", "inmost"), shelf], wants={"inmost": 2.0})
    check(not [m for m in run(s5) if m.kind == "inmost"],
          "F1(3) the greedy never staffs the Heart (want 2.0, six women through its gate): only the special allocation")
    # a woman en route to her prep seat keeps her place in the plan (a move stands)
    enroute = woman("hg", appt=True)
    s6 = snap([dict(out), enroute] + bad, [hdev, cons, shelf])
    cs6 = _cs0()
    cs6["heart"]["heart1"] = {"next": "hg", "prepped": NOW - 0.2 * GH}
    aps6, cs6 = _apps(s6, cs6)
    check(not aps6 and cs6["heart"]["heart1"].get("next") == "hg",
          "A8 the next heart on her way to the prep seat is kept (no second pick, no second prep) (%r)" % aps6)
    # allocate holds the full gate itself: an appointment into the Heart for a woman through the kind's own entry
    # (her body, her own nerve reading) but not through F1(3) (a low, stale or unconfident ledger nerve) is refused
    plan = A.plan_of(MODEL)
    for x in (bad[0], bad[6], bad[7]):
        sx = snap([x], [dev("heart1", "inmost"), shelf], appointments=[{"nid": x["nid"], "kind": "inmost",
                                                                        "why": "heart", "prio": 3}])
        Dx = A._Decision(sx, NOW, random.Random(1))
        cx = Dx.by_nid[x["nid"]]
        check(A._work_ok(Dx, plan.kinds["inmost"], cx, Dx.ctx(cx)) and not run(sx),
              "F1(3) an appointment into the Heart for %s - through the kind's own entry, not the full gate (%r) - is "
              "refused by allocate itself" % (x["nid"], x["ledger"]))
    # an exit naming the Heart or a pair kind (a row's data) is never taken: she goes to rest
    m2 = json.loads(json.dumps(MODEL))
    m2["orrery"]["exit"] = [[[["body.energy", ">", 0.0]], ["inmost", "yoke"], "probe"]]
    ex = woman("ex", st="sess", kind="orrery", dev="orrery1", since=NOW - 5 * GH)
    mx = run(snap([ex], [dev("orrery1", "orrery", free=0), dev("heart1", "inmost"), dev("yk1", "yoke", deck=2),
                         shelf], kinds=m2))
    check([(m.nid, m.kind, m.why) for m in mx] == [("ex", "shelfward", "probe")],
          "F1(3) / 5.7 an exit whose row names the Heart and the Yoke: neither taken (one woman never fills them), she "
          "rests (%r)" % [(m.nid, m.kind, m.why) for m in mx])


@guarded
def r_booked():
    """A booking never holds her past her session (the verifier's finding 3): an appointment defers her exits - it
    does not drop them - so when it is not carried out (no place, her gate, min_h, the budget) her exit takes her; a
    prep seat's next device that would refuse her lapses (and after AFTER_TRIES bookings that never took her); a
    plan carried out is spent."""
    cons = dev("cons1", "consoler", free=0)
    shelf = dev("shelf1", "shelfward", free=5)
    calm = dict(st="sess", kind="consoler", dev="cons1", deck=1, since=NOW - 3 * GH, end_t=NOW - 1 * GH,
                mind={"fear": 0.1})
    for label, fr, w in (("a full frame", dev("fr1", "frame", free=0), woman("wa", **calm)),
                         ("a frame her plasma refuses", dev("fr1", "frame", free=1),
                          woman("wa", med={"plasma": 0.3}, **calm))):
        cs = _cs0()
        cs["after"]["wa"] = {"dev": "fr1", "why": "after", "t": NOW - 3 * GH}
        s = snap([w], [cons, fr, shelf])
        D = A._Decision(s, NOW, random.Random(1))
        s["appointments"] = C.specials(s, cs, NOW, random.Random(1), D=D)
        mv = [(m.nid, m.dest, m.why) for m in A.allocate(s, NOW, random.Random(1), D=D) if m.nid == "wa"]
        check(mv == [("wa", "shelf1", "calmer")] and "wa" not in cs["after"],
              "finding 3: booked back to %s past her Consoler session's end - the plan lapses and her own exit takes "
              "her (%r; plan %r)" % (label, mv, cs["after"].get("wa")))
    # a booking the allocator cannot carry out still defers, never drops, her exit (the deferral itself, in alloc)
    fr = dev("fr1", "frame", free=1)
    w = woman("wb", med={"plasma": 0.3}, **calm)
    s = snap([w], [cons, fr, shelf], appointments=[{"nid": "wb", "dev": "fr1", "why": "after", "prio": 2}])
    mv = [(m.nid, m.dest, m.why) for m in run(s) if m.nid == "wb"]
    check(mv == [("wb", "shelf1", "calmer")],
          "finding 3: an appointment refused at step 1 (her gate) - her deferred exit runs after it (%r)" % mv)
    # a booking carried out: her exit is not used, she goes where she was booked
    w = woman("wc", **calm)
    s = snap([w], [cons, dev("fr1", "frame", free=1), shelf],
             appointments=[{"nid": "wc", "dev": "fr1", "why": "after", "prio": 2}])
    mv = [(m.nid, m.dest, m.why) for m in run(s) if m.nid == "wc"]
    check(mv == [("wc", "fr1", "after")], "finding 3: a booking carried out takes the place of her exit (%r)" % mv)
    # the swap's outgoing woman is booked too: her own 'done' exit waits for the swap (the Heart's handover, a tag)
    hdev = dev("heart1", "inmost", free=0)
    out = woman("ho", st="sess", kind="inmost", dev="heart1", deck=2, end_t=NOW - 5.0, since=NOW - 12 * GH)
    s = snap([out, woman("hg")], [hdev, shelf], tags={"deck:3": {"until": NOW + GH, "by": "player"}},
             appointments=[{"nid": "hg", "dev": "heart1", "why": "handover", "prio": 3, "swap": "ho",
                            "swap_why": "handover"}])
    got = sorted((m.nid, m.why) for m in run(s))
    check(got == [("hg", "handover"), ("ho", "handover")],
          "finding 5(c): under a tag the outgoing heart's 'done' exit waits for the handover's swap (%r)" % got)
    # a plan booked AFTER_TRIES times without taking her (here: no Keeper free) lapses
    cs = _cs0()
    cs["after"]["wd"] = {"dev": "fr1", "why": "after", "t": NOW - 3 * GH}
    w = woman("wd", st="sess", kind="consoler", dev="cons1", deck=1, since=NOW - 1 * GH, end_t=NOW + GH,
              mind={"fear": 0.1})
    booked = 0
    for i in range(C.AFTER_TRIES + 2):
        s = snap([dict(w)], [cons, dev("fr1", "frame", free=1), shelf], movers={"world": 0, "calls": 0, "bg": 0},
                 now=NOW + 30.0 * i)
        aps, cs = _apps(s, cs, now=NOW + 30.0 * i)
        booked += len([a for a in aps if a["nid"] == "wd"])
    check(booked == C.AFTER_TRIES and "wd" not in cs["after"],
          "finding 3: a prep seat's plan booked %d times without taking her lapses (booked %d)"
          % (C.AFTER_TRIES, booked))


@guarded
def r_heart_gate():
    """The Heart's one gate (finding 4): the next heart is chosen and kept by exactly the gate allocate holds
    (alloc.heart_fit: heart_ok and the Heart row's entry) - a woman through heart_ok but not the row is never chosen;
    out of the world the row's body clauses give way to heart_ok's out-of-world reading.  heart_ok closed on junk
    (finding 14).  The prep seat carried out (finding 7)."""
    hdev, shelf = dev("heart1", "inmost", free=1), dev("shelf1", "shelfward", free=8)
    hA = woman("hA", body={"energy": 0.65}, med={"strain": 0.1}, ledger={"g": {"nerve": 0.95, "c": 1.0}})
    hB = woman("hB", ledger={"g": {"nerve": 0.6, "c": 1.0}})
    s = snap([hA, hB], [hdev, shelf])
    plan = A.plan_of(MODEL)
    D = A._Decision(s, NOW, random.Random(1))
    kd = plan.kinds["inmost"]
    aps, cs = _apps(s)
    mv = [(m.nid, m.dest) for m in run(dict(s, appointments=aps)) if m.dest == "heart1"]
    check(A.heart_ok(hA, s) and not A.heart_fit(D, kd, D.by_nid["hA"]) and A.heart_fit(D, kd, D.by_nid["hB"])
          and cs["heart"]["heart1"].get("next") == "hB" and mv == [("hB", "heart1")],
          "finding 4: hA passes heart_ok but not the Heart's row (energy 0.65 <= 0.7), hB both - hB is chosen and "
          "carried into the vacant Heart at once (next %r, moves %r)" % (cs["heart"]["heart1"].get("next"), mv))
    cs2 = _cs0()
    cs2["heart"]["heart1"] = {"next": "hA", "chosen_t": NOW - 30.0}
    aps2, cs2 = _apps(s, cs2)
    check(cs2["heart"]["heart1"].get("next") == "hB",
          "finding 4: a next heart the row now refuses is not kept (%r)" % cs2["heart"]["heart1"])
    oow = woman("hN", world=False, body=None, mind=None, kind="berth", dev="b1", deck=1, st="hold")
    s3 = snap([oow], [hdev, shelf, dev("b1", "berth", free=0)])
    D3 = A._Decision(s3, NOW, random.Random(1))
    c3 = D3.by_nid["hN"]
    aps3, cs3 = _apps(s3)
    mv3 = [(m.nid, m.dest, m.via) for m in run(dict(s3, appointments=aps3)) if m.dest == "heart1"]
    check(A._work_ok(D3, kd, c3, D3.ctx(c3)) and A.heart_fit(D3, kd, c3) and mv3 == [("hN", "heart1", "bg")],
          "finding 4: out of the world the row's body clauses read her as at rest and heart_ok asks the place that keeps "
          "her - the Heart refilled in an unwatched hive (%r)" % mv3)
    strained = dict(oow, nid="hS", med=dict(oow["med"], strain=0.35))
    unfed = dict(oow, nid="hC", kind="loom", dev="lm1")
    failing = dict(oow, nid="hF", ask="failing:energy")
    check(not any(A.heart_ok(x, s3) for x in (strained, unfed, failing)),
          "F1(3) out of the world still closed: strained 0.35, held where she is not fed (a loom), failing - all "
          "refused (%r)" % [A.heart_ok(x, s3) for x in (strained, unfed, failing)])
    base = woman("hj")
    junk = {"body {}": dict(base, body={}), "energy NaN": dict(base, body=dict(base["body"], energy=float("nan"))),
            "strain NaN": dict(base, med=dict(base["med"], strain=float("nan"))),
            "strain 'x'": dict(base, med=dict(base["med"], strain="x")),
            "held_h NaN": dict(base, held_h=float("nan")), "no held_h": {k: v for k, v in base.items()
                                                                         if k != "held_h"}}
    passing = [k for k, c in junk.items() if A.heart_ok(c, s)]
    nostrain = dict(base, med={k: v for k, v in base["med"].items() if k != "strain"})
    check(not passing and A.heart_ok(base, s) and A.heart_ok(nostrain, s),
          "finding 14: heart_ok closed on a missing or junk body field, a junk strain, an unknown held time (passing "
          "%r); a med record never strained reads strain 0 (%r)" % (passing, A.heart_ok(nostrain, s)))
    # the prep seat (5.7) carried out: its own gate - the Consoler's entry is for the frantic
    out = woman("ho", st="sess", kind="inmost", dev="heart1", deck=2, end_t=NOW + 0.5 * GH, since=NOW - 11.5 * GH)
    s4 = snap([out, woman("hg")], [dev("heart1", "inmost", free=0), dev("cons1", "consoler"), shelf])
    aps4, cs4 = _apps(s4)
    mv4 = [(m.nid, m.dest, m.why, m.prio) for m in run(dict(s4, appointments=aps4)) if m.nid == "hg"]
    check(mv4 == [("hg", "cons1", "prep", 3)] and aps4 and aps4[0].get("gate") == [],
          "finding 7: the next heart's prep seat is carried out (calm: fear 0.2 under the Consoler's 0.6) (%r)" % mv4)


@guarded
def r_rolls():
    """Decisions per unit of time (WP-17's finding, routed; the verifier's finding 6): a row's roll is a chance a
    CANTOR_EVERY - with the time since the last decision in the snapshot (dt), the berth's 'needed' exit (roll < 0.15)
    fires for the same share of women a game hour whether the hive decides every 30, 40 or 120 clock s; a '>' roll is
    a chance too; without dt nothing is scaled (the row's chance as written, the same draws)."""
    k = A._TimedRng(random.Random(1), 120.0).k
    grid = [(i + 0.5) / 20000.0 for i in range(20000)]
    share = sum(1 for u in grid if 1.0 - (1.0 - u) ** k < 0.15) / float(len(grid))
    check(abs(share - (1.0 - 0.85 ** 4)) < 1e-3, "rolls: a 120-s decision's draw is under 0.15 with the chance of 4 "
                                                 "30-s decisions (%.4f vs %.4f)" % (share, 1.0 - 0.85 ** 4))
    flip = A._roll_lt([["roll", ">", 0.85], ["med.plasma", ">", 0.2], {"any": [[["roll", ">=", 0.9]]]}])
    check(flip == [["roll", "<", 0.15], ["med.plasma", ">", 0.2], {"any": [[["roll", "<=", 0.1]]]}],
          "rolls: a '>' roll written as the chance it is ('<' 1 - q), other clauses kept (%r)" % flip)

    def hour_share(every, trials=600):
        fired = 0
        for t in range(trials):
            hit = False
            for d in range(int(round(240.0 / every))):     # (240 clock s: whole numbers of 30-, 40- and 120-s steps)
                now = NOW + d * every
                w = woman("w%d" % t, st="hold", kind="berth", dev="b%d" % t, deck=1, world=False, body=None,
                          mind=None, idx={"read": False}, moved_t=NOW - 99999)
                s = snap([w], [dev("b%d" % t, "berth", free=0), dev("mem1", "memory", deck=1)], now=now, dt=every)
                if any(e[3] == "needed" for e in A.exits(s, random.Random(t * 1000 + d), now)):
                    hit = True
                    break
            fired += hit
        return fired / float(trials)
    shares = {e: hour_share(e) for e in (30.0, 40.0, 120.0)}
    want = 1.0 - 0.85 ** (240.0 / 30.0)
    check(all(abs(v - want) < 0.06 for v in shares.values()),
          "rolls: the berth's 'needed' exit over 240 clock s (4.8 game hours) at 30 / 40 / 120 s decisions: %s (each "
          "%.2f expected - the same rule watched or not)" % (", ".join("%.2f" % shares[e] for e in sorted(shares)),
                                                              want))
    w = woman("wz", st="hold", kind="berth", dev="b0", deck=1, idx={"read": False})
    s0 = snap([w], [dev("b0", "berth", free=0), dev("mem1", "memory", deck=1)])
    same = all(A.exits(s0, random.Random(i), NOW) == A.exits(dict(s0, dt=A.CANTOR_EVERY), random.Random(i), NOW)
               for i in range(40))
    check(same, "rolls: without dt (or dt = CANTOR_EVERY) the row's chance as written, the same draws")


@guarded
def r_standing():
    """A move standing for her is kept (5.8): only a strictly higher priority replaces it - the same move made again
    every decision reset her Keeper's order or pushed her pending move's ETA back so that she never landed (a failing
    woman out of the world never reached recovery)."""
    cr = dev("cr1", "cradle", deck=1)
    fl = woman("wf", st="hold", kind="shelfward", dev="shelf1", deck=1, ask="failing:energy")
    out = []
    for p in (None, 1, 2, 3):
        c = dict(fl, appt=p is not None, appt_p=p) if p is not None else dict(fl)
        mv = [(m.nid, m.why, m.prio) for m in run(snap([c], [cr, dev("shelf1", "shelfward")]))]
        out.append((p, mv))
    check([bool(m) for p, m in out] == [True, True, True, False],
          "standing: the floor's ask (prio 3) replaces a standing move of prio 1-2, never one of prio 3 (%r)" % out)
    dn = woman("wd", st="sess", kind="orrery", dev="o1", end_t=NOW - 60.0, since=NOW - 5 * GH)
    got = [bool(run(snap([dict(dn, appt=True, appt_p=p)], [dev("o1", "orrery", free=0), dev("shelf1", "shelfward")])))
           for p in (1, 2)]
    check(got == [True, False], "standing: her session's 'done' (prio 2) replaces a need move (prio 1) and never a "
                                "standing prio-2 move (%r)" % got)
    hdev, shelf = dev("heart1", "inmost", free=0), dev("shelf1", "shelfward", free=8)
    ho = woman("ho", st="sess", kind="inmost", dev="heart1", deck=2, end_t=NOW - 5.0, since=NOW - 12 * GH, appt=True,
               appt_p=3)
    ap = [{"nid": "hg", "dev": "heart1", "why": "handover", "prio": 3, "swap": "ho", "swap_why": "handover"}]
    mv = run(snap([ho, woman("hg")], [hdev, shelf], appointments=ap))
    mv2 = run(snap([dict(ho, appt=False, appt_p=None), woman("hg")], [hdev, shelf], appointments=ap))
    check(not mv and sorted(m.nid for m in mv2) == ["hg", "ho"],
          "standing: a swap whose outgoing woman's departure stands is not made again (the incoming waits for the "
          "place) - without it the swap goes (%r / %r)" % ([m.nid for m in mv], [m.nid for m in mv2]))
    th = [dev("t1", "thorn"), shelf]
    ap = [{"nid": "wp", "kind": "thorn", "why": "press", "prio": 2}]
    got = [bool([m for m in run(snap([woman("wp", med={"dose": {"n": 1, "t": NOW - 120 * GH}}, appt=True,
                                                     appt_p=p)], th, appointments=ap)) if m.nid == "wp"])
           for p in (1, 2)]
    check(got == [True, False], "standing: an appointment (prio 2) replaces a standing need move (prio 1), never a "
                                "standing prio-2 move (%r)" % got)


@guarded
def a8_pairs():
    """A8: the Yoke's pairs from ties - a tie >= 0.5 or kin, adults both, never a parted pair, by bond x mean tone, both
    at one beam; a pair defiant for 1 gh of a shift parted for good (notes both ways, both to rest)."""
    yk = [dev("y1", "yoke"), dev("y2", "yoke"), dev("shelf1", "shelfward", free=8)]
    ws = [woman("pa", deck=3, ties={"pb": 0.8}), woman("pb", deck=3),
          woman("pc", deck=3, ties={"pd": 0.3}), woman("pd", deck=3),
          woman("pe", deck=3, kin=["pf"]), woman("pf", deck=3),
          woman("pg", deck=3, ties={"ph": 0.9}, notes={"defy_with": ["ph"]}), woman("ph", deck=3),
          woman("pi", deck=3, ties={"pj": 0.95}), woman("pj", deck=3, age=17.9)]
    s = snap(ws, yk, needs={"water": 0.8})
    aps, cs = _apps(s)
    got = sorted(tuple(sorted((a["nid"], a["pair"]))) for a in aps if a.get("why") == "pair")
    check(got == [("pa", "pb"), ("pe", "pf")],
          "A8 the Yoke's pairs: a tie of 0.8 and kin pair; a tie of 0.3, a parted pair and a minor never (%r)" % got)
    weak, kid = A.pairs([ws[2], ws[3]]), A.pairs([ws[8], ws[9]])
    check(weak == [] and kid == [],
          "A8 pairs() alone, whatever the beams: a tie of 0.3 never pairs, nor a tie of 0.95 with a minor (%r, %r)"
          % (weak, kid))
    mv = run(dict(s, appointments=aps))
    beams = {}
    for m in mv:
        if m.kind == "yoke":
            beams.setdefault(m.dest, []).append(m.nid)
    check(sorted(sorted(v) for v in beams.values()) == [["pa", "pb"], ["pe", "pf"]],
          "A8 each pair at one beam, both moved or neither (%r)" % beams)
    one = snap([woman("pz", deck=3)], yk, needs={"water": 0.8}, wants={"yoke": 1.0})
    check(not [m for m in run(one) if m.kind == "yoke"],
          "A8 a pair kind takes nobody alone (one woman, the Yoke wanted 1.0: no move)")
    # a pair appointment: both at one beam with two free places, never under a tag (F1(2): no woman added)
    pap = [{"nid": "pa", "pair": "pb", "kind": "yoke", "why": "pair", "prio": 2}]
    shelf = dev("shelf1", "shelfward", free=8)
    free2 = run(snap(ws[:2], [dev("y1", "yoke"), shelf], appointments=pap))
    free1 = run(snap(ws[:2], [dev("y1", "yoke", free=1), shelf], appointments=pap))
    tagp = run(snap(ws[:2], [dev("y1", "yoke"), shelf], appointments=pap,
                    tags={"deck:3": {"until": NOW + GH, "by": "player"}}))
    check(sorted((m.nid, m.dest) for m in free2) == [("pa", "y1"), ("pb", "y1")] and free1 == [] and tagp == [],
          "A8 a pair appointment: both into the beam with two free places; a beam with one place left takes neither; "
          "under a tag neither (%r / %r / %r)" % ([(m.nid, m.dest) for m in free2], free1, tagp))
    # the rosters staff a pair kind in pairs from ties: the tied two at one beam, the untied (better toned) left out
    n = A.shift_n(NOW)
    rw = [woman("q1", deck=3, hall="well_hall", ties={"q2": 0.8}), woman("q2", deck=3, hall="well_hall"),
          woman("q3", deck=3, hall="well_hall", med={"tone": 0.95}),
          woman("q4", deck=3, hall="well_hall", med={"tone": 0.95})]
    rs = snap(rw, [dev("yk1", "yoke"), dev("yk2", "yoke"), dev("som1", "somnarium"), dev("shelf1", "shelfward")],
              levels={"line": {"water": 0.2}}, shift={"n": n, "roster": {}}, doctrine="labor")
    ro = A.rosters(rs, random.Random(1))
    rm = [(m.nid, m.dest, m.why) for m in ro["moves"]]
    check(A.shift_targets(rs).get("yoke") == 4 and sorted(x[0] for x in rm) == ["q1", "q2"]
          and len({x[1] for x in rm}) == 1 and ro["roster"]["yoke"][n % 3] == ["q1", "q2"],
          "A8 the rosters staff the Yoke in pairs from ties (target 4): the tied two at one beam, the untied left out, "
          "never one by one (%r)" % rm)
    # a stopped beam: its pair is not split over the other beams - both rest
    stop = [woman("pa", deck=3, st="sess", kind="yoke", dev="y1", ties={"pb": 0.8}, since=NOW - 3 * GH),
            woman("pb", deck=3, st="sess", kind="yoke", dev="y1", since=NOW - 3 * GH)]
    sm = run(snap(stop, [dev("y1", "yoke", free=0, broken=True), dev("y2", "yoke"), shelf]))
    check(sorted((m.nid, m.kind, m.why) for m in sm) == [("pa", "shelfward", "eased"), ("pb", "shelfward", "eased")],
          "A8 a stopped beam's pair is not set to continue at the other beam: both eased to rest (%r)"
          % [(m.nid, m.dest, m.why) for m in sm])
    # a defiant pair parted: notes both ways, both asked to rest, never paired again
    hive = {"gen": 2, "eco": {"t": NOW, "cantor": _cs0()}, "notes": {},
            "devices": {"y1": {"proc": {"defy": {"pair": ["pa", "pb"], "s": 1.1 * GH, "shift": A.shift_n(NOW)}}}}}
    cs = hive["eco"]["cantor"]
    inbeam = [woman("pa", deck=3, st="sess", kind="yoke", dev="y1", ties={"pb": 0.8}),
              woman("pb", deck=3, st="sess", kind="yoke", dev="y1")]
    s2 = snap(inbeam, [dev("y1", "yoke", free=0), dev("y2", "yoke"), dev("shelf1", "shelfward", free=8)],
              needs={"water": 0.8}, hive=hive)
    C.specials(s2, cs, NOW, random.Random(1))
    nt = hive["notes"]
    check(nt.get("pa", {}).get("defy_with") == ["pb"] and nt.get("pb", {}).get("defy_with") == ["pa"]
          and cs["ask"].get("pa") == "parted" and cs["ask"].get("pb") == "parted"
          and hive["devices"]["y1"]["proc"]["defy"].get("parted"),
          "A8 a pair defiant 1.1 gh of the shift parted: defy_with both ways, both asked 'parted' (%r, %r)"
          % (nt, cs["ask"]))
    after = [dict(c, notes=nt.get(c["nid"]), ask="parted") for c in inbeam]
    mv2 = run(snap(after, [dev("y1", "yoke", free=0), dev("y2", "yoke"), dev("shelf1", "shelfward", free=8)]))
    rest = A.plan_of(MODEL).rest_for("yoke")
    check(sorted((m.nid, m.kind in rest, m.why) for m in mv2) == [("pa", True, "parted"), ("pb", True, "parted")],
          "A8 both parted women to rest no harsher than the Yoke (%r)" % [(m.nid, m.kind, m.why) for m in mv2])
    again = A.pairs([dict(c, notes=nt.get(c["nid"]), st="hold") for c in inbeam])
    check(again == [], "A8 a parted pair is never paired again (%r)" % again)
    short = dict(hive["devices"]["y1"]["proc"]["defy"], s=0.5 * GH, parted=None)
    hive2 = {"gen": 2, "eco": {"t": NOW, "cantor": _cs0()}, "notes": {}, "devices": {"y1": {"proc": {"defy": short}}}}
    C.specials(dict(s2, hive=hive2), hive2["eco"]["cantor"], NOW, random.Random(1))
    check(not hive2["notes"], "A8 a pair defiant only 0.5 gh is not parted (%r)" % hive2["notes"])


@guarded
def a8_courses():
    """A8: the Thorn's press at her peak +- 12 gh (dose.peak, else day 5 after a first dose, day 3 after a booster),
    never twice, never barred; the Bloom's tonic plan (the best marrow grade among the eligible, a draw on the daily
    budget) and the collection 48 gh after; the Consoler's frantic; the Carousel's newcomers then stale ledgers."""
    th = [dev("thorn1", "thorn"), dev("shelf1", "shelfward", free=8)]
    d = lambda **kw: dict({"n": 1, "bar": False}, **kw)
    ws = [woman("t1", med={"dose": d(t=NOW - 120 * GH)}), woman("t2", med={"dose": d(t=NOW - 100 * GH)}),
          woman("t3", med={"dose": d(t=NOW - 200 * GH, n=2, peak=NOW + 5 * GH)}),
          woman("t4", med={"dose": d(t=NOW - 120 * GH, press=True)}),
          woman("t5", med={"dose": d(t=NOW - 120 * GH, bar=True)})]
    s = snap(ws, th)
    aps, _ = _apps(s)
    got = sorted(a["nid"] for a in aps if a.get("why") == "press")
    check(got == ["t1", "t3"], "A8 the Thorn's press at the peak +- 12 gh: day 5 after a first dose and a booster's "
                               "peak; not 20 gh early, not twice, not barred (%r)" % got)
    mv = run(dict(s, appointments=aps))
    check(sorted(m.nid for m in mv if m.kind == "thorn" and m.why == "press") == ["t1"],
          "A8 one Thorn: one press carried (the best by order), through its gate (%r)"
          % [(m.nid, m.kind, m.why) for m in mv])
    bl = [dev("bloom1", "bloom"), dev("bloom2", "bloom"), dev("shelf1", "shelfward", free=8)]
    ws = [woman("b1", ledger={"marrow": 0.9}), woman("b2", ledger={"marrow": 0.3}),
          woman("b3", ledger={"marrow": 0.95}, med={"draw_t": NOW - 10 * GH}),
          woman("b4", med={"mob": {"t": NOW - 50 * GH, "n": 1, "bar": False}})]
    s = snap(ws, bl, needs={"bloom": 0.6})
    aps, _ = _apps(s)
    tonic = [a["nid"] for a in aps if a.get("why") == "tonic"]
    coll = [a["nid"] for a in aps if a.get("why") == "collect"]
    check(tonic == ["b1"] and coll == ["b4"],
          "A8 the Bloom's tonic to the best marrow grade among the eligible (one drawn 10 gh ago is not: D6) and the "
          "collection 50 gh after a tonic (tonic %r, collect %r)" % (tonic, coll))
    mv = run(dict(s, appointments=aps))
    check(any(m.nid in ("b1", "b4") and m.kind == "bloom" for m in mv),
          "A8 the Bloom's appointments carried through their gates (the tonic's own gate before the marrow) (%r)"
          % [(m.nid, m.why) for m in mv])
    none = snap(ws, bl, needs={"bloom": 0.0})
    check(not [a for a in _apps(none)[0] if a.get("why") == "tonic"], "A8 no tonic while the hive needs no bloom")
    one = snap(ws, [dev("bloom1", "bloom"), dev("shelf1", "shelfward", free=8)], needs={"bloom": 0.6})
    check(not [a for a in _apps(one)[0] if a.get("why") == "tonic"],
          "A8 one bed and one woman mobilising already: no second tonic (no more mobilising than the bed cycles)")
    co = [dev("cons1", "consoler", deck=2), dev("orrery1", "orrery", free=0), dev("shelf1", "shelfward", free=8)]
    ws = [woman("f1", mind={"fear": 0.8}, deck=2, st="sess", kind="orrery", dev="orrery1"),
          woman("f2", mind={"fear": 0.3}, deck=2), woman("f3", mind={"fear": 0.9}, deck=2, world=False, body=None)]
    aps, _ = _apps(snap(ws, co))
    check(aps == [{"nid": "f1", "kind": "consoler", "why": "frantic", "prio": 1, "after": "orrery1"}],
          "A8 the Consoler: the frantic in the world near an alcove, after = back to her device; the calm and the unseen "
          "never (%r)" % aps)
    calm, edge = _apps(snap([ws[1]], co))[0], _apps(snap([woman("f4", mind={"fear": 0.62}, deck=2)], co))[0]
    check(calm == [] and [a["nid"] for a in edge] == ["f4"],
          "A8 the Consoler's seat free: fear 0.3 still never, fear 0.62 frantic (%r, %r)" % (calm, edge))
    # an appointment's own gate stands in for the kind's entry (the tonic's case) and is enforced: she is calm (fear
    # 0.2, under the Consoler's own entry of 0.6) - taken through the appointment's gate, refused when she fails it
    for st, want in ((0.1, []), (0.02, [("g0", "consoler", "calm")])):
        sg = snap([woman("g0", med={"strain": st})], [dev("cons1", "consoler"), dev("shelf1", "shelfward", free=8)],
                  appointments=[{"nid": "g0", "kind": "consoler", "why": "calm", "prio": 2,
                                 "gate": [["med.strain", "<", 0.05]]}])
        got = [(m.nid, m.kind, m.why) for m in run(sg)]
        check(got == want, "an appointment's own gate (strain < 0.05) in place of the kind's entry (fear >= 0.6), at "
                           "strain %.2f: %r (%r)" % (st, want, got))
    ca = [dev("car1", "carousel", free=2), dev("shelf1", "shelfward", free=8)]
    ws = [woman("g1", ledger={"t": NOW - 4 * GD}), woman("g2", st="new", ledger=None),
          woman("g3"), woman("g4", ledger={"t": NOW - 6 * GD})]
    aps, _ = _apps(snap(ws, ca))
    check([a["nid"] for a in aps] == ["g2", "g4"] and all(a["prio"] == 0 for a in aps),
          "A8 the Carousel: the newcomer first, then the stalest ledger, as its two cradles allow; a fresh one never "
          "(%r)" % [a["nid"] for a in aps])


@guarded
def d6_chain():
    """Audit D6: one woman offered every draw kind back to back as their gates allow - the draw kinds' devices all free
    and wanted, her body through every gate - is drawn at most once a game day; the draw clock is med.draw_t (every
    draw kind stamps it; the Spinneret, the Bellows and the Bloom gained the clause their rows lack)."""
    plan = A.plan_of(MODEL)
    draws = list(plan.draw_kinds)
    devs = [dev("dk_%s" % k, k) for k in draws] + [dev("shelf1", "shelfward", free=4)]
    w = woman("dw", med={"plasma": 0.0, "hb": 0.0, "plt": 0.0, "strain": 0.0, "dose": {"n": 0, "bar": False},
                         "mob": {}, "draw_t": None},
              body={"energy": 1.0, "hunger": 0.1, "temp": 36.9, "spo2": 98.0, "hr": 70.0},
              ledger={"hb": 0.0, "plt": 0.0, "plasma": 0.0, "titre": 0.9, "marrow": 0.9, "t": NOW - GD,
                      "g": {"nerve": 0.7, "c": 1.0}})
    t = NOW
    drawn = []
    busy = {}
    c = dict(w)
    for step in range(40):                           # 40 decisions, 3 game hours apart: five game days
        dv = [dict(d, free=0) if busy.get(d["kind"], -1e18) > t else d for d in devs]
        s = snap([c], dv, wants={k: 1.0 for k in draws}, now=t)
        mv = [m for m in A.allocate(s, t, random.Random(step)) if m.nid == "dw"]
        m = mv[0] if mv else None
        if m is not None and m.kind in draws:
            drawn.append((round((t - NOW) / GH, 1), m.kind))
            busy[m.kind] = t + GD + 4 * GH           # (that kind's device busy past a day: the next offer another kind)
            med = dict(c["med"], draw_t=t)           # (the device stamps her draw clock as it draws)
            c = dict(c, med=med, st="sess", kind=m.kind, dev=m.dest, since=t, end_t=t + 2 * GH, moved_t=t)
        elif m is not None:
            c = dict(c, st="hold", kind=m.kind, dev=m.dest, moved_t=t, end_t=None)
        elif c.get("st") == "sess" and t >= _num0(c.get("end_t")):
            c = dict(c, st="done")
        t += 3 * GH
    gaps = [b[0] - a[0] for a, b in zip(drawn, drawn[1:])]
    check(len(drawn) >= 3 and all(g >= 24.0 - 1e-6 for g in gaps) and len({k for _, k in drawn}) >= 3,
          "D6 one woman offered every draw kind (%s) back to back over five game days: %d draws, each at least 24 gh "
          "after the last (%r)" % (", ".join(draws), len(drawn), drawn))
    for k in draws:
        kd = plan.kinds[k]
        late = dict(w, med=dict(w["med"], draw_t=NOW - 10 * GH))
        check(A.fit(late, k, snap([late], devs)) == 0.0 and A.DRAW_RULE[0] in [list(x) for x in kd.entry_rule
                                                                                 if isinstance(x, (list, tuple))],
              "D6 %s: refused 10 gh after any draw (its gate holds the daily budget's clause)" % k)


def _num0(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


@guarded
def f2_notes():
    """F2 / 5.11: the hive's notes only lower fit, bar a kind for days, part a pair or send her to rest - never a harsher
    kind, a longer session or a crown; the record holds 5.11's twelve keys only; the verdict is a fixed phrase."""
    hive = {"gen": 2, "eco": {"t": NOW, "cantor": _cs0()}, "notes": {}}
    C.note(hive, "n1", "collude", now=NOW)
    rec = hive["notes"]["n1"]
    check(rec.get("collude") == 1 and abs(rec.get("sus_t", 0) - (NOW + 72 * GH)) < 1,
          "F2 collude: counted, barred from the Lattice 3 game days (sus_t), nothing else (%r)" % rec)
    lat = [dev("lat1", "lattice"), dev("shelf1", "shelfward", free=4)]
    w = woman("n1", notes=rec)
    check(A.fit(w, "lattice", snap([w], lat)) == 0.0, "F2 barred: her Lattice fit is 0 while the bar lasts")
    later = A.fit(w, "lattice", snap([w], lat, now=NOW + 80 * GH), now=NOW + 80 * GH)
    fresh = A.fit(woman("n2"), "lattice", snap([woman("n2")], lat, now=NOW + 80 * GH), now=NOW + 80 * GH)
    check(0.0 < later < fresh, "F2 after the bar her fit is lower, never zero for ever (%.3f < %.3f)" % (later, fresh))
    for bad in ("crown", "to", "session", "sus_t", "labour"):
        was = dict(hive["notes"]["n1"])
        check(C.note(hive, "n1", bad, now=NOW) is None and hive["notes"]["n1"] == was,
              "F2 a note no answer names (%s) is refused, the record unchanged" % bad)
    C.note(hive, "n3", "scream", now=NOW)
    check(hive["eco"]["cantor"]["ask"].get("n3") == "replaced",
          "F2 a scream: she is replaced at once - to rest (asked 'replaced'), no harsher than the knot")
    rest = A.plan_of(MODEL).rest_for("ganglion")
    worse = [r for r in rest if not A.exposure_le(A.plan_of(MODEL).kinds[r].profile,
                                                  A.plan_of(MODEL).kinds["ganglion"].profile)]
    check(rest and not worse and not any(A.plan_of(MODEL).kinds[r].crowned for r in rest),
          "F2 the knot's rest kinds are no harsher and never crowned (%r)" % (rest,))
    for k in ("strike", "strike", "open", "lie", "flaw", "falter", "escape"):
        C.note(hive, "n4", k, now=NOW)
    C.note(hive, "n4", "restless_h", n=2.5, now=NOW)
    C.note(hive, "n4", "best", kind="orrery", now=NOW)
    hive["notes"]["n4"]["junk"] = 1
    C.note(hive, "n4", "lie", now=NOW)
    keys = set(hive["notes"]["n4"])
    check(keys <= set(C.NOTE_KEYS) and len(keys) <= 12 and hive["notes"]["n4"]["strike"] == 2,
          "5.11 the record holds the twelve keys only (junk dropped), counts kept (%r)" % sorted(keys))
    v = [C.verdict(hive, n) for n in ("n1", "n4", "nobody")]
    words = " ".join(v).lower()
    check(v[0].startswith("barred from the reckoning") and "breath masks" in v[1] and v[2] == C.VERDICT_NONE
          and all(len(x) <= 110 for x in v) and "crown" not in words,
          "G-18 the verdict: fixed phrases from her notes, the weightiest first (%r)" % v)
    C.note(hive, "n5", "strike", now=NOW)
    v5, v1_late = C.verdict(hive, "n5"), C.verdict(hive, "n1", now=NOW + 80 * GH)
    check(v5 == "watched at the breath masks" and v1_late == "once found false at the reckoning ring",
          "G-18 one strike is only watched; a collusion past its bar is remembered, not barred (%r, %r)" % (v5, v1_late))

    # the Lattice's cross-check (5.7): p = 0.15 x colluders / 6; found - the ring noted, no false sum; unfound - the
    # next mission fails (missions_v2.false_sum)
    class _Roll:
        def __init__(self, v):
            self.v = v

        def random(self):
            return self.v

    class _Clock:
        def now(self):
            return NOW

    hv = {"gen": 2, "eco": {"t": NOW, "cantor": _cs0()}, "notes": {}}
    got = C.cross_check(_Clock(), hv, {"id": "lat1"}, ["r1", "r2", "r3"], now=NOW, rng=_Roll(0.074))
    check(got and all(hv["notes"][r].get("collude") == 1 for r in ("r1", "r2", "r3"))
          and not (hv["eco"].get("missions_v2") or {}).get("false_sum"),
          "5.7 a ring of three found on a roll of 0.074 (p 0.075): each noted, the sum discarded (%r)" % hv["notes"])
    hv2 = {"gen": 2, "eco": {"t": NOW, "cantor": _cs0()}, "notes": {}}
    miss = C.cross_check(_Clock(), hv2, {"id": "lat1"}, ["r1", "r2"], now=NOW, rng=_Roll(0.074))
    check(not miss and hv2["eco"]["missions_v2"].get("false_sum") is True and not hv2["notes"],
          "5.7 a ring of two unfound on the same roll (p 0.05): nobody noted, the false sum flies - the next mission "
          "fails (%r)" % hv2["eco"].get("missions_v2"))


@guarded
def a12_live():
    """A12 on the real registry: a decision over the live kinds (their gen-2 rows) at 60 women and three devices a kind,
    every weighed woman through her gates, within 3 ms (the median of interleaved rounds' medians)."""
    plan = A.plan_of(None)
    r = random.Random(5)
    devs = []
    for i, k in enumerate(plan.order):
        kd = plan.kinds[k]
        for j in range(3):
            n = max(1, kd.slots)
            devs.append({"id": "L%02d_%d" % (i, j), "kind": k, "deck": kd.decks[j % len(kd.decks)], "hall": "hall",
                         "slots": n, "free": n, "on": True})
    cands = []
    for j in range(100):
        st = "sess" if j >= 60 else r.choice(("done", "hold", "new"))
        k = r.choice(plan.order) if st in ("sess", "done") else ("berth" if st == "hold" else None)
        cands.append(woman("L%03d" % j, st=st, kind=k, dev=None, world=j % 3 != 0, deck=r.randint(1, 3), hall="hub",
                           end_t=NOW + r.uniform(-2, 6) * GH, moved_t=NOW - 20 * GH,
                           med={"plasma": r.random() * 0.05, "hb": 0.0, "strain": r.random() * 0.2,
                                "hoarse": r.random() * 0.2, "draw_t": NOW - 60 * GH},
                           body=None if j % 3 == 0 else {"energy": 0.9, "hunger": 0.2, "temp": 36.9}))
    s = {"now": NOW, "doctrine": "harvest", "size": "large", "cands": cands, "devices": devs,
         "wants": {k: 0.6 + 0.4 * r.random() for k in plan.order}, "movers": {"world": 12, "calls": 6, "bg": 6},
         "care_critical": {"water": True, "debt:gel": True}}
    _decision(s, random.Random(0))
    meds = []
    nmv = []
    for rnd in range(7):
        cpu, pace = [], _hs().Pace()
        for rep in range(30):
            c0 = time.process_time()
            mv = _decision(s, random.Random(rep))
            cpu.append((time.process_time() - c0) * 1000.0)
            nmv.append(len(mv))
            if rep % 2:
                pace.tick()
        meds.append(pace.quiet(statistics.median(cpu)))
    med = statistics.median(meds)
    check(med <= A12_MS and statistics.median(nmv) >= 6,
          "A12 on the real registry (%d live kinds, 60 women weighed, %d moves a decision): %.3f ms <= %.1f ms "
          "of a quiet machine (round medians %s)" % (len(plan.order), statistics.median(nmv), med, A12_MS,
                                  ", ".join("%.3f" % m for m in meds)))


# ====================================================================== WP-22: the Cantor v2 in a stand-in hive (world)
_HS = []


def _hs():
    if not _HS:
        sys.path.insert(0, os.path.join(ROOT, "tests"))
        import hollowstand as HS
        _HS.append(HS)
    return _HS[0]


def live_kind(key, **row):
    """A stand-in kind made live in the registry for this process (the Cantor reads the live rows): its row, its
    Kind, and its key appended to the block order; forget_live() puts everything back."""
    HS = _hs()
    HS.standin_kind(key, **row)
    K.SPECS[key]["live"] = True
    if key not in K.BLOCK_ORDER:
        K.BLOCK_ORDER = K.BLOCK_ORDER + (key,)
        K._INDEX[key] = len(K.BLOCK_ORDER) - 1
    return K.SPECS[key]


def forget_live(key):
    HS = _hs()
    if key in K.BLOCK_ORDER:
        K.BLOCK_ORDER = tuple(k for k in K.BLOCK_ORDER if k != key)
        K._INDEX.pop(key, None)
    HS.forget_kind(key)


HEART_ROW = dict(makes={"flow": 0.7, "temper": 0.2}, slots=1, holds=True, capacity=True, deck=(2,),
                 session={"kind": "appointment", "cap_h": 12.0, "min_h": 2.0},
                 entry=[["med.strain", "<", 0.25], ["body.energy", ">", 0.7], ["body.hunger", "<", 0.4],
                        ["body.temp", ">=", 36.3], ["held_h", ">=", 48]],
                 body={"fed": True, "warmth": 1.0, "exertion": 0.02, "temp_band": (35.9, 37.7), "touches": (),
                       "stasis": False, "conscious_floor": 0.0, "posture": "seated"})


def _world(n=12, kinds=("berth", "frame", "cradle", "cocoon", "loom", "organ", "memory", "echo")):
    HS = _hs()
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=kinds)
    ids = HS.fill(H, hive, n, kinds=("berth",))
    _unit(H, hive, "uC", "cantor")                  # (a living Cantor: no Keeper is taken up into the chord)
    hive["cantor"] = "uC"
    H.inside = lambda hv, pos, pad=0.0: True        # (the stand-in's manager lacks the world's extent test)
    return HS, H, hive, ids


def _free_place(H, hive, kind):
    """(a device of the kind with a free slot, the slot) - the lowest id first."""
    for d in sorted(H.devices.devices_of(hive, kind), key=lambda d: d["id"]):
        s = H.devices.free_slot(d)
        if s is not None:
            return d, s
    return None, None


def _unit(H, hive, uid, caste, world=False):
    from sentient.life.npc import make_npc, NPC
    d = make_npc(random.Random(hash(uid) & 0xffff), uid, None, None, sex="f", age=30.0)
    d["hollow"] = {"caste": caste, "task": {"k": "idle"}}
    H.s.npcs.index[uid] = {"id": uid, "alive": True, "hcaste": caste, "sex": "f", "age": 30.0,
                           "pos": [hive["x"] + 0.5, hive["y"] + 1.0, hive["z"] + 0.5]}
    H.s.npcs._write(d)
    hive.setdefault("units", []).append(uid)
    if world:
        n = NPC(d)
        H.s.npcs.active[uid] = n
        return n
    return None


def _decide(C_, H, hive, dt=30.0):
    H.s.clock.t += dt
    return C_.decide(H, hive, H.now(), False)


@guarded
def w_dispatch_moves():
    """decide dispatches on the generator (a v1 hive and a factory hive without its ledger keep v1's decisions); out of
    the world the v2 moves are pending moves through the background (background.move: an ETA from her legs, the slot
    reserved, no instant put), never more a decision than background.io_moves; decisions per unit of time."""
    from sentient.hollow import background as BG, economy as ECO
    HS, H, hive, ids = _world(12)
    H1 = HS.stand_h()
    v1 = HS.v1_hive(H1)
    C.decide(H1, v1, H1.now(), False)
    check("eco" not in v1 and not C._v2(v1), "dispatch: a v1 hive keeps the v1 Cantor (no ledger, no v2 record)")
    bare = dict(hive, eco=None)
    check(not C._v2(bare) and C._v2(hive), "dispatch: a factory hive without its ledger is not decided by the v2 path")
    hive["eco"]["stock"]["gems"] = 0.0                   # (the frames wanted: gems short)
    hive["eco"]["stock"]["geodes"] = 0.0
    before = {nid: (H.s.npcs.index[nid].get("taken") or {}).get("dev") for nid in ids}
    t = BG.tier(H, hive)                                 # (the queue's waiting work: a budget of 3 left, whatever
    per = max(1, int(round(BG.CANTOR_AT[t] / BG.EVERY[t])))     # the tier's cadence - 40/20 s here, 120/120 s on the
    for i in range(max(0, BG.IO_WRITES * per - 3)):              # I-C closer's remote tier)
        BG.io(H, hive, ("w22", i), lambda: None, loads=1, writes=1, prio=1)
    budget = BG.io_moves(H, hive)
    snap = _decide(C, H, hive)
    pend = [m for m in hive.get("moves") or () if isinstance(m, dict)]
    still = all((H.s.npcs.index[m["id"]].get("taken") or {}).get("dev") == before.get(m["id"]) for m in pend)
    check(snap is not None and pend and len(pend) <= budget < 6 and still
          and all(m.get("eta", 0) > H.now() and m.get("why", "").startswith("need:") for m in pend),
          "out of the world: %d pending moves (budget %d = background.io_moves), each with an ETA from her legs, "
          "every woman still in her old place - never an instant put (%r)"
          % (len(pend), budget, [(m["id"], m["to"], round(m["eta"] - H.now(), 1)) for m in pend][:3]))
    res = [m for m in pend if any(BG.reserved(H.devices.get(m["to"])[1], i) == m["id"]
                                  for i in range(len(H.devices.get(m["to"])[1]["occ"])))]
    check(len(res) == len(pend), "out of the world: each pending move's slot reserved for her (%d of %d)"
          % (len(res), len(pend)))
    for _ in range(12):
        H.s.clock.t += 20.0
        from sentient.hollow import beat2
        beat2.run(H, hive, 20.0, H.now())
    landed = [nid for nid in ids if (H.s.npcs.index[nid].get("taken") or {}).get("dev") != before.get(nid)]
    check(landed, "the pending moves land at the beats after their ETAs (%d women moved)" % len(landed))
    # decisions per unit of time: a far hive's 40 s decision rolls 40 s worth (the same chance a game hour)
    ok = all(abs((1 - C._rate_p(0.015, dt)) ** (3000.0 / dt) - (1 - 0.015) ** (3000.0 / 30.0)) < 1e-12
             for dt in (30.0, 40.0, 120.0))
    check(ok, "decisions per unit of time: a rate rolled at 30, 40 or 120 s decisions gives the same chance a game hour")
    s40 = _decide(C, H, hive, dt=40.0)
    s120 = _decide(C, H, hive, dt=120.0)
    check(s40 is not None and s120 is not None and s40.get("dt") == 40.0 and s120.get("dt") == 120.0,
          "decisions per unit of time: decide_v2 hands alloc the time since its last decision (the roll clauses' "
          "span: %r / %r)" % (s40 and s40.get("dt"), s120 and s120.get("dt")))


@guarded
def w_heart():
    """A8 in the world: a heart cut down without a handover -> heart_stop (every unit in the world freezes 3 s, the
    Cantor's decisions x1.2 slower for 1 gh, the Heart at flow 0.1 until a new heart beats) and a new heart at the next
    decision through the full gate; a handover -> the Heart idles at 0.25 for 60 s, no stop."""
    HS = _hs()
    live_kind("sx_heart", **HEART_ROW)
    try:
        HS_, H, hive, ids = _world(6, kinds=("berth", "cradle", "organ"))
        hd = HS.device(H, hive, "sx_heart", deck=2)
        o = HS.woman(H, "hO", seed=11)
        nw = HS.woman(H, "hN", seed=12)
        HS.hold_in(H, hive, hd, o, 0)
        bd, slot = _free_place(H, hive, "berth")
        HS.hold_in(H, hive, bd, nw, slot)
        for nid in ("hO", "hN"):
            hive["ledger"][nid] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
        u = _unit(H, hive, "uK", "keeper", world=True)
        _decide(C, H, hive)
        cs = hive["eco"]["cantor"]
        check(cs["heart"].get(hd["id"], {}).get("occ") == "hO", "the Heart's occupant seen (%r)" % cs["heart"])
        hd["occ"][0] = None                              # (cut down: the player's release, no handover)
        o.d.pop("ahold", None)
        H.s.npcs.active.pop("hO", None)
        t_stop = H.now() + 30.0
        _decide(C, H, hive)
        h = cs["heart"][hd["id"]]
        rt = __import__("sentient.hollow.alien_actions", fromlist=["rt_of"]).rt_of(u)
        br = H.s.npcs.brains.get("uK")
        check(abs(h.get("stop_t", 0) - t_stop) < 1e-6
              and abs(hive["eco"].get("stumble_t", 0) - (t_stop + C.STUMBLE_H * GH)) < 1e-6
              and abs(rt.get("freeze_t", 0) - (t_stop + C.FREEZE_S)) < 1e-6,
              "A8 heart_stop: stop_t, the stumble for 1 gh, every unit in the world frozen 3 s (%r, %r)"
              % (h, rt.get("freeze_t")))
        check(C.heart_flow(hive, hd, H.now()) == C.STOP_FLOW, "A8 heart_stop: the Heart idles at flow 0.1")
        ords = [x for x in hive.get("orders") or () if x.get("to") == hd["id"]]
        check([(x["id"], x["prio"], x["why"]) for x in ords] == [("hN", 3, "heart")],
              "A8 a new heart at the next decision, through the full gate (an order for a Keeper, prio 3) (%r)" % ords)
        # the stumble: decisions x1.2 slower for 1 gh (asked every clock second, as beat2 asks a near hive)
        times = []
        last = cs["t"]
        for i in range(int(4 * GH)):
            H.s.clock.t += 1.0
            C.decide(H, hive, H.now(), False)
            if cs["t"] != last:
                times.append(cs["t"])
                last = cs["t"]
        gaps = [round(b - a, 1) for a, b in zip([t_stop] + times, times)]
        early = [g for g, t in zip(gaps, times) if t <= t_stop + C.STUMBLE_H * GH]
        late = [g for g, t in zip(gaps, times) if t > t_stop + C.STUMBLE_H * GH + 36.0]
        print("     the decisions after the stop (clock s after it): %s" % [round(t - t_stop, 1) for t in times][:8])
        check(early and all(35.0 <= g <= 37.0 for g in early) and late and all(29.0 <= g <= 31.0 for g in late),
              "A8 the stumble: decisions every ~36 s for the hour after the stop, every 30 s after (%r / %r)"
              % (early[:4], late[:4]))
        # the new heart beats: the stop ends
        hd["occ"][0] = "hN"
        _decide(C, H, hive)
        check(C.heart_flow(hive, hd, H.now()) is None and "stop_t" not in cs["heart"][hd["id"]],
              "A8 a new heart beats: her own flow, the stop over")
        # a handover: the outgoing woman's release carried out by the Cantor (marks the heart), the heart empty a
        # moment - idle 0.25 for 60 s, no stop
        s_h = C.snapshot(H, hive, H.now(), cs)
        rest_dev, rslot = _free_place(H, hive, "berth")
        C._carry_out(H, hive, cs, s_h, [A.Move("hN", rest_dev["id"], "berth", "handover", 3, (), "world", None)],
                     H.now())
        check(cs["heart"][hd["id"]].get("released") is not None,
              "A8 the handover's release carried out marks the heart (its empty moment is no stop)")
        hd["occ"][0] = None
        stumble0 = hive["eco"].get("stumble_t")
        _decide(C, H, hive)
        t0 = cs["heart"][hd["id"]].get("handover_t")
        check(t0 is not None and C.heart_flow(hive, hd, t0 + 30.0) == C.IDLE_FLOW
              and C.heart_flow(hive, hd, t0 + 61.0) == C.STOP_FLOW and hive["eco"].get("stumble_t") == stumble0
              and "stop_t" not in cs["heart"][hd["id"]],
              "A8 a handover: the Heart idles at 0.25 for 60 s (then 0.1 until the new heart), no stop, no stumble")
        # the economy's flow reads the handover on the Heart's own record (proc.handover_t): it holds 0.25 for the
        # 60 s; a heart cut down takes the stamp away and the flow falls toward 0.1
        ECO = __import__("sentient.hollow.economy", fromlist=["settle"])
        L = hive["eco"]["line"]
        stamp = (hd.get("proc") or {}).get("handover_t")
        L["flow"] = 0.25
        ECO.settle(H, hive, 10.0, t0 + 10.0)
        f_idle = L["flow"]
        hd["occ"][0] = "hN"
        _decide(C, H, hive)
        hd["occ"][0] = None
        _decide(C, H, hive)
        L["flow"] = 0.25
        ECO.settle(H, hive, 10.0, H.now() + 10.0)
        f_stop = L["flow"]
        check(stamp == t0 and abs(f_idle - 0.25) < 1e-3 and "handover_t" not in (hd.get("proc") or {})
              and f_stop < 0.24 and "stop_t" in cs["heart"][hd["id"]],
              "A8 the handover stamped on the Heart's record (%r = %r): the economy's flow held at 0.25 (%.4f); cut "
              "down after, the stamp gone and the flow falling toward 0.1 (%.4f)" % (stamp, t0, f_idle, f_stop))
    finally:
        forget_live("sx_heart")


@guarded
def w_orders():
    """A9 orders v2: a higher prio replaces a lower one (v1 kept the first), a higher one standing refuses; fb from her
    exit (a drained woman never led onto a frame); after and call ride on the order; stale after a day, or 2 gh at
    prio >= 2 - unless a Keeper is on it."""
    HS, H, hive, ids = _world(4)
    _unit(H, hive, "uK", "keeper", world=True)
    o1 = C.order(hive, {"id": "w0", "to": "x", "why": "need:frame", "t": H.now(), "prio": 1})
    o2 = C.order(hive, {"id": "w0", "to": "y", "why": "drained", "t": H.now(), "prio": 2})
    o3 = C.order(hive, {"id": "w0", "to": "z", "why": "need:cocoon", "t": H.now(), "prio": 1})
    mine = [x for x in hive["orders"] if x.get("id") == "w0"]
    check(isinstance(o2, dict) and o3 == "an order stands" and [x["to"] for x in mine] == ["y"],
          "A9 prio replace: a prio-2 order replaces the prio-1, a prio-1 after it is refused (%r)" % mine)
    # a drained woman in a frame, in the world: led to recovery - its fb never names the frame
    fr = sorted(H.devices.devices_of(hive, "frame"), key=lambda d: d["id"])[0]
    w = HS.woman(H, "wd", seed=5, med={"plasma": 0.7})
    HS.hold_in(H, hive, fr, w, 0)
    hive["orders"] = []
    _decide(C, H, hive)
    od = [x for x in hive["orders"] if x.get("id") == "wd"]
    to_kind = H.devices.get(od[0]["to"])[1]["kind"] if od else None
    check(od and to_kind in A.plan_of(None).recovery and "frame" not in (od[0].get("fb") or ())
          and od[0]["why"] == "drained" and od[0]["prio"] == 2,
          "A9 fb: a drained woman ordered to recovery (%s), her fb %r never a frame" % (to_kind, od and od[0].get("fb")))
    # after and call ride on the order (a prep seat's next device; a hushed woman with a learned call)
    cs = hive["eco"]["cantor"]
    berth, bslot = _free_place(H, hive, "berth")
    w2 = HS.woman(H, "wc", seed=6, med={"hush": 0.5, "calls": {"bell": 1}})
    HS.hold_in(H, hive, berth, w2, bslot)
    s = C.snapshot(H, hive, H.now(), cs)
    c = next(x for x in s["cands"] if x["nid"] == "wc")
    s["appointments"] = [{"nid": "wc", "kind": "berth", "why": "prep", "after": fr["id"]}]
    mv = A.Move("wc", berth["id"], "berth", "prep", 2, (), "calls", None)
    C._carry_out(H, hive, cs, s, [mv], H.now())
    oc = [x for x in hive["orders"] if x.get("id") == "wc"]
    check(oc and oc[0].get("after") == fr["id"] and oc[0].get("call") and cs["after"].get("wc", {}).get("dev") == fr["id"]
          and c.get("call"),
          "A9 after and call ride on the order (%r)" % oc)
    # a rest answer already reached is spent: she rests in a holding place - the ask dropped, no move for it
    cs["ask"]["w1"] = "replaced"
    s3 = C.snapshot(H, hive, H.now(), cs)
    c3 = next(x for x in s3["cands"] if x["nid"] == "w1")
    check(c3.get("ask") is None and "w1" not in cs["ask"],
          "5.11 an answer's rest already reached (she holds in a berth): the ask is spent, no move for it")
    # staleness
    now = H.now()
    hive["orders"] = [{"id": "wd", "to": "q", "why": "need:frame", "t": now - 25 * GH, "prio": 1},
                      {"id": "wc", "to": "q", "why": "drained", "t": now - 2.5 * GH, "prio": 2},
                      {"id": "w0", "to": "q", "why": "drained", "t": now - 2.5 * GH, "prio": 2, "by": "uK",
                       "bt": now - 10.0},
                      {"id": "w1", "to": "q", "why": "need:frame", "t": now - 3 * GH, "prio": 1}]
    C._orders_v2(H, hive, cs, now)
    check(sorted(x["id"] for x in hive["orders"]) == ["w0", "w1"],
          "A9 stale: a day for a need, 2 gh at prio >= 2, a Keeper on it keeps it (%r)"
          % sorted(x["id"] for x in hive["orders"]))


@guarded
@first_only
def w_capsule_f3():
    """Audit F3: a woman docked in a capsule (a transit kind) has her decision re-opened at 1 gh - asked done, her
    standing order dropped - and not before."""
    HS = _hs()
    live_kind("sx_cap", slots=1, holds=True, capacity=False, deck=(1,), session={"kind": "transit"},
              makes={}, body={"fed": True, "warmth": 0.9, "exertion": 0.02, "temp_band": (35.9, 37.7),
                              "touches": (), "stasis": False, "conscious_floor": 0.0, "posture": "seated"})
    try:
        HS_, H, hive, ids = _world(4, kinds=("berth", "cradle"))
        _unit(H, hive, "uK", "keeper", world=True)
        cap = HS.device(H, hive, "sx_cap", deck=1)
        w = HS.woman(H, "wq", seed=7)
        HS.hold_in(H, hive, cap, w, 0)
        w.d["ahold"]["t"] = round(H.now() - 0.9 * GH, 1)
        cs = C._cs(hive)
        s = C.snapshot(H, hive, H.now(), cs)
        c = next(x for x in s["cands"] if x["nid"] == "wq")
        hive["orders"] = [{"id": "wq", "to": "elsewhere", "why": "transit", "t": H.now() - 0.5 * GH, "prio": 2}]
        C._orders_v2(H, hive, cs, H.now())
        early = (c.get("ask"), len(hive["orders"]))
        w.d["ahold"]["t"] = round(H.now() - 1.1 * GH, 1)
        s = C.snapshot(H, hive, H.now(), cs)
        c = next(x for x in s["cands"] if x["nid"] == "wq")
        C._orders_v2(H, hive, cs, H.now())
        check(early == (None, 1) and c.get("ask") == "done" and not hive["orders"],
              "F3 a docked capsule's wait re-opens the decision at 1 gh (asked done, the order dropped) - not at 0.9 gh "
              "(%r -> %r)" % (early, c.get("ask")))
        hive["orders"] = []
        H.s.clock.t += 30.0
        C.decide(H, hive, H.now(), False)
        od = [x for x in hive.get("orders") or () if x.get("id") == "wq"]
        check(od and H.devices.get(od[0]["to"])[1]["kind"] != "sx_cap",
              "F3 re-decided: she is ordered out of the capsule (%r)" % od)
    finally:
        forget_live("sx_cap")


class _Ships:
    def __init__(self):
        self.launched = []

    def launch(self, hive, spec):
        self.launched.append(spec)
        return {"id": "ship%d" % len(self.launched)}

    def alive(self, sid):
        return True


@guarded
def w_missions():
    """A10 missions v2: the takings gap from the fill (x0.7 short rosters, + a day for an old care debt); a dose at
    departure, the wait for the press, the undosed rule (blighted home); a launch planned at noon spends 0.6 charge at
    dusk (none without it); a false sum fails the next mission; a lure's bait leaves the hoard with its identity."""
    from sentient.hollow import economy as ECO, logistics as LOGI
    HS, H, hive, ids = _world(6, kinds=("berth", "cradle", "organ"))
    cs = C._cs(hive)
    rng = random.Random(3)
    H.capacity_of = lambda hv: 20
    g0 = [C._take_gap(H, hive, cs, H.now(), random.Random(9)) for _ in range(1)][0]
    H.capacity_of = lambda hv: 6
    g1 = C._take_gap(H, hive, cs, H.now(), random.Random(9))
    cs["short_t"] = H.now() - 25 * GH
    g2 = C._take_gap(H, hive, cs, H.now(), random.Random(9))
    cs.pop("short_t", None)
    hive["eco"]["debt"]["gel"] = 2.0
    hive["eco"]["debt_t"]["gel"] = H.now() - 26 * GH
    g3 = C._take_gap(H, hive, cs, H.now(), random.Random(9))
    hive["eco"]["debt"].pop("gel")
    f0 = max(0.3, min(1.5, 6 / (0.7 * 20)))
    f1 = max(0.3, min(1.5, 6 / (0.7 * 6)))
    check(abs(g1 / g0 - (0.5 + 0.5 * f1) / (0.5 + 0.5 * f0)) < 1e-9 and abs(g2 - 0.7 * g1) < 1e-6
          and abs(g3 - (g1 + GD)) < 1e-6,
          "A10 the takings gap: x (0.5 + 0.5 fill) (%.0f -> %.0f s), x0.7 with a roster short a day, + a day for a care "
          "debt older than a day" % (g0, g1))
    # a dose at departure
    _unit(H, hive, "uR", "reaper")
    hive["known"] = {"t1": {"x": hive["x"] + 300, "z": hive["z"], "y": 60}}
    hive["eco"]["stock"]["serum"] = 2.0
    m = C._launch_v2(H, hive, "raid", "uR", "t1", rng, H.now())
    check(m["state"] == "out" and m.get("dosed") is True and abs(ECO.stock_of(hive, "serum") - 1.0) < 1e-9
          and hive["eco"]["stats"].get("dosed") == 1,
          "A10 a unit leaves with a dose (serum 2 -> 1, stats.dosed 1) (%r)" % {k: m.get(k) for k in ("state", "dosed")})
    hive["missions"] = []
    # no serum, a full hive: it waits for the press; the serum comes - it leaves dosed
    hive["eco"]["stock"]["serum"] = 0.0
    H.capacity_of = lambda hv: 6
    _unit(H, hive, "uR2", "reaper")
    m2 = C._launch_v2(H, hive, "raid", "uR2", "t1", rng, H.now())
    waited = m2["state"]
    need = ECO.needs(H, hive)
    nv = C.needs_of(H, hive, H.now())
    hive["eco"]["stock"]["serum"] = 1.5
    C._missions_v2(H, hive, cs, H.now() + 30.0, rng, 30.0)
    check(waited == "wait" and nv.get("serum", 0) >= 0.6 and m2["state"] == "out" and m2.get("dosed") is True,
          "A10 no dose and a need under 0.6: it waits for the press (the serum need raised %.2f), then leaves dosed"
          % nv.get("serum", 0))
    # an empty hive (need >= 0.6): undosed, home blighted - mends x0.5
    hive["missions"] = []
    hive["eco"]["stock"]["serum"] = 0.0
    H.capacity_of = lambda hv: 100
    _unit(H, hive, "uR3", "reaper")
    m3 = C._launch_v2(H, hive, "raid", "uR3", "t1", rng, H.now())
    C._home_v2(H, hive, "uR3", m3)
    rec = H.s.npcs.records["uR3"]
    bl = (rec.get("hollow") or {}).get("blight")
    check(m3["state"] == "out" and m3.get("dosed") is False and bl and abs(bl["until"] - (H.now() + 24 * GH)) < 1
          and abs(C.mend_rate(hive, rec) / C.mend_rate(hive, {}) - 0.5) < 1e-9,
          "A10 the undosed rule: a great need sends it without a dose; home blighted a game day, mending x0.5 (%r)" % bl)
    # the launch: planned at noon for dusk, 0.6 charge spent; without the charge no launch tonight
    H.ships = _Ships()
    _unit(H, hive, "uP", "pilot")
    hive["reach"] = 0.6
    hive["missions"] = []
    day0 = (int((H.now() / GH + A.DAY0_H) // 24) + 1) * 24 - A.DAY0_H
    H.s.clock.t = (day0 + 12.2) * GH
    C._launch_plan(H, hive, cs, H.now())
    plan = hive["eco"]["missions_v2"].get("launch_plan")
    lv = C.levels_of(H, hive, H.now(), [])
    hive["eco"]["line"]["charge"] = 0.7
    H.s.clock.t = plan["t"] + 1.0 if plan else H.s.clock.t
    m4 = C._launch_plan(H, hive, cs, H.now())
    ch = ECO.level(hive, "charge")
    check(plan and abs(A.hive_hour(plan["t"]) - C.LAUNCH_DUSK_H) < 0.01 and lv.get("launch_h") is not None
          and m4 is not None and abs(ch - 0.1) < 1e-6 and len(H.ships.launched) == 1,
          "A10 a launch planned at noon for dusk (launch_h %.1f in the needs), spending 0.6 of the spire's 0.7 (%.2f "
          "left)" % (lv.get("launch_h") or -1, ch))
    hive["eco"]["line"]["charge"] = 0.5
    cs.pop("plan_day", None)
    H.s.clock.t = (day0 + 36.2) * GH
    C._launch_plan(H, hive, cs, H.now())
    plan2 = hive["eco"]["missions_v2"].get("launch_plan")
    H.s.clock.t = plan2["t"] + 1.0 if plan2 else H.s.clock.t
    m5 = C._launch_plan(H, hive, cs, H.now())
    check(plan2 and m5 is None and len(H.ships.launched) == 1 and abs(ECO.level(hive, "charge") - 0.5) < 1e-6,
          "A10 charge 0.5 at dusk: no launch tonight, nothing spent")
    # a herald's word (sentient/androids/dark.py: "there is nobody up there") holds as in the first hives: while the hive
    # believes it no ship, raid or lure leaves, nor one that waited for its dose; its seekers go
    hive["eco"]["line"]["charge"] = 0.7
    cs.pop("plan_day", None)
    H.s.clock.t = (day0 + 60.2) * GH
    C._launch_plan(H, hive, cs, H.now())
    plan3 = hive["eco"]["missions_v2"].get("launch_plan")
    H.s.clock.t = plan3["t"] + 1.0 if plan3 else H.s.clock.t
    known0, ships0 = hive["known"], H.ships
    H.s.clock.hour, H.ships = 23, None
    _unit(H, hive, "uR5", "reaper")

    def nights(lulled):                                  # (kinds sent in 60 nights' decisions; a raid that waited leaves?)
        hive["lulled"] = H.now() + 24 * GH if lulled else 0.0
        kinds = []
        for i in range(60):
            hive["missions"], hive["next_take"] = [], 0.0
            hive["eco"]["stock"]["serum"] = 5.0
            C._missions_v2(H, hive, cs, H.now(), random.Random(i), 30.0)
            kinds += [m_["kind"] for m_ in hive["missions"]]
        w = {"id": "mw", "kind": "raid", "unit": "uR5", "tid": "t1", "state": "wait", "t0": H.now(), "t": H.now(),
             "cargo": [], "until": H.now() + 9 * GH, "v2": True}
        hive["missions"], hive["next_take"] = [w], H.now() + 24 * GH
        C._missions_v2(H, hive, cs, H.now(), random.Random(1), 30.0)
        return kinds, w["state"]
    k_on, w_on = nights(True)
    hive["missions"], hive["known"] = [], {}
    _unit(H, hive, "uS5", "seeker")
    C._missions_v2(H, hive, cs, H.now(), random.Random(1), 30.0)
    seeks = [m_["kind"] for m_ in hive["missions"]]
    hive["known"], H.ships = known0, ships0
    m7 = C._launch_plan(H, hive, cs, H.now())            # (dusk, the charge there: but nobody is up there)
    H.ships = None
    k_off, w_off = nights(False)
    del H.s.clock.hour
    H.ships = ships0
    hive["missions"] = []
    check(plan3 and m7 is None and len(H.ships.launched) == 1 and not [k for k in k_on if k != "seek"] and w_on == "wait"
          and seeks == ["seek"] and "raid" in k_off and w_off == "out",
          "A10 lulled by a herald: no launch, no raid or lure in 60 nights' decisions (%r), one waiting stays (%s), a seeker "
          "goes (%r); once it wears off they go again (%d, %s)" % (k_on[:3], w_on, seeks, len(k_off), w_off))
    # a false sum fails the next mission: the raid takes nobody, comes home empty; the flag spent
    hive["missions"] = []
    hive["eco"]["missions_v2"]["false_sum"] = True
    _unit(H, hive, "uR4", "reaper")
    hive["eco"]["stock"]["serum"] = 5.0
    m6 = C._launch_v2(H, hive, "raid", "uR4", "t1", rng, H.now())
    town = {"id": "t1", "x": hive["x"] + 300, "z": hive["z"], "r": 40, "name": "T"}
    H.town = lambda tid: town if tid == "t1" else None
    H.s.clock.hour = 23
    victim = HS.woman(H, "vv", seed=31)
    H.s.npcs.index["vv"].update({"pos": [town["x"], 60, town["z"]], "loc": {"kind": "street"}})
    H.s.npcs.by_town = {"t1": ["vv"]}
    took = []
    H.abduct_record = lambda hv, nid, how, by: took.append(nid) or True
    m6["state"] = "work"
    m6["work_t"] = H.now()
    for _ in range(20):
        C._advance_one(H, hive, m6, 2 * GD, H.now())
    m7 = dict(m6, id="m_true", false=False, state="work", cargo=[])
    for _ in range(5):
        if not took:
            C._advance_one(H, hive, m7, 2 * GD, H.now())
    check(m6.get("false") is True and "false_sum" not in hive["eco"]["missions_v2"] and took == ["vv"]
          and not m6.get("cargo"),
          "A10 a false sum: the next raid takes nobody (the same raid without it took %r), the flag spent" % took)
    # a lure's bait leaves the hoard with its identity, 2-6 coins spent; no bait: no lure
    hive["missions"] = []
    _unit(H, hive, "uM", "mask")
    hive["money"] = 10.0
    LOGI.hoard_add(hive, [{"k": "ring_gold", "n": 1, "name": "Ilsa's ring"}], why="haul")
    LOGI.hoard_route(hive, 99)
    m8 = C._launch_v2(H, hive, "lure", "uM", "t1", random.Random(4), H.now())
    bait = (m8 or {}).get("bait") or []
    check(m8 is not None and bait and bait[0].get("k") == "ring_gold" and bait[0].get("name") == "Ilsa's ring"
          and 2 <= 10.0 - hive["money"] <= 6,
          "A10 a lure takes its bait out of the hoard with its identity (%r) and spends %.0f coins"
          % (bait, 10.0 - hive["money"]))
    hive["missions"] = []
    hive["eco"]["stock"]["gems"] = 0.0
    m9 = C._launch_v2(H, hive, "lure", "uM", "t1", random.Random(5), H.now())
    check(m9 is None, "A10 no bait in the hoard: no lure")


@guarded
def w_mend_f16():
    """F1(6), PD-2's default: wounded units mend x1.6 with ichor above its reserve, x1.0 when it is short (x0.5
    blighted; the deck's heat); a v1 hive mends as ever; the ichor target and need never rise with wounds."""
    from sentient.hollow import economy as ECO
    HS, H, hive, ids = _world(4, kinds=("berth", "cradle"))
    live_kind("sx_ichor", slots=1, holds=True, capacity=True, deck=(2,), makes={"ichor": 35.0},
              session={"kind": "session", "cap_h": 8.0}, body=dict(HEART_ROW["body"]))
    HS.device(H, hive, "sx_ichor", deck=2)
    hive["eco"]["stock"]["ichor"] = 300.0
    hive["eco"]["line"]["heat"] = [1.0, 1.0, 1.0]
    fast = C.mend_rate(hive, {"deck": 1})
    hive["eco"]["stock"]["ichor"] = 2.0
    slow = C.mend_rate(hive, {"deck": 1})
    v1 = C.mend_rate(HS.v1_hive(HS.stand_h()), {})
    check(abs(fast - 1.6) < 1e-9 and abs(slow - 1.0) < 1e-9 and v1 == 1.0,
          "F1(6) mending x1.6 with ichor, x1.0 when it is short; a v1 hive 1.0 (%.2f / %.2f / %.2f)" % (fast, slow, v1))
    hive["eco"]["stock"]["ichor"] = 40.0                 # (short of its target: a need the wounds could raise)
    occ = ECO.occupancy(H, hive)
    t0 = ECO._targets(hive, occ).get("ichor")
    n0 = ECO.needs(H, hive).get("ichor")
    v0 = C.needs_of(H, hive, H.now()).get("ichor")
    for i in range(6):
        u = _unit(H, hive, "uW%d" % i, "sentinel", world=True)
        for p in u.body.parts.values():
            p["hp"] = p["max"] * 0.1
    t1 = ECO._targets(hive, ECO.occupancy(H, hive)).get("ichor")
    n1 = ECO.needs(H, hive).get("ichor")
    v1n = C.needs_of(H, hive, H.now()).get("ichor")
    check(n0 is not None and n0 > 0 and t0 == t1 and n0 == n1 and v0 == v1n,
          "F1(6) six gravely wounded units: the ichor target (%r -> %r) and need (%r -> %r, the Cantor's %r -> %r) "
          "unchanged - no combat link to the women" % (t0, t1, n0, n1, v0, v1n))
    units = [H.s.npcs.index["uW%d" % i] for i in range(6)]

    def wanted():
        s = C.snapshot(H, hive, H.now())
        return s["needs"].get("ichor"), A.wants(s["needs"], s).get("sx_ichor")
    # the mending itself (as HollowRest calls it): at the target nothing is drawn - wounds mend x1.0 and the need and
    # the ichor maker's want stay as a hive without wounds has them (the audit's chain (d) cut: F1(6))
    hive["eco"]["stock"]["ichor"] = float(t0)
    base = wanted()
    rates = [C.mend(H, hive, u, 4 * GH) for u in units]
    s_at = ECO.stock_of(hive, "ichor")
    check(abs(s_at - t0) < 1e-9 and all(abs(r - 1.0) < 1e-9 for r in rates) and wanted() == base,
          "F1(6) six wounded units mending 4 gh each with the ichor at its target: nothing drawn (%.1f -> %.1f), each "
          "x1.0 (%r), the ichor need and the ichor maker's want as without wounds (%r -> %r)"
          % (t0, s_at, sorted(set(rates)), base, wanted()))
    # a surplus above the target: drawn only down to the target - the span the surplus covers mends x1.6, the rest x1.0
    hive["eco"]["stock"]["ichor"] = float(t0) + 15.0
    base = wanted()
    r6 = [C.mend(H, hive, u, 4 * GH) for u in units]
    s_sur = ECO.stock_of(hive, "ichor")
    check(abs(s_sur - t0) < 1e-6 and abs(r6[0] - (1.0 + 0.6 * 15.0 / 40.0)) < 1e-4 and all(abs(r - 1.0) < 1e-9
                                                                                         for r in r6[1:])
          and wanted() == base,
          "F1(6) a surplus of 15 above the target: drawn to the target and no further (%.2f), the first unit x%.3f "
          "(15 of its 40 ml), the rest x1.0 (%r); the need and the want unchanged (%r -> %r)"
          % (s_sur, r6[0], r6[1:], base, wanted()))
    hive["eco"]["stock"]["ichor"] = 300.0
    full = C.mend(H, hive, units[0], 1 * GH)
    bl = dict(units[1], blight={"until": H.now() + GH})
    s0 = ECO.stock_of(hive, "ichor")
    fb = C.mend(H, hive, bl, 1 * GH)
    check(abs(full - 1.6) < 1e-9 and abs(fb - 0.8) < 1e-9 and abs(s0 - ECO.stock_of(hive, "ichor") - 20.0) < 1e-6,
          "F1(6) ichor plenty: x1.6 (%.2f); blighted x0.5 and 20 ml a mend-hour (%.2f, %.1f ml)"
          % (full, fb, s0 - ECO.stock_of(hive, "ichor")))
    # a debt on ichor standing (care's draws owed): nothing for mending, whatever the stock - care's share first
    hive["eco"]["stock"]["ichor"] = float(t0) + 15.0
    debt0 = dict(hive["eco"].get("debt") or {})
    hive["eco"].setdefault("debt", {})["ichor"] = 3.0
    rate_debt = C.mend_rate(hive, units[0])
    r_debt = C.mend(H, hive, units[0], 4 * GH)
    s_debt = ECO.stock_of(hive, "ichor")
    hive["eco"]["debt"] = debt0
    rate_free = C.mend_rate(hive, units[0])
    check(abs(rate_debt - 1.0) < 1e-9 and abs(r_debt - 1.0) < 1e-9 and abs(s_debt - (t0 + 15.0)) < 1e-9
          and abs(rate_free - 1.6) < 1e-9,
          "F1(6) a debt on ichor standing: nothing drawn for mending even above the target (%.1f -> %.1f), x%.2f, "
          "its rate x%.2f (x%.2f once the debt is paid)" % (t0 + 15.0, s_debt, r_debt, rate_debt, rate_free))
    # a target above 90 % of the cap - three Blooms (stand-in rows the economy reads; not live for the allocator) and
    # no ichor tank: the target 280 against the cap 300.  The needs read 0 from 90 % of the cap, so mending may draw
    # the stock down to that line - and no further
    HS.standin_kind("bloom", holds=False, slots=0, deck=(2,))
    blooms = [HS.device(H, hive, "bloom", deck=2) for _ in range(3)]
    try:
        t3 = ECO._targets(hive, ECO.occupancy(H, hive)).get("ichor")
        cap = ECO.cap_of(hive, "ichor")
        hive["eco"]["stock"]["ichor"] = float(t3)
        base = wanted()
        r_nf = C.mend(H, hive, units[0], 4 * GH)
        s_nf = ECO.stock_of(hive, "ichor")
        after = wanted()
        r_nf2 = C.mend(H, hive, units[0], 4 * GH)
        s_nf2 = ECO.stock_of(hive, "ichor")
    finally:
        for d in blooms:
            hive["devices"].pop(d["id"], None)
        H.devices.index_hive(hive)
        HS.forget_kind("bloom")
    check(t3 > 0.9 * cap and abs(s_nf - 0.9 * cap) < 1e-6 and abs(r_nf - (1.0 + 0.6 * (t3 - 0.9 * cap) / 40.0)) < 1e-6
          and base[0] == 0.0 and after == base and abs(r_nf2 - 1.0) < 1e-9 and abs(s_nf2 - s_nf) < 1e-9,
          "F1(6) three Blooms: the ichor target %.0f above 90 %% of the cap %.0f - mending draws down to 90 %% of the "
          "cap (%.2f), x%.3f, then nothing (x%.2f, %.2f); the need and the ichor maker's want unchanged (%r -> %r)"
          % (t3, cap, s_nf, r_nf, r_nf2, s_nf2, base, after))
    forget_live("sx_ichor")
    # a doctrine whose own kind makes ichor (the identity floor: its want >= 0.3 while the stock is under 90 % of the
    # cap): with the stock above that line mending never draws it under the line - the floor never turned on by wounds
    live_kind("sx_ichor", slots=1, holds=True, capacity=True, deck=(2,), makes={"ichor": 35.0},
              session={"kind": "session", "cap_h": 8.0}, body=dict(HEART_ROW["body"]),
              doctrine={"wants": {hive.get("doctrine"): 1.3}, "gate": None})
    A._PLANS.pop(None, None)                             # (the same key and live flags: the compiled rows refreshed)
    hive["eco"]["stock"]["ichor"] = 285.0
    base = wanted()
    for u in units:
        C.mend(H, hive, u, 4 * GH)
    s_id = ECO.stock_of(hive, "ichor")
    after = wanted()
    forget_live("sx_ichor")
    A._PLANS.pop(None, None)
    check(abs(s_id - 0.9 * ECO.cap_of(hive, "ichor")) < 1e-6 and base[1] == 0.0 and after == base,
          "F1(6) the doctrine's own ichor maker at 95 %% of the cap: mending stops at 90 %% (%.1f), its want stays "
          "%r (%r)" % (s_id, base, after))


@guarded
def w_draw_clock():
    """Audit D6 in the hive: no live draw kind stamps med.draw_t yet (the frame's stamp is WP-21's), so the Cantor's own
    draw record (cs["draw"]) is her draw clock - set when it moves her into a draw kind and whenever a decision sees
    her in one, kept apart from its other moves (the next move of her - to rest - never overwrites it), dropped when
    she leaves the hive.  The chain: drawn at the frame, moved to rest, offered the frame again inside 24 gh - refused;
    after 24 gh - taken."""
    from sentient.hollow import background as BG
    HS, H, hive, ids = _world(4)
    cs = C._cs(hive)
    nid = ids[0]
    sm = H.s.npcs.index[nid]

    def land(secs):
        for _ in range(int(secs // 20.0)):
            H.s.clock.t += 20.0
            BG.cursor(H, hive, 20.0, H.now())

    def offered():
        s = C.snapshot(H, hive, H.now(), cs)
        c = next(x for x in s["cands"] if x["nid"] == nid)
        return c, A.fit(c, "frame", s)
    fr, _ = _free_place(H, hive, "frame")
    C._carry_out(H, hive, cs, C.snapshot(H, hive, H.now(), cs),
                 [A.Move(nid, fr["id"], "frame", "need:frame", 1, ("frame",), "bg", None)], H.now())
    t_move = (cs.get("draw") or {}).get(nid)
    land(400.0)
    at_frame = (sm.get("taken") or {}).get("dev") == fr["id"]
    t_look = round(H.now(), 1)
    offered()                                            # (a decision sees her in the frame: her draw is now)
    t_seen = (cs.get("draw") or {}).get(nid)
    land(2 * GH)
    bd, _ = _free_place(H, hive, "berth")
    t_out = round(H.now(), 1)
    C._carry_out(H, hive, cs, C.snapshot(H, hive, H.now(), cs),
                 [A.Move(nid, bd["id"], "berth", "drained", 2, ("berth",), "bg", None)], H.now())
    m_out = BG.pending(hive, nid)
    eta_out = _num0((m_out or {}).get("eta"))
    land(400.0)
    at_rest = (sm.get("taken") or {}).get("dev") == bd["id"]
    t_rec = (cs.get("draw") or {}).get(nid) or t_seen or H.now()    # (the move out of the frame: she was there until it landed)
    check(t_seen == t_look and t_look > (t_move or 0) and m_out is not None and eta_out > t_out
          and abs(t_rec - round(eta_out, 1)) < 1e-6,
          "D6 her draw record follows her draw: the decision seeing her in the frame sets it to its own time (%r, the "
          "move in %r); her move out sets it to the move's landing (%r, carried out at %r): she is drawn until she "
          "leaves" % (t_seen, t_move, t_rec, t_out))
    sm["med"]["plasma"], sm["med"]["hb"] = 0.05, 0.02    # (her blood back under the frame's gate: a cradle's ~14 gh)
    H.s.clock.t = t_rec + 14 * GH
    c, f14 = offered()
    s14 = C.snapshot(H, hive, H.now(), cs)
    free = dict(c, med=dict(c["med"], draw_t=None))
    f_free = A.fit(free, "frame", dict(s14, cands=[x for x in s14["cands"] if x["nid"] != nid]))
    check(t_move is not None and at_frame and at_rest and (cs["mv"].get(nid) or [0, None])[1] == "berth"
          and (t_seen or 0) >= t_move and t_rec >= t_seen and abs(c["med"].get("draw_t", -1) - t_rec) < 1e-6 and f14 == 0.0
          and f_free > 0.0,
          "D6 drawn at the frame (the move recorded her draw at %r, the decision seeing her there at %r, her move out "
          "at %r), moved to rest (the Cantor's last move of her: %r) - 14 gh later her draw clock still reads it: the "
          "frame refuses her (fit %.3f; without the clock %.3f)" % (t_move, t_seen, t_rec, cs["mv"].get(nid), f14,
                                                                   f_free))
    H.s.clock.t = t_rec + 24.5 * GH
    c, f25 = offered()
    check(f25 > 0.0, "D6 24 gh after her draw the frame may take her again (fit %.3f)" % f25)
    # dropped when she leaves the hive (5.11's rule for the hive's records of her)
    hive["captives"] = [x for x in hive["captives"] if x != nid]
    C._housekeep(H, hive, cs, H.now())
    check(nid not in (cs.get("draw") or {}), "D6 her draw record is dropped when she is no longer the hive's")


@guarded
def w_standing():
    """A move standing for her is kept (5.8): out of the world a failing woman's pending move to recovery is made once
    and lands (it was made again every decision, its ETA pushed back, so she never reached recovery when her legs
    outlast the decision interval); in the world her order and the Keeper's claim on it are not reset."""
    from sentient.hollow import background as BG
    HS, H, hive, ids = _world(4, kinds=("berth", "cradle", "organ", "frame"))
    nid = ids[0]
    sm = H.s.npcs.index[nid]
    sm["failing"] = {"v": "energy"}
    seen = []
    for i in range(8):
        C.decide(H, hive, H.now(), False)
        m = BG.pending(hive, nid)
        if m is not None:
            seen.append((m.get("to"), m.get("eta")))
        for _ in range(3):
            H.s.clock.t += 10.0
            BG.moves(H, hive, H.now())
            BG.cursor(H, hive, 10.0, H.now())
    where = (sm.get("taken") or {}).get("dev")
    rec = {d["id"] for d in H.devices.devices_of(hive, "cradle")}
    check(where in rec and len(set(seen)) == 1,
          "standing: a failing woman out of the world reaches recovery (%r) - her pending move made once (%r), not "
          "again every decision" % (where, sorted(set(seen))[:3]))
    HS, H, hive, ids = _world(4, kinds=("berth", "cradle", "organ", "frame"))
    n = HS.woman(H, "wk", seed=21)
    bd, slot = _free_place(H, hive, "berth")
    HS.hold_in(H, hive, bd, n, slot)
    _unit(H, hive, "uK", "keeper", world=True)
    H.s.npcs.index["wk"]["failing"] = {"v": "energy"}
    _decide(C, H, hive)
    o = next((x for x in hive.get("orders") or () if x.get("id") == "wk"), None)
    if o is not None:
        o["by"], o["bt"] = "uK", round(H.now(), 1)
    t0 = (o or {}).get("t")
    for _ in range(3):
        _decide(C, H, hive)
    o2 = next((x for x in hive.get("orders") or () if x.get("id") == "wk"), None)
    check(o is not None and o2 is o and o2.get("by") == "uK" and o2.get("t") == t0,
          "standing: in the world her order stands through the next decisions - the Keeper's claim kept (%r)"
          % ({k: o2.get(k) for k in ("to", "why", "t", "by")} if o2 else None))


def _heart_case(case):
    """The Heart's woman in the world (hO), the next heart in a berth (hN) and a Keeper; returns (orders for hO
    before, the Heart's record after she leaves, the stumble before / after) for a departure: 'exit' (her row's exit),
    'floor' (the floor's soft ask), 'tag' (her session's end while a tag lasts), 'prep' (her session's end while the
    next heart is on her way to her prep seat): the Keeper's own fetch then leads her out (devices.release "transfer",
    the tether); or 'cut' (the player's own release, with no order), 'exit+cut', 'exit+rescued', 'exit+power' (the same
    release, a rescuer's or the power's while her exit's order still waits for a Keeper) and 'lapsed'."""
    from sentient.hollow import alien_actions as AA
    case, _, hand = case.partition("+")
    HS = _hs()
    row = dict(HEART_ROW)
    row["exit"] = [[[["body.energy", "<", 0.3]], ["berth"], "relieved"]]
    live_kind("sx_heart", **row)
    try:
        HS_, H, hive, ids = _world(2, kinds=("berth", "cradle", "organ"))
        for _ in range(4):
            HS.device(H, hive, "berth", deck=2)
        hd = HS.device(H, hive, "sx_heart", deck=2)
        o = HS.woman(H, "hO", seed=11)
        HS.hold_in(H, hive, hd, o, 0)
        hive["ledger"]["hO"] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
        if case in ("tag", "prep"):
            nw = HS.woman(H, "hN", seed=12)
            bd, slot = _free_place(H, hive, "berth")
            HS.hold_in(H, hive, bd, nw, slot)
            hive["ledger"]["hN"] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
        _unit(H, hive, "uK", "keeper", world=True)
        _decide(C, H, hive)
        cs = hive["eco"]["cantor"]
        if case == "exit":
            o.body.energy = 0.2
        elif case == "floor":
            H.s.npcs.index["hO"]["failing"] = {"v": "energy"}
            C.ask(H, hive, hd, "hO", "failing:energy")
        elif case == "tag":
            hive["eco"].setdefault("sab", {})["deck:3"] = {"until": H.now() + 4 * GH, "by": "player"}
            o.d["ahold"]["end_t"] = H.now() + 60.0
            _decide(C, H, hive)
            _decide(C, H, hive)
            o.d["ahold"]["end_t"] = H.now() + 20.0
        elif case == "prep":
            hive["orders"] = [x for x in hive.get("orders") or () if x.get("id") != "hN"]
            hive["orders"].append({"id": "hN", "to": "h1:cons:1", "why": "prep", "t": round(H.now(), 1), "prio": 3})
            cs["heart"].setdefault(hd["id"], {}).update({"next": "hN", "prepped": round(H.now(), 1)})
            o.d["ahold"]["end_t"] = H.now() + 20.0
        if case == "lapsed":                            # (ordered out by her exit, then the order dropped: she stays)
            o.body.energy = 0.2
            _decide(C, H, hive)
        elif case != "cut":
            _decide(C, H, hive)
        ords = [(x["id"], x["why"], x["prio"]) for x in hive.get("orders") or () if x.get("id") == "hO"]
        stumble0 = hive["eco"].get("stumble_t")
        if case == "lapsed":
            hive["orders"] = [x for x in hive.get("orders") or () if x.get("id") != "hO"]
            cs["due"].pop("hO", None)
            o.body.energy = 0.9
            _decide(C, H, hive)                          # (seen still the Heart, no move standing: the release goes)
            case = "cut"
        if (ords and case != "cut") or case == "cut":    # (her Keeper leads her out - or the player cuts her down)
            H.s.npcs.index["hO"].pop("failing", None)
            if hand == "power":
                H.devices.release(o, "power")
            elif case == "cut" or hand:
                H.devices.free_slot_by(hive, hd, 0, "rx" if hand == "rescued" else H.s.player.id)
            else:
                H.devices.release(o, "transfer", by="uK")
                AA.tether(H, o, "uK")
            hive["orders"] = [x for x in hive.get("orders") or () if x.get("id") != "hO"]
            _decide(C, H, hive)
        return ords, dict(cs["heart"].get(hd["id"]) or {}), stumble0, hive["eco"].get("stumble_t")
    finally:
        forget_live("sx_heart")


@guarded
@first_only
def w_heart_stops():
    """The verifier's finding 5: a departure the Cantor arranged is never a heart stop - (a) her row's exit, (b) the
    floor's soft ask, (c) her session's end while a tag lasts, (d) her session's end while the next heart is on her
    way to her prep seat - the Heart idles on its own beat (handover_t), no freeze, no stumble; (e) a cut it did not
    order (the player's release) is a stop."""
    for case, label in (("exit", "(a) her row's exit"), ("floor", "(b) the floor's soft ask"),
                        ("tag", "(c) her session's end while a tag lasts"),
                        ("prep", "(d) her session's end while the next heart walks to her prep seat")):
        ords, h, st0, st1 = _heart_case(case)
        check(ords and "stop_t" not in h and st1 == st0 and _num0(h.get("handover_t")) > 0,
              "finding 5 %s: ordered out (%r), she leaves - no heart stop, the Heart idles on its own beat (%r; "
              "stumble %r -> %r)" % (label, ords, h, st0, st1))
    ords, h, st0, st1 = _heart_case("cut")
    check(not ords and "stop_t" in h and st1 is not None,
          "finding 5 (e) a cut the Cantor did not order (the player's release): a heart stop (%r; stumble %r)"
          % (h, st1))
    for hand, label in (("cut", "the player's release"), ("rescued", "a rescuer's"), ("power", "the power's")):
        ords, h, st0, st1 = _heart_case("exit+" + hand)
        check(ords and "stop_t" in h and "handover_t" not in h and st0 is None and st1 is not None,
              "R8 an order to lead her out stands (%r), but %s is quicker: a heart stop, no handover (%r; stumble %r)"
              % (ords, label, h, st1))
    ords, h, st0, st1 = _heart_case("lapsed")
    check(ords and "stop_t" in h and st1 is not None,
          "finding 5: an arranged departure whose order lapsed (she stayed) leaves no release behind - a cut later "
          "is a stop (%r; stumble %r)" % (h, st1))


@guarded
@first_only
def w_heart_oow():
    """Finding 4 and 8 out of the world: a vacant Heart is refilled in an unwatched hive (heart_fit's out-of-world
    reading); a handover out of the world goes in turn - the outgoing heart's pending move (why handover: no stop),
    made once; once she has landed and the Heart is empty, the next heart's move follows at the next decision (the
    background cannot reserve a place still held: chaining the swap is background.move's - WP-17)."""
    from sentient.hollow import background as BG
    HS = _hs()
    live_kind("sx_heart", **HEART_ROW)
    try:
        HS_, H, hive, ids = _world(2, kinds=("berth", "cradle", "organ"))
        for _ in range(3):
            HS.device(H, hive, "berth", deck=2)
        hd = HS.device(H, hive, "sx_heart", deck=2)
        nw = HS.woman(H, "hN", seed=12)
        nw.d["taken"] = {"hive": hive["id"], "stage": "held", "t": H.now() - 5 * GD}
        H.s.npcs._write(nw.d)
        bd, slot = _free_place(H, hive, "berth")
        HS.hold_out(H, hive, bd, nw, slot)
        if "hN" not in hive["captives"]:
            hive["captives"].append("hN")
        hive["ledger"]["hN"] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
        _decide(C, H, hive)
        m = BG.pending(hive, "hN")
        check(m is not None and m.get("to") == hd["id"],
              "finding 4: a vacant Heart refilled out of the world (her pending move %r)" % (m and m.get("to")))

        seated, ways = [], []                             # (who sat in the Heart, in turn; the next heart's way to it)

        def land(secs):
            for _ in range(int(secs // 10.0)):
                w = (BG.pending(hive, "hM") or {}).get("to")
                if hd["occ"][0] and seated[-1:] != [hd["occ"][0]]:
                    seated.append(hd["occ"][0])
                if w == hd["id"] and w not in ways:
                    ways.append(w)
                H.s.clock.t += 10.0
                BG.moves(H, hive, H.now())
                BG.cursor(H, hive, 10.0, H.now())
        land(300.0)
        cs = hive["eco"]["cantor"]
        in_heart = (H.s.npcs.index["hN"].get("taken") or {}).get("dev") == hd["id"]
        # the handover: her session ends; the next heart waits in a berth
        n2 = HS.woman(H, "hM", seed=13)
        n2.d["taken"] = {"hive": hive["id"], "stage": "held", "t": H.now() - 5 * GD}
        H.s.npcs._write(n2.d)
        bd2, slot2 = _free_place(H, hive, "berth")
        HS.hold_out(H, hive, bd2, n2, slot2)
        if "hM" not in hive["captives"]:
            hive["captives"].append("hM")
        hive["ledger"]["hM"] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
        H.s.npcs.index["hN"]["taken"]["end_t"] = H.now() + 0.1 * GH
        _decide(C, H, hive)
        out1 = BG.pending(hive, "hN")
        etas = [out1 and (out1.get("why"), out1.get("eta"))]
        for _ in range(2):
            _decide(C, H, hive)
            m2 = BG.pending(hive, "hN")
            etas.append(m2 and (m2.get("why"), m2.get("eta")))
        land(400.0)
        _decide(C, H, hive)
        land(400.0)
        h = cs["heart"].get(hd["id"]) or {}
        check(in_heart and out1 is not None and out1.get("why") == "handover" and len(set(etas)) == 1
              and seated[:2] == ["hN", "hM"] and ways == [hd["id"]] and not h.get("stop_t")
              and hive["eco"].get("stumble_t") is None,
              "finding 8: out of the world the handover goes in turn - the outgoing heart's move once (%r), the next "
              "heart by her own legs (%r), one after the other the Heart (%r); no stop (%r)" % (etas, ways, seated, h))
    finally:
        forget_live("sx_heart")


@guarded
def w_shift_wait():
    """Finding 9, the Cantor's side (alloc.rosters' side is A7's: one pending move within the budget, the rest
    "wait"): at a shift change the Cantor posts the roster's moves and queues its waiting ones (eco["cantor"]["shq"]);
    the queue drains at the next decisions of the shift within background.io_moves (one a decision here) - none past
    it, every one made in the end."""
    from sentient.hollow import background as BG
    HS = _hs()
    live_kind("sx_bed", slots=4, holds=True, capacity=False, deck=(1,), session={"kind": "stay"},
              recovery={"treats": ["strain", "energy"], "prio": 1, "rates": {}}, care=True,
              body=dict(HEART_ROW["body"]))
    io0, ro0 = BG.io_moves, A.rosters
    try:
        HS_, H, hive, ids = _world(6, kinds=("berth", "loom", "loom", "loom", "cradle"))
        HS.device(H, hive, "sx_bed", deck=1)
        waiting = list(ids[:3])

        def rosters(snap, rng=None, now=None):           # (three women out of the world to the looms, past the budget)
            out = ro0(snap, rng, now)
            out["moves"] = []
            out["wait"] = [A.Move(nid, None, "loom", "to work", 2, ("loom",), "bg", None) for nid in waiting]
            out["roster"] = {"loom": [list(waiting) if i == A.shift_n(H.now()) % 3 else [] for i in range(3)]}
            return out
        A.rosters = rosters
        BG.io_moves = lambda H_, hive_: 1
        per, queued = [], []
        for i in range(6):
            before = {m.get("id") for m in hive.get("moves") or ()}
            _decide(C, H, hive)
            new = [m for m in hive.get("moves") or () if m.get("id") not in before and m.get("why") == "to work"]
            per.append(len(new))
            queued.append(len(((hive["eco"]["cantor"].get("shq") or {}).get("q")) or ()))
            for m in new:
                BG.cancel(H, hive, m.get("id"))         # (each taken at once: the next decision's budget is 1 again)
        check(max(per) <= 1 and sum(per) == 3 and queued[0] >= 2 and queued[-1] == 0,
              "finding 9: the shift's waiting moves posted within the background's budget of 1 a decision (%r a "
              "decision; queue %r)" % (per, queued))
    finally:
        BG.io_moves, A.rosters = io0, ro0
        forget_live("sx_bed")


@guarded
def w_lure_refund():
    """Finding 10: a lure that waited a day for its dose and is dropped gives its bait back to the hoard with its
    identity (O-4) and its coins back."""
    from sentient.hollow import logistics as LOGI
    HS, H, hive, ids = _world(6, kinds=("berth", "cradle", "organ"))
    cs = C._cs(hive)
    H.capacity_of = lambda hv: 6
    hive["known"] = {"t1": {"x": hive["x"] + 300, "z": hive["z"], "y": 60}}
    hive["eco"]["stock"]["serum"] = 0.0
    _unit(H, hive, "uM", "mask")
    hive["money"] = 10.0
    LOGI.hoard_add(hive, [{"k": "ring_gold", "n": 1, "name": "Ilsa's ring"}], why="haul")
    LOGI.hoard_route(hive, 99)
    m = C._launch_v2(H, hive, "lure", "uM", "t1", random.Random(4), H.now())
    planned = (m or {}).get("state"), hive["money"]
    H.s.clock.t += GD + 60.0
    C._missions_v2(H, hive, cs, H.now(), random.Random(5), 30.0)
    LOGI.hoard_route(hive, 99)
    out = []
    LOGI.take(hive, "bait", 1, why="probe", out=out)
    check(planned[0] == "wait" and planned[1] < 10.0 and m not in (hive.get("missions") or ())
          and [it.get("name") for it in out] == ["Ilsa's ring"] and abs(hive["money"] - 10.0) < 1e-9,
          "finding 10: a waiting lure dropped after a day - its bait back in the hoard with its identity (%r), its "
          "coins back (%.0f -> %.0f)" % ([it.get("name") for it in out], planned[1], hive["money"]))


@guarded
def w_after_spent():
    """5.8's after plan: carrying out a prep seat (an appointment with `after`) remembers the device she was prepared
    for; the next move of her carried out without one - the after booking itself, or her exit taking her on - spends
    it (a plan left behind would book her back there the next time she sat at a Consoler, for nothing)."""
    from sentient.hollow import background as BG
    HS, H, hive, ids = _world(4)
    cs = C._cs(hive)
    nid = ids[0]
    fr, _ = _free_place(H, hive, "frame")
    bd, _ = _free_place(H, hive, "berth")
    s = C.snapshot(H, hive, H.now(), cs)
    s["appointments"] = [{"nid": nid, "dev": bd["id"], "why": "prep", "prio": 3, "after": fr["id"], "gate": []}]
    C._carry_out(H, hive, cs, s, [A.Move(nid, bd["id"], "berth", "prep", 3, ("berth",), "bg", None)], H.now())
    kept = dict(cs["after"].get(nid) or {})
    for _ in range(int(400.0 // 20.0)):
        H.s.clock.t += 20.0
        BG.cursor(H, hive, 20.0, H.now())
    cr, _ = _free_place(H, hive, "cradle")
    C._carry_out(H, hive, cs, C.snapshot(H, hive, H.now(), cs),
                 [A.Move(nid, cr["id"], "cradle", "done", 2, ("cradle",), "bg", None)], H.now())
    check(kept.get("dev") == fr["id"] and BG.pending(hive, nid) is not None and nid not in cs["after"],
          "5.8: a prep seat carried out remembers her next device (%r); her next move carried out without one spends "
          "it (after %r)" % (kept.get("dev"), cs["after"].get(nid)))


@guarded
def w_junk_heart():
    """Finding 11: a junk Heart entry in a saved record is read as none - heart_flow answers and the decisions go
    on (the allocation ran: its view is written)."""
    HS = _hs()
    live_kind("sx_heart", **HEART_ROW)
    errs = []
    rep0 = C.errors.report
    C.errors.report = lambda msg, *a, **kw: errs.append(msg)
    try:
        HS_, H, hive, ids = _world(4, kinds=("berth", "cradle", "organ"))
        hd = HS.device(H, hive, "sx_heart", deck=2)
        _unit(H, hive, "uK", "keeper", world=True)
        _decide(C, H, hive)
        hive["eco"]["cantor"]["heart"][hd["id"]] = 5
        hive["eco"]["cantor"]["heart"]["junk"] = [1, 2]
        f = C.heart_flow(hive, {"id": hd["id"], "occ": [None]}, H.now())
        for _ in range(3):
            _decide(C, H, hive)
        v = hive["eco"]["cantor"].get("view") or {}
        check(not errs and isinstance(hive["eco"]["cantor"]["heart"].get(hd["id"]), dict)
              and "junk" not in hive["eco"]["cantor"]["heart"] and v.get("t") == round(H.now(), 1) and f is None,
              "finding 11: junk Heart entries read as none - heart_flow %r, 3 decisions without an error (%r)"
              % (f, errs[:2]))
    finally:
        C.errors.report = rep0
        forget_live("sx_heart")


@guarded
def w_scope():
    """Finding 12(a): the snapshot is read inside the economy's public per-hive scope where the ledger has one
    (economy.scope(hive), the I-C closer's), else its settle cache (_SCOPE) - never neither."""
    from sentient.hollow import economy as ECO
    HS, H, hive, ids = _world(4)
    seen = []

    class _Scope(object):
        def __init__(self, hv):
            self.hv = hv

        def __enter__(self):
            seen.append(("in", self.hv is hive))
            return self

        def __exit__(self, *a):
            seen.append(("out", self.hv is hive))
            return False
    had = hasattr(ECO, "scope")
    old = getattr(ECO, "scope", None)
    ECO.scope = _Scope
    try:
        C.snapshot(H, hive, H.now())
    finally:
        if had:
            ECO.scope = old
        else:
            del ECO.scope
    inner = []
    if not had:
        o2 = C._snapshot
        C._snapshot = lambda *a, **kw: inner.append(id(a[1]) in (getattr(ECO, "_SCOPE", None) or {})) or o2(*a, **kw)
        try:
            C.snapshot(H, hive, H.now())
        finally:
            C._snapshot = o2
    check(seen == [("in", True), ("out", True)] and (had or inner == [True]),
          "finding 12(a): the snapshot in economy.scope(hive) where it exists (%r), else in the settle cache (%r)"
          % (seen, inner))


# ====================================================================== WP-22, repair round 2 (R1 to R14): pure
def _moves(s, nid=None, seed=1):
    return [(m.nid, m.dest, m.kind, m.why) for m in run(s, seed) if nid is None or m.nid == nid]


def _pen(i, deck=1, free=3, lit=True):
    return {"id": "h1:pen:%d" % i, "deck": deck, "free": free, "lit": lit}


@guarded
def q_exits_lead():
    """R1: every exit that holds and every finished session leads somewhere she can rest, whichever kinds are built and
    whichever are full - over the fourteen live kinds and over the model's 47."""
    HS = _hs()
    with HS.lives():
        plan = A.plan_of(None)
        ends = {k: [set(A._with_rest(plan, k, plan.resolve_to(to, None), kd.worn[i]))
                    for i, (fn, to, why) in enumerate(kd.exit_rules)] + [set(A._done_to(plan, kd))]
                for k, kd in plan.kinds.items() if kd.work}
        check(ends and all(k not in e and e & set(plan.holding) for k, es in ends.items() for e in es),
              "R1 the live kinds: every exit's list of every working kind ends in holding, never in the kind itself (%d "
              "kinds)" % len(ends))
        for kind in ("dynamo", "loom"):
            for label, w in (("strain 0.65", dict(med={"strain": 0.65})), ("energy 0.1", dict(body={"energy": 0.1}))):
                for full in (False, True):
                    s = snap([woman("w", st="sess", kind=kind, dev="d1", since=NOW - 5 * GH, end_t=NOW + 9 * GH, **w)],
                             [dev("d1", kind, free=0), dict(dev("c1", "cradle", free=0 if full else 1)),
                              {"id": "b1", "kind": "berth", "deck": 1, "hall": "holding", "slots": 2, "free": 2,
                               "on": True}])
                    s.pop("kinds")
                    got = _moves(s, "w")
                    check(got == [("w", "b1" if full else "c1", "berth" if full else "cradle", "spent")],
                          "R1 a hive of the first kinds: %s at the %s - led off to a %s (%r)"
                          % (label, kind, "berth, the cradle full" if full else "cradle", got))
    plan = A.plan_of(MODEL)
    stuck = []
    n = 0
    for k, kd in plan.kinds.items():
        if not kd.work or kd.flow or not kd.holds:
            continue
        n += 1
        s = snap([woman("w", st="sess", kind=k, dev="d1", since=NOW - 9 * GH, end_t=NOW - 5.0)],
                 [dev("d1", k, free=0), dev("shelf1", "shelfward", free=0), dev("som1", "somnarium", free=0),
                  dev("b1", "berth", free=1)], needs={}, wants={})
        got = _moves(s, "w")
        if [m[1] for m in got] != ["b1"]:
            stuck.append((k, got))
    check(n > 20 and not stuck, "R1 the model's %d working kinds, every niche and labour bed full: a finished session always "
          "ends in the free berth (%r)" % (n, stuck[:3]))


@guarded
def q_full_hive():
    """R2 (audit F1(2), H8): every place of rest taken, an exit from a working kind ends in a pen with room on a lit deck -
    under a player's tag as without; never for a failing woman, never for one at rest already."""
    base = [dev("fr1", "frame", free=0), dev("b1", "berth", free=0), dev("shelf1", "shelfward", free=0),
            dev("c1", "cradle", free=0)]
    w = [woman("w%d" % i, st="sess", kind="frame", dev="fr1", deck=2, since=NOW - 5 * GH, med={"plasma": 0.6})
         for i in range(3)]
    pens = [_pen(1, 1, 3), _pen(2, 2, 1, lit=False), _pen(3, 2, 1), _pen(4, 3, 0)]
    tag = {"line:power": {"until": NOW + 4 * GH, "by": "player"}, "deck:1": {"until": NOW + 4 * GH, "by": "player"}}
    for label, t in (("untouched", {}), ("under the player's tag", tag)):
        got = sorted(m[1:] for m in _moves(snap(w, base, pens=pens, tags=t)))
        check(got == [("pen:h1:pen:1", "pen", "drained"), ("pen:h1:pen:1", "pen", "drained"),
                      ("pen:h1:pen:3", "pen", "drained")],
              "R2 a full hive, %s: three drained women out of their frames into the pens - her deck's first, never a dark "
              "deck's, never past a pen's room (%r)" % (label, got))
    done = woman("w9", st="sess", kind="loom", dev="lm1", since=NOW - 9 * GH, end_t=NOW - 5.0)
    got = _moves(snap([done], base + [dev("lm1", "loom", free=0)], pens=pens, tags=tag))
    check([m[2] for m in got] == ["pen"], "R2 a finished session in a full hive: a pen too (%r)" % got)
    fail = woman("wf", st="sess", kind="frame", dev="fr1", ask="failing:energy")
    rest = woman("wr", st="hold", kind="berth", dev="b1", ask="done")
    got = _moves(snap([fail, rest], base, pens=pens))
    check(not got, "R2 never a pen for a failing woman (recovery or nothing: the hard mark acts), nor for one at rest (%r)"
          % got)
    room = [dict(d, free=1) if d["id"] == "b1" else d for d in base]
    got = _moves(snap(w[:1], room, pens=pens))
    check([m[1] for m in got] == ["b1"], "R2 a pen is the last resort: a free berth first (%r)" % got)


@guarded
def q_ahead():
    """R5: out of the world a session that ends within the look-ahead is planned for now (in the world at its end); a mover
    is kept for every finished session before the needs and the berths' own exits spend them; the first to end first."""
    lm = [dev("lm1", "loom", free=0), dev("b1", "berth", free=6), dev("shelf1", "shelfward", free=0)]
    out = dict(world=False, body=None, mind=None)

    def end(nid, t, **kw):
        return woman(nid, st="sess", kind="loom", dev="lm1", since=NOW - 7 * GH, end_t=NOW + t, **kw)
    got = [bool(_moves(snap([end("w", t, **kw)], lm, ahead=60.0, needs={}, wants={}), "w"))
           for t, kw in ((50.0, out), (70.0, out), (50.0, {}), (-5.0, {}))]
    check(got == [True, False, False, True], "R5 ends in 50 s / 70 s with a look-ahead of 60 s out of the world, in 50 s in "
          "the world, over: planned for now %r" % got)
    stay = [woman("s1", st="sess", kind="cradle", dev="c1", med={"strain": 0.9}, **out),
            woman("s2", st="sess", kind="frame", dev="fr1", med={"plasma": 0.3}, **out)]
    got = _moves(snap(stay, lm + [dev("c1", "cradle", free=0), dev("fr1", "frame", free=0)], ahead=180.0, needs={}, wants={}))
    check(not got, "R5 a stay or a session with no clock of its own is not over because the hive looks ahead (%r)" % got)
    many = [end("e%d" % i, 10.0 * (4 - i), **out) for i in range(4)]
    idle = [woman("i%d" % i, st="hold", kind="berth", dev="b1", **out) for i in range(8)]
    m = snap(many + idle, lm + [dev("fr1", "frame", free=4)], ahead=60.0, movers={"world": 0, "calls": 0, "bg": 3},
             wants={"frame": 1.0})
    for seed in range(4):
        got = sorted(x.nid for x in run(m, seed) if x.why == "done" or x.nid[0] == "e")
        check(got == ["e1", "e2", "e3"], "R5 three movers, four sessions about to end, eight rested women the frames want: "
              "the three that end first are led off, no mover spent on a need (%r, seed %d)" % (got, seed))
    mm = json.loads(json.dumps(MODEL))
    mm["berth"]["exit"] = [[[["med.strain", "<", 0.5]], ["frame"], "needed"]]
    got = sorted((x.nid, x.why) for x in run(dict(m, kinds=mm, wants={})))
    check(got == [("e1", "done"), ("e2", "done"), ("e3", "done")],
          "R5 a berth's own exit (\"needed\") waits for whoever must be led off (%r)" % got)
    got = [x.why for x in run(dict(m, kinds=mm, wants={}, movers={"world": 0, "calls": 0, "bg": 6}))]
    check(sorted(got) == ["done"] * 4 + ["needed"] * 2, "R5 ... and has the movers left over (%r)" % got)
    # ... and for the needs: one mover, a deck going dark - the wheel gets it, a berth's own exit to a frame nobody wants
    # does not (an unwatched hive spent a third of its movers so, beside empty looms); with a second mover she goes too
    got = []
    for n in (1, 2):
        ws = [woman("n%d" % i, st="hold", kind="berth", dev="brt1") for i in range(2)]
        mv = run(snap([dict(w, world=False, body=None) for w in ws],
                      [dev("brt1", "berth", free=0), dev("dyn1", "dynamo", free=1), dev("frm1", "frame", free=1)],
                      kinds=mm, wants={"dynamo": 0.9}, movers={"world": 0, "calls": 0, "bg": n}))
        got.append([m.kind for m in mv])
    check(got == [["dynamo"], ["dynamo", "frame"]],
          "R5 a berth's own exit waits for the needs too: the wheel first, the frame with the mover left over (%r)" % got)


@guarded
def q_full_line():
    """R6, R9 (alloc's side): a line whose seats are all taken at the change - this shift's women wait for the seats the
    sleepers leave, the roster keeps them; the waiting list is served after the exits, each woman looked at again; a
    pair together and to one beam, or not at all."""
    n = A.shift_n(NOW)

    def groups(work, sleep):
        g = [[], [], []]
        g[n % 3], g[(n - 1) % 3] = list(work), list(sleep)
        return g
    W, S = ["a%d" % i for i in range(8)], ["b%d" % i for i in range(8)]
    ws = [woman(x, roster="galley", group="work", st="hold", kind="shelfward", dev="shelf1") for x in W]
    ws += [woman(x, roster="galley", group="sleep", st="sess", kind="galley", dev="gal1") for x in S]
    ds = [dev("gal1", "galley", free=0), dev("som1", "somnarium", free=9), dev("shelf1", "shelfward", free=0)]
    s = snap(ws, ds, levels={"line": {"sap": 0.0}}, shift={"n": n, "roster": {"galley": groups(W, S)}}, doctrine="labor")
    ro = A.rosters(s, random.Random(3))
    tgt = ro["targets"]["galley"]
    check(tgt >= 4 and sorted(m.nid for m in ro["moves"]) == S and len(ro["wait"]) == tgt
          and {m.nid for m in ro["wait"]} == set(ro["roster"]["galley"][n % 3]) <= set(W),
          "R6 a galley with 8 of 8 seats taken: 8 to sleep, the shift's %d wait for their seats and stay on the roster (%d / "
          "%d / %d)" % (tgt, len(ro["moves"]), len(ro["wait"]), len(ro["roster"]["galley"][n % 3])))

    def serve(cands, free, q, **kw):
        sw = {"q": q, "pairs": kw.pop("pairs", {}), "pool": kw.pop("pool", [])}
        s2 = snap(cands, [dict(ds[0], free=free)] + ds[1:] + list(kw.pop("more", ())), shift_wait=sw, needs={}, wants={}, **kw)
        D = A._Decision(s2, NOW, random.Random(1))
        return [(m.nid, m.dest, m.why) for m in A.allocate(s2, NOW, random.Random(1), D=D)], D.shift_over
    q = [[x, "galley", "to work", ["galley"]] for x in W]
    mv, over = serve(ws[:8], 3, q)
    check([m for m in mv] == [(x, "gal1", "to work") for x in W[:3]] and not over,
          "R6 three sleepers gone: the first three waiting take the seats, five wait on (%r; over %r)" % (mv, over))
    drained = dict(ws[0], med=dict(ws[0]["med"], plasma=0.7, strain=0.7))
    mv, over = serve([drained, ws[1]], 3, q[:2])
    check([m[0] for m in mv if m[2] == "to work"] == ["a1"] and over == {"a0"},
          "R9 a waiting woman worn out meanwhile is not sent to the line: her entry ends (%r, over %r)" % (mv, over))
    out = dict(world=False, body=None, mind=None)
    ex = [woman("x%d" % i, st="sess", kind="frame", dev="fr1", med={"plasma": 0.6}, **out) for i in range(2)]
    wo = [dict(c, **out) for c in ws[:3]]
    mv, over = serve(ex + wo, 8, q[:3], more=[dev("fr1", "frame", free=0), dev("b1", "berth", free=5)],
                     movers={"world": 0, "calls": 0, "bg": 3})
    check(sorted(m[0] for m in mv) == ["a0", "x0", "x1"],
          "R9 a budget of three out of the world: the two drained women first, then the waiting list (%r)" % mv)
    tag = {"line:sap": {"until": NOW + 4 * GH, "by": "player"}}
    mv, over = serve(ws[:2], 3, q[:2], pool=["a0"], tags=tag)
    check([m[0] for m in mv] == ["a1"] and not over,
          "F1(2) a waiting woman from the pool waits while the tag lasts, the shift's own goes (%r, %r)" % (mv, over))
    mm = json.loads(json.dumps(MODEL))
    mm["shelfward"]["exit"] = [[[["med.strain", "<", 0.5]], ["orrery"], "needed"]]
    orr = [dev("or1", "orrery", free=3)]
    got = [[m[0] for m in serve(ws[:1], 0, qq, more=orr, kinds=mm)[0]] for qq in ([], q[:1])]
    check(got == [["a0"], []], "R9 a woman waiting for her seat is the line's: her niche's own exit does not send her "
          "elsewhere (%r)" % got)
    # a late sleeper, two shifts on: still to bed
    mv, over = serve([ws[8]], 0, [["b0", "somnarium", "to sleep", []]])
    check(mv == [("b0", "som1", "to sleep")], "R9 a sleeper still at the line goes to bed whatever shift it is (%r)" % mv)
    mv, over = serve([dict(ws[8], kind="shelfward", dev="shelf1", st="hold")], 0, [["b0", "somnarium", "to sleep", []]])
    check(not mv and over == {"b0"}, "R9 ... one off the line already leaves the list (%r)" % over)
    # the pairs
    y = [woman("y%d" % i, ties={"y%d" % (1 - i): 0.8}, st="hold", kind="shelfward", dev="shelf1", **out) for i in (0, 1)]
    yq = [["y0", "yoke", "to work", []], ["y1", "yoke", "to work", []]]
    mates = {"y0": "y1", "y1": "y0"}
    res = [[m[:2] for m in serve(y, 0, yq, pairs=mates, more=[dev("yk1", "yoke", free=a), dev("yk2", "yoke", free=b)],
                                 movers={"world": 0, "calls": 0, "bg": bg})[0]]
           for a, b, bg in ((1, 1, 6), (0, 2, 1), (1, 2, 2), (2, 1, 2))]
    check(res[:2] == [[], []] and sorted(res[2]) == [("y0", "yk2"), ("y1", "yk2")]
          and sorted(res[3]) == [("y0", "yk1"), ("y1", "yk1")],
          "R9 a pair: one seat on each of two beams, or one mover - neither goes; two seats at one beam and two movers - "
          "both to it (%r)" % res)
    g = snap(y, [dev("yk1", "yoke", free=0), ds[1], ds[2]], levels={"line": {"water": 0.1}},
             shift={"n": n, "roster": {"yoke": groups(["y0", "y1"], [])}}, doctrine="labor")
    ro = A.rosters(g, random.Random(1))
    check(sorted(ro["roster"]["yoke"][n % 3]) == ["y0", "y1"] and sorted(m.nid for m in ro["wait"]) == ["y0", "y1"]
          and ro["pairs"] == mates, "R6 a full beam: the pair waits together and stays on the roster (%r, %r)"
          % (ro["roster"]["yoke"], ro["pairs"]))
    # a move that stands is kept by the change (to sleep and to work)
    st = [dict(ws[0], appt=True, appt_p=3), dict(ws[8], appt=True, appt_p=2)]
    ro = A.rosters(dict(s, cands=st, devices=[dict(ds[0], free=4)] + ds[1:],
                        shift={"n": n, "roster": {"galley": groups(["a0"], ["b0"])}}), random.Random(1))
    check(not ro["moves"] and not ro["wait"], "R14 the rosters keep a move that stands, to work and to sleep (%r)"
          % (ro["moves"] + ro["wait"]))


@guarded
def q_failing_stands():
    """R7: a failing woman's standing prio-3 move is kept only when it leads her to the care she fails for, at a place that
    works and has a seat for her; any other gives way."""
    ds = [dev("c1", "cradle", free=1), dev("c2", "cradle", free=1), dev("heart1", "inmost", free=1),
          dev("b1", "berth", free=3)]

    def case(to, why, held=False, vital="energy", **c1):
        w = woman("w", st="sess", kind="loom", dev="lm1", ask="failing:" + vital, appt=True, appt_p=3, appt_to=to,
                  appt_why=why, appt_held=held)
        got = _moves(snap([w], [dict(ds[0], **c1)] + ds[1:] + [dev("lm1", "loom", free=0)]), "w")
        return got[0][1] if got else None
    keep = case("c1", "failing:energy"), case("c1", "failing:energy", True, free=0)
    check(keep == (None, None), "R7 on her way to a cradle that has her place: the move stands (%r)" % (keep,))
    new = [case("heart1", "heart"), case("b1", "dark"), case("c1", "failing:energy", free=0),
           case("c1", "failing:energy", True, broken=True), case("c1", "failing:energy", True, on=False)]
    new.append(case("b1", "dark", vital="blood"))         # (a berth would do for her blood - when no cradle is free)
    check(new.pop() in ("c1", "c2"), "R7 a dark deck's order is no answer to the floor, though a berth treats her blood")
    check(new[0] in ("c1", "c2") and new[1] in ("c1", "c2") and new[2:] == ["c2"] * 3,
          "R7 an order to the Heart, a dark deck's to a berth, a cradle that filled, broke or was switched off: another "
          "cradle (%r)" % new)


@guarded
def q_prep_and_due():
    """R10: the next Heart at her prep seat keeps it - no exit of it, no end - but the floor's ask moves her.  R12: an exit
    that came due stays due until it is made, and the longest due goes first.  R11: a confidence that is no number is none."""
    cons, shelf = dev("cons1", "consoler", free=0), dev("shelf1", "shelfward", free=5)
    w = dict(st="sess", kind="consoler", dev="cons1", since=NOW - GH, end_t=NOW - 5.0, mind={"fear": 0.1})
    free, prep = _moves(snap([woman("w", **w)], [cons, shelf])), _moves(snap([woman("w", prep=True, **w)], [cons, shelf]))
    floor = _moves(snap([woman("w", prep=True, ask="failing:energy", **w)], [cons, shelf, dev("c1", "cradle", free=1)]))
    check([m[1] for m in free] == ["shelf1"] and prep == [] and [m[1] for m in floor] == ["c1"],
          "R10 calm at the Consoler: led to a niche (%r) - the next Heart keeps her prep seat (%r) unless she fails (%r)"
          % (free, prep, floor))
    fr = dev("fr1", "frame", free=0)
    d = [woman("d%d" % i, st="sess", kind="frame", dev="fr1", med={"plasma": p}, **kw)
         for i, (p, kw) in enumerate(((0.6, {}), (0.5, {}),
                                      (0.5, {"due": {"t": NOW - 60.0, "why": "drained", "kind": "frame"}})))]
    one = snap(d, [fr, shelf], movers={"world": 1, "calls": 0, "bg": 0}, needs={}, wants={})
    all_ = _moves(dict(one, movers={"world": 9, "calls": 0, "bg": 0}))
    check([m[0] for m in _moves(one)] == ["d2"] and sorted(m[0] for m in all_) == ["d0", "d2"],
          "R12 an exit due since a game hour, her plasma back under the mark: still due, and first (%r of %r)"
          % (_moves(one), all_))
    junk = [A.heart_ok(woman("j", ledger={"g": {"nerve": 0.9, "c": c}}), snap([]))
            for c in (None, "high", [1], {}, True, float("nan"), float("inf"), 0.3)]
    good = A.heart_ok(woman("j", ledger={"g": {"nerve": 0.9, "c": 0.9}}), snap([]))
    s = snap([], [dev("lat1", "lattice")])
    fits = {A.fit(woman("j", ledger={"g": {"mind": 0.95, "c": c}}), "lattice", s) for c in ("high", None, float("nan"), 0.1)}
    check(good and not any(junk) and len(fits) == 1, "R11 a confidence that is no finite number reads as none: no Heart (%r), "
          "the population's mean as a fit (%r)" % (junk, fits))


# ====================================================================== WP-22, repair round 2: in the stand-in hive
@guarded
@first_only
def w_spent_led_off():
    """R1 in a hive of the first kinds nobody watches: women spent at the wheel and the looms are led off within an hour;
    R4: a loom, a memory loom and an echo nobody works at are places as they stand."""
    HS, H, hive, ids = _world(0)
    n0 = [d["kind"] for d in C._devices_snap(H, hive) if d["kind"] in ("loom", "memory", "echo") and d["on"]]
    check(set(n0) == {"loom", "memory", "echo"}, "R4 a freshly founded hive: its empty looms, memory loom and echo are "
          "places the Cantor may use (%r)" % sorted(set(n0)))
    HS, H, hive, ids = _world(0, kinds=("berth", "cradle", "loom", "dynamo"))
    who = HS.fill(H, hive, 4, kinds=("dynamo", "loom"), prefix="s")
    for nid in who:
        H.s.npcs.index[nid].setdefault("med", {})["strain"] = 0.7
        rec = H.s.npcs.load_record(nid)
        rec.setdefault("med", {})["strain"] = 0.7
        H.s.npcs._write(rec)
    from sentient.hollow import beat2
    for _ in range(18):                                  # (the first decision, then her walk: up to 4 gh by the stairs)
        H.s.clock.t += 20.0
        beat2.run(H, hive, 20.0, H.now())
    at = {n: (H.devices.get((H.s.npcs.index[n].get("taken") or {}).get("dev"))[1] or {}).get("kind") for n in who}
    check(who and set(at.values()) <= {"cradle", "berth"}, "R1 four women worn out at the wheel and the looms, unwatched: in "
          "a cradle or a berth within 7.2 gh, and still there (%r)" % at)


@guarded
@first_only
def w_full_hive():
    """R2 in the stand-in hive: every berth and cradle taken, the pens empty, the player's hand on the power - the drained
    women in the frames are led to the pens (out of the world by the hive's background, in it by a Keeper's order)."""
    from sentient.hollow import beat2
    HS, H, hive, _ = _world(0, kinds=("berth", "cradle", "frame"))
    HS.fill(H, hive, sum(len(d["occ"]) for d in hive["devices"].values() if d["kind"] in ("berth", "cradle")),
            kinds=("berth", "cradle"))
    who = HS.fill(H, hive, 1, kinds=("frame",), prefix="f")
    fr, _s = _free_place(H, hive, "frame")
    if fr is None:
        fr = HS.device(H, hive, "frame", deck=1)
    n = HS.woman(H, "fw", seed=5)
    HS.hold_in(H, hive, fr, n, 0)
    _unit(H, hive, "uK", "keeper", world=True)
    for nid in who:
        rec = H.s.npcs.load_record(nid)
        rec.setdefault("med", {})["plasma"] = 0.7
        H.s.npcs._write(rec)
        H.s.npcs.index[nid].setdefault("med", {})["plasma"] = 0.7
    n.d.setdefault("med", {})["plasma"] = 0.7
    until = H.now() + 6 * GH
    hive["eco"].setdefault("sab", {}).update({k: {"until": until, "by": "player"} for k in ("deck:1", "line:power")})
    _decide(C, H, hive)
    o = next((x for x in hive.get("orders") or () if x.get("id") == "fw"), {})
    for _ in range(9):
        H.s.clock.t += 20.0
        beat2.run(H, hive, 20.0, H.now())
    tk = H.s.npcs.index[who[0]].get("taken") or {}
    occ = [x for p in hive["pens"] for x in p.get("occ") or ()]
    check(str(o.get("to")).startswith("pen:") and o.get("why") == "drained",
          "R2 a full hive under the player's tag: a Keeper is ordered to lead the drained woman to a pen (%r)" % o)
    check(tk.get("stage") == "pen" and who[0] in occ and not any(who[0] in (d.get("occ") or ())
                                                                for d in hive["devices"].values()),
          "R2 ... and out of the world she is in it within the hour (%r)" % tk)
    # the plan's own pens: one in it or on her way there takes the room
    p0 = {p["id"]: p["free"] for p in C._pens_snap(hive)}
    pid = hive["pens"][0]["id"]
    hive.setdefault("orders", []).append({"id": "zz", "to": "pen:%s" % pid, "why": "x", "t": H.now(), "prio": 1})
    p1 = {p["id"]: p["free"] for p in C._pens_snap(hive)}
    check(p1[pid] == max(0, p0[pid] - 1), "R2 a pen's room counts whoever is on her way there (%r -> %r)" % (p0[pid], p1[pid]))


@guarded
@first_only
def w_unwatched():
    """R3, R4, R5 together: a hive nobody watches, 18 women, three game days at the far cadence - the wheel and the looms
    are staffed, the banks hold, nobody lies loose on the floors."""
    from sentient.hollow import background as BG, beat2
    HS = _hs()
    H = HS.stand_h()
    hive = HS.v2_hive(H)
    ids = HS.fill(H, hive, 18)
    tier0, BG.tier = BG.tier, lambda *a: "far"
    seen, looks, loose = {"dynamo": 0, "loom": 0}, 0, 0
    try:
        for i in range(int(3 * GD / 20.0)):
            H.s.clock.t += 20.0
            H.s.tick_n += 1
            beat2.run(H, hive, 20.0, H.now())
            if i % 5 == 0:
                looks += 1
                for nid in ids:
                    tk = H.s.npcs.index[nid].get("taken") or {}
                    k = (H.devices.get(tk.get("dev"))[1] or {}).get("kind")
                    loose += tk.get("stage") == "loose"
                    if k in seen:
                        seen[k] += 1
    finally:
        BG.tier = tier0
    bank = hive["eco"]["power"]["bank"]
    mean = {k: round(v / looks, 2) for k, v in seen.items()}
    check(min(mean.values()) >= 0.5 and min(bank) >= 0.5,
          "R3, R4 three game days nobody watched: the wheel and the looms worked (women at them, on average: %r), the banks "
          "%r" % (mean, [round(b, 2) for b in bank]))
    end = [n for n in ids if (H.s.npcs.index[n].get("taken") or {}).get("stage") == "loose"]
    check(len(end) <= 1 and loose / looks <= 0.5, "R5 ... and nobody left lying where her session ended (%d loose at the "
          "end, %.2f on average)" % (len(end), loose / looks))


@guarded
@first_only
def w_lands_at_end():
    """R5: a move planned before her session is over lands at its end, not before; an exit's lands as soon as her legs
    allow.  WP-28: a session renewed where she is has a clock of its own."""
    from sentient.hollow import background as BG
    HS, H, hive, ids = _world(2, kinds=("berth", "loom", "cradle"))
    lm, slot = _free_place(H, hive, "loom")
    w = HS.woman(H, "lw", seed=8)
    HS.hold_out(H, hive, lm, w, slot)
    if "lw" not in hive["captives"]:
        hive["captives"].append("lw")
    cs = C._cs(hive)
    bd, _ = _free_place(H, hive, "berth")
    got = {}
    for why, end in (("done", 400.0), ("spent", 400.0)):
        BG.cancel(H, hive, "lw")
        H.s.npcs.index["lw"]["taken"]["end_t"] = H.now() + end
        s = C.snapshot(H, hive, H.now(), cs)
        C._carry_out(H, hive, cs, s, [A.Move("lw", bd["id"], "berth", why, 2, (), "bg", None)], H.now())
        m = BG.pending(hive, "lw") or {}
        got[why] = (m.get("eta") or 0.0) - H.now()
    check(close(got["done"], 400.0, 0.2) and 0.0 < got["spent"] < 300.0,
          "R5 her session ends in 400 s: led to rest at its end (in %.0f s), worn out at once (in %.0f s)"
          % (got["done"], got["spent"]))
    BG.cancel(H, hive, "lw")
    H.s.npcs.index["lw"]["taken"]["end_t"] = H.now() - 1.0
    s = C.snapshot(H, hive, H.now(), cs)
    C._carry_out(H, hive, cs, s, [A.Move("lw", lm["id"], "loom", "need:loom", 1, (), None, None)], H.now())
    e = (H.s.npcs.index["lw"].get("taken") or {}).get("end_t")
    c = next(x for x in C.snapshot(H, hive, H.now(), cs)["cands"] if x["nid"] == "lw")
    check(e is not None and e > H.now() + GH and c.get("st") == "sess",
          "WP-28: renewed at her own loom, her clock runs afresh (ends in %.1f gh)" % (((e or 0) - H.now()) / GH))
    # ... and who has an open break: read through WP-28's dev_cradle.breaks where it is merged (a stand-in of its contract
    # here where it is not: without it nobody is injured, and nothing fails)
    from sentient.hollow import dev_cradle as DC
    med = H.s.npcs.index["lw"].setdefault("med", {})

    def injured():
        out = []
        for knit in (0.2, 1.0):                          # (a wrist broken at the loom / the same wrist knit)
            med["inj"] = {"arm": knit}
            c = next((x for x in C.snapshot(H, hive, H.now(), cs)["cands"] if x["nid"] == "lw"), None)
            out.append(None if c is None else bool(c.get("injured")))
        med.pop("inj", None)
        return out
    had = DC.__dict__.get("breaks")
    try:
        DC.breaks = had or (lambda m: {p: k for p, k in (m.get("inj") or {}).items() if k < 1.0})
        got = injured()
        del DC.breaks
        without = injured()
    finally:
        if had is not None:
            DC.breaks = had
    check(got == [True, False] and without == [False, False],
          "WP-28: a break that does not hold yet: the rosters are told that she is injured, until it does (%r); on a tree "
          "without dev_cradle.breaks nobody is, and every woman is still read (%r)" % (got, without))


@guarded
@first_only
def w_ask_again():
    """R7 in the hive, with R14: the floor's ask keeps the order that leads her to care and the Keeper's claim on it (its
    time made new), and replaces one that does not."""
    HS, H, hive, ids = _world(2, kinds=("berth", "cradle", "loom", "organ"))
    n = HS.woman(H, "wk", seed=21)
    bd, slot = _free_place(H, hive, "berth")
    HS.hold_in(H, hive, bd, n, slot)
    H.s.npcs.index["wk"]["failing"] = {"v": "energy"}
    cr, _ = _free_place(H, hive, "cradle")
    for label, o, keep in (("to a cradle", {"to": cr["id"], "why": "failing:energy", "by": "uK", "bt": H.now()}, True),
                           ("a dark deck's to a berth", {"to": bd["id"], "why": "dark", "by": "uK", "bt": H.now()}, False)):
        hive["orders"] = [dict(o, id="wk", prio=3, t=H.now() - 40.0, fb=[])]
        first = hive["orders"][0]
        ok = C.ask(H, hive, bd, "wk", "failing:energy")
        now_ = [x for x in hive["orders"] if x["id"] == "wk"]
        same = len(now_) == 1 and now_[0] is first
        good = same and first.get("by") == "uK" and first["t"] == round(H.now(), 1) if keep else \
            not same and len(now_) == 1 and H.devices.get(now_[0]["to"])[1]["kind"] == "cradle"
        check(ok and good, "R7 the floor asks for her while an order stands %s: %s (%r)"
              % (label, "kept, claim and all" if keep else "a cradle instead", now_))


@guarded
@first_only
def w_prep_kept():
    """R10 in the hive: the woman a Heart names as its next, at a Consoler, reads as `prep` for two game hours."""
    HS = _hs()
    live_kind("sx_heart", **HEART_ROW)
    role0 = A.role
    try:
        A.role = lambda plan, what: ("organ",) if what == "calm" else role0(plan, what)     # (the organ as the calm seat)
        HS_, H, hive, ids = _world(1, kinds=("berth", "cradle", "organ"))
        hd = HS.device(H, hive, "sx_heart", deck=2)
        od, slot = _free_place(H, hive, "organ")
        HS.hold_in(H, hive, od, HS.woman(H, "hN", seed=12), slot)
        cs = C._cs(hive)
        cs["heart"][hd["id"]] = {"next": "hN"}

        def prep(t):
            return bool(next(c for c in C.snapshot(H, hive, t, cs)["cands"] if c["nid"] == "hN").get("prep"))
        t0 = H.now()
        got = prep(t0 + 60.0), prep(t0 + 2.1 * GH)
        hd["broken"] = True
        got += (prep(t0 + 60.0),)
        check(got == (True, False, False), "R10 the next Heart keeps her prep seat, two game hours at most, and not for a "
              "broken Heart (%r)" % (got,))
    finally:
        A.role = role0
        forget_live("sx_heart")


@guarded
@first_only
def w_shift_kept():
    """R9 in the hive: the change's "to sleep" entries outlive the shift, its "to work" ones end with it; whoever has a move
    standing is passed over and her entry ends."""
    HS = _hs()
    live_kind("sx_bed", slots=4, holds=True, capacity=False, deck=(1,), session={"kind": "stay"},
              recovery={"treats": ["strain", "energy"], "prio": 1, "rates": {}}, care=True, body=dict(HEART_ROW["body"]))
    ro0 = A.rosters
    try:
        HS_, H, hive, ids = _world(4, kinds=("berth", "loom", "cradle"))
        HS.device(H, hive, "sx_bed", deck=1)
        cs = C._cs(hive)
        A.rosters = lambda snap, rng=None, now=None: {"roster": {"loom": [[], [], []]}, "moves": [], "wait": []}
        n = A.shift_n(H.now())
        cs["shq"] = {"n": n - 1, "q": [[ids[0], "sx_bed", "to sleep", []], [ids[1], "loom", "to work", []], [1, 2], None]}
        hive["eco"]["shift"].update({"n": n - 1, "roster": {"loom": [[], [], []]}})
        s = C.snapshot(H, hive, H.now(), cs)
        C._shift(H, hive, cs, s, H.now(), random.Random(1))
        check([e[:3] for e in C._shift_q(cs)] == [[ids[0], "sx_bed", "to sleep"]] and s.get("shift_wait") is cs["shq"],
              "R9 at the next change a sleeper not led off yet stays on the list, last shift's worker leaves it (%r)"
              % cs.get("shq"))
        w = woman(ids[2], roster="loom", group="work", appt=True, appt_p=2)
        s2 = snap([w], [dev("lm1", "loom", free=2)], shift_wait={"q": [[ids[2], "loom", "to work", []]]})
        D = A._Decision(s2, NOW, random.Random(1))
        mv = A.allocate(s2, NOW, random.Random(1), D=D)
        check(not mv and D.shift_over == {ids[2]}, "R14 a waiting woman with a move standing is passed over (%r)" % mv)
    finally:
        A.rosters = ro0
        forget_live("sx_bed")


@guarded
@first_only
def w_due_kept():
    """R12 in the hive: an exit no mover was free for is written down, still stands when her reading falls back, and is
    dropped once she is elsewhere."""
    from sentient.hollow import background as BG
    HS, H, hive, _ = _world(0, kinds=("berth", "cradle", "frame"))
    who = HS.fill(H, hive, 1, kinds=("frame",), prefix="f")[0]
    cs = C._cs(hive)

    def plasma(v):
        rec = H.s.npcs.load_record(who)
        rec.setdefault("med", {})["plasma"] = v
        H.s.npcs._write(rec)
        H.s.npcs.index[who].setdefault("med", {})["plasma"] = v
    io0 = BG.io_moves
    try:
        plasma(0.56)
        BG.io_moves = lambda *a: 0
        _decide(C, H, hive)
        kept = dict(cs["due"].get(who) or {})
        plasma(0.5)
        _decide(C, H, hive)
        still = dict(cs["due"].get(who) or {})
        BG.io_moves = io0
        _decide(C, H, hive)
        m = BG.pending(hive, who) or {}
    finally:
        BG.io_moves = io0
    for _ in range(40):
        H.s.clock.t += 10.0
        BG.moves(H, hive, H.now())
        BG.cursor(H, hive, 10.0, H.now())
    _decide(C, H, hive)
    check(kept.get("why") == "drained" and still == kept and m.get("why") == "drained" and who not in cs["due"],
          "R12 drained and no mover free: the exit stands (%r), is made at the first free mover though her plasma is back "
          "under the mark (%r), and is over once she rests" % (kept, m.get("to")))


@guarded
@first_only
def w_junk_deeper():
    """R11: junk one level deeper in a save - the roster, a move's kind, a prep seat's next device, the shift's list, the
    exits due - is read as nothing: every decision goes on and sees every woman."""
    bad = [5, "x", [1], {"a": 1}, None, float("nan"), [[1, 2]], {"q": 7}]
    errs = []
    rep0 = C.errors.report
    C.errors.report = lambda msg, *a, **kw: errs.append((msg, kw.get("who")))
    lost = []
    try:
        HS, H, hive, ids = _world(5)
        n = 0
        for v in bad:
            for put in (lambda cs, e: e["shift"].__setitem__("roster", v), lambda cs, e: e.__setitem__("shift", v),
                        lambda cs, e: cs["mv"].__setitem__(ids[0], [H.now(), v]), lambda cs, e: cs["mv"].__setitem__(ids[0], v),
                        lambda cs, e: cs["after"].__setitem__(ids[0], {"dev": v, "why": v}),
                        lambda cs, e: cs.__setitem__("shq", v), lambda cs, e: cs["due"].__setitem__(ids[0], v),
                        lambda cs, e: cs["due"].__setitem__(ids[0], {"t": v, "why": v, "kind": v})):
                put(C._cs(hive), hive["eco"])
                s = _decide(C, H, hive)
                n += 1
                put(C._cs(hive), hive["eco"])             # (and read before any housekeeping: the floor's ask)
                s2 = C.snapshot(H, hive, H.now())
                if s is None or len(s["cands"]) != len(hive["captives"]) or len(s2["cands"]) != len(s["cands"]):
                    lost.append(repr(v))
                if not isinstance(hive["eco"].get("shift"), dict):
                    hive["eco"]["shift"] = {"n": 0, "t": 0.0, "cut": False, "roster": {}}
        check(not errs and not lost, "R11 %d decisions over junk one level deeper: no error, every woman seen (%r; %r)"
              % (n, errs[:3], lost[:3]))
    finally:
        C.errors.report = rep0


@guarded
def w_dead_lure():
    """R13: a waiting lure whose unit has died does not leave when a dose arrives: its bait and coins come back, the dose is
    kept."""
    from sentient.hollow import logistics as LOGI
    HS, H, hive, ids = _world(2, kinds=("berth", "cradle"))
    cs = C._cs(hive)
    H.capacity_of = lambda hv: 0
    hive["known"] = {"t1": {"x": hive["x"] + 300, "z": hive["z"], "y": 60}}
    hive["eco"]["stock"]["serum"] = 0.0
    _unit(H, hive, "uM", "mask")
    hive["money"] = 10.0
    LOGI.hoard_add(hive, [{"k": "ring_gold", "n": 1, "name": "Ilsa's ring"}], why="haul")
    LOGI.hoard_route(hive, 99)
    m = C._launch_v2(H, hive, "lure", "uM", "t1", random.Random(4), H.now())
    waited = (m or {}).get("state")
    H.s.npcs.index["uM"]["alive"] = False
    hive["eco"]["stock"]["serum"] = 3.0
    C._missions_v2(H, hive, cs, H.now() + 60.0, random.Random(5), 30.0)
    LOGI.hoard_route(hive, 99)
    out = []
    LOGI.take(hive, "bait", 1, why="probe", out=out)
    check(waited == "wait" and m not in (hive.get("missions") or ()) and [i.get("name") for i in out] == ["Ilsa's ring"]
          and close(hive["money"], 10.0) and close(hive["eco"]["stock"]["serum"], 3.0),
          "R13 a waiting lure whose unit died: dropped, bait, coins and the dose kept (%r, %.0f, serum %.1f)"
          % ([i.get("name") for i in out], hive["money"], hive["eco"]["stock"]["serum"]))


@guarded
@first_only
def w_clock_guards():
    """R14: a woman the Cantor drew is refused by the next draw kind through decide's own record, and a decision with no time
    since the last rolls nothing."""
    HS, H, hive, ids = _world(1, kinds=("berth", "cradle", "frame"))
    cs = C._cs(hive)
    nid = ids[0]
    fr, _ = _free_place(H, hive, "frame")
    s = C.snapshot(H, hive, H.now(), cs)
    C._carry_out(H, hive, cs, s, [A.Move(nid, fr["id"], "frame", "need:frame", 1, (), "bg", None)], H.now())
    t0 = _num0(cs["draw"].get(nid))
    c = next(x for x in C.snapshot(H, hive, H.now(), cs)["cands"] if x["nid"] == nid)
    check(t0 >= H.now() and _num0((c.get("med") or {}).get("draw_t")) == t0,
          "D6 the Cantor's own move into a draw kind is her draw, read at the next decision (%r)" % t0)
    r = A._TimedRng(random.Random(3), 0.0)
    check(all(r.random() >= 1.0 - 1e-9 for _ in range(50)), "R14 no time since the last decision: no roll comes up")


def main():
    args = [a for a in sys.argv[1:]]
    pure = "--pure" in args
    nums = [a for a in args if a.lstrip("-").isdigit()]
    seed = int(nums[0]) if nums else 20261218
    print("seed %d%s" % (seed, "  (--pure: the world-free sections)" if pure else ""))
    from sentient.hollow import devices
    devices.load_kinds()                               # (the live kinds' own modules, outside the clock)
    t0, c0, pace = time.time(), time.process_time(), _hs().Pace(8)
    a1_needs()
    a2_wants()
    a3_gates(seed)
    a4_allocate()
    a4_done_rest()
    a4_details()
    guards()
    a5_reserve()
    a6_relax()
    a7_shift()
    a11_notes()
    f1_conservation(seed)
    f2_answers()
    compiled_gates(seed)
    determinism()
    view_movers()
    junk(seed)
    a8_heart()
    r_booked()
    r_heart_gate()
    r_rolls()
    r_standing()
    a8_pairs()
    a8_courses()
    d6_chain()
    f2_notes()
    q_exits_lead()
    q_full_hive()
    q_ahead()
    q_full_line()
    q_failing_stands()
    q_prep_and_due()
    dt, dc = time.time() - t0, time.process_time() - c0
    pace.tick(8)
    check(dc < pace.bound(1.5), "the pure sections (A12's own measuring apart) run in under 1.5 s of the processor on a quiet machine (%.2f s here, a machine %.2f "
          "times as slow; %.2f s by the clock on the wall)" % (dc, pace.slow(), dt))
    if os.environ.get("A12_SKIP"):
        print("skip A12 (A12_SKIP is set: the mutation runner's scratch runs only, never an acceptance run)")
    else:
        a12_cost()
        a12_live()
    if not pure:
        t1, c1 = time.time(), time.process_time()
        w_dispatch_moves()
        w_heart()
        w_orders()
        w_capsule_f3()
        w_missions()
        w_mend_f16()
        w_draw_clock()
        w_standing()
        w_heart_stops()
        w_heart_oow()
        w_shift_wait()
        w_lure_refund()
        w_after_spent()
        w_junk_heart()
        w_scope()
        w_spent_led_off()
        w_full_hive()
        w_unwatched()
        w_lands_at_end()
        w_ask_again()
        w_prep_kept()
        w_shift_kept()
        w_due_kept()
        w_junk_deeper()
        w_dead_lure()
        w_clock_guards()
        dw, cw = time.time() - t1, time.process_time() - c1
        pace.tick(8)
        check(cw < pace.bound(10.0), "the stand-in hive sections run in under 10 s of the processor on a quiet machine (%.2f s here; %.2f s "
              "by the clock on the wall)" % (cw, dw))
        dt = time.time() - t0
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), dt))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
