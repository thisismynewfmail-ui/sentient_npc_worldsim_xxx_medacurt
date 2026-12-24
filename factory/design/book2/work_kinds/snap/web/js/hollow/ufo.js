// The harrow-ship (docs/hollow.md "The harrow-ship"): a dark ribbed saucer about nine blocks across - a lens of black
// chitin with three tiers of overlapping hull plates swept up to a dome of dark green glass ribbed with bone, a rim of
// vertebrae turning slowly with a ring of green lights in its joints, ribs under the belly converging on the emitter
// and its iris, mandibles at the prow and a crest of spines astern, four insect legs that unfold to land and
// telescope to meet the ground, a ramp that lowers to unload - and the beam: an open cone of light from the emitter
// down to the ground under the person it lifts, noise drifting up it, ripples running up while it lifts, motes rising,
// a soft pool of light where it meets the ground.
//
// entities.js builds it like any entity (hub.ufoModel(snap) -> makeModel) and calls model.update(dt, snapshot, ctx)
// with the ship placed at its interpolated p and turned to its yaw; hub.update -> update(dt, camera) then does what
// needs the camera and the other people (level of detail, the haze, the beam's aim at the person, the legs' ground)
// and the sounds: a low warbling hum per ship (the nearest three), a rising sweep as a beam opens.
//
// Seen from afar (up to 700 blocks) it still reads: the terrain's own haze is applied to every material (the same
// colour, sun glow and density as the land), the lights never shrink below two pixels, the layered plates are left out
// past 180 m (no depth fighting) and it is kept inside the camera's far plane. Light rule: the lights chase round at
// +/-22 % and the glows swell at most 0.5 Hz - nothing strobes.
import * as THREE from 'three';
import { clamp } from '../util.js';
import { hazeU, hazed, camOf, radialTex, groundBelow, claimOnce, pxScale, columnUniforms, columnMats, glowPoints, ease, TAU, GREEN } from './fx.js';

const DETAIL_R = 180;         // nearer: every plate, rib and spine; farther the outline only
const LEG_R = 260;            // legs drawn this near (or folded away and hidden)
const MOTE_R = 120;
const HUM_R = 160;
const HUMS = 3;
const FAR_DRAW = 1100;        // inside the camera's far plane (1200)
const LIGHTS = 16;
const MOTES = 70;
const BELLY = -1.02;          // the emitter's height under the ship's origin (the rim's plane)
const DEPLOY = new Set(['descend', 'landed', 'unload', 'docked']);
const GROUNDED = new Set(['landed', 'unload', 'docked']);
const LEG_A = [Math.PI / 4, (3 * Math.PI) / 4, (5 * Math.PI) / 4, (7 * Math.PI) / 4];
const FOLD = [-1.62, 2.9], OUT = [-0.62, 0.42];       // thigh and knee angles: folded flat (drawn up into the hull), standing
const num = (v, d = 0) => (Number.isFinite(v) ? v : d);
const toward = (v, t, step) => (v < t ? Math.min(t, v + step) : Math.max(t, v - step));

// the hull's profile (radius, height): the belly, out to the rim, up to the dome's seat
const HULL = [[0.001, -1.02], [0.85, -1.0], [1.6, -0.92], [2.4, -0.74], [3.2, -0.5], [3.85, -0.28], [4.3, -0.1], [4.52, 0.04], [4.48, 0.18],
  [4.05, 0.33], [3.4, 0.54], [2.7, 0.78], [2.1, 0.98], [1.62, 1.06], [0.001, 1.08]];
function profileY(r, top) {
  const pts = top ? HULL.slice(8, 14) : HULL.slice(1, 8);     // top: r falling; under: r rising
  for (let i = 0; i < pts.length - 1; i++) {
    const [r0, y0] = pts[i], [r1, y1] = pts[i + 1];
    if ((r - r0) * (r - r1) <= 0) return y0 + ((y1 - y0) * (r - r0)) / (r1 - r0 || 1);
  }
  return top ? (r > 4 ? 0.18 : 1.06) : (r > 4 ? 0.04 : -1.0);
}

// ------------------------------------------------------------------------------------------------------ geometry
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _one = new THREE.Vector3(1, 1, 1);
const _Y = new THREE.Vector3(0, 1, 0), _Z = new THREE.Vector3(0, 0, 1), _D = new THREE.Vector3(0, -1, 0);
function placed(g, x, y, z, rx = 0, ry = 0, rz = 0) { _e.set(rx, ry, rz); _q.setFromEuler(_e); _m4.compose(_p.set(x, y, z), _q, _one); return g.applyMatrix4(_m4); }
function along(g, axis, from, dir) { _q.setFromUnitVectors(axis, dir); _m4.compose(from, _q, _one); return g.applyMatrix4(_m4); }
// many pieces of one material as one geometry (one draw)
function merge(list, tints = null) {
  let n = 0;
  const parts = list.map((g) => { const ng = g.index ? g.toNonIndexed() : g; if (ng !== g) g.dispose(); n += ng.attributes.position.count; return ng; });
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv = new Float32Array(n * 2), col = tints ? new Float32Array(n * 3) : null;
  let o = 0;
  parts.forEach((g, k) => {
    const c = g.attributes.position.count;
    pos.set(g.attributes.position.array, o * 3);
    if (g.attributes.normal) nor.set(g.attributes.normal.array, o * 3);
    if (g.attributes.uv) uv.set(g.attributes.uv.array, o * 2);
    if (col) for (let i = 0; i < c; i++) col.set(tints[k], (o + i) * 3);
    o += c;
    g.dispose();
  });
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  out.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  if (col) out.setAttribute('color', new THREE.BufferAttribute(col, 3));
  out.computeBoundingSphere();
  return out;
}
// a tapering spine of n pieces from p along dir, bending by `bend` (radians, about `axis`) at each joint
function spine(list, p, dir, len, r0, r1, n, bend = 0, axis = null) {
  const at = p.clone(), d = dir.clone().normalize(), step = len / n;
  for (let i = 0; i < n; i++) {
    const ra = r0 + ((r1 - r0) * i) / n, rb = r0 + ((r1 - r0) * (i + 1)) / n;
    const g = new THREE.CylinderGeometry(rb, ra, step * 1.08, 4, 1);
    g.translate(0, step * 0.5, 0);
    list.push(along(g, _Y, at, d));
    at.addScaledVector(d, step);
    if (bend && axis) d.applyAxisAngle(axis, bend).normalize();
  }
}

