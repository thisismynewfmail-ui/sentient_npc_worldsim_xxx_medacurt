"""The racks in the browser (WAYS3: web/js/hollow/ways_math.js, vessels.js, ways.js), judged in Node by
tests/hollow_ways_client.mjs over a small hive and a world of walls made there:

  * the path, the motion and the slots by the server's own formulas (and against tests/ways_vectors.json, once it is there);
  * every load a shape of its own, a rack inside the room the server keeps clear for it;
  * the budgets over 26 views: racks and loads 14 draws and 160 k triangles, rails and hatches 4 draws (a hoist's wheels one more);
  * no shader program the devices have not got; nothing made on the heap in a frame; the script time with 220 racks in view;
  * every slot drawn where the server has it, a correction eased, never backwards; no load changed in sight;
  * a jam's lurch running down the line and dying away, a hatch's curtain parting for each rack;
  * the light rule: nothing that glows moves by more than 0.05 a frame, the racks glowing on when the power is gone;
  * nothing drawn through walls, on decks unseen or inside the rock; junk plans and messages: nothing thrown, nothing drawn;
  * the gallery tool writes nothing into a repository.

    python tests/test_hollow_ways_client.py [--timing]        (--timing holds the script time against 1.2 ms: a quiet machine)
"""
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def main(argv):
    node = shutil.which("node")
    if not check(bool(node), "node is there"):
        return 1
    judge = os.path.join(ROOT, "tests", "hollow_ways_client.mjs")
    r = subprocess.run([node, "--expose-gc", judge] + [a for a in argv if a == "--timing"], cwd=ROOT, capture_output=True, text=True, timeout=600)
    print(r.stdout, end="")
    n = sum(1 for line in r.stdout.splitlines() if line.startswith("ok   "))
    check(r.returncode == 0 and n >= 40, "the judge: %d checks passed, exit %d%s" % (n, r.returncode, (": " + r.stderr[-1500:]) if r.returncode and r.stderr else ""))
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
