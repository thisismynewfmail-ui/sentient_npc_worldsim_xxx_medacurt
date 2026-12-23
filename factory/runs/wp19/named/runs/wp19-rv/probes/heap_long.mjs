// The crowd's heap a frame over a long run (minutes, not one window): the first verifier's mixed floor, no profiler;
// B/frame in windows of 50 frames, the median and the mean of each 1000 frames, the reading's own cost taken off.
const R = process.argv[2];
const MODE = process.argv[3] || 'mixed', N = +(process.argv[5] || 24000), PROF = process.argv[6] === 'prof';
const THREE = await import('file://' + process.argv[4]);
const S = await import(R + '/js/hollow/standins.js');
const HUB = await import(R + '/js/hollow/index.js');
const v8 = await import('node:v8');
const hex = (n) => ('00000' + (n >>> 0).toString(16)).slice(-6);
const scene = new THREE.Scene();
const game = { link: { send() {} }, world: { lightAt: () => [15, 0], get: () => 0, getMeta: () => 0 }, env: { daylight: 1 }, scene,
  settings: { gameplay: { show_names: true } }, admin: { active: false }, reg: { clothes: {} }, entities: { map: new Map(), apps: new Map() } };
const devs = new Map();
const devices = { devs, devAt: (x, y, z) => devs.get(x + ',' + y + ',' + z) || null };
const hub = Object.create(HUB.Hollow.prototype);
Object.assign(hub, { game, _errs: new Set(), devices, _tiles: new Map(), _cf: { p: new THREE.Vector3(), yaw: NaN }, _sv: new THREE.Vector3() });
hub.kindDef = () => null;
hub.standins = new S.Standins(game, hub, {});
hub.parts = [hub.standins];
game.hollow = hub;
const kinds = MODE === 'mixed' ? ['frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'maw', 'echo', 'berth', 'dynamo'] : MODE.split(',');
for (let i = 0; i < 40; i++) {
  const k = kinds[i % kinds.length], n = k === 'dynamo' ? 3 : 1;
  const occ = Array.from({ length: n }, (_, s) => 'a' + i + 's' + s);
  const pos = [(i % 8) * 4, 60, -6 - Math.floor(i / 8) * 4], key = pos.join(',');
  devs.set(key, { key, kind: k, pos, f: i % 4, yaw: 0, occ: occ.concat(k === 'dynamo' ? [] : ['b' + i, 'c' + i]).slice(0, Math.max(n, 3)), vis: { grp: { visible: true } },
    light: [0.6, 0.4], st: {}, pw: 1, mid: new THREE.Vector3(pos[0] + 0.5, pos[1] + 1, pos[2] + 0.5), fSet: true, v: 1,
    lk: ['a:' + hex(0xc0a080 + i) + ':3a2a1a:' + (i % 4) + ':6b6458:' + (i % 3) + ':4a4038:' + (i % 3) + ':2a2420:16' + (i % 10) + ':' + ((i % 7) - 3) + ':' + (500 + i), null, 'junk'] });
}
const cam = new THREE.PerspectiveCamera(70, 800 / 600, 0.05, 1200);
cam.position.set(14, 62, 2); cam.lookAt(14, 61, -12); cam.updateMatrixWorld();
const step = () => hub.update(1 / 60, cam);
const space = () => { for (const s of v8.getHeapSpaceStatistics()) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
const med = (a) => { const s = a.slice().sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : -1; };
// the reading's own
const own = [];
for (let k = 0; k < 60; k++) { const a = space(); const b = space(); if (b >= a) own.push((b - a) / 50); }
const o = med(own);
const rows = [];
const F = Math.floor(N / 1000);
for (let t = 0; t < F; t++) {
  const d = [];
  for (let k = 0; k < 20; k++) { const a = space(); for (let i = 0; i < 50; i++) step(); const b = space(); if (b >= a) d.push((b - a) / 50 - o); }
  rows.push([t, Math.round(med(d)), Math.round(d.reduce((x, y) => x + y, 0) / Math.max(1, d.length)), Math.round(Math.max(...d))]);
}
console.log(JSON.stringify({ mode: MODE, figs: hub.standins.figs.size, own: o, rows_thousand_median_mean_max: rows }));
if (PROF) {
  const inspector = await import('node:inspector');
  const session = new inspector.Session();
  session.connect();
  const post = (m, p) => new Promise((res, rej) => session.post(m, p || {}, (e, r) => (e ? rej(e) : res(r))));
  await post('HeapProfiler.enable');
  await post('HeapProfiler.startSampling', { samplingInterval: 64, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true });
  const d = [];
  for (let k = 0; k < 60; k++) { const a = space(); for (let i = 0; i < 50; i++) step(); const b = space(); if (b >= a) d.push((b - a) / 50 - o); }
  await post('HeapProfiler.stopSampling');
  console.log('under the sampling profiler: median ' + Math.round(med(d)) + ' B/frame');
  const e = [];
  for (let k = 0; k < 60; k++) { const a = space(); for (let i = 0; i < 50; i++) step(); const b = space(); if (b >= a) e.push((b - a) / 50 - o); }
  console.log('after it: median ' + Math.round(med(e)) + ' B/frame');
}
