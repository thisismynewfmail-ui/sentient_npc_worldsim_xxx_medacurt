// How she is held at the Grading Carousel (WP-D3.1, CLIENT 5.3): standing on the weighing plate, her back to the ribbed
// cradle-plate, the arms at the sides. A placeholder: the posture alone, until the package poses her in the kind's
// modes. A pose module imports nothing but ./poses.js.
import { registerPose, stand, arms } from './poses.js';

registerPose('carousel', {
  pose(p, o) {
    stand(p); arms(p, 0.14, 0.1);
    o.look = false; o.follow = true;
  },
});
