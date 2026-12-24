// The body under the clothes: its shape and its skin.
//
//   profiles(B)    every part as rings by texture row, out of the measures (measure.js). The clothes are laid over the same rings
//                  (wear.js), so what fits one body fits them all, whatever its form, its fat or its age
//   figure(S, ...) the body built from them, in blocks: a trunk that goes in and out as a trunk does, limbs that taper from joint to
//                  joint and bend there, hands that are an arm's plain end until they close on something, feet with toes to push off from
//   underskin(ctx) the skin painted: patches of a few close tones, warm where blood is near, shade that goes to rose and not to
//                  grey - and where bone and muscle lie near the surface, a line of light or two. An adult woman's body is not a
//                  mannequin: femaleAnatomy paints her breasts, her vulva and her anus into the skin, and smallclothes defers to it.
//                  smallclothes(ctx) puts a plain base layer on whoever has none of their own (a child has a vest and shorts:
//                  always), so a body with every garment taken off it stands there in its underwear - unless it is an adult
//                  woman painted as herself.
import { boxFaces, U } from '../skin.js';
import { Profile, clamp, lerp } from './mesh.js';
import { band, faceIter, ramp, noise, patch, mix, hexToRgb, cloth, lum } from './paint.js';

const C1 = (n) => [[n, 1]];
// a texture row of the trunk as a height over the hips' joint: rows 0-6 the chest, 6-8 the waist, 8-12 the hips
export const trunkY = (B, r) => (r <= 6 ? B.hipsH + B.waistH + B.chestH * (1 - r / 6) : r <= 8 ? B.hipsH + B.waistH * (1 - (r - 6) / 2) : B.hipsH * (1 - (r - 8) / 4));
export const legY = (B, r) => -(r / 12) * (B.thighLen + B.shinLen);
export const armY = (B, r) => (r <= 6 ? 1.5 - (r / 6) * B.upperArm : 1.5 - B.upperArm - ((r - 6) / 6) * B.lowerArm);
export const WRIST = 9.7, HAND = 10.85;          // (rows of the arm: where the wrist turns, where the fingers begin)

