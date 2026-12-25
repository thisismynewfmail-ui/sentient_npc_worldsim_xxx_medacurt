// The devices gallery v2 (CLIENT 10.2, plan WP-27): pictures of every Hollow device kind the browser can draw, made with
// the game's own modules and no game server - the real hub (hollow/index.js: the device manager v2, the crowd of stand-ins,
// tethers, effects) over a tiny world whose blocks (floors, walls, every anchor block) the game's own terrain code draws
// (world.js: chunk mesher, painted tiles, shader), people placed and posed the game's way (a held woman is a HumanModel in
// pose 'hold' with her kind's hold.k from poses.js, at the kind's seat or carried slot frame, her device's per-slot extras
// composed into her hold, entities.js's order: compose, place, the crowd's radius, light, pose), the panel from the
// server's own spec.
//
//   node tools/hollow_devices_gallery.mjs [--out <dir>] [--kinds <kinds|deck1|deck2|deck3|every|old|new|live|all>]
//        [--sheets device,row,fx,panel,all] [--size 512x384] [--compare <previous out dir>] [--gpu auto|on|off] [--port 8831]
//        [--dry-run] [--review <report.json>] [--help]
//
// --kind is read as --kinds. --gpu: auto (the default) draws on this machine's GPU when the browser gets one, else on
// SwiftShader; on, a GPU or nothing; off, SwiftShader (for --compare against a software run's pictures). Writes into the out
// dir (never inside the repository: CLIENT 10.1 - refused with exit 2; no --out: os.tmpdir()/hollow_devices_gallery, printed):
//   <kind>.png          12 cells (3 x 4): occupied by day / in a hive night / night from another side; empty at night; the
//                       working state up close (demo.st2, else demo.st); stand-ins at night (people removed: the crowd draws
//                       the tile's lk looks); occupied at 30 m and at 70 m (the tier printed: L1, the beacons); close look by
//                       day and at night (attachments); the hive's power failing (pw 0.1); a chore (a true-form Wright at the
//                       kind's first service point, tend set: person.js poses it - with chores.js when it is on the tree; a
//                       kind whose service table names no point has none to work at: the Wright watches, its arms down)
//   rows_<kind>.png     batched kinds: eight in a row (the batch path) with stand-ins, down the row from 4 m and from 40 m,
//                       the frame's draw calls printed in the cell
//   together.png        every kind asked for on one ring, occupied, the camera back until all are in view: D.update and a
//                       whole frame timed with all of them built
//   fx.png              every effect of CLIENT 8.2 (and the v1 ones drawn at a place), sent through the hub's onFx with the
//                       fields the server sends (hollow_shots_common.mjs EFFECTS): the frame it changes most of all that it
//                       plays, its time in the label, and at the cell's foot its light over the whole of it; a cell in which
//                       nothing is seen of it - nobody draws it here, or it goes no further than the device
//                       does by itself - says so, one whose effect hardly shows says faint
//   panel_<kind>.png    1280 x 860, the panel docked over the device at night, from Devices.panel_spec on a stand-in hive
//                       (tests/hollowstand.py) with a woman held in every place; _failing (bled to the vital floor's soft
//                       mark, the device eased by the framework itself; none for a kind the floor never eases), _empty, and
//                       for a panel v2 spec that has them, opened on the part's own tab, _seq (a sequence mid-way), _lock
//                       (tumblers half-set), _hold (a hold half-full); one that would not come to its state is lost
//   report.json         per kind: first build ms (with its geometry merge), static and far vertices, draws and triangles
//                       near and far (D._drawStats, as test_hollow_factory_client reads them; and the device's groups
//                       rendered alone: renderer.info), shader errors, programs, pixel coverage and glow hue (the Display
//                       Stand's method), the largest glow step over 180 frames of power and state flips, how near the
//                       chore cell's unit brings its hands to a captive, the cells that show someone by the hips with her
//                       head out of the picture, the frame and D.update ms with every kind built, crowd figures, and the automatic gates (CLIENT 10.5 (1)), each pass, FAIL, FLAGGED or not judged
//   index.html          a contact sheet of every picture with its numbers, failures in red
//   review.md           the reader's checklist: the gates, the content gate, a look section per kind, a box per picture made
//                       (every cell, row, panel and effect: CLIENT 10.5); --review <report.json> prints it again from a
//                       run's own numbers, no browser
//   compare.json        with --compare: per cell an 8 x 8 average hash and a 64-bin luminance histogram against the earlier
//                       run; cells more than 10 bits apart are flagged (also in index.html)
// Exit: 0 clean; 1 browser errors, a panel that could not be drawn, or a fatal error; 2 a refused path or word, a shader
// error, or another failed gate (a budget, the coverage, the glow's hue, the light rule, the stand-ins, the unit's hands, an
// effect that threw).
//
// The registry, the women, the Hollow's units, the kinds' rows and the panels come from the server's own code (Python,
// run as PYTHONDONTWRITEBYTECODE=1 python3 -B).
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import * as C from './hollow_shots_common.mjs';

