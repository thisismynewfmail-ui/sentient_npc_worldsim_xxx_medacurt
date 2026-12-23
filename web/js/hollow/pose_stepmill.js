// How she is held at the Endless Stair (WP-D1.4, CLIENT 5.3): climbing in place in her stall, the hands forward on the
// rail. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports
// nothing but ./poses.js.
import { registerPose, walkLegs } from './poses.js';

registerPose('stepmill', {
  speed: 0.45,
  pose(p, o, C) {
    walkLegs(p, C.m, 0.3, 0.75);
    p.hipLX += 0.3; p.hipRX += 0.3;
    p.shLX = 0.95; p.shRX = 0.95; p.shLY = 0; p.shRY = 0; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.85; p.elR = 0.85;
    o.follow = true;
  },
});
