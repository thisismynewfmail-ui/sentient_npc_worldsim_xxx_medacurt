// racks.mjs: stand-in racks of goods on overhead rails (rough shapes, only to judge the light up there: the real ones are ways.js / vessels.js)
//   addRacks(C, B, lines, {least, pitch}): lines of racks; a line is {ring: [cx, cz, r, a0, a1], floor} or {from: [x, z], to: [x, z], floor}, rail: metres over the floor (5.75), room: metres it hangs down (2.3)
//   least: the least lamplight a rack is given (what ways.js may do: its trolley's own lamp), 0: only what the place has
import * as THREE from 'three';
export function addRacks(C, { bio, bm }, lines, o = {}) {
  const S = C.game.hollow.devices.S.m, G = new THREE.Group(), least = o.least || 0, world = C.world;
  const { box, cyl, tube, torus, merge } = bio, { APPLY, FLUIDS } = bm, raw = bio.rawCol;
  const mesh = (g, m, dv, M) => { const q = new THREE.Mesh(g, m); q.userData.dv = dv; q.onBeforeRender = APPLY; q.matrixAutoUpdate = false; q.matrix.copy(M); q.frustumCulled = true; G.add(q); return q; };
  // the frame of a rack: 1.0 long, 0.6 deep, 1.5 high, its top at y = -0.55 under the rail
  const frame = merge([-1, 1].flatMap((s) => [-0.48, -0.32, -0.16, 0, 0.16, 0.32, 0.48].map((x) => tube([[x, -0.5, s * 0.1], [x, -0.62, s * 0.27], [x, -1.3, s * 0.31], [x, -2.02, s * 0.24]], 0.017, 0.011, { radial: 5, segs: 8 }))).concat([-0.62, -1.08, -1.54, -2.0].map((y) => box(1.02, 0.035, 0.5, [0, y, 0]))));
  const trolley = merge([box(0.5, 0.17, 0.34, [0, 0.02, 0]), box(0.34, 0.1, 0.24, [0, 0.13, 0]), ...[-1, 1].flatMap((s) => [-0.18, 0.18].map((x) => tube([[x, 0.05, s * 0.15], [x, 0.24, s * 0.27], [x, 0.33, s * 0.16]], 0.03, 0.02, { radial: 5, segs: 6 })))]);
  const ties = merge([-0.3, 0.3].map((x) => tube([[x * 0.6, -0.05, 0], [x, -0.55, 0]], 0.022, 0.016, { radial: 5, segs: 3 })));
  const eye = box(0.16, 0.02, 0.35, [0, 0.0, 0]), seam = (len) => box(len, 0.015, 0.03, [0, 0.31, 0]);
  const cells = (nx, nz, f) => [-1.08, -1.54, -2.0].flatMap((y) => Array.from({ length: nx * nz }, (_, i) => f(((i % nx) + 0.5) / nx * 0.94 - 0.47, y + 0.02, ((i / nx | 0) + 0.5) / nz * 0.42 - 0.21)));
  const load = {
    flask: () => cells(5, 2, (x, y, z) => cyl(0.06, 0.07, 0.27, 9, [x, y + 0.135, z])), cap: () => cells(5, 2, (x, y, z) => cyl(0.035, 0.05, 0.06, 7, [x, y + 0.3, z])),
    spool: () => cells(4, 2, (x, y, z) => merge([cyl(0.075, 0.075, 0.2, 9, [x, y + 0.13, z]), cyl(0.1, 0.1, 0.02, 9, [x, y + 0.02, z]), cyl(0.1, 0.1, 0.02, 9, [x, y + 0.24, z])])),
    plate: () => cells(7, 1, (x, y, z) => box(0.03, 0.3, 0.4, [x, y + 0.15, z], [0, 0, 0.12])), gem: () => cells(6, 2, (x, y, z) => { const g = new THREE.OctahedronGeometry(0.07); g.setIndex([...Array(g.attributes.position.count).keys()]); g.translate(x, y + 0.08, z); return g; }),
    cell: () => cells(5, 2, (x, y, z) => cyl(0.05, 0.05, 0.22, 8, [x, y + 0.12, z])), crate: () => cells(2, 1, (x, y, z) => box(0.4, 0.3, 0.4, [x, y + 0.15, z])),
  }, geo = {}; for (const k in load) geo[k] = merge(load[k]());
  const kinds = ['haem', 'spool', 'gem', 'plate', 'ichor', 'cell', 'haem', 'crate'];
  let n = 0;
  const put = (x, y, z, yaw, k) => {
    const L = world.lightAt(x, y - 1.4, z), ll = new THREE.Vector3(L[0] / 15, Math.max(least, L[1] / 15), 1), lit = (g = 0) => ({ uLL: ll, uGlowC: raw(0.75, 0.95, 0.8), uGlowI: g, uFloorY: -1e4 });
    const M = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z), kind = kinds[k % kinds.length];
    mesh(trolley, S.chitin, lit(), M); mesh(ties, S.sinew, lit(), M); mesh(frame, S.bone, lit(), M); mesh(eye, S.glow, { uColor: raw(0.8, 0.95, 0.75), uI: 0.5 }, M);
    if (kind === 'haem' || kind === 'ichor') { const f = FLUIDS[kind]; mesh(geo.cap, S.metal, lit(), M); mesh(geo.flask, S.fluid, { uLL: ll, uC0: raw(...f[0]), uC1: raw(...f[1]), uC2: raw(...f[2]), uI: f[3], uAlpha: 0.9, uSeed: k }, M); }
    if (kind === 'spool') mesh(geo.spool, S.bone, lit(), M);
    if (kind === 'gem') mesh(geo.gem, S.cryst, { uLL: ll, uColor: raw(...[[0.75, 0.2, 0.9], [0.2, 0.7, 0.95], [0.95, 0.6, 0.15]][k % 3]), uI: 0.35 }, M);
    if (kind === 'plate') mesh(geo.plate, S.metal, lit(), M);
    if (kind === 'crate') mesh(geo.crate, S.chitin, lit(), M);
    if (kind === 'cell') mesh(geo.cell, S.glow, { uColor: raw(0.45, 0.7, 1.0), uI: 0.35 }, M);
    n++;
  };
  lines.forEach((l, li) => {
    const y = l.floor + (l.rail || 5.75), pitch = o.pitch || 2, along = [];
    if (l.ring) { const [cx, cz, r, a0, a1] = l.ring, m = Math.floor(Math.abs(a1 - a0) * r / pitch); for (let i = 0; i <= m; i++) { const a = a0 + (a1 - a0) * i / m + li * 0.03; along.push([cx + Math.cos(a) * r, cz + Math.sin(a) * r, -a - Math.PI / 2]); } }
    else { const dx = l.to[0] - l.from[0], dz = l.to[1] - l.from[1], len = Math.hypot(dx, dz), m = Math.floor(len / pitch); for (let i = 0; i <= m; i++) along.push([l.from[0] + dx * i / m, l.from[1] + dz * i / m, Math.atan2(-dz, dx)]); }
    along.forEach(([x, z, yaw], i) => { put(x, y, z, yaw, i * 3 + li); const M = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z), L = world.lightAt(x, y - 0.5, z), ll = new THREE.Vector3(L[0] / 15, L[1] / 15, 1);
      mesh(merge([-0.22, 0.22].map((q) => tube([[-pitch / 2, 0.33, q], [0, 0.35, q], [pitch / 2, 0.33, q]], 0.055, 0.055, { radial: 6, segs: 4 })).concat(Array.from({ length: 6 }, (_, j) => torus(0.22, 0.02, [-pitch / 2 + (j + 0.5) * pitch / 6, 0.34, 0], [0, Math.PI / 2, 0], 4, 8, Math.PI)))), S.bone, { uLL: ll, uGlowC: raw(1, 1, 1), uGlowI: 0, uFloorY: -1e4 }, M);
      mesh(seam(pitch), S.glow, { uColor: raw(0.6, 0.8, 0.7), uI: 0.12 }, M); });
  });
  C.scene.add(G);
  return { group: G, n };
}
