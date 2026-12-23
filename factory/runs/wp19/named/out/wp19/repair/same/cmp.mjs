// the v1 holds' poses before the repair (e1b3bea) and now: the same numbers for every built-in kind x mode x sg, sa x
// moments x kicks, and the same pace for the wheel (holdSpeedTo over junk and real sp)
const A = await import('./poses_old.mjs'), B = await import('./poses_new.mjs');
const kinds = ['berth', 'frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'wheel', 'maw', 'echo', 'beam', 'sling'];
const modes = Object.keys(A.MODES).concat(['zzz']);
const base = () => ({ chestX: 0.01, spineX: 0, spineZ: 0, chestY: 0, chestZ: 0, shLX: 0.03, shLZ: -0.08, shRX: 0.03, shRZ: 0.08, elL: 0.22, elR: 0.22,
  wrL: 0, wrR: 0, shLY: 0, shRY: 0, hipLX: 0, hipRX: 0, knL: 0, knR: 0, anL: 0, anR: 0, hipLZ: 0, hipRZ: 0, headZ: 0, pelvisY: 0, pelvisZ: 0, headX: 0, headY: 0, neckX: 0 });
const Bd = { legLen: 12, legD: 4.2, thighLen: 6, shinLen: 6, hipsD: 4.3, hipsZ: 0.2 };
let n = 0, diff = 0, worst = 0, ex = null;
for (const k of kinds) for (const m of modes) for (const sg of [0, 0.5, 1]) for (const sa of [0, 1]) for (const t of [0, 0.37, 1.3, 7.7, 33.3]) for (const kick of [null, 'jolt', 'start']) {
  const hold = { k, m, sg, sa, s: 1, kick, ka: kick ? 0.2 : -1 };
  const ma = { B: Bd, s: 0.052, t, phase: t * 2.1, holdPh: 1.3 }, mb = { B: Bd, s: 0.052, t, phase: t * 2.1, holdPh: 1.3 };
  const pa = base(), pb = base();
  const oa = A.holdPose(ma, pa, null, hold, 1 / 30), ob = B.holdPose(mb, pb, null, hold, 1 / 30);
  for (const key of Object.keys(pa)) { n++; const d = Math.abs(pa[key] - pb[key]); if (d > 0) { diff++; if (d > worst) { worst = d; ex = [k, m, sg, sa, t, kick, key, pa[key], pb[key]]; } } }
  for (const key of ['hipsY', 'lean', 'lie', 'spin', 'lids', 'talk']) { n++; if (oa[key] !== ob[key]) { diff++; ex = ex || [k, m, key, oa[key], ob[key]]; } }
  if (String(oa.expr) !== String(ob.expr) || oa.follow !== ob.follow || oa.look !== ob.look) { diff++; ex = ex || [k, m, 'carriage']; }
}
const sp = [undefined, null, NaN, 'x', -1, 0, 0.7, 1.4, 9, Infinity].map((v) => [A.holdSpeed({ k: 'wheel', sp: v }), B.holdSpeed({ k: 'wheel', sp: v })]);
console.log(JSON.stringify({ compared: n, differing: diff, worst, ex, wheelPace: sp, paceSame: sp.every(([a, b]) => a === b) }));
