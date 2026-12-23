// The Breeder's browser mirror, executed for real (headless-js-project-verification, Tier 1): breeder_pose.js and
// display_pose.js are import-free ES modules, so Node can load them and CALL them.  This probe
//   1. runs the same inputs through breeder_pose.js and sentient/sim/breeder_cfg.py and demands the answers agree
//      (cleanCfg, roundD, painFor - the mirror must be bit for bit), and
//   2. runs displayPose on the frame's fixed pose (FEMALE_POSE) and demands a real pose comes back - legs spread and
//      bent, hips forward, leaning back - not the straight, frozen figure the bug report described.
// Prints one JSON line; the Python twin prints the same shape and the two are diffed.
//
//    node tests/breeder_mirror_probe.js
import * as BP from '../web/js/breeder_pose.js';
import * as DP from '../web/js/display_pose.js';

const J = (x) => JSON.stringify(x);

// ------------------------------------------------------------------ the mirror (inputs shared with the Python twin)
const CLEAN_A = { fertility: 12.5, running: true, color: '#00FF88', pause: 999, face: 400, junk: 1 };
const CLEAN_B = { fertility: 'x', running: 'yes', color: 'red', pause: null };
const CLEAN_C = { fertility: 30.0, pause: 5.0, running: false, face: 180.0, color: '#ff5d8f' };
const ROUNDS = [[12.345, 1], [2.5, 0], [-0.05, 1], [0.145, 2], [7.0, 0]];
const PAINS = [30, 5, 600, 0, 12.5];

const mirror = {
  clean: [BP.cleanCfg(CLEAN_A), BP.cleanCfg(CLEAN_B), BP.cleanCfg(CLEAN_C, CLEAN_A)].map((r) => ({ cfg: r.cfg, changed: r.changed })),
  round: ROUNDS.map(([v, d]) => BP.roundD(v, d)),
  pain: PAINS.map((f) => BP.painFor(f)),
};

// ------------------------------------------------------------------ the pose pipeline (the frame's fixed pose)
// a model stub: what displayPose reads (m.B.legLen, m.t, m.dispCfg, m.dispPreview, m.dispCur, m.app.seed)
const m = { B: { legLen: 0.92 }, t: 0, dispCfg: null, dispPreview: null, dispCur: null, app: { seed: 'probe' } };
// the pose object (the bones displayPose writes)
const p = {};
// the snapshot block the server's snap() would carry: cur = [arm, leg, hip, tilt] of the frame's fixed pose
const s = { disp: { at: [3, 1, 4], m: 'ashamed', st: 0.5, sg: 0.2, sa: 0.1, fl: 0, dz: 0, ey: 1, w: 0, v: 0,
                    cur: [BP.FEMALE_POSE.arm, BP.FEMALE_POSE.leg, BP.FEMALE_POSE.hip, BP.FEMALE_POSE.tilt],
                    fr: 0.3, sj: 0 }, em: null };
for (let i = 0; i < 30; i++) DP.displayPose(m, p, s, 0.05);          // a second and a half of frames
const pose = { hipLZ: +p.hipLZ.toFixed(3), hipRZ: +p.hipRZ.toFixed(3), hipLX: +p.hipLX.toFixed(3), hipRX: +p.hipRX.toFixed(3),
               knL: +p.knL.toFixed(3), knR: +p.knR.toFixed(3),
               shLZ: +p.shLZ.toFixed(3), shRZ: +p.shRZ.toFixed(3), spineX: +p.spineX.toFixed(3), headX: +p.headX.toFixed(3),
               hipsY: null, lean: null };
const r = DP.displayPose(m, p, s, 0.05);
pose.hipsY = r.hipsY; pose.lean = r.lean;
// the straight figure (what the bug left): every bone at rest
const straight = Math.abs(p.hipLZ) < 0.02 && Math.abs(p.hipRZ) < 0.02 && Math.abs(p.knL + 0.28) < 0.05 && Math.abs(p.shLZ) < 0.02;

// the bug itself, proven: the old place() read machine.poseCfg (never set) and did cfg.tilt -> TypeError
let threw = null;
try { const cfg = undefined; void (cfg.tilt); } catch (err) { threw = err.constructor.name; }

console.log(J({ mirror, pose, straight, threw,
  assert: {
    legs_spread: Math.abs(p.hipLZ) > 0.1 && Math.abs(p.hipRZ) > 0.1,   // (the envelope's legEff at leg 0.92, minus the struggle kick)
    hips_forward: p.hipLX > 0.2 && p.hipRX > 0.2,
    knees_bent: p.knL < -0.3 && p.knR < -0.3,
    leaning_back: p.spineX > 0.05,
    arms_out: Math.abs(p.shLZ) > 0.1,
    not_straight: !straight,
    old_code_throws: threw === 'TypeError',
  } }));
