// How she is held at the Galley (WP-D1.5, CLIENT 5.3): seated on the bench facing aft, the hands forward on the oar. A
// placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports nothing but
// ./poses.js.
import { registerPose, seat } from './poses.js';

registerPose('galley', {
  pose(p, o, C) {
    seat(p, C.B, o, C.px);
    p.shLX = 1.0; p.shRX = 1.0; p.shLY = 0; p.shRY = 0; p.shLZ = -0.12; p.shRZ = 0.12; p.elL = 0.9; p.elR = 0.9;
  },
});
