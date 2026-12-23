p='web/js/hollow/conduits.js'
t=open(p,encoding='utf-8').read()
def cut(a,b,new):
    global t
    assert t.count(a)==1,(t.count(a),a[:80])
    i=t.index(a); j=t.index(b,i)
    t=t[:i]+new+t[j:]
def sub(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80])
    t=t.replace(a,b)
sub("""const SW_T = 0.65; ""","""// How far the wall gives is worked out along a trip a place every SW_GRID m, a little ahead of the car, and never changes by
// more than SW_GIVE m a metre: it opens before a bend and closes after it, never at once (_giving)
const SW_GRID = 0.05, SW_GIVE = 0.25, SW_LOOK = (SW_MAX - SW_R) / SW_GIVE;
const SW_TURN = 0.9;                // two tubes meeting at a sharper corner than this (a cosine) hold no car between them
const SW_T = 0.65; """)
sub("""    c.rows = null; c.grips = null; c.r = 0;
    try {
      c.rows = swallowRows(net, path, was);
""","""    c.rows = null; c.grips = null; c.give = null; c.r = 0;
    try {
      c.rows = swallowRows(net, path, was);
      if (c.rows) c.give = new Float32Array(Math.ceil((c.rows.hi - c.rows.lo) / SW_GRID) + 2).fill(NaN);    // (_giving's places, not worked out yet)
""")
sub("this._swS = new Float64Array(SW_ROWS); this._dt","this._swS = new Float64Array(SW_ROWS); this._at = new Float64Array(1); this._pose = new Float64Array(13); this._ri = new Int32Array(2); this._dt")
cut("  // One capsule's frame: its car in the tube","    // each ring's radius, kept for its neighbours' slopes","""  // Where a capsule's car stands with its middle _at[0] metres along its trip (one size, stiff, straight): _pose - its
  // middle, its axis, its across, the other across, 1 if it can stand there - and _ri, the first and the last of the
  // tube's rings (swallowRows) its swell reaches: both inside the wall. (Its place handed over in an array: a number
  // handed to a call is made on the heap)
  _carAt(c) {
    const R = c.rows, a = R.a, last = R.n - 1, K = ROW_N, Q = this._pose, s = this._at[0];
    Q[12] = 0;
    let i = c.r;
    while (i > 0 && a[i * K] > s) i--;
    while (i < last - 1 && a[i * K + K] <= s) i++;
    c.r = i;
    // the car between the tube's middle there and the chord across its own length (0.8 m either way): it turns as a stiff
    // car must on a bend, never at once
    let b = i, f = i;
    while (b > 0 && a[b * K] > s - 0.8) b--;
    while (f < last - 1 && a[f * K + K] <= s + 0.8) f++;
    let o = i * K, u = Math.max(0, Math.min(1, (s - a[o]) / Math.max(1e-6, a[o + K] - a[o])));
    const mx = a[o + 1] + (a[o + K + 1] - a[o + 1]) * u, my = a[o + 2] + (a[o + K + 2] - a[o + 2]) * u, mz = a[o + 3] + (a[o + K + 3] - a[o + 3]) * u;
    const Nx = a[o + 4], Ny = a[o + 5], Nz = a[o + 6];
    let ax = a[o + 7], ay = a[o + 8], az = a[o + 9];
    o = b * K; u = Math.max(0, Math.min(1, (s - 0.8 - a[o]) / Math.max(1e-6, a[o + K] - a[o])));
    const bx = a[o + 1] + (a[o + K + 1] - a[o + 1]) * u, by = a[o + 2] + (a[o + K + 2] - a[o + 2]) * u, bz = a[o + 3] + (a[o + K + 3] - a[o + 3]) * u;
    o = f * K; u = Math.max(0, Math.min(1, (s + 0.8 - a[o]) / Math.max(1e-6, a[o + K] - a[o])));
    const fx = a[o + 1] + (a[o + K + 1] - a[o + 1]) * u, fy = a[o + 2] + (a[o + K + 2] - a[o + 2]) * u, fz = a[o + 3] + (a[o + K + 3] - a[o + 3]) * u;
    let l = Math.sqrt((fx - bx) * (fx - bx) + (fy - by) * (fy - by) + (fz - bz) * (fz - bz));
    if (l > 0.2) { ax = (fx - bx) / l; ay = (fy - by) / l; az = (fz - bz) / l; }
    let i0 = i, i1 = i + 1;
    while (i0 > 0 && a[i0 * K] > s - SW_END) i0--;
    while (i1 < last && a[i1 * K] < s + SW_END) i1++;
    if (i1 - i0 >= SW_ROWS) { i0 = Math.max(i0, i - (SW_ROWS >> 1)); i1 = Math.min(i1, i0 + SW_ROWS - 1); }
    this._ri[0] = i0; this._ri[1] = i1;
    // the car's across (the tube's, carried along it: no roll) and the other
    const k = Nx * ax + Ny * ay + Nz * az, Xx = Nx - ax * k, Xy = Ny - ay * k, Xz = Nz - az * k;
    l = Math.sqrt(Xx * Xx + Xy * Xy + Xz * Xz);
    if (!(l > 1e-3)) return;
    Q[0] = mx / 2 + (bx + fx) / 4; Q[1] = my / 2 + (by + fy) / 4; Q[2] = mz / 2 + (bz + fz) / 4;
    Q[3] = ax; Q[4] = ay; Q[5] = az; Q[6] = Xx / l; Q[7] = Xy / l; Q[8] = Xz / l;
    Q[9] = (ay * Xz - az * Xy) / l; Q[10] = (az * Xx - ax * Xz) / l; Q[11] = (ax * Xy - ay * Xx) / l; Q[12] = 1;
  }
  // How far the wall must stand out to hold the car at one place of its trip (c.give[k], k SW_GRID m from the rings' first;
  // -1 where it cannot hold it whole): at 12 points of each of the car's own rings, how far the point lies from the tube's
  // middle in the tube's ring it stands in - on a bend, or where two runs meet, the stiff car's ends and shoulders lie off
  // it - and in the ring next to that one
  _giving(c, k) {
    const R = c.rows, a = R.a, K = ROW_N, Q = this._pose, CR = this.capMesh.rings, s = this._at[0] = R.lo + k * SW_GRID;
    this._carAt(c);
    const i0 = this._ri[0], i1 = this._ri[1];
    c.give[k] = -1;
    if (Q[12] !== 1) return;
    for (let j = i0; j < i1; j++) {                                // (a corner within the car's own length)
      const p = j * K, q = p + K;
      if (R.leg[j] !== R.leg[j + 1] && a[q] > s - 1.2 && a[p] < s + 1.2 && a[p + 7] * a[q + 7] + a[p + 8] * a[q + 8] + a[p + 9] * a[q + 9] < SW_TURN) return;
    }
    let W = SW_R;
    for (let m = 0; m < SW_SEG; m += 2) {
      const cm = SW_COS[m], sm = SW_SIN[m], dx = Q[6] * cm + Q[9] * sm, dy = Q[7] * cm + Q[10] * sm, dz = Q[8] * cm + Q[11] * sm;
      let q = i0;
      for (let c0 = 0; c0 < CR.length; c0 += 2) {
        const z = CR[c0], r = CR[c0 + 1], x = Q[0] + Q[3] * z + dx * r, y = Q[1] + Q[4] * z + dy * r, w = Q[2] + Q[5] * z + dz * r;
        let e0 = Infinity;
        for (let j = q > i0 + 3 ? q - 3 : i0; j <= i1; j++) {       // (the ring it stands in: the one whose middle is nearest)
          const p = j * K, ex = x - a[p + 1], ey = y - a[p + 2], ez = w - a[p + 3], e = ex * ex + ey * ey + ez * ez;
          if (e < e0) { e0 = e; q = j; } else if (e > e0 + 0.25) break;
        }
        const p = q * K, al = (x - a[p + 1]) * a[p + 7] + (y - a[p + 2]) * a[p + 8] + (w - a[p + 3]) * a[p + 9];
        const need = Math.sqrt(Math.max(0, e0 - al * al)) * SW_POLY + SW_FIT;
        let j = al < 0 && q > i0 ? q - 1 : q;
        for (const j2 = al > 0 && q < i1 ? q + 1 : q; j <= j2; j++) {
          const h = a[j * K + 10], v = Math.max(0, Math.min(1, (SW_END - Math.abs(a[j * K] - s)) / (SW_END - SW_FULL))), g = v * v * (3 - 2 * v) * a[j * K + 13];
          if (need > h) { if (!(g > 0.05)) return; W = Math.max(W, h + (need - h) / g); }
        }
      }
    }
    if (W <= SW_MAX) c.give[k] = W;
  }
  // One capsule's frame: its car in the tube, how far the wall gives there to hold it, and the tube's rings round it drawn
  // out that far, each where the tube has it, on the skin of its deck - full round the car, back inside the wall at both
  // ends. The car itself is drawn only while the wall holds it whole (it is inside the opaque tube either way).
  // Nothing is made; no number is handed to a call.
  _swallow(c, M) {
    const R = c.rows, a = R.a, P = c.net.P, D = this.hub && this.hub.decks, K = ROW_N, Q = this._pose, A = c.amp * c.amp * (3 - 2 * c.amp);
    // its place: along its trip, the swell's own reach from where the tube ends (a tube too short for it: its middle)
    let s = ease((this.time - c.t0) / c.dur) * c.path.len;
    if (R.hi - R.lo < 2 * SW_END) s = (R.lo + R.hi) / 2; else s = Math.max(R.lo + SW_END, Math.min(R.hi - SW_END, s));
    // the wall's giving: the most any place near needs, less the farther it is
    const V = c.give, at = (s - R.lo) / SW_GRID, k1 = Math.min(V.length - 1, Math.ceil(at + SW_LOOK / SW_GRID));
    let W = SW_R, hold = A >= 1 ? 1 : 0;
    for (let k = Math.max(0, Math.floor(at - SW_LOOK / SW_GRID)); k <= k1; k++) {
      if (V[k] !== V[k]) this._giving(c, k);
      const off = Math.abs(k - at);
      if (V[k] > 0) W = Math.max(W, V[k] - Math.max(0, off - 1) * SW_GRID * SW_GIVE); else if (off < 1) hold = 0;
    }
    this._at[0] = s;
    this._carAt(c);
    if (Q[12] !== 1) return;
    const i0 = this._ri[0], i1 = this._ri[1];
""")
sub("""    k = M.n++ * 16;
    m4[k] = Xx; m4[k + 1] = Xy; m4[k + 2] = Xz; m4[k + 3] = 0; m4[k + 4] = Yx; m4[k + 5] = Yy; m4[k + 6] = Yz; m4[k + 7] = 0;
    m4[k + 8] = ax; m4[k + 9] = ay; m4[k + 10] = az; m4[k + 11] = 0; m4[k + 12] = cx; m4[k + 13] = cy; m4[k + 14] = cz; m4[k + 15] = 1;
""","""    const k = M.n++ * 16;
    m4[k] = Q[6]; m4[k + 1] = Q[7]; m4[k + 2] = Q[8]; m4[k + 3] = 0; m4[k + 4] = Q[9]; m4[k + 5] = Q[10]; m4[k + 6] = Q[11]; m4[k + 7] = 0;
    m4[k + 8] = Q[3]; m4[k + 9] = Q[4]; m4[k + 10] = Q[5]; m4[k + 11] = 0; m4[k + 12] = Q[0]; m4[k + 13] = Q[1]; m4[k + 14] = Q[2]; m4[k + 15] = 1;
""")
open(p,'w',encoding='utf-8').write(t)

