// How she is held at the Mimic Glass (WP-D6.2, CLIENT 5.3): seated upright before the glass, the forearms along the
// rests. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports
// nothing but ./poses.js.
import { registerPose, seat, restArms } from './poses.js';

registerPose('mimic', {
  head: 0.6,
  pose(p, o, C) {
    seat(p, C.B, o, C.px); restArms(p, 0.3, 0.1, 1.25);
  },
});
