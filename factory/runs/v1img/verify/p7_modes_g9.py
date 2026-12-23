"""Probe P7 (verifier, WP-V1IMG): G9 for the bands in every mode a cocoon captive shows (the people suite checks the
bands only in 'endure', at one moment): the B set (1.50, 1.67, 1.92 m x every mode), 20 moments over 4 s, with and
without the snapshot's body language (em fear 1.0).
Usage: python3 -B p7_modes_g9.py <worktree>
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
tmp = tempfile.mkdtemp(prefix="v1img_p7_")
tp.copy_modules(tmp)
cm = tp.captive_mind()
base = tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(cm))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates()))
old = "expr: ['scared', 0.5], hold: e.last.hold }"
base = base.replace(old, "expr: ['scared', 0.5], em: globalThis.EM || undefined, hold: e.last.hold }")
INJ = r"""
  const worst = {};
  for (let r = 0; r < 20; r++) {
    step(6);
    for (const c of B) {
      const dev = D.devAt(c.x, Y, c.z), cb = cocoonBands(dev);
      let start = 0;
      const solids = cb.rings.map((R) => { const sg = bandSolid(cb.pos, start, R, cb.np); start += R * (cb.np + 1) * 3; return sg; });
      for (let b = 0; b < 4; b++) {
        const [y0, y1] = cb.bands[b].slab, solid = b < 2 ? [solids[b]] : [solids[2], solids[3]];
        let deep = -1e9;
        herSamples(c.e, dev, y0 - 0.01, y1 + 0.01, 0.008, (p) => { for (const sd of solid) deep = Math.max(deep, depthIn(sd, p)); });
        const key = c.h + ' ' + c.md + ' sg' + c.sg + ' sa' + c.sa + ' b' + b;
        worst[key] = Math.max(worst[key] === undefined ? -1e9 : worst[key], deep);
      }
    }
  }
  out.P7 = worst;
"""
anchor = "  out.A = A.map((c) => {"
base = base.replace(anchor, INJ + anchor)
for em in [None, ["fear", 1.0]]:
    js = base.replace("const out = {};", "const out = {}; globalThis.EM = %s;" % json.dumps(em), 1)
    res = tp.node_run(node, tmp, "p7.mjs", js)
    if not res or res.get("error"):
        print(em, "error", res and res.get("error"))
        continue
    W = res["P7"]
    srt = sorted(W.items(), key=lambda kv: -kv[1])
    print("em %-16s cases %d; bands inside her (> 1 mm): %d; nearest approach %.1f mm (%s); five nearest: %s" % (
        json.dumps(em), len(W), sum(1 for v in W.values() if v > 0.001), 1000 * srt[0][1], srt[0][0], [(k, round(1000 * v, 1)) for k, v in srt[:5]]))
shutil.rmtree(tmp, ignore_errors=True)
