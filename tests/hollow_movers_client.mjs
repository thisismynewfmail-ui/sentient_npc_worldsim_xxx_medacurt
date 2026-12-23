// The Ways' movers and loading arms on the browser's own code, in Node (run by test_hollow_movers_client.py; see there).
import { registerHooks } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), JS = pathToFileURL(ROOT + '/web/js/hollow/').href;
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

// ---------------------------------------------------------------------------------------------- 1. the path
{
  const r = 28.55, ring = MV.fillet([[-r, 5, -r, r], [r, 5, -r, r], [r, 5, r, r], [-r, 5, r, r]], true), Q = new Float64Array(8);
  check(Math.abs(ring.len - 2 * Math.PI * r) < 1e-6, 'a square rounded by its half side is a circle: ' + ring.len.toFixed(4));
  let off = 0, tang = 0, jump = 0, px = null;
  for (let s = 0; s < ring.len; s += 0.37) { Q[0] = s; MV.pathAtQ(ring, Q); off = Math.max(off, Math.abs(Math.hypot(Q[1], Q[3]) - r)); tang = Math.max(tang, Math.abs(Q[1] * Q[4] + Q[3] * Q[6]) / r); }
  check(off < 1e-9 && tang < 1e-9, 'every point of it on the radius, every tangent square to it');
  const S = SC.scenes();
  for (const w of S.plan.ways) {
    const p = MV.fillet(w.pts, w.loop);
    px = null;
    for (let s = 0; s <= p.len - 1e-9; s += 0.01) { Q[0] = s; MV.pathAtQ(p, Q); if (px) jump = Math.max(jump, Math.abs(Math.hypot(Q[1] - px[0], Q[2] - px[1], Q[3] - px[2]) - 0.01)); px = [Q[1], Q[2], Q[3]]; }
  }
  check(jump < 1e-4, 'the scene\'s ways are without a break: a centimetre along is a centimetre moved');
  const h = 1e-4; check(Math.abs((MV.metres(3, 0.2, 0.9, 2.5, 1 + h) - MV.metres(3, 0.2, 0.9, 2.5, 1 - h)) / (2 * h) - (0.9 - 0.7 * Math.exp(-1 / 2.5))) < 1e-6, 'the metres run are the integral of the speed');
  // the server's own rule (sentient/hollow/ways_path.py): a few of its vectors by heart, and all of them where the file is
  const G = MV.fillet([[0, 0, 0, 9], [6, 0, 0, 2], [6, 0, 4, 5], [-3, 0, 8, 1]], true), g = [13.375658970167875, -2.1715575541241066, 0, 6.478003389670542, -0.3467454485537853, 0, -0.93795927092131];
  Q[0] = g[0]; MV.pathAtQ(G, Q); check(Math.abs(G.len - 23.664627408758548) < 1e-9 && g.every((x, i) => Math.abs(Q[i] - x) < 1e-9), 'corners that want more of a side than it has share it as the server shares it');
  const mix = [['haem', 5], ['gel', 2], ['serum', 1]], r0 = MV.slotRule(0, 0, mix), r1 = MV.slotRule(0, 1, mix);
  check(MV.mix32(3, 84) === 1323228369 && MV.mix32(255, 65535) === 1627972692 && r0.res === 'haem' && r0.u === 0.750396728515625 && r1.res === 'gel' && r1.u === 0.08404541015625 && MV.shownOf(8, 0.35, r1.u) === 8 && MV.shownOf(8, 0, r1.u) === 2 && MV.shownOf(8, 0, r0.u) === 0, 'and a slot carries what the server says it carries');
  let vec = null; try { vec = JSON.parse(fs.readFileSync(ROOT + '/tests/ways_vectors.json', 'utf8')); } catch (e) { /* not on this branch yet */ }
  if (vec) {
    let far = 0, wrong = 0;
    for (const v of vec.paths) { const f = MV.fillet(v.pts, v.loop); far = Math.max(far, Math.abs(f.len - v.len) * 1000); for (const a of v.at) { Q[0] = v.loop ? ((a[0] % f.len) + f.len) % f.len : Math.max(0, Math.min(f.len, a[0])); MV.pathAtQ(f, Q); for (let i = 1; i < 7; i++) far = Math.max(far, Math.abs(Q[i] - a[i])); } }
    for (const v of vec.mix32) if (MV.mix32(v[0], v[1]) !== v[2]) wrong++;
    for (const [i, k, q, N, gap, empty, res, u, n] of vec.slot) { const o = MV.slotRule(i, k, vec.slot_mix); if (o.gap !== gap || o.empty !== empty || o.res !== res || o.u !== u || (gap || empty ? 0 : MV.shownOf(N, q / 20, u)) !== n) wrong++; }
    check(far < 1e-3 && !wrong, `ways_vectors.json: ${vec.paths.length} paths within ${far.toExponential(1)} m, ${vec.slot.length} slots, ${wrong} wrong`);
  } else console.log('note  tests/ways_vectors.json is not on this branch');
  for (const j of [null, 7, [], [[0, 0, 0]], [[0, 0, 0], [NaN, 1, 1]], [[0, 0, 0], 'x'], [[1, 1, 1], [1, 1, 1]]]) if (MV.fillet(j, false) || MV.fillet(j, true)) check(false, 'junk points give no path: ' + JSON.stringify(j));
}

