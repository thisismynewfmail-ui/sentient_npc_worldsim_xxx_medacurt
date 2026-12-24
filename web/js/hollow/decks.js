// The decks of the Hollow's v2 hives in the browser (CLIENT 3.7; integration P-1, 3.3, N-1): the plan of every v2 hive
// this browser has been sent ({t: 'hollow', kind: 'plan', ...}, on joining and when the player first comes near one),
// read leniently into a clean plan, and the deck culling every Hollow part asks:
//
//   * the camera's hive (the plan whose extent, grown by 8 m, holds the camera) and deck (0 the surface, 1-3 the decks;
//     CLIENT 3.7's hysteresis: the deck it was on kept within 2.5 m of that deck's band - but never once the eye stands in
//     another deck's own space, at or above the floor of the deck over it or under the ceiling of the deck below it: only
//     the slab between two decks keeps the deck it came from, so a crouched eye stepping off a stair is on the new deck),
//     the decks it sees (its own; both decks of a stair run whose box, grown by 3 m, holds it) and the wells it sees down
//     or up (the Vital Column, the Bell-Well, the Paddock's light-shaft, the Spark spire: from inside a well's box grown
//     by 2 m, from a deck the well lists within 9 m of its box, from the surface within 9 m of a well open to it - its top
//     at the surface's height, as the light-shaft's and the spire's are; the Vital Column ends under solid ground, so
//     from the courtyard over it nothing of the decks is drawn);
//   * visible(dev) for the device manager (devices.js: D.decks), deckOf(dev), wellOf(dev), deckSeen(deck) for its batches;
//     a device is in a well when its anchor is in the well's box (grown by 3 m across, 1 m up and down) - or, for a kind
//     that spans a well (KIND.span, CLIENT 3.1: the Drover's Ring under the Paddock's light-shaft, the Spark Gallery under
//     its spire), when its anchor, its model's origin or its middle stands under the well's footprint (grown by 4.5 m) on
//     a deck the well lists, anywhere from that deck's floor up to the well's top;
//   * hides(x, y, z) / visibleAt(x, y, z) for the people (entities.js), the hub and its parts: a person is in a seen well
//     inside its box (grown by 0.5 m), or below it down to the floor of the decks it lists within 4.5 m of its footprint
//     (what is seen down a shaft from its top: the Drover's walkers round the light-shaft's foot).
//
// Nothing is culled without a plan (a v1 hive: a device of no planned hive is never hidden) or under the overseer camera
// (F6: the cutaway decides there). A planned hive the camera is not in shows only its surface: its decks are under land
// the camera does not stand over. Everything the frame asks is a few comparisons, with nothing made (CLIENT 0.2 #3).
//
// The pure helpers of the per-deck map layer (map.js) and the hall plaques (conduits.js) live here too: deckAtY,
// junctions (where a passage meets a named hall or a stair: its plaque), deckLayer, markerY, DECK_NAMES. Import-free.

export const DECK_NAMES = Object.freeze(['The Surface', 'The Fold', 'The Sanguine Works', 'The Engine Deck']);
// limits on what a plan message may carry (a junk or hostile message stays bounded)
const MAX = { halls: 512, runs: 256, pts: 512, stations: 64, tanks: 32, buds: 256, wells: 16, portals: 64, decks: 3, kinds: 8 };
const EXT_PAD = 8;            // the camera's hive: its extent grown by this
const PORTAL_PAD = 3;         // a stair run shows both its decks from inside its box grown by this
const WELL_IN = 2;            // a well is seen from inside its box grown by this
const WELL_NEAR = 9;          // ... or from a deck it lists (or the surface it reaches) within this of its box, across
const WELL_OPEN = 1;          // a well is open to the surface when its top comes to within this of the surface's height
const WELL_DEV = 3;           // a device belongs to a well when its anchor is inside the well's box grown by this, across
const WELL_REACH = 4.5;       // below a well's box (down to its decks' floors): a span device or a person within this of
                              // its footprint is in it (the floor seen down a 2 m shaft from its top reaches about so far)
const DECK_HYST = 2.5;        // the camera keeps its deck while within this of the deck's band
const SURF_BAND = 2;          // the camera is on the surface from this below the surface's height up