export function profiles(B) {
  const c = B.chestD / 2, w = B.waistD / 2, h = B.hipsD / 2, { bust, pec, belly: bl, rear } = B, m = (k) => lerp(B.chestW, B.waistW, k), n = (k) => lerp(B.waistW, B.hipsW, k), chest = C1('chest'), hips = C1('hips');
  const T = (r, wd, f, b, W, sh = 1) => ({ r, y: trunkY(B, r), w: wd, f: -f, b, W, sh });
  // facets, not a smooth skin: out over the bust and under it, in to the waist, out over the hip bone, straight, and in again to the knee
  const trunk = new Profile([
    T(0, lerp(B.neckW, B.chestW, 0.62), c * 0.8, c * 0.86, chest),
    T(0.6, B.chestW, c * 0.97, c, chest),
    T(1.7, B.chestW, c + bust * 0.4 + pec * 0.6, c * 1.02, chest),
    T(3.3, B.chestW * 1.01, c + bust + pec, c * 1.03, chest),
    T(5.0, m(0.4), c * 0.97 + bust * 0.3 + pec * 0.25 + bl * 0.2, c * 0.96, [['chest', 0.8], ['spine', 0.2]], 0.97),
    T(6.7, B.waistW + bl * 0.3, w + bl * 0.9, w * 0.94, [['spine', 0.8], ['chest', 0.1], ['hips', 0.1]]),
    T(7.6, n(0.08) + bl * 0.3, w * 1.02 + bl * 0.95, w * 1.0 + rear * 0.1, [['spine', 0.4], ['hips', 0.6]]),
    T(10.0, B.hipsW * 0.965, h * 0.98 + bl * 0.45, h * 0.98 + rear * 0.85, hips),
    T(12, B.hipsW * 0.9, h * 0.86, h * 0.9 + rear * 0.75, hips, 0.86),
  ]);
  const D = B.legD, A = B.ankleW, kn = B.kneeW, cf = B.shinW;
  const leg = (s) => {
    const H = 'hip' + s, Kn = 'knee' + s, sd = s === 'L' ? -1 : 1, kx = B.kneeX, q = (r, y, wd, f, b, W, x = 0, sh = 1) => ({ r, y, w: wd, f: -f, b, W, sh, x: x * sd }), out = (wd, k = 1) => (B.hipsW / 2) * k - wd / 2 - B.legX;
    return new Profile([
      q(0, B.hipsH * 0.5, B.legW * 0.92, h * 0.86, h * 0.86 + rear * 0.74, hips, out(B.legW * 0.92, 0.95)),
      q(0.5, B.hipsH * 0.04, B.legW, Math.max(D * 0.5, h * 0.93), h * 0.92 + rear * 0.86, [['hips', 0.62], [H, 0.38]], out(B.legW)),
      q(1.5, legY(B, 1.3), B.legW * 0.985, Math.max(D * 0.5, h * 0.92), D * 0.5 + rear * 0.4, [['hips', 0.12], [H, 0.88]], out(B.legW * 0.985)),
      q(4.1, legY(B, 4.1), lerp(B.legW, kn, 0.86), lerp(D * 0.5, kn * 0.53, 0.7), kn * 0.53, C1(H), kx * 0.68),
      q(5.4, legY(B, 5.4), kn, kn * 0.53, kn * 0.5, C1(H), kx), q(6, legY(B, 6), kn, kn * 0.53, kn * 0.47, [[H, 0.5], [Kn, 0.5]], kx), q(6.6, legY(B, 6.6), lerp(kn, cf, 0.7), kn * 0.52, kn * 0.5, C1(Kn), kx),
      q(8.2, legY(B, 8.2), cf, cf * 0.5, cf * 0.58, C1(Kn), kx), q(11.2, legY(B, 11.2), A, A * 0.52, A * 0.55, [[Kn, 0.8], ['ankle' + s, 0.2]], kx),
    ]);
  };
  const aw = B.armW, ad = B.armD, mus = 1 + Math.max(0, B.build) * 0.05 * (0.4 + 0.6 * B.masc);
  const arm = (s) => {
    const S = 'shoulder' + s, E = 'elbow' + s, sd = s === 'L' ? -1 : 1, q = (r, y, wd, d, W, x = 0) => ({ r, y, w: wd, f: -d / 2, b: d / 2, W, sh: 1, x: x * sd });
    return new Profile([
      q(0, 1.42, aw * 0.96, ad * 0.96, [['chest', 0.1], [S, 0.9]]), q(3.2, armY(B, 3.2), aw * mus, ad * mus, C1(S)), q(5.4, armY(B, 5.4), aw * 0.98, ad * 0.98, C1(S)), q(6, armY(B, 6), aw * 0.97, ad * 0.97, [[S, 0.5], [E, 0.5]]),
      q(6.6, armY(B, 6.6), aw * 0.98, ad * 0.98, C1(E)), q(WRIST, armY(B, WRIST), aw * 0.96, ad * 0.96, [[E, 0.6], ['hand' + s, 0.4]]), q(HAND, armY(B, HAND), aw * 0.97, ad * 0.96, [['hand' + s, 0.6], ['fing' + s, 0.4]]), q(11.4, armY(B, 11.4), aw * 0.96, ad * 0.95, [['fing' + s, 0.5], ['tips' + s, 0.5]]), q(12, armY(B, 12), aw * 0.95, ad * 0.94, C1('tips' + s)),
    ]);
  };
  // the head: a block, its lower end as broad as the jaw is
  const H = (y, wd, f, b, sh = 1) => ({ r: 8 - y, y, w: wd, f, b, W: C1('head'), sh }), head = new Profile([H(8, B.headW, -4, 4), H(3.4, B.cheekW, -4, 4), H(0, B.chinW, -4 - B.chinZ, 3.96)]);
  return { trunk, legL: leg('L'), legR: leg('R'), armL: arm('L'), armR: arm('R'), head };
}

