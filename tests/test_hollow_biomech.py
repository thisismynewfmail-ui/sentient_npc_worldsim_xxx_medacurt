"""The Hollow devices' part library (web/js/hollow/biomech.js), their materials (bmat.js) and the bio texture layers
(web/js/textures.js), run in Node.js on the browser's own code (CLIENT 11.1 #2; plan WP-10):

  * every generator at full quality and at the far quality (0.45): finite positions, normals of unit length, finite uv,
    aT in 0..1 (metres, >= 0, where the generator says so), aW in 0..1, aR in -1..1 on tubes, indices in range, every
    triangle wound with its normals, vertex counts within 25 % of the counts pinned here and fewer at 0.45, the same
    geometry every time (nothing random but the seeds);
  * the sweep's frames on an S-curve never flip (successive normals' dot > 0.7) and a closed ring meets itself; mergeX
    keeps every custom attribute (0 where a part lacks it);
  * the transit car is opaque - a hull, a hatch sliding over its side opening, a padded seat, no glass (audit A4); the
    seats put their surface where the pose puts her (CLIENT 5.2's heights) and no membrane sling is a seat (audit A3);
  * flex tubes and ribbons rewrite their own buffers in place: 600 frames of moving ends make no THREE object and no
    typed array (a counting three and counting typed arrays), nor do spanMatrix, ik2 and the lamps' stepLamp; ik2
    reaches what it can and keeps its bones' lengths;
  * the bio layers: 20 layers in the order bmat.js reads them, painted the same every time, the detail layers' mean
    brightness 0.45, each zone glyph's field 255 on its stroke and 0 at its strip's edges (so a composite joins clean),
    the faces dark marks on nothing;
  * the materials, made in Node: every lit material and variant, a variant's defines and per-device defaults, an
    unknown define giving the material itself, the program forms within 32, the lamps' light rule (a strength moves
    at most 0.2 a frame; a slot changing lamps fades out before it moves).

    python tests/test_hollow_biomech.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


# the vertex counts at full quality, pinned from the generators (the design's table, CLIENT 1.2, is an estimate: the
# ribbed tube keeps four rings a rib and the vertebra its processes, so both carry more than it says)
COUNTS = {
    "sweep": 386, "sweepClosed": 1150, "ribTube": 712, "vertebra": 301, "vertebralArch": 4816, "ribCage": 5155, "ribCageZ": 5155,
    "sac": 315, "sacVeins": 387, "pistonBody": 471, "pistonRod": 57, "pistonGasket": 119, "bellows": 759, "vesselGlass": 147,
    "vesselFluid": 189, "vesselCap": 85, "ringTube": 539, "glandBulb": 391, "glandDuct": 175, "tendril": 68, "tendrilBundle": 354,
    "plates": 2016, "spar": 152, "cable": 2864, "cableSheath": 198, "glyphBand": 130, "glyphFlat": 130, "lampBulb": 133,
    "lampCore": 117, "lampCage": 476, "capsuleShell": 775, "capsuleHatch": 104, "capsulePad": 374, "capsuleRim": 246,
    "irisBlade": 54, "irisRing": 637, "filaments": 76, "coral": 1952, "horn": 345, "armSeg": 152, "ribArch": 5900,
}

RUN_JS = r"""
// counting typed arrays, installed before anything is imported
const TA = { n: 0 };
for (const name of ['Float32Array', 'Float64Array', 'Uint16Array', 'Uint32Array', 'Int32Array', 'Uint8Array', 'Uint8ClampedArray']) {
  const Base = globalThis[name];
  globalThis[name] = class extends Base { constructor(...a) { super(...a); TA.n++; } };
}
const ROOTDIR = process.argv[2];
const THREE = await import(ROOTDIR + '/three_counted.mjs');
const B = await import(ROOTDIR + '/js/hollow/biomech.js');
const M = await import(ROOTDIR + '/js/hollow/bmat.js');
const TX = await import(ROOTDIR + '/js/textures.js');
const PM = await import(ROOTDIR + '/js/hollow/panel_math.js');
const out = {};
const G = (fn) => { try { return fn(); } catch (e) { return { err: String(e.stack || e).slice(0, 900) }; } };

