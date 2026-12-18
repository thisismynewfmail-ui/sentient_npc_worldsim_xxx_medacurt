// WP-10 repair scratch page: the transit car (biomech.capsule) with captives seated in it, in a dark hall (never in the
// repository). Cells: closed, open with a woman, open with the tallest, and front cut-aways at three heights.
import * as THREE from 'three';
import * as B from '/js/hollow/biomech.js';
import * as M from '/js/hollow/bmat.js';
import { HumanModel } from '/js/person.js';
import { setReg } from '/js/reg.js';
let PEOPLE = null;
export function setPeople(pp) { PEOPLE = pp; setReg({ clothes: pp.clothes, items: {} }); }

const canvas = document.getElementById('g'), lab = document.getElementById('lab');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.autoClear = false;
renderer.debug.checkShaderErrors = true;
const shaderErrs = [];
renderer.debug.onShaderError = (gl, program, vs, fs) => shaderErrs.push([gl.getProgramInfoLog(program), gl.getShaderInfoLog(vs), gl.getShaderInfoLog(fs)].filter(Boolean).join(' | ').slice(0, 500));
const U = M.makeUniforms(), tex = M.deviceTextures(), m = M.makeMaterials(U, tex);
U.uDaylight.value = 0; U.uMinLight.value = 0.035; U.uFogNear.value = 16; U.uFogFar.value = 60; U.uHaze.value = 0.01;
U.uFogColor.value.setRGB(0.012, 0.022, 0.018); U.uAmbColor.value.setRGB(0.08, 0.1, 0.12); U.uSunColor.value.setRGB(0, 0, 0);
const LL = new THREE.Vector3(0, 0.5, 1), GLOWC = B.hexCol('#5dff8a');
const LAMPS = [[2.2, 2.6, -1.2, 0.95, 0.75, 1, 0.82], [-2.0, 1.6, 1.4, 0.6, 1.0, 0.62, 0.3], [0.6, 3.0, 2.2, 0.55, 0.7, 0.95, 1.0]];
function setLamps(list) { for (let k = 0; k < 8; k++) for (let i = 0; i < 6; i++) { const l = list[i]; if (l) M.stepLamp(U, i, 'L' + i, l[0], l[1], l[2], l[3], new THREE.Color(l[4], l[5], l[6])); else M.stepLamp(U, i, null, 0, 0, 0, 0); } }
const dvLit = (o = {}) => Object.assign({ uLL: LL, uGlowC: GLOWC, uGlowI: 0.35 }, o);
function mesh(geo, mat, dv, parent) { const x = new THREE.Mesh(geo, mat); x.userData.dv = dv || dvLit(); x.onBeforeRender = M.APPLY; parent.add(x); return x; }
const floor = (s, r = 6) => mesh(B.uvm(new THREE.CircleGeometry(r, 48), r * 2, r * 2).rotateX(-Math.PI / 2), m.metal, dvLit(), s);
// a geometry's triangles whose middles lie past z (keep > zc): the front cut away
function cutZ(g, zc) {
  const p = g.attributes.position, ix = g.index.array, keep = [];
  for (let t = 0; t < ix.length; t += 3) { const z = (p.getZ(ix[t]) + p.getZ(ix[t + 1]) + p.getZ(ix[t + 2])) / 3; if (z > zc) keep.push(ix[t], ix[t + 1], ix[t + 2]); }
  const h = g.clone(); h.setIndex(keep); return h;
}
function woman(ht, style, k = 0) {
  const base = PEOPLE.women[k % PEOPLE.women.length];
  const w = new HumanModel(Object.assign({}, base, { h: ht, hairstyle: Object.assign({}, base.hairstyle || {}, { style }) }));
  const s = { anim: 'idle', pose: 'hold', hold: { k: 'loom', m: 'work' } };
  for (let i = 0; i < 30; i++) { w.update(1 / 30, s, { worldPos: new THREE.Vector3(), dist: 4 }); w.holdPlace(s.hold, 1 / 30); }
  const j = w.j;
  for (const k of ['spine', 'chest', 'neck', 'head']) j[k].rotation.set(0, 0, 0);
  for (const sd of ['L', 'R']) { j['shoulder' + sd].rotation.set(0.55, 0, sd === 'L' ? -0.12 : 0.12); j['elbow' + sd].rotation.x = 1.15; j['hip' + sd].rotation.x = 2.0; j['knee' + sd].rotation.x = -2.05; j['ankle' + sd].rotation.x = 0.05; }
  w.setLight(0.6);
  return w;
}
function car(s, open, who, cut) {
  const c = B.capsule({}), d = c.dims, g = new THREE.Group();
  s.add(g);
  const sh = cut === undefined ? c.shell : cutZ(c.shell, cut), fr = cut === undefined ? c.frame : cutZ(c.frame, cut), pd = c.pad;
  mesh(sh, m.chitin, null, g); mesh(fr, m.bone, null, g); mesh(pd, m.flesh, dvLit({ uGlowI: 0.1 }), g);
  const hg = new THREE.Group(); hg.position.set(...d.axis); hg.rotation.z = open ? d.slide : 0; g.add(hg);
  mesh(cut === undefined ? c.hatch : cutZ(c.hatch, cut), m.chitin, null, hg);
  if (who) { const w = woman(...who); w.group.position.set(d.seat[0], d.seat[1], d.seat[2]); w.group.updateMatrixWorld(true); g.add(w.group); }
  return { g, d };
}
function cell(label, cam, target, build, fov = 40) {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(fov, 1.5, 0.03, 200);
  camera.position.set(...cam); camera.lookAt(...target);
  build(scene);
  return { label, scene, camera };
}
const SHEETS = {
  car: () => ({ cols: 3, cells: [
    cell('closed: an opaque carrier, hatch shut', [3.0, 1.7, -2.3], [0, 0.85, 0], (s) => { floor(s); car(s, false); }),
    cell('hatch slid open over the roof, 1.67 m seated', [3.1, 1.2, -0.6], [0, 0.8, 0.05], (s) => { floor(s); car(s, true, [1.67, 'braid', 0]); }),
    cell('open, 1.85 m with a top bun', [2.4, 2.2, 1.6], [0, 0.85, 0], (s) => { floor(s); car(s, true, [1.85, 'updo', 1]); }),
    cell('cut-away from the front: 1.50 m', [0, 0.95, -3.0], [0, 0.82, 0], (s) => { floor(s); car(s, false, [1.5, 'braid', 2], -0.3); }),
    cell('cut-away: 1.67 m, two buns', [0, 0.95, -3.0], [0, 0.82, 0], (s) => { floor(s); car(s, false, [1.67, 'space_buns', 3], -0.3); }),
    cell('cut-away: 1.85 m, a top bun', [0, 0.95, -3.0], [0, 0.82, 0], (s) => { floor(s); car(s, false, [1.85, 'updo', 1], -0.3); }),
  ] }),
  seats: () => ({ cols: 3, cells: [
    ...['couch', 'throne', 'deep', 'seatN', 'capsule'].map((ty) => cell('seatGeo ' + ty + (ty === 'couch' ? ': its hinged back, bone and cushion' : ty === 'capsule' ? ': the car\'s low seat' : ''), [1.25, 1.2, -1.6], [0, ty === 'capsule' ? 0.3 : 0.6, 0], (s) => {
      floor(s);
      const g = B.seatGeo(ty, {});
      mesh(g.frame, m.bone, null, s); mesh(g.pad, m.flesh, dvLit({ uGlowI: 0.1 }), s);
      if (g.back) { const h = new THREE.Group(); h.position.set(...g.hinge); h.rotation.x = 0.25; s.add(h); mesh(g.back, m.bone, null, h); mesh(g.backPad, m.flesh, dvLit({ uGlowI: 0.1 }), h); }
    })),
    cell('seatRow couch x3: backs\' cushions with the pads', [2.2, 1.5, -2.2], [0, 0.6, 0], (s) => { floor(s); const r = B.seatRow('couch', 3, 0.8, {}); mesh(r.frame, m.bone, null, s); mesh(r.pad, m.flesh, dvLit({ uGlowI: 0.1 }), s); }),
  ] }),
  big: () => ({ cols: 2, cells: [
    cell('the transit car, closed', [2.6, 1.5, -2.2], [0, 0.85, -0.1], (s) => { floor(s); car(s, false); }, 44),
    cell('the hatch slid open round the roof: she sits upright, knees up', [2.5, 1.15, -0.9], [0, 0.8, 0.1], (s) => { floor(s); car(s, true, [1.72, 'long_waves', 2]); }, 44),
  ] }),
};
export function sheet(name, t, W, H) {
  const sh = SHEETS[name]();
  const cols = sh.cols, rows = Math.ceil(sh.cells.length / cols), cw = Math.floor(W / cols), ch = Math.floor(H / rows);
  for (const c of sh.cells) c.camera.aspect = cw / ch;
  renderer.setPixelRatio(1); renderer.setSize(W, H);
  U.uTime.value = t; U.uPx.value = ch / 2 / Math.tan(20 * Math.PI / 180);
  setLamps(LAMPS);
  renderer.setScissorTest(true); renderer.setClearColor(0x020403, 1);
  renderer.setViewport(0, 0, W, H); renderer.setScissor(0, 0, W, H); renderer.clear();
  lab.innerHTML = '';
  let tris = 0;
  sh.cells.forEach((c, i) => {
    const x = (i % cols) * cw, y = H - (Math.floor(i / cols) + 1) * ch;
    c.camera.aspect = cw / ch; c.camera.updateProjectionMatrix();
    renderer.setViewport(x, y, cw, ch); renderer.setScissor(x, y, cw, ch); renderer.clear();
    renderer.render(c.scene, c.camera); tris += renderer.info.render.triangles;
    const dl = document.createElement('div'); dl.textContent = c.label; dl.style.left = (x + 4) + 'px'; dl.style.top = (H - y - ch + 4) + 'px'; lab.appendChild(dl);
  });
  renderer.setScissorTest(false);
  return { cells: sh.cells.length, programs: renderer.info.programs.length, shaderErrs, glError: renderer.getContext().getError(), tris };
}
