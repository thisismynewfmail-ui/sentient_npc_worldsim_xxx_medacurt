// WP-10 scratch: the part library and materials v2 in a dark hive hall, cell by cell (served to the gallery's page)
import * as THREE from 'three';
import * as B from '/js/hollow/biomech.js';
import * as M from '/js/hollow/bmat.js';
import { glyphWord, glyphLine } from '/js/hollow/panel_math.js';

const TAU = Math.PI * 2;
const canvas = document.getElementById('g'), lab = document.getElementById('lab');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.autoClear = false;
renderer.debug.checkShaderErrors = true;
const shaderErrs = [];
renderer.debug.onShaderError = (gl, program, vs, fs) => {
  const info = [gl.getProgramInfoLog(program), gl.getShaderInfoLog(vs), gl.getShaderInfoLog(fs)].filter(Boolean).join(' | ');
  const src = gl.getShaderSource(fs).split('\n'), m = /ERROR: 0:(\d+)/.exec(gl.getShaderInfoLog(fs) || '') || /ERROR: 0:(\d+)/.exec(gl.getShaderInfoLog(vs) || '');
  const ctx = m ? (gl.getShaderInfoLog(fs) ? src : gl.getShaderSource(vs).split('\n')).slice(Math.max(0, +m[1] - 4), +m[1] + 2).join(' / ') : '';
  shaderErrs.push(info.slice(0, 600) + ' @@ ' + ctx.slice(0, 500));
};
const U = M.makeUniforms(), tex = M.deviceTextures(), m = M.makeMaterials(U, tex);
U.uDaylight.value = 0; U.uMinLight.value = 0.03; U.uFogNear.value = 16; U.uFogFar.value = 60; U.uHaze.value = 0.01;
U.uFogColor.value.setRGB(0.012, 0.022, 0.018); U.uAmbColor.value.setRGB(0.08, 0.1, 0.12); U.uSunColor.value.setRGB(0, 0, 0);
const LL = new THREE.Vector3(0, 0.5, 1), HALL_LL = new THREE.Vector3(0, 0.32, 1), GLOWC = B.hexCol('#5dff8a');
const col = (r, g, b) => B.rawCol(r, g, b);
function setLamps(list) {
  for (let k = 0; k < 8; k++) for (let i = 0; i < 6; i++) {
    const l = list[i];
    if (l) M.stepLamp(U, i, 'L' + i + ':' + l.join(','), l[0], l[1], l[2], l[3], new THREE.Color(l[4], l[5], l[6]));
    else M.stepLamp(U, i, null, 0, 0, 0, 0);
  }
}
const LAMPS = [[1.8, 2.4, 1.6, 0.9, 0.75, 1, 0.82], [-2.0, 1.2, 1.0, 0.55, 1.0, 0.62, 0.3], [0.4, 3.2, -1.8, 0.5, 0.7, 0.95, 1.0]];
const dvLit = (o = {}) => Object.assign({ uLL: LL, uGlowC: GLOWC, uGlowI: 0.35, uFloorY: 0 }, o);
function mesh(geo, mat, dv, parent, ro) {
  const x = new THREE.Mesh(geo, mat);
  x.userData.dv = dv || dvLit(); x.onBeforeRender = M.APPLY; if (ro !== undefined) x.renderOrder = ro; parent.add(x); return x;
}
const matOf = (n) => (n.includes('+') ? m.mv(n.split('+')[0], n.split('+').slice(1).join('+')) : m[n]);
const two = (geo, nameB, nameF, dv, parent) => { mesh(geo, matOf(nameB), dv, parent, 8); return mesh(geo, matOf(nameF), dv, parent, 9); };
const fluidDv = (k, o = {}) => { const f = M.FLUIDS[k]; return Object.assign({ uLL: LL, uC0: col(...f[0]), uC1: col(...f[1]), uC2: col(...f[2]), uI: f[3], uLevel: 1, uSep: 0.5, uFlow: 0.3, uBub: 0.6, uMode: 0, uSeed: 0, uAlpha: 0.8 }, o); };
const membDv = (o = {}) => Object.assign({ uLL: LL, uTint: col(0.62, 0.55, 0.5), uAlpha: 0.55, uVeinC: col(0.45, 0.06, 0.1), uVein: 0.6, uInnerC: col(1, 0.45, 0.3), uInner: 0.35, uSeed: 1, uPh: 0, uAmp: 0.02, uK: 0 }, o);
const glassDv = (o = {}) => Object.assign({ uLL: LL, uTint: col(0.05, 0.12, 0.09), uAlpha: 0.12, uMistC: col(1, 0.6, 0.2), uMist: 0, uEtch: 1 }, o);
const floor = (s, r = 5) => mesh(B.uvm(new THREE.CircleGeometry(r, 48), r * 2, r * 2).rotateX(-Math.PI / 2), m.metal, dvLit(), s);
const vec = (a) => new THREE.Vector3(a[0], a[1], a[2]);
function cell(label, cam, target, build, fov = 42) {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(fov, 1.5, 0.03, 200);
  camera.position.set(...cam); camera.lookAt(...target);
  const ups = [];
  build(scene, (fn) => ups.push(fn));
  return { label, scene, camera, update: (t) => ups.forEach((f) => f(t)) };
}
const breathe = (dv, hz, amp = 0.025, k = 0) => (t) => { dv.uPh = t * hz * TAU; dv.uAmp = amp; dv.uK = k; };

