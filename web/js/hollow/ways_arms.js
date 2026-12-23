// The loading arms of the Ways (design/transport.md section 8): at every station of a machine a jointed limb takes the finished
// piece where the machine really puts it, lifts it clear and hangs it on the very slot that is passing - and brings
// empties, salt, resin, gel the other way. This file is the arms' anatomy and conduct, without a picture and without three.js:
// ways_movers.js draws what it says.
//
//   OUT, IN     where each kind's product comes out and its supplies go in, in the model's own frame (x across, y up from the
//               anchor cell's floor, -z the way it faces), read from the finished models: the point (p), the point it is
//               approached from (via: free air outside the machine, away from the person), the resource, the build of the arm.
//               A kind's own `out` / `in` win over the table
//   REACH       the space the person in each kind fills, in her seat's frame: measured on the crowd figure over every mode,
//               1.50-1.92 m, every build, struggling (the suite measures it again)
//   planArm     a station's arm: its root beside the rail, its links' length, the side its elbow goes. Of sixteen carriages the
//               one is taken that keeps every link and the load it carries outside her space over the whole of every move,
//               and that touches the machine and the rail least; none does: there is no arm (and nothing pretends)
//   stepArm     its conduct: it rests, waits for the slot it was given, takes, lifts, meets the moving slot, lets go, and
//               fetches an empty back; anybody within FLINCH m makes it draw up at once and its work wait
//
// All state lies in typed arrays; nothing is made in a step.

export const FLINCH = 1.2;             // m: anybody nearer to any joint than this and the arm draws back
export const TRACK = 1.35;             // m along the rail an arm can follow a slot either side of its station
export const SIDE = 1.0;               // the arm's root beside the rail's line (outside the racks' swept 0.55 m) ...
const HANG_Y = -1.15, HANG_S = 0.3;    // ... and where it hangs a piece: under the rail, on the rack's near side
const HAND = 0.36;                     // from the wrist to the grip
const PAD = 0.14, AIR = 0.03;           // half the thickest link and a little air; and what the plan's own proof adds to it

