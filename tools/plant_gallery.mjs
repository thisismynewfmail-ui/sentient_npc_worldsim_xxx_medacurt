// Film strips of a reclamation plant's machines, for checking how they look and what they do (web/js/android/plant/) without walking there.
//
//   python3 tools/plant_clips.py clips.json                                      real runs, as the server tells them
//   node tools/plant_gallery.mjs --clips clips.json [--k jaw,compactor] [--name crush] [--n 8] [--each 1] [--w 300] [--h 300] [--cols 8]
//        [--out <dir>] [--port 8821] [--data <dir>] [--yaw 0.6] [--pitch 0.3] [--zoom 1] [--ty 0.46] [--eye x,y,z,x,y,z: from where, at what, in metres of the machine's own frame] [--at 2.5,4] [--sheet all]
//
// --batch specs.json: several sheets in one go, [{"k": "jaw", "yaw": 0.4, "tag": "jaw1", ...}, ...].  Every row is one run of one machine, n moments of it from left to right (or the seconds given with --at).  --sheet all: one picture of every machine.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const ROOT = path.dirname(path.dirname(new URL(import.meta.url).pathname)), port = +(args.port || 8821), data = path.resolve(args.data || path.join(os.tmpdir(), 'sentient_plant_gallery')), out = path.resolve(args.out || path.join(data, 'plant'));
fs.mkdirSync(out, { recursive: true }); const base = `http://127.0.0.1:${port}`, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] }); let log = ''; srv.stdout.on('data', (d) => { log += d; }); srv.stderr.on('data', (d) => { log += d; }); process.on('exit', () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } });
let up = false; for (let i = 0; i < 150 && !up; i++) { try { await (await fetch(base + '/api/state')).json(); up = true; } catch (e) { await sleep(200); } } if (!up) throw new Error('the server did not start:\n' + log.slice(-3000));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] }), page = await browser.newPage({ viewport: { width: 1280, height: 800 } }), errors = [];
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.text()); }); page.on('pageerror', (e) => errors.push(String(e.stack || e))); await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });
await page.goto(base + '/'); await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });

const clips = JSON.parse(fs.readFileSync(args.clips, 'utf8')), top = args;
for (const more of args.batch ? JSON.parse(fs.readFileSync(args.batch, 'utf8')) : [{}]) { const args = { ...top, ...more }, t00 = Date.now(); let list = Object.values(clips); if (args.k) { const K = String(args.k).split(','); list = list.filter((c) => K.includes(c.k)).sort((a, b) => K.indexOf(a.k) - K.indexOf(b.k)); } if (args.name) { const K = String(args.name).split(','); list = list.filter((c) => K.some((q) => c.name.startsWith(q))); }
const each = +(args.each || (args.sheet === 'all' ? 1 : 9)), seen = {}; list = list.filter((c) => (seen[c.k] = (seen[c.k] || 0) + 1) <= each);
const url = await page.evaluate(async ({ list, o }) => {
  const THREE = await import('/lib/three.module.min.js'), { PlantView } = await import('/js/android/plant/view.js'), F = await import('/js/person.js'); const W = +(o.w || 300), H = +(o.h || 300), cap = 15, all = o.sheet === 'all', at = o.at ? String(o.at).split(',').map(Number) : null, n = at ? at.length : all ? 1 : +(o.n || 8), cols = all ? +(o.cols || 7) : n, rows = all ? Math.ceil(list.length / cols) : list.length;
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const r = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true }); r.outputColorSpace = THREE.SRGBColorSpace; const S = document.createElement('canvas'); S.width = W * cols; S.height = (H + cap) * rows; const x = S.getContext('2d'); x.fillStyle = '#16120e'; x.fillRect(0, 0, S.width, S.height); x.font = '11px sans-serif'; const L = F.PERSON_LIGHT; L.uSunDir.value.set(-0.42, 0.78, 0.46).normalize(); L.uDirect.value = 0.25; const notes = [];
  const SZ = { scale: [6, 5], rigger: [6, 6], strapper: [3, 4.4], separator: [3, 4.6], turnout: [6, 6], burner: [2.6, 6], bleeder: [6, 6], assessor: [6, 6.6], peeler: [6, 6.4], tip: [4, 10], arbiter: [10, 16], unmaker: [7, 6.6], gutter: [5, 5], points: [2, 2.4], vault: [8, 18], oculist: [5, 4.8], reader: [5, 5], lattice: [5, 5.6], jaw: [5, 13], shredder: [5, 7.4], magnet: [4, 3], elevator: [2, 13], crucible: [8, 13], ladle: [12, 14], caster: [7, 4.6], quench: [5, 3], hoist: [2, 10], forge: [4, 7], compactor: [6, 5.6], drop: [6, 12], stacker: [10, 7], resurrector: [6, 6], mains: [2, 4] };
  for (const [i, c] of list.entries()) {
    const scene = new THREE.Scene(); scene.background = new THREE.Color(0x2a1a0e); const cam = new THREE.PerspectiveCamera(38, W / H, 0.05, 200), game = { scene, camera: cam, renderer: r, reg: window.__boot.reg, entities: null, audio: null, arsenal: null, player: null, admin: null, env: { daylight: 0.5 }, world: { lightAt: () => [2, 13], get: () => 0 } }; const st = c.full.lay.st.find((q) => q.id === c.id), [w, h] = SZ[c.k] || [5, 5], yaw = +(o.yaw ?? 0.62) + -st.f * Math.PI / 2, pit = +(o.pitch ?? 0.24), D = (Math.max(w, h) * 1.42 + 1.4) / +(o.zoom || 1); let base = st.p[1]; if (c.k === 'ladle') base -= 12; if (c.k === 'drop') base -= 7; const tg = new THREE.Vector3(st.p[0], base + h * +(o.ty ?? 0.46), st.p[2]); if (c.k === 'crucible') tg.y += 2.5; cam.position.set(tg.x - Math.sin(yaw) * Math.cos(pit) * D, tg.y + Math.sin(pit) * D, tg.z - Math.cos(yaw) * Math.cos(pit) * D); cam.lookAt(tg); if (o.eye) { const E = String(o.eye).split(',').map(Number), f = -st.f * Math.PI / 2, w3 = (x, y, z) => new THREE.Vector3(st.p[0] + x * Math.cos(f) + z * Math.sin(f), st.p[1] + y, st.p[2] - x * Math.sin(f) + z * Math.cos(f)); cam.position.copy(w3(E[0], E[1], E[2])); cam.lookAt(w3(E[3], E[4], E[5])); } cam.updateMatrixWorld();
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshBasicMaterial({ color: 0x1d1510 })); fl.rotation.x = -Math.PI / 2; fl.position.set(st.p[0], base - 0.01, st.p[2]); scene.add(fl); let v = null; const t0 = performance.now();
    try {
      v = new PlantView(game, JSON.parse(JSON.stringify(c.full))); for (const s of v.sta.values()) s.quiet = true; for (const k of v.cones) k.visible = false; v.cones = []; for (let q = 0; q < 200; q++) { v.update(0.001); if (v.queue && !v.queue.length) break; } const tb = performance.now() - t0; const times = at || (all ? [c.dur * +(o.f || 0.45)] : Array.from({ length: n }, (_, k) => c.dur * (k + 0.5) / n)); let t = 0, ei = 0, mi = 0; const dt = 1 / 30; let tri = 0, calls = 0, ms = 0, fr = 0;
      for (const [k, T] of times.entries()) {
        while (t < T) { t += dt; while (ei < c.ev.length && c.ev[ei][0] <= t) v.onEv(JSON.parse(JSON.stringify(c.ev[ei++][1]))); while (mi < c.mv.length && c.mv[mi][0] <= t) v.onMv(c.mv[mi++][1]); const a = performance.now(); v.update(dt); ms += performance.now() - a; fr++; }
        r.render(scene, cam); tri = r.info.render.triangles; calls = r.info.render.calls; const cx = all ? i % cols : k, cy = all ? Math.floor(i / cols) : i; x.drawImage(cv, cx * W, cy * (H + cap)); x.fillStyle = '#e8d8b8'; x.fillText(all ? c.k : `${c.k} ${c.name}  ${T.toFixed(1)} s` + (c.b.filter((q) => q[0] <= T).slice(-1).map((q) => '  ' + q[1] + (q[2] === null ? '' : ' ' + q[2]))[0] || ''), cx * W + 4, cy * (H + cap) + H + 11);
      }
      notes.push(`${c.k}/${c.name}: built in ${tb.toFixed(0)} ms, ${(ms / Math.max(1, fr)).toFixed(2)} ms a frame, ${tri} triangles, ${calls} calls`);
    } catch (e) { console.error(c.k + '/' + c.name + ': ' + (e.stack || e)); } if (v) v.dispose(); fl.geometry.dispose(); fl.material.dispose();
  }
  r.dispose(); return { url: S.toDataURL('image/png'), notes };
}, { list, o: args });
const file = path.join(out, (args.tag || (args.sheet === 'all' ? 'all' : String(args.k || 'strips').replace(/,/g, '-'))) + '.png'); fs.writeFileSync(file, Buffer.from(url.url.split(',')[1], 'base64')); console.log(file, ((Date.now() - t00) / 1000).toFixed(1) + ' s'); if (args.notes) console.log(url.notes.join('\n')); }
if (errors.length) console.log('console:\n' + [...new Set(errors)].slice(0, 14).map((e) => e.slice(0, 900)).join('\n'));
await browser.close(); process.exit(0);