const hallBuild = (camP) => (s, up) => {
    mesh(B.uvm(new THREE.PlaneGeometry(16, 16), 16, 16).rotateX(-Math.PI / 2), m.chitin, dvLit({ uLL: HALL_LL }), s);
    mesh(B.uvm(new THREE.PlaneGeometry(16, 6), 16, 6).translate(0, 3, 4.5), m.flesh, dvLit({ uLL: HALL_LL }), s);
    mesh(B.ribArch(5.5, 4.6, 7.5, { n: 9 }), m.bone, null, s).position.set(0, 0, 1);
    // the lung at the left
    const lung = new THREE.Group(); lung.position.set(-2.4, 0, 2.2); s.add(lung);
    mesh(B.ribCage({ h: 2.6, w: 2.0, d: 1.4, n: 8, open: 0.45, r0: 0.055, r1: 0.024, seed: 5 }), m.bone, null, lung);
    const ldv = membDv({ uInner: 0.5, uInnerC: col(1, 0.5, 0.42), uAlpha: 0.5 });
    for (const sx of [-1, 1]) { const g = B.sac({ r: [0.45, 0.9, 0.42], c: [sx * 0.45, 1.25, 0], pinch: [[0.92, 0.4]], veins: 9, seed: sx + 4 }); two(g.sac, 'membB+BREATHE', 'membF+BREATHE', ldv, lung); mesh(g.veins, m.flesh, null, lung); }
    lung.traverse((o) => { if (o.material === m.membB) o.material = m.mv('membB', 'BREATHE'); if (o.material === m.membF) o.material = m.mv('membF', 'BREATHE'); });
    mesh(B.ribTube([[0, 2.05, 0], [0, 2.7, 0.1], [0.3, 3.6, 0.4], [1.0, 4.3, 0.8]], 0.15, { ribs: 7 }), m.cart, null, lung);
    // the orrery at the middle, a couch under it, a glyph ring round it
    const orr = new THREE.Group(); orr.position.set(0.6, 0, 1.6); s.add(orr);
    const sg = B.seatGeo('couch', {}); mesh(sg.frame, m.bone, null, orr); mesh(sg.pad, m.flesh, null, orr); const bk = mesh(sg.back, m.bone, null, orr); bk.position.set(...sg.hinge); bk.rotation.x = 0.5;
    const rings = [], rdv = fluidDv('blood', { uMode: 1, uSep: 0.85, uFlow: 0.5, uAlpha: 0.85, uI: 0.12 }), rg = B.ringTube(1, 0.045);
    [[0.6, 0.35, 0.3], [0.76, 1.5, 1.1], [0.92, 0.95, 2.2]].forEach(([sc, ax, az], i) => { const p = new THREE.Group(); p.position.y = 1.75; p.rotation.set(ax, az, 0); orr.add(p); const r = mesh(rg, m.fluid, rdv, p, 7); r.scale.setScalar(sc); rings.push([r, [0.5, -1.1, 1.8][i]]); });
    mesh(B.spar([0, 0, 0.8], [0, 2.6, 0.7], { r: 0.05 }), m.bone, null, orr); mesh(B.sweep([[0, 2.55, 0.7], [0, 2.4, 0.3], [0, 1.9, 0]], 0.03, { cap: true }), m.bone, null, orr);
    mesh(B.sac({ r: [0.14, 0.17, 0.14], c: [0, 1.75, 0], pinch: [[0.3, 0.2], [0.7, 0.2]] }), m.fluid, fluidDv('haem', { uMode: 2, uSep: 0.8, uAlpha: 0.92, uI: 0.15 }), orr, 7);
    mesh(B.glyphBand(1.5, 0.35, { cells: 28, flat: true }).translate(0, 0.012, 0), m.glyph, M.setWord({ uColor: GLOWC, uI: 0.75, uScroll: 0, uCells: 28, uTw: 0.12, uSeed: 4 }, glyphWord('Morauveth-Ulm')), orr, 10);
    // a rack of flasks at the right
    const rack = new THREE.Group(); rack.position.set(2.5, 0.5, 2.0); rack.rotation.y = -0.5; s.add(rack);
    for (let i = 0; i < 6; i++) { const v = B.vessel({ profile: [[0, 0], [0.06, 0.0], [0.075, 0.03], [0.075, 0.42], [0.05, 0.47], [0.04, 0.52]] }), g = new THREE.Group(); g.position.set((i - 2.5) * 0.19, 0, 0); rack.add(g); mesh(v.fluid, m.fluid, fluidDv(['haem', 'plasma', 'ichor', 'haem', 'serum', 'blood'][i], { uLevel: 0.4 + 0.1 * i, uSep: 0.7, uSeed: i }), g, 7); two(v.glass, 'glassB', 'glassF', glassDv(), g); mesh(v.cap, m.chitin, null, g); }
    mesh(B.mergeX([B.spar([-0.6, 0, 0.1], [0.6, 0, 0.1], { r: 0.025 }), B.spar([-0.6, 0, -0.1], [0.6, 0, -0.1], { r: 0.025 }), B.spar([-0.6, -0.5, 0], [-0.6, 0.7, 0], { r: 0.035 }), B.spar([0.6, -0.5, 0], [0.6, 0.7, 0], { r: 0.035 })]), m.bone, null, rack);
    // conduits along the floor and hanging cables
    const vdvs = [];
    ['haem', 'ichor', 'sap'].forEach((ty, i) => { const z = 3.4 + i * 0.3, path = [[-4, 0.15 + i * 0.05, z], [-1, 0.18, z - 0.1], [1.5, 0.15, z], [4, 0.2, z - 0.2]]; mesh(B.ribTube(path, 0.12, { ribs: 4 }), m.cart, null, s); const d = { uI: 0.7, uTyped: 1, uFront: -10, uFrontW: 1, uFrontI: 0.7 }; vdvs.push(d); mesh(B.sweep(path, 0.05, { aT: 'metres', radial: 6, aK: M.CONDUIT_TYPES.indexOf(ty) }), m.vein, d, s, 10); });
    for (const [a, b] of [[[-3, 4.4, 1], [1.5, 4.0, 3]], [[-1, 4.5, 0.5], [3.5, 4.2, 2.5]]]) { const path = B.pathCatenary(a, b, 0.9, 10); mesh(B.cable(path, { r: 0.04, strands: 3 }), m.sinew, null, s); mesh(B.sweep(path, 0.018, { aT: 'metres', radial: 5, segs: 14 }), m.vein, { uColor: col(0.7, 1, 0.8), uI: 0.6, uSpeed: 0.8, uSpacing: 1.2, uWidth: 0.3, uAmp: 0.45, uFront: -10, uFrontW: 0.5, uFrontI: 0 }, s, 10); }
    // lamps with their pools of light
    for (const [x, y, z] of [[-0.9, 2.3, 0.8], [2.2, 1.9, 1.0]]) { const l = B.lamp({ r: 0.12 }), g = new THREE.Group(); g.position.set(x, y, z); s.add(g); mesh(l.core, m.fluid, fluidDv('lumen', { uMode: 2, uSep: 0.8, uAlpha: 0.95, uI: 0.9 }), g, 7); two(l.bulb, 'glassB', 'glassF', glassDv({ uTint: col(0.1, 0.3, 0.2), uEtch: 0 }), g); mesh(l.cage, m.bone, null, g); const h = mesh(new THREE.PlaneGeometry(1.2, 1.2), m.glowSoft, { uColor: col(0.45, 1, 0.6), uI: 0.3 }, g, 10); h.lookAt(camP[0] - x, camP[1] - y, camP[2] - z); mesh(B.sweep([[x, y + 0.15, z], [x, 4.6, z]], 0.012, { radial: 5 }), m.sinew, null, s); }
    mesh(B.vertebralArch([[3.3, 0, 3.6], [3.2, 2.2, 3.7], [3.35, 4.6, 3.6]], { pitch: 0.18, scale: () => 2.2 }), m.bone, null, s);
    mesh(B.vertebralArch([[-3.6, 0, 3.6], [-3.5, 2.2, 3.7], [-3.65, 4.6, 3.6]], { pitch: 0.18, scale: () => 2.2 }), m.bone, null, s);
    const cor = mesh(new THREE.PlaneGeometry(3.2, 3.2), m.corona, { uColor: col(1.0, 0.35, 0.25), uI: 0.22 }, orr, 6); cor.position.set(0, 1.75, 0.9);
    const hz = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), m.haze, 16); hz.userData.dv = { uColor: col(0.6, 0.9, 0.7), uI: 0.1 }; hz.onBeforeRender = M.APPLY; hz.renderOrder = 16; s.add(hz);
    const hm = new THREE.Matrix4(), hq = new THREE.Quaternion(), hp = new THREE.Vector3(), hs = new THREE.Vector3(), hc = new THREE.Color();
    for (let i = 0; i < 16; i++) { hp.set(-3 + (i % 8) * 0.9, 0.4 + Math.floor(i / 8) * 1.6, 1.5 + (i % 3) * 0.9); hs.setScalar(1.8 + (i % 4) * 0.5); hz.setMatrixAt(i, hm.compose(hp, hq, hs)); hz.setColorAt(i, hc.setScalar(0.6 + 0.4 * Math.sin(i))); }
    up((t) => { breathe(ldv, 0.15, 0.04, 3)(t); for (const [r, w] of rings) r.rotation.y = t * w; vdvs.forEach((d, i) => { d.uFront = (t * 2.5 + i * 3) % 9 - 1; }); cor.lookAt(...camP); });
};

