// The Ways' movers and loading arms on the browser's own code, in Node (run by test_hollow_movers_client.py; see there).
import { registerHooks } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const ROOT = '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways4', JS = pathToFileURL(ROOT + '/web/js/hollow/').href;
const three = pathToFileURL(ROOT + '/web/lib/three.module.min.js').href;
registerHooks({ resolve(s, c, n) { return s === 'three' ? { url: three, shortCircuit: true, format: 'module' } : n(s, c); },
  load(u, c, n) { return u.startsWith('file:') && u.endsWith('.js') ? { format: 'module', shortCircuit: true, source: fs.readFileSync(fileURLToPath(u), 'utf8') } : n(u, c); } });
const THREE = await import('three');
const MV = await import(JS + 'ways_movers.js'), ARM = await import(JS + 'ways_arms.js'), DV = await import(JS + 'devices.js'), DK = await import(JS + 'decks.js');
const SI = await import(JS + 'standins.js'), PZ = await import(JS + 'poses_all.js'), CH = await import(JS + 'chores.js'), CD = await import(JS + 'conduits.js');
const SC = await import(pathToFileURL(ROOT + '/tools/ways_scenes_movers.mjs').href);
// (a frame's cost is the processor's time it takes, in ms: a busy machine's clock counts the others' work too)
const worked = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; };
let bad = 0;
const check = (ok, what) => { console.log((ok ? 'ok   ' : 'FAIL ') + what); if (!ok) bad++; };
const warned = [];
console.warn = (...a) => warned.push(a.map((x) => (x && x.stack) || String(x)).join(' ').slice(0, 300));


