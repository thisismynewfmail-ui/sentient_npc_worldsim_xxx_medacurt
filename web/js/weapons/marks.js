// Marks on the skin (sentient/life/wounds.py client_marks): painted into a person's skin texture where they are, as they
// have aged - on bare skin only (underwear and every garment cover them, as they would; a rip shows them), with fresh
// bleeding wounds soaking through whatever is worn over them.
//
//   bruise   red and swollen, then purple-black, green at the edges, yellow-brown, gone (the colours of a real bruise)
//   welt     a raised red line along the stroke with a pale ridge down its middle; pink; gone (a hard one splits and scars)
//   cut      an open red line, a dark scab, a pink line (a deep one a pale scar)
//   stab     a small dark puncture in a ring of redness
//   gsw      an entry wound: a small dark hole in a ring of abraded skin; exit: larger, ragged
//   pellet   a peppering of small dark points
//   burn     red (first degree), a pale blister at the centre (second), a dark crust (third); then shiny pink
//   shock    a prod's two electrode marks a finger's width apart: dark centres in red halos; scabs; fading
//   flare    the branching red fern electricity draws over the skin round the contact - gone within a day
//   frost    white, waxy skin; then blotchy red
//   scars    pale, a little shiny: a line, a round pit, a puckered patch
//   dressed  a white bandage wound round the part
// Each mark: [part, kind, sev, face, u, v, angle, stage 0..1, bleeding 0/1, dressed 0/1] (kind >= 100: a scar).
import { partLayout, boxFaces, U } from '../skin.js';

export const PARTS = ['head', 'neck', 'chest', 'abdomen', 'pelvis', 'back', 'l_upper_arm', 'r_upper_arm', 'l_forearm', 'r_forearm', 'l_hand',
  'r_hand', 'l_thigh', 'r_thigh', 'l_shin', 'r_shin', 'l_foot', 'r_foot', 'buttocks'];
const KINDS = ['bruise', 'welt', 'cut', 'stab', 'gsw', 'exit', 'pellet', 'burn', 'shock', 'flare', 'frost', 'chem', 'bite'];
const SCARS = ['scar_line', 'scar_dot', 'scar_round', 'scar_burn'];
const FACE = ['front', 'back', 'left', 'right'];

// the region of the skin each body part is: [layout part, first row, last row (skin pixels from the part's top)]
const REGION = {
  head: ['head', 1, 7], neck: ['body', 0, 1], chest: ['body', 0.5, 5.5], abdomen: ['body', 5.6, 8.4], pelvis: ['body', 8, 12], back: ['body', 0, 8],
  buttocks: ['body', 8, 12], r_upper_arm: ['rarm', 0, 6], l_upper_arm: ['larm', 0, 6], r_forearm: ['rarm', 6, 10], l_forearm: ['larm', 6, 10],
  r_hand: ['rarm', 10, 12], l_hand: ['larm', 10, 12], r_thigh: ['rleg', 0, 6], l_thigh: ['lleg', 0, 6], r_shin: ['rleg', 6, 11],
  l_shin: ['lleg', 6, 11], r_foot: ['rleg', 11, 12], l_foot: ['lleg', 11, 12],
};

const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
function hash(a, b, c) { let h = (a * 73856093) ^ (b * 19349663) ^ (c * 83492791); h = (h ^ (h >>> 13)) * 1274126177; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }

// the colour a bruise has reached (stage 0 fresh .. 1 gone)
function bruiseCol(st) {
  const k = [[0, [150, 40, 55]], [0.15, [95, 35, 80]], [0.35, [60, 45, 95]], [0.55, [80, 110, 65]], [0.75, [170, 150, 70]], [1, [185, 160, 110]]];
  for (let i = 1; i < k.length; i++) if (st <= k[i][0]) { const t = (st - k[i - 1][0]) / (k[i][0] - k[i - 1][0]); return mix(k[i - 1][1], k[i][1], t); }
  return k[k.length - 1][1];
}

