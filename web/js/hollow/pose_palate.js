// How she is held at the Palate (WP-D2.3, CLIENT 5.3): reclined in the fold, the head back on its rest, the forearms
// along the troughs. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module
// imports nothing but ./poses.js.
import { registerPose, recline } from './poses.js';

registerPose('palate', {
  head: 0.8, recline: 0.35,
  pose(p, o, C) {
    recline(p, C.B, o, C.px, 0.35, 0.2, 0.75);
    p.shLX = 0.42; p.shRX = 0.42; p.shLY = 0; p.shRY = 0; p.shLZ = -0.08; p.shRZ = 0.08; p.elL = 0.95; p.elR = 0.95;
    p.headX = (p.headX || 0) - 0.2;
  },
});
