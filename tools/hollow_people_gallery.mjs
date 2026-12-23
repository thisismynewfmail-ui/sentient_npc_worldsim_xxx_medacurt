// Pictures of the Hollow's people for checking how they are drawn (person.js, skin.js, face.js, hollow/alien.js,
// hollow/poses.js, hollow/standins.js, hollow/chores.js) without a running world (CLIENT 10.3, plan WP-27): every caste's
// true form by day and by night, a Stalker cloaking, a Mask's eyes by night (the glint) and by day (nothing), the gear
// (the Thrall Crown, the band, the throat clamp), a captive in every hold pose poses.js knows, the crowd's stand-in
// figure beside the live model it stands in for, and every chore style on the Hollow's working castes.
// --layouts consoler[,yoke]: instead of all that, whoever these kinds hold in every layout a hive gives them, each where it
// stands there: hollow_layouts_<kind>.png (hollow_layouts.mjs).
//
//   node tools/hollow_people_gallery.mjs [<out dir> | --out <dir>] [--only castes,night,walk,stalker,mask,gear,cradle,holds,
//        standins,chores] [--kinds <key>[,<key>]] [--zoom 1] [--dry-run]
//
// --kinds: these device kinds alone - the holds sheet with the poses they use (what kindMeta names and what their own
// pose_<key>.js registers) and the stand-ins sheet with their pairs; nothing else unless --only asks. A key that is no
// kind, or one that seats nobody: said, and exit 2 when none is left.
//
// Sheets (PNG, into the out dir - never inside the repository: CLIENT 10.1, refused with exit 2; no out dir:
// os.tmpdir()/hollow_people_gallery, printed):
//   hollow_holds.png      a row for every distinct look of every hold kind (the built-in ones as the v1 rows have them, and
//                         every pose a kind module registers - its def.gallery rows when it gives them, else its kind's
//                         stand-in modes and a struggle), each on a stand-in of its seat from the very seats the devices
//                         draw (biomech.seatGeo: chair, throne, stool, bench, couch at its angle, bed, trough, board,
//                         capsule; the pad in its own material), three views each
//   hollow_standins.png   each held pose twice side by side: the live HumanModel and the crowd's 16-box figure from the
//                         same hold and the same look (standins.js) - a reader sees they match; then a row of looks
//                         (garments of her own skin tone included: torso, waist and hips never read as skin)
//   hollow_chores_<caste>.png   every chore style (chores.js CHORE_STYLES) on a Wright, a Drone, a Keeper and the Cantor,
//                         with its prop, from three sides, the work point marked - drawn only where chores.js is on the
//                         tree (plan WP-26); otherwise the run says so and writes nothing for it
//   hollow_castes / night / walk / stalker / mask / gear / cradle.png   as before
// The people come from the server's own generator (sentient/life/npc.py, in Python, run as PYTHONDONTWRITEBYTECODE=1
// python3 -B: women and men, clothes and all, and the clothes registry); the aliens' snapshot fields are mocked as
// docs/hollow.md has them. A small static server serves web/ to headless Chromium. Browser errors: exit 2.
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import { layoutPictures } from './hollow_layouts.mjs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const TOOL = 'hollow_people_gallery';
const argv = process.argv.slice(2);
const flags = {};
const pos = [];
for (let i = 0; i < argv.length; i++) {
  if (argv[i].startsWith('--')) { flags[argv[i].slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; } else pos.push(argv[i]);
}
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// ---------------------------------------------------------------------------------------------- output paths (CLIENT 10.1)
// Everything this tool writes goes outside the repository: its out dir, resolved against the working directory and through
// any symlink, may not be the repository's root or under it - this checkout's, and for a worktree its main checkout's too
// (every folder above holding a .git). One inside: exit 2 with a one-line reason, before anything is written. With no out
// dir it writes to os.tmpdir()/hollow_people_gallery and says so; --dry-run prints the paths and stops.
function realOf(p) {
  let cur = path.resolve(p);
  const rest = [];
  for (;;) {
    try { return path.join(fs.realpathSync(cur), ...rest); } catch (e) { /* not there yet: its nearest existing folder */ }
    const up = path.dirname(cur);
    if (up === cur) return path.resolve(p);
    rest.unshift(path.basename(cur));
    cur = up;
  }
}
function repoRoots() {
  const out = [realOf(ROOT)];
  for (let d = path.dirname(out[0]); d !== path.dirname(d); d = path.dirname(d)) if (fs.existsSync(path.join(d, '.git'))) out.push(d);
  return out;
}
function insideRepo(p) {
  const r = realOf(p);
  return repoRoots().find((R) => { const rel = path.relative(R, r); return rel === '' || (!rel.startsWith('..') && !path.isAbsolute(rel)); }) || null;
}
function guardPaths(named) {
  for (const [what, p] of named) {
    const R = insideRepo(p);
    if (R) { process.stderr.write(`${TOOL}: refused: the ${what} ${p} lies inside the repository (${R}); give a path outside it\n`); process.exit(2); }
  }
}
const OUT = path.resolve(pos[0] || (typeof flags.out === 'string' ? flags.out : path.join(os.tmpdir(), TOOL)));
guardPaths([['out dir', OUT]]);
console.log('out: ' + OUT);
if (flags['dry-run']) process.exit(0);
const KINDS = 'kinds' in flags || 'kind' in flags ? String(flags.kinds || flags.kind).split(',').filter((k) => k && k !== 'true') : null;
const ONLY = flags.only ? String(flags.only).split(',') : KINDS ? ['holds', 'standins'] : null;
const ZOOM = +(flags.zoom || 1);
const HAVE_CHORES = fs.existsSync(path.join(ROOT, 'web', 'js', 'hollow', 'chores.js'));
fs.mkdirSync(OUT, { recursive: true });

// ---------------------------------------------------------------------------------------------------- the people
const PY = `
import json, random, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
sys.dont_write_bytecode = True
from sentient.life.npc import make_npc, NPC
from sentient.items import clothing as C
rng = random.Random(5)
def person(nid, sex, age, culture, pick=None):
    d = make_npc(rng, nid, None, None, culture=culture, sex=sex, age=age, wealth_tier=2)
    n = NPC(d)
    w = {k: v for k, v in d["wardrobe"].items() if isinstance(v, dict)}
    fit = w.get(pick) if pick else d["wardrobe"]["casual"]
    # (no hat in these pictures: a hood or a cap would hide the crown and the head's pose)
    n.outfit = {k: v for k, v in (fit or d["wardrobe"]["casual"]).items() if k != "hat"}
    return n.appearance()
women = [person("w%d" % i, "f", a, c) for i, (a, c) in enumerate([(27, "neo"), (34, "elder"), (23, "hearth"), (41, "neo"), (30, "hearth"), (38, "elder")])]
men = [person("m%d" % i, "m", a, c) for i, (a, c) in enumerate([(36, "hearth"), (31, "neo")])]
looks = [person("l%d" % i, "f", 22 + i * 2, c, p) for i, (c, p) in enumerate([("frost", "work"), ("stone", "formal"), ("verdant", "casual"), ("neo", "work"),
                                                                              ("elder", "formal"), ("hearth", "casual"), ("neo", "formal"), ("frost", "casual")])]
print(json.dumps({"clothes": C.client_templates(), "women": women, "men": men, "looks": looks}))
`;
function makePeople() {
  const r = spawnSync('python3', ['-B', '-c', PY], { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 << 20, env: Object.assign({}, process.env, { PYTHONDONTWRITEBYTECODE: '1' }) });
  if (r.status !== 0) throw new Error('could not make the people:\n' + r.stderr);
  return JSON.parse(r.stdout);
}

// ---------------------------------------------------------------------------------------------------- a static server
const PAGE = `<!DOCTYPE html><html><head><meta charset="utf-8"><script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script></head>
<body style="margin:0;background:#222"></body></html>`;
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.json': 'application/json' };
function serve() {
  const web = path.join(ROOT, 'web');
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (u === '/') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); return; }
    if (u === '/favicon.ico') { res.writeHead(204); res.end(); return; }
    const f = path.normalize(path.join(web, u));
    if (!f.startsWith(web) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise((ok) => srv.listen(0, '127.0.0.1', () => ok(srv)));
}

