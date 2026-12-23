import fs from 'node:fs';
import { openClient, aim } from './client.mjs';
const O = '/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a/', data = JSON.parse(fs.readFileSync(O + 'cap/data.json', 'utf8'));
const C = await openClient({ web: process.env.WEB, place: O + 'cap/hive2.bin', data, w: 320, h: 180, log: () => {} });
const s = aim([1268.6, 65.62, 1514.8], [1275, 68.6, 1521]); C.shot(s, null, 40);
const U = C.world.materials.shared;
console.log('daylight', U.uDaylight.value, 'amb', U.uAmbColor.value, 'sun', U.uSunColor.value, 'min', U.uMinLight.value);
for (let z = 1514; z <= 1526; z += 1) { let r = ''; for (let x = 1268; x <= 1281; x++) r += String(C.world.lightAt(x, 64, z)[0]).padStart(3); console.log(z, r); }
for (let y = 78; y >= 63; y--) console.log(y, C.data ? '' : '', JSON.stringify(C.world.lightAt(1274, y, 1520)), JSON.stringify(C.world.lightAt(1275, y, 1521)));
// the floor's own vertices
const a = C.world.chunks.get((1274 >> 4) + ',' + (1520 >> 4)); console.log('chunk keys', Object.keys(a).join(' '));
let found = 0;
C.scene.traverse((o) => { const g = o.geometry; if (!g || !g.attributes.aLight || found > 12) return; const P = g.attributes.position, L = g.attributes.aLight; o.updateMatrixWorld(true); const e = o.matrixWorld.elements;
  for (let i = 0; i < P.count && found <= 12; i++) { const x = P.getX(i) + e[12], y = P.getY(i) + e[13], z = P.getZ(i) + e[14]; if (Math.abs(y - 64) < 0.02 && x >= 1274 && x <= 1276 && z >= 1520 && z <= 1522) { found++; console.log('vertex', x, y, z, 'light', L.getX(i), L.getY(i), L.getZ(i), L.getW(i), L.normalized, L.array.constructor.name); } } });
process.exit(0);