// ------------------------------------------------------------------------------------------------- where things lie
const row = (res, p, via, a = 'claw') => Object.freeze({ res, p, via, a });
export const OUT = Object.freeze({
  // the 14 of the first hives
  loom: row(['plates', 'silk', 'lumen'], [0, 0.93, -1.3], [0, 1.65, -2.05]),              // the tray at the desk's far edge, outside its arch
  frame: row(['gems', 'lumen'], [0.84, 1.0, -0.5], [1.45, 1.5, -0.8]),
  cradle: row(['resin'], [0.76, -3.5, -0.25], [1.35, -2.9, -0.25]),                     // the keel's foot, where what its vapour leaves runs together (it hangs: its frame counts from the vault)
  cocoon: row(['geodes'], [0.8, 0.3, -0.62], [1.3, 1.1, -1.1]),
  // the factory's kinds: the points their own service rows send a collecting hand to, or the tray in the model
  carousel: row(['census', 'towndust'], [0.5, 1.16, -4.2], [0.6, 1.8, -4.9]),
  tally: row(['census'], [1.2, 1.3, -0.1], [1.85, 1.9, -0.3]),
  mimic: row(['mimic'], [0.66, 1.12, 0.7], [1.3, 1.7, 1.1]),
  lexicon: row(['food', 'tools', 'medicine'], [0.62, 1.3, -1.45], [1.1, 1.9, -2.0]),
  orrery: row(['haem'], [0.94, 1.14, 0.02], [1.55, 1.75, -0.1]),                          // the flask stand at the couch's side
  spinneret: row(['clotsilk'], [-1.2, 1.94, -0.12], [-1.85, 2.45, -0.35], 'hook'),        // the six pegs of the rack
  thorn: row(['serum'], [-0.8, 1.2, 0.46], [-1.45, 1.8, 0.6], 'pump'),                    // the comb of vials
  bellows: row(['ichor', 'lumen'], [0.05, 1.42, 0.87], [0.1, 1.95, 1.5], 'pump'),
  bloom: row(['bloom'], [-0.22, 1.64, -0.48], [-0.75, 1.75, -1.15], 'hook'),              // the ripe flask in the canopy
  arbour: row(['medicine'], [0.78, 0.96, -1.92], [1.35, 1.7, -2.45]),
  inmost: row(['lumen'], [0.28, 1.14, -0.45], [0.7, 1.8, -1.2]),
  palate: row(['gel', 'salt'], [1.08, 0.93, -0.34], [1.75, 1.55, -0.85]),                 // the dish of pressed portions
  mindseye: row(['designs'], [0.55, 0.66, -1.2], [1.25, 1.45, -1.5]),
  mirrorhands: row(['hands'], [-0.98, 1.04, 0.42], [-1.6, 1.65, 0.6]),
  vigil: row(['lumen'], [0.46, 0.62, -0.68], [0.95, 1.5, -1.2]),
  throatway: row(['crate'], [0.42, 0.84, -0.78], [0.75, 1.6, -1.45]),
});
export const IN = Object.freeze({
  skinvat: row(['lumen'], [0.5, 3.0, 0], [1.05, 3.5, 0]),                                  // the lip of the vat's lid
  loom: row(['crowns'], [0.18, 0.95, -1.3], [0.25, 1.65, -2.05]),
  censer: row(['resin'], [0, 1.06, -0.35], [0, 1.9, -0.95], 'chute'),
  consoler: row(['voices'], [-1.08, 1.0, -0.3], [-1.6, 1.8, -0.8]),
  lexicon: row(['hoard'], [0.5, 1.36, -1.42], [0.9, 2.0, -2.0]),
  galvanic: row(['salt'], [0, 0.98, -0.55], [0, 1.9, -1.3], 'chute'),
  orrery: row(['empty', 'salt'], [0.94, 1.14, 0.02], [1.55, 1.75, -0.1]),
  spinneret: row(['empty'], [-1.2, 1.94, -0.12], [-1.85, 2.45, -0.35], 'hook'),
  thorn: row(['empty'], [-0.8, 1.2, 0.46], [-1.45, 1.8, 0.6], 'pump'),                   // (clean vials to the comb; the dust of the towns is poured by a Drone, under the crown of spines)
  bellows: row(['empty'], [0.05, 1.42, 0.87], [0.1, 1.95, 1.5], 'pump'),
  bloom: row(['empty'], [-0.22, 1.64, -0.48], [-0.75, 1.75, -1.15], 'hook'),
  orchard: row(['gel', 'salt', 'haem'], [0.05, 0.98, 3.22], [0.1, 1.8, 4.0]),
  arbour: row(['clotsilk', 'resin', 'geodes', 'medicine'], [0.78, 0.96, -1.92], [1.35, 1.7, -2.45]),
  palate: row(['food', 'empty'], [-1.02, 1.5, -0.26], [-1.6, 2.1, -0.75], 'chute'),       // the hopper, on her other side
  mindseye: row(['tools'], [0.95, 1.05, -0.5], [1.55, 1.7, -0.7]),
  mirrorhands: row(['empty'], [-0.98, 1.04, 0.42], [-1.6, 1.65, 0.6]),
  shelfward: row(['food', 'medicine'], [0, 1.46, -1.02], [0, 2.1, -1.7]),
  throatway: row(['plates'], [0.42, 0.84, -0.78], [0.75, 1.6, -1.45]),
});
// what a kind's row on the server names and no arm of it handles, and why ({kind: {good: why}}): it flows, or it is no claw's
// business. The suite holds the three tables to the rows: a good that is in none of them fails it
const MAIN = 'it comes and goes by the mains', CROWN = 'a crown is set and taken by a Wright: no limb ever brings one near a head';
export const NONE = Object.freeze({
  dynamo: { crowns: CROWN }, stepmill: { crowns: CROWN }, galley: { crowns: CROWN, sap: MAIN },
  shelfward: { sap: MAIN }, carillon: { sap: MAIN }, throatway: { sap: MAIN }, yoke: { water: MAIN }, vine: { gel: MAIN, water: MAIN }, rest: { ichor: MAIN },
  lung: { water: MAIN }, spinneret: { ichor: MAIN }, bellows: { water: MAIN }, bloom: { ichor: MAIN }, orchard: { water: MAIN }, arbour: { ichor: MAIN },
  galvanic: { water: MAIN, lumen: 'its sparks go to the dynamo hall by the light conduits' }, palate: { water: MAIN }, vigil: { water: MAIN },
  echo: { voices: 'a voice stays in its bell until a unit reads it out' },
  thorn: { towndust: 'a Drone pours it, under the crown of spines where no claw may reach' },
});
// the places of a kind whose people come and go at the very rack an arm serves (a healer reaching for his splints): the arm
// keeps no way round them - it hangs back, drawn up, for as long as somebody has the place, and works while it is free
export const WAITS = Object.freeze({ arbour: [1] });
// (layers of LAYER m from 0.4 m under her seat up, each [x0, z0, x1, z1], in her seat's frame: she faces -z)
export const LAYER = 0.35, LAYER0 = -0.4;
export const REACH = Object.freeze({
  cradle: [[-0.7, -0.34, -0.28, 0.02], [-1.24, -0.9, 0.46, 0.2], [-1.2, -0.9, 0.5, 0.22], [-1.2, -0.88, -0.2, 0.04]],
  arbour: [[-0.28, -1.2, 0.28, 0.62], [-0.58, -1.47, 0.58, 0.74], [-0.58, -1.44, 0.58, 0.16], [-0.36, -1.38, 0.36, -0.76]],
  healer: [[-0.29, -0.22, 0.29, 0.15], [-0.29, -0.22, 0.29, 0.15], [-0.36, -0.44, 0.36, 0.15], [-0.5, -0.66, 0.5, 0.17], [-0.53, -0.66, 0.53, 0.29], [-0.48, -0.63, 0.48, 0.31], [-0.37, -0.65, 0.37, 0.24], [-0.32, -0.14, 0.3, 0.12]],
  bellows: [[-0.44, -1.47, 0.42, -0.56], [-0.62, -1.46, 0.61, 0.7], [-0.6, -1.47, 0.6, 0.71]],
  bloom: [[-0.36, -1.47, 0.36, -0.62], [-0.53, -1.46, 0.53, 0.68], [-0.53, -1.46, 0.53, 0.7]],
  carousel: [[-0.29, -0.22, 0.29, 0.15], [-0.29, -0.22, 0.29, 0.15], [-0.47, -0.25, 0.47, 0.15], [-0.55, -0.31, 0.55, 0.32], [-0.52, -0.32, 0.52, 0.42], [-0.46, -0.46, 0.46, 0.48], [-0.4, -0.5, 0.4, 0.48], [-0.3, -0.3, 0.3, 0.22]],
  consoler: [[-0.28, -0.62, 0.28, 0.02], [-0.46, -0.55, 0.58, 0.17], [-0.52, -0.59, 0.61, 0.36], [-0.55, -0.54, 0.51, 0.42], [-0.54, -0.63, 0.41, 0.47], [-0.42, -0.42, 0.41, 0.44]],
  galvanic: [[-0.28, -0.65, 0.28, 0.02], [-0.42, -0.5, 0.42, 0.17], [-0.5, -0.42, 0.5, 0.36], [-0.48, -0.43, 0.48, 0.42], [-0.4, -0.52, 0.4, 0.45], [-0.39, -0.42, 0.4, 0.42]],
  lexicon: [[-0.28, -0.62, 0.28, 0.02], [-0.46, -0.5, 0.46, 0.17], [-0.5, -0.52, 0.5, 0.3], [-0.48, -0.5, 0.48, 0.38], [-0.4, -0.58, 0.38, 0.34], [-0.38, -0.46, 0.36, 0.31]],
  mimic: [[-0.28, -0.62, 0.28, 0.02], [-0.46, -0.5, 0.46, 0.17], [-0.51, -0.42, 0.51, 0.36], [-0.48, -0.32, 0.48, 0.42], [-0.37, -0.41, 0.37, 0.46], [-0.36, -0.36, 0.37, 0.42]],
  mindseye: [[-0.28, -0.74, 0.28, 0], [-0.56, -0.72, 0.56, 0.36], [-0.56, -0.46, 0.56, 0.82], [-0.46, 0.1, 0.46, 0.99], [-0.36, 0.16, 0.36, 0.96], [-0.3, 0.36, 0.3, 0.56]],
  mirrorhands: [[-0.28, -0.62, 0.28, 0.02], [-0.32, -0.5, 0.34, 0.17], [-0.54, -0.6, 0.54, 0.3], [-0.52, -0.56, 0.52, 0.38], [-0.39, -0.59, 0.4, 0.34], [-0.38, -0.48, 0.37, 0.3]],
  orchard: [[-0.28, -0.76, 0.28, 0], [-0.47, -0.84, 0.48, 0.44], [-0.48, -0.44, 0.49, 0.84], [-0.44, 0.04, 0.44, 1], [-0.43, 0.09, 0.45, 0.98], [-0.32, 0.16, 0.3, 0.54]],
  orrery: [[-0.28, -0.72, 0.28, 0], [-0.51, -0.86, 0.51, 0.26], [-0.5, -0.44, 0.51, 0.7], [-0.46, 0, 0.46, 0.89], [-0.38, 0.04, 0.37, 0.89], [-0.38, 0.14, 0.36, 0.48]],
  palate: [[-0.28, -0.76, 0.28, 0], [-0.6, -0.84, 0.6, 0.25], [-0.58, -0.44, 0.58, 0.66], [-0.52, -0.12, 0.52, 0.86], [-0.41, -0.04, 0.4, 0.86], [-0.38, 0.06, 0.36, 0.48]],
  shelfward: [[-0.28, -0.74, 0.28, 0.18], [-0.51, -0.9, 0.51, 1.17], [-0.51, -0.92, 0.51, 1.13], [-0.48, -1.08, 0.48, 0.58], [-0.49, -1.08, 0.49, 0.54], [-0.46, -0.86, 0.46, 0.42], [-0.38, -0.88, 0.38, 0.26]],
  spinneret: [[-0.29, -0.22, 0.29, 0.15], [-0.29, -0.22, 0.29, 0.15], [-0.29, -0.15, 0.29, 0.15], [-0.65, -0.34, 0.65, 0.2], [-0.65, -0.35, 0.64, 0.4], [-0.48, -0.51, 0.48, 0.42], [-0.42, -0.56, 0.43, 0.44], [-0.3, -0.28, 0.3, 0.2]],
  thorn: [[-0.28, -0.76, 0.28, 0], [-0.48, -0.84, 0.56, 0.26], [-0.57, -0.44, 0.59, 0.68], [-0.58, -0.34, 0.58, 0.88], [-0.4, 0, 0.38, 0.88], [-0.38, 0.06, 0.38, 0.46]],
  throatway: [[-0.28, -0.53, 0.28, -0.02], [-0.46, -0.48, 0.64, 0.17], [-0.52, -0.49, 0.62, 0.38], [-0.51, -0.64, 0.52, 0.48], [-0.43, -0.69, 0.42, 0.52], [-0.42, -0.4, 0.41, 0.5]],
  vigil: [[-0.31, -0.25, 0.31, 0.13], [-0.31, -0.25, 0.31, 0.13], [-0.4, -0.3, 0.4, 0.13], [-0.45, -0.4, 0.46, 0.15], [-0.48, -0.31, 0.48, 0.36], [-0.5, -0.41, 0.51, 0.38], [-0.36, -0.45, 0.36, 0.39], [-0.28, 0.12, 0.3, 0.2]],
  loom: [[-0.28, -0.62, 0.28, 0.02], [-0.46, -0.58, 0.46, 0.17], [-0.46, -0.64, 0.46, 0.22], [-0.45, -0.66, 0.45, 0.32], [-0.41, -0.68, 0.41, 0.3], [-0.39, -0.38, 0.39, 0.14]],
  cocoon: [[-0.27, -0.22, 0.27, 0.15], [-0.27, -0.22, 0.27, 0.15], [-0.28, -0.15, 0.28, 0.15], [-0.43, -0.28, 0.43, 0.3], [-0.5, -0.32, 0.5, 0.4], [-0.5, -0.47, 0.5, 0.41], [-0.4, -0.51, 0.4, 0.44], [-0.3, -0.3, 0.3, 0.14]],
  frame: [[-0.34, -0.24, 0.34, 0.24], [-0.33, -0.25, 0.33, 0.25], [-0.52, -0.36, 0.52, 0.23], [-0.6, -0.48, 0.6, 0.3], [-0.54, -0.42, 0.54, 0.42], [-0.46, -0.5, 0.46, 0.42], [-0.43, -0.53, 0.43, 0.46], [-0.3, -0.3, 0.32, 0.18]],
  inmost: [[-0.28, -0.86, 0.28, 0], [-0.42, -0.86, 0.42, 0.22], [-0.5, -0.36, 0.5, 0.58], [-0.46, -0.26, 0.46, 0.66], [-0.39, -0.16, 0.39, 0.7], [-0.37, -0.15, 0.38, 0.58]],
});
// a pose nobody measured: whatever any of them fills
const REACH_ANY = (() => {
  const out = [];
  for (const k in REACH) REACH[k].forEach((l, i) => { const o = out[i] || (out[i] = l.slice()); o[0] = Math.min(o[0], l[0]); o[1] = Math.min(o[1], l[1]); o[2] = Math.max(o[2], l[2]); o[3] = Math.max(o[3], l[3]); });
  return out;
})();