const TOOL = 'hollow_devices_gallery';
const { flags: args } = C.argsOf(TOOL, fileURLToPath(import.meta.url), ['out', 'kinds', 'kind', 'sheets', 'size', 'compare', 'gpu?', 'port', 'dry-run!', 'review']);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// ---------------------------------------------------------------------------------------------- the gates and the review
// The automatic gates (CLIENT 10.5 (1)), from the numbers of report.json alone: each kind's (R.kinds[k].gates), then the
// whole run's (R.gates); all of them returned, a kind's with its name before it. A failed one is the tool's exit code
// (hollow_shots_common.mjs exitOf).
function judge(R) {
  const all = [];
  for (const [k, r] of Object.entries(R.kinds)) {
    const b = r.budget || {}, g = C.gateList();
    r.gates = g.all;
    // (a registry placeholder, kinds_common.js stubKind: its shape is the same near and far and its look nobody's work yet;
    // one the live game builds is a hole in the game, plan 0.4)
    if (r.stub) g(r.live ? false : 'flag', `a placeholder: ${r.live ? 'the server builds this kind in the live game and nobody has drawn it' : 'its wave has not drawn this kind yet'}`);
    // (a batched kind's budget is what it draws in its batch, r.own: alone it draws its own body, a draw or two more)
    const near = r.own ? r.own.near : r.near, far = r.own ? r.own.far : r.far;
    if (r.batch && !r.own) g(null, 'near and far: a batched kind is held to its budget in its batch, and none of its row was drawn');
    else if (near) {
      const nt = near.tris + (near.batched ? near.batchTris : 0);
      g(near.draws <= b.draws && nt <= b.tris, `near (L0, occupied${r.own ? ', in its batch' : ''}): ${near.draws} draws <= ${b.draws}, ${nt} tris <= ${b.tris} (alone: ${near.gpu ? near.gpu.draws + ' draws, ' + near.gpu.tris + ' tris' : '-'})`);
      if (far) {
        const ft = far.tris + (far.batched ? far.batchTris : 0);
        g(far.draws <= b.drawsFar, `far (L1, tier ${far.tier}): ${far.draws} draws <= ${b.drawsFar}`);
        g(r.stub ? null : !nt || ft <= 0.4 * nt + 1, `far triangles ${ft} <= 40 % of near ${nt}${r.stub ? ' (a placeholder has one shape)' : ''}`);
      }
    } else g(false, 'near: the device was not drawn');
    if (typeof r.staticVerts === 'number') g(r.staticVerts <= (b.verts || 20000) && (r.farVerts === null || r.farVerts <= (b.farVerts || 6000)), `static vertices ${r.staticVerts} <= ${b.verts || 20000}, far ${r.farVerts === null ? '-' : r.farVerts} <= ${b.farVerts || 6000}`);
    if (r.pixels) {
      const p = r.pixels;
      g(p.coverage > 0.005, `drawn: ${(p.coverage * 100).toFixed(2)} % of its night cell changes (> 0.5 %)`);
      if (p.declared) g(p.hueDiff <= 25, `glow hue ${p.hue} within 25 degrees of its declared palette ${p.declared} (off by ${p.hueDiff})`);
      else g(null, `glow hue ${p.hue < 0 ? 'none' : p.hue} measured (the light it adds at night; its glow colour ${p.glow}): the kind declares no palette (KIND.palette) to hold it to`);
    }
    if (typeof r.lightStep === 'number') g(r.lightStep <= 0.25, `the light rule: the largest glow step over 180 frames of power and state flips ${r.lightStep} <= 0.25`);
    if (r.standins) { const n = r.standins.drawn.filter((v) => v === 'standin').length; g(n >= r.standins.places, `stand-ins: ${n} crowd figures for ${r.standins.places} occupied places`); }
    if (r.people && r.people.length) {
      const cut = (r.cells || []).filter((c) => c.cut);
      g(cut.length ? 'flag' : true, `no picture shows someone by the hips with her head out of it${cut.length ? ' - but: ' + cut.map((c) => c.label).join(', ') + ' (aim it at the device\'s work or at her face)' : ''}`);
      if (r.detail) g('flag', 'the kind\'s own `detail` points the close look at ' + r.detail + ': the close cells were aimed at her face instead (its owner: aim `detail` at the device\'s work or at her face)');
    }
    if (r.people) g(r.people.every((p) => p.k), `occupants posed by their kind's hold (${r.people.map((p) => p.k + '/' + p.m).join(', ') || 'none'})`);
    if (r.chore) {
      const c = r.chore, what = c.watch ? `no service row: the ${c.caste} watches` : `the ${c.caste} at "${c.job}" (${c.style})`, need = c.watch ? C.HANDS_CLEAR.watch : C.HANDS_CLEAR.row, d = c.watch ? c.near : c.torso;
      if (!c.caste) g(null, 'the unit\'s hands: no unit could be made (see the notes)');
      else {
        if (d === null) g(null, `the unit's hands against a captive: the kind holds nobody (${what})`);
        else g(d >= need, `the unit's hands stay ${d} m from the nearest captive's ${c.watch ? 'body' : 'chest, abdomen and hips'} (>= ${need}): ${what}`);
        if (c.watch) g(c.over <= 0, `the unit's hands stay out of the device (${what}; deepest ${c.over} m inside its boxes)`);
      }
    }
    g(!r.deviceErrors || !r.deviceErrors.length, `no device errors (${(r.deviceErrors || []).slice(0, 3).join('; ') || 'none'})`);
    if (r.firstBuild) g(null, `first build ${r.firstBuild.ms} ms${r.firstBuild.withKg ? ' (with its geometry merge)' : ''}, merges ${r.mergeMs.toFixed(1)} ms: measured, no bound on this machine`);
    all.push(...g.all.map((x) => Object.assign({}, x, { what: k + ': ' + x.what })));
  }
  const g = C.gateList(), S = R.summary;
  R.gates = g.all;
  const hard = R.errors.filter((e) => !e.startsWith('warning') || C.GL_LOST.test(e) || /hollow (build|update|tiles|fx|panel)/.test(e));
  g(!hard.length, `browser errors: ${hard.length}${hard.length ? ' (' + hard.slice(0, 3).join(' | ') + ')' : ''}`, 1);
  g(!S.shaderErrors.length, `shader errors: ${S.shaderErrors.length}${S.shaderErrors.length ? ' (' + S.shaderErrors.slice(0, 2).join(' | ') + ')' : ''}`);
  g(!R.asked.unknown.length && R.asked.kinds.length > 0, `kinds asked for: ${R.asked.kinds.length} drawn${R.asked.unknown.length ? '; not a kind this browser draws, nor a group: ' + R.asked.unknown.join(', ') : ''}`);
  // (a panel is always drawn full and empty; the other states only where it has them, or where the floor eases)
  const panels = Object.entries(R.panels).flatMap(([k, vs]) => Object.entries(vs).map(([v, p]) => Object.assign({ v, name: k + ' ' + v }, p)));
  const lost = [...R.lost, ...panels.filter((p) => !p.ok && (p.broke || p.v === 'full' || p.v === 'empty')).map((p) => `panel ${p.name}: ${p.why}`)];
  g(!lost.length, `pictures: ${Object.keys(R.layouts).length} sheets and ${panels.filter((p) => p.ok).length} panels made${lost.length ? '; lost: ' + lost.join('; ') : ''}`, 1);
  const bare = S.notes.filter((n) => /failed|did not load|the Hollow's units/.test(n));
  g(!bare.length, `the browser's modules and the server's stand-ins (hive, units, panels): ${bare.length ? bare.join('; ') : 'all there'}`, 1);
  if (R.fx) {
    const threw = R.fx.filter((f) => f.error), faint = R.fx.filter((f) => f.faint);
    g(!threw.length, `effects: ${R.fx.length} sent, ${R.fx.filter((f) => f.seen).length} seen on this tree${threw.length ? '; failed: ' + threw.map((f) => f.fx + ' (' + f.error + ')').join('; ') : ''}`);
    if (faint.length) g('flag', `effects that hardly show at their brightest, by night: ${faint.map((f) => f.fx).join(', ')}`);
    const timed = R.fx.filter((f) => typeof f.rises === 'number'), quick = timed.filter((f) => f.rises > 2);
    if (timed.length) g(!quick.length, `the light rule, effects: the light of none rises more than twice in a second${quick.length ? ' - but ' + quick.map((f) => f.fx + "'s, " + f.rises + ' times').join('; ') : ''}`);
  }
  const T = R.together;
  if (T) g(T.built === T.kinds && T.inView === T.kinds ? true : 'flag', `every kind together: ${T.built} of ${T.kinds} built at once, ${T.inView} inside the picture`);
  if (T) g(null, `a frame with ${T.built} kinds built: ${T.frameMs} ms (its updates ${T.stepMs}, D.update ${T.updateMs}) - ${S.frameNote}`);
  if (R.compare) { const n = R.compare.filter((c) => c.flagged && c.flagged.length).length; g(n ? 'flag' : true, `changed since the earlier run (--compare): ${n} of ${R.compare.length} pictures`); }
  return [...g.all, ...all];
}

// The review (CLIENT 10.5; the content gate and the look's common lines: hollow_shots_common.mjs), and the contact sheet
const LOOK = [...C.LOOK,
  'the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)',
  'night lit only by lumen, the device\'s own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)',
];
const CELL_CHECKS = {
  'occupied - day': 'silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed',
  'occupied - hive night': 'lit by lumen and its own glow only; glows soft; the occupant legible',
  'occupied - night, another side': 'no limb through the device from the other side; the back of the device as grown as its front',
  'empty - night': 'the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)',
  'working state': 'the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing',
  'stand-ins at night': 'a crowd figure in every occupied place, in the device\'s pose, garment colours over torso and hips; agrees with the live cell',
  'occupied - 30 m': 'the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place',
  'occupied - 70 m': 'the beacons give the device\'s light (no pop to nothing); nothing floating',
  'close look - day': 'the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no intimate part touched; a seat pad dressed',
  'close look - night': 'the same at night; glows soft, no lone specks',
  'hive power failing': 'dim and faltering, never strobing (compare with the night cell)',
  'a chore': 'the unit outside the device, turned to its work; ' + C.HAND_RULE + '; nothing of it through the device',
  'watching': 'the unit stands beside the device and only watches, its arms down: no hand raised toward her or the device (the kind names no point to work at)',
};
// (the states only a panel v2 with the part for them is drawn in)
const NO_PART = { seq: 'no sequence in this panel', lock: 'no glyph lock with tumblers to set in this panel', hold: 'no hold-to-confirm key offered in this panel' };
const panelFile = (k, v) => 'panel_' + k + (v === 'full' ? '' : '_' + v) + '.png';
const ROW_CHECK = 'the row reads as one grown hall furniture, every place\'s figure in the device\'s pose and dressed (torso and hips in garment colours), no seam or gap between the devices, their light even';
const PANEL_CHECKS = {
  full: 'every occupant\'s name, state and gauges', failing: 'her failing vital in plain words, her gauges those of such a body, the device eased',
  empty: 'says nobody is held; nothing offered for an empty place', seq: 'a sequence mid-way: done, running with its progress, locked with the reason',
  lock: 'the glyph lock with half its tumblers set', hold: 'a hold-to-confirm half full',
};
// (every kind something was made of: --sheets row or panel alone makes no device sheet)
const kindsOf = (R) => R.asked.kinds.filter((k) => R.kinds[k] || R.rows[k] || Object.keys(R.panels[k] || {}).length);
function reviewMd(R) {
  const L = C.reviewHead('The devices gallery', { when: R.when, tree: R.tree, gpu: R.summary.frameNote, out: R.out });
  L.push(...C.reviewGates(R.gates, '## The automatic gates (the whole run; each kind\'s own are in its section)'), ...C.reviewContent());
  for (const k of kindsOf(R)) {
    const r = R.kinds[k] || null, rows = R.rows[k] || null, panels = Object.entries(R.panels[k] || {});
    const made = panels.filter(([, p]) => p.ok).map(([v]) => v);
    L.push(`## ${k}${R.labels[k] ? ' - ' + R.labels[k] : ''}`, '');
    L.push('Pictures: ' + [r && k + '.png', rows && `rows_${k}.png`, ...made.map((v) => panelFile(k, v))].filter(Boolean).map((f) => '`' + f + '`').join(', '), '');
    if (r) {
      if (r.stub) L.push('A placeholder (its wave has not drawn this kind yet): its look and its cells stay unticked until it is drawn.', '');
      L.push(...C.reviewGates(r.gates || [], '### The automatic gates'));
      L.push('### The look', '', ...LOOK.map(C.box), '', `### The cells (\`${k}.png\`)`, '');
      for (const c of r.cells || []) {
        const key = Object.keys(CELL_CHECKS).find((x) => c.label.includes(x));
        L.push(C.box(`${c.label}${key ? ': ' + CELL_CHECKS[key] : ''}${c.bad ? ' (flagged by the tool)' : ''}${c.cut ? ' (flagged by the tool: her hips in the middle of it, her head out of it)' : ''}`));
      }
      L.push('');
    }
    if (rows) L.push(`### The row (\`rows_${k}.png\`)`, '', ...(R.layouts[`rows_${k}.png`] || { labels: [] }).labels.map((l) => C.box(`${l}: ${ROW_CHECK}`)), '');
    if (panels.length) {
      L.push('### The panel', '');
      for (const v of made) L.push(C.box(`\`${panelFile(k, v)}\`: legible at 1280 x 860 - sections, gauges, the disabled reasons; ${PANEL_CHECKS[v]}; every string within the boundaries`));
      for (const [v, p] of panels) if (!p.ok) L.push(`- not made: \`${panelFile(k, v)}\` - ${p.why}`);
      L.push('');
    }
  }
  if (R.together) L.push('## Every kind together (`together.png`)', '', C.box('each kind reads apart from the others and all as one factory; every occupied place has its figure; no device missing, floating or through another'), '');
  if (R.fx && R.fx.length) {
    L.push('## The effects (`fx.png`)', '');
    for (const f of R.fx) {
      const what = `${f.fx}${f.kind ? ' (' + f.kind + ')' : ''}`;
      L.push(f.seen ? C.box(`${what}${f.faint ? ', which hardly shows' : ''}: it reads as what it is, soft, nowhere clipped to white; its light (the line at the foot of its cell) goes up and down as a ramp; within the content gate`) : `- nothing seen of it on this tree: ${what}`);
    }
    L.push('');
  }
  if (R.compare) {
    L.push('## Changed since the earlier run (--compare)', '');
    const fl = R.compare.filter((c) => c.flagged && c.flagged.length);
    if (!fl.length) L.push('No cell moved more than 10 bits.'); else for (const c of fl) L.push(C.box(`${c.file}: ${c.flagged.join('; ')} - look again`));
    L.push('');
  }
  return L.join('\n') + '\n';
}
function indexHtml(R) {
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const H = [`<!DOCTYPE html><html><head><meta charset="utf-8"><title>hollow devices gallery</title><style>
body{background:#111;color:#ddd;font:13px monospace;margin:16px} h2{color:#cfe8d0;margin:22px 0 6px} .bad{color:#ff7070} .ok{color:#8fe08f}
img{max-width:100%;border:1px solid #333} table{border-collapse:collapse} td{padding:2px 8px;border-bottom:1px solid #222;vertical-align:top}</style></head><body>`];
  H.push(`<h1>The devices gallery</h1><p>${esc(R.when)} - ${esc(R.tree)} - ${esc(R.summary.frameNote)}${R.summary.notes.length ? '<br>' + R.summary.notes.map(esc).join('<br>') : ''}</p>`);
  const flagged = new Set((R.compare || []).flatMap((c) => (c.flagged || []).map((l) => c.file + '|' + l)));
  const table = (gates) => { H.push('<table>'); for (const g of gates) H.push(`<tr><td class="${g.ok === false ? 'bad' : g.ok === true ? 'ok' : ''}">${C.gateWord(g)}</td><td>${esc(g.what)}</td></tr>`); H.push('</table>'); };
  table(R.gates);
  for (const k of kindsOf(R)) {
    const r = R.kinds[k] || {};
    H.push(`<h2 id="${esc(k)}">${esc(k)}${R.labels[k] ? ' - ' + esc(R.labels[k]) : ''}</h2>`);
    table(r.gates || []);
    const cmp = (R.compare || []).find((c) => c.file === k + '.png');
    if (cmp && cmp.flagged && cmp.flagged.length) H.push(`<p class="bad">changed since the earlier run: ${cmp.flagged.map(esc).join('; ')}</p>`);
    if (R.kinds[k]) H.push(`<img src="${esc(k)}.png" loading="lazy">`);
    if (R.rows[k]) H.push(`<img src="rows_${esc(k)}.png" loading="lazy">`);
    for (const v of Object.keys(R.panels[k] || {})) if (R.panels[k][v].ok) H.push(`<img src="${esc(panelFile(k, v))}" loading="lazy" style="max-width:640px">`);
  }
  if (R.fx) H.push('<h2>effects</h2><img src="fx.png" loading="lazy">');
  if (R.together) H.push('<h2>every kind together</h2><img src="together.png" loading="lazy">');
  if (flagged.size) H.push('<h2 class="bad">changed cells (--compare)</h2><p>' + [...flagged].map(esc).join('<br>') + '</p>');
  H.push('</body></html>');
  return H.join('\n');
}
if (args.review) C.reviewOnly(args.review, judge, reviewMd);

// ---------------------------------------------------------------------------------------------- output paths (CLIENT 10.1)
// Everything this tool writes goes into its out dir, outside the repository (hollow_shots_common.mjs: this checkout, the
// main one, every other worktree) - else exit 2 with a one-line reason, before anything is written. With no --out it
// writes to os.tmpdir()/hollow_devices_gallery and says so; --dry-run prints the paths and stops.
const out = path.resolve(args.out || path.join(os.tmpdir(), TOOL));
C.guardPaths(TOOL, ROOT, [['out dir', out]]);
const GPU = C.parseGpu(args.gpu);
if (GPU.error) C.refuse(TOOL, GPU.error);
const SHEETS = C.namesOf(TOOL, 'sheets', args.sheets, ['device', 'row', 'fx', 'panel', 'all']) || ['all'];
console.log('out: ' + out);
if (args['dry-run']) process.exit(0);
fs.mkdirSync(out, { recursive: true });
const port = +(args.port || 8831);
const [CW, CH] = String(args.size || '512x384').split('x').map((v) => Math.max(160, Math.min(1600, Math.floor(+v || 0)))).concat([384]).slice(0, 2);
const wantSheet = (s) => SHEETS.includes('all') || SHEETS.includes(s);
const KINDS_ARG = args.kinds || args.kind || 'all';
const COMPARE = args.compare ? path.resolve(args.compare) : null;

// ---------------------------------------------------------------------------------------------- the server's data (Python)
// The block registry, the clothes and items, four women (appearance and the tile look the server derives from it,
// devices.look_of_app) and four of the Hollow's units in their true forms (a Wright, a Drone, a Keeper, the Cantor), every
// kind's KindSpec row (deck, slots, live, crowned), and per kind a stand-in hive's device with a woman held in each place:
// the server's own hold snapshot for each place (Devices.snap) and the panel (Devices.panel_spec) full, failing (a woman bled
// to the vital floor's soft mark, eased by the framework itself: failing_hold) and empty.
const PY = C.PY_FAILING + C.PY_TABS + String.raw`
import json, os, random, sys, traceback
ROOT = sys.argv[1]
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
notes = []
out = {"notes": notes}
from sentient.world import blocks as B
from sentient.items import clothing as C
from sentient.items import items as I
out["blocks"] = B.client_registry()
out["clothes"] = C.client_templates()
out["items"] = I.client_registry()
from sentient.life.npc import make_npc, NPC
from sentient.hollow import devices as D, kindspec as KS
rng = random.Random(7)
women = []
for i, (cult, age) in enumerate([("neo", 24), ("elder", 31), ("hearth", 37), ("neo", 42)]):
    d = make_npc(rng, "g%d" % i, None, None, culture=cult, sex="f", age=age, wealth_tier=2)
    app = NPC(d).appearance()
    women.append({"app": app, "look": D.look_of_app(app), "name": d["name"]})
out["women"] = women
units = {}
try:
    from sentient.hollow.units import make_alien
    hv = {"id": "g1", "alien_name": "the choir"}
    for caste in ("wright", "drone", "keeper", "cantor"):
        d = make_alien(random.Random(11 + len(caste)), "u_" + caste, hv, caste, "neo", None, 4242)
        units[caste] = NPC(d).appearance()
except Exception as e:
    notes.append("the Hollow's units: %r" % (e,))
out["units"] = units
kinds = {}
for k, r in KS.SPECS.items():
    kinds[k] = {"label": r.get("label"), "deck": [int(x) for x in (r.get("deck") or ())], "slots": int(r.get("slots") or 0),
                "live": bool(KS.live(k)), "pose": r.get("pose"), "crowned": bool(r.get("crowned")),
                "describe": r.get("describe"), "server": k in D.KINDS}
out["kinds"] = kinds
panels, snaps = {}, {}
want = set(json.loads(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] != "all" else None
try:
    import hollowstand as HS
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    viewer = getattr(H.s.player, "id", None)
    for i, k in enumerate(sorted(kinds)):
        if want is not None and k not in want:
            continue
        if k not in D.KINDS:
            notes.append("%s: no server implementation on this tree - its panel is skipped" % k)
            continue
        try:
            dev = HS.device(H, hive, k)
            empty = HS.device(H, hive, k)
            held = []
            for s in range(int(dev.get("slots") or 0)):
                w = HS.woman(H, "w_%s_%d" % (k, s), seed=100 + 7 * i + s, age=24.0 + (i + s) % 18)
                HS.hold_in(H, hive, dev, w, s)
                held.append(w)
            spec = {"full": H.devices.panel_spec(hive, dev, viewer), "empty": H.devices.panel_spec(hive, empty, viewer)}
            spec["tabs"] = tab_values(H, hive, dev, spec["full"])
            fh = failing_hold(HS, D, k, 500 + 7 * i, 24.0 + i % 18) if held else None
            if fh is not None:
                spec["failing"] = fh[0].devices.panel_spec(fh[1], fh[2], viewer)
            panels[k] = spec
            snaps[k] = [{kk: vv for kk, vv in H.devices.snap(w).items() if kk != "at"} for w in held]
        except Exception:
            notes.append("%s: the stand-in panel failed: %s" % (k, traceback.format_exc(limit=3).strip().splitlines()[-1]))
except Exception:
    notes.append("the stand-in hive (tests/hollowstand.py) failed: %s" % traceback.format_exc(limit=3).strip().splitlines()[-1])
out["panels"] = panels
out["snaps"] = snaps
print(json.dumps(out))
`;
function serverData(want) {
  const r = spawnSync('python3', ['-B', '-c', PY, ROOT, want], { cwd: ROOT, encoding: 'utf8', maxBuffer: 256 << 20,
    env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
  if (r.status !== 0) throw new Error('python failed:\n' + r.stderr);
  if (r.stderr) process.stderr.write(r.stderr);
  return JSON.parse(r.stdout);
}

// ---------------------------------------------------------------------------------------------- a static server for web/
const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><title>hollow devices</title>
<link rel="stylesheet" href="/css/style.css">
<script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script>
<style>html, body { overflow: hidden; background: #000; margin: 0; } canvas#g { position: fixed; left: 0; top: 0; }</style>
</head><body><canvas id="g"></canvas><div id="ui"></div></body></html>`;
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.html': 'text/html',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf' };
function serve() {
  const web = path.join(ROOT, 'web');
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (u === '/' || u === '/__hdev.html') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); return; }
    if (u === '/favicon.ico') { res.writeHead(204); res.end(); return; }
    const f = path.normalize(path.join(web, u));
    if (!f.startsWith(web) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise((ok, bad) => { srv.once('error', bad); srv.listen(port, '127.0.0.1', () => ok(srv)); });
}

// ============================================================================================== in the page
// Everything below runs in Chromium (serialised by Playwright: it reads nothing of this file's scope). pageSetup builds
// the world, the hub and every site once and leaves window.__G with the steps the driver calls one by one.
async function pageSetup({ data, opt }) {
  const THREE = await import('three');
  const DV = await import('/js/hollow/devices.js');
  const PM = await import('/js/person.js');
  await import('/js/folk/index.js');                        // (the people as the game draws them)
  const { setReg } = await import('/js/reg.js');
  const icons = await import('/js/icons.js');
  const PZ = await import('/js/hollow/poses_all.js');
  const SI = await import('/js/hollow/standins.js');
  const DP = await import('/js/hollow/devpanel.js');
  const [WM, TX, SH, SPR] = [await import('/js/world.js'), await import('/js/textures.js'), await import('/js/shapes.js'), await import('/js/sprites.js')];
  const G = window.__G = { notes: [], unknown: [], shaderErrors: [], firstBuild: {}, merges: {} };
  let HUB = null;
  try { HUB = await import('/js/hollow/index.js'); } catch (e) { G.notes.push('the hub (hollow/index.js) did not load (' + e.message + '): devices drawn without it'); }
  G.chores = !!opt.chores;
  if (G.chores) { try { await import('/js/hollow/chores.js'); } catch (e) { G.chores = false; G.notes.push('chores.js failed to load: ' + e.message); } }
  icons.installIcons();
  setReg({ clothes: data.clothes || {}, items: data.items || {}, blocks: data.blocks });
  const tiles = TX.buildBlockTextures(data.blocks.filter(Boolean), []);
  SPR.initSprites({ items: data.items || {}, blocks: data.blocks, clothes: data.clothes || {} }, tiles);       // (the panel's pictures of what the device makes)
  const W = opt.w, Hh = opt.h, PW = 1280, PH = 860;
  const has = (o, k) => !!o && Object.prototype.hasOwnProperty.call(o, k);

  // ---- which kinds: names, or groups (decks from the server's KindSpec rows; old/new from the client's v1 list)
  const ALL = DV.DEVICE_KINDS.slice(), V1 = new Set(DV.V1_KINDS || ALL.filter((k) => DV.kindMeta(k).v1));
  const deckOf = (k) => (data.kinds[k] && data.kinds[k].deck) || [];
  const GROUPS = {
    all: ALL, old: ALL.filter((k) => V1.has(k)), new: ALL.filter((k) => !V1.has(k)), live: ALL.filter((k) => data.kinds[k] && data.kinds[k].live),
    deck1: ALL.filter((k) => deckOf(k).includes(1)), deck2: ALL.filter((k) => deckOf(k).includes(2)), deck3: ALL.filter((k) => deckOf(k).includes(3)),
    every: ALL.filter((k) => [1, 2, 3].every((d) => deckOf(k).includes(d))),
  };
  const picked = new Set();
  for (const w of opt.kinds.split(',').map((s) => s.trim()).filter(Boolean)) {
    if (has(GROUPS, w)) GROUPS[w].forEach((k) => picked.add(k));
    else if (ALL.includes(w)) picked.add(w);
    else G.unknown.push(w);
  }
  const KINDS = ALL.filter((k) => picked.has(k));
  for (const k of Object.keys(data.kinds)) if (!ALL.includes(k) && (picked.has(k) || opt.kinds === 'all')) G.notes.push(k + ': in the server registry but not drawn by this browser (no KIND entry)');
  G.kinds = KINDS;

  // ---- a tiny world (chunks as world.js keeps them; the anchors' tiles; stand-in meshes for the blocks themselves)
  const H = SH.WORLD_H, DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  const reg = { blocks: data.blocks, items: data.items || {}, clothes: data.clothes || {} };
  const idOf = (n) => reg.blocks.findIndex((b) => b && b.name === n);
  const chunks = new Map();
  const idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
  const chunkAt = (x, z) => {
    const k = (x >> 4) + ',' + (z >> 4);
    let c = chunks.get(k);
    if (!c) { c = { cx: x >> 4, cz: z >> 4, key: k, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {}, meshes: [], dirty: false }; chunks.set(k, c); }
    return c;
  };
  const light = { now: [15, 7] };
  const C3 = () => new THREE.Color();
  const shared = { uDaylight: { value: 1 }, uMinLight: { value: 0.035 }, uFogNear: { value: 60 }, uFogFar: { value: 110 }, uHaze: { value: 0.0016 }, uCut: { value: 9999 },
    uAmbColor: { value: C3() }, uSunColor: { value: C3() }, uSunDir: { value: new THREE.Vector3(0.4, 0.8, 0.3).normalize() }, uFogColor: { value: C3() },
    uFogSun: { value: C3() }, uHazeDir: { value: new THREE.Vector3(0, 1, 0) } };
  const world = {
    chunks, listeners: [], loading: new Set(), materials: { shared },
    chunk(cx, cz) { return chunks.get(cx + ',' + cz); },
    get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c && y >= 0 && y < H ? c.ids[idx(x, y, z)] : -1; },
    getMeta(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c && y >= 0 && y < H ? c.meta[idx(x, y, z)] : 0; },
    getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
    lightAt() { return light.now; }, setCenter() {}, update() {},
  };
  const put = (x, y, z, name, meta = 0, tile = null) => { const c = chunkAt(x, z), i = idx(x, y, z); c.ids[i] = Math.max(0, idOf(name)); c.meta[i] = meta; if (tile) c.tiles[String(i)] = tile; };

  // ---- the renderer, the scene, the stand-in game
  const canvas = document.getElementById('g');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setPixelRatio(1);
  renderer.setSize(W, Hh, false);
  renderer.debug.checkShaderErrors = true;
  renderer.debug.onShaderError = (gl, program, vs, fs) => {
    let log = '';
    try { log = (gl.getProgramInfoLog(program) || '') + ' ' + (gl.getShaderInfoLog(vs) || '') + ' ' + (gl.getShaderInfoLog(fs) || ''); } catch (e) { log = String(e); }
    G.shaderErrors.push(log.trim().slice(0, 400) || 'a shader failed to compile');
  };
  try { const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info'); G.gpu = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); } catch (e) { G.gpu = '?'; }
  const scene = new THREE.Scene();
  const amb = new THREE.AmbientLight(0xffffff, 0.6), sun = new THREE.DirectionalLight(0xffffff, 0.9);
  sun.position.set(4, 8, 3);
  scene.add(amb, sun);
  const cam = new THREE.PerspectiveCamera(45, W / Hh, 0.05, 900);
  const sent = [];
  const handlers = {};
  let uiWin = null;
  const game = { scene, camera: cam, renderer, world, reg,
    entities: { map: new Map(), apps: new Map(), rt: 0, kick(id, name) { const e = this.map.get(id); if (!e) return false; e._kick = name; e._kickT = performance.now() / 1000; return true; } },
    admin: { cutAt: () => Infinity, camOn: false, active: false },
    ui: { find: (k) => (uiWin && uiWin.kind === k ? uiWin : null), close(w) { if (w && w.obj && w.obj.dispose) w.obj.dispose(); uiWin = null; }, notify() {}, isOpen: () => false, top: () => uiWin },
    player: { pos: [0, 40, 0], dead: false, id: 'gallery' }, link: { send: (m) => sent.push(m) }, audio: null,
    settings: { graphics: {}, gameplay: {}, controls: { keys: {} } }, env: { daylight: 1, clock: { tod: 0.5, bright_night: false } }, hives: [],
    on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); return () => {}; }, openWin() { return null; } };

  // ---- sites: every kind occupied and empty, far apart (no other device, beacon or crowd figure within reach of a shot)
  const FLOOR = 40, SP = 400;
  const sites = {};
  const meta = {};
  const podium = (x, z, r = 6) => {
    for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) put(x + dx, FLOOR - 1, z + dz, 'hollow_deck');
  };
  // where the anchor goes: on the floor, or - a kind that hangs below its anchor (low < 0) - up in a ceiling slab, its
  // lowest point just over the floor
  const anchorY = (K) => (K.low < 0 ? FLOOR + Math.ceil(-K.low) : FLOOR);
  const hangs = (K) => K.low < 0 && (!K.pick || !K.pick.length || Math.max(...K.pick.map((b) => b[4])) <= 0.5);
  // how far the device reaches from its anchor's middle across the floor (its pick boxes; 0.8 m without any)
  const reach = (K) => (K.pick && K.pick.length ? Math.max(...K.pick.map((b) => Math.max(Math.abs(b[0]), Math.abs(b[3]), Math.abs(b[2]), Math.abs(b[5])))) : 0.8);
  const tileOf = (kind, i, occupied, st, extra = {}) => {
    const M = DV.kindMeta(kind), nS = Math.min(16, Math.max(M.seats.length, (data.kinds[kind] || {}).slots || 0));
    const nOcc = occupied ? Math.min(nS, Math.max(0, M.demo.occ === undefined ? nS : M.demo.occ)) : 0;
    const occ = [], lk = [];
    for (let s = 0; s < nS; s++) { const on = s < nOcc; occ.push(on ? kind + '_p' + s : null); lk.push(on ? data.women[s % data.women.length].look : null); }
    return Object.assign({ type: 'hdev', kind, dev: 'g1:' + kind + ':' + i + (occupied ? '' : 'e'), v: 1, f: 0, occ, lk, pw: 0.85, st: st || {}, cfg: { glow: '#5dff8a' } }, extra);
  };
  const placeDevice = (kind, i, x, z, occupied, extra) => {
    const M = DV.kindMeta(kind), y = anchorY(M);
    podium(x, z);
    if (hangs(M)) for (let dx = -3; dx <= 3; dx++) for (let dz = -3; dz <= 3; dz++) put(x + dx, y + 1, z + dz, 'hollow_flesh');
    if (kind === 'organ') for (let dx = -1; dx <= 1; dx++) for (let dy = 0; dy < 10; dy++) put(x + dx, y + dy, z + 1, 'hollow_bone');   // (an alcove kind: its wall behind it, as hive_gen.py builds it)
    const t = tileOf(kind, i, occupied, JSON.parse(JSON.stringify(M.demo.st || {})), extra);
    put(x, y, z, 'hdev_' + kind, 0, t);
    return { x, y, z, tile: t };
  };
  KINDS.forEach((kind, i) => {
    const x = 8 + i * SP;
    meta[kind] = DV.kindMeta(kind);
    sites[kind] = { occ: placeDevice(kind, i, x, 8, true), emp: placeDevice(kind, i, x, 8 + SP, false) };
  });
  // rows of the batched kinds (eight a row, the batch path), far from the rest
  const ROWZ = 8 + 2 * SP, rows = {};
  KINDS.forEach((kind, i) => {
    const M = meta[kind];
    if (!M.batch) return;
    const box = M.pick && M.pick.length ? M.pick.reduce((a, b) => [Math.min(a[0], b[0]), Math.max(a[1], b[3])], [0, 0]) : [-0.5, 0.5];
    const pitch = Math.max(1, Math.ceil(box[1] - box[0] + 0.3));
    const x0 = 8 + i * SP, list = [];
    for (let dx = -5; dx <= 7 * pitch + 5; dx++) for (let dz = -4; dz <= 4; dz++) put(x0 + dx, FLOOR - 1, ROWZ + dz, 'hollow_deck');
    for (let j = 0; j < 8; j++) {
      const x = x0 + j * pitch;
      const t = tileOf(kind, 100 + j, true, JSON.parse(JSON.stringify(M.demo.st || {})));
      put(x, anchorY(M), ROWZ, 'hdev_' + kind, 0, t);
      list.push([x, anchorY(M), ROWZ]);
    }
    rows[kind] = { list, pitch };
  });
  // every kind together, on a ring (the frame and D.update with every kind built; the crowd's figures)
  const RINGZ = 8 + 3 * SP, RINGX = 8, RR = Math.max(10, Math.ceil(KINDS.length * 4.5 / (2 * Math.PI)));
  podium(RINGX, RINGZ, RR + 6);
  const ring = [];
  KINDS.forEach((kind, i) => {
    const a = i / Math.max(1, KINDS.length) * Math.PI * 2, x = RINGX + Math.round(Math.sin(a) * RR), z = RINGZ + Math.round(Math.cos(a) * RR);
    const M = meta[kind], y = anchorY(M);
    if (hangs(M)) put(x, y + 1, z, 'hollow_flesh');
    put(x, y, z, 'hdev_' + kind, 0, tileOf(kind, 200 + i, true, JSON.parse(JSON.stringify(M.demo.st || {}))));
    ring.push([kind, x, y, z]);
  });
  // the fx stage: one place an effect, with a device of the kind that owns it where this browser draws that kind
  const FXZ = 8 + 4 * SP;
  const fxSites = [];
  opt.effects.forEach(([fk, kind, fields, secs, dist], i) => {
    const x = 8 + i * 60, z = FXZ;
    podium(x, z, 5);
    const drawn = kind && ALL.includes(kind);
    let at = [x, FLOOR, z], id = null;
    if (drawn) {
      const M = DV.kindMeta(kind), t = tileOf(kind, 300 + i, false, JSON.parse(JSON.stringify(M.demo.st || {})));
      at = [x, anchorY(M), z]; id = t.dev;
      put(x, at[1], z, 'hdev_' + kind, 0, t);
    }
    fxSites.push({ fk, kind, fields, secs, dist, at, dev: drawn, id });
  });

  // ---- the stage's blocks - floors, a hanging kind's ceiling, the organ's wall and every anchor block - drawn by the game's
  // own terrain code (world.js: its chunk mesher, the painted tiles, the terrain shader), so a reader sees at the foot of
  // each device the sigil plate, the stool, the seat or the chain the game has there, and never a stand-in for it
  SH.setup(reg.blocks);
  const GW = new WM.World(game), t0 = performance.now();
  GW.init(reg, tiles, scene);
  for (const m of Object.values(GW.materials)) if (m.isShaderMaterial) Object.assign(m.uniforms, shared);
  Object.assign(GW.materials.shared, shared);
  world.materials = GW.materials;
  Object.assign(GW, { chunks, viewDist: Infinity, _neighboursReady: () => true });
  // (the blocks a factory kind's model stands in for - the registry's `bare`: devices.js tells the world to leave them out once
  // a model of the kind stands, and here one will; a placeholder never hides its block)
  const bare = reg.blocks.map((b, i) => (b && b.bare && (b.name === 'hollow_socket' || KINDS.some((k) => b.name === 'hdev_' + k && !DV.kindMeta(k).stub)) ? i : 0)).filter(Boolean);
  if (GW.setBare && bare.length) GW.setBare(bare, []);
  for (const c of chunks.values()) c.dirty = true;
  GW._schedule();
  for (let left = Infinity, at = t0; ;) {
    const n = [...chunks.values()].filter((c) => c.dirty || c.meshing).length;
    if (!n) break;
    if (n < left) { left = n; at = performance.now(); }
    if (performance.now() - at > 120000) throw new Error(`the stage: the game's chunk mesher has drawn none of the last ${n} chunks for 120 s`);
    await new Promise((ok) => setTimeout(ok, 20));
  }
  for (const w of GW.workers) w.terminate();
  G.stage = { chunks: chunks.size, faces: [...chunks.values()].reduce((n, c) => n + c.faces, 0), ms: Math.round(performance.now() - t0) };
  // (their light, as the stage lights the devices and the people: by day the mesher's own; in a hive's night no sky, and the
  // lumen nodes' block light 9 where a block's own is not more)
  const lit = [...chunks.values()].flatMap((c) => c.meshes).map(({ geometry: g }) => {
    const day = g.attributes.aLight, dark = day.clone();
    for (let i = 0; i < dark.array.length; i += 4) { dark.array[i] = 0; dark.array[i + 1] = Math.max(9 * 16, dark.array[i + 1]); }
    return [g, day, dark];
  });

  // ---- the hub over the world (devices, crowd, tethers, effects), as the game makes it
  let hub = null, D = null;
  try { hub = HUB ? new HUB.Hollow(game) : null; } catch (e) { G.notes.push('the hub failed to build: ' + e.message); }
  D = hub && hub.devices ? hub.devices : new DV.DeviceVisuals(game, null);
  game.hollow = hub;
  G.hub = !!hub;
  // (the first build of each kind and its geometry merges, timed where the manager does them)
  const build0 = D._buildVis.bind(D), merge0 = D._mergeKind.bind(D);
  D._buildVis = (dev) => { const cold = !D._kgeo[dev.kv], t = performance.now(); build0(dev); const ms = performance.now() - t; if (!G.firstBuild[dev.kind]) G.firstBuild[dev.kind] = { ms: +ms.toFixed(2), withKg: cold }; };
  D._mergeKind = (kv) => { const t = performance.now(); merge0(kv); const ms = performance.now() - t; G.merges[kv] = +((G.merges[kv] || 0) + ms).toFixed(2); };
  for (const c of chunks.values()) D.onChunk(c);
  if (hub && hub._chunkTiles) for (const c of chunks.values()) hub._chunkTiles(c);

  // ---- the people: a HumanModel a held place, an entity as entities.js keeps one
  const people = [];
  const V = new THREE.Vector3();
  const posesOf = (kind, s) => SI.poseOfSlot(meta[kind] ? meta[kind].pose : null, s);
  const mkPerson = (app, id, hold, last, list = people) => {
    const model = new PM.HumanModel(app);
    const obj = new THREE.Group();
    obj.add(model.group);
    scene.add(obj);
    const e = { id, model, obj, pos: [0, 0, 0], last: Object.assign({ type: 'npc', name: app.first || 'Mara', expr: ['scared', 0.45], anim: 'idle', pose: 'hold' }, last || {}), _hold: null, raw: hold };
    if (hold) e.last.hold = hold;
    game.entities.map.set(id, e);
    game.entities.apps.set(id, app);
    if (list) list.push(e);
    return e;
  };
  const seatPlace = (e) => {
    const h = e.raw, dev = h && D.devAt(h.at[0], h.at[1], h.at[2]);
    if (!dev) return false;
    const yaw = D.seatOf(dev, h.s | 0, V);
    if (yaw === null || yaw === undefined) return false;
    e.pos = [V.x, V.y, V.z]; e.yaw = yaw; e.obj.position.copy(V); e.obj.rotation.y = yaw;
    return true;
  };
  const addOccupants = (kind, at, tile) => {
    const M = meta[kind], snaps = (data.snaps && data.snaps[kind]) || [];
    const crowned = !!(data.kinds[kind] && data.kinds[kind].crowned);
    tile.occ.forEach((id, s) => {
      if (!id) return;
      const sn = snaps[s] || {};
      const k = posesOf(kind, s) || sn.k;
      if (!k) return;
      const mode = M.standin && M.standin.on ? M.standin.on : 'endure';
      const hold = Object.assign({}, sn, { k, m: mode, at: at.slice(), s, f: 0, sg: 0, sa: 0.15, ey: 1 });
      const app = data.women[s % data.women.length].app;
      const e = mkPerson(app, id, hold, crowned ? { crown: [0.85, 0.12] } : null);
      seatPlace(e);
    });
  };
  for (const kind of KINDS) { const s = sites[kind].occ; addOccupants(kind, [s.x, s.y, s.z], s.tile); }
  // the units at their chores (one per kind, shown only in that cell)
  const workers = {};

  // ---- light: day, or the hive's night (lumen nodes: block light 9) - the world's uniforms, the people's and the stage's
  const PL = PM.PERSON_LIGHT;
  let night = false;
  // (the backdrop is the colour the distance fades to, as the game's horizon is: far blocks and devices end in it without a
  // seam. The shaders write it as it is shown)
  const FAR = { day: [0.62, 0.72, 0.82], night: [0.086, 0.112, 0.112] };
  const setLight = (isNight) => {
    night = isNight;
    light.now = isNight ? [0, 9] : [15, 7];
    game.env.daylight = isNight ? 0.12 : 1.1;
    shared.uDaylight.value = isNight ? 0.12 : 1.1;
    shared.uAmbColor.value.setRGB(...(isNight ? [0.06, 0.08, 0.1] : [0.52, 0.57, 0.66]), THREE.LinearSRGBColorSpace);
    shared.uSunColor.value.setRGB(...(isNight ? [0.02, 0.02, 0.03] : [0.62, 0.58, 0.52]), THREE.LinearSRGBColorSpace);
    const far = isNight ? FAR.night : FAR.day;
    shared.uFogColor.value.setRGB(...far, THREE.LinearSRGBColorSpace);
    scene.background = new THREE.Color().setRGB(...far, THREE.SRGBColorSpace);
    scene.fog = new THREE.Fog(scene.background.clone(), shared.uFogNear.value, shared.uFogFar.value * 1.6);
    amb.intensity = isNight ? 0.12 : 0.6; sun.intensity = isNight ? 0.08 : 0.9;
    for (const [g, day, dark] of lit) g.setAttribute('aLight', isNight ? dark : day);
    PL.uSunDir.value.set(...(isNight ? [0.3, 0.7, -0.4] : [-0.35, 0.8, 0.45])).normalize();
    PL.uSunColor.value.setRGB(...(isNight ? [0.3, 0.36, 0.55] : [1.0, 0.95, 0.88]));
    PL.uAmbColor.value.setRGB(...(isNight ? [0.2, 0.24, 0.36] : [0.78, 0.84, 0.95]));
    PL.uDirect.value = isNight ? 0.25 : 0.75;
    D._valT = 0;
  };
  // the light at a person as entities.js works it out (sky and block light at the body, the daylight)
  const personLight = () => {
    const L = light.now, dl = game.env.daylight;
    const sky = Math.pow(L[0] / 15, 1.6) * (0.12 + dl * 0.98), blk = Math.pow(L[1] / 15, 1.5);
    const torch = blk > 0.05 ? Math.min(1, blk / (blk + sky * 1.3 + 0.05)) : 0;
    return [Math.max(0.06, Math.min(1.15, Math.max(sky * 1.12, blk * 0.95, 0.06))), torch];
  };

  // ---- one frame, entities.js's order for each person, then the hub
  let T = 0;
  const CP = [0, 0, 0], CR = { y: 0 };
  const stepPerson = (e, dt) => {
    if (!game.entities.map.has(e.id)) { e.obj.visible = false; return; }
    e.obj.visible = true;
    const s = e.last, raw = e.raw;
    let hold = null;
    if (raw) {
      const Hd = e._hold || (e._hold = {});
      const hx = hub && hub.holdExtras ? hub.holdExtras(raw) : null;
      for (const k in Hd) if (Hd[k] !== undefined && !has(raw, k) && !(hx && has(hx, k))) Hd[k] = undefined;
      if (hx) for (const k in hx) if (has(hx, k) && !has(raw, k)) Hd[k] = hx[k];
      for (const k in raw) if (has(raw, k)) Hd[k] = raw[k];
      if (e._kick && T - e._kickT0 < 3) { Hd.kick = e._kick; Hd.ka = T - e._kickT0; } else { Hd.kick = null; Hd.ka = -1; }
      hold = Hd;
      if (e.model.holdPlace) e.model.holdPlace(hold, dt);
      if (hub && hub.carriedFrame && hub.carriedFrame(hold, CP, CR)) { e.pos = [CP[0], CP[1], CP[2]]; e.yaw = CR.y; }
      else seatPlace(e);
      e.obj.position.set(e.pos[0], e.pos[1], e.pos[2]);
      e.obj.rotation.y = e.yaw;
      // the crowd draws her beyond her kind's crowd radius (4 m of hysteresis), as entities.js decides it
      const dist = cam.position.distanceTo(e.obj.position);
      const draws = !!(hub && hub.crowdDraws && hub.crowdDraws(hold));
      const R = draws && hub.crowdRadius ? hub.crowdRadius(hold) : 28;
      if (!draws) e._crowd = false;
      else if (!e._crowd && dist > R + 4) e._crowd = true;
      else if (e._crowd && dist <= R) e._crowd = false;
      e.model.group.visible = !e._crowd && !!e._shown;
    }
    const [lf, torch] = personLight();
    e.model.setLight(lf, torch);
    const speed = hold ? (PZ.holdSpeed ? PZ.holdSpeed(hold, e.model) : null) : null;
    const tendT = s.tend && hub && hub.serviceTarget ? hub.serviceTarget(s.tend, e, e._tendT || (e._tendT = {})) : null;
    e.model.update(dt, Object.assign({}, s, { speed: speed ?? 0, yaw: e.yaw || 0, look: null }, hold ? { hold } : null, tendT ? { tendT } : null),
      { worldPos: e.obj.position, dist: cam.position.distanceTo(e.obj.position) });
    if (hold && !e._crowd) { e._shown = true; e.model.group.visible = true; }
  };
  const step = (n, dt = 1 / 30) => {
    for (let i = 0; i < n; i++) {
      T += dt;
      for (const e of people) stepPerson(e, dt);
      for (const k in workers) stepPerson(workers[k], dt);
      if (hub) hub.update(dt, cam); else D.update(dt, cam);
    }
  };
  const look = (tgt, dist, az, el) => {
    cam.position.set(tgt[0] + Math.sin(az) * Math.cos(el) * dist, tgt[1] + Math.sin(el) * dist, tgt[2] - Math.cos(az) * Math.cos(el) * dist);
    cam.lookAt(tgt[0], tgt[1], tgt[2]);
    cam.updateMatrixWorld();
  };
  const grab = () => { const c = document.createElement('canvas'); c.width = W; c.height = Hh; c.getContext('2d', { willReadFrequently: true }).drawImage(canvas, 0, 0, W, Hh, 0, 0, W, Hh); return c; };
  const shot = (tgt, dist, az, el, n = 8) => { look(tgt, dist, az, el); step(n); renderer.render(scene, cam); return grab(); };
  const sheet = (cells, cols) => {
    const rowsN = Math.ceil(cells.length / cols), c = document.createElement('canvas');
    c.width = W * cols; c.height = Hh * rowsN;
    const g = c.getContext('2d');
    g.fillStyle = '#000'; g.fillRect(0, 0, c.width, c.height);
    cells.forEach((cc, i) => {
      const x = (i % cols) * W, y = Math.floor(i / cols) * Hh;
      g.drawImage(cc.c, x, y);
      g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillRect(x, y, W, 18);
      // (a long label is set smaller, down to 7 px, before it is cut at the cell's edge)
      let text = cc.label, px = 12;
      const wide = () => { g.font = px + 'px monospace'; return g.measureText(text).width > W - 10; };
      while (px > 7 && wide()) px -= 0.5;
      while (wide()) text = text.slice(0, -1);
      g.fillStyle = cc.bad ? '#ff8080' : '#e8f0e8'; g.fillText(text, x + 5, y + 13);
    });
    return c.toDataURL('image/png');
  };
  const devAt = (p) => D.devAt(p[0], p[1], p[2]);
  const setTile = (p, patch) => {
    const dev = devAt(p);
    if (!dev) return;
    const t = Object.assign(D._tileOf(dev), patch, { v: dev.v + 1 });
    const m = { t: 'hdev_state', pos: p.slice(), tile: t };
    if (hub && hub.onDeviceState) hub.onDeviceState(m); else D.onState(m);
  };
  const hideAll = (on) => { for (const e of people) if (on) game.entities.map.delete(e.id); else game.entities.map.set(e.id, e); };
  // what the device draws when it is drawn alone (every other object hidden): the renderer's own count
  const alone = (dev) => {
    if (!dev || !dev.vis) return { draws: 0, tris: 0 };
    const keep = new Set([dev.vis.grp, dev.vis.att]);
    const saved = [];
    for (const o of scene.children) { if (o === D.group || o.isLight) continue; saved.push([o, o.visible]); o.visible = false; }
    for (const o of D.group.children) { if (keep.has(o)) continue; saved.push([o, o.visible]); o.visible = false; }
    renderer.render(scene, cam);
    const r = { draws: renderer.info.render.calls, tris: renderer.info.render.triangles };
    for (const [o, v] of saved) o.visible = v;
    return r;
  };
  // what one device of a batched kind draws in its batch, near and far (as the factory client test measures it): the first of
  // its row. null for a kind no batch draws
  const inBatch = (kind) => {
    const M = meta[kind], d = rows[kind] ? devAt(rows[kind].list[0]) : null;
    if (!d) return null;
    const mid = [d.mid.x, d.mid.y, d.mid.z], own = {};
    look(mid, M.view[1], M.view[3], M.view[2]); step(60);
    own.near = Object.assign(D._drawStats(d), { tier: d.tierN, gpu: alone(d) });
    look(mid, (M.lod.full + M.lod.any) / 2, M.view[3], 0.12); step(30);
    own.far = Object.assign(D._drawStats(d), { tier: d.tierN, gpu: alone(d) });
    return d.bat ? own : null;
  };
  // the Display Stand's method (map_tests 7.5): the cell drawn with the device and without it - the pixels it changes
  // (any channel by more than 24) and the hue of the light it adds over those no channel clips
  const pixels = (dev) => {
    if (!dev || !dev.vis) return { coverage: 0, hue: -1, n: 0 };
    const gl = renderer.getContext(), Wd = gl.drawingBufferWidth, Hd = gl.drawingBufferHeight;
    const rd = () => { renderer.render(scene, cam); const b = new Uint8Array(Wd * Hd * 4); gl.readPixels(0, 0, Wd, Hd, gl.RGBA, gl.UNSIGNED_BYTE, b); return b; };
    const objs = [dev.vis.grp, dev.vis.att];
    const a = rd(); const was = objs.map((o) => o.visible); objs.forEach((o) => { o.visible = false; }); const b = rd(); objs.forEach((o, i) => { o.visible = was[i]; });
    let n = 0, sr = 0, sg = 0, sb = 0;
    for (let i = 0; i < a.length; i += 4) {
      const dr = a[i] - b[i], dg = a[i + 1] - b[i + 1], db = a[i + 2] - b[i + 2];
      if (Math.max(Math.abs(dr), Math.abs(dg), Math.abs(db)) > 24) { n++; if (Math.max(a[i], a[i + 1], a[i + 2]) < 250) { sr += dr; sg += dg; sb += db; } }
    }
    const r_ = Math.max(0, sr), g_ = Math.max(0, sg), b_ = Math.max(0, sb), mx = Math.max(r_, g_, b_), mn = Math.min(r_, g_, b_), dd = mx - mn;
    const hue = dd <= 0 ? -1 : (mx === r_ ? 60 * (((g_ - b_) / dd + 6) % 6) : mx === g_ ? 60 * ((b_ - r_) / dd + 2) : 60 * ((r_ - g_) / dd + 4) + 360) % 360;
    return { coverage: +(n / (Wd * Hd)).toFixed(4), hue: Math.round(hue), n };
  };
  const hexHue = (hex) => {
    const v = parseInt(String(hex).slice(1), 16), r = (v >> 16) & 255, g = (v >> 8) & 255, b = v & 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), dd = mx - mn;
    if (dd <= 0) return -1;
    return Math.round((mx === r ? 60 * (((g - b) / dd + 6) % 6) : mx === g ? 60 * ((b - r) / dd + 2) : 60 * ((r - g) / dd + 4)) % 360);
  };
  // every glow a device draws (its meshes' own strengths and its lit glow), for the light rule's frame-to-frame step
  const glows = (dev) => {
    const out = [];
    if (!dev || !dev.vis) return out;
    const walk = (o) => { const dv = o.userData && o.userData.dv; if (dv) for (const k of ['uI', 'uGlowI']) if (typeof dv[k] === 'number') out.push([dv, k]); for (const c of o.children) walk(c); };
    walk(dev.vis.grp); walk(dev.vis.att);
    if (dev.u && typeof dev.u.uGlowI === 'object' && dev.u.uGlowI && typeof dev.u.uGlowI.value === 'number') out.push([dev.u.uGlowI, 'value']);
    return out;
  };
  const midOf = (p, up) => [p.x + 0.5, p.y + up, p.z + 0.5];

  // what the driver needs to place the chore cell's unit (hollow_shots_common.mjs chorePlace): the kind's service table, its
  // boxes, the floor under it and its places, in metres from the middle of its anchor cell
  G.choreOf = (kind) => {
    const K = DV.kindDef(kind), M = meta[kind];
    const svc = K && K.service && typeof K.service === 'object' ? JSON.parse(JSON.stringify(K.service)) : null;
    return { service: svc, boxes: M.pick, floor: FLOOR - sites[kind].occ.y, seats: M.seats.map((s) => s.slice(0, 3)) };
  };

  // ---------------------------------------------------------------------------------------------- one kind's sheet
  G.sheet = async (kind, place) => {
    const M = meta[kind], so = sites[kind].occ, se = sites[kind].emp;
    const ao = [so.x, so.y, so.z], ae = [se.x, se.y, se.z];
    const [up, dist, el, az, az2] = M.view, dt = M.detail;
    const info = { kind, tier: M.tier, v1: M.v1, stub: M.stub, batch: M.batch, budget: M.budget, lod: M.lod, cells: [], notes: [] };
    const cells = [];
    const held = () => people.filter((e) => e.raw && e.raw.at[0] === so.x && e.raw.at[2] === so.z && e.model.group.visible).map((e) => e.model);
    const add = (c, label, bad) => { cells.push({ c, label, bad }); info.cells.push({ label, bad: !!bad, cut: window.__headless(cam, held()).length > 0 }); };
    const dev0 = () => devAt(ao);
    const det = [so.x + 0.5 + dt[0], so.y + dt[1], so.z + 0.5 + dt[2]];
    const errs0 = D._errs.size;
    // a close look goes where the kind's `detail` points it - but never at a captive's body with her head out of the picture
    // (design/dark.md 2: no camera lingers on a body as one): then at her face, no nearer than a metre, and the kind's
    // `detail` is flagged
    const close = (n, label) => {
      let c = shot(det, dt[3], dt[4], dt[5], n), to = window.__toFace(cam, held());
      if (to) { info.detail = 'her body, her head out of it'; c = shot(to, Math.max(1, dt[3]), dt[4], dt[5], 4); label += ' (at her face)'; }
      add(c, label);
    };
    // 1-3 occupied: day, night, another side at night
    setLight(false); step(30);
    add(shot(midOf(so, up), dist, az, el, 40), kind + ' occupied - day');
    setLight(true);
    add(shot(midOf(so, up), dist, az, el, 30), kind + ' occupied - hive night');
    add(shot(midOf(so, up), dist * 0.85, az2, el + 0.1, 20), kind + ' occupied - night, another side');
    // the occupants as drawn (live model or crowd figure) and the seated check of the echo (WP-09: never a stock kneel)
    info.people = people.filter((e) => e.raw && e.raw.at[0] === so.x && e.raw.at[2] === so.z).map((e) => ({ id: e.id, k: e.raw.k, m: e.raw.m, crowd: !!e._crowd, shown: e.model.group.visible }));
    // coverage and glow hue at night, from the view of cell 2
    look(midOf(so, up), dist, az, el); step(4);
    const px = pixels(dev0());
    const pal = (DV.kindDef(kind) || {}).palette, declared = typeof pal === 'string' && /^#[0-9a-f]{6}$/i.test(pal) ? pal : null;
    const dh = !declared ? null : px.hue < 0 ? 180 : Math.min(Math.abs(px.hue - hexHue(declared)), 360 - Math.abs(px.hue - hexHue(declared)));
    info.pixels = Object.assign({}, px, { declared, glow: (dev0() && dev0().look && dev0().look.hue) || null, hueDiff: dh });
    // 4 empty at night
    add(shot(midOf(se, up), dist, az, el, 30), kind + ' empty - night');
    // 5 the working state up close (demo.st2, else demo.st)
    const st2 = M.demo && M.demo.st2 && typeof M.demo.st2 === 'object' ? M.demo.st2 : null;
    if (st2) setTile(ao, { st: JSON.parse(JSON.stringify(st2)) });
    setLight(false);
    close(st2 ? 60 : 20, kind + ' working state, close (' + (st2 ? 'demo.st2' : 'demo.st: no st2') + ')');
    if (st2) { setTile(ao, { st: JSON.parse(JSON.stringify(M.demo.st || {})) }); step(20); }
    // 6 stand-ins at night: the live people gone from the snapshot - the crowd draws the tile's looks
    setLight(true);
    hideAll(true);
    step(10);
    const c6 = shot(midOf(so, up), dist, az, el, 50);
    const S = hub && hub.standins;
    const drawnAs = S && S.drawn ? [...S.drawn.entries()].filter(([k]) => k.startsWith(dev0() ? dev0().key + ':' : '#')).map(([, v]) => v) : [];
    const want = so.tile.occ.filter(Boolean).length;
    info.standins = { places: want, drawn: drawnAs, figures: S && S.crowd ? S.crowd.used : null };
    add(c6, kind + ' stand-ins at night (' + drawnAs.filter((v) => v === 'standin').length + '/' + want + ' figures)', want > 0 && drawnAs.filter((v) => v === 'standin').length < want);
    hideAll(false);
    step(10);
    // 7, 8 occupied at 30 m and at 70 m (the tier it is at printed)
    const L = M.lod;
    add(shot(midOf(so, up), 30, az - 0.3, 0.18, 40), kind + ' occupied - 30 m (tier ' + (dev0() ? dev0().tierN : '?') + ')');
    add(shot(midOf(so, up), 70, az - 0.3, 0.12, 45), kind + ' occupied - 70 m (tier ' + (dev0() ? dev0().tierN : '?') + ', ' + (D.imp ? D.imp.n : 0) + ' beacons)');
    // 9, 10 close look, day and night
    setLight(false);
    close(30, kind + ' close look - day');
    setLight(true);
    close(20, kind + ' close look - night');
    // budgets as test_hollow_factory_client reads them: near (L0) and far (L1, between full and any), and drawn alone
    look(midOf(so, up), dist, az, el); step(20);
    const d0 = dev0();
    if (d0) {
      info.near = Object.assign(D._drawStats(d0), { tier: d0.tierN }, { gpu: alone(d0) });
      const kv = d0.kv, kg = D._kg(kv), kf = D._kg(kv, 0.45);
      let sv = 0, fv = 0;
      for (const m in (kg && kg.base) || {}) sv += kg.base[m].attributes.position.count;
      for (const p in kf || {}) for (const m in kf[p]) fv += kf[p][m].attributes.position.count;
      info.staticVerts = sv; info.farVerts = M.far ? fv : null;
      look(midOf(so, up), (L.full + L.any) / 2, az, 0.12); step(30);
      info.far = Object.assign(D._drawStats(d0), { tier: d0.tierN }, { gpu: alone(d0) });
    }
    // 11 the hive's power failing: two frames a beat apart (no strobing: compared by the reader)
    look(midOf(so, up), dist, az, el); step(10);
    setTile(ao, { pw: 0.1 });
    add(shot(midOf(so, up), dist, az, el, 45), kind + ' hive power failing (pw 0.1)');
    setTile(ao, { pw: 0.85 }); step(20);
    // the light rule: the largest glow step over 180 frames of power and state flips (every glow, every frame)
    {
      const d = dev0();
      let maxStep = 0;
      const offSt = Object.assign({}, M.demo.st || {}, { on: 0, hum: 0, flow: 0, busy: 0, spin: 0, glyphs: 0 });
      let prev = null;
      for (let f = 0; f < 180; f++) {
        if (f % 30 === 0) { const r = f / 30; setTile(ao, { pw: r % 2 ? 0.08 : 0.85, st: JSON.parse(JSON.stringify(r % 3 === 1 ? offSt : (M.demo.st || {}))) }); }
        step(1);
        const g = glows(devAt(ao) || d).map(([o, k]) => o[k]);
        if (prev && prev.length === g.length) for (let i = 0; i < g.length; i++) maxStep = Math.max(maxStep, Math.abs(g[i] - prev[i]));
        prev = g;
      }
      setTile(ao, { pw: 0.85, st: JSON.parse(JSON.stringify(M.demo.st || {})) });
      step(20);
      info.lightStep = +maxStep.toFixed(3);
    }
    // 12 a chore: a true-form unit at the kind's first service point, tend set (the hub's service target, person.js's pose).
    // A kind whose service table names no point has no work to draw, and none is invented (decisions.md, "Where a unit's hand
    // goes"): the unit watches beside it, its arms down - with chores.js on the tree by the game's own watching pose. Its
    // hands are measured against everyone held here and the device's boxes, from the picture on through a whole turn of its
    // work (the slowest style reads for 5 s: chores.js CHORE_CYCLE): a gate (report.json), not only the reader's eye
    {
      const caste = ['wright', 'drone', 'keeper'].find((k) => data.units[k]);
      const cx = so.x + 0.5, cz = so.z + 0.5, ux = cx + place.at[0], uz = cz + place.at[1];
      const px = place.pt ? cx + place.pt[0] : cx, pz = place.pt ? cz + place.pt[2] : cz;
      let wk = null;
      if (caste) {
        const tend = place.watch ? (G.chores ? { k: kind, j: 'inspect', at: ao.slice() } : null) : { k: kind, j: place.job, at: ao.slice() };
        wk = workers[kind] = mkPerson(data.units[caste], kind + '_worker', null, { anim: tend ? 'work' : 'idle', al: 1, cst: caste, expr: ['neutral', 0], pose: null, tend }, null);
        wk.pos = [ux, FLOOR, uz]; wk.yaw = place.yaw; wk.obj.position.set(ux, FLOOR, uz); wk.obj.rotation.y = wk.yaw;        // (stepped in its own list: it is not one of the held)
      }
      setLight(false);
      // (seen from beside the line of its work, on the side nearer the kind's own view)
      const uaz = Math.atan2(ux - cx, -(uz - cz)), turn = (a) => Math.abs(Math.atan2(Math.sin(a - az), Math.cos(a - az)));
      const c12 = shot([(ux + px) / 2, FLOOR + 1.1, (uz + pz) / 2], Math.max(3.8, reach(M) * 1.6 + 1.8), turn(uaz + 1.1) < turn(uaz - 1.1) ? uaz + 1.1 : uaz - 1.1, 0.15, 60);
      const ch = { job: place.job, watch: place.watch, style: place.style, prop: place.prop, caste: caste || null, chorePose: G.chores, posed: null, near: null, torso: null, over: 0 };
      if (wk) {
        const held = people.filter((e) => e.raw && e.raw.at[0] === so.x && e.raw.at[2] === so.z).map((e) => e.model);
        const fl = FLOOR - so.y;
        for (let f = 0; f < (place.watch ? 45 : 160); f++) {
          step(1);
          const q = window.__hands(wk.model, held);
          for (const k of ['near', 'torso']) if (q[k] !== null && (ch[k] === null || q[k] < ch[k])) ch[k] = q[k];
          for (const [x, , z] of q.at) for (const b of M.pick) if (b[1] < fl + 1.9 && b[4] > fl + 0.1) ch.over = Math.max(ch.over, Math.min(x - cx - b[0], b[3] + cx - x, z - cz - b[2], b[5] + cz - z));
        }
        for (const k of ['near', 'torso']) if (ch[k] !== null) ch[k] = +ch[k].toFixed(3);
        ch.over = +ch.over.toFixed(3);
        ch.posed = (wk.model.chore && wk.model.chore.style) || (place.watch ? 'watch' : 'work');
        if (wk._tendT) ch.tendT = { style: wk._tendT.style, fwd: +(wk._tendT.fwd || 0).toFixed(2), up: +(wk._tendT.up || 0).toFixed(2) };
        game.entities.map.delete(wk.id);
        wk.obj.visible = false;
      }
      add(c12, !wk ? kind + ' no unit drawn (the Hollow\'s units could not be made: see the notes)'
        : place.watch ? kind + ' no chore (no service row): a ' + caste + ' watching'
        : kind + ' a chore: ' + caste + ', ' + place.job + ' (' + place.style + (place.prop ? ', ' + place.prop : '') + ')' + (G.chores ? '' : ' - generic work pose (no chores.js)'), !wk);
      info.chore = ch;
    }
    info.own = M.batch ? inBatch(kind) : null;
    info.deviceErrors = [...D._errs.keys()].slice(errs0);
    info.firstBuild = G.firstBuild[kind] || null;
    info.mergeMs = Object.entries(G.merges).filter(([kv]) => kv === kind || kv.startsWith(kind + ':')).reduce((a, [, v]) => a + v, 0);
    return { png: sheet(cells, 3), info, cols: 3, rows: Math.ceil(cells.length / 3), cw: W, ch: Hh, labels: cells.map((c) => c.label) };
  };

  // ---------------------------------------------------------------------------------------------- rows of a batched kind
  G.rows = async (kind) => {
    const R = rows[kind];
    if (!R) return null;
    const M = meta[kind];
    const first = R.list[0], last = R.list[R.list.length - 1];
    const cells = [], labels = [];
    hideAll(true);
    const one = (tgt, from, lbl) => {
      cam.position.set(...from); cam.lookAt(...tgt); cam.updateMatrixWorld(); step(60); renderer.render(scene, cam);
      const calls = renderer.info.render.calls, tris = renderer.info.render.triangles;
      const d = devAt(first);
      cells.push({ c: grab(), label: kind + ' row ' + lbl + ': ' + calls + ' draws, ' + Math.round(tris / 1000) + 'k tris' + (d && d.bat ? ' (batched)' : ' (not batched)') });
      labels.push(cells[cells.length - 1].label);
      return { calls, tris, batched: !!(d && d.bat) };
    };
    const yT = first[1] + M.view[0];
    const near = one([last[0] + 0.5, yT, last[2] + 0.5], [first[0] - 3.5, yT + 1.2, first[2] + 2.2], 'down the row from 4 m');
    const far = one([(first[0] + last[0]) / 2 + 0.5, yT, first[2] + 0.5], [(first[0] + last[0]) / 2 - 18, yT + 12, first[2] - 34], 'from 40 m');
    hideAll(false);
    return { png: sheet(cells, 2), info: { kind, near, far }, cols: 2, rows: 1, cw: W, ch: Hh, labels };
  };

  // ---------------------------------------------------------------------------------------------- every kind together
  G.together = async () => {
    hideAll(true);
    // (the camera steps back until every device's boxes are inside the picture, under its label strip: the frame timed
    // below draws every kind, and a reader sees them all. Wider than the other cells', to stand near enough to read them)
    const tgt = [RINGX + 0.5, FLOOR + 1.6, RINGZ + 0.5], v = new THREE.Vector3(), fov = cam.fov, topEdge = 1 - 2 * 24 / Hh;
    const corners = ring.map(([kind, x, y, z]) => (meta[kind].pick && meta[kind].pick.length ? meta[kind].pick : [[-0.5, 0, -0.5, 0.5, 2, 0.5]])
      .flatMap((b) => [0, 3].flatMap((i) => [1, 4].flatMap((j) => [2, 5].map((k) => [x + 0.5 + b[i], y + b[j], z + 0.5 + b[k]])))));
    const inside = (p) => { v.set(p[0], p[1], p[2]).project(cam); return Math.abs(v.x) <= 0.97 && v.y >= -0.97 && v.y <= topEdge && v.z < 1; };
    let inView = 0;
    cam.fov = 60; cam.updateProjectionMatrix();
    for (let d = RR; d < RR * 5; d += 0.5) {
      look(tgt, d, Math.PI, 0.6);
      inView = corners.filter((c) => c.every(inside)).length;
      if (inView === ring.length) break;
    }
    step(150);
    const built = ring.filter(([, x, y, z]) => { const d = D.devAt(x, y, z); return d && d.vis; }).length;
    const ms = [];
    const upd = D.update.bind(D);
    D.update = (dt, c) => { const t = performance.now(); upd(dt, c); ms.push(performance.now() - t); };
    const fr = [], up = [];
    for (let i = 0; i < 120; i++) { const t = performance.now(); step(1); up.push(performance.now() - t); }
    D.update = upd;
    // (the whole frame, its draw finished - a pixel read back waits for that, finish() in Chromium does not; 30 of them, or
    // as many as 6 s hold; one before them untimed, which compiles what no sheet before this one drew)
    const gl = renderer.getContext(), px1 = new Uint8Array(4), drawn = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px1);
    renderer.render(scene, cam); drawn();
    for (const t0 = performance.now(); fr.length < 30 && (fr.length < 3 || performance.now() - t0 < 6000);) { const t = performance.now(); step(1); renderer.render(scene, cam); drawn(); fr.push(performance.now() - t); }
    const S = hub && hub.standins;
    const mean = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0);
    const p95 = (a) => { const b = a.slice().sort((x, y) => x - y); return b.length ? b[Math.min(b.length - 1, Math.floor(b.length * 0.95))] : 0; };
    const res = { kinds: ring.length, built, inView, updateMs: +mean(ms).toFixed(3), updateP95: +p95(ms).toFixed(3), stepMs: +mean(up).toFixed(3), frameMs: +mean(fr).toFixed(1), frameP95: +p95(fr).toFixed(1),
      crowdFigures: S && S.crowd ? S.crowd.used : null, draws: renderer.info.render.calls, tris: renderer.info.render.triangles, programs: renderer.info.programs ? renderer.info.programs.length : null };
    const c = grab();
    cam.fov = fov; cam.updateProjectionMatrix();
    hideAll(false);
    return { png: sheet([{ c, label: 'every kind together (' + built + '/' + ring.length + ' built, ' + inView + ' in view): D.update ' + res.updateMs + ' ms, a frame ' + res.frameMs + ' ms, ' + res.crowdFigures + ' crowd figures' }], 1), info: res,
      cols: 1, rows: 1, cw: W, ch: Hh, labels: ['every kind together'] };
  };

  // ---------------------------------------------------------------------------------------------- the effects
  // each effect at its brightest. With nothing sent the stage is watched twice: what its pixels do by themselves, then - for as
  // long as the effect is watched - how far they leave that alone. Then the effect, every frame looked at (90 of a long one's),
  // and the one kept whose picture leaves it most (hollow_shots_common.mjs installLooks); its light, frame by frame, is drawn
  // at the foot of its cell
  G.fx = async () => {
    const cells = [], info = [], gl = renderer.getContext(), px = new Uint8Array(W * Hh * 4), FOOT = 34;
    hideAll(true);
    setLight(true);
    for (const S of fxSites) {
      const Lk = window.__looks(W), floor = { strong: 0, soft: 0 }, light = [], n = Math.round(S.secs * 30), every = Math.ceil(n / 90);
      const watch = (len, by, each) => { for (let i = by; i <= len; i += by) { step(by); renderer.render(scene, cam); gl.readPixels(0, 0, W, Hh, gl.RGBA, gl.UNSIGNED_BYTE, px); each(i / 30); } };
      look([S.at[0] + 0.5, S.at[1] + 1.2, S.at[2] + 0.5], S.dist, 0.5, 0.25);
      step(40);
      watch(Math.max(180, n), 15, () => Lk.learn(px));
      watch(n, Math.max(1, Math.round(n / 10)), () => { const o = Lk.out(px); floor.strong = Math.max(floor.strong, o.strong); floor.soft = Math.max(floor.soft, o.soft); });
      const m = Object.assign({ pos: [S.at[0] + 0.5, S.at[1] + 1, S.at[2] + 0.5] }, S.fields, { t: 'fx', kind: S.fk });
      if (m.pos === null) delete m.pos;
      if (m.from === '@') m.from = S.id;
      let err = null, best = null;
      try { if (hub) hub.onFx(m); else D.onFx(m); } catch (e) { err = e.message; }
      watch(n, every, (t) => {
        const o = Lk.out(px);
        light.push(Lk.light(px));
        if (!best || o.strong > best.strong || (o.strong === best.strong && o.soft > best.soft)) best = Object.assign({ c: grab(), t }, o);
      });
      const how = Lk.shown(best, floor, W * Hh), low = Math.min(...light), high = Math.max(...light), g = best.c.getContext('2d');
      const X = (i) => ((i + 1) / light.length) * W, Y = (v) => Hh - 4 - ((v - low) / Math.max(2, high - low)) * (FOOT - 14);
      g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillRect(0, Hh - FOOT, W, FOOT);
      g.strokeStyle = '#7dffb0'; g.beginPath(); light.forEach((v, i) => (i ? g.lineTo(X(i), Y(v)) : g.moveTo(X(i), Y(v)))); g.stroke();
      g.fillStyle = '#e8f0e8'; g.fillRect((best.t / S.secs) * W - 1, Hh - FOOT, 1, FOOT);
      g.fillStyle = '#9ab0a4'; g.font = '10px monospace'; g.fillText(`its light over ${S.secs} s`, 5, Hh - FOOT + 10);
      const label = S.fk + (S.kind ? ' at ' + S.kind + (S.dev ? '' : ' (kind not on this tree)') : '') + (how ? ` @${best.t.toFixed(2)} s${how === 'faint' ? ' - faint' : ''}` : ` - nothing seen of it in ${S.secs} s`);
      cells.push({ c: best.c, label, bad: !!err });
      info.push({ fx: S.fk, kind: S.kind, device: S.dev, peak: +best.t.toFixed(2), watched: S.secs, strong: best.strong, soft: best.soft, floor, light: [+low.toFixed(2), +high.toFixed(2)], rises: every === 1 ? Lk.rises(light, 30) : null, seen: !!how, faint: how === 'faint', error: err });
    }
    hideAll(false);
    return { png: sheet(cells, 4), info, cols: 4, rows: Math.ceil(cells.length / 4), cw: W, ch: Hh, labels: cells.map((c) => c.label) };
  };

  // ---------------------------------------------------------------------------------------------- a panel over its device
  const ui = document.getElementById('ui');
  let P = null;
  const frames = (n) => new Promise((ok) => { let i = 0; const f = () => { if (P && P.tick) P.tick(1 / 60); if (++i >= n) ok(); else requestAnimationFrame(f); }; requestAnimationFrame(f); });
  // the panel of a kind in one of its states (null: full); part: where a v2 panel shows it (hollow_shots_common.mjs panelPart)
  G.panel = async (kind, variant, part) => {
    const spec0 = data.panels && data.panels[kind] && data.panels[kind][variant === 'empty' ? 'empty' : variant === 'failing' ? 'failing' : 'full'];
    if (!spec0) return { ok: false, why: 'no panel spec for ' + kind + (variant ? ' (' + variant + ')' : '') };
    const so = sites[kind][variant === 'empty' ? 'emp' : 'occ'];
    const m = JSON.parse(JSON.stringify(spec0));
    m.pos = [so.x, so.y, so.z];
    if (part) { m.tab = part.tab; m.vals = data.panels[kind].tabs[part.tab]; }
    while (ui.firstChild) ui.removeChild(ui.firstChild);
    if (P && P.dispose) P.dispose();
    renderer.setSize(PW, PH, false);
    cam.aspect = PW / PH; cam.updateProjectionMatrix();
    setLight(true);
    const M = meta[kind];
    look(midOf(so, M.view[0]), M.view[1], 0.55, M.view[2]); step(30); renderer.render(scene, cam);
    game.player.pos = [so.x + 0.5, so.y + 1, so.z - 2];
    P = DP.devicePanel(game, m);
    P.el.classList.add('win');
    ui.appendChild(P.el);
    uiWin = { kind: 'hdev', obj: P, el: P.el };
    const res = { ok: true, pv: m.pv === 2 ? 2 : 1, state: variant || 'full' };
    if (part) {
      const got = await window.__panelState(P, variant, part.w, m.vals[part.w.w], frames);
      return Object.assign(res, { widget: part.w.w, set: got.set }, got.why ? { ok: false, broke: true, why: got.why } : null);
    }
    await frames(30);
    return res;
  };
  G.panelDone = () => {
    while (ui.firstChild) ui.removeChild(ui.firstChild);
    if (P && P.dispose) P.dispose();
    P = null; uiWin = null;
    renderer.setSize(W, Hh, false);
    cam.aspect = W / Hh; cam.updateProjectionMatrix();
  };
  G.summary = () => ({ notes: G.notes, shaderErrors: G.shaderErrors, programs: renderer.info.programs ? renderer.info.programs.length : null, gpu: G.gpu,
    deviceErrors: [...D._errs.keys()], hub: G.hub, chores: G.chores, kinds: KINDS, sent: sent.slice(0, 20) });
  // a little warm-up: the programs compile, the first builds
  setLight(false);
  step(10);
  return { kinds: KINDS, unknown: G.unknown, notes: G.notes, rows: Object.keys(rows), fx: fxSites.length, hub: G.hub, chores: G.chores, gpu: G.gpu, stage: G.stage };
}

