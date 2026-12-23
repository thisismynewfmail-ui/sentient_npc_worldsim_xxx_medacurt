// How she is held at the Replenishment Orchard (WP-D2.4, CLIENT 5.3): reclined on the couch facing the tree, the
// forearms along the rests. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose
// module imports nothing but ./poses.js.
import { registerPose, recline, restArms } from './poses.js';

registerPose('orchard', {
  head: 0.9, recline: 0.52,
  pose(p, o, C) {
    recline(p, C.B, o, C.px, 0.52, 0.2, 0.7); restArms(p, 0.35, 0.12, 1.05);
  },
});
