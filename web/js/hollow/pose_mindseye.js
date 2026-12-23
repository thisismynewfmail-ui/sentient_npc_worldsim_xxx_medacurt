// pose_mindseye.js - her pose at the Mind's-Eye Lathe (CLIENT 5.3): leaned back in the tall chair, forearms on its two rests in the
// soft cuffs, her soles on the foot ribs, her eyes travelling over the slab as the lines come. Whatever her height, her arms and
// legs are worked out from the same places the model draws (REST, FOOT). When nothing is asked of her (hold.rs: the slab is
// dimmed, she is worn, the drawing done) her lids and shoulders sink; a panic or a struggle is never made to look like rest.
import { recline, gaze, flinch, kickEnv, holdPose, holdGroupMath, registerPose } from './poses.js';

export const RECLINE = 0.52;                        // how far the chair leans her back (about her hips)
// metres from the seat's surface (y up, z toward her back, x to her right), read by kind_mindseye.js too: her elbows' height over
// the rests and how far out a wrist lies; the middle of her soles on the foot ribs
export const REST = Object.freeze({ y: 0.375, x: 0.4 }), FOOT = Object.freeze({ y: -0.1, z: -0.49 });
const FIGHT = { struggle: 1, panic: 1, terror: 1, claustro: 1, resist: 1 };