// ------------------------------------------------------------------------------------------------- the sheets
const SHEETS = {
  bones: () => ({ cols: 3, cells: [
    cell('vertebralArch (bone)', [1.5, 1.5, -1.9], [0, 1.1, 0], (s) => {
      floor(s);
      mesh(B.vertebralArch([[0, 0, 0], [0.16, 0.8, 0.05], [-0.1, 1.6, 0], [0.05, 2.35, -0.05]], { pitch: 0.15, scale: (t) => 1.3 - 0.6 * t }), m.bone, null, s);
    }),
    cell('ribCage (bone) n7', [1.9, 1.5, -2.3], [0, 0.95, 0], (s) => { floor(s); mesh(B.ribCage({ h: 1.8, w: 1.15, d: 0.9, n: 7, open: 0.8, seed: 3 }), m.bone, null, s); }),
    cell('ribArch (bone)', [2.5, 1.5, -2.6], [0, 1.2, 0], (s) => { floor(s); mesh(B.ribArch(2.2, 2.4, 1.6), m.bone, null, s); }),
    cell('spar, armChain + ik2 (bone)', [1.8, 1.4, -2.2], [0, 0.9, 0], (s, up) => {
      floor(s);
      mesh(B.mergeX([B.spar([-0.8, 0, 0.3], [0.5, 1.9, 0.1], { seed: 2 }), B.spar([0.8, 0, 0.4], [-0.4, 1.7, -0.2], { seed: 3, r: 0.03 }), B.spar([-0.9, 1.3, -0.5], [0.9, 1.1, 0.6], { seed: 4, knobs: 3 })]), m.bone, null, s);
      const arm = B.armChain(2, 1.3), segs = new THREE.InstancedMesh(arm.seg, m.bone, 2), kn = new THREE.InstancedMesh(arm.knuckle, m.chitin, 3);
      for (const x of [segs, kn]) { x.userData.dv = dvLit(); x.onBeforeRender = M.APPLY; s.add(x); }
      const root = new THREE.Vector3(-0.6, 1.9, 0.5), el = new THREE.Vector3(), end = new THREE.Vector3(), tg = new THREE.Vector3(), pole = new THREE.Vector3(0, 1, -1), mm = new THREE.Matrix4();
      up((t) => {
        tg.set(0.3 + 0.2 * Math.sin(t), 0.6, -0.3);
        B.ik2(root, tg, arm.lens[0], arm.lens[1], pole, el, end);
        segs.setMatrixAt(0, B.spanMatrix(root, el, 1, mm)); segs.setMatrixAt(1, B.spanMatrix(el, end, 0.8, mm));
        for (const [i, p] of [[0, root], [1, el], [2, end]]) kn.setMatrixAt(i, mm.makeTranslation(p.x, p.y, p.z));
        segs.instanceMatrix.needsUpdate = true; kn.instanceMatrix.needsUpdate = true;
      });
    }),
    cell('plates: a ratchet ring (chitin) round a column', [1.3, 1.3, -1.5], [0, 0.6, 0], (s) => {
      floor(s);
      mesh(B.plates(B.pathArc([0, 0.55, 0], 0.62, 0, TAU, 36), { closed: true, n: 36, curl: 0.6, w: 0.16, len: 0.2 }), m.chitin, null, s);
      mesh(B.vertebralArch([[0, 0, 0], [0, 1.6, 0]], { pitch: 0.2, scale: () => 1.6 }), m.bone, null, s);
    }),
    cell('iris: 9 blades (chitin), ring (bone)', [0.3, 1.25, -1.9], [0, 1.0, 0], (s, up) => {
      floor(s);
      const ir = B.iris({ R: 0.75 }), g = new THREE.Group();
      g.position.set(0, 1.0, 0); g.rotation.x = Math.PI / 2; s.add(g);
      mesh(ir.ring, m.bone, null, g);
      const blades = [];
      for (let i = 0; i < 9; i++) { const p = new THREE.Group(); p.rotation.y = i / 9 * TAU; g.add(p); const piv = new THREE.Group(); piv.position.set(0.75, 0, 0); p.add(piv); const b = mesh(ir.blade, m.chitin, null, piv); b.position.set(-0.75, 0, 0); blades.push(piv); }
      up((t) => { for (const b of blades) b.rotation.y = -0.35 - 0.25 * Math.sin(t * 0.8); });
    }),
  ] }),
  soft: () => ({ cols: 3, cells: [
    cell('lung: sacs (memb+BREATHE) in a cage, a trachea (cart)', [2.2, 1.6, -2.6], [0, 1.4, 0], (s, up) => {
      floor(s);
      mesh(B.ribCage({ h: 2.2, w: 1.9, d: 1.3, n: 8, open: 0.5, r0: 0.05, r1: 0.022, seed: 5 }), m.bone, null, s);
      const dv = membDv({ uInner: 0.45, uInnerC: col(1.0, 0.5, 0.42), uTint: col(0.66, 0.6, 0.58), uAlpha: 0.5 });
      for (const sx of [-1, 1]) {
        const g = B.sac({ r: [0.42, 0.78, 0.38], c: [sx * 0.42, 1.05, 0], lobes: [[1.4, sx > 0 ? 0 : Math.PI, 0.12, 0.6]], pinch: [[0.92, 0.4]], veins: 9, seed: sx + 4 });
        two(g.sac, 'membB+BREATHE', 'membF+BREATHE', dv, s); mesh(g.veins, m.flesh, null, s);
      }
      m['membB+BREATHE'] || m.mv('membB', 'BREATHE'); m.mv('membF', 'BREATHE');
      s.traverse((o) => { if (o.material === m.membB) o.material = m.mv('membB', 'BREATHE'); if (o.material === m.membF) o.material = m.mv('membF', 'BREATHE'); });
      mesh(B.ribTube([[0, 1.75, 0], [0, 2.3, 0.05], [0.1, 3.0, 0.2]], 0.13, { ribs: 7 }), m.cart, null, s);
      up(breathe(dv, 0.2, 0.035, 3));
    }),
    cell('gland (memb+BREATHE), duct (flesh+PERI)', [1.1, 1.2, -1.4], [0, 1.0, 0], (s, up) => {
      floor(s);
      mesh(B.spar([-0.8, 2.0, 0], [0.8, 2.0, 0], { r: 0.04 }), m.bone, null, s);
      const gl = B.gland({ r: 0.26, seed: 7, duct: [[0, 0.57, 0], [0.02, 0.85, 0.02], [0, 1.2, 0], [0, 1.45, 0]] }), g = new THREE.Group(); g.position.y = 0.55; s.add(g);
      const dv = membDv({ uInner: 0.6, uInnerC: col(1, 0.55, 0.2), uVeinC: col(0.35, 0.03, 0.05), uAlpha: 0.62 });
      mesh(gl.bulb, m.mv('membB', 'BREATHE'), dv, g, 8); mesh(gl.bulb, m.mv('membF', 'BREATHE'), dv, g, 9);
      const core = mesh(new THREE.PlaneGeometry(0.5, 0.5), m.glowSoft, { uColor: col(1, 0.6, 0.25), uI: 0.45 }, g, 10); core.position.y = 0.29;
      const pdv = dvLit({ uBT: 0.3, uBT2: -1, uBA: 0.02, uBW: 0.1 });
      mesh(gl.duct, m.mv('flesh', 'PERI'), pdv, g);
      up((t) => { breathe(dv, 0.6, 0.012)(t); pdv.uBT = (t * 0.4) % 1.3 - 0.15; core.lookAt(1.1, 1.2 - 0.55, -1.4); });
    }),
    cell('bellows (flesh+BREATHE), piston', [1.4, 1.2, -1.8], [0.1, 0.7, 0], (s, up) => {
      floor(s);
      const dv = dvLit({ uPh: 0, uAmp: 0.02, uK: 9 });
      const bg = new THREE.Group(); bg.position.set(-0.35, 0.1, 0); s.add(bg);
      mesh(B.bellowsGeo({ r0: 0.24, r1: 0.34, h: 0.9, folds: 8 }), m.mv('flesh', 'BREATHE'), dv, bg);
      mesh(B.latheX([[0, 0], [0.4, 0], [0.42, 0.06], [0.3, 0.1], [0, 0.1]]), m.chitin, null, s).position.set(-0.35, 0, 0);
      const cap = mesh(B.latheX([[0, 0], [0.4, 0], [0.42, 0.05], [0.3, 0.09], [0, 0.1]]), m.chitin, null, bg); cap.position.y = 0.9;
      const p = B.piston({ r: 0.1, len: 0.6, stroke: 0.35 }); const pg = new THREE.Group(); pg.position.set(0.45, 0, 0.1); s.add(pg);
      mesh(p.body, m.metal, null, pg); mesh(p.gasket, m.flesh, null, pg);
      const rod = mesh(p.rod, m.bone, null, pg);
      up((t) => { const k = 0.5 + 0.5 * Math.sin(t * 1.3); bg.scale.y = 0.8 + 0.2 * k; cap.position.y = 0.9; dv.uPh = t * 1.3; rod.position.y = 0.3 + 0.3 * k; });
    }),
    cell('pods: sacs of broth (fluid swirl) under skin', [1.2, 1.2, -1.5], [0, 1.1, 0], (s, up) => {
      floor(s);
      const dvs = [];
      for (let i = 0; i < 5; i++) {
        const x = (i - 2) * 0.34, y = 1.0 + 0.18 * Math.sin(i * 2.1), r = 0.11 + 0.03 * (i % 2);
        mesh(B.sweep([[x, 2.2, 0], [x + 0.05, (y + 2.2) / 2 + 0.1, 0.02], [x, y + r * 1.6, 0]], 0.012, { radial: 5 }), m.sinew, null, s);
        const g = B.sac({ r: [r, r * 1.5, r], c: [x, y, 0], lobes: [[2.0, i, 0.15, 0.5]], pinch: [[0.85, 0.3]], seed: i });
        const fdv = fluidDv(i % 2 ? 'broth' : 'gel', { uMode: 2, uSep: 0.9, uFlow: 0.25, uSeed: i * 3, uAlpha: 0.9 });
        dvs.push(fdv);
        mesh(g, m.fluid, fdv, s, 7);
        const skin = B.sac({ r: [r * 1.06, r * 1.56, r * 1.06], c: [x, y, 0], lobes: [[2.0, i, 0.15, 0.5]], pinch: [[0.85, 0.3]], seed: i });
        two(skin, 'membB', 'membF', membDv({ uAlpha: 0.3, uInner: 0.1, uSeed: i, uTint: col(0.7, 0.66, 0.55) }), s);
      }
    }),
    cell('coral (bone+GROW) growing, in a flask of bloom', [0.9, 0.9, -1.1], [0, 0.45, 0], (s, up) => {
      floor(s);
      const gdv = dvLit({ uGrow: 1 });
      const c1 = mesh(B.coral({ h: 0.7, depth: 4, branch: 3, r: 0.022, seed: 3 }), m.mv('bone', 'GROW'), gdv, s); c1.position.set(-0.3, 0, 0);
      const v = B.vessel({ profile: [[0, 0], [0.13, 0.005], [0.17, 0.06], [0.18, 0.42], [0.12, 0.5], [0.06, 0.56], [0.055, 0.62]], wall: 0.012 });
      const g = new THREE.Group(); g.position.set(0.32, 0, 0); s.add(g);
      mesh(v.fluid, m.fluid, fluidDv('bloom', { uLevel: 0.8, uSep: 0.7, uFlow: 0.15 }), g, 7);
      const c2 = mesh(B.coral({ h: 0.38, depth: 3, r: 0.01, seed: 8 }), m.mv('bone', 'GROW'), dvLit({ uGrow: 1 }), g); c2.position.y = 0.02;
      two(v.glass, 'glassB', 'glassF', glassDv(), g); mesh(v.cap, m.chitin, null, g);
      up((t) => { gdv.uGrow = 0.25 + 0.75 * ((t * 0.3) % 1); });
    }),
    cell('nerves: tendrils (sinew+SWAY), filaments (glow)', [1.2, 1.3, -1.6], [0, 1.0, 0], (s, up) => {
      floor(s);
      const tips = [];
      for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; tips.push([Math.cos(a) * 0.8, 0.4 + 0.5 * Math.sin(i * 1.7), Math.sin(a) * 0.8]); }
      const dv = dvLit({ uPh: 0, uSw: 0.05 });
      mesh(B.tendrilBundle([0, 2.1, 0], tips, { r0: 0.03, r1: 0.005, curl: 0.3 }), m.mv('sinew', 'SWAY'), dv, s);
      const fp = [];
      for (let i = 0; i < 14; i++) { const a = i / 14 * TAU; fp.push([[0, 2.05, 0], [Math.cos(a) * 0.3, 1.6, Math.sin(a) * 0.3], [Math.cos(a) * 0.55, 1.0 + 0.2 * Math.sin(i), Math.sin(a) * 0.55]]); }
      mesh(B.filaments(fp, { w: 0.006 }), m.filament, { uColor: col(0.6, 1, 0.75), uI: 0.8 }, s, 10);
      const kn = B.gland({ r: 0.14, seed: 2, lobes: 7 }); const g = new THREE.Group(); g.position.y = 1.95; g.scale.y = -1; s.add(g); mesh(kn.bulb, m.flesh, null, g);
      up((t) => { dv.uPh = t * 1.4; });
    }),
  ] }),
  glass: () => ({ cols: 3, cells: [
    cell('vessels: blood parting, ichor, serum', [0.75, 0.62, -0.95], [0, 0.3, 0], (s, up) => {
      floor(s);
      const prof = [[0, 0], [0.07, 0.003], [0.09, 0.04], [0.095, 0.3], [0.07, 0.36], [0.035, 0.41], [0.03, 0.47]];
      const kinds = [['blood', { uLevel: 0.75, uSep: 0.9, uFlow: 0.2 }], ['ichor', { uLevel: 0.6, uSep: 0.4, uFlow: 0.3 }], ['serum', { uLevel: 0.85, uSep: 0.6 }]];
      kinds.forEach(([k, o], i) => {
        const v = B.vessel({ profile: prof }), g = new THREE.Group(); g.position.set((i - 1) * 0.26, 0, 0); s.add(g);
        mesh(v.fluid, m.fluid, fluidDv(k, o), g, 7); two(v.glass, 'glassB', 'glassF', glassDv(), g); mesh(v.cap, m.chitin, null, g);
      });
      mesh(B.spar([-0.45, 0.02, 0.14], [0.45, 0.02, 0.14], { r: 0.018 }), m.bone, null, s);
    }),
    cell('orrery rings (fluid mode 1), haem bowl (mode 2)', [1.9, 1.7, -2.2], [0, 1.4, 0], (s, up) => {
      floor(s);
      const rings = [], rdv = fluidDv('blood', { uMode: 1, uSep: 0.85, uFlow: 0.5, uAlpha: 0.85, uI: 0.12 });
      const geo = B.ringTube(1, 0.05);
      [[0.78, 0.35, 0.3], [0.98, 1.5, 1.1], [1.18, 0.95, 2.2]].forEach(([sc, ax, az], i) => {
        const p = new THREE.Group(); p.position.y = 1.45; p.rotation.set(ax, az, 0); s.add(p);
        const r = mesh(geo, m.fluid, rdv, p, 7); r.scale.setScalar(sc); rings.push([r, [0.5, -1.1, 1.8][i]]);
      });
      const bowl = mesh(B.sac({ r: [0.17, 0.2, 0.17], c: [0, 1.45, 0], pinch: [[0.3, 0.2], [0.7, 0.2]] }), m.fluid, fluidDv('haem', { uMode: 2, uSep: 0.8, uFlow: 0.3, uAlpha: 0.92, uI: 0.15 }), s, 7);
      mesh(B.spar([0, 0, 0.7], [0, 2.5, 0.6], { r: 0.05 }), m.bone, null, s);
      mesh(B.sweep([[0, 2.45, 0.6], [0, 2.3, 0.2], [0, 1.66, 0]], 0.03, { cap: true }), m.bone, null, s);
      up((t) => { for (const [r, w] of rings) r.rotation.y = t * w; bowl.scale.setScalar(1 + 0.03 * Math.sin(t * 7.5)); });
    }),
    cell('lamps: bulb (glass), core, cage (bone)', [0.75, 1.5, -1.0], [0, 1.35, 0], (s) => {
      floor(s);
      for (const [x, stalk, y] of [[-0.22, 0, 1.6], [0.25, 0.35, 1.0]]) {
        const l = B.lamp({ r: 0.11, stalk }), g = new THREE.Group(); g.position.set(x, y, 0); s.add(g);
        const core = mesh(l.core, m.fluid, fluidDv('lumen', { uMode: 2, uSep: 0.8, uAlpha: 0.95, uI: 0.9 }), g, 7);
        two(l.bulb, 'glassB', 'glassF', glassDv({ uTint: col(0.1, 0.3, 0.2), uAlpha: 0.1, uEtch: 0 }), g); mesh(l.cage, m.bone, null, g);
        const h = mesh(new THREE.PlaneGeometry(0.9, 0.9), m.glowSoft, { uColor: col(0.45, 1, 0.6), uI: 0.35 }, g, 10); h.lookAt(0.75 - x, 1.5 - y, -1);
        void core;
      }
      mesh(B.sweep([[-0.22, 1.75, 0], [-0.2, 2.2, 0.02], [-0.22, 2.8, 0]], 0.012, { radial: 5 }), m.sinew, null, s);
    }),
    cell('a column of sap (bubbles rising), cables in', [1.4, 1.5, -1.8], [0, 1.1, 0], (s) => {
      floor(s);
      const v = B.vessel({ profile: [[0, 0], [0.3, 0.01], [0.34, 0.1], [0.34, 1.85], [0.28, 2.0], [0.13, 2.1], [0.12, 2.25]], wall: 0.02 });
      mesh(v.fluid, m.fluid, fluidDv('sap', { uLevel: 0.82, uSep: 0.5, uFlow: 0.35, uBub: 1.0, uI: 0.35 }), s, 7);
      two(v.glass, 'glassB', 'glassF', glassDv(), s); mesh(v.cap, m.chitin, null, s);
      mesh(B.ribCage({ h: 2.2, w: 0.82, d: 0.82, n: 6, open: 0.0, r0: 0.03, r1: 0.02, spine: false, flare: 0, seed: 9 }), m.chitin, null, s);
      for (const sx of [-1, 1]) {
        const path = [[sx * 1.4, 2.6, 0.3], [sx * 0.8, 2.4, 0.1], [sx * 0.2, 2.3, 0.0], [sx * 0.08, 2.18, 0]];
        mesh(B.cable(path, { r: 0.035, strands: 3 }), m.sinew, null, s);
        mesh(B.sweep(path, 0.016, { aT: 'metres', radial: 6 }), m.vein, { uColor: col(1, 0.62, 0.15), uI: 0.6, uSpeed: 0.6, uSpacing: 0.7, uWidth: 0.25, uAmp: 0.45, uFront: -10, uFrontW: 0.5, uFrontI: 0 }, s, 10);
      }
    }),
    cell('a rack of haem flasks', [0.9, 0.7, -1.1], [0, 0.32, 0], (s) => {
      floor(s);
      for (let i = 0; i < 5; i++) {
        const v = B.vessel({ profile: [[0, 0], [0.04, 0.0], [0.05, 0.02], [0.05, 0.3], [0.035, 0.34], [0.03, 0.38]] }), g = new THREE.Group(); g.position.set((i - 2) * 0.14, 0.06, 0); s.add(g);
        mesh(v.fluid, m.fluid, fluidDv(i === 3 ? 'plasma' : 'haem', { uLevel: 0.35 + 0.13 * i, uSep: 0.3, uSeed: i }), g, 7); two(v.glass, 'glassB', 'glassF', glassDv(), g); mesh(v.cap, m.chitin, null, g);
      }
      mesh(B.mergeX([B.spar([-0.4, 0.05, 0.06], [0.4, 0.05, 0.06], { r: 0.02 }), B.spar([-0.4, 0.05, -0.06], [0.4, 0.05, -0.06], { r: 0.02 }), B.spar([-0.4, 0.3, 0.07], [0.4, 0.3, 0.07], { r: 0.012 })]), m.bone, null, s);
    }),
    cell('the Lumen Gland (gland) and a resin cocoon', [1.0, 1.3, -1.4], [0, 1.0, 0], (s) => {
      floor(s);
      mesh(new THREE.SphereGeometry(0.25, 24, 16).translate(-0.35, 1.4, 0), m.gland, { uFlow: 0.6, uI: 1 }, s, 7);
      two(new THREE.SphereGeometry(0.27, 24, 16).translate(-0.35, 1.4, 0), 'membB', 'membF', membDv({ uAlpha: 0.35, uInner: 0 }), s);
      const res = B.latheX([[0, 0], [0.28, 0.02], [0.33, 0.3], [0.34, 0.8], [0.28, 1.1], [0.14, 1.25], [0, 1.28]], { seg: 24 });
      const g = new THREE.Group(); g.position.set(0.35, 0, 0); s.add(g);
      const rdv = { uLL: LL, uFace: new THREE.Vector4(0, 0, 0, 0), uHole: new THREE.Vector3(0.1, 0.1, 0.1), uGrow: 0.7, uSeed: 2, uI: 1, uVeinC: col(0.8, 1, 0.85) };
      mesh(res, m.resinB, rdv, g, 8); mesh(res, m.resinF, rdv, g, 9);
    }),
  ] }),
  light: () => ({ cols: 3, cells: [
    cell('cable: strands (sinew), sheath (memb), vein core', [1.2, 1.2, -1.6], [0, 1.0, 0], (s, up) => {
      floor(s);
      const path = [[-1.4, 1.8, 0.2], [-0.5, 1.1, 0], [0.4, 1.2, -0.1], [1.3, 0.5, 0.2]];
      const c = B.cable(path, { r: 0.05, strands: 4, sheath: 0.35 });
      mesh(c.strands, m.sinew, null, s);
      const vdv = { uColor: col(0.75, 1, 0.85), uI: 0.7, uSpeed: 0.8, uSpacing: 0.6, uWidth: 0.3, uAmp: 0.45, uFront: 0, uFrontW: 0.4, uFrontI: 0.6 };
      mesh(B.sweep(path, 0.02, { aT: 'metres', radial: 6, segs: 20 }), m.vein, vdv, s, 10);
      two(c.sheath, 'membB', 'membF', membDv({ uAlpha: 0.28, uInner: 0.05, uVein: 0.3, uTint: col(0.6, 0.7, 0.65) }), s);
      up((t) => { vdv.uFront = (t * 1.2) % 4; });
    }),
    cell('conduits: cores in cartilage sheaths (memb), heat (flesh)', [1.5, 1.1, -2.0], [0, 0.7, 0], (s) => {
      floor(s);
      const types = ['haem', 'ichor', 'sap', 'heat'];
      types.forEach((ty, i) => {
        const y = 0.25 + i * 0.32, path = [[-1.6, y, 0.6], [-0.5, y + 0.05, 0.3], [0.5, y - 0.03, 0.25], [1.6, y + 0.04, 0.5]];
        const sheath = B.ribTube(path, 0.1, { ribs: 5, ribAmp: 0.12 });
        if (ty === 'heat') mesh(sheath, m.flesh, null, s);
        else two(sheath, 'membB', 'membF', membDv({ uTint: col(0.62, 0.66, 0.68), uAlpha: 0.3, uVein: 0.2, uInner: 0, uVeinC: col(0.5, 0.55, 0.6) }), s);
        mesh(B.sweep(path, 0.04, { aT: 'metres', radial: 6, aK: M.CONDUIT_TYPES.indexOf(ty) }), m.vein, { uI: 0.75, uTyped: 1, uFront: 0.8 + i, uFrontW: 1, uFrontI: 0.7 }, s, 10);
      });
    }),
    cell('a glyph ring (bone band), a floor ring', [1.6, 1.3, -1.9], [0, 0.6, 0], (s) => {
      floor(s);
      mesh(B.sweep(B.pathArc([0, 0.9, 0], 1.0, 0, TAU, 48), 0.05, { closed: true, profile: B.FLAT(0.45), radial: 8 }), m.bone, null, s);
      mesh(B.sweep(B.pathArc([0, 1.25, 0], 1.0, 0, TAU, 48), 0.05, { closed: true, profile: B.FLAT(0.45), radial: 8 }), m.bone, null, s);
      const dv = M.setWord({ uColor: GLOWC, uI: 0.9, uScroll: 0, uCells: 24, uTw: 0.15, uSeed: 3 }, glyphWord('Morauveth-Ulm').concat(glyphLine('stutter', [58])));
      mesh(B.glyphBand(1.0, 0.3, { cells: 24 }).translate(0, 1.075, 0), m.glyph, dv, s, 10);
      mesh(B.glyphBand(1.6, 0.4, { cells: 30, flat: true }).translate(0, 0.01, 0), m.glyph, { uColor: GLOWC, uI: 0.7, uScroll: 0, uCells: 30, uTw: 0.12, uSeed: 9, uWordN: 0 }, s, 10);
    }),
    cell('a lintel of glyph plaques: a word and two numbers', [0.2, 1.3, -1.5], [0, 1.25, 0], (s) => {
      floor(s);
      const toks = glyphLine('stutter', [58, -7]), n = toks.length, q = new THREE.PlaneGeometry(0.2, 0.2);
      const inst = new THREE.InstancedMesh(q, m.glyph, n); inst.userData.dv = { uColor: GLOWC, uI: 1, uScroll: 0, uCells: 1, uTw: 0, uSeed: 0, uWordN: 0 }; inst.onBeforeRender = M.APPLY; inst.renderOrder = 10; s.add(inst);
      const mm = new THREE.Matrix4(), c = new THREE.Color();
      toks.forEach((tk, i) => { inst.setMatrixAt(i, mm.makeTranslation((i - (n - 1) / 2) * 0.21, 1.25, 0)); inst.setColorAt(i, c.setRGB(tk / 255, 1, 0)); });
      mesh(B.mergeX([B.spar([-1.0, 1.43, 0.02], [1.0, 1.43, 0.02], { r: 0.035 }), B.spar([-1.0, 1.07, 0.02], [1.0, 1.07, 0.02], { r: 0.035 }), B.spar([-1.0, 0, 0.02], [-1.0, 1.5, 0.02], { r: 0.05 }), B.spar([1.0, 0, 0.02], [1.0, 1.5, 0.02], { r: 0.05 })]), m.bone, null, s);
      mesh(B.uvm(new THREE.PlaneGeometry(2.0, 0.36), 2, 0.36).translate(0, 1.25, 0.03), m.chitin, null, s);
    }),
    cell('a horn breathing haze (glow haze), a corona', [1.1, 1.1, -1.6], [0, 1.0, 0], (s, up) => {
      floor(s);
      mesh(B.horn([[0, 0.2, 0.3], [0, 0.7, 0.15], [0, 1.1, -0.2], [0, 1.25, -0.5]], { r0: 0.05, r1: 0.26, flare: 3 }), m.bone, null, s);
      const hz = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), m.haze, 12); hz.userData.dv = { uColor: col(0.85, 0.75, 1.0), uI: 0.12 }; hz.onBeforeRender = M.APPLY; hz.renderOrder = 16; s.add(hz);
      const cor = mesh(new THREE.PlaneGeometry(1.6, 1.6), m.corona, { uColor: col(0.45, 1.0, 0.6), uI: 0.35 }, s, 10); cor.position.set(0, 1.3, 0.6);
      const mm = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), sc = new THREE.Vector3(), c = new THREE.Color(), e = new THREE.Euler();
      up((t) => {
        for (let i = 0; i < 12; i++) {
          const f = ((t * 0.12 + i / 12) % 1); p.set(Math.sin(i * 2.3) * 0.15 * f, 1.25 + f * 0.9, -0.55 - f * 0.6);
          e.set(0, 0, i); q.setFromEuler(e); sc.setScalar(0.3 + f * 0.9); hz.setMatrixAt(i, mm.compose(p, q, sc)); hz.setColorAt(i, c.setScalar(Math.sin(f * Math.PI)));
        }
        hz.instanceMatrix.needsUpdate = true; hz.instanceColor.needsUpdate = true; cor.lookAt(1.1, 1.1, -1.6);
      });
    }),
    cell('the crowd: stand-in boxes (garments, faces 0-3)', [0.0, 1.35, -2.4], [0, 0.95, 0], (s) => {
      floor(s);
      const box = new THREE.BoxGeometry(1, 1, 1);
      const figs = 4, crowd = new THREE.InstancedMesh(box, m.crowd, figs * 16), sp = 0.017;
      const iC0 = new Float32Array(figs * 16 * 3), iC1 = new Float32Array(figs * 16 * 3), iP = new Float32Array(figs * 16 * 4);
      const SK = [0.86, 0.66, 0.55], HAIR = [[0.15, 0.08, 0.05], [0.55, 0.35, 0.2], [0.08, 0.06, 0.06], [0.75, 0.6, 0.35]];
      const TOP = [[0.3, 0.35, 0.5], [0.55, 0.2, 0.2], [0.35, 0.45, 0.3], [0.5, 0.45, 0.35]], BOT = [[0.2, 0.2, 0.25], [0.3, 0.25, 0.2], [0.25, 0.22, 0.3], [0.35, 0.3, 0.25]];
      const boxes = [['head', 0, 28, 0, 8, 8, 8, 'skin'], ['hair', 0, 30.6, 0.3, 8.6, 3.2, 8.6, 'hair'], ['chest', 0, 21, 0, 7.6, 6, 3.8, 'top'], ['waist', 0, 17, 0, 6.9, 2, 3.5, 'top'], ['hips', 0, 14, 0.2, 7.9, 4, 4.3, 'bot'],
        ['uaL', -5.3, 21.5, 0, 3, 6, 4, 'top'], ['uaR', 5.3, 21.5, 0, 3, 6, 4, 'top'], ['faL', -5.3, 15.5, 0, 2.8, 6, 3.8, 'skin'], ['faR', 5.3, 15.5, 0, 2.8, 6, 3.8, 'skin'],
        ['ulL', -2.2, 9, 0, 4, 6, 4, 'bot'], ['ulR', 2.2, 9, 0, 4, 6, 4, 'bot'], ['llL', -2.2, 3, 0, 3.5, 6, 3.5, 'bot'], ['llR', 2.2, 3, 0, 3.5, 6, 3.5, 'bot'],
        ['ftL', -2.2, 0.6, -0.8, 3.5, 1.2, 5.3, 'shoe'], ['ftR', 2.2, 0.6, -0.8, 3.5, 1.2, 5.3, 'shoe'], ['bh', 0, 26, 4.4, 8.2, 9, 1.6, 'hair']];
      const mm = new THREE.Matrix4();
      for (let f = 0; f < figs; f++) boxes.forEach((b, k) => {
        const i = f * 16 + k, x = (f - 1.5) * 0.62;
        crowd.setMatrixAt(i, mm.compose(new THREE.Vector3(x + b[1] * sp, b[2] * sp, b[3] * sp), new THREE.Quaternion(), new THREE.Vector3(b[4] * sp, b[5] * sp, b[6] * sp)));
        const c = b[7] === 'skin' ? SK : b[7] === 'hair' ? HAIR[f] : b[7] === 'top' ? TOP[f] : b[7] === 'bot' ? BOT[f] : [0.12, 0.1, 0.09];
        iC0.set(c, i * 3); iC1.set(c, i * 3); iP.set([0, b[0] === 'head' ? f : -1, 0.0, 0.55], i * 4);
      });
      box.setAttribute('iC0', new THREE.InstancedBufferAttribute(iC0, 3)); box.setAttribute('iC1', new THREE.InstancedBufferAttribute(iC1, 3)); box.setAttribute('iP', new THREE.InstancedBufferAttribute(iP, 4));
      crowd.userData.dv = {}; crowd.onBeforeRender = M.APPLY; s.add(crowd);
    }),
  ] }),
  seats: () => ({ cols: 4, cells: ['throne', 'couch', 'deep', 'seatN', 'bench', 'bed', 'trough', 'capsule'].map((ty) => cell(ty === 'capsule' ? 'capsule: an opaque car, hatch slid open' : 'seatGeo ' + ty,
    ty === 'bench' ? [1.6, 1.3, -1.9] : ty === 'capsule' ? [3.0, 2.1, -2.0] : [1.4, 1.3, -1.7], [0, ty === 'capsule' ? 0.75 : 0.6, 0], (s, up) => {
      floor(s);
      if (ty === 'capsule') {
        const c = B.capsule({}), d = c.dims, g = new THREE.Group(); g.rotation.y = -0.5; s.add(g);
        mesh(c.shell, m.chitin, null, g); mesh(c.pad, m.flesh, null, g); mesh(c.frame, m.bone, null, g);
        const hg = new THREE.Group(); hg.position.set(...d.axis); g.add(hg);
        mesh(c.hatch, m.chitin, null, hg);
        up((t) => { hg.rotation.z = d.slide * (0.5 + 0.5 * Math.sin(t)); });
        return;
      }
      const sg = B.seatGeo(ty, {});
      mesh(sg.frame, m.bone, null, s); mesh(sg.pad, m.flesh, null, s);
      if (sg.back) { const b = mesh(sg.back, m.bone, null, s); b.position.set(...sg.hinge); b.rotation.x = 0.45; }
    }, 40)) }),
  hall: () => ({ cols: 1, cells: [cell('a hall: lung, orrery, flasks, conduits, glyph ring, lamps', [0.2, 1.65, -4.6], [0.3, 1.45, 1.4], hallBuild([0.2, 1.65, -4.6]), 50)] }),
  hall2: () => ({ cols: 2, cells: [
    cell('the hall from the side: the lung, its cage, the orrery beyond', [-4.2, 1.5, -0.6], [-1.2, 1.4, 2.4], hallBuild([-4.2, 1.5, -0.6]), 50),
    cell('close: the orrery couch, flasks, the floor ring', [1.9, 1.2, -1.4], [0.9, 1.0, 2.0], hallBuild([1.9, 1.2, -1.4]), 50),
  ] }),
  mats: () => ({ cols: 4, cells: ['chitin', 'bone', 'flesh', 'metal', 'sinew', 'cart', 'resin', 'memb'].map((nm) => cell('material: ' + nm, [0.05, 1.05, -1.75], [0.05, 0.68, 0.2], (s, up) => {
    floor(s);
    const blob = B.sac({ r: [0.26, 0.3, 0.26], c: [-0.48, 0.55, 0.1], lobes: [[1.2, 0.5, 0.18, 0.7], [2.2, 2.5, 0.14, 0.6]], pinch: [[0.5, 0.15]], seed: 11 });
    const tube = B.ribTube([[-0.05, 0.05, 0.25], [0.08, 0.6, 0.05], [0.18, 1.05, 0.2], [0.02, 1.45, 0.35]], 0.085, { ribs: 6 });
    const vert = B.vertebralArch([[0.55, 0.0, 0.3], [0.6, 1.0, 0.35]], { pitch: 0.15, scale: () => 1.1 });
    if (nm === 'memb') { const dv = membDv({ uInner: 0.4 }); two(blob, 'membB', 'membF', dv, s); two(tube, 'membB', 'membF', dv, s); mesh(vert, m.bone, null, s); return; }
    mesh(blob, m[nm], null, s); mesh(tube, m[nm], null, s); mesh(vert, m[nm], null, s);
  }, 40)) }),
};

