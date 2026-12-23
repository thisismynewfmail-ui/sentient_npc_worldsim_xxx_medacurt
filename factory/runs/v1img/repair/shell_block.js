// --- cocoon: the Lithic Cocoon (no pod round her: the coordinator's content-gate decision on WP-18's note 12, audit A3/A4).
// An upright back-shell of ribbed amber resin and chitin behind her, a deep U open at its front and rooted to the floor by
// its tendrils: low behind her legs (a long skirt's flare stands clear in front of it), rising at its sides into two
// shoulder towers beyond her arms, its lips turned forward outside her. Its spine climbs out of the low middle and arches
// back behind her head - clear of it however she tips it back or turns it, and of her hair however it swings - its ribs
// reaching out to the towers, and it ends in a crown of chitin spurs above and behind her head. She stands in the open in
// front of it, her front and her face free and clothed, held by flat resin bands that grow out of the segmented chitin
// tracks on its lips: one low round her hips, one round her shins, and a clamp round each upper arm from the towers -
// each fitted to her (her live model's own geometry, a stand-in's boxes), never through her, never across her chest.
// Nothing of its static body comes near her, her clothes or her hair, at any height, build, mode or feeling her snapshot
// carries (the people suite measures it against person.js's figures and the crowd's). Empty, the bands lie retracted in the
// tracks. The geodes bud from the flanks, the towers and the crown and grow with st.grow and st.cr; the mineral the resin
// draws from her bones creeps over the shell and up the spine in pale veins as they grow; a crack dims its light for a
// moment.
const CO_NOTCH = 0.72;          // the shell's top at its middle: under the lowest a braid or a tail swings behind her
const CO_TOP = 1.88;            // the towers' tops (above the tallest woman's shoulders, beside her head)
const CO_TH = 0.11;             // the shell's thickness
const CO_ZE = 0.2;              // the depth of its lips, where its inner face has turned forward outside her
const CO_TZ = CO_ZE + 0.024;    // the depth of the tracks running up the lips (the bands grow out of them)
const coSS = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
// the outline's half-width: at its foot outside the widest hem, with room for the lips to turn forward round it; narrowing
// to the hips; widening above into the towers beyond the broadest arms
const coHalfW = (y) => 0.585 - 0.085 * coSS(0.05, 0.72, y) + 0.13 * coSS(0.72, 1.12, y) - 0.02 * coSS(1.5, 1.86, y);
// where she can be (every woman 1.50-1.92 m, slim to the broadest, a long skirt's or a dress's flare, her arms and
// shoulders, with the body language her snapshot carries - measured on person.js's figures): how far to each side the
// inner face stands flat behind her before it turns forward to the lips, and how far back it stands (behind a hem's
// flare below; behind her shoulders and arms above)
const coClearW = (y) => 0.565 - 0.2 * y + (0.02 + 0.2 * y) * coSS(0.75, 1.1, y);
const coBack = (y) => { const a = 0.455 - 0.196 * y, d = a - 0.34; return 0.5 * (a + 0.34 + Math.sqrt(d * d + 0.0009)); };
// the inner face (toward her) and the outer face
const coZin = (x, y) => { const b = coBack(y); return b - (b - CO_ZE) * coSS(coClearW(y), coHalfW(y), Math.abs(x)); };
const coZout = (x, y) => { const u = x / coHalfW(y); return coZin(x, y) + CO_TH + 0.04 * (1 - Math.min(1, u * u)); };
// the notch between the towers: the shell's top at |x|. Its walls lean out as they rise - clear of a head turning or tipped
// back and of a tail or a braid swinging behind her, at every height; the towers' tops rounded, lower at their outer edges
const CO_WALL = [[0, CO_NOTCH], [0.2, CO_NOTCH], [0.225, 0.8], [0.245, 0.9], [0.27, 1.0], [0.29, 1.12], [0.31, 1.25], [0.33, 1.34],
  [0.355, 1.42], [0.38, 1.52], [0.405, 1.6], [0.43, 1.68], [0.45, 1.76], [0.47, 1.83], [0.5, 1.87], [0.53, CO_TOP], [0.57, CO_TOP],
  [0.61, 1.84], [0.66, 1.74]];