// ============================================================================================== PNG reading (--compare)
// The PNGs this tool writes (8-bit RGBA or RGB, not interlaced: the browser's and Playwright's), decoded with zlib.
function readPng(file) {
  const buf = fs.readFileSync(file);
  let p = 8, w = 0, h = 0, ct = 0, bd = 0;
  const idat = [];
  while (p < buf.length) {
    const len = buf.readUInt32BE(p), type = buf.toString('ascii', p + 4, p + 8), d = buf.subarray(p + 8, p + 8 + len);
    if (type === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); bd = d[8]; ct = d[9]; if (d[12] !== 0) throw new Error('interlaced'); }
    else if (type === 'IDAT') idat.push(d);
    else if (type === 'IEND') break;
    p += 12 + len;
  }
  if (bd !== 8 || (ct !== 6 && ct !== 2)) throw new Error('unsupported PNG (bit depth ' + bd + ', colour type ' + ct + ')');
  const bpp = ct === 6 ? 4 : 3, raw = zlib.inflateSync(Buffer.concat(idat)), stride = w * bpp, px = Buffer.alloc(w * h * bpp);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], src = raw.subarray(y * (stride + 1) + 1, (y + 1) * (stride + 1)), o = y * stride;
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? px[o + x - bpp] : 0, b = y ? px[o - stride + x] : 0, c = x >= bpp && y ? px[o - stride + x - bpp] : 0;
      let v = src[x];
      if (f === 1) v += a; else if (f === 2) v += b; else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const pp = a + b - c, pa = Math.abs(pp - a), pb = Math.abs(pp - b), pc = Math.abs(pp - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      px[o + x] = v & 255;
    }
  }
  return { w, h, bpp, px };
}
// a cell's 8 x 8 average hash (64 bits as 0/1) and its 64-bin luminance histogram (fractions)
function cellPrint(img, x0, y0, cw, ch) {
  const blocks = new Float64Array(64), cnt = new Float64Array(64), hist = new Float64Array(64);
  for (let y = y0; y < Math.min(img.h, y0 + ch); y++) {
    for (let x = x0; x < Math.min(img.w, x0 + cw); x++) {
      const i = (y * img.w + x) * img.bpp, L = 0.2126 * img.px[i] + 0.7152 * img.px[i + 1] + 0.0722 * img.px[i + 2];
      const b = Math.min(7, Math.floor((y - y0) / ch * 8)) * 8 + Math.min(7, Math.floor((x - x0) / cw * 8));
      blocks[b] += L; cnt[b]++; hist[Math.min(63, Math.floor(L / 4))]++;
    }
  }
  let mean = 0;
  for (let b = 0; b < 64; b++) { blocks[b] = cnt[b] ? blocks[b] / cnt[b] : 0; mean += blocks[b] / 64; }
  const tot = hist.reduce((a, v) => a + v, 0) || 1;
  return { hash: Array.from(blocks, (v) => (v > mean ? 1 : 0)), hist: Array.from(hist, (v) => v / tot) };
}
function comparePng(file, prevFile, layout) {
  const a = readPng(file), b = readPng(prevFile);
  if (a.w !== b.w || a.h !== b.h) return { file: path.basename(file), sizeChanged: [b.w, b.h, a.w, a.h], flagged: ['all'] };
  const cols = layout ? layout.cols : 1, rowsN = layout ? layout.rows : 1, cw = layout ? layout.cw : a.w, ch = layout ? layout.ch : a.h;
  const cells = [];
  for (let r = 0; r < rowsN; r++) {
    for (let c = 0; c < cols; c++) {
      const i = r * cols + c;
      if (layout && layout.labels && i >= layout.labels.length) continue;
      const pa = cellPrint(a, c * cw, r * ch, cw, ch), pb = cellPrint(b, c * cw, r * ch, cw, ch);
      const bits = pa.hash.reduce((s, v, k) => s + (v !== pb.hash[k] ? 1 : 0), 0);
      const histL1 = pa.hist.reduce((s, v, k) => s + Math.abs(v - pb.hist[k]), 0);
      cells.push({ cell: i, label: layout && layout.labels ? layout.labels[i] : path.basename(file), bits, histL1: +histL1.toFixed(3), flagged: bits > 10 });
    }
  }
  return { file: path.basename(file), cells, flagged: cells.filter((c) => c.flagged).map((c) => c.label) };
}