// ------------------------------------------------------------------------------------------------- the figure
// the feet: the heel's z, the ball's, the toes' end, the height at the instep and at the toes, the width
export const footOf = (B) => { const l = B.foot, b = B.ankleW * 0.55; return { heel: b, ball: b - l * 0.7, toe: b - l, h: 1.25 * lerp(0.8, 1, B.grow), th: 1.05 * lerp(0.8, 1, B.grow), w: B.ankleW * 1.02 }; };
// the hand is the arm's own end: where it turns, in the elbow's frame, how long to the fingers and they to their tips, its size
export const handOf = (B) => { const u = B.lowerArm / 6; return { y: -(WRIST - 6) * u, palm: (HAND - WRIST) * u, f1: (11.4 - HAND) * u, f2: 0.6 * u, w: B.armW * 0.92, d: B.armD * 0.92 }; };

// a foot's two blocks, heel to ball and the toes, as a shoe takes them too: g how much larger. [centre, size] in the ankle's frame, the toes' in theirs
export function footBlocks(B, g = 0, top = 0) { const q = footOf(B), l1 = q.heel - q.ball + g, l2 = q.ball - q.toe + g; return { q, heel: [[0, (q.h + top) / 2, q.ball + l1 / 2], [q.w + g * 2, q.h + top, l1]], toe: [[0, (q.th + top) / 2, -l2 / 2], [q.w + g * 2, q.th + top, l2 + 0.04]] }; }

export function figure(S, P, L, B, o) {
  S.loft({ j: 'head', part: L.head, rings: P.head.rings, top: true, bottom: true, front: { group: 1, uv: (a, b) => [0, 1 - a / 8, 1, 1 - b / 8] } });
  // the neck: skin from the collar up, a strip of its own (underskin: ctx.neck; what is done to a neck is painted there: model.js _dye)
  const nw = B.neckW, nd = nw * 0.86, r = o.neck, F = { right: [r[0], r[1], 2, r[3]], front: [r[0] + 2, r[1], 4, r[3]], left: [r[0] + 6, r[1], 2, r[3]], back: [r[0] + 8, r[1], 4, r[3]] };
  S.loft({ j: 'neck', faces: F, rings: [{ r: 0, y: B.neckH + 0.3, w: nw, f: -nd * 0.5, b: nd * 0.5, W: [['head', 0.6], ['neck', 0.4]], sh: 0.7 }, { r: 1, y: -0.7, w: nw * 1.06, f: -nd * 0.52, b: nd * 0.52, W: [['neck', 0.4], ['chest', 0.6]], sh: 0.92 }] });
  S.loft({ j: 'hips', part: L.body, rings: P.trunk.rings, top: true, bottom: true });
  for (const s of ['L', 'R']) {
    const arm = s === 'L' ? L.larm : L.rarm, leg = s === 'L' ? L.lleg : L.rleg, inn = s === 'L' ? 'right' : 'left';
    S.loft({ j: 'shoulder' + s, part: arm, rings: P['arm' + s].rings, top: true, bottom: true, ao: (f) => (f === inn ? 0.9 : 1) });
    S.loft({ j: 'hip' + s, part: leg, rings: P['leg' + s].rings, ao: (f, q) => (f === inn && q.r < 8 ? 0.84 : 1) });
    foot(S, B, leg, s); thumb(S, B, arm, s);
  }
}
// (inside the hand while it hangs: hands.js brings it out round what the hand holds)
function thumb(S, B, arm, s) { const H = handOf(B), [u, v] = arm.base, Y = v + arm.d, f = [u + arm.d, Y + 10.4, 1, 1.2]; S.box('thumb' + s, [0, -H.palm * 0.4, 0.42], [H.w * 0.42, H.palm + H.f1 * 0.9, 0.9], { front: f, back: f, left: f, right: f, bottom: [u + arm.d, Y + 11, 1, 1] }, { taper: [0.86, 0.86] }); }
function foot(S, B, leg, s) {
  const q = footBlocks(B), [u, v] = leg.base, W = leg.w, d = leg.d, Y = v + d, sole = [u + d + W, v, W, d];
  const F = (a, b) => ({ right: [u + a, Y + 10.8, b - a, 1.2], left: [u + d + W + (d - b), Y + 10.8, b - a, 1.2], back: [u + 2 * d + W, Y + 10.8, W, 1.2], front: [u + d, Y + 11, W, 1], top: [u + d, Y + 10.2, W, 0.9], bottom: sole });
  S.box('ankle' + s, q.heel[0], q.heel[1], F(0, 2.8), { skip: ['front'] }); S.box('toe' + s, q.toe[0], q.toe[1], F(2.8, 4), { skip: ['back'] });
}

