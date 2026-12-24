p='tests/test_hollow_people.py'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
F=s.index('FIT_JS = r"""')
h,t=s[:F],s[F:]
s=t
r("const P = await import('./person.mjs');\n","const P = await import('./person.mjs');\nawait import('./folk/index.mjs');                          // (the people as the game draws them)\n")
i=s.index("const woman = (h, x) =>"); j=s.index("const DT = 1 / 20, W0")
s=s[:i]+'''const woman = (h, x) => Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, seed: 909, form: 'slim' }, x);
const TROUSERS = { outer_bottom: { k: 'clothes:trousers', col: '#4a4438' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' }, feet_outer: { k: 'clothes:boots', col: '#3a2e24' } };
const LOOKS = { slim: { outfit: TROUSERS }, 'broad and long-haired': { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, outfit: TROUSERS, hairstyle: { style: 'long_straight' } },
  'long skirt': { outfit: { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }, hairstyle: { style: 'twin_tails' } },
  dress: { outfit: { outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } }, hairstyle: { style: 'high_ponytail' } },
  'wide sleeves': { fat: 0.4, form: 'classic', outfit: { outer_top: { k: 'clothes:kimono', col: '#5a1a4a' } }, hairstyle: { style: 'long_waves' } } };
'''+s[j:]
i=s.index("// ---- her body as boxes (every box person.js built"); j=s.index("// ---- each seat in turn: the heights")
s=s[:i]+r'''// ---- her body as the blocks folk/mesh.js builds her of, clothes and hair and all (fit_modules keeps them: eight corners each,
// and the bones they follow), posed as the skin over them is; and her skirts' walls as they are drawn, folds and all
const JOINT = new Set(['head', 'neck', 'chest', 'spine', 'hips', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'handL', 'handR', 'hipL', 'hipR', 'kneeL', 'kneeR', 'ankleL', 'ankleR']);
const PART = { head: 'head', neck: 'head', chest: 'torso', spine: 'torso', hips: 'torso', shoulder: 'upper arm', elbow: 'forearm', hand: 'hand (holds on)', hip: 'thigh', knee: 'shin+foot', ankle: 'shin+foot' };
const Lm = new THREE.Matrix4(), Li = new THREE.Matrix4();
function boxesOf(m) {                                 // [{c: 8 corners at rest, W: each one's [bone, weight, ...], part, foot}]
  const L = [], B = m.skeleton.bones, no = new Map(B.map((b, i) => [b.name, i]));
  let skull = false;
  for (const q of m.body.geometry.userData.blocks) {
    const e = (a, b) => Math.hypot(q.c[a][0] - q.c[b][0], q.c[a][1] - q.c[b][1], q.c[a][2] - q.c[b][2]);
    if (Math.min(Math.max(e(0, 1), e(4, 5)), Math.max(e(1, 2), e(5, 6)), Math.max(e(0, 4), e(2, 6))) < 0.35) continue;      // (a flat layer)
    const W = q.W.map((w) => { const l = w.filter(([n]) => no.has(n)), t = l.reduce((a, [, x]) => a + x, 0) || 1; return l.map(([n, x]) => [no.get(n), x / t]); });
    let b = B[W[0].slice().sort((x, y) => y[1] - x[1])[0][0]], loose = false;
    const low = B[W[4].slice().sort((x, y) => y[1] - x[1])[0][0]];
    while (!JOINT.has(b.name) && no.has(b.parent.name)) { loose = loose || m.j[b.name] !== b; b = b.parent; }
    const n = b.name.replace(/[LR]$/, '');
    let part = PART[n] || 'torso';
    if (n === 'head') { if (!skull && !loose) skull = true; else part = 'hair'; } else if (loose) part = 'hair';
    L.push({ c: q.c, W, part, foot: /^(ankle|toe)/.test(low.name) });
  }
  return L;
}
let BM = [];
function bonesOf(m) {                                 // each bone's matrix, from rest to the device's frame
  Lm.makeRotationY(dev.yaw).setPosition(dev.ox, dev.oy, dev.oz).invert();
  BM = m.skeleton.bones.map((b, i) => new THREE.Matrix4().multiplyMatrices(Lm, b.matrixWorld).multiply(m.skeleton.boneInverses[i]).elements);
}
const SIDES = [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], Q8 = Array.from({ length: 8 }, () => [0, 0, 0]);
function near(G, bx, fn) {                             // every point within the block: fn(i, how deep inside, its lowest corner)
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], mid = [0, 0, 0];
  for (let k = 0; k < 8; k++) {
    const p = bx.c[k], o = Q8[k]; o[0] = o[1] = o[2] = 0;
    for (const [b, w] of bx.W[k]) { const e = BM[b]; for (let d = 0; d < 3; d++) o[d] += w * (e[d] * p[0] + e[d + 4] * p[1] + e[d + 8] * p[2] + e[d + 12]); }
    for (let d = 0; d < 3; d++) { lo[d] = Math.min(lo[d], o[d]); hi[d] = Math.max(hi[d], o[d]); mid[d] += o[d] / 8; }
  }
  const P = [];                                        // (its sides as planes, two to each, their backs to its middle)
  for (const [a, b, c, d] of SIDES) for (const [u, v, w] of [[a, b, c], [a, c, d]]) {
    const A = Q8[u], B = Q8[v], C = Q8[w], x = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], y = [C[0] - A[0], C[1] - A[1], C[2] - A[2]];
    let n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]; const l = Math.hypot(...n); if (l < 1e-9) continue;
    n = n.map((q) => q / l); let k = n[0] * A[0] + n[1] * A[1] + n[2] * A[2]; if (n[0] * mid[0] + n[1] * mid[1] + n[2] * mid[2] > k) { n = n.map((q) => -q); k = -k; }
    P.push([n[0], n[1], n[2], k]);
  }
  for (let x = Math.floor(lo[0] / CELL); x <= Math.floor(hi[0] / CELL); x++) for (let y = Math.floor(lo[1] / CELL); y <= Math.floor(hi[1] / CELL); y++) for (let z = Math.floor(lo[2] / CELL); z <= Math.floor(hi[2] / CELL); z++) {
    const a = G.cells.get(((x + 512) * 1024 + (y + 512)) * 1024 + z + 512);
    if (a) for (const i of a) {
      const X = G.xyz[i * 3], Y1 = G.xyz[i * 3 + 1], Z = G.xyz[i * 3 + 2]; let d = 9;
      for (const p of P) { d = Math.min(d, p[3] - p[0] * X - p[1] * Y1 - p[2] * Z); if (d <= 0) break; }
      if (d > 0) fn(i, d, lo[1]);
    }
  }
}
// a skirt's walls: how many points of the machine lie IN the cloth (+-5 mm), each once
const c4 = Array.from({ length: 4 }, () => new THREE.Vector3()), eA = new THREE.Vector3(), eB = new THREE.Vector3(), eN = new THREE.Vector3(), E5 = 0.005;
function clothOf(G, m, fn) {
  const had = new Set();
  for (const sk of m.skirts) {
    const mesh = sk.mesh, p = mesh.geometry.attributes.position, per = p.count / 4 / sk.N; if (mesh.visible === false) continue;
    Lm.makeRotationY(dev.yaw).setPosition(dev.ox, dev.oy, dev.oz).invert(); Li.multiplyMatrices(Lm, mesh.matrixWorld);
    for (let q = 0; q + 3 < p.count; q += 4) {
      let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9;
      for (let k = 0; k < 4; k++) { const v = c4[k].fromBufferAttribute(p, q + k).applyMatrix4(Li); x0 = Math.min(x0, v.x - E5); y0 = Math.min(y0, v.y - E5); z0 = Math.min(z0, v.z - E5); x1 = Math.max(x1, v.x + E5); y1 = Math.max(y1, v.y + E5); z1 = Math.max(z1, v.z + E5); }
      for (let x = Math.floor(x0 / CELL); x <= Math.floor(x1 / CELL); x++) for (let y = Math.floor(y0 / CELL); y <= Math.floor(y1 / CELL); y++) for (let z = Math.floor(z0 / CELL); z <= Math.floor(z1 / CELL); z++) {
        const a = G.cells.get(((x + 512) * 1024 + (y + 512)) * 1024 + z + 512);
        if (a) for (const i of a) {
          if (had.has(i)) continue;
          for (const [u, v] of [[1, 2], [2, 3]]) {
            eA.subVectors(c4[u], c4[0]); eB.subVectors(c4[v], c4[0]); eN.crossVectors(eA, eB); const n2 = eN.lengthSq(); if (n2 < 1e-14) continue;
            W.set(G.xyz[i * 3], G.xyz[i * 3 + 1], G.xyz[i * 3 + 2]).sub(c4[0]);
            if (Math.abs(W.dot(eN)) > E5 * Math.sqrt(n2)) continue;
            const s = V.crossVectors(W, eB).dot(eN) / n2, t = V.crossVectors(eA, W).dot(eN) / n2;
            if (s >= 0 && t >= 0 && s + t <= 1) { had.add(i); fn(i, 'ring ' + Math.floor(q / 4 / sk.N) + ' of ' + per); break; }
          }
        }
      }
    }
  }
}
const W = new THREE.Vector3();

'''+s[j:]
r("const PARTS = ['head', 'hair', 'upper arm', 'forearm+hand', 'thigh', 'shin+foot', 'torso'];","const PARTS = ['head', 'hair', 'upper arm', 'forearm', 'hand (holds on)', 'thigh', 'shin+foot', 'torso'];")
i=s.index("        for (const G of [G0, G1]) for (const bx of boxes) {"); j=s.index("        for (const G of [G0, G1]) clothOf(")
s=s[:i]+'''        bonesOf(m);
        for (const G of [G0, G1]) for (const bx of boxes) {
          const sits = bx.part === 'thigh' || bx.part === 'torso';
          near(G, bx, (k, d, low) => {
            if (d <= 0.002) return;
            const spot = sits ? (G.xyz[k * 3 + 1] < seat0.y + 0.03 ? 1 : 0) : bx.foot && G.xyz[k * 3 + 1] < low + 0.05 ? 1 : 0;
            const at = G.who[k] * 16 + PARTS.indexOf(bx.part) * 2 + spot;
            if (d <= (deepest[at] || 0)) return;
            deepest[at] = d;
            hits.set(names[G.who[k]] + ' | ' + bx.part + (spot ? (sits ? ' (sat on)' : ' (stood on)') : ''), { v: d, at: pt(G, k), where });
          });
        }
'''+s[j:]
i=s.index("def fit_modules(tmp):"); j=s.index("def fit_modes(cm, key, full):")
s=s[:i]+'''def fit_modules(tmp):
    """The modules again, with the blocks a person is built of kept on their geometry (folk/mesh.js itself does not need them)."""
    copy_modules(tmp)
    path = os.path.join(tmp, "folk", "mesh.mjs")
    with open(path, encoding="utf-8") as f:
        src = f.read()
    rings = "R.map((q) => { const w = q.w / 2, z = [q.f, q.b]; return [[w, 0], [-w, 0], [-w, 1], [w, 1]].map(([x, k]) => [at[0] + (q.x || 0) + x, at[1] + q.y, at[2] + z[k]]); })"
    for a, b in (("    const skip = o.skip || [], SIDE = ", "    for (let i = 0; i + 1 < M; i++) this.blocks.push({ c: [C[i].FR, C[i].FL, C[i].BL, C[i].BR, C[i + 1].FR, C[i + 1].FL, C[i + 1].BL, C[i + 1].BR], "
                  "W: [0, 0, 0, 0, 1, 1, 1, 1].map((k) => C[i + k].W) });\\n    const skip = o.skip || [], SIDE = "),
                 ("    // the light runs smoothly round and along\\n", "    if (!o.map) { const C = " + rings + "; for (let i = 0; i + 1 < M; i++) this.blocks.push({ c: C[i].concat(C[i + 1]), W: [0, 0, 0, 0, 1, 1, 1, 1]"
                  ".map((k) => R[i + k].W || o.W) }); }\\n    // the light runs smoothly round and along\\n"),
                 ("    const Wl = o.Wlow,", "    this.blocks.push({ c: [q.FR, q.FL, q.BL, q.BR, q.fr, q.fl, q.bl, q.br], W: [W, W, W, W].concat(Array(4).fill(o.Wlow || W)) });\\n    const Wl = o.Wlow,"),
                 ("    this.bones = bones;\\n", "    this.bones = bones; this.blocks = [];\\n"),
                 ("    const g = new THREE.BufferGeometry();\\n", "    const g = new THREE.BufferGeometry(); g.userData.blocks = this.blocks;\\n")):
        if a not in src:
            check(False, "folk/mesh.js still builds a person of blocks as the fit reads them (%r not found)" % a.strip()[:60])
        src = src.replace(a, b, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(src)


'''+s[j:]
s=h+s
open(p,'w').write(s)
