// The racks in the browser, judged in Node (tests/test_hollow_ways_client.py runs it): web/js/hollow/ways_math.js, vessels.js and
// ways.js on the real deck culling (decks.js) and the real materials (bmat.js), over a small hive made here - two decks of ring, a
// great open hall with three loops that go through its wall, a hoist - and a world of walls and light to hide them behind.
//   node tests/hollow_ways_client.mjs [--web <web folder>] [--timing] [--only name,name]
// Prints "ok   what" or "FAIL what" a line and exits 1 on any FAIL. --timing also holds the script time against 1.2 ms (a quiet
// machine); without it the time is only told. Run with --expose-gc for the heap check.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import inspector from 'node:inspector';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), A = process.argv, arg = (k) => { const i = A.indexOf('--' + k); return i > 0 ? A[i + 1] || true : null; };
const WEB = path.resolve(typeof arg('web') === 'string' ? arg('web') : path.join(HERE, 'web')), TIMING = A.includes('--timing'), ONLY = typeof arg('only') === 'string' ? arg('only').split(',') : null;
let fails = 0;
const check = (ok, what) => { console.log((ok ? 'ok   ' : 'FAIL ') + what); if (!ok) fails++; return ok; };
const worked = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; };      // (a busy machine's clock tells little of what a frame costs)
const near = (a, b, e) => Math.abs(a - b) <= e;

// the page's modules beside a plain three.js, as the other suites stage them
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ways-judge-'));
process.on('exit', () => fs.rmSync(tmp, { recursive: true, force: true }));
for (const sub of ['', ...fs.readdirSync(path.join(WEB, 'js'), { recursive: true, withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => path.relative(path.join(WEB, 'js'), path.join(e.parentPath || e.path, e.name)))]) {
  fs.mkdirSync(path.join(tmp, 'js', sub), { recursive: true });
  for (const f of fs.readdirSync(path.join(WEB, 'js', sub))) if (f.endsWith('.js')) fs.writeFileSync(path.join(tmp, 'js', sub, f), fs.readFileSync(path.join(WEB, 'js', sub, f), 'utf8').replaceAll("from 'three'", `from '${pathToFileURL(path.join(WEB, 'lib', 'three.module.min.js')).href}'`));
}
fs.writeFileSync(path.join(tmp, 'package.json'), '{"type":"module"}');
globalThis.window = globalThis.window || { innerWidth: 1280, innerHeight: 720, devicePixelRatio: 1, addEventListener() {}, removeEventListener() {} };
const at = (f) => import(pathToFileURL(path.join(tmp, 'js', f)).href);
const THREE = await import(pathToFileURL(path.join(WEB, 'lib', 'three.module.min.js')).href);
const M = await at('hollow/ways_math.js'), VS = await at('hollow/vessels.js'), WY = await at('hollow/ways.js'), DK = await at('hollow/decks.js'), FX = await at('hollow/fx.js'), BM = await at('hollow/bmat.js'), SH = await at('shapes.js');

// ------------------------------------------------------------------------------------------------- the small hive
const MX = 200, MZ = 200, Y2 = 40, Y3 = 28;                                       // (its middle; the feet of decks 2 and 3)
const HALL = [250, 40, 150, 309, 49, 209];                                       // (a great hall of deck 2, 60 x 60)
// a deck's ring as the server lays it (transport.md 4): one long loop, out on r 28.55, back on 27.45, a return wheel at each end of a 5 m gap,
// the rail 5.5 m over the feet; its arcs drawn as corners between tangents, each the arc's own radius
const R1 = 28.55, R2 = 27.45, RW = 0.55, GAPA = 2.5 / 28;
function ringLoop(id, d, a0, mix) {
  const y = (d === 2 ? Y2 : Y3) + 5.5, pts = [], N = 6, lo = a0 + GAPA, hi = a0 + 2 * Math.PI - GAPA, w = (hi - lo) / N, wheels = [];
  const P = (r, a, along, rc) => pts.push([MX + Math.cos(a) * r - Math.sin(a) * along, y, MZ + Math.sin(a) * r + Math.cos(a) * along, rc]);
  for (let i = 0; i < N; i++) P(R1 / Math.cos(w / 2), lo + (i + 0.5) * w, 0, R1);
  P(R1, hi, RW, RW); P(R2, hi, RW, RW);
  for (let i = N - 1; i >= 0; i--) P(R2 / Math.cos(w / 2), lo + (i + 0.5) * w, 0, R2);
  P(R2, lo, -RW, RW); P(R1, lo, -RW, RW);
  for (const a of [hi, lo]) wheels.push([MX + Math.cos(a) * 28, y, MZ + Math.sin(a) * 28, RW]);
  return { id, m: 'rack', deck: d, decks: [d], loop: true, pts, pitch: 2, rock: [], wheels, hatch: [], mix, st: [{ id: 's', s: 10 }], k: 0.9 };
}
const MIX = [['haem', 5], ['ichor', 2], ['serum', 3], ['clotsilk', 3], ['silk', 2], ['lumen', 3]], MIX2 = [['plates', 3], ['gems', 2], ['geodes', 2], ['salt', 3], ['resin', 3], ['designs', 2], ['tools', 2], ['medicine', 2], ['bloom', 2], ['crowns', 1], ['hoard', 1], ['gel', 1], ['food', 1], ['water', 1]];
function loopWay(id, z0, z1, mix) {
  const y = Y2 + 6, w = { id, m: 'rack', deck: 2, decks: [2], loop: true, pts: [[253, y, z0, 1.6], [318, y, z0, 1.6], [318, y, z1, 1.6], [253, y, z1, 1.6]], pitch: 2, rock: [], mix, st: [], k: 1 }, F = M.fillet(w.pts, true);
  let a = null;
  for (let s = 0; s < F.len; s += 0.01) { const inn = M.at(F, s)[0] > HALL[3] + 1; if (inn && a === null) a = s; if (!inn && a !== null) { w.rock.push([a, s]); a = null; } }
  return w;
}
const plan = (ways) => ({ t: 'hollow', kind: 'plan', hive: 'h', gen: 2, rot: 0, surf: 64, ext: [160, 140, 330, 240], decks: [{ id: 2, y0: Y2, y1: Y2 + 9 }, { id: 3, y0: Y3, y1: Y3 + 9 }], wells: [], portals: [], halls: [{ id: 'great', deck: 2, kind: 'hall', box: HALL }], runs: [], ways });
const WAYS = () => [ringLoop('ring2', 2, 2.2, MIX.concat(MIX2)), ringLoop('ring3', 3, 4, MIX2.concat(MIX)), loopWay('a', 156, 176, MIX), loopWay('b', 160, 172, MIX2), loopWay('c', 180, 204, MIX.concat(MIX2)), loopWay('d', 184, 200, MIX2),
  { id: 'hoist', m: 'hoist', deck: 2, decks: [2, 3], loop: true, pts: [[260, 42.6, 189, 0.95], [260, 48, 189, 0.95], [260, 48, 191, 0.95], [260, 42.6, 191, 0.95]], pitch: 2.4, rock: [], mix: MIX, st: [], k: 0.6 }];
const H = SH.WORLD_H;
const air = (x, y, z) => {
  const d = Math.hypot(x + 0.5 - MX, z + 0.5 - MZ);
  if (((y >= Y2 && y < Y2 + 7) || (y >= Y3 && y < Y3 + 7)) && d > 26 && d < 30) return true;
  return x >= HALL[0] && x <= HALL[3] && y >= HALL[1] && y <= HALL[4] && z >= HALL[2] && z <= HALL[5];
};
SH.setup([{ shape: 'none', name: 'air' }, { shape: 'cube', name: 'stone', solid: true, opaque: true, pass: 'opaque' }]);
const chunks = new Map();
for (let cx = 9; cx < 22; cx++) for (let cz = 8; cz < 16; cz++) {
  const ids = new Uint16Array(256 * H), light = new Uint8Array(256 * H);
  for (let x = 0; x < 16; x++) for (let z = 0; z < 16; z++) for (let y = 0; y < 64; y++) { const i = ((x << 4) | z) * H + y, a = air(cx * 16 + x, y, cz * 16 + z); ids[i] = a ? 0 : 1; light[i] = a ? 6 + (x >> 3) : 0; }
  chunks.set(cx + ',' + cz, { cx, cz, ids, light });
}
const world = { chunks, get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return y < 0 ? 1 : y >= H || !c ? 0 : c.ids[(((x & 15) << 4) | (z & 15)) * H + y]; },
  lightAt(x, y, z) { x = Math.floor(x); y = Math.floor(y); z = Math.floor(z); const c = chunks.get((x >> 4) + ',' + (z >> 4)), v = c ? c.light[(((x & 15) << 4) | (z & 15)) * H + y] : 0; return [v >> 4, v & 15]; } };
