// pose_bloom.js - her pose in the Root Bloom: on her back in the padded trough, legs together, arms at her sides a little out
// (the lines run to her inner elbows), looking up at the flasks. hold.ach (0..1, the kind's hx: how far her marrow has worked)
// brings a slow ache that comes and goes: her knees draw up a little and ease again.
import { TAU, c01, lieBack, gaze, flinch, kickEnv, registerPose } from './poses.js';

registerPose('bloom', {
  // ---- for the people gallery only
  seat: 'trough', seatH: 0.5, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, w = Math.sin(C.t * 0.1 * TAU + C.ph), a = w > 0 ? c01(h.ach) * w : 0;
    lieBack(p, o);
    p.shLZ = -0.15; p.shRZ = 0.15;
    p.hipLX += 0.05 * a; p.hipRX += 0.05 * a; p.knL -= 0.12 * a; p.knR -= 0.12 * a;
    p.chestX = (p.chestX || 0) + 0.03 * a;
    // fighting it: her forearms strain against the lines, now one, now the other; worn out: her arms lie looser
    const s = Math.sin(C.t * 2.1 + C.ph);
    p.elL += C.sg * (0.16 + 0.12 * s); p.elR += C.sg * (0.16 - 0.12 * s);
    p.shLZ -= 0.04 * C.sa; p.shRZ += 0.04 * C.sa;
    gaze(o, 0, 0.7);
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.6,
  lying: true,
  gallery: [
    { seat: 'trough', hold: { m: 'endure', ach: 0 }, label: 'lying still' },
    { seat: 'trough', hold: { m: 'ache', ach: 1 }, label: 'the ache' },
    { seat: 'trough', hold: { m: 'struggle', sg: 1, ach: 0.5 }, s: { expr: ['scared', 0.6] }, label: 'arms against the lines' },
  ],
  checks(T) {
    const r = T.pose({ k: 'bloom', m: 'endure', ach: 1 }), q = T.pose({ k: 'bloom', m: 'struggle', sg: 1, ach: 1 });
    return [[r.lie > 0.95, 'bloom: she lies on her back (' + r.lie.toFixed(2) + ')'], [q.lie > 0.95 && Math.abs(q.gz) < 0.05, 'bloom: fighting it she still lies on her back, not on her side']];
  },
});
