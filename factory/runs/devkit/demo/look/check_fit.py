#!/usr/bin/env python3
"""Does the machine stay out of her body and her clothes? One kind against real women, in seconds, without a browser.

  python3 -B check_fit.py kind_<key>.js [pose_<key>.js] [--repo <checkout>] [--slot 0] [--modes ...] [--allow 0.02]

The kind may be a draft: it is laid over a copy of the checkout's modules and registered there (and so is the pose).
Three heights, four outfits (long skirt, dress, long hair, a broad build), calm and fighting, both demo states, a jolt:
every solid surface of the device (statics, moving parts, instances, SKIN pieces) against every box of her body and the
walls of her skirts; then what her hands, soles and back rest on. `att:` parts touch her on purpose: listed, not judged.
Not seen: movement made only in a shader (BREATHE, PERI, SWAY) - leave 2 cm for it."""
import argparse
import json
import os
import re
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
key = re.sub(r"^kind_|\.js$", "", os.path.basename(a.kind))
fails = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


def edit(path, fn):
    s = open(path, encoding="utf-8").read()
    n = fn(s)
    assert n != s, "nothing changed in " + path
    open(path, "w", encoding="utf-8").write(n)


tmp = tempfile.mkdtemp(prefix="check_fit_")
try:
    three = _mods.copy(a.repo, tmp, [f for f in (a.kind if a.kind.endswith(".js") else None, a.pose) if f])
    hol = os.path.join(tmp, "hollow")
    aggs = [os.path.join(hol, "kinds_%s.mjs" % x) for x in ("fold", "works", "engine", "every")]
    if a.kind.endswith(".js") and not any("kind_%s.mjs" % key in open(p, encoding="utf-8").read() for p in aggs):
        edit(aggs[0], lambda s: "import * as __k from './kind_%s.mjs';\n" % key + "collect({ %s: __k, ".join(s.rsplit("collect({", 1)) % key)
    if a.pose:
        nm = os.path.basename(a.pose)[:-3]
        p = os.path.join(hol, "poses_all.mjs")
        if nm not in re.sub(r"//.*", "", open(p, encoding="utf-8").read()):
            edit(p, lambda s: s + "\nimport './%s.mjs';\n" % nm)
    # (her boxes and her skirt's rings, kept on her geometry in the copy: person.js itself does not need them)
    edit(os.path.join(tmp, "person.mjs"), lambda s: s.replace("  box(c, s, F, opts = {}) {", "  box(c, s, F, opts = {}) {\n    (this.boxes || (this.boxes = [])).push({ c: c.slice(), s: s.slice(), rot: opts.rot ? opts.rot.slice() : null });", 1)
         .replace("    g.computeBoundingSphere();\n    return g;", "    g.computeBoundingSphere(); g.userData.boxes = this.boxes;\n    return g;", 1)
         .replace("    const P = this.pos, N = this.nor;\n", "    const P = this.pos, N = this.nor; this.rings = rings;\n", 1))
    src = open(os.path.join(tmp, "person.mjs"), encoding="utf-8").read()
    assert all(x in src for x in ("this.boxes = []", "g.userData.boxes", "this.rings = rings")), "person.js changed: the three replacements above no longer fit"
    modes = [[m.split(":")[0]] + [float(x) for x in (m.split(":")[1:] + ["0", "0"])[:2]] for m in a.modes.split(",")]
    r = _mods.run(tmp, three, "check_fit.mjs", {"key": key, "slot": a.slot, "modes": modes, "heights": [float(h) for h in a.heights.split(",")], "clothes": _mods.clothes(a.repo)})
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if not r or r.get("err"):
    sys.exit("FAIL " + (r or {}).get("err", "no result"))
check(not r["errors"], "the kind builds and runs, the pose is registered (%s)" % ("; ".join(r["errors"][:3]) or "no errors"))
print("     %d points of the machine within her reach, %d moments; seat at (%.2f, %.2f, %.2f)%s" % (r["points"], r["moments"], *r["seat"], "  " + str({k: round(v) for k, v in r["ms"].items()}) if a.ms else ""))
SAT = 0.055                                           # her thighs sink about 4 cm into a pad whose top is the seat's height (poses.js seat()); one foot rail serves
limit = lambda k: SAT if k.endswith(" on)") else a.allow   # soles 0.20-0.27 m under the seat: 4 cm into the tallest woman's, 4 cm under the shortest's
bad = [(k, v) for k, v in r["hits"] if not k.startswith("att:") and v["v"] > limit(k)]
check(not bad, "no solid part of the machine deeper than %.0f mm inside her body%s" % (a.allow * 1000, "".join(
    "\n       %-34s %5.1f cm at (%.2f, %.2f, %.2f)   %.2f m, %s, %s; %d points" % (k, v["v"] * 100, *v["at"], *v["where"], v["n"]) for k, v in bad[:14])))
soft = [(k, v) for k, v in r["hits"] if v["v"] > 0.005 and (k.startswith("att:") or v["v"] <= limit(k))]
if soft:
    print("     touching her (allowed): " + "; ".join("%s %.1f cm" % (k, v["v"] * 100) for k, v in soft[:10]))
big = [(k, v) for k, v in r["cloth"] if v["n"] > 6 * r["moments"] / 12]
check(not big, "nothing stands through her skirt's cloth%s" % "".join(
    "\n       %-34s about %d cm2 at a time, e.g. (%.2f, %.2f, %.2f)   %.2f m, %s, %s" % (k, max(1, round(v["n"] / (r["moments"] / 2) * 0.64)), *v["at"], *v["where"]) for k, v in big[:10]))
print("\nwhat she rests on (calm; m from the hand, the back, the soles to the nearest solid thing; aim for < 0.02, soles too):")
for x in r["rest"]:
    say = lambda v: "%.3f %-18s" % (v[0], v[1]) if v else "nothing within 0.3   "
    print("  %.2f m, state %d   hand L %s hand R %s back %s soles %.2f / %.2f over %s" % (x["h"], x["st"], say(x.get("hand L")), say(x.get("hand R")), say(x.get("back")), x["soles"][0][0], x["soles"][1][0], x["soles"][0][1]))
feet = [(x["h"], s[0]) for x in r["rest"] for s in x["soles"]]
off = sorted({(h, round(g, 2)) for h, g in feet if not -0.045 <= g <= 0.045})
check(not off, "both soles within 4.5 cm of what carries them at every height%s" % ("".join("; %.2f m: %+.2f m" % x for x in off)))
print("\n%d failure(s)" % len(fails))
sys.exit(1 if fails else 0)
