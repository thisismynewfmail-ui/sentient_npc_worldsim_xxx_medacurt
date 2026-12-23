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
for (const sub of ['', 'hollow']) {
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
const ring = (id, d, r, dir, mix) => { const y = (d === 2 ? Y2 : Y3) + 5.75, c = [[MX - r, y, MZ - r, r], [MX + r, y, MZ - r, r], [MX + r, y, MZ + r, r], [MX - r, y, MZ + r, r]]; return { id, m: 'rack', deck: d, decks: [d], loop: true, pts: dir > 0 ? c : c.reverse(), pitch: 2, rock: [], mix, st: [{ id: 's', s: 10 }], k: 0.9 }; };
const MIX = [['haem', 5], ['ichor', 2], ['serum', 3], ['clotsilk', 3], ['silk', 2], ['lumen', 3]], MIX2 = [['plates', 3], ['gems', 2], ['geodes', 2], ['salt', 3], ['resin', 3], ['designs', 2], ['tools', 2], ['medicine', 2], ['bloom', 2], ['crowns', 1], ['hoard', 1], ['gel', 1], ['food', 1], ['water', 1]];
function loopWay(id, z0, z1, mix) {
  const y = Y2 + 6, w = { id, m: 'rack', deck: 2, decks: [2], loop: true, pts: [[253, y, z0, 1.6], [318, y, z0, 1.6], [318, y, z1, 1.6], [253, y, z1, 1.6]], pitch: 2, rock: [], mix, st: [], k: 1 }, F = M.fillet(w.pts, true);
  let a = null;
  for (let s = 0; s < F.len; s += 0.01) { const inn = M.at(F, s)[0] > HALL[3] + 1; if (inn && a === null) a = s; if (!inn && a !== null) { w.rock.push([a, s]); a = null; } }
  return w;
}
const plan = (ways) => ({ t: 'hollow', kind: 'plan', hive: 'h', gen: 2, rot: 0, surf: 64, ext: [160, 140, 330, 240], decks: [{ id: 2, y0: Y2, y1: Y2 + 9 }, { id: 3, y0: Y3, y1: Y3 + 9 }], wells: [], portals: [], halls: [{ id: 'great', deck: 2, kind: 'hall', box: HALL }], runs: [], ways });
const WAYS = () => [ring('out', 2, 28.85, 1, MIX), ring('back', 2, 27.15, -1, MIX2), ring('out3', 3, 28.85, 1, MIX2), ring('back3', 3, 27.15, -1, MIX), loopWay('a', 156, 176, MIX), loopWay('b', 160, 172, MIX2), loopWay('c', 180, 204, MIX.concat(MIX2)), loopWay('d', 184, 200, MIX2),
  { id: 'hoist', m: 'hoist', deck: 2, decks: [2, 3], loop: true, pts: [[260, 42.6, 189, 0.95], [260, 48, 189, 0.95], [260, 48, 191, 0.95], [260, 42.6, 191, 0.95]], pitch: 2.4, rock: [], mix: MIX, st: [], k: 0.6 }];
const H = 128;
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
const U = BM.makeUniforms(), MAT = BM.makeMaterials(U, BM.deviceTextures());
let clock = 1000;
function hive(ways = WAYS(), o = {}) {
  const game = { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(80, 16 / 9, 0.05, 600), world, admin: { camOn: false } };
  const hub = { devices: null, conduits: { levels: new Map() }, decks: null }; hub.decks = new DK.Decks(game, hub);
  const warn = console.warn; hub.said = []; console.warn = (...a) => hub.said.push(a.map(String).join(' '));
  let W; try { W = new WY.Ways(game, hub, { uniforms: U, materials: MAT, clock: () => clock, ...o }); hub.ways = W; const p = plan(ways); hub.decks.onPlan(p); W.onMsg(p); W.buildNow(); } finally { console.warn = warn; }
  return { game, hub, W, cam: game.camera };
}
const look = (S, p, t) => { const c = S.cam; c.position.set(...p); c.up.set(0, 1, 0); c.lookAt(...t); c.updateMatrixWorld(true); };
const step = (S, n = 1, dt = 1 / 60) => { for (let i = 0; i < n; i++) { clock += dt * 1000; S.hub.decks.update(S.cam); S.W.update(dt, S.cam); } };
const say = (S, v, st = 'run', o = {}) => {
  const w = {}; for (const n of S.W.list) for (const a of n.ways) w[a.id] = [o.S !== undefined ? o.S : a.z[6], o.v0 !== undefined ? o.v0 : a.z[7], v, o.tau || 1.2, st];
  const q = {}; for (const l of VS.LOADS) q[l] = o.q === undefined ? 16 : o.q;
  S.W.onMsg({ t: 'hollow', kind: 'ways', hive: 'h', w, q, ride: o.ride || [] });
};
const onRing = (a, r, y) => [MX + Math.cos(a) * r, y, MZ + Math.sin(a) * r];
const VIEWS = [];
for (let i = 0; i < 8; i++) { const a = i / 8 * 2 * Math.PI + 0.1; VIEWS.push(['the ring floor ' + i, onRing(a, 28, Y2 + 1.62), onRing(a + 0.4, 28, Y2 + 4.2)], ['the ring at rack height ' + i, onRing(a, 28, Y2 + 4.5), onRing(a - 0.4, 28, Y2 + 4.4)]); }
for (const [x, z, tx, tz] of [[252, 152, 300, 205], [280, 168, 305, 168], [306, 206, 255, 152], [255, 190, 305, 185], [280, 178, 252, 160]]) VIEWS.push([`the great hall from ${x},${z}`, [x, Y2 + 1.62, z], [tx, Y2 + 4, tz]], [`the great hall high from ${x},${z}`, [x, Y2 + 5, z], [tx, Y2 + 4.4, tz]]);

const T = {};
// ------------------------------------------------------------------------------------------------- the numbers
T.maths = () => {
  const r = 28.85, F = M.fillet(ring('x', 2, r, 1, []).pts, true);
  check(near(F.len, 2 * Math.PI * r, 1e-9), 'a ring of four corners is a circle of its radius (' + F.len.toFixed(6) + ' m)');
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
  const n = {}; for (let k = 0; k < 63000; k++) { const s = M.slot(4, k, [['haem', 5], ['gel', 2]], { haem: 0.5, gel: 1 }); const w = s.gap ? 'gap' : s.empty ? 'empty' : s.res; n[w] = (n[w] || 0) + 1; }
  check(near(n.gap / 7000, 1, 0.05) && near(n.empty / 8000, 1, 0.05) && near(n.haem / n.gel, 2.5, 0.1), 'one slot in nine a gap, one of the rest in seven empties, the others by the weights');
  let full = 0, some = 0; for (let k = 0; k < 9000; k++) { const u = M.slotU(M.mix32(4, k)); full += M.shown(9, 1 / 3, u) === 9; some += M.shown(9, 1, u) === 9; }
  check(full / 9000 > 0.15 && full / 9000 < 0.4 && some / 9000 > 0.9 && M.shown(9, 0, 0.5) === 0, 'about a third of the racks full at a third of the stock, nearly all at a full one, none at none');
  check([[null], [[]], [[[0, 0, 0]]], [[[0, 0, 0], [0, 0, 0]]], [[[0, 0, NaN], [1, 0, 0]]], [[[0, 0, 0], [1, 0, 0]], true], ['junk'], [{}]].every((a) => M.fillet(...a) === null) && M.at(null, 3).length === 6, 'no path from junk');
  // the server's own vectors, once they are there
  const f = path.join(HERE, 'tests', 'ways_vectors.json');
  if (!fs.existsSync(f)) { console.log('     (no tests/ways_vectors.json here: the server\'s half is not merged)'); return; }
  vectors(JSON.parse(fs.readFileSync(f, 'utf8')));
};
function vectors(J) {
  let dl = 0, dp = 0, dt = 0, nP = 0, bad = 0, n = 0;
  for (const w of J.paths || J.ways || []) {
    const F = M.fillet(w.pts, w.loop); nP++; if (!F) { bad++; continue; }
    if (typeof w.len === 'number') dl = Math.max(dl, Math.abs(F.len - w.len));
    for (const a of w.at || []) { const [s, p, t] = Array.isArray(a[1]) ? a : [a[0], a.slice(1, 4), a.slice(4, 7)], q = M.at(F, s); dp = Math.max(dp, Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2])); if (t && t.length === 3) dt = Math.max(dt, Math.hypot(q[3] - t[0], q[4] - t[1], q[5] - t[2])); }
  }
  for (const m of J.mix32 || J.mix || []) if (Array.isArray(m)) { n++; if (M.mix32(m[0], m[1]) !== m[2]) bad++; }
  for (const m of J.motion || []) { const a = Array.isArray(m) ? m : null; if (a && a.length >= 7) { n++; if (!near(M.metres(a[0], a[1], a[2], a[3], a[4]), a[5], 1e-6) || !near(M.speed(a[1], a[2], a[3], a[4]), a[6], 1e-6)) bad++; } }
  check(nP > 0 && dl < 1e-6 && dp < 1e-3 && dt < 1e-3 && bad === 0, `the server's vectors: ${nP} paths, lengths within ${dl.toExponential(1)}, points within ${(dp * 1000).toFixed(4)} mm, ${n} numbers, ${bad} wrong`);
}

