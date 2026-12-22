// Weapon models: a weapon's generated spec (sentient/items/weapongen.py "w") made into a voxel model in the style of
// weapon_concept_images/ - Blockbench work: boxes, square bars turned on their edge, blocks that taper, eight-sided drums -
// painted in chunky texels (wtex.js).  kit.js has the solids, fittings.js what goes on any gun (barrels, muzzles, magazines,
// grips, sights, stocks), guns.js and blades.js the designs of each maker's kinds; here they become meshes, with:
//   * part groups that move: mag (out and in for a reload), slide / bolt (back on a shot), pump, cyl (a revolver's
//     cylinder turns), brk (a double gun's barrels, on their hinge), drum (a minigun's barrels spin), prongs (a prod's
//     electrodes), lash (a whip's thong), rod, hammer, trigger, optic;
//   * anchors (Object3D markers) the hands and the effects use: grip (the right hand's fist), fore (the left hand), stock
//     (the butt, at the shoulder), muzzle, sight (the eye line), eject, magwell, tip (a blade's point), prongA / prongB;
//   * one atlas and one material per weapon (an emissive map lights its glowing parts: crystals, cells, lenses, slag).
// Model space: +X forward (muzzle), +Y up, +Z the side the concept art shows; the origin is the grip (where the right
// fist closes).  WEAPON_TEXELS_PER_SKIN_PX units make one skin pixel of a person; each face is painted at
// TEXEL_DENSITY texels a unit, or its design's own (kit.js).
import * as THREE from 'three';
import { Ramps, paintFace, packFaces } from './wtex.js';
import { Kit, solidFaces } from './kit.js';
import { GUNS } from './guns.js';
import { BLADES } from './blades.js';

export const WEAPON_TEXELS_PER_SKIN_PX = 5;

const ARCH = { ...GUNS, ...BLADES };

// painted light: what needs an emissive map
const LIT = new Set(['glow', 'crystal_glow', 'lens', 'molten', 'buttons', 'screen', 'chitin']);
const _assets = new Map();

// models that aren't weapons but are made the same way (ammo.js: rounds, cells, casings): a name and what draws its boxes
const EXTRA = new Map();
export function defineModel(name, draw) { EXTRA.set(name, draw); }

// a weapon's boxes and anchors, unpainted (tests/test_weapon_models.py goes over thousands of them)
export function weaponKit(spec) {
  const K = new Kit(spec || { s: 1, pal: {}, pt: {} });
  const fn = ARCH[spec.a] || EXTRA.get(spec.a) || ARCH.pistol;
  try { fn(K); } catch (e) { console.warn('weapon model', spec.a, e); ARCH.pistol(K); }
  if (!K.anchors.grip) K.at('grip', 0, 0, 0);
  return K;
}

// its faces, packed on an atlas and painted: {faces, size, D (the colours), G (what of them shines), lit (does any)}
export function paintKit(K, spec) {
  const faces = [];
  K.boxes.forEach((b, i) => { b.seed = (spec.s | 0) + i * 977; for (const f of solidFaces(b)) faces.push(f); });
  // a finish that is on a few of its pieces only: tape round the longest of them, a laboratory's label on the biggest
  const long = K.boxes.filter((b) => !b.name && ['p', 's', 'm', 'l', 'w'].includes(b.mat) && b.b[0] - b.a[0] > 13).sort((a, b) => (b.b[0] - b.a[0]) - (a.b[0] - a.a[0]));
  const taped = new Set(K.pat === 'tape' ? long.slice(0, 3) : []), tagged = K.pat === 'lab' ? long.filter((b) => b.mat === 'p').sort((a, b) => (b.b[1] - b.a[1]) - (a.b[1] - a.a[1]))[0] : null;
  const size = packFaces(faces), R = new Ramps(spec.pal || {});
  const D = new Uint8ClampedArray(size * size * 4), G = new Uint8ClampedArray(size * size * 4);
  let lit = K.pat === 'circuit' || K.pat === 'veins';
  faces.forEach((f, i) => {
    const b = f.box, st = (b.faces && b.faces[f.name]) || b.st || 'metal';
    if (LIT.has(st)) lit = true;
    paintFace(D, size, f.ox, f.oy, { mat: b.mat, mat2: b.mat2, st, w: f.w, h: f.h, face: f.name, N: f.N, P: f.P, t0: f.t0, t1: f.t1, long: f.long,
      den: b.den, seed: (spec.s | 0) + i * 31, ws: spec.s | 0, bs: b.seed, wear: K.wear, pat: K.pat, calm: K.calm * (b.calm === undefined ? 1 : b.calm), marks: b.marks, tone: b.tone, even: b.even, run: b.run,
      rivets: b.rivets, rust: b.rust, tape: taped.has(b), tag: b === tagged, glow: spec.gl }, R, G);
  });
  return { faces, size, D, G, lit };
}

