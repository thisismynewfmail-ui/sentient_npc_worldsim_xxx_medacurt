// the arch and the resting ring: clearance ring (torus R, tube rt) against the stalk (a CatmullRom tube with tapering radius) and
// the heads. usage: node arch.mjs <three path>
const THREE = await import(process.argv[2]);
const V = (p) => new THREE.Vector3(...p);
function stalk(pts, r0, r1) {
  const c = new THREE.CatmullRomCurve3(pts.map(V), false, 'centripetal'), L = c.getLength(), S = [];
  for (let i = 0; i <= 600; i++) { const t = i / 600, p = c.getPointAt(t); S.push([p.x, p.y, p.z, r0 + (r1 - r0) * t]); }
  return { S, L };
}
const RT = 0.036;   // the ring's tube with its roots, metres at R = 0.42 (checked from the geometry below by the probe)
function ringGap(S, c, R, rt = RT) {
  let best = 9, at = null;
  for (let a = 0; a < 360; a += 2) {
    const x = c[0] + R * Math.cos(a / 180 * Math.PI), z = c[2] + R * Math.sin(a / 180 * Math.PI), y = c[1];
    for (const s of S) { const d = Math.hypot(x - s[0], y - s[1], z - s[2]) - s[3] - rt; if (d < best) { best = d; at = [a, +s[1].toFixed(2), +s[2].toFixed(2)]; } }
  }
  return [+(best * 1000).toFixed(0), at];
}
const show = (name, pts, rest, R0) => {
  const { S, L } = stalk(pts, 0.065, 0.04);
  const zmax = Math.max(...S.map((s) => s[2] + s[3])), ymax = Math.max(...S.map((s) => s[1] + s[3]));
  console.log(name, 'length', L.toFixed(2), 'z max', zmax.toFixed(3), 'y max', ymax.toFixed(3), 'rest gap mm', JSON.stringify(ringGap(S, rest, R0)));
  // coming down onto heads: the ring centre from rest to [0, y, z] of a settled head (z 0.30..0.46), radius 0.32..0.41
  let lo = 9, w = null;
  for (const [y1, z1, R1] of [[1.63, 0.34, 0.32], [1.7, 0.36, 0.34], [1.8, 0.37, 0.37], [1.93, 0.4, 0.41]]) for (let i = 0; i <= 40; i++) {
    const u = i / 40, c = [0, rest[1] + (y1 - rest[1]) * u, rest[2] + (z1 - rest[2]) * u], g = ringGap(S, c, R0 + (R1 - R0) * u);
    if (g[0] < lo || w === null) { lo = g[0]; w = [y1, u, g[1]]; }
  }
  console.log('     down to every head: least gap mm', lo, JSON.stringify(w));
};
show('trunk     ', [[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.86], [0, 2.08, 0.81], [0, 2.32, 0.6], [0, 2.27, 0.36]], [0, 2.04, 0.4], 0.42);
show('rv 2.20   ', [[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.86], [0, 2.08, 0.81], [0, 2.32, 0.6], [0, 2.27, 0.36]], [0, 2.2, 0.4], 0.42);
show('C  ', [[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.86], [0, 2.1, 0.93], [0, 2.44, 0.85], [0, 2.6, 0.6], [0, 2.52, 0.36]], [0, 2.26, 0.36], 0.42);
show('D  ', [[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.87], [0, 2.1, 0.92], [0, 2.42, 0.86], [0, 2.6, 0.62], [0, 2.54, 0.36]], [0, 2.26, 0.36], 0.42);
show('E  ', [[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.88], [0, 2.05, 0.94], [0, 2.42, 0.86], [0, 2.58, 0.6], [0, 2.5, 0.36]], [0, 2.26, 0.36], 0.42);
show('F  ', [[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.87], [0, 2.12, 0.94], [0, 2.46, 0.82], [0, 2.58, 0.58], [0, 2.5, 0.36]], [0, 2.26, 0.36], 0.42);
show('G  ', [[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.87], [0, 2.12, 0.93], [0, 2.45, 0.8], [0, 2.55, 0.58], [0, 2.5, 0.36]], [0, 2.26, 0.36], 0.42);
