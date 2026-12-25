import fs from 'node:fs';
import { JS } from './head.mjs';
const DV = await import(JS + 'devices.js'), ARM = await import(JS + 'ways_arms.js'), MV = await import(JS + 'ways_movers.js');
const P = '/tmp/claude-0/s/066931837401/scratchpad/ways4-v/plans/', FILE = JSON.parse(fs.readFileSync(P + 'plan_' + process.argv[2] + '.json'));
const r3 = (x) => Math.round(x * 1000) / 1000, D = [];
for (const d of FILE.devs) {
  const K = DV.kindDef(d.kind); if (!K) continue;
  const a = d.a, ox = a[0] + 0.5, oy = a[1], oz = a[2] + 0.5, g = {};
  const f = d.f & 3, yaw = -f * Math.PI / 2;
  // body frames: a seat a cell of sc: its floor centre with the K.seats height (the server's body_at stands on the same row)
  const SC = d.sc && d.sc.length ? d.sc : K.seats.length === 1 ? [[a[0], a[1], a[2], f]] : null; const Y = { loom: 0.625, cradle: -3.6 }[d.kind] || 0.062; if (SC) g.sc = SC.map((c) => [c[0] - a[0], c[1] - a[1] + Y, c[2] - a[2], -(c[3] & 3) * Math.PI / 2]);
  const org = d.hub || d.gut || d.spire; let ax = null;
  if (org) ax = [org[0] + 0.5 - ox, org[1] - oy, org[2] + 0.5 - oz]; else if (d.wheel) ax = [d.wheel[0] - ox, d.wheel[1] - oy, d.wheel[2] - oz]; else if (g.sc && g.sc.length > 1) ax = [0, 1, 2].map((i) => g.sc.reduce((q, e) => q + e[i], 0) / g.sc.length);
  if (ax) g.ax = ax;
  const c = Math.cos(yaw), s = Math.sin(yaw), o = ax ? K.origin : [0, 0, 0], m = ax || [0, 0, 0];
  const dev = { id: d.id, kind: d.kind, K, f, g, pos: a, cos: c, sin: s, ox: ox + m[0] - (o[0] * c + o[2] * s), oy: oy + m[1] - o[1], oz: oz + m[2] - (-o[0] * s + o[2] * c), pick: K.pick, occ: ['p'], pw: 1, seed: 7 };
  if (!ax) { dev.ox = ox; dev.oy = oy; dev.oz = oz; }
  D.push(dev);
}
const byId = new Map(D.map((d) => [d.id, d])), Q = new Float64Array(8), pts = [];
let near = 0;
for (const w of FILE.ways) {
  const path = MV.fillet(w.pts, w.loop); if (!path) continue;
  for (const st of w.st || []) {
    if (!st.dev || st.arm === 'hand') continue;
    const dev = byId.get(st.dev); if (!dev) { console.log(w.m, st.dev, 'NO DEVICE'); continue; }
    Q[0] = st.s; MV.pathAtQ(path, Q);
    const at = [Q[1], Q[2], Q[3]], arm = ARM.planArm(at, [Q[4], Q[5], Q[6]], dev, dev.K, { a: st.arm, do: st.do, seed: 7 });
    if (!arm) { console.log(w.m, w.id, st.dev, st.do, 'NO ARM'); continue; }
    const v = arm.v, h = [v[ARM.HANG], v[ARM.HANG + 1], v[ARM.HANG + 2]];
    if (arm.a !== 'chute') { const io = new Float64Array(6), rec = []; const dir = arm.out ? 1 : -1; ARM.giveJob(arm, dir, 0, 'x', 1); io[0] = 1 / 20; io[1] = 0.9; io[3] = 200; io[4] = 1e9; io[5] = 1; let o = -8;
      for (let i = 0; i < 400; i++) { o += 0.045; io[2] = o; ARM.stepArm(arm, io); for (const [a, b] of [[ARM.ROOT, ARM.ELB], [ARM.ELB, ARM.WRI], [ARM.WRI, ARM.TIP]]) for (let e = 0; e <= 8; e++) rec.push([0, 1, 2].map((c) => +(v[a + c] + (v[b + c] - v[a + c]) * e / 8).toFixed(2))); }
      pts.push({ way: w.id, m: w.m, dev: st.dev, a: arm.a, rec }); }
    // everybody else's space
    const others = []; for (const e of D) if (e !== dev && Math.hypot(e.ox - at[0], e.oy - at[1], e.oz - at[2]) < 14) others.push(...ARM.spaceOf(e, e.K, true).body.map((b) => Object.assign(b, { who: e.id })));
    const hit = {}; for (const b of others) { const n = arm.a === 'chute' ? 0 : ARM.sweepArm(arm, { body: [b], hull: [] }, 1).body; if (n) hit[b.who] = (hit[b.who] || 0) + n; }
    if (arm.a !== 'chute') for (const M of [arm.out && ARM.MOVE_OUT, arm.inn && ARM.MOVE_IN]) if (M) for (let L = 0; L < M.length; L++) {}
    console.log(w.m.padEnd(5), st.dev.padEnd(13), st.do.padEnd(5), arm.a.padEnd(5), 'hangs', (h[1] - at[1]).toFixed(2), 'under the line', 'root y', (v[ARM.ROOT + 1] - dev.oy).toFixed(1), Object.keys(hit).length ? 'IN THE SPACE OF ' + JSON.stringify(hit) : '');
  }
}

fs.writeFileSync(P + 'arms_' + process.argv[2] + '.json', JSON.stringify(pts));
for (const p of pts) if (/loom:1$|orrery:3/.test(p.dev)) { const r = p.rec, q = (i) => r[i]; console.log(p.dev, 'rest: root', q(0), 'elbow', q(8), 'wrist', q(17), 'tip', q(26)); }
{ const p = pts.find((q) => q.dev === 'loom:1'), n = p.rec.length / 27; let el = 0, ti = 0, dz = 0, dt = 0; const seq = []; for (let i = 0; i < n; i++) { const e = p.rec[i * 27 + 8], t = p.rec[i * 27 + 26], inw = (q) => q[2] < -19 && q[1] < -29; if (inw(e)) { el++; dz = Math.max(dz, -19 - e[2]); } if (inw(t)) { ti++; dt = Math.max(dt, -19 - t[2]); } if (i % 10 === 0 && i < 260) seq.push(e.join('/') + ' ' + t.join('/')); }
  console.log('LOOM elbow in the wall', el, 'of', n, 'steps, up to', dz.toFixed(2), 'm deep; claw in the wall', ti, 'up to', dt.toFixed(2)); console.log(seq.join('\n')); }
{ const p = pts.find((q) => q.dev === 'orrery:3'), n = p.rec.length / 27; let c = {}, bad = 0; for (let i = 0; i < n; i++) { let h = false; for (let j = 0; j < 27; j++) { const q = p.rec[i * 27 + j], x = Math.floor(q[0]), y = Math.floor(q[1]); if (x === 66 && (y === -20 || y === -21)) h = true; } if (h) bad++; }
  console.log('ORRERY steps with a link in the catwalk (deck y -21, rail y -20 at x 66)', bad, 'of', n, 'rest elbow', p.rec[8], 'tip', p.rec[26]); }