// the built asset of a weapon (its geometry per part group, its material, anchors and extent), shared by every model of it
export function weaponAsset(spec) {
  const key = (spec && spec.id) || 'anon';
  let A = _assets.get(key);
  if (A) { A.refs++; return A; }
  const K = weaponKit(spec);
  const sc = Number.isFinite(spec.sz) ? spec.sz : 1;
  const { faces, size, D, G, lit: anyGlow } = paintKit(K, spec);
  const cv = document.createElement('canvas');
  cv.width = cv.height = size;
  cv.getContext('2d').putImageData(new ImageData(D, size, size), 0, 0);
  const tex = new THREE.CanvasTexture(cv);
  tex.magFilter = THREE.NearestFilter; tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  let gtex = null;
  if (anyGlow) {
    const gv = document.createElement('canvas');
    gv.width = gv.height = size;
    gv.getContext('2d').putImageData(new ImageData(G, size, size), 0, 0);
    gtex = new THREE.CanvasTexture(gv);
    gtex.magFilter = THREE.NearestFilter; gtex.minFilter = THREE.NearestFilter; gtex.generateMipmaps = false;
    gtex.colorSpace = THREE.SRGBColorSpace;
  }
  // geometry per part group
  const groups = {};
  for (const f of faces) {
    const g = f.box.name || 'body';
    const G2 = groups[g] || (groups[g] = { pos: [], nor: [], uv: [], idx: [] });
    const base = G2.pos.length / 3, P = f.P, n = P.length;
    P.forEach((p, i) => {
      G2.pos.push(p[0] * sc, p[1] * sc, p[2] * sc);
      G2.nor.push(f.N[0], f.N[1], f.N[2]);
      // (its corner on the painted rectangle: a quad's own four, or an eight-sided end's places on the square round it)
      const u = f.uv ? f.uv[i][0] : i === 1 || i === 2 ? 1 : 0, v = f.uv ? f.uv[i][1] : i > 1 ? 1 : 0;
      G2.uv.push((f.ox + u * f.w) / size, 1 - (f.oy + v * f.h) / size);
    });
    // a fan, wound to face the way it looks
    const e1 = [0, 1, 2].map((i) => P[1][i] - P[0][i]), e2 = [0, 1, 2].map((i) => P[2][i] - P[0][i]);
    const front = (e1[1] * e2[2] - e1[2] * e2[1]) * f.N[0] + (e1[2] * e2[0] - e1[0] * e2[2]) * f.N[1] + (e1[0] * e2[1] - e1[1] * e2[0]) * f.N[2] >= 0;
    for (let i = 1; i < n - 1; i++) if (front) G2.idx.push(base, base + i, base + i + 1); else G2.idx.push(base, base + i + 1, base + i);
    // (the icon painter projects them: wicon.js)
    f.P = P.map((p) => [p[0] * sc, p[1] * sc, p[2] * sc]);
    if (f.rect) f.rect = f.rect.map((p) => [p[0] * sc, p[1] * sc, p[2] * sc]);
  }
  const geos = {};
  for (const [name, G2] of Object.entries(groups)) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(G2.pos, 3));
    geo.setAttribute('normal', new THREE.Float32BufferAttribute(G2.nor, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(G2.uv, 2));
    geo.setIndex(G2.idx);
    geo.computeBoundingBox();
    geos[name] = geo;
  }
  const bbox = new THREE.Box3();
  for (const g of Object.values(geos)) bbox.union(g.boundingBox);
  const anchors = {};
  for (const [k, v] of Object.entries(K.anchors)) anchors[k] = [v[0] * sc, v[1] * sc, (v[2] || 0) * sc];
  // (pt: the parts it was built with in the end - a design may do without one it has no place for; rake, fore: how the hands lie on it)
  A = { key, spec, tex, gtex, geos, anchors, bbox, refs: 1, canvas: cv, boxes: K.boxes, sc, faces, atlas: size, pt: K.pt, rake: K.rake, fore: K.fore };
  _assets.set(key, A);
  if (_assets.size > 160) {
    for (const [k, a] of _assets) {
      if (_assets.size <= 120) break;
      if (a.refs <= 0) { disposeAsset(a); _assets.delete(k); }
    }
  }
  return A;
}

