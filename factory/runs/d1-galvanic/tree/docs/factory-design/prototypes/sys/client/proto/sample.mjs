import { holdPose } from './poses_proto.mjs';
const B = { chestW: 7.6, chestD: 3.8, chestH: 6, waistW: 6.8, waistH: 2, hipsW: 8, hipsH: 4, hipsD: 4.3, hipsZ: 0.2, armW: 3, armD: 4,
  upperArm: 6, lowerArm: 6, legW: 4, legD: 4, shinW: 3.6, shinD: 3.6, thighLen: 6, shinLen: 6, legX: 2.2, head: 8, legLen: 12, total: 32 };
const show = (k, mode, ex = {}, t = 1.3) => {
  const p = {}; for (const key of ['shLX','shRX','shLY','shRY','shLZ','shRZ','elL','elR','hipLX','hipRX','hipLZ','hipRZ','knL','knR','spineX','chestX','chestZ','headX','headY','neckX']) p[key] = 0;
  const o = holdPose({ B, s: 0.053, t, phase: t * 4 }, p, {}, Object.assign({ k, m: mode, sg: 0, sa: 0, s: 2 }, ex), 1 / 30);
  const r = (v) => Math.round(v * 100) / 100;
  console.log(k.padEnd(12), mode.padEnd(8), JSON.stringify(ex).padEnd(18), 'lie', o.lie, 'hipsY', r(o.hipsY), 'look', o.look, 'sh', r(p.shLX), r(p.shLZ), r(p.shRZ), 'el', r(p.elL), r(p.elR), 'hip', r(p.hipLX), r(p.hipRX), 'kn', r(p.knL), 'sp+ch', r(p.spineX + p.chestX), 'head', r(p.headX), r(p.headY), o.expr ? o.expr.join(':') : '');
};
show('lung', 'calm', { bp: 1 }); show('shelfward', 'watch'); show('shelfward', 'doze'); show('shelfward', 'call'); show('galley', 'work', { u: 0 }); show('galley', 'work', { u: 0.45 });
show('yoke', 'work', { u: 1 }); show('vigil', 'watch', { perch: 1 }); show('throatway', 'despair'); show('mimic', 'resist'); show('ganglion', 'engaged', { kick: 'scream', ka: 1 });
show('lavage', 'walk', { u: 0.3 }); show('drover', 'walk', { sup: 1 }); show('arbour', 'endure', { lim: 1 }); show('healer', 'work'); show('palate', 'resist', { cup: 1 });
