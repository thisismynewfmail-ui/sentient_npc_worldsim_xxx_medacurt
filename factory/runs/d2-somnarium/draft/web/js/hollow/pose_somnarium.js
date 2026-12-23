// How she lies in the Somnarium (WP-D2.2, CLIENT 5.3): on her back, legs together, arms at her sides. Asleep her head rolls
// slowly now and then; dreaming, her breath is quicker and her fingers' weight shifts; lying awake she looks from side to
// side; whispering she turns her head to the next bed. Waking, she raises her head a little. Nothing else moves her.
import { TAU, lieBack, flinch, kickEnv, registerPose } from './poses.js';

registerPose('somnarium', {
  seat: 'bed', seatH: 0.62, origin: 'seat',
  pose(p, o, C) {
    const m = C.m, t = C.t, ph = C.ph;
    lieBack(p, o);
    p.shLZ = -0.06; p.shRZ = 0.06;
    p.neckX = 0.08;
    o.headLying = true;
    const slow = Math.sin(t * 0.007 * TAU + ph * 3), side = slow > 0.7 ? 0.3 : slow < -0.7 ? -0.3 : 0;
    if (m === 'watch') p.headY = (p.headY || 0) + 0.35 * Math.sin(t * 0.05 * TAU + ph);        // (awake: the ceiling, the next bed, the ceiling)
    else p.headY = (p.headY || 0) + side;
    if (m === 'dream') { p.shLX = (p.shLX || 0) + 0.03 * Math.sin(t * 0.9 + ph); p.elR = (p.elR || 0) + 0.04 + 0.04 * Math.sin(t * 0.7 + ph * 2); }
    if (m === 'calm') p.neckX = 0.02;
    if (C.md.talk) p.headY = (p.headY || 0) + 0.45 * C.side;
    if (m === 'doze' || m === 'dream') o.lids = 0;
    flinch(p, 0.5 * kickEnv(C.hold, 'start', 0.08, 0.2, 0.9));
  },
  head: 0.5,
  lying: true,
  gallery: [
    { seat: 'bed', hold: { m: 'doze' }, label: 'asleep' },
    { seat: 'bed', hold: { m: 'watch' }, label: 'lying awake' },
    { seat: 'bed', hold: { m: 'talk' }, label: 'whispering' },
  ],
  checks(T) {
    const a = T.pose({ k: 'somnarium', m: 'doze' }), b = T.pose({ k: 'somnarium', m: 'watch' });
    return [[a.lie > 0.95 && Math.abs(a.gz) < 0.05, 'somnarium: asleep she lies on her back (' + a.lie.toFixed(2) + ', turned ' + a.gz.toFixed(3) + ')'],
      [b.lie > 0.95, 'somnarium: awake too (' + b.lie.toFixed(2) + ')']];
  },
});