const fin = (v) => typeof v === 'number' && v - v === 0;
const pt = (a) => Array.isArray(a) && a.length >= 3 && fin(a[0]) && fin(a[1]) && fin(a[2]);
// a kind's row, its own point (KIND.out / KIND.in) before the table's; via straight up and away from its middle when it
// has none; null for a kind that puts nothing out (takes nothing in)
export function portOf(kind, K, dir) {
  const T = (dir === 'in' ? IN : OUT), t = Object.prototype.hasOwnProperty.call(T, kind) ? T[kind] : null, own = K && K[dir];
  if (!pt(own)) return t;
  const l = Math.hypot(own[0], own[2]) || 1;
  const via = t && Math.hypot(t.p[0] - own[0], t.p[1] - own[1], t.p[2] - own[2]) < 0.4 ? t.via : [own[0] + own[0] / l * 0.7, own[1] + 0.7, own[2] + own[2] / l * 0.7];
  return { res: t ? t.res : [], p: own, via, a: t ? t.a : 'claw' };
}

// ------------------------------------------------------------------------------------------------- an arm's numbers
// (offsets into arm.v, three each)
export const ROOT = 0, TIP = 3, ELB = 6, WRI = 9, POUT = 12, VOUT = 15, PIN = 18, VIN = 21, REST = 24, REFU = 27, POLE = 30, HANG = 33, PRE = 36,
  SIDEV = 39, TANV = 42, FROM = 45, GOAL = 48, STAT = 51, HDIR = 54;
