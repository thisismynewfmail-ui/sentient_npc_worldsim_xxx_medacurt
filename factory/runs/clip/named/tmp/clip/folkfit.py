p='web/js/hollow/devices.js'; s=open(p).read()
i=s.index("// What a fitted part closes on: the box, in one of her joints' own frame"); j=s.index("// the half width of a rounded square (uBand's")
s=s[:i]+r'''// Her faces, for whatever closes on her or bears her. A person of folk/ is one skinned mesh (its bones: her joints, her hands
// and toes, the links her hair and her sashes hang by); the bodies person.js builds are meshes of boxes, one to a joint, with
// hinged pieces. Both read alike here: corners (rest: where they stand with the joints unturned, in the frame of the joint they
// belong to; at: the same in their own bones' frames, two bones a corner at most), faces of four of them (a triangle: its last
// corner twice), and for each face the joint it hangs on and whether it hangs loose there (a braid, a sash: hung).
// Worked out once a body, never in a steady frame
const FACE_JOINTS = new Set(['head', 'chest', 'spine', 'hips', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'hipL', 'hipR', 'kneeL', 'kneeR', 'ankleL', 'ankleR']);
const FACES = new WeakMap();
// what tells one body from the next (a change of clothes or of hair makes a new one)
const bodyOf = (m) => m.body || (m.meshes && m.meshes.head) || m;
function facesOf(m) {
  const key = bodyOf(m), had = FACES.get(key);
  if (had) return had;
  const nodes = [], rest = [], at = [], who = [], share = [], face = [], of = Object.create(null);
  const out = { nodes, of };                                                // (of: joint -> [the faces rigid on it, those hung there])
  const put = (joint, hung, a, b, c, d) => { const l = of[joint] || (of[joint] = [[], []]); l[hung ? 1 : 0].push(face.length / 4); face.push(a, b, c, d); };
  const sk = m.body && m.body.isSkinnedMesh ? m.skeleton || m.body.skeleton : null;
  if (sk) {
    const g = m.body.geometry.attributes, p = g.position, si = g.skinIndex, sw = g.skinWeight, ix = m.body.geometry.index.array, inv = sk.boneInverses.map((q) => q.elements);
    const isB = new Set(sk.bones), own = sk.bones.map((b) => { let q = b, loose = false; while (q && isB.has(q) && !FACE_JOINTS.has(q.name)) { loose = loose || !(m.j && m.j[q.name] === q); q = q.parent; } return [q && isB.has(q) ? q.name : 'hips', loose]; });
    const base = new Map(sk.bones.map((b, i) => [b.name, inv[i]]));
    sk.bones.forEach((b, i) => nodes.push({ o: b, inv: inv[i] }));
    const seen = new Map(), corner = (v) => {                               // (corners that lie together and follow the same bones are one)
      const w = [0, 1, 2, 3].map((k) => [sw.array[v * 4 + k], si.array[v * 4 + k]]).sort((a, b) => b[0] - a[0]), x = p.array[v * 3], y = p.array[v * 3 + 1], z = p.array[v * 3 + 2], t = w[0][0] + w[1][0] || 1, k = w[0][0] / t;
      const id = Math.round(x * 500) + ',' + Math.round(y * 500) + ',' + Math.round(z * 500) + ',' + w[0][1] + ',' + (k > 0.98 ? -1 : w[1][1]) + ',' + Math.round(k * 50);
      let n = seen.get(id);
      if (n === undefined) { n = share.length; seen.set(id, n); rest.push(x, y, z); at.push(x, y, z); who.push(w[0][1], k > 0.98 ? w[0][1] : w[1][1]); share.push(k > 0.98 ? 1 : k); }
      return n;
    };
    for (let i = 0; i + 2 < ix.length; i += 3) {
      const a = corner(ix[i]), b = corner(ix[i + 1]), c = corner(ix[i + 2]), quad = i + 5 < ix.length && ix[i + 3] === ix[i] && ix[i + 4] === ix[i + 2];   // (mesh.js writes a flat piece as two triangles about its first corner)
      const n = [a, b, c].map((v) => who[v * 2]), [joint, loose] = own[n[0] === n[1] || n[0] === n[2] ? n[0] : n[1]];
      put(joint, loose, a, b, c, quad ? corner(ix[i + 5]) : c);
      if (quad) i += 3;
    }
    out.base = (joint) => { const e = base.get(joint); return e ? [e[12], e[13], e[14]] : [0, 0, 0]; };
  } else {
    const take = (mesh, joint, hung, ox, oy, oz) => {
      const p = mesh.geometry && mesh.geometry.attributes.position; if (!p) return;
      const n = nodes.push({ o: mesh, inv: null }) - 1;
      for (let i = 0; i + 3 < p.count; i += 4) {                            // (person.js builds of boxes: four corners a face, in turn)
        const v = share.length;
        for (let k = i; k < i + 4; k++) { at.push(p.getX(k), p.getY(k), p.getZ(k)); rest.push(p.getX(k) + ox, p.getY(k) + oy, p.getZ(k) + oz); who.push(n, n); share.push(1); }
        put(joint, hung, v, v + 1, v + 2, v + 3);
      }
    };
    for (const joint in m.meshes || {}) { if (m.meshes[joint]) take(m.meshes[joint], joint, false, 0, 0, 0); }
    for (const joint in m.j) for (const c of m.j[joint].children || []) if (c.name.startsWith('hinge_')) for (const h of c.children) if (h.isMesh) take(h, joint, true, c.position.x, c.position.y, c.position.z);
    out.base = () => [0, 0, 0];
  }
  out.rest = Float32Array.from(rest); out.at = Float32Array.from(at); out.who = Uint16Array.from(who); out.share = Float32Array.from(share); out.face = Uint32Array.from(face);
  FACES.set(key, out);
  return out;
}
// What a fitted part closes on: the box, in one of her joints' own frame (skin pixels), of every face that hangs rigidly on it
// - the limb, the clothes drawn over it, what she wears there; what hangs loose (a braid, a curtain of hair) with a little to
// spare for its sway - and passes through the box y0..y1 (and o.x0..o.x1, o.z0..o.z1; o.hung: true the loose pieces alone,
// false none of them). So a cuff closes on a slim wrist and on a wide sleeve alike, and a plate lies on hair and never in it
const GIRTH = { x0: 0, x1: 0, y0: 0, y1: 0, z0: 0, z1: 0, n: 0 };
function girthOf(m, joint, y0, y1, o = G0) {
  const G = GIRTH, rx0 = fin(o.x0, -1e3), rx1 = fin(o.x1, 1e3), rz0 = fin(o.z0, -1e3), rz1 = fin(o.z1, 1e3), F = facesOf(m), l = F.of[joint], [ox, oy, oz] = F.base(joint), R = F.rest;
  G.x0 = G.y0 = G.z0 = 1e3; G.x1 = G.y1 = G.z1 = -1e3; G.n = 0;
  if (l) for (let h = 0; h < 2; h++) {
    if (h ? o.hung === false : o.hung === true) continue;
    const sway = h ? 0.3 : 0;
    for (const f of l[h]) {
      let ax = 1e3, bx = -1e3, ay = 1e3, by = -1e3, az = 1e3, bz = -1e3;
      for (let k = f * 4; k < f * 4 + 4; k++) {
        const v = F.face[k] * 3, x = R[v] + ox, y = R[v + 1] + oy, z = R[v + 2] + oz;
        ax = Math.min(ax, x - sway); bx = Math.max(bx, x + sway); ay = Math.min(ay, y); by = Math.max(by, y); az = Math.min(az, z - sway); bz = Math.max(bz, z + sway);
      }
      if (bx <= rx0 || ax >= rx1 || by <= y0 || ay >= y1 || bz <= rz0 || az >= rz1) continue;
      G.x0 = Math.min(G.x0, ax); G.x1 = Math.max(G.x1, bx); G.y0 = Math.min(G.y0, ay); G.y1 = Math.max(G.y1, by);
      G.z0 = Math.min(G.z0, az); G.z1 = Math.max(G.z1, bz); G.n++;
    }
  }
  return G;
}
'''+s[j:]
i=s.index("// Her outline from below, for what bears her"); j=s.index("// a slab across x of half width hw, its section `loop`")
s=s[:i]+r'''// Her outline from below, for what bears her (a pod's bows, a cradle's bed): her faces (facesOf) and her skirts' walls. add:
// once a body; pose: once a frame, their corners in the device's frame - or, with `to` (a world-to-frame matrix), in that of a
// part that moves. Then `cut` gives the corners of her outline in a thin slab across the device, `probe` the lowest of her over
// single points, `field` over a level grid. Numbers in and out through typed arrays: after add nothing is made
class Outline {
  constructor() {
    this.F = null; this.faces = new Uint32Array(0); this.n = 0; this.verts = new Uint32Array(0); this.nv = 0; this.to = null; this.skirts = [];
    this.V = new Float64Array(0); this.M = new Float64Array(0); this.used = new Uint8Array(0);
    this.C = new Float64Array(12); this.I = new Float64Array(3);           // (a face's corners; cut's slab: its axis - 0 or 2 -, its middle, its half breadth)
    this.X = new Float64Array(6000); this.Y = new Float64Array(6000);      // (cut's corners: along the slab, up)
    this.Px = new Float64Array(32); this.Pz = new Float64Array(32); this.Py = new Float64Array(32);   // (probe's points, its answers)
  }
  // the faces of these joints of hers, what hangs loose from them with them; and her skirts, if they are wanted
  add(m, joints, skirts = false) {
    const F = this.F = facesOf(m), list = [], seen = new Set();
    for (const j of joints) if (F.of[j]) for (const l of F.of[j]) for (const f of l) list.push(f);
    this.n = list.length; this.faces = Uint32Array.from(list);
    for (const f of list) for (let k = 0; k < 4; k++) seen.add(F.face[f * 4 + k]);
    this.verts = Uint32Array.from(seen); this.nv = seen.size;
    this.V = new Float64Array((F.share.length) * 3); this.M = new Float64Array((F.nodes.length + 1) * 12); this.used = new Uint8Array(F.nodes.length);
    for (const v of seen) { this.used[F.who[v * 2]] = 1; this.used[F.who[v * 2 + 1]] = 1; }
    this.skirts.length = 0;
    if (skirts) for (const q of m.skirts || []) this.skirts.push(q);
  }
  // the columns of a mesh's or a bone's matrix in the device's frame (or `to`'s), its rows' ends its origin there: row k of M
  frameOf(dev, e, k) {
    const M = this.M, o = k * 12;
    if (this.to) {
      const T = this.to.elements;
      for (let r = 0; r < 3; r++) {
        for (let d = 0; d < 3; d++) M[o + r * 4 + d] = T[r] * e[d * 4] + T[r + 4] * e[d * 4 + 1] + T[r + 8] * e[d * 4 + 2];
        M[o + r * 4 + 3] = T[r] * e[12] + T[r + 4] * e[13] + T[r + 8] * e[14] + T[r + 12];
      }
      return;
    }
    const c = dev.cos, s = dev.sin, x = e[12] - dev.ox, z = e[14] - dev.oz;
    for (let d = 0; d < 3; d++) { const a = d * 4; M[o + d] = e[a] * c - e[a + 2] * s; M[o + 4 + d] = e[a + 1]; M[o + 8 + d] = e[a] * s + e[a + 2] * c; }
    M[o + 3] = x * c - z * s; M[o + 7] = e[13] - dev.oy; M[o + 11] = x * s + z * c;
  }
  pose(dev) {
    const F = this.F, M = this.M, V = this.V, A = F.at, W = F.who, S = F.share;
    this.dev = dev;
    for (let k = 0; k < F.nodes.length; k++) {
      if (!this.used[k]) continue;
      this.frameOf(dev, F.nodes[k].o.matrixWorld.elements, k);
      const q = F.nodes[k].inv;
      if (q) for (let r = 0, o = k * 12; r < 3; r++, o += 4) M[o + 3] += M[o] * q[12] + M[o + 1] * q[13] + M[o + 2] * q[14];   // (a bone's inverse is a shift alone)
    }
    for (let i = 0; i < this.nv; i++) {
      const v = this.verts[i], a = v * 3, x = A[a], y = A[a + 1], z = A[a + 2], w = S[v], o = W[v * 2] * 12;
      let X = M[o] * x + M[o + 1] * y + M[o + 2] * z + M[o + 3], Y = M[o + 4] * x + M[o + 5] * y + M[o + 6] * z + M[o + 7], Z = M[o + 8] * x + M[o + 9] * y + M[o + 10] * z + M[o + 11];
      if (w < 1) {
        const p = W[v * 2 + 1] * 12, u = 1 - w;
        X = X * w + u * (M[p] * x + M[p + 1] * y + M[p + 2] * z + M[p + 3]); Y = Y * w + u * (M[p + 4] * x + M[p + 5] * y + M[p + 6] * z + M[p + 7]); Z = Z * w + u * (M[p + 8] * x + M[p + 9] * y + M[p + 10] * z + M[p + 11]);
      }
      V[a] = X; V[a + 1] = Y; V[a + 2] = Z;
    }
  }
  // corner k of face i into C
  faceAt(i) { const C = this.C, V = this.V, f = this.faces[i] * 4, q = this.F.face; for (let k = 0; k < 4; k++) { const v = q[f + k] * 3; C[k * 3] = V[v]; C[k * 3 + 1] = V[v + 1]; C[k * 3 + 2] = V[v + 2]; } }
  // a skirt's walls (its rings follow her legs): each four corners of its mesh as they are now
  skirtAt(p, k) { const C = this.C, M = this.M, o = this.F.nodes.length * 12; for (let n = 0; n < 4; n++) for (let d = 0; d < 3; d++) C[n * 3 + d] = M[o + d * 4] * p[k + n * 3] + M[o + d * 4 + 1] * p[k + n * 3 + 1] + M[o + d * 4 + 2] * p[k + n * 3 + 2] + M[o + d * 4 + 3]; }
  // the edge from corner a to corner b of C, as far as it runs within the slab: its two ends there into X and Y from place c
  edge(a, b, c, ax, lo, hi) {
    const C = this.C, za = C[a + ax], zb = C[b + ax];
    if ((za < lo && zb < lo) || (za > hi && zb > hi) || c + 2 > this.X.length) return c;
    const al = 2 - ax, dz = zb - za, t0 = Math.abs(dz) < 1e-9 ? 0 : cl((lo - za) / dz, 0, 1), t1 = Math.abs(dz) < 1e-9 ? 1 : cl((hi - za) / dz, 0, 1);
    this.X[c] = C[a + al] + (C[b + al] - C[a + al]) * t0; this.Y[c] = C[a + 1] + (C[b + 1] - C[a + 1]) * t0;
    this.X[c + 1] = C[a + al] + (C[b + al] - C[a + al]) * t1; this.Y[c + 1] = C[a + 1] + (C[b + 1] - C[a + 1]) * t1;
    return c + 2;
  }
  cut() {
    const I = this.I, ax = I[0] | 0, lo = I[1] - I[2], hi = I[1] + I[2], C = this.C;
    let c = 0;
    for (let i = 0; i < this.n; i++) {
      this.faceAt(i);
      const a = C[ax], b = C[ax + 3], d = C[ax + 6], e = C[ax + 9];
      if ((a < lo && b < lo && d < lo && e < lo) || (a > hi && b > hi && d > hi && e > hi)) continue;
      c = this.edge(0, 3, c, ax, lo, hi); c = this.edge(3, 6, c, ax, lo, hi); c = this.edge(6, 9, c, ax, lo, hi); c = this.edge(9, 0, c, ax, lo, hi);
    }
    for (let i = 0; i < this.skirts.length; i++) {
      const g = this.skirts[i].mesh, p = g.geometry.attributes.position.array;
      this.frameOf(this.dev, g.matrixWorld.elements, this.F.nodes.length);
      for (let k = 0; k + 11 < p.length; k += 12) { this.skirtAt(p, k); c = this.edge(0, 3, c, ax, lo, hi); c = this.edge(3, 6, c, ax, lo, hi); c = this.edge(6, 9, c, ax, lo, hi); c = this.edge(9, 0, c, ax, lo, hi); }
    }
    return c;
  }
  // the lowest of her faces over each of the first n points (Px, Pz), into Py (Infinity: nothing)
  probe(n) {
    const C = this.C, X = this.Px, Z = this.Pz, Y = this.Py;
    for (let k = 0; k < n; k++) Y[k] = Infinity;
    for (let i = 0; i < this.n; i++) {
      this.faceAt(i);
      const x0 = Math.min(C[0], C[3], C[6], C[9]), x1 = Math.max(C[0], C[3], C[6], C[9]), z0 = Math.min(C[2], C[5], C[8], C[11]), z1 = Math.max(C[2], C[5], C[8], C[11]);
      for (let k = 0; k < n; k++) {
        const x = X[k], z = Z[k];
        if (x < x0 || x > x1 || z < z0 || z > z1) continue;
        for (let t = 3; t < 9; t += 3) {                                    // (its two triangles about its first corner)
          const ax = C[t] - C[0], az = C[t + 2] - C[2], bx = C[t + 3] - C[0], bz = C[t + 5] - C[2], det = ax * bz - bx * az;
          if (Math.abs(det) < 1e-10) continue;
          const u = ((x - C[0]) * bz - bx * (z - C[2])) / det, w = (ax * (z - C[2]) - (x - C[0]) * az) / det;
          if (u < -1e-6 || w < -1e-6 || u + w > 1.000001) continue;
          const y = C[1] + (C[t + 1] - C[1]) * u + (C[t + 4] - C[1]) * w;
          if (y < Y[k]) Y[k] = y;
        }
      }
    }
  }
  // the lowest of her over every point of a level grid (G: {x0, z0, h, nx, nz, y: Float32Array nx x nz, row by row along x}):
  // her faces and her skirts' walls, sampled as close as the grid. What nothing of her covers is 9
  field(G) {
    G.y.fill(9);
    for (let i = 0; i < this.n; i++) { this.faceAt(i); this.spread(G); }
    for (let i = 0; i < this.skirts.length; i++) {
      const g = this.skirts[i].mesh, p = g.geometry.attributes.position.array;
      this.frameOf(this.dev, g.matrixWorld.elements, this.F.nodes.length);
      for (let k = 0; k + 11 < p.length; k += 12) { this.skirtAt(p, k); this.spread(G); }
    }
  }
  spread(G) {
    const C = this.C, y = G.y, h = G.h;
    const nu = Math.min(60, Math.ceil(Math.max(Math.abs(C[3] - C[0]), Math.abs(C[5] - C[2]), Math.abs(C[6] - C[9]), Math.abs(C[8] - C[11])) / h) || 1);
    const nv = Math.min(60, Math.ceil(Math.max(Math.abs(C[9] - C[0]), Math.abs(C[11] - C[2]), Math.abs(C[6] - C[3]), Math.abs(C[8] - C[5])) / h) || 1);
    for (let a = 0; a <= nu; a++) for (let c = 0; c <= nv; c++) {
      const s = a / nu, t = c / nv, w0 = (1 - s) * (1 - t), w1 = s * (1 - t), w2 = s * t, w3 = (1 - s) * t;
      const u = Math.round((w0 * C[0] + w1 * C[3] + w2 * C[6] + w3 * C[9] - G.x0) / h), v = Math.round((w0 * C[2] + w1 * C[5] + w2 * C[8] + w3 * C[11] - G.z0) / h);
      if (u < 0 || v < 0 || u >= G.nx || v >= G.nz) continue;
      const yy = w0 * C[1] + w1 * C[4] + w2 * C[7] + w3 * C[10], at = u * G.nz + v;
      if (yy < y[at]) y[at] = yy;
    }
  }
}
'''+s[j:]
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("if (v.fitM !== m.meshes.head) { v.fitM = m.meshes.head; L.clear(); L.add(m, 'spine'); L.add(m, 'chest'); L.add(m, 'head'); }","if (v.fitM !== bodyOf(m)) { v.fitM = bodyOf(m); L.add(m, POD_BORNE); }")
r("if (m && v.fitM !== m.meshes.head) { v.fitM = m.meshes.head; const L = v.low; L.clear(); for (const k in m.j) L.add(m, k); for (const q of m.skirts) L.skirts.push(q); v.pressN = 0; }","if (m && v.fitM !== bodyOf(m)) { v.fitM = bodyOf(m); v.low.add(m, FACE_JOINTS, true); v.pressN = 0; }")
s=s.replace("v.fitM !== m.meshes.head) { v.fitM = m.meshes.head;","v.fitM !== bodyOf(m)) { v.fitM = bodyOf(m);")
r("v.low = new Outline(64); v.fitM","v.low = new Outline(); v.fitM"); r("v.low = new Outline(160, 40);","v.low = new Outline();")
r("KIND.berth = {","const POD_BORNE = ['spine', 'chest', 'head'];                           // what of her the bows bear\nKIND.berth = {")
open(p,'w').write(s)