const fake = (kind, a = 0) => ({ kind, key: '0,0,0', ox: 0, oy: 0, oz: 0, cos: Math.cos(a), sin: Math.sin(a), pos: [0, 0, 0], occ: ['p'], pw: 1, seed: 7 });
const REAL = [
    ['arbour', 'claw', 'both', 0, [1.14, 7.35, -4], [-1, 0, 0], [[0, 0.062, 0, 0], [1, 0.062, -1, 1.5708]], [0.5, 0.062, -0.5]],
    ['arbour', 'claw', 'both', 0, [1.06, 7.35, -5], [-1, 0, 0], [[0, 0.062, 0, 0], [1, 0.062, -1, 1.5708]], [0.5, 0.062, -0.5]],
    ['arbour', 'claw', 'both', 1, [5, 7.35, 1.06], [0, 0, -1], [[0, 0.062, 0, -1.5708], [1, 0.062, 1, 0]], [0.5, 0.062, 0.5]],
    ['bellows', 'claw', 'load', 2, [4.61, 9.28, -3.34], [-0.78, 0.09, -0.62], [[0, 0.062, 0, 3.1416]], 0],
    ['bellows', 'claw', 'load', 2, [6.27, 9.32, -3.71], [-0.55, 0.06, -0.83], [[0, 0.062, 0, 3.1416]], 0],
    ['bloom', 'hook', 'both', 1, [-1, 6.4, 0.65], [0, 0, -1], [[0, 0.062, 0, -1.5708]], 0],
    ['bloom', 'hook', 'both', 1, [2, 6.3, 0.69], [0, 0, -1], [[0, 0.062, 0, -1.5708]], 0],
    ['bloom', 'hook', 'both', 2, [-0.69, 6.3, 2], [1, 0, 0], [[0, 0.062, 0, 3.1416]], 0],
    ['bloom', 'hook', 'both', 0, [-1, 6.3, 0.67], [0, 0, -1], [[0, 0.062, 0, 0]], 0],
    ['cradle', 'chute', 'load', 2, [0.25, 2.35, 3], [1, 0, 0], [[0, -3.6, 0, 3.1416]], 0],
    ['cradle', 'chute', 'load', 3, [-3, 2.35, 0.36], [0, 0, 1], [[0, -3.6, 0, 1.5708]], 0],
    ['dynamo', 'claw', 'drop', 2, [6, 3, -1.61], [0, 0, -1], [[-1, -3, 0, 3.1416], [0, -3, 0, 3.1416], [1, -3, 0, 3.1416]], [0, -3, 0]],
    ['dynamo', 'claw', 'drop', 2, [5, 4, -1.64], [0, 0, -1], [[-1, -3, 0, 3.1416], [0, -3, 0, 3.1416], [1, -3, 0, 3.1416]], [0, -3, 0]],
    ['dynamo', 'claw', 'drop', 3, [1.64, 4, 5], [1, 0, 0], [[0, -3, -1, 1.5708], [0, -3, 0, 1.5708], [0, -3, 1, 1.5708]], [0, -3, 0]],
    ['frame', 'claw', 'load', 3, [-2.35, 8.94, 2.59], [0.62, -0.07, 0.78], [[0, 0.062, 0, 1.5708]], 0],
    ['frame', 'claw', 'load', 3, [-2, 8.9, 0.51], [0.05, -0.01, 1], [[0, 0.062, 0, 1.5708]], 0],
    ['frame', 'claw', 'load', 3, [-2, 8.21, 0.36], [0, -0.47, 0.88], [[0, 0.062, 0, 1.5708]], 0],
    ['frame', 'claw', 'load', 3, [-2, 6.7, 0.5], [0, -0.05, 1], [[0, 0.062, 0, 1.5708]], 0],
    ['frame', 'claw', 'load', 0, [-2.6, 8.94, -2.35], [-0.78, -0.07, 0.62], [[0, 0.062, 0, 0]], 0],
    ['frame', 'claw', 'load', 0, [-0.53, 8.9, -2], [-1, 0, 0.04], [[0, 0.062, 0, 0]], 0],
    ['frame', 'claw', 'load', 0, [-0.3, 7.71, -2], [-0.88, -0.47, 0], [[0, 0.062, 0, 0]], 0],
    ['frame', 'claw', 'load', 0, [-0.58, 6.7, -2], [-1, 0, 0], [[0, 0.062, 0, 0]], 0],
    ['frame', 'claw', 'load', 3, [-2, 7.32, 0.46], [0, 0.47, 0.88], [[0, 0.062, 0, 1.5708]], 0],
    ['galvanic', 'claw', 'both', 3, [-1, 6, 4.37], [0, 0, -1], [[0, 0.062, 0, 1.5708], [0, 0.062, 2, 1.5708], [0, 0.062, 4, 1.5708], [0, 0.062, 6, 1.5708], [0, 0.062, 8, 1.5708], [0, 0.062, 10, 1.5708], [0, 0.062, 12, 1.5708], [0, 0.062, 14, 1.5708]], [0, 0.062, 7]],
    ['galvanic', 'claw', 'both', 3, [-1, 7, 4.56], [0, 0, 1], [[0, 0.062, 0, 1.5708], [0, 0.062, 2, 1.5708], [0, 0.062, 4, 1.5708], [0, 0.062, 6, 1.5708], [0, 0.062, 8, 1.5708], [0, 0.062, 10, 1.5708], [0, 0.062, 12, 1.5708], [0, 0.062, 14, 1.5708]], [0, 0.062, 7]],
    ['galvanic', 'claw', 'both', 0, [-4.56, 7, -1], [-1, 0, 0], [[0, 0.062, 0, 0], [-2, 0.062, 0, 0], [-4, 0.062, 0, 0], [-6, 0.062, 0, 0], [-8, 0.062, 0, 0], [-10, 0.062, 0, 0], [-12, 0.062, 0, 0], [-14, 0.062, 0, 0]], [-7, 0.062, 0]],
    ['lexicon', 'claw', 'load', 3, [-4, 6.5, 0.6], [0, 0, 1], [[0, 0.062, 0, 1.5708]], 0],
    ['lexicon', 'claw', 'load', 0, [-0.6, 6.5, -4], [-1, 0, 0], [[0, 0.062, 0, 0]], 0],
    ['loom', 'claw', 'both', 0, [0.36, 6.5, 1], [1, 0, 0], [[0, 0.625, 0, 0]], 0],
    ['loom', 'claw', 'both', 1, [-1, 6.5, 0.36], [0, 0, 1], [[0, 0.625, 0, -1.5708]], 0],
    ['orchard', 'pump', 'drop', 3, [1.7, 7.35, 0], [-1, 0, 0], [[0, 0.062, 0, 1.5708], [-2, 0.062, 2, 0], [-4, 0.062, 0, -1.5708], [-4, 0.062, -2, -1.5708], [-2, 0.062, -4, 3.1416], [0, 0.062, -2, 1.5708]], [-2, 0.062, -1]],
    ['orchard', 'pump', 'drop', 3, [1.42, 7.35, -4], [1, 0, 0], [[0, 0.062, 0, 1.5708], [-2, 0.062, 2, 0], [-4, 0.062, 0, -1.5708], [-4, 0.062, -2, -1.5708], [-2, 0.062, -4, 3.1416], [0, 0.062, -2, 1.5708]], [-2, 0.062, -1]],
    ['orchard', 'pump', 'drop', 3, [1.58, 7.35, 4], [-1, 0, 0], [[0, 0.062, 0, 1.5708], [-2, 0.062, 2, 0], [-4, 0.062, 0, -1.5708], [-4, 0.062, -2, -1.5708], [-2, 0.062, -4, 3.1416], [0, 0.062, -2, 1.5708]], [-2, 0.062, -1]],
    ['orchard', 'pump', 'drop', 0, [4, 7.35, 1.42], [0, 0, 1], [[0, 0.062, 0, 0], [-2, 0.062, -2, -1.5708], [0, 0.062, -4, 3.1416], [2, 0.062, -4, 3.1416], [4, 0.062, -2, 1.5708], [2, 0.062, 0, 0]], [1, 0.062, -2]],
    ['orchard', 'pump', 'drop', 0, [-4, 7.35, 1.58], [0, 0, -1], [[0, 0.062, 0, 0], [-2, 0.062, -2, -1.5708], [0, 0.062, -4, 3.1416], [2, 0.062, -4, 3.1416], [4, 0.062, -2, 1.5708], [2, 0.062, 0, 0]], [1, 0.062, -2]],
    ['orchard', 'pump', 'drop', 3, [5, 7.35, 0.15], [0, 0, 1], [[0, 0.062, 0, 1.5708], [-2, 0.062, 2, 0], [-4, 0.062, 0, -1.5708], [-4, 0.062, -2, -1.5708], [-2, 0.062, -4, 3.1416], [0, 0.062, -2, 1.5708]], [-2, 0.062, -1]],
    ['orrery', 'pump', 'both', 1, [5, 9.35, 0.84], [0, 0, -1], [[0, 0.062, 0, -1.5708]], 0],
    ['orrery', 'pump', 'both', 1, [5, 9.35, 0.41], [0, 0, -1], [[0, 0.062, 0, -1.5708]], 0],
    ['orrery', 'pump', 'both', 1, [5.17, 9.33, 1.87], [0.45, -0.05, -0.89], [[0, 0.062, 0, -1.5708]], 0],
    ['orrery', 'pump', 'both', 2, [-0.41, 9.35, 5], [1, 0, 0], [[0, 0.062, 0, 3.1416]], 0],
    ['orrery', 'pump', 'both', 2, [-1.87, 9.33, 5.17], [0.89, -0.05, 0.45], [[0, 0.062, 0, 3.1416]], 0],
    ['skinvat', 'claw', 'drop', 1, [1, 6.5, 0.43], [0, 0, -1], [[0, 0.062, 0, -1.5708]], 0],
    ['skinvat', 'claw', 'drop', 2, [-0.43, 6.5, 1], [1, 0, 0], [[0, 0.062, 0, 3.1416]], 0],
    ['spinneret', 'hook', 'both', 2, [5.47, 9.3, 5.46], [0.71, -0.08, -0.7], [[0, 0.062, 0, 3.1416]], 0],
    ['thorn', 'hook', 'load', 2, [-3, 6.4, 0.65], [0, 0, -1], [[0, 0.062, 0, 3.1416]], 0],
    ['thorn', 'hook', 'load', 0, [4, 6.3, 0.34], [0, 0, 1], [[0, 0.062, 0, 0]], 0],
    ['thorn', 'hook', 'load', 2, [4, 6.3, 0.31], [0, 0, 1], [[0, 0.062, 0, 3.1416]], 0],
    ['thorn', 'hook', 'load', 1, [-0.34, 6.3, 4], [-1, 0, 0], [[0, 0.062, 0, -1.5708]], 0],
    ['thorn', 'hook', 'load', 3, [-0.31, 6.3, 4], [-1, 0, 0], [[0, 0.062, 0, 1.5708]], 0],
    ['thorn', 'hook', 'load', 2, [7, 6.3, 0.32], [0, 0, 1], [[0, 0.062, 0, 3.1416]], 0],
  ];
  const stood = ([kind, , , f, , , sc, ax]) => {
    const K = DV.kindDef(kind), a = -f * Math.PI / 2, c = Math.cos(a), s = Math.sin(a), o = (ax && K.origin) || [0, 0, 0], m = ax || [0, 0, 0], dev = fake(kind, a);
    Object.assign(dev, { f, g: ax ? { sc, ax } : { sc }, slots: sc.length, ox: 0.5 + m[0] - (o[0] * c + o[2] * s), oy: m[1] - o[1], oz: 0.5 + m[2] - (-o[0] * s + o[2] * c), pick: K.pick });
    if (typeof K.layoutOf === 'function') { const L = K.layoutOf(dev, (q) => { const x = 0.5 + q[0] - dev.ox, z = 0.5 + q[2] - dev.oz; return [x * c - z * s, q[1] - dev.oy, x * s + z * c]; }); if (L && L.pick) dev.pick = L.pick; }
    return dev;
  };