const fin = (v) => typeof v === 'number' && v - v === 0;
const _hv = { x: 0.5, y: 0.5, z: 0.5 };          // (hides' point, handed on to hidesV)
const num = (v, d) => (fin(v) ? v : d);
const str = (v, n = 64) => (typeof v === 'string' ? v.slice(0, n) : typeof v === 'number' && fin(v) ? String(v) : '');
const deckN = (v) => (fin(v) && v >= 0 && v <= 3 && Math.floor(v) === v ? v : -1);

// a box [x0, y0, z0, x1, y1, z1] of world cells (each end inclusive), its ends sorted; null if it is not six numbers
export function cleanBox(b) {
  if (!Array.isArray(b) || b.length < 6) return null;
  for (let i = 0; i < 6; i++) if (!fin(b[i])) return null;
  return [Math.min(b[0], b[3]), Math.min(b[1], b[4]), Math.min(b[2], b[5]), Math.max(b[0], b[3]), Math.max(b[1], b[4]), Math.max(b[2], b[5])];
}
const cleanPt = (p) => (Array.isArray(p) && p.length >= 3 && fin(p[0]) && fin(p[1]) && fin(p[2]) ? [p[0], p[1], p[2]] : null);
// (x, y, z) inside a box of cells grown by pad across and padY up and down (a cell spans [x0, x1 + 1))
export const inBox = (b, x, y, z, pad, padY) => x >= b[0] - pad && x <= b[3] + 1 + pad && z >= b[2] - pad && z <= b[5] + 1 + pad
  && y >= b[1] - padY && y <= b[4] + 1 + padY;
// the horizontal distance from (x, z) to a box of cells (0 inside it)
export function boxDistXZ(b, x, z) {
  const dx = x < b[0] ? b[0] - x : x > b[3] + 1 ? x - b[3] - 1 : 0, dz = z < b[2] ? b[2] - z : z > b[5] + 1 ? z - b[5] - 1 : 0;
  return Math.sqrt(dx * dx + dz * dz);
}

// what a plan's numbers may reach (CLIENT 0.2 #5: a wild value must not stall the frame): its extent at most EXT_MAX
// across; every box clipped to the extent grown by GROW across and to its decks' band (the lowest floor - 24 .. the
// surface + 64), every run point outside dropped; a run at most RUN_LEN long, all of them RUN_TOTAL (the generator's
// longest, the Spine, is ~100 m; a large hive's runs ~2 km in all)
const EXT_MAX = 1024, GROW = 48, RUN_LEN = 600, RUN_TOTAL = 20000;
// a box clipped to the plan's room X [x0, y0, z0, x1, y1, z1] (null: none of it inside)
function clipBox(b, X) {
  if (!b) return null;
  const c = [Math.max(b[0], X[0]), Math.max(b[1], X[1]), Math.max(b[2], X[2]), Math.min(b[3], X[3]), Math.min(b[4], X[4]), Math.min(b[5], X[5])];
  return c[0] <= c[3] && c[1] <= c[4] && c[2] <= c[5] ? c : null;
}
const inRoom = (p, X) => p[0] >= X[0] && p[0] <= X[3] + 1 && p[1] >= X[1] && p[1] <= X[4] + 1 && p[2] >= X[2] && p[2] <= X[5] + 1;