// ---------------------------------------------------------------------------------------------- 1. every generator
const S = [[0, 0, 0], [0.5, 0.6, 0.2], [1.0, 0.3, -0.4], [1.6, 1.0, 0.1], [2.2, 0.5, 0.6]];
const gens = {
  sweep: (q) => B.sweep(S, 0.05, { q, cap: true }),
  sweepClosed: (q) => B.sweep(B.pathArc([0, 1, 0], 0.6, 0, Math.PI * 2, 24), 0.05, { closed: true, q, profile: B.RIBBED(6, 0.2) }),
  ribTube: (q) => B.ribTube(S, 0.08, { q }),
  vertebra: (q) => B.vertebra({ q }),
  vertebralArch: (q) => B.vertebralArch([[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]], { q }),
  ribCage: (q) => B.ribCage({ q }), ribCageZ: (q) => B.ribCage({ q, axis: 'z' }),
  sac: (q) => B.sac({ q, r: [0.3, 0.5, 0.3], lobes: [[1.2, 0.5, 0.2, 0.4]], pinch: [[0.6, 0.2]] }),
  sacVeins: (q) => B.sac({ q, veins: 6 }).veins,
  pistonBody: (q) => B.piston({ q }).body, pistonRod: (q) => B.piston({ q }).rod, pistonGasket: (q) => B.piston({ q }).gasket,
  bellows: (q) => B.bellowsGeo({ q }),
  vesselGlass: (q) => B.vessel({ q }).glass, vesselFluid: (q) => B.vessel({ q }).fluid, vesselCap: (q) => B.vessel({ q }).cap,
  ringTube: (q) => B.ringTube(1, 0.042, { q }),
  glandBulb: (q) => B.gland({ q }).bulb, glandDuct: (q) => B.gland({ q }).duct,
  tendril: (q) => B.tendril({ q }),
  tendrilBundle: (q) => B.tendrilBundle([0, 0, 0], [[0.5, 1, 0], [-0.4, 0.9, 0.3], [0.1, 1.2, -0.5]], { q }),
  plates: (q) => B.plates(B.pathArc([0, 0.5, 0], 0.62, 0, Math.PI * 2, 36), { q, closed: true, n: 36, curl: 0.6 }),
  spar: (q) => B.spar([0, 0, 0], [0.3, 1.2, 0.1], { q }),
  cable: (q) => B.cable([[0, 0, 0], [1, 0.2, 0], [2, 0, 0.3]], { q }),
  cableSheath: (q) => B.cable([[0, 0, 0], [1, 0.2, 0], [2, 0, 0.3]], { q, sheath: 0.3 }).sheath,
  glyphBand: (q) => B.glyphBand(1.05, 0.3, { q }), glyphFlat: (q) => B.glyphBand(1.05, 0.3, { q, flat: true }),
  lampBulb: (q) => B.lamp({ q }).bulb, lampCore: (q) => B.lamp({ q }).core, lampCage: (q) => B.lamp({ q, stalk: 0.3 }).cage,
  capsuleShell: (q) => B.capsule({ q }).shell, capsuleHatch: (q) => B.capsule({ q }).hatch, capsulePad: (q) => B.capsule({ q }).pad, capsuleRim: (q) => B.capsule({ q }).rim,
  irisBlade: (q) => B.iris({ q }).blade, irisRing: (q) => B.iris({ q }).ring,
  filaments: (q) => B.filaments([[[0, 0, 0], [0.1, 0.3, 0], [0, 0.6, 0.1]], [[0, 0, 0], [-0.1, 0.4, 0.05]]], { q }),
  coral: (q) => B.coral({ q }),
  horn: (q) => B.horn([[0, 0, 0], [0, 0.2, -0.1], [0, 0.3, -0.4]], { q }),
  armSeg: (q) => B.armChain(3, 1.2, { q }).seg,
  ribArch: (q) => B.ribArch(2.2, 2.6, 1.2, { q }),
};
for (const t of Object.keys(B.SEAT_DEFS)) { gens['seat_' + t + '_frame'] = (q) => B.seatGeo(t, { q }).frame; gens['seat_' + t + '_pad'] = (q) => B.seatGeo(t, { q }).pad; }
gens.seat_couch_back = (q) => B.seatGeo('couch', { q }).back;
gens.seatRow = (q) => B.seatRow('stool', 4, 0.7, { q }).frame;
out.gens = {};
const A = new THREE.Vector3(), Bv = new THREE.Vector3(), C = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), fn = new THREE.Vector3(), vn = new THREE.Vector3();
const METRES = new Set(['cable', 'cableSheath']);
for (const [name, make] of Object.entries(gens)) {
  const r = out.gens[name] = {};
  for (const q of [1, 0.45]) {
    const g = G(() => make(q));
    if (!g || g.err) { r['err' + q] = (g && g.err) || 'nothing made'; continue; }
    const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv, idx = g.index;
    const bad = [];
    for (let i = 0; i < p.array.length; i++) if (!Number.isFinite(p.array[i])) { bad.push('position'); break; }
    for (let i = 0; i < p.count; i++) if (Math.abs(Math.hypot(n.getX(i), n.getY(i), n.getZ(i)) - 1) > 1e-3) { bad.push('normal'); break; }
    for (let i = 0; i < uv.array.length; i++) if (!Number.isFinite(uv.array[i])) { bad.push('uv'); break; }
    const aT = g.attributes.aT, aW = g.attributes.aW, aR = g.attributes.aR;
    if (aT) for (const v of aT.array) if (!(v >= -1e-6) || (!METRES.has(name) && v > 1 + 1e-6)) { bad.push('aT ' + v); break; }
    if (aW) for (const v of aW.array) if (!(v >= -1e-6 && v <= 1 + 1e-6)) { bad.push('aW ' + v); break; }
    if (aR && (name === 'ringTube')) for (const v of aR.array) if (!(v >= -1 - 1e-6 && v <= 1 + 1e-6)) { bad.push('aR ' + v); break; }
    if (!idx) bad.push('no index');
    else for (const v of idx.array) if (v >= p.count) { bad.push('index'); break; }
    let agree = 0, tot = 0;
    if (idx) for (let t = 0; t < idx.count; t += 3) {
      const a = idx.array[t], b = idx.array[t + 1], c = idx.array[t + 2];
      A.fromBufferAttribute(p, a); Bv.fromBufferAttribute(p, b); C.fromBufferAttribute(p, c);
      fn.crossVectors(e1.subVectors(Bv, A), e2.subVectors(C, A));
      if (fn.lengthSq() < 1e-14) continue;
      vn.fromBufferAttribute(n, a).add(e1.fromBufferAttribute(n, b)).add(e2.fromBufferAttribute(n, c));
      tot++; if (fn.dot(vn) > 0) agree++;
    }
    r['v' + q] = p.count; r['bad' + q] = bad; r['wind' + q] = tot ? +(agree / tot).toFixed(4) : 1;
    r['attrs' + q] = ['aT', 'aW', 'aR', 'aK'].filter((k) => g.attributes[k]);
    if (q === 1) { const g2 = make(1); r.same = g2.attributes.position.array.length === p.array.length && g2.attributes.position.array.every((v, i) => v === p.array[i]); }
  }
}

