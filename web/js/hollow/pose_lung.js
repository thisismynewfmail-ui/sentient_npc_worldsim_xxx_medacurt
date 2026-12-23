// pose_lung.js - her pose in one of the six thrones of the Choir Lung: reclined, her forearms along the rests, her chest
// going up and down at HER OWN breath. The device's extra `bp` (0..1: how full her chest is now) is how the Lung, following
// her, shows the same breath from its side; a woman who has broken rhythm (the modes break, panic, terror) breathes against
// it at her own pace instead (audit F5: nothing in here is a pace she is given).
import { SEATS, TAU, c01, face, holdPose, kickEnv, poseOut, recline, restArms, registerPose } from './poses.js';

const BACK = SEATS.deep.back;
const isStrike = (m) => m === 'break' || m === 'panic' || m === 'terror';

// her face says what she feels, with a closed mouth: an expression whose mouth stands open has a closed one in its stead (`shut`
// below asks the same of the crowd's figure)
const CLOSED = new Map([['surprised', 'curious'], ['scared', 'worried'], ['humming', 'uneasy'], ['crying', 'sad'], ['happy', 'content'], ['playful', 'content']]);

registerPose('lung', {
  seat: 'deep', seatH: 0.64, origin: 'seat',
  recline: BACK,
  head: 0.55,
  breath: false,
  shut: true,                                             // (the mask is over her nose and mouth: her face is never held open)
  pose(p, o, C) {
    const h = C.hold, strike = isStrike(h.m);
    recline(p, C.B, o, C.px, BACK, 0.25, 0.9);
    restArms(p, 0.25, 0.1, 1.1);
    // (a tall woman's shoulders are higher over the same rests: her forearms go down to them)
    const tall = C.m ? c01((C.m.s - 0.048) / 0.0133) : 0.4;
    p.elL -= 0.3 * tall; p.elR -= 0.3 * tall;
    p.headX = (p.headX || 0) - 0.1;
    if (strike) {
      // quick and short, out of step with the ring; her head back, her eyes going from one of the others to the next
      const b = Math.sin(C.t * 0.5 * TAU + C.ph);
      p.chestX -= 0.05 * b; p.shLX += 0.012 * b; p.shRX += 0.012 * b;
      p.headX -= 0.25;
      p.headY = (p.headY || 0) + 0.24 * Math.sin(C.t * 0.7 + C.ph);
      o.lids = 1;
    } else {
      const b = (typeof h.bp === 'number' ? c01(h.bp) : 0.5 + 0.5 * Math.sin(C.t * 0.2 * TAU + C.ph)) * 2 - 1;
      p.chestX -= 0.035 * b; p.shLX += 0.01 * b; p.shRX += 0.01 * b;
      if (!(o.lids <= 0.5)) o.lids = 0.5;
      // worn out she lies heavier in the seat; talking, she turns to her neighbour round the ring
      p.headX += 0.1 * C.sa;
      if (C.md.talk) p.headY = (p.headY || 0) + 0.3 * C.side;
    }
    const x = C.s && C.s.expr, shut = Array.isArray(x) ? CLOSED.get(x[0]) : undefined;
    if (shut) face(o, shut, x[1]);
    // the Lung chokes over her: she draws one sharp breath with it, and it goes
    const kk = kickEnv(h, 'stutter', 0.1, 0.2, 1.0);
    if (kk > 0) { p.headX -= 0.2 * kk; p.chestX -= 0.045 * kk; p.elL += 0.12 * kk; p.elR += 0.12 * kk; if (o.lids < 1) o.lids = 1; }
  },
  gallery: [
    { seat: 'deep', hold: { m: 'calm', bp: 0 }, label: 'breath out' },
    { seat: 'deep', hold: { m: 'calm', bp: 1 }, label: 'breath in' },
    { seat: 'deep', hold: { m: 'break', sg: 0.8 }, s: { expr: ['angry', 0.7] }, label: 'breaking rhythm' },
    { seat: 'deep', hold: { m: 'calm', bp: 0.5, kick: 'stutter', ka: 0.2 }, label: 'the lung chokes' },
  ],
  checks(T) {
    const a = T.pose({ k: 'lung', m: 'calm', bp: 0 });
    // the pose itself, on a plain figure: her chest full and empty, and her face when she is afraid
    const at = (hold, expr) => {
      const p = { chestX: 0, headX: 0 }, o = poseOut();
      holdPose({ B: { legLen: 12, thighLen: 6, shinLen: 6, legD: 4 }, s: 0.055, t: 1 }, p, { expr }, Object.assign({ k: 'lung' }, hold), 0.016, o);
      return { p, o };
    };
    const out = at({ m: 'calm', bp: 0 }), full = at({ m: 'calm', bp: 1 }), afraid = at({ m: 'panic', sg: 0.8 }, ['scared', 0.9]).o.expr;
    return [[Math.abs(a.gx - BACK) < 0.02 && a.lie < 0.01, 'lung: she reclines with the throne\'s back, not lying (' + a.gx.toFixed(3) + ')'],
      [Math.abs(out.p.chestX - full.p.chestX - 0.07) < 1e-6, 'lung: her chest rises with her own breath (' + (out.p.chestX - full.p.chestX).toFixed(3) + ')'],
      [!!afraid && afraid[0] === 'worried', 'lung: afraid, her mouth stays closed (' + (afraid && afraid[0]) + ')']];
  },
});
