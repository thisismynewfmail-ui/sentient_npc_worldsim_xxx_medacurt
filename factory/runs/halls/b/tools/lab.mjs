// A hall in Node without a client: world dump -> voxels, a flood of the lamps' light, the plan, the real Halls class over stub materials
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
export const args = () => Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
export const web = process.env.WEB, mod = (p) => import(pathToFileURL(path.join(web, 'js', p)).href);
// ways of goods for the halls of a plan as the coordinator described them (one loop a hall 1.4 m from the walls, one crossing), until the fixture is there; or a
// fixture's own (--rails <file>)
export function fakeWays(P) {
  const out = [], quiet = /night|choir|bell|mending|keepers|column|landing|stair|ramp|vault_hall|shelf|paddock|light/;
  for (const h of P.halls) {
    if (h.kind !== 'hall' || quiet.test(h.id)) continue; const b = h.box, w = b[3] - b[0] + 1, d = b[5] - b[2] + 1, H = b[4] - b[1] + 1; if (H < 6 || Math.min(w, d) < 7) continue;
    const y = b[1] + Math.min(6.5, Math.max(4.65, H - 2.6)), g = 1.4, x0 = b[0] + g, x1 = b[3] + 1 - g, z0 = b[2] + g, z1 = b[5] + 1 - g;
    out.push({ id: 'f.' + h.id, m: 'rack', deck: h.deck, loop: true, pts: [[x0, y, z0, 1.6], [x1, y, z0, 1.6], [x1, y, z1, 1.6], [x0, y, z1, 1.6]], rock: [] });
    const X = w < d, m = X ? (b[2] + b[5] + 1) / 2 + 1.5 : (b[0] + b[3] + 1) / 2 + 1.5, y2 = Math.min(b[4] + 0.2, y + 0.9), L = X ? w : d; out.push({ id: 'x.' + h.id, m: 'rack', deck: h.deck, loop: false, pts: X ? [[b[0] - 3, y2, m, 0], [b[3] + 4, y2, m, 0]] : [[m, y2, b[2] - 3, 0], [m, y2, b[5] + 4, 0]], rock: [[0, 3], [3 + L, 6 + L]] });
  }
  return out;
}
export async function lab(dir, o = {}) {
  globalThis.document = globalThis.document || { createElement: () => ({ getContext: () => null, style: {} }) };
  const THREE = await import('three'), { Halls } = await mod('hollow/halls.js'), { cleanPlan } = await mod('hollow/decks.js');
  // (my own dump, or the judge's data folder: chunks.bin, meta.json, registry.json)
  const J = fs.existsSync(path.join(dir, 'chunks.bin')), rd = (f) => JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  const D = J ? { plan: rd('meta.json').plan, blocks: rd('registry.json').blocks, L2W: null } : rd('data.json'), b = J ? Buffer.alloc(4) : fs.readFileSync(path.join(dir, 'world.bin'));
  const chunks = new Map(), H = 128, blocks = D.blocks;
  if (J) { const B = fs.readFileSync(path.join(dir, 'chunks.bin')), VOL = 32768; for (const [cx, cz, off] of rd('meta.json').chunks) { const a = B.subarray(off, off + 20 + VOL * 3); chunks.set(cx + ',' + cz, { cx, cz, ids: new Uint16Array(Uint8Array.from(a.subarray(20, 20 + VOL * 2)).buffer), meta: Uint8Array.from(a.subarray(20 + VOL * 2, 20 + VOL * 3)), light: null }); } }
  for (let o2 = 4; o2 + 12 <= b.length;) {
    const cx = b.readInt32LE(o2), cz = b.readInt32LE(o2 + 4), n = b.readUInt32LE(o2 + 8); o2 += 12;
    const at = b.byteOffset + o2 + 20, ids = new Uint16Array(b.buffer.slice(at, at + 65536)), meta = new Uint8Array(b.buffer.slice(at + 65536, at + 98304)); o2 += n;
    chunks.set(cx + ',' + cz, { cx, cz, ids, meta, light: null });
  }
  // the lamps' light: from a cache beside the dump, else flooded (as the mesher does) and kept there
  const cache = J ? path.join(process.env.TMPDIR || '/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-b/cache', 'light_' + path.basename(dir) + '.bin') : path.join(dir, 'light.bin'), keys = [...chunks.keys()];
  if (fs.existsSync(cache)) { const l = fs.readFileSync(cache); keys.forEach((k, i) => { chunks.get(k).light = new Uint8Array(l.buffer, l.byteOffset + i * 32768, 32768); }); }
  else {
    const n = blocks.reduce((m, x) => Math.max(m, x.id), 0) + 1, lum = new Uint8Array(n), opq = new Uint8Array(n); for (const x of blocks) { lum[x.id] = x.light || 0; opq[x.id] = x.opaque ? 1 : 0; }
    const bk = [[], [], [], [], [], [], [], [], [], [], [], [], [], [], [], []], idx = (x, y, z) => (((x & 15) << 4) | (z & 15)) * H + y, ck = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
    for (const c of chunks.values()) { c.light = new Uint8Array(32768); for (let i = 0; i < 32768; i++) { const l = lum[c.ids[i]]; if (l) { c.light[i] = l; const y = i % H, k = (i - y) / H; bk[l].push(c.cx * 16 + (k >> 4), y, c.cz * 16 + (k & 15)); } } }
    for (let l = 15; l > 1; l--) for (let k = 0; k < bk[l].length; k += 3) {
      const x = bk[l][k], y = bk[l][k + 1], z = bk[l][k + 2]; if (ck(x, z).light[idx(x, y, z)] !== l) continue;
      for (let d = 0; d < 6; d++) { const X = x + (d === 0) - (d === 1), Y = y + (d === 2) - (d === 3), Z = z + (d === 4) - (d === 5); if (Y < 0 || Y >= H) continue; const c = ck(X, Z); if (!c) continue; const i = idx(X, Y, Z); if (opq[c.ids[i]] || c.light[i] >= l - 1) continue; c.light[i] = l - 1; bk[l - 1].push(X, Y, Z); }
    }
    fs.writeFileSync(cache, Buffer.concat(keys.map((k) => Buffer.from(chunks.get(k).light))));
  }
  const mk = (n) => { const m = new THREE.MeshBasicMaterial(); m.name = n; return m; }, mats = new Proxy({}, { get: (t, k) => k === 'mv' ? (n, d) => mats[n + '+' + d] : (t[k] || (t[k] = mk(String(k)))) });
  const world = { chunks, listeners: [] }, cam = new THREE.PerspectiveCamera(o.fov || 80, (o.w || 960) / (o.h || 540), 0.05, 500), P = cleanPlan(D.plan); cam.rotation.order = 'YXZ';
  if (o.rails === 'fake') P.ways = fakeWays(P); else if (o.rails) { const q = JSON.parse(fs.readFileSync(o.rails, 'utf8')), { hiveFrame } = await mod('hollow/halls_core.js'), g = new THREE.Group(); hiveFrame(P).place(g); g.updateMatrixWorld(true);
    const at = (p, r = 1) => { const v = new THREE.Vector3(p[0], p[1], p[2]); if (r) v.applyMatrix4(g.matrixWorld); else v.transformDirection(g.matrixWorld); return [v.x, v.y, v.z, ...p.slice(3)]; };
    P.ways = q.local_ways.map((w) => ({ ...w, pts: w.pts.map((p) => at(p)), wheels: (w.wheels || []).map((p) => at(p)), hatch: (w.hatch || []).map((k) => ({ ...k, p: at(k.p), n: (([x, , z]) => [x, z])(at([k.n[0], 0, k.n[1]], 0)) })) })); }
  if (o.rename) for (const h of P.halls) if (h.id === o.rename.split(':')[0]) h.id = o.rename.split(':')[1];
  const game = { world, reg: { blocks }, scene: new THREE.Scene(), camera: cam, settings: { graphics: { npc_detail: o.low ? 'low' : 'high' } } };
  const hub = { decks: { list: [P], version: 1, seenIn: () => true } };
  const halls = new Halls(game, hub, { uniforms: {}, materials: mats }); halls.log = true;
  if (o.only) halls.only = new Set(o.only);
  halls.update(0.001, cam); await new Promise((r) => setTimeout(r, 30)); halls.update(0.001, cam);          // (halls_great.js comes by a dynamic import)
  const L = { THREE, D, P, blocks, world, chunks, cam, game, hub, halls };
  L.all = () => [...halls.hives.values()].flatMap((h) => h.halls);
  L.build = (id) => { const h = L.all().find((q) => q.id === id); if (!h) return null; const c = h.box; cam.position.set((c[0] + c[3]) / 2, c[1] + 1.6, (c[2] + c[5]) / 2); cam.updateMatrixWorld(true); halls.ms.most = 0; const keep = halls.only; halls.only = new Set([id]); halls.buildNow(); halls.only = keep; return h; };
  const w = D.L2W, W = (p) => !w ? p : [w.o[0] + 0.5 + (w.x[0] - w.o[0]) * (p[0] - 0.5) + (w.z[0] - w.o[0]) * (p[2] - 0.5), w.o[1] + p[1], w.o[2] + 0.5 + (w.x[2] - w.o[2]) * (p[0] - 0.5) + (w.z[2] - w.o[2]) * (p[2] - 0.5)];
  L.W = W;
  return L;
}
