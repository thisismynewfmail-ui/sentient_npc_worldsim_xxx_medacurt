// How she is held at the Shelf Ward (WP-D3.3, CLIENT 5.3): free in her niche: sitting on its floor with her knees drawn
// up (lying down, or standing at the grille, comes with the kind). A placeholder: the posture alone, until the package
// poses her in the kind's modes. A pose module imports nothing but ./poses.js.
import { registerPose, floorSit } from './poses.js';

registerPose('shelfward', {
  pose(p, o, C) {
    floorSit(p, C.B, o, C.px);
  },
});
