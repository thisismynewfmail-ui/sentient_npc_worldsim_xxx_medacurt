// How she is held at the Ichor Bellows (WP-D4.4, CLIENT 5.3): lying on her back, the knees a little raised over the
// bolster. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports
// nothing but ./poses.js.
import { registerPose, lieBack } from './poses.js';

registerPose('bellows', {
  head: 0.6, lying: true,
  pose(p, o) {
    lieBack(p, o);
    p.hipLX = 0.25; p.hipRX = 0.25; p.knL = -0.45; p.knR = -0.45; p.shLZ = -0.12; p.shRZ = 0.12;
  },
});