// ---------------------------------------------------------------------------------------------- 2. frames, mergeX
out.frames = G(() => {
  const ts = []; for (let i = 0; i <= 64; i++) ts.push(i / 64);
  const F = B.frames([[0, 0, 0], [1, 1, 0], [2, 0, 0], [3, -1, 0.2], [4, 0, 0.4], [5, 1.2, 0]], ts);
  let worst = 1;
  for (let i = 1; i < F.N.length; i++) worst = Math.min(worst, F.N[i].dot(F.N[i - 1]));
  const R = B.frames(B.pathArc([0, 0, 0], 1, 0, Math.PI * 2, 32), ts, { closed: true, up: [0, 0, 1] });
  const tilted = B.frames([[0, 0, 0], [0.3, 1, 0.2], [0.1, 2, -0.3], [0.6, 2.8, 0.1]], ts);
  let tw = 1; for (let i = 1; i < tilted.N.length; i++) tw = Math.min(tw, tilted.N[i].dot(tilted.N[i - 1]));
  return { worst: +worst.toFixed(4), closedMeets: +R.N[R.N.length - 1].dot(R.N[0]).toFixed(5), orthogonal: F.N.every((v, i) => Math.abs(v.dot(F.T[i])) < 1e-4), tilted: +tw.toFixed(4) };
});
out.merge = G(() => {
  const a = B.sweep([[0, 0, 0], [0, 1, 0]], 0.1, { aK: 3 }), b = new THREE.BoxGeometry(0.2, 0.2, 0.2), c = B.ringTube(0.5, 0.05);
  const na = a.attributes.position.count, nb = b.attributes.position.count;
  const g = B.mergeX([a, b, c]);
  const k = g.attributes.aK.array, r = g.attributes.aR.array;
  return { attrs: ['aT', 'aW', 'aR', 'aK'].filter((x) => g.attributes[x]), count: g.attributes.position.count, parts: na + nb + c.attributes.position.count,
    kKept: k[0] === 3, zeroWhereLacking: k[na] === 0 && r[0] === 0 && r[na] === 0, rKept: r[na + nb] !== 0 || r[na + nb + 1] !== 0, sphere: !!g.boundingSphere };
});