const coTop = (x) => {
  const a = Math.abs(x), W = CO_WALL;
  for (let i = 1; i < W.length; i++) if (a <= W[i][0]) { const p = W[i - 1], q = W[i]; return p[1] + (q[1] - p[1]) * (a - p[0]) / (q[0] - p[0]); }
  return W[W.length - 1][1];
};
// where a tower's inner wall stands at height y (the notch's half-width there)
const coWallX = (y) => { let a = 0.2, b = 0.53; for (let i = 0; i < 26; i++) { const m = 0.5 * (a + b); if (coTop(m) < y) a = m; else b = m; } return b; };
// the spine's path: up the low middle's back, out of it at the notch and arching back behind her head (a 1.92 m woman's
// head tipped back in fear reaches 0.61 m behind her; a bowed head swings a braid or a tail 0.54 m back), to the crest
const CO_SPINE = [[0, 0.24, 0.6], [0, 0.55, 0.555], [0, 0.8, 0.575], [0, 1.0, 0.645], [0, 1.15, 0.685], [0, 1.4, 0.72], [0, 1.65, 0.755],
  [0, 1.86, 0.77], [0, 2.0, 0.745]];
const CO_CROWN = [0, 2.04, 0.725];
// the spine path's depth at height y (its centre line, piecewise straight between its points)
const coSpineZ = (y) => {
  const P = CO_SPINE;
  if (y <= P[0][1]) return P[0][2];
  for (let i = 1; i < P.length; i++) if (y <= P[i][1]) { const a = P[i - 1], b = P[i]; return a[2] + (b[2] - a[2]) * (y - a[1]) / (b[1] - a[1]); }
  return P[P.length - 1][2];
};
// the spine's ribs out to the towers' backs (behind her head and hair: bowed backward, never nearer her than the spine)
const CO_COSTAE = [[1.22, 0.36, 1.16], [1.55, 0.44, 1.49], [1.86, 0.52, 1.8]];
// the crest: seven chitin spurs fanned from the spine's end above and behind her head [dx, dy, dz] of each tip
const CO_SPURS = [[-0.52, 0.2, 0.06], [-0.4, 0.38, 0.03], [-0.2, 0.5, 0.0], [0, 0.56, -0.02], [0.2, 0.5, 0.0], [0.4, 0.38, 0.03], [0.52, 0.2, 0.06]];
// the towers' horns: on from the tracks' tops, up, out and back (far outside her head)
const coHorn = (s) => [[s * 0.636, 1.72, CO_TZ], [s * 0.645, 1.86, 0.26], [s * 0.67, 1.98, 0.34], [s * 0.7, 2.03, 0.46], [s * 0.71, 1.97, 0.55]];
// the geodes' nine sites [x, y, z, out x, out y, out z]: the low flanks and the towers' flanks (on the outer face, budding
// outward and back), the towers' tops and the crest (seeded order: a cocoon's clusters bud where its own seed says)
const CO_SITES = [[-0.49, 0.4, 0.465, -0.75, 0.2, 0.6], [0.49, 0.48, 0.455, 0.75, 0.2, 0.6], [-0.6, 1.08, 0.41, -1, 0.25, 0.4],
  [0.6, 1.16, 0.41, 1, 0.25, 0.4], [-0.55, CO_TOP + 0.01, 0.4, -0.45, 0.9, 0.15], [0.55, CO_TOP + 0.01, 0.4, 0.45, 0.9, 0.15],
  [0, 2.11, 0.765, 0, 1, 0.15], [-0.13, 2.09, 0.75, -0.6, 0.75, 0], [0.14, 2.1, 0.76, 0.6, 0.75, 0.05]];