function buildGeometry() {
  const G = {};
  G.hull = new THREE.LatheGeometry(HULL.map(([r, y]) => new THREE.Vector2(r, y)), 20);
  // three tiers of chitin plates, each overlapping the one below like scales, a ridge down each
  const plates = [], tints = [];
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  for (const [ro, ri, lift, count, phase] of [[4.42, 3.12, 0.07, 14, 0], [3.58, 2.3, 0.17, 14, 0.5], [2.78, 1.64, 0.27, 12, 0.25]]) {
    const span = TAU / count;
    for (let i = 0; i < count; i++) {
      const rs = [ro, (ro + ri) / 2, ri];
      const pts = rs.map((r, j) => new THREE.Vector2(r, profileY(r, true) + lift + [0.06, 0.02, -0.03][j]));
      const g = new THREE.LatheGeometry(pts, 2, (i + phase) * span - span * 0.06, span * 1.12);
      const P = g.attributes.position, N = g.attributes.normal;
      for (let j = 0; j < pts.length; j++) {                        // the middle column raised: a ridge
        const v = pts.length + j;
        P.setXYZ(v, P.getX(v) + N.getX(v) * 0.05, P.getY(v) + N.getY(v) * 0.05, P.getZ(v) + N.getZ(v) * 0.05);
      }
      g.computeVertexNormals();
      plates.push(g);
      const k = 0.82 + rnd() * 0.3;
      tints.push([k * (0.95 + rnd() * 0.08), k, k * (0.96 + rnd() * 0.1)]);
    }
  }
  G.plates = merge(plates, tints);
  // ribs under the belly converging on the emitter, and the emitter's iris of bone petals
  const ribs = [];
  const RIB = [[1.0, -0.99], [2.0, -0.85], [3.1, -0.54], [4.15, -0.16]];
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * TAU;
    for (let s = 0; s < RIB.length - 1; s++) {
      const [r0, y0] = RIB[s], [r1, y1] = RIB[s + 1];
      const L = Math.hypot(r1 - r0, y1 - y0);
      const g = new THREE.BoxGeometry(0.17, 0.13, L + 0.06);
      placed(g, 0, (y0 + y1) / 2 - 0.06, (r0 + r1) / 2, Math.asin(-(y1 - y0) / L), 0, 0);
      g.rotateY(a);
      ribs.push(g);
    }
  }
  for (let i = 0; i < 8; i++) {
    const g = new THREE.BoxGeometry(0.24, 0.06, 0.62);
    placed(g, 0, -1.07, 1.12, 0.22, 0, 0);
    g.rotateY((i / 8) * TAU + 0.2);
    ribs.push(g);
  }
  G.ribs = merge(ribs);
  // spines: mandibles at the prow (-z), a crest astern, small claws under the rim
  const sp = [];
  for (const s of [-1, 1]) {
    const b = s * 0.42;                               // (pincers: wide at the root, curling in toward each other)
    spine(sp, new THREE.Vector3(Math.sin(b) * 4.25, -0.02, -Math.cos(b) * 4.25), new THREE.Vector3(Math.sin(b) * 2.2, -0.12, -1), 1.9, 0.26, 0.05, 5, s * 0.42, _Y);
  }
  for (const x of [-0.75, 0, 0.75]) {
    const z = 2.05, y = profileY(Math.hypot(x, z), true) + 0.25;
    spine(sp, new THREE.Vector3(x, y, z), new THREE.Vector3(x * 0.3, 0.5, 1), x ? 1.6 : 2.2, 0.16, 0.03, 3, -0.22, new THREE.Vector3(1, 0, 0));
  }
  for (let i = 0; i < 10; i++) {
    const a = ((i + 0.5) / 10) * TAU, r = 3.95, y = profileY(r, false) - 0.04;
    spine(sp, new THREE.Vector3(Math.sin(a) * r, y, Math.cos(a) * r), new THREE.Vector3(Math.sin(a) * 0.5, -1, Math.cos(a) * 0.5), 0.55, 0.09, 0.02, 2);
  }
  G.spines = merge(sp);
  // green veins: rings half under the plates, and lines down the belly between the ribs
  const vn = [];
  for (const [r, lift] of [[3.63, 0.09], [2.83, 0.19]]) {          // (light leaking from under the edges of the plates above)
    const g = new THREE.TorusGeometry(r, 0.026, 3, 48);
    g.rotateX(Math.PI / 2);
    g.translate(0, profileY(r, true) + lift, 0);
    vn.push(g);
  }
  for (let i = 0; i < 12; i++) {
    const a = ((i + 0.5) / 12) * TAU;
    for (let s = 0; s < RIB.length - 1; s++) {
      const [r0, y0] = RIB[s], [r1, y1] = RIB[s + 1];
      const L = Math.hypot(r1 - r0, y1 - y0);
      const g = new THREE.BoxGeometry(0.035, 0.03, L);
      placed(g, 0, (y0 + y1) / 2 - 0.015, (r0 + r1) / 2, Math.asin(-(y1 - y0) / L), 0, 0);
      g.rotateY(a);
      vn.push(g);
    }
  }
  G.veins = merge(vn);
  // the rim: sixteen vertebrae (lights in their joints), each with a dorsal ridge and a rib round its outer face
  const rim = [];
  for (let i = 0; i < LIGHTS; i++) {
    const a = (i / LIGHTS) * TAU;
    const parts = [placed(new THREE.BoxGeometry(1.36, 0.3, 0.5), 0, -0.01, 4.55), placed(new THREE.BoxGeometry(1.12, 0.16, 0.4), 0, 0.22, 4.52),
      placed(new THREE.BoxGeometry(0.6, 0.12, 0.24), 0, 0.34, 4.48), placed(new THREE.BoxGeometry(1.22, 0.06, 0.07), 0, -0.07, 4.82),
      placed(new THREE.BoxGeometry(1.0, 0.06, 0.07), 0, 0.1, 4.82)];
    for (const g of parts) { g.rotateY(a); rim.push(g); }
  }
  G.rim = merge(rim);
  G.light = new THREE.OctahedronGeometry(0.15, 0);
  // the dome, its inner light and its bone ribs, a spire with a light on its tip
  G.dome = new THREE.SphereGeometry(1, 18, 8, 0, TAU, 0, Math.PI / 2);
  G.dome.scale(1.58, 0.95, 1.58);
  G.dome.translate(0, 1.02, 0);
  G.domeIn = new THREE.SphereGeometry(1, 12, 6, 0, TAU, 0, Math.PI / 2);
  G.domeIn.scale(1.3, 0.72, 1.3);
  G.domeIn.translate(0, 1.04, 0);
  const dr = [];
  for (let i = 0; i < 3; i++) {
    const g = new THREE.TorusGeometry(1, 0.055, 4, 18, Math.PI);
    g.scale(1.61, 0.97, 1);
    g.rotateY((i / 3) * Math.PI + 0.3);
    g.translate(0, 1.02, 0);
    dr.push(g);
  }
  const sp2 = new THREE.CylinderGeometry(0.02, 0.11, 0.8, 4, 1);
  sp2.translate(0, 2.35, 0);
  dr.push(sp2);
  G.domeRibs = merge(dr);
  G.tip = new THREE.OctahedronGeometry(0.08, 0);
  G.tip.translate(0, 2.78, 0);
  // the emitter: a ring of light in the belly, a disc of glow inside it, and the wide underglow
  G.emitter = new THREE.TorusGeometry(0.8, 0.075, 5, 24);
  G.emitter.rotateX(Math.PI / 2);
  G.emitter.translate(0, BELLY, 0);
  G.emitDisc = new THREE.CircleGeometry(0.78, 24);
  G.emitDisc.rotateX(Math.PI / 2);
  G.emitDisc.translate(0, BELLY - 0.02, 0);
  G.under = new THREE.CircleGeometry(3.7, 32);
  G.under.rotateX(Math.PI / 2);
  G.under.translate(0, BELLY - 0.07, 0);
  // a leg: thigh (ribbed), knee, sleeve, the telescoping rod, a clawed foot
  const th = [placed(new THREE.BoxGeometry(0.26, 1.15, 0.3), 0, -0.55, 0)];
  for (let i = 0; i < 4; i++) th.push(placed(new THREE.BoxGeometry(0.34, 0.07, 0.36), 0, -0.2 - i * 0.24, 0));
  G.thigh = merge(th);
  G.knee = new THREE.OctahedronGeometry(0.21, 0);
  G.sleeve = merge([placed(new THREE.BoxGeometry(0.22, 0.9, 0.26), 0, -0.45, 0), placed(new THREE.BoxGeometry(0.3, 0.08, 0.32), 0, -0.82, 0)]);
  G.rod = placed(new THREE.BoxGeometry(0.11, 1, 0.11), 0, -0.5, 0);
  const ft = [placed(new THREE.CylinderGeometry(0.28, 0.33, 0.12, 6, 1), 0, 0, 0)];
  for (let i = 0; i < 3; i++) { const g = placed(new THREE.BoxGeometry(0.1, 0.08, 0.5), 0, -0.02, 0.36, 0.25, 0, 0); g.rotateY((i / 3) * TAU + 0.5); ft.push(g); }
  G.foot = merge(ft);
  // the ramp: a ribbed plank, hinged at the belly's front
  const rp = [placed(new THREE.BoxGeometry(1.15, 0.08, 2.9), 0, 0, -1.45)];
  for (let i = 0; i < 7; i++) rp.push(placed(new THREE.BoxGeometry(1.2, 0.06, 0.09), 0, 0.06, -0.3 - i * 0.38));
  for (const x of [-0.6, 0.6]) rp.push(placed(new THREE.BoxGeometry(0.08, 0.14, 2.9), x, 0.02, -1.45));
  G.ramp = merge(rp);
  G.hatch = new THREE.PlaneGeometry(1.1, 1.6);
  G.hatch.rotateX(Math.PI / 2);
  G.hatch.translate(0, -0.02, -0.8);
  // the beam: an open cone, its top (the emitter) at 0, its foot at -1 (scaled to its length and spread)
  G.cone = new THREE.CylinderGeometry(0.32, 1, 1, 32, 1, true);
  G.cone.translate(0, -0.5, 0);
  G.decal = new THREE.PlaneGeometry(2, 2);
  G.decal.rotateX(-Math.PI / 2);
  // soft round light, and the beam's pool on the ground (a soft core and a brighter ring at its edge)
  G.dotTex = radialTex(64, (r) => Math.exp(-r * r * 3.2) * (1 - r));
  G.poolTex = radialTex(128, (r) => { const q = (r - 0.74) * 7.5; return (0.45 * Math.exp(-r * r * 3) + 0.55 * Math.exp(-q * q)) * clamp((1 - r) * 6); });
  return G;
}

