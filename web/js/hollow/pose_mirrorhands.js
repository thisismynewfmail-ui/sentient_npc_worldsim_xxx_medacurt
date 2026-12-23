// How she is held at the Mirror Hands (WP-D6.5, CLIENT 5.3): seated on the bench, the forearms forward into the glass
// sleeves. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports
// nothing but ./poses.js.
import { registerPose, seat } from './poses.js';

registerPose('mirrorhands', {
  pose(p, o, C) {
    seat(p, C.B, o, C.px);
    p.shLX = 1.0; p.shRX = 1.0; p.shLY = 0; p.shRY = 0; p.shLZ = -0.07; p.shRZ = 0.07; p.elL = 0.5; p.elR = 0.5;
    p.headX = (p.headX || 0) + 0.25;
  },
});
