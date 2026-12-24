import re
p='web/js/hollow/devices.js'; s=open(p).read()
parts=re.split(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> factory-next\n', s, flags=re.S)
# parts: text, ours, theirs, text...
print(len(parts))
o=parts[1::3]; t=parts[2::3]
c0=t[0].replace("""// haze under the canopy, and the lavender light under it swells with st.pulse (0 empty, 0.15 off, 0.55 a sleeper, 0.95
// deep).
""","""// haze under the canopy, and the lavender light under it swells with st.pulse (0 empty, 0.15 off, 0.55 a sleeper, 0.95
// deep). Under a broad woman, wide sleeves, a skirt, long hair the bed gives further, ribs and hide together (PressedBed).
""")
assert c0!=t[0]
c1=t[1]
a="""const cradleRib = (x, s) => {
  const zr = s < 0 ? BED_Z[0] - 0.06 : BED_Z[1] + 0.06, top = cradleBedTop(x, s < 0 ? BED_Z[0] + 0.05 : BED_Z[1] - 0.05) + 0.07;
  return [[x, -3.86, -0.25], [x, -3.86, -0.25 + (zr + 0.25) * 0.55], [x, -3.78, zr * 0.98], [x, top, zr]];
};
"""
assert a in c1
c1=c1.replace(a,"""const ease01 = (t) => { const u = cl(t, 0, 1); return u * u * (3 - 2 * u); };
// how far down there is room under the bed: a hull, deepest under her shoulders and her hair (the keel and the ribs run along
// it, cradleRib)
const bedHull = (x, z) => -3.81 - 0.19 * ease01((x + 1.24) / 0.13) * ease01((0.44 - x) / 0.6) * ease01((z + 0.9) / 0.42) * ease01((0.4 - z) / 0.17);
const underBed = (x, z) => bedHull(x, z) - 0.026;
const cradleRib = (x, s) => {
  const zr = s < 0 ? BED_Z[0] - 0.06 : BED_Z[1] + 0.06, top = cradleBedTop(x, s < 0 ? BED_Z[0] + 0.05 : BED_Z[1] - 0.05) + 0.07;
  return [[x, underBed(x, -0.25) - 0.012, -0.25]].concat([0.25, 0.5, 0.72, 0.9].map((k) => { const z = -0.25 + (zr + 0.25) * k; return [x, underBed(x, z) - 0.004, z]; }), [[x, -3.79, zr], [x, top, zr]]);
};
""")
c1=c1.replace("""// strained along either side, outside her. Each rib is bound round its two posts by a loop of tendon, so the whole bed
// slides down them and up again as she is laid on it (frame: v.pad)
""","""// strained along either side, outside her. Each rib is bound round its two posts by a loop of tendon, so it slides down them
// and up again where the bed gives (PressedBed)
""")
new=[c0,c1,t[2],o[3]+"" ,""]
new[3]="    const near = D._nearGroup(v, v.rockIn);\n    // (the bed: its own mesh near. While someone lies on it, and until it has come up again, the pressed one is drawn)\n"
out=parts[0]
for i in range(5): out+=new[i]+parts[3*i+3]
s=out
i=s.index("// The bed under a woman: the same cushion"); j=s.index("// the canopy over the head end: a cap of a sphere")
s=s[:i]+'''// The bed under a woman: wherever she lies lower than it is moulded - a broad shoulder, a sleeve's pocket, the hair that hangs
// off her as she lies on her side, a hem - its ribs bend and the hide over them sinks with them, all of it by the same depth
// at the same place, to BED_GAP under the lowest of her (Outline) and never through its hull. How deep, is worked out on a
// level grid: the least of what is wanted within BED_R steps (a face of the hide spans up to 9 cm), then smoothed over BED_B.
// It sinks with her at once and comes up again slowly. Its geometry is its device's own
const BED_GAP = 0.008, BED_UP = 0.25, BED_H = 0.03, BED_B = 2, BED_R = 4 + BED_B;   // (m; m/s; m; steps; steps)
class PressedBed {
  constructor(geo) {
    this.geometry = geo; this.pos = geo.attributes.position.setUsage(THREE.DynamicDrawUsage); this.nor = geo.attributes.normal.setUsage(THREE.DynamicDrawUsage);
    this.rest = Float32Array.from(this.pos.array); this.nor0 = Float32Array.from(this.nor.array);
    const nx = Math.round((BED_X[1] - BED_X[0]) / BED_H) + 7, nz = Math.round((BED_Z[1] - BED_Z[0]) / BED_H) + 7, n = nx * nz, G = this.G = { x0: BED_X[0] - 3 * BED_H, z0: BED_Z[0] - 3 * BED_H, h: BED_H, nx, nz, y: new Float32Array(n) };
    this.top = new Float32Array(n); this.least = new Float32Array(n); this.d = new Float32Array(n); this.a = new Float32Array(n); this.b = new Float32Array(n);
    for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
      const x = G.x0 + u * BED_H, z = G.z0 + v * BED_H, k = u * nz + v;
      this.top[k] = cradleBedTop(x, z); this.least[k] = Math.min(0, bedHull(x, z) + 0.045 - this.top[k]);
    }
    this.deep = 0;                                                          // (how far down the deepest of it is)
  }
  // press it: her outline posed in the cradle's frame, or null (nobody there: it comes up again); dt since the last time
  press(low, dt) {
    const G = this.G, { nx, nz, y } = G, d = this.d, a = this.a, b = this.b, up = BED_UP * dt;
    if (low) {
      low.field(G);
      for (let k = 0; k < nx * nz; k++) { const w = y[k] - BED_GAP - this.top[k]; y[k] = w < 0 ? w : 0; }
      for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
        let m = 0;
        for (let k = v < BED_R ? 0 : v - BED_R, e = v + BED_R < nz ? v + BED_R : nz - 1; k <= e; k++) { const q = y[u * nz + k]; if (q < m) m = q; }
        a[u * nz + v] = m;
      }
      for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
        let m = 0;
        for (let c = u < BED_R ? 0 : u - BED_R, e = u + BED_R < nx ? u + BED_R : nx - 1; c <= e; c++) { const q = a[c * nz + v]; if (q < m) m = q; }
        b[u * nz + v] = m;
      }
      for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
        let m = 0;
        for (let k = -BED_B; k <= BED_B; k++) m += b[u * nz + (v + k < 0 ? 0 : v + k >= nz ? nz - 1 : v + k)];
        a[u * nz + v] = m / (2 * BED_B + 1);
      }
      for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
        let m = 0;
        for (let k = -BED_B; k <= BED_B; k++) m += a[(u + k < 0 ? 0 : u + k >= nx ? nx - 1 : u + k) * nz + v];
        b[u * nz + v] = m / (2 * BED_B + 1);
      }
    }
    let deep = 0;
    for (let k = 0; k < nx * nz; k++) {
      const want = low ? (b[k] < this.least[k] ? this.least[k] : b[k]) : 0, now = d[k] + up;
      d[k] = want < now ? want : now;
      if (-d[k] > deep) deep = -d[k];
    }
    this.deep = deep;
    const P = this.pos.array, N = this.nor.array, R = this.rest, M = this.nor0;
    for (let i = 0; i < P.length; i += 3) {                                 // (each point of it by the depth where it is, its light by the slope there)
      const fu = (R[i] - G.x0) / BED_H, fv = (R[i + 2] - G.z0) / BED_H, u = fu < 0 ? 0 : fu > nx - 1.001 ? nx - 2 : fu | 0, v = fv < 0 ? 0 : fv > nz - 1.001 ? nz - 2 : fv | 0;
      const s = fu < 0 ? 0 : fu - u > 1 ? 1 : fu - u, t = fv < 0 ? 0 : fv - v > 1 ? 1 : fv - v, k = u * nz + v, q0 = d[k], q1 = d[k + 1], q2 = d[k + nz], q3 = d[k + nz + 1];
      P[i + 1] = R[i + 1] + (q0 * (1 - t) + q1 * t) * (1 - s) + (q2 * (1 - t) + q3 * t) * s;
      const x = M[i] - M[i + 1] * ((q2 - q0) * (1 - t) + (q3 - q1) * t) / BED_H, z = M[i + 2] - M[i + 1] * ((q1 - q0) * (1 - s) + (q3 - q2) * s) / BED_H, l = 1 / Math.sqrt(x * x + M[i + 1] * M[i + 1] + z * z + 1e-12);
      N[i] = x * l; N[i + 1] = M[i + 1] * l; N[i + 2] = z * l;
    }
    this.pos.needsUpdate = true; this.nor.needsUpdate = true;
  }
}
'''+s[j:]
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r("    const under = (x, z) => bedHull(x, z) - 0.026;                         // (the ribs' middle line, along the hull)\n","")
r("[x, under(x, -0.25) - 0.03, -0.25]","[x, underBed(x, -0.25) - 0.03, -0.25]")
r("""    v.bed = new PressedBed(cradleBedGeo(1));
    D._own.push(v.bed.geometry);
""","""    v.bed = new PressedBed(v.pad.geometry.clone());
    D._own.push(v.bed.geometry);
""")
open(p,'w').write(s)
