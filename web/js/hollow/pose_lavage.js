// pose_lavage.js - her walk down the Lavage Colonnade: short, even steps on a floor that carries her, her right forearm
// raised a little to the loop that runs along the rail over her head, her left sleeve lifted to her mouth and nose where the
// arches breathe vapour, her face turned up in the warm air of the last ones. Dressed exactly as she is, always.
//   the kind's side: pose 'lavage', a carried hold (kind_lavage.js slotFrame places her) and each frame hx() fills
//     sp  the steps she takes, metres a second: 0 while the floor stands or she waits beside it or has stepped off it
//     u   0..1 how hard the vapour of the arch she is under breathes on her now
//     w   0..1 the same for the warm air
//     on  1 while the loop is round her wrist (from the entry to the last arch), 0 waiting and aside
// The snapshot's hold wins over hx; without extras (a far machine, the gallery) she walks slowly with nothing breathing.
import { c01, stand, walkLegs, arms, flinch, kickEnv, registerPose } from './poses.js';

const STEP = 0.25;                                       // m/s: half the floor's pace; the floor does the rest

registerPose('lavage', {
  seat: 'stand', origin: 'floor',
  speed(h) { const v = h.sp; return h.m === 'stop' || h.m === 'resist' ? 0 : typeof v === 'number' && v - v === 0 ? (v < 0 ? 0 : v > 1 ? 1 : v) : STEP; },
  pose(p, o, C) {
    const h = C.hold, m = h.m, out = h.on !== undefined && c01(h.on) < 0.5;
    const u = c01(h.u), w = c01(h.w), heels = m === 'stop' || m === 'resist';
    const still = heels || (typeof h.sp === 'number' && h.sp < 0.02);
    // 1. the legs: an easy, even step; heels dug in, knees a little bent and her weight back; else simply standing
    if (still) stand(p); else walkLegs(p, C.m, 0.2, 0.55);
    p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestZ = 0;
    // (on the floor her elbows keep to her sides: the pillars leave a metre between them)
    arms(p, out ? 0.07 : -0.03, 0.12);
    if (!still) { const s = Math.sin(C.m.phase || 0); p.shLX -= 0.1 * s; }
    if (heels) {
      p.hipLX = 0.46; p.hipRX = 0.2; p.knL = -0.3; p.knR = -0.42; p.anL = -0.1; p.anR = 0.16; p.spineX += 0.1; p.chestX += 0.03;
      p.chestY = 0.05 * Math.sin(C.t * 1.7 + C.ph);
    } else p.chestY = 0;
    // 2. the right arm: the loop's hand rides before her chest, drawn on by the rail; waiting or aside both arms hang
    if (!out) {
      const sway = Math.sin(C.t * 0.9 + C.ph) * 0.03;
      p.shRX = 0.42 + sway + (heels ? 0.5 : 0); p.shRZ = -0.03; p.shRY = 0.16; p.elR = heels ? 0.55 : 1.25 - sway;
    }
    // 3. the vapour: she lifts her left sleeve to her mouth and nose and bows her head a little; the warm air opens her
    //    again. Eased by the arch itself (u rises and falls over a metre), so nothing here jumps
    const k = c01(u * 1.6);
    p.shLX += 1.16 * k; p.shLY -= 0.72 * k; p.shLZ += 0.03 * k; p.elL += 1.58 * k;
    p.headX = (p.headX || 0) + 0.04 * k - 0.1 * w;
    // 4. her state: worn out she walks a little bowed; at the end of her strength she looks from side to side
    p.spineX -= 0.08 * C.sa; p.chestX -= 0.05 * C.sa;
    if (m === 'panic') p.chestY += 0.12 * Math.sin(C.t * 2.2 + C.ph);
    if (m === 'count') p.headX -= 0.22;                  // (the pillars and the ribs, one after the other, overhead)
    if (m === 'whisper' || (C.md && C.md.talk)) p.headY = (p.headY || 0) + 0.24 * C.side;
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    o.follow = true; o.lean = heels ? 0.04 : -0.03;      // (> 0 is back)
  },
  head: 0.85,
  gallery: [
    { seat: 'stand', hold: { m: 'walk', sp: 0.25, u: 0, w: 0, on: 1 }, label: 'walking, the loop at her wrist' },
    { seat: 'stand', hold: { m: 'endure', sp: 0.25, u: 1, w: 0, on: 1 }, label: 'under a vapour arch, sleeve to her face' },
    { seat: 'stand', hold: { m: 'walk', sp: 0.25, u: 0, w: 1, on: 1 }, label: 'in the warm air' },
    { seat: 'stand', hold: { m: 'stop', sp: 0, u: 0, w: 0, on: 1, sg: 0.3 }, label: 'heels dug in' },
    { seat: 'stand', hold: { m: 'walk', sp: 0, u: 0, w: 0, on: 0 }, label: 'aside, done' },
  ],
  checks(T) {
    const a = T.pose({ k: 'lavage', m: 'walk', sp: 0.25, u: 0, on: 1 }), out = [];
    out.push([Math.abs(a.gx) < 0.08 && a.lie < 0.01, 'lavage: she walks upright (' + a.gx.toFixed(3) + ')']);
    return out;
  },
});
