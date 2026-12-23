// The Ichor Bellows' occupant (docs/hollow-kinds/bellows.md): on her back on the open bed, the knees a little raised over
// the bolster, the arms along her sides in the sleeves, her eyes on the flasks over her head.  [DRAFT, first builder]
import { registerPose, lieBack, gaze, breathe, flinch, c01 } from './poses.js';

registerPose('bellows', {
  head: 0.6, lying: true,
  pose(p, o) {
    lieBack(p, o);
    const h = o.hx, k = h ? c01(h.wv === undefined ? 0 : h.wv) : 0;       // (the wave at her arms and shins, 0..1: hx)
    // knees over the bolster, together; the wave lifts them a finger's breadth, never apart
    p.hipLX = p.hipRX = 0.25 + 0.02 * k; p.knL = p.knR = -0.45 - 0.03 * k;
    p.hipLZ = 0.03; p.hipRZ = -0.03;
    // arms along her sides in the hoops; the left (the line's) lies a little further out
    p.shLZ = -0.14; p.shRZ = 0.12;
    gaze(o, 0, 0.6);
    breathe(p, o);
  },
});