// ---------------------------------------------------------------------------------------------- 2. nobody's space
// the people themselves, measured again on the crowd figure: every pose this tree draws lies inside its layers of REACH
{
  const F = new SI.Figure(), V = new THREE.Vector3(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1);
  let worst = 0, where = '', n = 0; const each = {};
  for (const name of Object.keys(ARM.REACH)) {
    const kind = name === 'healer' ? 'arbour' : name, slot = name === 'healer' ? 1 : 0, K = DV.kindDef(kind);
    if (!K || !K.pose || !K.seats || !K.seats.length) continue;
    const pose = SI.poseOfSlot(K.pose, slot);
    if (pose !== name) continue;
    n++;
    const L = ARM.REACH[name], def = PZ.poseDef && PZ.poseDef(pose), modes = [...new Set([...(def && def.modes ? Object.keys(def.modes) : []), 'endure', 'struggle', 'watch'])];
    for (const m of modes) for (const h of [150, 178, 192]) for (const b of [0, 3]) {
      F.reset(Object.assign({}, SI.DEFAULT_LOOK, { h, b, seed: h + b }), 0); F.world.compose(V.set(0, 0, 0), q.identity(), one);
      Object.assign(F.hold, { k: pose, m, sg: 1, sa: 0, ey: 1, at: [0, 0, 0], f: 0, s: slot, u: undefined });
      for (let i = 0; i < 40; i++) {
        F.pose(F.hold, 0.17);
        if (i < 5) continue;
        for (let j = 0; j < 17; j++) {
          const o = j * 7, t = F.boxes; if (!t[o + 4]) continue;
          for (let c = 0; c < 8; c++) {
            V.set(t[o + 1] + (c & 1 ? 0.5 : -0.5) * t[o + 4], t[o + 2] + (c & 2 ? 0.5 : -0.5) * t[o + 5], t[o + 3] + (c & 4 ? 0.5 : -0.5) * t[o + 6]).applyMatrix4(F.J[t[o]]);
            const k = Math.floor((V.y - ARM.LAYER0) / ARM.LAYER);
            let best = Infinity;
            for (let a = k - 1; a <= k + 1; a++) { const l = L[Math.max(0, Math.min(L.length - 1, a))]; best = Math.min(best, Math.max(l[0] - V.x, V.x - l[2], l[1] - V.z, V.z - l[3], 0)); }
            const top = V.y - (ARM.LAYER0 + ARM.LAYER * L.length); if (top > 0) best = Math.max(best, top);
            each[name] = Math.max(each[name] || 0, best);
            if (best > worst) { worst = best; where = `${name}/${m}/${h} (${V.x.toFixed(2)}, ${V.y.toFixed(2)}, ${V.z.toFixed(2)})`; }
          }
        }
      }
    }
  }
  if (process.env.EACH) console.log(each);
  check(n > 0 && worst < 0.12, `the people of ${n} poses, every mode, 1.50-1.92 m, stay within the space the arms keep out of (worst ${worst.toFixed(3)} m out ${where}; the arms keep 0.14 m of air)`);
}
// every arm of every kind at six places a rail may run: no point of a link, the hand or its load in her space, over every
// move, at every place of the slot, drawn up by any part - the finest walk
const RAILS = { front: [[0, 5.75, -3.2], [1, 0, 0]], near: [[0, 5.75, -2.2], [1, 0, 0]], back: [[0, 5.75, 3], [1, 0, 0]], left: [[-3, 5.75, 0], [0, 0, 1]], right: [[3, 5.75, 0], [0, 0, 1]], low: [[0, 3.9, -2.6], [1, 0, 0]] };
const fake = (kind, a = 0) => ({ kind, key: '0,0,0', ox: 0, oy: 0, oz: 0, cos: Math.cos(a), sin: Math.sin(a), pos: [0, 0, 0], occ: ['p'], pw: 1, seed: 7 });
{
  let made = 0, none = [], touch = [], kinds = 0;
  for (const kind of new Set([...Object.keys(ARM.OUT), ...Object.keys(ARM.IN)])) {
    const K = DV.kindDef(kind); if (!K) continue;
    kinds++;
    let any = 0;
    for (const w in RAILS) for (const a of [0, Math.PI / 2]) {
      const dev = fake(kind, a), arm = ARM.planArm(RAILS[w][0], RAILS[w][1], dev, K, { do: 'both', seed: 7 });
      if (!arm) continue;
      made++; any++;
      if (arm.a !== 'chute' && ARM.sweepArm(arm, ARM.spaceOf(dev, K), 2).body) touch.push(kind + '/' + w);
    }
    if (!any) none.push(kind);
  }
  check(!touch.length, `${made} arms at ${kinds} kinds: none ever enters the space of the person in the machine ${touch.join(' ')}`);
  console.log('note  no arm at any of the six rails (their models on this tree are stubs, or the port is walled in): ' + (none.join(' ') || 'none'));
  for (const k of ['loom', 'orrery', 'spinneret', 'palate']) check(!!ARM.planArm(RAILS.front[0], RAILS.front[1], fake(k), DV.kindDef(k), { do: 'both' }), 'the ' + k + ' has its arm');
  // where the server's own planner puts stations: every machine and rail of four hives it planned, as they stood in December
  // [kind, arm, do, the quarter it is turned by, the rail's point from the anchor cell, its way there, the seats as the hive
  // laid them, their middle where there are several]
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
  // (a machine as the device manager keeps it: devices.js, its own origin and layout)
  const stood = ([kind, , , f, , , sc, ax]) => {
    const K = DV.kindDef(kind), a = -f * Math.PI / 2, c = Math.cos(a), s = Math.sin(a), o = (ax && K.origin) || [0, 0, 0], m = ax || [0, 0, 0], dev = fake(kind, a);
    Object.assign(dev, { f, g: ax ? { sc, ax } : { sc }, slots: sc.length, ox: 0.5 + m[0] - (o[0] * c + o[2] * s), oy: m[1] - o[1], oz: 0.5 + m[2] - (-o[0] * s + o[2] * c), pick: K.pick });
    if (typeof K.layoutOf === 'function') { const L = K.layoutOf(dev, (q) => { const x = 0.5 + q[0] - dev.ox, z = 0.5 + q[2] - dev.oz; return [x * c - z * s, q[1] - dev.oy, x * s + z * c]; }); if (L && L.pick) dev.pick = L.pick; }
    return dev;
  };
  const less = [], hit = [], slow = []; let n = 0, most = 0;
  for (const row of REAL) {
    const [kind, a, d, , p, t] = row, K = DV.kindDef(kind); if (!K) continue;
    const dev = stood(row), arm = ARM.planArm(p, t, dev, K, { a, do: d, seed: 7 });
    if (Object.prototype.hasOwnProperty.call(ARM.NONE, kind) && !ARM.OUT[kind] && !ARM.IN[kind]) { if (arm) less.push(kind + ' has one'); continue; }
    if (!arm) { less.push(kind + ' ' + p); continue; }
    n++;
    if (arm.a !== 'chute' && ARM.sweepArm(arm, ARM.spaceOf(dev, K), 2).body) hit.push(kind + ' ' + p);
    most = Math.max(most, arm.meetOut); if (arm.meetOut > 5) slow.push(kind + ' ' + arm.meetOut.toFixed(1));
  }
  check(!less.length && n > 40, `${n} stations as the server plans them, rails up to 9 m over the floor: each has its arm ${less.join('; ')}`);
  check(!hit.length && !slow.length, `none of them enters anybody's space, none needs longer than ${most.toFixed(1)} s from its first reach to the slot ${hit.concat(slow).join('; ')}`);
  // every good a kind makes or eats by the server's rows is in a table: an arm's, or the one that says why not
  let R = null; try { R = JSON.parse(process.env.ROWS || 'null'); } catch (e) { /* run by hand */ }
  if (R) {
    const lost = []; let goods = 0;
    for (const k in R) for (const [d, T] of [['makes', ARM.OUT], ['eats', ARM.IN]]) for (const r of R[k][d]) { if (!MV.GOODS[r]) continue; goods++; if (!(T[k] && T[k].res.includes(r)) && !(ARM.NONE[k] && ARM.NONE[k][r])) lost.push(k + ' ' + d + ' ' + r); }
    check(goods > 40 && !lost.length, `${goods} goods the kinds' rows name: each has its arm or its reason ${lost.join('; ')}`);
  }
  // what a kind says itself goes before the table
  const own = ARM.portOf('loom', { out: [1, 2, 3] }, 'out'); check(own.p[0] === 1 && own.p[2] === 3 && own.res[0] === 'plates', 'a kind\'s own `out` wins over the table');
  check(ARM.portOf('nosuch', null, 'out') === null && ARM.portOf('constructor', {}, 'in') === null, 'an unknown kind has no port');
}