const PLAN = typeof arg('plan') === 'string' ? JSON.parse(fs.readFileSync(arg('plan'), 'utf8')) : null;      // (a real plan and the server's own answers over it: test_hollow_ways_client.py)
const U = BM.makeUniforms(), MAT = BM.makeMaterials(U, BM.deviceTextures());
let clock = 1000;
function hive(ways = WAYS(), o = {}) {
  const game = { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(80, 16 / 9, 0.05, 600), world, admin: { camOn: false } };
  const hub = { devices: null, conduits: { levels: new Map() }, decks: null }; hub.decks = new DK.Decks(game, hub);
  const S_ = {}, warn = console.warn; hub.said = []; console.warn = (...a) => hub.said.push(a.map(String).join(' '));
  let W; try { W = new WY.Ways(game, hub, { uniforms: U, materials: MAT, clock: () => clock, ...o }); hub.ways = W; const p = o.plan || plan(ways); hub.decks.onPlan(p); S_.plan = p; W.onMsg(p); W.buildNow(); } finally { console.warn = warn; }
  return { game, hub, W, cam: game.camera, plan: S_.plan };
}
const look = (S, p, t) => { const c = S.cam; c.position.set(...p); c.up.set(0, 1, 0); c.lookAt(...t); c.updateMatrixWorld(true); };
// the names of the meshes with an instance turned inside out (a mirrored matrix: its facets are lit from behind)
const inside = (W, L = new Set()) => { for (const Q of W.sets) for (let i = 0; i < Q.n; i++) { const m = Q.M.subarray(i * 16, i * 16 + 11); if (!(m[0] * (m[5] * m[10] - m[6] * m[9]) - m[1] * (m[4] * m[10] - m[6] * m[8]) + m[2] * (m[4] * m[9] - m[5] * m[8]) > 0)) L.add(Q.m.name); } return L; };
const step = (S, n = 1, dt = 1 / 60) => { for (let i = 0; i < n; i++) { clock += dt * 1000; S.hub.decks.update(S.cam); S.W.update(dt, S.cam); } };
const say = (S, v, st = 'run', o = {}) => {
  const w = {}; for (const n of S.W.list) for (const a of n.ways) w[a.id] = [o.S !== undefined ? o.S : a.z[6], o.v0 !== undefined ? o.v0 : a.z[7], v, o.tau || 1.2, st];
  const q = {}; for (const l of VS.LOADS) q[l] = o.q === undefined ? 16 : o.q;
  S.W.onMsg({ t: 'hollow', kind: 'ways', hive: S.plan.hive, w, q, ride: o.ride || [] });
};
const onRing = (a, r, y) => [MX + Math.cos(a) * r, y, MZ + Math.sin(a) * r];
const VIEWS = [];
for (let i = 0; i < 8; i++) { const a = i / 8 * 2 * Math.PI + 0.1; VIEWS.push(['the ring floor ' + i, onRing(a, 28, Y2 + 1.62), onRing(a + 0.4, 28, Y2 + 4.2)], ['the ring at rack height ' + i, onRing(a, 28, Y2 + 4.5), onRing(a - 0.4, 28, Y2 + 4.4)]); }
for (const [x, z, tx, tz] of [[252, 152, 300, 205], [280, 168, 305, 168], [306, 206, 255, 152], [255, 190, 305, 185], [280, 178, 252, 160]]) VIEWS.push([`the great hall from ${x},${z}`, [x, Y2 + 1.62, z], [tx, Y2 + 4, tz]], [`the great hall high from ${x},${z}`, [x, Y2 + 5, z], [tx, Y2 + 4.4, tz]]);

const T = {};
// ------------------------------------------------------------------------------------------------- the numbers
T.maths = () => {
  const r = 28.55, F = M.fillet([[-r, 0, -r, r], [r, 0, -r, r], [r, 0, r, r], [-r, 0, r, r]], true);
  check(near(F.len, 2 * Math.PI * r, 1e-9), 'a ring of four corners is a circle of its radius (' + F.len.toFixed(6) + ' m)');
  const G2 = M.fillet(ringLoop('x', 2, 2.2, []).pts, true), want = (2 * Math.PI - 2 * GAPA) * (R1 + R2) + 2 * Math.PI * RW;
  check(near(G2.len, want, 1e-6), `the ring of two streams: ${G2.len.toFixed(3)} m, two arcs and two return wheels, nothing left over`);
  let worst = 0, tang = 0, gap = 0, step1 = 0;
  for (const [pts, loop] of [[[[0, 0, 0, 1], [8, 0, 0, 1], [8, 3, 4, 2], [0, 3, 4, 1]], true], [[[0, 0, 0, 5], [6, 0, 0, 0.5], [6, 0, 9, 40], [2, 1, 9, 0]], false], [loopWay('q', 156, 176, MIX).pts, true]]) {
    const G = M.fillet(pts, loop), n = Math.round(G.len * 100); let q = M.at(G, 0), l = 0;
    for (let i = 1; i <= n; i++) {
      const s = G.len * i / n, p = M.at(G, loop && i === n ? 0 : s), d = Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
      l += d; step1 = Math.max(step1, d - G.len / n); tang = Math.max(tang, Math.abs(Math.hypot(p[3], p[4], p[5]) - 1)); q = p;
    }
    worst = Math.max(worst, Math.abs(l - G.len) / G.len); if (loop) { const a = M.at(G, 0), b = M.at(G, G.len - 1e-7); gap = Math.max(gap, Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])); }
  }
  check(worst < 1e-4 && step1 < 1e-9 && tang < 1e-9, 'metres are metres: a walk along a path is as long as it says, no step longer than its metres, every tangent a unit');
  check(gap < 1e-6, 'a loop closes');
  let S = 5, v = 1.1; const v1 = 0.2, tau = 1.2; for (let i = 0; i < 300000; i++) { v += (v1 - v) / tau * 1e-5; S += v * 1e-5; }
  check(near(M.metres(5, 1.1, v1, tau, 3), S, 1e-4) && near(M.speed(1.1, v1, tau, 3), v, 1e-4), 'the closed form is the motion added up');
  const n = {}; for (let k = 0; k < 63000; k++) { const s = M.slot(4, k, [['haem', 5], ['gel', 2]], { haem: 10, gel: 20 }, 8); const w = s.gap ? 'gap' : s.empties ? 'empty' : s.res; n[w] = (n[w] || 0) + 1; }
  check(near(n.gap / 7000, 1, 0.05) && near(n.empty / 8000, 1, 0.05) && near(n.haem / n.gel, 2.5, 0.1), 'one slot in nine a gap, one of the rest in seven empties, the others by the weights');
  let full = 0, some = 0; for (let k = 0; k < 9000; k++) { const u = M.slotU(M.mix32(4, k)); full += M.shown(9, 20 / 3, u) === 9; some += M.shown(9, 20, u) === 9; }
  check(full / 9000 > 0.15 && full / 9000 < 0.4 && some / 9000 > 0.9 && M.shown(9, 0, 0.5) === 0, 'about a third of the racks full at a third of the stock, nearly all at a full one, none at none');
  check([[null], [[]], [[[0, 0, 0]]], [[[0, 0, 0], [0, 0, 0]]], [[[0, 0, NaN], [1, 0, 0]]], [[[0, 0, 0], [1, 0, 0]], true], ['junk'], [{}]].every((a) => M.fillet(...a) === null) && M.at(null, 3).length === 6, 'no path from junk');
  // the server's rule: some of its numbers kept here, so that this file holds the contract by itself, and all of them where its half is there
  vectors(KEPT, 'the numbers kept here');
  const f = path.join(HERE, 'tests', 'ways_vectors.json'), py = fs.existsSync(path.join(HERE, 'sentient', 'hollow', 'ways_path.py'));
  if (fs.existsSync(f)) vectors(JSON.parse(fs.readFileSync(f, 'utf8')), 'tests/ways_vectors.json');
  else if (py) check(false, 'sentient/hollow/ways_path.py is here and its tests/ways_vectors.json is not');
  else console.log('     (the server\'s half is not merged here: only the numbers kept in this file were held)');
};
// (copied from tests/ways_vectors.json as ways_path.py wrote it: a path whose corners want more than their sides have, and the slots)
const KEPT = {
  paths: [{"name": "climb", "loop": true, "pts": [[0, 5, 0, 1.6], [4, 5, 0, 1.2], [9, 7.5, 0, 1.2], [14, 7.5, 0, 1.6], [14, 7.5, 9, 1.6], [0, 5, 9, 1.6]], "len": 44.0443570582, "at": [[1.914972046, 3.514972046, 5.0, 0.0, 1.0, 0.0, 0.0], [11.489832276, 12.5199217977, 7.5, 0.0045004662, 0.9971872086, 0.0, 0.0749511236], [21.0646925061, 13.4483603417, 7.4014929182, 8.616207617, -0.7482926973, -0.1336236959, 0.6497713036], [30.6395527361, 4.1131904991, 5.7344983034, 9.0, -0.9844275755, -0.1757906385, 0.0], [40.2144129662, 0.0, 5.0, 2.9166699691, 0.0, 0.0, -1.0]]}, {"name": "greedy", "loop": true, "pts": [[0, 0, 0, 9], [6, 0, 0, 2], [6, 0, 4, 5], [-3, 0, 8, 1]], "len": 23.6646274088, "at": [[1.0288968439, 5.4886302332, 0.0, 0.3484770538, 0.7607994199, 0.0, 0.6489870897], [6.1733810632, 4.2419542147, 0.0, 4.7342162632, -0.8425815632, 0.0, 0.5385687602], [11.3178652824, -0.4396642416, 0.0, 6.8620729963, -0.9138115486, 0.0, 0.4061384661], [16.4623495017, -1.2952760209, 0.0, 3.5740135699, 0.4548302808, 0.0, -0.8905781356], [21.606833721, 2.5189912278, 0.0, 0.3203173443, 0.9511397164, 0.0, -0.3087608134]]}],
  speed: [[12.5, 0, 1.1, 0.5, 2.5, 0.1993961716, 12.551509571], [12.5, 1.1, 0, 0.4, 0.25, 0.2220861698, 12.7194784576], [12.5, 1.1, 0.44, 3, 1.2, 0.4941760991, 14.5469886811]],
  target: [[1.0, 1.0, 1.0, false, 1.25], [0.9, 0.5, 0.0, false, 0.648], [0.35, 0.3, 1.0, true, 0.0868], [1.0, 0.29, 1.0, false, 0.0]],
  mix32: [[0, 0, 3222942338], [0, 1, 360995440], [1, 0, 2161894513], [3, 84, 1323228369], [17, 164, 2075947060], [255, 65535, 1627972692]],
  slot_mix: [["haem", 5], ["gel", 2], ["serum", 1]],
  slot: [[0, 12, 0, 8, true, false, null, 0.8462982177734375, 0], [0, 12, 7, 8, true, false, null, 0.8462982177734375, 0], [0, 9, 0, 8, false, true, "gel", 0.8449859619140625, 0], [0, 9, 7, 8, false, true, "gel", 0.8449859619140625, 0], [0, 0, 20, 8, false, false, "haem", 0.750396728515625, 8], [0, 4, 20, 8, false, false, "haem", 0.946807861328125, 8], [0, 10, 0, 8, false, false, "haem", 0.0076141357421875, 4], [3, 2, 7, 8, false, false, "haem", 0.0219268798828125, 8], [3, 7, 20, 8, false, false, "haem", 0.7847747802734375, 8], [3, 15, 20, 8, false, false, "haem", 0.7408599853515625, 8], [11, 3, 20, 8, false, false, "haem", 0.1240692138671875, 8], [11, 7, 7, 8, false, false, "serum", 0.0372314453125, 8]],
  slots: [[170.59, 2.0, 85, 2.0069411765], [3.0, 9.0, 1, 3.0], [8.0, 2.0, 4, 2.0]],
};
const TABLES = ['paths', 'speed', 'target', 'mix32', 'slot_mix', 'slot', 'slots'];
// paths: {pts, loop, len, at: [[s, x, y, z, tx, ty, tz]]}; speed: [S0, v0, v1, dt, tau, v, S]; target: [k, torque, rhythm, slowed, v1]; mix32: [i, k, h];
// slot: [i, k, q, N, gap, empties, res, u, n] over slot_mix; slots: [len, pitch, n, the exact pitch]
function vectors(J, name) {
  const none = TABLES.filter((k) => !Array.isArray(J[k]) || !J[k].length), wrong = [], bad = (t, x) => wrong.push(t + ' ' + JSON.stringify(x).slice(0, 80));
  if (none.length) return check(false, name + ': no ' + none.join(', '));
  let dl = 0, dp = 0, dt = 0, at_ = 0;
  for (const w of J.paths) {
    const F = M.fillet(w.pts, w.loop); if (!F) { bad('path', w.name); continue; }
    dl = Math.max(dl, Math.abs(F.len - w.len));
    for (const a of w.at) { const q = M.at(F, a[0]); if (a.length !== 7) bad('row', a); at_++; dp = Math.max(dp, Math.hypot(q[0] - a[1], q[1] - a[2], q[2] - a[3])); dt = Math.max(dt, Math.hypot(q[3] - a[4], q[4] - a[5], q[5] - a[6])); }
  }
  for (const m of J.speed) if (!near(M.speed(m[1], m[2], m[4], m[3]), m[5], 1e-9) || !near(M.metres(m[0], m[1], m[2], m[4], m[3]), m[6], 1e-6)) bad('speed', m);
  for (const m of J.target) if (!near(M.target(m[0], m[1], m[2], m[3]), m[4], 1e-9)) bad('target', m);
  for (const m of J.mix32) if (M.mix32(m[0], m[1]) !== m[2]) bad('mix32', m);
  for (const m of J.slots) { const [n, p] = M.slots(m[0], m[1]); if (n !== m[2] || !near(p, m[3], 1e-9)) bad('slots', m); }
  for (const m of J.slot) { const x = M.slot(m[0], m[1], J.slot_mix, m[2], m[3]); if (x.gap !== m[4] || x.empties !== m[5] || (!m[4] && !m[5] && x.res !== m[6]) || !near(x.u, m[7], 1e-12) || x.n !== m[8]) bad('slot', m); }
  check(dl < 1e-6 && dp < 1e-3 && dt < 1e-3 && !wrong.length, `${name}: ${J.paths.length} paths, lengths within ${dl.toExponential(1)} m, ${at_} points within ${(dp * 1000).toExponential(1)} mm; ${J.speed.length + J.target.length} speeds, ${J.mix32.length} mixes, ${J.slot.length} slots, ${wrong.length} wrong${wrong.length ? ': ' + wrong.slice(0, 3).join('; ') : ''}`);
}