// ---------------------------------------------------------------------------------------------------- the sheets
// A sheet: rows of cells; a cell: {label, app, s (the snapshot state), light 'day'|'night', view (yaw of the body as
// seen: 0 its back, PI its front), prop, frames, cam: {at: 'head'|'neck'|'handL' (a close-up on that joint; otherwise the
// whole body is framed), dist (m), up (m above the target), side (m to the right)}, mark: [side, up, fwd] (a work point,
// in the body's own frame)}. A prop is a seat: {seat: SEATS key, h: its surface (m), origin: 'seat' (her origin on the
// seat's surface - poses.js seat()) or 'floor' (on the floor beside it - seatLow), len: a bed's length}.
const CASTES = ['cantor', 'pilot', 'seeker', 'reaper', 'keeper', 'wright', 'sentinel', 'drone', 'mask'];
const WORKERS = ['wright', 'drone', 'keeper', 'cantor'];
const VIEWS3 = [[Math.PI + 0.6, '3/4'], [Math.PI / 2, 'side'], [0.5, 'back']];
// the built-in holds' seats (the devices' own: the loom's stool at 0.625, the memory loom's chair at 0.5, the echo's low
// bench at poses.js ECHO_SEAT under her raised hips, a berth's bed, the cradle's padded bed)
const SEAT_OF = { stool: { seat: 'stool', h: 0.625, origin: 'seat' }, chair: { seat: 'chair', h: 0.5, origin: 'seat' }, pod: { seat: 'bed', h: 0.32, origin: 'seat', len: 2.0 },
  bench: { seat: 'bench', h: 0.2, origin: 'floor' }, bed: { seat: 'bed', h: 0.3, origin: 'seat', len: 1.8 } };
// a chore's work point in the unit's own frame (metres: forward, up), by style
const WORK_AT = { tend: [0.55, 1.0], valve: [0.5, 1.2], lever: [0.5, 1.1], thread: [0.45, 1.15], reach_up: [0.4, 2.0], low: [0.5, 0.35], lift: [0.5, 0.6],
  carry: [0.3, 1.0], tap: [0.5, 1.2], probe: [0.7, 1.0], crank: [0.55, 1.0], scrape: [0.6, 0.9], pour: [0.55, 1.1], brace: [0.5, 1.3], guide: [0.45, 1.2],
  read: [1.0, 1.5], watch: [1.5, 1.4] };

function alienApp(man, caste, extra = {}) {
  return Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a',
    alien: Object.assign({ form: 'true', caste, rank: caste === 'cantor' ? 5 : caste === 'drone' || caste === 'sentinel' ? 1 : 2, hue: '#5dff8a', seed: 4242 + caste.length, variant: null }, extra) });
}

