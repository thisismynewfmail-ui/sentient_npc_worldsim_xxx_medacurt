// pose_yoke.js - her pose at the Twin Yoke (docs/hollow-kinds/yoke.md): upright under the bar, feet together, a hand on each
// grip of the jawbone across her shoulders. The machine gives u (hx): 1 her end of the beam down - her knees bend - 0 up;
// car: who carries for both (1 the west end, 2 the east). She who carries bends deeper; the other lets the bar take her.
// The bar comes to her shoulders (kind_yoke.js lays it there every frame), so her hands are solved from the shoulder, in
// her body's own measure: they hold it at every height.
import { c01, stand, flinch, kickEnv, registerPose } from './poses.js';

// the grips from the shoulder joint, in skin pixels (y up, z to her back): kind_yoke.js draws them at the same place
export const GRIP_PX = Object.freeze({ y: 1.0, z: -5.2 });
// how far her shoulders come down over a whole stroke, as a share of her leg's length (kind_yoke.js reads the same numbers for
// a figure whose joints it cannot see): in step with the end of the beam, which travels as far, so the cords stay as long as they are
export const DROP = Object.freeze({ own: 0.068, carry: 0.08, rest: 0.048 });
const LOW = 0.08;                                                          // (deeper than this, at a full stroke, her knees come through the front of a long skirt: a skirt is pushed out for the thigh, not for the knee's own corner)
const UP = 0.05;                                                           // (her knees are never quite locked, but when she refuses)

registerPose('yoke', {
  seat: 'stool', seatH: 0, origin: 'floor',
  pose(p, o, C) {
    const h = C.hold, u = c01(h.u), car = h.car | 0;
    stand(p);
    const carries = car > 0 && car === C.slot + 1, rests = car > 0 && !carries;
    // m: 'defiant' - she stands: knees locked, chin up, elbows in, the bar pushed off her neck, and the beam goes down without
    // her; 'endure' - she hangs her weight on the bar and lets it take her
    const refuses = h.m === 'defiant', hangs = h.m === 'endure';
    const d = Math.min(LOW, (carries ? DROP.carry : rests ? DROP.rest : DROP.own) * u + (hangs ? 0.02 : 0)), b = refuses ? 0 : Math.acos(Math.cos(UP) - d);
    p.hipLX = p.hipRX = b; p.knL = p.knR = -2 * b; p.anL = p.anR = b;
    o.follow = true;
    // the back stays straight over the feet; worn out, or let off her share, she hangs a little on the bar
    const slump = Math.min(0.1, (rests ? 0.07 : 0) + 0.09 * C.sa + (hangs ? 0.09 : 0)) - (refuses ? 0.02 : 0);      // (no more: the bar lies behind her shoulder blades)
    o.lean = -0.07 * b;
    p.spineX -= slump; p.chestX -= slump * 0.5;
    p.chestY = refuses ? 0 : 0.06 * C.sg * Math.sin(C.t * 2.2 + C.ph);
    p.headX = (p.headX || 0) + Math.min(0.24, (rests ? 0.14 : 0) + 0.12 * C.sa + (hangs ? 0.24 : 0));
    if (C.md.talk) p.headX -= 0.08;                                    // (she lifts her face to the far end of the beam)
    if (refuses) p.headX = -0.05;
    // both hands on the grips: the elbow for the distance, then the shoulder turned until the hand is there
    const B = C.B, A = B.upperArm - 1.5, L = B.lowerArm - 1.3, L2 = Math.sqrt(L * L + 0.09);
    const ty = GRIP_PX.y, tz = GRIP_PX.z;
    let q = (ty * ty + tz * tz - A * A - L2 * L2) / (2 * A * L2);
    q = q > 1 ? 1 : q < -1 ? -1 : q;
    const e = Math.acos(q) - Math.atan2(0.3, L);
    const wy = -A - L * Math.cos(e) + 0.3 * Math.sin(e), wz = -L * Math.sin(e) - 0.3 * Math.cos(e);
    let x = Math.atan2(tz, ty) - Math.atan2(wz, wy);
    if (x < -Math.PI) x += 2 * Math.PI; else if (x > Math.PI) x -= 2 * Math.PI;
    p.shLX = p.shRX = x; p.elL = p.elR = e;
    p.shLY = p.shRY = 0; p.shLZ = refuses ? 0.03 : -0.05; p.shRZ = -p.shLZ;
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
  },
  head: 0.85,
  gallery: [
    { seat: null, hold: { m: 'work', u: 0, car: 0 }, label: 'her end up' },
    { seat: null, hold: { m: 'work', u: 1, car: 0 }, label: 'her end down' },
    { seat: null, hold: { m: 'work', u: 1, car: 1 }, label: 'carrying for both' },
    { seat: null, hold: { m: 'endure', sa: 0.8, u: 0.6, car: 2 }, label: 'carried by the other' },
    { seat: null, hold: { m: 'endure', sa: 0.4, u: 0.3, car: 0 }, label: 'resting on the bar' },
    { seat: null, hold: { m: 'defiant', u: 0.8, car: 0 }, s: { expr: ['angry', 0.6] }, label: 'refusing' },
  ],
  checks(T) {
    const a = T.pose({ k: 'yoke', m: 'work', u: 0, car: 0 });
    return [[Math.abs(a.gx) < 0.01 && a.lie < 0.01, 'yoke: she stands upright (' + a.gx.toFixed(3) + ')']];
  },
});
