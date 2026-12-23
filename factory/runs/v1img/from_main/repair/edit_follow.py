import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)
# 1. constants and scratch
one("""// scratch for the fit (made once: a fit runs when her figure changes, never in steady state)
const CO_Q = new THREE.Vector3(), CO_M4 = new THREE.Matrix4();
""", """// how far a point of hers goes before the bands are fitted again (metres), and how far she may sway - a breath, a shiver, a
// frightened tremble - inside one fit, its bands left round the whole of the sway
const CO_STIR = 0.004, CO_SWAY = 0.022;
// scratch for the fit (made once: a fit runs when her figure or her carriage changes, never in steady state)
const CO_Q = new THREE.Vector3(), CO_PT = new Float64Array(9);
""")
# 2. the scan: only the meshes that reach a slab, their vertices by one matrix
one("""// her live model's every mesh, triangle by triangle, in the device's frame (a fit's scan: module state, no closure made)
let CO_SD = null, CO_SDEV = null, CO_SBD = null;
function coScanMesh(o) {
  if (!o.isMesh || !o.geometry || !o.geometry.attributes.position) return;
  const pa = o.geometry.attributes.position, n = pa.count, ix = o.geometry.index;
  if (CO_VB.length < n * 3) CO_VB = new Float32Array(n * 3 + 3072);
  const P = CO_VB, D = CO_SD, dev = CO_SDEV;
  for (let i = 0; i < n; i++) {
    CO_Q.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld);
    D._toLocal(dev, CO_Q, CO_Q);
    P[i * 3] = CO_Q.x; P[i * 3 + 1] = CO_Q.y; P[i * 3 + 2] = CO_Q.z;
  }
  const nt = ix ? ix.count / 3 : n / 3;
  for (let t = 0; t < nt; t++) {
    const a = ix ? ix.getX(t * 3) : t * 3, b = ix ? ix.getX(t * 3 + 1) : t * 3 + 1, c = ix ? ix.getX(t * 3 + 2) : t * 3 + 2;
    coTri(CO_SBD, P, a * 3, b * 3, c * 3, 15);
  }
}
""", """// her live model's every mesh that reaches a slab (by its bounding sphere's height), triangle by triangle, in the device's
// frame (a fit's scan: module state, no closure made)
let CO_SDEV = null, CO_SBD = null;
function coScanMesh(o) {
  if (!o.isMesh || !o.geometry || !o.geometry.attributes.position) return;
  const g = o.geometry, pa = g.attributes.position, n = pa.count, ix = g.index, dev = CO_SDEV, Bd = CO_SBD, e = o.matrixWorld.elements;
  if (!g.boundingSphere) g.computeBoundingSphere();
  const q = g.boundingSphere.center, r = g.boundingSphere.radius * o.matrixWorld.getMaxScaleOnAxis(), h = e[1] * q.x + e[5] * q.y + e[9] * q.z + e[13] - dev.oy;
  let mask = 0;
  for (let b = 0; b < CO_NB; b++) if (h + r >= Bd.sy0[b] && h - r <= Bd.sy1[b]) mask |= 1 << b;
  if (!mask) return;
  if (CO_VB.length < n * 3) CO_VB = new Float32Array(n * 3 + 3072);
  // (its matrix into the device's frame: _toLocal of the world's)
  const P = CO_VB, cs = dev.cos, sn = dev.sin, tx = e[12] - dev.ox, tz = e[14] - dev.oz;
  const xx = e[0] * cs - e[2] * sn, xy = e[4] * cs - e[6] * sn, xz = e[8] * cs - e[10] * sn, x0 = tx * cs - tz * sn;
  const yx = e[1], yy = e[5], yz = e[9], y0 = e[13] - dev.oy;
  const zx = e[0] * sn + e[2] * cs, zy = e[4] * sn + e[6] * cs, zz = e[8] * sn + e[10] * cs, z0 = tx * sn + tz * cs;
  for (let i = 0; i < n; i++) {
    const x = pa.getX(i), y = pa.getY(i), z = pa.getZ(i), k = i * 3;
    P[k] = xx * x + xy * y + xz * z + x0; P[k + 1] = yx * x + yy * y + yz * z + y0; P[k + 2] = zx * x + zy * y + zz * z + z0;
  }
  const nt = ix ? ix.count / 3 : n / 3;
  for (let t = 0; t < nt; t++) {
    const a = ix ? ix.getX(t * 3) : t * 3, b = ix ? ix.getX(t * 3 + 1) : t * 3 + 1, c = ix ? ix.getX(t * 3 + 2) : t * 3 + 2;
    coTri(Bd, P, a * 3, b * 3, c * 3, mask);
  }
}
// what tells how she carries herself (world, metres, into P): her hips, and each upper arm where its clamp holds it, two
// thirds of the way down to the elbow. Every bend of hers reaches one of them - what she feels, the cold and pain move
// her shoulders up to 12 cm
function coPoints(m, P) {
  const j = m.j, h = j.hips.matrixWorld.elements;
  P[0] = h[12]; P[1] = h[13]; P[2] = h[14];
  for (let k = 3; k < 9; k += 3) {
    const s = k === 3 ? j.shoulderL : j.shoulderR, l = k === 3 ? j.elbowL : j.elbowR;
    const a = s ? s.matrixWorld.elements : h, b = l ? l.matrixWorld.elements : a;
    P[k] = 0.35 * a[12] + 0.65 * b[12]; P[k + 1] = 0.35 * a[13] + 0.65 * b[13]; P[k + 2] = 0.35 * a[14] + 0.65 * b[14];
  }
}
""")
# 3. the fit: afresh, or wider by where she is now
one("""// the fit: who the bands hold - her live model (its own triangles, every piece she wears), or a stand-in's boxes (the
// tile's look: standins.js's Figure in the cocoon pose), or (empty, never fitted) the default woman - her joints for the
// bands' heights, her section in each band's slab, the four paths
function coFit(D, dev, v, m, lk) {
  const Bd = v.bands;
  let s, hipsY, kneeY, shY, chestW;
  if (m) {
""", """// the fit: who the bands hold - her live model (its own triangles, every piece she wears), or a stand-in's boxes (the
// tile's look: standins.js's Figure in the cocoon pose), or (empty, never fitted) the default woman - her joints for the
// bands' heights, her section in each band's slab, the four paths. (wider: the fit she has, its bands at their heights,
// let out round where she is now as well)
function coFit(D, dev, v, m, lk, wider) {
  const Bd = v.bands;
  if (m) {
    coPoints(m, CO_PT);
    for (let k = 0; k < 9; k++) { const p = CO_PT[k]; Bd.lo[k] = wider ? Math.min(Bd.lo[k], p) : p; Bd.hi[k] = wider ? Math.max(Bd.hi[k], p) : p; }
  }
  if (!wider) coSlabs(D, dev, Bd, m, lk);
  if (m && m.group) {
    CO_SDEV = dev; CO_SBD = Bd;
    m.group.traverse(coScanMesh);
    CO_SDEV = CO_SBD = null;
  }
  let missing = 0;
  for (let b = 0; b < CO_NB; b++) if (!Bd.cnt[b]) missing |= 1 << b;
  if (missing) {
    // (no triangles of hers in a slab - a stand-in, or a model with no meshes: the Figure's boxes, of her height when the
    // model has one)
    const F = m ? coPose(Bd, dev, lookString({ skin: 0, hair: 0, hl: 0, top: 0, sl: 2, bot: 0, bk: 0, shoe: 0, b: 0, seed: 0,
      h: Math.round(cl(fin(m.dims && m.dims.H, 1.65), 1.4, 2.0) * 100) })) : Bd.fig;
    coScanFigure(Bd, F, missing);
  }
  for (let b = 0; b < CO_NB; b++) {
    const o = b * 4;
    if (!(Bd.ext[o] < Bd.ext[o + 1])) { Bd.ext[o] = b === 3 ? Bd.xin : -0.2; Bd.ext[o + 1] = b === 2 ? -Bd.xin : 0.2; Bd.ext[o + 2] = -0.12; Bd.ext[o + 3] = 0.12; }
    coPath(Bd, b);
  }
  Bd.fitted = true;
  Bd.wrote = -1;
}
// the slabs a fresh fit measures her in: the bands' heights from her joints (a stand-in's from its figure's)
function coSlabs(D, dev, Bd, m, lk) {
  let s, hipsY, kneeY, shY, chestW;
  if (m) {
""")
one("""    shY = j.shoulderL ? D._toLocal(dev, j.shoulderL.getWorldPosition(CO_Q), CO_Q).y : hipsY + (m.B.hipsH + m.B.waistH + m.B.chestH - 1.5) * s;
    Bd.hx = j.hips.matrixWorld.elements[12]; Bd.hy = j.hips.matrixWorld.elements[13]; Bd.hz = j.hips.matrixWorld.elements[14];
""", """    shY = j.shoulderL ? D._toLocal(dev, j.shoulderL.getWorldPosition(CO_Q), CO_Q).y : hipsY + (m.B.hipsH + m.B.waistH + m.B.chestH - 1.5) * s;
""")
one("""  Bd.xin = (chestW / 2 + 0.6) * s;                                       // her chest's side and its clothes, and a little more
  if (m && m.group) {
    CO_SD = D; CO_SDEV = dev; CO_SBD = Bd;
    m.group.traverse(coScanMesh);
    CO_SD = CO_SDEV = CO_SBD = null;
  }
  let missing = 0;
  for (let b = 0; b < CO_NB; b++) if (!Bd.cnt[b]) missing |= 1 << b;
  if (missing) {
    // (no triangles of hers in a slab - a stand-in, or a model with no meshes: the Figure's boxes, of her height when the
    // model has one)
    const F = m ? coPose(Bd, dev, lookString({ skin: 0, hair: 0, hl: 0, top: 0, sl: 2, bot: 0, bk: 0, shoe: 0, b: 0, seed: 0,
      h: Math.round(cl(fin(m.dims && m.dims.H, 1.65), 1.4, 2.0) * 100) })) : Bd.fig;
    coScanFigure(Bd, F, missing);
  }
  for (let b = 0; b < CO_NB; b++) {
    const o = b * 4;
    if (!(Bd.ext[o] < Bd.ext[o + 1])) { Bd.ext[o] = b === 3 ? Bd.xin : -0.2; Bd.ext[o + 1] = b === 2 ? -Bd.xin : 0.2; Bd.ext[o + 2] = -0.12; Bd.ext[o + 3] = 0.12; }
    coPath(Bd, b);
  }
  Bd.fitted = true;
  Bd.wrote = -1;
}
""", """  Bd.xin = (chestW / 2 + 0.6) * s;                                       // her chest's side and its clothes, and a little more
}
""")
# 4. the rule
one("""// the bands' frame: whom they hold (a fit when that changes, again as her pose settles, and when she has moved), how far
// they reach (growing round her as she is put in, drawing back into the tracks when she is gone), rewritten as they move
function coBands(D, dev, v, f, e) {
  const Bd = v.bands, held = coHeld(dev, e);
  const m = held ? D._model(e) : null;
  if (m) {
    const mw = m.j.hips.matrixWorld.elements;
    Bd.settle += f.dt;
    const moved = Math.abs(mw[12] - Bd.hx) + Math.abs(mw[13] - Bd.hy) + Math.abs(mw[14] - Bd.hz) > 0.03;
    if (Bd.src !== m || Bd.srcB !== m.B) { Bd.src = m; Bd.srcB = m.B; Bd.srcLk = null; Bd.settle = 0; Bd.n = 0; coFit(D, dev, v, m, null); }
    else if ((Bd.n === 0 && Bd.settle > 0.5) || (Bd.n === 1 && Bd.settle > 1.2) || moved) { Bd.n++; coFit(D, dev, v, m, null); }
  } else if (held) {
""", """// her live model held: the bands stay with her however she carries herself. A fit when she is someone else (or dressed
// otherwise), again as her pose settles (half a second and 1.2 s on), and whenever a point of hers has gone CO_STIR beyond
// where the bands were fitted to: a sway of up to CO_SWAY lets them out round the whole of it, once (the next breath or
// shiver then stays inside); more is a new carriage - she slumps, or straightens - followed as it goes, and settled into
function coFollow(D, dev, v, m, dt) {
  const Bd = v.bands;
  Bd.settle += dt;
  if (Bd.src !== m || Bd.srcB !== m.B) { Bd.src = m; Bd.srcB = m.B; Bd.srcLk = null; Bd.settle = 0; Bd.n = 0; coFit(D, dev, v, m, null, false); return; }
  if (Bd.n < 2 && Bd.settle > (Bd.n ? 1.2 : 0.5)) { Bd.n++; coFit(D, dev, v, m, null, false); return; }
  coPoints(m, CO_PT);
  let out = false, far = false;
  for (let k = 0; k < 9; k++) {
    const p = CO_PT[k], lo = Bd.lo[k], hi = Bd.hi[k];
    if (p < lo - CO_STIR || p > hi + CO_STIR) { out = true; if (hi - p > CO_SWAY || p - lo > CO_SWAY) far = true; }
  }
  if (!out) return;
  if (far) { Bd.settle = 0; Bd.n = 0; }
  coFit(D, dev, v, m, null, Bd.n > 0);
}
// the bands' frame: whom they hold (coFollow; a stand-in's fit when it changes), how far they reach (growing round her as
// she is put in, drawing back into the tracks when she is gone), rewritten as they move
function coBands(D, dev, v, f, e) {
  const Bd = v.bands, held = coHeld(dev, e);
  const m = held ? D._model(e) : null;
  if (m) coFollow(D, dev, v, m, f.dt);
  else if (held) {
""")
one("coFit(D, dev, v, null, lk || null); }\n  } else if (!Bd.fitted) coFit(D, dev, v, null, null);", "coFit(D, dev, v, null, lk || null, false); }\n  } else if (!Bd.fitted) coFit(D, dev, v, null, null, false);")
one("fig: new Figure(), src: null, srcB: null, srcLk: null, srcF: -1, settle: 0, n: 0, hx: 0, hy: 0, hz: 0, fitted: false, first: true, ph: 0, wrote: -1 };",
    "fig: new Figure(), src: null, srcB: null, srcLk: null, srcF: -1, settle: 0, n: 0, lo: new Float64Array(9), hi: new Float64Array(9), fitted: false, first: true,\n      ph: 0, wrote: -1 };")
open(p, "w", encoding="utf-8").write(s)
print("ok")
