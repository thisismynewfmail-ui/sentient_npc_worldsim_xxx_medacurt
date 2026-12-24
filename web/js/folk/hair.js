// Hair, in blocks. A square cap over the skull and, standing off it, slabs laid like shingles: a fringe that hangs well out over the
// brow and past an eye, each slab a step further along than the one above and turned only part of the way; behind it more of them
// down the temples, stepping outward, darker the deeper they lie - and what is long enough hangs on chains that swing (chains.js):
// a tail, a curtain down the back, braids. A strand that will not lie down stands up from the crown, crooked.
//
//   STYLES   every style the simulation gives out (sentient/life/npc.py HAIR_STYLES, culture.py), by its parts
//   slab     one block, facing forward: where, how large, how far it leans, how much light gets to it
//   fall     a row of them along a line of points [x, y, z, how wide]
//   strand   blocks on a chain, that hang
//   sheet    the strands painted once, for all of them to cut their faces from: patches a pixel wide in five tones, a band of light
//            below the crown, rose in the shade and at the ends
//
// The genes: hair_thick is how full it all is, the curl how it breaks (waves bend a fall, curls break it up, coils stand out in a
// cloud), ears are here too. A hat takes the crown (COVER: how far down): what would stand above its brim is not made, the rest
// hangs from under it - and when it comes off the whole head of hair is there.
import * as THREE from 'three';
import { U } from '../skin.js';
import { ramp, noise, patch, mix, hexToRgb, clamp, lerp, lum, faceIter } from './paint.js';
import { rng } from '../util.js';

// fringe, side, back: how far down the head the cap comes (rows of 8), v: how full it stands, locks: how long those before the ears are
const STYLES = {
  long_straight: { fringe: 'blunt', side: 7.8, back: 8, v: 0.6, locks: 8, curtain: 10 }, long_waves: { fringe: 'swept', side: 7.8, back: 8, v: 0.75, locks: 8, curtain: 10, wave: 1 }, hime: { fringe: 'blunt', side: 7.8, back: 8, v: 0.6, locks: 4.6, hime: 1, curtain: 11 },
  shoulder: { fringe: 'parted', side: 7.8, back: 8, v: 0.65, locks: 5.4, curtain: 4.6 }, layered: { fringe: 'swept', side: 7.8, back: 8, v: 0.75, locks: 5.2, curtain: 5, wave: 0.5, flick: 1 }, bob: { fringe: 'blunt', side: 8, back: 8, v: 0.78, bob: 2.4 }, pixie: { fringe: 'side', side: 5.8, back: 7, v: 0.7, tufts: 2 },
  short_waves: { fringe: 'swept', side: 7.4, back: 8, v: 0.9, bob: 1.4, wave: 1 }, ponytail: { fringe: 'swept', side: 7.2, back: 7.8, v: 0.72, locks: 2.4, tail: 'low' }, high_ponytail: { fringe: 'wispy', side: 6.8, back: 7.4, v: 0.58, locks: 3.6, tail: 'high' }, side_ponytail: { fringe: 'side', side: 7, back: 7.8, v: 0.66, locks: 3, tail: 'side' },
  braid: { fringe: 'parted', side: 7, back: 7.8, v: 0.6, locks: 3.4, braid: 'back' }, twin_braids: { fringe: 'parted', side: 7.2, back: 7.8, v: 0.58, braid: 'twin' }, twin_tails: { fringe: 'blunt', side: 7, back: 7.4, v: 0.6, locks: 3.4, tail: 'twin' }, bun: { fringe: 'parted', side: 6.8, back: 7.6, v: 0.58, locks: 3.2, bun: 'back' },
  updo: { fringe: 'side', side: 6.6, back: 7.4, v: 0.62, locks: 2.2, bun: 'top' }, space_buns: { fringe: 'wispy', side: 6.8, back: 7.4, v: 0.6, locks: 3.6, bun: 'twin' }, bun_sticks: { fringe: 'side', side: 7, back: 7.6, v: 0.64, locks: 4.6, bun: 'sticks' }, messy_bun: { fringe: 'wispy', side: 6.8, back: 7.4, v: 0.72, locks: 3.4, bun: 'messy' },
  buzz: { fringe: 'edge', side: 4.6, back: 6.4, v: 0.12 }, crew: { fringe: 'crop', side: 4.6, back: 6.4, v: 0.36 }, side_part: { fringe: 'side_m', side: 4.8, back: 6.6, v: 0.46 }, messy: { fringe: 'messy', side: 5.2, back: 6.9, v: 0.58, tufts: 6 }, slick_back: { fringe: 'slick', side: 5.2, back: 7.2, v: 0.42 }, undercut: { fringe: 'side_m', side: 2.4, back: 3.6, v: 0.52, shaved: 1 },
  shaggy: { fringe: 'messy', side: 7, back: 8, v: 0.78, tufts: 5, bob: 1.2, locks: 2.6 }, swept: { fringe: 'swept', side: 6.4, back: 7.6, v: 0.66 }, curly_top: { fringe: 'curls', side: 4.6, back: 6, v: 0.6, curls: 9 }, long_tied: { fringe: 'slick', side: 6.4, back: 7.6, v: 0.48, tail: 'low' }, long_loose: { fringe: 'parted', side: 7.8, back: 8, v: 0.62, locks: 5.4, curtain: 6 },
  warrior_braid: { fringe: 'slick', side: 2, back: 4, v: 0.48, shaved: 1, braid: 'back' }, receding: { fringe: 'recede', side: 5, back: 6.8, v: 0.22 }, bald: null,
  // the peoples' own (culture.py)
  crown_braid: { fringe: 'parted', side: 6.8, back: 7.6, v: 0.56, locks: 3, crown: 1 }, victory_rolls: { fringe: 'rolls', side: 7.2, back: 8, v: 0.66, bob: 2.2 }, finger_waves: { fringe: 'waves', side: 7.4, back: 8, v: 0.5, wave: 1, bob: 1 }, desert_coils: { fringe: 'parted', side: 7.2, back: 7.8, v: 0.6, braid: 'many', beads: 1 }, frost_braids: { fringe: 'parted', side: 6.8, back: 7.6, v: 0.56, braid: 'twin', crown: 1, beads: 1 }, fur_mane: { fringe: 'messy', side: 8, back: 8, v: 0.95, curtain: 5, tufts: 4, locks: 4 },
  leaf_locs: { fringe: 'locs', side: 7.2, back: 8, v: 0.66, locs: 1, beads: 1 }, vine_topknot: { fringe: 'slick', side: 6, back: 7, v: 0.5, bun: 'top', beads: 1 }, court_curls: { fringe: 'parted', side: 7.2, back: 8, v: 0.72, ringlets: 1 }, laurel_updo: { fringe: 'parted', side: 6.8, back: 7.6, v: 0.62, bun: 'back', crown: 1, locks: 2.6 }, sleek_bob: { fringe: 'side', side: 8, back: 8, v: 0.5, bob: 2.2, sharp: 1 }, crop_fade: { fringe: 'crop', side: 3, back: 4.6, v: 0.36, shaved: 1 },
  mohawk: { fringe: 'hawk', side: 1, back: 2, v: 0.1, shaved: 1, hawk: 1 }, half_shave: { fringe: 'swept', side: 7.4, back: 7.8, v: 0.72, half: 1, locks: 4.6 }, wired_dreads: { fringe: 'locs', side: 5, back: 7, v: 0.55, locs: 1, beads: 1, shaved: 1 }, plaits_ringed: { fringe: 'parted', side: 6.8, back: 7.6, v: 0.58, braid: 'twin', beads: 1 }, miner_knot: { fringe: 'slick', side: 5.6, back: 7, v: 0.5, bun: 'back' },
  neon_bob: { fringe: 'blunt', side: 8, back: 8, v: 0.66, bob: 2.6, sharp: 1, dip: 1 }, idol_tails: { fringe: 'blunt', side: 7, back: 7.4, v: 0.66, locks: 5, tail: 'twin', dip: 1 }, wolf_cut: { fringe: 'messy', side: 7.8, back: 8, v: 0.86, curtain: 4, tufts: 3, flick: 1, locks: 4 }, topknot: { fringe: 'slick', side: 4, back: 5.8, v: 0.4, shaved: 1, bun: 'top' }, temple_loops: { fringe: 'parted', side: 7.2, back: 8, v: 0.6, loops: 1, curtain: 9 }, elder_fall: { fringe: 'parted', side: 7.8, back: 8, v: 0.58, locks: 9, curtain: 12, beads: 1 },
};
export const HAIR_NAMES = Object.keys(STYLES);
// (how many rows of the head a hat has, by its style: hats.js)
export const COVER = { straw: 1.6, wide: 1.6, boater: 1.6, cap: 2.3, baseball: 2.5, top: 1.5, beanie: 3.0, fur: 3.1, toque: 1.8, helmet: 3.6, hardhat: 2.6, hood: 8, scarf: 6, circlet: 0, animal_hood: 8, bucket: 2.6, eboshi: 1.2, headband: 0, kanzashi: 0, peaked: 2.2, diadem: 0, coif: 6, turban: 3.0, veil: 5, laurel: 0, antlers: 0, crown: 0, gasmask: 0, visorband: 0, kettle: 2.5, tricorne: 1.8, bonnet: 6 };
const LIGHT = new Set(['circlet', 'diadem', 'headband', 'kanzashi', 'laurel', 'crown', 'antlers', 'visorband', 'gasmask']), PLAIN = new Set(['buzz', 'crew', 'receding', 'slick_back', 'mohawk', 'topknot', 'crop_fade', 'elder_fall', 'updo', 'long_tied', 'warrior_braid']);

