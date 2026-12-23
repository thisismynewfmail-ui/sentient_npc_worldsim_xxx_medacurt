// which way does each sleeper's face turn (device-local x), and how low does her head box reach under the hide?
import { CFG, THREE, dev, game, M, demo, out, sit, run } from './_device.mjs';
M.seats.forEach((_, s) => sit(s, 1.67, 'slim'));
dev.st = demo.st; const r = {}, v = new THREE.Vector3(), q = new THREE.Quaternion();
for (const mode of ['talk', 'doze']) {
  run(mode, 0, 0, 80); const acc = {};
  run(mode, 0, 0, 400, () => { for (const e of game.entities.map.values()) { e.obj.updateMatrixWorld(true); v.set(0, 0, -1).transformDirection(e.model.j.head.matrixWorld);
    const lx = v.x * dev.cos - v.z * dev.sin; (acc[e.s] = acc[e.s] || []).push(+lx.toFixed(2)); } });
  r[mode] = Object.fromEntries(Object.entries(acc).map(([k, a]) => [k, [Math.min(...a), Math.max(...a)]]));
}
r.yaw = [dev.yaw, dev.cos, dev.sin]; r.beds = {}; for (const e of game.entities.map.values()) r.beds[e.s] = +(((e.obj.position.x - dev.ox) * dev.cos - (e.obj.position.z - dev.oz) * dev.sin)).toFixed(2);
console.log(JSON.stringify(r));
