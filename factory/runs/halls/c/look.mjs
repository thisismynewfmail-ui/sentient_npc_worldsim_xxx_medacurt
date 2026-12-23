// WEB=<worktree>/web node --import <A's three_hook> look.mjs --hv <dir> --out <dir> --shots a,b,c* [--halls id,id|great|none] [--size 960x540] [--q 1|0.45] [--hour 13]
import fs from 'node:fs';
import path from 'node:path';
import { openClient, aim } from '/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/a/tools/client.mjs';
const A = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const [w, h] = (A.size || '960x540').split('x').map(Number), web = process.env.WEB, HERE = path.dirname(new URL(import.meta.url).pathname);
const data = JSON.parse(fs.readFileSync(path.join(A.hv, 'data.json'), 'utf8')), SH = JSON.parse(fs.readFileSync(A.file || path.join(HERE, 'shots.json'), 'utf8'));
const t0 = Date.now(), T = () => ((Date.now() - t0) / 1000).toFixed(1) + 's';
const C = await openClient({ web, place: path.join(A.hv, 'world.bin'), data, w, h, log: (...a) => console.log(...a) });
console.log('open', T());
{ const g = C.renderer ? C.renderer.getContext() : C.scene && null; const gl = g || (C.game.renderer && C.game.renderer.getContext()); if (gl && !gl.vertexAttrib2fv) for (const k of [1, 2, 3, 4]) Object.getPrototypeOf(gl)['vertexAttrib' + k + 'fv'] = () => {}; }     // (an attribute a mesh lacks: its default, 0 0 0 1, is the state's own)
const K = await import('file://' + web + '/js/hollow/halls_core.js'), G = await import('file://' + web + '/js/hollow/halls_great.js'), P = [...C.game.hollow.plans.values()][0], CP = C.game.hollow.decks.list[0];
const D = { P: CP, frame: K.hiveFrame(CP) }, HA = C.game.hollow.halls;
if (A.low) C.game.settings.graphics.npc_detail = 'low';
const names = String(A.shots || 'col1_*').split(',').flatMap((s) => (s.endsWith('*') ? Object.keys(SH).filter((k) => k.startsWith(s.slice(0, -1))) : [s])).filter((k) => SH[k] || console.log('no shot', k));
// load and mesh everything round the hive's middle first (the halls read the blocks and their light)
const c = D.frame.toWorld([30, -12, 30]);
C.load(c[0], c[2], 7, A.mesh ? +A.mesh : 5);
console.log('meshed', T());
const all = CP.halls.map((q) => q.id), mine = (id) => Object.keys(G.GREAT).some((k) => k === id || (k.endsWith('*') && id.startsWith(k.slice(0, -1))));
let ids = A.halls === 'none' ? [] : !A.halls || A.halls === 'great' ? all.filter(mine) : A.halls === 'all' ? all : A.halls.split(',').flatMap((q) => (q.endsWith('*') ? all.filter((k) => k.startsWith(q.slice(0, -1))) : [q]));
await new Promise((r) => setTimeout(r, 50));
const hr = () => Number(process.hrtime.bigint()) / 1e6;
if (HA) { HA.only = new Set(ids); HA.on = ids.length > 0; }
let built = '';
const build = () => { if (!HA || !ids.length) return; const t = hr(); HA.update(0, C.cam); await0(); HA.buildNow(); built = (hr() - t).toFixed(0) + ' ms'; };
const await0 = () => {};
fs.mkdirSync(A.out, { recursive: true });
let racksG = null;
if (!(data.plan.ways && data.plan.ways.length) && (A.racks || names.some((n) => SH[n].racks))) {                                                  // (stand-ins for the racks of transport.md in the rings of decks 2 and 3: composition only)
  const T3 = await import('three'), G = new T3.Group(), dark = new T3.MeshBasicMaterial({ color: 0x07090a }), bone = new T3.MeshBasicMaterial({ color: 0x2b2a22 }), cols = [0x5e0a0c, 0x8a7a14, 0x6fc7ff, 0x6a3a22, 0x3a2a6a, 0xb8662a, 0x9fb8b0];
  const im = (geo, mat, list) => { const m = new T3.InstancedMesh(geo, mat, list.length); list.forEach((x, i) => m.setMatrixAt(i, x)); m.frustumCulled = false; G.add(m); };
  const up = new T3.Vector3(0, 1, 0), box = [], ribs = [], ves = cols.map(() => []), rail = [];
  for (const f of [-25, -36]) for (const [r, ph] of [[28.55, 0], [27.45, 0.37]]) for (let i = 0, n = 84; i < n; i++) {
    const a = (i + ph) / n * Math.PI * 2, c = D.frame.toWorld([30 + Math.cos(a) * r, f + 5.5, 30 + Math.sin(a) * r]), q = new T3.Quaternion().setFromAxisAngle(up, -a), at = (x, y, z, s = [1, 1, 1]) => new T3.Matrix4().compose(new T3.Vector3(x, y, z).applyQuaternion(q).add(new T3.Vector3(...c)), q, new T3.Vector3(...s));
    rail.push(at(0, 0.06, 0, [0.16, 0.14, 2.2])); box.push(at(0, -0.1, 0, [0.34, 0.26, 0.6]));
    for (const y of [-0.62, -1.24, -1.86]) box.push(at(0, y, 0, [0.84, 0.05, 1.3]));
    for (const x of [-0.42, 0.42]) for (let k = 0; k < 5; k++) ribs.push(at(x, -1.05, (k - 2) * 0.31, [0.045, 1.75, 0.05]));
    const w = ves[(i * 7 + (r > 28 ? 3 : 0)) % cols.length]; for (const y of [-1.02, -1.64]) for (let k = 0; k < 4; k++) for (const x of [-0.2, 0.2]) if ((i * 13 + k * 5 + (y < -1.3 ? 3 : 0)) % 9 > 1) w.push(at(x, y, (k - 1.5) * 0.31, [0.12, 0.36, 0.12]));
  }
  const cube = new T3.BoxGeometry(1, 1, 1); im(cube, bone, rail); im(cube, dark, box); im(cube, bone, ribs); ves.forEach((l, i) => l.length && im(cube, new T3.MeshBasicMaterial({ color: cols[i] }), l)); C.scene.add(G); racksG = G;
}
const rep = {};
let first = true;
for (const n of names) {
  const s = SH[n], p = D.frame.toWorld(s.p), t = D.frame.toWorld(s.t);
  if (racksG) racksG.visible = !!(A.racks || s.racks);
  const v = Object.assign(aim(p, t), { fov: s.fov || 90, hour: s.hour === undefined ? (A.hour ? +A.hour : 13) : s.hour });
  if (s.pw !== undefined) C.game.hollow.onMsg({ t: 'hollow', kind: 'levels', hive: D.P.id, pw: [s.pw, s.pw, s.pw], bpm: 60 });
  C.cam.fov = v.fov; C.cam.updateProjectionMatrix(); C.view(v);
  if (first) { build(); await new Promise((r) => setTimeout(r, 60)); }     // (halls_great.js comes by a dynamic import)
  build();
  const r = C.shot(v, path.join(A.out, n + '.png'), first ? 90 : +(A.frames || 24)); delete r.px; first = false;
  const st = HA && ids.length ? HA.stats() : { halls: {}, draws: 0, tris: 0, verts: 0 }, k = { draws: st.draws, tris: Math.round(st.tris), by: Object.fromEntries(Object.entries(st.halls).map(([q, m]) => [q, m.draws + 'd ' + Math.round(m.tris / 100) / 10 + 'k v' + Math.round(m.verts / 100) / 10 + 'k -' + m.dropped + (A.why ? JSON.stringify(m.why) : '')])) };
  rep[n] = Object.assign(r, { halls: k });
  if (A.pick) {
    const THREE = await import('three'), R = new THREE.Raycaster(), out = [];
    for (const px of String(A.pick).split(';')) {
      const [u, w1] = px.split(',').map(Number); R.setFromCamera(new THREE.Vector2(u / w * 2 - 1, 1 - w1 / h * 2), C.cam); const hits = [];
      C.scene.traverseVisible((o) => { if (!o.isMesh || !o.geometry || !o.geometry.attributes.position) return; const a = []; try { (o.isInstancedMesh ? THREE.InstancedMesh : THREE.Mesh).prototype.raycast.call(o, R, a); } catch (e) { return; } for (const q of a) hits.push([q.distance, o.name || (o.parent && o.parent.name) || o.type, o.material && (o.material.name || o.material.type), D.frame.toLocal([q.point.x, q.point.y, q.point.z]).map((v) => +v.toFixed(2)).join(',')]); });
      hits.sort((a, b) => a[0] - b[0]); out.push(px + ': ' + hits.slice(0, 6).map((q) => q[0].toFixed(2) + ' ' + q[1] + ' ' + q[2] + ' @' + q[3]).join(' | '));
    }
    console.log('PICK', n, out.join('\n  '));
  }
  console.log(T(), n, 'luma', r.mean, 'p5/50/95', r.p5, r.p50, r.p95, 'draws', r.draws, 'tris', r.tris, 'prog', r.programs, 'ms', r.ms.join('/'), 'HALLS', k.draws, k.tris, JSON.stringify(k.by));
}
if (C.errs.length) console.log('messages:', C.errs.length, C.errs.slice(0, 5).join('\n---\n').slice(0, 2500));
fs.writeFileSync(path.join(A.out, 'report.json'), JSON.stringify(rep, null, 1));
if (HA && HA.errors.length) console.log('HALLS ERRORS', HA.errors.join(' | '));
console.log('all', T(), 'last build', built);
process.exit(0);