const _q = new THREE.Quaternion(), _e = new THREE.Euler(), _v = new THREE.Vector3(), _m = new THREE.Matrix4(), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), O = new THREE.Vector3();

export function hair(C) {
  const { app, B } = C, hs = app.hairstyle || {}, name = hs.style || 'crew', R = rng(C.seed + 41), hc = hexToRgb(app.hair || '#3a2a1a'), tex = app.hairtex || 'straight', st = STYLES[name] === undefined ? STYLES.crew : STYLES[name];
  const hatS = C.hat ? C.hat.style || 'cap' : null, cover = hatS ? COVER[hatS] ?? 2.4 : 0, topOff = !!hatS && !LIGHT.has(hatS), H = (C.hr = { R, hc, cover, topOff, hood: cover > 5, curl: tex === 'curly' || tex === 'coily' ? 1 : 0, coil: tex === 'coily', wave: (st && st.wave) || (tex === 'wavy' ? 0.6 : 0), st, name, m: R() < 0.5 ? -1 : 1, dye: hs.dye ? hexToRgb(hs.dye) : st && st.dip ? [[238, 92, 168], [92, 214, 236], [168, 112, 240], [120, 236, 170]][C.seed % 4] : null });
  sheet(C, H); beard(C, H, hs.facial);
  if (!st) { faceIter(C.L.head, 'base', 'top', (c) => { if (noise(c.fx, c.fy, 3) < 0.06) C.P.lit(c.x, c.y, 0.3); }); ears(C, H, 9); return; }
  H.v = st.v * (H.curl && !st.shaved ? (H.coil ? 1.75 : 1.3) : 1) * (0.72 + clamp(app.hairthick ?? 0.5) * 0.56) * lerp(0.9, 1, B.grow);
  scalp(C, H); cap(C, H); ears(C, H, st.side); if (!H.hood) { fringe(C, H); hairline(C, H); }
  if (st.locks && !(H.hood && hatS !== 'hood')) sidelocks(C, H);
  if (st.curtain) curtain(C, H); if (st.bob) bob(C, H); if (st.tail) tails(C, H); if (st.braid) braids(C, H); if (st.locs) locs(C, H); if (st.ringlets) ringlets(C, H); if (st.loops) loops(C, H);
  if (st.bun) buns(C, H); if (st.crown && !topOff) crown(C, H); if (st.hawk && !topOff) hawk(C, H);
  if (!topOff) { if (st.tufts) tufts(C, H, st.tufts); if (st.curls || (H.curl && !st.shaved && !st.bun)) curls(C, H, st.curls || 8); if (noise(C.seed, 7, 3) < 0.7 && B.grow > 0.4 && !H.curl && !PLAIN.has(name)) ahoge(C, H); }
}

// ------------------------------------------------------------------------------------------------- the strands
function sheet(C, H) {
  const { hc, wave, curl, dye } = H, s = C.seed + 41, W = 9, L = 16, r = (H.sheet = C.rect(W, L)), rg = (H.rag = C.rect(W, 3.5)); if (!r) return;
  const l = lum(hc), sat = clamp((Math.max(...hc) - Math.min(...hc)) / 150), dk = l < 0.2 ? 0.42 : l > 0.7 ? 0.8 : 0.9, rose = mix(ramp(hc, -0.32), l > 0.5 ? [206, 108, 104] : [176, 58, 70], 0.04 + sat * 0.3);
  // (a patch is a skin pixel wide and one or two long, as on a skin; every fourth or so catches the light or loses it)
  const at = (H.tone = (x, y, len = L * U) => {
    const t = clamp(y / len), xx = x + (wave ? Math.round(Math.sin(y * 0.42) * 1.3 * wave) : 0); let k = curl ? patch(xx, y, s, 2, 2) * 0.24 + ((x * 2 + y) % 5 === 0 ? 0.08 : 0) : patch(xx, y, s, 2, 4) * 0.13 + patch(xx + 50, y, s + 1, 2, 2) * 0.07;
    k = k * dk + (t < 0.05 ? -0.06 : t < 0.3 ? 0.08 + (t > 0.1 && t < 0.22 && patch(xx, 3, s + 7, 2, 9) > -0.6 ? 0.2 : 0) : t < 0.6 ? 0.0 : -0.06 - (t - 0.6) * 0.2); if (l < 0.2) k += t > 0.1 && t < 0.26 && patch(xx, 5, s + 3, 2, 9) > -0.3 ? 0.14 : 0;
    let c = ramp(hc, k); if (t > 0.4) c = mix(c, rose, clamp((t - 0.4) * 1.1) * (patch(xx, y, s + 9, 2, 4) > 0 ? 0.95 : 0.3)); if (dye && t > 0.42) c = mix(c, ramp(dye, k * 0.8), clamp((t - 0.42) * 3.4)); return c;
  });
  C.fill(r, (x, y, w, h) => at(x, y, h)); C.fill(rg, (x, y, w, h) => { const d = [0, 1, 0, 2, 1, 3][Math.floor(noise(x >> 1, 3, s + 2) * 6)]; return y >= h - d ? null : at(x, L * U - h + y); });
}
// the faces of a piece cut from the sheet: x0 across it, y0 down it (skin pixels); rag: its ends ragged
function cut(H, w, h, d, x0, y0, rag) {
  const S = rag ? H.rag : H.sheet; if (!S) return null; const W = S[2], q = (v, m) => ((v % m) + m) % m, ww = Math.min(w, W), dd = Math.min(d, W), at = (v, n) => S[0] + Math.min(Math.round(q(v, W)), W - n), hh = Math.min(h, S[3]), y = rag ? S[1] + S[3] - hh : S[1] + Math.min(Math.max(0, y0), Math.max(0, S[3] - hh));
  return { front: [at(x0, ww), y, ww, hh], back: [at(x0 + 3, ww), y, ww, hh], right: [at(x0 + 2, dd), y, dd, hh], left: [at(x0 + 5, dd), y, dd, hh], top: [at(x0 + 1, ww), H.sheet[1] + 5.5, ww, Math.min(dd, 3)], bottom: [at(x0 + 2, ww), H.sheet[1] + 13, ww, Math.min(dd, 2.5)] };
}

