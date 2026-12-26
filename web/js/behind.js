// Who is behind a wall?
//
// In a town most of those in front of the camera are in their houses, their shops, the works: they were drawn, joint by joint and stitch
// by stitch, and then a wall was drawn over them. Whoever is behind one is now as good as not before the camera at all: not drawn, and posed
// now and then only (entities.js; machines: android/fixtures.js, android/plant/view.js).
//
// It must never be noticed, so it takes two who know nothing of each other to say so:
//   the picture itself  when it is finished, a box round each of them is held against its depth - not drawn, only counted (an occlusion query):
//                       is there a pixel at which anything of it could be seen? Exact, whatever is in the way, but the answer is a picture or
//                       two late; it has to be "nowhere" several times running.
//   the blocks          lines from the eye to twelve points round them, asked every frame: is there a whole, solid block on every one of them?
//                       Coarse, but on the spot. (Each line remembers the block that was in its way: as long as that still is, there is nothing
//                       to look for.)
// Whatever is close by, only half in the picture or not asked about yet counts as seen; when a chunk close by changes (a door, a wall broken) or one
// is suddenly somewhere else, everybody does until it is known again.
//
// What can be seen from a place does not depend on which way one looks: an answer holds for as long as the eye has not moved from where it was when it was
// asked, and whoever it was about is still within the box it was about - also for those one has looked away from meanwhile, and at the edge of the picture
// (`there`).  Before that everybody behind every wall was drawn again whenever one looked round.  And whoever has only just come into the picture is asked about in
// every picture until it is known, not in every fourth.
//
//   const r = {}                       kept by whoever is asked about
//   if (behind.due(r)) behind.ask(r, x0, y0, z0, x1, y1, z1)   every frame it is before the camera
//   behind.hid(r)                      is it out of sight?
//   behind.look(view)                  when the scene has been drawn, before anything clears its depth
//   behind.forget()                    everything is seen until it is known again
import * as THREE from 'three';
import { sightKind, FULL } from './sight.js';

const SURE = 3;              // answers in a row, all of them "nothing of it", before somebody is out of sight
const NEAR = 5;              // m: nobody this close is ever out of sight
const STILL = 0.004;         // m: an eye that has moved less than this has not moved
const SIDES = 5;             // so many different ways one has looked, and there was nothing of it: that holds when one looks elsewhere, too
const NEW = 9;               // pictures: so long one who has just come into the picture is asked about in every one of them
const VERT = `#version 300 es
uniform mat4 vp; uniform vec3 a, b;
void main() { int c[36] = int[36](0,1,3,0,3,2, 4,6,7,4,7,5, 0,4,5,0,5,1, 2,3,7,2,7,6, 0,2,6,0,6,4, 1,5,7,1,7,3); int k = c[gl_VertexID]; gl_Position = vp * vec4(mix(a, b, vec3(k & 1, (k >> 1) & 1, (k >> 2) & 1)), 1.0); }`;
const FRAG = `#version 300 es
precision lowp float; out vec4 o; void main() { o = vec4(1.0); }`;

