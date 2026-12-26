// Block shapes shared by the physics (main thread) and the mesher (worker).
// collisionBoxes() mirrors sentient/world/blocks.py collision_boxes() exactly, so the
// first-person controller collides like the server and NPCs do.

export const N = 0, E = 1, S = 2, W = 3;
export const WORLD_H = 192;            // the height of the world in blocks (sentient/world/chunk.py H)
export const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
export const PANEL = 3 / 16;

// tables filled by setup(): indexed by block id
export const T = {
  n: 0, shape: [], solid: null, opaque: null, light: null, pass: null, fenceLike: null, liquid: null, replaceable: null,
  climb: null, leaves: null, name: [], tint: null, station: null, furniture: [], cross: null,
  pane: null,       // a pane of glass: a shot goes through it (web/js/player.js, weapons/index.js), as it does on the server
  kit: [],          // the kind of a kit piece (sentient/world/kit.py), or null
  vt: [],           // ... and what its variant says: a people and class, a material, a colour, a dish...
  boxes: [],        // ... its collision boxes, facing north
  tall: null,       // ... two cells high: it stands in its own cell and the one above it
  top: null,        // the height (in sixteenths) of the surface things stand on: a table's top, a slab's; 16 where nothing says less
  mount: [], conn: [], pair: null, wall: null,
};

const PANE = /^((hex_|stained_)?glass(_tinted|_blue|_teal|_railing)?|window_frame|steel_window)$/;

export function setup(blocks) {
  const n = blocks.length;
  T.n = n;
  T.shape = blocks.map((b) => b.shape);
  T.name = blocks.map((b) => b.name);
  T.furniture = blocks.map((b) => b.furniture);
  T.solid = new Uint8Array(n); T.opaque = new Uint8Array(n); T.light = new Uint8Array(n); T.pass = new Uint8Array(n);
  T.fenceLike = new Uint8Array(n); T.liquid = new Uint8Array(n); T.wet = new Uint8Array(n); T.replaceable = new Uint8Array(n); T.climb = new Uint8Array(n);
  T.kit = blocks.map((b) => b.kit || null);
  T.model = blocks.map((b) => (b.station ? 'st_' + b.name : b.shape === 'bed' ? 'bed' : null));      // older blocks drawn by a model (kit/old.js)
  T.bedCol = blocks.map((b) => (b.shape === 'bed' ? b.color : null));
  T.vt = blocks.map((b) => b.vt || 'style');
  T.boxes = blocks.map((b) => b.boxes || null);
  T.mount = blocks.map((b) => b.mount || null);
  T.conn = blocks.map((b) => b.conn || '');
  T.tall = new Uint8Array(n); T.top = new Uint8Array(n).fill(16); T.pair = new Uint16Array(n); T.wall = new Uint8Array(n);
  T.leaves = new Uint8Array(n); T.tint = new Uint8Array(n); T.station = new Uint8Array(n); T.cross = new Uint8Array(n); T.pane = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    const b = blocks[i];
    T.solid[i] = b.solid ? 1 : 0;
    T.opaque[i] = b.opaque ? 1 : 0;
    T.light[i] = b.light || 0;
    T.pass[i] = b.pass === 'opaque' ? 1 : b.pass === 'cutout' ? 2 : b.pass === 'blend' ? 3 : 0;
    T.fenceLike[i] = ['fence', 'wall', 'pane', 'gate'].includes(b.shape) ? 1 : 0;
    T.liquid[i] = b.shape === 'liquid' || b.wet ? 1 : 0;        // (what grows under water stands in it: its cell is water)
    T.wet[i] = b.wet ? 1 : 0;
    T.replaceable[i] = b.replaceable ? 1 : 0;
    T.climb[i] = b.climb ? 1 : 0;
    T.leaves[i] = (b.tags || []).includes('leaves') ? 1 : 0;
    T.tint[i] = b.tint === 'grass' ? 1 : b.tint === 'foliage' ? 2 : b.tint === 'water' ? 3 : 0;
    T.station[i] = b.station ? 1 : 0;
    T.cross[i] = ['cross', 'crop'].includes(b.shape) ? 1 : 0;
    T.pane[i] = PANE.test(b.name) ? 1 : 0;
    T.tall[i] = b.tall ? 1 : 0;
    T.pair[i] = b.pair || 0;
    if (b.shape === 'kit') T.top[i] = b.mount === 'floor' && b.boxes ? Math.min(16, Math.round(b.top || 16)) : 16;
    else if (b.shape === 'chest') T.top[i] = 14;
    T.wall[i] = b.fin || 0;            // a wall or floor whose room side can be finished (blocks.py FINISHABLE); 2: an inner wall, finished all round
  }
}

