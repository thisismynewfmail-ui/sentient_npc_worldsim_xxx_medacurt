"""Probe P4 (verifier, WP-V1IMG): her body (every mesh, surface sampled 8 mm apart) against the cocoon's back-shell sheet
(the analytic solid cocoonShellGeo draws: |x| <= coHalfW(y), y <= coTop(x), coZin <= z <= coZout) and the two knuckled
tracks up its flanks (tubes, radius 0.029 m about their centre lines) - with the body language her snapshot carries in the
game (em, cold, pain).  The people suite checks the bands against her and the static body only in front of her middle and
inside her head; nothing checks her back, shoulders, arms or hair against the shell.
Usage: python3 -B p4_body_shell.py <worktree>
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
tmp = tempfile.mkdtemp(prefix="v1img_p4_")
tp.copy_modules(tmp)
cm = tp.captive_mind()
base = tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(cm))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates()))
old = "expr: ['scared', 0.5], hold: e.last.hold }"
assert base.count(old) == 1
base = base.replace(old, "expr: ['scared', 0.5], em: globalThis.EM || undefined, cold: globalThis.COLD || 0, pain: globalThis.PAIN || 0, hold: e.last.hold }")
INJ = r"""
  // P4: the shell's analytic solid (devices.js's own functions, copied)
  const cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const CO_ZT = 0.17, CO_ZC = 0.235, CO_TH = 0.11, CO_TOP = 1.88, CO_NOTCH = 1.06;
  const coSS = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const coHalfW = (y) => 0.37 + 0.1 * coSS(0.85, 1.45, y);
  const coTop = (x) => { const a = Math.abs(x); return CO_NOTCH + (CO_TOP - CO_NOTCH) * coSS(0.25, 0.35, a) - 0.18 * coSS(0.25, 0.3, a) * (1 - coSS(0.31, 0.43, a)) - 0.08 * coSS(0.41, 0.48, a); };
  const coZin = (x, y) => CO_ZC + 0.04 * (1 - coSS(0, 0.36, y)) - (CO_ZC - CO_ZT) * Math.min(1, (x / 0.37) * (x / 0.37));
  const coZout = (x, y) => coZin(x, y) + CO_TH + 0.05 * (1 - Math.min(1, (x / 0.37) * (x / 0.37)));
  const inShell = (p) => { const [x, y, z] = p; if (y < 0 || Math.abs(x) > coHalfW(y) || y > coTop(x)) return -1; const zi = coZin(x, y); if (z < zi || z > coZout(x, y)) return -1; return z - zi; };
  const track = [];
  for (const s of [-1, 1]) { const pts = []; for (let k = 0; k <= 40; k++) { const y = 0.05 + (CO_TOP - 0.13) * k / 40; pts.push([s * (coHalfW(y) + 0.014), y, CO_ZT + 0.024]); } track.push(pts); }
  const inTrack = (p) => { let best = -1; for (const pts of track) for (let k = 0; k + 1 < pts.length; k++) { const a = pts[k], b = pts[k + 1];
      const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], ap = [p[0] - a[0], p[1] - a[1], p[2] - a[2]], L = ab[0] * ab[0] + ab[1] * ab[1] + ab[2] * ab[2];
      const t = Math.max(0, Math.min(1, (ap[0] * ab[0] + ap[1] * ab[1] + ap[2] * ab[2]) / L)), d = Math.hypot(ap[0] - ab[0] * t, ap[1] - ab[1] * t, ap[2] - ab[2] * t);
      best = Math.max(best, 0.029 - d); } return best; };
  const meshName = (o) => { let n = o; while (n && !n.name) n = n.parent; return n ? n.name : '?'; };
  out.P4 = A.map((c) => {
    const dev = D.devAt(c.x, Y, c.z);
    let shell = -1, shellAt = null, trk = -1, trkAt = null, n = 0;
    herSamples(c.e, dev, -1, 3, 0.008, (p) => { n++;
      const d = inShell(p); if (d > shell) { shell = d; shellAt = p.map((v) => +v.toFixed(3)); }
      const t = inTrack(p); if (t > trk) { trk = t; trkAt = p.map((v) => +v.toFixed(3)); } });
    return { who: c.h + ' ' + c.look + ' f' + c.f, n, shell: +(1000 * shell).toFixed(1), shellAt, track: +(1000 * trk).toFixed(1), trackAt: trkAt };
  });
"""
anchor = "  out.A = A.map((c) => {"
assert base.count(anchor) == 1
base = base.replace(anchor, INJ + anchor)
anchor2 = "  step(100);\n"
CASES = [("no em", None, 0, 0), ("sadness 1.0", ["sadness", 1.0], 0, 0), ("fear 1.0", ["fear", 1.0], 0, 0), ("boredom 1.0", ["boredom", 1.0], 0, 0),
         ("shame 1.0", ["shame", 1.0], 0, 0), ("cold 1.0", None, 1.0, 0), ("pain 1.0", None, 0, 1.0), ("joy 1.0", ["joy", 1.0], 0, 0)]
for name, em, cold, pain in CASES:
    js = base.replace(anchor2, "  step(100);\n  globalThis.EM = %s; globalThis.COLD = %s; globalThis.PAIN = %s;\n  step(45);\n" % (json.dumps(em), cold, pain))
    res = tp.node_run(node, tmp, "p4.mjs", js)
    if not res or res.get("error"):
        print(name, "error", res and res.get("error"))
        continue
    P = res["P4"]
    ws = max(P, key=lambda r: r["shell"])
    wt_ = max(P, key=lambda r: r["track"])
    print("%-12s shell: worst %+6.1f mm inside (%s at %s; %d of 12 women inside)   tracks: worst %+6.1f mm (%s at %s; %d inside)" % (
        name, ws["shell"], ws["who"], ws["shellAt"], sum(1 for r in P if r["shell"] > 0), wt_["track"], wt_["who"], wt_["trackAt"], sum(1 for r in P if r["track"] > 0)))
shutil.rmtree(tmp, ignore_errors=True)
