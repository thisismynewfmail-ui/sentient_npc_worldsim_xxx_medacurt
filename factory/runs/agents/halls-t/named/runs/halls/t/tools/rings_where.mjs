// where along each ring (degrees round (30, 30), 0 = +x, 90 = +z) and how high something stands in the racks' room
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const J = await import(pathToFileURL(process.argv[2]).href), web = process.argv[3], WHY = ['', 'part', 'body', 'device', 'reach', 'door', 'run', 'tank', 'bud', 'plaque', 'head', 'bay', 'sight', 'pipe'];
const S = J.stage(web);
try {
  const at = (f) => import(S.url + '/js/' + f), M = { THREE: await import(S.url + '/three_plain.mjs') };
  M.shapes = await at('shapes.js'); M.decks = await at('hollow/decks.js'); M.conduits = await at('hollow/conduits.js'); M.devices = await at('hollow/devices.js');
  for (const d of process.argv.slice(4)) {
    const D = J.load(d); M.shapes.setup(D.reg.blocks);
    const K = new J.Keep(M, D), name = new Map(D.reg.blocks.map((b) => [b.id, b.name]));
    for (const [i, L] of K.S) { const q = L.filter((s) => !s.h); if (q.length) K.S.set(i, q); else { K.S.delete(i); K.F[i] &= ~8; } }
    console.log('== ' + d.split('/').pop());
    for (const deck of [2, 3]) for (const [k, r] of [['out', 28.85], ['back', 27.15]]) {
      const feet = { 2: -25, 3: -36 }[deck], hit = {};
      let low = 0; const vault = {};
      for (let a = 0; a < 720; a++) {
        const deg = a / 2, t = deg * Math.PI / 180;
        // the lowest rock over the middle of the way here
        for (let h = 3; h < 9; h += 0.05) { const p = K.world([30 + Math.cos(t) * r, feet + h, 30 + Math.sin(t) * r]).map(Math.floor); if (K.solid(...p)) { const v = Math.floor(h + 1e-6).toFixed(0); vault[v] = (vault[v] || 0) + 1; break; } }
        for (const u of [-0.53, 0, 0.53]) for (let y = -2.1; y < 0.45; y += 0.15) {
          const p = K.world([30 + Math.cos(t) * (r + u), feet + 5.75 + y, 30 + Math.sin(t) * (r + u)]), c = p.map(Math.floor), rock = K.solid(...c), w = rock ? 0 : K.why(...p);
          const who = rock ? (y > 0.25 ? null : 'rock below the rail\'s top') : w ? WHY[w] + ' ' + (K.at >= 0 ? K.names[K.at] : '') : null;
          if (!who) continue;
          const q = (hit[who] = hit[who] || { deg: new Set(), lo: 9, hi: 0, blocks: {} });
          q.deg.add(Math.round(deg)); q.lo = Math.min(q.lo, 5.75 + y); q.hi = Math.max(q.hi, 5.75 + y);
          if (rock) { const ch = D.chunks.get((c[0] >> 4) + ',' + (c[2] >> 4)), id = ch ? ch.ids[(((c[0] & 15) << 4) | (c[2] & 15)) * 128 + c[1]] : 0; q.blocks[name.get(id)] = (q.blocks[name.get(id)] || 0) + 1; }
        }
      }
      const spans = (set) => { const L = [...set].sort((x, y) => x - y), o = []; for (const v of L) { const e = o[o.length - 1]; if (e && v - e[1] <= 2) e[1] = v; else o.push([v, v]); } return o.map((e) => e.join('-')).join(' '); };
      console.log(`d${deck}.ring.${k}: the vault over the rail, metres over the feet: ${Object.entries(vault).map(([v, n]) => v + ' m on ' + Math.round(n / 7.2) + ' %').join(', ')}`);
      for (const [w, q] of Object.entries(hit)) console.log(`    ${w}: at ${spans(q.deg)} degrees, ${q.lo.toFixed(2)}..${q.hi.toFixed(2)} m over the feet ${Object.keys(q.blocks).length ? JSON.stringify(q.blocks) : ''}`);
    }
  }
} finally { S.done(); }