function sheets(P, info) {
  const man = P.men[0], W = P.women;
  const out = {};
  const idle = { anim: 'idle', expr: ['neutral', 0] };
  out.castes = { cols: 3, rows: CASTES.map((c) => VIEWS3.map(([v, n]) => ({ label: `${c} ${n}`, app: alienApp(man, c), s: idle, light: 'day', view: v }))) };
  out.night = { cols: 3, rows: CASTES.map((c) => VIEWS3.map(([v, n]) => ({ label: `${c} night ${n}`, app: alienApp(man, c), s: idle, light: 'night', view: v }))) };
  out.walk = { cols: 4, rows: ['reaper', 'drone', 'cantor'].map((c) => [0, 1, 2, 3].map((k) => ({ label: `${c} walk ${k}`, app: alienApp(man, c), s: { anim: 'walk', speed: 1.6 },
    light: 'day', view: Math.PI / 2, frames: 40 + k * 4 }))) };
  const stalker = alienApp(man, 'reaper', { variant: 'stalker' });
  out.stalker = { cols: 4, backdrop: true, rows: [
    [0, 0.35, 0.7, 1].map((k) => ({ label: `stalker night cloak ${k}`, app: stalker, s: Object.assign({ cloak: k }, idle), light: 'night', view: Math.PI + 0.5, frames: 120 })),
    [0, 0.35, 0.7, 1].map((k) => ({ label: `stalker day cloak ${k}`, app: stalker, s: Object.assign({ cloak: k }, idle), light: 'day', view: Math.PI + 0.5, frames: 120 })),
  ] };
  const mask = Object.assign({}, P.men[1], { mask: { tell: 0.8 } });
  out.mask = { cols: 4, rows: [
    [['night', 'glint'], ['night', 'glint'], ['day', 'glint'], ['night', 'none']].map(([light, g], i) => ({ label: `mask ${light}${g === 'none' ? ' (between glints)' : ''}`, app: mask, s: idle,
      light, view: Math.PI + (i === 1 ? 0.45 : 0), glint: g === 'glint', cam: { at: 'head', dist: 2.0, up: 0.02 } })),
    [['night', 'glint'], ['night', 'glint'], ['day', 'glint'], ['night', 'none']].map(([light, g], i) => ({ label: `mask ${light} at 6 m${g === 'none' ? ' (between glints)' : ''}`, app: mask, s: idle,
      light, view: Math.PI + (i === 1 ? 0.45 : 0), glint: g === 'glint', cam: { at: 'head', dist: 6, up: 0.0 } })),
  ] };
  const held = (k, extra = {}) => Object.assign({ anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold: Object.assign({ k, m: 'watch', sg: 0, sa: 0, ey: 1 }, extra.hold || {}) }, extra.s || {});
  out.gear = { cols: 4, rows: [
    [[Math.PI + 0.7, 'crown 3/4'], [0.4, 'crown back'], [Math.PI / 2, 'crown side'], [Math.PI, 'crown front']].map(([v, n]) => ({ label: n, app: W[0],
      s: held('loom', { s: { crown: [0.9, 0.2] }, hold: { m: 'work' } }), light: 'day', view: v, prop: SEAT_OF.stool, cam: { at: 'head', dist: 2.1, up: 0.35 } })),
    [[Math.PI + 0.7, 'crown night, calm'], [0.4, 'crown night, punishing'], [0.4, 'crown night, loose grip'], [Math.PI / 2, 'crown cables plug']].map(([v, n], i) => ({ label: n, app: W[0],
      s: held('loom', { s: { crown: [i === 2 ? 0.1 : 0.9, i === 1 ? 1 : 0.1] }, hold: { m: i === 1 ? 'resist' : 'work' } }), light: 'night', view: v, prop: SEAT_OF.stool, frames: 120,
      cam: { at: i === 3 ? 'neck' : 'head', dist: i === 3 ? 1.5 : 2.1, up: 0.35 } })),
    [[Math.PI + 0.3, 'clamp front'], [Math.PI / 2 + 0.3, 'clamp side'], [Math.PI / 2, 'an old save\'s glyph (left hand), fading'], [Math.PI / 2, 'the old glyph at night']].map(([v, n], i) => ({ label: n, app: W[1],
      s: { anim: 'idle', expr: ['scared', 0.5], lead: i < 2 ? ['u7', 3, 0] : null, mark: i >= 2 ? 1 : 0, band: i >= 2 ? 1 : 0, pose: i >= 2 ? 'hold' : null, hold: i >= 2 ? { k: 'frame', m: 'endure', sg: 0, sa: 0, ey: 0.6 } : undefined },
      light: i === 3 ? 'night' : 'day', view: v, cam: i < 2 ? { at: 'neck', dist: 1.7, up: 0.2 } : { at: 'handL', dist: 1.1, up: 0.15 } })),
    [[Math.PI + 0.3, 'alien head night'], [Math.PI / 2, 'alien head side'], [Math.PI + 0.3, 'alien head day'], [0.3, 'alien head back']].map(([v, n], i) => ({ label: n, app: alienApp(man, i === 3 ? 'reaper' : 'seeker'),
      s: idle, light: i < 2 ? 'night' : 'day', view: v, cam: { at: 'head', dist: 2.0, up: 0.15 } })),
  ] };
  // the built-in holds (one row per distinct look) - then every registered pose's
  const HOLDS = [
    ['berth', { hold: { m: 'doze', ey: 0 } }, 'pod'],
    ['berth', { hold: { m: 'panic', sg: 0.8, ey: 1 }, s: { expr: ['scared', 0.9] } }, 'pod'],
    ['frame', { hold: { m: 'endure', sg: 0, sa: 0, ey: 0.3 } }],
    ['frame', { hold: { m: 'struggle', sg: 0.8, sa: 0 } }],
    ['frame', { hold: { m: 'sag', sg: 0, sa: 0.8, ey: 0.4 } }],
    ['cocoon', { hold: { m: 'claustro', sg: 0.5 } }],
    ['loom', { hold: { m: 'work' }, s: { crown: [0.8, 0.2] } }, 'stool'],
    ['loom', { hold: { m: 'resist' }, s: { crown: [1, 0.9], expr: ['pain', 0.7] } }, 'stool'],
    ['memory', { hold: { m: 'relive', ey: 1 } }, 'chair'],
    ['cradle', { hold: { m: 'drift', ey: 0.2 } }, 'bed'],
    ['organ', { hold: { m: 'hum', ey: 0.6 } }],
    ['wheel', { hold: { m: 'walk', sp: 1.2 }, s: { crown: [0.9, 0.3], anim: 'walk' } }],
    ['maw', { hold: { m: 'terror' }, s: { expr: ['scared', 1] } }],
    ['echo', { hold: { m: 'silence' } }, 'bench'],
    ['echo', { hold: { m: 'speak' } }, 'bench'],
    ['beam', { hold: { m: 'limp', ey: 0 } }],
    ['beam', { hold: { m: 'struggle', sg: 0.9, ey: 1 }, s: { expr: ['scared', 0.9] } }],
    ['sling', { hold: { m: 'limp', ey: 0 }, s: { lead: ['u7', 3, 1] } }],
    ['frame', { hold: { m: 'struggle', sg: 0.5 } }, null, '__proto__'],
  ].filter(([k]) => !info.poses || info.poses.includes(k)).map(([k, ex, prop, odd]) => ({ k, ex: odd ? { hold: { m: odd, sg: 0.5 } } : ex, prop: prop ? SEAT_OF[prop] : null, label: `${k} ${(ex.hold && ex.hold.m) || ''}${odd ? ' (mode ' + odd + ')' : ''}` }));
  for (const r of info.registered.filter((x) => !info.poses || info.poses.includes(x.name))) {
    const kinds = info.kinds.filter((k) => k.poses.includes(r.name));
    const seat = r.seat && info.seats[r.seat] ? { seat: r.seat, h: Number.isFinite(r.h) ? r.h : info.seats[r.seat].h, origin: r.origin === 'floor' ? 'floor' : 'seat' } : null;
    if (Array.isArray(r.gallery) && r.gallery.length) {
      for (const g of r.gallery) {
        const gs = g.seat && info.seats[g.seat] ? { seat: g.seat, h: Number.isFinite(g.h) ? g.h : info.seats[g.seat].h, origin: g.origin === 'floor' ? 'floor' : 'seat', len: g.len } : seat;
        HOLDS.push({ k: r.name, ex: { hold: Object.assign({ m: 'endure' }, g.hold || {}), s: g.s || {} }, prop: gs, label: `${r.name} ${g.label || (g.hold && g.hold.m) || ''} (registered)` });
      }
    } else {
      const sp = kinds[0] && kinds[0].standin ? kinds[0].standin : null;
      const modes = [...new Set([sp && sp.on, sp && sp.off, sp && sp.night].filter(Boolean))];
      if (!modes.length) modes.push('endure');
      for (const m of modes) HOLDS.push({ k: r.name, ex: { hold: { m } }, prop: seat, label: `${r.name} ${m} (registered)` });
      HOLDS.push({ k: r.name, ex: { hold: { m: 'struggle', sg: 0.6 } }, prop: seat, label: `${r.name} struggle (registered)` });
    }
  }
  // the cradle up close: curled on her side (long hair and short), from the front, the side, above and behind
  out.cradle = { cols: 4, rows: [W[3], W[2]].map((app, i) => [[Math.PI, 'front'], [Math.PI / 2, 'side'], [Math.PI + 0.5, 'above'], [0, 'back']].map(([v, n]) => ({
    label: `cradle ${n}`, app, s: held('cradle', { hold: { m: i ? 'doze' : 'drift', ey: i ? 0 : 0.3 } }), light: 'day', view: v, frames: 90, prop: SEAT_OF.bed,
    cam: n === 'above' ? { up: 2.2 } : {} }))) };
  out.holds = { cols: 3, rows: HOLDS.map((h, i) => VIEWS3.map(([v, n]) => {
    const lying = h.k === 'berth' || (info.registered.find((r) => r.name === h.k) || {}).lying;
    return { label: `${h.label} ${n}`, app: W[i % W.length], s: held(h.k, h.ex), light: 'day', view: lying ? v - Math.PI / 2 : v, prop: h.prop, frames: 90 };
  })) };
  // the crowd's figure beside the live model, every kind that seats someone, then a row of looks
  out.standins = { pairs: true, kinds: info.kinds.filter((k) => k.seats > 0).map((k) => k.kind), looks: P.looks, women: W };
  // every chore style on the working castes (chores.js), three sides each, a sheet a caste
  if (info.chores) {
    for (const caste of WORKERS) {
      out['chores_' + caste] = { cols: 3, rows: info.chores.styles.map((style) => {
        const job = (info.chores.jobs.find((j) => j[1] === style) || [style, style, null]);
        const [fwd, up] = WORK_AT[style] || [0.55, 1.0];
        const T = { style, fwd, up, side: 0, prop: job[2] || null };
        return VIEWS3.map(([v, n]) => ({ label: `${caste} ${style}${T.prop ? ' (' + T.prop + ')' : ''} ${n}`, app: alienApp(man, caste),
          s: { anim: 'work', expr: ['neutral', 0], tendT: T, tend: { k: 'gallery', j: job[0], at: [0, 0, 0] } }, light: 'day', view: v, frames: 75, mark: [0, up, fwd],
          cam: { at: 'body', pad: 0.5 } }));
      }) };
    }
  }
  return out;
}

