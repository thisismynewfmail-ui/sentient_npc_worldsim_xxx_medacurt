// pose_orrery.js - her pose in the Haem Orrery: reclined on its couch, the arms a little out on their rests, her eyes on
// the rings. kind_orrery.js fills hx {rc: the couch's lean, gz: where the outer ring's bead is, drn: how full the bowl is}.
import { SEATS, c01, PI2, flinch, gaze, kickEnv, registerPose, seat } from './poses.js';

const LEAN = 0.4, MOST = 0.47;                     // when nothing says how far the couch leans; the most it does (past 0.5 her skirt would fall from her lap)
const lean = (h) => (typeof h.rc === 'number' && h.rc - h.rc === 0 ? Math.max(SEATS.couch.rc[0], Math.min(MOST, h.rc)) : LEAN);

registerPose('orrery', {
  seat: 'couch', seatH: SEATS.couch.h, origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, d = c01(h.drn), sg = c01(C.sg), sa = c01(C.sa);
    // (poses.recline and poses.breathe written out: a computed number handed to a function costs memory every frame)
    seat(p, C.B, o, C.px); o.look = false;
    p.hipLX = p.hipRX = PI2 - lean(h) + 0.15; p.knL = p.knR = -0.75;
    // the arms along the rests, palms down, a little out; fighting she draws them in, one after the other
    const wl = Math.sin(C.t * 2.1 + C.ph), wr = Math.sin(C.t * 1.8 + C.ph + 2);
    p.shLX = 0.12 + 0.16 * sg * (wl > 0 ? wl : 0); p.shRX = 0.12 + 0.16 * sg * (wr > 0 ? wr : 0);
    p.shLY = 0; p.shRY = 0; p.shLZ = -0.1; p.shRZ = 0.1;
    p.elL = 0.15 + 0.42 * sg * (wl > 0 ? wl : 0); p.elR = 0.15 + 0.42 * sg * (wr > 0 ? wr : 0);
    p.chestY = 0.05 * sg * Math.sin(C.t * 2.6 + C.ph);
    // weaker: her head sinks to one side; the breath a little quicker as the bowl fills, a shiver when it is nearly full
    p.headX = (p.headX || 0) + 0.12 * sa; p.headZ = (p.headZ || 0) + 0.1 * sa;
    p.chestX = (p.chestX || 0) + (0.02 + 0.012 * d) * Math.sin(C.t * 6.2832 * (d > 0.5 ? 0.36 : 0.27) + C.ph);
    if (d > 0.6) { const k = (d - 0.6) * 0.03 * Math.sin(C.t * 9.5 + C.ph); p.chestY += k; p.headZ += k * 0.6; }
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    if (!C.md.talk && sa < 0.8 && Array.isArray(h.gz)) gaze(o, h.gz[0], h.gz[1]);
    if (C.md.talk) p.headY = (p.headY || 0) + 0.25 * C.side;
  },
  head: 0.7,
  recline: LEAN,
  gallery: [
    { seat: 'couch', hold: { m: 'endure', rc: 0.35, drn: 0 }, label: 'laid back, the bowl empty' },
    { seat: 'couch', hold: { m: 'endure', rc: 0.47, drn: 0.9 }, label: 'the rings at speed' },
    { seat: 'couch', hold: { m: 'struggle', sg: 1, rc: 0.47, drn: 0.5 }, s: { expr: ['angry', 0.6] }, label: 'pulling at the lines' },
    { seat: 'couch', hold: { m: 'sag', sa: 1, rc: 0.47, drn: 1 }, s: { expr: ['tired', 0.7] }, label: 'faint' },
  ],
  checks(T) {
    const a = T.pose({ k: 'orrery', m: 'endure', rc: 0.17 }), b = T.pose({ k: 'orrery', m: 'endure', rc: 0.47 });
    return [[a.lie < 0.01 && b.lie < 0.01, 'orrery: she reclines, never lies flat'],
      [Math.abs(b.gx - a.gx) > 0.25 && Math.abs(b.gx) < 0.5, 'orrery: she leans back with the couch, never so far that her skirt leaves her lap (' + a.gx.toFixed(2) + ' to ' + b.gx.toFixed(2) + ')']];
  },
});
