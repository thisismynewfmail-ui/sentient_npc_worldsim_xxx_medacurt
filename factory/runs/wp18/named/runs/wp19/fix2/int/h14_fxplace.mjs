// H14: an effect that makes a held woman flinch (hollow_strike, _scream, _startle, _arc): which places in `pos` reach her - live and
// stand-in - and which reach the machine itself (devices.js onFx: the nearest device within 4 m). The places the device branches send.
import { setup } from './env.mjs';
const [, , R, three, data] = process.argv;
const { makeGame, DATA } = await setup(R, three, data);
const hive = DATA.hives.find((h) => h.name === 'v1 large' && h.rot === 0), d = hive.devices.find((x) => x.kind === 'frame');
const places = { 'the anchor cell (+0.5, +0.5, +0.5)': [0.5, 0.5, 0.5], 'Lung: anchor +1.0 m up': [0.5, 1.0, 0.5], 'Ganglion: anchor +1.6 m up': [0.5, 1.6, 0.5], 'her body (Carousel)': null };
for (const who of ['live', 'standin']) for (const [name, off] of Object.entries(places)) {
  const G = makeGame({ devices: [d] }, () => who, { noG: true }), w = G.slots[0], b = d.live[0][1];
  G.cam.position.set(b[0] + 6, b[1] + 1.6, b[2] + 2); G.cam.lookAt(b[0], b[1] + 1, b[2]);
  for (let i = 0; i < 60; i++) G.frame();
  let told = 0; const dev = G.devOf(w), D = G.D, kick0 = G.hub.kickAt.bind(G.hub); let n = 0;
  G.hub.kickAt = (...a) => { const r = kick0(...a); n += r; return r; };
  const c0 = D._list ? 1 : 0;
  const pos = off ? [d.a[0] + off[0], d.a[1] + off[1], d.a[2] + off[2]] : b.slice(0, 3);
  // the machine's side: devices.js picks the nearest device within 4 m of pos
  const m = dev.mid, dist = m ? Math.hypot(m.x - pos[0], m.y - pos[1], m.z - pos[2]) : NaN;
  G.hub.onFx({ t: 'fx', kind: 'hollow_strike', pos }); G.frame();
  const e = G.E.map.get(w.id), F = G.C.figureAt(w.key, w.s);
  console.log(who + ', ' + name + ': women kicked ' + n + ', her hold\'s kick ' + (who === 'live' ? e && e._kick : F && F.hold && F.hold.kick) + '; device middle ' + dist.toFixed(2) + ' m from pos' + (c0 ? '' : ' (no list)'));
}