// ---------------------------------------------------------------------------------------------------- the page's part
// what the browser's own modules know: the registered poses (pose_<key>.js through poses_all.js), the seats, the device
// kinds that seat someone (their poses and stand-in modes), and the chore styles when chores.js is on the tree
async function inspect(page, haveChores) {
  return page.evaluate(async ({ haveChores }) => {
    const PZ = await import('/js/hollow/poses_all.js');
    const DV = await import('/js/hollow/devices.js');
    const SI = await import('/js/hollow/standins.js');
    const plain = (v) => { try { return JSON.parse(JSON.stringify(v)); } catch (e) { return null; } };
    const registered = PZ.registeredPoses().map((name) => {
      const d = PZ.poseDef(name) || {};
      return { name, lying: d.lying === true, gallery: plain(d.gallery) || null, seat: typeof d.seat === 'string' ? d.seat : null, h: Number(d.seatH), origin: d.origin || null };
    });
    const kinds = DV.DEVICE_KINDS.map((k) => {
      const M = DV.kindMeta(k), spec = SI.standinSpec(k, DV.kindDef(k));
      const poses = [];
      for (let s = 0; s < Math.max(1, M.seats.length); s++) { const p = SI.poseOfSlot(M.pose, s); if (p && !poses.includes(p)) poses.push(p); }
      return { kind: k, seats: M.seats.length, poses, standin: M.standin ? { on: M.standin.on, off: M.standin.off, night: M.standin.night } : (spec.mood ? { on: spec.mood.on } : null) };
    });
    let chores = null;
    if (haveChores) {
      const CH = await import('/js/hollow/chores.js');
      chores = { styles: CH.CHORE_STYLES.slice(), jobs: CH.CHORE_JOBS.map((j) => [j, CH.jobStyle(j), CH.jobProp(j)]) };
    }
    return { registered, kinds, seats: plain(PZ.SEATS), chores, errors: PZ.POSE_ERRORS.slice() };
  }, { haveChores });
}

