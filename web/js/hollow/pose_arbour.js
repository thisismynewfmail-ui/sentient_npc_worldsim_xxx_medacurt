// The Mending Arbour's two holds (plan 0.3): 'arbour', the patient lying on the sloped board with her head raised, the hurt
// limb laid a little out where the cage closes round it (hold.lim: 1 left forearm, 2 right forearm, 3 left shin, 4 right
// shin; hold.u: how far it has knit), and 'healer', standing beside her with both hands steadying the splint.
import { TAU, c01, stand, lieBack, breathe, registerPose } from './poses.js';

export const SLOPE = 0.2;                                   // the board's slope (rad): kind_arbour.js draws it with the same

registerPose('arbour', {
  lying: true, head: 0.6, breath: false,
  pose(p, o, C) {
    const h = C.hold, L = h.lim | 0, u = c01(h.u);
    lieBack(p, o);
    if (L === 1) { p.shLZ = -0.2; p.elL = 0.08; } else if (L === 2) { p.shRZ = 0.2; p.elR = 0.08; }
    // the free hand lies on the board, a little bent; it closes when something hurts (the struggle), and pulls once in a while
    const w = Math.sin(C.t * 1.7 + C.ph);
    if (L !== 2) { p.shRZ = 0.14; p.elR = 0.28 + 0.3 * C.sg * (w > 0 ? w : 0); }
    if (L !== 1) { p.shLZ = -0.14; p.elL = 0.22 + 0.3 * C.sg * (w < 0 ? -w : 0); }
    // the breath, slower as the bone heals (written out: a computed number handed to a helper is boxed)
    const b = Math.sin(C.t * (0.3 - 0.1 * u) * TAU + C.ph) * 0.03;
    p.chestX = (p.chestX || 0) - b; p.shLX += 0.3 * b; p.shRX += 0.3 * b;
    // she looks toward the hurt limb, or away from it while it is being set
    if (L) p.headY = (p.headY || 0) + (L === 1 || L === 3 ? 0.3 : -0.3) * (C.sg > 0.3 ? -1 : 1);
    if (o.lids > 0.7) o.lids = 0.7;                         // (the sap: a little drowsy, never asleep)
  },
  group(m, hold, g) { g.rx = SLOPE; g.pivot = 0.06; },
  gallery: [
    { seat: 'board', hold: { m: 'endure', lim: 3, u: 0.4 }, label: 'left shin in the cage' },
    { seat: 'board', hold: { m: 'sag', sg: 0.5, lim: 1, u: 0 }, s: { expr: ['worried', 0.7] }, label: 'left forearm being set' },
    { seat: 'board', hold: { m: 'watch', lim: 0, u: 1 }, label: 'mended' },
  ],
  checks(T) {
    const r = T.pose({ k: 'arbour', m: 'endure', lim: 3, u: 0.4 }), a = T.pose({ k: 'arbour', m: 'sag', sg: 1, lim: 1, u: 0 });
    return [[r.lie > 0.99 && Math.abs(r.gx - SLOPE) < 0.01, 'arbour: she lies on the slope of the board (' + r.lie.toFixed(2) + ', ' + r.gx.toFixed(2) + ' rad)'],
      [a.lie > 0.99, 'arbour: she lies while a forearm is set']];
  },
});

registerPose('healer', {
  head: 0.6,
  pose(p, o, C) {
    stand(p);
    const a = Math.sin(C.t * 0.8 * TAU + C.ph), hide = C.hold.m === 'resist', talk = C.md.talk;
    // both hands at the board's edge by the hurt limb, working in turn (turned toward her shins, or a little toward her
    // forearms); hiding her craft she turns a shoulder and works closer in
    const L = C.hold.lim | 0;
    p.chestY = L > 2 ? -0.5 : L > 0 ? 0.15 : 0; p.headY = (p.headY || 0) + (L > 2 ? -0.25 : 0);
    p.shLX = 0.95 + 0.04 * a; p.shRX = 0.95 - 0.04 * a; p.shLY = -0.18; p.shRY = 0.18; p.shLZ = -0.05; p.shRZ = 0.05;
    p.elL = 0.2 + 0.06 * a; p.elR = 0.2 - 0.06 * a;
    if (hide) { p.chestY += 0.2; p.elL += 0.3; p.elR += 0.3; }
    p.spineX = (p.spineX || 0) - 0.24 - 0.06 * C.sa;
    p.headX = (p.headX || 0) + (talk ? -0.05 : 0.1);
    o.lean = 0.05; o.follow = true;
  },
  gallery: [{ hold: { m: 'work' }, label: 'steadying the splint' }, { hold: { m: 'resist' }, label: 'hiding her craft' }, { hold: { m: 'talk' }, label: 'talking to her patient' }],
  checks(T) {
    const r = T.pose({ k: 'healer', m: 'work' });
    return [[r.lie < 0.01 && Math.abs(r.gx) < 0.01, 'healer: she stands (' + r.lie.toFixed(2) + ', ' + r.gx.toFixed(2) + ')']];
  },
});