// one mark, there: `put(x, y, colour, alpha)` lays a texel of it on the skin, `skin(x, y)` says what is there already
function stroke({ put, skin }, kind, sev, ang, stage, cx, cy, seed) {
  const blob = (rad, colFn) => {
    for (let y = -Math.ceil(rad); y <= Math.ceil(rad); y++) for (let x = -Math.ceil(rad); x <= Math.ceil(rad); x++) {
      const d = Math.hypot(x, y * 1.1) + (hash(x + cx, y + cy, seed) - 0.5) * 0.9;
      if (d <= rad) { const c = colFn(d / rad, cx + x, cy + y); if (c) put(cx + x, cy + y, c[0], c[1]); }
    }
  };
  const line = (len, w, colFn) => {
    const dx = Math.cos(ang), dy = Math.sin(ang);
    for (let s = -len / 2; s <= len / 2; s += 0.5) {
      for (let o = -w / 2; o <= w / 2; o += 0.5) {
        const x = Math.round(cx + dx * s - dy * o), y = Math.round(cy + dy * s + dx * o);
        const c = colFn(Math.abs(o) / Math.max(0.5, w / 2), Math.abs(s) / (len / 2));
        if (c) put(x, y, c[0], c[1]);
      }
    }
  };
  const fade = 1 - clamp((stage - 0.75) / 0.25);
  switch (kind) {
    case 'bruise': {
      const rad = 1.5 + sev * 2.6;
      const col = bruiseCol(stage);
      blob(rad, (d) => [col, (0.75 - d * 0.45) * fade * (0.55 + sev * 0.45)]);
      break;
    }
    case 'welt': {
      const len = 5 + sev * 7;
      if (stage < 0.3) line(len, 2.2, (o, s) => [o < 0.35 ? [238, 196, 186] : [205, 58, 60], (o < 0.35 ? 0.55 : 0.8) * (1 - s * 0.3)]);
      else line(len, 1.6, () => [[214, 120, 120], 0.55 * fade]);
      break;
    }
    case 'cut': {
      const len = 4 + sev * 8;
      if (stage < 0.25) line(len, 1.4, (o) => [o < 0.5 ? [110, 8, 10] : [175, 30, 30], 0.95]);
      else if (stage < 0.65) line(len, 1.1, () => [[88, 28, 22], 0.9]);
      else line(len, 1, () => [[226, 150, 150], 0.6 * fade]);
      break;
    }
    case 'stab':
      blob(1.6 + sev, (d) => d < 0.4 ? [[stage < 0.5 ? 70 : 100, 10, 10], 0.95 * fade] : [[190, 70, 70], 0.45 * fade]);
      break;
    case 'gsw': case 'exit': {
      const big = kind === 'exit' ? 1.8 : 1;
      blob((1.4 + sev * 1.2) * big, (d, x, y) => {
        if (d < 0.38 / big + (kind === 'exit' ? hash(x, y, 7) * 0.3 : 0)) return [[stage < 0.4 ? 40 : 90, 4, 4], fade];
        return [[150, 55, 50], 0.55 * fade * (1 - d)];
      });
      break;
    }
    case 'pellet':
      for (let k = 0; k < 3 + Math.round(sev * 5); k++) {
        const x = cx + Math.round((hash(k, cx, seed) - 0.5) * 7), y = cy + Math.round((hash(cy, k, seed + 1) - 0.5) * 7);
        put(x, y, [70, 8, 8], 0.9 * fade); put(x + 1, y, [170, 60, 60], 0.4 * fade);
      }
      break;
    case 'burn': {
      const rad = 1.8 + sev * 3;
      blob(rad, (d) => {
        if (stage > 0.6) return [[232, 168, 168], 0.5 * fade];
        if (sev > 0.65 && d < 0.35) return [[58, 38, 30], 0.95];                 // third degree: the crust
        if (sev > 0.35 && d < 0.55) return [[240, 222, 172], 0.8];               // second: the blister
        return [[222, 92, 72], 0.6 * (1 - d * 0.5)];
      });
      break;
    }
    case 'shock': {
      // the two electrode marks, a finger's width apart across the face
      for (const o of [-1.5, 1.5]) {
        const x = Math.round(cx + o), y = cy;
        const core = stage < 0.4 ? [72, 22, 12] : [120, 62, 50];
        put(x, y, core, 0.95 * fade);
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) put(x + dx, y + dy, [205, 62, 52], 0.55 * fade);
        if (sev > 0.5) for (const [dx, dy] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) put(x + dx, y + dy, [215, 110, 100], 0.3 * fade);
      }
      break;
    }
    case 'flare': {
      // a branching fern of red, walked out from the contact
      for (let b = 0; b < 4 + Math.round(sev * 3); b++) {
        let x = cx, y = cy, a = hash(b, cx, seed) * Math.PI * 2;
        for (let s = 0; s < 6 + sev * 8; s++) {
          put(Math.round(x), Math.round(y), [228, 108, 108], 0.45 * fade * (1 - s / 16));
          a += (hash(b, s, seed + 3) - 0.5) * 1.2;
          x += Math.cos(a); y += Math.sin(a);
        }
      }
      break;
    }
    case 'frost': blob(2 + sev * 2.5, (d) => [stage < 0.4 ? [232, 238, 244] : [214, 120, 128], 0.6 * fade * (1 - d * 0.4)]); break;
    case 'chem': blob(2 + sev * 2.5, () => [[176, 150, 64], 0.55 * fade]); break;
    case 'bite':
      for (const o of [-2, -1, 1, 2]) put(cx + o, cy - 1, [130, 30, 30], 0.8 * fade), put(cx + o, cy + 2, [130, 30, 30], 0.8 * fade);
      break;
    case 'scar_line': line(4 + sev * 7, 1, () => { const s = skin(cx, cy); return [mix(s, [244, 214, 206], 0.5), 0.6]; }); break;
    case 'scar_dot': blob(1 + sev * 0.8, () => { const s = skin(cx, cy); return [mix(s, [236, 200, 196], 0.55), 0.6]; }); break;
    case 'scar_round': blob(1.4 + sev, (d) => { const s = skin(cx, cy); return [mix(s, d < 0.5 ? [196, 150, 150] : [240, 210, 205], 0.6), 0.65]; }); break;
    case 'scar_burn': blob(2 + sev * 2.5, (d, x, y) => { const s = skin(cx, cy); return [mix(s, hash(x, y, 9) > 0.5 ? [238, 196, 196] : [214, 164, 164], 0.55), 0.6]; }); break;
    default: break;
  }
}

