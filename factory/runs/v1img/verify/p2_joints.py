"""Probe P2 (verifier, WP-V1IMG): does her body language (snapshot em) move her upper body in the cocoon at all, and how
far relative to the fitted bands?  Prints the device-frame positions of chest, shoulders and elbows before and after an
em change, the bands' fit counter, and the clamp's nearest approach (G9 depth) per moment for 3 s after the change.
Usage: python3 -B p2_joints.py <worktree> <em-json>
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile

wt = sys.argv[1]
em1 = sys.argv[2] if len(sys.argv) > 2 else '["sadness", 1.0]'
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
node = shutil.which("node")
tmp = tempfile.mkdtemp(prefix="v1img_p2_")
tp.copy_modules(tmp)
cm = tp.captive_mind()
js = tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(cm))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates()))
old = "expr: ['scared', 0.5], hold: e.last.hold }"
js = js.replace(old, "expr: ['scared', 0.5], em: e.em, hold: e.last.hold }")
INJ = r"""
  const J = (c) => { const dev = D.devAt(c.x, Y, c.z), m = c.e.model, r = {};
    for (const n of ['chest', 'shoulderL', 'elbowL', 'shoulderR', 'elbowR', 'head', 'hips']) { const v = local(dev, m.j[n]); r[n] = [+v.x.toFixed(4), +v.y.toFixed(4), +v.z.toFixed(4)]; }
    return r; };
  const g9 = (c) => {
    const dev = D.devAt(c.x, Y, c.z), cb = cocoonBands(dev);
    let start = 0;
    const solids = cb.rings.map((R) => { const sg = bandSolid(cb.pos, start, R, cb.np); start += R * (cb.np + 1) * 3; return sg; });
    const res = [];
    for (let b = 0; b < 4; b++) {
      const [y0, y1] = cb.bands[b].slab, solid = b < 2 ? [solids[b]] : [solids[2], solids[3]];
      let deep = -1e9, inside = 0;
      herSamples(c.e, dev, y0 - 0.01, y1 + 0.01, 0.006, (p) => { for (const sd of solid) { const d = depthIn(sd, p); if (d > 0.001) inside++; deep = Math.max(deep, d); } });
      res.push([inside, +(deep * 1000).toFixed(1)]);
    }
    return res;
  };
  const pick = [A[1], A[5], A[9], A[4]];
  out.P2 = { before: pick.map(J), g9before: pick.map(g9), n0: pick.map((c) => D.devAt(c.x, Y, c.z).vis.bands.n) };
  for (const c of A.concat(B)) c.e.em = /*EM1*/null;
  out.P2.track = [];
  for (let r = 0; r < 6; r++) { step(15); out.P2.track.push(pick.map(g9)); }
  out.P2.after = pick.map(J);
  out.P2.n1 = pick.map((c) => D.devAt(c.x, Y, c.z).vis.bands.n);
  out.P2.who = pick.map((c) => [c.h, c.look, c.f]);
"""
anchor = "  out.A = A.map((c) => {"
js = js.replace(anchor, INJ.replace("/*EM1*/null", em1) + anchor)
res = tp.node_run(node, tmp, "p2.mjs", js)
if res and res.get("error"):
    print(res["error"])
elif res:
    P = res["P2"]
    for i, w in enumerate(P["who"]):
        print("woman", w, "fits before", P["n0"][i], "after", P["n1"][i])
        for n in P["before"][i]:
            b, a = P["before"][i][n], P["after"][i][n]
            print("   %-10s before %s after %s  d=(%+.3f %+.3f %+.3f)" % (n, b, a, a[0] - b[0], a[1] - b[1], a[2] - b[2]))
        print("   g9 before (inside, mm; negative = clear)", P["g9before"][i])
        for r, t in enumerate(P["track"]):
            print("   g9 after %.1f s" % (0.5 * (r + 1)), t[i])
shutil.rmtree(tmp, ignore_errors=True)