// ------------------------------------------------------------------------------------------------------ one ship
export class UfoModel {
  constructor(view, snap) {
    this.view = view;
    this.game = view.game;
    this.id = snap && snap.id != null ? String(snap.id) : '?';
    this.disposed = false;
    const G = view._geo();
    const U = this.U = hazeU(this.game);
    this.uMin = { value: 0 };                       // the world's edge fog, for a ship standing on the ground
    this.mats = [];
    this.geos = [];
    const own = (m) => { this.mats.push(m); return m; };
    const phong = (o) => own(hazed(new THREE.MeshPhongMaterial(o), U, this.uMin));
    const basic = (o, add = false) => own(hazed(new THREE.MeshBasicMaterial(Object.assign({ toneMapped: false, fog: false }, o)), U, this.uMin, add));
    const glow = (o) => basic(Object.assign({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }, o), true);
    const M = this.M = {
      hull: phong({ color: 0x1b2224, specular: 0x4c6e5c, shininess: 30, flatShading: true }),
      plate: phong({ color: 0x2c3534, specular: 0x9ac4b0, shininess: 46, side: THREE.DoubleSide, flatShading: true, vertexColors: true }),
      rim: phong({ color: 0x232b2c, specular: 0x88b09c, shininess: 40, flatShading: true }),
      bone: phong({ color: 0x57534a, specular: 0x6e6c60, shininess: 18, flatShading: true }),
      glass: phong({ color: 0x05261a, specular: 0xb4ffd2, shininess: 110, transparent: true, opacity: 0.84, depthWrite: false }),
      light: basic({ color: 0xffffff }),
      vein: basic({ color: 0x2d8a4c }),
      emitter: basic({ color: GREEN }),
      tip: basic({ color: GREEN }),
      emitDisc: glow({ map: G.dotTex, color: 0xb8ffd0, opacity: 0.9 }),
      under: glow({ map: G.dotTex, color: GREEN, opacity: 0.45 }),
      domeIn: glow({ color: 0x2bd46a, opacity: 0.16, side: THREE.BackSide }),
      hatch: glow({ map: G.dotTex, color: 0xc8ffe0, opacity: 0 }),
      pool: glow({ map: G.poolTex, color: 0xb8ffd2, opacity: 0 }),
    };
    this.base = { hull: M.hull.color.clone(), plate: M.plate.color.clone(), rim: M.rim.color.clone(), bone: M.bone.color.clone() };
    const mesh = (g, m, parent, ro = 0) => { const o = new THREE.Mesh(g, m); o.renderOrder = ro; parent.add(o); return o; };
    this.group = new THREE.Group();
    this.group.name = 'harrow-ship ' + this.id;
    const body = this.body = new THREE.Group();
    this.group.add(body);
    mesh(G.hull, M.hull, body);
    const detail = this.detail = new THREE.Group();
    body.add(detail);
    mesh(G.plates, M.plate, detail);
    mesh(G.ribs, M.bone, detail);
    mesh(G.spines, M.bone, detail);
    mesh(G.veins, M.vein, detail);
    mesh(G.domeIn, M.domeIn, body, 1);
    mesh(G.dome, M.glass, body, 2);
    mesh(G.domeRibs, M.bone, body);
    mesh(G.tip, M.tip, body);
    mesh(G.emitter, M.emitter, body);
    mesh(G.emitDisc, M.emitDisc, body, 3);
    this.underGlow = mesh(G.under, M.under, body, 3);
    // the turning rim and its lights (one instanced draw; each light's colour its own) with a halo on each
    const ring = this.ring = new THREE.Group();
    body.add(ring);
    mesh(G.rim, M.rim, ring);
    this.lights = new THREE.InstancedMesh(G.light, M.light, LIGHTS);
    this.lights.frustumCulled = false;
    const mm = new THREE.Matrix4(), c0 = new THREE.Color(0, 0, 0);
    this.lightAng = [];
    for (let i = 0; i < LIGHTS; i++) {
      const a = ((i + 0.5) / LIGHTS) * TAU;
      this.lightAng.push(a);
      mm.makeTranslation(Math.sin(a) * 4.62, 0.06, Math.cos(a) * 4.62);
      this.lights.setMatrixAt(i, mm);
      this.lights.setColorAt(i, c0);
    }
    ring.add(this.lights);
    const halo = this.halo = glowPoints(LIGHTS + 1, U, 3.5);
    own(halo.mat);
    this.geos.push(halo.geo);
    for (let i = 0; i < LIGHTS; i++) {
      const a = this.lightAng[i];
      halo.pos[i * 3] = Math.sin(a) * 4.68; halo.pos[i * 3 + 1] = 0.06; halo.pos[i * 3 + 2] = Math.cos(a) * 4.68;
      halo.size[i] = 0.6;
    }
    halo.pos[LIGHTS * 3 + 1] = 2.78; halo.size[LIGHTS] = 0.45;            // (the spire's tip, turning with nothing)
    ring.add(halo.pts);
    // legs, folded away until it comes down to land
    this.legs = LEG_A.map((a) => {
      const root = new THREE.Group();
      root.position.set(Math.sin(a) * 2.55, -0.68, Math.cos(a) * 2.55);
      root.rotation.y = a;                         // (its +z: outward)
      body.add(root);
      const swing = new THREE.Group();
      root.add(swing);
      mesh(G.thigh, M.hull, swing);
      const knee = new THREE.Group();
      knee.position.y = -1.12;
      swing.add(knee);
      mesh(G.knee, M.bone, knee);
      mesh(G.sleeve, M.hull, knee);
      const rod = mesh(G.rod, M.bone, knee);
      rod.position.y = -0.7;
      const foot = new THREE.Group();
      foot.position.y = -0.85;
      knee.add(foot);
      mesh(G.foot, M.bone, foot);
      return { root, swing, knee, rod, foot, ext: 0, want: 0, ground: null };
    });
    // the ramp, hinged under the prow
    const ramp = this.ramp = new THREE.Group();
    ramp.position.set(0, -0.96, -1.25);
    body.add(ramp);
    mesh(G.ramp, M.bone, ramp);
    this.hatch = mesh(G.hatch, M.hatch, body, 3);
    this.hatch.position.set(0, -0.98, -0.45);
    ramp.visible = false;
    this.hatch.visible = false;
    // the beam, aimed every frame from the emitter to the ground under her
    this.beamGrp = new THREE.Group();
    this.group.add(this.beamGrp);
    this.cone = new THREE.Group();
    this.beamGrp.add(this.cone);
    this.bu = columnUniforms(U, 0xbaffd4);
    this.bu.uFadeTop.value = 0.08;
    this.bu.uFadeBot.value = 0.12;
    this.bu.uDrift.value = 1.1;
    columnMats(this.bu).forEach((m, i) => { own(m); const o = new THREE.Mesh(G.cone, m); o.renderOrder = 14 + i; o.frustumCulled = false; this.cone.add(o); });
    const motes = this.motes = glowPoints(MOTES, U, 0);
    own(motes.mat);
    this.geos.push(motes.geo);
    this.cone.add(motes.pts);
    this.mote = { h: new Float32Array(MOTES), a: new Float32Array(MOTES), r: new Float32Array(MOTES), v: new Float32Array(MOTES), live: new Uint8Array(MOTES) };
    this.pool = mesh(G.decal, M.pool, this.group, 13);
    this.pool.frustumCulled = false;
    this.beamGrp.visible = false;
    this.pool.visible = false;
    this.group.traverse((o) => { o.castShadow = false; o.receiveShadow = false; });
    // state, eased toward each snapshot's
    this.seed = ((parseInt(this.id.replace(/\D/g, ''), 10) || 7) * 1.618) % TAU;
    const st = snap && typeof snap.st === 'string' ? snap.st : 'cruise';
    this.state = st;
    this.legsK = DEPLOY.has(st) ? 1 : 0;           // (first seen standing: no unfolding to watch)
    this.flyK = GROUNDED.has(st) ? 0 : 1;
    this.rampK = st === 'unload' ? 1 : 0;
    this.beamK = clamp(num(snap && snap.beam));
    this.lightsK = clamp(num(snap && snap.lights, 1));
    this.lastBeam = this.beamK;
    this.bt = snap ? snap.bt ?? null : null;
    this.t = Math.random() * 10;
    this.spin = this.seed;
    this.flare = 0;
    this.bumpT = 9;
    this.lift = 0;
    this.lightF = 1;
    this.tilt = new THREE.Vector2();
    this._lastAt = null;
    this._gT = 0;
    this._gy = null;
    this.dist = 0;
    this.far = false;
    this._v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
    this._lights(0);
    this._pose(0);
  }

