// Screenshots of the Hollow in the interface (docs/hollow.md), from the browser's own modules and a made-up world - no game
// server: Playwright serves web/ itself and answers the API (route mocks), so this runs before the Hollow's server side does.
//
//   node tools/hollow_ui_shots.mjs [<out dir> | --out <dir>] [--only map,f6,menu,atlas,items,panels] [--no-fixtures] [--dry-run]
//        [--review <report.json>]
//
// The out dir is outside the repository (CLIENT 10.1: one inside is refused with exit 2; none given:
// os.tmpdir()/hollow_ui_shots, printed). Writes (and prints any page error or console error - none expected - and the
// messages the page sent):
//   hollow_map.png          the map: two alien hives (one you have been inside), a harrow-ship lifting someone in its beam,
//                           one crossing the sky with its tooltip, the info line
//   hollow_map_key.png      the key's places tab, the hive row hovered (every hive glows); hollow_map_life.png: the ship row
//   hollow_map_refused.png  the panel of a hive you have never set foot in: the server's reason, Travel disabled
//   hollow_map_travel.png   the panel of a hive you have been inside: its journey
//   hollow_f6_on.png / hollow_f6_off.png   the overseer's Alien abduction (UFO) button, enabled / disabled with the reason
//                           in words, and the world bar's Aliens group
//   hollow_npc_menu.png     a held captive's menu with the server's own labels (Open the pod, Device)
//   hollow_atlas.png        every texture of the Hollow's blocks - flat and tiled 2 x 2 - and each block's item icon
//   hollow_items.png        the item sprites, the new icons, a 'hollow' notice and the compass with its hive marks
//   panel_<kind>_<state>.png and panels_<kind>.png   the panel sheet (CONTROLS 7.4): every registered kind's device panel
//                           v2 from the engine's own spec (sentient/hollow/panel.py spec - a kind without a controls table
//                           through its legacy adapter) on a stand-in hive (tests/hollowstand.py) with a woman held in
//                           every place: each tab, the device empty, a failing woman (bled to the vital floor's soft mark,
//                           the device eased by the framework itself; none for a kind the floor never eases), and - where
//                           the panel has them - a running step of a sequence and a locked-out glyph lock (those two values
//                           set in the browser over the real structure). The panel suite's stand-in kinds
//                           (tests/test_hollow_panel.py's Rig: orrery, tk_lab, tk_walk, tk_census, tk_ward - every widget
//                           type) come too, marked as fixtures (--no-fixtures leaves them out). panels.json lists them.
//   review.md               the reader's checklist (CLIENT 10.5): the automatic gates, the content gate, a box per picture;
//                           report.json holds what it was written from (--review <report.json> prints it again, no browser)
// Exit: 0 clean; 1 page errors, a picture or a panel that could not be made; 2 a refused path or group.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import * as C from './hollow_shots_common.mjs';

