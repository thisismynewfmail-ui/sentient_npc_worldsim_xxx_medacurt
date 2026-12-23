// probe
import { c01, kickEnv, recline, restArms, registerPose, SEATS } from './poses.js';
registerPose('lung', {
  seat: 'deep', seatH: SEATS.deep.h, origin: 'seat',
  pose(p, o, C) {
    recline(p, C.B, o, C.px, 0.45, 0.25, 0.9); restArms(p, 0.25, 0.1, 1.1); p.headX = (p.headX || 0) - 0.1;
  },
  head: 0.5, recline: 0.45,
  checks(T) { const r = T.pose({ k: 'lung', m: 'calm' }); return [[Math.abs(r.gx - 0.45) < 0.01, 'reclined ' + r.gx.toFixed(3)]]; },
});
