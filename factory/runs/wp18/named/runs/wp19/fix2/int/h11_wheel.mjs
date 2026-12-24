// H11: the wheel only: every dynamo of the 14 real hives (every rotation): each stand-in against the server's body for its slot, with
// the tile as sent today (no g); and one walker live at a time: how near two figures come.
import { setup } from './env.mjs';
const [, , R, three, data] = process.argv;
const { makeGame, DATA, THREE } = await setup(R, three, data);
const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
let seats = 0, off = 0, worst = 0, near = 1e9, pairs = 0, empty = 0; const rots = new Set();
for (const hive of DATA.hives) for (const d of hive.devices.filter((x) => x.kind === 'dynamo')) for (const liveSlot of [-1, 0, 2]) {
  const G = makeGame({ devices: [d] }, (x, s) => (s === liveSlot ? 'live' : 'standin'), { noG: true });
  const c = d.live[1][1]; G.cam.position.set(c[0] + 5, c[1] + 1.6, c[2] + 5); G.cam.lookAt(c[0], c[1] + 1, c[2]);
  for (let i = 0; i < 70; i++) G.frame();
  const pts = [];
  for (const w of G.slots) {
    const s = G.src(w), b = w.d.live[w.s][1]; let x, y, z;
    if (s.live) { x = s.e.obj.position.x; y = s.e.obj.position.y; z = s.e.obj.position.z; } else if (s.F) { s.F.world.decompose(p, q, sc); x = p.x; y = p.y; z = p.z; } else { empty++; continue; }
    pts.push([x, y, z]);
    if (liveSlot < 0) { seats++; const e = Math.hypot(x - b[0], y - b[1], z - b[2]); worst = Math.max(worst, e); if (e > 0.02) off++; }
  }
  rots.add(d.f); if (liveSlot >= 0) for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) { pairs++; near = Math.min(near, Math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1], pts[i][2] - pts[j][2])); }
}
console.log('dynamos facing ' + [...rots].sort().join(',') + ': stand-ins ' + seats + ', over 2 cm from their place ' + off + ', worst ' + worst.toFixed(3) + ' m; with one walker live the two nearest figures stand ' + near.toFixed(2) + ' m apart (' + pairs + ' pairs); places without a figure ' + empty);