// ------------------------------------------------------------------------------------------------- the shapes
// how many vessels a rack holds: the server's table (sentient/hollow/ways.py VESSELS; test_hollow_ways_client.py holds this copy to it); else 9
const TABLE = { haem: 9, ichor: 9, serum: 9, clotsilk: 9, silk: 6, plates: 6, lumen: 12, gems: 6, geodes: 6, salt: 9, resin: 9, gel: 9, bloom: 9, designs: 6, tools: 6, medicine: 6, food: 6, water: 9, crowns: 6, hoard: 6 };
if (A.includes('--table')) { console.log(JSON.stringify(TABLE)); process.exit(0); }
T.shapes = () => {
  const L = VS.LOADS, seen = new Set(); let bad = '', most = 0, wide = 0, long = 0, into = 0, whose = '';
  L.forEach((k, i) => {
    const g = VS.vesselGeo(i), v = VS.VESSELS[k], P = VS.places(i); g.computeBoundingBox(); const b = g.boundingBox;
    for (const a of ['position', 'instanceColor']) for (const x of g.attributes[a].array) if (!Number.isFinite(x)) bad = k;
    if (b.max.y > 0.45 || b.min.y < -0.05) bad = k + ' does not stand on its shelf';
    if (v.n !== (TABLE[k] || 9)) bad = `${k} holds ${v.n}, the server counts ${TABLE[k] || 9}`;
    // where each vessel stands in the rack: its box on the shelf, turned as it stands
    const at4 = [], q = g.attributes.position.array;
    if (P.length !== v.n * 4) bad = k + ' has no place for each of its vessels';
    for (let j = 0; j < v.n; j++) {
      const c = Math.cos(P[j * 4 + 3]), e = Math.sin(P[j * 4 + 3]), B = [9, -9, 9, -9, P[j * 4 + 1]];
      for (let a = 0; a < q.length; a += 3) { const x = P[j * 4] + q[a] * c + q[a + 2] * e, z = P[j * 4 + 2] - q[a] * e + q[a + 2] * c; B[0] = Math.min(B[0], x); B[1] = Math.max(B[1], x); B[2] = Math.min(B[2], z); B[3] = Math.max(B[3], z); }
      wide = Math.max(wide, B[1], -B[0]); long = Math.max(long, B[3], -B[2]);
      for (const D of at4) if (D[4] === B[4]) { const o = Math.min(Math.min(B[1], D[1]) - Math.max(B[0], D[0]), Math.min(B[3], D[3]) - Math.max(B[2], D[2])); if (o > into) { into = o; whose = k; } }
      at4.push(B);
    }
    most = Math.max(most, g.index.count / 3 * v.n); seen.add([g.index.count, b.max.x, b.max.y, b.max.z].map((x) => x.toFixed(3)).join(':'));
  });
  check(!bad && L.length === 21, `${L.length} loads, each a shape of its own, as many vessels to a rack as the server counts${bad ? ': ' + bad : ''}`);
  check(wide < 0.36 && long < 0.48 && into < 0.02, `every vessel stands inside the rack (${wide.toFixed(2)} m to a side, ${long.toFixed(2)} fore and aft), none in another (${(into * 100).toFixed(1)} cm: ${whose})`);
  check(seen.size === L.length, 'no two loads the same shape');
  // the rack as it was ordered (transport.md 3.1): 0.80 across, 1.0 along, 1.65 high, hung 0.4 under the rail; the hatch in the room kept for it
  const R = VS.rackGeo(), box = (g) => { g.computeBoundingBox(); return g.boundingBox; }, cage = (g) => { const a = g.attributes.position.array, b = [0, 0, 0, -9]; for (let i = 0; i < a.length; i += 3) { b[0] = Math.max(b[0], Math.abs(a[i])); if (a[i + 1] < -0.5) b[1] = Math.max(b[1], Math.abs(a[i + 2])); b[2] = Math.min(b[2], a[i + 1]); if (Math.abs(a[i]) > 0.2) b[3] = Math.max(b[3], a[i + 1]); } return b; };
  for (const [n, g, e] of [['near', R.rack, 0.015], ['middle', VS.rackMid(), 0.015]]) { const c = cage(g); check(near(c[0], 0.4, 0.015) && near(c[1], 0.5, e) && near(c[2], -2.05, 0.03) && c[3] < -0.38, `the ${n} rack is ${(c[0] * 2).toFixed(2)} m across, ${(c[1] * 2).toFixed(2)} along, its foot ${(-c[2]).toFixed(2)} under the rail, its shoulders ${(-c[3]).toFixed(2)}`); }
  const h = box(VS.hatchGeo()), tr = box(R.trolley); check(h.max.x < 1.02 && h.min.x > -1.02 && h.min.y > -2.6 && h.max.y < 0.86 && tr.max.x < 0.3 && tr.max.y < 0.45, `a hatch keeps to its room: ${Math.max(h.max.x, -h.min.x).toFixed(2)} to a side, ${(-h.min.y).toFixed(2)} under, ${h.max.y.toFixed(2)} over`);
  check(most <= 4500, `the richest load of a rack: ${most} triangles`);
  for (const i of [-1, 99]) if (VS.LOADS[i]) bad = 1;
  check(VS.loadIndex('nothing') === -1 && VS.loadIndex('__proto__') === -1 && VS.loadIndex(null) === -1 && VS.loadIndex('constructor') === -1, 'an unknown resource is no load');
};

