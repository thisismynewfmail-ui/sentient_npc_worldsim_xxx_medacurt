// H2: a device that breaks or goes dormant with its people let go in the same state push (what the server sends: occ emptied,
// st.broken 1 or st.dorm / st.gr) - is anyone still drawn in it? And a live woman crossing the crowd radius at a broken device.
import { setup } from './env.mjs';
const [, , R, three, data] = process.argv;
const { makeGame, DATA } = await setup(R, three, data);
const hive = DATA.hives.find((h) => h.name === 'v1 large' && h.rot === 0);
const res = {};
const pick = (G, kind) => G.slots.find((w) => w.d.kind === kind && w.w);
const tileOf = (w, v, st, occ) => ({ type: 'hdev', kind: w.d.kind, dev: w.d.id, v, f: w.d.f, occ, pw: st.broken ? 0 : 0.9, st: Object.assign({ on: st.broken ? 0 : 1 }, st), cfg: {}, lk: occ.map((o) => (o ? 'a:c9a27e:3a2a1a:2:6b6458:2:4a4038:2:2a2420:170:0:77' : null)), g: w.d.g });
for (const [name, st] of [['broken', { broken: 1 }], ['dormant', { dorm: 1 }], ['growing back (gr 0.2)', { gr: 0.2 }], ['fault only (control)', { fault: 1 }]]) {
  for (const who of ['standin', 'live']) {
    for (const kind of ['frame', 'maw', 'dynamo']) {
      const G = makeGame(hive, (d, s) => (d.kind === kind ? who : null));
      const w = pick(G, kind), b = w.d.live[w.s][1];
      const at = (d) => { G.cam.position.set(b[0] + d, b[1] + 1.6, b[2]); G.cam.lookAt(b[0], b[1] + 1, b[2]); };
      at(who === 'live' ? 40 : 10);
      for (let i = 0; i < 120; i++) G.frame();
      const before = G.src(w), src0 = G.C.drawn.get(w.key + ':' + w.s) || null;
      // the server lets everyone in it go and sends the state: the live woman's snapshot no longer holds her (she is led away)
      G.mod = (x, s) => { if (x.key === w.key) { delete s.hold; s.pose = null; s.p = [b[0] + 3, b[1], b[2] + 3]; } };
      G.hub.onDeviceState({ t: 'hdev_state', pos: w.d.a, tile: tileOf(w, 5, st, new Array(w.d.slots).fill(null)) });
      const ghost = [];
      for (let i = 0; i < 900; i++) { G.frame(); if (i === 5 || i === 60 || i === 899) { const q = G.src(w); ghost.push([i, q.crowd, G.C.drawn.get(w.key + ':' + w.s) || null, q.live]); } }
      res[name + ' | ' + who + ' | ' + kind] = { before: [before.live, before.crowd, src0], after: ghost };
    }
  }
}
for (const k in res) console.log(k + ' ' + JSON.stringify(res[k]));
// a live woman held in a broken (or dormant) device, the camera crossing her crowd radius out and in
for (const [name, st] of [['broken', { broken: 1 }], ['dormant', { dorm: 1 }]]) {
  const G = makeGame(hive, (d, s) => (d.kind === 'frame' ? 'live' : null));
  const w = pick(G, 'frame'), b = w.d.live[w.s][1];
  const at = (d) => { G.cam.position.set(b[0] + d, b[1] + 1.6, b[2]); G.cam.lookAt(b[0], b[1] + 1, b[2]); };
  const row = {};
  at(10); for (let i = 0; i < 120; i++) G.frame();
  G.hub.onDeviceState({ t: 'hdev_state', pos: w.d.a, tile: tileOf(w, 5, st, [w.id]) });
  for (let i = 0; i < 60; i++) G.frame();
  row['near, broken'] = [G.src(w).live, G.src(w).crowd];
  at(40); for (let i = 0; i < 300; i++) G.frame();
  row['then far (40 m), 5 s'] = [G.src(w).live, G.src(w).crowd];
  // the other way: she was far (the crowd's) when it broke, then the camera comes near
  const G2 = makeGame(hive, (d, s) => (d.kind === 'frame' ? 'live' : null));
  const w2 = pick(G2, 'frame');
  const at2 = (d) => { G2.cam.position.set(b[0] + d, b[1] + 1.6, b[2]); G2.cam.lookAt(b[0], b[1] + 1, b[2]); };
  at2(40); for (let i = 0; i < 120; i++) G2.frame();
  row['far'] = [G2.src(w2).live, G2.src(w2).crowd];
  G2.hub.onDeviceState({ t: 'hdev_state', pos: w2.d.a, tile: tileOf(w2, 5, st, [w2.id]) });
  for (let i = 0; i < 60; i++) G2.frame();
  at2(10); for (let i = 0; i < 300; i++) G2.frame();
  row['far when it broke, then near, 5 s'] = [G2.src(w2).live, G2.src(w2).crowd];
  console.log('live in a ' + name + ' device [live, crowd]: ' + JSON.stringify(row));
}