// ... and into arm.n: the leg's clock, how far it has drawn back, the links' sleeve length, how closed its claw is, the time
// since somebody was near, its sway's phase, the power it feels, the slot's offset from the station, a shaking,
// its wait at a halted slot, and how far across and up a metre of the rail goes there (it may climb)
export const N_T = 0, N_F = 1, N_L = 2, N_G = 3, N_C = 4, N_PH = 5, N_PW = 6, N_OFF = 7, N_SH = 8, N_W = 9, N_DH = 10, N_DY = 11;
// a move: [from, to, seconds, arched] - the two seconds and a half between the first reach and the letting go
const G1 = 2, H1 = 6;
export const MOVE_OUT = [[FROM, VOUT, 0.55, 1], [VOUT, POUT, 0.45, 0], [POUT, POUT, 0.15, 0], [POUT, VOUT, 0.38, 0], [VOUT, PRE, 0.72, 1], [PRE, HANG, 0.3, 0],
  [HANG, HANG, 0.12, 0], [HANG, PRE, 0.25, 0], [PRE, REST, 0.6, 0]];
export const MOVE_IN = [[FROM, PRE, 0.5, 0], [PRE, HANG, 0.35, 0], [HANG, HANG, 0.12, 0], [HANG, PRE, 0.3, 0], [PRE, VIN, 0.75, 1], [VIN, PIN, 0.45, 0],
  [PIN, PIN, 0.15, 0], [PIN, VIN, 0.35, 0], [VIN, REST, 0.6, 1], [PRE, REST, 0.6, 0]];     // (the last: home with nothing, its slot having got away)
const HOME = 9;
// each arm's own times: a leg that has far to go takes longer, so that no claw ever runs faster than FAST m/s - under a rail
// four metres over the tray a move is the 2-3 s of the design, under one at eight it is 3 to 4. Into arm.tOut, arm.tIn (a
// leg's seconds) and arm.meetOut, arm.meetIn (from its start to the moment it is at the slot)
const FAST = 10.5;
function pace(arm) {
  const v = arm.v, secs = (M) => Float64Array.from(M, (L) => Math.max(L[2], Math.hypot(v[L[1]] - v[L[0]], v[L[1] + 1] - v[L[0] + 1], v[L[1] + 2] - v[L[0] + 2]) * (L[3] ? 1.2 : 1) * 1.875 / FAST));
  slotAt(arm); cp(v, FROM, REST);
  arm.tOut = secs(MOVE_OUT); arm.tIn = secs(MOVE_IN);
  arm.meetOut = 0; arm.meetIn = 0;
  for (let i = 0; i < 6; i++) arm.meetOut += arm.tOut[i];
  for (let i = 0; i < 2; i++) arm.meetIn += arm.tIn[i];
}

const smooth = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * u * (u * (u * 6 - 15) + 10));
const cp = (v, a, b) => { v[a] = v[b]; v[a + 1] = v[b + 1]; v[a + 2] = v[b + 2]; };
const mix = (v, o, a, b, e) => { v[o] = v[a] + (v[b] - v[a]) * e; v[o + 1] = v[a + 1] + (v[b + 1] - v[a + 1]) * e; v[o + 2] = v[a + 2] + (v[b + 2] - v[a + 2]) * e; };
// a leg of a move into GOAL: straight, or arched - first up, then over (its shoulder over the lower of its two ends)
function legAt(v, L, e) {
  const a = L[0], b = L[1];
  if (!L[3]) { mix(v, GOAL, a, b, e); return; }
  const lo = v[a + 1] < v[b + 1] ? a : b, hi = lo === a ? b : a, f = 1 - e;
  const cx = v[lo], cy = v[hi + 1], cz = v[lo + 2], k0 = f * f, k1 = 2 * f * e, k2 = e * e;
  v[GOAL] = v[a] * k0 + cx * k1 + v[b] * k2; v[GOAL + 1] = v[a + 1] * k0 + cy * k1 + v[b + 1] * k2; v[GOAL + 2] = v[a + 2] * k0 + cz * k1 + v[b + 2] * k2;
}
// the slot's place (arm.n[N_OFF] metres past the station) as the arm meets it: HANG on the rack's near side, PRE beside it
function slotAt(arm) {
  const v = arm.v, o = arm.n[N_OFF], k = o < -TRACK ? -TRACK : o > TRACK ? TRACK : o;
  for (let i = 0; i < 3; i++) {
    const c = v[STAT + i] + (i === 1 ? arm.n[N_DY] * k + HANG_Y : v[TANV + i] * arm.n[N_DH] * k);
    v[HANG + i] = c + v[SIDEV + i] * HANG_S;
    v[PRE + i] = c + v[SIDEV + i] * (HANG_S + 0.62) + (i === 1 ? 0.12 : 0);
  }
}
// the joints from the tip (v[TIP]): the wrist over the grip, the two links - telescoping spines, each 1 to 1.9 sleeves long -
// and the elbow to the side the arm was given; a hook's trolley (ELB) on its boom, straight over the tip
function solve(arm) {
  const v = arm.v, Ls = arm.n[N_L];
  if (arm.a === 'hook') {
    v[HDIR] = 0; v[HDIR + 1] = -1; v[HDIR + 2] = 0;
    v[ELB] = v[TIP]; v[ELB + 1] = v[ROOT + 1]; v[ELB + 2] = v[TIP + 2];
    v[WRI] = v[TIP]; v[WRI + 1] = v[TIP + 1] + HAND; v[WRI + 2] = v[TIP + 2];
    return;
  }
  // the hand: down, leaning away from the root as it reaches out
  let hx = v[TIP] - v[ROOT], hz = v[TIP + 2] - v[ROOT + 2];
  const hl = Math.sqrt(hx * hx + hz * hz) + 0.6;
  hx = hx / hl * 0.55; hz = hz / hl * 0.55;
  const hn = 1 / Math.sqrt(hx * hx + hz * hz + 1);
  v[HDIR] = hx * hn; v[HDIR + 1] = -hn; v[HDIR + 2] = hz * hn;
  for (let i = 0; i < 3; i++) v[WRI + i] = v[TIP + i] - v[HDIR + i] * HAND;
  const dx = v[WRI] - v[ROOT], dy = v[WRI + 1] - v[ROOT + 1], dz = v[WRI + 2] - v[ROOT + 2];
  const d = Math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9;
  let l = d * 0.56; if (l < Ls) l = Ls; else if (l > 1.9 * Ls) l = 1.9 * Ls;
  const h2 = l * l - d * d * 0.25, h = h2 > 0 ? Math.sqrt(h2) : 0;
  const ux = dx / d, uy = dy / d, uz = dz / d, pd = v[POLE] * ux + v[POLE + 1] * uy + v[POLE + 2] * uz;
  let px = v[POLE] - ux * pd, py = v[POLE + 1] - uy * pd, pz = v[POLE + 2] - uz * pd;
  const pl = Math.sqrt(px * px + py * py + pz * pz) + 1e-9;
  px /= pl; py /= pl; pz /= pl;
  v[ELB] = v[ROOT] + dx * 0.5 + px * h; v[ELB + 1] = v[ROOT + 1] + dy * 0.5 + py * h; v[ELB + 2] = v[ROOT + 2] + dz * 0.5 + pz * h;
}

