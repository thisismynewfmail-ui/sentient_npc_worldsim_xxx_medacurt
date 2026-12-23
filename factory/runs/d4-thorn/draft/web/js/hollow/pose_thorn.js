// pose_thorn.js - her pose in the Fever Thorn's lap: seated and leaned back into the fork of the tree, her forearms on two
// rib rests, her feet on the root-rail.  What the tree does to her shows here and nowhere else on her: a fever (hold.tmp,
// 0..1 of 1.5 C) makes her hands shake, then her head roll, then her lids sink and her mouth run on.
//   the kind's side: seats [[0, SEATS.couch.h, 0, 0]], pose 'thorn'; the server's snap (or KIND.hx) gives {tmp}.
import { SEATS, TAU, c01, recline, flinch, kickEnv, registerPose } from './poses.js';

export const LEAN = 0.42;                              // how far the fork leans back (rad); kind_thorn.js turns the back by it

registerPose('thorn', {
  seat: 'couch', seatH: SEATS.couch.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, f = c01(h.tmp), t = C.t, ph = C.ph;
    recline(p, C.B, o, C.px, LEAN, 0.2, 0.75);
    p.spineX -= 0.08 * C.sa; p.chestX -= 0.05 * C.sa;                    // worn out: she sinks forward a little
    p.chestY = 0.12 * C.sg * Math.sin(t * 2.6 + ph);                     // fighting the thorns: shoulder after shoulder
    // the forearms along the rests; pulling away, one arm and then the other lifts off its rest and comes back
    const l = C.sg * Math.max(0, Math.sin(t * 2.6 + ph)), r = C.sg * Math.max(0, Math.sin(t * 2.6 + ph + 2.6));
    p.shLX = 0.2 + 0.4 * l; p.shRX = 0.2 + 0.4 * r;
    p.shLY = 0.1; p.shRY = -0.1;
    p.shLZ = -0.2; p.shRZ = 0.2;
    p.elL = 0.9 + 0.3 * l; p.elR = 0.9 + 0.3 * r;
    // the fever: a tremor past 37.6, the head rolling past 37.8, half-lidded and talking past 37.9
    if (f > 0.4) {
      const q = Math.sin(t * 38 + ph) * 0.015 * f;
      p.elL += q; p.elR -= q; p.chestX -= q * 0.4;
    }
    if (f > 0.55) p.headY = (p.headY || 0) + 0.3 * Math.sin(t * 0.12 * TAU + ph);
    if (f > 0.6) {
      if (!(o.talk >= 0.3)) o.talk = 0.3;
      if (!(o.lids <= 0.4)) o.lids = 0.4;
    }
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.8, recline: LEAN,
  gallery: [
    { seat: 'couch', hold: { m: 'endure', tmp: 0 }, label: 'waiting for the thorns' },
    { seat: 'couch', hold: { m: 'fever', tmp: 0.87 }, s: { expr: ['sad', 0.4] }, label: '38.3 C' },
    { seat: 'couch', hold: { m: 'struggle', sg: 1, tmp: 0 }, s: { expr: ['scared', 0.7] }, label: 'pulling her arms away' },
  ],
  checks(T) {
    const a = T.pose({ k: 'thorn', m: 'endure', tmp: 0 }), b = T.pose({ k: 'thorn', m: 'endure', tmp: 1 });
    return [[Math.abs(a.gx - LEAN) < 0.03 && a.lie < 0.01, 'thorn: she leans back ' + a.gx.toFixed(3) + ' rad into the fork, not lying'],
      [Math.abs(b.gx - a.gx) < 0.01, 'thorn: a fever moves her hands and head, never her place']];
  },
});
