// How she is held at the Shelf Ward (docs/hollow-kinds/shelfward.md; WP-D3.3, CLIENT 5.3): she is not. A niche two paces deep, a
// grille where the fourth wall should be: she lies on the ribs of its floor, paces it, hugs her knees, stands at the
// bars with her hands round them, reaches a hand along the wall to the next niche. A pose module imports nothing but ./poses.js.
import { registerPose, stand, arms, walkLegs, lieBack, floorSit } from './poses.js';

// her niche in her own frame (origin: the middle of its floor; she faces -z, the grille): the model draws the same numbers
export const BARS = Object.freeze({ z: -0.92, x: Object.freeze([-0.365, -0.12, 0.12, 0.365]) });     // the four bars of her grille (upright: any height)
const INNER = 0.12, OUTER = 0.365;                                       // m: the bar a hand closes on, and the one beside it
const GRIP = 0.041;                                                      // m: the bar lies in her fingers, that far before the middle of her hand
const FREE = 0.36, LONG = 0.18;                                          // m: how far behind the bars she stands; a tall one's knees, and the skirt over them, need more
const NEAR = 0.345, FAR = 0.065;                                         // m: the same for the people of folk/model.js (measure.js: longer legs, shorter arms, no crown over their height)
const CEIL = 1.905;                                                      // m over the treadle: the stone over her head
const TWO_PI = Math.PI * 2;

// what she is doing with her body in each mode the server shows (hold.m)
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
const folk = (B) => !!B && B.grip > 0;                                   // whose measures these are: folk/measure.js's, else person.js's (the crowd's figure)
const slotOf = (h) => (Number.isFinite(h.s) ? h.s | 0 : 0);

// Her arm solved for her own bones: the grip of one hand at Q[0..2] (skin px from her shoulder, in her chest's frame: x right,
// y up, z back).  Numbers travel in Q, not as arguments: nothing is boxed in a frame.  Her elbow bends as far as the way asks
// and stays under her shoulder; what is to the side is the forearm's turn, and only what that cannot reach the whole arm's.
const Q = new Float64Array(3);
function reach(p, B, left) {
  const U = B.upperArm - 1.5, l = B.lowerArm - (B.grip > 0 ? B.grip : 1.3), L = Math.sqrt(l * l + 0.09), off = Math.atan2(0.3, l);
  const flat = Math.sqrt(Q[0] * Q[0] + Q[1] * Q[1]), D = Math.max(Math.abs(U - L) + 0.3, Math.min(U + L - 0.05, Math.sqrt(flat * flat + Q[2] * Q[2])));
  const E = Math.PI - Math.acos((U * U + L * L - D * D) / (2 * U * L)), n = L * Math.sin(E), most = Math.min(0.96 * n, flat);
  const c = Q[0] > most ? most : Q[0] < -most ? -most : Q[0], y = -c / n, d = Math.sqrt(flat * flat - c * c);
  const x = Math.atan2(-Q[2], d) - Math.atan2(n * Math.sqrt(1 - y * y), U + L * Math.cos(E)), z = Math.atan2(Q[0], -Q[1]) - Math.atan2(c, d);
  if (left) { p.shLX = x; p.shLY = Math.asin(y); p.shLZ = z; p.elL = E - off; } else { p.shRX = x; p.shRY = Math.asin(y); p.shRZ = z; p.elR = E - off; }
}