async function renderSheet(page, name, sheet, clothes) {
  return page.evaluate(async ({ name, sheet, clothes, zoom }) => {
    const THREE = await import('three');
    const P = await import('/js/person.js');
    const BM = await import('/js/hollow/biomech.js');
    const BMAT = await import('/js/hollow/bmat.js');
    const PO = await import('/js/hollow/poses_all.js');
    const { setReg } = await import('/js/reg.js');
    setReg({ clothes, items: {} });
    const CW = Math.round(220 * zoom), CH = Math.round(300 * zoom);
    const canvas = document.createElement('canvas');
    canvas.width = CW; canvas.height = CH;
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    const rows = sheet.rows, cols = sheet.cols;
    const out = document.createElement('canvas');
    out.width = CW * cols; out.height = (CH + 16) * rows.length;
    const g = out.getContext('2d');
    g.fillStyle = '#111'; g.fillRect(0, 0, out.width, out.height);
    const L = P.PERSON_LIGHT;
    const DAY = { dir: [-0.35, 0.8, 0.45], sun: [1.0, 0.95, 0.88], amb: [0.78, 0.84, 0.95], direct: 0.75, f: 1.0, bg: 0x93aec4, floor: 0x6c7a5c };
    const NIGHT = { dir: [0.3, 0.7, -0.4], sun: [0.3, 0.36, 0.55], amb: [0.2, 0.24, 0.36], direct: 0.25, f: 0.17, bg: 0x0a0f18, floor: 0x161a1c };
    // the seats' own materials (bmat: bone for the frame, flesh for the pad - as the devices draw them)
    const U = BMAT.makeUniforms(), M = BMAT.makeMaterials(U, BMAT.deviceTextures());
    const LL = new THREE.Vector3(1, 0.35, 1);
    const dv = () => ({ uLL: LL, uGlowC: BM.hexCol('#5dff8a'), uGlowI: 0.0, uFloorY: 0 });
    const seatMesh = (geo, mat, parent) => { if (!geo) return null; const m = new THREE.Mesh(geo, mat); m.userData.dv = dv(); m.onBeforeRender = BMAT.APPLY; parent.add(m); return m; };
    const errs = [];
    for (let r = 0; r < rows.length; r++) {
      for (let c = 0; c < rows[r].length; c++) {
        const cell = rows[r][c];
        try {
          const lt = cell.light === 'night' ? NIGHT : DAY;
          L.uSunDir.value.set(...lt.dir).normalize(); L.uSunColor.value.setRGB(...lt.sun); L.uAmbColor.value.setRGB(...lt.amb); L.uDirect.value = lt.direct;
          U.uDaylight.value = cell.light === 'night' ? 0.12 : 1.0; U.uMinLight.value = 0.06;
          U.uSunDir.value.set(...lt.dir).normalize(); U.uSunColor.value.setRGB(...lt.sun.map((v) => v * 0.7)); U.uAmbColor.value.setRGB(...lt.amb.map((v) => v * 0.7));
          U.uFogNear.value = 60; U.uFogFar.value = 200; U.uHaze.value = 0.0005;
          const scene = new THREE.Scene();
          scene.background = new THREE.Color(lt.bg);
          const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ color: lt.floor }));
          floor.rotation.x = -Math.PI / 2; scene.add(floor);
          if (sheet.backdrop) {
            // a striped wall behind, to see through a cloak
            const cv = document.createElement('canvas'); cv.width = 64; cv.height = 64;
            const cg = cv.getContext('2d');
            for (let i = 0; i < 8; i++) { cg.fillStyle = i % 2 ? '#c8a060' : '#5070a0'; cg.fillRect(i * 8, 0, 8, 64); }
            const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.magFilter = THREE.NearestFilter;
            const wall = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), new THREE.MeshBasicMaterial({ map: tx, color: cell.light === 'night' ? 0x404850 : 0xffffff }));
            wall.position.set(0, 2, -1.6); scene.add(wall);
          }
          const model = new P.HumanModel(cell.app);
          const obj = new THREE.Group(), lift = new THREE.Group();          // (the body raised onto its seat: holdGroup turns model.group)
          lift.add(model.group);
          obj.add(lift);
          obj.rotation.y = cell.view;
          scene.add(obj);
          const s = Object.assign({ anim: 'idle' }, cell.s);
          const hold = s.hold || null;
          // her seat: the devices' own furniture (biomech.seatGeo) under her origin, or beside her where she sits low
          let y0 = 0;
          const pr = cell.prop;
          if (pr && pr.seat) {
            const sg = BM.seatGeo(pr.seat, { h: pr.h, len: pr.len, seed: 3 });
            const st = new THREE.Group();
            seatMesh(sg.frame, M.bone, st); seatMesh(sg.pad, M.flesh, st);
            // (a couch's back goes with her: from the angle its shape stands at to her pose's recline, or the hold's own rc)
            const def = hold && PO.poseDef(hold.k), rc = hold && Number.isFinite(hold.rc) ? hold.rc : def && def.recline;
            const turn = Number.isFinite(pr.back) ? pr.back : Number.isFinite(rc) ? Math.max(0, Math.min(0.65, rc)) - ((BM.SEAT_DEFS[pr.seat] || {}).back || 0) : 0;
            if (sg.back) { const b = seatMesh(sg.back, M.bone, st); b.position.set(...sg.hinge); b.rotation.x = turn; }
            if (sg.backPad) { const b = seatMesh(sg.backPad, M.flesh, st); b.position.set(...sg.hinge); b.rotation.x = turn; }
            obj.add(st);
            y0 = pr.origin === 'floor' ? 0 : pr.h;
          } else if (hold && (hold.k === 'beam' || hold.k === 'sling')) y0 = 0.5;
          lift.position.y = y0;
          if (cell.mark) {
            const mk = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff5050 }));
            mk.position.set(cell.mark[0], cell.mark[1], -cell.mark[2]);
            obj.add(mk);
          }
          model.setLight(lt.f, 0);
          if (cell.glint && model.tells) { model.tells.nextGlint = 0.2; model.tells.nextBlink = 1e9; }
          const frames = cell.frames || 60, dt = 1 / 30;
          const wp = new THREE.Vector3(0, y0, 0);
          for (let i = 0; i < frames; i++) {
            if (cell.glint && model.tells && i === frames - 40) { model.tells.glintAt = null; model.tells.nextGlint = model.tells.t; }
            model.update(dt, Object.assign({ speed: s.speed || 0, yaw: cell.view }, s), { worldPos: wp, dist: 3 });
            if (hold) model.holdPlace(hold, dt);
          }
          // the camera, from in front of the picture: on a joint for a close-up, or framing the whole body as posed
          const cm = cell.cam || {};
          scene.updateMatrixWorld(true);
          const camera = new THREE.PerspectiveCamera(30, CW / CH, 0.02, 80);
          const tgt = new THREE.Vector3();
          let dist;
          if (cm.at && cm.at !== 'body') {
            const j = model.j, B = model.B;
            if (cm.at === 'head') j.head.localToWorld(tgt.set(0, 4.5, 0));
            else if (cm.at === 'neck') j.head.localToWorld(tgt.set(0, 0.5, 0));
            else j.elbowL.localToWorld(tgt.set(0, -B.lowerArm + 1, 0));
            dist = cm.dist || 1;
          } else {
            const box = new THREE.Box3().setFromObject(cm.at === 'body' ? obj : model.group);
            box.getCenter(tgt);
            const sz = box.getSize(new THREE.Vector3());
            const hf = Math.atan(Math.tan(15 * Math.PI / 180) * CW / CH);           // the half field of view across
            dist = Math.max((sz.y / 2 + 0.15) / Math.tan(15 * Math.PI / 180), (Math.max(sz.x, sz.z) / 2 + 0.15) / Math.tan(hf)) + Math.max(sz.x, sz.z) / 2 + (cm.pad || 0);
          }
          const up = cm.up ?? Math.min(1.2, dist * 0.28);
          camera.position.set(tgt.x + (cm.side || 0), tgt.y + up, tgt.z + dist);
          camera.lookAt(tgt);
          renderer.render(scene, camera);
          g.drawImage(canvas, c * CW, r * (CH + 16));
          g.fillStyle = '#cfd8d0'; g.font = '11px sans-serif';
          g.fillText(cell.label, c * CW + 4, r * (CH + 16) + CH + 12);
          model.dispose();
          floor.geometry.dispose(); floor.material.dispose();
        } catch (e) { errs.push(cell.label + ': ' + (e && e.stack || e)); }
      }
    }
    renderer.dispose();
    return { png: out.toDataURL('image/png'), errs };
  }, { name, sheet, clothes, zoom: ZOOM });
}

