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
const dvLit = (o = {}) => Object.assign({ uLL: LL, uGlowC: GLOWC, uGlowI: 0.35 }, o);
function mesh(geo, mat, dv, parent, ro) {
  const x = new THREE.Mesh(geo, mat);
  x.userData.dv = dv || dvLit(); x.onBeforeRender = M.APPLY; if (ro !== undefined) x.renderOrder = ro; parent.add(x); return x;
}
const matOf = (n) => (n.includes('+') ? m.mv(n.split('+')[0], n.split('+').slice(1).join('+')) : m[n]);
const two = (geo, nameB, nameF, dv, parent) => { mesh(geo, matOf(nameB), dv, parent, 8); return mesh(geo, matOf(nameF), dv, parent, 9); };
const fluidDv = (k, o = {}) => { const f = M.FLUIDS[k]; return Object.assign({ uLL: LL, uC0: col(...f[0]), uC1: col(...f[1]), uC2: col(...f[2]), uI: f[3], uLevel: 1, uSep: 0.5, uFlow: 0.3, uBub: 0.6, uMode: 0, uSeed: 0, uAlpha: 0.8 }, o); };
const membDv = (o = {}) => Object.assign({ uLL: LL, uTint: col(0.62, 0.55, 0.5), uAlpha: 0.55, uVeinC: col(0.45, 0.06, 0.1), uVein: 0.6, uInnerC: col(1, 0.45, 0.3), uInner: 0.35, uSeed: 1, uPh: 0, uAmp: 0.02, uK: 0 }, o);
const glassDv = (o = {}) => Object.assign({ uLL: LL, uTint: col(0.05, 0.12, 0.09), uAlpha: 0.12, uMistC: col(1, 0.6, 0.2), uMist: 0 }, o);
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

const SHEETS = {};
// ------------------------------------------------------------------------------------------------- the verifier's sheets

const AZ = [0, Math.PI / 2, Math.PI, Math.PI * 1.5];
const around4 = (label, target, dist, el, build) => AZ.map((a, i) => cell(label + ' az' + Math.round(a * 180 / Math.PI), [target[0] + Math.sin(a) * dist, target[1] + el, target[2] - Math.cos(a) * dist], target, build));
const SHEETS2 = {
  // the transit car at its defaults with its own seat, a woman (1.67 m) seated upright on it (poses.js 'loom', the seat's origin)
  car: () => ({ cols: 4, cells: [
    ...around4('capsule() defaults, seated envelope 1.67 m', [0, 0.7, 0], 3.2, 0.9, (s) => {
      floor(s);
      const c = B.capsule({});
      mesh(c.shell, m.chitin, null, s); mesh(c.hatch, m.chitin, null, s).position.z = 0.5; mesh(c.pad, m.flesh, null, s); mesh(c.rim, m.bone, null, s);
      // the seated figure's envelope (measured in Node from person.js + poses.js 'loom' for a 1.67 m woman: crown 1.206 m above
      // the seat, 0.96 m deep): a grey garment-coloured block from the seat to the crown, its head the top 0.42 m
      const env = new THREE.Mesh(new THREE.BoxGeometry(0.44, 1.206 - 0.42, 0.34), new THREE.MeshBasicMaterial({ color: 0x6a6f78 }));
      env.position.set(0, B.SEAT_DEFS.capsule.h + (1.206 - 0.42) / 2, 0.02); s.add(env);
      const head = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.42, 0.3), new THREE.MeshBasicMaterial({ color: 0x8a8f98 }));
      head.position.set(0, B.SEAT_DEFS.capsule.h + 1.206 - 0.21, 0.02); s.add(head);
    }),
  ] }),
  // parts from four sides: a ribcage, the couch seat (its back), plates, a horn
  sides: () => ({ cols: 4, cells: [
    ...around4('ribCage', [0, 0.95, 0], 3.0, 0.6, (s) => { floor(s); mesh(B.ribCage({ h: 1.8, w: 1.15, d: 0.9, n: 7, open: 0.8, seed: 3 }), m.bone, null, s); }),
    ...around4('couch: frame bone, pad flesh, back ?', [0, 0.6, 0], 2.2, 0.6, (s) => {
      floor(s);
      const c = B.seatGeo('couch', {}); mesh(c.frame, m.bone, null, s); mesh(c.pad, m.flesh, null, s);
      const bk = mesh(c.back, m.bone, null, s); bk.position.set(...c.hinge);
    }),
    ...around4('horn + iris blades', [0, 0.6, 0], 2.4, 0.4, (s) => {
      floor(s);
      mesh(B.horn([[0, 0, 0], [0, 0.4, -0.1], [0, 0.7, -0.6]], { r0: 0.04, r1: 0.25 }), m.bone, null, s);
      const ir = B.iris({ R: 0.5 }), bl = new THREE.InstancedMesh(ir.blade, m.chitin, 9), mm = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
      for (let i = 0; i < 9; i++) { e.set(Math.PI / 2, 0, 0); mm.makeRotationX(Math.PI / 2).premultiply(new THREE.Matrix4().makeTranslation(1.1, 0.6, 0)).multiply(new THREE.Matrix4().makeRotationY(i / 9 * TAU + 0.4)); bl.setMatrixAt(i, mm); }
      bl.userData.dv = dvLit(); bl.onBeforeRender = M.APPLY; s.add(bl);
      const rg = mesh(ir.ring, m.bone, null, s); rg.rotation.x = Math.PI / 2; rg.position.set(1.1, 0.6, 0);
    }),
  ] }),
};
Object.assign(SHEETS, SHEETS2);
// a lamp given a junk strength (NaN, as a tile's missing value read without a guard): stepLamp keeps it, and every lit,
// glass, membrane and fluid fragment of the frame goes with it - left: the lamps as given, right: slot 5 fed NaN once
SHEETS.nanlamp = () => ({ cols: 2, cells: ['lamps as given', 'slot 5 fed want = NaN once (stepLamp)'].map((label, i) => cell(label, [1.8, 1.3, -2.0], [0, 0.8, 0], (s, up) => {
  floor(s);
  mesh(B.ribCage({ h: 1.6, w: 1.0, d: 0.8, n: 6, seed: 3 }), m.bone, null, s);
  const v = B.vessel({}); mesh(v.fluid, m.fluid, fluidDv('blood', { uLevel: 0.7 }), s, 7).position.set(0.7, 0, 0);
  up(() => { if (i === 1) M.stepLamp(U, 5, 'junk', 0, 2, 0, NaN); else M.stepLamp(U, 5, null, 0, 0, 0, 0); });
})) });

let live = [];
export function sheet(name, t, W, H) {
  for (const c of live) c.scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); });
  shaderErrs.length = 0;
  const def = SHEETS[name]();
  live = def.cells;
  setLamps(name === 'hall' ? [[-0.9, 2.3, 0.8, 1, 0.7, 1, 0.8], [2.2, 1.9, 1.0, 1, 0.7, 1, 0.8], [0.6, 3.3, 2.6, 0.8, 1.0, 0.55, 0.3], [-2.4, 1.3, 3.4, 1, 1.0, 0.5, 0.4], [2.6, 0.9, 2.6, 0.6, 1.0, 0.7, 0.35]] : LAMPS);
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
