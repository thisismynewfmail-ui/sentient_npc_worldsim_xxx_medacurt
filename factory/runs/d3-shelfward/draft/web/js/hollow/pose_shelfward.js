// pose_shelfward.js - how a woman lives in her niche of the Shelf Ward: nothing holds her. She sits on its floor with her
// knees drawn up, lies down to sleep, turns her face to the wall in despair, or steps to the grille and holds its bars.
// Import nothing but ./poses.js; say everything through ONE registerPose call. DRAFT: run devkit/demo/look/check_pose.py on it.
import { TAU, stand, lieBack, floorSit, registerPose } from './poses.js';

export const LIE_SHELF = Object.freeze({ doze: 1, limp: 1, faint: 1, dream: 1, haze: 1, drift: 1, despair: 1 });
export const GRILLE_SHELF = Object.freeze({ talk: 1, plead: 1, call: 1, defiant: 1, struggle: 1, panic: 1, terror: 1, watch: 1 });
const STEP = -0.55;                                                                // from the middle of her niche to its bars (m)
const atBars = (m, ph) => !!GRILLE_SHELF[m] && (m !== 'watch' || ph < 0.3 * TAU);   // (watching, only three in ten get up for it)

registerPose('shelfward', {
  seat: null, seatH: 0, origin: 'floor',
  pose(p, o, C) {
    const m = C.m && C.hold ? C.hold.m : (C.hold ? C.hold.m : 'endure'), t = C.t, ph = C.ph;
    if (LIE_SHELF[m]) {
      lieBack(p, o);
      if (m === 'despair') {                                                       // on her side, knees up, arms folded in
        p.hipLX = 1.6; p.hipRX = 1.5; p.knL = -2.0; p.knR = -2.05;
        p.shLX = 1.0; p.shRX = 1.0; p.elL = 1.5; p.elR = 1.5;
      }
    } else if (atBars(m, ph)) {                                                    // at the grille, a hand on a bar each side
      stand(p);
      p.shLX = 1.35; p.shRX = 1.35; p.shLZ = -0.12; p.shRZ = 0.12; p.elL = 0.9; p.elR = 0.9;
      if (m === 'call' || m === 'struggle') p.elR += 0.35 * Math.max(0, Math.sin(t * 1.6 * TAU + ph));      // knocking: 1.6 a second
      if (m === 'talk') { p.shRZ = 0.55; p.shRX = 0.6; p.elR = 0.2; p.headY = (p.headY || 0) - 0.4; }         // a hand out toward the next niche
      o.follow = true;
    } else {
      floorSit(p, C.B, o, C.px);
      if (m === 'endure') p.chestX -= 0.04;                                        // keeping still: chin on her knees
      if (m === 'hum') p.headX = (p.headX || 0) - 0.12;                            // singing: her face lifts
    }
    p.spineX = (p.spineX || 0) - 0.06 * C.sa;
  },
  lying: (hold) => !!(hold && LIE_SHELF[hold.m]),
  curl: true,
  speed: (hold, m) => (hold && hold.m === 'walk' ? 0.5 : null),                    // person.js calls it without m: never read m
  group(m, hold, out) {                                                            // the step to the bars, and turning to the wall
    const mode = hold ? hold.m : '';
    out.rx = 0; out.rz = mode === 'despair' ? 1.45 : 0; out.pivot = 0; out.ox = 0; out.oy = 0;
    out.oz = GRILLE_SHELF[mode] ? STEP : 0;                                        // (watch: every watcher steps up; see notes: ph is not given here)
  },
  gallery: [{ hold: { m: 'endure' }, label: 'keeping still' }, { hold: { m: 'doze' }, label: 'asleep' }, { hold: { m: 'despair' }, label: 'to the wall' },
    { hold: { m: 'talk' }, label: 'whispering along' }, { hold: { m: 'call' }, label: 'knocking' }, { hold: { m: 'walk' }, label: 'pacing' }],
  checks(T) {
    const a = T.pose({ k: 'shelfward', m: 'endure' }), b = T.pose({ k: 'shelfward', m: 'doze' }), c = T.pose({ k: 'shelfward', m: 'call' });
    return [[a.lie < 0.01, 'shelfward: keeping still she sits'], [b.lie > 0.9, 'shelfward: asleep she lies down'], [c.lie < 0.01, 'shelfward: knocking she stands at her grille']];
  },
});
