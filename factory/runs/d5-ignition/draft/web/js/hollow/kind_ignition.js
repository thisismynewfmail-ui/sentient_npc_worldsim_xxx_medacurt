// The Spark Gallery (KIND v2): static body only. DRAFT: parsed, never built, rendered or measured. The living parts (belt, globes,
// corona, sparks, hair, chains, the arc) are described in design.md and CLIENT 6.11, not written here.
// Frame: origin at the spire's axis (g.ax), -z the facing. Seats relative to the axis as the hive's two layouts give them.
import { sweep, ribTube, latheX, mergeX, boneClamp, tendonWrap, horn } from './biomech.js';

const PI = Math.PI, TIP = 13;                                        // g.sp: the tip's height over the floor
export const LAYOUT = {                                              // [x, z, yaw] a place, derived from deck1.py / spots.py: verify
  inner: [[-2, 2, 0], [-2, -2, PI], [2, 2, 0], [2, -2, PI]],         // two pairs face to face along z, not the spire
  outer: [[0, 4, 0], [0, -4, PI], [-4, 0, -PI / 2], [4, 0, PI / 2]], // all four face the spire
};
const globeAt = (s, d = 0.42) => [s[0] - Math.sin(s[2]) * d, 0.36 + 0.95, s[1] - Math.cos(s[2]) * d];   // before her, waist high

// one strand of the spire: a helix that loosens as it climbs, inside the shaft's 3 x 3 above the dome
function strand(a0, turns, r0, r1, n) {
  const P = [];
  for (let i = 0; i <= n; i++) { const f = i / n, a = a0 + turns * 2 * PI * f, r = r0 + (r1 - r0) * f; P.push([Math.cos(a) * r, 3.4 + (TIP - 3.8) * f, Math.sin(a) * r]); }
  return P;
}

export function parts(q, variant) {
  const bone = [], chitin = [], sinew = [], resin = [], S = LAYOUT[variant] || LAYOUT.inner;
  if (variant !== 'outer') {                                         // the outer gallery shares the inner one's column and spire
    bone.push(latheX([[0.98, 0], [0.74, 0.3], [0.66, 1.2], [0.72, 2.2], [0.62, 3.1], [0.8, 3.6]], { seg: q < 1 ? 10 : 22, q }));
    const A = strand(0.4, 2.6, 0.4, 0.3, 40), B = strand(0.4 + PI, 2.45, 0.35, 0.36, 40);
    bone.push(sweep(A, (t) => 0.14 - 0.05 * t, { q }), sweep(B, (t) => 0.115 - 0.03 * t, { q }));
    if (q >= 1) sinew.push(tendonWrap(B, 0.38, 0.47, 0.11, { turns: 5 }), tendonWrap(B, 0.71, 0.76, 0.1, { turns: 3 }));   // the old strand's cracks
  }
  S.forEach((s, k) => {
    const g = globeAt(s), l = Math.hypot(s[0], s[1]), ux = s[0] / l, uz = s[1] / l;
    resin.push(latheX([[0.46, 0], [0.4, 0.1], [0.42, 0.3], [0.36, 0.36], [0, 0.36]], { seg: q < 1 ? 8 : 18, q }).translate(s[0], 0, s[1]));
    bone.push(ribTube([[g[0], 0, g[2]], [g[0], 0.6, g[2]], [g[0], g[1] - 0.26, g[2]]], 0.055, { ribs: 7, q }));               // the globe's stem
    // the great horn: out of the column's head, over the gap between column and pedestal, never over her
    const H = [[ux * 0.6, 3.4, uz * 0.6], [ux * 1.1, 4.0 + 0.12 * (k % 3), uz * 1.1], [ux * (l - 0.9), 3.5, uz * (l - 0.9)]];
    chitin.push(horn(H, { r0: 0.05, r1: 0.16, q }));
    if (q >= 1) bone.push(boneClamp(H, 0.12, 0.09, { seed: 5 + k }));
  });
  const out = { body: { bone: [mergeX(bone)], chitin: [mergeX(chitin)], resin: [mergeX(resin)] } };
  if (sinew.length) out.body.sinew = [mergeX(sinew)];
  return out;
}