// which kinds are open: over whatever is there (an eye, a lip); the rest is under the skin, or on it
const OPEN = new Set(['cut', 'stab', 'gsw', 'exit', 'pellet', 'bite']);
const BLOOD = [122, 4, 6], CLOTH = [242, 240, 232], WEAVE = [208, 204, 196], SEEP = [206, 128, 118];
const read = (mk) => {
  const scar = mk[1] >= 100 ? SCARS[mk[1] - 100] : null;
  return { part: PARTS[mk[0]], kind: scar || KINDS[mk[1]], sev: clamp(mk[2]), face: FACE[mk[3]] || 'front', u: clamp(mk[4]), v: clamp(mk[5]), ang: mk[6] || 0, stage: clamp(mk[7]),
    bleeding: !!mk[8], dressed: !!mk[9] };
};
const lay = (D, i, col, a) => { D[i] += (col[0] - D[i]) * a; D[i + 1] += (col[1] - D[i + 1]) * a; D[i + 2] += (col[2] - D[i + 2]) * a; };

// what somebody's clothes have soaked up below the belt: a dark patch from between the legs, down the insides of them as far as
// there is of it (k 0..1), a share of it blood.  On cloth only, and only where the thighs are under some (trousers, a skirt)
const WET = 0.44, REDDER = [92, 8, 12];
export function soak(D, W, k, blood, slimTex, sk, seed = 1) {
  const L = partLayout(slimTex);
  const wet = (i, a) => { if (D[i + 3] < 128 || a <= 0.02) return; const m = 1 - WET * Math.min(1, a); D[i] *= m; D[i + 1] *= m; D[i + 2] *= m; if (blood) lay(D, i, REDDER, 0.75 * blood * Math.min(1, a)); };
  const skirt = ((sk && sk.pieces) || []).find((p) => p.kind === 'skirt' && p.name === 'skirt' && p.len > 6);
  let on = 0, all = 0;
  for (const leg of ['rleg', 'lleg']) { const f = boxFaces(L[leg].over, 4, 12, 4).front; for (let y = 2; y < 9; y++) for (let x = 0; x < f[2] * U; x++) { all++; if (D[(((f[1] * U + y) * W) + f[0] * U + x) * 4 + 3] >= 128) on++; } }
  if (on > all * 0.6) {
    // trousers: the fork, then runs of it down the inner sides, ragged at the edge
    const body = boxFaces(L.body.over, L.body.w, L.body.h, L.body.d), wide = 2 + 3.2 * k;
    for (const side of ['front', 'back']) {
      const f = body[side], c = f[2] * U / 2;
      for (let y = 20; y < 24; y++) for (let x = 0; x < f[2] * U; x++) wet(((f[1] * U + y) * W + f[0] * U + x) * 4, 1.5 - Math.abs(x + 0.5 - c) / (wide * ((y - 18) / 6)) + (hash(x, y, seed) - 0.5) * 0.4);
    }
    for (const [leg, inner] of [['rleg', 'left'], ['lleg', 'right']]) {
      const F = boxFaces(L[leg].over, 4, 12, 4), low = 3 + 19 * k * (0.8 + 0.4 * hash(seed, leg.length + (leg === 'lleg' ? 1 : 0), 3));
      for (const side of ['front', 'back', inner]) {
        const f = F[side], fw = f[2] * U;
        for (let y = 0; y < Math.min(24, low + 3); y++) for (let x = 0; x < fw; x++) {
          // how far from the inner seam (front: the right leg's is on its left)
          const d = side === inner ? 0 : (side === 'front') === (leg === 'rleg') ? fw - 1 - x : x;
          const run = hash(x + (side === 'back' ? 9 : 0), leg === 'rleg' ? 1 : 2, seed), end = low * (side === inner ? 0.75 + 0.3 * run : Math.max(0.12, 1 - d * (0.27 - 0.12 * k)) * (0.7 + 0.5 * run));
          wet(((f[1] * U + y) * W + f[0] * U + x) * 4, y < end - 2 ? 1 : (end - y) / 3 + 0.3 * hash(x, y, seed + 1));
        }
      }
    }
  } else if (skirt) {
    // a skirt: before and behind, from under the lap to the hem
    const sd = Math.round(skirt.sd * U), sw = Math.round(skirt.sw * U), h = Math.round(skirt.len * U), X = Math.round(skirt.o[0] * U), Y = Math.round(skirt.o[1] * U);
    for (const x0 of [sd, 2 * sd + sw]) for (let x = 0; x < sw; x++) {
      const d = Math.abs(x + 0.5 - sw / 2), run = hash(x + x0, 5, seed), from = h * 0.3 + d * 0.6, to = h * (0.42 + 0.62 * k) * (1.08 - d * (0.16 - 0.07 * k)) * (0.8 + 0.3 * run);
      for (let y = Math.floor(from); y < Math.min(h, to); y++) wet(((Y + y) * W + X + x0 + x) * 4, Math.min((y - from) / 2 + 0.4, (to - y) / 3) * (1 - d / (3 + 5 * k)) * 1.5);
    }
  }
}

