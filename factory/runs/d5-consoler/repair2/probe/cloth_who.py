#!/usr/bin/env python3
"""Does the machine stay out of her body and her clothes? One kind against real women, in seconds, without a browser.

  python3 -B check_fit.py kind_<key>.js [pose_<key>.js] [--repo <checkout>] [--slot 0] [--modes ...] [--allow 0.02]

The kind may be a draft: it is laid over a copy of the checkout's modules and registered there (and so is the pose).
Three heights, four outfits (long skirt, dress, long hair, a broad build), calm and fighting, both demo states, a jolt:
every solid surface of the device (statics, moving parts, instances, SKIN pieces) against every box of her body and the
walls of her skirts; then what her hands, soles and back rest on. `att:` parts touch her on purpose: listed, not judged.
Not seen: movement made only in a shader (BREATHE, PERI, SWAY) - leave 2 cm for it."""
import argparse
import shutil
import sys
import tempfile

import _mods

ap = argparse.ArgumentParser()
ap.add_argument("kind", help="kind_<key>.js, or a kind's key when the checkout already has it")
ap.add_argument("pose", nargs="?")
ap.add_argument("--repo", default=_mods.REPO)
ap.add_argument("--slot", type=int, default=0)
ap.add_argument("--modes", default="endure,struggle:1,panic:1,despair:0:1", help="mode[:sg[:sa]],...")
ap.add_argument("--heights", default="1.5,1.67,1.92")
ap.add_argument("--allow", type=float, default=0.02, help="how deep a pad may press into her, m")
ap.add_argument("--ms", action="store_true", help="where the time goes")
a = ap.parse_args()
fails = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


tmp = tempfile.mkdtemp(prefix="check_fit_")
try:
    three, key = _mods.draft(a.repo, tmp, a.kind, a.pose)
    modes = [[m.split(":")[0]] + [float(x) for x in (m.split(":")[1:] + ["0", "0"])[:2]] for m in a.modes.split(",")]
    r = _mods.run(tmp, three, "check_fit.mjs", {"key": key, "slot": a.slot, "modes": modes, "heights": [float(h) for h in a.heights.split(",")], "clothes": _mods.clothes(a.repo)})
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if not r or r.get("err"):
    sys.exit("FAIL " + (r or {}).get("err", "no result"))
check(not r["errors"], "the kind builds and runs, the pose is registered (%s)" % ("; ".join(r["errors"][:3]) or "no errors"))
print("     %d points of the machine within her reach, %d moments; seat at (%.2f, %.2f, %.2f)%s" % (r["points"], r["moments"], *r["seat"], "  " + str({k: round(v) for k, v in r["ms"].items()}) if a.ms else ""))
# allowed: her thighs sink about 4 cm into a pad whose top is the seat's height (poses.js seat()); one foot rail serves soles 0.20-0.27 m
# under the seat; hair gives way to a rest; a hand (a box 0.16-0.2 m thick) closes round a bar
LIMIT = {"hand (holds on)": 0.1, "hair": 0.1}
limit = lambda k: LIMIT.get(k.split(" | ")[-1], 0.055 if k.endswith(" on)") else a.allow)
bad = [(k, v) for k, v in r["hits"] if not k.startswith("att:") and v["v"] > limit(k)]
check(not bad, "no solid part of the machine deeper than %.0f mm inside her body%s" % (a.allow * 1000, "".join(
    "\n       %-34s %5.1f cm at (%.2f, %.2f, %.2f)   %.2f m, %s, %s; %d points" % (k, v["v"] * 100, *v["at"], *v["where"], v["n"]) for k, v in bad[:14])))
soft = [(k, v) for k, v in r["hits"] if v["v"] > 0.005 and (k.startswith("att:") or v["v"] <= limit(k))]
if soft:
    print("     touching her (allowed): " + "; ".join("%s %.1f cm" % (k, v["v"] * 100) for k, v in soft[:10]))
for k, v in sorted(r["cloth"], key=lambda q: -q[1]["n"])[:60]: print(k, v["n"], v["at"])
