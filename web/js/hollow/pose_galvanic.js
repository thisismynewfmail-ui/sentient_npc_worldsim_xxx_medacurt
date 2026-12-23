// How she is held at the Galvanic String (WP-D1.3, CLIENT 5.3): seated on the stool, the forearms forward on the
// cushions, the palms down. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose
// module imports nothing but ./poses.js.
import { registerPose, seat } from './poses.js';

registerPose('galvanic', {
  pose(p, o, C) {
    seat(p, C.B, o, C.px);
    p.shLX = 0.8; p.shRX = 0.8; p.shLY = 0; p.shRY = 0; p.shLZ = -0.06; p.shRZ = 0.06; p.elL = 0.85; p.elR = 0.85;
  },
});