registerPose('mindseye', {
  head: 0.5, recline: RECLINE, seat: 'couch', origin: 'seat',
  pose(p, o, C) {
    const h = C.hold, m = C.m && h ? h.m : '', B = C.B, S = C.S, t = C.t, ph = C.ph, sg = C.sg;
    const rest = h.rs === 1 && !FIGHT[m] ? 1 : 0;
    recline(p, B, o, C.px, 0.52, 0.2, 0.75);
    // her legs: from the hips to the foot ribs, the knee where her own two bones put it
    const hy = o.hipsY, fy = hy - FOOT.y / S, fz = -FOOT.z / S, d = Math.min(Math.sqrt(fy * fy + fz * fz), (B.thighLen + B.shinLen) * 0.995);
    const down = Math.atan2(fy, fz), kn = Math.acos(Math.max(-1, Math.min(1, (d * d + B.thighLen * B.thighLen - B.shinLen * B.shinLen) / (2 * d * B.thighLen))));
    const th = kn - down, sh = Math.asin(Math.max(-1, Math.min(1, (hy + B.thighLen * Math.sin(th) - FOOT.y / S) / B.shinLen)));
    p.hipLX = p.hipRX = Math.PI / 2 - 0.52 + th; p.knL = p.knR = -(th + sh);
    // her arms: the elbow on the rest's height, the upper arm leaning forward as much as her own length asks, the forearm level
    const top = hy + (B.hipsH + B.waistH + B.chestH - 1.5) * 0.8678, up = B.upperArm - 1.5, xs = (B.chestW + B.armW) / 2;      // (0.8678: the cosine of her lean)
    const out = Math.max(0.04, Math.min(0.34, (REST.x - 0.05) / S / up - xs / up));
    const a = Math.acos(Math.max(-1, Math.min(1, (top - REST.y / S) / (up * Math.cos(out)))));
    const w = sg * Math.sin(t * 2.1 + ph), low = rest * 0.05;                       // struggling: the forearms press against the cuffs, never out of them
    const yaw = Math.max(-0.1, Math.min(0.4, (REST.x / S - xs - up * Math.sin(out)) / B.lowerArm)), x = a - 0.52;
    // (the elbow's bend that lays a forearm level, with her lean, the arm's spread and its turn: sin e * P + cos e * Q = 0)
    const P = 0.8678 * (Math.sin(yaw) * Math.sin(out) + Math.cos(out) * Math.cos(yaw) * Math.sin(x)) + 0.4969 * Math.cos(yaw) * Math.cos(x);
    const e = Math.atan2(0.8678 * Math.cos(out) * Math.cos(x) - 0.4969 * Math.sin(x), P);
    p.shLX = x + 0.035 * w; p.shRX = x - 0.035 * w; p.elL = e - 0.03 * w; p.elR = e + 0.03 * w;
    p.shLZ = -out; p.shRZ = out; p.chestY = 0.05 * w;
    p.shLY = yaw; p.shRY = -yaw;
    // her eyes follow the drawing's point; her head only a little after them (its rests are whiskers: they turn with her)
    const g = gaze(o, 0, 0.25);
    g[0] = 0.12 * Math.sin(t * 0.9 + ph);
    g[1] = 0.22 + 0.06 * Math.sin(t * 0.53 + ph * 1.7) - 0.12 * rest;
    p.headX = (p.headX || 0) - 0.2 + 0.1 * rest;    // (leaned back, she looks down her own length at the slab)
    p.headY = (p.headY || 0) + 0.03 * Math.sin(t * 0.9 + ph - 0.5);
    p.chestX = (p.chestX || 0) - low;
    if (m === 'doze' || rest) { if (!(o.lids < 0.4)) o.lids = 0.4; } else if (!FIGHT[m] && !(o.lids < 0.85)) o.lids = 0.85;
    flinch(p, kickEnv(h, 'start', 0.06, 0.15, 0.7));
    flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
  },
  checks(T) {
    const r = T.pose({ k: 'mindseye', m: 'design', wh: 1 }), out = [];
    out.push([Math.abs(Math.abs(r.gx) - RECLINE) < 0.02 && r.lie < 0.01, 'mindseye: leaned back by the chair\'s ' + RECLINE + ', seated, not lying (' + r.gx.toFixed(3) + ')']);
    // three women (her measures in the model's own units; s: metres a unit): where her elbow, wrist and sole come to be, from the joints alone
    let elbow = 0, wrist = 0, sole = 0, wide = 0;
    for (const s of [0.046875, 0.0521875, 0.06]) for (const mode of ['design', 'endure', 'sag']) for (const rs of [0, 1]) {
      const B = { legD: 4.05, legLen: 12, thighLen: 6, shinLen: 6, hipsH: 4, waistH: 2, chestH: 6, chestW: 7.55, armW: 3, armD: 4, upperArm: 6, lowerArm: 6 };
      const m = { B, s, t: 1.3, app: { seed: 7 } }, hold = { k: 'mindseye', m: mode, wh: 1, rs, sg: 0, sa: 0 }, p = {}, o = holdPose(m, p, s, hold, 1 / 30), G = holdGroupMath(m, hold);
      // (a joint's child, len units down it, turned as person.js turns it: about its own y, x, then z, then with her lean about x)
      const turn = (v, x, y, z) => { let [i, j, k] = v; [i, k] = [i * Math.cos(y) + k * Math.sin(y), k * Math.cos(y) - i * Math.sin(y)]; [j, k] = [j * Math.cos(x) - k * Math.sin(x), j * Math.sin(x) + k * Math.cos(x)];
        return [i * Math.cos(z) - j * Math.sin(z), i * Math.sin(z) + j * Math.cos(z), k]; };
      const at = (P, v) => { const q = turn(v, G.rx, 0, 0); return P.map((n, i) => n + q[i] * s); }, hip = [0, o.hipsY * s, 0], sho = at(hip, [(B.chestW + B.armW) / 2, 10.5, 0]);
      const e = at(sho, turn([0, -4.5, 0], p.shRX, p.shRY, p.shRZ)), w = at(e, turn([0, -6 * Math.cos(p.elR), -6 * Math.sin(p.elR)], p.shRX, p.shRY, p.shRZ));
      const k = at(hip, turn([0, -6, 0], p.hipRX, 0, 0)), an = at(k, turn([0, -6, 0], p.hipRX + p.knR, 0, 0));
      elbow = Math.max(elbow, Math.abs(e[1] - REST.y)); wrist = Math.max(wrist, Math.abs(w[1] - e[1])); wide = Math.max(wide, Math.abs(w[0] - REST.x));
      sole = Math.max(sole, Math.hypot(an[1] - FOOT.y, an[2] - FOOT.z));
    }
    out.push([elbow < 0.035, 'mindseye: at 1.50, 1.67 and 1.92 m her elbow comes to the rest within ' + (elbow * 100).toFixed(1) + ' cm']);
    out.push([wrist < 0.04 && wide < 0.05, 'mindseye: her forearm lies level along the rest (' + (wrist * 100).toFixed(1) + ' cm between elbow and wrist), the wrist ' + (wide * 100).toFixed(1) + ' cm from the cuff\'s middle']);
    out.push([sole < 0.02, 'mindseye: her soles stand on the foot ribs within ' + (sole * 100).toFixed(1) + ' cm']);
    const lids = (h) => { const m = { B: { legD: 4, legLen: 12, thighLen: 6, shinLen: 6, hipsH: 4, waistH: 2, chestH: 6, chestW: 7.5, armW: 3, armD: 4, upperArm: 6, lowerArm: 6 }, s: 0.052, t: 1, app: { seed: 7 } }; return holdPose(m, {}, 0.052, Object.assign({ k: 'mindseye' }, h), 1 / 30).lids; };
    out.push([lids({ m: 'design', rs: 1 }) <= 0.4 && lids({ m: 'design', rs: 0 }) > 0.8 && lids({ m: 'panic', rs: 1 }) > 0.9 && lids({ m: 'design', rs: 0, wh: 0 }) > 0.8,
      'mindseye: her lids sink when nothing is asked of her, never in a panic, and not because the whiskers are lifted']);
    return out;
  },
  gallery: [{ seat: 'couch', hold: { k: 'mindseye', m: 'work', wh: 1, rs: 0 }, label: 'drawing' }, { seat: 'couch', hold: { k: 'mindseye', m: 'defiant', wh: 1, fl: 1, rs: 0 }, label: 'a false line' },
    { seat: 'couch', hold: { k: 'mindseye', m: 'sag', wh: 1, sa: 0.5, rs: 0 }, label: 'strained' }, { seat: 'couch', hold: { k: 'mindseye', m: 'endure', wh: 1, rs: 1 }, label: 'the slab dimmed, whiskers down' },
    { seat: 'couch', hold: { k: 'mindseye', m: 'struggle', sg: 0.6, wh: 1, rs: 0 }, label: 'struggling' }, { seat: 'couch', hold: { k: 'mindseye', m: 'despair', sa: 1, wh: 1, rs: 0 }, label: 'despair' }],
});
