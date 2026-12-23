"""Probe P8 (verifier; P1 at the in-between heights 1.55-1.86 m, WP-V1IMG): the cocoon's bands are fitted when she is put in (0.5 s, 1.2 s) and again only when her
hips move > 3 cm.  Her snapshot's body language (em: the dominant emotion; cold; pain) bends her chest and spine in
person.js's emotion layer, and holdPose's 'cocoon' case does not reset chestX/spineX.  Does a change of her feeling after
the fit put a band through her (G9)?

Runs the people suite's own COCOON_JS (same women, same measurement) with the snapshot's em/cold/pain switched after the
fit, then the suite's own cocoon_checks on the result.
Usage: python3 -B p1_posture.py <worktree>
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile

wt = sys.argv[1]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)

node = shutil.which("node")
tmp = tempfile.mkdtemp(prefix="v1img_p1_")
tp.copy_modules(tmp)
cm = tp.captive_mind()
base = tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(cm))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates()))
old = "expr: ['scared', 0.5], hold: e.last.hold }"
assert base.count(old) == 1
base = base.replace(old, "expr: ['scared', 0.5], em: globalThis.EM || undefined, cold: globalThis.COLD || 0, pain: globalThis.PAIN || 0, hold: e.last.hold }")
anchor = "  step(100);\n"
assert base.count(anchor) == 1
oldA = "for (const h of [1.5, 1.67, 1.92]) for (const look of Object.keys(LOOKS)) {"
assert base.count(oldA) == 1
base = base.replace(oldA, "for (const h of [1.55, 1.6, 1.74, 1.8, 1.86]) for (const look of Object.keys(LOOKS)) {")
base = base.replace("const x = 4 + 6 * (n % 12), z = 8, f = n % 4", "const x = 4 + 6 * (n % 10), z = 8 + 6 * Math.floor(n / 10), f = n % 4")

CASES = [
    ("in-between heights, no em", None, None, None, None),
    ("in-between heights, sadness after the fit", None, ["sadness", 1.0], 0, 0),
]
_UNUSED = [
    ("baseline (no em)", None, None, None, None),
    ("em sadness 1.0 after the fit", None, ["sadness", 1.0], 0, 0),
    ("em grief 0.8 after the fit", None, ["grief", 0.8], 0, 0),
    ("em fear 1.0 after the fit", None, ["fear", 1.0], 0, 0),
    ("em fear 0.3 at the fit, sadness 1.0 later", ["fear", 0.3], ["sadness", 1.0], 0, 0),
    ("em joy 1.0 at the fit, sadness 1.0 later", ["joy", 1.0], ["sadness", 1.0], 0, 0),
    ("cold 1.0 after the fit", None, None, 1.0, 0),
    ("em sadness 1.0 at the fit (constant)", ["sadness", 1.0], ["sadness", 1.0], 0, 0),
]
summary = []
for name, em0, em1, cold, pain in CASES:
    js = base.replace(anchor, "  globalThis.EM = %s;\n  step(100);\n  globalThis.EM = %s; globalThis.COLD = %s; globalThis.PAIN = %s;\n  step(45);\n"
                      % (json.dumps(em0), json.dumps(em1), json.dumps(cold or 0), json.dumps(pain or 0)))
    res = tp.node_run(node, tmp, "p1.mjs", js)
    tp.FAILS.clear()
    print("=" * 20, name)
    if not res:
        print("no result")
        continue
    print("built/reached:", [(c["h"], c["look"], c["built"], c["reach"], round(1000*max((x["deep"] for x in c.get("bands") or []), default=-1),1)) for c in res["A"]])
    worst = max((x["deep"] for c in res["A"] for x in c.get("bands") or []), default=None)
    per = []
    for c in res["A"]:
        for b, x in enumerate(c.get("bands") or []):
            if x["inside"]:
                per.append(("%.2f %s f%d" % (c["h"], c["look"], c["f"]), ["hips", "shins", "armL", "armR"][b], x["inside"], round(1000 * x["deep"], 1)))
    tp.cocoon_checks(res)
    print("worst depth %.1f mm (positive: inside her); bands through her: %d" % (1000 * worst, len(per)))
    for p in per[:24]:
        print("   ", p)
    summary.append((name, round(1000 * worst, 1), len(per), len(tp.FAILS)))
print()
for s in summary:
    print("SUMMARY %-48s worst %+6.1f mm  bands-through %2d  failed checks %d" % s)
shutil.rmtree(tmp, ignore_errors=True)
