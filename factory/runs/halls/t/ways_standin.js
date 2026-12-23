// A stand-in for the racks overhead until web/js/hollow/ways.js is there: on every rack way of the plan message a plain box as large as
// the room a rack may take (0.50 m to each side of the rail, from 2.15 m under it to 0.45 m over it), one every two metres, and the rail.
// For pictures only: put it into a scratch web folder as js/hollow/ways.js and call the hall sheet tool with --ways --web <that folder>.
import * as THREE from 'three';

// the line of a way: its polygon, every corner rounded by an arc of its own radius
function line(pts, loop) {
  const n = pts.length, out = [], len = (v) => Math.hypot(v[0], v[1], v[2]);
  for (let i = 0; i < n; i++) {
    const b = pts[i].slice(0, 3);
    if (!loop && (i === 0 || i === n - 1)) { out.push(b); continue; }
    const p = pts[(i + n - 1) % n].slice(0, 3).map((v, j) => v - b[j]), q = pts[(i + 1) % n].slice(0, 3).map((v, j) => v - b[j]), lp = len(p), lq = len(q);
    const u = p.map((v) => v / lp), v = q.map((k) => k / lq), half = Math.acos(Math.max(-1, Math.min(1, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))) / 2;
    const t = Math.min((pts[i][3] || 0) / Math.tan(half), lp / 2, lq / 2), r = t * Math.tan(half), turn = Math.PI - 2 * half;
    if (!(t > 1e-6) || turn < 1e-4 || half < 1e-4) { out.push(b); continue; }
    const m = u.map((k, j) => k + v[j]), c = b.map((k, j) => k + m[j] / len(m) * r / Math.sin(half)), e0 = b.map((k, j) => k + u[j] * t - c[j]), e1 = b.map((k, j) => k + v[j] * t - c[j]);
    for (let k = 0, K = Math.max(2, Math.ceil(turn / 0.05)); k <= K; k++) out.push(c.map((w, j) => w + (e0[j] * Math.sin(turn * (1 - k / K)) + e1[j] * Math.sin(turn * k / K)) / Math.sin(turn)));
  }
  if (loop) out.push(out[0]);
  return out.filter((p, i) => i === 0 || len(p.map((v, j) => v - out[i - 1][j])) > 1e-6);
}

export class Ways {
  constructor(game) { this.group = new THREE.Group(); this.group.name = 'ways'; game.scene.add(this.group); }
  onMsg(m) {
    if (!m || m.kind !== 'plan' || !Array.isArray(m.ways)) return;
    this.group.clear();
    m.ways.forEach((w, n) => {
      if ((w.m || 'rack') !== 'rack') return;
      const L = line(w.pts, w.loop), at = [], colour = new THREE.Color().setHSL((0.08 + n * 0.17) % 1, 0.75, 0.34);
      for (let i = 1, s = 0, next = 0; i < L.length; i++) {
        const a = L[i - 1], b = L[i], l = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
        for (; next <= s + l; next += 2) at.push([a.map((v, j) => v + (b[j] - v) * (next - s) / l), yaw]);
        s += l;
      }
      const boxes = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 2.6, 1).translate(0, -0.85, 0), new THREE.MeshBasicMaterial({ color: colour }), at.length);
      const rail = new THREE.InstancedMesh(new THREE.BoxGeometry(0.12, 0.12, 2.05).translate(0, 0, 1), new THREE.MeshBasicMaterial({ color: 0xf0e0a0 }), at.length);
      const q = new THREE.Object3D();
      at.forEach(([p, yaw], i) => { q.position.set(...p); q.rotation.set(0, yaw, 0); q.updateMatrix(); boxes.setMatrixAt(i, q.matrix); rail.setMatrixAt(i, q.matrix); });
      boxes.name = w.id + ':room'; rail.name = w.id + ':rail'; this.group.add(boxes, rail);
    });
  }
  update() {}
  dispose() { this.group.removeFromParent(); }
}
