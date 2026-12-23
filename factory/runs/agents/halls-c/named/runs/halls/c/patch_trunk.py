"""Writes the trachea's own sheath (a trunk of cartilage rings, muscle bands and belly scutes) into conduits.js of my worktree; run once on the base file."""
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)

# ---- the trunk's geometry (a function beside the other pure ones)
sub("""// ------------------------------------------------------------------------------------------------- one hive's network
""", """// The trachea's own sheath: the hive's one great vessel, seen close in the column and over its landings. Rings of cartilage
// RING metres apart, open along its back, where three bands of muscle run its whole way; along its belly dark scutes
// lapping one another. Its rows stand on the rings by the metres of the whole run, so its stretches meet without a seam;
// its columns stand where the form turns, so its outline is round however near the eye.
const RING = 0.46, OPEN = 0.78, SCUTE = 0.69;        // (metres; radians from the back's middle; metres)
const TRUNK_A = [], BELLY = 0.8, BELLY_A = [-1, -0.9, -0.55, -0.12, 0, 0.12, 0.55, 0.9, 1].map((k) => Math.PI + BELLY * k);
for (let i = 0; i <= 7; i++) TRUNK_A.push(-Math.PI + (Math.PI - OPEN) * i / 7);
for (let i = 1; i < 6; i++) TRUNK_A.push(-OPEN + 2 * OPEN * i / 6);
for (let i = 0; i <= 7; i++) TRUNK_A.push(OPEN + (Math.PI - OPEN) * i / 7);
// which way its back faces at each point of a dense path (unit vectors, square to the way): up where it lies level;
// where it climbs, turning slowly from the one level stretch's way to the next's
export function backsOf(D) {
  const n = D.n, T = [], N = [], ph = new Array(n).fill(NaN), a = new THREE.Vector3(), b = new THREE.Vector3(), out = [];
  for (let i = 0; i < n; i++) {
    const k = Math.min(n - 1, i + 1) * 3, j = Math.max(0, i - 1) * 3;
    T.push(new THREE.Vector3(D.pts[k] - D.pts[j], D.pts[k + 1] - D.pts[j + 1], D.pts[k + 2] - D.pts[j + 2]).normalize());
    const v = i ? N[i - 1].clone() : Math.abs(T[0].y) < 0.8 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0);
    v.addScaledVector(T[i], -v.dot(T[i]));
    N.push(v.lengthSq() > 1e-6 ? v.normalize() : N[i - 1] ? N[i - 1].clone() : new THREE.Vector3(1, 0, 0));
    a.set(0, 1, 0).addScaledVector(T[i], -T[i].y);
    if (a.length() > 0.8) ph[i] = Math.atan2(a.dot(b.crossVectors(T[i], N[i])), a.dot(N[i]));
  }
  let last = -1;
  for (let i = 0; i < n; i++) {
    if (!(ph[i] === ph[i])) continue;
    if (last < 0) for (let k = 0; k < i; k++) ph[k] = ph[i];
    else { while (ph[i] - ph[last] > Math.PI) ph[i] -= TAU; while (ph[i] - ph[last] < -Math.PI) ph[i] += TAU; for (let k = last + 1; k < i; k++) ph[k] = ph[last] + (ph[i] - ph[last]) * (k - last) / (i - last); }
    last = i;
  }
  for (let i = 0; i < n; i++) { const f = i > last ? (last < 0 ? 0 : ph[last]) : ph[i]; out.push(N[i].clone().multiplyScalar(Math.cos(f)).addScaledVector(b.crossVectors(T[i], N[i]), Math.sin(f))); }
  return out;
}
// the stretch s0..s1 of a dense path's trunk, r (s) => its radius: {cart, chitin}
export function trunk(D, backs, s0, s1, r) {
  const curve = new THREE.CatmullRomCurve3(Array.from({ length: D.n }, (_, i) => new THREE.Vector3(D.pts[i * 3], D.pts[i * 3 + 1], D.pts[i * 3 + 2])), false, 'centripetal');
  const P = new THREE.Vector3(), Q = new THREE.Vector3(), T = new THREE.Vector3(), N = new THREE.Vector3(), B = new THREE.Vector3();
  const frame = (s) => {
    let i = 0; while (i < D.n - 2 && D.cum[i + 1] < s) i++;
    const f = c01((s - D.cum[i]) / Math.max(1e-6, D.cum[i + 1] - D.cum[i])), u = (i + f) / (D.n - 1), e = 0.12 / D.n;
    curve.getPoint(Math.max(0, u - e), Q); curve.getPoint(Math.min(1, u + e), T); T.sub(Q).normalize(); curve.getPoint(u, P);
    N.copy(backs[i]).multiplyScalar(1 - f).addScaledVector(backs[i + 1], f); N.addScaledVector(T, -N.dot(T)).normalize(); B.crossVectors(T, N);
  };
  const grid = (rows, cols, rad, sg) => {
    const pos = [], uv = [], aT = [], idx = [], nc = cols.length, one = [];
    rows.forEach((w, i) => {
      frame(w[0]);
      const R = r(w[0]);
      cols.forEach((a, j) => { const q = R * rad(a, w, i), c = Math.cos(a) * q, d = Math.sin(a) * q; pos.push(P.x + N.x * c + B.x * d, P.y + N.y * c + B.y * d, P.z + N.z * c + B.z * d); uv.push((a + Math.PI) * R, w[0]); aT.push(w[0]); one.push(1); });
      if (i && !w[2]) for (let j = 0; j + 1 < nc; j++) { const k = i * nc + j, l = k - nc; if (sg > 0) idx.push(l, l + 1, k, k, l + 1, k + 1); else idx.push(l, k, l + 1, k, k + 1, l + 1); }
    });
    const g = new THREE.BufferGeometry(), at = (n, a, k) => g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(a), k));
    at('position', pos, 3); at('uv', uv, 2); g.setIndex(idx); g.computeVertexNormals();
    at('aT', aT, 1); at('aW', one, 1); at('aK', new Array(aT.length).fill(0), 1); at('aR', new Array(aT.length).fill(0), 1);
    return g;
  };
  // the rings: a groove, a shoulder, the crown, a shoulder - the bands of muscle where they are open
  const rows = [[s0, ringAt(s0)]];
  for (let k = Math.floor(s0 / RING); k * RING < s1; k++) for (const f of [0, 0.22, 0.5, 0.78]) { const s = (k + f) * RING; if (s > s0 + 0.02 && s < s1 - 0.02) rows.push([s, ringAt(s)]); }
  rows.push([s1, ringAt(s1)]);
  const cart = grid(rows, TRUNK_A, (a, w) => {
    const m = Math.abs(a);
    if (m < OPEN - 1e-6) { const cord = Math.round(m / (OPEN / 3)) % 2 === 0; return 0.95 + (cord ? 0.075 + 0.02 * Math.sin(w[0] * 1.7 + a * 5) : -0.03); }
    return 0.92 + (m < OPEN + 1e-6 ? 0.03 : 0.12 * w[1]);
  }, 1);
  // the belly: each scute rising from under the one before it to a lip
  const br = [];
  for (let k = Math.ceil(s0 / SCUTE - 0.5); k * SCUTE < s1; k++) { const s = Math.max(s0, k * SCUTE), e = Math.min(s1, (k + 1) * SCUTE); if (e - s < 0.1) continue; br.push([s, 0, 1], [s + (e - s) * 0.5, 0.6, 0], [s + (e - s) * 0.92, 1, 0], [e, 0.8, 0], [e, 0, 0]); }
  const chitin = br.length ? grid(br, BELLY_A, (a, w) => { const e = Math.abs(a - Math.PI) / BELLY; return e > 0.95 ? 0.9 : 1.045 + 0.085 * w[1] * (e > 0.8 ? 0.75 : 1) + (e < 0.01 ? 0.05 * (0.3 + 0.7 * w[1]) : 0); }, 1) : null;
  return { cart, chitin };
}
// a vertebral collar round it at s: a band with a lip at each edge, a row of blunt bosses standing out of its middle
export function trunkCollar(D, backs, s, r) {
  const n = 40, pos = [], idx = [], uv = [], T = new THREE.Vector3(), P = new THREE.Vector3(), N = new THREE.Vector3(), B = new THREE.Vector3(), R = r * 1.03;
  pathAt(D, Math.max(0, s - 0.35), P); pathAt(D, Math.min(D.len, s + 0.35), T); T.sub(P).normalize(); pathAt(D, s, P);
  let i = 0; while (i < D.n - 2 && D.cum[i + 1] < s) i++;
  N.copy(backs[i]).addScaledVector(T, -backs[i].dot(T)).normalize(); B.crossVectors(T, N);
  const row = [[-0.17, 0], [-0.17, 0.085], [-0.12, 0.1], [-0.07, 0.05], [0, 0.07], [0.07, 0.05], [0.12, 0.1], [0.17, 0.085], [0.17, 0]];
  row.forEach(([d, h], k) => { for (let j = 0; j <= n; j++) { const a = j / n * TAU, b = k > 2 && k < 6 ? Math.pow(Math.max(0, Math.cos(a * 10)), 0.6) * (k === 4 ? 0.13 : 0.05) : 0, q = R + h + b, c = Math.cos(a) * q, e = Math.sin(a) * q;
    pos.push(P.x + N.x * c + B.x * e + T.x * d, P.y + N.y * c + B.y * e + T.y * d, P.z + N.z * c + B.z * e + T.z * d); uv.push(a * R, d);
    if (k && j < n) { const x = k * (n + 1) + j, l = x - n - 1; idx.push(l, l + 1, x, x, l + 1, x + 1); } } });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2)); g.setIndex(idx); g.computeVertexNormals();
  return fixAttr(g);
}
const ringAt = (s) => { const f = s / RING - Math.floor(s / RING); return f < 0.22 ? f / 0.22 * 0.86 : f < 0.5 ? 0.86 + (f - 0.22) / 0.28 * 0.14 : f < 0.78 ? 1 - (f - 0.5) / 0.28 * 0.14 : (1 - f) / 0.22 * 0.86; };

// ------------------------------------------------------------------------------------------------- one hive's network
""")