// ------------------------------------------------------------------------------------------------- the skin
export function underskin(ctx) {
  const { P, L, sk, B, seed } = ctx, warm = (ctx.warm = mix(sk, [228, 108, 104], 0.27)), rose = (ctx.rose = mix(ramp(sk, -0.22), [206, 118, 124], 0.3));
  const lean = clamp(0.5 - B.fat * 5), mus = clamp(B.build * 0.6 + (0.02 - B.fat) * 4 + 0.2) * B.grow, kid = 1 - B.grow, FACE = { front: 0.02, back: -0.02, right: -0.03, left: -0.03, top: 0.05, bottom: -0.24 };
  for (const key of Object.keys(L)) {
    const part = L[key], F = boxFaces(part.base, part.w, part.h, part.d), limb = key !== 'head' && key !== 'body';
    for (const [face, r] of Object.entries(F)) {
      const fw = r[2] * U, fh = r[3] * U, X = r[0] * U, Y = r[1] * U, side = face !== 'top' && face !== 'bottom';
      for (let y = 0; y < fh; y++) for (let x = 0; x < fw; x++) {
        // (rose where a limb begins, paler down it: the forearm, the shin)
        const v = side ? y / fh : 0.5, m = Math.abs((x + 0.5) / fw - 0.5) * 2, k = FACE[face] + patch(X + x, Y + y, seed + 5) * 0.045 + (side ? (m < 0.3 ? 0.05 : m > 0.8 ? -0.09 : m > 0.55 ? -0.03 : 0) : 0), c = ramp(sk, k); P.set(X + x, Y + y, side ? mix(c, rose, (limb ? 0.16 * (1 - v) : 0.07 * v) + (patch(X + x + 40, Y + y, seed + 6) > 0.6 ? 0.07 : 0)) : c);
      }
    }
  }
  ctx.neck = ctx.fill(ctx.rect(12, 2), (x, y) => mix(ramp(sk, 0.01 - (y < 2 ? 0.1 : 0) + patch(x, y, seed + 12) * 0.03), rose, y < 2 ? 0.22 : 0.08));
  const lit = (part, face, fn) => faceIter(part, 'base', face, (c) => { const k = fn(c.fx, c.fy, c.fw); if (k) P.lit(c.x, c.y, k); });
  const blush = (part, face, fn) => faceIter(part, 'base', face, (c) => { const k = fn(c.fx, c.fy, c.fw); if (k > 0) P.tint(c.x, c.y, warm, k); });
  // the trunk before: collarbones, the hollow between them, ribs on the thin, the stomach's lines on the strong
  lit(L.body, 'front', (x, y) => {
    const m = Math.abs(x - 7.5); let k = 0;
    if (y === 2 && m > 1.4 && m < 6) k -= 0.1 * (1 - kid * 0.6); if (y === 1 && m > 1.4 && m < 6) k += 0.08; if (m < 1 && (y === 1 || y === 2)) k -= 0.08;
    if (B.masc > 0.4 && y === 8 && m > 0.6 && m < 6.4) k -= 0.06 + mus * 0.08; if (B.masc > 0.4 && y > 3 && y < 7 && m > 1.5 && m < 5) k += 0.03 + mus * 0.03;
    if ((y === 10 || y === 12) && m > 4 && m < 7) k -= 0.08 * lean;
    if (mus > 0.35 && m < 3.4 && y > 9 && y < 18) { if (m < 0.6) k -= 0.08 * mus; else if ((y === 12 || y === 15) && m > 0.6) k -= 0.08 * mus; else if (m > 1) k += 0.035 * mus; }
    if (y === 17 && m < 1) k -= x === 7 ? 0.24 : 0.1; if (B.soft > 0.1 && y === 18 && m < 5.5) k -= 0.1;
    return k;
  });
  // ... and behind: the spine, the shoulder blades
  lit(L.body, 'back', (x, y) => {
    const m = Math.abs(x - 7.5); let k = 0; if (m < 1 && y > 1 && y < 18) k -= 0.06; if (m > 1 && m < 2.4 && y > 8 && y < 17) k += 0.025;
    const r = Math.hypot((m - 3.8) * 1.05, (y - 6) * 0.8); if (r > 1.8 && r < 2.7 && (y > 5 || m < 3.2)) k -= 0.07 * (0.6 + lean * 0.6); else if (r < 1.2) k += 0.04; if (B.soft > 0.14 && (y === 11 || y === 15) && m > 3) k -= 0.07; return k;
  });
  for (const f of ['right', 'left']) lit(L.body, f, (x, y, w) => ((y === 9 || y === 11) && x > 0 && x < w - 1 ? -0.07 * lean : 0));
  // the limbs: the arm's muscle, warm elbows, knuckles and nails; the kneecap, the shin, the calf, the ankle bones, toes
  for (const a of ['rarm', 'larm']) {
    const out = a === 'rarm' ? 'right' : 'left', in_ = a === 'rarm' ? 'left' : 'right';
    lit(L[a], 'front', (x, y, w) => (y > 3 && y < 9 && x > 0 && x < w - 1 ? 0.03 * mus : 0) + (y === 9 ? -0.06 * mus : 0)); lit(L[a], out, (x, y) => (y === 5 ? -0.07 * mus : 0));
    blush(L[a], 'back', (x, y, w) => (y >= 11 && y <= 13 && x > 0 && x < w - 1 ? 0.42 : 0)); blush(L[a], out, (x, y) => (y === 21 ? 0.4 : 0));
    lit(L[a], out, (x, y) => (y === 23 ? 0.24 : 0)); blush(L[a], in_, (x, y) => (y >= 20 ? 0.3 : 0)); blush(L[a], 'front', (x, y) => (y >= 22 ? 0.3 : 0));
  }
  for (const l of ['rleg', 'lleg']) {
    lit(L[l], 'front', (x, y, w) => { const m = Math.abs(x - (w - 1) / 2); return ((y === 11 || y === 12) && m < 1.6 ? 0.07 : 0) + (y === 13 && m < 2.6 ? -0.09 : 0) + (y > 13 && y < 21 && m < 1 ? 0.05 : 0) + (y > 2 && y < 9 && Math.abs(m - 1.5) < 0.6 ? -0.05 * mus : 0); });
    blush(L[l], 'front', (x, y, w) => (y >= 11 && y <= 13 && x > 1 && x < w - 2 ? 0.36 : y === 23 ? 0.34 : 0)); lit(L[l], 'back', (x, y, w) => { const m = Math.abs(x - (w - 1) / 2); return (y === 12 ? -0.08 : 0) + (y > 17 && y < 22 && m < 1 ? 0.05 : 0); });
    for (const f of ['right', 'left']) lit(L[l], f, (x, y, w) => (y === 20 && x > w * 0.35 && x < w * 0.65 ? 0.12 : 0)); lit(L[l], 'front', (x, y) => (y === 23 && x % 2 === 1 ? -0.2 : 0)); faceIter(L[l], 'base', 'bottom', (c) => P.tint(c.x, c.y, warm, 0.6));
  }
  // freckles go with the face's: over the shoulders and the arms
  if ((ctx.app.traits || []).includes('freckles')) { const dot = mix(sk, [158, 92, 58], 0.5); for (const [part, r0, r1] of [[L.body, 0, 2.5], [L.rarm, 0, 5], [L.larm, 0, 5]]) band(part, 'base', r0, r1, (c) => { if (noise(c.sx, c.sy, seed + 77) < 0.06) P.tint(c.x, c.y, dot, 0.42); }); }
  if (B.adultF >= 1 && ctx.app.sex === 'f') femaleAnatomy(ctx);
  if (B.masc > 0.5 && (seed % 5) < 3 && ctx.app.age > 19) {
    const hair = hexToRgb(ctx.app.hair || '#3a2a1a');
    for (const a of ['rarm', 'larm']) band(L[a], 'base', 6.5, 9.5, (c) => { if (noise(c.sx, c.sy >> 1, seed + 8) < 0.26) P.tint(c.x, c.y, hair, 0.2); });
    for (const l of ['rleg', 'lleg']) band(L[l], 'base', 4, 10, (c) => { if (noise(c.sx, c.sy >> 1, seed + 9) < 0.24) P.tint(c.x, c.y, hair, 0.18); });
  }
}