  // the ship's origin in the world (as drawn)
  worldPos(out) {
    const o = this.group.parent || this.group;
    o.updateMatrixWorld(true);
    return o.getWorldPosition(out);
  }

  // the snapshot (entities.js, every frame): its state eased in; the bob, the turning rim, the lights, the legs
  update(dt, s, ctx) {
    if (this.disposed || !s) return;
    dt = clamp(num(dt, 0.016), 0, 0.25);
    this.t += dt;
    const st = typeof s.st === 'string' ? s.st : this.state;
    this.state = st;
    const beam = clamp(num(s.beam));
    // a beam opening (or closing) seen in the snapshots: the sweep (once - the fx may have played it: fx.js)
    if (beam > 0.02 && this.lastBeam <= 0.02) this.view._sweep(this, true);
    else if (beam <= 0.02 && this.lastBeam > 0.3) this.view._sweep(this, false);
    this.lastBeam = beam;
    this.legsK = toward(this.legsK, DEPLOY.has(st) ? 1 : 0, dt / 1.4);
    this.flyK = toward(this.flyK, GROUNDED.has(st) ? 0 : 1, dt / 1.2);
    this.rampK = toward(this.rampK, st === 'unload' ? 1 : 0, dt / 1.6);
    this.beamK = toward(this.beamK, beam, dt * 2.5);
    this.lightsK = toward(this.lightsK, clamp(num(s.lights, 1)), dt * 1.5);
    this.bt = s.bt ?? null;
    this.flare = Math.max(0, this.flare - dt * 1.2);
    this.bumpT += dt;
    // leaning into its flight a little: its speed from where it is drawn, in its own frame
    const par = this.group.parent;
    if (par) {
      const at = par.position;
      if (this._lastAt && dt > 0) {
        const vx = (at.x - this._lastAt.x) / dt, vz = (at.z - this._lastAt.z) / dt;
        const yaw = par.rotation.y || 0, c = Math.cos(yaw), sn = Math.sin(yaw);
        const fwd = -(vx * sn + vz * c), side = vx * c - vz * sn;          // (its front is -z)
        const k = 1 - Math.exp(-dt * 2);
        const sp = Math.hypot(fwd, side) < 40 ? 1 : 0;                       // (a jump is no flight)
        this.tilt.x += (clamp(-fwd * 0.008, -0.12, 0.12) * sp * this.flyK - this.tilt.x) * k;
        this.tilt.y += (clamp(-side * 0.008, -0.12, 0.12) * sp * this.flyK - this.tilt.y) * k;
      }
      this._lastAt = (this._lastAt || new THREE.Vector3()).copy(at);
    }
    this.spin += dt * (0.1 + 0.28 * this.flyK);
    this._lights(dt);
    this._pose(dt);
  }

