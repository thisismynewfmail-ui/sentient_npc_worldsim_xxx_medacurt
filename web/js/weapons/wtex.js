// Weapon textures: Minecraft / Blockbench-style pixel art, painted per face in square texels, every face of a weapon at the
// same density (no stretched pixels) - the look of weapon_concept_images/.
//
// A face is painted from its material's ramp (palette ramps run dark -> light: items/weapongen.py PAL), as the concept art is:
//   * from the top of the piece to its foot: near the ramp's warm end where the light falls, down into its shadow (kit.js
//     says how high in its piece each row of a face is, however the piece is turned), what faces the sky lightest of all,
//   * and along it: lightest toward the middle of its length, both its ends in shadow - a barrel, a drum, most of all a blade,
//   * in patches, not speckle: a texel or two or three alike along the piece, some a shade up or down, some a touch redder or
//     greyer than the one beside them (copper: redder, or nearer to ochre),
//   * openings in its sides (marks): dark, darker under their upper lip, a lit lip below,
//   * its style: framed (a border of the primary ramp round an inner panel of the secondary - the scrap guns' copper
//     frames round plum panels), slots and vent (upright openings cut through it), bore (the dark square of a muzzle), pair
//     (two of them in one plate), stud (one dark hole at its heart), grain (wood along the long axis, knots), grip (checkering / ridges), wrap (diagonal tape
//     bands), rivets (bolt heads with a highlight), coil (copper rings), hazard (diagonal yellow-black stripes), chitin (dark
//     plates, pale seams, veins), crystal (facets), glow (light, with its own emissive map), molten (black iron split by
//     streams of slag that run on from one piece to the next), eye (the alien pistol's), hole (a slot cut through), lens, buttons (the prototype's red ones), screen,
//   * wear: scratches, grime in the corners, rust bloom (more on scrap and old pieces),
//   * the finish (pattern): engraved scrollwork, camo blotches, circuit traces, glyphs, soot, hazard stripes, tape, rivets,
//     paint rubbed to the metal, lacquer, figured wood...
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

// a ramp for something that shines, from its colour: deep in its own shadow, pale where it is brightest (concept_railgun_alien_00's cells)
const lightRamp = (c) => [mulc(c, 0.42), mulc(c, 0.58), mulc(c, 0.74), mulc(c, 0.9), c, mixc(c, [255, 255, 255], 0.2), mixc(mulc(c, 1.3), [255, 255, 255], 0.16)];

