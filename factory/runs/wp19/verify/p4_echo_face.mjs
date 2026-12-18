// Probe 4: the echo's stand-ins and the face layer they wear (bio_face3 is the open-mouthed one: textures.js bioFace k 3
// draws a filled ellipse at the mouth). Echo stand-ins of seeds 0..7: the face layer in the crowd's buffer for the head.
const R = process.argv[2];
const THREE = await import('file://' + process.argv[3]);
const S = await import(R + '/js/hollow/standins.js');
const HUB = await import(R + '/js/hollow/index.js');
const scene = new THREE.Scene();
const game = { link: { send() {} }, world: { lightAt: () => [15, 0], get: () => 0, getMeta: () => 0 }, env: { daylight: 1 }, scene,
  settings: { gameplay: {} }, admin: { active: false }, reg: { clothes: {} }, entities: { map: new Map(), apps: new Map() } };
const devs = new Map();
const hub = Object.create(HUB.Hollow.prototype);
Object.assign(hub, { game, _errs: new Set(), devices: { devs, devAt: (x, y, z) => devs.get(x + ',' + y + ',' + z) || null }, _tiles: new Map(),
  _cf: { p: new THREE.Vector3(), yaw: NaN }, _sv: new THREE.Vector3() });
hub.kindDef = () => null;
hub.standins = new S.Standins(game, hub, {});
hub.parts = [hub.standins];
for (let i = 0; i < 8; i++) {
  const pos = [i * 3, 60, -6], key = pos.join(',');
  devs.set(key, { key, kind: 'echo', pos, f: 0, occ: ['n' + i], vis: { grp: { visible: true } }, light: [0.6, 0.4], st: {}, pw: 1,
    mid: new THREE.Vector3(pos[0] + 0.5, 61, -5.5), lk: ['a:c9a27e:3a2a1a:2:6b6458:2:4a4038:2:2a2420:165:0:' + (1000 + i)] });
}
const cam = new THREE.PerspectiveCamera(70, 1, 0.05, 500); cam.position.set(10, 62, 2); cam.lookAt(10, 61, -6); cam.updateMatrixWorld();
for (let i = 0; i < 5; i++) hub.update(1 / 60, cam);
const ip = hub.standins.crowd.ip.array, res = [];
for (let i = 0; i < 8; i++) {
  const F = hub.standins.figureAt(i * 3 + ',60,-6', 0);
  res.push({ seed: F.look.seed, mode: F.hold.m, faceLayer: ip[(F.block * S.BOXES + 0) * 4 + 1] });
}
console.log(JSON.stringify(res));
