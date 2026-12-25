// pose_bellows.js - her body in the Ichor Bellows (kind_bellows.js, dev_bellows.py): on her back on the open bed, legs
// together over the bolster, arms a little out from her sides, each forearm in its sleeve. Awake she looks up at the flasks.
// The sleeves press; her arms give to the press by a finger's breadth (hold.pr, hold.wp: the wave's phase, from KIND.hx).
import { lieBack, gaze, c01, flinch, kickEnv, registerPose } from './poses.js';

export const BED = Object.freeze({ y: 0.62, z: -0.126 });       // the bed's top and her hips' place (= the server's body_at)

registerPose('bellows', {
  seat: 'bed', seatH: BED.y, origin: 'seat', lying: true, head: 0.6,
  pose(p, o, C) {
    const h = C.hold, sg = C.sg, pr = c01(h.pr), wp = Number.isFinite(h.wp) ? h.wp : C.t * 1.57 + C.ph;
    lieBack(p, o);
    p.hipLX = 0.25; p.hipRX = 0.25; p.knL = -0.45; p.knR = -0.45; p.hipLZ = 0.01; p.hipRZ = -0.01;       // over the bolster, together
    // the press climbs one arm, then the other: each lifts a little as its sleeve fills
    const a = 0.018 * pr * Math.sin(wp), b = 0.018 * pr * Math.sin(wp - 1.571);
    const pull = 0.055 * sg * Math.sin(C.t * 2.6 + C.ph), pull2 = 0.055 * sg * Math.sin(C.t * 2.1 + C.ph + 2.0);
    p.shLX = 0.05 + a + 0.06 * sg; p.shRX = 0.05 + b + 0.06 * sg;
    // room for a sleeve between arm and side: the broader her hips stand past her shoulders, the further out her arms lie
    const B = C.B, wide = B ? c01((B.hipsW / 2 + B.armW - B.chestW / 2 - 2.1) * 0.6) : 0, out = 0.45 + 0.17 * wide;
    p.shLZ = -out + pull; p.shRZ = out + pull2;
    p.elL = 0.1 + a + 0.1 * sg; p.elR = 0.1 + b + 0.1 * sg;
    p.chestY = 0.08 * sg * Math.sin(C.t * 2.6 + C.ph);
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7)); flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    o.headLying = true;
    if (C.md.talk) p.headY = (p.headY || 0) + 0.45 * C.side;     // toward the next bed
    gaze(o, 0, 0.6);
  },
  gallery: [
    { seat: 'bed', hold: { m: 'watch', pr: 1, wp: 0 }, label: 'watching the flasks' },
    { seat: 'bed', hold: { m: 'drift', pr: 1, wp: 1.6 }, label: 'drifting' },
    { seat: 'bed', hold: { m: 'struggle', sg: 1, pr: 1, wp: 3 }, s: { expr: ['angry', 0.7] }, label: 'arms held stiff' },
  ],
  checks(T) {
    const r = T.pose({ k: 'bellows', m: 'watch', pr: 1, wp: 0 });
    return [[r.lie > 0.95, 'bellows: she lies on her back (' + r.lie.toFixed(2) + ')'], [Math.abs(r.gz) < 0.02, 'bellows: not turned on her side (' + r.gz.toFixed(3) + ')']];
  },
});