  _pose(dt) {
    const fk = this.flyK;
    const bob = (Math.sin(this.t * TAU * 0.21 + this.seed) * 0.2 + Math.sin(this.t * TAU * 0.067 + this.seed * 2) * 0.12) * fk;
    const bump = this.bumpT < 0.7 ? -0.2 * Math.sin((this.bumpT / 0.7) * Math.PI) * (1 - this.bumpT / 0.7) : 0;   // settling onto its legs
    this.body.position.y = bob + this.lift + bump;
    this.body.rotation.set(this.tilt.x + Math.sin(this.t * 0.9 + this.seed) * 0.02 * fk, 0, this.tilt.y + Math.sin(this.t * 0.7) * 0.02 * fk);
    this.ring.rotation.y = this.spin;
    // the legs: unfolding (thigh out and down, knee straightening), the rod reaching for the ground, the foot level
    const k = ease(this.legsK);
    for (const L of this.legs) {
      const a = FOLD[0] + (OUT[0] - FOLD[0]) * k, b = FOLD[1] + (OUT[1] - FOLD[1]) * k;
      L.root.position.y = -0.68 + 0.5 * (1 - k);          // (folded, drawn up inside the hull)
      L.stowed = k < 0.01;
      L.swing.rotation.x = a;
      L.knee.rotation.x = b;
      L.ext = toward(L.ext, L.want * k, dt * 1.6);
      L.rod.scale.y = L.ext + 0.2;
      L.foot.position.y = -0.85 - L.ext;
      L.foot.rotation.x = -(a + b) * k;
    }
    // the ramp: down from the prow to the ground while unloading
    const rk = ease(this.rampK);
    this.ramp.visible = this.hatch.visible = rk > 0.01;
    this.ramp.rotation.x = -(this._rampA || 0.55) * rk;
    this.M.hatch.opacity = 0.7 * rk;
  }

