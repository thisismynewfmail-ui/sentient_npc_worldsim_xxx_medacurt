// H5: no jump. For every kind of a real hive, three heights, the tiles as the trunk sends them (no g) and with g: where the
// figure that draws her stands, frame by frame, through every hand-over: model -> crowd (walking out past R + 4), crowd -> model
// (coming back), model -> stand-in and back (she leaves the snapshot near), crowd -> stand-in and back (far). Reported: the
// largest move of her drawn place (m) and turn (rad) in one frame at the hand-over (she does not move herself).
import { setup } from './env.mjs';
const [, , R, three, data] = process.argv;
const { makeGame, DATA, THREE } = await setup(R, three, data);
const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), eu = new THREE.Euler();
const angd = (a, b) => { let d = (a - b) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; return Math.abs(d); };
const place = (G, w) => {
  const s = G.src(w);
  if (s.live && s.crowd) return ['both'];
  if (s.live) return ['model', s.e.obj.position.x, s.e.obj.position.y, s.e.obj.position.z, s.e.obj.rotation.y];
  if (s.crowd) { s.F.world.decompose(p, q, sc); eu.setFromQuaternion(q, 'YXZ'); return [s.e ? 'crowd' : 'stand-in', p.x, p.y, p.z, eu.y]; }
  return ['nobody'];
};
const out = {};
for (const noG of [true, false]) for (const hname of ['v1 large r0', 'v2 harvest medium r1']) {
  const hive = DATA.hives.find((h) => h.name + ' r' + h.rot === hname);
  const kinds = [...new Set(hive.devices.filter((d) => d.slots > 0).map((d) => d.kind))];
  for (const kind of kinds) for (const hi of [0, 1, 2]) {
    const G = makeGame(hive, (d, s) => (d.kind === kind ? 'live' : null), { noG, hi });
    const d = hive.devices.find((x) => x.kind === kind), ws = G.women.filter((w) => w.d === d);
    const c = d.live[0][hi];
    const at = (m) => { G.cam.position.set(c[0] + m * 0.8, c[1] + 1.6, c[2] + m * 0.6); G.cam.lookAt(c[0], c[1] + 1, c[2]); };
    const last = new Map();
    const step = (tag, n) => {
      for (let i = 0; i < n; i++) {
        G.frame();
        for (const w of ws) {
          const now = place(G, w), was = last.get(w.id);
          if (was && was.length > 1 && now.length > 1 && was[0] !== now[0]) {
            const mv = Math.hypot(now[1] - was[1], now[2] - was[2], now[3] - was[3]), tn = angd(now[4], was[4]);
            const k = (noG ? 'no g' : 'g') + ' | ' + was[0] + ' -> ' + now[0], r = out[k] || (out[k] = {});
            const key = kind + '@' + [1.5, 1.7, 1.92][hi], v = r[key] || (r[key] = [0, 0, 0]);
            v[0] = Math.max(v[0], +mv.toFixed(3)); v[1] = Math.max(v[1], +tn.toFixed(3)); v[2]++;
          } else if (was && now[0] !== was[0] && now.length === 1) { const k = (noG ? 'no g' : 'g') + ' | ' + was[0] + ' -> ' + now[0], r = out[k] || (out[k] = {}); const key = kind; r[key] = (r[key] || 0) + 1; }
          last.set(w.id, now);
        }
      }
    };
    const leave = () => { for (const w of ws) G.live.delete(w.id); }, back = () => { for (const w of ws) G.live.add(w.id); };
    at(8); step('near', 90);
    at(44); step('out', 60); at(8); step('in', 60);
    leave(); step('left near', 60); back(); step('back near', 60);
    at(44); step('out', 60); leave(); step('left far', 60); back(); step('back far', 60);
  }
}
for (const k in out) {
  const rows = Object.entries(out[k]).filter(([, v]) => Array.isArray(v));
  const big = rows.filter(([, v]) => v[0] > 0.02 || v[1] > 0.02).map(([n, v]) => n + ' ' + v[0] + ' m/' + v[1]);
  const max = rows.reduce((a, [, v]) => Math.max(a, v[0]), 0);
  console.log(k + ': ' + rows.length + ' kind/heights, largest ' + max + ' m; over 2 cm or 0.02 rad: ' + (big.length ? big.join(', ') : 'none') + (rows.length < Object.keys(out[k]).length ? ' | gaps ' + JSON.stringify(Object.fromEntries(Object.entries(out[k]).filter(([, v]) => !Array.isArray(v)))) : ''));
}
