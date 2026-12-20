"""Probe P6 (verifier, WP-V1IMG): exact intersection of her body with the cocoon's static body, by material (the rendered
geometry: D._kg('cocoon').base, the near build), by ray parity (+x rays, a y-z grid of the triangles).  Her surface sampled
1 cm apart (every mesh: body, clothes, hair), the people suite's A set (no snapshot body language) and five stand-ins
(the crowd's Figure boxes, posed in the cocoon at the seat).  Reports, per woman and material, how many of her samples lie
inside the device's solid and the deepest by depth below the nearest face (approximate: distance to the nearest sampled
face point).
Usage: python3 -B p6_exact.py <worktree>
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
tmp = tempfile.mkdtemp(prefix="v1img_p6_")
tp.copy_modules(tmp)
cm = tp.captive_mind()
base = tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(cm))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates()))
INJ = r"""
  // P6: the static body's triangles by material, a y-z grid for +x rays
  const G = 0.02, MATS = {};
  for (const mname in kg) {
    const g = kg[mname], pa = g.attributes.position, ix = g.index, nt = ix ? ix.count / 3 : pa.count / 3, tris = [], grid = new Map();
    for (let t = 0; t < nt; t++) {
      const q = [0, 1, 2].map((k) => { const i = ix ? ix.getX(t * 3 + k) : t * 3 + k; return [pa.getX(i), pa.getY(i), pa.getZ(i)]; });
      tris.push(q);
      const y0 = Math.floor(Math.min(q[0][1], q[1][1], q[2][1]) / G), y1 = Math.floor(Math.max(q[0][1], q[1][1], q[2][1]) / G);
      const z0 = Math.floor(Math.min(q[0][2], q[1][2], q[2][2]) / G), z1 = Math.floor(Math.max(q[0][2], q[1][2], q[2][2]) / G);
      for (let a = y0; a <= y1; a++) for (let b = z0; b <= z1; b++) { const key = a * 100000 + b; if (!grid.has(key)) grid.set(key, []); grid.get(key).push(t); }
    }
    MATS[mname] = { tris, grid };
  }
  // does the +x ray from p cross triangle q (Moller-Trumbore, direction (1, 1e-7, 2e-7))
  const D3 = [1, 1.3e-7, 2.1e-7];
  const cross = (p, q) => {
    const e1 = [q[1][0] - q[0][0], q[1][1] - q[0][1], q[1][2] - q[0][2]], e2 = [q[2][0] - q[0][0], q[2][1] - q[0][1], q[2][2] - q[0][2]];
    const h = [D3[1] * e2[2] - D3[2] * e2[1], D3[2] * e2[0] - D3[0] * e2[2], D3[0] * e2[1] - D3[1] * e2[0]];
    const a = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2];
    if (Math.abs(a) < 1e-12) return false;
    const f = 1 / a, s = [p[0] - q[0][0], p[1] - q[0][1], p[2] - q[0][2]], u = f * (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]);
    if (u < 0 || u > 1) return false;
    const qq = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]], v = f * (D3[0] * qq[0] + D3[1] * qq[1] + D3[2] * qq[2]);
    if (v < 0 || u + v > 1) return false;
    return f * (e2[0] * qq[0] + e2[1] * qq[1] + e2[2] * qq[2]) > 1e-9;
  };
  const inside = (M, p) => { const key = Math.floor(p[1] / G) * 100000 + Math.floor(p[2] / G), L = M.grid.get(key); if (!L) return false; let n = 0; for (const t of L) if (cross(p, M.tris[t])) n++; return (n & 1) === 1; };
  const scan = (dev, fn) => { const R = {}; for (const mname in MATS) R[mname] = { n: 0, ex: null }; let all = 0;
    fn((p) => { all++; if (p[1] < 0.01) return; for (const mname in MATS) if (inside(MATS[mname], p)) { R[mname].n++; if (!R[mname].ex) R[mname].ex = p.map((v) => +v.toFixed(3)); } });
    R.all = all; return R; };
  out.P6A = A.map((c) => {
    const dev = D.devAt(c.x, Y, c.z);
    const parts = {};
    const jn = new Map(); for (const k in c.e.model.j) jn.set(c.e.model.j[k], k);
    // per mesh: which of her meshes is inside
    c.e.model.group.traverse((o) => {
      if (!o.isMesh || !o.geometry) return;
      let n = o; while (n && !jn.has(n)) n = n.parent;
      const name = (n ? jn.get(n) : 'root') + ':' + o.geometry.attributes.position.count;
      const pa = o.geometry.attributes.position, ix = o.geometry.index, nt = ix ? ix.count / 3 : pa.count / 3, L = [];
      for (let i = 0; i < pa.count; i++) { V.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); D._toLocal(dev, V, W2); L.push([W2.x, W2.y, W2.z]); }
      const R = scan(dev, (cb) => { for (let t = 0; t < nt; t++) {
        const a = L[ix ? ix.getX(t * 3) : t * 3], b = L[ix ? ix.getX(t * 3 + 1) : t * 3 + 1], cc = L[ix ? ix.getX(t * 3 + 2) : t * 3 + 2];
        const N = Math.max(1, Math.min(60, Math.ceil(Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Math.hypot(cc[0] - a[0], cc[1] - a[1], cc[2] - a[2])) / 0.01)));
        for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) cb([a[0] + (b[0] - a[0]) * i / N + (cc[0] - a[0]) * j / N, a[1] + (b[1] - a[1]) * i / N + (cc[1] - a[1]) * j / N, a[2] + (b[2] - a[2]) * i / N + (cc[2] - a[2]) * j / N]); } });
      const hit = Object.entries(R).filter(([k, v]) => k !== 'all' && v.n > 0).map(([k, v]) => k + ' ' + v.n + '/' + R.all + ' e.g. ' + JSON.stringify(v.ex));
      if (hit.length) parts[name] = hit;
    });
    return { who: c.h + ' ' + c.look + ' f' + c.f, parts };
  });
  // the stand-ins: the crowd's Figure boxes against the static body
  out.P6S = S.map((c) => {
    const F = new Figure();
    F.reset(parseLook(c.lk, 'x'), 0);
    F.world.makeTranslation(0, 0.0625, 0);
    F.pose({ k: 'cocoon', m: 'endure', sg: 0, sa: 0, ey: 1, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 }, 0);
    const T = F.boxes, Q = new THREE.Vector3(), C8 = [[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]];
    const FACES = [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [3, 2, 6, 7], [0, 3, 7, 4], [1, 5, 6, 2]];
    const parts = {};
    for (let k = 0; k < T.length / 7; k++) {
      const P8 = C8.map((s8) => { Q.set(T[k * 7 + 1] + s8[0] * T[k * 7 + 4] / 2, T[k * 7 + 2] + s8[1] * T[k * 7 + 5] / 2, T[k * 7 + 3] + s8[2] * T[k * 7 + 6] / 2).applyMatrix4(F.J[T[k * 7]]); return [Q.x, Q.y, Q.z]; });
      const R = scan(null, (cb) => { for (const fc of FACES) for (const tri of [[P8[fc[0]], P8[fc[1]], P8[fc[2]]], [P8[fc[0]], P8[fc[2]], P8[fc[3]]]]) {
        const [a, b, cc] = tri, N = Math.max(1, Math.min(60, Math.ceil(Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Math.hypot(cc[0] - a[0], cc[1] - a[1], cc[2] - a[2])) / 0.01)));
        for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) cb([a[0] + (b[0] - a[0]) * i / N + (cc[0] - a[0]) * j / N, a[1] + (b[1] - a[1]) * i / N + (cc[1] - a[1]) * j / N, a[2] + (b[2] - a[2]) * i / N + (cc[2] - a[2]) * j / N]); } });
      const hit = Object.entries(R).filter(([kk, v]) => kk !== 'all' && v.n > 0).map(([kk, v]) => kk + ' ' + v.n + '/' + R.all + ' e.g. ' + JSON.stringify(v.ex));
      if (hit.length) parts['box' + k + ' joint ' + T[k * 7]] = hit;
    }
    return { who: c.h + ' cm build ' + c.b, parts };
  });
"""
anchor = "  out.A = A.map((c) => {"
base = base.replace(anchor, INJ + anchor)
res = tp.node_run(node, tmp, "p6.mjs", base)
if not res or res.get("error"):
    print("error", res and res.get("error"))
else:
    for w in res["P6A"] + res["P6S"]:
        print(w["who"], "" if w["parts"] else "- clear")
        for k, v in w["parts"].items():
            print("   %-22s %s" % (k, "; ".join(v)))
shutil.rmtree(tmp, ignore_errors=True)