// one block of it that faces forward (or, out: the way it faces): c its middle, s its size, tilt: how far its lower end swings to the
// image's left, degrees; tip: how far its lower end comes forward
function slab(C, H, x, y, z, w, h, t, tilt = 0, sh = 1, o = {}) {
  const F = cut(H, w, h, t, o.x0 ?? H.R() * 9, o.y0 ?? clamp(8.6 - y, 0, 8) * 1.25, o.rag && h <= 3.5); if (!F) return;
  C.S.box(o.j || 'head', [x, y, z], [w, h, t], F, { rot: [(o.tip || 0) * -0.0175, 0, tilt * 0.01745], sh, taper: o.taper });
}
// a row of blocks through points [x, y, z, width], each on its own place along the line, turned part of the way to it.
// o: t (thick), out (which way it faces; away from the middle of the head if not said), x0, y0 (where on the sheet), rag, sh, j, m (mirrored), lean
function fall(C, H, pts, o = {}) {
  const j = o.j || 'head', m = o.m || 1, x0 = o.x0 ?? H.R() * 9, t = o.t ?? 1.05, n = pts.length - 1, bend = (H.wave ? H.wave * 0.3 : 0) + (H.curl ? 0.36 : 0); let y = o.y0 ?? 0.6;
  const P = pts.map((p, i) => [(p[0] + (i ? (i % 2 ? bend : -bend) : 0)) * m, p[1], p[2], p[3]]);
  for (let i = 0; i < n; i++) {
    const a = P[i], b = P[i + 1]; Y.set(a[0] - b[0], a[1] - b[1], a[2] - b[2]); const L = Y.length(); if (L < 0.05) continue; Y.multiplyScalar(1 / L); const mx = (a[0] + b[0]) / 2, mz = (a[2] + b[2]) / 2, last = i === n - 1;
    X.copy(Y); if (Math.abs(Y.y) > 0.5) { const k = o.lean ?? 0.6; Y.set(Y.x * k, Y.y, Y.z * k).normalize(); } const len = L * Math.max(0.75, X.dot(Y));
    if (o.out) O.set(o.out[0] * m, o.out[1], o.out[2]); else O.set(mx * 0.22, 0.12, mz * 0.22); O.addScaledVector(Y, -O.dot(Y)); if (O.lengthSq() < 1e-6) O.set(0, 0, -1); O.normalize(); Z.copy(O).negate(); X.crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y);
    _m.makeBasis(X, Y, Z); _e.setFromRotationMatrix(_m, 'XYZ'); const ov = i ? 0.4 : 0.1, w = last && n > 1 ? lerp(a[3], b[3], 0.45) : Math.max(a[3], b[3] * 0.94), F = cut(H, w, len, t, x0 + i * 0.5, y, last && o.rag !== 0 && len < 3.4 && w > 0.7); y += len;
    if (F) C.S.box(j, [mx + (Y.x * ov) / 2, (a[1] + b[1]) / 2 + (Y.y * ov) / 2, mz + (Y.z * ov) / 2], [w, len + ov, t * (1 - i * 0.05)], F, { rot: [_e.x, _e.y, _e.z], taper: o.point && last ? [0.4, 0.7] : null, sh: (o.sh ?? 1) * (i ? 1 : 0.98) });
  }
  C.pieces.push({ hair: true });
}

// a hanging row of blocks on a chain. a: name, j, at, w, t, len, n, prof (how wide each block is), keep, stiff, dir, braid, rag
function strand(C, H, a) {
  const n = a.n || 3, L = a.len / n, b = C.chain(a.name, a.j || 'head', a.at, Array(n).fill(L), { stiff: a.stiff ?? 0.1, drag: a.drag ?? 0.07, weight: a.weight ?? 1, keep: a.keep || ['head', 'back'], r: a.r ?? a.t * 0.42, back: a.back !== false }), x0 = a.x0 ?? H.R() * 9, P = a.prof || [1, 1.05, 0.95, 0.6];
  for (let i = 0; i < n; i++) {
    const at = (f) => { const q = f * (P.length - 1), k = Math.min(P.length - 2, Math.floor(q)); return lerp(P[k], P[k + 1], q - k); }, w0 = a.w * at(i / n), w1 = a.w * at((i + 1) / n), last = i === n - 1;
    if (a.braid) {
      // plaited: each block turned against the last, waisted between them
      const F = cut(H, w0, L, a.t, x0 + i, 2 + i * 1.5, false); if (F) C.S.box(b[i], [0, -L / 2, 0], [w0 * 1.04, L * 0.98, a.t * (w0 / a.w)], F, { rot: [0, (i % 2 ? 0.5 : -0.5) * 0.4, i % 2 ? 0.17 : -0.17], taper: [0.7, 0.78] });
      const G = cut(H, w0 * 0.7, L * 0.6, a.t * 0.7, x0 + 3 + i, 5, false); if (G) C.S.box(b[i], [0, -L * 0.92, 0], [w0 * 0.74, L * 0.5, a.t * 0.74], G, { rot: [0, 0.78, 0], sh: 0.86 }); continue;
    }
    const F = cut(H, w0, L, a.t, x0, (a.y0 || 1.5) + i * L, last && a.rag !== 0 && L < 3.4), ov = i ? 0.28 : 0.1; if (F) C.S.box(b[i], [(i % 2 ? 0.08 : -0.08) * a.w, -L / 2 + ov / 2, 0], [lerp(w0, w1, last ? 0.4 : 0.2), L + ov, a.t * lerp(1, 0.78, i / n)], F, { sh: i ? 1 : 0.94 });
    if (H.wave || H.curl) { const G = cut(H, w0 * 0.5, L * 0.7, a.t * 0.6, x0 + 4, 4 + i, false); if (G) C.S.box(b[i], [(i % 2 ? 1 : -1) * w0 * 0.36, -L / 2, 0.12], [w0 * 0.5, L * 0.74, a.t * 0.95], G, { rot: [0, 0, i % 2 ? 0.2 : -0.2] }); }
  }
  C.pieces.push({ hair: true }); return b;
}

const TIE = [[200, 58, 78], [46, 44, 54], [228, 196, 78], [86, 138, 214], [70, 138, 96], [232, 228, 218], [150, 82, 150]], BEAD = [[214, 176, 74], [178, 60, 52], [82, 146, 150], [226, 220, 204]];
const tieCol = (C, k = 0) => (C.app.hairtie ? hexToRgb(C.app.hairtie) : TIE[(C.seed + k) % TIE.length]), ring = (C, j, y, w, d, col, h = 0.5, gloss = 0.35) => C.piece(j, [0, y, 0], [w, h, d], col, { gloss });

