// How she is held at the Drover's Ring (WP-D3.6, CLIENT 5.3): walking the ring, the cuffed right wrist lifted a little
// toward its cord. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module
// imports nothing but ./poses.js.
import { registerPose, walkLegs, arms } from './poses.js';

registerPose('drover', {
  speed: 0.9,
  pose(p, o, C) {
    walkLegs(p, C.m, 0.38, 0.7); arms(p, 0.08, 0.15);
    p.shRX = 0.35; p.shRZ = 0.2; p.elR = 0.3;
    o.follow = true;
  },
});