// The plan message read into a clean plan (or null: not a v2 plan of a hive): every number finite, every box sorted and
// within the plan's room (its extent grown, its decks' band), every list and run bounded; unknown fields dropped. Decks
// are integers 0-3 (N-1).
export function cleanPlan(m) {
  if (!m || typeof m !== 'object' || m.kind !== 'plan') return null;
  const id = str(m.hive, 96);
  if (!id || !(num(m.gen, 2) >= 2)) return null;
  const e = Array.isArray(m.ext) ? m.ext : null;
  if (!e || e.length < 4 || !fin(e[0]) || !fin(e[1]) || !fin(e[2]) || !fin(e[3]) || !fin(m.surf)) return null;
  if (Math.abs(e[2] - e[0]) > EXT_MAX || Math.abs(e[3] - e[1]) > EXT_MAX || Math.abs(m.surf) > 4096) return null;
  const P = { id, gen: 2, rot: num(m.rot, 0) & 3, surf: m.surf, ext: [Math.min(e[0], e[2]), Math.min(e[1], e[3]), Math.max(e[0], e[2]), Math.max(e[1], e[3])],
    decks: [], byDeck: [null, null, null, null], bound: [Infinity, -Infinity, -Infinity, -Infinity], low: m.surf, wells: [], portals: [], halls: [],
    runs: [], stations: [], tanks: [], buds: [], v: 0 };
  for (const d of (Array.isArray(m.decks) ? m.decks : []).slice(0, 8)) {
    const k = d && deckN(d.id);
    if (!(k >= 1) || P.byDeck[k] || !fin(d.y0) || !fin(d.y1)) continue;
    if (Math.max(d.y0, d.y1) > m.surf + 16 || Math.min(d.y0, d.y1) < m.surf - 160) continue;     // (a deck far off its surface: junk)
    const dk = { id: k, y0: Math.min(d.y0, d.y1), y1: Math.max(d.y0, d.y1), name: DECK_NAMES[k], up: null, lo: null };
    P.decks.push(dk); P.byDeck[k] = dk;
  }
  P.decks.sort((a, b) => b.y0 - a.y0);                       // (top down)
  // each deck's lower bound (a y at or above it, and below the deck over it, is on it): halfway between its floor and
  // the ceiling of the deck under it; the surface from SURF_BAND under the surface's height. Each deck knows the decks
  // over and under it (the camera's hysteresis never keeps a deck once the eye stands in one of theirs)
  for (let i = 0; i < P.decks.length; i++) {
    const d = P.decks[i], lower = P.decks[i + 1];
    P.bound[d.id] = lower ? (d.y0 + lower.y1 + 1) / 2 : -Infinity;
    d.up = i > 0 ? P.decks[i - 1] : null; d.lo = lower || null;
    if (d.y0 < P.low) P.low = d.y0;
  }
  P.bound[0] = m.surf - SURF_BAND;
  // the plan's room: everything it draws lies within it (a box is clipped to it, a run point outside it dropped)
  const X = [P.ext[0] - GROW, P.low - 24, P.ext[1] - GROW, P.ext[2] + GROW, m.surf + 64, P.ext[3] + GROW];
  P.room = X;
  const deckList = (a) => { const f = [0, 0, 0, 0]; if (Array.isArray(a)) for (const v of a.slice(0, 8)) { const k = deckN(v); if (k >= 0) f[k] = 1; } return f; };
  for (const w of (Array.isArray(m.wells) ? m.wells : []).slice(0, MAX.wells)) {
    const box = w && clipBox(cleanBox(w.box), X), wid = w && str(w.id, 32);
    if (!box || !wid) continue;
    // its reach: down to the floor of the lowest deck it lists (the Paddock's light-shaft and the spire shaft run from
    // deck 1's ceiling to the surface - what stands on deck 1's floor under them is seen down them)
    const decks = deckList(w.decks);
    let lo = box[1];
    for (let k = 1; k <= 3; k++) if (decks[k] && P.byDeck[k] && P.byDeck[k].y0 - 1 < lo) lo = P.byDeck[k].y0 - 1;
    P.wells.push({ id: wid, box, decks, lo, seen: false });
  }
  for (const p of (Array.isArray(m.portals) ? m.portals : []).slice(0, MAX.portals)) {
    const box = p && clipBox(cleanBox(p.box), X), a = p && deckN(p.a), b = p && deckN(p.b);
    if (box && a >= 0 && b >= 0) P.portals.push({ id: str(p.id, 64), box, a, b });
  }
  for (const h of (Array.isArray(m.halls) ? m.halls : []).slice(0, MAX.halls)) {
    const box = h && clipBox(cleanBox(h.box), X);
    if (!box) continue;
    P.halls.push({ id: str(h.id, 64), name: str(h.name, 64) || str(h.id, 64), deck: deckN(h.deck), kind: str(h.kind, 16), box });
  }
  // runs: their points inside the room, each run at most RUN_LEN long and all of them RUN_TOTAL (cut where they reach it)
  let total = 0;
  for (const r of (Array.isArray(m.runs) ? m.runs : []).slice(0, MAX.runs)) {
    if (!r || !Array.isArray(r.pts) || total >= RUN_TOTAL) continue;
    const pts = [];
    let len = 0;
    for (const q of r.pts.slice(0, MAX.pts)) {
      const c = cleanPt(q);
      if (!c || !inRoom(c, X)) continue;
      const l = pts.length ? Math.hypot(c[0] - pts[pts.length - 1][0], c[1] - pts[pts.length - 1][1], c[2] - pts[pts.length - 1][2]) : 0;
      if (len + l > RUN_LEN || total + len + l > RUN_TOTAL) break;
      len += l; pts.push(c);
    }
    if (pts.length < 2) continue;
    total += len;
    P.runs.push({ id: str(r.id, 64), type: str(r.type, 16), deck: deckN(r.deck), decks: deckList(r.decks), r: Math.min(1.5, Math.max(0.02, num(r.r, 0.15))), pts });
  }
  for (const s of (Array.isArray(m.stations) ? m.stations : []).slice(0, MAX.stations)) {
    if (s && str(s.dev) && str(s.run)) P.stations.push({ dev: str(s.dev, 96), run: str(s.run, 64), s: Math.min(RUN_LEN, Math.max(0, num(s.s, 0))) });
  }
  for (const t of (Array.isArray(m.tanks) ? m.tanks : []).slice(0, MAX.tanks)) {
    const box = t && clipBox(cleanBox(t.box), X);
    // (a tank's bay is a few cells: a box larger than 8 across or 12 high is no bay)
    if (box && box[3] - box[0] < 8 && box[5] - box[2] < 8 && box[4] - box[1] < 12) P.tanks.push({ id: str(t.id, 64), kind: str(t.kind, 16), deck: deckN(t.deck), box });
  }
  for (const b of (Array.isArray(m.buds) ? m.buds : []).slice(0, MAX.buds)) {
    const a = b && cleanPt(b.a);
    if (!a || !inRoom(a, X) || !str(b.id)) continue;
    const kinds = Array.isArray(b.kinds) ? b.kinds.slice(0, MAX.kinds).map((k) => str(k, 24)).filter(Boolean) : [];
    P.buds.push({ id: str(b.id, 96), a, f: num(b.f, 0) & 3, deck: deckN(b.deck), kinds, gr: Math.min(1, Math.max(0, num(b.gr, 0))) });
  }
  return P;
}

