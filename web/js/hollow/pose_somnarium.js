// How she is held at the Somnarium (WP-D2.2, CLIENT 5.3): lying on her back asleep, the arms at the sides. A
// placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports nothing but
// ./poses.js.
import { registerPose, lieBack } from './poses.js';

registerPose('somnarium', {
  head: 0.5, lying: true,
  pose(p, o) {
    lieBack(p, o);
  },
});
