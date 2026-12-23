// pose_carousel.js - her pose on the Grading Carousel (CLIENT 5.3): standing upright against the ribbed plate behind her,
// feet together, the arms at her sides a little out, a bracelet of chitin round each sleeve at the wrist. She stands so at
// every station; what changes is what she attends to. The instruments come to her, and none of them moves her.
//   hx (kind_carousel.js): at_st 0 nothing at work, else the station working on her + 1 (never read `st`: the server's own number
//   in the same hold is the place on the wheel, 0..5, whether an arm is out or not); loose 1 while her bracelets hang open:
//   1 the plate weighs her, 2 the lancets at her fingertips, 3 horn and grip, 4 the startle bell, 5 the pane, 6 the bander
import { TAU, stand, arms, breathe, breathHz, gaze, flinch, kickEnv, registerPose } from './poses.js';

// how far her arms hang from her sides (rad), and the bend of the elbow: the model puts the empty cuffs by the same numbers
export const ARM_OUT = 0.16, ELBOW = 0.1;

// (a function of its own: the pose stays small enough for the engine to keep its numbers unboxed)
function started(p, h) {
  flinch(p, kickEnv(h, 'start', 0.06, 0.18, 0.9));
  flinch(p, kickEnv(h, 'jolt', 0.05, 0.1, 0.5));
  flinch(p, kickEnv(h, 'scream', 0.1, 0.2, 1.1));
}

// let go: she draws her hands in before her and rubs one wrist with the other
function free(p, C) {
  const a = Math.sin(C.t * 3.1 + C.ph) * (1 - 0.6 * C.sa);
  p.elL = 1.5 + 0.05 * a; p.elR = 1.42 - 0.05 * a;
  p.shLZ = 0.1; p.shRZ = -0.1; p.shLX = 0.16; p.shRX = 0.2; p.shLY = -0.42; p.shRY = 0.42;
}

const DEF = {
  seat: 'floor', origin: 'floor',
  pose(p, o, C) {
    const h = C.hold, st = typeof h.at_st === 'number' ? h.at_st | 0 : 0, live = 1 - 0.7 * C.sa;
    stand(p);
    arms(p, ARM_OUT, ELBOW);
    o.follow = true;                                          // (her skirt and hair hang as on anyone standing)
    // the plate leans back two degrees, and she with it; worn out, she lets it carry her and her head comes forward
    p.spineX = (p.spineX || 0) + 0.03 - 0.05 * C.sa;
    p.chestX = (p.chestX || 0) - 0.05 * C.sa;
    p.headX = (p.headX || 0) + 0.07 * C.sa;
    // pulling at the bracelets: the shoulders turn, the arms draw in and up as far as a bracelet lets them, by turns
    if (h.loose) free(p, C);
    else if (C.sg > 0) {
      const a = Math.sin(C.t * 2.3 + C.ph), b = Math.sin(C.t * 1.7 + C.ph + 1.1);
      p.chestY += 0.12 * C.sg * a;
      p.elL += 0.22 * C.sg * (a > 0 ? a : 0); p.elR += 0.22 * C.sg * (a < 0 ? -a : 0);
      p.shLX += 0.08 * C.sg * b; p.shRX -= 0.08 * C.sg * b;
    }
    if (st === 3) breathe(p, C.t, C.ph, 0.3, 0.045);           // (the horn: long breaths, at the pace it asks)
    else breathe(p, C.t, C.ph, breathHz(h.m), 0.018);
    if (st === 1) p.headX = (p.headX || 0) - 0.05 * live;      // (she looks up at the arm over her)
    else if (st === 2) { p.headY = (p.headY || 0) - 0.3 * live; p.headX = (p.headX || 0) + 0.16 * live; gaze(o, 0.5, -0.4); }        // (at the five threads)
    else if (st === 4) gaze(o, Math.sin(C.t * 0.5 * TAU) > 0 ? 0.45 : -0.45, 0);    // (something swings behind her: her eyes go with the sound)
    else if (st === 5) { p.headY = (p.headY || 0) + 0.45 * live; p.headX = (p.headX || 0) + 0.04; gaze(o, -0.4, 0); }                // (at the pane on her left)
    else if (st === 6) { p.headY = (p.headY || 0) - 0.26 * live; p.headX = (p.headX || 0) + 0.2 * live; gaze(o, 0.45, -0.5); }      // (at the band)
    // the bell, and what else sounds in the hall: a start, and it passes
    if (h.kick) started(p, h);
    if (C.md.talk) p.headY = (p.headY || 0) + 0.32 * C.side;   // (over the rail, to whoever stands beside her)
  },
  head: 0.85,
  gallery: [
    { seat: 'floor', hold: { m: 'endure', at_st: 0 }, label: 'on the plate' },
    { seat: 'floor', hold: { m: 'watch', at_st: 2 }, label: 'lancets' },
    { seat: 'floor', hold: { m: 'endure', at_st: 3 }, label: 'horn and grip' },
    { seat: 'floor', hold: { m: 'panic', sg: 1, at_st: 4 }, s: { expr: ['scared', 0.7] }, label: 'the bell' },
    { seat: 'floor', hold: { m: 'watch', at_st: 5 }, label: 'the pane' },
    { seat: 'floor', hold: { m: 'despair', sa: 1, at_st: 6 }, label: 'banded, worn out' },
    { seat: 'floor', hold: { m: 'endure', at_st: 0, loose: 1 }, label: 'let go' },
  ],
  checks(T) {
    const out = [];
    for (const at_st of [0, 3, 5]) {
      const r = T.pose({ k: 'carousel', m: 'endure', at_st });
      out.push([Math.abs(r.gx) < 0.02 && Math.abs(r.gz) < 0.02 && r.lie < 0.01, 'carousel: she stands upright at station ' + at_st + ' (' + r.gx.toFixed(3) + ')']);
    }
    // the hold as the game composes it: the server's st (0..5, the place) beside the client's at_st
    for (let i = 0; i < 6; i++) {
      const head = (h) => { const p = {}, o = {}; DEF.pose(p, o, { hold: Object.assign({ m: 'endure' }, h), t: 1.3, ph: 0.4, sa: 0, sg: 0, side: 1, md: {} }); return [p.headX || 0, p.headY || 0, o.gx || 0]; };
      const is = (a, b) => a.every((x, j) => Math.abs(x - b[j]) < 1e-6);
      out.push([is(head({ st: i, at_st: i + 1 }), head({ at_st: i + 1 })) && is(head({ st: i }), head({})), 'carousel: at place ' + i + ' she attends to what works on her, and to nothing while no arm is out']);
    }
    return out;
  },
};
registerPose('carousel', DEF);