// hair that has had the current through it, or the fire: dull, and burnt at the ends of it
export function singe(D, W, k, sk, seed = 1) {
  const ash = [34, 28, 26];
  const burn = (i, a) => { if (D[i + 3] >= 128) lay(D, i, ash, clamp(a)); };
  if (!(sk.info && sk.info.hat)) for (const [side, f] of Object.entries(boxFaces([32, 0], 8, 8, 8))) for (let y = 0; y < f[3] * U; y++) for (let x = 0; x < f[2] * U; x++) {
    if (side === 'bottom') continue;
    const n = hash(x, side === 'top' ? y : 0, seed + side.length);
    burn(((f[1] * U + y) * W + f[0] * U + x) * 4, k * (0.22 + (n > 0.62 ? 0.55 : 0)) * (side === 'top' ? 1 : 0.55 + 0.05 * y));
  }
  for (const p of sk.pieces || []) {
    if (!p.hair || !p.reg) continue;
    for (const f of Object.values(p.reg.faces)) { const h = Math.round(f[3] * U); for (let y = 0; y < h; y++) for (let x = 0; x < Math.round(f[2] * U); x++) burn(((Math.round(f[1] * U) + y) * W + Math.round(f[0] * U) + x) * 4, k * (0.15 + 0.85 * Math.max(0, y / h - 0.35) * (0.5 + hash(x, h, seed)))); }
  }
}