const TOOL = 'hollow_ui_shots';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const argv = process.argv.slice(2);
const flags = {};
const pos = [];
for (let i = 0; i < argv.length; i++) {
  if (argv[i].startsWith('--')) { flags[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; } else pos.push(argv[i]);
}

// ---------------------------------------------------------------------------------------------- the gates and the review
// The automatic gates (CLIENT 10.5 (1)), from report.json alone; a failed one is the tool's exit code (exitOf)
function judge(P) {
  const g = C.gateList(), errs = P.errors.filter((e) => !/^(panels )?warning: /.test(e));
  P.gates = g.all;
  g(!errs.length, `page errors: ${errs.length}${errs.length ? ' (' + errs.slice(0, 3).join(' | ') + ')' : ''}`, 1);
  g(!P.fatal, `the run: ${P.fatal ? 'broken off - ' + P.fatal.split('\n')[0] : 'every picture asked for made'}`, 1);
  if (P.panels) {
    const K = P.panels.kinds, bare = P.panels.notes.filter((n) => /no server implementation/.test(n)), lost = P.panels.notes.filter((n) => !bare.includes(n));
    g(!lost.length && K.length > 0, `panels: ${K.length} kinds, ${K.reduce((n, k) => n + k.shots.length, 0)} pictures${lost.length ? '; failed: ' + lost.join('; ') : ''}`, 1);
    if (bare.length) g(null, `kinds without a panel on this tree: ${bare.join('; ')}`);
  }
  return g.all;
}
// The review (CLIENT 10.5): the gates, the content gate, a box per picture that was made
const PICTURES = {
  'hollow_map.png': 'the map: two hives (one you have been inside), a ship lifting someone in its beam, one crossing with its tooltip; every mark and the info line legible',
  'hollow_map_key.png': 'the key\'s places tab with the hive row hovered: every hive on the map glows, softly', 'hollow_map_life.png': 'the key\'s life tab with the ship row hovered: the ships told apart',
  'hollow_map_refused.png': 'the panel of a hive you never set foot in: the server\'s reason in words, Travel disabled', 'hollow_map_travel.png': 'the panel of a hive you have been inside: its journey, Travel offered',
  'hollow_f6_on.png': 'the overseer\'s abduction button offered; the world bar\'s Aliens group', 'hollow_f6_off.png': 'the same button disabled, the reason in words',
  'hollow_npc_menu.png': 'a captive\'s menu with the server\'s own labels: freeing her, talking, giving; no verb that harms her', 'hollow_atlas.png': 'every texture tiles without a seam and reads as grown matter; every block\'s icon tells which block it is',
  'hollow_items.png': 'the item sprites and icons read as what they are; the notice, the menu buttons and the compass marks legible',
};
const PANELS = [
  'legible at its own size: no text cut off, overlapping or running out of the frame, every gauge within its scale',
  'plain words and units: no internal key, code or empty value; a disabled control says why',
  'no verb that starts or intensifies a procedure, lengthens a hold or puts anyone into a device (CONTROLS section 0): only looking, caring, easing, freeing, taking what the device has made, breaking it',
];
const STATES = {
  empty: 'nobody held: said in words, nothing offered for a place that is empty', failing: 'her failing vital named in plain words, her gauges those of such a body, the device eased for her',
  step: 'a sequence mid-way (set in the browser): a step done, one running with its progress, the next locked with the reason', lockout: 'the glyph lock locked out (set in the browser): said in words, with the time left',
};
function reviewMd(P) {
  const R = C.reviewHead('The interface shots', { when: P.when, tree: P.tree, out: P.out }), K = P.panels ? P.panels.kinds : [];
  R.push(...C.reviewGates(P.gates), ...C.reviewContent());
  if (P.made.length) R.push('## The pictures', '', ...P.made.map((f) => C.box(`\`${f}\`: ${PICTURES[f]}`)), '');
  if (K.length) R.push('## Every panel picture', '', ...PANELS.map(C.box), '');
  for (const k of K) {
    R.push(`### ${k.kind} - ${k.label}`, '');
    if (k.sheet) R.push(C.box(`\`${k.sheet}\`: every tab and state of the ${k.kind}'s panel side by side, one device throughout`));
    for (const d of k.shots) R.push(C.box(`\`${d.file}\`: ${STATES[d.state] || `the ${d.state} tab, every place held`}`));
    if (k.noFailing) R.push(`- no failing picture: ${k.noFailing}`);
    R.push('');
  }
  return R.join('\n') + '\n';
}
if (typeof flags.review === 'string') C.reviewOnly(flags.review, judge, reviewMd);

// ---------------------------------------------------------------------------------------------- output paths (CLIENT 10.1)
// Everything this tool writes goes into its out dir, outside the repository (hollow_shots_common.mjs: this checkout, the
// main one, every other worktree) - else exit 2 with a one-line reason, before anything is written. With no out dir it
// writes to os.tmpdir()/hollow_ui_shots and says so; --dry-run prints the paths and stops.
const OUT = path.resolve(pos[0] || (typeof flags.out === 'string' ? flags.out : path.join(os.tmpdir(), TOOL)));
C.guardPaths(TOOL, ROOT, [['out dir', OUT]]);
const ONLY = C.namesOf(TOOL, 'only', flags.only, ['map', 'f6', 'menu', 'atlas', 'items', 'panels']);
console.log('out: ' + OUT);
if (flags['dry-run']) process.exit(0);
const { chromium } = createRequire(import.meta.url)('playwright');
fs.mkdirSync(OUT, { recursive: true });

// ---------------------------------------------------------------------------------------------- the registries (Python)
const PY = `
import json, sys
sys.path.insert(0, '.')
from sentient.world import blocks as B
from sentient.items import items as I
st = [{"key": k, "label": lab, "prof": prof, "store": store, "color": "#%02x%02x%02x" % tuple(col), "motif": motif}
      for (k, lab, prof, store, col, motif) in B.STATION_DEFS]
print(json.dumps({"blocks": B.client_registry(), "stations": st, "items": I.client_registry(), "hollow": B.HOLLOW_BLOCKS}))
`;
const py = spawnSync('python3', ['-B', '-c', PY], { cwd: ROOT, env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }), maxBuffer: 64 << 20 });
if (py.status !== 0) { console.error(String(py.stderr)); process.exit(1); }
const REG = String(py.stdout);