export class Ramps {
  constructor(pal) {
    this.r = {};
    for (const k of ['p', 's', 'd', 'm', 'w', 'a']) {
      const src = (pal && pal[k]) || pal.p || ['#555', '#777', '#999'];
      this.r[k] = src.map(hexToRgb);
    }
    // coils (copper windings: the palette's own, or its accent where that is copper) and blade steel (dark, worn: concept_rifle_00's bayonet)
    const cu = this.r.a[this.r.a.length >> 1], red = cu[0] > cu[1] * 1.3 && cu[1] > cu[2] * 1.05 && cu[1] > 60;
    this.own = { c: !!(pal && pal.c), l: !!(pal && pal.l) };
    this.r.c = pal && pal.c ? pal.c.map(hexToRgb) : red ? this.r.a : ['#6a3420', '#8a4424', '#b85c30', '#d0703c', '#e88a4a'].map(hexToRgb);
    this.r.b = ((pal && pal.b) || ['#322b28', '#3e3835', '#4c4744', '#595554', '#66615f', '#767270', '#8c8784']).map(hexToRgb);
    // pale iron: the bare barrels, cans and locks of the gunsmiths' work (concept_blunderbust_00, concept_tomygun_00)
    this.r.l = ((pal && pal.l) || ['#231e1c', '#312a27', '#3e3936', '#4e4542', '#5c5452', '#6b6561', '#827771']).map(hexToRgb);
    this.glow = pal && pal.g ? hexToRgb(pal.g) : [120, 220, 255];
    this.r.g = lightRamp(this.glow);
    this.lit = !!(pal && pal.g);
    // copper, brass, gold, khaki: a warm metal, that runs the length of its ramp from its lit edge to its foot
    this.warm = {}; this.tint = {};
    for (const k of Object.keys(this.r)) {
      const c = this.r[k][this.r[k].length >> 1];
      this.warm[k] = k !== 'w' && c[0] > 84 && c[0] > 1.45 * c[2] && c[1] > 0.4 * c[0];
      // (whether a texel of it may be a touch redder than the next: iron, wood and copper - not what is green or blue)
      this.tint[k] = k !== 'a' && k !== 'b' && k !== 'c' && c[0] >= c[1];
      // (skin and cloth are neither: your own hands, hands.js)
      if (pal && pal.plain) this.warm[k] = this.tint[k] = false;
    }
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

// how the light lies on a surface, in parts of its ramp (0 its darkest step, 1 its lightest) - measured on the pictures:
//   * DEPTH: from the top of an upright side to its foot.  Copper, brass and khaki run all the way, gold down to a deep red
//     (concept_shotgun_scrap_00, concept_rifle_01); gunmetal, wood and plum hardly change (concept_rifle_00, concept_sniper_alien_00);
//   * SLOPE: what is turned up to the light against what is turned away - the two faces of a bar on its edge are that far apart;
//   * BELLY: the middle of a piece against its ends;
//   * STRAY: how far its texels stray from all that, in steps of a ramp of seven
const DEPTH = { p: 0.4, s: 0.4, m: 0.4, a: 0.62, w: 0.26, d: 0.3, c: 0.5, b: 0.3, l: 0.4, g: 0.6 }, WARM = 0.74;
const SLOPE = 0.27;
const BELLY = { p: 0.12, s: 0.12, m: 0.14, a: 0.07, w: 0.13, d: 0.1, c: 0.06, b: 0.3, l: 0.15, g: 0.06 };
const STRAY = { p: 0.95, s: 0.9, m: 0.9, a: 0.6, w: 1.0, d: 0.8, c: 0.5, b: 0.6, l: 0.9, g: 0.7 };
// the alien pistol's eye, let into the side of its head (concept_pistol_alien_00): a square on its corner, read down its left edge -
// green, gold, a pale glint, black round them in a rim of the body's own colour: ramp and step of it (0..1)
const EYE = [['p0.9', 'p0.6', 'p0.4', 'p0.2', 'p0.4'], ['p0.6', 'a0.6', 'a0.35', 'l0.45', 'p0.2'], ['p0.4', 'c0.35', 'd0.7', 'd0.4', 'p0.1'], ['p0.2', 'c0', 'd0.4', 'd0.2', 'p0'], ['p0.1', 'p0.1', 'p0.2', 'p0', 'p0']];

// slag: streams of it running down a weapon, a texel or two wide, wandering, every hand's breadth or so - from the top of it to its
// foot, over whatever pieces are in the way - or one along the length of a piece (f.run); what is beside them scorched
// (concept_rifle_scrap_00).  -> a face's texels: 3 red hot, 2 cooling to orange, 1 scorched
function slag(f, w, h, den, ny) {
  const C = new Uint8Array(w * h), ws = f.ws | 0, [A, B, , D] = f.P, every = 10.5;
  const at = (x, y, i) => A[i] + (B[i] - A[i]) * (x + 0.5) / w + (D[i] - A[i]) * (y + 0.5) / h;
  const lo = Math.min(A[0], B[0], D[0]), hi = Math.max(A[0], B[0], D[0]);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    // where it is: along the weapon, and how far down it (what faces the sky goes on up from its near edge)
    const X = at(x, y, 0), Y = at(x, y, 1) + (Math.abs(ny) > 0.9 ? ny * Math.min(y + 0.5, h - y - 0.5) / den : 0), row = Math.floor(Y * den);
    let d = 9, i = 0, wide = 1;
    if (f.run) {
      // along it: from its upper edge at one place down to its foot at another (how far along each is: 0 its back end)
      const u = (X - lo) / (hi - lo || 1), top = Math.max(A[1], D[1]), foot = Math.min(A[1], D[1]);
      if (u > Math.min(f.run[0], f.run[1]) && u < Math.max(f.run[0], f.run[1])) { i = 99; d = (top - 1 / den - (top - foot - 1.6 / den) * (u - f.run[0]) / (f.run[1] - f.run[0]) + (hrand(Math.floor(X * den / 2), 4, ws, 45) - 0.5) / den - Y) * den; wide = 1.05; d = Math.abs(d); }
    } else for (let k = Math.floor((X - 20) / every); k <= Math.ceil((X + 20) / every); k++) {
      if (hrand(k, 5, ws, 43) < 0.14) continue;
      const dir = hrand(k, 3, ws, 46) < 0.72 ? -1 : 0.7, c = (k + 0.15 + hrand(k, 1, ws, 44) * 0.7) * every + dir * (0.35 + 0.35 * hrand(k, 2, ws, 47)) * (Y - 12) + (hrand(row >> 1, k, ws, 48) - 0.5) * 2.4 / den;
      const q = (X - c) * den;
      if (Math.abs(q) < Math.abs(d)) { d = q; i = k; wide = hrand(row, k, ws, 49) < 0.6 ? 1 : 0.55; }
    }
    d = Math.abs(d);
    const r = hrand(Math.floor(X * den), row, ws, 50);
    C[y * w + x] = d < wide ? (r < 0.62 ? 3 : 2) : d < wide + 0.9 && r < 0.42 ? 1 : 0;
  }
  return C;
}

// paint one face (w x h texels) into ImageData-like buffer d at (ox, oy) of an atlas of width W
// f: {mat, mat2, st, w, h, face ('px','nx','py','ny','pz','nz': before the piece was turned), N (its normal as it lies),
//     t0, t1 (how high its top and bottom rows are in the piece: 1..0), long (which axis of the face the piece runs along), den
//     (texels a unit), P (its corners on the weapon), seed, bs (its solid's own seed: what runs round a corner), ws (the
//     weapon's: what runs from one piece to the next), wear, pat, calm (how much its texels stray: 1), marks, tone (all of it a
//     shade up or down: +1, -0.5), even (how little darker it is at its foot than its top: 0..1), run (slag that runs along it, not down),
//     glow, rivets, rust, tape (a turn of it round this
//     piece), tag (a label on it)}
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
  const den = f.den || 0.5, calm = f.calm === undefined ? 1 : f.calm;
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
  // the grain of a painted surface: a texel or two or three alike along the piece, now and then two rows deep (the concept
  // art's surfaces are calm: patches, not speckle).  -> [its shade, its tint] 0..1
  const run = (x, y, k = 0) => {
    const a = alongX ? x : y;
    let r = alongX ? y : x;
    if (hrand(r, 7, seed, 101 + k) < 0.36) r -= 1;
    const l = 1 + Math.floor(hrand(r, 1, seed, 102 + k) * 2.99);
    const c = Math.floor((a + Math.floor(hrand(r, 2, seed, 103 + k) * l)) / l);
    return [hrand(c, r, seed, 104 + k), hrand(c, r, seed, 105 + k)];
  };
  // where a texel lies in the light -> a step of ramp k
  const lit = (k, y) => {
    const n = R.n(k) - 1, warm = R.warm[k], along = belly * (BELLY[k] === undefined ? 0.1 : BELLY[k]);
    let s;
    if (ny > 0.9) s = (warm ? 0.9 : 0.74) + along;
    else if (ny < -0.9) s = 0.06 + along * 0.5;
    else {
      const t = h > 1 ? t0 + (t1 - t0) * (y + 0.5) / h : (t0 + t1) / 2;
      s = 0.45 + (t - 0.5) * (warm ? Math.max(WARM, DEPTH[k] || 0) : DEPTH[k] || 0.4) * (1 - (f.even || 0)) + ny * SLOPE + along - (nx > 0.6 ? 0.07 : 0);
      if (h > 2) { if (y === 0) s += 0.03; if (y === h - 1) s -= 0.06; }
      if (warm) s = Math.min(s, ny > 0.3 ? 0.86 : 0.76);          // (the palest of it is for what faces the sky)
    }
    return s * n + tone * n / 6;
  };
  // (along it: 1 at its brightest, somewhere about the middle, to -1 at an end)
  const mid = 0.5 + (hrand(3, 5, f.bs === undefined ? seed : f.bs, 109) - 0.5) * 0.3, full = nx > 0.6 || w < 4 ? 0 : Math.min(1, w / 9);
  let belly = 0;
  // a texel of ramp k at step s (+ its run's stray and tint): the plain painted surface
  const paint = (k, s, x, y, stray = 1) => {
    const [r, q] = run(x, y, k === mat ? 0 : 20);
    s += (r < 0.17 ? -1 : r > 0.84 ? 1 : (r - 0.5) * 0.6) * (STRAY[k] || 0.8) * stray * calm * Math.max(0.5, (R.n(k) - 1) / 6);
    // (the palest step of copper, brass or gold is for what faces the sky: a patch of an upright side does not stray into it)
    if (R.warm[k] && k !== 'a' && ny < 0.9) s = Math.min(s, (R.n(k) - 1) * (ny > 0.3 ? 0.89 : 0.8) + Math.max(0, tone) * 0.6);
    let c = R.at(k, Math.round(clamp(s, 0, R.n(k) - 1) * 2) / 2);
    // a run a touch redder, or a touch greyer, than the one beside it - copper: redder, or nearer to ochre
    if (R.tint[k]) {
      const f = k === 'm' || k === 'l' ? 0.5 : 1;                 // (bare iron hardly; a scrapper's scoured can runs from pink to khaki)
      if (k === 'l' && R.own.l && R.r.l[5][0] > R.r.l[5][2] * 1.3) c = q < 0.34 ? [c[0] * 1.03, c[1] * 0.95, c[2] * 1.02] : q > 0.66 ? [c[0] * 0.97, c[1] * 1.03, c[2]] : c;
      else if (q < 0.3) c = [c[0] * (1 + 0.03 * f), c[1] * (1 - 0.04 * f), c[2] * (1 - 0.07 * f)];
      else if (q > 0.72) c = R.warm[k] ? [c[0] * 0.98, c[1] * 1.06, c[2] * 0.98] : [c[0] * (1 - 0.02 * f), c[1], c[2] * (1 + 0.05 * f)];
    }
    return c;
  };
  const glowCol = f.glow ? hexToRgb(f.glow) : R.glow;
  // dark openings in a side: [where along it, where down it (0..1 of the face), how wide, how high (units)]
  let marks = null;
  if (f.marks && side && !(f.N && Math.abs(f.N[2]) < 0.6)) {
    marks = f.marks.map(([u, v, mw, mh]) => {
      const W2 = Math.min(Math.max(1, Math.round(mw * den)), w - 2), H2 = Math.min(Math.max(1, Math.round(mh * den)), h - 2);
      const X = Math.round(u * (w - W2));
      return [f.face === 'nz' ? w - W2 - X : X, Math.max(1, Math.round(v * (h - H2))), W2, H2];
    }).filter((m) => m[2] > 0 && m[3] > 0);
  }
  if (st === 'molten' && f.P && f.P.length === 4) f._cracks = slag(f, w, h, den, ny);
  // ---- the styles
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      { const u = (x + 0.5) / w - mid; belly = full * (1 - 2 * Math.pow(Math.abs(u) / (u < 0 ? mid : 1 - mid), 1.4)); }
      let g = null;
      let k = mat, base = null, stray = 1;
      if (st === 'glow' || st === 'crystal_glow') {
        // light in a block of glass, painted like anything else of its colour: pale at its top edge, deep at its foot and on its ends
        // (concept_railgun_alien_00); a crystal cut, a facet of it brighter here and there
        let s = lit('g', y) + (st === 'crystal_glow' ? 0.6 + ((x + 2 * y) % 5 === 0 ? 0.8 : 0) : 0.3) - (nx > 0.9 ? 0.8 : 0);
        if (f.glow) { const G7 = f._g || (f._g = lightRamp(glowCol)), [r] = run(x, y, 40); s = clamp(Math.round((s + (r < 0.17 ? -1 : r > 0.84 ? 1 : 0) * 0.8) * 2) / 2, 0, 6); const a = Math.floor(s), b = Math.min(6, a + 1); const col = mixc(G7[a], G7[b], s - a); set(x, y, col, mulc(col, 0.45)); continue; }
        const col = paint('g', s, x, y, 0.8);
        set(x, y, col, mulc(col, 0.45));                          // (the light on it does the rest: both whole, it burns out white)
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
          : mixc([17, 20, 24], [54, 66, 75], clamp(0.3 - (cx + cy) * 0.8, 0, 1));
        if (!rim && w * h > 8 && x === Math.floor(w * 0.35) && y === Math.floor(h * 0.35)) col = lamp ? [255, 255, 255] : [104, 120, 130];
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
      if ((st === 'vent' || st === 'slots' || st === 'slotted') && Math.abs(ny) < 0.9 && nx < 0.6) {
        // openings cut through its sides, upright and as wide as the metal left between them.  vent: all of its height;
        // slots: a texel wide, in the middle rows of what is turned to the light - its top edge and the ridge below run on unbroken,
        // some of them not cut right through (concept_sniper_alien_00); slotted: those too that are turned to the ground
        // (concept_shotgun_scrap_00)
        const a = alongX ? x : y, c = alongX ? y : x, L = alongX ? w : h, A = alongX ? h : w;
        if (st !== 'vent') {
          const lo = A > 2 ? 1 : 0, hi = A > 4 ? Math.floor(A / 2) : A > 2 ? A - 2 : A - 1;
          if (c >= lo && c <= hi && a > 0 && a < L - 1 && a % 2 === 1 && (st === 'slotted' || !(ny < -0.3 && A > 2))) { set(x, y, ny < -0.3 ? mulc(R.at('d', 0), 0.72) : paint('d', hrand(a, c, seed, 26) < 0.72 ? 0.3 : R.n('d') * 0.5, x, y, 0.4)); continue; }
        } else {
          const q = Math.max(1, Math.round(den * 2.4)), lo = A > 3 ? 1 : 0, i = a - q;
          if (c >= lo && c <= A - 1 - lo && i >= 0 && a < L - q) {
            if (Math.floor(i / q) % 2 === 0) { set(x, y, paint('d', c === lo ? 0 : 0.5, x, y, 0.3)); continue; }
            if (i % q === q - 1) { set(x, y, paint(k, lit(k, y) + 0.5, x, y, 0.8)); continue; }
          }
        }
      }
      if (st === 'pad') {
        // a black pad let into a plate, its edge worn ragged: the plate, greys, near black, black (concept_experiment_00)
        const q = Math.min(x, y, w - 1 - x, h - 1 - y), r = hrand(x, y, seed, 33), n = R.n('d') - 1;
        if (q > 1 || (q === 1 && r > 0.3) || (q === 0 && r > 0.93)) { set(x, y, paint('d', q < 2 ? n * 0.78 : q === 2 && r > 0.66 ? n * 0.3 : 0, x, y, q < 2 ? 1 : 0.2)); continue; }
      }
      if (st === 'pair') {
        // a plate with two mouths in it, side by side along its longer way (concept_special_shotgun_00's worked brass)
        const u = (x + 0.5) / w, v = (y + 0.5) / h, cx = Math.floor(u * 5), cy = Math.floor(v * 3);
        if ((cx === 1 || cx === 3) && cy === 1) { set(x, y, mulc(R.at('d', 1), 0.8)); continue; }
        // (the light on it by how high each texel lies, however it is turned)
        let t = 0.5;
        if (f.P) { const Y = f.P.map((p) => p[1]), lo = Math.min(...Y), hi = Math.max(...Y); t = (Y[0] + (Y[1] - Y[0]) * u + (Y[3] - Y[0]) * v - lo) / (hi - lo || 1); }
        set(x, y, paint(mat, (N - 1) * (0.16 + 0.78 * t) + tone * (N - 1) / 6, x, y, 0.5));
        continue;
      }
      if (st === 'eye') {
        const e = EYE[Math.min(4, Math.floor((y + 0.5) / h * 5))][Math.min(4, Math.floor((x + 0.5) / w * 5))], q = e[0] === 'c' && !R.own.c ? 'g' : e[0];
        set(x, y, R.at(q, (+e.slice(1)) * (R.n(q) - 1)));
        continue;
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
        base = lit('w', y) + (hrand(c, 0, seed, 11) < 0.16 ? -0.5 : 0);
        if (hrand(Math.floor(a / 4), Math.floor(c / 2), seed, 13) > 0.93) base -= 1;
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
        const by = y - (hrand(y >> 1, x >> 1, seed, 22) < 0.5 ? y & 1 : 0), wide = 1 + Math.floor(hrand(by, 5, seed, 24) * 2.6), r = hrand(Math.floor((x + Math.floor(hrand(by, 3, seed, 25) * wide)) / wide), by, seed, 23);
        const t = (ny > 0.9 ? 1 : ny < -0.9 ? 0 : h > 1 ? t0 + (t1 - t0) * (y + 0.5) / h : (t0 + t1) / 2) + belly * 0.3;
        // (a patch of pale green has a violet or a grey one beside it as often as it has a dark)
        k = r < (mat === 's' ? 0.44 : 0.86) - t * 0.42 ? 'p' : r < 0.92 ? 's' : 'm';
        set(x, y, paint(k, lit(k, y) - (k === 's' && hrand(x, by, seed, 28) < 0.4 ? 1.1 : 0), x, y, 0.8));
        continue;
      }
      if (st === 'blade') {
        // steel: pale along the middle of its back, dark toward its guard and its point (concept_rifle_00, concept_sniper_alien_00)
        k = 'b';
        base = lit('b', y) + (side ? 0.3 : 0);
        if (side && h >= 3 && y === h - 1) base += 1.3;          // (the ground edge catches the light)
      }
      if (st === 'crystal') {
        // a cut stone, or a stud: four facets, the uppermost (it stands on its corner) brightest, the lowest in shadow
        const cx = (x + 0.5) / w - 0.5, cy = (y + 0.5) / h - 0.5;
        base = (R.n(k) - 1) * [0.55, 0.22, 0.95, 0.72][(cx < 0 ? 1 : 0) + (cy < 0 ? 2 : 0)] + tone * (R.n(k) - 1) / 6;
        stray = 0.4;
      }
      if (st === 'stud') {
        // a plate with a dark hole at its heart (concept_blunderbust_00's lock, the medallion on concept_railgun_alien_00)
        if (x === w >> 1 && y === h >> 1) { set(x, y, mulc(R.at('d', 0.4), 0.8)); continue; }
        base = lit(k, y) + (x === 0 || y === 0 ? 0.35 : x === w - 1 || y === h - 1 ? -0.4 : 0);
      }
      if (st === 'inlay') {
        // an iron emblem let into the side: a paler heart, a dark rim
        const cx = (x + 0.5) / w - 0.5, cy = (y + 0.5) / h - 0.5;
        k = f.mat2 || 'd';
        base = R.n(k) * (Math.max(Math.abs(cx), Math.abs(cy)) < 0.22 ? 0.85 : 0.35);
        stray = 0.6;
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
          // pale at its heart, dim toward its edges, a brown stain of age here and there round them (concept_experiment_00)
          const q = Math.max(Math.abs((x + 0.5) / w - 0.5), Math.abs((y + 0.5) / h - 0.5)) * 2, r = hrand(x, y, seed, 31);
          const v = 134 - 78 * q * q + (r - 0.5) * 22, col = q > 0.5 && r > 0.66 ? [v * 1.12, v * 0.94, v * 0.8] : [v, v, v];
          set(x, y, col, mulc(col, 0.35));
          continue;
        }
        k = 'd';
      }
      if (st === 'molten' && f._cracks) {
        const v = f._cracks[y * w + x], q = hrand(x, y, seed, 41);
        if (v === 3) { const hot = q > 0.82 ? [179, 29, 0] : q > 0.4 ? [146, 20, 9] : [127, 10, 0]; set(x, y, hot, mulc(hot, 0.62)); continue; }
        if (v === 2) { const hot = q > 0.5 ? [144, 62, 10] : [122, 46, 5]; set(x, y, hot, mulc(hot, 0.55)); continue; }
        if (v === 1) { const c = q > 0.5 ? [101, 11, 3] : q > 0.25 ? [74, 33, 24] : [110, 46, 40]; set(x, y, c, mulc(c, 0.25)); continue; }
      }
      // ---- the plain surface
      let s = base === null ? lit(k, y) : base;
      if (pat === 'lacquer' && (k === 'p' || k === 's')) {
        // lacquered: calm, deep, one long shine under its upper edge
        stray *= 0.3;
        s += side || ny > 0.3 ? (y === (h > 3 ? 1 : 0) && belly > -0.35 ? 1.5 : -0.45) : 0;
      } else if (pat === 'grain' && k === 'w') {
        // figured wood: dark bands wandering along the grain, bright between
        const a = alongX ? x : y, c = alongX ? y : x, q = Math.sin(c * 1.9 + Math.sin(a * 0.45 + seed % 7) * 1.7);
        s += q > 0.45 ? -1.3 : q < -0.5 ? 0.9 : 0;
        stray *= 0.5;
      }
      let c = paint(k, s, x, y, stray);
      // ---- rivets: bolt heads near the corners of bigger faces, each with its shadow - a riveted finish has a row of them along
      // the top of a plate and another along its foot
      if (side && w >= 6 && h >= 4 && (f.rivets || ((pat === 'riveted' || pat === 'lab') && k === 'p'))) {
        const row = pat === 'riveted' && w >= 9, at = row ? (x - 1) % 3 === 0 && x < w - 1 : x === 1 || x === w - 2, m = k === 's' ? 'p' : 'm';
        if (at && (y === 1 || y === h - 2)) c = R.at(m, R.n(m) - 1.1);
        else if (at && (y === 2 || y === h - 1)) c = mulc(c, 0.66);
      }
      // ---- the finish
      if (pat === 'engraved' && w >= 6 && h >= 4 && (mat === 'p' || mat === 'm') && side) {
        // an inset line round the face, and a curl of scrollwork every so often along it
        const inset = (x === 1 || x === w - 2) && y >= 1 && y <= h - 2 || (y === 1 || y === h - 2) && x >= 1 && x <= w - 2;
        const cx = x % 8, cy = y - Math.floor(h / 2);
        const curl = w >= 10 && h >= 6 && x > 2 && x < w - 3 && ((cx === 3 && Math.abs(cy) <= 1) || (cx === 4 && cy === -1) || (cx === 5 && cy === 0) ||
          (cx === 4 && cy === 1)) && hrand(Math.floor(x / 8), 0, seed, 72) > 0.4;
        if (inset || curl) c = mixc(c, R.at('a', R.n('a') * 0.35 + (h - y) / h * R.n('a') * 0.4), curl ? 0.9 : 0.62);
      } else if (pat === 'camo' && (mat === 'p' || mat === 's')) {
        const b = hrand(Math.floor(x / 4), Math.floor(y / 3), seed, 51) + hrand(Math.floor((x + 2) / 3), Math.floor((y + 1) / 4), seed, 52);
        if (b > 1.35) c = mixc(c, R.at('s', R.n('s') - 1), 0.55); else if (b < 0.55) c = mixc(c, R.at('d', 1), 0.5);
      } else if (pat === 'circuit' && (mat === 'p' || mat === 's') && w >= 5 && h >= 4) {
        const line = (y % 4 === 2 && hrand(Math.floor(x / 5), y, seed, 61) > 0.4) || (x % 6 === 3 && hrand(x, Math.floor(y / 5), seed, 62) > 0.6);
        if (line) { c = mixc(c, glowCol, 0.4); g = mulc(glowCol, 0.18); }
      } else if (pat === 'glyph' && (mat === 'p' || mat === 's') && w >= 6 && h >= 5) {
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
      } else if (pat === 'hazard' && k === 'p' && side && w >= 7 && h >= 4 && y >= h - 2 && hrand(x, y, seed, 73) > 0.12) {
        // a band of warning stripes along the foot of its plates, chipped
        c = Math.floor((x + (h - 1 - y)) / 2) % 2 ? mulc([206, 164, 44], 0.72 + 0.12 * belly + (y === h - 2 ? 0.14 : 0)) : [26, 24, 22];
      } else if (pat === 'worn' && (k === 'p' || k === 's')) {
        // rubbed to the bare metal along its edges, and here and there on the flat
        const rim = x === 0 || y === 0 || x === w - 1 || y === h - 1, r = run(x, y, 80)[0];
        if (r < (rim ? 0.34 : 0.05)) c = mixc(R.at('l', (R.n('l') - 1) * (0.55 + 0.25 * (ny > 0.3 || y === 0 ? 1 : 0))), c, 0.25);
      } else if (pat === 'lab' && f.tag && side && w >= 7 && h >= 4) {
        // the laboratory's label: pale, two lines of small print
        const q = f.face === 'nz' ? w - 1 - x : x, u = q - (w - 6), v = y - 1;
        if (u >= 0 && u < 4 && v >= 0 && v < 2) c = v === 1 && u !== 3 ? [92, 96, 92] : [178, 184, 174];
      }
      if (f.tape && w >= 7 && nx < 0.6) {
        // a turn or two of silver tape round it, its end torn
        const q = f.face === 'nz' ? w - 1 - x : x, u = q - 1 - Math.floor(hrand(1, 2, f.bs | 0, 74) * (w - 5));
        if (u >= 0 && u < 3 && (u < 2 || hrand(y, 3, seed, 75) > 0.55)) c = mulc([150, 148, 142], (0.5 + 0.34 * clamp((s + 1) / N)) * (u === 1 ? 0.88 : 1) * (hrand(q, y, seed, 76) < 0.16 ? 0.8 : 1));
      }
      // ---- wear: a scratch (a lighter texel or two), grime at the foot, rust where the paint is gone
      if (wear > 0) {
        const r2 = hrand(x >> 1, y, seed, 91);
        if (r2 < wear * 0.035) c = [c[0] * 1.25 + 8, c[1] * 1.23 + 7, c[2] * 1.2 + 6];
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
