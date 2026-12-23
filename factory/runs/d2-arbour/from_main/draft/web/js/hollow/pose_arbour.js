// DRAFT, never run (first builder, 09:52 UTC): client_arch.md 5.3's two cases with runs/devkit/06_look.md 1.2's corrections applied.
// To check with: check_pose.py <this> --repo <W> [--name healer] --hx '{"lim":[0,1,2,3,4],"u":[0,1]}'
// Corrections made: o.lean > 0 leans her BACK in the code, so the healer's .12 "into the work" is written -0.12; both poses call breathe() or
// move the arms themselves, so breath: false for the patient. NOT resolved: the healer's hands are plain joint angles; the demo's reach() should lay them on the board's edge.
import { c01, TAU, stand, lieBack, breathe, registerPose } from './poses.js';

registerPose('arbour', {
  lying: true, breath: false, head: 0.6,
  pose(p, o, C) {
    const L = C.hold.lim | 0;                                  // 1 L forearm, 2 R forearm, 3 L shin, 4 R shin (0: nobody is being mended)
    lieBack(p, o);
    if (L === 1) { p.shLZ = -0.18; p.elL = 0.08; }
    if (L === 2) { p.shRZ = 0.18; p.elR = 0.08; }
    if (L !== 2) { p.shRZ = 0.25; p.elR = 0.35; }              // her free hand at the board's edge
    breathe(p, C.t, C.ph, 0.45 - 0.2 * c01(C.hold.u), 0.03);
    p.headY = (p.headY || 0) + (L === 0 ? 0 : (L === 1 || L === 3 ? 0.35 : -0.35));   // she looks at the limb (the design turned her head at L 0 too)
    o.lids = Math.min(o.lids, 0.5);
  },
  gallery: [{ hold: { m: 'endure', lim: 3, u: 0.2 }, label: 'a shin being set' }, { hold: { m: 'calm', lim: 1, u: 0.8 }, label: 'a forearm nearly knit' }],
});

registerPose('healer', {
  head: 0.8,
  pose(p, o, C) {
    stand(p);
    const a = Math.sin(C.t * 0.8 * TAU + C.ph);
    p.shLX = 0.95 + 0.04 * a; p.shRX = 0.95 - 0.04 * a; p.elL = 1.15 + 0.06 * a; p.elR = 1.15 - 0.06 * a;
    p.shLY = -0.18; p.shRY = 0.18; p.shLZ = -0.05; p.shRZ = 0.05;
    p.headX = (p.headX || 0) + 0.45;
    o.lean = -0.12; o.follow = true;
  },
  gallery: [{ hold: { m: 'work' }, label: 'the healer at the board' }],
});
