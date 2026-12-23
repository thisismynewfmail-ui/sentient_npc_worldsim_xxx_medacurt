// H4: every device kind of every real hive with the tiles the trunk's server really sends (no g: devices.py TILE_V2 False) and,
// as a control, with g: where the crowd seats each stand-in against the server's own body for that slot (1.70 m), and what a
// mixed dynamo (one walker live, two stand-ins) looks like: the distance between any two drawn figures of the device.
import { setup } from './env.mjs';
const [, , R, three, data] = process.argv;
const { makeGame, DATA, THREE } = await setup(R, three, data);
const angd = (a, b) => { let d = (a - b) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; return Math.abs(d); };
const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), eu = new THREE.Euler();
const where = (F) => { F.world.decompose(p, q, sc); eu.setFromQuaternion(q, 'YXZ'); return [p.x, p.y, p.z, eu.y]; };
for (const noG of [true, false]) {
  const per = {};
  for (const hive of DATA.hives) {
    // a camera near each device in turn, everything a stand-in
    const G = makeGame(hive, () => 'standin', { noG });
    for (const w of G.slots) {
      if (!w.w) continue;
      const b = w.d.live[w.s][1];
      G.cam.position.set(b[0] + 3, b[1] + 1.6, b[2] + 3); G.cam.lookAt(b[0], b[1] + 1, b[2]);
      let F = null;
      for (let i = 0; i < 40; i++) { G.frame(); F = G.C.figureAt(w.key, w.s); if (F && F.n > 0) break; }
      const r = per[w.d.kind] || (per[w.d.kind] = { seats: 0, off: 0, worst: 0, worstYaw: 0, none: 0, ex: null });
      if (!F) { r.none++; continue; }
      const at = where(F), d = Math.hypot(at[0] - b[0], at[1] - b[1], at[2] - b[2]), y = angd(at[3], b[3]);
      r.seats++; if (d > 0.02 || y > 0.02) { r.off++; if (!r.ex || d > r.worst) r.ex = hive.name + ' r' + hive.rot + ' ' + w.d.id + ' s' + w.s + ' drawn ' + at.map((v) => +v.toFixed(3)).join(',') + ' server ' + b.map((v) => +v.toFixed(3)).join(','); }
      r.worst = Math.max(r.worst, +d.toFixed(3)); r.worstYaw = Math.max(r.worstYaw, +y.toFixed(3));
    }
  }
  console.log('== tiles ' + (noG ? 'as the trunk sends them (no g)' : 'with g (WP-20 whole tile, not sent today)'));
  for (const k in per) console.log('   ' + k + ' ' + JSON.stringify(per[k]));
}
// a dynamo with one of its three walkers live (near) and the other two stand-ins: do two figures share a place?
for (const noG of [true, false]) for (const liveSlot of [0, 1, 2]) {
  const rows = [];
  for (const hive of DATA.hives) {
    if (!hive.devices.some((d) => d.kind === 'dynamo')) continue;
    const G = makeGame(hive, (d, s) => (d.kind === 'dynamo' ? (s === liveSlot ? 'live' : 'standin') : null), { noG });
    for (const d of hive.devices.filter((x) => x.kind === 'dynamo')) {
      const c = d.live[1][1];
      G.cam.position.set(c[0] + 5, c[1] + 1.6, c[2] + 5); G.cam.lookAt(c[0], c[1] + 1, c[2]);
      for (let i = 0; i < 90; i++) G.frame();
      const ws = G.slots.filter((w) => w.d === d), pts = [];
      for (const w of ws) {
        const src = G.src(w);
        if (src.live) pts.push(['live s' + w.s, src.e.obj.position.x, src.e.obj.position.y, src.e.obj.position.z]);
        else if (src.F) { const a = where(src.F); pts.push(['stand-in s' + w.s, a[0], a[1], a[2]]); }
      }
      let min = 1e9, who = '';
      for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) {
        const dd = Math.hypot(pts[i][1] - pts[j][1], pts[i][2] - pts[j][2], pts[i][3] - pts[j][3]); if (dd < min) { min = dd; who = pts[i][0] + ' / ' + pts[j][0]; } }
      rows.push(hive.name + ' r' + hive.rot + ': ' + pts.length + ' drawn, closest ' + min.toFixed(2) + ' m (' + who + ')');
    }
  }
  console.log('-- one walker live, slot ' + liveSlot + ', ' + (noG ? 'no g' : 'with g') + '\n     ' + rows.join('\n     '));
}