let live = [];
export function sheet(name, t, W, H) {
  for (const c of live) c.scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); });
  shaderErrs.length = 0;
  const [nm0, opt] = name.split('@');
  if (U.uTone) U.uTone.value = opt === 'mono' ? 1 : opt === 'half' ? 0.5 : 0;
  if (U.uSheen) U.uSheen.value = opt === 'cheap' ? 0 : 1;
  const def = SHEETS[nm0]();
  live = def.cells;
  setLamps(nm0.startsWith('hall') ? [[-0.9, 2.3, 0.8, 1, 0.7, 1, 0.8], [2.2, 1.9, 1.0, 1, 0.7, 1, 0.8], [0.6, 3.3, 2.6, 0.8, 1.0, 0.55, 0.3], [-2.4, 1.3, 3.4, 1, 1.0, 0.5, 0.4], [2.6, 0.9, 2.6, 0.6, 1.0, 0.7, 0.35]] : LAMPS);
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  U.uTime.value = t;
  const n = def.cells.length, cols = def.cols, rows = Math.ceil(n / cols), cw = Math.floor(W / cols), ch = Math.floor(H / rows);
  U.uPx.value = ch / 2 / Math.tan(21 * Math.PI / 180);
  renderer.setScissorTest(true);
  renderer.setClearColor(0x020403, 1);
  renderer.setViewport(0, 0, W, H); renderer.setScissor(0, 0, W, H); renderer.clear();
  lab.innerHTML = '';
  let tris = 0, calls = 0;
  def.cells.forEach((c, i) => {
    c.update(t);
    const x = (i % cols) * cw, yTop = Math.floor(i / cols) * ch, y = H - yTop - ch;
    renderer.setViewport(x, y, cw, ch); renderer.setScissor(x, y, cw, ch); renderer.clear();
    c.camera.aspect = cw / ch; c.camera.updateProjectionMatrix();
    renderer.render(c.scene, c.camera);
    tris += renderer.info.render.triangles; calls += renderer.info.render.calls;
    const d = document.createElement('div'); d.textContent = c.label; d.style.left = (x + 4) + 'px'; d.style.top = (yTop + 4) + 'px'; lab.appendChild(d);
  });
  renderer.setScissorTest(false);
  const gl = renderer.getContext();
  return { cells: n, programs: renderer.info.programs.length, shaderErrs: shaderErrs.slice(0, 6), glError: gl.getError(), tris, calls };
}