p='tests/test_hollow_decks.py'
t=open(p,encoding='utf-8').read()
cut("  // how far a point stands out of the tubes:","  // what grips the Spine's wall","""  // how far a point stands out of the tubes: from its nearest place on their lines, past the last of the wall that way
  // (looked for a little either side along the tube too: a point in the very plane of a seam has no triangle of its own).
  // all: past the knots, collars and flares round the tubes too - whatever stands there and hides it
  const cellsOf = (T) => { const M = new Map(); for (let i = 0; i < T.length; i += 9) { const k = key((T[i] + T[i + 3] + T[i + 6]) / 3, (T[i + 1] + T[i + 4] + T[i + 7]) / 3, (T[i + 2] + T[i + 5] + T[i + 8]) / 3); if (!M.has(k)) M.set(k, []); M.get(k).push(i); } return M; };
  const solid = trisOf(net.group, (o) => o.name === 'cart' || o.name === 'chitin' || o.name === 'flesh'), sCells = cellsOf(solid), cells = cellsOf(wall);
  const standsOut = (p, all) => {
    let c = [Infinity], D = null; for (const x of tubes) { const n = nearest(x.D, p); if (n[0] < c[0]) { c = n; D = x.D; } }
    const d = c[0]; if (d < 1e-3) return -0.5;                     // (on the tube's own line)
    const dx = (p[0] - c[1]) / d, dy = (p[1] - c[2]) / d, dz = (p[2] - c[3]) / d, near = [], W = all ? solid : wall, C0 = all ? sCells : cells;
    for (let i = -2; i <= 2; i += 2) for (let j = -2; j <= 2; j += 2) for (let k = -2; k <= 2; k += 2) for (const w0 of C0.get(key(c[1] + i, c[2] + j, c[3] + k)) || []) near.push(w0);
    let at = 0, bd = Infinity; for (let i = 0; i + 1 < D.n; i++) { const e = (D.pts[i * 3] + D.pts[i * 3 + 3] - 2 * c[1]) ** 2 + (D.pts[i * 3 + 1] + D.pts[i * 3 + 4] - 2 * c[2]) ** 2 + (D.pts[i * 3 + 2] + D.pts[i * 3 + 5] - 2 * c[3]) ** 2; if (e < bd) { bd = e; at = i * 3; } }
    const tx = D.pts[at + 3] - D.pts[at], ty = D.pts[at + 4] - D.pts[at + 1], tz = D.pts[at + 5] - D.pts[at + 2], tl = Math.hypot(tx, ty, tz) || 1;
    let far = 0;
    for (const e of [0, 0.03, -0.03]) for (const w0 of near) far = Math.max(far, rayTri(c[1] + tx / tl * e, c[2] + ty / tl * e, c[3] + tz / tl * e, dx, dy, dz, W, w0));
    return d - far;
  };
""")
i=t.index("const wall = trisOf(net.group"); 
sub(", cells = new Map(), key = (x, y, z) =>",", key = (x, y, z) =>")
i=t.index("  for (let i = 0; i < wall.length; i += 9) {"); j=t.index("\n",i)+1; t=t[:i]+t[j:]
sub("const d = standsOut(e); if (d > 0.02) o.out++;","const d = standsOut(e, true); if (d > 0.02) o.out++;")
open(p,'w',encoding='utf-8').write(t)
