// How she is held at the Throatway Station (WP-D1.6, CLIENT 5.3): seated upright on the car's low padded seat, the
// knees up, the hands on them. A placeholder: the posture alone, until the package poses her in the kind's modes. A
// pose module imports nothing but ./poses.js.
import { registerPose, floorSit } from './poses.js';

registerPose('throatway', {
  head: 0.7,
  pose(p, o, C) {
    floorSit(p, C.B, o, C.px);
    p.spineX = 0; p.chestX = 0;
    o.look = false;
  },
});