// ---------------------------------------------------------------------------------------------- 3. the timing
const at = (a, o) => [a.v[o], a.v[o + 1], a.v[o + 2]], dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
{
  const io = new Float64Array(6), K = DV.kindDef('orrery');
  let late = 0, far = 0, long = 0, runs = 0, short = 9, jerk = 0;
  for (const v of [0.35, 0.6, 0.9, 1.2]) for (const start of [-2.6, -4, -7]) for (const dt of [1 / 60, 1 / 25]) {
    const arm = ARM.planArm(RAILS.front[0], RAILS.front[1], fake('orrery'), K, { do: 'both' });
    ARM.giveJob(arm, 1, 5, 'haem', 1);
    let o = start, t = 0, t0 = -1, took = -1, hung = -1, was = at(arm, ARM.TIP);
    for (let i = 0; i < 4000 && hung < 0; i++) {
      o += v * dt; t += dt;
      io[0] = dt; io[1] = v; io[2] = o; io[3] = 80; io[4] = 99; io[5] = 1;
      const e = ARM.stepArm(arm, io);
      if (arm.leg >= 0 && t0 < 0) t0 = t;
      if (e === 1) { took = t; if (dist(at(arm, ARM.TIP), at(arm, ARM.POUT)) > 0.12) far++; }
      if (e === 2) { hung = t; if (dist(at(arm, ARM.TIP), at(arm, ARM.HANG)) > 0.1 || Math.abs(o) > ARM.TRACK) late++; }
      const p = at(arm, ARM.TIP); jerk = Math.max(jerk, dist(p, was) / dt); was = p;
    }
    runs++;
    if (took < 0 || hung < 0) { late++; continue; }
    long = Math.max(long, hung - t0); short = Math.min(short, hung - t0);
  }
  check(!late && !far, `${runs} moves at 0.35-1.2 m/s, 25 and 60 frames a second: the piece taken at the machine's own tray and hung on its own slot as it passed`);
  check(long <= 3.05 && short >= 2, `from the first reach to the letting go ${short.toFixed(2)}-${long.toFixed(2)} s`);
  check(jerk < 20, `never a jump: at most ${jerk.toFixed(1)} m/s at the claw`);
  // a halted way: it waits; somebody near: it draws up, and goes on when she has gone
  const arm = ARM.planArm(RAILS.front[0], RAILS.front[1], fake('orrery'), K, { do: 'both' });
  ARM.giveJob(arm, 1, 5, 'haem', 1);
  let o = -2.4, v = 0.9, e2 = 0, waited = true, fl = 0, up = 0;
  const step = (n, near) => { for (let i = 0; i < n; i++) { o += v / 60; io[0] = 1 / 60; io[1] = v; io[2] = o; io[3] = 80; io[4] = near; io[5] = 1; const e = ARM.stepArm(arm, io); if (e === 2) e2++; if (e === 4) fl++; } };
  step(70, 99); step(14, 0.9); up = arm.n[ARM.N_F]; check(fl === 1 && up > 0.99, 'somebody at 0.9 m: drawn up within a quarter of a second'); v = 0;
  const y = arm.v[ARM.TIP + 1]; step(120, 0.9); check(arm.n[ARM.N_F] === 1 && Math.abs(arm.v[ARM.TIP + 1] - y) < 0.1 && e2 === 0, 'it stays up while she stands there');
  o = -2.2; step(600, 99); waited = arm.got && e2 === 0; check(waited, 'the way halted short of it: it holds what it took and waits');
  v = 0.9; step(400, 99); check(e2 === 1 && !arm.got, 'the way runs again: hung');
  io[5] = 0; const y1 = arm.v[ARM.TIP + 1]; for (let i = 0; i < 300; i++) { io[0] = 1 / 60; io[2] = NaN; io[4] = 99; io[5] = 0; ARM.stepArm(arm, io); } check(arm.v[ARM.TIP + 1] < y1 - 0.25, 'without power it sags');
}