function disposeAsset(A) {
  for (const g of Object.values(A.geos)) g.dispose();
  A.tex.dispose();
  if (A.gtex) A.gtex.dispose();
}

export function releaseAsset(A) { if (A) A.refs = Math.max(0, A.refs - 1); }

// A model of a weapon: a Group of its part meshes (sharing the asset's geometry) with its anchors as Object3Ds.
// opts.material(asset) -> a material (default: lit, its glow map emissive).  Returns {group, parts, anchors, asset,
// material, length, dispose()}.  The group is in model units (texels): scale it to the world (WEAPON_TEXELS_PER_SKIN_PX).
export function buildWeapon(spec, opts = {}) {
  const A = weaponAsset(spec);
  const mat = opts.material ? opts.material(A) : new THREE.MeshLambertMaterial({ map: A.tex, emissiveMap: A.gtex || null,
    emissive: A.gtex ? new THREE.Color(1, 1, 1) : new THREE.Color(0, 0, 0), emissiveIntensity: A.gtex ? 1.0 : 0 });
  const group = new THREE.Group();
  group.name = 'weapon:' + A.key;
  const parts = {};
  const pivots = { mag: A.anchors.magwell, drum: A.anchors.drumAxis, cyl: A.anchors.cylAxis || A.anchors.magwell, prongs: A.anchors.tip, brk: A.anchors.hinge, hammer: null };
  for (const [name, geo] of Object.entries(A.geos)) {
    const m = new THREE.Mesh(geo, mat);
    m.name = name;
    if (name === 'body') { group.add(m); continue; }
    // each moving part on its own pivot (so a drum spins about its axis, a magazine drops from its well)
    const piv = new THREE.Group();
    piv.name = 'part:' + name;
    const pv = pivots[name] || [0, 0, 0];
    piv.position.set(pv[0], pv[1], pv[2] || 0);
    m.position.set(-pv[0], -pv[1], -(pv[2] || 0));
    piv.add(m);
    piv.userData.home = piv.position.clone();
    group.add(piv);
    parts[name] = piv;
  }
  // a whip's thong: a chain, each segment turning about its own start and carrying the rest of the thong with it
  let lash = null;
  if (A.anchors.l0) {
    lash = [];
    let prev = null, prevAt = [0, 0, 0];
    for (let i = 0; parts['lash' + i] && A.anchors['l' + i]; i++) {
      const piv = parts['lash' + i];
      const at = A.anchors['l' + i];
      const next = A.anchors['l' + (i + 1)] || A.anchors.tip;
      piv.children[0].position.set(-at[0], -at[1], -(at[2] || 0));
      if (prev) { group.remove(piv); prev.add(piv); }
      piv.position.set(at[0] - prevAt[0], at[1] - prevAt[1], (at[2] || 0) - (prevAt[2] || 0));
      piv.userData.home = piv.position.clone();
      piv.userData.dir = new THREE.Vector3(next[0] - at[0], next[1] - at[1], (next[2] || 0) - (at[2] || 0)).normalize();
      lash.push(piv);
      prev = piv; prevAt = at;
    }
  }
  const anchors = {};
  for (const [k, v] of Object.entries(A.anchors)) {
    if (lash && /^l\d+$/.test(k)) continue;
    const o = new THREE.Object3D();
    o.name = 'anchor:' + k;
    o.position.set(v[0], v[1], v[2]);
    // the tip of a whip rides on the end of its thong
    if (k === 'tip' && lash) { const L = A.anchors['l' + (lash.length - 1)]; o.position.set(v[0] - L[0], v[1] - L[1], (v[2] || 0) - (L[2] || 0)); lash[lash.length - 1].add(o); }
    else group.add(o);
    anchors[k] = o;
  }
  const length = A.bbox.max.x - A.bbox.min.x;
  return {
    group, parts, anchors, asset: A, material: mat, length, spec, lash,
    dispose() {
      if (group.parent) group.parent.remove(group);
      mat.dispose();
      releaseAsset(A);
    },
  };
}