function sideBox(side, thick) {
  if (side === N) return [0, 0, 0, 1, 1, thick];
  if (side === S) return [0, 0, 1 - thick, 1, 1, 1];
  if (side === E) return [1 - thick, 0, 0, 1, 1, 1];
  return [0, 0, 0, thick, 1, 1];
}

// the half of a cell against one of its sides, between two heights; and the space two boxes share
function half(side, y0, y1) {
  if (side === N) return [0, y0, 0, 1, y1, 0.5];
  if (side === S) return [0, y0, 0.5, 1, y1, 1];
  if (side === E) return [0.5, y0, 0, 1, y1, 1];
  return [0, y0, 0, 0.5, y1, 1];
}
const meet = (a, b) => [Math.max(a[0], b[0]), Math.max(a[1], b[1]), Math.max(a[2], b[2]), Math.min(a[3], b[3]), Math.min(a[4], b[4]), Math.min(a[5], b[5])];

// boxes given facing north, turned to a facing (sentient/world/kit.py kit_boxes: the same)
export function turnBoxes(bx, f) {
  if (!f || !bx) return bx || [];
  return bx.map(([x0, y0, z0, x1, y1, z1]) => (f === 1 ? [1 - z1, y0, x0, 1 - z0, y1, x1] : f === 2 ? [1 - x1, y0, 1 - z1, 1 - x0, y1, 1 - z0] : [z0, y0, 1 - x1, z1, y1, 1 - x0]));
}

export function connects(nid) {
  if (nid <= 0 || nid >= T.n) return false;
  if (T.fenceLike[nid]) return true;
  return T.opaque[nid] && (T.shape[nid] === 'cube' || T.shape[nid] === 'station');
}

const FULL = [[0, 0, 0, 1, 1, 1]];
const cache = new Map();
const tops = new Map();

// how far below the top of its cell the surface of what is there lies, in sixteenths: a cup set on a table is drawn that much
// lower (kit pieces mounted on "top": their cell is the one above).  0 on a full block, and where there is nothing to stand on
export function sinkInto(id, meta) {
  if (!id || !T.solid[id] || T.tall[id]) return 0;
  const key = id * 256 + (meta & 255);
  let r = tops.get(key);
  if (r === undefined) {
    let hi = 0;
    if (T.kit[id]) hi = T.top[id] / 16;
    else if (!T.fenceLike[id]) for (const b of collisionBoxes(id, meta, null)) hi = Math.max(hi, b[4]);
    r = hi > 0 && hi < 1 ? Math.round((1 - hi) * 16) : 0;
    tops.set(key, r);
  }
  return r;
}

// nb(dx, dz) -> neighbour block id at the same y (fence connections)
export function collisionBoxes(id, meta, nb) {
  if (!T.solid[id]) return [];
  const sh = T.shape[id];
  if (sh === 'cube' || sh === 'station') return FULL;
  if (T.fenceLike[id] && sh !== 'gate') return fenceBoxes(id, sh, nb);
  const key = id * 256 + (meta & 255);
  let r = cache.get(key);
  if (r) return r;
  r = computeBoxes(id, sh, meta);
  cache.set(key, r);
  return r;
}

function fenceBoxes(id, sh, nb) {
  let a, b, hh;
  if (sh === 'fence') { a = 6 / 16; b = 10 / 16; hh = 1.5; }
  else if (sh === 'wall') { a = 4 / 16; b = 12 / 16; hh = 1.5; }
  else { a = 7 / 16; b = 9 / 16; hh = 1.0; }
  const boxes = [[a, 0, a, b, hh, b]];
  if (nb) {
    if (connects(nb(0, -1))) boxes.push([a, 0, 0, b, hh, a]);
    if (connects(nb(0, 1))) boxes.push([a, 0, b, b, hh, 1]);
    if (connects(nb(1, 0))) boxes.push([b, 0, a, 1, hh, b]);
    if (connects(nb(-1, 0))) boxes.push([0, 0, a, a, hh, b]);
  }
  return boxes;
}