  // the ring of lights: two brighter bands chasing round (each light +/-22 % at 0.25 Hz), the glows under it and in
  // the dome, the emitter swelling at 0.5 Hz - all scaled by the snapshot's lights
  _lights(dt) {
    const L = this.lightsK, M = this.M, c = _c;
    const ph = this.t * 1.6;
    for (let i = 0; i < LIGHTS; i++) {
      const a = this.lightAng[i];
      const w = 0.78 + 0.22 * Math.cos(2 * a - ph);
      const hot = Math.max(0, Math.cos(2 * a - ph)) * 0.35;                 // (the bands paler, near the same brightness)
      c.setRGB((0.36 + 0.5 * hot) * w * L, 1.0 * w * L, (0.54 + 0.35 * hot) * w * L);
      this.lights.setColorAt(i, c);
      const h = this.halo.col;
      h[i * 3] = c.r * 0.42; h[i * 3 + 1] = c.g * 0.42; h[i * 3 + 2] = c.b * 0.42;
    }
    const tipW = 0.78 + 0.22 * Math.sin(this.t * TAU * 0.35 + this.seed);
    const hc = this.halo.col;
    hc[LIGHTS * 3] = 0.2 * tipW * L; hc[LIGHTS * 3 + 1] = 0.55 * tipW * L; hc[LIGHTS * 3 + 2] = 0.3 * tipW * L;
    this.lights.instanceColor.needsUpdate = true;
    this.halo.geo.attributes.aCol.needsUpdate = true;
    const sw = 0.85 + 0.15 * Math.sin(this.t * TAU * 0.5 + this.seed);
    const fl = 1 + 0.6 * this.flare;
    M.emitter.color.setRGB(0.36 * sw * L * fl, 1.0 * sw * L, 0.54 * sw * L * fl);
    M.tip.color.setRGB(0.36 * tipW * L, tipW * L, 0.54 * tipW * L);
    M.vein.color.setRGB(0.12 * L * sw + 0.02, 0.5 * L * sw + 0.04, 0.24 * L * sw + 0.03);
    M.emitDisc.opacity = clamp((0.55 + 0.35 * this.beamK) * sw * L * fl);
    M.under.opacity = clamp(0.42 * sw * L * (1 - 0.6 * this.legsK) + 0.25 * this.beamK);
    M.domeIn.opacity = 0.05 + 0.14 * L * sw;
  }

  setLight(f) {
    f = clamp(num(f, 1), 0.06, 1.2);
    if (Math.abs(f - this.lightF) < 0.02) return;
    this.lightF = f;
    const k = 0.45 + 0.55 * Math.min(1, f);
    this.M.hull.color.copy(this.base.hull).multiplyScalar(k);
    this.M.plate.color.copy(this.base.plate).multiplyScalar(k);
    this.M.rim.color.copy(this.base.rim).multiplyScalar(k);
    this.M.bone.color.copy(this.base.bone).multiplyScalar(k);
  }

  // the camera's part (UfoView.update, every frame after everyone has been placed)
  frame(dt, cam) {
    if (this.disposed || !cam) return;
    const par = this.group.parent;
    if (!par) return;
    par.updateMatrixWorld(true);
    const v = this._v, wp = par.getWorldPosition(v[0]);          // (where it really is: the group may be drawn nearer)
    // inside the far plane: drawn nearer along the line of sight, smaller to match
    let dist = cam.position.distanceTo(wp);
    if (dist > FAR_DRAW) {
      const k = FAR_DRAW / dist;
      const to = v[1].copy(wp).sub(cam.position).multiplyScalar(k).add(cam.position);
      par.worldToLocal(to);
      this.group.position.copy(to);
      this.group.scale.setScalar(k);
      par.updateMatrixWorld(true);
    } else if (this.group.scale.x !== 1 || this.group.position.lengthSq() > 0) {
      this.group.position.set(0, 0, 0);
      this.group.scale.setScalar(1);
      par.updateMatrixWorld(true);
    }
    this.dist = dist;
    // level of detail (with a little hysteresis)
    const far = this.far ? dist > DETAIL_R - 15 : dist > DETAIL_R + 15;
    this.far = far;
    this.detail.visible = !far;
    for (const L of this.legs) L.root.visible = dist < LEG_R && !L.stowed;
    // the world's edge fog once it stands on the ground (the land round it fades there too)
    const U = this.U, near = U.uFogNear ? U.uFogNear.value : 60, farF = U.uFogFar ? U.uFogFar.value : 110;
    const s = clamp((dist - near) / Math.max(1e-3, farF - near));
    this.uMin.value = (1 - this.flyK) * s * s * (3 - 2 * s) * 0.92;
    // the halos' size on the screen
    const sc = pxScale(this.game, cam);
    this.halo.mat.uniforms.uScale.value = sc;
    this.motes.mat.uniforms.uScale.value = sc;
    try { this._ground(dt); } catch (err) { this.view._fail('legs', err); }
    try { this._beam(dt, cam, dist); } catch (err) { this.view._fail('beam', err); }
  }

