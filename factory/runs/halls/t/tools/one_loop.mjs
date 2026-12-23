// the one long loop a deck (transport.md 4, v1.1) as a way's polygon: how far does the rail stray from the ring under a rule for clipping corners?
import { pathToFileURL } from 'node:url';
const J = await import(pathToFileURL(process.argv[2]).href);
const D = Math.PI / 180;
// out on R from a0 to a1, wheel, back on r, wheel; n corners an arc
function loop(R, r, a0, a1, n) {
  const P = [], w = (R - r) / 2, part = (a1 - a0) / n, on = (rad, a) => [rad * Math.cos(a), 0, rad * Math.sin(a)], tan = (a) => [-Math.sin(a), 0, Math.cos(a)], add = (p, v, k) => p.map((c, i) => c + v[i] * k);
  for (let i = 0; i < n; i++) P.push([...on(R / Math.cos(part / 2), a0 + part * (i + 0.5)), R]);
  P.push([...add(on(R, a1), tan(a1), w), w], [...add(on(r, a1), tan(a1), w), w]);
  for (let i = n - 1; i >= 0; i--) P.push([...on(r / Math.cos(part / 2), a0 + part * (i + 0.5)), r]);
  P.push([...add(on(r, a0), tan(a0), -w), w], [...add(on(R, a0), tan(a0), -w), w]);
  return P;
}
const a0 = 95 * D, a1 = (360 + 85) * D, want = (a1 - a0) * (28.55 + 27.45) + 2 * Math.PI * 0.55;
for (const n of [4, 6, 12, 40]) {
  const L = J.rail(loop(28.55, 27.45, a0, a1, n), true); let far = 0, near = 0;
  for (let i = 1; i < L.length; i++) for (let k = 0; k < 10; k++) {
    const p = L[i - 1].map((v, j) => v + (L[i][j] - v) * k / 10), r = Math.hypot(p[0], p[2]); let a = Math.atan2(p[2], p[0]); while (a < a0) a += 2 * Math.PI;
    if (a > a1 - 0.002 || a < a0 + 0.002) continue;                    // (the gap with its wheels)
    far = Math.max(far, r - 28.55); near = Math.max(near, 27.45 - r);
  }
  console.log(`${n} corners an arc, "clipped to half the shorter side": ${J.metres(L).toFixed(2)} m of ${want.toFixed(2)}; strays up to ${far.toFixed(2)} m outside the outer line, ${near.toFixed(2)} m inside the inner one`);
}