const mats = {}, MADE = [];
const made = (name) => mats[name] || (mats[name] = new THREE.MeshBasicMaterial());
const matOf = new Proxy({}, { get: (t, k) => (typeof k === 'string' ? made(k) : undefined) });
const stand = (o = {}) => {
  const S = SC.scenes(), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 400), devs = new Map();
  for (const d of S.devs) { const K = DV.kindDef(d.kind), key = d.pos.join(','); devs.set(key, { key, kind: d.kind, K, id: d.dev, pos: d.pos, ox: d.pos[0] + 0.5, oy: d.pos[1], oz: d.pos[2] + 0.5, cos: 1, sin: 0, occ: ['p'], pw: 0.9, seed: 11, g: null }); }
  const plan = DK.cleanPlan(S.plan), game = { scene, camera: cam, player: { pos: [0, 0, 0] }, entities: { map: new Map() } }, sounds = [];
  const lv = new Map([[S.hive, { haem: 0.8, water: 0.7, sap: 0.5, serum: 0.5 }]]);
  const net = { P: plan, built: true, runs: S.plan.runs.map((r) => ({ id: r.id, type: r.type, D: CD.densePath(r.pts) })), litDv: [0, 1, 2, 3].map(() => ({ uLL: new THREE.Vector3(0, 0.9, 1) })) };
  const hub = { game, devices: { devs, U: {}, S: { m: matOf } }, decks: { cur: plan, deck: 2, list: [plan], plans: new Map([[plan.id, plan]]), seenIn: () => true }, conduits: { nets: new Map([[S.hive, net]]), levels: lv }, fx: { mover: (...a) => sounds.push(a) } };
  const M = MV.makeMovers(hub, o);
  cam.position.set(12, S.floor + 2, 5);
  return { S, scene, cam, hub, M, game, sounds, lv, step: (n, dt = 1 / 60) => { for (let i = 0; i < n; i++) M.update(dt, cam); } };
};