// ------------------------------------------------------------------------------------------------- the space of others
// what an arm keeps out of: [{x, y, z, c, s, b}] - in a frame at (x, y, z) turned by a yaw (cos, sin): a box (b its six
// numbers) or a person (b the layers of REACH)
export function inside(B, x, y, z, pad) {
  const dx = x - B.x, dy = y - B.y, dz = z - B.z, lx = dx * B.c - dz * B.s, lz = dx * B.s + dz * B.c, b = B.b;
  if (B.man) {
    const i0 = Math.max(0, Math.floor((dy - pad - LAYER0) / LAYER)), i1 = Math.min(b.length - 1, Math.floor((dy + pad - LAYER0) / LAYER));
    for (let i = i0; i <= i1; i++) { const l = b[i]; if (lx > l[0] - pad && lx < l[2] + pad && lz > l[1] - pad && lz < l[3] + pad) return true; }
    return false;
  }
  return lx > b[0] - pad && lx < b[3] + pad && dy > b[1] - pad && dy < b[4] + pad && lz > b[2] - pad && lz < b[5] + pad;
}
// the people's boxes and the machine's own of a device as the hub keeps it (dev: ox, oy, oz, cos, sin, pos, g; K its KIND)
// (all: also those the arm waits for)
export function spaceOf(dev, K, all = false) {
  const body = [], hull = [], c = dev.cos, s = dev.sin, seats = K && Array.isArray(K.seats) ? K.seats : [], sc = dev.g && Array.isArray(dev.g.sc) ? dev.g.sc : null;
  const poses = K && Array.isArray(K.pose) ? K.pose : null;
  const waits = !all && Object.prototype.hasOwnProperty.call(WAITS, dev.kind) ? WAITS[dev.kind] : null;
  for (let i = 0; i < seats.length; i++) {
    if (waits && waits.includes(i)) continue;
    const S = seats[i], g = sc && sc[i], pose = poses ? poses[Math.min(i, poses.length - 1)] : K.pose;
    const b = REACH[pose] || REACH_ANY;
    if (Array.isArray(g) && g.length >= 4 && g.every(fin)) body.push({ x: dev.pos[0] + 0.5 + g[0], y: dev.pos[1] + g[1], z: dev.pos[2] + 0.5 + g[2], c: Math.cos(g[3]), s: Math.sin(g[3]), man: true, b });
    else if (Array.isArray(S) && S.length >= 3 && S.slice(0, 3).every(fin)) {
      const yaw = Math.atan2(s, c) + (fin(S[3]) ? S[3] : 0);
      body.push({ x: dev.ox + S[0] * c + S[2] * s, y: dev.oy + S[1], z: dev.oz - S[0] * s + S[2] * c, c: Math.cos(yaw), s: Math.sin(yaw), man: true, b });
    }
  }
  const picks = Array.isArray(dev.pick) ? dev.pick : K && Array.isArray(K.pick) ? K.pick : [];
  for (const p of picks) if (Array.isArray(p) && p.length >= 6 && p.every(fin)) hull.push({ x: dev.ox, y: dev.oy, z: dev.oz, c, s, b: p });
  return { body, hull };
}
// how many of a link's points (a to b, every 0.2 m) lie in any of the boxes
function hits(v, a, b, boxes, pad) {
  if (!boxes.length) return 0;
  const n = Math.max(2, Math.ceil(Math.hypot(v[b] - v[a], v[b + 1] - v[a + 1], v[b + 2] - v[a + 2]) / 0.2));
  let k = 0;
  for (let i = 0; i <= n; i++) {
    const e = i / n, x = v[a] + (v[b] - v[a]) * e, y = v[a + 1] + (v[b + 1] - v[a + 1]) * e, z = v[a + 2] + (v[b + 2] - v[a + 2]) * e;
    for (let j = 0; j < boxes.length; j++) if (inside(boxes[j], x, y, z, pad)) { k++; break; }
  }
  return k;
}
// the arm drawn up by the fraction f: first straight up, then home - so it never sweeps sideways over her lap
function drawUp(v, f) {
  const g = 1 - f, up = 1 - g * g * g, over = f * f * f;
  v[TIP] = v[GOAL] + (v[REFU] - v[GOAL]) * over; v[TIP + 1] = v[GOAL + 1] + (v[REFU + 1] - v[GOAL + 1]) * up; v[TIP + 2] = v[GOAL + 2] + (v[REFU + 2] - v[GOAL + 2]) * over;
}
// every move of the arm walked through (fine 0: a quick look, that stops at the first touch of a person; 1: the plan's proof;
// 2: the suite's, finer still): {body: points inside a person's space - the links,
// the hand and the piece it carries, also on the way back from a flinch -, hull: inside the machine or the racks' room}
export function sweepArm(arm, space, fine = 0) {
  const v = arm.v, n = arm.n, off0 = n[N_OFF], steps = [6, 11, 25][fine], offs = fine > 1 ? [-TRACK, -0.7, 0, 0.7, TRACK] : fine ? [-TRACK, 0.1, TRACK] : [-TRACK, TRACK], draws = fine > 1 ? [0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1] : [0, 0.25, 0.5, 0.75];
  const pad = fine > 1 ? PAD : PAD + AIR;
  let body = 0, hull = 0;
  cp(v, FROM, REST);
  const moves = arm.out && arm.inn ? [MOVE_OUT, MOVE_IN] : arm.out ? [MOVE_OUT] : [MOVE_IN];
  walk: for (const o of offs) {
    n[N_OFF] = o; slotAt(arm);
    for (const M of moves) for (const L of M) for (let i = 0; i <= steps; i++) {
      legAt(v, L, i / steps);
      for (const f of draws) {
        drawUp(v, f);
        solve(arm);
        const A = arm.a === 'hook' ? ELB : WRI;
        body += hits(v, ROOT, ELB, space.body, pad) + hits(v, ELB, WRI, space.body, pad) + hits(v, A, TIP, space.body, pad);
        for (let j = 0; j < space.body.length; j++) if (inside(space.body[j], v[TIP], v[TIP + 1] - 0.12, v[TIP + 2], pad + 0.02)) body++;      // (the piece in its claw)
        if (body && fine < 2) break walk;
        if (f === 0) hull += hits(v, ROOT, ELB, space.hull, 0.05) + hits(v, ELB, WRI, space.hull, 0.05) + rail(v, ROOT, ELB) + rail(v, ELB, WRI);
      }
    }
  }
  n[N_OFF] = off0; slotAt(arm); cp(v, TIP, REST); solve(arm);
  return { body, hull };
}
// a link's points in the racks' room: within 0.5 m of the rail's line across, under it
function rail(v, a, b) {
  let k = 0;
  for (let i = 1; i <= 5; i++) {
    const e = i / 5, x = v[a] + (v[b] - v[a]) * e - v[STAT], y = v[a + 1] + (v[b + 1] - v[a + 1]) * e - v[STAT + 1], z = v[a + 2] + (v[b + 2] - v[a + 2]) * e - v[STAT + 2];
    const d = x * v[SIDEV] + z * v[SIDEV + 2];
    if (d < 0.5 && d > -0.6 && y > -2.1) k++;
  }
  return k;
}

