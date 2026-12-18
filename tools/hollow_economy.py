"""The factory's balance harness - its skeleton (economy_minds.md 10.1; plan.md WP-05, completed by WP-29).

A headless v2 hive run for game days on the real registry and the real code paths that run out of the world: the
stand-in Hollow (tests/hollowstand.py: the real Devices and index, a clock, a logger, the real Logistics with no chunks),
a v2 hive grown from a build_hive2 plan meta (hive_gen2 once it is on the trunk; until then the small labour fixture
tests/data/plan_meta_small.json), a seeded population of capacity x U(0.38, 0.45) women held out of the world (the v2
prefill: 0.60 for --scenario surge), and the real v2 beat (beat2.run) every --dt clock seconds.  Every device runs its
real work() and every occupant her kind's real bg(); the Cantor is today's (cantor.decide) until WP-22.  The v1 kinds
only (the live ones); a scenario that needs a kind not live yet is run as `steady` with a printed note.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hollow_economy.py --size small --doctrine labor --days 1 --seed 3 \\
            --out /tmp/.../eco [--scenario steady|decline|surge|blackout:<deck>|no_heart|sabotage:<kind>:<effect>:<day>] \\
            [--dt 50]

Output (never into the repository - an --out inside it is refused): <out>/eco_<size>_<doctrine>_<seed>_<scenario>.json
(the run, the skeleton's checks - each with its value, its target and pass/fail - and the totals) and the .csv beside it
(a row a game hour: banks and bands per deck, every line, every stock, the battery, the cisterns, the debts, the women
held, the occupancy by kind).  The checks here are the short forms of ECONOMY 10.2 that a v1-kind hive can show (H1, H2,
H5, H6, H7, H11, H12); WP-29 adds the rest, the matrix and the live-subset mode.
"""
import argparse
import csv
import json
import math
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

SIZES = ("small", "medium", "large")
DOCTRINES = ("harvest", "labor", "archive", "transport", "choir")
GH = 50.0


def refuse_inside(path):
    """An --out inside the repository is refused (plan 5.4): the tool never writes there - its own checkout, nor any
    other git work tree (the main checkout, a worktree: any folder on the way up that holds a .git)."""
    out = os.path.realpath(os.path.abspath(path))
    root = os.path.realpath(ROOT)
    if os.path.commonpath([out, root]) == root:
        return True
    p = out
    while True:
        if os.path.exists(os.path.join(p, ".git")):
            return True
        up = os.path.dirname(p)
        if up == p:
            return False
        p = up


def plan_for(size, doctrine, seed, G=None):
    """The plan meta: build_hive2's (G: the generator module, hive_gen2 once it is on the trunk) trimmed as the fixture
    is (hollowstand.trim_plan: its tuple-keyed grid, tiles and columns dropped, plain JSON), else the fixture (small
    labour) - or None."""
    import hollowstand as HS
    if G is None:
        try:
            from sentient.hollow import hive_gen2 as G
        except Exception:
            G = None
    if G is not None:
        return HS.trim_plan(G.build_hive2(seed, doctrine, size, blocks=False)), "build_hive2"
    plan = HS.load_plan()
    if plan.get("size") == size and plan.get("doctrine") == doctrine:
        return plan, "the fixture (tests/data/plan_meta_small.json)"
    return None, None


def _row(t_gh, hive, H):
    from sentient.hollow import economy as ECO
    eco = hive["eco"]
    L = eco["line"]
    pw = eco["power"]
    r = {"t_gh": round(t_gh, 3)}
    for d in range(3):
        r["bank%d" % (d + 1)] = round(pw["bank"][d], 4)
        r["band%d" % (d + 1)] = pw["band"][d]
    for k, v in L.items():
        if isinstance(v, list):
            for d in range(3):
                r["%s%d" % (k, d + 1)] = round(v[d], 4)
        else:
            r[k] = round(v, 4)
    for k, v in eco["stock"].items():
        r["S_" + k] = round(v, 3)
    r["lumen"] = round(ECO.lumen_total(hive), 3)
    r["water_u"] = round(eco["water_u"], 3)
    r["debt"] = round(sum(eco["debt"].values()), 4)
    r["held"] = sum(1 for dv in hive["devices"].values() for o in dv.get("occ") or () if o)
    r["captives"] = len(hive.get("captives") or ())
    occ = {}
    for dv in hive["devices"].values():
        n = sum(1 for o in dv.get("occ") or () if o)
        if n:
            occ[dv["kind"]] = occ.get(dv["kind"], 0) + n
    for k in sorted(occ):
        r["occ_" + k] = occ[k]
    r["failing"] = sum(1 for nid in hive.get("captives") or () if (H.s.npcs.index.get(nid) or {}).get("failing"))
    r["fb"] = ",".join(sorted(eco.get("fb") or {}))
    return r