// Pose a whip's thong (buildWeapon's .lash): each segment hangs from the one before it, falling toward `down` (the
// world's down, in the frame the weapon's scene is drawn in) - limp leather, turning down within a hand's breadth of the
// handle - and swaying a little. Through a crack (crack 0..1, or -1; `fwd` the way the blow goes): the thong trails back
// over the shoulder on the wind-up, then a loop rolls out along it from the handle to the tip, laying each segment out
// ahead in turn - the tip last, fastest (the crack) - and then it falls.
const _lq = new THREE.Quaternion(), _ld = new THREE.Vector3(), _lp = new THREE.Vector3(), _lx = new THREE.Vector3();
const _lf = new THREE.Vector3(), _lb = new THREE.Vector3(), _ls = new THREE.Vector3(), _ll = new THREE.Vector3();
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export function poseLash(w, t, crack = -1, down = null, fwd = null) {
  const L = w && w.lash;
  if (!L || !L.length) return;
  const dn = down ? _lx.copy(down).normalize() : _lx.set(0, -1, 0);
  const g0 = w.group;
  g0.updateWorldMatrix(true, false);
  // the handle's direction (the weapon's +X)
  g0.getWorldQuaternion(_lq);
  const prev = _lp.set(1, 0, 0).applyQuaternion(_lq).normalize();
  let back = null, strike = null;
  if (crack >= 0) {
    const fw = _lf.copy(fwd || prev).normalize();
    back = _lb.copy(fw).multiplyScalar(-0.7).addScaledVector(dn, -0.75).normalize();
    strike = _ls.copy(fw).addScaledVector(dn, 0.12).normalize();
  }
  const n = L.length;
  for (let i = 0; i < n; i++) {
    const piv = L[i];
    const k = (i + 1) / n;
    const d = _ld.copy(prev).lerp(dn, 0.38 + 0.3 * k).normalize();
    d.x += Math.sin(t * 2.1 + i * 0.55) * 0.07 * k;
    d.z += Math.cos(t * 1.7 + i * 0.45) * 0.07 * k;
    d.normalize();
    if (crack >= 0) {
      const wind = crack < 0.38 ? Math.sin(clamp(crack / 0.3) * Math.PI / 2) : 1;
      const roll = clamp((crack - 0.34) * 4.2 - k * 0.9);
      const fall = clamp((crack - 0.82) / 0.18);
      d.lerp(back, wind * (1 - roll) * (1 - fall) * (0.5 + 0.5 * k)).normalize();
      d.lerp(strike, roll * (1 - fall)).normalize();
    }
    d.lerp(prev, 0.25).normalize();
    // into the frame of the segment's parent, then the turn from its rest direction onto it
    piv.parent.updateWorldMatrix(true, false);
    piv.parent.getWorldQuaternion(_lq);
    const local = _ll.copy(d).applyQuaternion(_lq.invert());
    piv.quaternion.setFromUnitVectors(piv.userData.dir, local);
    prev.copy(d);
  }
}

// the faces of a built weapon as flat records (the icon painter projects them: wicon.js)
export function weaponFaces(spec) {
  const A = weaponAsset(spec);
  releaseAsset(A);
  return A;
}

export const ARCHETYPES = Object.keys(ARCH);
