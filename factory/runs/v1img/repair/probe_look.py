"""Repair probe (WP-V1IMG): the people suite's own cocoon harness with her gaze on a target, as the snapshot's `look` turns her
head in the game (person.js: yaw to +-1.22 rad, pitch -0.5..0.6) - which neither the builder's, the verifier's nor the first
repair's checks passed. Every case: height, build, hair, mode, feeling (em), pain, cold and a gaze [yaw, pitch] held through
two seconds. Prints, a case each, her samples in or within 1 cm of the static body and the crystals, and her head's clearance.
Usage: python3 -B probe_look.py <worktree> <out.json> [batch 0..n-1 of n]"""
import importlib.util, itertools, json, os, re, shutil, sys, tempfile, subprocess

wt, outp = sys.argv[1], sys.argv[2]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
JS = tp.COCOON_JS

# her update as the game calls it: with a look point, her yaw, cold and pain
old = "em: e.em || undefined, hold: e.last.hold }"
assert JS.count(old) == 1
JS = JS.replace(old, "em: e.em || undefined, cold: e.cold || 0, pain: e.pain || 0, yaw: e.obj.rotation.y, look: e.lookAt || undefined, hold: e.last.hold }")
# the E set: the probe's own cases
a = JS.index("  const EM = [['fear', 'call'")
b = JS.index("  place(4, 64, 0, null);")
JS = JS[:a] + r"""
  const PC = /*PC*/[];
  n = 0;
  for (const q of PC) {
    const x = 4 + 4 * (n % 14), z = 15 + 7 * Math.floor(n / 14), f = n % 4;
    const e = place(x, z, f, dress(woman, q.h, q.look, q.hair), q.md, q.sg, q.sa, 'ce' + n, null, q.em ? [q.em, 1.0] : null);
    e.cold = q.cold || 0; e.pain = q.pain || 0;
    // the point she looks at: 2 m off, turned q.yaw from her own facing, raised for the pitch (from her eyes, 0.9 H up)
    if (q.gz) { const a2 = e.obj.rotation.y + q.gz[0], r2 = 2; e.lookAt = [e.obj.position.x - Math.sin(a2) * r2, e.obj.position.y + q.h * 0.9 - Math.tan(q.gz[1]) * r2, e.obj.position.z - Math.cos(a2) * r2]; }
    E.push({ e, x, z, f, h: q.h, md: q.md, look: q.look + ' ' + q.hair + ' ' + JSON.stringify(q.gz) + (q.pain ? ' pain' : '') + (q.cold ? ' cold' : ''), em: q.em, inside: 0, deep: -1e9 });
    n++;
  }
""" + JS[b:]
cm = tp.captive_mind()
SG = {}
for md, sg, sa in tp.cocoon_modes(cm):
    SG.setdefault(md, (sg, sa))
cases = []
HAIR = [("slim", "braid"), ("broad", "long_straight"), ("dress", "twin_tails"), ("slim", "high_ponytail"), ("broad", "long_waves"), ("skirt", "side_ponytail"),
        ("slim", "twin_braids"), ("broad", "hime")]
GAZES = [(y, p) for y in (-1.22, -0.8, -0.4, 0.0, 0.4, 0.8, 1.22) for p in (-0.5, 0.0, 0.6)]
STATES = [("call", "fear", 0, 0), ("endure", None, 0, 0), ("despair", "sadness", 1.0, 1.0), ("claustro", "fear", 0, 0)]
for h in (1.92, 1.67, 1.5):
    for (look, hair), gz, (md, em, pain, cold) in itertools.product(HAIR, GAZES, STATES):
        sg, sa = SG.get(md, (0, 0))
        cases.append({"h": h, "look": look, "hair": hair, "gz": gz, "md": md, "em": em, "pain": pain, "cold": cold, "sg": sg, "sa": sa})
if len(sys.argv) > 3 and sys.argv[3] == "tall":
    cases = [c for c in cases if c["h"] == 1.92]
bs = 70
# (the suite's own run of COCOON_JS: its module copies and its clothes)
src = open(os.path.join(wt, "tests", "test_hollow_people.py"), encoding="utf-8").read()
node = shutil.which("node")
rows, grid = [], None
TMP = tempfile.mkdtemp(prefix="probe_look_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
tp.copy_modules(TMP)
import atexit
atexit.register(shutil.rmtree, TMP, True)
for i in range(0, len(cases), bs):
    js = (JS.replace("/*PC*/[]", json.dumps(cases[i:i + bs])).replace("/*COCOON_MODES*/[]", json.dumps([["endure", 0, 0]]))
          .replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())))
    res = tp.node_run(node, TMP, "probe_look.mjs", js)
    if res.get("error"):
        raise SystemExit(res["error"][:3000])
    rows += res["E"]
    grid = res["grid"]
    bad = [r for r in res["E"] if r["body"]["near"] or r["body"]["cryst"] or r["deep"] >= 0]
    print("batch %d: %d cases, %d touch; head nearest %.2f px" % (i // bs, len(res["E"]), len(bad), -max(r["deep"] for r in res["E"])), flush=True)
json.dump({"cases": rows, "grid": grid}, open(outp, "w"))
bad = [r for r in rows if r["body"]["near"] or r["body"]["cryst"] or r["deep"] >= 0]
print("%d cases; %d in or within 1 cm of the static body or a crystal, or with it in her head's box" % (len(rows), len(bad)))
for r in sorted(bad, key=lambda r: -r["body"]["near"])[:40]:
    print(" ", r["h"], r["md"], r["look"], r["em"], "near", r["body"]["near"], "inside", r["body"]["inside"], "cryst", r["body"]["cryst"], "head", r["deep"], r["body"]["ex"][:2])
