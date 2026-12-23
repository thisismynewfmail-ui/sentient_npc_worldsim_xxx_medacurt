// How she is held at the Root Bloom (WP-D4.5, CLIENT 5.3): lying on her back, the arms at the sides. A placeholder: the
// posture alone, until the package poses her in the kind's modes. A pose module imports nothing but ./poses.js.
import { registerPose, lieBack } from './poses.js';

registerPose('bloom', {
  head: 0.6, lying: true,
  pose(p, o) {
    lieBack(p, o);
    p.shLZ = -0.15; p.shRZ = 0.15;
  },
});