// ------------------------------------------------------------------------------------------------- what is drawn
T.budget = () => {
  const S = hive(); say(S, 0.9, 'run', { v0: 0.9 });
  let D = 0, R = 0, tri = 0, rt = 0, w = '', wt = '', most = 0, nan = 0; const back = new Set();
  for (const [name, p, t] of VIEWS) {
    look(S, p, t); step(S, 90);
    const b = S.W.budget(), n = S.W.stat[0] + S.W.stat[1] + S.W.stat[2];
    if (b.racks > D || (b.racks === D && !w)) { D = b.racks; w = name; }
    if (b.tris > tri) { tri = b.tris; wt = name; }
    R = Math.max(R, b.rails); rt = Math.max(rt, b.railTris); most = Math.max(most, n);
    for (const Q of S.W.sets) { const M_ = Q.m.instanceMatrix.array; for (let i = 0; i < Q.n * 16; i++) if (!Number.isFinite(M_[i])) nan++; }
    inside(S.W, back);
  }
  check(D <= 14, `racks and loads: at most ${D} draws of 14 (${w}), over ${VIEWS.length} views`);
  check(tri <= 160000, `racks and loads: at most ${Math.round(tri)} triangles of 160000 (${wt})`);
  check(R <= 5, `rails, chains and hatches: at most ${R} draws (4, and the wheels of a hoist or a ring), ${Math.round(rt)} triangles`);
  check(nan === 0, 'every number of every matrix is one');
  check(back.size === 0, 'nothing drawn is turned inside out' + (back.size ? ': ' + [...back] : ''));
  console.log(`     at most ${most} racks in one view`);
  check(S.W.errors.length === 0, 'nothing failed on the way' + (S.W.errors.length ? ': ' + S.W.errors.join('; ') : ''));
  S.W.dispose(); check(S.game.scene.children.length === 0, 'disposed: nothing left in the scene');
};
// only programs the devices have already: each mesh drawn in one of bmat.js's forms
T.programs = () => {
  const S = hive(), have = new Set(BM.PROGRAM_FORMS.map(([n, h]) => { const m = n.includes('+') ? MAT.mv(...n.split('+')) : MAT[n]; return [m.fragmentShader === undefined ? '' : m.fragmentShader.length, JSON.stringify(m.defines), h === 'batch' ? 'inst' : h].join('|'); }));
  let bad = [];
  for (const Q of S.W.sets) { const m = Q.m.material, k = [m.fragmentShader.length, JSON.stringify(m.defines), Q.m.instanceColor ? 'instc' : 'inst'].join('|'); if (!have.has(k)) bad.push(Q.m.name); }
  check(!bad.length, 'no shader program but those the devices have' + (bad.length ? ': ' + bad.join(', ') : ''));
};

// ------------------------------------------------------------------------------------------------- positions
T.place = () => {
  const S = hive(); look(S, onRing(0.1, 28, Y2 + 2), onRing(0.5, 28, Y2 + 4)); say(S, 0.9, 'run', { S: 12.5, v0: 0.3, tau: 2.5 }); const t0 = clock; step(S, 200, 1 / 47);
  let worst = 0, n = 0; const o = new Float64Array(6), t = (clock - t0) / 1000;
  for (const w of WAYS()) { const F = M.fillet(w.pts, w.loop), sl = Math.floor(F.len / w.pitch + 1e-9), p = F.len / sl, S1 = 12.5 + 0.9 * t + (0.3 - 0.9) * 2.5 * (1 - Math.exp(-t / 2.5)); for (let k = 0; k < sl; k++) { S.W.slotAt('h', w.id, k, o); const q = M.at(F, (k * p + S1) % F.len); worst = Math.max(worst, Math.hypot(o[0] - q[0], o[1] - q[1], o[2] - q[2])); n++; } }
  check(worst < 1e-3, `every slot where the server has it: ${n} slots, ${(worst * 1000).toExponential(1)} mm at most`);
  // and drawn there: a drawn trolley stands on a slot's place
  let d = 0; const Q = S.W.trolley, spots = []; for (const w of ['ring2']) for (let k = 0; k < S.W.way('h', w).slots; k++) { S.W.slotAt('h', w, k, o); spots.push([o[0], o[1], o[2]]); }
  for (let i = 0; i < Q.n; i++) { const e = Q.M; d = Math.max(d, Math.min(...spots.map((s) => Math.hypot(s[0] - e[i * 16 + 12], s[1] - e[i * 16 + 13], s[2] - e[i * 16 + 14])))); }
  check(Q.n > 4 && d < 1e-3, `the ${Q.n} trolleys drawn hang on their slots`);
  // a resync that is off: eased away, never a jump and never backwards, ahead or behind, up to the limit (1.5 pitches), at speed, slowing to a
  // stand and halted - and a halted line that was drawn too far on stays where it is while it is seen
  const A = S.W.way('h', 'ring2');
  for (const [name, off, v, n] of [['0.4 m too far on', -0.4, 0.9, 300], ['2.9 m too far on', -2.9, 0.9, 700], ['2.9 m behind', 2.9, 0.9, 700], ['halting, 1.2 m too far on', -1.2, 0, 300], ['halted, 0.5 m behind', 0.5, 0, 600]]) {
    if (v > 0) { say(S, 0.9, 'run'); step(S, 600); } else if (name.startsWith('halted')) { say(S, 0, 'halt'); step(S, 900); }
    let last = A.z[6], jump = 0, back = 0, least = 1; say(S, v, v ? 'run' : 'halt', { S: last + off }); const e0 = Math.abs(A.z[5]);
    for (let i = 0; i < n; i++) { step(S); const d = A.z[6] - last; last = A.z[6]; jump = Math.max(jump, Math.abs(d)); least = Math.min(least, d); if (d < 0) back++; }
    check(near(e0, Math.abs(off), 0.02) && jump < 0.04 && back === 0 && (v === 0 && off < 0 || Math.abs(A.z[5]) < 0.02), `${name}: eased, at most ${(jump * 1000).toFixed(1)} mm a frame, ${back} frames backwards, ${Math.abs(A.z[5]).toFixed(3)} m left`);
  }
  say(S, 0, 'halt', { S: A.z[6] - 0.5 }); step(S, 60); const held = Math.abs(A.z[5]), at0 = S.cam.position.clone(); look(S, [252, Y2 + 2, 152], [306, Y2 + 4, 170]); step(S, 3); check(held > 0.4 && A.z[5] === 0, 'a halted line drawn too far on is put right once nobody sees it');
  look(S, at0.toArray(), onRing(0.5, 28, Y2 + 4)); say(S, 0.9, 'run', { v0: 0.9 }); step(S, 400);
  // a tab asleep for a minute: where the server has it at once
  clock += 60000; step(S); const F = A.F, want = A.z[0] + 0.9 * A.z[4]; check(near(A.z[6], want, 0.02) && F.len > 0, 'after a minute asleep the line is where it would be');
};