// ---------------------------------------------------------------------------------------------- 4. the whole part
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
{
  const T = stand();
  check(MV.makeMovers(T.hub, { x: 1 }) === T.M && T.M.env.x === 1, 'one part a hub: a second call returns it with its env merged in');
  T.M.onMsg(T.S.plan); T.M.onMsg(T.S.live); T.M.buildNow(); T.step(400);
  const H = T.M.hives.get('g1'), rail = H.by.get('d2.hall.rail');
  check(H.arms.length === 4 && H.arms.every((A) => A.arm), 'the four machines of the scene have their arms');
  // a ride: held by the arm, then on its slot
  const A = H.arms.find((x) => x.st.dev.startsWith('orrery'));
  for (const x of H.arms) x.feed = 1e6;
  T.step(400);
  const L = rail.L, pick = () => { let b = -1, bd = 99; for (let k = 0; k < rail.slots; k++) { const o = ((A.st.s - k * rail.pitch - L[6]) % rail.len + rail.len) % rail.len; if (o > 2.8 && o < bd) { bd = o; b = k; } } return b; };
  const k = pick();
  T.M.onMsg(Object.assign(SC.ride(T.S, k, 'haem'), { w: {} }));
  check(T.M.holding('g1', 'd2.hall.rail', k) === 1, 'a ride just named: still in the arm\'s keeping (holding 1)');
  let hungAt = null, t = 0;
  for (; t < 12 && T.M.holding('g1', 'd2.hall.rail', k); t += 1 / 60) T.step(1);
  if (!T.M.holding('g1', 'd2.hall.rail', k)) hungAt = A.arm.n[ARM.N_OFF];
  check(hungAt !== null && Math.abs(hungAt) <= ARM.TRACK, `hung after ${t.toFixed(1)} s, ${hungAt === null ? '-' : hungAt.toFixed(2)} m from the station`);
  check(T.sounds.some((s) => s[0] === 'take') && T.sounds.some((s) => s[0] === 'hang'), 'the claw and the hook are heard');
  T.M.onMsg(Object.assign({}, T.S.live, { w: {}, ride: [] })); check(rail.ride[k] === 0, 'a ride that is over is over');
  // a slot that has got away: another slot carries it, the named one is filled out of sight
  const j = pick(); T.game.player.pos = at(A.arm, ARM.ELB).map((v, i) => (i === 1 ? v - 1 : v)); T.step(5);
  T.M.onMsg(Object.assign(SC.ride(T.S, j, 'haem'), { w: {} })); T.step(420); T.game.player.pos = [0, 0, 0]; let lent = null;
  for (let i = 0; i < 1500 && !lent; i++) { T.step(1); for (let q = 0; q < rail.slots; q++) if (T.M.carrying('g1', 'd2.hall.rail', q)) lent = q; }
  check(lent !== null && lent !== j && T.M.holding('g1', 'd2.hall.rail', j) === 2, 'kept from its slot by somebody near, it hangs the piece on one that passes later (carrying), never on nothing');
  // supply: what it takes from a slot truly hangs there
  let wrong = 0, taken = 0; for (const x of H.arms) x.feed = 0;
  for (let i = 0; i < 6000; i++) { T.step(1); for (const x of H.arms) if (x.arm.job && x.arm.job.dir < 0 && !x.seen) { x.seen = true; taken++; const J = x.arm.job; if (rail.name[J.k] !== J.res || rail.gap[J.k] || !x.arm.inn.res.includes(J.res)) wrong++; } }
  check(taken > 0 && !wrong, `${taken} supplies taken, each from a slot that carries what the machine eats`);
  // the states: a way that halts stands; a rope without speed stands; levels at nothing stop the pumps
  const s0 = H.by.get('d2.hall.belt').L[6];
  T.M.onMsg({ kind: 'ways', hive: 'g1', w: { 'd2.hall.belt': [s0, 0.7, 0, 1.2, 'halt'] } }); T.step(900);
  const s1 = H.by.get('d2.hall.belt').L[6]; T.step(60);
  check(Math.abs(s1 - s0 - 0.84) < 0.02 && Math.abs(H.by.get('d2.hall.belt').L[6] - s1) < 1e-3, 'a halted belt runs out 0.84 m (v0 tau) and stands');
  T.lv.get('g1').haem = 0; T.lv.get('g1').water = 0; T.step(600); const ph = H.pumps.map((p) => p.ph[0]); T.step(120);
  check(H.pumps.length >= 2 && H.pumps.every((p, i) => p.ph[0] === ph[i]), `${H.pumps.length} pumps stand when nothing flows`);
  T.lv.get('g1').haem = 1; T.step(600); const p1 = H.pumps.map((p) => p.ph[0]); T.step(60); check(H.pumps.some((p, i) => p.ph[0] > p1[i]) && Math.max(...H.pumps.map((p) => p.ph[1])) <= 0.5, 'and beat with the flow, never over 0.5 Hz');
  // a resync eases a difference away, no jump
  const W = H.by.get('d2.hall.rope'); T.step(1); const was = W.L[6]; T.M.onMsg({ kind: 'ways', hive: 'g1', w: { 'd2.hall.rope': [was - 0.8, 0.8, 0.8, 1, 'run'] } }); T.step(1); let d = Math.abs(W.L[6] - was); check(d < 0.05, 'a resync 0.8 m off moves nothing at once'); T.step(600); check(Math.abs(W.L[5]) < 0.01, 'and is eased away');

  // budgets
  const cost = (p, at) => { T.cam.position.set(...p); T.cam.lookAt(...at); T.step(30); let draws = 0, tris = 0; T.M.group.traverse((o) => { if (!o.isMesh || !o.visible || (o.parent !== T.M.group && !o.parent.visible)) return; const g = o.geometry, n = (g.index ? g.index.count : g.attributes.position.count) / 3; draws++; tris += o.isInstancedMesh ? n * o.count : n; }); return [draws, Math.round(tris)]; };
  let worst = [0, 0]; for (const v of T.S.views) { const c = cost(v.from, v.to); worst = [Math.max(worst[0], c[0]), Math.max(worst[1], c[1])]; }
  check(worst[0] <= 8, 'draws at most 8 a deck: ' + worst[0]);
  check(worst[1] <= 60000, `triangles with every mover there is in one hall, the widest view: ${worst[1]}`);
  // a hall as the design fills one: its rail's arms, a belt, small throats
  const T2 = stand(); T2.M.onMsg(Object.assign({}, T2.S.plan, { ways: T2.S.plan.ways.filter((w) => /rail|belt|post/.test(w.id)) })); T2.M.onMsg(T2.S.live); T2.M.buildNow(); T2.step(300);
  let w2 = 0; for (const v of T2.S.views) { T2.cam.position.set(...v.from); T2.cam.lookAt(...v.to); T2.step(10); let tris = 0; T2.M.group.traverse((o) => { if (!o.isMesh || !o.visible || (o.parent !== T2.M.group && !o.parent.visible)) return; const n = o.geometry.index.count / 3; tris += o.isInstancedMesh ? n * o.count : n; }); w2 = Math.max(w2, tris); }
  check(w2 <= 60000, `triangles with arms, a belt, small throats and pumps: ${Math.round(w2)} of 60 000`);
  T2.M.dispose();
  T.cam.position.set(20, T.S.floor + 3, 14); T.step(600);
  const ms = []; for (let i = 0; i < 900; i++) { const a = worked(); T.M.update(1 / 60, T.cam); ms.push(worked() - a); } ms.sort((a, b) => a - b);
  check(ms[855] < 0.5 * (+process.env.SLOW || 1), `script a frame: median ${ms[450].toFixed(3)} ms, 95th percentile ${ms[855].toFixed(3)} ms (budget 0.5)`);
  if (globalThis.gc) {
    // (what a frame makes, it makes in every window; the engine's own compiling falls into some: the lower quarter tells)
    for (const x of H.arms) x.feed = 1e6; T.step(3000);
    const win = []; for (let w = 0; w < 12; w++) { gc(); const a = process.memoryUsage().heapUsed; for (let i = 0; i < 300; i++) T.M.update(0.016, T.cam); win.push((process.memoryUsage().heapUsed - a) / 300); } win.sort((a, b) => a - b); if (process.env.EACH) console.log(win.map((x) => x.toFixed(0)).join(' '));
    check(win[3] < 100, `no allocation a frame: ${win[3].toFixed(0)} bytes (the measuring's own in it)`);
  }
  // the goods' light is steady; every material is the hub's own
  check(T.M.gdv.uI === 0.4 && T.M.lit.uGlowI === 0, 'no light of its own moves');
  const own = new Set(Object.values(mats)); let strange = 0; T.M.group.traverse((o) => { if (o.isMesh && !own.has(o.material)) strange++; }); check(!strange, 'every mesh wears a material of the hub: no program of its own');
  check(!T.M.errors.length, 'no error on the way ' + T.M.errors.join(' | '));
  const geos = []; T.M.group.traverse((o) => { if (o.isMesh) o.geometry.addEventListener('dispose', () => geos.push(1)); }); let nG = 0; T.M.group.traverse((o) => { if (o.isMesh) nG++; });
  T.M.dispose(); check(geos.length === nG && !T.scene.children.includes(T.M.group), `disposed: all ${nG} geometries freed, nothing left in the scene`);
}