// the deck of a height in a plan: 0 from SURF_BAND under the surface up, else the deck whose band holds it (the lowest
// deck below every band)
export function deckAtY(P, y) {
  if (!P || !fin(y)) return -1;
  if (y >= P.bound[0]) return 0;
  const D = P.decks;
  for (let i = 0; i < D.length; i++) if (y >= P.bound[D[i].id]) return D[i].id;
  return D.length ? D[D.length - 1].id : 0;
}
// the feet height of a deck (a marker set on that deck's map layer carries it: sim/travel.py set_marker keeps it for a
// place inside a v2 hive below its surface), or null for the surface / an unknown deck
export function markerY(P, deck) {
  const d = P && deck >= 1 && deck <= 3 ? P.byDeck[deck] : null;
  return d ? Math.floor(d.y0) : null;
}

// ------------------------------------------------------------------------------------------------- junctions (plaques)
// the rooms a plaque names (where a passage meets them) and the passages that meet them
const NAMED = { hall: 1, landing: 1, quarters: 1, mezzanine: 1, throat: 1, stair: 1, yard: 1 };
const PASSAGE = { corridor: 1, spoke: 1 };
// Where a passage (a corridor or a spoke) meets a named room of its deck - a hall, a landing, quarters, the Long Throat,
// a stair tower: a plaque hangs under the passage's ceiling just outside the room, facing back down the passage, naming
// the room (a stair tower's also the deck it leads to). [{at: [x, y, z] (the plaque's centre), dir: [dx, dz] (the way it
// faces), deck, name, key (its glyph word's key), room, other (the deck a stair leads to, or -1)}], one a room and
// passage, in a stable order. Pure: the map layer and the plaques both read it.
export function junctions(P) {
  if (P && P._jn) return P._jn;
  const out = [];
  if (!P || !Array.isArray(P.halls)) return out;
  P._jn = out;
  const portalOf = new Map();
  for (const p of P.portals) portalOf.set(p.id, p);
  const halls = P.halls;
  for (let i = 0; i < halls.length; i++) {
    const A = halls[i];
    if (!NAMED[A.kind]) continue;
    for (let j = 0; j < halls.length; j++) {
      const B = halls[j];
      if (!PASSAGE[B.kind] || B === A) continue;
      const a = A.box, b = B.box;
      // B's deck must be one of A's (a stair tower serves two decks: the passages of either meet it)
      const pt = A.kind === 'stair' ? portalOf.get(A.id) : null;
      if (pt ? (B.deck !== pt.a && B.deck !== pt.b) : B.deck !== A.deck) continue;
      // touching: overlapping or adjacent on every axis, B's floor within A's height
      if (b[0] > a[3] + 1 || b[3] < a[0] - 1 || b[2] > a[5] + 1 || b[5] < a[2] - 1 || b[1] > a[4] || b[4] < a[1]) continue;
      // the way out of A into B: toward B's middle, when it lies outside A on one axis (a passage inside a room: none)
      const mx = (b[0] + b[3] + 1) / 2, mz = (b[2] + b[5] + 1) / 2;
      let dx = 0, dz = 0;
      if (mx > a[3] + 1) dx = 1; else if (mx < a[0]) dx = -1;
      if (mz > a[5] + 1) dz = 1; else if (mz < a[2]) dz = -1;
      if ((dx === 0) === (dz === 0)) continue;                // (inside A, or off a corner: no doorway to name)
      // the plaque: on A's face, in the middle of the stretch B meets it, 0.2 m out into B, its top under B's ceiling
      let x, z;
      if (dx) { x = dx > 0 ? a[3] + 1 + 0.2 : a[0] - 0.2; z = (Math.max(a[2], b[2]) + Math.min(a[5], b[5]) + 1) / 2; }
      else { z = dz > 0 ? a[5] + 1 + 0.2 : a[2] - 0.2; x = (Math.max(a[0], b[0]) + Math.min(a[3], b[3]) + 1) / 2; }
      const top = Math.min(b[4] + 1, b[1] + 4.2), y = top - 0.3;
      if (y < b[1] + 2.2) continue;                            // (a passage too low to hang it over heads)
      const other = pt ? (B.deck === pt.a ? pt.b : pt.a) : -1;
      out.push({ at: [x, y, z], dir: [dx, dz], deck: B.deck, name: A.name, key: A.id, room: A.id, kind: A.kind, other, by: B.id });
    }
  }
  return out;
}