// ------------------------------------------------------------------------------------------------- loads change unseen
T.pop = () => {
  const S = hive(); say(S, 1.0, 'run', { v0: 1, q: 20 }); let seen = 0, hidden = 0, drawnBefore = new Map();
  const walk = (n, cam) => {
    for (let i = 0; i < n; i++) {
      cam(i); const was = new Map(); for (const N of S.W.list) for (const A of N.ways) was.set(A, [A.cl.slice(), A.cn.slice()]);
      step(S); const now1 = new Set(); for (let j = 0; j < S.W._rn; j++) now1.add(S.W._flat[j].id + ':' + S.W._rk[j]);
      for (const [A, [cl, cn]] of was) for (let k = 0; k < A.slots; k++) if (A.cl[k] !== cl[k] || A.cn[k] !== cn[k]) { if (now1.has(A.id + ':' + k) && drawnBefore.has(A.id + ':' + k)) seen++; else hidden++; }
      drawnBefore = new Map([...now1].map((k) => [k, 1]));
    }
  };
  walk(30, () => look(S, [270, Y2 + 2, 200], [306, Y2 + 4, 175]));
  say(S, 1.0, 'run', { q: 5 }); walk(1500, () => look(S, [270, Y2 + 2, 200], [306, Y2 + 4, 175]));
  say(S, 1.0, 'run', { q: 17, ride: [['a', 3, 'crowns', 4, 0, 30], ['c', 7, 'hoard', 2], ['a', 4, 'crowns', 6, 12.5, 40]] }); walk(1200, (i) => look(S, onRing(i / 500, 28, Y2 + 1.7), onRing(i / 500 + 0.4, 28, Y2 + 4)));
  check(seen === 0 && hidden > 300, `the stock changed twice: ${hidden} racks took a new load, ${seen} of them in sight`);
  const a = S.W.way('h', 'a'); check(a.cl[3] === VS.loadIndex('crowns') && a.cn[3] === 4, 'a ride\'s goods hang on its slot');
  check(a.rl[4] === -2 && a.wl[4] === a.use[4], 'goods still on their way to the loading station are not on the rack yet');
  check(S.W.setLoad('h', 'a', 5, 'gems', 3) && a.cl[5] === VS.loadIndex('gems') && a.cn[5] === 3 && !S.W.setLoad('h', 'a', 5, 'junk', 3) && !S.W.setLoad('h', 'zz', 5, 'gems', 3) && !S.W.setLoad('h', 'a', 1e9, 'gems', 3), 'an arm may hang goods on a slot in sight, and only real ones');
};

// ------------------------------------------------------------------------------------------------- the living motion
T.swing = () => {
  const S = hive(); look(S, [252, Y2 + 2, 152], [306, Y2 + 4, 170]); say(S, 1.1, 'run', { v0: 1.1 }); step(S, 400);
  const A = S.W.way('h', 'a'), calm = Math.max(...A.sw.map(Math.abs)); say(S, 0, 'jam', { tau: 0.25 });
  const first = new Map(), peak = new Float32Array(A.slots); let over = 0;
  for (let i = 0; i < 420; i++) { step(S); for (let k = 0; k < A.slots; k++) { const v = Math.abs(A.sw[k * 4]); if (v > peak[k]) peak[k] = v; if (v > calm + 0.05 && !first.has(k)) first.set(k, i); if (v > 0.36) over++; } }
  const e = [...first].map(([k, i]) => { let s = (k * A.pitch + A.z[6]) % A.len; s = Math.min(s, A.len - s); return [s, i / 60]; }).sort((x, y) => x[0] - y[0]);
  const n = e.length, mx = e.reduce((a, q) => a + q[0], 0) / n, my = e.reduce((a, q) => a + q[1], 0) / n, sl = e.reduce((a, q) => a + (q[0] - mx) * (q[1] - my), 0) / e.reduce((a, q) => a + (q[0] - mx) ** 2, 0);
  check(calm < 0.2 && Math.max(...peak) > 0.15 && over === 0, `running, a rack sways ${calm.toFixed(3)}; a jam throws it ${Math.max(...peak).toFixed(2)} rad and never over its stop`);
  check(n > 10 && sl > 0.04 && sl < 0.16, `the lurch runs down the line: ${(1 / sl).toFixed(1)} m/s over ${n} racks`);
  step(S, 1500); let still = 0; for (const v of A.sw) still = Math.max(still, Math.abs(v)); check(still < 0.06, `and dies away (${still.toFixed(3)} after 25 s)`);
  // the curtain: open while a rack is in it, shut between two
  const h = A.hat[0]; say(S, 0.8); let hi = 0, lo = 1; look(S, [304, Y2 + 3, 162], [310, Y2 + 4, 156]); for (let i = 0; i < 1500; i++) { step(S); hi = Math.max(hi, h.a[0]); lo = Math.min(lo, h.a[0]); }
  check(A.hat.length === 2 && hi > 0.85 && lo < 0.15, `a hatch's curtain parts for each rack (${hi.toFixed(2)}) and falls back (${lo.toFixed(2)})`);
};

