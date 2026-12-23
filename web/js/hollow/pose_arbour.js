// How she is held at the Mending Arbour (WP-D2.5, CLIENT 5.3): `arbour`, the patient: lying on the sloped board, her
// head raised; `healer`, the captive healer: standing at the board, both hands forward at work. A placeholder: the
// posture alone, until the package poses her in the kind's modes. A pose module imports nothing but ./poses.js.
import { registerPose, lieBack, stand } from './poses.js';

registerPose('arbour', {
  head: 0.6, lying: true,
  pose(p, o) {
    lieBack(p, o);
  },
});

registerPose('healer', {
  pose(p, o) {
    stand(p);
    p.shLX = 0.95; p.shRX = 0.95; p.shLY = -0.18; p.shRY = 0.18; p.shLZ = -0.05; p.shRZ = 0.05;
    p.elL = 1.15; p.elR = 1.15; p.headX = (p.headX || 0) + 0.45; o.follow = true;
  },
});
