// How she is held at the Twin Yoke (WP-D2.1, CLIENT 5.3): standing at the beam's end, the hands up on the grips of the
// bar across her shoulders. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose
// module imports nothing but ./poses.js.
import { registerPose, stand } from './poses.js';

registerPose('yoke', {
  pose(p, o) {
    stand(p);
    p.shLX = 1.7; p.shRX = 1.7; p.shLY = 0; p.shRY = 0; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 2.0; p.elR = 2.0;
    o.follow = true;
  },
});