// ------------------------------------------------------------------------------------------------- on the skull
function scalp(C, H) {
  // under the cap the skin is hair-coloured too, so no scalp shows between the falls; a shave is only a shadow on it
  const { L, P } = C, { st, hc, tone } = H, sh = st.shaved, thin = st.fringe === 'edge' || st.fringe === 'recede', put = (c, k) => P.tint(c.x, c.y, ramp(tone(c.fx, c.fy), -0.12), k);
  faceIter(L.head, 'base', 'top', (c) => put(c, st.fringe === 'recede' && c.fy > 9 ? 0.35 : thin ? 0.8 : st.fringe === 'hawk' ? 0.3 : 1));
  for (const f of ['right', 'left', 'back']) faceIter(L.head, 'base', f, (c) => { const u = f === 'back' ? 9 : f === 'right' ? 15 - c.fx : c.fx, rows = (f === 'back' ? st.back : st.side) * 2 - (u < 2 && st.side < 6 ? 2 : 0); if (c.fy < rows) put(c, thin ? 0.8 : 1); else if (sh && c.fy < 12) P.tint(c.x, c.y, ramp(hc, -0.2), 0.32 - (c.fy - rows) * 0.018); });
}
// the hair's own edge on the face's canvas (face.js _base calls it): behind the fringe the brow is in hair, not bare
function hairline(C, H) {
  const { st, tone, cover, topOff } = H, F = st.fringe, was = C.facePaint, thin = F === 'edge' || F === 'recede', M = { blunt: 14, swept: 12, parted: 9, wispy: 11, side: 12, messy: 13, locs: 12, waves: 11, rolls: 9, curls: 14, crop: 14, side_m: 13, slick: 9, edge: 14, recede: 3, hawk: 0 }[F] ?? 9;
  C.facePaint = (g) => {
    for (let x = 0; x < 64; x += 4) {
      const m = Math.abs(x + 2 - 32) / 32, raw = F === 'recede' ? 2 + (m > 0.72 ? 6 : 0) : M + Math.pow(m, 2.4) * (st.side > 6 ? 24 : 12) + (F === 'parted' ? -Math.max(0, 8 - Math.abs(x + 2 - 32)) * 0.8 : 0) + (noise(x >> 2, 3, g.n) - 0.4) * 7 - (st.shaved ? 3 : 0), lim = Math.round(raw / 4) * 4;
      for (let y = 0; y < 46; y++) for (let e = 0; e < 4; e++) if (y < lim) g.lay(x + e, y, ramp(tone((x + e) >> 2, 4 + (y >> 2)), -0.26), thin ? 0.72 : 1); else if (!thin && y < lim + 4) g.lit(x + e, y, -0.06);
    }
    if (was) was(g);
  };
}
function cap(C, H) {
  const { L, P, B } = C, { st, tone, v, cover, topOff } = H, o = L.head, rag = (n) => [0, 1, 0, 2, 1][Math.floor(noise(n >> 1, 2, C.seed) * 5)], half = st.half ? 1 : 0;
  if (st.fringe === 'hawk') return;
  if (st.fringe === 'edge') { for (const f of ['top', 'right', 'left', 'back']) faceIter(o, 'over', f, (c) => { const lim = f === 'top' ? 99 : (f === 'back' ? st.back : st.side) * 2 - (f !== 'back' && (f === 'right' ? 15 - c.fx : c.fx) < 2 ? 2 : 0); if (c.fy < lim && c.fy >= cover * 2) P.set(c.x, c.y, ramp(H.hc, (noise(c.fx, c.fy, C.seed) - 0.5) * 0.26)); }); }
  else {
    // lit on the crown and round it, rose towards the nape, the parting a line of shade
    if (!topOff) faceIter(o, 'over', 'top', (c) => { if (st.fringe === 'recede' && c.fy > 8 && Math.abs(c.fx - 7.5) < 5) return; P.set(c.x, c.y, ramp(tone(c.fx, 4 + (c.fy >> 2)), 0.05 + (c.fy < 4 ? -0.05 : 0) - (st.fringe === 'parted' && Math.abs(c.fx - 7.5) < 0.6 ? 0.4 : 0))); });
    for (const f of ['right', 'left']) faceIter(o, 'over', f, (c) => { const u = f === 'right' ? 15 - c.fx : c.fx, gone = half && (f === 'left') === (H.m > 0); if (c.fy < cover * 2) return; let lim = gone ? 3 : st.side * 2 - (c.fy > 2 ? rag(u + (f === 'left' ? 30 : 0)) : 0); if (st.side < 6) { if (u < 3) lim += 2; else if (u < 9) lim = Math.min(lim, 7.4); else lim += 1; } if (c.fy < lim) P.set(c.x, c.y, ramp(tone(c.fx + 7, c.fy * 1.5 + 1, 32), 0.02 - (c.fy > lim - 2 ? 0.08 : 0))); });
    faceIter(o, 'over', 'back', (c) => { const lim = st.back * 2 - rag(c.fx + 60); if (c.fy >= cover * 2 && c.fy < lim) P.set(c.x, c.y, ramp(tone(c.fx + 3, c.fy * 1.6 + 1, 32), (c.fy < 3 ? 0.08 : 0) - (c.fy > 12 ? 0.06 : 0))); });
    faceIter(o, 'over', 'front', (c) => { if (c.fy >= cover * 2 && c.fy < (st.fringe === 'recede' ? 0 : ['none', 'slick'].includes(st.fringe) ? 1 : 3)) P.set(c.x, c.y, ramp(tone(c.fx, 2), -0.1)); });
  }
  // a box with a little more to it than the skull, fullest at the back of the crown, drawn in at the nape
  const W = [['head', 1]], hw = B.headW / 2, g = 0.1 + v * 0.46, bk = 4.1 + v * 0.95, R = (r, y, gx, b, sh = 1, f = 4.1) => ({ r, y, w: (hw + gx) * 2, f: -f, b, W, sh }), rows = st.back, list = topOff ? [R(cover, 8 - cover, g * 0.8, bk - 0.2)] : [R(0, 8.1 + v * 0.62, g * 0.8, bk - 0.14, 1.03, 4.0), R(1, 7.0 + v * 0.4, g, bk)];
  if (rows > 5.2 && cover < 4) list.push(R(5, 3, g, bk + 0.05)); if (rows > 6.8 && cover < 6) list.push(R(6.6, 1.4, g * 0.86, bk - 0.25, 0.96));
  const a = list[list.length - 1]; if (rows > a.r + 0.1) list.push(R(rows, 8 - rows, (a.w / 2 - hw) * 0.8, a.b - (rows > 6.8 ? 0.45 : 0.1), 0.92)); if (cover < rows) C.S.loft({ j: 'head', part: o, layer: 'over', rings: list, top: !topOff });
  // drawn together at the nape: a block at either corner, the gathered middle between them
  if (rows > 7.4 && v > 0.4 && !st.bob && !st.curtain && !H.hood) { for (const q of [1, -1]) slab(C, H, q * (hw + g - 1.35), 1.75, bk - 0.1, 2.5, 1.7, 0.9, 0, 0.93, { y0: 9 }); slab(C, H, 0, 2.0, bk - 0.05, 2.7, 1.3, 0.8, 0, 1.02, { y0: 4 }); }
}
function ears(C, H, side) {
  // an ear shows below hair cut short of it; long ones (the Elder Remnant's, by their gene) come through hair
  const { B, app } = C, g = clamp((app.face || {}).ears || 0, -1.5, 1.5), long = app.cu === 'elder' && B.grow > 0.3 ? 1 : 0; if ((side >= 6 && !long) || (C.hr && C.hr.hood)) return;
  const sk = ramp(C.sk, -0.02), w = 0.4 + g * 0.1, h = 1.5 + g * 0.24, x = B.headW / 2;
  for (const s of [-1, 1]) { C.piece('head', [s * (x + w / 2 - 0.06), 2.75, 0.35], [w, h, 0.95], sk, { gloss: 0.05, taper: [0.9, 0.7], rot: [0, s * -0.12, 0] }); C.piece('head', [s * (x + w - 0.04), 2.7, 0.3], [0.05, h * 0.55, 0.42], ramp(C.warm || sk, -0.16), { gloss: 0, rot: [0, s * -0.12, 0] }); if (long) { C.piece('head', [s * (x + 0.42), 3.5, 1.0], [0.3, 0.75, 1.9], sk, { gloss: 0.05, rot: [0.42, s * 0.24, 0], taper: [0.8, 0.9] }); C.piece('head', [s * (x + 0.66), 4.1, 1.95], [0.22, 0.42, 1.0], sk, { gloss: 0.05, rot: [0.5, s * 0.24, 0] }); } }
}

