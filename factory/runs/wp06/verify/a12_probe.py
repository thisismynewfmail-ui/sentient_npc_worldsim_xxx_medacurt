"""WP-06 verifier: A12 cost probe - the builder's case and harsher worst cases on the 47-kind model.
    hrun wp06-v light 300 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp06/verify/a12_probe.py"""
import importlib.util
import os
import random
import statistics
import sys
import time

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("t2", os.path.join(ROOT, "tests", "test_hollow_cantor2.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
A, K, MODEL, NOW, GH, GD = T.A, T.K, T.MODEL, T.NOW, T.GH, T.GD


def builder(seed):
    return T._cost_snap(seed)


def no_somnarium(seed):
    s = T._cost_snap(seed)
    s = dict(s, devices=[d for d in s["devices"] if d["kind"] != "somnarium"])
    return s


def harsh(seed):
    """Every one of the 60 weighed women in the world, rested, fed, fresh confident ledger, low deficits (the draw
    gates pass), no recent move; 40 in sessions; no Somnarium (labour wanted too); droughts on many lines (relaxation
    for every kind that makes them); a budget of 60 moves; places free everywhere (3 devices a kind)."""
    r = random.Random(seed)
    devs = []
    for i, (k, row) in enumerate(MODEL.items()):
        if k == "somnarium":
            continue
        for j in range(3):
            slots = max(1, row["slots"])
            devs.append({"id": "d%03d_%d" % (i, j), "kind": k, "deck": row["deck"][j % len(row["deck"])],
                         "hall": row["hall"][0], "slots": slots, "free": slots, "on": True})
    cands = []
    for j in range(100):
        st = "sess" if j >= 60 else r.choice(("done", "new", "hold"))
        k = r.choice(list(MODEL)) if st in ("sess", "done") else ("shelfward" if st == "hold" else None)
        cands.append(T.woman(
            "n%03d" % j, st=st, kind=k, dev=None, world=True, call=False, deck=r.randint(1, 3), hall="hub",
            end_t=NOW + r.uniform(-2, 6) * GH, moved_t=NOW - 20 * GH, held_h=100.0 + r.random() * 100,
            med={"plasma": r.random() * 0.05, "hb": r.random() * 0.05, "plt": r.random() * 0.05,
                 "strain": r.random() * 0.2, "hoarse": r.random() * 0.2, "tone": 0.5, "dose": {"n": 0},
                 "draw_t": NOW - 60 * GH},
            body={"energy": 0.8 + r.random() * 0.2, "hunger": r.random() * 0.3, "temp": 36.8, "nausea": 0.0,
                  "hygiene": r.random(), "spo2": 98.0, "hr": 72.0, "consciousness": 1.0},
            mind={"fear": r.random() * 0.5},
            ledger={"t": NOW - 0.5 * GD, "hb": r.random() * 0.1, "plt": r.random() * 0.1, "plasma": r.random() * 0.2,
                    "titre": r.random(), "marrow": r.random(),
                    "g": dict({g: r.random() for g in K.GRADES}, c=1.0)},
            notes={"strike": r.randint(0, 1), "best": r.choice(list(MODEL))} if r.random() < 0.5 else {}))
    crit = {"water": True, "deck:1": True, "deck:2": True, "deck:3": True}
    for res in ("gel", "haem", "serum", "sap", "torque", "pneuma", "rhythm", "lumen", "heat", "ichor", "plates"):
        crit["debt:" + res] = True
    return T.snap(cands, devs, wants={k: 0.6 + 0.4 * r.random() for k in MODEL},
                  movers={"world": 40, "calls": 10, "bg": 10}, care_critical=crit)


def measure(name, make, reps=24, rounds=3):
    snaps = [make(s) for s in range(5)]
    for s in snaps:
        A.allocate(s, NOW, random.Random(0))
    meds = []
    for rnd in range(rounds):
        cpu, wall, moves = [], [], []
        for rep in range(reps):
            for s in snaps:
                rng = random.Random(rep)
                w0, c0 = time.perf_counter(), time.process_time()
                mv = A.allocate(s, NOW, rng)
                cpu.append((time.process_time() - c0) * 1000.0)
                wall.append((time.perf_counter() - w0) * 1000.0)
                moves.append(len(mv))
        cm, wm = statistics.median(cpu), statistics.median(wall)
        cpu.sort()
        meds.append(cm)
        print("%-14s round %d: %d decisions, moves median %d; CPU ms median %.3f p90 %.3f max %.3f; wall median %.3f"
              % (name, rnd + 1, len(cpu), statistics.median(moves), cm, cpu[int(len(cpu) * 0.9)], cpu[-1], wm))
    print("%-14s SUMMARY: round medians %s; median of rounds %.3f; min %.3f; bound 3.0 -> %s"
          % (name, ["%.3f" % m for m in meds], statistics.median(meds), min(meds),
             "PASS" if statistics.median(meds) <= 3.0 else "OVER"))


print("load", open("/proc/loadavg").read().strip())
measure("builder", builder)
measure("no_somnarium", no_somnarium)
measure("harsh", harsh)
print("load", open("/proc/loadavg").read().strip())


def harsh_budget(nw, nc, nb):
    def make(seed):
        s = harsh(seed)
        return dict(s, movers={"world": nw, "calls": nc, "bg": nb})
    return make


def harsh_nocrit(seed):
    s = harsh(seed)
    return dict(s, care_critical={}, movers={"world": 12, "calls": 6, "bg": 6})


def harsh_somn(seed):
    s = harsh(seed)
    som = {"id": "som_x", "kind": "somnarium", "deck": 3, "hall": "night_ward", "slots": 4, "free": 4, "on": True}
    return dict(s, devices=s["devices"] + [som], movers={"world": 12, "calls": 6, "bg": 6})


if "--more" in sys.argv:
    measure("harsh_b24", harsh_budget(12, 6, 6))
    measure("harsh_b12", harsh_budget(6, 6, 0))
    measure("harsh_nocrit", harsh_nocrit)
    measure("harsh_somn_b24", harsh_somn)
    print("load", open("/proc/loadavg").read().strip())


def builder_rested(seed):
    """The builder's own snapshot (T._cost_snap) with one change: every weighed woman in the world, rested, fed and with
    low deficits and a fresh confident ledger - so that her gates pass (the builder's random states fail most)."""
    s = T._cost_snap(seed)
    r = random.Random(1000 + seed)
    out = []
    for c in s["cands"]:
        if c["st"] != "sess":
            c = dict(c, world=True, call=r.random() < 0.2,
                     med=dict(c["med"], plasma=r.random() * 0.05, hb=r.random() * 0.05, plt=r.random() * 0.05,
                              strain=r.random() * 0.2, draw_t=NOW - 60 * GH, dose={"n": 0}),
                     body={"energy": 0.8 + r.random() * 0.2, "hunger": r.random() * 0.3, "temp": 36.8,
                           "nausea": 0.0, "hygiene": r.random(), "spo2": 98.0, "hr": 72.0, "consciousness": 1.0},
                     mind={"fear": r.random() * 0.5},
                     ledger={"t": NOW - 0.5 * GD, "hb": r.random() * 0.1, "plt": r.random() * 0.1,
                             "plasma": r.random() * 0.2, "titre": r.random(), "marrow": r.random(),
                             "g": dict({g: r.random() for g in K.GRADES}, c=1.0)},
                     moved_t=NOW - 20 * GH)
        out.append(c)
    return dict(s, cands=out)


if "--rested" in sys.argv:
    measure("builder", builder)
    measure("builder_rested", builder_rested)
    print("load", open("/proc/loadavg").read().strip())
