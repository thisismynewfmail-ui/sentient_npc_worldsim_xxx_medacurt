#!/usr/bin/env python3
"""A contact sheet of your kind in seconds, without a browser: its real geometry and moving parts round real women in her
real pose, true base colours, plain light (no textures, no shader surface, her clothes as plain blocks). For silhouette, mass,
value, joints and fit, as often as you like; the shaders' surface, glows and the checklist are the device gallery's.

  python3 -B sketch.py kind_<key>.js [pose_<key>.js] --out sketch.png [--repo <checkout>] [--size 480x360] [--mode struggle:1]
                       [--heights 1.67,1.5,1.92] [--looks "slim,long skirt,broad and long-haired,dress"] [--empty]

Cells: 1 view by day, 2 by night, 3 the other side by night, 4 her right side, 5 behind, 6 above, 7 the pixels of 30 m by
night (x4), 8 the value map, 9 `detail` with demo.st2. Drafts are registered in a copy (as check_fit.py does)."""
import argparse
import os
import shutil
import sys
import tempfile

import _mods

ap = argparse.ArgumentParser()
ap.add_argument("kind")
ap.add_argument("pose", nargs="?")
ap.add_argument("--out", required=True)
ap.add_argument("--repo", default=_mods.REPO)
ap.add_argument("--size", default="480x360")
ap.add_argument("--mode", default="endure")
ap.add_argument("--heights", default="1.67,1.55,1.8")
ap.add_argument("--looks", default="slim,long skirt,broad and long-haired")
ap.add_argument("--occ", type=int, default=0, help="how many seats are taken (0: all)")
ap.add_argument("--empty", action="store_true", help="one more cell: nobody in it")
a = ap.parse_args()
w, h = (int(x) // 8 * 8 for x in a.size.split("x"))
md = (a.mode.split(":") + ["0", "0"])[:3]
tmp = tempfile.mkdtemp(prefix="sketch_")
try:
    three, key = _mods.draft(a.repo, tmp, a.kind, a.pose)
    r = _mods.run(tmp, three, "carry.mjs", {"k0": 1.329, "k1": -0.29, "hook": int(os.environ.get("HOOK", "4")), "az": float(os.environ.get("AZ", "0.75")), "key": key, "all": True, "occ": a.occ, "w": w, "h": h, "mode": [md[0], float(md[1]), float(md[2])], "out": os.path.abspath(a.out), "empty": a.empty,
                                             "heights": [float(x) for x in a.heights.split(",")], "looks": a.looks.split(","), "clothes": _mods.clothes(a.repo)})
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if not r or r.get("err"):
    print("FAIL", r); sys.exit(1)
ok = r["worst"] < 0.12 and r["fewest"] >= r["n0"] and not r["errors"]
print("ok  " if ok else "FAIL", "a cut flask goes from its hook to the rack in one path: the farthest step %.3f m in 1/20 s, never fewer than %d ripe ones in view of %d; %s" % (r["worst"], r["fewest"], r["n0"], r["errors"]), r["end"], r["sinew"])
sys.exit(0 if ok else 1)