// The per-deck map layer of a plan (map.js draws it): the rooms of one deck by what they are - halls and the rest as
// boxes [x0, z0, x1 + 1, z1 + 1] with their names, the passages, the stair runs (with the decks they join), the wells
// that pass through this deck, the plaques (junctions) on it. Pure; the boxes are the plan's (world cells).
export function deckLayer(P, deck) {
  const L = { deck, name: DECK_NAMES[deck] || '', halls: [], passages: [], stairs: [], wells: [], plaques: [], shafts: [] };
  if (!P || !(deck >= 0 && deck <= 3)) return L;
  const r4 = (b) => [b[0], b[2], b[3] + 1, b[5] + 1];
  for (const h of P.halls) {
    if (h.deck !== deck || h.kind === 'shaft') continue;
    const e = { id: h.id, name: h.name, kind: h.kind, r: r4(h.box) };
    if (PASSAGE[h.kind]) L.passages.push(e);
    else if (h.kind === 'stair' || h.kind === 'shaft') continue;   // (the stair runs from the portals; shafts below)
    else if (h.kind !== 'alcove') L.halls.push(e);
  }
  // the shafts that pass through this deck's band (the Vital Column's core runs through all three)
  const D = P.byDeck[deck], lo = D ? D.y0 - 1 : P.bound[0], hi = D ? D.y1 + 1 : Infinity;
  for (const h of P.halls) if (h.kind === 'shaft' && h.box[1] <= hi && h.box[4] + 1 >= lo) L.shafts.push({ id: h.id, name: h.name, kind: h.kind, r: r4(h.box) });
  for (const p of P.portals) {
    if (p.a !== deck && p.b !== deck) continue;
    const h = P.halls.find((x) => x.id === p.id);
    L.stairs.push({ id: p.id, name: h ? h.name : p.id, r: r4(p.box), a: p.a, b: p.b, to: p.a === deck ? p.b : p.a, up: p.a < deck || p.b < deck });
  }
  for (const w of P.wells) if (w.decks[deck]) L.wells.push({ id: w.id, r: r4(w.box) });
  for (const j of junctions(P)) if (j.deck === deck) L.plaques.push(j);
  // the halls biggest first (the small ones drawn over them), the passages under both
  L.halls.sort((a, b) => (b.r[2] - b.r[0]) * (b.r[3] - b.r[1]) - (a.r[2] - a.r[0]) * (a.r[3] - a.r[1]));
  return L;
}

