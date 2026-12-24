// bones_view.mjs: single parts of halls_bones.js / halls_great.js drawn big, each panel one part from one side, by a plain rasteriser (light from above and in front, open-to-light shade, gloss for black shell)
//   node bones_view.mjs --web <web> --out <png> [--panels a,b,..] [--cell 400] [--cols 4]
import fs from 'node:fs';
import zlib from 'node:zlib';
import { stage } from '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls/tests/hollow_halls_judge.mjs';
const F = '/tmp/claude-0/s/700943689241/scratchpad/factory', arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const web = arg('web', F + '/out/halls-c/web_try'), S = stage(web), at = (f) => import(S.url + '/js/' + f), C = +arg('cell', 400), cols = +arg('cols', 4);
globalThis.window = { innerWidth: 800, innerHeight: 450, devicePixelRatio: 1, addEventListener() {}, removeEventListener() {} };
const K = await at('hollow/halls_core.js'), B = await at('hollow/halls_bones.js'), { mat } = K, UP = [0, 1, 0];
const turn = (yaw, pitch = 0) => { const c = Math.cos(yaw), s = Math.sin(yaw), p = Math.cos(pitch), q = Math.sin(pitch); return [[c * p, q, s * p], [-c * q, p, -s * q], [-s, 0, c]]; };
// panels: [draw(b), eye, target, fov]
const P = {
  skull0: [(b) => B.skull(b, { lod: 0 }), [1.6, 0.1, 0.9], [0, 0, 0], 45], skull0f: [(b) => B.skull(b, { lod: 0 }), [1.9, -0.05, 0], [0, 0, 0], 40], skull0s: [(b) => B.skull(b, { lod: 0 }), [0, 0, 1.9], [0, 0, 0], 40],
  skull1: [(b) => B.skull(b, { lod: 1 }), [1.6, 0.1, 0.9], [0, 0, 0], 45], skull2: [(b) => B.skull(b, { lod: 2 }), [1.6, 0.1, 0.9], [0, 0, 0], 45], skull2f: [(b) => B.skull(b, { lod: 2 }), [4, 0, 0.3], [0, 0, 0], 40],
  jaw: [(b) => B.skull(b, { lod: 0, jaw: 0.45 }), [1.7, 0, 0.7], [0, -0.05, 0], 45], jaw1: [(b) => B.skull(b, { lod: 1, jaw: 0.45 }), [1.7, 0, 0.7], [0, -0.05, 0], 45],
  hand: [(b) => B.hand(b), [0.4, 1.3, 0.8], [0.45, -0.1, 0], 45], hand_p: [(b) => B.hand(b, { curl: [0.6, 0.8, 0.6], lod: 0 }), [0.9, 0.3, 1.3], [0.4, -0.1, 0], 45], hand1: [(b) => B.hand(b, { lod: 1 }), [0.4, 1.3, 0.8], [0.45, -0.1, 0], 45],
  cage: [(b) => B.cage(b), [1.5, -0.2, 0.9], [0.1, -0.5, 0], 45], cage_b: [(b) => B.cage(b), [-1.5, -0.2, 0.9], [0.1, -0.5, 0], 45], cage1: [(b) => B.cage(b, { lod: 1, n: 6 }), [1.5, -0.2, 0.9], [0.1, -0.5, 0], 45],
  bone: [(b) => B.longBone(b, [0, -0.5, 0], [0, 0.5, 0], 0.05, [0, 0, 1]), [1.4, 0.2, 0.6], [0, 0, 0], 45], arm: [(b) => B.arm(b, [0, 0, 0], [0.3, -0.7, 0], [0.9, -0.2, 0], 0.05, [0, 0, 1]), [0.5, 0.2, 1.8], [0.45, -0.35, 0], 45],
  mask: [(b) => B.mask(b), [1.6, 0.1, 0.8], [0, 0, 0], 45], maskb: [(b) => B.mask(b, { name: 'bone' }), [1.7, 0.1, 0.5], [0, 0, 0], 45], mask1: [(b) => B.mask(b, { lod: 1 }), [1.6, 0.1, 0.8], [0, 0, 0], 45], mask1b: [(b) => B.mask(b, { lod: 1, name: 'bone' }), [1.7, 0.1, 0.5], [0, 0, 0], 45],
};
if (arg('extra')) Object.assign(P, (await import(arg('extra'))).default(K, B, await at('hollow/halls_great.js')));
const names = (arg('panels') || Object.keys(P).join(',')).split(',').filter((n) => P[n]), rows = Math.ceil(names.length / cols), W = cols * C, H = rows * C, img = Buffer.alloc(W * H * 3, 14);
const COL = { bone: [0.72, 0.66, 0.53], chitin: [0.05, 0.055, 0.055], cart: [0.36, 0.38, 0.36], sinew: [0.3, 0.1, 0.12], metal: [0.2, 0.2, 0.22] };
const nrm = (v) => { const l = Math.hypot(...v) || 1; return v.map((x) => x / l); }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
names.forEach((n, pi) => {
  const [draw, eye, tgt, fov] = P[n], b = new K.Builder(null, null, null, { q: arg('q') ? +arg('q') : 1 }); draw(b);
  const z = nrm(sub(eye, tgt)), x = nrm(K.cross(UP, z)), y = K.cross(z, x), f = 1 / Math.tan(fov * Math.PI / 360), dep = new Float32Array(C * C), ox = (pi % cols) * C, oy = Math.floor(pi / cols) * C, L1 = nrm([z[0] * 0.6 + x[0] * -0.7 + 0, 0.9, z[2] * 0.6 + x[2] * -0.7]), L2 = nrm([x[0], -0.2, x[2]]);
  let tris = 0;
  for (const [name, p] of b.piles) {
    if (!p.nv) continue; const c0 = COL[name.split(':')[0]] || COL.bone, V = [];
    for (let i = 0; i < p.nv; i++) {
      const q = [p.P[i * 3], p.P[i * 3 + 1], p.P[i * 3 + 2]], N = nrm([p.N[i * 4], p.N[i * 4 + 1], p.N[i * 4 + 2]]), d = sub(q, eye), e = [dot(d, x), dot(d, y), dot(d, z)], v = nrm(sub(eye, q)), h = nrm([v[0] + L1[0], v[1] + L1[1], v[2] + L1[2]]), a = p.O[i] / 255, l = 0.06 + 0.85 * Math.max(0, dot(N, L1)) + 0.18 * Math.max(0, dot(N, L2)), sp = name === 'chitin' ? 0.9 * Math.pow(Math.max(0, dot(N, h)), 30) + 0.25 * Math.pow(1 - Math.max(0, dot(N, v)), 3) : 0.06 * Math.pow(Math.max(0, dot(N, h)), 20);
      V.push([e[0], e[1], e[2], c0.map((k) => (k * l + sp) * a), dot(N, v)]);
    }
    for (let i = 0; i < p.ni; i += 3) {
      const A = V[p.I[i]], Bb = V[p.I[i + 1]], Cc = V[p.I[i + 2]]; tris++; if (A[2] > -0.05 || Bb[2] > -0.05 || Cc[2] > -0.05) continue;
      const s = (q) => [(q[0] * f / -q[2] + 1) * C / 2, (1 - q[1] * f / -q[2]) * C / 2], [ax, ay] = s(A), [bx, by] = s(Bb), [cx, cy] = s(Cc), ar = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax); if (Math.abs(ar) < 1e-6) continue; const back = ar > 0;
      for (let yy = Math.max(0, Math.floor(Math.min(ay, by, cy))); yy <= Math.min(C - 1, Math.ceil(Math.max(ay, by, cy))); yy++) for (let xx = Math.max(0, Math.floor(Math.min(ax, bx, cx))); xx <= Math.min(C - 1, Math.ceil(Math.max(ax, bx, cx))); xx++) {
        const px = xx + 0.5, py = yy + 0.5, w0 = ((bx - px) * (cy - py) - (by - py) * (cx - px)) / ar, w1 = ((cx - px) * (ay - py) - (cy - py) * (ax - px)) / ar, w2 = 1 - w0 - w1; if (w0 < 0 || w1 < 0 || w2 < 0) continue;
        const iz = -w0 / A[2] - w1 / Bb[2] - w2 / Cc[2], k = yy * C + xx; if (iz <= dep[k]) continue; dep[k] = iz; const o = ((oy + yy) * W + ox + xx) * 3;
        for (let c = 0; c < 3; c++) { let v = A[3][c] * w0 + Bb[3][c] * w1 + Cc[3][c] * w2; if (back) v = c === 0 ? 0.6 : 0.05; img[o + c] = Math.min(255, Math.round(Math.pow(Math.max(0, v), 0.6) * 255)); }
      }
    }
  }
  console.log(n, tris, 'tris');
});
const crcT = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; }), crc = (u) => { let c = 0xffffffff; for (const q of u) c = crcT[(c ^ q) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
const chunk = (t, d) => { const u = Buffer.concat([Buffer.from(t), d]), l = Buffer.alloc(4), r = Buffer.alloc(4); l.writeUInt32BE(d.length); r.writeUInt32BE(crc(u)); return Buffer.concat([l, u, r]); }, ih = Buffer.alloc(13); ih.writeUInt32BE(W, 0); ih.writeUInt32BE(H, 4); ih[8] = 8; ih[9] = 2;
const raw = Buffer.alloc((W * 3 + 1) * H); for (let y = 0; y < H; y++) img.copy(raw, y * (W * 3 + 1) + 1, y * W * 3, (y + 1) * W * 3);
fs.writeFileSync(arg('out', F + '/out/halls-c/peek/bones.png'), Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