// ------------------------------------------------------------------------------------------------- the shapes
T.shapes = () => {
  const L = VS.LOADS, seen = new Set(); let bad = '', most = 0, wide = 0;
  L.forEach((k, i) => {
    const g = VS.vesselGeo(i), v = VS.VESSELS[k], P = VS.places(v.n); g.computeBoundingBox(); const b = g.boundingBox;
    for (const a of ['position', 'instanceColor']) for (const x of g.attributes[a].array) if (!Number.isFinite(x)) bad = k;
    if (b.max.y > 0.36 || b.min.y < -0.05) bad = k + ' does not stand on its shelf';
    if (![6, 9, 12].includes(v.n)) bad = k + ' holds ' + v.n;
    for (let j = 0; j < v.n; j++) wide = Math.max(wide, Math.abs(P[j * 4]) + Math.max(b.max.x, -b.min.x), Math.abs(P[j * 4 + 2]) + Math.max(b.max.z, -b.min.z) - 0.33);
    most = Math.max(most, g.index.count / 3 * v.n); seen.add(g.index.count + ':' + b.max.y.toFixed(3));
  });
  check(!bad && L.length === 21, `${L.length} loads, each a shape of its own${bad ? ': ' + bad : ''}`);
  check(seen.size === L.length, 'no two loads the same shape');
  const R = VS.rackGeo(); let out = 0, low = 0;
  for (const g of [R.trolley, R.rack, VS.rackMid()]) { g.computeBoundingBox(); const b = g.boundingBox; out = Math.max(out, b.max.x, -b.min.x); low = Math.min(low, b.min.y); }
  check(out < 0.45 && low > -2.12 && wide < 0.5, `a rack keeps to its room: ${out.toFixed(2)} m to a side, ${(-low).toFixed(2)} m down (0.55 and 2.15 are kept clear)`);
  check(most <= 4500, `the richest load of a rack: ${most} triangles`);
  for (const i of [-1, 99]) if (VS.LOADS[i]) bad = 1;
  check(VS.loadIndex('nothing') === -1 && VS.loadIndex('__proto__') === -1 && VS.loadIndex(null) === -1 && VS.loadIndex('constructor') === -1, 'an unknown resource is no load');
};

