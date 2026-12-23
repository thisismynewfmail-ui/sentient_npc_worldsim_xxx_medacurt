// pose_inmost.js - her pose in the Inmost Heart: reclined on a couch of bone as in a dentist's chair, clothed, her knees bent
// and her feet on the rest, a forearm along each arm of it. Nothing holds her but the two bands at her wrists, and those only
// read. Kept: she lies still, her eyes shut, breathing slowly, her lips moving when she counts or talks herself down. Afraid
// or watching: her head turns toward the landing and the shaft, side to side.
import { SEATS, recline, restArms, flinch, kickEnv, registerPose } from './poses.js';

const TAU = Math.PI * 2;
const LEAN = 0.26;

registerPose('inmost', {
  seat: 'couch', seatH: SEATS.couch.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, m = h.m, t = C.t, ph = C.ph;
    recline(p, C.B, o, C.px, 0.26, 0.1, 0.95);
    p.hipLZ = -0.05; p.hipRZ = 0.05;
    restArms(p, 0.06, 0.09, 0.92);
    if (m === 'calm' || m === 'endure' || m === 'sag' || m === 'doze') {
      // at rest: the eyes closed; holding on, a hand opens and closes on the rest in the time of her counting
      o.lids = 0;
      if (m === 'endure') { o.talk = Math.max(o.talk, 0.25); const w = 0.05 * Math.sin(t * 0.25 * TAU + ph); p.elL += w; p.elR -= w; }
      p.headX = (p.headX || 0) + (m === 'sag' ? 0.16 : 0.04);
    } else if (m === 'panic' || m === 'watch' || m === 'listen') {
      p.headY = (p.headY || 0) + (m === 'listen' ? 0.12 : 0.3) * Math.sin(t * 0.2 * TAU + ph);
      p.headX = (p.headX || 0) + 0.12;
    } else if (m === 'despair') { p.headY = (p.headY || 0) + 0.34; p.headX = (p.headX || 0) + 0.18; }
    // she strains, the bands give and follow: the arms come up off the rests a little, first one, then the other
    const g = C.sg;
    p.shLX += 0.16 * g * (0.5 + 0.5 * Math.sin(t * 2.1 + ph)); p.shRX += 0.16 * g * (0.5 + 0.5 * Math.sin(t * 1.8 + ph + 2));
    p.chestY = 0.08 * g * Math.sin(t * 1.9 + ph);
    if (C.md.talk) p.headY = (p.headY || 0) + 0.2 * C.side;
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.5,
  recline: LEAN,
  gallery: [
    { seat: 'couch', hold: { m: 'endure' }, label: 'keeping still' },
    { seat: 'couch', hold: { m: 'panic', sg: 0.7 }, s: { expr: ['scared', 0.7] }, label: 'afraid' },
    { seat: 'couch', hold: { m: 'watch' }, label: 'watching the landing' },
  ],
  checks(T) {
    const r = T.pose({ k: 'inmost', m: 'calm' });
    return [[Math.abs(r.gx - LEAN) < 0.01 && r.lie < 0.01, 'inmost: reclined on the couch, never lying (' + r.gx.toFixed(3) + ')']];
  },
});
