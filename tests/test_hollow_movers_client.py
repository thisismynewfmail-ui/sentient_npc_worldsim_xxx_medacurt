"""The Ways' other movers and the loading arms in the browser (design/transport.md sections 2 and 8; web/js/hollow/
ways_movers.js, ways_arms.js), run in Node.js on the browser's own code by tests/hollow_movers_client.mjs:

  1. the path (3.2): the server's own vectors, a square rounded by its half side is a circle, no way has a break, the metres run are the speed's integral;
  2. nobody's space: the people measured again on the crowd figure lie within the space the arms keep out of, and no arm of any
     kind, at six places a rail may run, ever puts a link, its hand or its load there, over every move and every flinch; at the
     stations the server's planner makes, every machine has its arm, and every good of the kinds' rows its arm or its reason;
  3. the timing: a piece taken at the machine's own tray, hung on its own slot as it passes, 2-3 s, no jump; it waits at a halted
     way, draws up from anybody nearer than 1.2 m, sags without power;
  4. the part as a whole: rides, slots that got away, supplies from slots that truly carry them, halts, pumps, a resync eased,
     the server's ids and its metres to go, the racks' part beside it, a hall of fifteen arms, the budgets (8 draws, triangles, 0.5 ms, no allocation), the light rule, no program of its own, everything disposed;
  5. junk in every message: nothing thrown, nothing drawn wrong;  6. the doors: chores.backRack, conduits.pumpSites.

    python tests/test_hollow_movers_client.py                (< 60 s; Node.js 22.15 or newer, else a skip line)
"""
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rows():
    """What each kind makes and eats by the server's own rows: the arms' tables are held to them."""
    sys.path.insert(0, ROOT)
    from sentient.hollow import kindspec
    return json.dumps({k: {d: [r for r in (s.get(d) or {}) if not r.startswith("_")] for d in ("makes", "eats")} for k, s in kindspec.SPECS.items()})


def main():
    node = shutil.which("node")
    if not node:
        print("skip: Node.js is not installed")
        return 0
    probe = subprocess.run([node, "-e", "process.exit(require('module').registerHooks ? 0 : 1)"], capture_output=True)
    if probe.returncode:
        print("skip: this Node.js has no module hooks (22.15 or newer has)")
        return 0
    r = subprocess.run([node, "--expose-gc", os.path.join(ROOT, "tests", "hollow_movers_client.mjs")], cwd=ROOT, capture_output=True, text=True, timeout=600,
                       env=dict(os.environ, ROWS=rows()))
    sys.stdout.write(r.stdout)
    if r.returncode and "FAIL" not in r.stdout:
        sys.stdout.write("FAIL the run broke off: " + r.stderr[-2000:] + "\n")
    return 1 if r.returncode else 0


if __name__ == "__main__":
    sys.exit(main())
