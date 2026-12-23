// How she is held at the Mind's-Eye Lathe (WP-D6.4, CLIENT 5.3): reclined facing the slab, the forearms along the
// rests. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports
// nothing but ./poses.js.
import { registerPose, recline, restArms } from './poses.js';

registerPose('mindseye', {
  head: 0.5, recline: 0.52,
  pose(p, o, C) {
    recline(p, C.B, o, C.px, 0.52, 0.2, 0.75); restArms(p, 0.35, 0.1, 1.1);
  },
});
