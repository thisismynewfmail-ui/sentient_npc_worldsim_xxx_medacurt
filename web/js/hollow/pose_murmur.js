// How she is held at the Murmur Conduit (WP-D5.3, CLIENT 5.3): seated upright under the cowl, the head a little bowed
// to the horn. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports
// nothing but ./poses.js.
import { registerPose, seat, restArms } from './poses.js';

registerPose('murmur', {
  head: 0.6,
  pose(p, o, C) {
    seat(p, C.B, o, C.px); restArms(p, 0.3, 0.1, 1.25);
    p.headX = (p.headX || 0) + 0.1;
  },
});
