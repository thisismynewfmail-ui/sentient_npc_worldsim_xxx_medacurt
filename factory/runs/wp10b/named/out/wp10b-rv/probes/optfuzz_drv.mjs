// driver: node optfuzz_drv.mjs <stage> <source> <out.json>
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
const [stage, srcf, outf] = process.argv.slice(2), here = path.dirname(new URL(import.meta.url).pathname);
let from = 0, N = Infinity; const res = {};
while (from < N) {
  await new Promise((done) => {
    const c = spawn('nice', ['-n', '12', 'node', '--max-old-space-size=350', path.join(here, 'optfuzz_child.mjs'), stage, srcf, String(from)], { stdio: ['ignore', 'pipe', 'ignore'] });
    let cur = null, buf = '', last = Date.now(), killed = false;
    const tick = setInterval(() => { if (cur !== null && Date.now() - last > 12000) { killed = true; c.kill('SIGKILL'); spawn('pkill', ['-KILL', '-P', String(c.pid)]); } }, 1000);
    c.stdout.on('data', (d) => { buf += d; let k; while ((k = buf.indexOf('\n')) >= 0) { const l = buf.slice(0, k); buf = buf.slice(k + 1); last = Date.now(); if (l[0] === 'N') N = +l.slice(2); else if (l[0] === '>') { const m = /^> (\d+) (.*)$/.exec(l); cur = [+m[1], m[2]]; } else if (l[0] === '<' && cur) { res[cur[1]] = l.replace(/^< \d+ /, ''); from = cur[0] + 1; cur = null; } } });
    c.on('close', () => { clearInterval(tick); if (cur) { res[cur[1]] = killed ? 'HANG (no end in 12 s)' : 'OUT OF MEMORY (350 MB)'; from = cur[0] + 1; } done(); });
  });
}
fs.writeFileSync(outf, JSON.stringify(res, null, 0));
const bad = Object.entries(res).filter(([, v]) => v !== 'ok');
console.log('cases', Object.keys(res).length, 'bad', bad.length);
const by = {}; for (const [k, v] of bad) { const [g, o, j] = k.split('|'); ((by[g] = by[g] || {})[o] = by[g][o] || {})[j] = v; }
for (const [g, os] of Object.entries(by)) { console.log('\n' + g); for (const [o, r] of Object.entries(os)) console.log('  ' + o.padEnd(18), Object.entries(r).map(([a, b]) => `${a}: ${b}`).join(' | ').slice(0, 420)); }
