// Weapon textures: Minecraft / Blockbench-style pixel art, painted per face at one texel per model unit, so every
// face of every part of a weapon has the same texel density (no stretched pixels) - the look of weapon_concept_images/.
//
// A face is painted from its material's ramp (palette ramps run dark -> light: items/weapongen.py PAL) with:
//   * texel noise along the ramp (each texel a step up or down, as the concept art's surfaces are),
//   * a bevel: the top and left rows a step lighter, the bottom and right a step darker (hard pixel edges, so the
//     blocky form reads even in flat light),
//   * its style: framed (a border of the primary ramp round an inner panel of the secondary - the scrap guns' copper
//     frames round plum panels), vent (dark slots with a lit lip), bore (the dark square of a muzzle), grain (wood
//     along the long axis, knots), grip (checkering / ridges), wrap (diagonal tape bands), rivets (bolt heads with a
//     highlight), coil (copper rings), hazard (diagonal yellow-black stripes), chitin (dark plates, pale seams, veins),
//     crystal (facets), glow (unlit light: drawn with its own unlit material), molten (black iron split by glowing slag),
//     stripes (the alien's cyan bands), lens, buttons (the prototype's grid of red buttons), screen,
//   * wear: scratches, grime in the corners, rust bloom (more on scrap and old pieces),
//   * the finish (pattern): engraved scrollwork, camo blotches, circuit traces, glyphs, soot...
// Every texel is a pure function of (seed, face, x, y): a weapon looks the same every time it is built.

