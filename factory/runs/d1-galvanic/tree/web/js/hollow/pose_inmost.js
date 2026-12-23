// How she is held at the Inmost Heart (WP-D1.1, CLIENT 5.3): reclined on the ribbed bone couch, the arms at the sides.
// A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports nothing but
// ./poses.js.
import { registerPose, recline } from './poses.js';

registerPose('inmost', {
  head: 0.5, recline: 0.26,
  pose(p, o, C) {
    recline(p, C.B, o, C.px, 0.26, 0.1, 0.35);
    p.shLX = 0.05; p.shRX = 0.05; p.shLY = 0; p.shRY = 0; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.15; p.elR = 0.15;
  },
});
