// How she is held at the Ganglion (WP-D5.4, CLIENT 5.3): seated upright against the spine-plate, the palms on the
// plates at her sides. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module
// imports nothing but ./poses.js.
import { registerPose, seat } from './poses.js';

registerPose('ganglion', {
  head: 0.5,
  pose(p, o, C) {
    seat(p, C.B, o, C.px);
    p.shLX = 0.2; p.shRX = 0.2; p.shLY = 0; p.shRY = 0; p.shLZ = -0.3; p.shRZ = 0.3; p.elL = 0.45; p.elR = 0.45;
    o.look = false;
  },
});
