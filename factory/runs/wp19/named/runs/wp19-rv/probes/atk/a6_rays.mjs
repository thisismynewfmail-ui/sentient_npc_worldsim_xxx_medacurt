// A6: what a viewer sees of the crowd figure: rays from 26 directions at every hold; where the two nearest hits belong to boxes of
// different colours and lie closer together than the 24-bit depth step at 7.6, 15 and 30 m (near 0.05), the pixel flickers between the two.
const [, , R, three] = process.argv;
const THREE = await import(three);
const S = await import(R + '/js/hollow/standins.js');
const names = ['head', 'cap', 'hair', 'torso', 'waist', 'hips', 'upperArmL', 'upperArmR', 'foreL', 'foreR', 'thighL', 'thighR', 'shinL', 'shinR', 'shoeL', 'shoeR', 'crown'];
const crowd = new S.Crowd(new THREE.MeshBasicMaterial(), 2), b = crowd.alloc();
const step = (z) => z * z / (0.05 * 2 ** 24);                              // metres a step of the depth buffer is at z
const hits = {}; let px = 0;
for (const [k, m] of [['frame', 'endure'], ['berth', 'dream'], ['loom', 'work'], ['memory', 'relive'], ['cradle', 'drift'], ['organ', 'hum'], ['wheel', 'walk'], ['maw', 'terror'], ['echo', 'silence'], ['cocoon', 'wake']]) {
  const L = S.parseLook('a:c9a27e:3a2a1a:3:6b6458:2:4a4038:2:2a2420:167:0:77', 'x');
  const F = new S.Figure(); F.reset(L, 0); F.world.identity(); F.block = b; F.crowned = false; crowd.setLook(b, L, false, 0);
  for (let i = 0; i < 90; i++) F.pose({ k, m, sg: 0, sa: 0, ey: NaN, at: [0, 0, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 }, 1 / 30);
  crowd.setBody(b, F);
  const a = crowd.mesh.instanceMatrix.array, B = [], c = new THREE.Vector3(); let n = 0;
  for (let i = 0; i < S.BOXES; i++) { const M = new THREE.Matrix4().fromArray(a, (b * S.BOXES + i) * 16); if (M.elements[15] === 0) continue; B.push({ i, inv: M.clone().invert() }); c.add(new THREE.Vector3().setFromMatrixPosition(M)); n++; }
  c.multiplyScalar(1 / n);
  for (let el = -1; el <= 1; el++) for (let az = 0; az < 8; az++) {
    const th = az * Math.PI / 4 + 0.13, ph = el * 0.7, dir = new THREE.Vector3(-Math.cos(ph) * Math.sin(th), -Math.sin(ph), -Math.cos(ph) * Math.cos(th));
    const eye = c.clone().addScaledVector(dir, -7.6), right = new THREE.Vector3(0, 1, 0).cross(dir).normalize(), up = dir.clone().cross(right).normalize();
    for (let u = -48; u <= 48; u++) for (let v = -48; v <= 48; v++) {
      const d = dir.clone().multiplyScalar(7.6).addScaledVector(right, u * 0.022).addScaledVector(up, v * 0.022).normalize();
      let t1 = 1e9, i1 = -1, t2 = 1e9, i2 = -1;
      for (const q of B) {
        const o = eye.clone().applyMatrix4(q.inv), dd = d.clone().transformDirection(q.inv), e = q.inv.elements;
        const w = new THREE.Vector3(e[0] * d.x + e[4] * d.y + e[8] * d.z, e[1] * d.x + e[5] * d.y + e[9] * d.z, e[2] * d.x + e[6] * d.y + e[10] * d.z);
        let lo = -1e9, hi = 1e9; for (const ax of ['x', 'y', 'z']) { let p = (-0.5 - o[ax]) / w[ax], r = (0.5 - o[ax]) / w[ax]; if (p > r) [p, r] = [r, p]; lo = Math.max(lo, p); hi = Math.min(hi, r); }
        if (lo > hi || lo < 0) continue;
        if (lo < t1) { t2 = t1; i2 = i1; t1 = lo; i1 = q.i; } else if (lo < t2) { t2 = lo; i2 = q.i; }
      }
      if (i1 < 0) continue; px++;
      if (i2 < 0) continue;
      const g = t2 - t1, key = names[Math.min(i1, i2)] + '/' + names[Math.max(i1, i2)];
      const h = hits[key] || (hits[key] = { a: 0, b: 0, c: 0, gap: 1e9 });
      if (g < step(7.6)) h.a++; if (g < step(15)) h.b++; if (g < step(30)) h.c++; if (g < h.gap) h.gap = g;
    }
  }
}
console.log('pixels of figures looked at', px, '; depth steps (mm) at 7.6 / 15 / 30 m:', [7.6, 15, 30].map((z) => (step(z) * 1000).toFixed(2)).join(' / '));
for (const [k, h] of Object.entries(hits).filter(([, h]) => h.c > 40).sort((a, b) => b[1].c - a[1].c)) console.log('  ' + k.padEnd(20), 'pixels undecided at 7.6 m', h.a, ' 15 m', h.b, ' 30 m', h.c, ' closest', (h.gap * 1000).toFixed(4), 'mm');
