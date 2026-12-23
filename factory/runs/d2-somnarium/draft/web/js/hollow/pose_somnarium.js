// pose_somnarium.js - draft
import { TAU, lieBack, flinch, kickEnv, registerPose } from './poses.js';

registerPose('somnarium', {
  seat: 'bed', seatH: 0.62, origin: 'seat',
  pose(p, o, C) {
    lieBack(p, o);
  },
  head: 0.5,
  lying: true,
  gallery: [{ seat: 'bed', hold: { m: 'doze' }, label: 'asleep' }],
  checks(T) { const r = T.pose({ k: 'somnarium', m: 'doze' }); return [[r.lie > 0.95, 'somnarium: she lies on her back (' + r.lie.toFixed(2) + ')']]; },
});