  // the legs reach for the ground under each foot; standing, the hull is lifted so that no foot is under it
  _ground(dt) {
    const world = this.game.world;
    if (this.legsK < 0.3 || !world) { for (const L of this.legs) L.want = 0; this.lift = toward(this.lift, 0, dt * 1.5); return; }
    const v = this._v[2];
    let need = 0;
    this.body.updateMatrixWorld(true);
    for (const L of this.legs) {
      // the foot as it would stand with no reach: its ground (looked up now and then)
      L.foot.parent.localToWorld(v.set(0, -0.85, 0));
      const footY = v.y - this.lift;
      L.gT = (L.gT || 0) - dt;
      if (L.gT <= 0) { L.gT = 0.3 + Math.random() * 0.1; L.ground = groundBelow(world, v.x, v.y + 4, v.z, 10); }
      if (L.ground === null) { L.want = 0; continue; }
      const gap = footY - 0.06 - L.ground;
      L.want = clamp(gap / 0.95, 0, 1.25);
      if (gap < 0) need = Math.max(need, -gap);
    }
    const standing = GROUNDED.has(this.state) && this.legsK > 0.9;
    this.lift = toward(this.lift, standing ? Math.min(3, need) : 0, dt * 1.5);
    // the ramp's angle: from its hinge down to the ground ahead
    if (this.rampK > 0.01) {
      this.ramp.updateMatrixWorld(true);
      this.ramp.localToWorld(v.set(0, 0, 0));
      const g = groundBelow(world, v.x, v.y, v.z - 0, 8);
      const drop = g === null ? 1.6 : clamp(v.y - g, 0.2, 2.8);
      this._rampA = Math.asin(clamp(drop / 2.9, 0.05, 0.98));
    }
  }

  // the beam: from the emitter to the ground under the person it lifts (or straight down), leaning at most 35 degrees
  _beam(dt, cam, dist) {
    const on = this.beamK > 0.01;
    this.beamGrp.visible = on;
    this.pool.visible = on;
    if (!on) { this._resetMotes(); return; }
    const v = this._v, belly = this.body.localToWorld(v[1].set(0, BELLY, 0));
    const E = this.game.entities;
    const e = this.bt != null && E && E.map ? E.map.get(this.bt) : null;
    let tx = belly.x, tz = belly.z;
    if (e && e.pos) { tx = e.pos[0]; tz = e.pos[2]; }
    this._gT -= dt;
    if (this._gT <= 0 || Math.abs(tx - this._gx) > 0.5 || Math.abs(tz - this._gz) > 0.5) {
      this._gT = 0.25; this._gx = tx; this._gz = tz;
      this._gy = groundBelow(this.game.world, tx, belly.y - 0.5, tz, 64);
    }
    let gy = this._gy;
    if (gy === null) gy = e && e.pos ? Math.min(e.pos[1] - 0.3, belly.y - 3) : belly.y - 14;
    const dir = v[2].set(tx - belly.x, Math.min(-0.5, gy - belly.y), tz - belly.z);
    const h = Math.hypot(dir.x, dir.z), lim = Math.tan(0.61) * -dir.y;
    if (h > lim) { dir.x *= lim / h; dir.z *= lim / h; }
    dir.normalize();
    const len = Math.max(0.5, (belly.y - gy) / Math.max(0.3, -dir.y));
    // into the ship's frame (turned only about y by entities.js)
    const g = this.group;
    g.updateMatrixWorld(true);
    const local = g.worldToLocal(v[3].copy(belly));
    this.beamGrp.position.copy(local);
    g.getWorldQuaternion(_q).invert();
    const ld = v[0].copy(dir).applyQuaternion(_q);
    this.beamGrp.quaternion.setFromUnitVectors(_D, ld);
    const open = ease(this.beamK * 1.4);
    const spread = clamp(0.9 + len * 0.11, 1.6, 3.2);
    this.cone.scale.set(spread, Math.max(0.05, len * open), spread);
    const lifting = this.bt != null && this.beamK > 0.5 ? 1 : 0;
    const u = this.bu;
    u.uTime.value = this.t;
    u.uIntensity.value = this.beamK * 0.78 * (0.82 + 0.18 * Math.sin(this.t * TAU * 0.4)) * (1 + 0.4 * this.flare);
    u.uRipple.value += (lifting - u.uRipple.value) * Math.min(1, dt * 3);
    u.uHeight.value = len;
    // the pool of light on the ground (only once the beam has reached it)
    const foot = v[3].copy(belly).addScaledVector(dir, len);
    foot.y = gy + 0.05;
    this.pool.position.copy(g.worldToLocal(foot));
    this.pool.scale.setScalar(spread * 1.25);
    this.M.pool.opacity = clamp(this.beamK * 0.75 * clamp((open - 0.85) / 0.15));
    // her, lit by it
    const m = e && e.model;
    if (m && m.setLight && this.beamK > 0.05) m.setLight(Math.max(m.lightF || 0, 0.45 + 0.5 * this.beamK), m.torchF || 0);
    this._motes(dt, dist < MOTE_R && open > 0.5);
  }