// paint the marks into D (the skin's pixels, as painted with none), only on texels where it is still bare skin (under:
// the skin before any garment); fresh blood soaks into the outer layer's garments over them.  (What is on the front of the
// head is on the face, which has a canvas of its own: paintFace)
export function paintMarks(D, under, W, marks, slimTex, seed = 1) {
  if (!marks || !marks.length) return;
  const L = partLayout(slimTex);
  const bare = (i) => !under || (D[i] === under[i] && D[i + 1] === under[i + 1] && D[i + 2] === under[i + 2]);
  for (const mk of marks) {
    const { part, kind, sev, u, v, ang, stage, bleeding, dressed, ...M } = read(mk);
    const face = part === 'back' || part === 'buttocks' ? 'back' : M.face;
    const R = REGION[part];
    if (!R) continue;
    const P = L[R[0]], base = boxFaces(P.base, P.w, P.h, P.d), over = boxFaces(P.over, P.w, P.h, P.d);
    const F = base[face], O = over[face];
    if (!F) continue;
    const fx = F[0] * U, fy = F[1] * U, fw = F[2] * U;
    const r0 = R[1] * U, r1 = R[2] * U, onFace = part === 'head' && face === 'front';
    const cx = Math.round(fx + u * (fw - 1));
    // (the back is the chest's box, 0.6 of it, and the waist's: person.js partAt)
    const cy = Math.round(fy + (onFace ? v * (P.h * U - 1) : part === 'back' ? (v < 0.6 ? v * 10 : 3 + v * 5) * U - v : r0 + v * (r1 - r0 - 1)));
    const put = (x, y, col, a = 1) => {
      if (x < fx || x >= fx + fw || y < fy || y >= fy + F[3] * U) return;
      const i = (y * W + x) * 4;
      if (bare(i)) lay(D, i, col, a);
    };
    if (!onFace) stroke({ put, skin: (x, y) => { const i = (y * W + x) * 4; return [D[i], D[i + 1], D[i + 2]]; } }, kind, sev, ang, stage, cx, cy, seed);
    // a bandage round the part, over the wound: all the way round it (round the head it goes over the hair)
    if (dressed && (part !== 'head' || v < 0.45)) {
      const y0 = part === 'head' ? HEADBAND[0] : cy - fy - 2, y1 = part === 'head' ? HEADBAND[1] : cy - fy + 2;
      for (const side of FACE) {
        const f = base[side], o = over[side];
        for (let y = Math.max(0, y0); y <= Math.min(f[3] * U - 1, y1); y++) for (let x = 0; x < f[2] * U; x++) {
          const col = (y - y0 + 9) % 3 === 0 ? WEAVE : CLOTH, i = ((f[1] * U + y) * W + f[0] * U + x) * 4;
          if (part === 'head' || bare(i)) lay(D, i, col, 0.95);
          if (part === 'head') { const k = ((o[1] * U + y) * W + o[0] * U + x) * 4; if (D[k + 3] >= 128) lay(D, k, col, 0.95); }
        }
      }
    }
    // bleeding: drops running down the skin - and soaking into what is worn over it
    if (bleeding) {
      if (!onFace) for (let k = 0; k < 3; k++) {
        const x = cx + Math.round((hash(k, cx, seed + 5) - 0.5) * 3);
        for (let y = cy; y < cy + 3 + Math.round(hash(k, cy, seed + 6) * 6 * sev + 2); y++) put(x, y, BLOOD, 0.85);
      }
      const ox = O[0] * U + (cx - fx), oy = O[1] * U + (cy - fy);
      const rad = 2 + sev * 3;
      for (let y = -Math.ceil(rad); y <= Math.ceil(rad + 3); y++) for (let x = -Math.ceil(rad); x <= Math.ceil(rad); x++) {
        const d = Math.hypot(x, Math.max(0, y) * 0.7 + Math.min(0, y)) + (hash(x + ox, y + oy, seed) - 0.5) * 1.2;
        if (d > rad) continue;
        const X = ox + x, Y = oy + y;
        if (X < O[0] * U || Y < O[1] * U || X >= (O[0] + O[2]) * U || Y >= (O[1] + O[3]) * U) continue;
        const i = (Y * W + X) * 4;
        if (D[i + 3] < 128) continue;                          // only where a garment is (the outer layer is opaque)
        lay(D, i, [96, 6, 10], 0.65 * (1 - d / rad * 0.6));
      }
    }
  }
}

