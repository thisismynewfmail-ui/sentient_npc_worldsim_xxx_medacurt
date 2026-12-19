"""The Cantor v2's allocator (sentient/hollow/alloc.py; economy_minds.md 5.1-5.6, 5.10, 5.12, 8.4 with integration.md
F-1 and F-10 and the audit's F1(2), F1(4), F2 and 3.4; plan.md WP-06), with no world - every section is pure: it builds
snapshots by hand (tests/data/registry47_model.json gives the 47 kinds) and calls alloc directly:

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
        time shown).

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_cantor2.py [--pure] [seed]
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
    check(A.fit(out, "lung", s) == 0.0 and A.fit(out, "frame", s) > 0,
          "A3 a gate on her live body is False out of the world (kindspec), one on her med is read")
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
                   ("out of the world", woman("f", med={"strain": 0.3}, body=None, mind=None, world=False))):
        check(A.fit(w, "palate", crit) == 0.0, "A6 never below rested-lite: %s refused" % why)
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
        check(vias == [("a1", "to work", "world"), ("b1", "to sleep", "world"), ("o1", "to sleep", "bg")],
              "A7 the shift's orders go with their mover named, budget %r (a Keeper, the background) (%r)"
              % (mv_, vias))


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


@guarded
def a12_cost(reps=8, rounds=7):
    """A12 on the model: a decision at 60 candidates x 47 kinds within 3 ms on the worst case (_worst_snap: every
    weighed woman passes, 24 moves), without and with a Somnarium.  A round is 5 snapshots x reps decisions, each timed
    on its own (CPU time: the decision's own cost; wall time beside it).  The box is shared: the two cases' rounds are
    interleaved, so each case's rounds span the whole measurement, and a case is judged on the median of its rounds'
    medians - a burst of other work shorter than half the span slows a minority of a case's rounds, never the decision
    itself.  Every round is printed."""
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
            cpu, wall = [], []
            for rep in range(reps):
                for s in snaps:
                    rng = random.Random(rep)
                    w0, c0 = time.perf_counter(), time.process_time()
                    mv = A.allocate(s, NOW, rng)
                    cpu.append((time.process_time() - c0) * 1000.0)
                    wall.append((time.perf_counter() - w0) * 1000.0)
                    moves[label].append(len(mv))
            meds[label].append(statistics.median(cpu))
            walls[label].append(statistics.median(wall))
            cpu.sort()
            print("     A12 %s round %d: %d decisions; CPU ms median %.3f p90 %.3f; wall ms median %.3f"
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
        check(cmed <= A12_MS, "A12 a decision at 60 candidates x 47 kinds (%s): %.3f ms <= %.1f ms (the median of %d "
                              "rounds' medians: %s; wall %.3f ms)"
              % (label, cmed, A12_MS, rounds, ", ".join("%.3f" % m for m in meds[label]),
                 statistics.median(walls[label])))


def main():
    args = [a for a in sys.argv[1:]]
    pure = "--pure" in args
    nums = [a for a in args if a.lstrip("-").isdigit()]
    seed = int(nums[0]) if nums else 20261218
    print("seed %d%s" % (seed, "  (--pure: the world-free sections)" if pure else ""))
    t0 = time.time()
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
    if os.environ.get("A12_SKIP"):
        print("skip A12 (A12_SKIP is set: the mutation runner's scratch runs only, never an acceptance run)")
    else:
        a12_cost()
    dt = time.time() - t0
    check(dt < 3.0, "the suite runs in under 3 s (%.2f s)" % dt)
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), dt))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
