"""The racks in the browser (WAYS3: web/js/hollow/ways_math.js, vessels.js, ways.js), judged in Node by
tests/hollow_ways_client.mjs over a small hive and a world of walls made there:

  * the path, the motion and the slots by the server's own numbers (some kept in the judge; all of tests/ways_vectors.json where
    sentient/hollow/ways_path.py is, and it is an error when that file is missing then);
  * where the server's half is merged: real hives' plans, every way as long, every slot in the place and with the load ways_path.py
    says, and the vessels a rack holds as sentient/hollow/ways.py counts them;
  * every load a shape of its own, the rack in the size it was ordered in, every vessel inside it and none in another;
  * the budgets over 26 views: racks and loads 14 draws and 160 k triangles, rails and hatches 4 draws (a hoist's or a ring's wheels one
    more);
  * no shader program the devices have not got; nothing made on the heap in a frame; the script time with 220 racks in view;
  * every slot drawn where the server has it, a correction eased, no line ever backwards; no load changed in sight;
  * a crane that goes to and fro without a jump, its girder on two rails and nothing deeper under it than its room; a hoist's crates
    clear of each other;
  * a ring's return wheels where the plan has them, turning with the line, no rail round them; a forgotten hive's racks gone;
  * a jam's lurch running down the line and dying away, a hatch's curtain parting for each rack;
  * the light rule: nothing that glows moves by more than 0.05 a frame (goods hung in sight too), the racks glowing on when the power
    is gone;
  * nothing drawn through walls, on decks unseen or inside the rock; junk plans and messages: nothing thrown, nothing drawn;
  * the gallery tool writes nothing into a repository.

    python tests/test_hollow_ways_client.py [--timing]        (--timing holds the script time against 1.2 ms: a quiet machine)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def to_and_fro(S, ln):
    """A crane's metre of its open line (hive2/ways.py: its girder travels the line to and fro): out, back, and a soft turn at each end."""
    a, u = min(0.8, ln / 4.0), S % (2 * ln)
    u = min(u, 2 * ln - u)
    soft = lambda x: (x * x + a * a) / (2 * a) if x < a else x
    return soft(u) if u < ln / 2 else ln - soft(ln - u)


def real_plans(judge, node):
    """The browser against the server over real hives, once the server's half is in the tree."""
    have = [os.path.exists(os.path.join(ROOT, "sentient", "hollow", *f)) for f in (("ways_path.py",), ("hive2", "ways.py"), ("ways.py",))]
    sys.path.insert(0, ROOT)
    table = json.loads(subprocess.run([node, judge, "--table"], cwd=ROOT, capture_output=True, text=True, timeout=60).stdout)
    if have[2]:
        from sentient.hollow import ways as WAYS
        check(table == dict(WAYS.VESSELS), "a rack holds as many vessels as the server's ways.py counts: %s" % sorted(set(table.items()) ^ set(WAYS.VESSELS.items())))
    else:
        print("     (sentient/hollow/ways.py is not merged here: the vessels' table is the judge's copy)")
    if not (have[0] and have[1]):
        print("     (the server's geometry is not merged here: no real plan to hold the browser to)")
        return
    from sentient.hollow import hive_gen2 as G2, stamp as ST, ways_path as WP
    from sentient.hollow.manager import HollowManager
    for size, doc, rot in (("small", "labor", 0), ("medium", "harvest", 1), ("large", "choir", 2)):
        plan = G2.build_hive2(1234, doc, size)
        hive = {"id": "h1", "name": "judged", "gen": 2, "seed": 1234, "doctrine": doc, "size": size, "x": 4096, "y": 64, "z": 4096, "rot": rot,
                "devices": {}, "grown": [], "dead": False}
        tw = ST.transform(hive, plan)[0]
        e = plan["extent"]
        a, b = tw(e[0], 0, e[1]), tw(e[2], 0, e[3])
        hive["bounds"] = hive["extent"] = [min(a[0], b[0]), min(a[2], b[2]), max(a[0], b[0]), max(a[2], b[2])]

        class Stand:
            plans = {"h1": plan}
            _growth_progress = staticmethod(HollowManager._growth_progress)
        msg = HollowManager.plan_msg(Stand(), hive)
        q = {r: (7 * i + 3) % 21 for i, r in enumerate(sorted({r for w in msg["ways"] for r, _ in w["mix"]}))}
        S, want = 12.5, []
        for i, w in enumerate(msg["ways"]):
            if w["m"] not in ("rack", "bridge", "hoist"):
                continue
            path = WP.fillet(w["pts"], w["loop"])
            n, pitch = WP.slots(path["len"], w["pitch"])
            rows = []
            for k in range(w["slots"]):
                s = WP.slot_s(k, pitch, S, path["len"])
                if w["m"] == "bridge" and not w["loop"]:
                    s = to_and_fro(k * pitch + S, path["len"])
                p = WP.at(path, s)
                s = WP.slot(i, k, w["mix"], q, {r: table.get(r, 9) for r, _ in w["mix"]})
                rows.append([p[0], p[1], p[2], s["gap"], None if s["empties"] else s["res"], s["n"]])
            want.append({"id": w["id"], "len": w["len"], "slot": rows})
        fd, path = tempfile.mkstemp(suffix=".json")
        try:
            with os.fdopen(fd, "w") as f:
                json.dump({"name": size + " " + doc, "msg": msg, "want": want, "S": S, "q": q}, f)
            r = subprocess.run([node, judge, "--only", "real", "--plan", path], cwd=ROOT, capture_output=True, text=True, timeout=300)
        finally:
            os.unlink(path)
        print(r.stdout, end="")
        check(r.returncode == 0 and "ok   a real" in r.stdout, "the browser and the server agree on a %s %s hive%s" % (size, doc, (": " + r.stderr[-800:]) if r.stderr else ""))


def main(argv):
    node = shutil.which("node")
    if not check(bool(node), "node is there"):
        return 1
    judge = os.path.join(ROOT, "tests", "hollow_ways_client.mjs")
    r = subprocess.run([node, "--expose-gc", judge] + [a for a in argv if a == "--timing"], cwd=ROOT, capture_output=True, text=True, timeout=600)
    print(r.stdout, end="")
    n = sum(1 for line in r.stdout.splitlines() if line.startswith("ok   "))
    check(r.returncode == 0 and n >= 76, "the judge: %d checks passed, exit %d%s" % (n, r.returncode, (": " + r.stderr[-1500:]) if r.returncode and r.stderr else ""))
    real_plans(judge, node)
    tool = os.path.join(ROOT, "tools", "hollow_ways_gallery.mjs")
    before = set(os.listdir(ROOT))
    for args, want in (((os.path.join(ROOT, "out_ways")), 2), ((os.path.join(ROOT, "tools", "x", "y")), 2)):
        q = subprocess.run([node, tool, "--dry-run", "--out", args], cwd=ROOT, capture_output=True, text=True, timeout=60)
        check(q.returncode == want and "refused" in q.stderr, "the gallery refuses an out dir inside the repository (exit %d)" % q.returncode)
    q = subprocess.run([node, tool, "--dry-run", "--views", "ring"], cwd=ROOT, capture_output=True, text=True, timeout=60)
    check(q.returncode == 0 and set(os.listdir(ROOT)) == before, "and says where it writes, outside it")
    print("%d FAILED" % len(FAILS) if FAILS else "all passed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
