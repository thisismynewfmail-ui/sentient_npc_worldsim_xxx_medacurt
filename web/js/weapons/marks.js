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

const PARTS = ['head', 'neck', 'chest', 'abdomen', 'pelvis', 'back', 'l_upper_arm', 'r_upper_arm', 'l_forearm', 'r_forearm', 'l_hand',
  'r_hand', 'l_thigh', 'r_thigh', 'l_shin', 'r_shin', 'l_foot', 'r_foot', 'buttocks'];
const KINDS = ['bruise', 'welt', 'cut', 'stab', 'gsw', 'exit', 'pellet', 'burn', 'shock', 'flare', 'frost', 'chem', 'bite'];
const SCARS = ['scar_line', 'scar_dot', 'scar_round', 'scar_burn'];
const FACE = ['front', 'back', 'left', 'right'];

// the region of the skin each body part is: [layout part, first row, last row (skin pixels from the part's top)]
const REGION = {
  head: ['head', 1, 7], neck: ['body', 0, 1], chest: ['body', 0.5, 5.5], abdomen: ['body', 5, 9], pelvis: ['body', 8.5, 12], back: ['body', 1, 9],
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

// paint the marks into D (the skin's pixels, as painted with none), only on texels where it is still bare skin (under:
// the skin before any garment); fresh blood soaks into the outer layer's garments over them
export function paintMarks(D, under, W, marks, slimTex, seed = 1) {
  if (!marks || !marks.length) return;
  const L = partLayout(slimTex);
  const bare = (i) => !under || (D[i] === under[i] && D[i + 1] === under[i + 1] && D[i + 2] === under[i + 2]);
  for (const mk of marks) {
    const part = PARTS[mk[0]];
    const kindIdx = mk[1];
    const scar = kindIdx >= 100 ? SCARS[kindIdx - 100] : null;
    const kind = scar || KINDS[kindIdx];
    const sev = clamp(mk[2]);
    let face = FACE[mk[3]] || 'front';
    const u = clamp(mk[4]), v = clamp(mk[5]);
    const ang = mk[6] || 0;
    const stage = clamp(mk[7]);
    const bleeding = !!mk[8], dressed = !!mk[9];
    const R = REGION[part];
    if (!R) continue;
    if (part === 'back' || part === 'buttocks') face = 'back';
    if (part === 'head' && face === 'front') face = 'right';            // (the front of the head is the face: its own canvas)
    const P = L[R[0]];
    const F = boxFaces(P.base, P.w, P.h, P.d)[face];
    const O = boxFaces(P.over, P.w, P.h, P.d)[face];
    if (!F) continue;
    const fx = F[0] * U, fy = F[1] * U, fw = F[2] * U;
    const r0 = R[1] * U, r1 = R[2] * U;
    const cx = Math.round(fx + u * (fw - 1));
    const cy = Math.round(fy + r0 + v * (r1 - r0 - 1));
    const inFace = (x, y) => x >= fx && x < fx + fw && y >= fy && y < fy + F[3] * U;
    const put = (x, y, col, a = 1) => {
      if (!inFace(x, y)) return;
      const i = (y * W + x) * 4;
      if (!bare(i)) return;
      D[i] += (col[0] - D[i]) * a; D[i + 1] += (col[1] - D[i + 1]) * a; D[i + 2] += (col[2] - D[i + 2]) * a;
    };
    const skinAt = (x, y) => { const i = (y * W + x) * 4; return [D[i], D[i + 1], D[i + 2]]; };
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
      case 'scar_line': line(4 + sev * 7, 1, () => { const s = skinAt(cx, cy); return [mix(s, [244, 214, 206], 0.5), 0.6]; }); break;
      case 'scar_dot': blob(1 + sev * 0.8, () => { const s = skinAt(cx, cy); return [mix(s, [236, 200, 196], 0.55), 0.6]; }); break;
      case 'scar_round': blob(1.4 + sev, (d) => { const s = skinAt(cx, cy); return [mix(s, d < 0.5 ? [196, 150, 150] : [240, 210, 205], 0.6), 0.65]; }); break;
      case 'scar_burn': blob(2 + sev * 2.5, (d, x, y) => { const s = skinAt(cx, cy); return [mix(s, hash(x, y, 9) > 0.5 ? [238, 196, 196] : [214, 164, 164], 0.55), 0.6]; }); break;
      default: break;
    }
    // a bandage round the part, over the wound
    if (dressed) {
      for (let y = cy - 2; y <= cy + 2; y++) for (let x = fx; x < fx + fw; x++) put(x, y, (y - cy + 9) % 3 === 0 ? [208, 204, 196] : [242, 240, 232], 0.95);
    }
    // bleeding: drops running down the skin - and soaking into what is worn over it
    if (bleeding) {
      for (let k = 0; k < 3; k++) {
        const x = cx + Math.round((hash(k, cx, seed + 5) - 0.5) * 3);
        for (let y = cy; y < cy + 3 + Math.round(hash(k, cy, seed + 6) * 6 * sev + 2); y++) put(x, y, [122, 4, 6], 0.85);
      }
      if (O) {
        const ox = O[0] * U + (cx - fx), oy = O[1] * U + (cy - fy);
        const rad = 2 + sev * 3;
        for (let y = -Math.ceil(rad); y <= Math.ceil(rad + 3); y++) for (let x = -Math.ceil(rad); x <= Math.ceil(rad); x++) {
          const d = Math.hypot(x, Math.max(0, y) * 0.7 + Math.min(0, y)) + (hash(x + ox, y + oy, seed) - 0.5) * 1.2;
          if (d > rad) continue;
          const X = ox + x, Y = oy + y;
          if (X < O[0] * U || Y < O[1] * U || X >= (O[0] + O[2]) * U || Y >= (O[1] + O[3]) * U) continue;
          const i = (Y * W + X) * 4;
          if (D[i + 3] < 128) continue;                          // only where a garment is (the outer layer is opaque)
          const a = 0.65 * (1 - d / rad * 0.6);
          D[i] += (96 - D[i]) * a; D[i + 1] += (6 - D[i + 1]) * a; D[i + 2] += (10 - D[i + 2]) * a;
        }
      }
    }
  }
}