// the server's own words: ids with the hive in them, a ride with its metres to go, the clock behind her back, the racks' part
{
  const T = stand(), hive = T.S.hive, live = T.S.live;
  const P = Object.assign({}, T.S.plan, { ways: T.S.plan.ways.map((w) => Object.assign({}, w, { st: w.st.map((x) => Object.assign({}, x, { dev: x.dev ? hive + ':' + x.dev : null })) })) });
  T.M.onMsg(P); T.M.onMsg(live); T.M.buildNow(); T.step(400);
  const H = T.M.hives.get(hive), rail = H.by.get('d2.hall.rail'), A = H.arms.find((x) => x.st.dev.includes('orrery'));
  check(H.arms.length === 4 && H.arms.every((x) => x.arm && x.dev && x.st.dev.includes(x.dev.kind)), 'stations named hive:kind:n find their machines');
  for (const x of H.arms) x.feed = 1e6; T.step(400);
  const go = (k) => ((A.st.s - k * rail.pitch - rail.L[6]) % rail.len + rail.len) % rail.len;
  let k = 0; for (let i = 0; i < rail.slots; i++) if (Math.abs(go(i) - 24) < Math.abs(go(k) - 24)) k = i;
  const say = (r) => T.M.onMsg(Object.assign({}, live, { w: {}, ride: r })), d0 = go(k);
  say([['d2.hall.rail', k, 'haem', 2, d0, 30]]);
  check(A.arm.jobs.length === 1 && A.arm.jobs[0].k === k, `a ride booked ${d0.toFixed(0)} m ahead goes to the arm of its own station`);
  let early = 0, t = 0; for (; t < 50 && T.M.holding(hive, 'd2.hall.rail', k); t += 1 / 60) { T.step(1); if (A.arm.leg >= 0 && go(k) > 7 && go(k) < 40) early++; }
  check(!early && T.M.holding(hive, 'd2.hall.rail', k) === 0 && Math.abs(A.arm.n[ARM.N_OFF]) <= ARM.TRACK, `it waits for that very slot and hangs the piece on it after ${t.toFixed(0)} s`);
  const m = (k + 5) % rail.slots; say([['d2.hall.rail', m, 'gel', 6, 0, 12], ['d2.hall.rail', k, 'haem', 0, 0, 0]]);
  check(!A.arm.jobs.length && T.M.holding(hive, 'd2.hall.rail', m) === 0, 'what is aboard already, or was taken off, is no arm\'s work');
  // the way goes on while nobody sees it, and through a stutter
  const s0 = rail.L[6]; T.cam.position.set(3000, 0, 3000); T.step(40, 0.5); T.cam.position.set(12, T.S.floor + 2, 5); T.step(1);
  let ran = ((rail.L[6] - s0) % rail.len + rail.len) % rail.len; check(Math.abs(ran - (0.9 * (20 + 1 / 60)) % rail.len) < 1e-3, `twenty seconds away, in half-second frames: the way ran on, ${ran.toFixed(2)} m`);
  T.M.dispose();
}
{
  // the racks' part beside it (ways.js of the racks: way(hive, id), setLoad): one line of metres, and it is told what an arm did
  const T = stand(), told = [], z = new Float64Array(8);
  T.M.onMsg(T.S.plan); T.M.onMsg(T.S.live);
  const len = T.M.hives.get('g1').by.get('d2.hall.rail').len, slots = T.M.hives.get('g1').by.get('d2.hall.rail').slots;
  const rec = { id: 'd2.hall.rail', z, len, slots, cl: new Uint8Array(slots).fill(1), use: new Uint8Array(slots).fill(1), cn: new Uint8Array(slots).fill(3) };
  T.hub.ways = { way: (h, w) => (h === 'g1' && w === rec.id ? rec : null), setLoad: (h, w, k, res, c) => { told.push([w, k, res, c]); if (k >= 0 && k < slots) rec.cn[k] = c; } };
  T.M.buildNow(); z[6] = 5;
  const go = (f) => { for (let i = 0; i < f; i++) { z[6] = (z[6] + 0.9 / 60) % len; T.step(1); } }; go(400);
  const W = T.M.hives.get('g1').by.get(rec.id); check(Math.abs(W.L[6] - z[6]) < 1e-9, 'with the racks\' own part there, the arms go by its metres to the last digit');
  T.M.onMsg(Object.assign(SC.ride(T.S, 9, 'haem'), { w: {} })); go(5200);
  check(told.length > 1 && told.every((x) => x[0] === rec.id && x[1] < slots && x[3] >= 0), `and tell it what they hung and took: ${told.length} times`);
  rec.len = len + 3; go(3); check(W.twin === null, 'a part whose way is of another length is not believed');
  T.hub.ways = { way() { throw new Error('x'); } }; T.M.onMsg(T.S.live); go(3); T.hub.ways = { way: () => 7 }; go(3); check(W.twin === null && warned.splice(0).every((x) => x.includes('Error: x')), 'nor junk; one that throws is named once'); T.M.dispose();
}
{
  // a hall as full as the largest hive has one: fifteen arms at one line
  const T = stand(), kinds = ['orrery', 'loom', 'spinneret', 'palate', 'orrery', 'frame', 'lexicon', 'orrery', 'loom', 'frame', 'orrery', 'palate', 'loom', 'orrery', 'loom'], rail = T.S.plan.ways[0], y = T.S.floor;
  T.hub.devices.devs.clear(); rail.pts = [[2, y + 9.3, 2.5, 1.5], [80, y + 9.3, 2.5, 1.5], [80, y + 9.3, 8.4, 1.5], [2, y + 9.3, 8.4, 1.5]]; rail.st = [];
  const path = MV.fillet(rail.pts, true), Q = new Float64Array(8);
  kinds.forEach((kind, i) => {
    const pos = [5 + i * 5, y, 13], sx = pos[0] + 0.5 + (kind === 'spinneret' ? -1.2 : 1), key = pos.join(',');
    T.hub.devices.devs.set(key, { key, kind, K: DV.kindDef(kind), id: 'g1:' + kind + ':' + i, pos, ox: pos[0] + 0.5, oy: y, oz: 13.5, cos: 1, sin: 0, occ: ['p'], pw: 0.9, seed: i, g: null });
    let s = 0, b = 99; for (let q = 0; q < path.len; q += 0.1) { Q[0] = q; MV.pathAtQ(path, Q); const e = Math.hypot(Q[1] - sx, Q[3] - 8.4); if (e < b) { b = e; s = q; } }
    rail.st.push({ id: 's' + i, s, dev: 'g1:' + kind + ':' + i, do: 'both', res: [], p: [sx, y, 8.4], arm: 'claw' });
  });
  T.M.onMsg(Object.assign({}, T.S.plan, { ways: [rail].concat(T.S.plan.ways.filter((w) => /belt|post/.test(w.id))) })); T.M.onMsg(T.S.live); T.M.buildNow(); T.step(300);
  const H = T.M.hives.get('g1'); let tris = 0, draws = 0; const ms = [];
  for (const [p, q] of [[[4, y + 3, 3], [60, y + 5, 11]], [[40, y + 3, 1], [40, y + 5, 11]], [[78, y + 6, 5], [20, y + 5, 11]], [[40, y + 2, 8], [70, y + 6, 11]]]) {
    T.cam.position.set(...p); T.cam.lookAt(...q); T.step(60); for (let i = 0; i < 300; i++) { const a = worked(); T.M.update(1 / 60, T.cam); ms.push(worked() - a); }
    let n = 0, c = 0; T.M.group.traverse((o) => { if (!o.isMesh || !o.visible || (o.parent !== T.M.group && !o.parent.visible)) return; const f = o.geometry.index.count / 3; c++; n += o.isInstancedMesh ? f * o.count : f; }); tris = Math.max(tris, n); draws = Math.max(draws, c);
  }
  ms.sort((a, b) => a - b); const have = H.arms.filter((x) => x.arm).length;
  check(have === kinds.length && tris <= 60000 && draws <= 8, `${have} arms at one rail: ${Math.round(tris)} triangles in the fullest of four views, ${draws} draws`);
  check(ms[1140] < 0.5 * (+process.env.SLOW || 1), `and ${ms[600].toFixed(3)} ms a frame, 95th percentile ${ms[1140].toFixed(3)} (budget 0.5)`);
  T.M.dispose();
}