// ---------------------------------------------------------------------------------------------- the panel sheet's specs
// Every registered kind's panel v2 from the engine (panel.spec), on a stand-in hive with a woman held in every place: one
// spec per tab, the empty device, a failing woman; then the panel suite's fixture kinds (optional).
const want = (g) => !ONLY || ONLY.includes(g);
const PANEL_PY = C.PY_FAILING + String.raw`
import json, os, sys, traceback
ROOT = sys.argv[1]
FIX = sys.argv[2] == "1"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
out = {"kinds": [], "notes": []}
def last_line():
    return traceback.format_exc(limit=3).strip().splitlines()[-1]
def shots_of(P, H, hive, dev, Dv, kind, label, fixture, failing=None, empty=None):
    m0 = P.spec(H, hive, dev, None, D=Dv)
    tabs = [t.get("id") for t in m0.get("tabs") or []]
    e = {"kind": kind, "label": label, "fixture": fixture, "tabs": tabs, "shots": []}
    for t in tabs:
        e["shots"].append({"state": t, "spec": P.spec(H, hive, dev, None, tab=t, D=Dv)})
    if empty is not None:
        e["shots"].append({"state": "empty", "spec": P.spec(H, hive, empty, None, D=Dv)})
    if failing is not None:
        HF, hivef, devf = failing
        e["shots"].append({"state": "failing", "spec": P.spec(HF, hivef, devf, None, tab="held", D=HF.devices)})
    elif not fixture:
        e["no_failing"] = "it holds nobody" if not int(dev.get("slots") or 0) else "the vital floor never eases it (a recovery kind, or a pod whose clock stands): the game shows no failing note here"
    return e
try:
    import hollowstand as HS
    from sentient.hollow import devices as D, kindspec as KS, panel as P
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    for i, k in enumerate(sorted(KS.SPECS)):
        if k not in D.KINDS:
            out["notes"].append("%s: no server implementation on this tree - no panel" % k)
            continue
        try:
            dev = HS.device(H, hive, k)
            empty = HS.device(H, hive, k)
            held = []
            for s in range(int(dev.get("slots") or 0)):
                w = HS.woman(H, "w_%s_%d" % (k, s), seed=300 + 5 * i + s, age=25.0 + (i + s) % 17)
                HS.hold_in(H, hive, dev, w, s)
                held.append(w)
            fh = failing_hold(HS, D, k, 700 + 5 * i, 25.0 + i % 17) if held else None
            out["kinds"].append(shots_of(P, H, hive, dev, H.devices, k, KS.SPECS[k].get("label") or k, False, fh, empty))
        except Exception:
            out["notes"].append("%s: its panel failed: %s" % (k, last_line()))
except Exception:
    out["notes"].append("the stand-in hive failed: %s" % last_line())
if FIX:
    try:
        import test_hollow_panel as TP
        from sentient.hollow import panel as P
        R = TP.Rig(kinds=("orrery", "tk_lab", "tk_walk", "tk_census", "tk_ward"))
        for kd, dev in R.dev.items():
            try:
                R.near(dev)
                out["kinds"].append(shots_of(P, R.H, R.hive, dev, R.D, kd, kd + " (the panel suite's fixture)", True))
            except Exception:
                out["notes"].append("fixture %s: %s" % (kd, last_line()))
    except Exception:
        out["notes"].append("the panel suite's fixture kinds (tests/test_hollow_panel.py Rig): %s" % last_line())
print(json.dumps(out))
`;
function panelSpecs() {
  const r = spawnSync('python3', ['-B', '-c', PANEL_PY, ROOT, flags['no-fixtures'] ? '0' : '1'], { cwd: ROOT, encoding: 'utf8', maxBuffer: 256 << 20,
    env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
  if (r.status !== 0) throw new Error('the panel specs failed:\n' + r.stderr);
  return JSON.parse(r.stdout);
}
const PANEL_PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/css/style.css">
<style>html,body{overflow:hidden;margin:0;background:#0b0d0c} #bg{position:fixed;inset:0;background:radial-gradient(ellipse at 30% 40%,#24302a 0%,#0d1210 55%,#050706 100%)} #ui{position:fixed;inset:0}</style>
</head><body><div id="bg"></div><div id="ui"></div></body></html>`;

// ---------------------------------------------------------------------------------------------- the made-up world
const SIZE = 2048;
const MAP = {
  size: SIZE, player: [1000, 1000], spawn: [1000, 1000],
  civs: [{ id: 0, name: 'The Ashen League', color: '#c94f4f', culture: 'norse', fallen: false }, { id: 1, name: 'Verdant March', color: '#4fa3c9', culture: 'celtic', fallen: false }],
  towns: [
    { id: 't1', name: 'Ashford', x: 1000, z: 1000, type: 'town', culture: 'norse', civ: 0, destroyed: false, r: 60, pop: 140 },
    { id: 't2', name: 'Greyfen', x: 1260, z: 820, type: 'village', culture: 'celtic', civ: 1, destroyed: false, r: 40, pop: 60 },
    { id: 't3', name: 'Kettenwerk', x: 700, z: 1260, type: 'city', culture: 'norse', civ: 0, destroyed: false, r: 90, pop: 520 },
  ],
  roads: [{ pts: [[1000, 1000], [1120, 900], [1260, 820]], mat: 'gravel' }, { pts: [[1000, 1000], [860, 1130], [700, 1260]], mat: 'cobble_road' }],
  rivers: [{ pts: [[600, 800], [900, 900], [1150, 1080], [1400, 1250]], w: 7 }],
};
const HIVES = [
  { id: 'hive:h1', kind: 'hive', name: 'The Hollow of Greyfen', x: 1190, z: 905, r: 24, visited: false, alive: true },
  { id: 'hive:h2', kind: 'hive', name: 'Thorncairn Hive', x: 830, z: 1150, r: 24, visited: true, alive: true },
];
const TRAVEL = { visited: ['t1'], discovered: ['t1', 't2', 't3'], here: 't1', busy: false, creative: false, marker: null, view: null, bookmarks: [],
  places: [...HIVES, { id: 'site:p1', kind: 'site', site: 'stone_circle', name: 'The Nine Maidens', x: 1080, z: 1150, found: true, builder: 'the old ones' }] };
const PLANS = {
  'hive:h1': { to: 'hive:h1', kind: 'hive', ok: false, reason: 'You have never set foot inside The Hollow of Greyfen: you can travel only to a hive you have walked into.' },
  'hive:h2': { to: 'hive:h2', kind: 'hive', ok: true, creative: false, instant: false, dist: 236, road: 180, boat: 0, straight: 211, dur: 0.12, label: '2 hours', depart: 'Day 3, 09:10',
    arrive: 'Day 3, 11:05', arrive_t: 0, nights: 0, rests: 0, pace: 'on foot', mount: null, arrival: 'outside its wall of bone', arrival_kind: 'hive', party: [], pets: [], chain: null,
    stays: [], supplies: { meals: 2, drinks: 1 }, forecast: { hunger: 0.3, thirst: 0.4, energy: 0.7, ate: 0, drank: 1 }, route: [[1000, 1000], [930, 1070], [830, 1150]], reason: null },
};
const AWAY = { t: 'explorers_away', list: [{ id: 'x1', kind: 'expedition', state: 'travelling', leg: 1, leader: 'Edda Morn', members: ['Edda Morn', 'Tobin Reed'], size: 2, town: 'Ashford',
  tid: 't1', pos: [1110, 1040], to: 'the Nine Maidens', goal: [1080, 1150], dir: [-0.27, 0.96], active: false, days: 0.6, found: 1 }] };
const UFOS = { t: 'ufos', list: [
  { id: 'u1', pos: [1150, 960], state: 'beam', alt: 0.55, beam: 1, dir: null },
  { id: 'u2', pos: [905, 1052], state: 'cruise', alt: 0.9, beam: 0, dir: [0.8, -0.6] },
] };

// the land under it all: a small PNG of meadows, woods and a river (stretched over the world by the map)
function terrainPng(n) {
  const rnd = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
  const noise = (x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, sm = (t) => t * t * (3 - 2 * t);
    const a = rnd(xi, yi), b = rnd(xi + 1, yi), c = rnd(xi, yi + 1), d = rnd(xi + 1, yi + 1);
    return a + (b - a) * sm(fx) + (c - a) * sm(fy) + (a - b - c + d) * sm(fx) * sm(fy);
  };
  const raw = Buffer.alloc((n * 3 + 1) * n);
  for (let y = 0; y < n; y++) {
    raw[y * (n * 3 + 1)] = 0;
    for (let x = 0; x < n; x++) {
      const v = noise(x / 22, y / 22) * 0.6 + noise(x / 7, y / 7) * 0.3 + noise(x / 2.5, y / 2.5) * 0.1;
      const c = v < 0.32 ? [58, 92, 54] : v < 0.62 ? [86, 124, 66] : v < 0.78 ? [112, 132, 78] : [128, 120, 96];
      const i = y * (n * 3 + 1) + 1 + x * 3;
      raw[i] = c[0]; raw[i + 1] = c[1]; raw[i + 2] = c[2];
    }
  }
  const chunk = (type, data) => {
    const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
    const td = Buffer.concat([Buffer.from(type), data]);
    const crc = Buffer.alloc(4); crc.writeUInt32BE(zlib.crc32(td) >>> 0);
    return Buffer.concat([len, td, crc]);
  };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(n, 0); ihdr.writeUInt32BE(n, 4); ihdr[8] = 8; ihdr[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}

// ---------------------------------------------------------------------------------------------- the page
const PAGE = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>The Hollow - interface shots</title>
<link rel="stylesheet" href="/css/style.css">
<script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script>
<style>
  body { background: #101310; overflow: hidden; }
  #sheet { position: fixed; inset: 0; overflow: hidden; padding: 16px; color: #e8dcc0; font: 12px var(--font); }
  #sheet h2 { font: 600 15px var(--head); color: var(--brass2); margin: 10px 0 6px; }
  .cells { display: flex; flex-wrap: wrap; gap: 10px 12px; }
  .cell { display: flex; flex-direction: column; align-items: center; gap: 3px; width: 140px; }
  .cell canvas { image-rendering: pixelated; border-radius: 4px; box-shadow: 0 0 0 1px #000; }
  .cell span { font: 10px Consolas, monospace; color: #b8ad92; text-align: center; word-break: break-all; }
  .icons .cell { width: 70px; }
  .icons .ri { width: 40px; height: 40px; }
  .icons .ri.sm { width: 20px; height: 20px; }
  .dark { background: rgba(0,0,0,.35); padding: 10px; border-radius: 14px; }
</style></head><body><div id="ui"></div><div id="sheet" class="hidden"></div>
<script type="module">
import { installIcons, icon } from '/js/icons.js';
import { MapWindow } from '/js/map.js';
import { Admin } from '/js/admin.js';
import { NPCMenu } from '/js/panels.js';
import { buildBlockTextures, paint, S } from '/js/textures.js';
import { initSprites, drawSprite, blockIcon } from '/js/sprites.js';
import { MarkerBeacon } from '/js/beacon.js';
import { h, clear } from '/js/util.js';
installIcons();
const REG = await (await fetch('/__reg.json')).json();
const tex = buildBlockTextures(REG.blocks, REG.stations);
const reg = { blocks: REG.blocks, items: REG.items, clothes: {}, species: { wolf: {}, deer: {} } };
initSprites(reg, tex);
const sent = window.__sent = [];
const game = window.__game = {
  player: { pos: [1000, 64, 1000], yaw: 0.6, ready: true, fly: false },
  mapInfo: ${JSON.stringify(MAP)},
  entities: { map: new Map(), apps: new Map(), pick: () => null },
  settings: { controls: { fov: 90, keys: {} }, gameplay: { show_thoughts: true }, graphics: {} },
  link: { send: (m) => sent.push(m), emit() {} },
  ui: { notify: (k, t) => sent.push({ notify: k, text: t }), find: () => null, isOpen: () => false, showTip() {}, hideTip() {}, compass: null },
  marker: null, bookmarks: [], creative: false, mapView: null, mapFilter: null,
  hives: [{ id: 'h1', name: 'The Hollow of Greyfen', x: 1190, z: 905, visited: false, alive: true }, { id: 'h2', name: 'Thorncairn Hive', x: 830, z: 1150, visited: true, alive: true }],
  world: { chunks: new Map(), get: () => 0, raycast: () => null, materials: { shared: { uCut: { value: 9999 } } } },
  reg, tex, inv: { hotbar: 0, slots: [] }, env: { clock: { tod: 0.4, scale: 1 } }, hud: {}, admin: { camOn: false }, audio: null,
  input: { uiMode: false, unlock() {}, isDown: () => false },
  canvas: document.createElement('canvas'),
  creatureMenu() {}, onUIClosed() {},
};
const ui = document.getElementById('ui'), sheet = document.getElementById('sheet');
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (fn, ms = 8000) => { const t0 = performance.now(); while (!fn() && performance.now() - t0 < ms) await wait(50); return fn(); };
const cellOf = (canvas, label, w) => h('div', { class: 'cell', style: w ? { width: w + 'px' } : null }, canvas, h('span', {}, label));
const scaled = (src, k) => { const c = document.createElement('canvas'); c.width = src.width * k; c.height = src.height * k; const g = c.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(src, 0, 0, c.width, c.height); return c; };
const texCanvas = (t, k, tiles = 1) => {
  const c = document.createElement('canvas'); c.width = c.height = S * k * tiles;
  const g = c.getContext('2d'); g.imageSmoothingEnabled = false;
  const src = document.createElement('canvas'); src.width = src.height = S;
  const img = src.getContext('2d').createImageData(S, S); img.data.set(t.d); src.getContext('2d').putImageData(img, 0, 0);
  for (let y = 0; y < tiles; y++) for (let x = 0; x < tiles; x++) g.drawImage(src, x * S * k, y * S * k, S * k, S * k);
  return c;
};
let map = null, admin = null;
window.__shots = {
  async map() {
    sheet.classList.add('hidden');
    map = new MapWindow(game);
    map.el.classList.add('win');
    ui.appendChild(map.el);
    await until(() => map._travelKnown && map.ufos.size === 2 && map.exps.size === 1);
    map.cx = 1000; map.cz = 1035; map.scale = 1.05; map.draw();
    await wait(400);
    return { hives: map._hives().map((q) => [q.id, q.visited]), ufos: map.ufos.size, info: map.info.textContent };
  },
  screenOf(x, z) { const r = map.canvas.getBoundingClientRect(); return [r.left + r.width / 2 + (x - map.cx) * map.scale, r.top + r.height / 2 + (z - map.cz) * map.scale]; },
  ufoAt(id) { const u = map.ufos.get(id); const [x, z] = map._expPos(u, performance.now()); return this.screenOf(x, z); },
  async key(tab, cat) {
    const key = map.key;
    if (key.classList.contains('closed')) key.querySelector('.mk-head').click();
    key.querySelector('.mk-tab[data-k=' + tab + ']').click();
    await wait(150);
    const row = key.querySelector('.mk-row.sw[data-cat=' + cat + ']');
    if (row) row.dispatchEvent(new MouseEvent('mouseenter'));
    await wait(300);
    return { rows: key.querySelectorAll('.mk-row').length, row: row ? row.textContent : null, count: row ? row.querySelector('.mk-n').textContent : null };
  },
  unhover() { if (map.key) for (const r of map.key.querySelectorAll('.mk-row')) r.dispatchEvent(new MouseEvent('mouseleave')); map.keyHover = null; },
  async hive(id) {
    const q = map._hives().find((x) => x.id === id);
    await map.select(q);
    await until(() => map.plan);
    await wait(500);
    const s = map.side;
    return { cls: s.className, name: (s.querySelector('.tname') || {}).textContent, kind: (s.querySelector('.tkind') || {}).textContent,
      why: (s.querySelector('.why') || {}).textContent || null, go: s.querySelector('.btn.go') ? { text: s.querySelector('.btn.go').textContent, disabled: s.querySelector('.btn.go').disabled } : null,
      bookmark: !!s.querySelector('.bm-toggle'), rows: [...s.querySelectorAll('td.k')].map((x) => x.textContent) };
  },
  closeMap() { if (map) { map.dispose(); map.el.remove(); map = null; } },
  async f6(ok) {
    if (!admin) {
      admin = new Admin(game);
      admin.active = true;
      admin._build();
    }
    const d = { id: 'n7', name: 'Mira Vell', age: 29, sex: 'f', alive: true, profession: 'weaver', town: 'Greyfen', activity: 'walking home',
      inv: { slots: [] }, outfit: {}, needs: { social: 0.6, fun: 0.4 }, vitals: { hunger: 0.7, thirst: 0.6, energy: 0.8, hr: 72, bp: '118/76', spo2: 98, temp: 36.8, blood: 5, blood_max: 5, pain: 0, conscious: 1 },
      emotions: { fear: 0.1, joy: 0.3 }, thoughts: [[0, 'The mill road is quiet tonight.']],
      ufo: ok ? { ok: true, why: '', hive: 'the Hollow of Greyfen' } : { ok: false, why: 'She is held in a Display Stand: the ship cannot lift her out of its field.' } };
    admin.onInspect(d);
    await wait(500);
    const b = document.querySelector('#adminpanel .adm-ufo .btn');
    const bar = document.getElementById('adminbar');
    return { btn: b ? { text: b.textContent, disabled: b.disabled, title: b.title } : null, why: (document.querySelector('#adminpanel .adm-ufo-why') || {}).textContent,
      aliens: bar ? [...bar.querySelectorAll('.btn')].map((x) => x.textContent).filter((t) => /Hive|UFO/.test(t)) : [] };
  },
  closeF6() { for (const el of document.querySelectorAll('#admintools, #adminbar, .adm-banner, #adminpanel')) el.remove(); admin = null; },
  async npcMenu() {
    const m = new NPCMenu(game, { id: 'n7', name: 'Mira Vell', menu: ['talk', 'device', 'free', 'give', 'thoughts', 'inventory'], labels: { free: 'Open the pod', device: 'Device' },
      rel: { like: 0.1, trust: 0.2, familiarity: 0.3, romance: 0, fear: 0.55 }, emotions: [['fear', 0.8], ['sadness', 0.5]], activity: 'held in a Transport Rack berth' });
    m.el.classList.add('win');
    ui.appendChild(m.el);
    await wait(500);
    const btns = [...m.el.querySelectorAll('.npc-actions .btn')];
    btns.find((b) => /Open the pod/.test(b.textContent)).click();
    btns.find((b) => /Device/.test(b.textContent)).click();
    await wait(200);
    window.__menu = m;
    return { buttons: btns.map((b) => [b.textContent, b.className, (b.querySelector('.ri') || {}).className || null]), log: [...m.el.querySelectorAll('.talklog div')].map((x) => x.textContent) };
  },
  closeMenu() { if (window.__menu) { window.__menu.dispose(); window.__menu.el.remove(); window.__menu = null; } },
  atlas() {
    clear(sheet).classList.remove('hidden');
    const names = [...new Set(REG.hollow.flatMap((i) => Object.values(REG.blocks[i].tex)))];
    sheet.appendChild(h('h2', {}, 'Textures of the Hollow (' + names.length + ') - flat at 3x, then tiled 2 x 2'));
    const box = h('div', { class: 'cells' });
    for (const n of names) box.appendChild(cellOf(h('div', { style: { display: 'flex', gap: '4px' } }, texCanvas(paint(n), 3), texCanvas(paint(n), 1.5, 2)), n, 206));
    sheet.appendChild(box);
    sheet.appendChild(h('h2', {}, 'Their item icons'));
    const icons = h('div', { class: 'cells dark' });
    for (const i of REG.hollow) icons.appendChild(cellOf(blockIcon(i), REG.blocks[i].name, 92));
    sheet.appendChild(icons);
    return names.length;
  },
  items() {
    clear(sheet).classList.remove('hidden');
    sheet.appendChild(h('h2', {}, 'Item sprites (the Hollow, and the collar and rope they share a kind with)'));
    const box = h('div', { class: 'cells dark' });
    for (const k of ['hollow_tether', 'thrall_crown', 'hive_sigil', 'lumen_cell', 'chitin_plate', 'neural_silk', 'hollow_gel', 'hollow_lash', 'npc_collar', 'rope', 'tourniquet']) {
      const d = REG.items[k];
      if (d) box.appendChild(cellOf(scaled(drawSprite(d.sprite), 5), k + ' (' + d.sprite.t + ')', 100));
    }
    sheet.appendChild(box);
    sheet.appendChild(h('h2', {}, 'Icons'));
    const ib = h('div', { class: 'cells icons dark' });
    for (const n of ['hive', 'ufo', 'crown', 'tether', 'pod', 'gland', 'cocoon', 'organ', 'wheel', 'maw', 'bell', 'cradle', 'memory', 'vine', 'sigil', 'gem', 'unlock'])
      ib.appendChild(h('div', { class: 'cell' }, icon(n), icon(n, 'sm'), h('span', {}, n)));
    sheet.appendChild(ib);
    sheet.appendChild(h('h2', {}, 'A notice of the kind hollow, beside an ordinary one; the NPC menu buttons'));
    sheet.appendChild(h('div', { id: 'notify', style: { position: 'static', alignItems: 'flex-start' } },
      h('div', { class: 'note hollow' }, icon('hive', 'note-ic'), 'Lights in the sky over Greyfen - and Ada Fenn is gone.'),
      h('div', { class: 'note info' }, icon('info', 'note-ic'), 'An ordinary notice, for comparison.')));
    sheet.appendChild(h('div', { class: 'npc-actions', style: { maxWidth: '520px' } }, h('button', { class: 'btn small hollow' }, icon('unlock'), 'Unclamp her'), h('button', { class: 'btn small hollow' }, icon('hive'), 'Device'),
      h('button', { class: 'btn small' }, icon('thoughts'), 'Read thoughts')));
    // the compass with the hives you know: one you have been inside ahead of you, one near you behind you (its arrow)
    sheet.appendChild(h('h2', {}, 'The compass: a hive you have been inside ahead, a near one behind you (the arrow at the end)'));
    const strip = h('div', { class: 'strip' });
    const comp = h('div', { id: 'compass', style: { position: 'relative' } }, strip, h('div', { class: 'needle' }));
    sheet.appendChild(h('div', { class: 'compass-wrap', style: { width: '320px' } }, comp));
    game.ui.compass = comp;
    game.player.pos = [1000, 64, 1000]; game.player.yaw = 0;      // (facing north: -z)
    game.hives = [{ id: 'h2', name: 'Thorncairn Hive', x: 1060, z: 700, visited: true, alive: true }, { id: 'h3', name: 'Near Hive', x: 1000, z: 1150, visited: false, alive: true },
      { id: 'h4', name: 'Far Hive', x: 4000, z: 1000, visited: false, alive: true }];
    const b = new MarkerBeacon(game);
    b._hiveMarks();
    return { marks: [...comp.querySelectorAll('.mk-compass.hive')].map((e) => e.className + ' @' + e.style.left), at: b.hivesAt };
  },
};
window.__ready = true;
</script></body></html>`;

// ---------------------------------------------------------------------------------------------- run
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.html': 'text/html', '.json': 'application/json', '.txt': 'text/plain' };
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 760 } });
const errors = [];
page.on('console', (m) => { if ((m.type() === 'error' || m.type() === 'warning') && !/GL Driver Message/.test(m.text())) errors.push(m.type() + ': ' + m.text()); });
page.on('pageerror', (e) => errors.push('pageerror: ' + String(e.stack || e)));
const asked = [];
await page.route('**/*', async (route) => {
  const u = new URL(route.request().url());
  const json = (o) => route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(o) });
  if (u.pathname === '/' || u.pathname === '/shots.html') return route.fulfill({ status: 200, contentType: 'text/html', body: PAGE });
  if (u.pathname === '/__reg.json') return route.fulfill({ status: 200, contentType: 'application/json', body: REG });
  if (u.pathname.startsWith('/api/')) {
    asked.push(u.pathname + u.search);
    const p = u.pathname.slice(5);
    if (p === 'travel') return json(TRAVEL);
    if (p === 'travel/plan') return json(PLANS[u.searchParams.get('to')] || { ok: false, reason: 'You know of no such place.', error: 'unknown' });
    if (p === 'explorers/away') return json(AWAY);
    if (p === 'hollow/ufos') return json(UFOS);
    if (p === 'worldmap.png') return route.fulfill({ status: 200, contentType: 'image/png', body: terrainPng(256) });
    return route.fulfill({ status: 404, contentType: 'application/json', body: JSON.stringify({ error: 'unknown endpoint ' + p }) });
  }
  const file = path.join(ROOT, 'web', path.normalize(u.pathname).replace(/^([/\\])+/, ''));
  if (!file.startsWith(path.join(ROOT, 'web')) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) return route.fulfill({ status: 404, body: 'no such file' });
  return route.fulfill({ status: 200, contentType: TYPES[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) });
});
const made = [];
const shot = async (name) => { await page.screenshot({ path: path.join(OUT, name + '.png') }); made.push(name + '.png'); };
const report = { tool: TOOL, when: new Date().toISOString(), tree: C.treeOf(ROOT), out: OUT, gates: [] };
try {
  if (!['map', 'f6', 'menu', 'atlas', 'items'].some(want)) throw new Error('__skip__');
  await page.goto('http://hollow.shots/');
  await page.waitForFunction(() => window.__ready, null, { timeout: 60000 });
  const S = (fn, arg) => page.evaluate(fn, arg);
  if (want('map')) {
  report.map = await S(() => window.__shots.map());
  const [ux, uy] = await S(() => window.__shots.ufoAt('u2'));
  await page.mouse.move(ux, uy);
  await page.waitForTimeout(400);
  report.tip = await S(() => { const t = document.querySelector('#mapwin .etip'); return { shown: !t.classList.contains('hidden'), ufo: t.classList.contains('ufo'), text: t.textContent }; });
  await shot('hollow_map');
  await page.mouse.move(5, 5);
  report.keyPlaces = await S(() => window.__shots.key('places', 'hive'));
  await shot('hollow_map_key');
  report.keyLife = await S(() => window.__shots.key('life', 'ufo'));
  await shot('hollow_map_life');
  await S(() => window.__shots.unhover());
  report.refused = await S(() => window.__shots.hive('hive:h1'));
  await shot('hollow_map_refused');
  report.travel = await S(() => window.__shots.hive('hive:h2'));
  await shot('hollow_map_travel');
  await S(() => window.__shots.closeMap());
  }
  if (want('f6')) {
  report.f6on = await S(() => window.__shots.f6(true));
  await shot('hollow_f6_on');
  report.f6off = await S(() => window.__shots.f6(false));
  await shot('hollow_f6_off');
  await S(() => window.__shots.closeF6());
  }
  if (want('menu')) {
  report.menu = await S(() => window.__shots.npcMenu());
  await shot('hollow_npc_menu');
  await S(() => window.__shots.closeMenu());
  }
  if (want('atlas')) {
  report.atlas = await S(() => window.__shots.atlas());
  await page.setViewportSize({ width: 1280, height: 1640 });
  await shot('hollow_atlas');
  await page.setViewportSize({ width: 1280, height: 760 });
  }
  if (want('items')) {
  report.items = await S(() => window.__shots.items());
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.waitForTimeout(900);                     // (the notices' spring in)
  await shot('hollow_items');
  }
  report.sent = await S(() => window.__sent);
} catch (e) {
  if (e.message !== '__skip__') report.fatal = String(e.stack || e);
}
// ---------------------------------------------------------------------------------------------- the panel sheet (CONTROLS 7.4)
if (want('panels') && !report.fatal) {
  try {
    const SP = panelSpecs();
    report.panels = { kinds: [], notes: SP.notes };
    for (const n of SP.notes) console.log('note: ' + n);
    const pp = await browser.newPage({ viewport: { width: 900, height: 1180 } });
    pp.on('console', (m) => { if ((m.type() === 'error' || m.type() === 'warning') && !/GL Driver Message/.test(m.text())) errors.push('panels ' + m.type() + ': ' + m.text()); });
    pp.on('pageerror', (e) => errors.push('panels pageerror: ' + String(e.stack || e)));
    await pp.route('**/*', async (route) => {
      const u = new URL(route.request().url());
      if (u.pathname === '/' || u.pathname === '/panels.html') return route.fulfill({ status: 200, contentType: 'text/html', body: PANEL_PAGE });
      const file = path.join(ROOT, 'web', path.normalize(u.pathname).replace(/^([/\\])+/, ''));
      if (!file.startsWith(path.join(ROOT, 'web')) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) return route.fulfill({ status: 404, body: 'no such file' });
      return route.fulfill({ status: 200, contentType: TYPES[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) });
    });
    await pp.goto('http://hollow.panels/panels.html');
    await pp.evaluate(async () => {
      const icons = await import('/js/icons.js');
      icons.installIcons();
      const DP = await import('/js/hollow/devpanel.js');
      const sent = [];
      const game = { link: { send: (m) => sent.push(m) }, player: { pos: [0, 0, 0], dead: false }, world: { get: () => -1 }, reg: { blocks: {}, items: {} },
        ui: { win: null, find() { return this.win; }, close(w) { this.win = null; if (w && w.obj) w.obj.dispose(); }, top() { return this.win; } },
        entities: { map: new Map() }, hollow: { devices: { preview() {} } }, audio: null, settings: { graphics: {}, gameplay: {}, controls: { keys: {} } } };
      let P = null;
      const ui = document.getElementById('ui');
      const frames = (n) => new Promise((ok) => { let i = 0; const f = () => { if (P && P.tick) P.tick(1 / 60); if (++i >= n) ok(); else requestAnimationFrame(f); }; requestAnimationFrame(f); });
      const widgetsOf = (m) => {
        const out = [];
        const walk = (w, tab) => { if (!w || typeof w !== 'object') return; out.push([w, tab]); for (const k of w.kids || []) walk(k, tab); };
        for (const t of m.tabs || []) for (const w of t.kids || []) walk(w, t.id);
        return out;
      };
      window.__panel = async (m, state) => {
        while (ui.firstChild) ui.removeChild(ui.firstChild);
        if (P && P.dispose) P.dispose();
        game.player.pos = [m.pos[0] + 0.5, m.pos[1] + 1, m.pos[2] + 1.5];
        P = DP.devicePanel(game, m);
        P.el.classList.add('win');
        ui.appendChild(P.el);
        game.ui.win = { kind: 'hdev', obj: P, el: P.el };
        const res = { pv: m.pv === 2 ? 2 : 1, set: null };
        if (m.pv === 2 && m.tab && P.setTab) P.setTab(m.tab);
        if (state === 'step' || state === 'lockout') {
          const W = widgetsOf(m), w = W.find(([x]) => x.type === (state === 'step' ? 'seq' : 'lock'));
          if (!w) return Object.assign(res, { none: true });
          if (w[1] && P.setTab) P.setTab(w[1]);
          const steps = w[0].steps || w[0].kids || [];
          const v = state === 'step' ? { st: steps.map((x, i) => (i === 0 ? ['done', null, 1] : i === 1 ? ['run', null, 0.45] : ['locked', 'An earlier step first.', 0])) }
            : { clue: [1, 2, 0], st: 'out', t0: null, tries: 3, until: 30 };
          P.onLive({ pos: P.pos, sig: P.sig, focus: 0, tab: w[1], rt: 60, v: 2, vals: { [w[0].w]: v } });
          const wd = P.widgets && P.widgets[w[0].w];
          if (wd && wd.el) wd.el.scrollIntoView({ block: 'center' });
          res.set = w[0].w;
        }
        await frames(30);
        const r = P.el.getBoundingClientRect();
        return Object.assign(res, { x: r.left, y: r.top, w: r.width, h: r.height });
      };
    });
    for (const K of SP.kinds) {
      const done = [];
      const states = K.shots.map((x) => [x.state, x.spec]);
      // a running step and a locked-out lock, over the occupied device's first spec, where the panel has them
      const base = (K.shots.find((x) => x.state === 'held') || K.shots[0] || {}).spec;
      if (base) { states.push(['step', base]); states.push(['lockout', base]); }
      for (const [state, spec] of states) {
        const r = await pp.evaluate(([m, st]) => window.__panel(m, st), [spec, state]);
        if (r.none) continue;
        const clip = { x: Math.max(0, r.x - 8), y: Math.max(0, r.y - 8), width: Math.min(900, r.w + 16), height: Math.min(1180, r.h + 16) };
        const file = path.join(OUT, `panel_${K.kind}_${state}.png`);
        await pp.screenshot({ path: file, clip });
        done.push({ state, file: path.basename(file), pv: r.pv, set: r.set, size: [Math.round(r.w), Math.round(r.h)] });
      }
      report.panels.kinds.push({ kind: K.kind, label: K.label, fixture: K.fixture, tabs: K.tabs, noFailing: K.no_failing || null, shots: done });
      console.log(`panels ${K.kind}${K.fixture ? ' (fixture)' : ''}: ${done.map((d) => d.state).join(' ')}`);
    }
    // a contact sheet per kind (every tab and state side by side, its label under each)
    const sheetPage = await browser.newPage({ viewport: { width: 800, height: 600 } });
    for (const K of report.panels.kinds) {
      const imgs = K.shots.map((d) => ({ label: d.state + (d.set ? ' (' + d.set + ', set in the browser)' : ''), url: 'data:image/png;base64,' + fs.readFileSync(path.join(OUT, d.file)).toString('base64') }));
      const png = await sheetPage.evaluate(async ({ imgs, title }) => {
        const load = (u) => new Promise((ok, bad) => { const im = new Image(); im.onload = () => ok(im); im.onerror = bad; im.src = u; });
        const ims = await Promise.all(imgs.map((x) => load(x.url)));
        const cw = Math.max(...ims.map((i) => i.width)), ch = Math.max(...ims.map((i) => i.height)), cols = Math.min(4, ims.length), rows = Math.ceil(ims.length / cols);
        const c = document.createElement('canvas'); c.width = cw * cols; c.height = (ch + 20) * rows + 26;
        const g = c.getContext('2d'); g.fillStyle = '#0b0d0c'; g.fillRect(0, 0, c.width, c.height);
        g.fillStyle = '#e8dcc0'; g.font = '15px sans-serif'; g.fillText(title, 8, 18);
        ims.forEach((im, i) => { const x = (i % cols) * cw, y = 26 + Math.floor(i / cols) * (ch + 20); g.drawImage(im, x, y); g.fillStyle = '#b8ad92'; g.font = '12px monospace'; g.fillText(imgs[i].label, x + 6, y + ch + 14); });
        return c.toDataURL('image/png');
      }, { imgs, title: K.kind + ' - ' + K.label + (K.fixture ? '' : ' (stand-in hive, the engine\'s spec)') });
      K.sheet = 'panels_' + K.kind + '.png';
      fs.writeFileSync(path.join(OUT, K.sheet), Buffer.from(png.split(',')[1], 'base64'));
    }
    fs.writeFileSync(path.join(OUT, 'panels.json'), JSON.stringify(report.panels, null, 1));
    await sheetPage.close();
    await pp.close();
  } catch (e) { report.fatal = String(e.stack || e); }
}
report.asked = [...new Set(asked)];
await browser.close();

report.errors = [...new Set(errors)];
report.made = made;
const gates = judge(report);
fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 1));
fs.writeFileSync(path.join(OUT, 'review.md'), reviewMd(report));
console.log(JSON.stringify(report, null, 1));
for (const g of gates) console.log(`gate ${C.gateWord(g)}: ${g.what}`);
console.log('pictures and review.md in ' + OUT);
process.exit(C.exitOf(gates));
