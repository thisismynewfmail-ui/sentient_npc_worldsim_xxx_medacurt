// How she is held at the Consoler (WP-D5.2, CLIENT 5.3): seated on the bench beside the effigy, the hands in her lap. A
// placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports nothing but
// ./poses.js.
import { registerPose, seat, restArms } from './poses.js';

registerPose('consoler', {
  pose(p, o, C) {
    seat(p, C.B, o, C.px); restArms(p, 0.3, 0.06, 1.25);
    p.shLY = -0.3; p.shRY = 0.3;
  },
});