registerPose('shelfward', {
  seat: 'floor', seatH: 0, origin: 'floor',
  lying: (h) => way(h.m, slotOf(h)) === LIE,
  curl: true, head: 0.75,
  speed: (h) => (h.m === 'walk' || h.m === 'work' ? 0.5 : null),
  group(m, h, out) {
    const w = way(h.m, slotOf(h));
    out.rx = 0; out.rz = 0; out.pivot = 0; out.ox = 0; out.oy = 0; out.oz = 0;
    if (w === BAR) out.oz = folk(m.B) ? BARS.z + NEAR + FAR * tall(m) : BARS.z + FREE + LONG * tall(m);
    if (w === SIT) { out.oz = 0.3; out.oy = 0.055; }
    if (w === LIE) {
      const k = tall(m);
      out.oz = folk(m.B) ? 0.3 + 0.19 * k : 0.3 + 0.32 * k; out.oy = 0.055 + 0.01 * k;
      if (h.m === 'despair') { out.rz = 1.4; out.pivot = 0.13; out.oy = 0.31 + 0.08 * k; out.ox = 0.18 + 0.115 * k; }
    }
  },
  pose(p, o, C) {
    const h = C.hold, m = C.m && h.m ? h.m : 'endure', t = C.t, ph = C.ph, w = way(h.m || m, C.slot | 0), k = tall(C.m), B = C.B, S = C.S, F = folk(B);
    // a broad woman keeps her arms to herself: the niche is a metre wide
    const wide = Math.max(0, Math.min(1, ((B.chestW * 0.5 + B.armW) * S - 0.38) / 0.1));
    if (w === LIE) {
      lieBack(p, o); p.neckX = -0.6; p.chestX = -0.14; p.spineX = 0;       // (her head raised a little: the ribs are no pillow)
      if (m === 'despair') {                                            // on her side, her face to the wall, curled from her back and her neck
        p.hipLX = 0.42 + 0.47 * k; p.hipRX = 0.34 + 0.47 * k; p.knL = -0.7 - 0.9 * k; p.knR = -0.6 - 0.9 * k; p.spineX = -0.24 + 0.08 * k; p.chestX = -0.3 + 0.08 * k;
        p.shLX = 0.6; p.shRX = 0.5; p.elL = 2; p.elR = 1.9; p.shLY = -0.25; p.shRY = 0.25; p.shLZ = 0; p.shRZ = 0;
      } else if (m === 'endure') {                                      // lying heavy, on purpose: straight, her palms down, wide awake
        p.shLZ = -0.2 * (1 - wide); p.shRZ = 0.2 * (1 - wide); o.lids = 1; o.headLying = true;
        p.hipLX = 0.12 + 0.77 * k; p.hipRX = p.hipLX; p.knL = -0.24 - 1.54 * k; p.knR = p.knL;
      } else {                                                          // asleep: one hand on her ribs, one knee drawn up
        p.hipRX = 0.45 + 0.44 * k; p.knR = -0.85 - 0.93 * k; p.hipLX = 0.86 * k; p.knL = -1.65 * k - 0.05; p.shRX = 0.5; p.elR = 1.45; p.shRY = 0.75 - 0.6 * wide; p.shRZ = 0.03; p.shLZ = -0.16 * (1 - wide);
        p.headY = 0.35 * C.side;
      }
      return;
    }
    if (w === SIT) {
      floorSit(p, B, o, C.px);
      p.hipLX = 2.36; p.hipRX = 2.32; p.knL = -1.73; p.knR = -1.7;         // (her feet flat on the treadle)
      p.shLY = -0.5 + 0.38 * wide; p.shRY = 0.5 - 0.38 * wide;
      if (m === 'hum') p.chestZ = 0.05 * Math.sin(t * 1.1 + ph);         // (she rocks a little to it)
      if (m === 'listen') p.headY = (p.headY || 0) + 0.3 * C.side;
      return;
    }
    stand(p);
    o.follow = true;
    // the tallest stand with their knees a little bent: their heads stay under the stone
    const over = C.m.dims ? C.m.dims.H * (F ? 1.026 : 1.043) - CEIL : 0, leg = B.legLen * S, sole = B.shinD * 0.36 * S;
    const give = over > 0 ? Math.min(0.75, Math.acos(Math.min(1, (leg - over) / Math.sqrt(leg * leg + sole * sole))) + Math.atan2(sole, leg)) : 0;
    o.hipsY = B.legLen + (sole * Math.sin(give) + 0.01 * Math.min(1, give * 4)) / S;                      // (her soles' edges stay on the treadle)
    if (w === WALK) {                                                    // two paces, and two paces: in place, the length of the niche
      walkLegs(p, C.m, 0.24, 0.6); o.hipsY += 0.008 / S;
      p.hipLX += give; p.hipRX += give; p.knL -= 2 * give; p.knR -= 2 * give; p.anL += give; p.anR += give;
      p.shLX = -0.18 * Math.sin(C.m.phase || 0); p.shRX = -p.shLX; p.shLZ = -0.1 * (1 - wide); p.shRZ = 0.1 * (1 - wide); p.elL = 0.35; p.elR = 0.35;
      p.headX = (p.headX || 0) + 0.12;
      return;
    }
    // at the grille: her hands round two bars at breast-bone height; talking, the near one goes out between them to her neighbour
    // (a tall one of long legs leans in to them with her feet a little back: bent straight down, her knees would push her skirt out between the bars)
    const hip = F ? 0.62 * give : give, foot = F ? 1.25 * give : give;
    p.hipLX = hip; p.hipRX = hip; p.knL = -hip - foot - 0.03; p.knR = p.knL; p.anL = foot; p.anR = foot; p.spineX = -0.03; p.chestX = -0.02;
    // the way from her shoulder to a bar, in skin px in her chest's frame (her back leans 0.05 rad toward it)
    const near = ((F ? NEAR + FAR * k : FREE + LONG * k) - GRIP - 0.015 * wide - (B.waistH * 0.03 + (B.chestH - 1.5) * 0.05) * S) / S, sx = B.chestW * 0.5 + B.armW * 0.5;
    const pull = 0.5 * C.sg * Math.sin(t * 2.6 + ph), dy = (F ? -2.4 : -3.4) + 0.05 * near + pull, dz = -near - 0.05 * 3.4;      // (she pulls at them: her hands go up and down the bar)
    const bar = (sx * S > 0.27 ? OUTER : INNER) / S;                    // (a tall or broad woman's shoulders are as wide as the outer two)
    Q[0] = sx - bar; Q[1] = dy; Q[2] = dz; reach(p, B, true);
    Q[0] = bar - sx; Q[1] = dy; Q[2] = dz; reach(p, B, false);
    const left = C.side < 0;
    if (m === 'call') {                                                 // she knocks on the outer bar beside her: three, and a rest
      const u = (t * 0.55 + ph) % 1, b = u < 0.6 ? Math.sin(u / 0.6 * 3 * Math.PI) : 0, side = F && k < 0.6 ? bar - sx : OUTER / S - sx;    // (a short arm knocks on the bar it holds)
      Q[0] = left ? -side : side; Q[1] = dy + 1.2; Q[2] = dz + 0.4 + (b > 0 ? 1.1 * b : 0); reach(p, B, left);
      p.headY = (p.headY || 0) + 0.12 * Math.sin((t * 0.13 + ph) % TWO_PI);
    } else if (C.md && C.md.talk) {                                     // (an arm as broad as the gap stays inside: she only turns to her)
      if (B.armW * S < 0.17) {
        const side = 0.243 / S - sx;
        Q[0] = left ? -side : side; Q[1] = -1.6; Q[2] = -20; reach(p, B, left);
      }
      p.headY = (p.headY || 0) - 0.4 * C.side;
    }
  },
  gallery: [
    { seat: 'floor', hold: { m: 'doze', ey: 0.3 }, label: 'asleep on the ribs' },
    { seat: 'floor', hold: { m: 'endure', ey: 1 }, label: 'lying still on purpose' },
    { seat: 'floor', hold: { m: 'despair', ey: 0.4 }, label: 'her face to the wall' },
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