function computeBoxes(id, sh, meta) {
  switch (sh) {
    case 'kit': return turnBoxes(T.boxes[id], meta & 3);
    case 'hull': return T.boxes[id] || [];                        // (a machine of a reclamation plant, a belt: blocks.py PLANT_BLOCKS)
    case 'slab': return (meta & 1) ? [[0, 0.5, 0, 1, 1, 1]] : [[0, 0, 0, 1, 0.5, 1]];
    case 'stairs': {
      const f = meta & 3, up = meta & 4;
      const y0 = up ? 0.5 : 0, y1 = up ? 1 : 0.5, sy0 = up ? 0 : 0.5, sy1 = up ? 0.5 : 1;
      const base = [0, y0, 0, 1, y1, 1];
      const step = half(f, sy0, sy1), corner = (meta >> 3) & 7;
      if (corner === 0 || corner > 4) return [base, step];
      const side = half((f + (corner & 1 ? 3 : 1)) & 3, sy0, sy1);
      if (corner > 2) return [base, meet(step, side)];                    // an outer corner: the quarter both halves share
      return [base, step, meet(half((f + 2) & 3, sy0, sy1), side)];       // an inner one: the step and the quarter behind it
    }
    case 'farmland': return [[0, 0, 0, 1, 15 / 16, 1]];
    case 'carpet': return [[0, 0, 0, 1, 1 / 16, 1]];
    case 'plate': return [[0, 0, 0, 1, 3 / 16, 1]];               // the NPC Display Stand (blocks.py: the same box)
    case 'layer': { const hh = (meta & 7) / 8; return hh <= 0 ? [] : [[0, 0, 0, 1, hh, 1]]; }
    case 'bed': return [[0, 0, 0, 1, 9 / 16, 1]];
    case 'chest': return [[1 / 16, 0, 1 / 16, 15 / 16, 14 / 16, 15 / 16]];
    case 'table': {
      const t = 2 / 16;
      return [[0, 13 / 16, 0, 1, 1, 1], [0, 0, 0, t, 13 / 16, t], [1 - t, 0, 0, 1, 13 / 16, t], [0, 0, 1 - t, t, 13 / 16, 1], [1 - t, 0, 1 - t, 1, 13 / 16, 1]];
    }
    case 'chair': case 'pew': case 'sofa': {
      const f = meta & 3;
      const seat = sh === 'chair' ? [1 / 16, 0, 1 / 16, 15 / 16, 0.5, 15 / 16] : [0, 0, 0, 1, 0.5, 1];
      const bx = sideBox((f + 2) % 4, 3 / 16);
      const back = [bx[0], 0.5, bx[2], bx[3], sh !== 'sofa' ? 1.0 : 0.875, bx[5]];
      return [seat, back];
    }
    case 'stool': return [[3 / 16, 0, 3 / 16, 13 / 16, 10 / 16, 13 / 16]];
    case 'bench': return [[0, 0, 2 / 16, 1, 0.5, 14 / 16]];
    case 'toilet': return [[3 / 16, 0, 3 / 16, 13 / 16, 12 / 16, 13 / 16]];
    case 'bathtub': return [[0, 0, 0, 1, 10 / 16, 1]];
    case 'cactus': return [[1 / 16, 0, 1 / 16, 15 / 16, 1, 15 / 16]];
    case 'lamp_post': case 'pole': case 'signal': return [[6 / 16, 0, 6 / 16, 10 / 16, 1, 10 / 16]];
    case 'brazier': case 'campfire': return [[2 / 16, 0, 2 / 16, 14 / 16, 12 / 16, 14 / 16]];
    case 'potted': return [[5 / 16, 0, 5 / 16, 11 / 16, 7 / 16, 11 / 16]];
    case 'gravestone': {
      const f = meta & 3;
      return (f === N || f === S) ? [[2 / 16, 0, 6 / 16, 14 / 16, 15 / 16, 10 / 16]] : [[6 / 16, 0, 2 / 16, 10 / 16, 15 / 16, 14 / 16]];
    }
    case 'pipe': {
      const ax = meta & 3, a = 5 / 16, b = 11 / 16;
      if (ax === 1) return [[0, a, a, 1, b, b]];
      if (ax === 2) return [[a, a, 0, b, b, 1]];
      return [[a, 0, a, b, 1, b]];
    }
    case 'ladder': return [sideBox((meta + 2) & 3, PANEL)];
    case 'door': {
      const f = meta & 3;
      if (meta & 4) return [sideBox((f + ((meta & 8) ? 1 : 3)) % 4, PANEL)];
      return [sideBox(f, PANEL)];
    }
    case 'floodgate': return (meta & 4) ? [] : FULL;
    case 'gate': {
      if (meta & 4) return [];
      if (meta & 1) return [[6 / 16, 0, 0, 10 / 16, 1.5, 1]];
      return [[0, 0, 6 / 16, 1, 1.5, 10 / 16]];
    }
    default: return [];
  }
}

