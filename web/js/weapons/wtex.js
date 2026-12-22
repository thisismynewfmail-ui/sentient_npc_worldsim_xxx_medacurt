// Weapon textures: Minecraft / Blockbench-style pixel art, painted per face at one texel per model unit, so every
// face of every part of a weapon has the same texel density (no stretched pixels) - the look of weapon_concept_images/.
//
// A face is painted from its material's ramp (palette ramps run dark -> light: items/weapongen.py PAL), as the concept art is:
//   * from the top of the piece to its foot: near the ramp's warm end where the light falls, down into its shadow (kit.js
//     says how high in its piece each row of a face is, however the piece is turned), what faces the sky lightest of all,
//   * in patches, not speckle: runs of two to four texels alike along the piece, some a shade up or down, some a touch
//     redder or greener than the one beside them,
//   * openings in its sides (marks): dark, darker under their upper lip, a lit lip below,
//   * its style: framed (a border of the primary ramp round an inner panel of the secondary - the scrap guns' copper
//     frames round plum panels), vent (dark slots with a lit lip), bore (the dark square of a muzzle), grain (wood
//     along the long axis, knots), grip (checkering / ridges), wrap (diagonal tape bands), rivets (bolt heads with a
//     highlight), coil (copper rings), hazard (diagonal yellow-black stripes), chitin (dark plates, pale seams, veins),
//     crystal (facets), glow (unlit light: drawn with its own unlit material), molten (black iron split by glowing slag),
//     stripes (the alien's cyan bands), hole (a slot cut through), lens, buttons (the prototype's red ones), screen,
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
    // coils (copper windings: the palette's own, or its accent where that is copper) and blade steel (dark, worn: concept_rifle_00's bayonet)
    const cu = this.r.a[this.r.a.length >> 1], red = cu[0] > cu[1] * 1.3 && cu[1] > cu[2] * 1.05 && cu[1] > 60;
    this.r.c = pal && pal.c ? pal.c.map(hexToRgb) : red ? this.r.a : ['#6a3420', '#8a4424', '#b85c30', '#d0703c', '#e88a4a'].map(hexToRgb);
    this.r.b = ((pal && pal.b) || ['#322b28', '#3e3835', '#4c4744', '#595554', '#66615f', '#767270', '#8c8784']).map(hexToRgb);
    // pale iron: the bare barrels, cans and locks of the gunsmiths' work (concept_blunderbust_00, concept_tomygun_00)
    this.r.l = ((pal && pal.l) || ['#2d2724', '#3f3734', '#4e4542', '#5c5452', '#6b6561', '#827771', '#988e87']).map(hexToRgb);
    this.glow = pal && pal.g ? hexToRgb(pal.g) : [120, 220, 255];
    this.lit = !!(pal && pal.g);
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

// how far each ramp runs from the top of a piece to its foot (1: all of it) - and how much its texels stray
const DEPTH = { p: 1, s: 0.9, m: 0.85, a: 0.85, w: 0.75, d: 0.6, c: 0.7, b: 0.8, l: 0.9 };
const STRAY = { p: 0.95, s: 0.9, m: 0.85, a: 0.6, w: 1.0, d: 0.75, c: 0.5, b: 0.6, l: 0.95 };

