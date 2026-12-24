// What animals are made of: blocks, tapered and turned, laid with a hide (hides.js) and joined to one mesh for each limb.
//
//   const c = new Clay(den, rnd); c.box(x, y, z, w, h, d, { t: 'fur', c: '#966e46', under: '#e6d3b4', front: [0.8, 0.9], r: [0.2, 0, 0] });
//   const mesh = c.mesh(material);
//
// Front is -z, up is y, its right is +x.  den: pixels of hide to a metre.
import * as THREE from 'three';
import { shadedMaterial } from '../person.js';
import { hideSheet, tileOf, cellOf, TS, COLS, ROWS } from './hides.js';

const col = new Map();
function rgb(c) { let v = col.get(c); if (!v) { const q = new THREE.Color(c); v = [q.r, q.g, q.b]; if (col.size > 4000) col.clear(); col.set(c, v); } return v; }
// (the hides' grain darkens a coat a little: made up for)
const LIFT = 1.14;

// the six faces: their corners (as signs), going round against the clock seen from outside, from the lower left; the axis along each
const FACES = [
  { n: 'front', c: [[1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1]], u: 'w', v: 'h' },
  { n: 'back', c: [[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], u: 'w', v: 'h' },
  { n: 'left', c: [[-1, -1, -1], [-1, -1, 1], [-1, 1, 1], [-1, 1, -1]], u: 'd', v: 'h' },
  { n: 'right', c: [[1, -1, 1], [1, -1, -1], [1, 1, -1], [1, 1, 1]], u: 'd', v: 'h' },
  { n: 'top', c: [[-1, 1, 1], [1, 1, 1], [1, 1, -1], [-1, 1, -1]], u: 'w', v: 'd' },
  { n: 'bottom', c: [[-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1]], u: 'w', v: 'd' },
];
const E = new THREE.Euler(), V = new THREE.Vector3(), Q = new THREE.Quaternion();

export class Clay {
  constructor(den, rnd) { this.den = den; this.rnd = rnd; this.p = []; this.n = []; this.uv = []; this.c = []; this.i = []; }
  // o: t its hide, c its colour (a list: [back, flank, ...] is c and under), under: what it goes over to below; top, bot: [x, z] how much
  // narrower it is there; front, back: [x, y, dy] the same for its ends (dy: how far that end is raised, in heights); r: turned
  // (x, y, z); at: turned about this point in place of its middle; face: { front: [cell or hide, colour] } what one side has instead; skip: 'front back' faces nobody sees
  box(x, y, z, w, h, d, o = {}) {
    const T = o.top || [1, 1], B = o.bot || [1, 1], F = o.front || [1, 1, 0], K = o.back || [1, 1, 0], c1 = rgb(o.c), c2 = o.under ? rgb(o.under) : c1, dim = { w, h, d }, skip = o.skip || '';
    if (o.r) Q.setFromEuler(E.set(o.r[0], o.r[1], o.r[2], o.ord || 'XYZ'));
    const at = o.at || null, pt = (s) => {
      const sx = s[0] * 0.5 * w * (s[1] > 0 ? T[0] : B[0]) * (s[2] < 0 ? F[0] : K[0]), sz = s[2] * 0.5 * d * (s[1] > 0 ? T[1] : B[1]), end = s[2] < 0 ? F : K, sy = (s[1] * 0.5 * (end[1] ?? 1) + (end[2] || 0)) * h;
      V.set(sx, sy, sz);
      if (o.r) { if (at) V.set(sx + x - at[0], sy + y - at[1], sz + z - at[2]).applyQuaternion(Q).add(new THREE.Vector3(...at)); else { V.applyQuaternion(Q); V.x += x; V.y += y; V.z += z; } } else { V.x += x; V.y += y; V.z += z; }
      return [V.x, V.y, V.z];
    };
    for (const f of FACES) {
      if (skip && skip.includes(f.n)) continue;
      const own = o.face && o.face[f.n], P = f.c.map(pt), t = own ? own[0] : o.t || 'fur', cc = own && own[1] ? rgb(own[1]) : null;
      const a = [P[1][0] - P[0][0], P[1][1] - P[0][1], P[1][2] - P[0][2]], b = [P[3][0] - P[0][0], P[3][1] - P[0][1], P[3][2] - P[0][2]];
      let nx = a[1] * b[2] - a[2] * b[1], ny = a[2] * b[0] - a[0] * b[2], nz = a[0] * b[1] - a[1] * b[0]; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      const base = this.p.length / 3; let u0, v0, u1, v1;
      if (own && own[2] === 'cell' || t[0] === '@') {
        const [i, j] = cellOf(t.replace('@', '')), [tx, ty] = tileOf('cells'); u0 = tx * TS + i * 8 + 0.02; v0 = ty * TS + j * 8 + 0.02; u1 = u0 + 7.96; v1 = v0 + 7.96;
        if (f.n === 'left') [u0, u1] = [u1, u0];
      } else {
        const [tx, ty] = tileOf(t), k = o.k || 1; if (o.full) { u0 = tx * TS + 0.02; v0 = ty * TS + 0.02; u1 = u0 + 63.96; v1 = v0 + 63.96; if (o.full < 0) [u0, u1] = [u1, u0]; } else { const su = Math.max(1, Math.min(62, Math.round(dim[f.u] * this.den * k))), sv = Math.max(1, Math.min(62, Math.round(dim[f.v] * this.den * k)));
        const ou = Math.floor((o.o ? o.o[0] : this.rnd()) * (63 - su)), ov = Math.floor((o.o ? o.o[1] : this.rnd()) * (63 - sv));
        u0 = tx * TS + ou + 0.02; v0 = ty * TS + ov + 0.02; u1 = u0 + su - 0.04; v1 = v0 + sv - 0.04; }
      }
      const uu = [u0, u1, u1, u0], vv = o.turn ? null : [v1, v1, v0, v0];
      for (let i = 0; i < 4; i++) {
        this.p.push(...P[i]); this.n.push(nx, ny, nz);
        if (vv) this.uv.push(uu[i] / (TS * COLS), vv[i] / (TS * ROWS));
        else this.uv.push([u0, u0, u1, u1][i] / (TS * COLS), [v0, v1, v1, v0][i] / (TS * ROWS));                    // (the hide laid the other way: hair along a neck)
        const e = cc || (f.c[i][1] > 0 ? c1 : c2), k = LIFT * (o.lit || 1) * (f.n === 'bottom' ? 0.86 : 1); this.c.push(e[0] * k, e[1] * k, e[2] * k);
      }
      this.i.push(base, base + 1, base + 2, base, base + 2, base + 3);
    }
    return this;
  }
  // a limb of several blocks from one point to the next: pts [[x, y, z, thick, deep?], ...]
  limb(pts, o = {}) {
    for (let i = 0; i + 1 < pts.length; i++) {
      const a = pts[i], b = pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], len = Math.hypot(dx, dy, dz);
      // (its own -y runs from a to b)
      Q.setFromUnitVectors(V.set(0, -1, 0), new THREE.Vector3(dx / len, dy / len, dz / len)); E.setFromQuaternion(Q, 'XYZ');
      const w0 = a[3], w1 = b[3], q0 = a[4] ?? w0, q1 = b[4] ?? w1, w = Math.max(w0, w1), q = Math.max(q0, q1);
      this.box((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, w, len + (o.over ?? 0.12) * Math.min(w, q), q, { ...o, ...(o.each ? o.each(i) : null), r: [E.x, E.y, E.z], top: [w0 / w, q0 / q], bot: [w1 / w, q1 / q] });
    }
    return this;
  }
  // both sides alike
  pair(f) { f(-1); f(1); return this; }
  get empty() { return !this.p.length; }
  geometry() {
    const G = new THREE.BufferGeometry();
    G.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    G.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); G.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); G.setIndex(this.i);
    return G;
  }
  mesh(mat, parent, x = 0, y = 0, z = 0) { const m = new THREE.Mesh(this.geometry(), mat); m.position.set(x, y, z); if (parent) parent.add(m); return m; }
}

// one material an animal (its light is its own): the coat's colour on what takes it, what is lit from inside lit in the dark
export function hideMaterial() {
  const m = shadedMaterial({ map: hideSheet(), vertexColors: true, alphaTest: 0 }), was = m.onBeforeCompile;
  m.onBeforeCompile = (sh) => {
    was(sh);
    sh.fragmentShader = sh.fragmentShader.replace('#include <color_fragment>', `
      float kind = sampledDiffuseColor.a;
      // (one coat goes over into the next pixel by pixel, not smoothly)
      vec2 px = floor( vMapUv * vec2( SHEET_W, SHEET_H ) );
      float r = fract( sin( dot( px, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 );
      vec3 coat = floor( sqrt( vColor ) * 22.0 + r ) / 22.0; coat *= coat;
      if ( kind > 0.85 ) diffuseColor.rgb *= coat;
      else if ( kind < 0.55 ) diffuseColor.rgb = sampledDiffuseColor.rgb * vColor * 1.05;
      diffuseColor.a = 1.0;`.replace('SHEET_W', (TS * COLS).toFixed(1)).replace('SHEET_H', (TS * ROWS).toFixed(1)));
  };
  m.customProgramCacheKey = () => 'hide';
  return m;
}