// does the line from a to b go through the block at x, y, z?
function through(ax, ay, az, bx, by, bz, x, y, z) {
  let t0 = 0, t1 = 1;
  for (let i = 0; i < 3; i++) {
    const a = i === 0 ? ax : i === 1 ? ay : az, d = (i === 0 ? bx : i === 1 ? by : bz) - a, lo = i === 0 ? x : i === 1 ? y : z; if (Math.abs(d) < 1e-9) { if (a < lo || a > lo + 1) return false; continue; }
    let p = (lo - a) / d, q = (lo + 1 - a) / d; if (p > q) { const s = p; p = q; q = s; } if (p > t0) t0 = p; if (q < t1) t1 = q; if (t0 > t1) return false;
  }
  return true;
}
// the first whole, solid block on the line from a to b, into c at q; false: there is none (the cell the eye is in does not count)
function find(w, ax, ay, az, bx, by, bz, c, q) {
  const dx = bx - ax, dy = by - ay, dz = bz - az, sx = Math.sign(dx), sy = Math.sign(dy), sz = Math.sign(dz), ix = sx ? Math.abs(1 / dx) : Infinity, iy = sy ? Math.abs(1 / dy) : Infinity, iz = sz ? Math.abs(1 / dz) : Infinity;
  let x = Math.floor(ax), y = Math.floor(ay), z = Math.floor(az), mx = sx > 0 ? (x + 1 - ax) * ix : sx < 0 ? (ax - x) * ix : Infinity, my = sy > 0 ? (y + 1 - ay) * iy : sy < 0 ? (ay - y) * iy : Infinity, mz = sz > 0 ? (z + 1 - az) * iz : sz < 0 ? (az - z) * iz : Infinity;
  for (let i = 0; i < 400; i++) {
    let t; if (mx < my && mx < mz) { t = mx; x += sx; mx += ix; } else if (my < mz) { t = my; y += sy; my += iy; } else { t = mz; z += sz; mz += iz; }
    if (t > 1) return false; if (sightKind(w.get(x, y, z)) === FULL) { c[q] = x; c[q + 1] = y; c[q + 2] = z; return true; }
  }
  return false;
}

