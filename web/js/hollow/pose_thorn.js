// How she is held at the Fever Thorn (WP-D4.3, CLIENT 5.3): reclined in the trunk-chair, the forearms along its arms. A
// placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports nothing but
// ./poses.js.
import { registerPose, recline, restArms } from './poses.js';

registerPose('thorn', {
  head: 0.8, recline: 0.42,
  pose(p, o, C) {
    recline(p, C.B, o, C.px, 0.42, 0.2, 0.75); restArms(p, 0.2, 0.2, 0.9);
  },
});