  // motes rising up the cone (in its own unit space: y -1 at the ground .. 0 at the emitter, radius 0.32 .. 1)
  _motes(dt, show) {
    const M = this.mote, P = this.motes;
    P.pts.visible = show;
    if (!show) return;
    const k = this.beamK;
    for (let i = 0; i < MOTES; i++) {
      if (!M.live[i]) {
        if (Math.random() > dt * 2.2) { P.col[i * 3] = P.col[i * 3 + 1] = P.col[i * 3 + 2] = 0; continue; }
        M.live[i] = 1; M.h[i] = Math.random() * 0.15; M.a[i] = Math.random() * TAU; M.r[i] = Math.sqrt(Math.random()) * 0.8; M.v[i] = 0.07 + Math.random() * 0.09;
      }
      M.h[i] += M.v[i] * dt;
      M.a[i] += dt * 0.6;
      if (M.h[i] >= 1) { M.live[i] = 0; continue; }
      const y = -1 + M.h[i], rr = (0.32 + 0.68 * -y) * M.r[i];
      P.pos[i * 3] = Math.cos(M.a[i]) * rr; P.pos[i * 3 + 1] = y; P.pos[i * 3 + 2] = Math.sin(M.a[i]) * rr;
      const f = clamp(M.h[i] / 0.1) * clamp((1 - M.h[i]) / 0.2) * k;
      P.col[i * 3] = 0.55 * f; P.col[i * 3 + 1] = 0.95 * f; P.col[i * 3 + 2] = 0.7 * f;
      P.size[i] = 0.1;
    }
    P.geo.attributes.position.needsUpdate = true;
    P.geo.attributes.aCol.needsUpdate = true;
    P.geo.attributes.aSize.needsUpdate = true;
  }
  _resetMotes() {
    if (!this.mote) return;
    this.mote.live.fill(0);
    this.motes.col.fill(0);
    this.motes.geo.attributes.aCol.needsUpdate = true;
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    try { this.view._drop(this); } catch (e) { /* the view is gone */ }
    if (this.group.parent) this.group.parent.remove(this.group);
    for (const m of this.mats) m.dispose();
    for (const g of this.geos) g.dispose();
    this.lights.dispose();
    this.mats = [];
    this.geos = [];
  }
}
const _c = new THREE.Color();

// ------------------------------------------------------------------------------------------------------ the view
export class UfoView {
  constructor(game, hub) {
    this.game = game;
    this.hub = hub;
    this.models = new Set();
    this.G = null;
    this.hums = new Map();         // ship -> its hum (the nearest few)
    this._errs = new Map();
    this.disposed = false;
  }

  _geo() { return this.G || (this.G = buildGeometry()); }

  // entities.js (through hub.ufoModel) for every 'ufo' entity: {group, update(dt, s, ctx), dispose(), setLight}
  makeModel(snap) {
    if (this.disposed) return null;
    const m = new UfoModel(this, snap || {});
    this.models.add(m);
    return m;
  }
  find(id) {
    if (id == null) return null;
    for (const m of this.models) if (m.id === String(id)) return m;
    return null;
  }
  _drop(m) {
    this.models.delete(m);
    const h = this.hums.get(m);
    if (h) { h.stop(); this.hums.delete(m); }
  }

  update(dt, camera) {
    if (this.disposed) return;
    const cam = camera || camOf(this.game);
    for (const m of [...this.models]) {
      if (m.disposed) { this.models.delete(m); continue; }
      try { m.frame(dt, cam); } catch (err) { this._fail('ship', err); }
    }
    try { this._hum(cam); } catch (err) { this._fail('hum', err); }
  }

  // the hum of the nearest ships (three at most), louder near, quieter standing on the ground
  _hum(cam) {
    const au = this.game.audio;
    if (!au || !au.ctx || !au.hollowHum || !cam) { this._stopHums(); return; }
    const near = [...this.models].filter((m) => m.group.parent && m.dist < HUM_R).sort((a, b) => a.dist - b.dist).slice(0, HUMS);
    for (const [m, h] of this.hums) if (!near.includes(m)) { h.stop(); this.hums.delete(m); }
    for (const m of near) {
      let h = this.hums.get(m);
      if (!h) { h = au.hollowHum(0.94 + ((m.seed * 7) % 1) * 0.12); if (!h) continue; this.hums.set(m, h); }
      const k = Math.pow(clamp(1 - m.dist / HUM_R), 1.5);
      h.set(0.085 * k * (0.5 + 0.5 * m.flyK) * (0.6 + 0.4 * m.lightsK) * (1 + 0.4 * m.beamK));
    }
  }
  _stopHums() { for (const h of this.hums.values()) h.stop(); this.hums.clear(); }

  // a beam opening or closing: the sweep, as loud as the ship is near - once (fx.js may have had the hollow_beam fx)
  _sweep(m, up) {
    const au = this.game.audio;
    if (!au || !au.ctx || !au.hollowSweep) return;
    if (!claimOnce(this.hub, 'sweep:' + m.id + ':' + (up ? 1 : 0))) return;
    const cam = camOf(this.game);
    const d = cam ? cam.position.distanceTo(m.worldPos(m._v[3])) : 0;
    au.hollowSweep(clamp(1 - d / 150, 0.04, 1), up);
  }

  // hollow_beam: the emitter flares as the beam opens; hollow_land: the hull settles onto its legs (the dust and the
  // shock ring are fx.js's)
  onFx(m) {
    if (this.disposed || !m) return;
    const s = this.find(m.ufo);
    if (!s) return;
    if (m.kind === 'hollow_beam' && m.on) s.flare = 1;
    else if (m.kind === 'hollow_land') s.bumpT = 0;
  }

  _fail(where, err) {
    const key = where + ' ' + (err && err.message);
    const n = (this._errs.get(key) || 0) + 1;
    this._errs.set(key, n);
    if (n === 1 && this._errs.size <= 40) console.warn('harrow-ship: ' + where + ' failed', err);
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    this._stopHums();
    for (const m of [...this.models]) { try { m.dispose(); } catch (err) { /* gone */ } }
    this.models.clear();
    const G = this.G;
    this.G = null;
    if (G) for (const k of Object.keys(G)) { try { G[k].dispose(); } catch (err) { /* freed */ } }
  }
}
