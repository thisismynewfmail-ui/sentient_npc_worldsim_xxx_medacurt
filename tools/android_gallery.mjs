// Pictures of the androids, for checking how they are drawn (web/js/android/) without a running world.
//
//   node tools/android_gallery.mjs [--sheet nandroid,fembot,basic,labor,tracked,errand,quality,mixed,faces,poses,heads,parts,clothes,machines,
//        work,walk]
//        [--key rosemary] [--q 5] [--view front|three|side|back|spin] [--zoom 1.6] [--bare] [--cells cells.json]
//        [--out <dir>] [--port 8819] [--data <dir>]
//
// Every sheet is one PNG: the twenty models of a class; one model at every quality; heads on other people's bodies; a face
// through its expressions; what a body does.  --key draws one model of the class alone, large, from four sides; --cells takes
// your own list: [{"label", "head", "body", "outfit", "state", "yaw", "cam": "full"|"bust"|"head", "secs"}] (looks as
// sentient/androids/parts.py look writes them).  Starts the server on its own port (the client needs its registry) and opens
// the client in headless Chromium.  Browser console errors are printed at the end.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';

const { chromium } = createRequire(import.meta.url)('playwright');   // the preinstalled Playwright (found via NODE_PATH)
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => { if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a; }, []));
const ROOT = path.dirname(path.dirname(new URL(import.meta.url).pathname)), port = +(args.port || 8819);
const data = path.resolve(args.data || path.join(os.tmpdir(), 'sentient_android_gallery')), out = path.resolve(args.out || path.join(data, 'androids'));
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`, sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const srv = spawn('python3', ['main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'] });
let log = ''; srv.stdout.on('data', (d) => { log += d; }); srv.stderr.on('data', (d) => { log += d; });
process.on('exit', () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } });
let up = false;
for (let i = 0; i < 150 && !up; i++) { try { await (await fetch(base + '/api/state')).json(); up = true; } catch (e) { await sleep(200); } }
if (!up) throw new Error('the server did not start:\n' + log.slice(-3000));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-watchdog'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 800 } }), errors = [];
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.text()); });
page.on('pageerror', (e) => errors.push(String(e.stack || e)));
await page.addInitScript(() => { try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ } });   // (the 18+ notice: accepted)
await page.goto(base + '/');
await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 120000 });

for (const sheet of String(args.cells ? 'cells' : args.sheet || 'nandroid,fembot,basic,labor,tracked').split(',')) {
  const own = args.cells ? JSON.parse(fs.readFileSync(args.cells, 'utf8')) : null, t0 = Date.now();
  const url = await page.evaluate(async ({ sheet, own, o }) => {
    const THREE = await import('/lib/three.module.min.js'), { HumanModel } = await import('/js/models.js'), D = await import('/js/android/designs.js'), M = await import('/js/android/model.js'), F = await import('/js/person.js');
    const g0 = '777777700000', zoom = +(o.zoom || 1.6), q = o.q === undefined ? 5 : +o.q, V = { front: Math.PI, three: Math.PI + 0.62, side: Math.PI / 2, back: 0 }, hexs = '0123456789abcdef';
    const gene = (n) => { let s = ''; let a = (n * 2654435761) >>> 0; for (let i = 0; i < 12; i++) { a = (Math.imul(a ^ (a >>> 13), 1274126177) + 12345) >>> 0; s += hexs[i < 7 ? 4 + (a % 8) : a % 16]; } return s; };
    const NB = { nandroid: { outer_top: { k: 'cloth:nandroid_maid', col: '#7083cc', q: 1 }, hat: { k: 'cloth:maid_headband', col: '#f4f1ea', q: 1 }, feet_outer: { k: 'cloth:nandroid_shoes', col: '#4450a4', q: 1 } } };
    const cell = (c, m, x = {}) => ({ label: (D.KEYS[c][m] || '') + (x.note ? ' ' + x.note : ''), head: D.lookOf(c, m, 'head', x.q ?? q, x.g || g0), body: x.body === null ? null : x.body || D.bodyOf(c, m, x.q ?? q, x.g || g0), outfit: o.bare ? {} : x.outfit || NB[c] || {}, ...x });
    const K = (c, k) => D.KEYS[c].indexOf(k); let cells = own, cols = 10, cam = 'full', cw = 150, ch = 300;
    if (!cells) {
      const cls = D.CLASSES.includes(sheet);
      const go = o.anim || o.speed ? { state: { anim: o.anim || 'walk', speed: +(o.speed || 0), mv: [+(o.speed || 0), 0], expr: ['content', 0.4], ad: { c: 1, f: 'whole', l: 'track', sp: { ld: 1, um: 1 } } } } : {};
      if (cls && o.key && String(o.key).includes(',')) { cells = String(o.key).split(',').map((k) => cell(sheet, K(sheet, k), { yaw: V[o.view || 'three'], secs: +(o.secs || 1.2), ...go })); cols = 5; cw = 220; ch = 300; }
      else if (cls && o.key) { const m = K(sheet, o.key); cells = ['front', 'three', 'side', 'back'].map((v) => cell(sheet, m, { note: v, yaw: V[v], secs: +(o.secs || 1.2), ...go })); cols = 4; cw = 230; ch = 420; }
      else if (cls) cells = D.KEYS[sheet].map((k, i) => cell(sheet, i, { yaw: V[o.view || 'three'], g: o.genes ? gene(i + 3) : g0, secs: +(o.secs || 1.2), ...go }));
      else if (sheet === 'quality') { cells = []; for (const [c, k] of [['nandroid', 'marigold'], ['fembot', 'aurora'], ['basic', 'abacus'], ['labor', 'hauler']]) for (const e of [5, 4, 3, 2, 1]) cells.push(cell(c, K(c, k), { q: e, note: 'q' + e, yaw: V.three, outfit: {} })); }
      else if (sheet === 'mixed') { const L = D.lookOf, B = (c, k, q2, on) => L(c, K(c, k), 'torso', q2, g0) + on.map(([s, c2, k2, q3]) => '+' + L(c2, K(c2, k2), s, q3, g0)).join(''), full = (c, k, qq = 5) => D.bodyOf(c, K(c, k), qq, g0);
        cells = [{ label: 'a maid with a labour arm', head: L('nandroid', 0, 'head', 5), body: B('nandroid', 'clementine', 5, [['l_arm', 'nandroid', 'clementine', 5], ['r_arm', 'labor', 'hauler', 4], ['l_leg', 'nandroid', 'clementine', 5], ['r_leg', 'nandroid', 'clementine', 5]]), outfit: NB.nandroid }, { label: 'fembot head, military body', head: L('fembot', 0, 'head', 5), body: full('labor', 'sentry', 4) }, { label: 'maid on a Basic', head: L('nandroid', 2, 'head', 4), body: full('basic', 'abacus', 3) }, { label: 'maid on a sweeper', head: L('nandroid', 1, 'head', 2), body: full('tracked', 'sweeper', 3) },
          { label: 'hopping', head: L('fembot', 3, 'head', 3), body: B('fembot', 'chromia', 3, [['l_arm', 'fembot', 'chromia', 2], ['r_leg', 'fembot', 'mirelle', 2]]), state: { ad: { l: 'hop', c: 1 }, speed: 0.6 }, secs: 2.35 }, { label: 'crawling', head: L('nandroid', 5, 'head', 2), body: B('nandroid', 'winifred', 2, [['l_arm', 'nandroid', 'winifred', 1], ['r_arm', 'basic', 'zero', 2]]), state: { ad: { l: 'crawl', c: 1 }, speed: 0.2 }, secs: 2.4 }, { label: 'legs that do not match', head: L('basic', 12, 'head', 4), body: B('basic', 'helio', 4, [['l_arm', 'basic', 'helio', 3], ['r_arm', 'basic', 'tinman', 2], ['l_leg', 'labor', 'ironclad', 3], ['r_leg', 'basic', 'helio', 3]]) }, { label: 'a Basic head on a fembot', head: L('basic', 2, 'head', 4), body: full('fembot', 'juno', 4) }].map((c) => ({ yaw: V.three, ...c })); cols = 8; }
      else if (sheet === 'faces') { const ex = ['neutral', 'content', 'happy', 'curious', 'surprised', 'worried', 'scared', 'sad', 'crying', 'angry', 'disgusted', 'proud', 'bored', 'blushing', 'playful', 'pain', 'scream', 'sleepy', 'dreamy', 'gasp'], c = o.cls || 'nandroid', m = o.key ? K(c, o.key) : 0; cells = ex.map((e) => cell(c, m, { note: e, label: e, state: { expr: [e, 1], ad: { c: 1 } }, cam: 'head', yaw: V[o.view || 'front'], secs: 1.4 })); cw = ch = 200; cols = 5; }
      else if (sheet === 'poses') { const A = ['idle', 'sweep', 'dust', 'read', 'curtsey', 'beg', 'carry', 'fit', 'cower', 'cheer'], c = o.cls || 'nandroid', m = o.key ? K(c, o.key) : 0; cells = [...A.map((a) => cell(c, m, { label: a, state: { anim: a, ad: { c: 1 }, expr: [{ beg: 'worried', cheer: 'happy', cower: 'scared', read: 'content', curtsey: 'blushing' }[a] || 'content', 0.9] }, secs: a === 'curtsey' ? 1.2 : 2.4, yaw: V.three })), ...['hands_clasped', 'arms_behind_back', 'thinking', 'shy', 'hands_on_hips', 'hug_self', 'arms_crossed', 'wave'].map((p) => cell(c, m, { label: p, state: { pose: p, ad: { c: 1 }, expr: ['content', 0.8] }, yaw: V.three, secs: 1.5 })), cell(c, m, { label: 'sitting', state: { sit: 1, ad: { c: 1 }, expr: ['content', 0.8] }, yaw: V.three, secs: 1.5 }), cell(c, m, { label: 'running', state: { anim: 'run', speed: 4, mv: [4, 0], ad: { c: 1 }, expr: ['scared', 1] }, yaw: V.side, secs: 1.6 }), cell(c, m, { label: 'the prod', state: { ad: { c: 1, g: 0.9 }, expr: ['seized', 1] }, yaw: V.three, secs: 1.3 }), cell(c, m, { label: 'dark', state: { ad: { c: 0 }, uncon: 1 }, yaw: V.three, secs: 3 })]; cols = 11; }
      else if (sheet === 'heads') { cells = []; for (const c of D.CLASSES) D.KEYS[c].forEach((k, i) => cells.push(cell(c, i, { body: null, cam: 'head', yaw: V[o.view || 'three'], outfit: {}, label: k }))); cw = ch = 150; cols = 20; }
      else if (sheet === 'clothes') { const cl = window.__boot.reg.clothes, keys = Object.keys(cl).filter((k) => ['outer_top', 'jacket', 'outer_bottom', 'hat', 'face'].includes(cl[k].slot) && (!o.key || k.includes(o.key))), c = o.cls || 'fembot'; cells = keys.slice(+(o.from || 0), +(o.from || 0) + 60).map((k, i) => cell(c, o.model ? +o.model : c === 'fembot' ? 19 : 11, { label: k, yaw: V.three, outfit: { [cl[k].slot]: { k: 'cloth:' + k, col: (window.__boot.reg.palettes[cl[k].pal] || ['#7a8a9a'])[i % 3] || '#7a8a9a', col2: '#c8b060', q: 1, pat: (cl[k].pat || ['solid'])[0] } } })); cols = 15; cw = 120; ch = 240; }
      else if (sheet === 'work') { const A = ['wipe', 'stamp', 'water', 'stoke', 'make_bed', 'reach_up', 'offer', 'point', 'fret', 'jump'], c = o.cls || 'nandroid', m = o.key ? K(c, o.key) : 0; cells = A.map((a) => cell(c, m, { label: a, state: { anim: a, ad: { c: 1, f: 'whole', l: 'walk' } }, yaw: V[o.view || 'three'], secs: a === 'jump' ? 0.5 : 1.35 })); cw = 200; ch = 330; }
      else if (sheet === 'walk') {
        // a stride, seen from the side; the same from behind; a run; setting off, going on, and stopped
        const c = o.cls || 'nandroid', m = o.key ? K(c, o.key) : 0, st = (v, x = {}) => ({ anim: v > 0.2 ? 'walk' : 'idle', speed: v, mv: [v, 0], ad: { c: 1, f: 'whole', l: 'walk' }, ...x }), F2 = (n, v, view, t0, dt) => Array.from({ length: n }, (_, i) => cell(c, m, { state: st(v), yaw: V[view], secs: t0 + i * dt, note: view + ' ' + (t0 + i * dt).toFixed(2) }));
        cells = [...F2(10, 1.35, 'side', 2.0, 0.09), ...F2(10, 1.35, 'back', 2.0, 0.09), ...F2(10, 3.8, 'side', 2.0, 0.06), ...F2(4, 1.35, 'side', 0.12, 0.2), ...[0.1, 0.3, 0.5, 0.8, 1.3, 2].map((t) => cell(c, m, { state: st(1.35), then: st(0), at: 2.2, yaw: V.side, secs: 2.2 + t, note: 'stopped ' + t }))]; cols = 10; cw = 150; ch = 290;
      }
      else if (sheet === 'machines') { const at = Object.fromEntries((window.__boot.reg.androids.machines || []).map((m) => [m.k, m.at])), MA = await import('/js/android/machines.js'), H = o.heads === 'doll' ? [['nandroid', 1], ['fembot', 5], ['nandroid', 7], ['fembot', 11], ['nandroid', 12], ['fembot', 2], ['nandroid', 4]] : [['nandroid', 1], ['basic', 4], ['fembot', 5], ['labor', 2], ['nandroid', 7], ['basic', 9], ['fembot', 11], ['labor', 8], ['basic', 13], ['nandroid', 12]]; let n = 0; cells = [];
        for (const k of MA.KINDS.filter((e) => !o.key || String(o.key).split(',').some((q) => e.includes(q)))) for (let v = 0; v < +(o.each || 2); v++) { const h = H[n++ % H.length], P = (c, m, s2, e) => D.lookOf(c, m, s2, e, gene(n + m)); cells.push({ label: k + (at[k] ? '' : ''), machine: k, seed: 3 + v * 4, yaw: V[o.view || 'three'], head: at[k] && !(v && o.empty) ? D.lookOf(h[0], h[1], 'head', 3 + (n % 3), g0) : null, at: at[k],
          items: k === 'limb_bin' || k === 'limb_heap' ? Array.from({ length: 9 }, (_, i) => P(D.CLASSES[(i * 3 + v) % 4], (i * 7 + v * 3) % 20, v ? ['l_leg', 'r_leg'][i % 2] : ['l_arm', 'r_arm'][i % 2], 1 + (i + v) % 5)) : k === 'body_stand' && !(v && o.empty) ? [D.bodyOf(v ? 'fembot' : 'nandroid', 3 + v, 3, g0).split('+').slice(0, 4).join('+')] : [] }); }
        cols = 8; cw = 150; ch = 190; }
      else if (sheet === 'parts') { cells = []; for (const c of D.CLASSES) for (const s of ['r_arm', 'r_leg']) { if ((c === 'tracked' || c === 'errand') && s === 'r_leg') continue; D.KEYS[c].forEach((k, i) => cells.push({ label: k, part: D.lookOf(c, i, s, q, g0) })); } cols = 20; cw = 90; ch = 190; }
    }
    if (o.cw) cw = +o.cw; if (o.ch) ch = +o.ch; if (o.cols) cols = +o.cols;
    const CW = Math.round(cw * zoom), CH = Math.round(ch * zoom), cv = document.createElement('canvas'); cv.width = CW; cv.height = CH;
    const r = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true }); r.outputColorSpace = THREE.SRGBColorSpace;
    const scene = new THREE.Scene(); scene.background = new THREE.Color(o.bg || 0x6f7264); const L = F.PERSON_LIGHT; L.uSunDir.value.set(-0.42, 0.78, 0.46).normalize(); L.uDirect.value = +(o.sun || 0.72);
    const cap = 16, S = document.createElement('canvas'); S.width = CW * Math.min(cols, cells.length); S.height = (CH + cap) * Math.ceil(cells.length / cols); const x = S.getContext('2d'); x.fillStyle = '#2a2b28'; x.fillRect(0, 0, S.width, S.height); x.font = '11px sans-serif'; x.fillStyle = '#e8e4d8';
    const camera = new THREE.PerspectiveCamera(24, CW / CH, 0.05, 60);
    for (const [i, c] of cells.entries()) {
      let m = null, err = null;
      try {
        if (c.machine) {
          const MA = await import('/js/android/machines.js'), a = MA.stand(c.machine, { seed: c.seed, occ: !!c.head, cls: c.head ? c.head[0] : '', items: c.items, model: 'MARIGOLD' }), g = new THREE.Group(), hd = c.head ? M.loose(c.head, null, { on: 1 }) : null; g.add(a.group); g.rotation.y = c.yaw; if (hd) { hd.group.position.set(c.at[0], c.at[1], -c.at[2]); g.add(hd.group); } a.step(0.4, { light: 1, level: +(o.level || 0) }); a.step(6, { light: 1, level: +(o.level || 0) }); scene.add(g);
          m = { group: g, dispose() { if (hd) hd.dispose(); a.dispose(); } }; const top = Math.max(a.h, c.head ? c.at[1] + 0.5 : 0.8), d = Math.max(top * 1.12, 1.25); camera.position.set(0, d * 0.95, d * 2.75); camera.lookAt(0, top * 0.48, 0);
        } else if (c.part) { const p = M.loose(c.part, null, { on: 1 }); m = { group: p.group, dispose: p.dispose }; const h = Math.max(p.size[1], 0.3); p.group.rotation.y = Math.PI + 0.7; camera.position.set(0, p.mid, h * 2.7); camera.lookAt(0, p.mid, 0); scene.add(m.group); }
        else {
          m = new HumanModel({ android: 1, sex: 'f', age: 30, seed: i * 37 + 5, head: c.head, body: c.body, outfit: c.outfit || {}, dirt: c.dirt || 0 }); scene.add(m.group); const yaw = c.yaw ?? V.three; m.group.rotation.y = yaw; m.setLight(+(o.light || 1), 0);
          const ahead = yaw === 0 || yaw === Math.PI / 2, thing = !c.body, st = { anim: 'idle', expr: ['content', 0.5], speed: 0, yaw, ad: { c: 1, ...(thing ? { f: 'head', m: 'android_rack' } : {}) }, ...(c.state || {}) }, H = m.dims.H, cm = c.cam || cam;
          const face = [Math.sin(0) * 0, H * 0.86, 4], look = c.look || (cm === 'head' ? [0, H - m.head.h * 0.5 * m.s, 4] : face);
          for (let t = 0; t < (c.secs || 1.2); t += 1 / 30) m.update(1 / 30, { ...st, ...(c.then && t >= c.at ? c.then : {}), ...(ahead && !c.look ? {} : { look }) }, { worldPos: new THREE.Vector3(0, 0, 0) });
          if (cm === 'head') { m.group.updateMatrixWorld(true); const p = m.j.head.localToWorld(new THREE.Vector3(0, m.head.h * 0.5, 0)), d = m.head.h * m.s * (c.dist || 3.9); camera.position.set(p.x, p.y + 0.03, p.z + d); camera.lookAt(p.x, p.y, p.z); }
          else if (m.dims.frame) { const [a, b] = m.dims.frame, d = (b - a) * 2.5; camera.position.set(0, (a + b) / 2 + d * 0.06, d); camera.lookAt(0, (a + b) / 2, 0); }
          else { const W = m.P.torso && m.P.torso.tracked ? 1.5 : 1, hh = Math.max(1.3, H * 1.12) * W; camera.position.set(0, hh * 0.56, hh * 2.5); camera.lookAt(0, hh * 0.47, 0); }
        }
        camera.updateProjectionMatrix(); r.render(scene, camera); x.drawImage(cv, (i % cols) * CW, Math.floor(i / cols) * (CH + cap));
      } catch (e) { err = e; console.error(c.label + ': ' + (e.stack || e)); }
      x.fillStyle = err ? '#ff6a5a' : '#e8e4d8'; x.fillText(String(c.label || '').slice(0, 34), (i % cols) * CW + 4, Math.floor(i / cols) * (CH + cap) + CH + 12);
      if (m) { scene.remove(m.group); m.dispose(); }
    }
    r.dispose(); return S.toDataURL('image/png');
  }, { sheet, own, o: args });
  const file = path.join(out, sheet + (args.key ? '_' + String(args.key).slice(0, 24).replace(/,/g, '-') : '') + (args.tag ? '_' + args.tag : '') + '.png');
  fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64')); console.log(file, ((Date.now() - t0) / 1000).toFixed(1) + ' s');
}
if (errors.length) console.log('console:\n' + [...new Set(errors)].slice(0, 12).map((e) => e.slice(0, 700)).join('\n'));
await browser.close(); process.exit(0);