// the stand-ins sheet: per kind that seats someone, the live model (left) and the crowd's figure (right) from the same
// hold (the kind's stand-in pose and mode for slot 0) and the same look (standins.lookOfApp of her appearance), on the
// kind's seat height; then a row of crowd figures in varied looks (garments of her own skin tone too)
async function renderPairs(page, sheet, clothes) {
  return page.evaluate(async ({ sheet, clothes, zoom }) => {
    const THREE = await import('three');
    const P = await import('/js/person.js');
    const S = await import('/js/hollow/standins.js');
    const DV = await import('/js/hollow/devices.js');
    const BM = await import('/js/hollow/bmat.js');
    await import('/js/hollow/poses_all.js');
    const { setReg } = await import('/js/reg.js');
    setReg({ clothes, items: {} });
    const U = BM.makeUniforms();
    const mats = BM.makeMaterials(U, BM.deviceTextures());
    U.uFogNear.value = 200; U.uFogFar.value = 400; U.uHaze.value = 0.0005; U.uMinLight.value = 0.2;
    U.uAmbColor.value.setRGB(0.78, 0.84, 0.95); U.uSunColor.value.setRGB(1.0, 0.95, 0.88); U.uSunDir.value.set(-0.35, 0.8, 0.45).normalize();
    const CW = Math.round(240 * zoom), CH = Math.round(260 * zoom);
    const kinds = sheet.kinds, W = sheet.women;
    const cols = 2, rowsN = Math.ceil(kinds.length / cols) + 1;
    const out = document.createElement('canvas');
    out.width = CW * cols * 2; out.height = (CH + 16) * rowsN;
    const g = out.getContext('2d'); g.fillStyle = '#111'; g.fillRect(0, 0, out.width, out.height);
    const canvas = document.createElement('canvas'); canvas.width = CW * 2; canvas.height = CH;
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    const L = P.PERSON_LIGHT;
    L.uSunDir.value.set(-0.35, 0.8, 0.45).normalize(); L.uSunColor.value.setRGB(1.0, 0.95, 0.88); L.uAmbColor.value.setRGB(0.78, 0.84, 0.95); L.uDirect.value = 0.75;
    const errs = [], info = [];
    kinds.forEach((kind, ci) => {
      try {
        const app = W[ci % W.length];
        const scene = new THREE.Scene(); scene.background = new THREE.Color(0x93aec4);
        const floor = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ color: 0x6c7a5c })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
        const spec = S.standinSpec(kind, DV.kindDef(kind));
        const mode = spec.mood && spec.mood.on ? spec.mood.on : 'endure';
        const hold = { k: S.poseOfSlot(spec.pose, 0), m: mode, sg: 0, sa: 0, ey: NaN, at: [0, 0, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
        const M = DV.kindMeta(kind);
        const seat = M.seats[0] || spec.seat([0, 0, 0], 0, 0, app.h || 1.65, [0, 0, 0, 0]);
        const lie = hold.k === 'berth' || hold.k === 'cradle';
        const y0 = Math.max(0, seat[1] + (M.low < 0 ? -M.low - 0.05 : 0));
        if (y0 > 0.08) for (const x of [-0.6, 0.6]) { const st = new THREE.Mesh(new THREE.BoxGeometry(lie ? 0.7 : 0.5, y0, lie ? 1.9 : 0.5), new THREE.MeshBasicMaterial({ color: 0xb8b0a0 })); st.position.set(x, y0 / 2, lie ? -0.3 : 0); scene.add(st); }
        const m = new P.HumanModel(app);
        const obj = new THREE.Group(); obj.add(m.group); obj.position.set(-0.6, y0, 0); obj.rotation.y = Math.PI + 0.5; scene.add(obj);
        const crowd = new S.Crowd(mats.crowd, 4);
        scene.add(crowd.mesh);
        const F = new S.Figure(); F.reset(S.lookOfApp(app, { clothes }), 0);
        const o2 = new THREE.Object3D(); o2.position.set(0.6, y0, 0); o2.rotation.y = Math.PI + 0.5; o2.updateMatrixWorld(true); F.world.copy(o2.matrixWorld);
        F.block = crowd.alloc(); F.crowned = spec.crowned; F.sky = 1; F.blk = 0.25;
        crowd.setLook(F.block, F.look, F.crowned);
        m.t = 0; F.M.t = 0;
        for (let i = 0; i < 75; i++) { m.holdPlace(hold, 1 / 30); m.update(1 / 30, { anim: 'idle', pose: 'hold', hold, crown: spec.crowned ? [0.85, 0.12] : null }, { worldPos: new THREE.Vector3(-0.6, y0, 0) }); F.pose(hold, 1 / 30); }
        crowd.setBody(F.block, F); crowd.setLight(F.block, F); crowd.flush();
        m.setLight(1, 0);
        const camera = new THREE.PerspectiveCamera(30, (CW * 2) / CH, 0.05, 60);
        const ty = lie ? y0 + 0.3 : y0 + 0.75;
        camera.position.set(0, ty + 0.9, 4.2); camera.lookAt(0, ty, 0);
        renderer.render(scene, camera);
        const cx = (ci % cols) * CW * 2, cy = Math.floor(ci / cols) * (CH + 16);
        g.drawImage(canvas, cx, cy); g.fillStyle = '#cfd8d0'; g.font = '11px sans-serif';
        g.fillText(kind + ': ' + hold.k + ' / ' + mode + ' (live | crowd)', cx + 4, cy + CH + 12);
        info.push({ kind, pose: hold.k, mode, crowned: !!spec.crowned });
        m.dispose(); crowd.dispose();
      } catch (e) { errs.push(kind + ': ' + (e && e.stack || e)); }
    });
    // looks as crowd figures (the server's own women in work, formal and casual clothes) standing in a row
    try {
      const scene = new THREE.Scene(); scene.background = new THREE.Color(0x93aec4);
      const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshBasicMaterial({ color: 0x6c7a5c })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
      const crowd = new S.Crowd(mats.crowd, 32); scene.add(crowd.mesh);
      const looks = sheet.looks.map((a) => S.lookOfApp(a, { clothes }));
      // (and two whose top or bottom is her very skin tone: the garment rule keeps torso, waist and hips off skin)
      const skinTop = Object.assign({}, looks[0], { top: looks[0].skin }), skinBot = Object.assign({}, looks[1], { bot: looks[1].skin });
      [...looks, skinTop, skinBot].forEach((Lk, i) => {
        const F = new S.Figure(); F.reset(Lk, 0);
        const o2 = new THREE.Object3D(); o2.position.set(-3.0 + i * 0.6, 0, 0); o2.rotation.y = Math.PI + 0.35; o2.updateMatrixWorld(true); F.world.copy(o2.matrixWorld);
        F.block = crowd.alloc(); F.crowned = false; F.sky = 1; F.blk = 0.2;
        crowd.setLook(F.block, F.look, false);
        const hold = { k: 'frame', m: 'endure', sg: 0, sa: 0, ey: NaN, at: [0, 0, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
        for (let k = 0; k < 40; k++) F.pose(hold, 1 / 30);
        crowd.setBody(F.block, F); crowd.setLight(F.block, F);
      });
      crowd.flush();
      const big = document.createElement('canvas'); big.width = CW * 4; big.height = CH;
      const r2 = new THREE.WebGLRenderer({ canvas: big, antialias: true, preserveDrawingBuffer: true }); r2.outputColorSpace = THREE.SRGBColorSpace;
      const cam = new THREE.PerspectiveCamera(30, (CW * 4) / CH, 0.05, 80); cam.position.set(0, 1.6, 6.4); cam.lookAt(0, 0.9, 0);
      r2.render(scene, cam);
      const cy = Math.ceil(kinds.length / cols) * (CH + 16);
      g.drawImage(big, 0, cy); g.fillStyle = '#cfd8d0'; g.font = '11px sans-serif';
      g.fillText('crowd figures in the server\'s looks (work, formal, casual); the last two wear a top / a bottom of her own skin tone (the garment rule)', 4, cy + CH + 12);
      r2.dispose();
    } catch (e) { errs.push('looks: ' + (e && e.stack || e)); }
    renderer.dispose();
    return { png: out.toDataURL('image/png'), errs, info };
  }, { sheet, clothes, zoom: ZOOM });
}

async function main() {
  const { chromium } = createRequire(import.meta.url)('playwright');   // the preinstalled Playwright (found via NODE_PATH)
  const people = makePeople();
  const srv = await serve();
  const base = `http://127.0.0.1:${srv.address().port}`;
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  // --layouts <kinds>: these sheets alone
  if (typeof flags.layouts === 'string') {
    const r = await layoutPictures({ browser, kinds: flags.layouts.split(','), out: OUT, views: ['her', 'eye'], prefix: 'hollow_layouts_', say: (l) => console.log(l) });
    await browser.close(); srv.close();
    for (const f of r.files) console.log(path.join(OUT, f));
    const bad = [...new Set([...r.errors, ...r.shaderErrors, ...(r.files.length ? [] : ['no sheet was made'])])];
    console.log(bad.length ? 'errors:\n  ' + bad.slice(0, 30).join('\n  ') : 'browser console clean');
    process.exit(bad.length ? 2 : 0);
  }
  const page = await browser.newPage({ viewport: { width: 800, height: 600 } });
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(base + '/');
  const info = await inspect(page, HAVE_CHORES);
  console.log(`poses: ${info.registered.length} registered (${info.registered.map((r) => r.name).join(' ') || 'none on this tree'}); kinds seating someone: ${info.kinds.filter((k) => k.seats).length}`);
  if (info.errors.length) errors.push(...info.errors.map((e) => 'pose registry: ' + e));
  if (!HAVE_CHORES && (!ONLY || ONLY.includes('chores'))) console.log('chores: skipped - web/js/hollow/chores.js is not on this tree (plan WP-26 draws the Hollow at work); no chores sheet written');
  if (KINDS) {
    const no = KINDS.filter((k) => !info.kinds.some((x) => x.kind === k && x.seats > 0));
    if (no.length) process.stderr.write(`${TOOL}: --kinds: no kind that seats someone: ${no.join(', ')}\n`);
    info.kinds = info.kinds.filter((x) => KINDS.includes(x.kind) && x.seats > 0);
    if (!info.kinds.length) { await browser.close(); srv.close(); process.exit(2); }
    // (their poses: the ones kindMeta names by slot, and any other their own module registers - a helper's, a second seat's)
    info.poses = [...new Set(info.kinds.flatMap((x) => {
      const f = path.join(ROOT, 'web', 'js', 'hollow', `pose_${x.kind}.js`);
      const own = fs.existsSync(f) ? [...fs.readFileSync(f, 'utf8').matchAll(/registerPose\('([a-z_]+)'/g)].map((m) => m[1]) : [];
      return x.poses.concat(own);
    }))];
    console.log(`--kinds ${info.kinds.map((x) => x.kind).join(',')}: poses ${info.poses.join(' ')}`);
  }
  const all = sheets(people, info);
  for (const [name, sheet] of Object.entries(all)) {
    const group = name.startsWith('chores_') ? 'chores' : name;
    if (ONLY && !ONLY.includes(group) && !ONLY.includes(name)) continue;
    const res = sheet.pairs ? await renderPairs(page, sheet, people.clothes) : await renderSheet(page, name, sheet, people.clothes);
    const file = path.join(OUT, `hollow_${name}.png`);
    fs.writeFileSync(file, Buffer.from(res.png.split(',')[1], 'base64'));
    console.log(file + (sheet.rows ? `  (${sheet.rows.length} rows)` : '') + (res.info ? `  (${res.info.length} kinds)` : ''));
    errors.push(...res.errs);
  }
  await browser.close();
  srv.close();
  if (errors.length) { console.log('errors:\n  ' + [...new Set(errors)].slice(0, 30).join('\n  ')); process.exit(2); }
  console.log('browser console clean');
}

main().catch((e) => { console.error(e); process.exit(1); });
