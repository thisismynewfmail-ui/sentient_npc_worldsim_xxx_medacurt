// How she is held at the Vigil Lantern (WP-D2.6, CLIENT 5.3): standing in the glass, the arms at the sides. A
// placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports nothing but
// ./poses.js.
import { registerPose, stand, arms } from './poses.js';

registerPose('vigil', {
  head: 0.5,
  pose(p, o) {
    stand(p); arms(p, 0.06, 0.08);
    o.look = false; o.follow = true;
  },
});