// A sign by its meta (bits 0-1: the way its lettering faces, N E S W; bit 2 (4): standing on a post; bit 3 (8):
// hanging from what is above; neither: on the wall behind it), in block units: the board (always 16 x 10 sixteenths,
// the shape of its lettering, signtext.js), the post or the two cords, and the board's faces that carry the lettering
// (0 bottom, 1 top, 2 north -z, 3 south +z, 4 west -x, 5 east +x): the front of a wall sign, both sides of the others.
export const SIGN_FACE = [2, 5, 3, 4];
export function signParts(meta) {
  const f = meta & 3;
  const alongX = f === N || f === S;               // facing north or south: the board runs along x
  const box = (a0, a1, t0, t1, y0, y1) => (alongX ? [a0, y0, t0, a1, y1, t1] : [t0, y0, a0, t1, y1, a1]);
  if (meta & 12) {
    const stand = !!(meta & 4);
    const y0 = stand ? 6 / 16 : 2 / 16, y1 = y0 + 10 / 16;
    const parts = stand ? [box(7 / 16, 9 / 16, 7 / 16, 9 / 16, 0, y0)]
      : [box(2 / 16, 3 / 16, 7 / 16, 9 / 16, y1, 1), box(13 / 16, 14 / 16, 7 / 16, 9 / 16, y1, 1)];
    return { board: box(0, 1, 7 / 16, 9 / 16, y0, y1), parts, text: [SIGN_FACE[f], SIGN_FACE[(f + 2) & 3]], kind: stand ? 'standing' : 'hanging' };
  }
  const bx = sideBox((f + 2) & 3, 1 / 16);         // a board a sixteenth thick against the wall behind it
  return { board: [bx[0], 4 / 16, bx[2], bx[3], 14 / 16, bx[5]], parts: [], text: [SIGN_FACE[f]], kind: 'wall' };
}

export function topHeight(id, meta) {
  const b = collisionBoxes(id, meta, null);
  if (!b.length) return null;
  let m = 0;
  for (const x of b) if (x[4] > m) m = x[4];
  return m;
}

