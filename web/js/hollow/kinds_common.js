// What every kind module may import (plan 0.3, CLIENT 3.1): the four budget classes' radii and limits (CLIENT 0.4, 3.4,
// 12.3), the defaults a KIND v2 entry falls back to, the seat helpers of table 6.0, the stand-in mode table's default,
// collect() for the deck aggregators (kinds_fold.js, kinds_works.js, kinds_engine.js, kinds_every.js) and stubKind(key,
// meta): the placeholder entry each of the 33 new kinds has until its wave builds the real one (WP-31 writes one
// kind_<key>.js a kind with it; plan Appendix B). Imports nothing of devices.js: the manager imports this.
//
// A kind module (web/js/hollow/kind_<key>.js) is `export default {...}` - a KIND v2 entry, every field optional but
// `parts` and `at` (devices.js fills the rest from these defaults) - and optionally `export function sound(D, dev, au, k, f)`,
// its SOUNDING entry (the nearest three sounding devices within their `sound.r` play, CLIENT 8.5).
import { box, cyl, torus, tube, num } from './biomech.js';
import { TAU } from './anchors.js';

// ------------------------------------------------------------------------------------------------- the budget classes
export const TIERS = Object.freeze(['hero', 'standard', 'row', 'fixture']);
// per-kind radii in metres (CLIENT 3.4, 12.3 TIER_LOD): built within `build`, full detail within `full`, the far model
// to `any`, beacons only to `imp`, visuals freed after 3 s beyond `free`; a live occupant beyond `crowd` is drawn by the
// crowd figure (4.3). A kind's own `lod` overrides any of these (table 6.0)
export const TIER_LOD = Object.freeze({
  hero: Object.freeze({ build: 96, full: 60, any: 110, free: 120, imp: 180, crowd: 28 }),
  standard: Object.freeze({ build: 64, full: 48, any: 72, free: 80, imp: 120, crowd: 28 }),
  row: Object.freeze({ build: 64, full: 40, any: 72, free: 80, imp: 140, crowd: 20 }),
  fixture: Object.freeze({ build: 72, full: 48, any: 90, free: 100, imp: 160, crowd: 28 }),
});
// the class limits (CLIENT 0.4): draws and triangles near (L0, occupied, with her attachments), draws far (L1: at most 4,
// at most 2 of its own when its static body is batched), the far triangles a share of the near ones, the static body's
// vertices (the merged `base`) and its far part's. A kind's `budget` (asserted by the tests) must fit inside its class
export const TIER_BUDGET = Object.freeze({
  hero: Object.freeze({ draws: 14, drawsFar: 4, tris: 30000, verts: 32000, farVerts: 6000 }),
  standard: Object.freeze({ draws: 9, drawsFar: 4, tris: 14000, verts: 20000, farVerts: 6000 }),
  row: Object.freeze({ draws: 7, drawsFar: 4, tris: 8000, verts: 20000, farVerts: 6000 }),
  fixture: Object.freeze({ draws: 10, drawsFar: 4, tris: 14000, verts: 20000, farVerts: 6000 }),
});
export const FAR_DRAWS_BATCHED = 2;     // a batched kind's own draws far (its static body is the batch's)
export const FAR_TRIS = 0.4;            // the far model's triangles: at most this share of the near model's
export const SLOTS_MAX = 16;            // tile.occ keeps up to 16 (the Shelf Ward holds 10)
export const PULSE_HZ = 2;              // no pulse faster (the light rule; panel.PULSE_MAX)

// the tier a kind falls back to, and its radii merged with its own (frozen: read every frame, never written)
export const tierOf = (K) => (K && typeof K.tier === 'string' && TIER_LOD[K.tier] ? K.tier : 'standard');
export function lodOf(K) {
  const out = Object.assign({}, TIER_LOD[tierOf(K)]);
  const own = K && K.lod && typeof K.lod === 'object' ? K.lod : null;
  if (own) for (const k in out) if (Number.isFinite(own[k]) && own[k] >= 0) out[k] = own[k];
  // (the edges in order: full <= any <= free, build <= free; a beacon radius below `any` means no beacon tier)
  out.any = Math.max(out.any, out.full);
  out.free = Math.max(out.free, out.any, out.build);
  if (!(out.imp > out.any)) out.imp = 0;
  return Object.freeze(out);
}
export function budgetOf(K) {
  const cls = TIER_BUDGET[tierOf(K)];
  const own = K && K.budget && typeof K.budget === 'object' ? K.budget : {};
  return Object.freeze({ draws: num(own.draws, cls.draws), drawsFar: num(own.drawsFar, K && K.batch ? FAR_DRAWS_BATCHED : cls.drawsFar),
    tris: num(own.tris, cls.tris), verts: num(own.verts, cls.verts), farVerts: num(own.farVerts, cls.farVerts) });
}

