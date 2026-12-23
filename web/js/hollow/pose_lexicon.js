// How she is held at the Lexicon Well (WP-D6.3, CLIENT 5.3): seated upright under the horn, the forearms along the
// rests, the head a little bowed to the tray. A placeholder: the posture alone, until the package poses her in the
// kind's modes. A pose module imports nothing but ./poses.js.
import { registerPose, seat, restArms } from './poses.js';

registerPose('lexicon', {
  pose(p, o, C) {
    seat(p, C.B, o, C.px); restArms(p, 0.3, 0.1, 1.25);
    p.headX = (p.headX || 0) + 0.12;
  },
});