// the pale veins of drawn mineral (bone, revealed with the growth: aT 0 at their roots .. 1 at the geodes): over the
// inner face up the low flanks and the towers, and over the low middle and up the spine's front to the crest
// (a point [x, y] on the inner face, or [x, y, 's'] on the spine's front)
const coVein = (pts) => pts.map((p) => [p[0], p[1], p[2] === 's' ? coSpineZ(p[1]) - 0.062 : coZin(p[0], p[1]) + 0.004]);
const CO_VEINS = [
  coVein([[-0.45, 0.14], [-0.47, 0.4], [-0.5, 0.68], [-0.555, 0.98], [-0.57, 1.33], [-0.56, 1.72]]),
  coVein([[0.43, 0.18], [0.46, 0.45], [0.5, 0.74], [0.56, 1.04], [0.57, 1.4], [0.56, 1.76]]),
  coVein([[-0.14, 0.3], [-0.1, 0.55], [-0.045, 0.7], [-0.02, 0.8, 's'], [-0.03, 1.2, 's'], [-0.05, 1.65, 's'], [-0.09, 1.98, 's']]),
  coVein([[0.13, 0.36], [0.09, 0.6], [0.04, 0.705], [0.02, 0.82, 's'], [0.03, 1.4, 's'], [0.05, 1.8, 's'], [0.1, 2.0, 's']]),
];
// the sheet's columns across (fractions of its half-width): close where the notch's walls rise into the towers and where
// the lips turn forward
const CO_U = [-1, -0.97, -0.94, -0.9, -0.86, -0.82, -0.78, -0.74, -0.7, -0.66, -0.62, -0.58, -0.54, -0.5, -0.47, -0.44, -0.415, -0.39, -0.26, -0.13, 0,
  0.13, 0.26, 0.39, 0.415, 0.44, 0.47, 0.5, 0.54, 0.58, 0.62, 0.66, 0.7, 0.74, 0.78, 0.82, 0.86, 0.9, 0.94, 0.97, 1];
const CO_UF = [-1, -0.94, -0.86, -0.76, -0.66, -0.56, -0.47, -0.415, -0.39, -0.2, 0, 0.2, 0.39, 0.415, 0.47, 0.56, 0.66, 0.76, 0.86, 0.94, 1];
// the top of the sheet's column u: the height where it meets the outline (y = coTop(u * coHalfW(y)))
function coColTop(u) {
  let a = 0, b = 2.2;
  for (let i = 0; i < 40; i++) { const m = 0.5 * (a + b); if (coTop(u * coHalfW(m)) > m) a = m; else b = m; }
  return 0.5 * (a + b);
}
// a thick curved sheet of the shell: its inner face (toward her), its outer face, its sides and its notched top; uv in
// metres (the resin's ribs run across it, one every 0.11 m of height)
function cocoonShellGeo(q = 1) {
  const U = q < 1 ? CO_UF : CO_U, nu = U.length - 1, nv = Math.max(6, Math.round(20 * q)), pos = [], uv = [], idx = [];
  const tops = U.map(coColTop);
  const at = (i, v, outer) => {
    const y = v * tops[i], x = U[i] * coHalfW(y);
    return [x, y, outer ? coZout(x, y) : coZin(x, y)];
  };
  const sheet = (outer) => {
    const o = pos.length / 3;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const p = at(i, j / nv, outer); pos.push(p[0], p[1], p[2]); uv.push(p[0], p[1]); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      const a = o + j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1;
      if (outer) idx.push(a, b, c, b, d, c); else idx.push(a, c, b, b, c, d);
    }
  };
  sheet(false); sheet(true);
  // the rims: the two sides (u -1, u 1) and the top (v 1), inner edge to outer edge
  const rim = (n, P, flip) => {
    const o = pos.length / 3;
    for (let k = 0; k <= n; k++) { const a = P(k, false), b = P(k, true); pos.push(a[0], a[1], a[2], b[0], b[1], b[2]); uv.push(k / n * 2, 0, k / n * 2, CO_TH); }
    for (let k = 0; k < n; k++) { const a = o + k * 2, b = a + 1, c = a + 2, d = a + 3; if (flip) idx.push(a, b, c, b, d, c); else idx.push(a, c, b, b, c, d); }
  };
  rim(nv, (k, outer) => at(0, k / nv, outer), false);
  rim(nv, (k, outer) => at(nu, k / nv, outer), true);
  rim(nu, (k, outer) => at(k, 1, outer), false);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
// a point on the shell's outer face, lifted off it by `lift`
const coOn = (x, y, lift) => [x, y, coZout(x, y) + lift];