// WP-10b A: the time a frame of a sheet takes to draw (n frames, the GPU finished after each), and the programs made
export function perf(name, n, W, H) {
  sheet(name, 1.0, W, H);
  const gl = renderer.getContext(), def = live, cols = name.startsWith('hall') && !name.startsWith('hall2') ? 1 : (name.startsWith('hall2') ? 2 : (name.startsWith('seats') || name.startsWith('mats') ? 4 : 3));
  const rows = Math.ceil(def.length / cols), cw = Math.floor(W / cols), ch = Math.floor(H / rows);
  const draw = () => { renderer.setScissorTest(true); def.forEach((c, i) => { const x = (i % cols) * cw, y = H - Math.floor(i / cols) * ch - ch; renderer.setViewport(x, y, cw, ch); renderer.setScissor(x, y, cw, ch); renderer.clear(); renderer.render(c.scene, c.camera); }); renderer.setScissorTest(false); };
  const px = new Uint8Array(4), sync = () => gl.readPixels(Math.floor(W / 2), Math.floor(H / 2), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  draw(); sync();
  const ts = [];
  for (let i = 0; i < n; i++) { const t0 = performance.now(); draw(); sync(); ts.push(performance.now() - t0); }
  ts.sort((a, b) => a - b);
  return { min: +ts[0].toFixed(1), med: +ts[Math.floor(n / 2)].toFixed(1), programs: renderer.info.programs.length };
}
