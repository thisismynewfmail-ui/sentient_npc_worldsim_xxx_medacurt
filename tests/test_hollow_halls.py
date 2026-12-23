"""The architecture of the v2 hives' halls (WP-33: web/js/hollow/halls.js, halls_great.js), judged in Node over real plans.

The data side is made here, from the generator, the stamp and the server's own walk, for a hive of each size (one of them turned):
the voxels as chunk payloads, the plan message and the registry (tools/hollow_halls_dump.py: the hall sheet tool's own dump) and
keep.json, the places nothing may stand in - every cell the server's walkers reach from the gate with the height of its surface (3 m
over it stay free, but for the 0.3 m along a wall), every device's blocks and the floor plan its placement books, the consoles with
their stands, the doors.  What only the client knows - the kinds' drawn bodies, the pipes' and the capsules' ways as they are drawn,
the tanks, the buds, the doorway plaques - tests/hollow_halls_judge.mjs takes from the client's own code, and the racks' rails from the
plan message's `ways` (none there: the ring's two rails on decks 2 and 3).  The judge then builds the halls' part of any checkout over
them on the real hub and holds it against:

  (a) no vertex, and no point of a large face, in a kept place, the room of the racks under their rails overhead included; no face
      before a doorway's plate as one walks up to it;
  (b) the budgets: 40 draws and 200 k triangles in the busiest view, 120 k vertices a deck (on the low level a third of each), 32
      programs with the devices' own, build slices of 3 ms a frame, 0.2 ms of script a frame;
  (c) plans broken every way a message can be, chunks that are not there, a hive dug out: nothing thrown, nothing said, no junk drawn;
  (d) nothing made on the heap in a frame, standing still or walking, but for the numbers the engine boxes by itself;
  (e) the light rule: on foot through seven halls, the power failing on the way, no uniform (the world's, the devices', the halls'
      own) moves by more than 0.25 in a frame, none swings faster than 2 Hz;
  (f) everything given back once the hive is far, and by dispose().

The judge is judged first: a small thing planted in every kind of kept place is found, and things where they may stand are let be.
Without a halls.js the data, the judge and the hub's other parts, (c) and (e), are tested.  And the hall sheet tool and its dump
write nothing into a repository.

    python tests/test_hollow_halls.py [--plans small,medium,large] [--web <web folder>]
    python tests/test_hollow_halls.py --data <folder outside the repository> [--size medium --doctrine harvest --seed 1234 --rot 0]
                                                          (one plan's data, for tests/hollow_halls_judge.mjs run by hand)
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
FAILS = []
PLANS = {"small": ("labor", 4242, 1), "medium": ("harvest", 1234, 0), "large": ("choir", 77, 2)}      # doctrine, seed, turn
SLICE, FRAME = 3.0, 0.2                                                      # ms a frame (what may be in view: the judge's `limit`)
HEAP = 256       # bytes a frame: what the engine boxes by itself (16 a number, in calls it did not inline: its choice, not ours); a small
                 # object a hall or a mesh would be thousands.  Who leaves what is printed from 48 on


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


# ------------------------------------------------------------------------------------------------- the data side
def keep_data(plan, hive):
    """The places a plan keeps free, in world cells: what tests/hollow_halls_judge.mjs reads as keep.json."""
    from sentient.hollow import hive_gen2 as G2
    from sentient.hollow import stamp as ST
    from sentient.hollow.devices import KINDS
    from sentient.hollow.hive2 import walk as W
    to_world, rot = ST.transform(hive, plan)
    stamped = ST.present_ids(hive)
    cells = G2.overlay(plan, present=lambda s: s["id"] in stamped)
    g = plan["grid"]
    world = W.World(g, plan["columns"], plan["y_max"], overlay=cells)
    allow = W.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2))
    reach = W.nav_reach(world, tuple(plan["gate"]["outside"]), allow)
    oy = int(hive["y"])
    walk = []
    for (x, y, z), (s, _how) in sorted(reach.items()):
        X, Y, Z = to_world(x, y, z)
        walk += [X, Y, Z, round(oy + s, 3)]

    def wbox(b):
        p, q = to_world(*b[:3]), to_world(*b[3:6])
        return [min(p[0], q[0]), min(p[1], q[1]), min(p[2], q[2]), max(p[0], q[0]), max(p[1], q[1]), max(p[2], q[2])]
    devices, consoles, live = [], [], set()
    for d in plan["devices"]:
        kind, a = d["kind"], d["a"]
        if kind == "pen":
            continue                                 # (a pen is floor: its cells are walked)
        on = kind == "stand" or (d["id"] in stamped and kind in KINDS)
        if on:
            live.add(d["id"])
        own = [p[:3] for p in d.get("parts") or ()] or [a]
        fp = d.get("fp") or ([a[0], a[1], a[2], a[0], a[1] + 2, a[2]] if kind == "stand" else None)      # (a stand holds a figure)
        devices.append({"id": d["id"], "kind": kind, "live": on, "deck": d.get("deck"), "hall": d.get("hall") or d.get("room"), "local": list(a),
                        "a": list(to_world(*a)), "f": (int(d["f"]) + rot) & 3, "cells": [list(to_world(*c)) for c in own],
                        "fp": wbox(fp) if fp else None})
        if on and d.get("stand"):
            consoles.append({"dev": d["id"], "cell": list(to_world(*a)), "stand": list(to_world(*d["stand"]))})
    for c in plan.get("consoles") or ():
        if c.get("dev") in live:
            consoles.append({"dev": c["dev"], "cell": list(to_world(*c["cell"])), "stand": list(to_world(*c["stand"]))})
    doors = [{"id": d["id"], "role": d.get("role"), "f": (int(d["f"]) + rot) & 3, "cells": [list(to_world(*c)) for c in d["cells"]]} for d in plan.get("doors") or ()]
    o = to_world(0, 0, 0)
    ex, ez = to_world(1, 0, 0), to_world(0, 0, 1)
    return {"v": 1, "frame": {"o": list(o), "ex": [ex[i] - o[i] for i in range(3)], "ez": [ez[i] - o[i] for i in range(3)]},
            "walk": walk, "devices": devices, "consoles": consoles, "doors": doors}


def write_data(out, size, doctrine, seed, rot=0):
    """One plan's data in the folder `out`: the hall sheet tool's dump and keep.json.  (plan, hive, keep)"""
    import hollow_halls_dump as HD
    from sentient.hollow import hive_gen2 as G2
    plan = G2.build_hive2(seed, doctrine, size)
    hive = HD.hive_record(plan, seed, doctrine, size, HD.AT, rot)
    HD.dump(out, size, doctrine, seed, rot=rot, plan=plan)
    keep = keep_data(plan, hive)
    with open(os.path.join(out, "keep.json"), "w") as f:
        json.dump(keep, f, separators=(",", ":"))
    return plan, hive, keep


def judge_data(name, plan, keep):
    """The data itself: what must be true of it whatever the halls look like."""
    walk = {tuple(keep["walk"][i:i + 3]) for i in range(0, len(keep["walk"]), 4)}
    check(len(walk) > 2500, "%s: the walkers reach %d cells" % (name, len(walk)))
    low = [keep["walk"][i + 3] - keep["walk"][i + 1] for i in range(0, len(keep["walk"]), 4)]
    check(min(low) >= -0.01 and max(low) <= 1.01, "%s: every surface lies in its own cell (%.2f..%.2f over its floor)" % (name, min(low), max(low)))
    off = [c["dev"] for c in keep["consoles"] if tuple(c["stand"]) not in walk]
    check(not off, "%s: every stamped device's and console's stand is walked (%d)%s" % (name, len(keep["consoles"]), " - not " + ", ".join(off[:6]) if off else ""))
    off = [d["id"] for d in keep["doors"] if not any(tuple(c) in walk for c in d["cells"])]
    check(not off, "%s: every door is gone through (%d)%s" % (name, len(keep["doors"]), " - not " + ", ".join(off[:6]) if off else ""))
    live = [d for d in keep["devices"] if d["live"]]
    kinds = {d["kind"] for d in live}
    check(len(kinds) >= 14 and all(d["cells"] for d in live), "%s: %d devices of %d kinds stand in it, %d more are planned" % (name, len(live), len(kinds), len(keep["devices"]) - len(live)))
    to, bad = keep["frame"], []
    for d in keep["devices"]:                        # (the frame the judge tells places in: a cell's own place, whatever the turn)
        p = [to["o"][i] + to["ex"][i] * d["local"][0] + to["ez"][i] * d["local"][2] + (d["local"][1] if i == 1 else 0) for i in range(3)]
        if p != d["a"]:
            bad.append(d["id"])
    check(not bad, "%s: the plan's frame turns every device's place into its world cell%s" % (name, " - not " + ", ".join(bad[:4]) if bad else ""))


# ------------------------------------------------------------------------------------------------- the verdict
def judge_self(res):
    for s in res.get("self") or ():
        for k, c in s["cases"].items():
            if k == "places":
                continue
            check(c["want"] == c["got"] and (c["n"] > 0 or not c["want"]), "the judge, %s: %s%s" % (
                s["plan"], k, "" if c["want"] == c["got"] else " - wanted %s, got %s %s" % (c["want"], c["got"], json.dumps(c.get("samples"))[:300])))


def judge_halls(p, low=False):
    n = p["plan"] + (", the low level" if low else "")
    I = p.get("intrusions")
    if I:
        s = "; ".join("%s %s%s by %s at %s" % (q["hall"], q["why"], " (%s)" % q["of"] if q["of"] else "", q["mesh"], q["at"]) for q in I["samples"][:6])
        check(I["total"] == 0 and I["junk"] == 0, "%s: (a) nothing of %d vertices and %d faces stands in a kept place%s" % (
            n, I["verts"], I["faces"], "" if not I["total"] else " - %d do: %s: %s" % (I["total"], json.dumps(I["hits"]), s)))
        if I["told"]:
            print("     (%s, told, no fault: bay = where a planned device will stand, its kind not stamped yet; pipe = inside a pipe: %s)" % (n, json.dumps(I["told"])))
    rails = p.get("rails")
    if rails and not low:
        check(not rails["off"], "%s: %d m of rails, each as long as the plan says (%s)%s" % (n, rails["metres"], rails["from"], " - not " + "; ".join(rails["off"][:4]) if rails["off"] else ""))
    b, L = p["busiest"], p["busiest"]["limit"]
    check(p["build"]["meshes"] > 0, "%s: %d meshes are built" % (n, p["build"]["meshes"]))
    check(b["draws"]["draws"] <= L["draws"], "%s: (b) at most %d draws in view (%d, from %s)" % (n, L["draws"], b["draws"]["draws"], b["draws"]["hall"]))
    check(b["tris"]["tris"] <= L["tris"], "%s: (b) at most %d triangles in view (%d, from %s)" % (n, L["tris"], b["tris"]["tris"], b["tris"]["hall"]))
    check(max(p["build"]["perDeck"]) <= L["verts"], "%s: (b) at most %d vertices a deck (%s)" % (n, L["verts"], p["build"]["perDeck"]))
    g = p.get("programs")
    if g:
        check(g["all"] <= g["limit"], "%s: (b) at most %d programs with the devices' own %d (%s)" % (n, g["limit"], g["devices"], "; ".join(g["fresh"][:6]) or "every one a device's"))
    if p.get("slices"):                              # (a loaded machine stretches a frame now and then: nine in ten hold)
        check(p["slices"]["p90"] <= SLICE * 1.5, "%s: (b) the halls are built in slices of %.0f ms a frame (%s)" % (n, SLICE, json.dumps(p["slices"])))
        check(p["slices"]["p99"] <= SLICE * 2.5, "%s: (b) and no one piece of the work is much longer than a slice (%.1f ms)" % (n, p["slices"]["p99"]))
    judge_frame(n, "the halls", p.get("frame"))
    judge_frame(n, "the mood", p.get("mood"))
    f = p.get("free")
    if f:
        check(f["made"] > 0 and f["kept"] == 0 and f["undisposed"] == 0, "%s: (f) a hive left far behind gives everything back (%s)" % (n, json.dumps(f)))
        check(f["again"] > 0 and f["afterDispose"] == 0 and not f["inScene"] and f["listeners"][1] < f["listeners"][0],
              "%s: (f) it is built again on coming back, and dispose() leaves nothing: no geometry, no group, no listener" % n)
    said = (p.get("warns") or []) + (p.get("errors") or [])
    check(not said, "%s: nothing is said on the console%s" % (n, " - " + " | ".join(said)[:900] if said else ""))


NOTHING = ("null", "a string", "no halls", "no column", "no wells", "a surface that is no number", "no chunk there")


def judge_junk(junk):
    for k, r in junk.items():
        ok = not r["threw"] and not r["warns"] and not r["nan"] and (r["meshes"] == 0 or k not in NOTHING)
        check(ok, "(c) junk, %s: %s" % (k, "nothing thrown, nothing said, %d meshes" % r["meshes"] if ok else json.dumps(r)[:700]))


def judge_frame(n, whose, f):
    for what, q in (("standing still", f), ("walking", f["walking"])) if f else ():
        made = q["bytes"]
        check(q["ms"] <= FRAME, "%s: (b) a frame of %s costs at most %.1f ms of script, %s (%.4f)" % (n, whose, FRAME, what, q["ms"]))
        check(made is not None and made <= HEAP, "%s: (d) a frame of %s makes nothing on the heap, %s (%s bytes%s)" % (
            n, whose, what, made, "" if (made or 0) < 48 else ", by " + "; ".join(f.get("who") or [])))


def judge_light(li):
    if not check(isinstance(li, dict) and not li.get("err"), "(e) the look's uniforms are watched%s" % (" - " + str(li.get("err"))[:700] if isinstance(li, dict) and li.get("err") else "")):
        return
    w = li["watched"]
    check(len(w) >= 4, "(e) %d of them hold light (%s)" % (len(w), ", ".join(q["id"] for q in w)[:300]))
    bad = [q for q in w if q["most"] > 0.25]
    check(not bad, "(e) none moves by more than 0.25 in a frame of %d m on foot through %d halls, the power failing on the way%s" % (li["metres"], li["halls"], " - " + json.dumps(bad)[:500] if bad else " (at most %.3f)" % max([q["most"] for q in w] or [0])))
    bad = [q for q in w if q["hz"] > 2]
    check(not li.get("warns"), "(e) nothing is said on the console on the way%s" % (" - " + "; ".join(li["warns"])[:500] if li.get("warns") else ""))
    check(not bad, "(e) none swings faster than 2 Hz%s" % (" - " + json.dumps(bad)[:500] if bad else " (at most %.2f)" % max([q["hz"] for q in w] or [0])))


def run_judge(node, dirs, web, extra):
    cmd = [node, os.path.join(ROOT, "tests", "hollow_halls_judge.mjs"), "--data", ",".join(dirs), "--web", web] + list(extra)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1500)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        check(False, "the judge ran in Node (%s)" % (r.stderr.strip()[-2500:] or r.stdout.strip()[-2500:]))
        return None


def judge_tools(node, tmp):
    """tools/hollow_halls_gallery.mjs and its dump: an out or cache folder in a repository is refused before anything is made."""
    inside = os.path.join(ROOT, ".halls_probe")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", NODE_PATH=os.path.join(tmp, "none"))
    gallery, dump = os.path.join(ROOT, "tools", "hollow_halls_gallery.mjs"), os.path.join(ROOT, "tools", "hollow_halls_dump.py")

    def run(cmd):
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120, cwd=ROOT, env=env)
        return r.returncode, r.stdout, r.stderr
    ok = os.path.join(tmp, "sheets")
    if node:
        rc, o, e = run([node, gallery, "--dry-run", "--out", ok])
        check(rc == 0 and ("out: " + ok) in o and not os.path.exists(ok), "the sheet tool takes a folder outside, prints it, and a dry run makes nothing and needs no browser (rc %s %s)" % (rc, e.strip()[:200]))
        for what, a in (("an out folder", ["--out", inside]), ("a cache folder", ["--out", ok, "--cache", inside]), ("a folder spelled with '..'", ["--out", os.path.join(ROOT, "tools", "..", "web", "x")])):
            rc, o, e = run([node, gallery, "--dry-run"] + a)
            check(rc == 2 and "refused" in e and not os.path.exists(inside), "the sheet tool refuses %s inside the repository (rc %s %s)" % (what, rc, e.strip()[:160]))
        rc, o, e = run([node, gallery, "--out", ok, "--compare", ok])
        check(rc == 2 and "drawn over" in e and not os.path.exists(ok), "the sheet tool compares no run with itself (rc %s %s)" % (rc, e.strip()[:160]))
        rc, o, e = run([node, gallery, "--out", ok, "--compare", tmp])
        check(rc == 2 and "report.json" in e and not os.path.exists(ok), "the sheet tool wants an earlier run to compare with (rc %s %s)" % (rc, e.strip()[:160]))
    rc, o, e = run([sys.executable, "-B", dump, "--out", inside])
    check(rc == 2 and "refused" in e and not os.path.exists(inside), "the dump refuses a folder inside the repository (rc %s %s)" % (rc, e.strip()[:160]))


def main(argv=None):
    ap = argparse.ArgumentParser(description="The halls' architecture against real plans.")
    ap.add_argument("--plans", default="small,medium,large")
    ap.add_argument("--web", default=os.path.join(ROOT, "web"))
    ap.add_argument("--data")
    ap.add_argument("--size", default="medium")
    ap.add_argument("--doctrine")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--rot", type=int)
    a = ap.parse_args(argv)
    if a.data:
        import hollow_halls_dump as HD
        if HD.repository_of(a.data) is not None:
            print("test_hollow_halls: refused - %s is inside a repository; give a path outside it" % a.data)
            return 2
        doc, seed, rot = PLANS[a.size]
        write_data(os.path.abspath(a.data), a.size, a.doctrine or doc, seed if a.seed is None else a.seed, rot if a.rot is None else a.rot)
        print("data: %s - node tests/hollow_halls_judge.mjs --data %s --web web --report" % (a.data, a.data))
        return 0
    t0 = time.time()
    node = shutil.which("node")
    tmp = tempfile.mkdtemp(prefix="halls-test-")
    try:
        judge_tools(node, tmp)
        dirs = []
        for size in [s for s in a.plans.split(",") if s in PLANS]:
            doc, seed, rot = PLANS[size]
            d = os.path.join(tmp, size)
            plan, _hive, keep = write_data(d, size, doc, seed, rot)
            judge_data("%s %s %d rot %d" % (size, doc, seed, rot), plan, keep)
            del plan
            dirs.append(d)
        if not node:
            print("skip the judge: no Node.js")
        else:
            built = os.path.exists(os.path.join(a.web, "js", "hollow", "halls.js"))
            res = run_judge(node, dirs, a.web, ["--self-test"] + ([] if built else ["--only-self"]))
            if res:
                judge_self(res)
            if not built:
                print("skip (a), (b), (d) and (f): no web/js/hollow/halls.js in this checkout")
            elif res:
                for p in res["plans"]:
                    judge_halls(p)
                more = run_judge(node, dirs[:1], a.web, ["--do", "keep,junk", "--low"])
                if more:
                    judge_halls(more["plans"][0], low=True)
                    judge_junk(more["junk"])
            more = run_judge(node, dirs[:1], a.web, ["--do", "light" if built else "light,junk", "--light-only"])
            if more:
                if not built:                        # (what the hub's other parts make of them)
                    judge_junk(more["junk"])
                judge_light(more.get("light"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.1fs" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
