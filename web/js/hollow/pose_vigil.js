// pose_vigil.js - her pose in the Vigil Lantern: standing in the glass, her arms at her sides under the
// net of filaments; when her light is out or somebody lowers it the perch comes up behind her and she half sits on it, her feet still on the floor.
//
// What the kind gives this pose each frame (KIND.hx, hold extras; every one of them may be missing):
//   perch  0..1  how far the perch is down and taking her weight (eased by the kind)
//   gz     [x,y] her eyes slid deliberately aside: her sign to someone the hive must not find (st.gd +1, her right, comes as a
//                negative x: the picture's left)
//   ip     0..1  a flare of hope going through her
//   duck   0..1  she is averting: eyes down and shut, her head turned from what she will not see
//   away   -1..1 which way her head turns then
import { c01, stand, arms, flinch, kickEnv, registerPose } from './poses.js';

// THE PLACE, her frame, metres (x to her right, y up from the floor she stands on, z to her back: she faces -z).
// The kind lays its perch under her hips wherever they are.
export const PERCH = Object.freeze({ back: 0.05, drop: 0.05, shin: 0.04 });      // perched: her hips go this far back, and down
                                                                                 // by this share of her leg; her shins' slope
const TAU = Math.PI * 2;
const has = (m, a, b, c) => m === a || m === b || m === c;

registerPose('vigil', {
  origin: 'floor',                                              // (for the people gallery only)
  pose(p, o, C) {
    const h = C.hold, B = C.B, t = C.t, ph = C.ph, m = C.m === null ? '' : h.m, k = c01(h.perch), ip = c01(h.ip), dk = c01(h.duck);
    const calm = 1 - C.sg;
    // 1. the body. Standing, her weight goes from foot to foot, slowly; on the perch her hips come down and back (group
    //    below carries the step back) and her own two legs are solved, so that her soles stay on the floor at any height
    stand(p);
    const T = B.thighLen, L = B.shinLen, sh = PERCH.shin * k, y = B.legLen * (1 - PERCH.drop * k);
    let q = (y - L * Math.cos(sh)) / T;
    q = q > 1 ? 1 : q < 0.3 ? 0.3 : q;
    const a = Math.acos(q) * (k > 0.001 ? 1 : 0);
    p.hipLX = a; p.hipRX = a; p.knL = -(a + sh) - 0.02; p.knR = -(a + sh) - 0.02; p.anL = sh * 0.6; p.anR = sh * 0.6;
    o.hipsY = y;
    const w = Math.sin(t * 0.08 * TAU + ph);
    p.pelvisZ = 0.03 * w * (1 - k); p.spineZ = -0.02 * w * (1 - k);
    // 2. the arms hang; a struggle draws the arms up under the net, now one, now the other, and turns her
    // (a tall broad build's elbows would reach the glass: hers come in and a little forward, her forearms across her front)
    const wide = c01((B.chestW / 2 + B.armW - 6.4) / 2.6);
    arms(p, -0.05 - 0.04 * wide, 0.1 + 0.28 * wide);
    p.shLX += 0.1 * wide; p.shRX += 0.1 * wide; p.shLY = -0.3 * wide; p.shRY = 0.3 * wide;
    const wl = Math.sin(t * 2.1 + ph), wr = Math.sin(t * 1.8 + ph + 2.2), gl = wl > 0 ? wl * C.sg : 0, gr = wr > 0 ? wr * C.sg : 0;
    p.shLX += 0.1 * gl; p.elL += 0.3 * gl; p.shRX += 0.1 * gr; p.elR += 0.3 * gr;
    p.shLY -= 0.5 * gl; p.shRY += 0.5 * gr;                                      // (across her front: the glass is close on both sides)
    p.chestY = 0.05 * C.sg * Math.sin(t * 1.9 + ph);
    // 3. what she does with herself. Worn out she sinks forward a little; hope straightens her and brings her to the glass
    p.spineX = (p.spineX || 0) - 0.05 * C.sa * (1 - 0.6 * k); p.chestX = (p.chestX || 0) - 0.04 * C.sa;
    const near = has(m, 'engaged', 'plead', 'call') || m === 'talk' ? 1 : 0;
    o.lean = -0.03 * near * (1 - k) - 0.015 * ip;                                  // (forward: toward whoever is there)
    p.headX = (p.headX || 0) - 0.12 * ip + 0.3 * dk;
    // (the glass stands a hand's breadth behind her head and before her brow: neither fear nor grief throws her into it)
    const back = p.spineX + p.chestX;
    if (back > 0.1) { p.spineX *= 0.1 / back; p.chestX *= 0.1 / back; } else if (back < -0.34) { p.spineX *= -0.34 / back; p.chestX *= -0.34 / back; }
    // 4. keeping watch her head goes round slowly, wider than the mode's own turn; averting it turns away and stays there
    if (m === 'watch') p.headY = (p.headY || 0) + 0.22 * calm * Math.sin(t * 0.13 * TAU + ph);
    const aw = h.away;
    p.headY = (p.headY || 0) + 0.34 * dk * (aw > 0 ? 1 : aw < 0 ? -1 : C.side);
    // 5. her eyes: narrowed against her own light; shut when she will not see
    if (o.lids > 0.6) o.lids = 0.6;
    if (dk > 0.5 || m === 'silence' || m === 'shield') { if (o.lids > 0.1) o.lids = 0.1; o.noBlink = true; }
    if (Array.isArray(h.gz) && (h.gz[0] || h.gz[1]) && dk < 0.5) { o.gaze = h.gz; if (o.lids > 0) o.lids = 0.75; }
    // 6. what happens round her
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
    flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
    if (C.md.talk) p.headY = (p.headY || 0) + 0.12 * C.side;
    o.follow = k < 0.02; o.look = dk < 0.5;
  },
  // on the perch her hips stand PERCH.back behind where she stood (eased by holdTurn); her feet hardly move
  group(m, hold, out) { out.oz = PERCH.back * c01(hold && hold.perch) - 0.02; },
  head: 0.5,
  gallery: [
    { hold: { m: 'watch' }, label: 'watch' },
    { hold: { m: 'engaged', ip: 1 }, s: { expr: ['curious', 0.6] }, label: 'a flare of hope: she comes to the glass' },
    { hold: { m: 'silence', duck: 1, away: 1 }, s: { expr: ['uneasy', 0.6] }, label: 'she looks away' },
    { hold: { m: 'defiant', gz: [-0.8, 0] }, label: 'her eyes slide aside, to her right: that way' },
    { hold: { m: 'doze', perch: 1, sa: 0.5 }, label: 'asleep on the perch' },
    { hold: { m: 'watch', perch: 1, sa: 0.4 }, label: 'watching from the perch' },
    { hold: { m: 'struggle', sg: 1 }, s: { expr: ['scared', 0.7] }, label: 'pulling at the net' },
  ],
  checks(T) {
    const out = [], r = T.pose({ k: 'vigil', m: 'watch' });
    out.push([Math.abs(r.gx) < 0.01 && Math.abs(r.gz) < 0.01 && r.lie < 0.01, 'vigil: she stands upright, not leaned, not lying (' + r.gx.toFixed(3) + ', ' + r.gz.toFixed(3) + ')']);
    return out;
  },
});
