// How she is held at the Lavage Colonnade (WP-D3.5, CLIENT 5.3): walking on the moving floor, a loose loop at the right
// wrist. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports
// nothing but ./poses.js.
import { registerPose, walkLegs, arms } from './poses.js';

registerPose('lavage', {
  speed: 0.25,
  pose(p, o, C) {
    walkLegs(p, C.m, 0.2, 0.55); arms(p, 0.07, 0.12);
    p.shRX = 0.22; p.shRZ = 0.14; p.elR = 0.25;
    o.follow = true;
  },
});