// ---------------------------------------------------------------------------------------------- 5. junk
{
  const T = stand(), J = [undefined, null, NaN, Infinity, -1, 1e12, '', 'x', [], {}, [[]], [NaN], () => 1, true], pick = (i) => J[i % J.length];
  let threw = null, r = 3;
  const rnd = () => (r = (Math.imul(r, 1103515245) + 12345) >>> 0) >>> 8;
  try {
    for (const j of J) { T.M.onMsg(j); T.M.onMsg({ kind: 'plan', hive: 'g1', ways: j }); T.M.onMsg({ kind: 'ways', hive: j, w: j, q: j, ride: j }); T.step(2); }
    for (let i = 0; i < 260; i++) {
      const ways = JSON.parse(JSON.stringify(T.S.plan.ways));
      for (let n = 0; n < 5; n++) { const w = ways[rnd() % ways.length], keys = Object.keys(w), key = keys[rnd() % keys.length]; if (rnd() & 1 && Array.isArray(w[key]) && w[key].length) { const q = w[key][rnd() % w[key].length]; if (q && typeof q === 'object') { const kk = Object.keys(q); q[kk[rnd() % kk.length]] = pick(rnd()); } else w[key][0] = pick(rnd()); } else w[key] = pick(rnd()); }
      T.M.onMsg(Object.assign({}, T.S.plan, { ways }));
      T.M.onMsg({ kind: 'ways', hive: 'g1', w: { 'd2.hall.belt': [pick(rnd()), pick(rnd()), pick(rnd()), pick(rnd()), pick(rnd())], 'd2.hall.rail': [1, 2, 3, pick(rnd())] }, q: { haem: pick(rnd()), nosuch: 4 }, ride: [[pick(rnd()), pick(rnd()), pick(rnd()), pick(rnd())], ['d2.hall.rail', 3, 'nosuch', 2]] });
      if (i % 20 === 0) T.M.buildNow();
      T.step(3);
    }
    T.game.entities.map.set('a', null); T.game.entities.map.set('b', { pos: [1, 2, 3] }); T.game.entities.map.set('c', { pos: ['x'], last: { type: 'npc' }, model: {} }); T.game.player = null; T.step(3);
    T.M.update(NaN, null); T.M.update(1 / 60, {}); T.hub.decks = null; T.hub.conduits = null; T.hub.devices = null; T.step(3);
  } catch (e) { threw = e; }
  check(!threw, 'junk plans, words, rides, people: nothing thrown ' + ((threw && threw.stack) || ''));
  let nan = 0; for (const p of T.M.pools) for (let i = 0; i < p.mesh.count * 16; i++) if (!(p.a[i] - p.a[i] === 0)) nan++;
  check(!nan, 'and no matrix of it is not a number');
  check(!T.M.errors.length, 'nor caught on the way: ' + T.M.errors.join(' | '));
  check(MV.makeMovers(null) === null && MV.makeMovers(7) === null, 'no hub, no part');
}