# ---- a trachea's stretches drawn by it; what an earlier trachea already draws is left out
sub("""      const run = { id: r.id, type: r.type, k: Math.max(0, CONDUIT_TYPES.indexOf(r.type)), D, root, r: rad, rads: tr ? [] : null, pieces: deckPieces(P, D) };
""", """      const run = { id: r.id, type: r.type, k: Math.max(0, CONDUIT_TYPES.indexOf(r.type)), D, root, r: rad, rads: tr ? [] : null, pieces: deckPieces(P, D) };
      if (tr) { run.backs = backsOf(D); run.show = this._apart(run); }
""")
sub("""  // a line shaft's straight stretches: each a bone rod knuckled every 0.8 m that turns about its own axis (one mesh each)
""", """  // the metres of a trachea no earlier one draws already (its ends run on inside the vessel they join): [from, to]
  _apart(run) {
    const D = run.D, o = this.runs.filter((q) => q.type === 'trachea'), n = D.n;
    const inside = (i) => o.some((q) => { for (let k = 0; k < q.D.n; k++) { const x = q.D.pts[k * 3] - D.pts[i * 3], y = q.D.pts[k * 3 + 1] - D.pts[i * 3 + 1], z = q.D.pts[k * 3 + 2] - D.pts[i * 3 + 2]; if (x * x + y * y + z * z < 0.3) return true; } return false; });
    let a = 0, b = n - 1;
    while (a < b && inside(a)) a++;
    while (b > a && inside(b)) b--;
    return [a ? D.cum[a - 1] : 0, b < n - 1 ? D.cum[b + 1] : D.len];
  }
  // a stretch of the trachea: its trunk, and a vertebral collar every six rings
  *_trunk(run, pc, rS, prev) {
    const A = this.acc[pc.deck < 0 ? 0 : pc.deck], s0 = Math.max(pc.s0, run.show[0]), s1 = Math.min(pc.s1, run.show[1]);
    if (s1 - s0 < 0.1) return;
    const r = (s) => (prev > 0 ? prev + (rS - prev) * sstep(0, 1.5, s - pc.s0) : rS), g = trunk(run.D, run.backs, s0, s1, r);
    A.cart.push(g.cart); if (g.chitin) A.chitin.push(g.chitin);
    yield;
    const every = RING * 6;
    for (let k = Math.ceil((s0 - RING / 2) / every); k * every + RING / 2 < s1; k++) {
      const s = k * every + RING / 2;
      A.chitin.push(trunkCollar(run.D, run.backs, s, r(s)));
      yield;
    }
  }

  // a line shaft's straight stretches: each a bone rod knuckled every 0.8 m that turns about its own axis (one mesh each)
""")
sub("""          yield* this._piece(run, subs[i], T, i > 0, rS, prev);
""", """          if (tr) yield* this._trunk(run, subs[i], rS, prev); else yield* this._piece(run, subs[i], T, i > 0, rS, prev);
""")
# ---- a knot's size: a thin run's own where it joins the trachea; two tracheas grow into each other without one
sub("""        if (!knots.some((k) => Math.hypot(k[0] - p[0], k[1] - p[1], k[2] - p[2]) < 1.0)) {
""", """        const big = meet.type === 'trachea';
        if (!(big && run.type === 'trachea') && !knots.some((k) => Math.hypot(k[0] - p[0], k[1] - p[1], k[2] - p[2]) < 1.0)) {
""")
sub("""boneKnot(p, Math.max(rEnd, mr) * 1.7, { seed: knots.length * 13, q: 0.5 })""", """boneKnot(p, big ? rEnd * 2.4 : Math.max(rEnd, mr) * 1.7, { seed: knots.length * 13, q: 0.5 })""")
open(p, "w", encoding="utf-8").write(s)
print("trunk written")