// ------------------------------------------------------------------------------------------------- the fringe
// (x to the image's left, y up from the chin, z forward is minus; what lies deeper has less light)
function fringe(C, H) {
  const { st, R, cover, topOff, v, m } = H, g = clamp(v, 0.2, 1.1), lid = topOff ? 8.1 - cover : 99, j = (k = 0.4) => (R() - 0.5) * k, up = (y) => (y > 7 ? (g - 0.72) * 0.9 : y > 5 ? (g - 0.72) * 0.35 : 0), bend = (H.wave ? H.wave * 0.28 : 0) + (H.curl ? 0.34 : 0); let n = 0;
  // S: a slab; under a hat only what is below its brim. B: its like on both sides
  const S = (x, y, z, w, h, t, tilt = 0, sh = 1, o = {}) => {
    n++; y += up(y); if (topOff) { const top = y + h / 2; if (y - h / 2 > lid - 0.5) return; if (top > lid) { h -= top - lid; y -= (top - lid) / 2; } z = Math.min(z, -4.15 - t * 0.5); }
    slab(C, H, (x + (n % 2 ? bend : -bend) * (y < 7 ? 1 : 0)) * m, y, z - (g - 0.72) * 0.3, w, h, t, tilt * m, sh, { tip: y < 7 ? 5 : 0, ...o });
  }, both = (f) => { f(1); f(-1); }, E = { rag: 1 };
  // the temples: blocks a step further out each, down to the cheek, in the shade of what lies over them
  const temple = (s, low = 1) => { S(s * 3.45, 7.35, -3.4, 1.8, 1.4, 2.2, 0, 0.76); S(s * 3.72, 5.6, -3.7, 2.4, 2.35, 2.4, 0, 0.72); S(s * 4.32, 3.78, -3.8, 1.75, 1.5, 2.2, 0, 0.74); if (low) S(s * 4.42, 2.4, -3.8, 1.1, 1.6, 2.0, 0, 0.72, E); };
  switch (st.fringe) {
    case 'swept':
      // the long bang from the parting down past one eye - broad, drawn in, and broad again where it ends; the temples behind it; on the
      // other side a short one that leans away over the dark of the parting; a strand that has come loose
      temple(1); S(0.55, 8.2, -4.0, 2.55, 2.5, 2.6, 28, 1.05); S(2.3, 8.0, -3.8, 0.95, 1.2, 2.0, 28, 0.94); S(2.2, 6.85, -4.75, 1.1, 2.3, 1.1, 12, 1.0); S(1.6, 6.35, -5.0, 1.95, 2.5, 1.2, 28, 1.06); S(2.15, 4.95, -5.25, 1.45, 1.9, 1.05, 29, 1.04); S(3.12, 3.35, -5.45, 1.75, 2.6, 1.0, 38, 1.03, E);
      S(-2.8, 7.6, -4.65, 2.2, 2.35, 1.7, -27, 1.02); S(-2.0, 6.6, -4.1, 3.0, 2.6, 0.7, 0, 0.7); S(-4.0, 5.9, -4.0, 1.35, 2.3, 2.3, 0, 0.8); S(-4.32, 4.2, -4.0, 1.65, 1.45, 2.2, 0, 0.78); S(-4.6, 2.88, -4.0, 1.5, 1.5, 2.1, 0, 0.76, E); S(0.15, 5.7, -4.45, 0.85, 1.8, 0.4, 6, 0.96); break;
    case 'parted': both((s) => { temple(s); S(s * 1.25, 8.2, -4.1, 2.5, 1.9, 2.5, s * 20, 1.05); S(s * 2.35, 6.65, -5.05, 2.2, 2.4, 1.15, s * 27, 1.03); S(s * 3.4, 4.85, -5.25, 1.8, 2.2, 1.05, s * 24, 1.0, E); }); S(-0.35, 6.5, -4.6, 0.6, 1.5, 0.35, -9, 0.95); break;
    case 'blunt': both((s) => temple(s)); for (let i = -2; i < 3; i++) { const o = Math.abs(i) % 2 ? 0.16 : 0, d = Math.abs(i); S(i * 1.62, 8.25, -3.9, 1.72, 1.9, 2.8, i * 3, 1.05 - o * 0.4); S(i * 1.7, 5.85 - d * 0.08, -4.95 - o, 1.74, 3.2 + j(0.3), 1.1, i * 2, 1.02 - o * 0.4, E); } break;
    case 'wispy': both((s) => temple(s, 1)); for (const [x, y, w, h, t] of [[2.45, 6.1, 1.8, 3.0, 10], [0.85, 6.5, 1.35, 2.5, 4], [-0.7, 6.7, 1.2, 2.1, -4], [-2.35, 6.1, 1.8, 3.0, -10]]) { S(x * 0.92, 8.25, -3.9, w + 0.2, 1.8, 2.7, t * 0.4, 1.04); S(x, y, -4.95, w, h + j(0.4), 1.0, t, 1.01, E); } break;
    case 'side': case 'waves':
      temple(1); temple(-1, 0); S(-2.35, 8.3, -4.0, 2.5, 1.8, 2.6, 12, 1.05); S(-0.35, 7.75, -4.85, 2.7, 2.0, 1.4, 22, 1.07); S(1.45, 6.5, -5.15, 2.5, 2.3, 1.15, 30, 1.05); S(2.95, 4.9, -5.35, 2.0, 2.3, 1.05, 33, 1.02); S(3.85, 3.5, -5.2, 1.5, 1.9, 1.0, 30, 0.98, E); S(-3.55, 6.6, -4.75, 1.6, 2.4, 1.3, -8, 0.95); S(-3.95, 4.7, -4.75, 1.3, 2.0, 1.2, -4, 0.92, E); break;
    case 'none': case 'rolls':
      for (let i = -2; i < 3; i++) S(i * 1.6, 8.0, -3.9, 1.7, 1.9, 1.7, 0, i % 2 ? 0.98 : 1.03); both((s) => S(s * 4.1, 5.6, -4.1, 0.8, 2.6, 0.8, s * 6, 0.95, E));
      if (st.fringe === 'rolls' && !topOff) both((s) => { C.S.box('head', [s * 2.25, 9.0 + g * 0.7, -2.7], [3.2, 2.1, 2.6], cut(H, 3, 2, 2.5, 1, 3), { rot: [0.12, s * 0.12, s * 0.22] }); C.S.box('head', [s * 2.25, 9.0 + g * 0.7, -4.06], [1.5, 1.0, 0.3], C.swatch(ramp(H.hc, -0.5), { gloss: 0 }), { rot: [0.12, s * 0.12, s * 0.22] }); }); break;
    case 'slick': if (!topOff) for (let i = -2; i < 3; i++) { const h = Math.abs(i) % 2 ? 0.16 : 0; S(i * 1.62, 8.05 + h, -3.8, 1.7, 1.7, 1.6, 0, 1.02 - h * 0.3, { y0: 1.5 }); C.S.box('head', [i * 1.66, 8.55 + g * 0.72 + h, -0.4], [1.72, 0.7, 6.4], cut(H, 1.7, 0.7, 6.4, i + 3, 2), { sh: 1.02 - h * 0.3 }); } break;
    case 'crop': for (let i = 0; i < 6; i++) { const x = (i - 2.5) * 1.36; S(x, 7.7 + (i % 2) * 0.16, -4.05, 1.4, 2.1 + (i % 2) * 0.4, 1.5, j(12), i % 2 ? 1.04 : 0.96, { tip: 0 }); } S(0, 8.35, -2.2, 7.6, 0.9, 4.4, 0, 1.02, { tip: 0 }); break;
    case 'side_m':
      S(-2.9, 8.35, -3.4, 2.0, 1.5, 2.4, -12, 0.98); S(-0.7, 8.75, -3.9, 2.7, 1.6, 2.6, 5, 1.05); S(1.75, 8.45, -4.1, 2.6, 1.7, 2.4, 16, 1.06); S(3.3, 7.45, -4.2, 1.8, 1.7, 1.6, 24, 1.0); S(3.95, 6.3, -4.1, 1.1, 1.5, 1.3, 12, 0.94, E); S(-3.8, 7.0, -3.9, 1.0, 1.8, 1.2, -4, 0.92); S(-1.2, 7.3, -4.4, 3.2, 1.5, 0.7, 8, 0.86); S(1.5, 7.1, -4.5, 2.8, 1.4, 0.8, 16, 0.92); S(0.6, 9.05, -1.4, 5.6, 0.8, 3.4, 4, 1.0, { tip: 0 }); break;
    case 'messy': both((s) => temple(s, st.side > 6 ? 1 : 0)); for (let i = 0; i < 6; i++) { const x = (i - 2.5) * 1.42, q = (i % 2 ? 1 : -1) * 9 + j(16); S(x * 0.94, 8.4, -3.9, 1.7, 1.9, 2.6, q * 0.5, 1.04); S(x + q * 0.02, 6.55 + j(0.6), -4.95 - (i % 2) * 0.3, 1.6, 2.6, 1.05, q, i % 2 ? 1.05 : 0.98, E); } break;
    case 'curls': for (let i = 0; i < 8; i++) { const x = (i - 3.5) * 1.14, q = 1.6 + R() * 0.7; C.S.box('head', [x, 7.7 + g * 0.6 + j(0.8), -4.4 - (i % 2) * 0.4], [q, q, q], cut(H, q, q, q, i, 3 + (i % 3)), { rot: [j(0.6), j(0.6), j(0.8)], sh: i % 2 ? 1.04 : 0.96 }); } break;
    case 'locs': both((s) => temple(s, 0)); for (let i = 0; i < 6; i++) { const x = (i - 2.5) * 1.5, l = 2.3 + R(); S(x, 8.2, -3.95, 1.05, 1.9, 2.6, 0, 1.02); S(x * 1.05, 6.9 - l * 0.4, -4.95, 1.0, l + 1.2, 1.0, x * 2, i % 2 ? 1.0 : 0.94); } break;
    case 'recede': both((s) => S(s * 3.85, 6.9, -3.7, 0.9, 1.8, 1.4, 0, 0.94)); break;
    default: break;
  }
  C.pieces.push({ hair: true });
}
function sidelocks(C, H) {
  const { st, R, v, m } = H, len = st.locks, W = st.hime ? 2.0 : 1.55, long = len > 4.2, x = C.B.headW / 2 + 0.28 + v * 0.55;
  for (const s of [1, -1]) {
    if (st.half && s === -m) continue; const l = len + (R() - 0.5) * 0.8;
    if (long) { strand(C, H, { name: 'lock' + (s < 0 ? 'L' : 'R'), at: [s * x, 3.7, -2.7], w: W, t: 1.6, len: l, n: l > 6 ? 4 : 3, prof: st.hime ? [1, 1.02, 1.02, 1] : [1, 1.08, 0.9, 0.42], keep: ['head', 'back', 'arms'], stiff: 0.24, back: false }); fall(C, H, [[s * (x - 0.3), 7.0, -2.3, 2.4], [s * x, 3.3, -2.7, 1.9]], { out: [s, 0, -0.2], t: 1.5, rag: 0, sh: 0.97 }); }
    else fall(C, H, [[s * (x - 0.35), 6.6, -2.2, 2.2], [s * x, 4.2, -2.7, 1.9], [s * (x + 0.02), 4.2 - l * 0.62, -2.8, 1.25], [s * (x + 0.3), 4.2 - l, -3.1, 0.5]], { out: [s, 0, -0.3], t: 1.25 });
  }
}