// The same on a face (face.js: 16 x 16 texels, the front of the head).  D: the face with nothing on it - no eyes, no mouth -,
// under: that place on the skin before any hair or beard; G: where its features are {T, H, W, xL, xR, mouth (the row)}.
// What is in the skin is painted into D: a bruise by an eye spreads right round it.  Returns what goes over the eyes, the
// brows and the mouth - open wounds, what runs out of them, a plaster - as [x, y, colour, alpha].
export const HEADBAND = [1, 4];                              // (the rows of the head a bandage goes round)
export function paintFace(D, under, marks, seed, G) {
  const top = [];
  for (const mk of marks || []) {
    const { part, kind, sev, face, u, v, ang, stage, bleeding, dressed } = read(mk);
    if (part !== 'head' || face !== 'front') continue;
    const cx = Math.round(u * 15), cy = Math.round(v * 15), welt = kind === 'welt', open = welt || OPEN.has(kind), fade = 1 - clamp((stage - 0.75) / 0.25);
    const at = (x, y) => (y * 16 + x) * 4, inside = (x, y) => x >= 0 && y >= 0 && x < 16 && y < 16;
    // (on skin; through a beard or hair it hardly shows)
    const bare = (i) => !under || (D[i] === under[i] && D[i + 1] === under[i + 1] && D[i + 2] === under[i + 2]) || D[i + 3] === 254;
    const put = (x, y, col, a = 1) => {
      if (!inside(x, y)) return;
      const i = at(x, y), b = bare(i) ? 1 : open ? 0.5 : 0.12;
      if (welt && y > G.T && y < G.T + G.H && ((x >= G.xL && x < G.xL + G.W) || (x >= G.xR && x < G.xR + G.W))) return;      // (a lash across the face: the eyes shut on it in time)
      if (open) top.push([x, y, col, a * b]);
      else { lay(D, i, col, a * b); if (b === 1) D[i + 3] = 254; }           // (254: painted on already, and skin all the same)
    };
    const lip = Math.abs(cy - G.mouth) <= 1.6 && Math.abs(cx - 7.5) < 4;
    // (something bound up on the cheek is not the eye above it)
    const eye = !lip && cy >= G.T - 2 && cy <= G.T + G.H - (dressed ? 2 : 0) ? (cx >= G.xL - 1 && cx < G.xL + G.W ? G.xL : cx >= G.xR && cx <= G.xR + G.W ? G.xR : null) : null;
    if (kind === 'bruise' && eye !== null) {
      // a black eye: all round it, darkest underneath
      const col = bruiseCol(stage);
      for (let y = G.T - 1; y <= G.T + G.H + 1; y++) for (let x = eye - 1; x <= eye + G.W; x++) {
        const corner = (x < eye || x >= eye + G.W) && (y < G.T || y > G.T + G.H), low = y >= G.T + G.H - 1;
        if (!corner) put(x, y, col, (low ? 0.8 : 0.55) * fade * (0.6 + sev * 0.4));
      }
    } else if (!(dressed && open)) stroke({ put, skin: (x, y) => { const i = at(Math.min(15, x), Math.min(15, y)); return [D[i], D[i + 1], D[i + 2]]; } }, kind, sev, ang, stage, cx, cy, seed);
    // a lip that has caught it: split, and swollen
    if (stage < 0.6 && lip && kind !== 'shock' && !kind.startsWith('scar')) {
      const x = Math.max(6, Math.min(9, cx));
      top.push([x, G.mouth, stage < 0.3 ? [120, 14, 18] : [96, 40, 36], 0.95], [x, G.mouth + 1, [196, 92, 96], 0.8], [x + (x < 8 ? 1 : -1), G.mouth + 1, [196, 92, 96], 0.55]);
      if (stage < 0.2) top.push([x, G.mouth + 2, BLOOD, 0.85]);
    }
    if (dressed) {
      if (cy < G.T - 1) for (let y = HEADBAND[0]; y <= HEADBAND[1]; y++) for (let x = 0; x < 16; x++) top.push([x, y, (y - HEADBAND[0]) % 3 === 0 ? WEAVE : CLOTH, 0.97]);
      else if (eye !== null) {
        // a pad over the eye, and what holds it there, up over the brow to the other side
        for (let y = G.T - 1; y <= G.T + G.H; y++) for (let x = eye - 1; x <= eye + G.W; x++) top.push([x, y, (x + y) % 4 === 0 ? WEAVE : CLOTH, 0.97]);
        for (let x = 0; x < 16; x++) { const y = Math.round(G.T - 2 - (eye === G.xL ? x - eye : eye + G.W - x) * 0.35); if (y >= 0 && y < G.T + 2 && (x < eye - 1 || x > eye + G.W)) top.push([x, y, WEAVE, 0.95]); }
      } else if (!lip) for (let y = cy - 1; y <= cy + 1; y++) for (let x = cx - 2; x <= cx + 2; x++) if (inside(x, y) && (y < G.mouth || Math.abs(x - 7.5) > 2) && !(y < G.T + G.H && Math.abs(x - 7.5) > 1.5)) top.push([x, y, Math.abs(x - cx) === 2 ? WEAVE : open && x === cx && y === cy ? SEEP : CLOTH, 0.95]);
    } else if (bleeding) {
      // it runs down the face, round the eyes and over the lips, and drips off the chin
      for (let k = 0; k < (sev > 0.4 ? 3 : 2); k++) {
        let x = cx + Math.round((hash(k, cx, seed + 5) - 0.5) * 3);
        const end = cy + 4 + Math.round(hash(k, cy, seed + 6) * 5 + sev * 7);
        for (let y = cy; y <= end; y++) { if (hash(x, y, seed + k) > 0.86) x += x < 8 ? -1 : 1; if (inside(x, y)) top.push([x, y, BLOOD, y > end - 2 ? 0.6 : 0.88]); }
      }
    }
  }
  for (let i = 3; i < D.length; i += 4) D[i] = 255;
  return top;
}