// ---------------------------------------------------------------------------------------------- 6. the doors
{
  const o = { on: 1, n: 9, res: 'x' };
  CH.backRack({ tend: { k: 'orrery', j: 'collect' } }, { n: 2 }, o); check(o.on === true && o.n === 2, 'a Drone collecting: a piece a cycle in its back-rack');
  CH.backRack({ tend: { k: 'orrery', j: 'haul' } }, null, o); check(o.on && o.n === 3, 'hauling: full');
  CH.backRack({ tend: { k: 'orrery', j: 'haul' }, pack: ['salt', 1] }, null, o); check(o.res === 'salt' && o.n === 1, 'the server\'s word goes before');
  let bad2 = 0; for (const s of [null, 7, {}, { tend: 3 }, { tend: { j: 'crank' } }, { tend: { j: 'constructor' } }, { pack: 'x' }, { pack: [1, 2] }, { pack: ['salt', NaN] }]) { CH.backRack(s, null, o); if (o.on || o.n || o.res) bad2++; } check(!bad2, 'any other work, or junk: not worn');
  check(CD.pumpSites(null).length === 0 && CD.pumpSites({ built: true, runs: 'x' }).length === 0 && CD.pumpSites({ built: true, runs: [{ type: 'constructor' }, { type: 'haem' }], P: null }).length === 0, 'no mains, no pumps');
  const T = stand(), chest = new THREE.Object3D(); chest.position.set(12, T.S.floor + 1.2, 7); chest.scale.setScalar(0.055); chest.updateMatrixWorld(true);
  T.M.onMsg(T.S.plan); T.game.entities.map.set('d', { pos: [12, T.S.floor, 7], last: { type: 'npc', tend: { k: 'orrery', j: 'haul' } }, model: { s: 0.055, j: { chest }, B: { chestH: 11, chestD: 4 }, _co: { n: 0 } } });
  T.cam.lookAt(12, T.S.floor + 1, 7); T.step(1); const o1 = (T.M.carts.mesh.count - 1) * 16, a = T.M.carts.a; check(Math.hypot(a[o1 + 12] - 12, a[o1 + 14] - 7) < 0.45 && a[o1 + 14] > 7.1, 'the back-rack rides on its back');
}
check(!warned.length, 'nothing warned ' + warned.slice(0, 4).join(' || '));
console.log(bad ? bad + ' FAILED' : 'all passed');
process.exit(bad ? 1 : 0);