// ---------------------------------------------------------------------------------------------- 3. the car and the seats
out.car = G(() => {
  const c = B.capsule({}), keys = Object.keys(c).sort();
  const h = c.hatch.attributes.position.array;
  let hatchSide = true;
  for (let i = 0; i < h.length; i += 3) if (h[i] < 0.05 || h[i + 2] < -0.6 || h[i + 2] > 0.6) hatchSide = false;
  // the hull's own triangles leave the opening (their middles never inside the window the hatch closes)
  const p = c.shell.attributes.position, ix = c.shell.index.array;
  let inWindow = 0;
  for (let t = 0; t < ix.length; t += 3) {
    let x = 0, y = 0, z = 0;
    for (let k = 0; k < 3; k++) { x += p.getX(ix[t + k]); y += p.getY(ix[t + k]); z += p.getZ(ix[t + k]); }
    x /= 3; y /= 3; z /= 3;
    const ang = Math.atan2((y - 0.48) / 1.08, x);
    if (Math.abs(ang) < 0.5 && Math.abs(z) < 0.35) inWindow++;
  }
  return { keys, hatchSide, inWindow };
});
out.seats = G(() => {
  const res = {};
  for (const [t, d] of Object.entries(B.SEAT_DEFS)) {
    const s = B.seatGeo(t, {}), p = s.pad.attributes.position;
    let top = -1e9;
    for (let i = 0; i < p.count; i++) if (Math.abs(p.getX(i)) < 0.12 && Math.abs(p.getZ(i)) < 0.12) top = Math.max(top, p.getY(i));
    res[t] = { h: d.h, top: +top.toFixed(3), lying: !!d.lying, back: !!s.back };
  }
  return { res, hammock: 'hammock' in B.SEAT_DEFS, fallback: B.seatGeo('hammock', {}).frame.attributes.position.count === B.seatGeo('couch', {}).frame.attributes.position.count };
});

