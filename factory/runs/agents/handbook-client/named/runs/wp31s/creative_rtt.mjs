// How long does the server take to answer F4 (creative on, off) in the world tests/test_hud.py makes?  No browser.
//   node creative_rtt.mjs <tree> <data dir> <port>
import { spawn } from 'node:child_process';
const [ROOT, DATA, PORT] = process.argv.slice(2);
const base = 'http://127.0.0.1:' + PORT, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (p, body) => (await fetch(base + '/api/' + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {})).json();
const srv = spawn('python3', ['-B', 'main.py', '--no-browser', '--port', PORT, '--data', DATA], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
let log = '';
srv.stdout.on('data', (d) => { log += d; }); srv.stderr.on('data', (d) => { log += d; });
const t0 = performance.now(), at = () => ((performance.now() - t0) / 1000).toFixed(1) + ' s';
try {
  for (let i = 0; i < 150; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
  await api('new', { name: 'Hud', seed: '4242', size: 2048, party: true, start: 'town', player_name: 'Tester' });
  for (;;) { const st = await api('state'); if (st.job && st.job.error) throw new Error(st.job.error); if (st.job && st.job.done && st.session) break; await sleep(500); }
  console.log(at(), 'world made');
  const ws = new WebSocket('ws://127.0.0.1:' + PORT + '/ws');
  const waits = [], count = {};
  ws.onmessage = (ev) => { const m = JSON.parse(ev.data); count[m.t] = (count[m.t] || 0) + 1; for (const w of waits.slice()) if (w.test(m)) { waits.splice(waits.indexOf(w), 1); w.done(performance.now()); } };
  await new Promise((r, x) => { ws.onopen = r; ws.onerror = x; });
  const ask = (msg, test, limit = 90000) => new Promise((r) => { const s = performance.now(); const w = { test, done: (t) => r((t - s) / 1000) }; waits.push(w); ws.send(JSON.stringify(msg)); setTimeout(() => r(null), limit); });
  console.log(at(), 'join answered after', await ask({ t: 'join', mature: true }, (m) => m.t === 'hud' || m.t === 'welcome' || m.t === 'init'), 's');
  await sleep(6000);
  const show = (v) => v === null ? 'NEVER (90 s)' : v.toFixed(2) + ' s';
  for (let i = 0; i < 3; i++) {
    console.log(at(), 'ping', show(await ask({ t: 'ping', c: 1 }, (m) => m.t === 'pong')));
    console.log(at(), 'creative on', show(await ask({ t: 'creative', on: true }, (m) => m.t === 'capsules' && m.creative === true)));
    console.log(at(), 'creative off', show(await ask({ t: 'creative', on: false }, (m) => m.t === 'capsules' && m.creative === false)));
  }
  console.log(at(), 'messages in', JSON.stringify(count));
} catch (e) { console.log('FAILED', e.stack || e); }
console.log(log.split('\n').slice(-12).join('\n'));
srv.kill('SIGTERM');
process.exit(0);
