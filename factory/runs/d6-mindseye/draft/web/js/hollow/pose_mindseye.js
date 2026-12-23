// pose_mindseye.js - her pose at the Mind's-Eye Lathe (CLIENT 5.3): leaned back in the tall chair, forearms along its rests in the
// soft cuffs, her eyes travelling over the slab as the lines come. With the slab dimmed (the mode `rest`, or dozing) they half close.
import { recline, restArms, gaze, flinch, kickEnv, registerPose } from './poses.js';

export const RECLINE = 0.52;                        // how far the chair leans her back (about her hips)

registerPose('mindseye', {
  head: 0.5, recline: RECLINE, seat: 'couch', origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, m = C.m && h ? h.m : '';
    recline(p, C.B, o, C.px, 0.52, 0.2, 0.75);
    restArms(p, -0.35, 0.06, 1.28);                 // (the rests' height, her back leaned 0.52: level forearms on them)
    // her eyes follow the drawing's point; her head only a little after them (its rests are whiskers: they turn with her)
    const g = gaze(o, 0, 0.25), t = C.t, ph = C.ph;
    g[0] = 0.12 * Math.sin(t * 0.9 + ph);
    g[1] = 0.22 + 0.06 * Math.sin(t * 0.53 + ph * 1.7);
    p.headX = (p.headX || 0) - 0.2;                 // (leaned back, she looks down her own length at the slab)
    p.headY = (p.headY || 0) + 0.03 * Math.sin(t * 0.9 + ph - 0.5);
    if (m === 'doze' || h.wh === 0) { if (!(o.lids < 0.3)) o.lids = 0.3; } else if (!(o.lids < 0.85)) o.lids = 0.85;
    // struggling: the forearms press against the cuffs, never out of them
    const w = Math.sin(t * 2.1 + ph);
    p.shLX += 0.05 * C.sg * w; p.shRX -= 0.05 * C.sg * w; p.chestY = 0.08 * C.sg * w;
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
  },
  checks(T) {
    const r = T.pose({ k: 'mindseye', m: 'design', wh: 1 });
    return [[Math.abs(Math.abs(r.gx) - RECLINE) < 0.02 && r.lie < 0.01, 'mindseye: leaned back by the chair\'s ' + RECLINE + ', seated, not lying (' + r.gx.toFixed(3) + ')']];
  },
  gallery: [{ seat: 'couch', hold: { k: 'mindseye', m: 'design', wh: 1 }, label: 'drawing' }, { seat: 'couch', hold: { k: 'mindseye', m: 'flaw', wh: 1, fl: 1 }, label: 'a false line' },
    { seat: 'couch', hold: { k: 'mindseye', m: 'doze', wh: 1 }, label: 'the slab dimmed' }],
});