// ---------------------------------------------------------------------------------------------- 4. nothing made per frame
out.alloc = G(() => {
  const flex = B.flexTubes(4, 10, 6), rib = B.ribbonStrips(3, 12);
  const a = new THREE.Vector3(0, 1, 0), b = new THREE.Vector3(1, 0.5, 0.3), up = new THREE.Vector3(0, 1, 0), cam = new THREE.Vector3(3, 2, 4);
  const pts = new Float32Array(13 * 3), m4 = new THREE.Matrix4(), el = new THREE.Vector3(), end = new THREE.Vector3(), tg = new THREE.Vector3(), pole = new THREE.Vector3(0, 0, -1);
  const U = M.makeUniforms(), col = new THREE.Color(1, 1, 1);
  const posArr = flex.geometry.attributes.position.array, root = new THREE.Vector3(0, 1, 0);
  const t0 = THREE.COUNT.n, a0 = TA.n;
  let reach = 1, lenErr = 0;
  for (let f = 0; f < 600; f++) {
    for (let i = 0; i < 4; i++) { a.set(Math.sin(f * 0.01 + i), 1, 0); b.set(1, 0.5 + 0.1 * Math.cos(f * 0.02), i * 0.1); flex.set(i, a, b, 0.2, 0.015, up); }
    if (f % 50 === 7) flex.hide(2);
    flex.commit();
    for (let k = 0; k <= 12; k++) { pts[k * 3] = k * 0.1; pts[k * 3 + 1] = Math.sin(k + f * 0.1) * 0.05; pts[k * 3 + 2] = 0; }
    for (let i = 0; i < 3; i++) rib.set(i, pts, 0.03, 0.5, cam);
    rib.commit();
    B.spanMatrix(a, b, 0.05, m4);
    tg.set(0.4 + 0.3 * Math.sin(f * 0.05), 0.6, 0.3);                  // (always within reach of the root: at most 0.86 m)
    reach = Math.min(reach, B.ik2(root, tg, 0.6, 0.5, pole, el, end));
    lenErr = Math.max(lenErr, Math.abs(el.distanceTo(root) - 0.6), Math.abs(el.distanceTo(end) - 0.5), end.distanceTo(tg));
    M.stepLamp(U, f % 6, 'v' + (f % 6), f * 0.01, 2, 0, 1, col);
  }
  const made = THREE.COUNT.n - t0, arrays = TA.n - a0;
  // a target beyond reach: the limb stretches toward it, its bones' lengths kept
  tg.set(5, 0, 0);
  const far = B.ik2(new THREE.Vector3(0, 0, 0), tg, 0.6, 0.5, pole, el, end);
  let finite = true;
  for (const v of posArr) if (!Number.isFinite(v)) { finite = false; break; }
  return { made, arrays, reach: +reach.toFixed(4), lenErr: +lenErr.toExponential(2), far: +far.toFixed(4), farEnd: +end.x.toFixed(3), finite, samePos: flex.geometry.attributes.position.array === posArr };
});

// ---------------------------------------------------------------------------------------------- 5. the bio layers
out.bio = G(() => {
  const L1 = TX.bioLayers({ glyphs: PM.GLYPHS }), L2 = TX.bioLayers({ glyphs: PM.GLYPHS });
  const N = 32 * 32, layer = (i) => L1.data.subarray(i * N * 4, (i + 1) * N * 4);
  const meanLum = (i) => { const d = layer(i); let s = 0; for (let k = 0; k < N; k++) s += d[k * 4] * 0.299 + d[k * 4 + 1] * 0.587 + d[k * 4 + 2] * 0.114; return s / N / 255; };
  const detail = {};
  for (const n of ['bio_chitin', 'bio_bone', 'bio_flesh', 'bio_resin', 'bio_sinew', 'bio_cart', 'bio_scale', 'bio_vein', 'bio_conduit']) detail[n] = +meanLum(L1.index.get(n)).toFixed(3);
  // the 18 zone glyphs: a stroke's line at 255, nothing at the strip's edges
  const g = TX.GLYPH_TEX, zones = [];
  for (let slot = 0; slot < 18; slot++) {
    const d = layer(g.L0 + (slot >> 3)), strip = (slot >> 2) & 1, ch = slot & 3;
    let max = 0, edge = 0;
    for (let y = 0; y < g.STRIP; y++) for (let x = 0; x < 32; x++) {
      const v = d[((strip * g.STRIP + y) * 32 + x) * 4 + ch];
      max = Math.max(max, v);
      if (y === 0 || y === g.STRIP - 1 || x === 0 || x === 31) edge = Math.max(edge, v);
    }
    zones.push([max, edge]);
  }
  const face = (k) => { const d = layer(L1.index.get('bio_face' + k)); let dark = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 200) dark++; return { corner: d[3], dark }; };
  const memb = layer(L1.index.get('bio_memb'));
  let mLo = 0, mHi = 0;
  for (let i = 3; i < memb.length; i += 4) { if (memb[i] < 20) mLo++; if (memb[i] > 240) mHi++; }
  const plain = TX.bioLayers({});
  let plainGlyph = 0;
  for (const v of plain.data.subarray(g.L0 * N * 4, (g.L0 + 3) * N * 4)) plainGlyph = Math.max(plainGlyph, v);
  return { names: L1.names, count: L1.count, size: L1.size, same: L1.data.every((v, i) => v === L2.data[i]), detail, zones, faces: [0, 1, 2, 3].map(face), memb: [mLo, mHi], plainGlyph };
});

