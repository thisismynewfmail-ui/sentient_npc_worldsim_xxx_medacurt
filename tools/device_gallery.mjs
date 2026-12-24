// Film strips of the machines that are somebody (web/js/android/dev/), for checking how they look and what each of their buttons does.
//
//   node tools/device_gallery.mjs                                     every kind, doing nothing, on one sheet
//   node tools/device_gallery.mjs --k head_copy,head_still            a strip for every button (and every way of doing it) of these
//        [--fn copy] [--v 0] [--n 8] [--w 240] [--h 300] [--yaw 0.6] [--pitch 0.22] [--zoom 1] [--ty 0.9] [--empty] [--day] [--out <dir>] [--tag name] [--port 8823]
//        [--batch specs.json]   several sheets in one go: [{"k": ..., "tag": ...}, ...]
//   node tools/device_gallery.mjs --check                             nothing drawn: every button of every kind in every way it has, from beginning to end, and whatever is wrong with it (tests/test_devices.py)
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const ROOT = path.dirname(path.dirname(new URL(import.meta.url).pathname)), port = +(args.port || 8823), data = path.resolve(args.data || path.join(os.tmpdir(), 'sentient_device_gallery')), out = path.resolve(args.out || path.join(data, 'devices'));
fs.mkdirSync(out, { recursive: true }); const base = `http://127.0.0.1:${port}`, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// what there is, where the neck is, how long everything takes: from the server's own tables
const TAB = JSON.parse(execFileSync('python3', ['-c', `
import json, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from sentient.androids import machines as M, ops as O
out = {}
for k, d in M.KINDS.items():
    f = []
    for a, w in M.FUNCTIONS.get(k, ()):
        b = a.partition(":")[0]
        if b in O.AT_ONCE: continue
        f.append([b, w, *O.times(k, b)])
    out[k] = {"at": d["at"], "label": d["label"], "fn": f}
for k, f in (("recycler_press", "crush"), ("assembly_cradle", "repair"), ("android_desk", "till")): out[k] = {"at": [0, 0.6, 0], "label": k, "fn": [[f, f, *O.times(k, f)]]}
print(json.dumps(out))`], { cwd: ROOT }).toString());
const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] }); let log = ''; srv.stdout.on('data', (d) => { log += d; }); srv.stderr.on('data', (d) => { log += d; }); process.on('exit', () => srv.kill());
let up = false; for (let i = 0; i < 150 && !up; i++) { try { await (await fetch(base + '/api/state')).json(); up = true; } catch (e) { await sleep(200); } } if (!up) throw new Error('the server did not start:\n' + log.slice(-3000));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] }), page = await browser.newPage({ viewport: { width: 1280, height: 800 } }), errors = [];
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.text()); }); page.on('pageerror', (e) => errors.push(String(e.stack || e))); await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* none */ } });
await page.goto(base + '/'); await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });

if (args.check) {
  const res = await page.evaluate(async ({ TAB }) => {
    const THREE = await import('/lib/three.module.min.js'), { Device, DEV, FX, HEAT } = await import('/js/android/dev/index.js'), bad = [], LOOK = ['n.3.h.5.777777700000', 'f.1.h.4.777777700000', 'b.6.h.5.777777700000', 'l.2.h.5.777777700000']; let ops = 0, kinds = 0, tris = 0, worst = 0, sounds = 0; const NAMES = new Set((await import('/js/android/plant/sound.js')).NAMES), unknown = new Set();
    const num = (v) => Number.isFinite(v), err0 = console.error; let last = ''; console.error = (...a) => { last = a.map((x) => (x && x.stack) || String(x)).join(' ').slice(0, 400); };
    for (const k in TAB) {
      if (!DEV[k]) { bad.push(k + ': there is no such machine here'); continue; } kinds++; const scene = new THREE.Scene(), F = [['mount', '', 4.6, 3.4, 3], ...TAB[k].fn]; let i = 0;
      for (const [fn, , dur, at, ways] of F) for (let v = 0; v < ways; v++) {
        const look = LOOK[i++ % 4], who = `${k}/${fn}/${v}`, game = { scene, audio: null, arsenal: { sparks(p, d) { if (![...p, ...d].every(num)) bad.push(who + ': sparks nowhere'); }, smoke() {} } }; last = ''; ops++; let D = null;
        try {
          D = new Device(k, { game, seed: 3 + i * 5, neck: TAB[k].at, occ: true, cls: look[0], pos: [4, 70, -9], yaw: 0.7 }); if (!D.R.baked) throw new Error('nothing was made'); D.sound = (n) => { sounds++; if (!NAMES.has(n)) unknown.add(n + ' (' + k + ')'); };
          const env = { light: 0.8, torch: 0.2, on: 1, level: v / 2, wind: 0.3, d: 3 }; for (let j = 0; j < 12; j++) D.step(0.05, env);
          if (fn !== 'mount' && !DEV[k].ops[fn] && !(k === 'android_desk')) bad.push(who + ': it does nothing about it'); D.run({ t: 'andop', k, p: [4, 70, -9], fn, v, dur, at, seed: 5 + i, arg: fn === 'rinse' ? ['day', 'owner', 'all'][v] : fn === 'dial' ? String(v) : null, by: 'player', bp: [4.4, 71.5, -11], id: 'x', x: { look: LOOK[(i + 1) % 4], of: look, made: 'n', over: v === 1, alive: v !== 1, body: v === 2 ? 'n.3.t.5.777777700000+n.3.la.4.777777700000' : null, to: 5, fx: { win: v % 2, h: 0.7, bell: v % 2 } } });
          for (let t = 0; t < dur + 0.6; t += 0.05) {
            FX.TIME.value += 0.05; HEAT.length = 0; const a = performance.now(); D.step(0.05, env); worst = Math.max(worst, performance.now() - a); if (last) throw new Error(last); const h = D.headAt(); if (![...h.p, ...h.r].every(num)) throw new Error('its head is nowhere, at ' + t.toFixed(1)); const off = Math.hypot(D.hd.x, D.hd.y, D.hd.z); if (off > 24) throw new Error('its head has gone ' + off.toFixed(0) + ' off, at ' + t.toFixed(1));
            for (const m of D.R.baked.meshes) { const U = m.material.userData.uN.value; for (let q = 0; q < D.R.parts.length * 16; q++) if (!num(U[q])) throw new Error('a joint is nowhere (' + ((D.R.parts[Math.floor(q / 16)].o.parent || {}).name || '?') + '), at ' + t.toFixed(1)); } if (HEAT.some((e) => !e.every(num))) throw new Error('a fire is nowhere, at ' + t.toFixed(1));
          }
          if (D.op) bad.push(who + ': it does not end'); if ([...D.things].some((T) => !T.stay)) bad.push(who + ': something is left lying about'); if (i === 1) tris += D.R.baked.meshes.reduce((n, m) => n + m.geometry.index.count / 3, 0);
        } catch (e) { bad.push(who + ': ' + (e.message || e)); } if (D) D.dispose();
      }
    }
    console.error = err0; for (const u of unknown) bad.push('no such sound: ' + u); return { bad, ops, kinds, worst, tris, sounds };
  }, { TAB });
  console.log(`${res.kinds} kinds, ${res.ops} operations from beginning to end, ${res.sounds} noises; the slowest step ${res.worst.toFixed(1)} ms; ${Math.round(res.tris / Math.max(1, res.kinds))} triangles on average`); console.log(res.bad.length ? res.bad.length + ' wrong:\n' + res.bad.join('\n') : 'nothing wrong'); if (errors.length) console.log('console:\n' + [...new Set(errors)].slice(0, 9).map((e) => e.slice(0, 400)).join('\n')); await browser.close(); process.exit(res.bad.length ? 1 : 0);
}

