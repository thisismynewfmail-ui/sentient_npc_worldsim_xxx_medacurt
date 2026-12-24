// How she is held at the Choir Lung (WP-D1.2, CLIENT 5.3): reclined in the throne, the forearms along the rests. A
// placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports nothing but
// ./poses.js.
import { registerPose, recline, restArms } from './poses.js';

registerPose('lung', {
  head: 0.5, recline: 0.45,
  pose(p, o, C) {
    recline(p, C.B, o, C.px, 0.45, 0.25, 0.9); restArms(p, 0.25, 0.1, 1.1);
  },
});