// ============================================================================================== the driver
async function main() {
  const { chromium } = createRequire(import.meta.url)('playwright');   // the preinstalled Playwright (found via NODE_PATH)
  const t0 = Date.now();
  const data = serverData(KINDS_ARG.split(',').some((w) => ['all', 'old', 'new', 'live', 'deck1', 'deck2', 'deck3', 'every'].includes(w)) ? 'all' : JSON.stringify(KINDS_ARG.split(',')));
  const srv = await serve();
  const { browser, gpu } = await C.launchBrowser(chromium, GPU);
  const page = await browser.newPage({ viewport: { width: 1280, height: 860 } });
  const errors = [];
  let doing = 'the stage';                                  // (the picture being made: said beside an error)
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.type() + ': ' + m.text() + ' (at ' + doing + ')'); });
  page.on('pageerror', (e) => errors.push('pageerror: ' + String(e && e.stack ? e.stack.split('\n').slice(0, 3).join(' | ') : e)));
  await page.goto(`http://127.0.0.1:${port}/__hdev.html`);
  await page.evaluate(C.installHands);
  await page.evaluate(C.installLooks);
  await page.evaluate(C.installPanelStates);
  const setup = await page.evaluate(pageSetup, { data, opt: { w: CW, h: CH, kinds: KINDS_ARG, effects: C.EFFECTS, chores: fs.existsSync(path.join(ROOT, 'web', 'js', 'hollow', 'chores.js')) } });
  console.log(`${setup.kinds.length} kinds: ${setup.kinds.join(' ')}${setup.hub ? '' : ' (no hub)'}; gpu: ${setup.gpu}; the stage: ${setup.stage.faces} block faces in ${setup.stage.chunks} chunks, meshed in ${setup.stage.ms} ms`);
  for (const n of [...(data.notes || []), ...setup.notes]) console.log('note: ' + n);
  const report = { tool: TOOL, when: new Date().toISOString(), tree: C.treeOf(ROOT), out, size: [CW, CH], gpu, asked: { kinds: setup.kinds, unknown: setup.unknown }, labels: {}, gates: [], kinds: {}, rows: {}, panels: {},
    fx: null, together: null, layouts: {}, lost: [], compare: null };
  for (const k of setup.kinds) report.labels[k] = (data.kinds[k] || {}).label || null;
  // a sheet from the page into the out dir, its cells kept for --compare; one that throws is lost (a gate) and the rest go on
  const sheet = async (name, fn, arg, keep) => {
    doing = name;
    try {
      const r = await page.evaluate(fn, arg);
      if (!r) return;
      const f = path.join(out, name);
      fs.writeFileSync(f, Buffer.from(r.png.split(',')[1], 'base64'));
      report.layouts[name] = { cols: r.cols, rows: r.rows || 1, cw: r.cw, ch: r.ch, labels: r.labels };
      keep(r.info);
      console.log(f);
    } catch (e) { report.lost.push(`${name}: ${String(e.message || e).split('\n')[0]}`); console.log('lost: ' + report.lost[report.lost.length - 1]); }
  };
  for (const k of setup.kinds) {
    if (wantSheet('device')) {
      const place = C.chorePlace(await page.evaluate((kind) => window.__G.choreOf(kind), k));
      await sheet(k + '.png', ([kind, pl]) => window.__G.sheet(kind, pl), [k, place], (info) => { report.kinds[k] = Object.assign({ live: !!(data.kinds[k] || {}).live }, info); });
    }
    if (wantSheet('row')) await sheet('rows_' + k + '.png', (kind) => window.__G.rows(kind), k, (info) => { report.rows[k] = info; });
  }
  if (wantSheet('device') && setup.kinds.length) await sheet('together.png', () => window.__G.together(), null, (info) => { report.together = info; });
  if (wantSheet('fx')) await sheet('fx.png', () => window.__G.fx(), null, (info) => { report.fx = info; console.log('effects seen: ' + info.filter((x) => x.seen).map((x) => x.fx).join(' ')); });
  if (wantSheet('panel')) {
    for (const k of setup.kinds) {
      if (!data.panels || !data.panels[k]) continue;
      report.panels[k] = {};
      for (const v of ['full', 'failing', 'empty', 'seq', 'lock', 'hold']) {
        if (v === 'failing' && !data.panels[k].failing) {
          if ((data.kinds[k] || {}).slots) report.panels[k][v] = { ok: false, why: 'the vital floor never eases this kind (a recovery kind, or a stasis pod whose clock stands): the game shows no failing note here' };
          continue;
        }
        const part = NO_PART[v] ? C.panelPart(data.panels[k].full, v, data.panels[k].tabs) : null;
        if (NO_PART[v] && !part) { report.panels[k][v] = { ok: false, why: NO_PART[v] }; continue; }
        let r = null;
        doing = panelFile(k, v);
        try { r = await page.evaluate(([kind, variant, p]) => window.__G.panel(kind, variant === 'full' ? null : variant, p), [k, v, part]); } catch (e) { r = { ok: false, broke: true, why: String(e.message || e).split('\n')[0] }; }
        report.panels[k][v] = r;
        if (!r.ok) { console.log(`panel ${k} ${v}: ${r.why}`); continue; }
        await new Promise((ok) => setTimeout(ok, 300));
        const f = path.join(out, panelFile(k, v));
        await page.screenshot({ path: f });
        console.log(f + (r.pv === 2 ? '' : '  (a v1 panel: the framework on this tree)'));
      }
      await page.evaluate(() => window.__G.panelDone());
    }
  }
  const sum = await page.evaluate(() => window.__G.summary());
  await browser.close();
  srv.close();
  report.errors = [...new Set(errors)].filter((e) => !/GPU stall|swiftshader|Automatic fallback|GL Driver Message|WebGL: too many errors|THREE\.WebGLRenderer: KHR_parallel_shader_compile/i.test(e));
  report.summary = { programs: sum.programs, gpu: sum.gpu, frameNote: gpu.note,
    shaderErrors: sum.shaderErrors, deviceErrors: sum.deviceErrors, notes: [...(data.notes || []), ...sum.notes], hub: sum.hub, chores: sum.chores, seconds: Math.round((Date.now() - t0) / 1000) };
  // ---- --compare: every PNG against the earlier run's of the same name
  if (COMPARE) {
    const compare = report.compare = [];
    const mine = [...Object.keys(report.layouts), ...Object.entries(report.panels).flatMap(([k, vs]) => Object.keys(vs).filter((v) => vs[v].ok).map((v) => panelFile(k, v)))];
    for (const f of mine) {
      const prev = path.join(COMPARE, f);
      if (!fs.existsSync(prev)) { compare.push({ file: f, new: true, flagged: [] }); continue; }
      try { compare.push(comparePng(path.join(out, f), prev, report.layouts[f])); } catch (e) { compare.push({ file: f, error: e.message, flagged: [] }); }
    }
    fs.writeFileSync(path.join(out, 'compare.json'), JSON.stringify(compare, null, 1));
    const moved = compare.filter((c) => c.flagged && c.flagged.length);
    console.log(`compare: ${compare.length} pictures against ${COMPARE}: ` + (moved.length ? moved.map((c) => c.file + ' (' + c.flagged.length + ')').join(' ') : 'nothing moved (no cell over 10 bits)'));
  }
  // ---- the gates, the files, the exit code
  const gates = judge(report);
  fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify(report, null, 1));
  fs.writeFileSync(path.join(out, 'index.html'), indexHtml(report));
  fs.writeFileSync(path.join(out, 'review.md'), reviewMd(report));
  console.log(path.join(out, 'report.json'));
  console.log(path.join(out, 'review.md'));
  console.log(report.errors.length ? 'browser errors and warnings:\n  ' + report.errors.slice(0, 30).join('\n  ') : 'no browser errors');
  if (sum.shaderErrors.length) console.log('shader errors:\n  ' + sum.shaderErrors.slice(0, 10).join('\n  '));
  for (const g of gates.filter((x) => x.ok === false || x.ok === 'flag')) console.log(`gate ${C.gateWord(g)}: ${g.what}`);
  const code = C.exitOf(gates), n = (f) => gates.filter(f).length;
  console.log(`gates: ${n((g) => g.ok === true)} pass, ${n((g) => g.ok === false)} fail, ${n((g) => g.ok === 'flag')} flagged, ${n((g) => g.ok === null)} not judged; done in ${report.summary.seconds} s, exit ${code}`);
  process.exit(code);
}

main().catch((e) => { console.error(e); process.exit(1); });