// ---------------------------------------------------------------------------------------------- 6. the materials in Node
out.mats = G(() => {
  const U = M.makeUniforms(), tex = M.deviceTextures(), m = M.makeMaterials(U, tex);
  const names = Object.keys(m);
  const v = m.mv('flesh', 'BREATHE'), v2 = m.mv('flesh', 'BREATHE'), sk = m.mv('bone', 'SKIN'), bad = m.mv('glassF', 'BREATHE'), mb = m.mv('membF', 'BREATHE');
  const w = M.warmScene(m, { all: true });
  // the lamps: a strength moves at most 0.2 a frame; a slot given another lamp fades out where it was, then moves
  const U2 = M.makeUniforms(), L = U2.uLamps.value[0], seq = [];
  let jump = 0, prev = L.w;
  for (let f = 0; f < 10; f++) { M.stepLamp(U2, 0, 'a', 1, 2, 3, 1, null); jump = Math.max(jump, Math.abs(L.w - prev)); prev = L.w; }
  const atA = L.w;
  for (let f = 0; f < 12; f++) { M.stepLamp(U2, 0, 'b', 9, 9, 9, 1, null); jump = Math.max(jump, Math.abs(L.w - prev)); prev = L.w; seq.push([+L.w.toFixed(2), L.x]); }
  const fadeFirst = seq.findIndex((e) => e[1] === 9) >= seq.findIndex((e) => e[0] === 0);
  return { lit: Object.keys(M.LIT).every((k) => m[k] && m[k].isShaderMaterial), names, variant: !!v && v === v2 && 'BREATHE' in v.defines && v.userData.per.uAmp === 0.02,
    skin: !!sk && 'SKIN' in sk.defines && sk.userData.per.uBones.length === 24, sameUniforms: v.uniforms.uTime === m.flesh.uniforms.uTime && v.uniforms.uTime === U.uTime,
    unknown: bad === m.glassF, memb: !!mb && 'BREATHE' in mb.defines, bio: !!tex.bio && tex.bio.image.depth === 20 && U.uBio.value === tex.bio,
    forms: M.PROGRAM_FORMS.length, warm: w.scene.children.length, warmForms: w.made.length, jump: +jump.toFixed(3), atA: +atA.toFixed(2), fadeFirst, litAgain: seq[seq.length - 1][0] > 0 && seq[seq.length - 1][1] === 9,
    hidden: !Object.keys(m).includes('mv') && typeof m.mv === 'function' };
});
console.log(JSON.stringify(out));
"""

COUNTED_THREE = r"""
import * as T from '%s';
export * from '%s';
export const COUNT = { n: 0 };
const wrap = (Base) => class extends Base { constructor(...a) { super(...a); COUNT.n++; } };
export const Vector2 = wrap(T.Vector2), Vector3 = wrap(T.Vector3), Vector4 = wrap(T.Vector4), Matrix3 = wrap(T.Matrix3), Matrix4 = wrap(T.Matrix4);
export const Quaternion = wrap(T.Quaternion), Euler = wrap(T.Euler), Color = wrap(T.Color), Box3 = wrap(T.Box3), Sphere = wrap(T.Sphere);
export const Object3D = wrap(T.Object3D), Group = wrap(T.Group), Mesh = wrap(T.Mesh), InstancedMesh = wrap(T.InstancedMesh), Points = wrap(T.Points);
export const BufferGeometry = wrap(T.BufferGeometry), BufferAttribute = wrap(T.BufferAttribute), Float32BufferAttribute = wrap(T.Float32BufferAttribute);
export const InstancedBufferAttribute = wrap(T.InstancedBufferAttribute), ShaderMaterial = wrap(T.ShaderMaterial), CatmullRomCurve3 = wrap(T.CatmullRomCurve3);
"""


def main():
    t0 = time.time()
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    tmp = tempfile.mkdtemp(prefix="hollow_biomech_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        counted = "file://" + os.path.join(tmp, "three_counted.mjs").replace("\\", "/")
        for sub in ("", "hollow"):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            src = os.path.join(ROOT, "web", "js", sub)
            for name in os.listdir(src):
                if not name.endswith(".js"):
                    continue
                with open(os.path.join(src, name), "r", encoding="utf-8") as f:
                    txt = f.read().replace("from 'three'", "from '%s'" % counted)
                with open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8") as f:
                    f.write(txt)
        with open(os.path.join(tmp, "three_counted.mjs"), "w", encoding="utf-8") as f:
            f.write(COUNTED_THREE % (three, three))
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(RUN_JS)
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), "file://" + tmp.replace("\\", "/")], capture_output=True, text=True, timeout=120, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the part library ran in Node (%s)" % (r.stderr.strip()[-1500:] or r.stdout.strip()[-1500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 1. every generator
    gens = res["gens"]
    errs = {k: (v.get("err1") or v.get("err0.45")) for k, v in gens.items() if v.get("err1") or v.get("err0.45")}
    check(not errs, "every generator runs at both qualities (%d generators; %s)" % (len(gens), errs or "no error"))
    bad = {k: v["bad1"] + v["bad0.45"] for k, v in gens.items() if not errs.get(k) and (v["bad1"] or v["bad0.45"])}
    check(not bad, "finite positions and uv, unit normals, aT and aW in range, indices in range, at both qualities (%s)" % (bad or "all"))
    wind = {k: (v["wind1"], v["wind0.45"]) for k, v in gens.items() if not errs.get(k) and min(v["wind1"], v["wind0.45"]) < 0.97}
    check(not wind, "every triangle is wound with its normals (>= 97 %% of each part's; %s)" % (wind or "all"))
    off = {k: (gens[k]["v1"], n) for k, n in COUNTS.items() if k in gens and not errs.get(k) and not (0.75 * n <= gens[k]["v1"] <= 1.25 * n)}
    check(not off and all(k in gens for k in COUNTS), "vertex counts at full quality within 25 %% of their pinned counts (%s)" % (off or "%d pinned" % len(COUNTS)))
    nofewer = {k: (v["v1"], v["v0.45"]) for k, v in gens.items() if not errs.get(k) and v["v0.45"] > v["v1"] * 0.8}
    check(not nofewer, "the far quality makes each part lighter (at most 80 %% of its vertices; %s)" % (nofewer or "all"))
    seeded = [k for k, v in gens.items() if not errs.get(k) and not v.get("same")]
    check(not seeded, "every part is the same each time it is made (seeded: %s)" % (seeded or "all"))
    need = {"ribTube": "aW", "sac": "aW", "bellows": "aW", "ringTube": "aR", "vesselFluid": "aT", "cable": "aT", "coral": "aT", "plates": "aK", "vertebralArch": "aK", "tendrilBundle": "aW"}
    lack = [k for k, a in need.items() if a not in gens.get(k, {}).get("attrs1", [])]
    check(not lack, "the animated parts carry the attributes their shaders read (%s)" % (lack or need))

    # 2. frames and mergeX
    fr = res["frames"]
    check(not fr.get("err") and fr["worst"] > 0.7 and fr["tilted"] > 0.7 and fr["orthogonal"], "the sweep's frames never flip along an S-curve (worst dot %s, a tilted climb %s)" % (fr.get("worst"), fr.get("tilted")))
    check(not fr.get("err") and fr["closedMeets"] > 0.999, "a closed ring's last frame meets its first (%s)" % fr.get("closedMeets"))
    mg = res["merge"]
    check(not mg.get("err") and mg["attrs"] == ["aT", "aW", "aR", "aK"] and mg["count"] == mg["parts"] and mg["kKept"] and mg["zeroWhereLacking"] and mg["rKept"] and mg["sphere"],
          "mergeX keeps every custom attribute, 0 where a part lacks it (%s)" % mg)

    # 3. the car and the seats
    car = res["car"]
    check(not car.get("err") and car["keys"] == ["hatch", "pad", "rim", "shell"] and car["hatchSide"] and car["inWindow"] == 0,
          "the transit car is an opaque hull with a hatch over its side opening and a padded seat - no glass, no seam to split (audit A4; %s)" % car)
    se = res["seats"]
    badseat = {}
    for t, s in (se.get("res") or {}).items():
        lo, hi = (s["h"] - 0.06, s["h"] + 0.08) if s["lying"] else (s["h"] - 0.02, s["h"] + 0.05)
        if not (lo <= s["top"] <= hi):
            badseat[t] = s
    check(not se.get("err") and not badseat and se["res"]["couch"]["back"], "every seat's surface is where the pose puts her (CLIENT 5.2: %s)"
          % (badseat or {t: (s["h"], s["top"]) for t, s in se["res"].items()}))
    check(not se.get("err") and not se["hammock"] and se["fallback"], "no membrane sling is a seat; asked for one, a couch is made (audit A3)")

    # 4. nothing made per frame
    al = res["alloc"]
    check(not al.get("err") and al["made"] == 0 and al["arrays"] == 0 and al["finite"] and al["samePos"],
          "600 frames of flex tubes, ribbons, spans, reaches and lamps make no THREE object and no typed array (%s)" % al)
    check(not al.get("err") and al["reach"] == 1 and float(al["lenErr"]) < 1e-4 and al["far"] < 1 and abs(al["farEnd"] - 1.1) < 0.01,
          "ik2 reaches what it can with its bones' lengths kept, and stretches toward what it cannot (%s)" % al)

    # 5. the bio layers
    bio = res["bio"]
    names = ["bio_chitin", "bio_bone", "bio_flesh", "bio_resin", "bio_memb", "bio_sinew", "bio_cart", "bio_scale", "bio_coral", "bio_glyph0",
             "bio_glyph1", "bio_glyph2", "bio_glyph3", "bio_face0", "bio_face1", "bio_face2", "bio_face3", "bio_vein", "bio_conduit", "bio_noise"]
    check(not bio.get("err") and bio["names"] == names and bio["count"] == 20 and bio["size"] == 32 and bio["same"],
          "20 bio layers of 32 x 32 in the order the materials read them, painted the same every time (%s)" % (bio.get("err") or bio["names"][:4]))
    far = {k: v for k, v in (bio.get("detail") or {}).items() if not 0.38 <= v <= 0.5}
    check(not bio.get("err") and not far, "the detail layers' mean brightness is 0.45, so a material keeps its colour (%s)" % (far or bio.get("detail")))
    zones = bio.get("zones") or []
    check(len(zones) == 18 and all(mx >= 225 for mx, _ in zones) and all(e == 0 for _, e in zones),
          "each of the 18 zone glyphs is a distance field peaking on its stroke (within half a texel) and 0 at its strip's edges (%s)"
          % ([z for z in zones if z[0] < 225 or z[1]][:4] or "18 fields"))
    faces = bio.get("faces") or []
    check(len(faces) == 4 and all(f["corner"] == 0 and f["dark"] >= 6 for f in faces), "the stand-ins' four faces are dark marks on nothing (%s)" % faces)
    check(bio.get("memb") and bio["memb"][0] > 100 and bio["memb"][1] > 20 and bio["plainGlyph"] == 0,
          "the membrane layer is veins on clear skin; without the glyph table the glyph fields are empty (%s, %s)" % (bio.get("memb"), bio.get("plainGlyph")))

    # 6. the materials
    ma = res["mats"]
    check(not ma.get("err") and ma["lit"] and ma["bio"] and ma["hidden"], "every lit material is made, the bio array is the materials' (uBio), mv is no material (%s)"
          % (ma.get("err") or ma["names"]))
    check(not ma.get("err") and ma["variant"] and ma["skin"] and ma["memb"] and ma["sameUniforms"] and ma["unknown"],
          "a variant is made once, with its define and its per-device defaults, sharing the hub's uniforms; an unknown define is the material itself")
    check(not ma.get("err") and ma["forms"] <= 32 and ma["warmForms"] >= ma["forms"], "the program forms are at most 32, and the warm-up scene holds each (%s forms, %s objects)"
          % (ma.get("forms"), ma.get("warm")))
    check(not ma.get("err") and ma["jump"] <= 0.2 + 1e-9 and ma["atA"] == 1 and ma["fadeFirst"] and ma["litAgain"],
          "a lamp's strength moves at most 0.2 a frame; a slot fades out before it moves, then lights its new lamp (%s)"
          % {k: ma.get(k) for k in ("jump", "atA", "fadeFirst", "litAgain")})

    print("\n%s in %.1fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