// ------------------------------------------------------------------------------------------------- defaults
// the stand-in's mode table when a kind gives none (CLIENT 4.3.5)
export const STANDIN = Object.freeze({ on: 'endure', off: 'watch', night: 'doze', mix: Object.freeze([['despair', 0.15], ['listen', 0.1]]) });
// gallery and tour cameras by class (CLIENT 3.1: view [up, dist, el, az, az2], detail [x, y, z, dist, az, el], cam [back,
// up, pitch]); a kind's own replace them
export const VIEW = Object.freeze({ hero: [2.0, 9.0, 0.12, 0.55, 2.4], standard: [1.1, 4.0, 0.12, 0.55, 2.4], row: [0.6, 3.6, 0.3, 0.55, 2.4],
  fixture: [1.2, 4.5, 0.12, 0.55, 2.4] });
export const DETAIL = Object.freeze({ hero: [0, 1.4, 0, 3.0, 0.5, 0.12], standard: [0, 1.0, 0, 1.8, 0.5, 0.12], row: [0, 0.5, 0, 1.4, 0.8, 0.5],
  fixture: [0, 1.0, 0, 2.2, 0.5, 0.12] });
export const CAM = Object.freeze({ hero: [10, 3, -0.15], standard: [4.5, 1.8, -0.15], row: [4, 1.6, -0.2], fixture: [5, 2, -0.15] });

// ------------------------------------------------------------------------------------------------- seats (table 6.0)
// a seat frame [x, y, z, yaw] in local metres (yaw relative to the facing: 0 faces -z, PI faces +z)
export const seat = (x, y, z, yaw = 0) => [x, y, z, yaw];
// n seats in a row along +x, `pitch` apart, at height y and depth z (the Galvanic String, the Somnarium, the Shelf Ward)
export function rowSeats(n, pitch, y, z = 0, yaw = 0, x0 = 0) {
  const out = [];
  for (let i = 0; i < n; i++) out.push([x0 + i * pitch, y, z, yaw]);
  return out;
}
// n seats round a ring of radius R facing its centre, the first at bearing f0 (the Lung's thrones, the Orchard's couches,
// the Lattice): [R sin f, y, -R cos f, PI - f]
export function ringSeats(n, R, y, f0 = 0) {
  const out = [];
  for (let k = 0; k < n; k++) { const f = f0 + k * TAU / n; out.push([R * Math.sin(f), y, -R * Math.cos(f), Math.PI - f]); }
  return out;
}

// ------------------------------------------------------------------------------------------------- frame helpers
// (these run per device per frame: written so that nothing is made - a number passed to or returned from a call V8 does
// not inline is a new heap number, so the hot helpers are tiny or write their result in place)
// a glow strength one frame nearer its target (the light rule: at most 0.2 a frame): dv.uI += glowStep(want - dv.uI) - a
// function this small (25 bytes of bytecode) is inlined wherever it is called; glowTo(cur, want) is the same, as a value
export const glowStep = (d) => (d > 0.2 ? 0.2 : d < -0.2 ? -0.2 : d);
export const glowTo = (cur, want) => cur + glowStep(want - cur);
// a device's phase advanced by a pulse of `hz` (scaled by the Looks' glow pulse rate dev.look.pulseK, never above 2 Hz)
export function pulsePhase(dev, hz, dt) {
  const k = dev && dev.look && Number.isFinite(dev.look.pulseK) ? dev.look.pulseK : 1;
  return (num(dev.ph) + TAU * Math.min(PULSE_HZ, Math.max(0, hz * k)) * dt) % (TAU * 1000);
}
// the same, in place: dev.ph advanced by this frame's f.dt (what a kind's frame calls: pulseStep(dev, 0.35, f))
export function pulseStep(dev, hz, f) {
  const lk = dev.look, k = lk && Number.isFinite(lk.pulseK) ? lk.pulseK : 1, ph = Number.isFinite(dev.ph) ? dev.ph : 0;
  dev.ph = (ph + TAU * Math.min(PULSE_HZ, Math.max(0, hz * k)) * f.dt) % (TAU * 1000);
}