// ------------------------------------------------------------------------------------------------- the female form
// An adult woman's body is not a mannequin: two breasts with a nipple at each apex, the mons and the vulva at the belly's
// floor, and behind, the cleft a whisper of an indent with the anus at its foot. The house's own tones: light that turns
// warm, shade that turns rose, and a solid point where a feature is a feature. The guard is the measure's own adultF, so a
// child is never painted with a grown woman's body, and a man is the plain mannequin he always was.
function femaleAnatomy(ctx) {
  const { P, L, sk, seed } = ctx, warm = ctx.warm, rose = ctx.rose;
  const deep = mix(rose, [140, 60, 72], 0.55);                       // the slit and the anus: the darkest on her
  const F = (face) => boxFaces(L.body.base, L.body.w, L.body.h, L.body.d)[face];
  const put = (f, x, y, col) => P.set(f[0] * U + x, f[1] * U + y, col);
  const lit = (f, x, y, k) => P.lit(f[0] * U + x, f[1] * U + y, k);
  const flush = (f, x, y, col, t) => P.tint(f[0] * U + x, f[1] * U + y, col, t);
  const FR = F('front'), BK = F('back'), CX = 7.5;
  // the chest: two mounds of light, each with its nipple dead centre, and no dark shading anywhere about them
  for (const s of [-1, 1]) {
    const cx = CX + s * 3.5, cy = 6;
    for (let y = 2; y < 11; y++) for (let x = 1; x < 15; x++) { const d = Math.hypot(x - cx, (y - cy) * 1.1); if (d < 3.1) lit(FR, x, y, d < 1.7 ? 0.16 : 0.09); }
    put(FR, cx, cy, warm);                                            // the nipple, at the apex of its own mound
  }
  // the belly's floor: the mons a light mound, the vulva below it, the slit the deepest thing on her front
  for (let y = 17; y < 20; y++) for (let x = 3; x < 12; x++) { const d = Math.hypot((x - CX) * 0.8, (y - 18) * 1.4); if (d < 2.6) lit(FR, x, y, 0.09); }
  for (let y = 20; y < 24; y++) for (const x of [5, 6, 9, 10]) flush(FR, x, y, rose, 0.5);   // the labia, each side of the middle
  for (let y = 20; y < 24; y++) for (const x of [7, 8]) put(FR, x, y, deep);
  // behind: the cheeks left plain, the cleft a whisper down the middle of the buttock, the anus at its foot
  for (let y = 14; y < 20; y++) for (const x of [7, 8]) lit(BK, x, y, -0.05);
  for (let y = 21; y < 24; y++) for (const x of [7, 8]) put(BK, x, y, deep);
  ctx.anatomy = true;                                                 // (smallclothes: nothing of ours goes over this)
}