export function hexToRgb(h) {
  const s = String(h || '#808080').replace('#', '');
  const n = parseInt(s.length === 3 ? s.split('').map((c) => c + c).join('') : s, 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

// a small integer hash -> 0..1
export function hrand(a, b, c, d) {
  let h = (a | 0) * 374761393 + (b | 0) * 668265263 + (c | 0) * 2147483647 + (d | 0) * 1274126177;
  h = (h ^ (h >>> 13)) * 1274126177;
  h ^= h >>> 16;
  return ((h >>> 0) % 100000) / 100000;
}

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const mixc = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const mulc = (a, k) => [a[0] * k, a[1] * k, a[2] * k];

export class Ramps {
  constructor(pal) {
    this.r = {};
    for (const k of ['p', 's', 'd', 'm', 'w', 'a']) {
      const src = (pal && pal[k]) || pal.p || ['#555', '#777', '#999'];
      this.r[k] = src.map(hexToRgb);
    }
    // coils (copper windings, unless the palette names its own) and blade steel (bright, a little blue)
    this.r.c = ((pal && pal.c) || (pal && pal.a) || ['#8a4424', '#b85c30', '#d0703c', '#e88a4a']).map(hexToRgb);
    this.r.b = ((pal && pal.b) || ['#5a6068', '#7a8088', '#9aa0a8', '#b8bec6', '#d4d8de', '#eef0f4']).map(hexToRgb);
    this.glow = pal && pal.g ? hexToRgb(pal.g) : [120, 220, 255];
    // which ramps a framed panel takes (the frame, the panel) where the palette says otherwise than primary round
    // secondary: a rust scrapper's orange edging round a dark plate (concept_pistol_scrap_00)
    this.fr = pal && Array.isArray(pal.fr) && pal.fr.length === 2 ? pal.fr : null;
  }
  // a colour from ramp k at step i (float steps: between two colours)
  at(k, i) {
    const R = this.r[k] || this.r.p;
    const n = R.length;
    const f = clamp(i, 0, n - 1);
    const a = Math.floor(f), b = Math.min(n - 1, a + 1);
    return mixc(R[a], R[b], f - a);
  }
  n(k) { return (this.r[k] || this.r.p).length; }
}

// paint one face (w x h texels) into ImageData-like buffer d at (ox, oy) of an atlas of width W
// f: {mat, mat2, st, w, h, face ('px','nx','py','ny','pz','nz'), seed, long (which axis of the face is the long one),
//     wear, pat, glowAt (a callback to mark glow texels), opts}
export function paintFace(D, W, ox, oy, f, R, G) {
  const { w, h } = f;
  const seed = f.seed | 0;
  const mat = f.mat || 'p';
  const st = f.st || 'metal';
  const N = R.n(mat);
  const mid = N * 0.56 - 0.15 + (f.lift || 0);
  // the face's place in the light: tops a step up, undersides down (the bevel is on top of this)
  const faceShade = f.face === 'py' ? 0.9 : f.face === 'ny' ? -1.2 : (f.face === 'nz' || f.face === 'nx') ? -0.35 : 0;
  const wear = f.wear || 0;
  const pat = f.pat || 'plain';
  const set = (x, y, c, glow) => {
    if (x < 0 || y < 0 || x >= w || y >= h) return;
    const i = ((oy + y) * W + (ox + x)) * 4;
    D[i] = clamp(c[0], 0, 255); D[i + 1] = clamp(c[1], 0, 255); D[i + 2] = clamp(c[2], 0, 255); D[i + 3] = 255;
    if (G) {
      if (glow) { G[i] = clamp(glow[0], 0, 255); G[i + 1] = clamp(glow[1], 0, 255); G[i + 2] = clamp(glow[2], 0, 255); G[i + 3] = 255; }
      else { G[i] = G[i + 1] = G[i + 2] = 0; G[i + 3] = 255; }
    }
  };
  const nz = (x, y, k = 0) => hrand(x + ox * 3, y + oy * 7, seed, k);
  // the ramp step of a texel: the base, noise, the bevel
  const step = (x, y, base, k = 0) => {
    let s = base + faceShade;
    const r = nz(x, y, k);
    s += r < 0.13 ? -0.9 : r > 0.88 ? 0.9 : (r - 0.5) * 0.45;
    if (w > 2 && h > 2) {
      if (y === 0 || x === 0) s += 0.9;
      if (y === h - 1 || x === w - 1) s -= 1.0;
    }
    return s;
  };
  const glowCol = f.glow ? hexToRgb(f.glow) : R.glow;
  if (st === 'molten' && w >= 3 && h >= 3) {
    // two to four cracks walk in from the edges, wandering; the texels beside them scorched
    const C = new Uint8Array(w * h);
    const n = 2 + Math.floor(hrand(w, h, seed, 43) * 3);
    for (let c = 0; c < n; c++) {
      let x = Math.floor(hrand(c, 1, seed, 44) * w), y = Math.floor(hrand(c, 2, seed, 45) * h);
      const dirX = hrand(c, 3, seed, 46) < 0.5 ? 1 : -1;
      const len = Math.floor((w + h) * (0.4 + hrand(c, 4, seed, 47) * 0.6));
      for (let i = 0; i < len; i++) {
        if (x < 0 || y < 0 || x >= w || y >= h) break;
        C[y * w + x] = 2;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const xx = x + dx, yy = y + dy;
          if (xx >= 0 && yy >= 0 && xx < w && yy < h && !C[yy * w + xx]) C[yy * w + xx] = 1;
        }
        const r = hrand(i, c, seed, 48);
        if (r < 0.55) x += dirX; else if (r < 0.8) y += 1; else y -= 1;
      }
    }
    f._cracks = C;
  }
  // ---- the styles
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      let c = null, g = null;
      let base = mid;
      let k = mat;
      if (st === 'glow' || st === 'lens' || st === 'crystal_glow') {
        // light: bright in the middle, a ring a step darker, a white spark of a highlight
        const cx = (x + 0.5) / w - 0.5, cy = (y + 0.5) / h - 0.5;
        const d = Math.sqrt(cx * cx + cy * cy);
        let col = mixc(glowCol, [255, 255, 255], clamp(0.55 - d * 1.4, 0, 0.55));
        col = mulc(col, 0.78 + 0.22 * (1 - d) + (nz(x, y, 3) - 0.5) * 0.12);
        if (st === 'lens' && (x === 0 || y === 0 || x === w - 1 || y === h - 1)) col = R.at('d', 1);
        if (x === Math.floor(w * 0.3) && y === Math.floor(h * 0.3)) col = [255, 255, 255];
        c = col;
        g = st === 'lens' && (x === 0 || y === 0 || x === w - 1 || y === h - 1) ? null : col;
        set(x, y, c, g);
        continue;
      }
      if (st === 'framed' && w >= 5 && h >= 4) {
        // a frame of the primary round a panel of the secondary (inset one or two texels), the panel's own bevel inverted
        const b = Math.max(1, Math.min(2, Math.floor(Math.min(w, h) / 5)));
        const inX = x >= b && x < w - b, inY = y >= b && y < h - b;
        const swap = R.fr && mat === 'p' && (f.mat2 || 's') === 's';
        if (swap && !(inX && inY)) k = R.fr[0];
        if (inX && inY) {
          k = swap ? R.fr[1] : (f.mat2 || 's');
          const nK = R.n(k);
          let s = nK * 0.5 - 0.3;
          if (y === b || x === b) s -= 1.1;                       // the recess: the panel's top-left edge in shadow
          if (y === h - b - 1 || x === w - b - 1) s += 0.6;
          const r = nz(x, y, 5);
          s += r < 0.2 ? -1 : r > 0.82 ? 1 : 0;
          c = R.at(k, s + faceShade * 0.6);
          set(x, y, c);
          continue;
        }
      }
      if (st === 'vent' || st === 'slots') {
        // dark slots across the long axis, every few texels, with a lit lip below each
        const along = f.long === 'x' ? x : y, across = f.long === 'x' ? y : x, L = f.long === 'x' ? w : h, A = f.long === 'x' ? h : w;
        const per = st === 'slots' ? 4 : 3;
        const inSlot = along % per !== 0 && along % per !== per - 1 && across >= 1 && across < A - 1 && along > 1 && along < L - 2;
        if (inSlot && along % per === 1) { c = R.at('d', 0.2); set(x, y, c); continue; }
        if (inSlot && along % per === 2 && st === 'vent') { c = R.at('d', 0.8); set(x, y, c); continue; }
      }
      if (st === 'bore') {
        // the muzzle: a dark square hole with a ring of lit metal round it
        const cx = Math.abs(x + 0.5 - w / 2), cy = Math.abs(y + 0.5 - h / 2);
        const rr = Math.max(cx, cy);
        const hole = Math.max(0.5, Math.min(w, h) * 0.28);
        if (rr < hole) { set(x, y, mulc(R.at('d', 0), 0.45)); continue; }
        if (rr < hole + 1) { set(x, y, R.at(mat, N - 1.2)); continue; }
      }
      if (st === 'grain' || mat === 'w') {
        // wood: streaks along the long axis, slow waves, a knot now and then
        const along = f.long === 'x' ? x : y, across = f.long === 'x' ? y : x;
        const wave = Math.sin(along * 0.35 + across * 1.7 + seed * 0.13) * 0.5 + Math.sin(across * 2.3 + seed) * 0.4;
        base = mid + wave * 0.8 + (hrand(across, 0, seed, 11) - 0.5) * 1.2;
        k = 'w';
        if (hrand(Math.floor(along / 6), Math.floor(across / 3), seed, 13) > 0.94) base -= 1.4;     // a knot
      }
      if (st === 'grip' && w >= 3 && h >= 3) {
        // checkering / ridges across the grip
        const r = (x + y) % 3 === 0 || (x - y + 99) % 3 === 0;
        base += r ? -0.9 : 0.2;
      }
      if (st === 'wrap') {
        // tape wound round: diagonal bands, a darker seam between turns
        const band = Math.floor((x + y * 0.7) / 3) % 2;
        k = 'd';
        base = R.n('d') * 0.5 + (band ? 0.6 : -0.4);
        if ((x + y * 0.7) % 3 < 0.7) base -= 1.0;
      }
      if (st === 'coil') {
        // copper rings: bands round the barrel, each with its lit crest and dark seam
        const along = f.long === 'x' ? x : y;
        const ph = along % 3;
        k = 'c';
        base = R.n('c') * 0.55 + (ph === 0 ? -1.3 : ph === 1 ? 0.9 : 0.1);
      }
      if (st === 'hazard') {
        const band = Math.floor((x + y) / 3) % 2;
        k = band ? 'a' : 'd';
        base = R.n(k) * 0.55;
      }
      if (st === 'stripes') {
        // the alien raygun's bands: cyan over black along the barrel
        const along = f.long === 'x' ? x : y;
        if (along % 5 === 1 || along % 5 === 2) {
          const col = mixc(glowCol, [255, 255, 255], 0.12 + (nz(x, y, 9) - 0.5) * 0.15);
          set(x, y, col, mulc(col, 0.55));
          continue;
        }
        k = 'd';
      }
      if (st === 'chitin') {
        // the Hollow's work: plates with pale seams, faint veins of light
        const cell = hrand(Math.floor(x / 5), Math.floor(y / 4), seed, 21);
        base = mid + (cell - 0.5) * 0.7;
        if ((x % 5 === 0 && y % 4 !== 0) || (y % 4 === 0 && hrand(Math.floor(x / 5), y, seed, 22) > 0.5)) base -= 0.8;
        const vein = Math.abs(Math.sin(x * 0.7 + y * 0.45 + seed)) < 0.06;
        if (vein && f.glow) { const col = mixc(glowCol, R.at(mat, mid), 0.45); set(x, y, col, mulc(col, 0.5)); continue; }
      }
      if (st === 'blade') {
        k = 'b';
        const nb = R.n('b');
        base = nb * 0.62;
        if (f.face === 'pz' || f.face === 'nz') {
          if (y === h - 1) base = nb - 0.6;                       // the edge, honed bright
          else if (y === 0) base = nb * 0.4;                       // the spine
          else if (h >= 4 && y === Math.floor(h * 0.45)) base = nb * 0.42;     // the fuller
        }
        const r = nz(x, y, 7);
        base += r < 0.15 ? -0.6 : r > 0.88 ? 0.6 : 0;
        set(x, y, R.at('b', base));
        continue;
      }
      if (st === 'crystal') {
        // a cut gem: facets lit from the top left
        const cx = (x + 0.5) / w - 0.5, cy = (y + 0.5) / h - 0.5;
        const facet = (cx < 0 ? 1 : 0) + (cy < 0 ? 2 : 0);
        k = 'a';
        base = R.n('a') * [0.85, 0.55, 0.95, 0.35][facet] + (Math.abs(cx) + Math.abs(cy) < 0.18 ? 1 : 0);
      }
      if (st === 'diamonds') {
        // worked brass: a lattice of raised diamonds, each lit on its upper left (concept_special_shotgun_00's muzzle cap)
        const u = (x + 0.5) / 3, v = (y + 0.5) / 3;
        const du = Math.abs((u % 1) - 0.5), dv = Math.abs((v % 1) - 0.5);
        const inD = du + dv < 0.42;
        k = 'a';
        base = inD ? R.n('a') * ((u % 1) < 0.5 && (v % 1) < 0.5 ? 0.95 : 0.7) : R.n('a') * 0.25;
      }
      if (st === 'buttons') {
        // the prototype's grid of red buttons
        const gx = x % 4, gy = y % 4;
        if (gx >= 1 && gx <= 2 && gy >= 1 && gy <= 2 && x > 0 && y > 0 && x < w - 1 && y < h - 1) {
          const col = gx === 1 && gy === 1 ? [255, 110, 100] : [200, 30, 30];
          set(x, y, col, mulc(col, 0.5));
          continue;
        }
      }
      if (st === 'screen') {
        if (x > 0 && y > 0 && x < w - 1 && y < h - 1) {
          const lit = 0.5 + 0.35 * Math.sin(y * 1.7 + seed) * (hrand(x, y, seed, 31) > 0.7 ? 1 : 0.3);
          const col = mixc([20, 40, 36], [120, 200, 180], lit);
          set(x, y, col, mulc(col, 0.35));
          continue;
        }
        k = 'd';
      }
      if (st === 'molten' && f._cracks) {
        const v = f._cracks[y * w + x];
        if (v === 2) { const hot = hrand(x, y, seed, 41) > 0.45 ? [255, 132, 48] : [236, 70, 20]; set(x, y, hot, hot); continue; }
        if (v === 1) { set(x, y, mixc(R.at(mat, mid - 0.5), [120, 28, 10], 0.55)); continue; }
      }
      // ---- the plain surface: ramp noise and bevel
      let s = step(x, y, base, 1);
      c = R.at(k, s);
      // ---- rivets: bolt heads near the corners of bigger faces
      if (f.rivets && w >= 7 && h >= 5) {
        const rx = [1, w - 2], ry = [1, h - 2];
        if (rx.includes(x) && ry.includes(y)) c = R.at(k === 's' ? 'p' : 'm', N - 0.6);
        if (rx.includes(x - 1) && ry.includes(y - 1)) c = R.at('d', 0.5);
      }
      // ---- the finish
      if (pat === 'engraved' && w >= 8 && h >= 5 && (mat === 'p' || mat === 'm') && (f.face === 'pz' || f.face === 'nz')) {
        // an inset line round the face, and a curl of scrollwork every so often along it
        const inset = (x === 1 || x === w - 2) && y >= 1 && y <= h - 2 || (y === 1 || y === h - 2) && x >= 1 && x <= w - 2;
        const cx = x % 8, cy = y - Math.floor(h / 2);
        const curl = w >= 12 && h >= 6 && x > 2 && x < w - 3 && ((cx === 3 && Math.abs(cy) <= 1) || (cx === 4 && cy === -1) || (cx === 5 && cy === 0) ||
          (cx === 4 && cy === 1)) && hrand(Math.floor(x / 8), 0, seed, 72) > 0.4;
        if (inset || curl) c = R.at('a', R.n('a') - 1);
      } else if (pat === 'camo' && (mat === 'p' || mat === 's')) {
        const b = hrand(Math.floor(x / 5), Math.floor(y / 4), seed, 51) + hrand(Math.floor((x + 2) / 4), Math.floor((y + 1) / 5), seed, 52);
        if (b > 1.35) c = mixc(c, R.at('s', R.n('s') - 1), 0.55); else if (b < 0.55) c = mixc(c, R.at('d', 1), 0.5);
      } else if (pat === 'circuit' && (mat === 'p' || mat === 's') && w >= 6 && h >= 4) {
        const line = (y % 4 === 2 && hrand(Math.floor(x / 6), y, seed, 61) > 0.4) || (x % 7 === 3 && hrand(x, Math.floor(y / 5), seed, 62) > 0.6);
        if (line) c = mixc(c, glowCol, 0.4);
      } else if (pat === 'glyph' && (mat === 'p' || mat === 's') && w >= 8 && h >= 5) {
        const gx = x % 6, gy = y % 5;
        const on = ['..X..', 'X.X.X', '.XXX.', 'X.X.X', '..X..'][gy] && ['..X..', 'X.X.X', '.XXX.', 'X.X.X', '..X..'][gy][gx] === 'X';
        if (on && hrand(Math.floor(x / 6), Math.floor(y / 5), seed, 71) > 0.55) c = R.at('a', R.n('a') - 1.2);
      } else if (pat === 'two_tone' && mat === 'p' && f.face !== 'py' && y < h * 0.35) {
        c = R.at('s', s * (R.n('s') / Math.max(1, N)));
      } else if (pat === 'soot' && hrand(x, y, seed, 81) < 0.12) {
        c = mulc(c, 0.7);
      } else if (pat === 'veins' && (mat === 'p') && Math.abs(Math.sin(x * 0.6 + y * 0.4 + seed)) < 0.07) {
        const col = mixc(glowCol, c, 0.5);
        set(x, y, col, mulc(col, 0.4));
        continue;
      }
      // ---- wear: scratches (lighter texels), grime at the edges, rust where the paint is gone
      if (wear > 0) {
        const r2 = hrand(x, y, seed, 91);
        if (r2 < wear * 0.05) c = mixc(c, [210, 200, 190], 0.35);
        if ((x === 0 || y === h - 1) && r2 > 1 - wear * 0.4) c = mulc(c, 0.78);
        if ((pat === 'rust' || f.rust) && mat !== 'a' && mat !== 'b' && mat !== 'd') {
          const edge = Math.min(x, y, w - 1 - x, h - 1 - y);
          const blot = hrand(Math.floor(x / 3), Math.floor(y / 2), seed, 93) + hrand(Math.floor((x + 1) / 2), Math.floor(y / 3), seed, 94);
          if (blot > 1.72 - wear * 0.25 - (edge < 2 ? 0.25 : 0)) c = mixc(c, hrand(x, y, seed, 95) > 0.5 ? [168, 78, 31] : [115, 45, 19], 0.62);
        }
      }
      set(x, y, c, g);
    }
  }
}

// --------------------------------------------------------------------------------------------- the atlas
// A shelf packer: faces sorted by height, laid out in rows; the atlas grows by powers of two until they fit.
export function packFaces(faces) {
  const order = faces.map((f, i) => i).sort((a, b) => faces[b].h - faces[a].h || faces[b].w - faces[a].w);
  let area = 0;
  for (const f of faces) area += (f.w + 1) * (f.h + 1);
  let size = 64;
  while (size * size < area * 1.15) size *= 2;
  for (; size <= 2048; size *= 2) {
    let x = 0, y = 0, rowH = 0, ok = true;
    for (const i of order) {
      const f = faces[i];
      if (f.w > size) { ok = false; break; }
      if (x + f.w > size) { x = 0; y += rowH + 1; rowH = 0; }
      if (y + f.h > size) { ok = false; break; }
      f.ox = x; f.oy = y;
      x += f.w + 1;
      rowH = Math.max(rowH, f.h);
    }
    if (ok) return size;
  }
  return 2048;
}