// ------------------------------------------------------------------------------------------------- the aggregators
// {KIND, SOUND} from kind modules by key: { carousel: <module namespace>, ... } (each module's default export is its KIND
// entry, its `sound` export its SOUNDING entry); a module without a default export is skipped
export function collect(mods) {
  const KIND = {}, SOUND = {};
  for (const key in mods) {
    const m = mods[key];
    const K = m && (m.default || m.KIND);
    if (!K || typeof K !== 'object' || typeof K.parts !== 'function') continue;
    KIND[key] = K;
    if (typeof m.sound === 'function') SOUND[key] = m.sound;
  }
  return { KIND, SOUND };
}

// ------------------------------------------------------------------------------------------------- the stub kind
// The placeholder entry of a kind whose wave has not come yet (plan Appendix B: `stubKind(key, {shape, deck, tier, slots,
// pose})`, `stub: true`): a low plinth of chitin and bone over the anchor block, a faint ring of the hive's light, seats
// for its slots in a row, and every v2 field a registry test or a gallery reads - so the browser draws every block of the
// registry. The client registry test fails if a live kind's entry is still a stub (plan 0.4).
const STUB_H = { cube: 1.0, carpet: 0.0625, stool: 0.6, chair: 0.5, chain: 0.0 };
export function stubKind(key, meta = {}) {
  const tier = TIER_LOD[meta.tier] ? meta.tier : 'standard';
  const slots = Math.max(0, Math.min(SLOTS_MAX, Math.floor(num(meta.slots, 0))));
  const shape = typeof meta.shape === 'string' && meta.shape in STUB_H ? meta.shape : 'cube';
  const top = STUB_H[shape], hang = shape === 'chain';
  const y0 = hang ? -0.25 : Math.max(0.06, top);
  return {
    stub: true, key, tier, deck: meta.deck === undefined ? null : meta.deck, shape,
    at: [0, hang ? -0.6 : y0 + 0.4, 0], low: hang ? -1.2 : 0,
    parts(q = 1) {
      const n = (k) => Math.max(4, Math.round(k * q));
      const chitin = [], bone = [], glow = [];
      if (hang) {
        chitin.push(tube([[0, 0, 0], [0.04, -0.5, 0.02], [0, -1.0, 0]], 0.05, 0.035, { radial: n(7) }));
        bone.push(torus(0.22, 0.03, [0, -1.02, 0], [Math.PI / 2, 0, 0], 5, n(18)));
        glow.push(torus(0.18, 0.008, [0, -1.0, 0], [Math.PI / 2, 0, 0], 4, n(18)));
      } else {
        chitin.push(cyl(0.5, 0.56, 0.12, n(16), [0, y0 + 0.06, 0]));
        bone.push(torus(0.5, 0.03, [0, y0 + 0.13, 0], [Math.PI / 2, 0, 0], 5, n(24)));
        for (let k = 0; k < 4; k++) {
          const a = k / 4 * TAU + 0.4;
          bone.push(tube([[Math.cos(a) * 0.44, y0 + 0.12, Math.sin(a) * 0.44], [Math.cos(a) * 0.3, y0 + 0.5, Math.sin(a) * 0.3], [0, y0 + 0.62, 0]], 0.03, 0.012,
            { radial: n(5) }));
        }
        glow.push(torus(0.4, 0.008, [0, y0 + 0.125, 0], [Math.PI / 2, 0, 0], 4, n(24)));
        chitin.push(box(0.16, 0.04, 0.16, [0, y0 + 0.62, 0]));
      }
      return { base: { chitin, bone, glow } };
    },
    build() {},
    frame(D, dev, v, f) {
      pulseStep(dev, 0.2, f);
      const g = v.gdv;
      if (g) g.uI += glowStep(0.5 * dev.glowK * (0.89 + 0.11 * Math.sin(dev.ph)) - g.uI);
    },
    ownGlow: true,
    seats: rowSeats(slots, 1, hang ? -1.6 : y0 + 0.05, 0),
    pose: slots ? (Array.isArray(meta.pose) || typeof meta.pose === 'string' ? meta.pose : key) : null,
    demo: { st: {}, occ: slots },
    view: VIEW[tier], detail: DETAIL[tier], cam: CAM[tier],
    beacons: [[0, hang ? -1.0 : y0 + 0.2, 0, 0.5, 'glow']],
    reads: [],
  };
}