// The well a device of a kind that spans one (KIND.span: 'well' or 'column', CLIENT 3.1) is drawn through: of the wells
// that list its deck, the nearest whose footprint, grown by WELL_REACH, holds its anchor, its model's origin (the tile's
// g.ax: the Drover's hub under the light-shaft, the Spark Gallery's spire foot - devices.js keeps it as ox, oz) or its
// middle (mid), the device standing anywhere from that deck's floor up to the well's top; or null
export function spanWell(P, deck, dev, x, y, z) {
  if (!P || !(deck >= 0 && deck <= 3)) return null;
  let best = null, bd = Infinity;
  const mid = dev && dev.mid, ox = dev && fin(dev.ox) ? dev.ox : NaN, oz = dev && fin(dev.oz) ? dev.oz : NaN;
  for (const w of P.wells) {
    const b = w.box;
    if (!w.decks[deck] || y < w.lo - 0.5 || y > b[4] + 2) continue;
    let d = boxDistXZ(b, x, z);
    if (ox === ox && oz === oz) d = Math.min(d, boxDistXZ(b, ox, oz));
    if (mid && fin(mid.x) && fin(mid.z)) d = Math.min(d, boxDistXZ(b, mid.x, mid.z));
    if (d <= WELL_REACH && d < bd) { bd = d; best = w; }
  }
  return best;
}

// ------------------------------------------------------------------------------------------------- the culling
export class Decks {
  constructor(game, hub) {
    this.game = game;
    this.hub = hub;
    this.plans = new Map();          // hive id -> clean plan
    this.list = [];                  // the same, in an array (the frame's loops)
    this.version = 0;                // bumped whenever a plan arrives or goes (devices re-read their deck)
    this.cur = null;                 // the camera's hive (a plan), or null: nothing culled
    this.deck = -1;                  // the camera's deck in it (0-3), -1 with none
    this.see = new Uint8Array(4);    // the decks it sees
    this.wellDeck = new Uint8Array(4);  // decks listed by a well it sees
    this.free = true;                // nothing culled at all (no plan near, or the overseer camera)
    this.cx = 0; this.cy = 0; this.cz = 0;
  }

  // ---------------------------------------------------------------------------------------------- messages
  onMsg(m) {
    if (m && m.kind === 'plan') this.onPlan(m);
  }
  // a plan message: kept (a newer one replaces the hive's), the devices told to read their deck again
  onPlan(m) {
    const P = cleanPlan(m);
    if (!P) return null;
    const old = this.plans.get(P.id);
    P.v = old ? old.v + 1 : 1;
    this.plans.set(P.id, P);
    this.list = [...this.plans.values()];
    this.version++;
    if (this.cur && this.cur.id === P.id) this.cur = P;
    return P;
  }
  forget(id) {
    if (!this.plans.delete(String(id))) return;
    this.list = [...this.plans.values()];
    this.version++;
    if (this.cur && this.cur.id === String(id)) this.cur = null;
  }
  plan(id) { return this.plans.get(String(id)) || null; }
  // the plan whose extent (grown by pad) holds (x, z), the nearest by its middle when several do
  planAt(x, z, pad = 0) {
    const L = this.list;
    let best = null, bd = Infinity;
    for (let i = 0; i < L.length; i++) {
      const e = L[i].ext;
      if (x < e[0] - pad || x > e[2] + 1 + pad || z < e[1] - pad || z > e[3] + 1 + pad) continue;
      const mx = (e[0] + e[2]) / 2 - x, mz = (e[1] + e[3]) / 2 - z, d = mx * mx + mz * mz;
      if (d < bd) { bd = d; best = L[i]; }
    }
    return best;
  }

