"""Probe P3 (verifier, WP-V1IMG): her head against the cocoon (static body by material, bands, geodes) with the body
language her snapshot carries in the game (em: the dominant emotion), every mode a cocoon captive shows, women of
1.50-1.92 m, sampled every 3 frames for 4 s.  The people suite runs this check without em.
Usage: python3 -B p3_head.py <worktree>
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
tmp = tempfile.mkdtemp(prefix="v1img_p3_")
tp.copy_modules(tmp)
cm = tp.captive_mind()
base = tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(cm))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates()))
old = "expr: ['scared', 0.5], hold: e.last.hold }"
assert base.count(old) == 1
base = base.replace(old, "expr: ['scared', 0.5], em: globalThis.EM || undefined, hold: e.last.hold }")
# more heights in the B set
oldB = "for (const h of [1.5, 1.67, 1.92]) for (const [md, sg, sa] of MODES) {"
assert base.count(oldB) == 1
base = base.replace(oldB, "for (const h of [1.5, 1.62, 1.74, 1.86, 1.92]) for (const [md, sg, sa] of MODES) {")
INJ = r"""
  // P3: the head against each part, by name
  const parts = [];
  for (const m in kg) { const pa = kg[m].attributes.position, arr = []; for (let i = 0; i < pa.count; i++) arr.push(pa.getX(i), pa.getY(i), pa.getZ(i)); parts.push([m, arr]); }
  const P3 = {};
  for (let r = 0; r < 40; r++) {
    step(3);
    for (const c of B) {
      const dev = D.devAt(c.x, Y, c.z), cb = cocoonBands(dev), hj = c.e.model.j.head;
      const test = (name, arr) => { for (let i = 0; i < arr.length; i += 3) { V.set(arr[i], arr[i + 1], arr[i + 2]); D._toWorld(dev, V); hj.worldToLocal(V);
        const d = Math.min(4 - Math.abs(V.x), V.y, 8 - V.y, 4 - Math.abs(V.z)); const key = c.h + ' ' + c.md;
        if (!P3[key] || d > P3[key][0]) P3[key] = [+d.toFixed(3), name, [+(arr[i]).toFixed(3), +(arr[i + 1]).toFixed(3), +(arr[i + 2]).toFixed(3)]]; } };
      for (const [m, arr] of parts) test(m, arr);
      test('bands', Array.from(cb.pos));
    }
  }
  out.P3 = P3;
"""
anchor = "  out.B = B.map((c) => ({"
assert base.count(anchor) == 1
base = base.replace(anchor, INJ + anchor)
for em in [None, ["fear", 0.5], ["fear", 1.0], ["anxiety", 1.0], ["sadness", 1.0], ["surprise", 1.0], ["boredom", 1.0]]:
    js = base.replace("const out = {};", "const out = {}; globalThis.EM = %s;" % json.dumps(em), 1)
    res = tp.node_run(node, tmp, "p3.mjs", js)
    if not res or res.get("error"):
        print(em, "error", res and res.get("error"))
        continue
    P3 = res["P3"]
    worst = sorted(P3.items(), key=lambda kv: -kv[1][0])
    inside = [(k, v) for k, v in worst if v[0] >= 0]
    print("em %-18s cases %d  inside her head's box: %d  worst %s" % (json.dumps(em), len(P3), len(inside), worst[0]))
    for k, v in inside[:12]:
        print("      %-16s %+.3f px  %-8s at %s" % (k, v[0], v[1], v[2]))
shutil.rmtree(tmp, ignore_errors=True)
