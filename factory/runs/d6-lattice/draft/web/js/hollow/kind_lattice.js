// The Reckoning Lattice (CLIENT 6.21): a six-fingered hand of bone closing over a sphere of glyphs.
// SKELETON of the first builder: only node --check was run.  The static bone is sketched, the living parts are listed, not built.
// Frame: the ring's centre (tile.g.ax), y 0 the floor; seats on r 3.1, slot 0 at -z, clockwise seen from above.
import * as BM from './biomech.js';
import { ringSeats, glowStep, pulseStep } from './kinds_common.js';

const N = 6, R = 3.1, SEAT = 0.62, BASE = 0.0625, SPHERE_Y = 3.1, SPHERE_R = 0.85;
// a finger's joints [r from the ring's axis, y]: the throne's back, knuckle 1, knuckle 2, the tip over the sphere
const JOINT = [[3.5, 0.95], [3.55, 1.95], [3.0, 3.05], [2.05, 3.9], [1.0, 4.2]];
const at = (k, r, y, side = 0) => {                       // side: metres along the ring's tangent
  const f = k * Math.PI / 3, s = Math.sin(f), c = Math.cos(f);
  return [r * s + side * c, y, -r * c + side * s];
};
const jit = (k, i) => ((Math.sin(k * 127.1 + i * 311.7) * 43758.5453) % 1) * 0.04;      // no two fingers alike: +-4 %

function finger(k, q, bone, lacq, sinew) {
  const P = JOINT.map(([r, y], i) => at(k, r * (1 + jit(k, i)), y * (1 + jit(k, i + 7))));
  for (let i = 0; i < P.length - 1; i++) bone.push(BM.longBone(P[i], P[i + 1], { r: 0.15 - 0.022 * i, ends: 1.7, bow: 0.06, seed: k * 10 + i }));
  if (q > 0.5) for (let i = 1; i < P.length - 1; i++) lacq.push(BM.boneKnot(P[i], 0.17 - 0.02 * i, { lobes: 5, seed: k * 10 + i }));
  // to do: tendonWrap at each knuckle, one long tendon on the inner side, a ribbed conduit on the outer one, a clamp on finger 4
}

export default {
  key: 'lattice', tier: 'hero', deck: 2, shape: 'chair', at: ringSeats(N, R, 0, 0),
  origin: [0, BASE + SEAT, 0],                             // g.ax carries the seats' height: this puts y 0 back on the floor (check in the gallery)
  seats: ringSeats(N, R, BASE + SEAT, 0), pose: 'lattice',
  parts(q) {
    const bone = [], lacq = [], sinew = [];
    for (let k = 0; k < N; k++) finger(k, q, bone, lacq, sinew);
    // to do: the palm (rootFlare at the centre, r 1.0, h .25), six metacarpal keels out to the thrones, webbing in the forks,
    // seatGeo('throne') a place turned to the centre, the falsifier's housing on the palm's edge toward slot 3
    return { base: { bone, chitin: lacq, sinew } };
  },
  // build(D, dev, v): the sphere (glyphBand x3), 6 threads (vein), 6 x 12 filaments (_flex), floor rings (flat glyphBand r .8 1.4 2.0)
  // frame(D, dev, v, f): sphere uI .3 + .5 cons, turn .3 + 1.2 sum rad/s (.1 paused); thread uI .6/.1 by st.mind; the swell on st.cnt
  standin: { on: 'engaged', off: 'watch', mix: [['talk', 0.15], ['sag', 0.1]] },
  beacons: [[0, SPHERE_Y, 0, 1.8, 'glow']],
  budget: { draws: 9, drawsFar: 4, tris: 16000 },
  service: { read: ['read', [0, 1.4, 1.7], null], restart: ['tap', [0.35, 1.6, 0.4], null] },   // ANCHOR frame; restart's point: to be set on the throne's back
};