// ------------------------------------------------------------------------------------------------- light, walls, junk
T.light = () => {
  const S = hive(); look(S, onRing(0.1, 28, Y2 + 2), onRing(0.5, 28, Y2 + 4)); S.hub.conduits.levels.set('h', { pw: [1, 1, 1] }); say(S, 0.9, 'run', { v0: 0.9 }); step(S, 120);
  const A = S.W.way('h', 'ring2'); let most = 0, was = Array.from(A.z.slice(13, 18)); const v = S.W.vLL, vv = [v.x, v.y, v.z];
  for (let i = 0; i < 600; i++) {
    if (i === 20) { S.hub.conduits.levels.set('h', { pw: [0, 0, 0] }); say(S, 0, 'jam', { tau: 0.25 }); } if (i === 300) { S.hub.conduits.levels.set('h', { pw: [1, 1, 1] }); say(S, 0.9); }
    step(S); const is = Array.from(A.z.slice(13, 18)); is.forEach((x, j) => { most = Math.max(most, Math.abs(x - was[j])); }); was = is; [v.x, v.y, v.z].forEach((x, j) => { most = Math.max(most, Math.abs(x - vv[j])); vv[j] = x; });
    if (i === 290) { S.dark = S.W.light.n; let k = 0; for (let q = 0; q < S.W.light.n; q++) k = Math.max(k, S.W.light.A[q * 4 + 3]); S.glow = k; S.pw = A.z[13]; }
  }
  check(most <= 0.05, `the lamps, the seam and the light move at most ${most.toFixed(3)} a frame`);
  check(S.pw < 0.01 && S.glow > 0.2, `without power the seam is dark and the racks still glow (${S.glow.toFixed(2)})`);
  // goods hung and taken in sight (an arm's work): the light drawn moves as gently - every light of the mesh, colour by colour, summed over a rack
  say(S, 0, 'halt', { v0: 0, q: 20 }); S.W.occlude = true; step(S, 300);
  let j = -1; for (let i = 0; i < S.W._rn; i++) if (S.W._rd[i] > 6 && S.W._rd[i] < 14 && S.W._flat[i] === A) { j = i; break; }
  const k = S.W._rk[j], Q = S.W.light, lum = () => { const c = [0, 0, 0]; for (let q = 0; q < Q.n; q++) for (let e = 0; e < 3; e++) c[e] += Q.A[q * 4 + 3] * Q.C[q * 3 + e]; return c; }; let jump = 0, rise = 0;
  for (const [res, n] of [[null, 0], ['lumen', 12], ['haem', 9], [null, 0], ['ichor', 2], ['ichor', 9]]) {
    let l = lum(); const l0 = l; S.W.setLoad('h', A.id, k, res, n);
    for (let i = 0; i < 90; i++) { step(S); const m = lum(); for (let e = 0; e < 3; e++) { jump = Math.max(jump, Math.abs(m[e] - l[e])); rise = Math.max(rise, Math.abs(m[e] - l0[e])); } l = m; }
  }
  check(j >= 0 && jump <= 0.05 && rise > 0.4, `goods hung and taken in sight: the rack's light moves ${rise.toFixed(2)}, at most ${jump.toFixed(3)} a frame`);
};
// what is heard: one lasting graph at most, let go when far, a jam's grind once (an audio context that only counts)
T.sound = () => {
  const S = hive(), got = {}, live = new Set(), P = () => ({ value: 0, v: 0, setTargetAtTime(v) { if (!Number.isFinite(v)) got.nan = 1; this.v = v; } });
  const node = () => ({ gain: P(), frequency: P(), Q: P(), connect() {}, disconnect() { live.delete(this); }, start() { live.add(this); }, stop() { live.delete(this); } }), note = (k) => (l) => { got[k] = (got[k] || 0) + 1; got[k + 'L'] = Math.max(got[k + 'L'] || 0, l); };
  S.game.audio = { ctx: { currentTime: 0, createBufferSource: node, createBiquadFilter: node, createOscillator: node, createGain: node }, master: {}, noise: {}, vol: { effects: 1 }, hollowGrind: note('grind'), hollowCreak: note('creak'), hollowRatchet: note('ratchet'), hollowClink: note('clink'), _tone: note('tone') };
  S.hub.deckSteps = (x, y, z) => S.hub.decks.deckSteps(x, y, z); S.hub.devices = null; S.game.ui = {}; S.game.entities = { map: new Map() };
  const fx = new FX.HollowFx(S.game, S.hub), run = (n) => { for (let i = 0; i < n; i++) { step(S); fx.update(1 / 60, S.cam); } };
  say(S, 0.9, 'run', { v0: 0.9 }); look(S, onRing(0.1, 28, Y2 + 2), onRing(0.5, 28, Y2 + 4)); run(600);
  const one = live.size, vol = fx.wy.hum && fx.wy.hum.gain.gain.v, cl = got.clink; say(S, 0, 'jam', { tau: 0.25 }); run(120); const jam = got.grind; run(300); const hush = fx.wy.hum === null || fx.wy.hum.gain.gain.v < 1e-3;
  check(one === 2 && vol > 0.01 && vol <= 0.09 && cl > 2 && cl < 30, `under a line: one rumble (${vol && vol.toFixed(3)}), ${cl} clicks in 10 s`);
  check(jam === 1 && hush && !got.nan, 'a jam grinds once and the line falls silent');
  say(S, 0.9); run(60); look(S, [-400, 80, -400], [0, 60, 0]); run(400); check(fx.wy.hum === null, 'far away nothing sounds'); fx.dispose();
};
T.sight = () => {
  const S = hive(); say(S, 0.9, 'run', { v0: 0.9 }); look(S, onRing(0.1, 28, Y2 + 2), onRing(0.5, 28, Y2 + 4)); step(S, 90);
  const drawn = () => { const c = {}; for (let j = 0; j < S.W._rn; j++) c[S.W._flat[j].id] = (c[S.W._flat[j].id] || 0) + 1; return c; }, a = drawn();
  let through = 0; for (let j = 0; j < S.W._rn; j++) if (S.W._rd[j] > 34) through++;
  check(a.ring2 > 8 && !a.ring3 && !a.a && through === 0, `in the ring only what the ring shows: ${JSON.stringify(a)}, none through its walls`);
  S.W.occlude = false; step(S, 2); const open = S.W._rn; S.W.occlude = true; step(S, 90); check(S.W._rn < open, `(${S.W._rn} racks, ${open} if walls hid nothing)`);
  look(S, onRing(0.1, 28, Y3 + 2), onRing(0.5, 28, Y3 + 4)); step(S, 90); const b = drawn(); check(b.ring3 > 5 && !b.ring2, 'a deck down, that deck\'s: ' + JSON.stringify(b));
  // the halls' own sight, where they have one: it may hide more, never show more, and one that throws is not asked again
  say(S, 0, 'halt', { v0: 0 }); look(S, onRing(0.1, 28, Y2 + 2), onRing(0.5, 28, Y2 + 4)); step(S, 90); const all = S.W._rn; let asked = 0;
  S.hub.halls = { sight: { sees: (d, x, y, z) => { asked++; return d === 2 && z < MZ + 10; } } }; step(S, 90); const some = S.W._rn; S.hub.halls = { sight: {} }; step(S, 90); const none = S.W._rn;
  check(asked > 50 && some > 0 && some < all && none === all, `the halls' sight is asked: ${all} racks, ${some} where it says so, ${none} without it`);
  { const w = console.warn; console.warn = () => {}; S.hub.halls = { sight: { sees() { throw new Error('no'); } } }; step(S, 90); console.warn = w; S.hub.halls = null; check(S.W._rn === all && S.W.errors.length === 1, 'a sight that throws hides nothing'); S.W._errs.clear(); S.W._blind = false; say(S, 0.9, 'run', { v0: 0.9 }); }
  // no rack in the rock: a drawn one is at most its own length past a hatch
  look(S, [304, Y2 + 3, 166], [310, Y2 + 4, 156]); let deep = 0; for (let i = 0; i < 400; i++) { step(S); for (let j = 0; j < S.W._rn; j++) { const A_ = S.W._flat[j], o = new Float64Array(6); if (!A_.rock.length) continue; S.W.slotAt('h', A_.id, S.W._rk[j], o); deep = Math.max(deep, o[0] - HALL[3] - 1); } }
  check(deep < 0.8, `a rack is gone once it is inside the wall (${deep.toFixed(2)} m)`);
  S.game.admin.camOn = true; step(S, 3); S.game.admin.camOn = false; check(S.W.errors.length === 0, 'the overseer\'s eye sees every deck without a fault');
};
// a ring's return wheels: lying where the plan has them, turning with the line, no rail round them, held from the vault; forgotten hives leave nothing
T.wheels = () => {
  const S = hive(), W = S.W, A = W.way('h', 'ring2'), w0 = A.wheels[0]; say(S, 0.9, 'run', { v0: 0.9 });
  look(S, onRing(2.2 - 0.35, 28, Y2 + 2.4), onRing(2.2, 28, Y2 + 5.4)); step(S, 90);
  const M_ = W.turn.M, ang = () => Math.atan2(M_[2], M_[0]), want = A.wheels.map((w) => w.p), d = (i) => Math.min(...want.map((p) => Math.hypot(p[0] - M_[i * 16 + 12], p[1] - M_[i * 16 + 13], p[2] - M_[i * 16 + 14])));
  check(A.wheels.length === 2 && W.turn.n === 2 && d(0) < 1e-4 && d(1) < 1e-4 && near(w0.r, 0.55, 1e-6), `the ring's ${W.turn.n} return wheels are drawn where the plan has them`);
  const a0 = ang(), s0 = A.z[6]; step(S, 30); let da = ang() - a0; da -= Math.round(da / 2 / Math.PI) * 2 * Math.PI; check(near(Math.abs(da), (A.z[6] - s0) / 0.55, 1e-3), `they turn with the line: ${da.toFixed(3)} rad in ${(A.z[6] - s0).toFixed(3)} m`);
  // (a rack hanging on a wheel goes round with it: the same way, the same angle)
  let k = -1; const o = new Float64Array(6); for (let i = 0; i < A.slots; i++) { W.slotAt('h', 'ring2', i, o); if (Math.hypot(o[0] - w0.p[0], o[2] - w0.p[2]) < 0.56) k = i; }
  for (let i = 0; i < 200 && k < 0; i++) { step(S); for (let j = 0; j < A.slots; j++) { W.slotAt('h', 'ring2', j, o); if (Math.hypot(o[0] - w0.p[0], o[2] - w0.p[2]) < 0.551) k = j; } }
  const turn = () => { W.slotAt('h', 'ring2', k, o); return Math.atan2(o[2] - w0.p[2], o[0] - w0.p[0]); }, r0 = turn(), v0 = ang(); step(S, 6); const less = (x) => x - Math.round(x / 2 / Math.PI) * 2 * Math.PI, dr = less(turn() - r0), dv = less(ang() - v0);
  check(k >= 0 && d(0) < 1e-4 && Math.abs(dr) > 0.05 && near(dr, dv, 1e-5), `and carry the racks round: ${dr.toFixed(4)} rad, the wheel ${dv.toFixed(4)}`);
  let on = 0, bare = 0; for (let i = 0; i < A.segN; i++) { const x = A.seg[i * 12 + 9], z = A.seg[i * 12 + 11], r = Math.min(...A.wheels.map((w) => Math.hypot(x - w.p[0], z - w.p[2]))); if (r < 0.54) { bare++; if (A.segW[i] === 0) on++; } }
  check(bare >= 8 && on === 0, `no rail round a wheel, its chain goes on (${bare} stretches)`);
  let claw = 0; for (let i = 0; i < A.sinN; i++) if (near(Math.hypot(A.sin[i * 12 + 9] - w0.p[0], A.sin[i * 12 + 11] - w0.p[2]), 0.62, 1e-3) && A.sin[i * 12 + 10] > w0.p[1] + 1.3) claw++; check(claw === 5, `a claw of ${claw} fingers from the vault holds each`);
  S.hub.decks.forget('h'); step(S, 2); check(W._rn === 0 && W.nets.size === 0 && W.raws.size === 0 && W.sets.every((Q) => Q.n === 0), 'a hive that is forgotten takes its racks with it');
  W.onMsg(S.plan); step(S, 2); check(W.nets.size === 0 && W.errors.length === 0, 'and a plan nobody keeps draws nothing');
  S.hub.decks.onPlan(S.plan); W.onMsg(S.plan); W.buildNow(); step(S, 90); check(W._rn > 0, 'told of again, it is there again');
};
// the plan's own hatches: on the wall's face it names, facing the way it says; junk among them: those at the ends of the rock
T.hatches = () => {
  const w = loopWay('a', 156, 176, MIX), mk = (h) => { const S = hive([{ ...w, hatch: h }]); return S.W.way('h', 'a').hat; }, s = w.rock[0][0], F = M.fillet(w.pts, true), p = M.at(F, s + 0.1).slice(0, 3);
  const own1 = mk([{ s: s + 0.1, p, n: [-1, 0], w: 1.6, h: 2.8, drop: 2.25 }]), junk = mk([null, 3, { s: NaN }, { s, p: [0, 0, 0], n: [1, 0] }, { s, p, n: [0, 1] }]), plain = mk(undefined);
  check(own1.length === 1 && near(own1[0].p[0], p[0], 1e-6) && near(own1[0].f[0] * own1[0].n, -1, 1e-6), 'a hatch stands where the plan has it and opens the way it says');
  check(junk.length === 2 && plain.length === 2 && plain.every((h) => near(h.f[0] * h.n, -1, 1e-3)), 'without one it stands where the rock begins, out of the wall');
};
// a crane (an open line, `span` to each side) and the deep hoist, as ways1's yard lays them: what hangs keeps to the room the server keeps free
T.crane = () => {
  const L = 14, yc = Y2 + 7, cr = { id: 'crane', m: 'bridge', deck: 2, decks: [2], loop: false, pts: [[262, yc, 170, 0], [262 + L, yc, 170, 0]], span: 4, pitch: L, slots: 1, rock: [], wheels: [], hatch: [], mix: [['plates', 1]], st: [], k: 0.5 };
  // (the way's slot a gap or not by its index: one that carries is taken)
  let i = 0; while (M.mix32(i, 0) % 9 === 0 || (M.mix32(i, 0) >>> 8) % 7 === 0) i++;
  const S = hive([...Array(i).fill(null), cr]), W = S.W, A = W.way('h', 'crane'), o = new Float64Array(6); look(S, [269, Y2 + 2, 182], [269, yc, 170]); say(S, 0.6, 'run', { S: 3, v0: 0.6, q: 20 }); step(S, 60);
  let most = 0, lo = 1e9, hi = -1e9, low = 9, high = -9, side = 0, segs = 1e9, turn = 0, was = null, dv = 0, v = 0;
  for (let n = 0; n < 6000; n++) {
    // (every 15 s the server says where it is, modulo the line's length)
    if (n % 900 === 899) say(S, 0.6, 'run', { S: A.z[6] % L, v0: 0.6, q: 20 });
    step(S); W.slotAt('h', 'crane', 0, o); const x = o[0] - 262;
    if (was !== null) { const d = x - was; most = Math.max(most, Math.abs(d)); if (n > 1) dv = Math.max(dv, Math.abs(d - v)); if (Math.sign(d) !== Math.sign(v) && v) turn++; v = d; }
    was = x; lo = Math.min(lo, x); hi = Math.max(hi, x);
    let k = 0; for (const Q of [W.rail, W.railM]) for (let q = 0; q < Q.n; q++) { const B = Q.M; if (Math.abs(B[q * 16 + 13] - yc + 0.15) < 1e-3 && Math.abs(B[q * 16 + 12] - o[0]) < 1e-3) { k++; side = Math.max(side, Math.abs(B[q * 16 + 14] - 170)); } } segs = Math.min(segs, k);
    for (let q = 0; q < W.blade.n; q++) { const B = W.blade.M, u = q * 16, y = B[u + 13] - B[u + 5]; if (Math.abs(B[u + 12] - o[0]) < 0.3 && B[u + 13] < yc - 0.2) low = Math.min(low, y - yc); }
    if (n === 100) high = W.trolley.n;
  }
  check(turn >= 3 && lo > 0 && lo < 0.5 && hi < L && hi > L - 0.5 && most < 0.0102 && dv < 0.001, `a crane goes to and fro, ${lo.toFixed(2)} to ${hi.toFixed(2)} of ${L} m, ${turn} turns through six messages, at most ${(most * 1000).toFixed(1)} mm a frame and ${(dv * 1000).toFixed(2)} mm more or less than in the last: no jump at an end`);
  check(segs >= 8 && side > 3.2 && side < 4 && high === 3, `its girder spans the hall on its two rails with three trolleys (${segs} pieces, ${side.toFixed(1)} m to a side)`);
  check(W.rack.n + W.mid.n === 0 && low > -0.62 && low < -0.5 && W.midB.n === 1, `no rack under it: its claws end ${(-low).toFixed(2)} m under the line and hold one of what it carries`);
  const z0 = [...W.trolley.M.slice(0, 48)]; say(S, 0, 'halt'); step(S, 900); const z1 = [...W.trolley.M.slice(0, 48)]; step(S, 60); check(z1.every((x, j) => x === W.trolley.M[j]) && z0.some((x, j) => x !== z1[j]), 'a halted crane stands, its grab too');
  const c0 = inside(W); check(c0.size === 0, 'nothing of the crane is turned inside out' + (c0.size ? ': ' + [...c0] : ''));
  check(W.errors.length === 0, 'nothing failed on the way'); W.dispose();
  // the hoist: slots 1.6 m apart, half a metre over and under the line and 0.6 to a side kept free; its line runs on through the rock sideways
  const x = 275, z = 175, F0 = Y2 + 1, T0 = Y2 + 8, ho = { id: 'deep', m: 'hoist', deck: 2, decks: [2], loop: true, pts: [[x, F0, z, 0.75], [x, F0, z + 1.5, 0.75], [x, 55, z + 1.5, 0.7], [x + 60, 55, z + 1.5, 0.7], [x + 60, 56.4, z + 1.5, 0.7], [x, 56.4, z + 1.5, 0.7], [x, 56.4, z, 0.7]], pitch: 1.6, mix: MIX, st: [], k: 0.6, hatch: [] };
  const F = M.fillet(ho.pts, true); let a = null; ho.rock = []; for (let s = 0; s < F.len; s += 0.01) { const inn = M.at(F, s)[1] > T0 + 2; if (inn && a === null) a = s; if (!inn && a !== null) { ho.rock.push([a, s]); a = null; } } ho.wheels = [[x, F0 + 0.75, z + 0.75, 0.75]];
  const R = hive([ho]), D = R.W, B = D.way('h', 'deep'), g = VS.rackGeo().rack; look(R, [x + 6, Y2 + 3, z + 5], [x, Y2 + 4, z + 0.75]); say(R, 0.6, 'run', { v0: 0.6, q: 20 }); step(R, 200);
  const q = g.attributes.position.array, Y = [], at6 = new Float64Array(6); let over = -9, wide = 0, up = -9, down = 9;
  for (let i1 = 0; i1 < D.rack.n; i1++) { const m = D.rack.M.subarray(i1 * 16, i1 * 16 + 16); let y0 = 9e9, y1 = -9e9, c = [0, 0]; for (let j = 0; j < q.length; j += 3) { const X = m[0] * q[j] + m[4] * q[j + 1] + m[8] * q[j + 2], y = m[1] * q[j] + m[5] * q[j + 1] + m[9] * q[j + 2] + m[13]; y0 = Math.min(y0, y); y1 = Math.max(y1, y); wide = Math.max(wide, Math.abs(X)); } Y.push([m[14] > z + 0.75, y0, y1]); let b = 9, by = 0; for (let k = 0; k < B.slots; k++) { D.slotAt('h', 'deep', k, at6); const e = Math.hypot(at6[0] - m[12], at6[2] - m[14]) + Math.abs(at6[1] - (y0 + y1) / 2); if (e < b) { b = e; by = at6[1]; } } up = Math.max(up, y1 - by); down = Math.min(down, y0 - by); }
  Y.sort((u, w) => u[0] - w[0] || u[1] - w[1]); for (let i1 = 1; i1 < Y.length; i1++) if (Y[i1][0] === Y[i1 - 1][0]) over = Math.max(over, Y[i1 - 1][2] - Y[i1][1]);
  check(Y.length >= 4 && over < 0 && wide < 0.6 && up < 0.5 && down > -0.5 && D.trolley.n === 0, `the hoist's ${Y.length} near crates hang clear of each other (${(-over).toFixed(2)} m between two) and keep to the room of their line: ${up.toFixed(3)} m over it, ${(-down).toFixed(3)} under, ${wide.toFixed(2)} to a side`);
  check(B.face[0] === 0 && B.wheels.length === 1 && near(B.wheels[0].r, 0.75, 1e-6) && Math.hypot(B.wheels[0].p[1] - F0 - 0.75, B.wheels[0].p[2] - z - 0.75) < 1e-6 && D.wheel.n === 1, 'one wheel to a half turn, where the plan has it, in the plane of the chain that is seen');
  const c1 = inside(D); check(c1.size === 0 && D.blade.n > 20, 'nothing of the hoist is turned inside out' + (c1.size ? ': ' + [...c1] : ''));
  D.dispose();
};
// a real plan (--plan): every way as long as the server says, every slot where and what the server says
T.real = () => {
  if (!PLAN) { console.log('     (no --plan: the wrapper gives one once the server\'s half is merged)'); return; }
  const S = hive(null, { plan: PLAN.msg }), hv = PLAN.msg.hive, w = {}, o = new Float64Array(6); for (const x of PLAN.want) w[x.id] = [PLAN.S, 0, 0, 1, 'halt'];
  S.W.onMsg({ t: 'hollow', kind: 'ways', hive: hv, w, q: PLAN.q, ride: [] }); const e = PLAN.msg.ext, mid = [(e[0] + e[2]) / 2, PLAN.msg.surf - 20, (e[1] + e[3]) / 2]; look(S, mid, [mid[0] + 5, mid[1], mid[2]]); step(S, 1);
  let n = 0, dl = 0, dp = 0, wrong = 0, first = '', wheels = 0, hat = 0;
  for (const x of PLAN.want) {
    const A = S.W.way(hv, x.id); if (!A) { check(false, x.id + ' is not there'); continue; }
    dl = Math.max(dl, Math.abs(A.len - x.len)); if (A.slots !== x.slot.length) { check(false, `${x.id}: ${A.slots} slots, the server has ${x.slot.length}`); continue; }
    for (const q of PLAN.msg.ways.find((w1) => w1.id === x.id).wheels || []) if (A.wheels.filter((e) => Math.abs(e.r - q[3]) < 0.05 && Math.hypot(e.p[0] - q[0], e.p[1] - q[1], e.p[2] - q[2]) < (A.up ? 0.5 : 0.01)).length === 1) wheels++;
    hat += A.hat.length;
    x.slot.forEach(([px, py, pz, gap, res, vn], k) => {
      n++; S.W.slotAt(hv, x.id, k, o); dp = Math.max(dp, Math.hypot(o[0] - px, o[1] - py, o[2] - pz));
      const l = A.wl[k], is = gap ? l === -1 : res === null ? l === VS.EMPTY : VS.LOADS[l] === res && A.wn[k] === vn; if (!is) { wrong++; first = first || `${x.id} slot ${k}: ${VS.LOADS[l]} ${A.wn[k]}, the server ${gap ? 'a gap' : res + ' ' + vn}`; }
    });
  }
  check(n > 300 && dl < 1e-6 && dp < 1e-3 && wrong === 0, `a real ${PLAN.name} plan: ${PLAN.want.length} ways, lengths within ${dl.toExponential(1)} m, ${n} slots within ${(dp * 1000).toExponential(1)} mm, ${wrong} carry another thing than the server says${first ? ' (' + first + ')' : ''}`);
  const W0 = PLAN.msg.ways.reduce((a, q) => a + (q.wheels || []).length, 0), H0 = PLAN.msg.ways.filter((q) => WY.DRAWN[q.m] === 1).reduce((a, q) => a + (q.hatch || []).length, 0);
  check(wheels === W0 && hat === H0 && S.W.errors.length === 0, `its ${W0} wheels and ${H0} hatches all stand (${wheels}, ${hat})`);
};
T.junk = () => {
  const J = [null, 0, 'x', [], {}, { id: 'a' }, { id: 'a', m: 'rack' }, { id: 'a', m: 'rack', pts: 'no' }, { id: 'a', m: 'rack', pts: [[1, 2], [3]] }, { id: 'a', m: 'rack', pts: [[200, 45, 200], [NaN, 0, 0]] }, { id: 'a', m: 'rack', pts: [[1e9, 45, 0], [1e9, 45, 9]] }, { id: 'j', m: '__proto__', pts: [[200, 45, 200], [210, 45, 200]] },
    { id: 'b', m: 'rack', deck: 'q', decks: [9, null], pts: [[200, 45, 200], [220, 45, 200], [220, 45, 210]], pitch: -4, slots: 1e12, rock: [[5], 'x', [9, 1], [NaN, 2]], wheels: [null, [1], [NaN, 0, 0, 1], [200, 45, 200, 9], [200, 45, 200, 0.5]], hatch: [7, null, { s: 1e9 }], mix: [['nope', 3], ['haem', -1], 7, ['__proto__', 2]], st: 'x' }, { id: 'c', m: 'hoist', loop: true, pts: [[200, 41, 200, 1], [200, 47, 200, 1], [200, 47, 202, 1], [200, 41, 202, 1]], mix: null }];
  const S = hive(J); look(S, [205, Y2 + 2, 196], [212, Y2 + 4, 201]); let threw = '';
  const msgs = [null, 0, 'x', {}, { kind: 'ways' }, { kind: 'plan' }, { kind: 'plan', hive: 'zz', ways: [1] }, { kind: 'ways', hive: 'h', w: 7, q: 'x', ride: 9 }, { kind: 'ways', hive: 'h', w: { b: [NaN, 1, 2, 3], c: 'x', d: [1, 2, 3, 4, 'run'], __proto__: [1] }, q: { haem: NaN, gel: 1e9, __proto__: 3 }, ride: [null, ['b'], ['b', -1, 'haem', 2], ['b', 1e9, 'haem', 2], ['b', 1, 'junk', 2], ['b', 1, 'haem', NaN], [{}, {}, {}, {}]] },
    { kind: 'ways', hive: 'h', w: { b: [1e18, 1e9, -1e9, 0, 'nonsense'], c: [Infinity, 0, 0, 0] } }, { kind: 'ways', hive: { toString: 1 }.x, w: {} }];
  const warn = console.warn; console.warn = () => {};
  try { for (const m of msgs) { S.W.onMsg(m); step(S, 3); } S.W.update(NaN, null); S.W.update(-1, { position: { x: NaN, y: 0, z: 0 } }); S.W.slotAt('q', 'b', 1, []); step(S, 5); } catch (e) { threw = String(e && e.stack); }
  console.warn = warn;
  let nan = 0; for (const Q of S.W.sets) for (let i = 0; i < Q.n * 16; i++) if (!Number.isFinite(Q.M[i])) nan++;
  check(!threw && S.W.errors.length === 0 && nan === 0, 'junk ways and junk messages: nothing thrown, nothing said, no junk drawn' + (threw || S.W.errors.length ? ': ' + threw + S.W.errors.join('; ') : '') + (nan ? ' (' + nan + ' bad numbers)' : ''));
  const E = hive(undefined); E.W.onMsg({ kind: 'plan', hive: 'h' }); step(E, 3); check(E.W.budget().racks === 0 && E.W.errors.length === 0, 'a plan without ways: nothing drawn');
  const N = hive([]); step(N, 3); check(N.W.errors.length === 0, 'an empty list too');
};

