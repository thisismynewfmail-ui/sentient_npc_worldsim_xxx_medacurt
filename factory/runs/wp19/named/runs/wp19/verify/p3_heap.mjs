// Probe 3: where does the crowd's per-frame heap growth come from? A floor of 40 devices of the ten v1 kinds (120
// figures), as the suite builds it; the sampling heap profiler attributes what is allocated in 3000 frames once warm.
const R = process.argv[2];
const MODE = process.argv[3] || 'mixed';
const THREE = await import(R + '/js/hollow/../../js/hollow/standins.js').then(() => import('file://' + process.argv[4]));
const S = await import(R + '/js/hollow/standins.js');
const HUB = await import(R + '/js/hollow/index.js');
const inspector = await import('node:inspector');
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
const kinds = MODE === 'mixed' ? ['frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'maw', 'echo', 'berth', 'dynamo'] : [MODE];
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
for (let i = 0; i < 3000; i++) step();
const space = () => { for (const s of v8.getHeapSpaceStatistics()) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
// plain measurement
const d = [];
for (let k = 0; k < 20; k++) { const a = space(); for (let i = 0; i < 50; i++) step(); const b = space(); if (b >= a) d.push((b - a) / 50); }
d.sort((x, y) => x - y);
const session = new inspector.Session();
session.connect();
const post = (m, p) => new Promise((res, rej) => session.post(m, p || {}, (e, r) => (e ? rej(e) : res(r))));
await post('HeapProfiler.enable');
await post('HeapProfiler.startSampling', { samplingInterval: 64, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true });
for (let i = 0; i < 3000; i++) step();
const { profile } = await post('HeapProfiler.stopSampling');
const sites = new Map();
const walk = (n, stack) => {
  const fr = n.callFrame, here = (fr.functionName || '(anon)') + ' ' + fr.url.split('/').slice(-1)[0] + ':' + (fr.lineNumber + 1) + ':' + (fr.columnNumber + 1);
  if (n.selfSize > 0) sites.set(here, (sites.get(here) || 0) + n.selfSize);
  for (const c of n.children) walk(c, stack);
};
walk(profile.head, []);
const top = [...sites.entries()].sort((a, b) => b[1] - a[1]).slice(0, 14).map(([k, v]) => [k, Math.round(v / 3000) + ' B/frame']);
console.log(JSON.stringify({ mode: MODE, figs: hub.standins.figs.size, medianBperFrame: d[Math.floor(d.length / 2)], top }, null, 1));