// Boxes used for drawing (visual geometry). Shapes without collision get their own visual boxes.
export function visualBoxes(id, meta, nb) {
  const sh = T.shape[id];
  switch (sh) {
    case 'torch': {
      if ((meta & 7) === 4) return [[7 / 16, 0, 7 / 16, 9 / 16, 10 / 16, 9 / 16]];
      // wall torch: leans out from the wall behind it (meta = direction it faces, away from the wall)
      return null; // drawn tilted by the mesher
    }
    case 'lantern': return [[5 / 16, 0, 5 / 16, 11 / 16, 8 / 16, 11 / 16], [7 / 16, 8 / 16, 7 / 16, 9 / 16, 1, 9 / 16]];
    // hangs from the ceiling: a chain or cord from the top of the cell down to the lamp
    // meta bit 4: standing on what is below it (a lantern on a post) instead of hanging from what is above
    case 'hanging': if (meta & 4) return T.name[id] === 'paper_lantern'
      ? [[6 / 16, 0, 6 / 16, 10 / 16, 1 / 16, 10 / 16], [4 / 16, 1 / 16, 4 / 16, 12 / 16, 11 / 16, 12 / 16], [6 / 16, 11 / 16, 6 / 16, 10 / 16, 12 / 16, 10 / 16]]
      : [[6 / 16, 0, 6 / 16, 10 / 16, 1 / 16, 10 / 16], [5 / 16, 1 / 16, 5 / 16, 11 / 16, 9 / 16, 11 / 16], [7.5 / 16, 9 / 16, 7.5 / 16, 8.5 / 16, 12 / 16, 8.5 / 16]];
      return T.name[id] === 'paper_lantern'
      ? [[7.5 / 16, 13 / 16, 7.5 / 16, 8.5 / 16, 1, 8.5 / 16], [4 / 16, 3 / 16, 4 / 16, 12 / 16, 13 / 16, 12 / 16], [6 / 16, 2 / 16, 6 / 16, 10 / 16, 3 / 16, 10 / 16]]
      : [[7.5 / 16, 10 / 16, 7.5 / 16, 8.5 / 16, 1, 8.5 / 16], [5 / 16, 2 / 16, 5 / 16, 11 / 16, 10 / 16, 11 / 16], [6 / 16, 1 / 16, 6 / 16, 10 / 16, 2 / 16, 10 / 16]];
    case 'cup': return [[6 / 16, 0, 6 / 16, 10 / 16, 5 / 16, 10 / 16], [10 / 16, 1 / 16, 7.5 / 16, 11.5 / 16, 4 / 16, 8.5 / 16]];
    // builders' scaffolding: four corner poles and a rail round the top (people climb up inside it)
    case 'scaffold': return [[0, 0, 0, 2 / 16, 1, 2 / 16], [14 / 16, 0, 0, 1, 1, 2 / 16], [0, 0, 14 / 16, 2 / 16, 1, 1], [14 / 16, 0, 14 / 16, 1, 1, 1],
      [2 / 16, 14 / 16, 0, 14 / 16, 1, 2 / 16], [2 / 16, 14 / 16, 14 / 16, 14 / 16, 1, 1], [0, 14 / 16, 2 / 16, 2 / 16, 1, 14 / 16], [14 / 16, 14 / 16, 2 / 16, 1, 1, 14 / 16]];
    case 'pole': return [[6 / 16, 0, 6 / 16, 10 / 16, 1, 10 / 16]];
    case 'campfire': return null;  // logs and flames drawn by the mesher
    case 'signal': return null;    // post and signal head drawn by the mesher
    case 'candle': return [[7 / 16, 0, 7 / 16, 9 / 16, 6 / 16, 9 / 16]];
    case 'chain': return [[7.5 / 16, 0, 7.5 / 16, 8.5 / 16, 1, 8.5 / 16]];
    case 'sign': { const sp = signParts(meta); return [sp.board, ...sp.parts]; }
    case 'painting': case 'banner': case 'vine': {
      const f = meta & 3;
      const bx = sideBox((f + 2) & 3, 1 / 16);
      return [[bx[0], sh === 'banner' ? 0 : 0.0, bx[2], bx[3], 1, bx[5]]];
    }
    case 'lily': return [[0, 0, 0, 1, 1 / 32, 1]];
    // the thinnest snow (meta 0) has no collision but must still be seen: a dusting 1/16 high
    case 'layer': { const hh = (meta & 7) / 8; return [[0, 0, 0, 1, hh > 0 ? hh : 1 / 16, 1]]; }
    case 'liquid': return null;
    case 'cross': case 'crop': return null;
    case 'none': return [];
    default: {
      const c = collisionBoxes(id, meta, nb);
      return c;
    }
  }
}

// ---- the six faces of a box, as the mesher builds them and as a block by itself shows them (blockmodel.js):
// 0 bottom, 1 top, 2 north (-z), 3 south (+z), 4 west (-x), 5 east (+x)
export const NORMALS = [[0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0]];
// corners per face: [x, y, z, su, sv] with su/sv = sign along the face's u/v axis for AO sampling
// order is counter-clockwise when looking at the face from outside
export const FACE_CORNERS = [
  [[0, 0, 1, -1, 1], [0, 0, 0, -1, -1], [1, 0, 0, 1, -1], [1, 0, 1, 1, 1]],          // bottom (-y)
  [[0, 1, 0, -1, -1], [0, 1, 1, -1, 1], [1, 1, 1, 1, 1], [1, 1, 0, 1, -1]],          // top (+y)
  [[1, 0, 0, 1, -1], [0, 0, 0, -1, -1], [0, 1, 0, -1, 1], [1, 1, 0, 1, 1]],          // north (-z)
  [[0, 0, 1, -1, -1], [1, 0, 1, 1, -1], [1, 1, 1, 1, 1], [0, 1, 1, -1, 1]],          // south (+z)
  [[0, 0, 0, -1, -1], [0, 0, 1, 1, -1], [0, 1, 1, 1, 1], [0, 1, 0, -1, 1]],          // west (-x)
  [[1, 0, 1, 1, -1], [1, 0, 0, -1, -1], [1, 1, 0, -1, 1], [1, 1, 1, 1, 1]],          // east (+x)
];
// where in a texture (0..16, v downwards) a corner of a face lies: every side the right way up, u to the reader's right
export function uvFor(f, px, py, pz) {
  switch (f) {
    case 0: return [px * 16, (1 - pz) * 16];
    case 1: return [px * 16, pz * 16];
    case 2: return [(1 - px) * 16, (1 - py) * 16];
    case 3: return [px * 16, (1 - py) * 16];
    case 4: return [pz * 16, (1 - py) * 16];
    default: return [(1 - pz) * 16, (1 - py) * 16];
  }
}