export class Behind {
  constructor(renderer, world = null) {
    this.world = world; this.eye = [0, 0, 0]; this.r = renderer; this.on = true; this.free = []; this.wait = []; this.asked = []; this.age = 0; this.n = 0; this.late = 2; this.mute = 0; this.blind = false; this.at = null; this.v = 0; this.t = 0; this.z = 0; this.wait_ = 0; this.stats = { asked: 0, hid: 0 }; this.vp = new THREE.Matrix4();
    const gl = this.gl = renderer && renderer.getContext && renderer.getContext(); if (!gl || typeof gl.createQuery !== 'function' || typeof gl.drawArrays !== 'function') { this.on = false; return; }
    try {
      const sh = (t, x) => { const s = gl.createShader(t); gl.shaderSource(s, x); gl.compileShader(s); return s; }, p = this.p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VERT)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FRAG)); gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('its program: ' + gl.getProgramInfoLog(p)); this.uvp = gl.getUniformLocation(p, 'vp'); this.ua = gl.getUniformLocation(p, 'a'); this.ub = gl.getUniformLocation(p, 'b');
    } catch (e) { this.on = false; console.warn('behind walls:', e.message); }
  }

  // is r out of sight just now?  (Known from the picture before this one, or from before one looked away - or not known: then it is not.)
  hid(r) { return r !== undefined && r.hid === true && r.age === this.age && this.on && !this.blind && (r.last === this.n || this.there(r, this.eye[0], this.eye[1], this.eye[2])) && this.walled(r); }

  // does the last answer about r still hold, whichever way one looked meanwhile?  The eye is where it was (and as wide open), and r - as it is now - in the box that was asked about.
  there(r, x, y, z) {
    const k = r.k, b = r.b; if (k === undefined || r.m < SIDES || k[9] !== this.z || !(Math.abs(x - k[6]) < STILL && Math.abs(y - k[7]) < STILL && Math.abs(z - k[8]) < STILL)) return false;
    return b[0] >= k[0] && b[1] >= k[1] && b[2] >= k[2] && b[3] <= k[3] && b[4] <= k[4] && b[5] <= k[5];
  }

  // is there a solid block on every line from the eye (from: where the camera is this frame) to the box?
  from(p) { const e = this.eye; e[0] = p.x; e[1] = p.y; e[2] = p.z; }
  walled(r) {
    const w = this.world, b = r.b, e = this.eye, c = r.c || (r.c = new Int32Array(36).fill(-9999)); if (!w) return true;
    const mx = (b[0] + b[3]) / 2, my = (b[1] + b[4]) / 2, mz = (b[2] + b[5]) / 2, hx = (b[3] - b[0]) * 0.42, hy = (b[4] - b[1]) * 0.42, hz = (b[5] - b[2]) * 0.42;
    for (let k = 0, q = 0; k < 12; k++, q += 3) {
      const x = mx + (k & 1 ? hx : -hx), z = mz + (k & 2 ? hz : -hz), y = my + (k < 4 ? -hy : k < 8 ? 0 : hy);
      if (c[q] !== -9999 && sightKind(w.get(c[q], c[q + 1], c[q + 2])) === FULL && through(e[0], e[1], e[2], x, y, z, c[q], c[q + 1], c[q + 2])) continue;
      if (!find(w, e[0], e[1], e[2], x, y, z, c, q)) return false;
    }
    return true;
  }

  // would it be asked about after this picture?  (Those one sees every fourth time; those one does not, those who are new in the picture and those there has been a "nothing of it" about, always.)
  due(r) {
    if (!this.on) return false; if (r.n === undefined) { r.n = 0; r.hid = false; r.age = -1; r.last = -9; r.since = 0; r.b = new Float32Array(6); r.i = this.turn = ((this.turn || 0) + 1) % 4; }
    if (r.last < this.n) r.since = this.n; if (r.hid || r.n > 0 || this.n - r.since < NEW || (this.n + 1 + r.i) % 4 === 0) return true; r.last = this.n + 1; return false;
  }

  // in front of the camera this frame, and this large (when it is due)
  ask(r, x0, y0, z0, x1, y1, z1) { const b = r.b; b[0] = x0; b[1] = y0; b[2] = z0; b[3] = x1; b[4] = y1; b[5] = z1; this.asked.push(r); }

  forget() { this.age++; }           // (an answer to a question from before counts for nothing: r.age)

  // the scene has just been drawn from here, with its depth still standing
  look(view, now = performance.now() / 1000) {
    const gl = this.gl, L = this.asked; if (!this.on) { L.length = 0; return; }
    const dt = Math.min(0.5, Math.max(0.001, now - (this.t || now - 0.016))), c = view.matrixWorld.elements, x = c[12], y = c[13], z = c[14]; this.t = now; this.n++; this.z = view.projectionMatrix.elements[5];
    if (this.at) { const d = Math.hypot(x - this.at[0], y - this.at[1], z - this.at[2]); if (d > 4) this.forget(); this.v = Math.max(d / dt, this.v * Math.exp(-dt * 5)); this.at[0] = x; this.at[1] = y; this.at[2] = z; } else this.at = [x, y, z];
    // ---- the answers to what was asked in the pictures before
    const W = this.wait; let k = 0; for (; k < W.length; k++) {
      const q = W[k]; if (this.n - q.n < this.wait_ || !gl.getQueryParameter(q.q, gl.QUERY_RESULT_AVAILABLE)) break;           // (they come in the order they were asked in)
      const seen = gl.getQueryParameter(q.q, gl.QUERY_RESULT), r = q.r; q.r = null; this.late += (this.n - q.n - this.late) * 0.05; this.free.push(q); if (q.age !== this.age) continue;
      if (seen) { r.n = 0; r.hid = false; r.k = undefined; } else {
        if (++r.n >= SURE) r.hid = true;
        // (from how many sides of the picture has all of that been looked at, from here?  A gap narrower than a pixel falls between two of them now, and not when one has turned a little)
        const a = q.k, k = r.k; if (k === undefined) { r.k = new Float64Array(13); r.m = 0; r.k.set(a); continue; }
        if (!(a[0] >= k[0] && a[1] >= k[1] && a[2] >= k[2] && a[3] <= k[3] && a[4] <= k[4] && a[5] <= k[5] && a[9] === k[9] && Math.abs(a[6] - k[6]) < STILL && Math.abs(a[7] - k[7]) < STILL && Math.abs(a[8] - k[8]) < STILL)) r.m = 0;
        else if (a[10] !== k[10] || a[11] !== k[11] || a[12] !== k[12]) r.m++; k.set(a);
      }
    }
    // (no answer for a while: what is known is old, and everybody is seen; far behind: nothing more is asked until the card has caught up; ten seconds and never a word: it is left alone)
    if (k) { W.splice(0, k); this.mute = 0; } else if (W.length) this.mute++; else this.mute = 0;
    this.blind = W.length > 0 && this.n - W[0].n > 12;
    if (this.mute > 600) { for (const q of W) gl.deleteQuery(q.q); W.length = 0; this.on = false; }
    if (!this.on || W.length > 400) { for (const r of L) { r.n = 0; r.hid = false; } L.length = 0; return; }
    // ---- what is asked of this one
    if (!L.length) return; const e = this.vp.multiplyMatrices(view.projectionMatrix, view.matrixWorldInverse).elements, lead = (this.late + 2) * Math.min(0.2, Math.max(dt, 0.012)); let set = false, hid = 0, asked = 0;
    // (m, how much more room than they take up: by tenths of a metre, or it would be another one after every picture that took a little longer)
    for (let i = 0; i < L.length; i++) {
      const r = L[i], b = r.b, same = r.age === this.age && this.there(r, x, y, z); if (r.age !== this.age || r.last < this.n - 1 && !same) { r.age = this.age; r.n = 0; r.hid = false; r.k = undefined; } r.last = this.n; if (r.hid) hid++;      // (not asked about for a while: nothing is known)
      const d = Math.hypot((b[0] + b[3]) / 2 - x, (b[1] + b[4]) / 2 - y, (b[2] + b[5]) / 2 - z), m = Math.ceil(1.5 + lead * (Math.min(this.v, 9) * 9 + 10)) / 10, x0 = b[0] - m, y0 = b[1] - m, z0 = b[2] - m, x1 = b[3] + m, y1 = b[4] + m, z1 = b[5] + m;
      if (d < NEAR || x > x0 - 0.5 && x < x1 + 0.5 && y > y0 - 0.5 && y < y1 + 0.5 && z > z0 - 0.5 && z < z1 + 0.5) { r.n = 0; r.hid = false; continue; }
      // (only half in the picture: what is outside it nobody has looked at)
      let whole = true; for (let s = 0; s < 8 && whole; s++) { const px = s & 1 ? x1 : x0, py = s & 2 ? y1 : y0, pz = s & 4 ? z1 : z0, w = e[3] * px + e[7] * py + e[11] * pz + e[15], cx = e[0] * px + e[4] * py + e[8] * pz + e[12], cy = e[1] * px + e[5] * py + e[9] * pz + e[13]; if (!(w > 0.1 && cx > -w && cx < w && cy > -w && cy < w)) whole = false; }
      if (!whole) { r.since = this.n; if (!same) { r.n = 0; r.hid = false; } continue; }
      if (!set) { set = true; gl.useProgram(this.p); gl.bindVertexArray(null); gl.uniformMatrix4fv(this.uvp, false, e); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(false); gl.colorMask(false, false, false, false); gl.disable(gl.CULL_FACE); gl.disable(gl.BLEND); }
      const q = this.free.pop() || { q: gl.createQuery(), k: new Float64Array(13) }, k = q.k; k[0] = x0; k[1] = y0; k[2] = z0; k[3] = x1; k[4] = y1; k[5] = z1; k[6] = x; k[7] = y; k[8] = z; k[9] = this.z; k[10] = c[8]; k[11] = c[9]; k[12] = c[10]; q.r = r; q.n = this.n; q.age = this.age; gl.uniform3f(this.ua, x0, y0, z0); gl.uniform3f(this.ub, x1, y1, z1); gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE, q.q); gl.drawArrays(gl.TRIANGLES, 0, 36); gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE); W.push(q); asked++;
    }
    L.length = 0; this.stats.asked = asked; this.stats.hid = hid;
    if (set) { gl.depthMask(true); gl.colorMask(true, true, true, true); this.r.resetState(); }
  }

  // the same for a machine: a ball, r kept on its owner.  Is it behind a wall?  (Asked every frame it is before the camera.)
  ball(o, c, R, d) { if (!this.on || d < NEAR) return false; const r = o.behind_ || (o.behind_ = {}); if (this.due(r)) this.ask(r, c.x - R, c.y - R, c.z - R, c.x + R, c.y + R, c.z + R); return this.hid(r); }

  dispose() { const gl = this.gl; if (gl && gl.deleteQuery) { for (const q of [...this.free, ...this.wait]) gl.deleteQuery(q.q); if (this.p) gl.deleteProgram(this.p); } this.free = []; this.wait = []; this.asked = []; this.on = false; }
}