  // ---------------------------------------------------------------------------------------------- the frame
  // the camera's hive, deck, the decks and wells it sees (a few comparisons; nothing made). Called by the device
  // manager every frame (D.decks.update) and by the hub when there is no manager.
  update(cam) {
    const g = this.game, see = this.see, wd = this.wellDeck;
    see[0] = see[1] = see[2] = see[3] = 0; wd[0] = wd[1] = wd[2] = wd[3] = 0;
    const adm = g && g.admin;
    const p = cam && cam.position;
    if (!p || !fin(p.x) || !fin(p.y) || !fin(p.z) || (adm && adm.camOn) || !this.list.length) {
      this.cur = null; this.deck = -1; this.free = true;
      return;
    }
    this.free = false;
    const x = p.x, y = p.y, z = p.z;
    this.cx = x; this.cy = y; this.cz = z;
    const P = this.planAt(x, z, EXT_PAD);
    if (P !== this.cur) { this.cur = P; this.deck = -1; }
    if (!P) return;
    // the camera's deck (CLIENT 3.7: kept while y0 - 2.5 <= y <= y1 + 2.5 - but never once the eye stands in another
    // deck's own space: at or above the floor of the deck over it, under the ceiling of the deck below it, under the top
    // deck's ceiling for the surface. Only the slab between two decks keeps the deck it came from: a crouched eye that
    // steps off a stair onto a deck is on that deck)
    let d = this.deck;
    if (d === 0) { const T = P.decks.length ? P.decks[0] : null; if (y < P.bound[0] - DECK_HYST || (T !== null && y < T.y1 + 1)) d = -1; }
    else if (d >= 1) {
      const D = P.byDeck[d];
      if (!D || y < D.y0 - DECK_HYST || y > D.y1 + DECK_HYST || y >= P.bound[0] + 0.5 || (D.up !== null && y >= D.up.y0) || (D.lo !== null && y < D.lo.y1 + 1)) d = -1;
    }
    if (d < 0) d = deckAtY(P, y);
    this.deck = d;
    see[d] = 1;
    const pt = P.portals;
    for (let i = 0; i < pt.length; i++) if (inBox(pt[i].box, x, y, z, PORTAL_PAD, PORTAL_PAD)) { see[pt[i].a] = 1; see[pt[i].b] = 1; }
    const W = P.wells;
    for (let i = 0; i < W.length; i++) {
      const w = W[i], b = w.box;
      let on = inBox(b, x, y, z, WELL_IN, WELL_IN);
      if (!on && (w.decks[d] || (d === 0 && b[4] + 1 >= P.surf - WELL_OPEN))) {
        // (the distance across written out: a number a call returned would be made on the heap)
        const dx = x < b[0] ? b[0] - x : x > b[3] + 1 ? x - b[3] - 1 : 0, dz = z < b[2] ? b[2] - z : z > b[5] + 1 ? z - b[5] - 1 : 0;
        on = dx * dx + dz * dz <= WELL_NEAR * WELL_NEAR;
      }
      w.seen = on;
      if (on) for (let k = 0; k < 4; k++) if (w.decks[k]) wd[k] = 1;
    }
  }

