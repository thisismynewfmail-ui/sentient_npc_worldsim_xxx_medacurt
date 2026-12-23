// the light that a chunk's margin of 8 cells cuts off: the game's own mesher over the same chunks with a margin of 8 and of 15
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const W0 = '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls';
const J = await import(pathToFileURL(path.join(W0, 'tests/hollow_halls_judge.mjs')).href);
const web = process.argv[2] || path.join(W0, 'web'), data = process.argv[3], hall = process.argv[4] || 'sanguine';
const S = J.stage(web), H = 128;
try {
  const D = J.load(data), got = [];
  globalThis.self = { postMessage: (m) => got.push(m) };
  globalThis.window = globalThis.window || { innerWidth: 1280, innerHeight: 720, addEventListener() {} };
  const shapes = await import(S.url + '/js/shapes.js');
  shapes.setup(D.reg.blocks);
  await import(S.url + '/js/mesher_worker.js');
  const n = Math.max(...D.reg.blocks.map((b) => b.id)) + 1;
  self.onmessage({ data: { type: 'init', blocks: D.reg.blocks, faces: new Uint16Array(n * 6), front: new Int32Array(n).fill(-1), colors: new Array(n).fill([1, 1, 1]) } });
  if (!got.length || got[0].type !== 'ready') throw new Error('the worker is not ready: ' + JSON.stringify(got).slice(0, 300));
  const mesh = (cx, cz, P) => {
    const W = 16 + 2 * P, ids = new Uint16Array(W * W * H), meta = new Uint8Array(W * W * H);
    for (let px = 0; px < W; px++) for (let pz = 0; pz < W; pz++) {
      const X = cx * 16 + px - P, Z = cz * 16 + pz - P, c = D.chunks.get((X >> 4) + ',' + (Z >> 4));
      if (!c) continue;
      const src = (((X & 15) << 4) | (Z & 15)) * H, dst = (px * W + pz) * H;
      ids.set(c.ids.subarray(src, src + H), dst); meta.set(c.meta.subarray(src, src + H), dst);
    }
    got.length = 0;
    self.onmessage({ data: { type: 'mesh', key: cx + ',' + cz, cx, cz, pad: P, ids, meta, tiles: {}, bio: new Uint8Array(W * W).fill(0), signs: null, version: 1 } });
    if (got[0].type === 'error') throw new Error(got[0].error);
    return got[0];
  };
  const h = D.meta.plan.halls.find((q) => q.id === hall) || D.meta.plan.halls[0], mx = ((h.box[0] + h.box[3]) / 2) >> 4, mz = ((h.box[2] + h.box[5]) / 2) >> 4;
  const hist = {}, worst = []; let verts = 0, off = 0, inside = 0;
  const e = D.meta.plan.ext, all = hall === 'all', R = all ? [e[0] >> 4, e[2] >> 4, e[1] >> 4, e[3] >> 4] : [mx - 1, mx + 1, mz - 1, mz + 1];
  for (let cx = R[0]; cx <= R[1]; cx++) for (let cz = R[2]; cz <= R[3]; cz++) {
    const a = mesh(cx, cz, 8), b = mesh(cx, cz, 15), keys = Object.keys(a).filter((k) => a[k] && a[k].light);
    for (const k of keys) {
      const A = a[k], B = b[k];
      if (!B || A.pos.length !== B.pos.length) { console.log('another form', cx, cz, k, A.pos.length, B && B.pos.length); continue; }
      for (let i = 0; i < A.pos.length / 3; i++) {
        const y = A.pos[i * 3 + 1] / 16;
        if (y > D.meta.plan.surf - 3) continue;                       // (under ground: the sky has no part in it)
        verts++;
        const l = A.light[i * 4 + 1] / 16, m = B.light[i * 4 + 1] / 16;
        if (m > 0.3) inside++;
        if (m - l < 0.05) continue;
        off++;
        const s = (Math.round((m - l) * 2) / 2).toFixed(1);
        hist[s] = (hist[s] || 0) + 1;
        const bright = (v) => (v / 15) ** 1.5;
        worst.push([+(bright(m) - bright(l)).toFixed(3), +l.toFixed(2), +m.toFixed(2), [cx * 16 + A.pos[i * 3] / 16, y, cz * 16 + A.pos[i * 3 + 2] / 16].map((v) => +v.toFixed(1))]);
      }
    }
  }
  worst.sort((p, q) => q[0] - p[0]);
  console.log(JSON.stringify({ verts, lit: inside, darker: off, share: +(off / Math.max(1, inside)).toFixed(3), levelsMissing: hist }));
  for (const w of worst.slice(0, 6)) console.log('brightness missing ' + w[0] + ': level ' + w[1] + ' for ' + w[2] + ' at ' + w[3]);
} finally { S.done(); }
