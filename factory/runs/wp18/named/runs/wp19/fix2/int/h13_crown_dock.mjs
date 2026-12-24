// H13: F10 (a crowd woman's crown is her own) and F11 (a capsule's launch and dock) on the merged game: the real hub, manager v2,
// crowd and people. Crown: every kind, near and far, on, off, on again, and a crown worn where the kind has none. Dock: a trip, a
// reroute, a re-sent trip, goods, junk lengths, two trips at once, a passenger gone before it ends, a far (crowd-drawn) passenger.
import { setup } from './env.mjs';
const [, , R, three, data] = process.argv;
const { makeGame, DATA, S } = await setup(R, three, data);
const hive = DATA.hives.find((h) => h.name === 'v1 large' && h.rot === 0);
const box16 = (G, F) => { if (!F || !(F.block >= 0)) return null; const a = G.C.crowd.mesh.instanceMatrix.array, o = (F.block * S.BOXES + 16) * 16; for (let i = 0; i < 16; i++) if (a[o + i] !== 0) return true; return false; };
const rows = {};
for (const kind of [...new Set(hive.devices.filter((d) => d.slots > 0).map((d) => d.kind))]) {
  const d = hive.devices.find((x) => x.kind === kind), G = makeGame({ devices: [d] }, () => 'live', { noG: true }), w = G.women[0], c = d.live[0][1];
  let crown = true; G.mod = (x, s) => { if (crown) s.crown = [1, 0]; };
  const at = (m) => { G.cam.position.set(c[0] + m, c[1] + 1.6, c[2] + 2); G.cam.lookAt(c[0], c[1] + 1, c[2]); };
  const run = (n) => { let wrong = 0; for (let i = 0; i < n; i++) { G.frame(); if (i > 8) { const s = G.src(w); if (s.crowd && box16(G, s.F) !== crown) wrong++; } } const s = G.src(w); return [s.live ? 'model' : s.crowd ? 'crowd' : 'nobody', s.crowd ? box16(G, s.F) : null, wrong]; };
  at(40); const on = run(90); crown = false; const off = run(60); crown = true; const again = run(60); at(8); run(60); crown = false; run(30); at(40); const later = run(60);
  const G2 = makeGame({ devices: [d] }, () => 'standin', { noG: true }); G2.cam.position.set(c[0] + 6, c[1] + 1.6, c[2] + 2); G2.cam.lookAt(c[0], c[1] + 1, c[2]); for (let i = 0; i < 60; i++) G2.frame();
  rows[kind] = { on, off, again, 'off while near, then far': later, standin: box16(G2, G2.C.figureAt(G2.slots[0].key, 0)), errs: [G.C.errors, G.hub._errs.size] };
}
for (const k in rows) console.log(k + ' ' + JSON.stringify(rows[k]));
// ---- the dock
const d = hive.devices.find((x) => x.kind === 'frame'), dd = hive.devices.filter((x) => x.kind === 'frame')[1];
const trip = (title, far, plan, secs = 32) => {
  const G = makeGame({ devices: [d, dd] }, () => 'live', { noG: true }), w = G.women[0], w2 = G.women.find((x) => x.d === dd), c = d.live[0][1];
  G.cam.position.set(c[0] + (far ? 40 : 6), c[1] + 1.6, c[2] + 2); G.cam.lookAt(c[0], c[1] + 1, c[2]);
  for (let i = 0; i < 90; i++) G.frame();
  const log = [], seen = new Map(), E = G.E, k0 = E.kick.bind(E); let t = 0, inHold = 0;
  E.kick = (id, name) => { const r = k0(id, name); log.push([id === w.id ? 'A' : id === w2.id ? 'B' : String(id).slice(0, 6), name, +t.toFixed(2), r]); return r; };
  for (let i = 0; i < secs * 60; i++) {
    for (const [at, m] of plan) if (Math.abs(at - t) < 1e-6 || (at > t - 1 / 60 && at <= t)) { if (!seen.has(m)) { seen.set(m, 1); if (typeof m === 'function') m(G, w); else G.hub.onFx(Object.assign({ t: 'fx', kind: 'hollow_capsule' }, m, { nid: m.nid === 'A' ? w.id : m.nid === 'B' ? w2.id : m.nid })); } }
    G.frame(); t += 1 / 60;
    if (far) { const F = G.C.figureAt(w.key, w.s); if (F && F.hold && F.hold.kick === 'dock') inHold++; }
  }
  console.log(title + ': ' + JSON.stringify(log) + (far ? ' dock in the crowd figure\'s hold ' + inHold + ' frames' : '') + ' errs ' + JSON.stringify([[...G.hub._errs].slice(0, 2), G.C.errors, G.hub._docks ? G.hub._docks.size : 0]));
};
trip('a trip of 8 s', false, [[1, { id: 1, nid: 'A', from: [0, 0], to: [5, 5], dur: 8 }]]);
trip('the same, drawn by the crowd', true, [[1, { id: 1, nid: 'A', from: [0, 0], to: [5, 5], dur: 8 }]]);
trip('rerouted at 4 s (from null, 10 s more)', false, [[1, { id: 1, nid: 'A', from: [0, 0], dur: 8 }], [4, { id: 1, nid: 'A', from: null, dur: 10 }]]);
trip('sent twice in one tick', false, [[1, { id: 1, nid: 'A', from: [0, 0], dur: 8 }], [1, { id: 1, nid: 'A', from: [0, 0], dur: 8 }]]);
trip('two at once', false, [[1, { id: 1, nid: 'A', from: [0, 0], dur: 8 }], [2, { id: 2, nid: 'B', from: [0, 0], dur: 5 }]]);
trip('goods (nobody in it)', false, [[1, { id: 'goods:h:1', nid: null, from: [0, 0], dur: 8 }]]);
trip('lengths: 1 s and 90 s', false, [[1, { id: 1, nid: 'A', from: [0, 0], dur: 1 }], [2, { id: 2, nid: 'B', from: [0, 0], dur: 90 }]]);
trip('junk lengths', false, [NaN, 'x', '', '  ', null, undefined, {}, [], Infinity, true].map((dur, i) => [1 + i, { id: 10 + i, nid: 'B', from: null, dur }]));
trip('a passenger gone before it ends', false, [[1, { id: 1, nid: 'A', from: [0, 0], dur: 8 }], [3, (G, w) => { G.live.delete(w.id); }]]);
trip('disposed before it ends', false, [[1, { id: 1, nid: 'A', from: [0, 0], dur: 8 }], [3, (G) => { G.hub.dispose(); }]], 14);