// ------------------------------------------------------------------------------------------------- behind
function curtain(C, H) {
  // falls of hair side by side down the back: long, each on a chain of its own; to the shoulders, two courses of blocks on the head
  const { st, R, v } = H, n = 5, len = st.curtain, k = len > 7 ? 4 : 3, zb = 3.5 + v * 0.62;
  if (len < 7) { for (let i = 0; i < 6; i++) { const u = (i / 5 - 0.5) * 2, l = len * (0.8 + R() * 0.3) - 0.6, x = u * 3.7, z = zb + 0.5 - u * u * 0.7, o = (i % 2) * 0.22; fall(C, H, [[x, 2.4, z, 1.85], [x * 1.04, 0.5, z + 0.12 + o, 2.0], [x * 1.05, 0.5 - l * 0.55, z + 0.05 + o, 1.9], [x * (st.flick ? 1.2 : 1.0), 0.5 - l, z - 0.35 + (st.flick ? 0.7 : 0) + o, 1.1]], { out: [u * 0.3, 0, 1], t: 1.15, x0: i * 1.6, y0: 6, sh: i % 2 ? 1 : 0.94 }); } return; }
  for (let i = 0; i < n; i++) { const u = (i / (n - 1) - 0.5) * 2, l = len * (1 - Math.abs(u) * (st.hime ? 0 : 0.14)) + (R() - 0.5) * (st.hime ? 0 : 1), z = 3.35 + v * 0.6 - Math.abs(u) * 0.8; strand(C, H, { name: 'fall' + i, at: [u * 3.2, 1.0, z], w: 2.15, t: 1.5 - (i % 2) * 0.25, len: l, n: k, prof: st.flick ? [1, 1.08, 1, 0.7] : st.hime ? [1, 1.03, 1.03, 1.02] : [1, 1.1, 1, 0.5], keep: ['back', 'head'], stiff: 0.08, x0: i * 1.9 }); }
}
function bob(C, H) {
  const { st, R, v, m } = H, n = 6, len = st.bob, sharp = st.sharp, zb = 3.2 + v * 0.62;
  for (let i = 0; i < n; i++) { const u = (i / (n - 1) - 0.5) * 2, l = len * (sharp ? 1 : 0.84 + R() * 0.34); fall(C, H, [[u * 3.5, 2.6, zb + 0.35 - u * u * 0.6, 1.9], [u * (3.7 + v * 0.3), 0.9, zb + 0.3 - u * u * 0.6, 2.0], [u * (3.6 + v * 0.3), 0.9 - l, zb - (sharp ? 0.5 : -0.15) - u * u * 0.5, sharp ? 1.8 : 1.0]], { out: [u * 0.4, 0, 1], t: 1.3, x0: i * 1.7, y0: 7, rag: sharp ? 0 : 1 }); }
  for (const s of [1, -1]) for (let i = 0; i < 4; i++) { if (st.half && s === -m) continue; const z = 2.3 - i * 1.6, x = C.B.headW / 2 + v * 0.58, l = len + 0.5 + (sharp ? i * 0.4 : (R() - 0.4) * 0.5); fall(C, H, [[s * x, 3.2, z, 1.85], [s * (x + 0.16), 1.2, z, 1.95], [s * (x + (sharp ? 0.02 : -0.25)), 1.2 - l, z - 0.1, sharp ? 1.75 : 1.0]], { out: [s, 0, 0], t: 1.15, x0: i * 2 + 1, y0: 6, rag: sharp ? 0 : 1 }); }
}
function tails(C, H) {
  const { st, topOff, v } = H, col = tieCol(C, st.tail === 'low' ? 1 : 0), kind = topOff && st.tail === 'high' ? 'low' : st.tail, k = lerp(0.7, 1, C.B.grow);
  const tail = (nm, at, len, w, o = {}) => {
    // out of the tie one full block, hinged across its middle, and a tip set off to one side
    const segs = [0.8 * k, len * 0.34, len * 0.34, len * 0.32], b = C.chain(nm, 'head', at, segs, { stiff: 0.045, root: 0.6, drag: 0.045, weight: 1, keep: ['head', 'back'], r: 0.8, dirs: [o.out || [0, -0.35, 1], o.mid || [0, -1, 0.12], [0, -1, 0], [0, -1, 0]].map((d) => { const l = Math.hypot(...d); return d.map((q) => q / l); }) }), dir = new THREE.Vector3(...(o.out || [0, -0.35, 1])).normalize(); _q.setFromUnitVectors(_v.set(0, -1, 0), dir); _e.setFromQuaternion(_q, 'XYZ'); const r0 = [_e.x, _e.y, _e.z], B = (n, c, s, x0, y0, q = {}) => C.S.box(b[n], c, s, cut(H, s[0], s[1], s[2], x0, y0, q.rag), q), sd = H.m;
    B(0, [dir.x * 0.35 * k, dir.y * 0.35 * k, dir.z * 0.35 * k], [1.9, 1.7 * k, 1.7], 0, 3, { rot: r0, sh: 0.9 }); C.piece(b[0], [dir.x * 0.5, dir.y * 0.5, dir.z * 0.5], [2.15, 0.6, 1.95], col, { rot: r0, gloss: 0.3 });
    B(1, [0, -segs[1] * 0.5 + 0.3, 0.1], [w, segs[1] + 0.7, w * 0.62], 1, 1.5, { sh: 1.03 }); B(1, [-sd * w * 0.36, -segs[1] * 0.62, 0.34], [w * 0.44, segs[1] * 1.05, w * 0.5], 5, 3, { rot: [0, 0, sd * -0.09], sh: 0.96 });
    B(2, [0, -segs[2] * 0.5 + 0.12, 0.06], [w * 0.97, segs[2] + 0.4, w * 0.58], 1, 5.5, { rag: segs[2] < 3.2 }); B(2, [sd * w * 0.34, -segs[2] * 0.62, 0.3], [w * 0.42, segs[2] * 1.1, w * 0.46], 4, 7, { rot: [0, 0, sd * 0.1], sh: 0.95, rag: segs[2] < 3 }); B(3, [-sd * w * 0.2, -segs[3] * 0.4 + 0.12, 0], [w * 0.44, segs[3] + 0.6, w * 0.4], 3, 10, { rag: segs[3] < 2.8 });
    C.pieces.push({ hair: true });
  }, L = (kind === 'high' ? 9.4 : kind === 'twin' ? 9.0 : 7.8) * k, zb = 3.6 + v * 0.8;
  if (kind === 'low') tail('tail', [0, 1.3, zb], L, 3.7); else if (kind === 'high') tail('tail', [0, 6.7, 4.0 + v * 0.8], L, 3.5, { out: [0, 0.35, 1], mid: [0, -1, 0.5] }); else if (kind === 'side') tail('tail', [-3.9 - v * 0.5, 2.2, 1.3], L * 0.95, 3.1, { out: [-1, -0.3, 0.2], mid: [-0.25, -1, 0] }); else for (const s of [1, -1]) tail('tail' + (s < 0 ? 'L' : 'R'), [s * (3.8 + v * 0.55), topOff ? 2.6 : 5.9, 1.7], L, 2.9, { out: [s, 0.15, 0.35], mid: [s * 0.35, -1, 0.1] });
}
function braids(C, H) {
  const { st, v } = H, kind = st.braid, k = lerp(0.68, 1, C.B.grow), bead = BEAD[C.seed % 4], one = (nm, at, len, w, o = {}) => { const n = Math.round(len / 1.45), b = strand(C, H, { name: nm, at, w, t: w * 0.94, len, n, braid: 1, prof: [1, 1, 0.92, 0.72], keep: ['head', 'back', 'arms'], stiff: o.stiff ?? 0.1 }), e = b[b.length - 1], L = len / n; ring(C, e, -L + 0.05, w * 0.82, w * 0.82, st.beads ? bead : tieCol(C, 2)); C.S.box(e, [0, -L - 0.75, 0], [w * 0.62, 1.4, w * 0.55], cut(H, w * 0.6, 1.4, w * 0.5, 2, 9, true), { taper: [0.6, 0.6] }); if (st.beads && n > 3) for (const i of [1, 3]) if (b[i]) ring(C, b[i], -0.05, w * 1.02, w, i === 1 ? bead : ramp(bead, -0.2), 0.36); };
  if (kind === 'back') one('braid', [0, 1.2, 3.35 + v * 0.7], 9.2 * k, 1.95); else if (kind === 'twin') for (const s of [1, -1]) one('braid' + (s < 0 ? 'L' : 'R'), [s * (3.75 + v * 0.55), 1.7, 0.7], 8.2 * k, 1.6, { stiff: 0.14 }); else for (let i = 0; i < 7; i++) { const u = (i / 6 - 0.5) * 2; one('coil' + i, [u * 4.0, 1.3, 3.5 - u * u * 3.2], (6.0 - Math.abs(u) * 1.3) * k, 0.95, { stiff: 0.16 }); }
}
function locs(C, H) {
  const { R, st } = H, k = lerp(0.7, 1, C.B.grow);
  for (let i = 0; i < 9; i++) { const a = (i / 8 - 0.5) * 3.9, x = Math.sin(a) * 4.3, z = Math.cos(a) * 4.0, l = (4.6 + R() * 2.6) * k; if (st.shaved && Math.abs(a) > 1.3) continue; const b = strand(C, H, { name: 'loc' + i, at: [x, 2.4, z], w: 1.0, t: 1.0, len: l, n: 3, prof: [1, 1.04, 1, 0.9], rag: 0, stiff: 0.18, keep: ['head', 'back', 'arms'] }); if (st.beads && i % 2 === 0) ring(C, b[2], -0.6, 1.14, 1.14, [[214, 176, 74], [120, 200, 130], [200, 90, 60], [96, 200, 224]][(C.seed + i) % 4], 0.42); }
}
function ringlets(C, H) {
  for (let i = 0; i < 7; i++) { const u = (i / 6 - 0.5) * 2, b = C.chain('ringlet' + i, 'head', [u * 3.95, 1.7, 3.5 - u * u * 4.2], [1.3, 1.3, 1.2, 1.1], { stiff: 0.2, drag: 0.08, weight: 0.8, keep: ['head', 'back', 'arms'], r: 0.55 }); b.forEach((n, q) => { const L = 1.3 - q * 0.07; for (let e = 0; e < 2; e++) C.S.box(n, [e ? 0.2 : -0.2, -L * (0.25 + e * 0.5), e ? -0.14 : 0.14], [1.3 - q * 0.1, L * 0.56, 1.3 - q * 0.1], cut(H, 1.2, 0.8, 1.2, q * 2 + e, 3 + q), { rot: [0, 0.4 * (e ? 1 : -1), e ? 0.34 : -0.34] }); }); }
  C.pieces.push({ hair: true });
}
function loops(C, H) {
  for (const s of [1, -1]) { for (let i = 0; i < 6; i++) { const a = (i / 5) * Math.PI * 1.7 - 0.4; C.S.box('head', [s * (4.6 + H.v * 0.5), 2.6 + Math.cos(a) * 1.7, 0.7 + Math.sin(a) * 1.7], [1.0, 1.5, 1.05], cut(H, 0.95, 1.5, 1, i, 3), { rot: [-a + Math.PI / 2, 0, 0] }); } C.piece('head', [s * (4.65 + H.v * 0.5), 4.2, -0.4], [1.2, 0.36, 1.2], [214, 176, 74], { gloss: 0.5 }); }
  C.pieces.push({ hair: true });
}
function buns(C, H) {
  const { st, topOff, hood, v } = H, col = tieCol(C, 1), ball = (x, y, z, r, o = {}) => { for (const [a, b, c, q, sh] of [[2, 1.75, 1.75, 1, 1], [1.6, 2.1, 1.5, 4, 1.02], [1.5, 1.5, 2.12, 6, 0.97]]) C.S.box('head', [x, y, z], [r * a, r * b, r * c], cut(H, r * a, r * b, r * c, q, 3), { rot: o.rot, sh }); C.S.box('head', [x, y, z], [r * 1.72, r * 1.72, r * 1.72], cut(H, r * 1.7, r * 1.7, r * 1.7, 2, 4), { rot: [0.78, 0.4, 0.3], sh: 0.96 }); C.pieces.push({ hair: true }); };
  let k = st.bun; if (topOff && k !== 'back') k = hood ? null : 'back'; if (hood || !k) return;
  if (k === 'back') { ball(0, 3.2, 4.7 + v, 1.65); C.piece('head', [0, 3.2, 3.8 + v], [2.5, 2.4, 0.4], col, { gloss: 0.3 }); } else if (k === 'top') { ball(0, 9.6 + v * 0.95, 0.9, 1.75); C.piece('head', [0, 8.35 + v, 0.9], [2.4, 0.5, 2.4], col, { gloss: 0.3 }); }
  else if (k === 'twin') for (const s of [1, -1]) { ball(s * 3.2, 9.0 + v * 0.8, 1.0, 1.5, { rot: [0, 0, -s * 0.3] }); C.piece('head', [s * 2.8, 8.1 + v * 0.85, 1.0], [2.0, 0.45, 2.0], col, { rot: [0, 0, -s * 0.3], gloss: 0.3 }); }
  else if (k === 'sticks') { ball(0.9, 8.4 + v * 0.8, 2.9, 1.65); for (const s of [1, -1]) { C.piece('head', [0.9, 8.8 + v * 0.8, 2.9], [0.24, 0.24, 6.2], [226, 218, 200], { rot: [0.5, s * 0.75, 0], gloss: 0.4 }); C.piece('head', [0.9 + s * 2.05, 10.2 + v * 0.8, 0.9], [0.5, 0.5, 0.5], [190, 52, 52], { gloss: 0.6 }); } }
  else { ball(0.3, 9.1 + v * 0.85, 1.7, 1.65, { rot: [0.3, 0.3, 0.2] }); for (let i = 0; i < 7; i++) { const a = H.R() * 6.3, x = 0.3 + Math.sin(a) * 1.3, z = 1.7 + Math.cos(a) * 1.3, y = 9.6 + v * 0.85; fall(C, H, [[x, y, z, 0.9], [0.3 + Math.sin(a) * 2.3, y + 0.5 + H.R(), 1.7 + Math.cos(a) * 2.3, 0.3]], { out: [0, 1, 0], t: 0.45 }); } C.piece('head', [0.2, 8.1 + v * 0.95, 1.6], [2.4, 0.45, 2.4], col, { gloss: 0.3 }); }
}
function crown(C, H) {
  const n = 13; for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, r = 4.15 + H.v * 0.66, x = Math.sin(a) * r, z = Math.cos(a) * r; C.S.box('head', [x, 6.9 + H.v * 0.4 + (Math.cos(a) < -0.5 ? 0.3 : 0), z], [2.3, 1.2, 1.2], cut(H, 2.3, 1.1, 1.1, i, 3 + (i % 3)), { rot: [i % 2 ? 0.3 : -0.3, a, i % 2 ? 0.2 : -0.2], taper: [0.84, 0.84] }); }
  C.pieces.push({ hair: true });
}
function hawk(C, H) { for (let i = 0; i < 8; i++) { const z = -3.8 + i * 1.1, h = 2.6 + Math.sin((i / 7) * Math.PI) * 1.6; fall(C, H, [[0, 7.6, z, 1.5], [0, 7.8 + h * 0.6, z + 0.2, 1.4], [(H.R() - 0.5) * 0.3, 7.8 + h, z + 0.7, 0.5]], { out: [1, 0, 0], t: 1.35, x0: i }); } }
function tufts(C, H, n) { for (let i = 0; i < n; i++) { const a = H.R() * Math.PI * 2, r = 1.2 + H.R() * 2.2, y = 7.9 + H.v * 0.95, x = Math.sin(a) * r, z = Math.cos(a) * r * 0.9 + 0.4; fall(C, H, [[x, y, z, 1.7], [x + Math.sin(a) * 1.1, y + 0.45, z + Math.cos(a) * 1.1, 1.4], [x + Math.sin(a) * 2.1, y + 0.2 + H.R() * 0.5, z + Math.cos(a) * 2.1, 0.4]], { out: [0, 1, 0], t: 0.75 }); } }
function curls(C, H, n) {
  const v = H.v; for (let i = 0; i < n + 9; i++) { const a = (i / (n + 9)) * Math.PI * 2 + H.R() * 0.4, top = i % 3 === 0, r = top ? 2.4 + H.R() : 4.1 + v * 0.62, y = top ? 8.2 + v * 0.95 : 5.2 + H.R() * 2.6, z = Math.cos(a) * r; if (!top && z < -3.1 && y < 7.2) continue; if (!top && y < 8 - H.st.side + 1) continue; const s = 1.6 + H.R() * 0.8; C.S.box('head', [Math.sin(a) * r, y, z], [s, s * 0.9, s], cut(H, s, s, s, i, 3 + (i % 4)), { rot: [H.R() * 0.8, H.R() * 1.5, H.R() * 0.8] }); }
  C.pieces.push({ hair: true });
}
// the strand that will not lie down: up from the crown, over, and down at its tip - on a joint of its own, for it bobs
function ahoge(C, H) {
  const s = H.m, x = -1.2 * s, y = 8.15 + H.v * 0.62, [a, b] = C.chain('ahoge', 'head', [x, y, -1.4], [1.85, 1.15], { stiff: 0.42, drag: 0.05, weight: 0.4, keep: [], r: 0.2, dirs: [[s * 0.35, 0.94, -0.04], [s * 0.95, 0.3, -0.04]].map((d) => { const l = Math.hypot(...d); return d.map((q) => q / l); }) }), t = 0.3, F = (w, h, x0) => cut(H, w, h, t, x0, 7);
  C.S.box(a, [s * 0.62, 0.16, 0], [1.05, 0.5, t], F(1, 0.5, 1), { rot: [0, 0, s * 0.2], sh: 0.86 }); C.S.box(a, [s * 0.32, 0.92, 0], [0.74, 1.9, t], F(0.8, 1.9, 2), { rot: [0, 0, s * -0.35], sh: 0.92 }); C.S.box(b, [s * 0.86, 0.22, 0], [0.7, 0.95, t], F(0.7, 1, 4), { rot: [0, 0, s * -0.36], sh: 0.84 }); C.pieces.push({ hair: true });
}