// ------------------------------------------------------------------------------------------------- the base layer
// What is worn next to the skin (inner_bottom, inner_top), painted on it. Whoever has nothing of their own there has something
// plain: nobody's body is ever drawn with less on it than this. An adult woman painted as herself (femaleAnatomy) is the
// exception the game asks for: her body is the point, so the plain layer does not go over it.
const PLAIN = { hearth: '#d8ccb4', iron: '#c8c4ba', sun: '#e6d8bc', frost: '#cfc8bc', verdant: '#b8a47e', aurelian: '#e8e0ce', meridian: '#3c4048', ashen: '#5a544c', stone: '#c2b69c', neo: '#2e3038', elder: '#a9c0be' };
export function smallclothes(ctx, shapeOf) {
  const { app } = ctx, o = ctx.o, young = !(app.age >= 18), col = PLAIN[app.cu] || '#c9c0ae', bare = !!ctx.anatomy;
  let bottom = o.inner_bottom, top = o.inner_top;
  if (!bottom && !bare) bottom = { k: 'plain', col, q: 1, seed: 3, shape: { kind: young ? 'boxers' : app.sex === 'f' ? 'briefs' : 'boxers' } };
  if (!top && (young || app.sex === 'f') && !bare) top = { k: 'plain', col, q: 1, seed: 4, shape: { kind: young ? 'tank' : 'sportsbra' } };
  if (bottom) lower(ctx, bottom, bottom.shape || shapeOf(bottom));
  if (top) upper(ctx, top, top.shape || shapeOf(top), young);
}
function lower(ctx, inst, s) {
  const { P, L } = ctx, cp = cloth(inst, { span: [48, 10], noHoles: true, y0: 8 }), kind = s.kind || 'briefs', put = (c) => { const col = cp(c); if (col) P.set(c.x, c.y, s.lace && (c.sx + c.sy) % 3 === 0 ? ramp(col, 0.25) : col); }, long = kind === 'boxers' || kind === 'loincloth', top = long ? 9 : 9.4;
  band(L.body, 'base', top, 12, put); faceIter(L.body, 'base', 'bottom', put);
  for (const l of ['rleg', 'lleg']) { band(L[l], 'base', 0, kind === 'boxers' ? (s.long ? 6 : 3.4) : kind === 'loincloth' ? 3 : 2, (c) => { const outer = (l === 'rleg') === (c.face === 'right'); if (!long && c.sy > 1 && outer && c.face !== 'front' && c.face !== 'back') return; put(c); }); faceIter(L[l], 'base', 'top', put); }
  band(L.body, 'base', top, top + 0.5, (c) => P.set(c.x, c.y, ramp(cp.base, lum(cp.base) > 0.4 ? -0.18 : 0.2)));
}
function upper(ctx, inst, s, young) {
  const { P, L } = ctx, kind = young && (s.kind === 'bra' || s.kind === 'sportsbra' || s.kind === 'wrap') ? 'tank' : s.kind || 'tank', cp = cloth(inst, { span: [48, 18], noHoles: true, weave: kind === 'tee' && s.sleeve === 'long' ? 'knit' : 'plain' });
  const put = (c) => { const col = cp(c); if (col) P.set(c.x, c.y, s.lace && (c.sx + c.sy) % 3 === 0 ? ramp(col, 0.22) : col); }, edge = ramp(cp.base, lum(cp.base) > 0.4 ? -0.16 : 0.22);
  if (kind === 'bra' || kind === 'sportsbra' || kind === 'wrap') {
    // a band right round, high enough before and behind to be a garment and not a hint of one
    const r0 = 1.5, r1 = 5.2; band(L.body, 'base', r0, r1, put); band(L.body, 'base', r1 - 0.5, r1, (c) => P.set(c.x, c.y, edge));
    if (kind === 'wrap') band(L.body, 'base', r0, r1, (c) => { if ((c.sy + (c.sx >> 3)) % 3 === 0) P.lit(c.x, c.y, -0.13); });
    else { const st = (c) => (c.face === 'front' || c.face === 'back') && (c.fx === 3 || c.fx === 4 || c.fx === 11 || c.fx === 12); band(L.body, 'base', 0, r0, (c) => { if (st(c)) put(c); }); faceIter(L.body, 'base', 'top', (c) => { if (c.fx === 3 || c.fx === 4 || c.fx === 11 || c.fx === 12) put(c); }); }
    return;
  }
  const tank = kind === 'tank';
  band(L.body, 'base', 0, 9.6, (c) => { if (tank && c.sy < 4 && (c.face === 'front' || c.face === 'back') && ((c.fx > 4 && c.fx < 11 && c.sy < 3) || (c.sy < 2 && (c.fx < 2 || c.fx > 13)))) return; if (tank && c.sy < 3 && (c.face === 'right' || c.face === 'left')) return; put(c); });
  faceIter(L.body, 'base', 'top', (c) => { if (!tank || (c.fx > 1 && c.fx < 5) || (c.fx > 10 && c.fx < 14)) put(c); });
  if (s.sleeve === 'short' || s.sleeve === 'long') for (const a of ['rarm', 'larm']) { band(L[a], 'base', 0, s.sleeve === 'long' ? 9.6 : 3, put); faceIter(L[a], 'base', 'top', put); if (s.sleeve === 'long') band(L[a], 'base', 9.1, 9.6, (c) => P.set(c.x, c.y, edge)); }
  if (s.neck === 'lace' || s.neck === 'drawstring') band(L.body, 'base', 1.5, 2, (c) => { if (c.face === 'front' && c.fx > 3 && c.fx < 12 && c.fx % 2 === 0) P.set(c.x, c.y, ramp(cp.base, 0.5)); });
}

