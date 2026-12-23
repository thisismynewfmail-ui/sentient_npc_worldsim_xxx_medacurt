// How she is held at the Shelf Ward (docs/hollow-kinds/shelfward.md; WP-D3.3, CLIENT 5.3): she is not. A niche two paces deep, a
// grille where the fourth wall should be: she lies on the ribs of its floor, paces it, hugs her knees, stands at the
// bars with her hands round them, reaches a hand along the wall to the next niche. A pose module imports nothing but ./poses.js.
import { registerPose, stand, arms, walkLegs, lieBack, floorSit } from './poses.js';

// her niche in her own frame (origin: the middle of its floor; she faces -z, the grille): the model draws the same numbers
export const BARS = Object.freeze({ z: -0.86, y: 1.18, x: 0.15 });      // where two hands close on the grille
const STEP = 0.25;                                                       // m: how far she steps up to it
const TWO_PI = Math.PI * 2;

// what she is doing with her body in each mode the server shows (hold.m), 0 lying .. 4 pacing
const LIE = 1, SIT = 2, BAR = 3, WALK = 4;
function way(m, slot) {
  switch (m) {
    case 'doze': case 'dream': case 'limp': case 'faint': case 'endure': case 'despair': case 'sag': case 'slump': return LIE;
    case 'call': case 'talk': case 'speak': case 'plead': case 'panic': case 'struggle': case 'terror': case 'claustro': case 'break': case 'resist': case 'defiant': return BAR;
    case 'walk': case 'work': return WALK;
    case 'watch': case 'count': case 'listen': return (slot * 7 + 3) % 10 < 3 ? BAR : SIT;     // (three in ten of a tier are up at their bars)
    default: return SIT;
  }
}
// how tall she is, 0 at a metre and a half .. 1 at 1.92 m: the niche is 1.86 m deep, so a tall woman lies with her knees up
const tall = (m) => { const h = m && m.dims && Number.isFinite(m.dims.H) ? m.dims.H : 1.67; return h < 1.5 ? 0 : h > 1.92 ? 1 : (h - 1.5) / 0.42; };
const slotOf = (h) => (Number.isFinite(h.s) ? h.s | 0 : 0);

