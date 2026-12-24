// Lights that go about: a storm lantern in somebody's hand, a courser with a cold fire in its ribs, a gibbet with a warm one, a bearer with four lamps lit.
// The nearest four of them, handed to the ground (world.js uLamps) and to whoever is standing near (entities.js: at).
import * as THREE from 'three';

// how high up it hangs, how bright, how far ahead of whoever has it - by what they go about on (catalog.CHASSIS)
const ON = { gibbet: [2.4, 0.9, 0.5], vigil: [2.1, 0.95, 1.2], courser: [0.9, 1.0, 0.1], bearer: [1.5, 0.75, 0], feeder: [0.4, 0.45, 0.4], clinker: [0.3, 0.6, 0.2], paviour: [0.6, 0.4, -0.4] };

const P = new THREE.Vector3();

export class Lamps {
  constructor(game) { this.game = game; this.list = []; this.n = 0; this.t = 0; }
  // every frame: where they all are.  (By day, out of doors, nobody would see them: they are not asked.)
  update(dt) {
    this.t += dt; const g = this.game, W = g.world, sh = W && W.materials && W.materials.shared, L = this.list; L.length = 0; if (!sh || !sh.uLamps || !g.player) return;
    const day = g.env ? g.env.daylight : 1, me = g.player.pos, cam = g.camera ? g.camera.position : null, under = cam && W.lightAt ? W.lightAt(cam.x, cam.y, cam.z)[0] < 9 : false;
    if (day < 0.75 || under) {
      const held = g.inv && g.inv.slots ? [g.inv.slots[g.inv.hotbar]] : []; let own = false;      // (in the hand: in the bag it is dark)
      for (const it of held) if (it && it.rig === 'lantern' && !(it.rs && it.rs.hood) && !it.dark) { own = true; break; }
      if (own && cam) { const y = g.player.yaw || 0; L.push([cam.x + Math.cos(y) * 0.45 - Math.sin(y) * 0.3, cam.y - 0.42, cam.z - Math.sin(y) * 0.45 - Math.cos(y) * 0.3, 1.0, 0]); }
      for (const [, e] of g.entities ? g.entities.map : []) {
        const s = e.last, m = e.model; if (s && s.rg && m && m.group && (s.rg[2] === 'lantern' && !(s.rg[3] && s.rg[3].hood) || s.rg[2] === 'censer' && s.rg[3] && s.rg[3].lit)) { const p = m.group.getWorldPosition(P), y = s.yaw || 0, d = Math.hypot(p.x - me[0], p.y - me[1], p.z - me[2]); if (d < 46) L.push([p.x - Math.sin(y) * 0.45, p.y + 0.8, p.z - Math.cos(y) * 0.45, s.rg[2] === 'lantern' ? 1 : 0.35, d]); continue; }
        if (!s || !s.ad || !m || !m.P || m.power < 0.1) continue; const p = m.group && m.group.getWorldPosition(P), tr = m.P.torso; if (!p) continue;
        let q = null; if (m.rg && m.rg.d.key === 'lantern' && !(s.ad.rs && s.ad.rs.hood) && !s.ad.car) q = [0.55, 1.0, 0]; else if (m.rg && m.rg.d.key === 'censer' && s.ad.rs && s.ad.rs.lit) q = [0.4, 0.4, 0]; else if (tr && tr.errand) q = ON[m.looks.body.key]; if (!q || !q[1]) continue;
        const d = Math.hypot(p.x - me[0], p.y - me[1], p.z - me[2]); if (d > 46) continue; const y = s.yaw || 0; L.push([p.x - Math.sin(y) * q[2], p.y + q[0], p.z - Math.cos(y) * q[2], q[1], d]);
      }
    }
    L.sort((a, b) => a[4] - b[4]); const n = Math.min(4, L.length), f = (i) => 0.93 + 0.05 * Math.sin(this.t * 9 + i * 2.1) + 0.03 * Math.sin(this.t * 23.7 + i);
    for (let i = 0; i < n; i++) sh.uLamps.value[i].set(L[i][0], L[i][1], L[i][2], L[i][3] * f(i)); sh.uLampN.value = n; this.n = n;
  }
  // how much of their light falls there: 0..1 (as the chunks' own block light, before its curve)
  at(x, y, z) { let b = 0; for (let i = 0; i < this.n; i++) { const q = this.list[i], d = Math.hypot(q[0] - x, q[1] - y, q[2] - z), k = Math.max(0, 1 - d / 10); b = Math.max(b, q[3] * k * k); } return b; }
}