const RC = (await import(JS + 'biomech.js')).rawCol;
// belts, throats, ropes: where the arm lets go, and where the goods are drawn from that moment on
for (const m of ['rack', 'belt', 'post', 'rope']) {
  const T = stand(); T.S.plan.ways[0].m = m; const w = T.S.plan.ways[0]; T.S.plan.ways = [w];
  T.M.onMsg(T.S.plan); T.M.onMsg(T.S.live); T.M.buildNow(); T.step(400);
  const H = T.M.hives.get('g1'), rail = H.by.get('d2.hall.rail'); for (const x of H.arms) x.feed = 1e9;
  for (const A of H.arms) { const kind = A.st.dev.split(':')[0], res = A.st.res[0]; if (!A.arm) { console.log(m, kind, 'no arm'); continue; }
    T.step(900); let k = -1, b = 1e9; for (let i = 0; i < rail.slots; i++) { const o = ((A.st.s - i * rail.pitch - rail.L[6]) % rail.len + rail.len) % rail.len; if (o > 6 && o < b) { b = o; k = i; } }
    T.M.onMsg({ kind: 'ways', hive: 'g1', w: {}, ride: [['d2.hall.rail', k, res, 1, b, 60]] });
    const v = A.arm.v; let tip = null;
    for (let t = 0; t < 1500; t++) { const had = A.arm.got; T.step(1); if (had && !A.arm.got) { tip = [v[ARM.TIP], v[ARM.TIP + 1], v[ARM.TIP + 2]]; break; } }
    if (!tip) { console.log(m, kind, 'never hung'); continue; }
    T.cam.position.set(tip[0] + 3, tip[1], tip[2] - 3); T.cam.lookAt(...tip); T.cam.updateMatrixWorld(); T.step(1);
    // the goods of that colour nearest to where it let go
    const g = MV.GOODS[res], col = RC(...MV.GOODS[res].c), P = m === 'rope' ? T.M.cases : m === 'post' ? T.M.flasks : g.shape ? T.M.cases : T.M.flasks; let best = 1e9, at = null;
    const S0 = P.a; for (let i = 0; i < P.mesh.count; i++) { const x = P.a[i * 16 + 12], y = P.a[i * 16 + 13], z = P.a[i * 16 + 14], c = P.c.slice(i * 3, i * 3 + 3); if (Math.abs(c[0] - col.r) + Math.abs(c[1] - col.g) > 1e-3) continue; const d = Math.hypot(x - tip[0], y - tip[1], z - tip[2]); if (d < best) { best = d; at = [x, y, z]; } }
    console.log(m.padEnd(5), kind.padEnd(10), A.arm.a, 'let go at y', (tip[1] - T.S.floor).toFixed(2), '(line', (A.at[1] - T.S.floor).toFixed(2) + ')', m === 'rack' ? '(racks drawn by ways3)' : 'nearest goods drawn ' + best.toFixed(2) + ' m away, at y ' + (at ? (at[1] - T.S.floor).toFixed(2) : '-'));
  }
  T.M.dispose();
}
