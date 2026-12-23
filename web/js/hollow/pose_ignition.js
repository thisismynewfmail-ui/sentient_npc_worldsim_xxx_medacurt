// How she is held at the Spark Gallery (WP-D5.5, CLIENT 5.3): standing on the pedestal, both hands forward on the
// waist-high globe. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module
// imports nothing but ./poses.js.
import { registerPose, stand } from './poses.js';

registerPose('ignition', {
  pose(p, o) {
    stand(p);
    p.shLX = 0.62; p.shRX = 0.62; p.shLY = -0.12; p.shRY = 0.12; p.shLZ = -0.14; p.shRZ = 0.14;
    p.elL = 0.35; p.elR = 0.35;
    o.follow = true;
  },
});