registerPose('shelfward', {
  seat: 'floor', seatH: 0, origin: 'floor',
  lying: (h) => way(h.m, slotOf(h)) === LIE,
  curl: true, head: 0.75,
  speed: (h) => (h.m === 'walk' || h.m === 'work' ? 0.5 : null),
  group(m, h, out) {
    const w = way(h.m, slotOf(h));
    out.rx = 0; out.rz = 0; out.pivot = 0; out.ox = 0; out.oy = 0;
    out.oz = w === BAR ? -STEP + 0.03 * tall(m) : w === SIT ? 0.3 : 0;
    if (w === SIT) out.oy = 0.055;
    if (w === LIE) {
      const k = tall(m);
      out.oz = 0.38 + 0.33 * k; out.oy = 0.045;
      if (h.m === 'despair') { out.rz = 1.4; out.pivot = 0.13; out.oy = 0.3 + 0.07 * k; out.ox = 0.1 + 0.08 * k; }
    }
  },
  pose(p, o, C) {
    const h = C.hold, m = C.m && h.m ? h.m : 'endure', t = C.t, ph = C.ph, w = way(h.m || m, C.slot | 0), k = tall(C.m);
    if (w === LIE) {
      lieBack(p, o); p.neckX = -0.6; p.chestX = -0.14; p.spineX = 0;       // (her head raised a little: the ribs are no pillow)
      if (m === 'despair') {                                            // on her side, her face to the wall, her knees a little up
        p.hipLX = 0.95; p.hipRX = 0.8; p.knL = -1.3; p.knR = -1.15; p.shLX = 0.6; p.shRX = 0.5; p.elL = 2; p.elR = 1.9;
        p.shLY = -0.25; p.shRY = 0.25; p.shLZ = 0; p.shRZ = 0;
      } else if (m === 'endure') {                                      // lying heavy, on purpose: straight, her palms down, wide awake
        p.shLZ = -0.2; p.shRZ = 0.2; o.lids = 1; o.headLying = true;
        p.hipLX = 0.12 + 0.6 * k; p.hipRX = p.hipLX; p.knL = -0.24 - 1.15 * k; p.knR = p.knL;
      } else {                                                          // asleep: one hand on her ribs, one knee drawn up
        p.hipRX = 0.45 + 0.4 * k; p.knR = -0.85 - 0.7 * k; p.hipLX = 0.55 * k; p.knL = -1.05 * k - 0.05; p.shRX = 0.5; p.elR = 1.45; p.shRY = 0.75; p.shLZ = -0.16;
        p.headY = 0.35 * C.side;
      }
      return;
    }
    if (w === SIT) {
      floorSit(p, C.B, o, C.px);
      p.hipLX = 2.25; p.hipRX = 2.2; p.knL = -1.75; p.knR = -1.7;            // (her feet flat on the treadle)
      if (m === 'hum') p.chestZ = 0.05 * Math.sin(t * 1.1 + ph);         // (she rocks a little to it)
      if (m === 'listen') p.headY = (p.headY || 0) + 0.3 * C.side;
      return;
    }
    stand(p);
    o.follow = true;
    if (w === WALK) {                                                   // two paces, and two paces: in place, the length of the niche
      walkLegs(p, C.m, 0.24, 0.6);
      p.shLX = -0.18 * Math.sin(C.m.phase || 0); p.shRX = -p.shLX; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.35; p.elR = 0.35;
      p.headX = (p.headX || 0) + 0.12;
      return;
    }
    // at the grille: her hands round two bars at breast-bone height; talking, the near one goes out between them to her neighbour
    arms(p, 0.1, 0.06);
    const pull = 0.05 * C.sg * Math.sin(t * 2.6 + ph);
    p.shLX = 0.92 + pull; p.shRX = 0.92 - pull; p.shLY = -0.1; p.shRY = 0.1; p.shLZ = 0.08; p.shRZ = -0.08; p.elL = 0.95; p.elR = 0.95;
    p.spineX = (p.spineX || 0) - 0.05;
    if (m === 'call') {                                                 // she knocks on the rib beside her: three, and a rest
      const u = (t * 0.55 + ph) % 1, k = u < 0.6 ? Math.sin(u / 0.6 * 3 * Math.PI) : 0, a = k > 0 ? 0.16 * k : 0;
      if (C.side < 0) { p.shLZ = -0.32; p.elL = 0.8 + a; } else { p.shRZ = 0.32; p.elR = 0.8 + a; }
      p.headY = (p.headY || 0) + 0.12 * Math.sin((t * 0.13 + ph) % TWO_PI);
    } else if (C.md && C.md.talk) {
      if (C.side < 0) { p.shLX = 1.2; p.shLY = 0; p.shLZ = 0.05; p.elL = 0.2; } else { p.shRX = 1.2; p.shRY = 0; p.shRZ = -0.05; p.elR = 0.2; }
      p.headY = (p.headY || 0) - 0.4 * C.side; p.chestZ = 0.05 * C.side;
    }
  },
  gallery: [
    { seat: 'floor', hold: { m: 'doze' }, label: 'asleep on the ribs' },
    { seat: 'floor', hold: { m: 'endure' }, label: 'lying still on purpose' },
    { seat: 'floor', hold: { m: 'despair' }, label: 'her face to the wall' },
    { seat: 'floor', hold: { m: 'walk' }, label: 'two paces, turn' },
    { seat: 'floor', hold: { m: 'call' }, label: 'knocking on the rib' },
    { seat: 'floor', hold: { m: 'talk' }, label: 'a hand to the next niche' },
    { seat: 'floor', hold: { m: 'hum' }, label: 'humming' },
  ],
  checks(T) {
    const lie = T.pose({ k: 'shelfward', m: 'doze' }), sit = T.pose({ k: 'shelfward', m: 'hum' }), bar = T.pose({ k: 'shelfward', m: 'talk' });
    return [[lie.lie > 0.95, 'shelfward: resting, she lies down (' + lie.lie.toFixed(2) + ')'], [sit.lie < 0.02, 'shelfward: humming, she sits up'],
      [bar.lie < 0.02 && Math.abs(bar.gx) < 0.02, 'shelfward: talking, she stands at the grille']];
  },
});