// ------------------------------------------------------------------------------------------------- a station's arm
// stat: the rail's point at the station [x, y, z]; tan: its unit tangent there; dev, K: the device and its KIND (the hub's);
// o: {a: the station's build, do: 'load' | 'drop' | 'both', seed}. The arm, or null: no port, too far, or no carriage of it
// that stays out of a person's space
export function planArm(stat, tan, dev, K, o = {}) {
  const g = planSteps(stat, tan, dev, K, o);
  for (;;) { const r = g.next(); if (r.done) return r.value || null; }
}
// the same in steps of a millisecond or two (a frame's worth of planning is the caller's to choose)
// (a tray so near the person that the claw's air would touch hers: the claw takes the piece by its outer side, a hand's
// breadth farther out at most)
export function* planSteps(stat, tan, dev, K, o = {}) {
  for (const off of [0, 0.05, 0.1]) { const arm = yield* planAt(stat, tan, dev, K, o, off); if (arm) return arm; }
  return null;
}
function* planAt(stat, tan, dev, K, o, off) {
  if (!pt(stat) || !pt(tan) || !dev || !fin(dev.ox) || !fin(dev.oy) || !fin(dev.oz) || o.a === 'hand') return null;
  const kind = dev.kind, out = o.do === 'drop' ? null : portOf(kind, K, 'out');
  let inn = o.do === 'load' && out ? null : portOf(kind, K, 'in');
  if (o.do === 'load' && !inn) { const e = portOf(kind, K, 'in'); if (e && e.res.includes('empty')) inn = e; }
  if (!out && !inn) return null;
  const main = out || inn, builds = ['claw', 'hook', 'chute', 'pump'];
  let a = builds.includes(o.a) ? o.a : main.a;
  if (a === 'chute' && out) a = 'claw';                                 // (nothing slides uphill)
  const c = dev.cos, s = dev.sin, W = (p) => [dev.ox + p[0] * c + p[2] * s, dev.oy + p[1], dev.oz - p[0] * s + p[2] * c];
  const grip = (q) => { const l = Math.hypot(q.via[0] - q.p[0], q.via[2] - q.p[2]) || 1; return W([q.p[0] + (q.via[0] - q.p[0]) / l * off, q.p[1], q.p[2] + (q.via[2] - q.p[2]) / l * off]); };
  const v = new Float64Array(64), n = new Float64Array(16);
  const arm = { v, n, a, kind, out, inn, dev, st: 0, leg: -1, job: null, jobs: [], got: null, late: false, cost: 0, seed: o.seed | 0, waits: Object.prototype.hasOwnProperty.call(WAITS, kind) ? WAITS[kind] : null, tOut: null, tIn: null, meetOut: 0, meetIn: 0 };
  const set = (k, p) => { v[k] = p[0]; v[k + 1] = p[1]; v[k + 2] = p[2]; };
  set(STAT, stat);
  const th = Math.hypot(tan[0], tan[2]);
  if (th < 0.2) return null;                                            // (an upright way passes no arm)
  const tl = Math.hypot(tan[0], tan[1], tan[2]) || 1;
  set(TANV, [tan[0] / th, 0, tan[2] / th]); n[N_DH] = th / tl; n[N_DY] = tan[1] / tl;
  if (out) { set(POUT, grip(out)); set(VOUT, W(out.via)); }
  if (inn) { set(PIN, grip(inn)); set(VIN, W(inn.via)); }
  if (!out) { cp(v, POUT, PIN); cp(v, VOUT, VIN); }
  if (!inn) { cp(v, PIN, POUT); cp(v, VIN, VOUT); }
  // the side of the rail its machine is on
  const sx = -v[TANV + 2], sz = v[TANV], sg = (v[POUT] - stat[0]) * sx + (v[POUT + 2] - stat[2]) * sz >= 0 ? 1 : -1;
  set(SIDEV, [sx * sg, 0, sz * sg]);
  // its root hangs beside the rail; under a high one, on a long stalk half way down to the machine, so that the tray and the
  // rack are both within its links' reach (a hook's boom stays by the rail: its line is as long as it must be)
  const low = Math.min(v[POUT + 1], v[PIN + 1]), top = Math.max(v[POUT + 1], v[PIN + 1]), climb = stat[1] + HANG_Y - low;
  const carriage = (b) => {
    set(ROOT, [stat[0] + sx * sg * SIDE, b !== 'hook' && b !== 'chute' && climb > 4.4 ? Math.max(low + climb * 0.5 + 0.7, top + 2.4) : stat[1] + 0.12, stat[2] + sz * sg * SIDE]);
    slotAt(arm);
    const ox = v[VOUT] - v[ROOT], oz = v[VOUT + 2] - v[ROOT + 2], ol = Math.hypot(ox, oz) || 1;
    set(REFU, [v[ROOT] + ox / ol * 0.35, v[ROOT + 1] - 0.75, v[ROOT + 2] + oz / ol * 0.35]);
    set(REST, [v[ROOT] + ox / ol * Math.min(1.1, ol), v[ROOT + 1] - 1.35, v[ROOT + 2] + oz / ol * Math.min(1.1, ol)]);
    cp(v, FROM, REST); cp(v, TIP, REST);
    let far = 0;
    for (const k of [POUT, VOUT, PIN, VIN, HANG, PRE]) far = Math.max(far, b === 'hook' ? Math.hypot(v[k] - v[ROOT], v[k + 2] - v[ROOT + 2]) : Math.hypot(v[k] - v[ROOT], v[k + 1] - v[ROOT + 1], v[k + 2] - v[ROOT + 2]));
    n[N_L] = Math.max(0.7, far * 0.56 / 1.85);
    return far <= (b === 'hook' ? 7.5 : 8.5) && climb < 14 && v[ROOT + 1] - top > 0.6;             // (out of any arm's reach, or a rail under the tray)
  };
  n[N_PH] = (Math.abs(o.seed | 0) % 997) / 997 * 6.283; n[N_PW] = 1; n[N_C] = 9;
  const space = spaceOf(dev, K), T = [v[TANV], v[TANV + 2]], S = [v[SIDEV], v[SIDEV + 2]];
  const builtFor = a;
  // (the chute's line, or the arm's carriages; a hook whose line must come down through the machine's own crown gives way to
  // a claw that reaches in from the side)
  let best = null;
  const keep = () => ({ a: arm.a, v: v.slice(), n: n.slice(), cost: arm.cost });
  for (const b of builtFor === 'chute' ? ['chute', 'claw', 'hook'] : builtFor === 'hook' ? ['hook', 'claw'] : [builtFor, 'hook']) {
    arm.a = b;
    if (out) { set(POUT, grip(out)); set(VOUT, W(out.via)); }
    if (inn) { set(PIN, grip(inn)); set(VIN, W(inn.via)); }
    if (!out) { cp(v, POUT, PIN); cp(v, VOUT, VIN); }
    if (!inn) { cp(v, PIN, POUT); cp(v, VIN, VOUT); }
    // a hook goes straight down on its line: it is approached from above
    if (b === 'hook') for (const [q, p] of [[VOUT, POUT], [VIN, PIN]]) { v[q] = v[p]; v[q + 1] = v[p + 1] + 0.75; v[q + 2] = v[p + 2]; }
    if (!carriage(b)) continue;
    const L0 = n[N_L];
    if (b === 'chute') { if (chuteHits(arm, space)) continue; pace(arm); return arm; }
    // the carriages that pass a quick look, the one that touches the machine and the racks' room least first - and of
    // those the first that passes the proof
    const list = [];
    for (const k of b === 'hook' ? [1] : [1, 1.4]) for (const [t, y, d] of b === 'hook' ? [[0, 1, 0]] : POLES) {
      const pole = [T[0] * t + S[0] * d, y, T[1] * t + S[1] * d];
      set(POLE, pole); n[N_L] = L0 * k;
      const h = sweepArm(arm, space);
      if (!h.body) list.push([h.hull * k, k, pole]);
      yield;
    }
    list.sort((p, q) => p[0] - q[0]);
    for (const [cost, k, pole] of list) {
      if (best && best.cost <= cost) break;
      set(POLE, pole); n[N_L] = L0 * k; arm.cost = cost;
      if (!sweepArm(arm, space, 1).body) { best = keep(); break; }
      yield;
    }
    if (best && best.cost < THROUGH) break;
  }
  if (!best) return null;
  v.set(best.v); n.set(best.n); arm.a = best.a; arm.cost = best.cost;
  pace(arm); cp(v, TIP, REST); solve(arm);
  return arm;
}
const THROUGH = 450;                   // (more of its points than this inside the machine: another build is tried)
const POLES = [[1, 0.35, 0.15], [-1, 0.35, 0.15], [0.7, 0.5, 0.7], [-0.7, 0.5, 0.7], [0, 0.35, 1], [0, 1, 0.4], [0.8, 0.9, 0], [-0.8, 0.9, 0]];
// the chute: from under the rail (PRE) down to over the port; its line's points in a person's space
function chuteHits(arm, space) {
  const v = arm.v;
  arm.n[N_OFF] = 0; slotAt(arm);
  v[TIP] = v[PIN]; v[TIP + 1] = v[PIN + 1] + 0.3; v[TIP + 2] = v[PIN + 2];
  return hits(v, HANG, TIP, space.body, 0.25);
}

