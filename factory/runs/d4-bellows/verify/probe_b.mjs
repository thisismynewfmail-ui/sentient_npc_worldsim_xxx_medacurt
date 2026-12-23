import { CFG, THREE, D, dev, game, M, K, slot, out, LOOKS, sit, run } from './_device.mjs';
{ const o = D.seatOf.bind(D); let H = 1.7; D.seatOf = (d, s, w) => { const y = o(d, s, w); const e = game.entities.map.get('w' + s); w.z += -0.7425 * ((e ? e.h : 1.7) - 1.7) * 1; return y; }; }

const L = (n, ...a) => console.error(n, ...a);
const f3 = (v) => [v.x, v.y, v.z].map((x) => +x.toFixed(3)).join(',');
sit(0, 1.67, 'slim'); run('endure', 0, 0, 5); const v = dev.vis, R = v.rings;
const loc = (j, m, p = [0, 0, 0]) => D._toLocal(dev, m.j[j].localToWorld(new THREE.Vector3(...p)), new THREE.Vector3());
const T = v.thread;
for (const h of [1.5, 1.67, 1.92]) for (const look of ['slim', 'broad and long-haired', 'long skirt', 'dress']) for (const md of [['endure', 0, 0], ['struggle', 1, 0], ['panic', 1, 0]]) {
  const e = sit(0, h, look); run(md[0], md[1], md[2], 60);
  const m = e.model; m.group.updateWorldMatrix(true, true);
  const M4 = new THREE.Matrix4(), bad = [], hoopGap = [];
  for (let i = 0; i < 65; i++) { R.getMatrixAt(i, M4); if (Math.abs(M4.determinant()) < 1e-9) bad.push(i); }
  if (look === 'slim' && md[0] === 'endure') {
    L('H', h, 'zero rings', bad.join(' '), 'nR', R.count);
    for (const j of ['head', 'shoulderL', 'elbowL', 'wristL', 'elbowR', 'kneeL', 'ankleL', 'hipL']) L('  ', j, f3(loc(j, m)));
    L('   thread end', f3(v.elbow), 'port', f3(v.port), 'B', JSON.stringify({ aw: m.B.armW, ad: m.B.armD, ua: m.B.upperArm, la: m.B.lowerArm, cw: m.B.chestW, cd: m.B.chestD }), 's', m.s);
  }
  // how much of the line from elbow to port lies inside her boxes
  const inv = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Vector3(), hits = {};
  const a = v.elbow.clone(), b = v.port;
  m.group.traverse((o) => { if (!o.isMesh || !o.geometry.userData.boxes) return; for (let q = o; q; q = q.parent) if (!q.visible) return;
    inv.copy(o.matrixWorld).invert(); let nm = o; while (nm && !m.j[nm.name]) nm = nm.parent;
    for (const bx of o.geometry.userData.boxes) { if (Math.min(...bx.s) < 0.35) continue;
      for (let i = 2; i <= 40; i++) { P.lerpVectors(a, b, i / 40); P.y -= 0.04 * 4 * (i / 40) * (1 - i / 40); Q.copy(P); D._toWorld(dev, Q); Q.applyMatrix4(inv);
        if (bx.rot) continue;
        if ([['x', 0], ['y', 1], ['z', 2]].every(([k, n]) => Math.abs(Q[k] - bx.c[n]) < bx.s[n] / 2)) { const k = nm ? nm.name : '?'; (hits[k] = hits[k] || new Set()).add(i); } } } });
  L(h, look, md[0], 'line inside her:', Object.entries(hits).map(([k, s]) => k + ' ' + s.size + '/39').join(' ') || 'none');
}
// states
const st = dev.st; for (const [n, s] of [['whole', { punct: 0, back: 0 }], ['punct', { punct: 1, back: 0 }], ['back', { punct: 0, back: 1 }]]) { Object.assign(st, { wv: 1, pr: 1, fl: 0.56 }, s); run('endure', 0, 0, 900); L(n, 'uLevel', v.fluid.uLevel.toFixed(3), 'uI', v.fluid.uI.toFixed(3), 'glass', v.glass.visible); }
// squeeze: amplitude of radius over a wave
st.punct = 0; st.back = 0; const rad = []; const A = R.instanceMatrix.array; run('endure', 0, 0, 200, () => rad.push(Math.hypot(A[0], A[1], A[2]))); L('sleeve ring 0 radius mm', (Math.min(...rad) * 1000).toFixed(1), (Math.max(...rad) * 1000).toFixed(1));
const pp = []; for (const p of [0, 0.3, 1]) { st.pr = p; run('endure', 0, 0, 200); const q = []; run('endure', 0, 0, 100, () => q.push(Math.hypot(A[0], A[1], A[2]))); pp.push(p + ':' + ((Math.max(...q) - Math.min(...q)) * 1000).toFixed(2)); } L('squeeze mm by pressure', pp.join(' '));
const ta = T.geometry ? T.geometry.attributes.aT : (T.mesh && T.mesh.geometry.attributes.aT); if (ta) L('thread aT max', Math.max(...ta.array)); else L('thread keys', Object.keys(T));
L('errors', out.errors.length);
console.log(JSON.stringify({ ok: 1 }));
