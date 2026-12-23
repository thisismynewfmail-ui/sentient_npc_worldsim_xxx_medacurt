// How she stands in a Litter (package d7-litter): upright on the footboard, her back to the brace, a hand round the
// side rib at either hip. A placeholder: the posture alone, until the package poses her for the ride - the step up, the
// start, a bend, a halt. A pose module imports nothing but ./poses.js.
import { registerPose, stand } from './poses.js';

registerPose('litter', {
  pose(p, o) {
    stand(p);
    p.shLX = 0.3; p.shRX = 0.3; p.shLY = 0; p.shRY = 0; p.shLZ = -0.3; p.shRZ = 0.3; p.elL = 0.75; p.elR = 0.75;
    o.follow = true;
  },
});
