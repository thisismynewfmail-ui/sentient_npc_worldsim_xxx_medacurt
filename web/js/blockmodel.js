// An ordinary block by itself: what the hand holds, what lies on the ground, what stands on a tray - and, for whatever is not a
// whole cube, its picture in the pack.  It is the block the mesher builds in the world (mesher_worker.js): the same boxes
// (shapes.js), the same texture on the same side, the same way up (FACE_CORNERS, uvFor) - put down as the kit's models are
// (kit/model.js), so that kit/picture.js makes a mesh or a picture of either.  Its front - a stove's door, the seat of a chair -
// is its north side, as theirs is.
import { T, visualBoxes, signParts, NORMALS, FACE_CORNERS, uvFor } from './shapes.js';
import { REG } from './reg.js';

// flat things keep their flat picture (sprites.js blockIcon): plants, a ladder, a torch, a door...
const FLAT = new Set(['cross', 'crop', 'torch', 'lantern', 'candle', 'ladder', 'potted', 'chain', 'painting', 'banner', 'vine', 'lily', 'pane', 'door', 'brazier', 'hanging', 'cup', 'campfire',
  'scaffold', 'liquid', 'none', 'kit']);

// is there a model of it (the shapes the world makes of boxes; not the kit's, which have their own)
export function hasBlockModel(id) { const b = REG && REG.blocks[id]; return !!b && !FLAT.has(b.shape) && !!T.shape && listOf(id).length > 0; }

// its boxes as it stands alone, front to the north: [x0, y0, z0, x1, y1, z1, own]; own: {tex: which of its textures, glow} for a box
// that has one of its own (the numbers are the mesher's)
function listOf(id) {
  const sh = T.shape[id], u = (v) => v / 16;
  switch (sh) {
    case 'cube': case 'station': return [[0, 0, 0, 1, 1, 1]];
    case 'stairs': return visualBoxes(id, 2, null);                                              // (going up away from you)
    case 'fence': case 'wall': return visualBoxes(id, 0, (dx) => (dx ? id : 0));                 // (a length of it, not the one post)
    case 'layer': return visualBoxes(id, 2, null);
    case 'sign': { const s = signParts(4); return [s.board, ...s.parts]; }
    case 'floodgate': return [[0, 0, 0, 1, 1, 1]];
    case 'plate': {
      const side = { tex: 'side', every: true }, top = { tex: 'top', every: true }, lit = { tex: 'front', every: true, glow: true };
      return [[0, 0, 0, 1, u(2), 1, side], [u(1), u(2), u(1), u(15), u(3), u(15), top], [u(1), u(3), u(1), u(3), u(4), u(3), lit], [u(13), u(3), u(1), u(15), u(4), u(3), lit],
        [u(1), u(3), u(13), u(3), u(4), u(15), lit], [u(13), u(3), u(13), u(15), u(4), u(15), lit], [u(6), u(3), u(6), u(10), u(3.5), u(10), lit]];
    }
    case 'lamp_post': return [[u(6), 0, u(6), u(10), 0.06, u(10)], [u(7), 0, u(7), u(9), 0.62, u(9)], [u(4.5), 0.62, u(4.5), u(11.5), 0.66, u(11.5)],
      [u(5), 0.66, u(5), u(11), 0.94, u(11), { tex: 'top', every: true, glow: true }], [u(4), 0.94, u(4), u(12), 1, u(12)]];
    case 'signal': return [[u(6), 0, u(6), u(10), 0.06, u(10)], [u(7), 0, u(7), u(9), 0.32, u(9)], [u(5), 0.32, u(5), u(11), 1, u(11), { tex: 'top', every: true, front: true }]];
    default: return visualBoxes(id, 0, null) || [];
  }
}

// which texture a side of it shows (world.js init: the same choice)
export function blockFaces(id) {
  const t = REG.blocks[id].tex || {}, all = t.all || t.side || t.top, side = t.side || t.all || t.top;
  return { top: t.top || all, bottom: t.bottom || t.all || t.top, side, front: t.front || null };
}

const MODELS = new Map();
export function blockModel(id) {
  let m = MODELS.get(id); if (m) return m;
  const list = listOf(id), F = blockFaces(id), b = REG.blocks[id], lit = (b.light || 0) >= 10, q = [];
  for (const bx of list) {
    const own = bx[6] || null;
    // (what stands higher than its cell shows its texture again from there)
    for (const [y0, y1] of bx[4] > 1 && bx[1] < 1 ? [[bx[1], 1], [1, bx[4]]] : [[bx[1], bx[4]]]) {
      for (let f = 0; f < 6; f++) {
        if ((f === 1 && y1 !== bx[4]) || (f === 0 && y0 !== bx[1])) continue;                      // (nothing between the two)
        let tex = f === 0 ? F.bottom : f === 1 ? F.top : f === 2 && F.front ? F.front : F.side, e = lit ? 255 : 0;
        if (own) {
          if (own.every) tex = F[own.tex] || F.top;
          if (own.glow) e = 255;
          if (own.front && f === 2 && F.front) { tex = F.front; e = 255; }
        }
        const down = y0 >= 1 ? 1 : 0;
        const c = FACE_CORNERS[f].map((k) => [k[0] ? bx[3] : bx[0], k[1] ? y1 : y0, k[2] ? bx[5] : bx[2]]);
        q.push({ c, uv: c.map((p) => uvFor(f, p[0], p[1] - down, p[2])), n: NORMALS[f], tex, e });
      }
    }
  }
  const n = q.length, pass = T.pass[id];
  m = { n, block: true, full: pass < 2, pos: new Float32Array(n * 12), nor: new Float32Array(n * 3), uv: new Float32Array(n * 8), tex: new Array(n), col: new Uint8Array(n * 3).fill(200), e: new Uint8Array(n),
    ao: new Uint8Array(n * 4).fill(255), blend: new Uint8Array(n).fill(pass === 3 ? 1 : 0), two: new Uint8Array(n).fill(pass === 2 ? 1 : 0), far: null, box: [1e9, 1e9, 1e9, -1e9, -1e9, -1e9] };
  q.forEach((w, i) => {
    m.tex[i] = w.tex; m.e[i] = w.e; m.nor.set(w.n, i * 3);
    w.c.forEach((p, j) => {
      for (let a = 0; a < 3; a++) { m.pos[i * 12 + j * 3 + a] = p[a] * 16; m.box[a] = Math.min(m.box[a], p[a]); m.box[a + 3] = Math.max(m.box[a + 3], p[a]); }
      m.uv.set(w.uv[j], i * 8 + j * 2);
    });
  });
  MODELS.set(id, m);
  return m;
}
