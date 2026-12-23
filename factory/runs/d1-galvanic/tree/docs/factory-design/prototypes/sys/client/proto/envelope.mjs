// Runs the spec's holdPose cases over every kind x mode x struggle/sag x kick x device extras and checks the neutral
// envelope of section 5.5 (on the raw targets, before person.js smooths them).
import { holdPose, MODES } from './poses_proto.mjs';
const KINDS = ['carousel', 'shelfward', 'lavage', 'drover', 'consoler', 'mimic', 'lexicon', 'ignition', 'lung', 'orrery', 'spinneret',
  'thorn', 'bellows', 'bloom', 'orchard', 'arbour', 'healer', 'inmost', 'lattice', 'murmur', 'galvanic', 'stepmill', 'galley', 'yoke',
  'palate', 'somnarium', 'mindseye', 'mirrorhands', 'throatway', 'vigil', 'ganglion'];
const KICKS = ['start', 'jolt', 'launch', 'stutter', 'fasc', 'sig', 'scream', 'tug'];
const EXTRAS = [{}, { u: 0 }, { u: 0.3 }, { u: 0.5 }, { u: 0.8 }, { u: 1 }, { rc: 0.17 }, { rc: 0.61 }, { st: 2 }, { st: 3 }, { st: 4 },
  { sk: 0 }, { sk: 1 }, { sk: 2 }, { sk: 3 }, { sk: 4 }, { sk: 5 }, { tmp: 1 }, { tmp: 0.5 }, { car: 1 }, { car: 2 }, { perch: 1 },
  { sat: 1 }, { sup: 1 }, { cup: 1 }, { cup: 1, u: 1 }, { lim: 1 }, { lim: 2 }, { lim: 3 }, { lim: 4 }, { drn: 1 }, { ach: 1 }, { ship: 1 },
  { rest: 1 }, { bp: 0 }, { bp: 1 }, { gz: [0.6, 0.35] }];
const KK = { carousel: ['start'], ignition: ['jolt'], throatway: ['launch'], lung: ['stutter'], galvanic: ['fasc'], ganglion: ['sig', 'scream'], drover: ['tug'] };
const XX = { carousel: [{st: 0}, {st: 2}, {st: 3}, {st: 4}], lavage: [{u: 0}, {u: 0.3}, {u: 0.08}, {u: 0.8}], drover: [{}, {sup: 1}, {sat: 1}],
  lung: [{bp: 0}, {bp: 1}], orrery: [{rc: 0.17, drn: 0}, {rc: 0.61, drn: 1, gz: [0.6, 0.35]}], spinneret: [{}, {rest: 1}], thorn: [{tmp: 0}, {tmp: 0.5}, {tmp: 1}],
  bloom: [{ach: 0}, {ach: 1}], arbour: [{lim: 0}, {lim: 1}, {lim: 2}, {lim: 3}, {lim: 4, u: 1}], galvanic: [{drn: 0}, {drn: 1}],
  galley: [{u: 0}, {u: 0.2}, {u: 0.45}, {u: 0.7}, {ship: 1}], yoke: [{u: 0}, {u: 1}, {car: 1, u: 1}, {car: 2, u: 0.5}], palate: [{}, {cup: 1}, {cup: 1, u: 1}],
  mirrorhands: [{sk: 0}, {sk: 1}, {sk: 2}, {sk: 3}, {sk: 4}, {sk: 5}], throatway: [{u: 0}, {u: 1}], vigil: [{}, {perch: 1}, {gz: [0.8, 0]}] };
const KEYS = ['shLX', 'shRX', 'shLY', 'shRY', 'shLZ', 'shRZ', 'elL', 'elR', 'hipLX', 'hipRX', 'hipLZ', 'hipRZ', 'knL', 'knR', 'anL', 'anR',
  'pelvisY', 'pelvisZ', 'spineX', 'spineZ', 'chestX', 'chestY', 'chestZ', 'headX', 'headY', 'headZ', 'neckX', 'wrL', 'wrR'];
const B = { chestW: 7.6, chestD: 3.8, chestH: 6, waistW: 6.8, waistH: 2, hipsW: 8, hipsH: 4, hipsD: 4.3, hipsZ: 0.2, armW: 3, armD: 4,
  upperArm: 6, lowerArm: 6, legW: 4, legD: 4, shinW: 3.6, shinD: 3.6, thighLen: 6, shinLen: 6, legX: 2.2, head: 8, legLen: 12, total: 32 };
const fails = new Map(); let n = 0;
const bad = (k, what, v) => { const key = k + ': ' + what; if (!fails.has(key)) fails.set(key, v); };
const modes = [...Object.keys(MODES), 'zzz'];
for (const k of KINDS) for (const mode of modes) for (const sg of [0, 1]) for (const sa of [0, 1]) for (const ex of (XX[k] || [{}])) {
  for (const kick of [null, ...(KK[k] || [])]) for (const ka of kick ? [0, 0.05, 0.12, 0.3, 0.7, 1.5] : [-1]) {
    for (let t = 0; t < 48; t += 5.3) {
      const m = { B, s: 0.053, t, phase: t * 4.1 };
      const p = {}; for (const key of KEYS) p[key] = 0;
      const hold = Object.assign({ k, m: mode, sg, sa, ey: NaN, s: 3 }, ex, kick ? { kick, ka } : {});
      const o = holdPose(m, p, { }, hold, 1 / 30);
      n++;
      for (const key of KEYS) if (!Number.isFinite(p[key])) bad(k, 'non-finite ' + key, [mode, ex, kick]);
      if (!Number.isFinite(o.hipsY) || !Number.isFinite(o.lean)) bad(k, 'non-finite o', [mode]);
      const lean = o.lean || 0;
      if (Math.abs(p.hipLZ) > 0.08 || Math.abs(p.hipRZ) > 0.08) bad(k, 'hipZ', [p.hipLZ, p.hipRZ, mode]);
      if (p.hipLZ - p.hipRZ < -0.16) bad(k, 'hip abduction', [p.hipLZ, p.hipRZ]);
      for (const h of ['hipLX', 'hipRX']) if (p[h] < -0.6 || p[h] > 2.4) bad(k, h + ' range', [p[h], mode, ex]);
      if (Math.abs(p.hipLX - p.hipRX) > 0.9) bad(k, 'hip split', [p.hipLX, p.hipRX, mode]);
      for (const kn of ['knL', 'knR']) if (p[kn] < -2.45 || p[kn] > 0.05) bad(k, kn, [p[kn], mode, ex]);
      if (p.shLZ < -0.7 || p.shLZ > 0.2) bad(k, 'shLZ', [p.shLZ, mode, ex, kick]);
      if (p.shRZ < -0.2 || p.shRZ > 0.7) bad(k, 'shRZ', [p.shRZ, mode, ex, kick]);
      for (const sh of ['shLX', 'shRX']) if (p[sh] < -0.6 || p[sh] > 2.6) bad(k, sh, [p[sh], mode, ex, kick]);
      if (p.spineX + p.chestX + lean < -0.75) bad(k, 'bent over', [p.spineX, p.chestX, lean, mode, ex]);
      if (o.lie === 1 && (p.hipLX > 1.7 || p.hipRX > 1.7)) bad(k, 'lying with thighs up', [p.hipLX, mode]);
      if (o.lie && !['bellows', 'bloom', 'somnarium', 'arbour', 'shelfward'].includes(k)) bad(k, 'lies', [mode]);
    }
  }
}
console.log(JSON.stringify({ poses: n, fails: [...fails.entries()].slice(0, 40) }, null, 1));