for (const more of args.batch ? JSON.parse(fs.readFileSync(args.batch, 'utf8')) : [{}]) {
  const o = { ...args, ...more }, t00 = Date.now(), kinds = o.k ? String(o.k).split(',') : null;
  const res = await page.evaluate(async ({ TAB, kinds, o }) => {
    const THREE = await import('/lib/three.module.min.js'), { Device, DEV, FX, PX, HEAT, HOT } = await import('/js/android/dev/index.js'), { loose } = await import('/js/android/model.js');
    const LOOKS = ['n.3.h.5.777777700000', 'f.1.h.4.777777700000', 'b.6.h.5.777777700000', 'l.2.h.5.777777700000', 'n.1.h.5.777777700000', 'f.6.h.4.777777700000', 'n.4.h.5.777777700000', 'f.3.h.4.777777700000', 'b.5.h.5.777777700000'], notes = [];
    const W = +(o.w || (kinds ? 240 : 210)), H = +(o.h || (kinds ? 300 : 270)), cap = 15, r = new THREE.WebGLRenderer({ canvas: Object.assign(document.createElement('canvas'), { width: W, height: H }), antialias: true, preserveDrawingBuffer: true }); r.outputColorSpace = THREE.SRGBColorSpace; r.setSize(W, H, false);
    const rows = []; if (kinds) { for (const k of kinds) { if (!TAB[k]) { notes.push('no such kind ' + k); continue; } const F = [...TAB[k].fn]; if (o.mount) F.unshift(['mount', 'put in', 4.6, 3.4, 3]); if (!F.length) F.push([null, 'idle', 6, 3, 1]); for (const [fn, w, dur, at, ways] of F) { if (o.fn && fn !== o.fn) continue; for (let v = 0; v < ways; v++) if (o.v === undefined || +o.v === v) rows.push({ k, fn, dur, at, v }); } } } else for (const k in TAB) if (DEV[k] && (!o.only || String(o.only).split(',').includes(k))) rows.push({ k, fn: null, dur: 3, at: 1, v: 0 });
    const n = kinds ? +(o.n || 8) : 1, cols = kinds ? n : +(o.cols || 10), S = document.createElement('canvas'); S.width = cols * W; S.height = (kinds ? rows.length : Math.ceil(rows.length / cols)) * (H + cap); const x = S.getContext('2d'); x.fillStyle = '#120d09'; x.fillRect(0, 0, S.width, S.height); x.font = '11px monospace'; x.textBaseline = 'top';
    for (const [i, q] of rows.entries()) {
      const scene = new THREE.Scene(); scene.background = new THREE.Color(o.day ? 0x6a6258 : 0x2a1f16); scene.add(new THREE.AmbientLight(0xffffff, 2.2)); const cam = new THREE.PerspectiveCamera(34, W / H, 0.05, 60), at = TAB[q.k].at, look = o.look || LOOKS[(i * 5 + (kinds ? 0 : 1)) % LOOKS.length];
      const box = (w, h, d, c, px, py, pz) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: c })); m.position.set(px, py, pz); scene.add(m); return m; }; box(6, 0.1, 6, 0x1d1712, 0, -0.05, 0); box(6, 3.4, 0.1, 0x241b14, 0, 1.6, 0.56);
      const game = { scene, camera: cam, renderer: r, audio: null, arsenal: { sparks() {}, smoke() {} }, playerId: 'player' }, sparks = []; let D = null, head = null;
      try {
        const t0 = performance.now(); D = new Device(q.k, { game, seed: 1 + i * 7, neck: at, occ: !o.empty, cls: look[0], pos: [0, 0, 0], yaw: 0 }); const tb = performance.now() - t0; scene.add(D.group); game.arsenal.sparks = (p, d, c, n2) => { sparks.push([p, D.t]); };
        if (!o.empty) { head = loose(look, null, { on: 1 }); scene.add(head.group); }
        if (o.lv !== undefined) D.lv = +o.lv; const env = { light: o.day ? 1 : 0.62, torch: o.day ? 0 : 0.75, on: 1, level: o.lv === undefined ? 0.6 : +o.lv, wind: 0.4, d: 3 }; for (let j = 0; j < 40; j++) { FX.TIME.value += 0.03; D.step(0.03, env); }
        const dt = 0.04, times = Array.from({ length: n }, (_, j) => (kinds ? (o.at ? +String(o.at).split(',')[j] || q.dur : (j + 0.5) / n * q.dur) : 1)); let t = 0, ms = 0, fr = 0; if (q.fn) D.run({ fn: q.fn, v: q.v, dur: q.dur, at: q.at, seed: 11 + i * 3, arg: q.fn === 'rinse' ? ['day', 'owner', 'all'][q.v % 3] : null, by: 'player', bp: [0.3, 1.5, -1.6], id: 'gal', x: { look: LOOKS[(i * 5 + 3) % LOOKS.length], of: look, made: 'new', over: q.v === 1, it: { k: 'onigiri', n: 1 }, w: 'something' } });
        const yaw = +(o.yaw ?? 0.42), pitch = +(o.pitch ?? 0.14), ty = +(o.ty ?? 1.12), dist = +(o.dist || 4.7) / +(o.zoom || 1); cam.position.set(-Math.sin(yaw) * Math.cos(pitch) * dist, ty + Math.sin(pitch) * dist, -Math.cos(yaw) * Math.cos(pitch) * dist); cam.lookAt(0, ty, 0); PX.v = H / 0.62;
        for (const [j, T] of times.entries()) {
          while (t < T) { t += dt; FX.TIME.value += dt; const a = performance.now(); HEAT.length = 0; D.step(dt, env); ms += performance.now() - a; fr++; for (let h = 0; h < 3; h++) { const e = HEAT.sort((p1, p2) => p2[3] - p1[3])[h]; if (e) HOT.uHot.value[h].set(...e); else HOT.uHot.value[h].w = 0; }
            if (head) { const p = D.headAt(); head.group.position.set(...p.p); head.group.rotation.set(p.r[0], p.r[1], p.r[2], 'YXZ'); head.group.visible = p.show; head.model.setLight(env.light, env.torch); const X = p.x || {}; D.dress(head.model); head.update(dt, { ad: { f: 'head', m: q.k, c: 1, g: X.g || 0 }, expr: X.expr || ['neutral', 0], look: X.look || [0.3, 1.5, -1.6], speech: X.say ? 1 : 0, uncon: !!X.dark, yaw: 0 }, { worldPos: head.group.position }); } }
          r.render(scene, cam); const cx = kinds ? j : i % cols, cy = kinds ? i : Math.floor(i / cols); x.drawImage(r.domElement, cx * W, cy * (H + cap));
          x.fillStyle = '#ffd070'; for (const [p, ts] of sparks) if (D.t - ts < 0.25) { const v = new THREE.Vector3(...p).project(cam); for (let s = 0; s < 6; s++) x.fillRect(cx * W + (v.x + 1) * W / 2 + (Math.random() - 0.5) * 16, cy * (H + cap) + (1 - v.y) * H / 2 + (Math.random() - 0.5) * 16, 2, 2); }
          x.fillStyle = '#e8d8b8'; x.fillText(kinds ? `${q.k} ${q.fn || ''} ${q.v} ${t.toFixed(1)}/${q.dur}` : q.k, cx * W + 4, cy * (H + cap) + H + 2);
        }
        notes.push(`${q.k}/${q.fn}/${q.v}: made in ${tb.toFixed(0)} ms, ${(ms / Math.max(1, fr)).toFixed(2)} ms a frame, ${r.info.render.triangles} triangles, ${r.info.render.calls} calls`);
      } catch (e) { console.error(q.k + '/' + q.fn + ': ' + (e.stack || e)); } if (head) head.dispose(); if (D) D.dispose();
    }
    r.dispose(); return { url: S.toDataURL('image/png'), notes };
  }, { TAB, kinds, o });
  const file = path.join(out, (o.tag || (kinds ? kinds.join('-') : 'all')) + '.png'); fs.writeFileSync(file, Buffer.from(res.url.split(',')[1], 'base64')); console.log(file, ((Date.now() - t00) / 1000).toFixed(1) + ' s'); if (!o.quiet) console.log(res.notes.join('\n'));
}
if (errors.length) console.log('console:\n' + [...new Set(errors)].slice(0, 14).map((e) => e.slice(0, 900)).join('\n'));
await browser.close(); process.exit(0);
