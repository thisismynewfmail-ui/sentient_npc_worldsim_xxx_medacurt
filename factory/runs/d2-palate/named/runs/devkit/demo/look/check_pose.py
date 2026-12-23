#!/usr/bin/env python3
"""One pose module against the real person.js, poses.js and standins.js, in about ten seconds and without a browser.

  python3 -B check_pose.py [pose_<key>.js] [--repo <checkout>] [--hx '{"pu": [0, 0.5, 1]}'] [--modes endure,watch,doze]

Default: the demo beside this file on the integration preview. Prints G9 (the neutral envelope, over your extras too),
the jolt rule, the pose's own checks, the crowd's figure against the live woman, the room she takes, bytes a call."""
import argparse
import json
import os
import re
import shutil
import sys
import tempfile

import _mods

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("pose", nargs="?", default=os.path.join(HERE, "pose_demo.js"))
ap.add_argument("--repo", default=_mods.REPO)
ap.add_argument("--name", help="the hold kind, when it is not the file's key (a second pose of the module: healer)")
ap.add_argument("--hx", default="{}", help="the extras to sweep: {name: [values]}")
ap.add_argument("--modes", default="endure,watch,doze,despair,listen")
ap.add_argument("--heights", default="1.5,1.67,1.92")
a = ap.parse_args()
file = os.path.basename(a.pose)[len("pose_"):-3]
key = a.name or file
fails = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


src = open(a.pose, encoding="utf-8").read()
imp = [x for x in re.findall(r"from\s+'([^']+)'|import\s+'([^']+)'", src) for x in x if x]
check(imp == ["./poses.js"], "%s imports ./poses.js and nothing else (%s)" % (os.path.basename(a.pose), ", ".join(imp)))
tmp = tempfile.mkdtemp(prefix="check_pose_")
try:
    three = _mods.copy(a.repo, tmp, [a.pose])
    r = _mods.run(tmp, three, "check_pose.mjs", {"key": key, "file": file, "hx": json.loads(a.hx), "modes": a.modes.split(","),
                                                  "heights": [float(h) for h in a.heights.split(",")], "clothes": _mods.clothes(a.repo)})
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if not r:
    sys.exit(1)
check(r["registered"] and not r["errors"], "registerPose took '%s', nothing refused, nothing threw (%s)" % (key, "; ".join(r["errors"][:4]) or "no errors"))
if r["registered"]:
    g = r["g9"]
    check(not g["bad"], "G9: %d targets (%d modes x sg, sa 0/1 x 2 slots x 10 kicks x 7 moments x %d sets of extras x heights %s) inside the envelope%s"
          % (g["n"], 35, r["combos"], a.heights, "".join("\n       " + b for b in g["bad"])))
    for k, lim, s in r["seen"]:
        print("       %-36s %7.3f .. %6.3f   %s" % (k, s[0], s[1], "" if lim[0] <= -9 and lim[1] >= 9 else "limits %s .. %s" % tuple("-" if abs(x) >= 9 else x for x in lim)))
    check(not g["sag"], "the jolt is a flinch, never a sag%s" % "".join("\n       " + b for b in g["sag"]))
    for ok, what in r["checks"] or [[False, "the pose has no checks(T)"]]:
        check(ok, "its own: " + what)
    ag = r["agree"]
    check(ag["worst"] <= 0.02, "the crowd's figure within 2 cm of the live woman at 12 joints (%d moments; worst %.1f mm: %s)" % (ag["n"], ag["worst"] * 1000, ag["at"]))
    check(r["alloc"][1] - r["alloc"][0] < 8, "nothing allocated per call by the pose itself (%.0f bytes a call; the registry's own %.0f)" % (r["alloc"][1], r["alloc"][0]))
    print("\nhands and face at rest (mode endure), her frame, m:   height, extras, grip L, grip R, the middle of her face")
    for h, cb, L, Q, H in r["grips"]:
        print("  %.2f %-24s %s  %s  %s" % (h, cb, *("(%6.3f %6.3f %6.3f)" % tuple(x) for x in (L, Q, H))))
    print("\nthe room she takes, m (x right, y up from the pose's origin, z back; she faces -z; four builds and outfits):")
    print("  %-22s" % "" + "".join("%-34s" % ("%.2f m %s" % (h, w)) for h, w, _ in r["room"]))
    for part in ("head+hair", "torso", "upper arms", "forearms+hands", "thighs", "shins+feet", "skirt"):
        for ax, i in (("x", 0), ("y", 1), ("z", 2)):
            print("  %-16s %s    " % (part if ax == "x" else "", ax) + "".join("%-34s" % ("%6.2f .. %5.2f" % (b[part][i], b[part][i + 3]) if part in b else "-") for _, _, b in r["room"]))
print("\n%d failure(s)" % len(fails))
sys.exit(1 if fails else 0)