  // a device's plan, deck and well (kept on its record, read again when the plans change - and, for a kind that spans a
  // well, when its tile's geometry or facing moves its model): -1 for a device of no planned hive (never culled - N-1's
  // null, as a number the manager keeps)
  _dev(dev) {
    const K = dev.K, span = !!(K && K.span);
    if (dev._dkV === this.version && (!span || (dev._dkG === dev.g && dev._dkF === dev.f))) return;
    dev._dkV = this.version; dev._dkG = dev.g; dev._dkF = dev.f;
    const pos = dev.pos;
    let P = null, dk = -1, wl = null;
    if (Array.isArray(pos) && fin(pos[0]) && fin(pos[1]) && fin(pos[2])) {
      const x = pos[0] + 0.5, y = pos[1] + 0.5, z = pos[2] + 0.5;
      P = this.planAt(x, z, 1);
      if (P) {
        dk = deckAtY(P, y);
        for (const w of P.wells) if (inBox(w.box, x, y, z, WELL_DEV, 1)) { wl = w; break; }
        if (!wl && span && dk >= 0) wl = spanWell(P, dk, dev, x, y, z);
      }
    }
    dev._dkP = P; dev._dk = dk; dev._dkW = wl;
  }
  deckOf(dev) { if (!dev) return -1; this._dev(dev); return dev._dk; }
  wellOf(dev) { if (!dev) return null; this._dev(dev); return dev._dkW ? dev._dkW.id : null; }
  // CLIENT 3.7's visible(dev): nothing culled without a plan or under the overseer camera; a device of the camera's hive
  // on a deck it sees, or in a well it sees; of another planned hive only on the surface
  visible(dev) {
    if (!dev || this.free) return true;
    this._dev(dev);
    const P = dev._dkP;
    if (!P) return true;
    if (P !== this.cur) return dev._dk === 0;
    return this.see[dev._dk] === 1 || (dev._dkW !== null && dev._dkW.seen === true);
  }
  // a deck's batches (devices.js: one batch per kind and deck) drawn: every deck without a plan near; else the decks the
  // camera sees or sees through a well
  deckSeen(deck) {
    if (this.free || !(deck >= 0)) return true;
    if (!this.cur) return deck === 0;
    return this.see[deck] === 1 || this.wellDeck[deck] === 1;
  }
  // what is drawn for a plan's deck (the conduits, tanks, buds and plaques of that deck): as a device there
  seenIn(P, deck) {
    if (this.free || !P) return true;
    if (P !== this.cur) return deck === 0;
    return this.see[deck] === 1 || this.wellDeck[deck] === 1;
  }
  // CLIENT 3.7's hides(x, y, z) for the people (feet at y): inside a planned hive, on a deck the camera does not see
  // and not in a well it sees (or, in a hive the camera is not in, below its surface)
  hides(x, y, z) {
    if (this.free || !fin(x) || !fin(y) || !fin(z)) return false;
    _hv.x = x; _hv.y = y; _hv.z = z;
    return this.hidesV(_hv);
  }
  // the same for a point's object {x, y, z} (a frame's way: no number handed to the call)
  hidesV(v) {
    if (!v) return false;
    const x = v.x, y = v.y, z = v.z;                    // (no default through a ?: - that boxes the number)
    if (this.free || !fin(x) || !fin(y) || !fin(z)) return false;
    // (the plan, the deck and the wells worked out here: a frame's call hands on no number)
    const L = this.list;
    let P = null, bd = Infinity;
    for (let i = 0; i < L.length; i++) {
      const e = L[i].ext;
      if (x < e[0] - 1 || x > e[2] + 2 || z < e[1] - 1 || z > e[3] + 2) continue;
      const mx = (e[0] + e[2]) / 2 - x, mz = (e[1] + e[3]) / 2 - z, dd = mx * mx + mz * mz;
      if (dd < bd) { bd = dd; P = L[i]; }
    }
    if (!P) return false;
    const by = y + 0.9, Dk = P.decks;
    let d = 0;
    if (by < P.bound[0]) { d = Dk.length ? Dk[Dk.length - 1].id : 0; for (let i = 0; i < Dk.length; i++) if (by >= P.bound[Dk[i].id]) { d = Dk[i].id; break; } }
    if (P !== this.cur) return d !== 0;
    if (this.see[d] === 1) return false;
    // in a well the camera sees: inside its box (grown by 0.5 m), or below it down to the floor of the decks it lists
    // within WELL_REACH of its footprint (what is seen down the shaft from its top)
    const W = P.wells;
    for (let i = 0; i < W.length; i++) {
      const w = W[i], b = w.box;
      if (w.seen !== true || by > b[4] + 1.5 || by < w.lo - 0.5) continue;
      // (two tests written out: a margin chosen by ?: would be a number made on the heap)
      if (by >= b[1] - 0.5) { if (x >= b[0] - 0.5 && x <= b[3] + 1.5 && z >= b[2] - 0.5 && z <= b[5] + 1.5) return false; }
      else if (x >= b[0] - WELL_REACH && x <= b[3] + 1 + WELL_REACH && z >= b[2] - WELL_REACH && z <= b[5] + 1 + WELL_REACH) return false;
    }
    return true;
  }
  visibleAt(x, y, z) { return !this.hides(x, y, z); }
  // how many deck boundaries lie between the camera and a point (fx.js's -9 dB a boundary), 0 without a plan
  deckSteps(x, y, z) {
    if (this.free || !this.cur || !fin(y)) return 0;
    const P = this.planAt(x, z, 1);
    if (P !== this.cur) return 0;
    const d = deckAtY(P, y);
    return d < 0 || this.deck < 0 ? 0 : Math.abs(d - this.deck);
  }

  dispose() { this.plans.clear(); this.list = []; this.cur = null; this.free = true; this.version++; }
}