// socks, stockings, wraps: on the legs, over the skin and under everything else
export function hosiery(ctx, inst, s) {
  const { P, L, sk } = ctx, cp = cloth(inst, { span: [32, 24], weave: s.sheer ? 'plain' : s.kind === 'wraps' ? 'linen' : 'rib' }), top = { ankle: 9.5, calf: 7.5, knee: 5.5, thigh: 1.6 }[s.height] ?? 9.5;
  for (const l of ['rleg', 'lleg']) {
    band(L[l], 'base', top, 12, (c) => {
      let col = cp(c); if (!col) return;
      if (s.kind === 'wraps' && (c.sy + (c.sx >> 2)) % 3 === 0) col = ramp(col, -0.2); if (s.tabi && c.face === 'front' && c.sy >= 21 && c.fx === (l === 'rleg' ? c.fw - 3 : 2)) col = ramp(col, -0.4);
      if (s.stripe && c.sy >= top * U + 1 && c.sy < top * U + 3) col = cp.c2; if (s.band && c.sy < top * U + 3) col = ramp(col, -0.3); if (c.sy === Math.round(top * U)) col = ramp(col, -0.14);
      P.set(c.x, c.y, s.sheer ? mix(sk, col, 0.55) : col);
    });
    faceIter(L[l], 'base', 'bottom', (c) => { const col = cp(c); if (col) P.set(c.x, c.y, s.sheer ? mix(sk, col, 0.6) : ramp(col, -0.1)); });
  }
}