def run(args):
    import hollowstand as HS
    from sentient.hollow import economy as ECO, beat2, kindspec as KS
    from sentient.core import errors
    notes = []
    plan, src = plan_for(args.size, args.doctrine, args.seed)
    if plan is None:
        print("hollow_economy: only the fixture's small labour hive until hive_gen2 is on the trunk (MG1) - asked %s %s"
              % (args.size, args.doctrine), file=sys.stderr)
        return 2
    random.seed(args.seed)
    t0 = time.time()
    nerr = len(errors._seen)
    H = HS.stand_h()
    hive = HS.v2_hive(H, plan)
    scen = args.scenario or "steady"
    kind = scen.split(":")[0]
    if kind == "no_heart" and not KS.live("inmost"):
        notes.append("no_heart: the Inmost Heart is not live yet - run as steady")
        kind = "steady"
    if kind == "sabotage":
        p = scen.split(":")
        if len(p) != 4 or not KS.live(p[1]):
            notes.append("%s: the kind is not live (or the key is malformed: sabotage:<kind>:<effect>:<day>) - run as "
                         "steady" % scen)
            kind = "steady"
    cap = H.capacity_of(hive)
    share = 0.60 if kind == "surge" else random.Random(args.seed).uniform(0.38, 0.45)
    women = HS.fill(H, hive, int(round(cap * share)), seed=args.seed)
    rows = []
    beats = int(math.ceil(args.days * 24.0 * GH / args.dt))
    fired = False
    for i in range(beats):
        t_gh = (i + 1) * args.dt / GH
        day = t_gh / 24.0
        if kind == "blackout" and not fired and day >= min(5.0, args.days / 4.0):
            d = int(scen.split(":")[1]) - 1 if ":" in scen else 2
            hive["eco"]["power"]["bank"][d] = 0.0
            fired = True
            notes.append("blackout: deck %d forced dark at %.2f gh" % (d + 1, t_gh))
        if kind == "sabotage" and not fired:
            _, k, eff, dday = scen.split(":")
            if day >= min(float(dday), args.days / 2.0):
                devs = sorted(H.devices.devices_of(hive, k), key=lambda dv: dv["id"])
                if devs:
                    r = ECO.sabotage(H, hive, devs[0], eff, "harness", H.now())
                    notes.append("sabotage %s %s at %.2f gh: %s" % (k, eff, t_gh, r))
                fired = True
        if kind == "decline" and not fired and day >= min(10.0, args.days / 3.0):
            gone = women[: len(women) // 4]
            for nid in gone:
                H.escaped(nid, hive, why="harness")
            fired = True
            notes.append("decline: a quarter of the women (%d) gone at %.2f gh" % (len(gone), t_gh))
        H.s.clock.t += args.dt
        H.s.tick_n += 1
        beat2.run(H, hive, args.dt, H.now())
        if abs(t_gh - round(t_gh)) < 1e-6 or args.dt > GH:
            rows.append(_row(t_gh, hive, H))
    secs = time.time() - t0
    checks = _checks(hive, rows, args)
    name = "eco_%s_%s_%d_%s" % (args.size, args.doctrine, args.seed, scen.replace(":", "-"))
    os.makedirs(args.out, exist_ok=True)
    out = {"size": args.size, "doctrine": args.doctrine, "seed": args.seed, "days": args.days, "dt": args.dt,
           "scenario": scen, "plan": src, "women": len(women), "capacity": cap, "beats": beats, "secs": round(secs, 3),
           "errors": len(errors._seen) - nerr, "notes": notes, "checks": checks,
           "end": ECO.view(hive), "stats": hive["eco"]["stats"], "events": [e["text"] for e in H.events][-40:],
           "skeleton": "WP-05: the short checks a v1-kind hive can show; WP-29 completes the harness"}
    with open(os.path.join(args.out, name + ".json"), "w") as f:
        json.dump(out, f, indent=1, sort_keys=True, default=str)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(args.out, name + ".csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    fails = [c for c in checks if not c["pass"]]
    print("hollow_economy: %s - %d beats of %.0f s in %.2f s, %d women of %d places; %d checks, %d short of target; "
          "%s" % (name, beats, args.dt, secs, len(women), cap, len(checks), len(fails),
                  os.path.join(args.out, name + ".json")))
    for c in checks:
        print("  %-4s %-5s %s: %s (target %s)" % (c["id"], "ok" if c["pass"] else "SHORT", c["what"], c["value"],
                                                  c["target"]))
    for n in notes:
        print("  note: %s" % n)
    return 0


def _checks(hive, rows, args):
    """The short forms of ECONOMY 10.2 a v1-kind hive can show (WP-29 completes the set)."""
    eco = hive["eco"]
    out = []

    def c(id_, what, value, target, ok):
        out.append({"id": id_, "what": what, "value": value, "target": target, "pass": bool(ok)})
    old = [r for r, t in eco["debt_t"].items() if eco["debt"].get(r, 0) > 0 and
           float(eco.get("t", 0)) - float(t) > 24 * GH]
    c("H1", "care debts older than a game day", old, "none", not old)
    made, spill = eco["stats"].get("made", {}), eco["stats"].get("spill", {})
    worst = max([(spill.get(r, 0.0) / made[r], r) for r in made if made[r] > 1e-6] or [(0.0, None)])
    c("H2", "the largest spill share of a resource's production", [round(worst[0], 3), worst[1]], "<= 0.25",
      worst[0] <= 0.25)
    for d in range(3):
        n = len(rows) or 1
        full = sum(1 for r in rows if r["bank%d" % (d + 1)] >= 0.6) / n
        c("H5", "deck %d: hours with its bank >= 0.6" % (d + 1), round(full, 3), ">= 0.70 (small), 0.85",
          full >= (0.70 if args.size == "small" else 0.85))
    failed = sum(1 for r in rows for d in range(3) if r["band%d" % (d + 1)] == "failed")
    c("H5", "deck-hours dark", failed, "0", failed == 0)
    from sentient.hollow import economy as ECO
    floor = {"torque": 0.3, "sap": 0.5, "water": 0.25, "pneuma": 0.3}
    share_t = {"torque": 0.80, "sap": 0.85, "water": 0.95, "pneuma": 0.90}
    live = [k for k in floor if ECO._modelled(hive, k)]
    if not live:
        c("H6", "lines with a live producer", "none yet (the v1 kinds make none: each holds its founding value)", "-",
          True)
    for k in live:
        sh = sum(1 for r in rows if r[k] >= floor[k]) / float(len(rows) or 1)
        c("H6", "%s at or above %.2f" % (k, floor[k]), round(sh, 3), ">= %.2f" % share_t[k], sh >= share_t[k])
    fl = max([r["failing"] for r in rows] or [0])
    c("H7", "women past a floor mark at once (at most)", fl, "0", fl == 0)
    held = [r["held"] / max(1, r["captives"]) for r in rows if r["captives"]]
    share = round(sum(held) / len(held), 3) if held else 0.0
    c("H11", "the share of the hive's women held in a device", share, "0.35-0.65 (all kinds)", True)
    stuck = [r["t_gh"] for r in rows if r["debt"] > 0 and r["held"] == 0]
    c("H12", "hours with a debt and nobody held (a deadlock)", len(stuck), "0", not stuck)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="The factory's balance harness (skeleton, WP-05).")
    ap.add_argument("--size", default="small", choices=SIZES)
    ap.add_argument("--doctrine", default="labor", choices=DOCTRINES)
    ap.add_argument("--days", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--out", required=True, help="a directory outside the repository")
    ap.add_argument("--scenario", default="steady")
    ap.add_argument("--dt", type=float, default=GH, help="clock seconds a beat (50 = a game hour)")
    args = ap.parse_args(argv)
    if refuse_inside(args.out):
        print("hollow_economy: --out %s is inside the repository - refused (write under a scratch directory)" % args.out,
              file=sys.stderr)
        return 2
    if not (args.days > 0 and 0 < args.dt <= 24 * GH):
        print("hollow_economy: --days must be > 0 and --dt 0 < dt <= 1200", file=sys.stderr)
        return 2
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