// paint one face (w x h texels) into ImageData-like buffer d at (ox, oy) of an atlas of width W
// f: {mat, mat2, st, w, h, face ('px','nx','py','ny','pz','nz': before the piece was turned), N (its normal as it lies),
//     t0, t1 (how high its top and bottom rows are in the piece: 1..0), long (which axis of the face the piece runs along),
//     seed, wear, pat, marks, tone (all of it a shade up or down: +1, -0.5), glow, rivets, rust}
export function paintFace(D, W, ox, oy, f, R, G) {
  const { w, h } = f;
  const seed = f.seed | 0;
  const mat = f.mat || 'p';
  const st = f.st || 'metal';
  const N = R.n(mat);
  const wear = f.wear || 0;
  const pat = f.pat || 'plain';
  const ny = f.N ? f.N[1] : f.face === 'py' ? 1 : f.face === 'ny' ? -1 : 0;
  const nx = f.N ? Math.abs(f.N[0]) : f.face === 'px' || f.face === 'nx' ? 1 : 0;
  const side = Math.abs(ny) < 0.9 && nx < 0.6;                  // one of its long sides (not its top, its foot, an end)
  const t0 = f.t0 === undefined ? 1 : f.t0, t1 = f.t1 === undefined ? 0 : f.t1;
  const alongX = f.long !== 'y';
  const tone = f.tone || 0;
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
  // the grain of a painted surface: runs of two to four texels alike along the piece, now and then two rows deep - never
  // single texels (the concept art's surfaces are calm: patches, not speckle).  -> [its shade, its tint] 0..1
  const run = (x, y, k = 0) => {
    const a = alongX ? x : y;
    let r = alongX ? y : x;
    if (hrand(r, 7, seed, 101 + k) < 0.36) r -= 1;
    const l = 2 + Math.floor(hrand(r, 1, seed, 102 + k) * 3);
    const c = Math.floor((a + Math.floor(hrand(r, 2, seed, 103 + k) * l)) / l);
    return [hrand(c, r, seed, 104 + k), hrand(c, r, seed, 105 + k)];
  };
  // where a texel lies in the light: the top of a piece near its ramp's warm end, its foot in the ramp's shadow; the last
  // step of a ramp is kept for what faces the sky
  const lit = (k, y) => {
    const n = R.n(k), lo = 0.3, hi = n - 1.6;
    if (ny > 0.9) return n - 1.2 + tone;
    if (ny < -0.9) return lo + tone;
    const t = h > 1 ? t0 + (t1 - t0) * (y + 0.5) / h : (t0 + t1) / 2;
    let s = lo + (hi - lo) * (0.52 + (t - 0.5) * (DEPTH[k] || 0.8));
    s += ny * 0.55 - (nx > 0.6 ? 0.45 : 0);
    if (h > 2) { if (y === 0) s += 0.3; if (y === h - 1) s -= 0.3; }
    if (w > 5 && (x0edge || x1edge)) s -= 0.25;
    return s + tone;
  };
  let x0edge = false, x1edge = false;
  // a texel of ramp k at step s (+ its run's stray and tint): the plain painted surface
  const paint = (k, s, x, y, stray = 1) => {
    const [r, q] = run(x, y, k === mat ? 0 : 20);
    s += (r < 0.17 ? -1 : r > 0.84 ? 1 : (r - 0.5) * 0.6) * (STRAY[k] || 0.8) * stray;
    let c = R.at(k, Math.round(clamp(s, 0, R.n(k) - 1) * 2) / 2);
    // a run a touch redder, or a touch greener, than the one beside it
    if (k !== 'a' && k !== 'b' && k !== 'c') c = q < 0.3 ? [c[0] * 1.05, c[1] * 0.97, c[2] * 0.94] : q > 0.74 ? [c[0] * 0.95, c[1] * 1.0, c[2] * 0.97] : c;
    return c;
  };
  const glowCol = f.glow ? hexToRgb(f.glow) : R.glow;
  // dark openings in a side: [where along it, where down it (0..1 of the face), texels wide, texels high]
  let marks = null;
  if (f.marks && side && !(f.N && Math.abs(f.N[2]) < 0.6)) {
    marks = f.marks.map(([u, v, mw, mh]) => {
      const W2 = Math.min(mw, w - 2), H2 = Math.min(mh, h - 2);
      const X = Math.round(u * (w - W2));
      return [f.face === 'nz' ? w - W2 - X : X, Math.max(1, Math.round(v * (h - H2))), W2, H2];
    }).filter((m) => m[2] > 0 && m[3] > 0);
  }
  if (st === 'molten' && w >= 3 && h >= 3) {
    // two to four cracks walk in from the edges, wandering; the texels beside them scorched
    const C = new Uint8Array(w * h);
    const n = 1 + Math.floor(hrand(w, h, seed, 43) * (1 + Math.min(3, w * h / 40)));
    for (let c = 0; c < n; c++) {
      let x = Math.floor(hrand(c, 1, seed, 44) * w), y = Math.floor(hrand(c, 2, seed, 45) * h * 0.5);
      const dirX = hrand(c, 3, seed, 46) < 0.5 ? 1 : -1;
      const len = Math.floor((w + h) * (0.3 + hrand(c, 4, seed, 47) * 0.45));
      for (let i = 0; i < len; i++) {
        if (x < 0 || y < 0 || x >= w || y >= h) break;
        C[y * w + x] = 2;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const xx = x + dx, yy = y + dy;
          if (xx >= 0 && yy >= 0 && xx < w && yy < h && !C[yy * w + xx]) C[yy * w + xx] = 1;
        }
        const r = hrand(i >> 1, c, seed, 48);
        if (r < 0.46) x += dirX; else if (r < 0.94) y += 1; else y -= 1;            // (running down, as slag does)
      }
    }
    f._cracks = C;
  }
  // ---- the styles
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      x0edge = x === 0; x1edge = x === w - 1;
      let g = null;
      let k = mat, base = null, stray = 1;
      if (st === 'glow' || st === 'crystal_glow') {
        // light in a block of glass: pale at its top edge, deepening down, a patch of it brighter
        const [r] = run(x, y, 40);
        const t = h > 1 ? t0 + (t1 - t0) * (y + 0.5) / h : (t0 + t1) / 2;
        let col = mixc(glowCol, [255, 255, 255], clamp((ny > 0.9 ? 0.3 : t * 0.2) + (r > 0.8 ? 0.12 : 0) + (y === 0 || x === 0 ? 0.1 : 0), 0, 0.7));
        col = mulc(col, 0.72 + 0.28 * t - (r < 0.2 ? 0.1 : 0));
        if (st === 'crystal_glow' && (x + y) % 5 === 0) col = mixc(col, [255, 255, 255], 0.2);
        set(x, y, col, mulc(col, 0.5));                           // (the light on it does the rest: both whole, it burns out white)
        continue;
      }
      if (st === 'hole') {
        // a slot cut into it: black, a hair of light on its lower lip
        set(x, y, h > 1 && y === h - 1 && side ? paint('d', R.n('d') * 0.6, x, y, 0.4) : mulc(R.at('d', 0), y === 0 && h > 2 ? 0.55 : 0.8));
        continue;
      }
      if (st === 'lens') {
        const rim = w > 2 && h > 2 && (x === 0 || y === 0 || x === w - 1 || y === h - 1);
        const cx = (x + 0.5) / w - 0.5, cy = (y + 0.5) / h - 0.5;
        // (a sight's glass: dark, the sky in its upper left; an alien's, or a lamp's, lit from within)
        const lamp = !!(f.glow || R.lit);
        let col = rim ? R.at('d', 1) : lamp ? mulc(mixc(glowCol, [255, 255, 255], clamp(0.35 - (cx + cy) * 0.7, 0, 0.6)), 0.8 + (nz(x, y, 3) - 0.5) * 0.12)
          : mixc([34, 44, 52], [150, 168, 178], clamp(0.3 - (cx + cy) * 0.8, 0, 1));
        if (!rim && x === Math.floor(w * 0.35) && y === Math.floor(h * 0.35)) col = lamp ? [255, 255, 255] : [206, 216, 222];
        set(x, y, col, rim || !lamp ? null : mulc(col, 0.5));
        continue;
      }
      // ---- an opening in its side: dark, darker under its upper lip, a lit lip below
      if (marks) {
        let hit = 0;
        for (const [mx, my, mw, mh] of marks) {
          if (x >= mx && x < mx + mw && y >= my && y < my + mh) { hit = y === my ? 1 : 2; break; }
          if (y === my + mh && x >= mx && x < mx + mw) hit = 3;
        }
        if (hit === 1 || hit === 2) { set(x, y, paint('d', hit === 1 ? 0.2 : R.n('d') * 0.42, x, y, 0.8)); continue; }
        if (hit === 3) { set(x, y, paint(mat, lit(mat, y) + 0.8, x, y, 0.4)); continue; }
      }
      if (st === 'framed' && w >= 5 && h >= 4 && Math.abs(ny) < 0.9) {
        // a frame of the primary round a panel of the secondary (inset one or two texels), the panel's own bevel inverted
        const b = Math.max(1, Math.min(2, Math.floor(Math.min(w, h) / 5)));
        const inX = x >= b && x < w - b, inY = y >= b && y < h - b;
        const swap = R.fr && mat === 'p' && (f.mat2 || 's') === 's';
        if (swap && !(inX && inY)) k = R.fr[0];
        if (inX && inY) {
          k = swap ? R.fr[1] : (f.mat2 || 's');
          let s = lit(k, y);
          if (y === b) s -= 0.9;                                  // the recess: the panel's top edge in the frame's shadow
          if (y === h - b - 1) s += 0.4;
          set(x, y, paint(k, s, x, y));
          continue;
        }
      }
      if ((st === 'vent' || st === 'slots') && Math.abs(ny) < 0.9 && nx < 0.6) {
        // openings cut through its sides, every few texels: upright ones (vent), or slanting (slots: concept_shotgun_scrap_00)
        const a = alongX ? x : y, c = alongX ? y : x, L = alongX ? w : h, A = alongX ? h : w;
        const per = 4, ph = ((st === 'slots' ? a + c : a) % per + per) % per;
        const deep = A <= 3 ? c < A - 1 || A < 2 : c >= 1 && c < A - 1 && (st === 'vent' || c <= Math.ceil(A * 0.62));
        if (deep && a > 0 && a < L - 1) {
          if (ph === 0 || ph === 1) { set(x, y, paint('d', ph === 0 ? 0 : 0.6, x, y, 0.3)); continue; }
          if (ph === 3) { set(x, y, paint(k, lit(k, y) + 0.7, x, y, 0.4)); continue; }
        }
      }
      if (st === 'bore') {
        // the muzzle: a dark square hole with a ring of lit metal round it
        const cx = Math.abs(x + 0.5 - w / 2), cy = Math.abs(y + 0.5 - h / 2);
        const rr = Math.max(cx, cy);
        const hole = Math.max(0.5, Math.min(w, h) * 0.26);
        if (rr < hole) { set(x, y, mulc(R.at('d', 0), 0.45)); continue; }
        set(x, y, paint(mat, N * 0.62 + (rr < hole + 1 ? 0.5 : -0.3) + (y < h / 2 ? 0.4 : -0.4), x, y, 0.4));
        continue;
      }
      if (st === 'grain' || mat === 'w') {
        // wood: patches a texel or two long, some redder, a darker streak running through, a knot now and then
        const a = alongX ? x : y, c = alongX ? y : x;
        k = 'w';
        base = lit('w', y) + (hrand(c, 0, seed, 11) < 0.25 ? -0.7 : 0.1);
        if (hrand(Math.floor(a / 5), Math.floor(c / 3), seed, 13) > 0.93) base -= 1.2;
      }
      if (st === 'grip') {
        // ribs down the grip, or across it: every other pair of texels in shadow
        const a = alongX ? x : y;
        base = lit(k, y) + (a % 3 === 0 ? -0.8 : 0.15);
      }
      if (st === 'ribbed') {
        // a pad of upright ribs (the art's dark cheek-pieces and its magazines), the lit edge of each to the left
        base = lit(k, y) + (x % 2 === 0 ? 0.55 : -0.45);
        stray = 0.6;
      }
      if (st === 'wrap') {
        // tape wound round: slanting bands, a darker seam between turns
        k = 'd';
        const q = (x + y) % 4;
        base = lit('d', y) + (q === 0 ? -1.1 : q === 1 ? 0.7 : 0.1);
        stray = 0.5;
      }
      if (st === 'coil') {
        // copper rings: bands round the barrel, each with its lit crest and dark seam
        const ph = (alongX ? x : y) % 3;
        k = 'c';
        base = lit('c', y) + (ph === 0 ? -1.1 : ph === 1 ? 0.7 : 0);
        stray = 0.5;
      }
      if (st === 'hazard') {
        k = Math.floor((x + y) / 3) % 2 ? 'a' : 'd';
        base = lit(k, y);
        stray = 0.5;
      }
      if (st === 'stripes') {
        // the alien raygun's bands: cyan over black along the barrel
        const q = (alongX ? x : y) % 5;
        if (q === 1 || q === 2) {
          const col = mulc(mixc(glowCol, [255, 255, 255], 0.1 + (nz(x, y, 9) - 0.5) * 0.12), 0.78 + 0.22 * (h > 1 ? 1 - y / h : 1));
          set(x, y, col, mulc(col, 0.4));
          continue;
        }
        k = 'd';
      }
      if (st === 'chitin') {
        // the Hollow's work: plates that overlap down the piece, pale seams, faint veins of light
        const a = alongX ? x : y, c = alongX ? y : x;
        base = lit(k, y) + (hrand(Math.floor((a + Math.floor(c / 3)) / 4), Math.floor(c / 3), seed, 21) - 0.5) * 1.1;
        if ((a + Math.floor(c / 3)) % 4 === 0) base -= 0.6;
        const vein = Math.abs(Math.sin(x * 0.7 + y * 0.45 + seed)) < 0.045;
        if (vein && f.glow && pat === 'veins') { const col = mixc(glowCol, R.at(mat, N * 0.5), 0.5); set(x, y, col, mulc(col, 0.45)); continue; }
      }
      if (st === 'mottle') {
        // the Hollow's great guns (concept_railgun_alien_00): patches of pale green on dark teal - more of the one toward the light,
        // more of the other beneath - and here and there one of violet
        const by = y - (hrand(y >> 1, x >> 2, seed, 22) < 0.5 ? y & 1 : 0), r = hrand(Math.floor((x + Math.floor(hrand(by, 3, seed, 25) * 3)) / 3), by, seed, 23);
        const t = ny > 0.9 ? 1 : ny < -0.9 ? 0 : h > 1 ? t0 + (t1 - t0) * (y + 0.5) / h : (t0 + t1) / 2, v = mat === 's' ? 0.2 : mat === 'p' ? -0.08 : 0;
        k = r < 0.62 - t * 0.42 - v ? 'p' : r < 0.9 ? 's' : 'm';
        base = lit(k, y);
        stray = 0.7;
      }
      if (st === 'blade') {
        // steel: the back pale, the edge a step darker, patches of shine along it
        k = 'b';
        const nb = R.n('b');
        base = (side ? nb * 0.4 + (h > 1 ? (1 - (y + 0.5) / h) : 0.6) * nb * 0.42 : nb * (ny > 0.9 ? 0.86 : 0.4)) + tone;
        if (side && h >= 3 && y === h - 1) base = nb - 1.0;      // (the ground edge catches the light)
      }
      if (st === 'crystal') {
        // a cut gem: facets lit from the top left
        const cx = (x + 0.5) / w - 0.5, cy = (y + 0.5) / h - 0.5;
        k = 'a';
        base = R.n('a') * [0.85, 0.5, 0.98, 0.3][(cx < 0 ? 1 : 0) + (cy < 0 ? 2 : 0)] - 0.3 + (Math.abs(cx) + Math.abs(cy) < 0.2 ? 0.8 : 0);
        stray = 0.4;
      }
      if (st === 'inlay') {
        // an iron emblem let into the side: a paler heart, a dark rim
        const cx = (x + 0.5) / w - 0.5, cy = (y + 0.5) / h - 0.5;
        k = f.mat2 || 'd';
        base = R.n(k) * (Math.max(Math.abs(cx), Math.abs(cy)) < 0.22 ? 0.85 : 0.35);
        stray = 0.6;
      }
      if (st === 'diamonds') {
        // worked brass: a lattice of raised diamonds, each lit on its upper left (concept_special_shotgun_00's muzzle cap)
        const u = (x + 0.5) / 3, v = (y + 0.5) / 3;
        const inD = Math.abs((u % 1) - 0.5) + Math.abs((v % 1) - 0.5) < 0.42;
        k = 'a';
        base = inD ? R.n('a') * ((u % 1) < 0.5 && (v % 1) < 0.5 ? 0.95 : 0.7) : R.n('a') * 0.25;
        stray = 0.3;
      }
      if (st === 'buttons') {
        // the prototype's grid of red buttons
        const gx = x % 4, gy = y % 4;
        if (gx >= 1 && gx <= 2 && gy >= 1 && gy <= 2 && x > 0 && y > 0 && x < w - 1 && y < h - 1) {
          const col = gx === 1 && gy === 1 ? [226, 74, 66] : [158, 24, 24];
          set(x, y, col, mulc(col, 0.5));
          continue;
        }
        if (x > 0 && y > 0 && x < w - 1 && y < h - 1) { set(x, y, paint('d', 0.6, x, y, 0.5)); continue; }
      }
      if (st === 'screen') {
        if (x > 0 && y > 0 && x < w - 1 && y < h - 1) {
          const l = 0.45 + 0.4 * (1 - (x + y) / (w + h)) * (hrand(x, y, seed, 31) > 0.75 ? 1.25 : 0.8);
          const col = mixc([36, 44, 44], [168, 182, 178], l);
          set(x, y, col, mulc(col, 0.35));
          continue;
        }
        k = 'd';
      }
      if (st === 'molten' && f._cracks) {
        const v = f._cracks[y * w + x];
        // (deep red, orange where it runs hottest)
        if (v === 2) { const q = hrand(x >> 1, y, seed, 41), hot = q > 0.72 ? [206, 98, 26] : q > 0.4 ? [160, 44, 10] : [134, 14, 4]; set(x, y, hot, mulc(hot, 0.62)); continue; }
        if (v === 1 && hrand(x, y, seed, 42) > 0.55) { const c = mixc(R.at(mat, 1.5), [112, 26, 8], 0.55); set(x, y, c, mulc(c, 0.25)); continue; }
      }
      // ---- the plain surface
      const s = base === null ? lit(k, y) : base;
      let c = paint(k, s, x, y, stray);
      // ---- rivets: bolt heads near the corners of bigger faces, each with its shadow
      if (f.rivets && side && w >= 7 && h >= 5) {
        const rx = [1, w - 2], ry = [1, h - 2];
        if (rx.includes(x) && ry.includes(y)) c = R.at(k === 's' ? 'p' : 'm', R.n(k === 's' ? 'p' : 'm') - 1.2);
        else if (rx.includes(x) && ry.includes(y - 1)) c = mulc(c, 0.66);
      }
      // ---- the finish
      if (pat === 'engraved' && w >= 8 && h >= 5 && (mat === 'p' || mat === 'm') && side) {
        // an inset line round the face, and a curl of scrollwork every so often along it
        const inset = (x === 1 || x === w - 2) && y >= 1 && y <= h - 2 || (y === 1 || y === h - 2) && x >= 1 && x <= w - 2;
        const cx = x % 8, cy = y - Math.floor(h / 2);
        const curl = w >= 12 && h >= 6 && x > 2 && x < w - 3 && ((cx === 3 && Math.abs(cy) <= 1) || (cx === 4 && cy === -1) || (cx === 5 && cy === 0) ||
          (cx === 4 && cy === 1)) && hrand(Math.floor(x / 8), 0, seed, 72) > 0.4;
        if (inset || curl) c = mixc(c, R.at('a', R.n('a') * 0.35 + (h - y) / h * R.n('a') * 0.4), curl ? 0.9 : 0.62);
      } else if (pat === 'camo' && (mat === 'p' || mat === 's')) {
        const b = hrand(Math.floor(x / 5), Math.floor(y / 4), seed, 51) + hrand(Math.floor((x + 2) / 4), Math.floor((y + 1) / 5), seed, 52);
        if (b > 1.35) c = mixc(c, R.at('s', R.n('s') - 1), 0.55); else if (b < 0.55) c = mixc(c, R.at('d', 1), 0.5);
      } else if (pat === 'circuit' && (mat === 'p' || mat === 's') && w >= 6 && h >= 4) {
        const line = (y % 4 === 2 && hrand(Math.floor(x / 6), y, seed, 61) > 0.4) || (x % 7 === 3 && hrand(x, Math.floor(y / 5), seed, 62) > 0.6);
        if (line) { c = mixc(c, glowCol, 0.4); g = mulc(glowCol, 0.18); }
      } else if (pat === 'glyph' && (mat === 'p' || mat === 's') && w >= 8 && h >= 5) {
        const gx = x % 6, gy = y % 5;
        const on = ['..X..', 'X.X.X', '.XXX.', 'X.X.X', '..X..'][gy] && ['..X..', 'X.X.X', '.XXX.', 'X.X.X', '..X..'][gy][gx] === 'X';
        if (on && hrand(Math.floor(x / 6), Math.floor(y / 5), seed, 71) > 0.55) c = R.at('a', R.n('a') - 1.2);
      } else if (pat === 'two_tone' && mat === 'p' && side && y < h * 0.35) {
        c = paint('s', lit('s', y), x, y);
      } else if (pat === 'soot' && run(x, y, 60)[0] < 0.14) {
        c = mulc(c, 0.7);
      } else if (pat === 'veins' && (mat === 'p') && Math.abs(Math.sin(x * 0.6 + y * 0.4 + seed)) < 0.05) {
        const col = mixc(glowCol, c, 0.5);
        set(x, y, col, mulc(col, 0.4));
        continue;
      }
      // ---- wear: a scratch (a lighter texel or two), grime at the foot, rust where the paint is gone
      if (wear > 0) {
        const r2 = hrand(x >> 1, y, seed, 91);
        if (r2 < wear * 0.035) c = mixc(c, [210, 200, 190], 0.25);
        if (y === h - 1 && r2 > 1 - wear * 0.4) c = mulc(c, 0.8);
        if ((pat === 'rust' || f.rust) && mat !== 'a' && mat !== 'b' && mat !== 'd') {
          const edge = Math.min(x, y, w - 1 - x, h - 1 - y);
          const blot = hrand(Math.floor(x / 3), Math.floor(y / 2), seed, 93) + hrand(Math.floor((x + 1) / 2), Math.floor(y / 3), seed, 94);
          if (blot > 1.74 - wear * 0.25 - (edge < 2 ? 0.2 : 0)) c = mixc(c, hrand(x >> 1, y, seed, 95) > 0.5 ? [158, 74, 32] : [108, 44, 20], 0.55);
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
