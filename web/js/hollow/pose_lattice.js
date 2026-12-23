// How she is held at the Reckoning Lattice (WP-D6.1, CLIENT 5.3): seated upright on the tall throne, the forearms along
// the rests. A placeholder: the posture alone, until the package poses her in the kind's modes. A pose module imports
// nothing but ./poses.js.
import { registerPose, seat, restArms } from './poses.js';

registerPose('lattice', {
  head: 0.6,
  pose(p, o, C) {
    seat(p, C.B, o, C.px); restArms(p, 0.3, 0.1, 1.25);
    o.look = false;
  },
});
