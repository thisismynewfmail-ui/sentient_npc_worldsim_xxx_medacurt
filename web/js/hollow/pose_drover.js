// pose_drover.js - how she is held at the Drover's Ring: walking the round, her cuffed right wrist lifted a little toward its cord;
// at the bar, her forearms on the pad before her; sitting on the kerb with her feet on the floor. The arm that leads her is on
// her right, toward the light. hx gives {sp: the round's pace, sup: the bar let down 0..1, sat: sitting 0..1}.
import { c01, seatLow, walkLegs, arms, flinch, kickEnv, gaze, registerPose } from './poses.js';

export const KERB = 0.31;                          // the kerb's top over the floor, m (kind_drover.js SEAT_H)

const sitting = (h) => h && h.sat > 0.5;

registerPose('drover', {
  origin: 'floor',
  speed: (hold) => (sitting(hold) ? 0 : hold && Number.isFinite(hold.sp) ? hold.sp : 0.9),
  pose(p, o, C) {
    const h = C.hold, tug = kickEnv(h, 'tug', 0.08, 0.12, 0.7);
    if (sitting(h)) {
      // on the kerb, facing the light: elbows near her knees when she is weary, upright and still when she refuses
      seatLow(p, C.B, o, C.px, KERB);
      p.spineX = -0.16 - 0.12 * C.sa; p.chestX = -0.08 - 0.08 * C.sa;
      p.shLX = 0.46 + 0.1 * C.sa; p.shRX = 0.34; p.shLY = -0.2; p.shRY = -0.1; p.shLZ = -0.05; p.shRZ = 0.34; p.elL = 0.52; p.elR = 0.42;      // (the cuffed wrist lies outside her thigh, clear of her lap)
      if (h.m === 'limp' || h.m === 'faint') {                       // out cold: folded over her knees, both arms fallen between and beside them
        p.spineX = -0.42; p.chestX = -0.3; p.spineZ = 0.07; p.shLX = 0.62; p.shRX = 0.5; p.shLY = 0; p.shRY = 0; p.elL = 0.12; p.elR = 0.1; o.look = false;
        return;
      }
      p.chestY = 0.1 * C.sg * Math.sin(C.t * 1.3 + C.ph);
      if (C.md.talk) p.headY = (p.headY || 0) + 0.45 * C.side;
      return;
    }
    const m = C.m, sup = c01(h.sup), w = walkLegs(p, m, 0.38, 0.7);
    arms(p, 0.08, 0.15);
    o.follow = true;
    o.lean = -0.03 - 0.06 * sup;                                   // (into the walk: forward is negative)
    p.spineX = -0.1 * C.sa; p.chestX -= 0.08 * C.sa;
    p.shLX = -0.3 * w * (1 - sup); p.elL = 0.22 + 0.1 * Math.max(0, -w);     // her free arm swings against the leg
    // her right wrist goes a little before her, up toward the cord, and gives with every step
    p.shRX = 0.35 + 0.05 * w; p.shRZ = 0.2 + 0.12 * C.sa; p.elR = 0.62 + 0.06 * w;
    if (sup > 0) {                                                 // the padded bar: both forearms on it, her weight half on them
      const up = 0.72, el = 0.98;                                  // (it comes down to her own height, so every woman's arms lie alike)
      p.shLX += (up - p.shLX) * sup; p.shRX += (up - p.shRX) * sup; p.elL += (el - p.elL) * sup; p.elR += (el - p.elR) * sup;
      p.shLZ += (0.04 - p.shLZ) * sup; p.shRZ += (-0.04 - p.shRZ) * sup;
      p.spineX *= 1 - 0.6 * sup; p.chestX *= 1 - 0.5 * sup; p.neckX = (p.neckX || 0) + 0.3 * C.sa * sup;        // (she leans on it with her arms: her back stays up, her face clear of it)
    }
    if (C.md.talk) p.headY = (p.headY || 0) + 0.5 * C.side;          // over her shoulder to the one behind, or on to the one ahead
    if (h.m === 'watch') { p.neckX = 0.22; p.headX = (p.headX || 0) - 0.25; gaze(o, 0, 0.8); }                   // up into the light
    if (tug > 0) { p.shRX += 0.45 * tug; p.shRZ += 0.12 * tug; p.elR -= 0.3 * tug; p.chestY -= 0.12 * tug; }                 // (the cord gives: her arm is drawn on, her feet are not)
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7)); flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
  },
  gallery: [{ hold: { m: 'walk', sp: 0.9 }, label: 'walking' }, { hold: { m: 'walk', sp: 0.6, sup: 1 }, s: { sag: 0.6 }, label: 'at the bar' },
    { hold: { m: 'resist', sat: 1, sp: 0 }, label: 'sitting on the kerb' }, { hold: { m: 'watch', sp: 0.9 }, label: 'looking up' }],
  checks(T) {
    const r = T.pose({ k: 'drover', m: 'walk', sp: 0.9 }), s = T.pose({ k: 'drover', m: 'resist', sat: 1, sp: 0 });
    return [[Math.abs(r.gx) < 0.02 && r.lie < 0.01, 'drover: she walks upright (' + r.gx.toFixed(3) + ')'], [Math.abs(s.gx) < 0.02 && s.lie < 0.01, 'drover: she sits upright on the kerb (' + s.gx.toFixed(3) + ')']];
  },
});