// ------------------------------------------------------------------------------------------------- what is drawn
T.budget = () => {
  const S = hive(); say(S, 0.9, 'run', { v0: 0.9 });
  let D = 0, R = 0, tri = 0, rt = 0, w = '', wt = '', most = 0, nan = 0;
  for (const [name, p, t] of VIEWS) {
    look(S, p, t); step(S, 90);
    const b = S.W.budget(), n = S.W.stat[0] + S.W.stat[1] + S.W.stat[2];
    if (b.racks > D || (b.racks === D && !w)) { D = b.racks; w = name; }
    if (b.tris > tri) { tri = b.tris; wt = name; }
    R = Math.max(R, b.rails); rt = Math.max(rt, b.railTris); most = Math.max(most, n);
    for (const Q of S.W.sets) { const M_ = Q.m.instanceMatrix.array; for (let i = 0; i < Q.n * 16; i++) if (!Number.isFinite(M_[i])) nan++; }
  }
  check(D <= 14, `racks and loads: at most ${D} draws of 14 (${w}), over ${VIEWS.length} views`);
  check(tri <= 160000, `racks and loads: at most ${Math.round(tri)} triangles of 160000 (${wt})`);
  check(R <= 5, `rails, chains and hatches: at most ${R} draws (4, and the hoist's wheels), ${Math.round(rt)} triangles`);
  check(nan === 0, 'every number of every matrix is one');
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
  let d = 0; const Q = S.W.trolley, spots = []; for (const w of ['out', 'back']) for (let k = 0; k < S.W.way('h', w).slots; k++) { S.W.slotAt('h', w, k, o); spots.push([o[0], o[1], o[2]]); }
  for (let i = 0; i < Q.n; i++) { const e = Q.M; d = Math.max(d, Math.min(...spots.map((s) => Math.hypot(s[0] - e[i * 16 + 12], s[1] - e[i * 16 + 13], s[2] - e[i * 16 + 14])))); }
  check(Q.n > 4 && d < 1e-3, `the ${Q.n} trolleys drawn hang on their slots`);
  // a resync that is 0.4 m off: eased away, never a jump, never backwards
  const A = S.W.way('h', 'out'), s0 = A.z[6]; let jump = 0, back = 0, last = s0;
  say(S, 0.9, 'run', { S: s0 - 0.4, v0: 0.9 });
  for (let i = 0; i < 300; i++) { step(S); const v = A.z[6] - last; last = A.z[6]; jump = Math.max(jump, Math.abs(v)); if (v < 0) back++; }
  check(jump < 0.03 && back === 0 && Math.abs(A.z[5]) < 0.01, `a correction is eased: at most ${(jump * 1000).toFixed(1)} mm a frame, never backwards`);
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
  say(S, 1.0, 'run', { q: 17, ride: [['a', 3, 'crowns', 4], ['c', 7, 'hoard', 2]] }); walk(1200, (i) => look(S, onRing(i / 500, 28, Y2 + 1.7), onRing(i / 500 + 0.4, 28, Y2 + 4)));
  check(seen === 0 && hidden > 300, `the stock changed twice: ${hidden} racks took a new load, ${seen} of them in sight`);
  const a = S.W.way('h', 'a'); check(a.cl[3] === VS.loadIndex('crowns') && a.cn[3] === 4, 'a ride\'s goods hang on its slot');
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
  const A = S.W.way('h', 'out'); let most = 0, was = Array.from(A.z.slice(13, 18)); const v = S.W.vLL, vv = [v.x, v.y, v.z];
  for (let i = 0; i < 600; i++) {
    if (i === 20) { S.hub.conduits.levels.set('h', { pw: [0, 0, 0] }); say(S, 0, 'jam', { tau: 0.25 }); } if (i === 300) { S.hub.conduits.levels.set('h', { pw: [1, 1, 1] }); say(S, 0.9); }
    step(S); const is = Array.from(A.z.slice(13, 18)); is.forEach((x, j) => { most = Math.max(most, Math.abs(x - was[j])); }); was = is; [v.x, v.y, v.z].forEach((x, j) => { most = Math.max(most, Math.abs(x - vv[j])); vv[j] = x; });
    if (i === 290) { S.dark = S.W.light.n; let k = 0; for (let q = 0; q < S.W.light.n; q++) k = Math.max(k, S.W.light.A[q * 4 + 3]); S.glow = k; S.pw = A.z[13]; }
  }
  check(most <= 0.05, `the lamps, the seam and the light move at most ${most.toFixed(3)} a frame`);
  check(S.pw < 0.01 && S.glow > 0.2, `without power the seam is dark and the racks still glow (${S.glow.toFixed(2)})`);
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
  check(a.out > 4 && a.back > 3 && !a.out3 && !a.back3 && !a.a && through === 0, `in the ring only what the ring shows: ${JSON.stringify(a)}, none through its walls`);
  S.W.occlude = false; step(S, 2); const open = S.W._rn; S.W.occlude = true; step(S, 90); check(S.W._rn < open, `(${S.W._rn} racks, ${open} if walls hid nothing)`);
  look(S, onRing(0.1, 28, Y3 + 2), onRing(0.5, 28, Y3 + 4)); step(S, 90); const b = drawn(); check(b.out3 > 5 && !b.out, 'a deck down, that deck\'s: ' + JSON.stringify(b));
  // no rack in the rock: a drawn one is at most its own length past a hatch
  look(S, [304, Y2 + 3, 166], [310, Y2 + 4, 156]); let deep = 0; for (let i = 0; i < 400; i++) { step(S); for (let j = 0; j < S.W._rn; j++) { const A_ = S.W._flat[j], o = new Float64Array(6); if (!A_.rock.length) continue; S.W.slotAt('h', A_.id, S.W._rk[j], o); deep = Math.max(deep, o[0] - HALL[3] - 1); } }
  check(deep < 0.8, `a rack is gone once it is inside the wall (${deep.toFixed(2)} m)`);
  S.game.admin.camOn = true; step(S, 3); S.game.admin.camOn = false; check(S.W.errors.length === 0, 'the overseer\'s eye sees every deck without a fault');
};
T.junk = () => {
  const J = [null, 0, 'x', [], {}, { id: 'a' }, { id: 'a', m: 'rack' }, { id: 'a', m: 'rack', pts: 'no' }, { id: 'a', m: 'rack', pts: [[1, 2], [3]] }, { id: 'a', m: 'rack', pts: [[200, 45, 200], [NaN, 0, 0]] }, { id: 'a', m: 'rack', pts: [[1e9, 45, 0], [1e9, 45, 9]] }, { id: 'j', m: '__proto__', pts: [[200, 45, 200], [210, 45, 200]] },
    { id: 'b', m: 'rack', deck: 'q', decks: [9, null], pts: [[200, 45, 200], [220, 45, 200], [220, 45, 210]], pitch: -4, slots: 1e12, rock: [[5], 'x', [9, 1], [NaN, 2]], mix: [['nope', 3], ['haem', -1], 7, ['__proto__', 2]], st: 'x' }, { id: 'c', m: 'hoist', loop: true, pts: [[200, 41, 200, 1], [200, 47, 200, 1], [200, 47, 202, 1], [200, 41, 202, 1]], mix: null }];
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