// ------------------------------------------------------------------------------------------------- beards
function beard(C, H, kind) {
  if (!kind || ['none', 'stubble'].includes(kind) || !(C.app.age >= 16) || C.info.masked) return; const { B } = C, z = -4.02, both = [1, -1], full = kind === 'full_beard', F = [0, 0.1, -1], f = (pts, o = {}) => fall(C, H, pts, { y0: 5, ...o });
  // (the mouth is the face's, at y 0.85: a moustache stands above it, a beard below and round the jaw)
  if (['moustache', 'goatee', 'full_beard', 'short_beard', 'braided_beard', 'forked_beard'].includes(kind)) for (const s of both) f([[s * 0.1, 1.42, z - 0.1, 0.5], [s * 1.0, 1.25, z - 0.12, 0.52], [s * (kind === 'moustache' ? 1.9 : 1.5), kind === 'moustache' ? 0.75 : 0.95, z - 0.02, 0.26]], { out: F, t: 0.42 });
  if (kind === 'moustache') return; const J = B.chinW / 2;
  if (kind === 'mutton_chops') { for (const s of both) f([[s * (B.headW / 2 - 0.05), 4.6, -2.7, 1.9], [s * (B.headW / 2 - 0.1), 2.6, -2.9, 2.5], [s * (J + 1.5), 0.9, -3.3, 1.5]], { out: [s, 0, -0.5], t: 0.7 }); return; }
  if (kind === 'goatee') { f([[0, 0.5, z - 0.05, 2.0], [0, -0.35, z - 0.12, 1.7], [0, -1.2, z + 0.05, 0.6]], { out: F, t: 0.7 }); return; }
  const len = full ? 2.7 : kind === 'short_beard' ? 1.1 : 2.2;
  for (const s of both) { f([[s * (B.headW / 2 - 0.02), 4.4, -1.9, 1.7], [s * (B.headW / 2 + 0.02), 2.4, -2.3, 2.3], [s * (J + 1.2), 0.6, -3.0, 2.2], [s * (J * 0.7), -0.2 - len * 0.3, -3.6, 1.6]], { out: [s, 0, -0.55], t: 0.8, rag: 0 }); f([[s * (J + 0.9), 1.5, -3.75, 1.5], [s * (J + 0.2), 0.3, z - 0.02, 1.7], [s * J * 0.45, -0.3 - len * 0.5, z + 0.05, 1.3]], { out: [s * 0.4, 0, -1], t: 0.75 }); }
  f([[0, 0.42, z - 0.02, 2.5], [0, -0.4, z - 0.15, 2.9], [0, -0.5 - len, z + 0.15, full ? 1.0 : 1.7]], { out: F, t: 1.1 }); if (full) f([[0.7, -0.6, z - 0.2, 1.4], [0.45, -1.4 - len * 0.7, z, 0.5]], { out: F, t: 0.7 });
  if (kind === 'braided_beard' || kind === 'forked_beard') { const g = C.app.cu === 'frost' ? [196, 202, 212] : [206, 148, 66]; for (const s of kind === 'forked_beard' ? both : [0]) { const b = C.chain('beard' + s, 'head', [s * 0.95, -1.5, z + 0.1], [1.2, 1.1, 0.9], { stiff: 0.24, drag: 0.1, keep: ['back'], r: 0.5, back: false }); b.forEach((n, i) => C.S.box(n, [0, -0.55, 0], [1.35 - i * 0.18, 1.1, 1.1 - i * 0.15], cut(H, 1.3, 1.1, 1.1, i * 2, 4 + i), { rot: [0, 0, i % 2 ? 0.2 : -0.2], taper: [0.72, 0.8] })); ring(C, b[1], -0.02, 1.36, 1.2, g, 0.4, 0.6); ring(C, b[2], -0.8, 1.02, 0.92, g, 0.4, 0.6); } }
}
