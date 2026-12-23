// The crowd figure's boxes as drawn (instance matrices): which visible faces of two boxes lie in one plane and overlap (z-fighting),
// for every hold kind, mode sample, hair length and build; and how far the soles are from the floor she stands on.
const [, , R, three] = process.argv;
const THREE = await import(three);
const S = await import(R + '/js/hollow/standins.js');
const names = ['head', 'cap', 'hair', 'torso', 'waist', 'hips', 'upperArmL', 'upperArmR', 'foreL', 'foreR', 'thighL', 'thighR', 'shinL', 'shinR', 'shoeL', 'shoeR', 'crown'];
const crowd = new S.Crowd(new THREE.MeshBasicMaterial(), 2), b = crowd.alloc();
const pairs = {};
const kinds = [['frame', 'endure'], ['frame', 'watch'], ['berth', 'dream'], ['loom', 'work'], ['memory', 'relive'], ['cradle', 'drift'], ['organ', 'hum'], ['wheel', 'walk'], ['maw', 'terror'], ['echo', 'silence']];
let soles = {};
for (const [k, m] of kinds) for (let hl = 0; hl < 4; hl++) for (const bd of [-3, 0, 3]) for (const h of [150, 165, 192]) {
  const L = S.parseLook(['a:c9a27e:3a2a1a', hl, '6b6458:2:4a4038:2:2a2420', h, bd, 77].join(':'), 'x');
  const F = new S.Figure(); F.reset(L, 0); F.world.identity(); F.block = b; F.crowned = k === 'loom' || k === 'wheel';
  crowd.setLook(b, L, F.crowned, 0);
  const hold = { k, m, sg: 0, sa: 0, ey: NaN, at: [0, 0, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
  for (let i = 0; i < 90; i++) F.pose(hold, 1 / 30);
  crowd.setBody(b, F);
  const a = crowd.mesh.instanceMatrix.array, M = [];
  for (let i = 0; i < S.BOXES; i++) M.push(new THREE.Matrix4().fromArray(a, (b * S.BOXES + i) * 16));
  // each face: its plane (normal, distance) and corners
  const faces = [];
  for (let i = 0; i < S.BOXES; i++) {
    const e = M[i].elements; if (e[15] === 0) continue;
    const ax = [new THREE.Vector3(e[0], e[1], e[2]), new THREE.Vector3(e[4], e[5], e[6]), new THREE.Vector3(e[8], e[9], e[10])], c = new THREE.Vector3(e[12], e[13], e[14]);
    for (let q = 0; q < 3; q++) for (const s of [-1, 1]) {
      const n = ax[q].clone().normalize().multiplyScalar(s), o = c.clone().addScaledVector(ax[q], s / 2), u = ax[(q + 1) % 3], v = ax[(q + 2) % 3];
      faces.push({ i, q, s, n, o, u, v });
    }
  }
  for (let x = 0; x < faces.length; x++) for (let y = x + 1; y < faces.length; y++) {
    const A = faces[x], B = faces[y]; if (A.i === B.i) continue;
    if (A.n.dot(B.n) < 0.99999) continue;                                  // (both faces looking the same way: only then both are seen)
    const gap = Math.abs(B.o.clone().sub(A.o).dot(A.n)); if (gap > 0.0008) continue;
    // overlap of the two rectangles, sampled on A
    let hit = 0; const N = 12, un = B.u.lengthSq(), vn = B.v.lengthSq();
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const p = A.o.clone().addScaledVector(A.u, (i + 0.5) / N - 0.5).addScaledVector(A.v, (j + 0.5) / N - 0.5).sub(B.o); if (Math.abs(p.dot(B.u) / un) < 0.5 && Math.abs(p.dot(B.v) / vn) < 0.5) hit++; }
    if (!hit) continue;
    const key = names[A.i] + '/' + names[B.i] + ' ' + ['x', 'y', 'z'][A.q] + (A.s > 0 ? '+' : '-'), r = pairs[key] || (pairs[key] = { cases: 0, maxGap: 0, cover: 0, kinds: new Set() });
    r.cases++; r.maxGap = Math.max(r.maxGap, gap); r.cover = Math.max(r.cover, hit / (N * N)); r.kinds.add(k);
  }
  let lo = 1e9; for (const i of [14, 15]) { const p = new THREE.Vector3(); for (const x of [-0.5, 0.5]) for (const y of [-0.5, 0.5]) for (const z of [-0.5, 0.5]) { p.set(x, y, z).applyMatrix4(M[i]); lo = Math.min(lo, p.y); } }
  if (['frame', 'organ', 'maw', 'wheel', 'echo'].includes(k)) { const q = soles[k] || (soles[k] = [1e9, -1e9]); q[0] = Math.min(q[0], lo); q[1] = Math.max(q[1], lo); }
}
for (const k in pairs) console.log(k + ': ' + pairs[k].cases + ' of 360 figures, planes ' + (pairs[k].maxGap * 1000).toFixed(4) + ' mm apart at most, over ' + Math.round(pairs[k].cover * 100) + ' % of the first face, holds ' + [...pairs[k].kinds].join(' '));
for (const k in soles) console.log('soles ' + k + ': lowest shoe corner ' + soles[k].map((v) => (v * 100).toFixed(1)).join(' .. ') + ' cm from her floor');
const t = S.boxTable(S.standinB(0), S.parseLook(null, 'k'), new Float64Array(S.BOXES * 7));
console.log('table: head front z ' + (t[3] - t[6] / 2) + ', cap front z ' + (t[10] - t[13] / 2) + ' px; cap y ' + (t[9] - t[12] / 2) + '..' + (t[9] + t[12] / 2));
