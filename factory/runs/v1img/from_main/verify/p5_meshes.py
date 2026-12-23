"""Probe P5 (verifier, WP-V1IMG): which of her meshes enter the cocoon's back-shell sheet and its tracks, and how far -
per mesh (named by the joint it hangs from), her surface sampled 8 mm apart, the women of the people suite's A set,
no snapshot body language (the suite's own conditions).
Usage: python3 -B p5_meshes.py <worktree>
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
tmp = tempfile.mkdtemp(prefix="v1img_p5_")
tp.copy_modules(tmp)
cm = tp.captive_mind()
base = tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(cm))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates()))
INJ = r"""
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
  const jointOf = (o) => { let n = o; const J = new Set(Object.values(o.userData && o.userData.j || {})); while (n) { for (const k in (A[0].e.model.j)) {} n = n.parent; } return ''; };
  out.P5 = A.map((c) => {
    const dev = D.devAt(c.x, Y, c.z), m = c.e.model, jn = new Map();
    for (const k in m.j) jn.set(m.j[k], k);
    const res = {};
    m.group.traverse((o) => {
      if (!o.isMesh || !o.geometry) return;
      let n = o, name = '';
      while (n && !jn.has(n)) n = n.parent;
      name = (n ? jn.get(n) : 'root') + (o.name ? ':' + o.name : '') + ':' + (o.geometry.type || '') + ':' + o.geometry.attributes.position.count;
      const pa = o.geometry.attributes.position, ix = o.geometry.index, nt = ix ? ix.count / 3 : pa.count / 3, L = [];
      let lo = [9, 9, 9], hi = [-9, -9, -9];
      for (let i = 0; i < pa.count; i++) { V.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); D._toLocal(dev, V, W2); L.push([W2.x, W2.y, W2.z]);
        for (let d = 0; d < 3; d++) { lo[d] = Math.min(lo[d], L[i][d]); hi[d] = Math.max(hi[d], L[i][d]); } }
      let sh = -1, shAt = null, tr = -1, trAt = null;
      for (let t = 0; t < nt; t++) {
        const a = L[ix ? ix.getX(t * 3) : t * 3], b = L[ix ? ix.getX(t * 3 + 1) : t * 3 + 1], cc = L[ix ? ix.getX(t * 3 + 2) : t * 3 + 2];
        const N = Math.max(1, Math.min(60, Math.ceil(Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Math.hypot(cc[0] - a[0], cc[1] - a[1], cc[2] - a[2])) / 0.008)));
        for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) {
          const p = [a[0] + (b[0] - a[0]) * i / N + (cc[0] - a[0]) * j / N, a[1] + (b[1] - a[1]) * i / N + (cc[1] - a[1]) * j / N, a[2] + (b[2] - a[2]) * i / N + (cc[2] - a[2]) * j / N];
          const d = inShell(p); if (d > sh) { sh = d; shAt = p.map((v) => +v.toFixed(3)); }
          const q = inTrack(p); if (q > tr) { tr = q; trAt = p.map((v) => +v.toFixed(3)); }
        }
      }
      if (sh > 0 || tr > 0) res[name] = { shell: +(1000 * sh).toFixed(1), shellAt: shAt, track: +(1000 * tr).toFixed(1), trackAt: trAt, box: [lo.map((v) => +v.toFixed(3)), hi.map((v) => +v.toFixed(3))] };
    });
    return { who: c.h + ' ' + c.look + ' f' + c.f, res };
  });
"""
anchor = "  out.A = A.map((c) => {"
base = base.replace(anchor, INJ + anchor)
res = tp.node_run(node, tmp, "p5.mjs", base)
if not res or res.get("error"):
    print("error", res and res.get("error"))
else:
    for w in res["P5"]:
        print(w["who"])
        for k, v in sorted(w["res"].items(), key=lambda kv: -max(kv[1]["shell"], kv[1]["track"])):
            print("   %-44s shell %+6.1f mm at %-24s track %+6.1f mm at %-24s box %s" % (k, v["shell"], v["shellAt"], v["track"], v["trackAt"], v["box"]))
shutil.rmtree(tmp, ignore_errors=True)
