// The Murmur Conduit's pose. UNTESTED DRAFT: never imported or run (first: devkit/demo/look/check_pose.py).
// Seated upright, legs together, wrists on the rests, her face to the horn before her - which never touches her.
import { SEATS, seat, restArms, flinch, kickEnv, registerPose } from './poses.js';

registerPose('murmur', {
  seat: 'chair', seatH: SEATS.chair.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold;
    seat(p, C.B, o, C.px);
    restArms(p, 0.3, 0.1, 1.25);
    p.headX = (p.headX || 0) + 0.1;                                   // a little bowed to the horn
    p.chestX = (p.chestX || 0) - 0.05 - 0.05 * C.sa;                  // (forward is negative) worn out: lower
    p.chestY = 0.12 * C.sg * Math.sin(C.t * 2.4 + C.ph);              // fighting: the shoulders turn, on her own phase
    o.talk = h.m === 'silence' ? 0 : Math.max(o.talk || 0, h.m === 'speak' || h.m === 'talk' ? 1 : 0.4);
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
  },
  head: 0.6,
  gallery: [
    { seat: 'chair', hold: { m: 'speak' }, label: 'speaking' },
    { seat: 'chair', hold: { m: 'silence' }, label: 'silent' },
    { seat: 'chair', hold: { m: 'struggle', sg: 1 }, s: { expr: ['scared', 0.7] }, label: 'fighting the cuffs' },
  ],
  checks(T) {
    const r = T.pose({ k: 'murmur', m: 'speak' });
    return [[Math.abs(r.gx) < 0.01 && r.lie < 0.01, 'murmur: she sits upright (' + r.gx.toFixed(3) + ')']];
  },
});
