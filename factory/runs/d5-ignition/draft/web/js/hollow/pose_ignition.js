// The Spark Gallery's pose (CLIENT 5.3 case `ignition`, with audit E3: the arc is a start at the crack and the light, no sag):
// standing on the pedestal, both hands resting on the waist-high globe in front.
// DRAFT, never run or rendered. o.lean is negated against the design: in the code lean > 0 leans her back (06_look.md 1.2).
import { registerPose, stand, kickEnv, flinch } from './poses.js';

registerPose('ignition', {
  pose(p, o, C) {
    stand(p);
    p.shLX = 0.62; p.shRX = 0.62;
    p.shLY = -0.12; p.shRY = 0.12;
    p.shLZ = -0.14; p.shRZ = 0.14;
    p.elL = 0.35; p.elR = 0.35;
    flinch(p, kickEnv(C.hold, 'jolt', 0.06, 0.12, 0.5));
    o.follow = true;
    o.lean = -0.06;
  },
  head: 1,
});
