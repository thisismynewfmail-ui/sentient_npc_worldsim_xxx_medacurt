// FIRST DRAFT SKELETON, NEVER LOADED OR RENDERED: the frame, the numbers and the motion; the geometry lists are a recipe to fill.
// Frame (devices.js _place): anchor cell's floor centre, drum along local z, climbers at +x facing -x (yaw +PI/2), stall i at z = -6 + i.
import * as BM from './biomech.js';
import { STAIR } from './pose_stepmill.js';

const TAU = Math.PI * 2;
export const DRUM = Object.freeze({ X: -0.35, Y: 0.05, R: 1.28, CORE: 1.08, N: STAIR.PADDLES, TEETH: 42, PINION: 12, BEVEL: [12, 10] });
const SEATS = [0, 1, 2, 3, 4, 5].map((i) => [0.71, 0.77, -6 + i, Math.PI / 2]);      // = Stepmill.body_at (1.0 - 0.29 forward, 0.77 up): CHECK N-5b
const fin = (v, d = 0) => (Number.isFinite(v) ? v : d);

export const KIND = {
  at: null, origin: [0.71, 0.77, -3.5], low: -1.4, seats: SEATS,
  crown: { at: [0.45, 2.95, -3.5], follow: 'z', n: 1, spread: 0, slack: 1.12, solids: false },
  beacons: [[0.2, 1.0, -3.5, 1.5, 'glow']], pick: [[-1.8, 0, -7, 1.3, 3.8, 0.5]],
  view: [1.6, 11, 0.32, 0.9, -2.2], detail: [0.4, 1.5, -2.5, 2.6, 0.9, 0.15], demo: { st: { w: 0.9, n: 4, stall: 4 }, st2: { w: 0.35, n: 4, stall: 5 }, occ: 4 },
  standin: { on: 'walk', off: 'sag', mix: [['resist', 0.1], ['slump', 0.15]], crowned: true }, palette: '#a8ffc0',
  service: { unjam: ['lever', [-0.9, 1.2, -6.8], 'wedge'], restart: ['tap', [0.4, 1.3, -6.7]], repair: ['thread', [0.5, 1.4, -6.6]], service: ['tap', [0.6, 1.0, -6.6]] },
  // parts(q): static = spine (spineColumn, y 3.2 at z -0.5 -> 3.6 at z -7, rootFlare at both ends), seven ribBand partitions at z -6.5 + k (keel, webbing in
  // the upper third), back cowl (carapace over x -1.75, y 0..1.35), rail (longBone at y 1.87, x 0.29), boneKnot with the gear train at z -6.8, glow seams.
  // moving = one lathe+plates drum segment (0.96 long, 42 paddles) x 6, end ring 42 teeth, pinion, bevel pair, shaft piece, wedge: one draw a material with
  // bmat SKIN (attribute aK = piece index, dv.uBones): 0-5 segments, 6 ring, 7 pinion, 8-9 bevels, 10 shaft, 11 wedge.
  parts(q) { void q; void BM; return { base: { chitin: [], bone: [], sinew: [], glow: [] } }; },
  frame(D, dev, v, f) {
    const st = dev.st || {}, sm = dev.sm, k = 1 - Math.exp(-f.dt * (st.jam ? 2.2 : 1.2));             // (a jam brakes over about 2 s, eased)
    if (!v.turn) { v.turn = new Float64Array(6); v.sp = new Float64Array(6); }
    sm.spin += ((st.jam ? 0 : fin(st.w)) - sm.spin) * k;
    for (let i = 0; i < 6; i++) {
      const stop = (fin(st.stall) >> i) & 1;
      v.sp[i] += ((stop ? 0 : sm.spin) - v.sp[i]) * (1 - Math.exp(-f.dt * 3));
      v.turn[i] = (v.turn[i] + v.sp[i] * (DRUM.PINION / DRUM.TEETH) * f.dt) % TAU;                    // the drum turns w * 12 / 42
    }
    v.pinion = (fin(v.pinion) + sm.spin * f.dt) % (TAU * 100);                                       // pinion w, shaft 1.2 w (12:10) = 1.6 tq
  },
  hx(D, dev, v, s, out) {                                                                            // the paddles under her: two of them a cycle
    const t = v && v.turn ? v.turn[s] : 0, x = t * DRUM.N / TAU / 2 + 0.083 * (v && v.sp ? v.sp[s] : 0) * DRUM.N * (DRUM.PINION / DRUM.TEETH) / TAU / 2;
    out.u = x - Math.floor(x); out.st = v && v.sp && v.sp[s] < 0.02 ? 1 : 0;
    return out;
  },
};
export default KIND;
