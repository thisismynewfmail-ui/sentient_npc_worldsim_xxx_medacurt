// How she is held at the Clot Spinneret (WP-D4.2, CLIENT 5.3): standing, her back to the board, the arms low and a
// little out along the spars. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose
// module imports nothing but ./poses.js.
import { registerPose, stand } from './poses.js';

registerPose('spinneret', {
  pose(p, o) {
    stand(p);
    p.shLX = 0.12; p.shRX = 0.12; p.shLY = 0; p.shRY = 0; p.shLZ = -0.3; p.shRZ = 0.3; p.elL = 0.2; p.elR = 0.2;
    o.follow = true;
  },
});