// ------------------------------------------------------------------------------------------------- its conduct
// a job for the arm: k the slot, res and n what rides on it; dir 1 out to the rail, -1 in from it. At most four wait
export function giveJob(arm, dir, k, res, n) {
  if (!arm || arm.jobs.length >= 4 || (dir > 0 ? !arm.out : !arm.inn)) return false;
  arm.jobs.push({ dir, k, res, n, late: 0 });
  return true;
}
// what the arm does in dt seconds. io (the caller's Float64Array, read and written): [0] dt, [1] the way's speed, [2] the job's
// slot: metres past the station now (NaN: no job), [3] the way's length, [4] how near anybody is to a joint (m), [5] the power 0..1.
// Returns an event: 0 nothing, 1 it took a piece, 2 it hung it on the slot, 3 it set a piece down at the machine, 4 it flinched
export function stepArm(arm, io) {
  const v = arm.v, n = arm.n, dt = io[0];
  let ev = 0;
  n[N_PW] += Math.max(-dt * 0.7, Math.min(dt * 0.7, io[5] - n[N_PW]));
  const pw = n[N_PW];
  n[N_PH] += dt * (0.5 + 0.7 * pw);
  // somebody near: up at once, and nothing goes on until nobody has been there for most of a second
  if (io[4] < FLINCH) { if (n[N_C] > 0.8 && n[N_F] < 0.1) ev = 4; n[N_C] = 0; } else n[N_C] += dt;
  if (n[N_C] < 0.8) n[N_F] = Math.min(1, n[N_F] + dt * 5.5); else n[N_F] = Math.max(0, n[N_F] - dt * 1.1);
  if (arm.a === 'chute') return chuteStep(arm, io, ev);
  const free = n[N_F] < 0.02 && pw > 0.12;
  if (arm.leg < 0 && arm.jobs.length && free) {
    // the slot it was given: it starts so that the slot is at its station when the claw is
    const J = arm.jobs[0], M = J.dir > 0 ? arm.meetOut : arm.meetIn;
    let o = io[2];
    if (o === o) {
      const L = io[3], sp = io[1] > 0 ? io[1] : 0;
      if (L > 0 && o > L * 0.5) o -= L;
      const meet = o + sp * M / (0.55 + 0.45 * pw);
      if (meet >= -0.25 && meet <= TRACK) { arm.leg = 0; n[N_T] = 0; arm.job = J; arm.jobs.shift(); cp(v, FROM, TIP); }
      else if (meet > TRACK && J.dir > 0 && o < TRACK * 4) { arm.leg = 0; n[N_T] = 0; arm.job = J; arm.jobs.shift(); cp(v, FROM, TIP); J.late = 1; }    // (it has gone by: taken all the same)
    }
  }
  if (arm.leg >= 0) {
    const J = arm.job, M = J.dir > 0 ? MOVE_OUT : MOVE_IN, D = J.dir > 0 ? arm.tOut : arm.tIn, L = M[arm.leg];
    let o = io[2];
    if (o === o) { if (io[3] > 0 && o > io[3] * 0.5) o -= io[3]; n[N_OFF] = o; }
    slotAt(arm);
    if (free) n[N_T] += dt * (0.55 + 0.45 * pw);
    let u = n[N_T] / D[arm.leg];
    // at the slot's side: the slot not there yet, it waits with what it holds; gone by, it hangs it on whatever passes now
    if (L[0] === PRE && L[1] === HANG && o === o) {
      if (o < -TRACK) { u = 0; n[N_T] = 0; n[N_W] += dt; } else if (o > TRACK) { J.late = 1; n[N_W] = 0; } else n[N_W] = 0;
    }
    if (u >= 1) {
      const over = n[N_T] - D[arm.leg];
      if (J.dir > 0) { if (arm.leg === G1) { arm.got = J; ev = 1; } else if (arm.leg === H1) { arm.got = null; ev = 2; } }
      else if (arm.leg === G1) { if (!J.void) { arm.got = J; ev = 1; } } else if (arm.leg === H1) { arm.got = null; ev = 3; }
      if (J.void && J.dir < 0 && (arm.leg === 0 || arm.leg === 3)) arm.leg = HOME; else if (J.dir < 0 && arm.leg === HOME - 1) arm.leg = M.length; else arm.leg++; n[N_T] = over > 0.1 ? 0.1 : over;
      if (arm.leg >= M.length) { arm.leg = -1; arm.job = null; n[N_T] = 0; u = 0; cp(v, GOAL, REST); } else { u = n[N_T] / D[arm.leg]; legAt(v, M[arm.leg], smooth(u)); }
    } else legAt(v, L, smooth(u));
  } else cp(v, GOAL, REST);
  // the claw: open as it comes, closed on what it has
  const want = arm.got ? 1 : arm.leg >= 0 && (arm.leg === G1) ? 1 : arm.leg < 0 ? 0.55 : 0.1;
  n[N_G] += Math.max(-dt * 6, Math.min(dt * 6, want - n[N_G]));
  // it breathes where it rests, hangs lower as the power goes, and shakes a little drawn up
  const idle = arm.leg < 0 ? 1 : 0, f = smooth(n[N_F]);
  drawUp(v, f);
  n[N_SH] += (idle * (1 - f) - n[N_SH]) * Math.min(1, dt * 3);
  const k = n[N_SH], ph = n[N_PH];
  v[TIP] += k * 0.05 * Math.sin(ph * 0.8); v[TIP + 1] += k * (0.05 * Math.sin(ph) - 0.45 * (1 - pw)); v[TIP + 2] += k * 0.05 * Math.sin(ph * 0.63 + 1);
  if (f > 0) v[TIP + 1] += f * 0.012 * Math.sin(ph * 31);
  solve(arm);
  return ev;
}
// a chute has no claw: the rack is tipped as it passes over the lip and the pieces slide down: arm.n[N_T] the slide's clock
export const SLIDE_S = 1.3;
function chuteStep(arm, io, ev) {
  const n = arm.n;
  if (arm.leg < 0) {
    if (!arm.jobs.length || n[N_F] > 0.02 || io[5] < 0.1) return ev;
    let o = io[2];
    if (io[3] > 0 && o > io[3] * 0.5) o -= io[3];
    if (o === o && o >= -0.1 && o < 0.6) { arm.leg = 0; n[N_T] = 0; arm.job = arm.jobs.shift(); arm.got = arm.job; return 1; }
    return ev;
  }
  if (n[N_F] < 0.02 || n[N_T] > 0.3) n[N_T] += io[0];                   // (what slides cannot be called back; the flap can)
  if (n[N_T] >= SLIDE_S && arm.got) { arm.got = null; ev = 3; }
  if (n[N_T] >= SLIDE_S + 0.5) { arm.leg = -1; arm.job = null; n[N_T] = 0; }
  return ev;
}
