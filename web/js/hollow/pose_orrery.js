// How she is held at the Haem Orrery (WP-D4.1, CLIENT 5.3): reclined on the couch, the arms a little out on their
// rests. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports
// nothing but ./poses.js.
import { registerPose, recline } from './poses.js';

registerPose('orrery', {
  head: 0.7, recline: 0.45,
  pose(p, o, C) {
    recline(p, C.B, o, C.px, 0.45, 0.15, 0.6);
    p.shLX = 0.12; p.shRX = 0.12; p.shLY = 0; p.shRY = 0; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 0.15; p.elR = 0.15;
  },
});