// ------------------------------------------------------------------------------------------------- the cost
T.cost = () => {
  const S = hive(WAYS(), { occlude: false }); say(S, 0.9, 'run', { v0: 0.9 }); look(S, [252, Y2 + 3, 152], [300, Y2 + 4, 200]); step(S, 200);
  const run = () => { clock += 1000 / 60; S.hub.decks.update(S.cam); S.W.update(1 / 60, S.cam); }; for (let i = 0; i < 3000; i++) run();
  const seen = S.W._rn;
  if (globalThis.gc) {
    // (a forced collection makes the engine compile some of this again, a burst of up to 1 MB in a round or two: 6 rounds to settle, then the
    // middle of 9, the worst said beside it)
    let worst = 0; const used = (f, n) => { const l = []; for (let j = 0; j < 15; j++) { gc(); const a = process.memoryUsage().heapUsed; for (let i = 0; i < n; i++) f(); l.push((process.memoryUsage().heapUsed - a) / n); } const m = l.slice(6).sort((x, y) => x - y); worst = m[8]; return m[4]; };
    const b = used(run, 1600); let who = '';
    if (b > 200) { const I = new inspector.Session(); I.connect(); I.post('HeapProfiler.startSampling', { samplingInterval: 64, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true }); for (let i = 0; i < 2000; i++) run(); I.post('HeapProfiler.stopSampling', (e, r) => { const by = new Map(), go = (q) => { const c = q.callFrame; if (q.selfSize) by.set(c.functionName + ':' + (c.lineNumber + 1), (by.get(c.functionName + ':' + (c.lineNumber + 1)) || 0) + q.selfSize); q.children.forEach(go); }; go(r.profile.head); who = [...by].sort((x, y) => y[1] - x[1]).slice(0, 8).map(([k, v]) => k + ' ' + Math.round(v / 2000)).join(', '); }); I.disconnect(); }
    check(b >= 0 && b <= 256, `nothing made in a frame: ${b.toFixed(0)} bytes (the light read, and numbers the engine boxes; the worst round ${worst.toFixed(0)})${who ? ' - ' + who : ''}`);
  } else console.log('     (no --expose-gc: the heap is not measured)');
  // (wall time decides; the processor's own time stands beside it, to tell a busy machine from a dear frame. All rounds count)
  const wall = [], cpu = [], at95 = (l) => l.sort((x, y) => x - y)[Math.floor(l.length * 0.95)].toFixed(2);
  for (let i = 0; i < 2000; i++) { const c = worked(), a = performance.now(); run(); wall.push(performance.now() - a); cpu.push(worked() - c); }
  const p95 = +at95(wall), say1 = `a frame's script with ${seen} racks in view: ${p95.toFixed(2)} ms at the 95th percentile, ${wall[1000].toFixed(2)} at the middle (the processor's time: ${at95(cpu)}, ${cpu[1000].toFixed(2)})`;
  if (TIMING) check(p95 <= 1.2 && seen >= 220, say1); else console.log('     ' + say1);
};

for (const k of Object.keys(T)) if (!ONLY || ONLY.includes(k)) { console.log('-- ' + k); try { await T[k](); } catch (e) { check(false, k + ' threw: ' + (e && e.stack)); } }
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
