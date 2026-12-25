// The tour v2 (CLIENT 10.4, plan WP-27): a screenshot tour of a live hive of the Hollow in the real game, with the
// numbers of every shot. It starts the server on its own port with its own data folder, makes (or loads) a world, can ask
// the server to found a v2 hive of a given size and doctrine near the start (hollow_admin hive_found [I-12]), reads the
// hive's plan (GET /api/hollow/plan, admin-only with the session's key from the world's folder) and its devices (GET
// /api/hollow/devices), and flies the camera (noclip, creative) through it shot by shot.
//
//   node tools/hollow_tour.mjs --data <dir> [--out <dir>] [--found medium:labor] [--found-here] [--found-towns 8] [--hive <id>]
//        [--only <groups|names>] [--weather clear|auto|rain|...] [--fps 6] [--seed 4242] [--compare <previous out>] [--keep]
//        [--gpu auto|on|off] [--world HollowTour] [--port 8792] [--width 1280] [--height 720] [--scale 1] [--dry-run]
//        [--review <tour.json>] [--help]
//
// --data is required (the world is written there) and --out defaults to <data>/shots; both outside the repository (CLIENT
// 10.1: one inside is refused with exit 2). --hive takes a hive the world already has (else the one founded, else the
// world's first). --found <size>:<doctrine> founds one (beside the start's town, else beside the next ones: --found-towns of
// them; --found-here: at the camera's own spot first), "medium" or ":labor" leaves the other to the server's roll, a bare
// --found both; a word the server does not know is refused (exit 2) before anything runs. --gpu: auto (the default) runs the
// browser on this machine's GPU when it gets one, else on SwiftShader; on, a GPU or nothing; off, SwiftShader (for
// --compare against a software run's shots). Every shot asks for its hour and for the weather (clear unless --weather says
// otherwise; auto leaves the world's own) and waits until the browser's clock is at that hour, so a day shot is a day shot
// and --compare compares like with like.
//
// Groups (--only takes groups or shot names):
//   surface   the compound from the air by day and by night, the gate, the pad
//   deck1..3  from the foot of each stair run into the deck (deckN_stair_i); every hall from inside its edge nearest the
//             Vital Column at eye height toward its centre (deckN_hall_<key>: the plan message names no doors); the Long
//             Throat from one end (deckN_throat); the column landing looking in, up and down (deckN_column_in/up/down)
//   kinds     every kind the hive built, its occupant live (shot right after the surface, before the Cantor has moved the
//             founding's people on): the devices read again, the occupied one of the kind nearest the planned framed by the
//             kind's cam (devices.js kindMeta), the server asked to activate her (GET /api/hollow/activate) - followed to the
//             device it says holds her - and waited for (<= 20 s) until an entity's hold is at the anchor and her model is
//             built; if she never comes live the shot says so; a kind none of whose devices holds anyone now says "empty"
//   standins  per kind an occupied device whose occupant is not in the snapshot (chosen at the shot from the places the
//             crowd draws as stand-ins near it): the shot records the crowd figures it drew
//   night     the six biggest halls at 23 h
//   dark      the same halls with the hive's power at 0.1 (hollow_admin {op: 'power', v: 0.1}; if the server does not take
//             the op its power is unchanged and the shots say so)
//   column    eight shots descending the Vital Column
//   chores    a hall where a unit is at work (an entity with tend; none on a tree whose server sends no tend: said so)
//   ufo       a harrow-ship over the pad
// Into the out dir: <shot>.png; tour.json (what the browser drew on; per shot: draw calls, triangles, programs, the mean
// frame ms over 30 frames, or over those 6 s hold - the game's own frame with its draw finished, the fps cap lifted while
// measuring; on SwiftShader an upper bound for a GPU - devices built by tier, batch rows, crowd figures, impostor points,
// live models, how near the hands of a unit at work come to a captive beside it, whether someone held is shown by the hips
// with her head out of the picture, devices hidden by deck culling and any drawn on a deck the camera does not see, the
// camera's deck, the decks and wells it sees, browser errors; a shot over 650 draws or 1.2 M triangles flagged; and the
// automatic gates of CLIENT 10.5: browser and shader errors, failed and flagged shots, the hive founded as asked, kinds live,
// stand-in shots showing crowd figures, deck shots hiding other decks' devices, hands off the captives - each pass, FAIL,
// FLAGGED or "not judged" with the reason); index.html; review.md (the gates, the content gate, a look section per kind, a
// checklist per shot; --review <tour.json> prints it again from a tour's own numbers, no server, no browser); compare.json with
// --compare (per shot an 8 x 8 average hash and a 64-bin histogram against the earlier run, > 10 bits flagged).
// The server's Python runs as PYTHONDONTWRITEBYTECODE=1 python3 -B. Exit: 0 clean; 1 browser errors, a shot that failed, a
// hive founded otherwise than asked, or a fatal error; 2 a refused path or word, a shader error, or another failed gate.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import * as C from './hollow_shots_common.mjs';

const TOOL = 'hollow_tour';
const { flags: args } = C.argsOf(TOOL, fileURLToPath(import.meta.url), ['data', 'out', 'found?', 'found-here!', 'found-towns', 'hive', 'only', 'weather', 'fps', 'seed', 'compare',
  'keep!', 'gpu?', 'world', 'port', 'width', 'height', 'scale', 'dry-run!', 'review']);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// ---------------------------------------------------------------------------------------------- the gates and the review
const GROUPS = ['surface', 'deck1', 'deck2', 'deck3', 'kinds', 'standins', 'night', 'dark', 'column', 'chores', 'ufo'];
const FLAG_DRAWS = 650, FLAG_TRIS = 1200000;
// the automatic gates (CLIENT 10.5 (1)), from the numbers of tour.json alone: what they can say before anyone reads a
// picture; a failed one is the tool's exit code (hollow_shots_common.mjs exitOf)
function judge(tour) {
  const gate = C.gateList(), made = tour.shots.filter((r) => !r.error), names = (l, f) => l.map(f).join(', ');
  tour.gates = gate.all;
  const shader = tour.errors.filter((e) => /shader|WebGLProgram/i.test(e)), other = tour.errors.filter((e) => !shader.includes(e));
  gate(!other.length, `browser errors: ${other.length}${other.length ? ' (' + other.slice(0, 3).join(' | ') + ')' : ''}`, 1);
  gate(!shader.length, `shader errors: ${shader.length}${shader.length ? ' (' + shader.slice(0, 2).join(' | ') + ')' : ''}`);
  const failed = tour.shots.filter((r) => r.error);
  gate(!failed.length && made.length > 0, `shots: ${made.length} made, ${failed.length} failed${failed.length ? ' (' + names(failed, (r) => r.name) + ')' : ''}`, 1);
  if (tour.only) {
    const none = tour.only.filter((o) => !tour.shots.some((r) => r.group === o || r.name === o)), odd = none.filter((o) => !GROUPS.includes(o));
    if (none.length) gate(odd.length ? false : 'flag', `asked for by --only and not in this hive's shot list: ${none.join(', ')}${odd.length ? ' (no such group, nor a shot of this hive: ' + odd.join(', ') + ')' : ''}`);
  }
  if (tour.found) {
    const F = tour.found, wrong = ['size', 'doctrine'].filter((k) => F[k] && F[k] !== F.got[k]);
    gate(!wrong.length, `the hive founded as asked: ${F.size || 'any size'}, ${F.doctrine || 'any doctrine'} asked, ${F.got.size} ${F.got.doctrine} founded`, 1);
  }
  const flagged = made.filter((r) => r.flagged);
  gate(flagged.length ? 'flag' : true, `shots over ${FLAG_DRAWS} draws or ${FLAG_TRIS / 1e6} M triangles: ${flagged.length}${flagged.length ? ' (' + names(flagged, (r) => `${r.name} ${r.draws}/${Math.round(r.tris / 1000)}k`) + ')' : ''}`);
  const kindShots = made.filter((r) => r.group === 'kinds');
  if (kindShots.length) {
    const live = kindShots.filter((r) => r.live), empty = kindShots.filter((r) => !r.live && !r.activate), notLive = kindShots.filter((r) => !r.live && r.activate);
    gate(notLive.length ? 'flag' : live.length ? true : null, `kinds with the occupant live: ${live.length} of ${kindShots.length}${empty.length ? '; empty at the shot (none of the kind held anyone): ' + names(empty, (r) => r.kind) : ''}${notLive.length ? '; held but not live in 20 s: ' + names(notLive, (r) => r.kind) : ''}`);
  }
  const standShots = made.filter((r) => r.group === 'standins');
  const judged = standShots.filter((r) => !r.allLive && !r.nobody), drawn = judged.filter((r) => r.people && r.people.standin + r.people.crowd > 0);
  const why = `${standShots.filter((r) => r.allLive).length} with every occupant near live (the server brings the hive's people within 72 m into the world, up to 88), ${standShots.filter((r) => r.nobody).length} with nobody held near`;
  if (judged.length) gate(drawn.length === judged.length, `stand-in shots showing crowd figures: ${drawn.length} of ${judged.length}${judged.length < standShots.length ? ` (the rest not judged: ${why})` : ''}`);
  else if (standShots.length) gate(null, `stand-in shots: ${why}: the crowd had nobody to draw up close`);
  const onDecks = made.filter((r) => /^deck\d$/.test(r.group));
  if (onDecks.length) {
    const hid = onDecks.filter((r) => r.hiddenByDecks > 0), stray = onDecks.filter((r) => r.strayDecks > 0);
    if (onDecks.some((r) => r.deckCulling)) gate(hid.length && !stray.length, `deck shots hiding other decks' devices: ${hid.length} of ${onDecks.length} (${onDecks.reduce((x, r) => x + (r.hiddenByDecks || 0), 0)} devices hidden in all)${stray.length ? '; drawn though on a deck the camera does not see: ' + names(stray, (r) => `${r.name} ${r.strayDecks}`) : ''}`);
    else gate(null, 'deck shots hiding other decks\' devices: no deck culling on this tree (web/js/hollow/decks.js, plan WP-25)');
  }
  const hands = made.flatMap((r) => (r.hands || []).map((h) => Object.assign({ shot: r.name }, h)));
  const onHer = hands.filter((h) => (h.row ? h.torso < C.HANDS_CLEAR.row : h.near < C.HANDS_CLEAR.watch));
  if (hands.length) gate(!onHer.length, `units at work beside a captive: ${hands.length} seen, their hands off her${onHer.length ? ' but for ' + names(onHer, (h) => `${h.shot}: ${h.job} at the ${h.kind}, ${h.row ? h.torso : h.near} m`) : ''}`);
  else gate(null, 'a unit\'s hands beside a captive: no unit at work beside one in any shot');
  const cut = made.filter((r) => r.cut > 0);
  if (made.some((r) => typeof r.cut === 'number')) gate(cut.length ? 'flag' : true, `no shot shows someone held by the hips with her head out of it${cut.length ? ' - but: ' + names(cut, (r) => r.name) : ''}`);
  if (made.some((r) => r.group === 'dark') && !(tour.darkPower <= 0.15)) gate(null, `the dark shots: the server does not take hollow_admin power (the hive's own stays ${tour.darkPower})`);
  const frames = made.filter((r) => Number.isFinite(r.frameMs)).map((r) => r.frameMs).sort((x, y) => x - y);
  if (frames.length) gate(null, `frame ms: median ${frames[Math.floor(frames.length / 2)]}, worst ${frames[frames.length - 1]} - ${tour.frameNote}`);
  if (tour.compare) gate(tour.compare.length ? 'flag' : true, `changed since the earlier run (--compare): ${tour.compare.length} of ${tour.compared} shots`);
  return gate.all;
}
// the review (CLIENT 10.5; the content gate and the look: hollow_shots_common.mjs, the tour's own line after them)
const GATE_EXTRA = ['the dark shots (the hive\'s power at 0.1) dark but for the women in glass and the Vigils'];
const DECK_CHECK = 'the hall reads as one grown space (ribbed walls, vessels, the factory\'s scale), lit by lumen, the devices\' glow and the Vigils; its devices in place, nothing inside a wall; the way on visible (navigable); other decks\' devices hidden unless a well shows them';

const SHOT_CHECKS = {
  night: DECK_CHECK, dark: 'dark but for the women in glass and the Vigils\' light', kinds: 'the device and its occupant as the look section above says',
  standins: 'crowd figures in its places, posed as the device\'s pose, dressed', chores: 'a unit at its chore: turned to its work, nothing of it through the device; ' + C.HAND_RULE,
  surface: 'the compound reads as grown out of the ground (ribbed walls, vessels, the factory\'s scale); nobody undressed or young in sight; nothing floating or out of place',
  column: 'the Vital Column one living shaft from top to bottom; its stairs and landings whole (navigable); nothing floating', ufo: 'the harrow-ship reads as itself over the pad; nothing out of place',
};
function reviewMd(tour) {
  const h = tour.hive, R = C.reviewHead(`The tour of ${h.id} (${h.size} ${h.doctrine}${tour.found ? ', founded for the tour' : ''})`, { when: tour.when, tree: tour.tree, gpu: tour.frameNote, out: tour.out });
  R.push(...C.reviewGates(tour.gates), ...C.reviewContent(GATE_EXTRA));
  const kinds = tour.shots.filter((r) => r.group === 'kinds' && r.kind && !r.error);
  if (kinds.length) R.push('## The look, per kind', '');
  for (const r of kinds) {
    const who = r.live ? 'her live' : r.activate ? 'her not live: a stand-in or nobody drawn' : 'empty: nobody held';
    R.push(`### ${r.kind} (\`${r.file}\`, ${who}; ${r.dev || ''})`, '', ...C.LOOK.map(C.box), '');
  }
  R.push('## The shots', '');
  for (const r of tour.shots) {
    if (r.error) { R.push(`- no picture: \`${r.file}\` - ${r.what}: failed (${r.error})`); continue; }
    const auto = [];
    if (r.flagged) auto.push(`FLAGGED: ${r.draws} draws / ${r.tris} tris (650 / 1.2 M)`);
    if (r.errors && r.errors.length) auto.push('browser errors: ' + r.errors.slice(0, 2).join(' | '));
    if (r.cut) auto.push('FLAGGED: someone held by the hips in the middle of it, her head out of it');
    if (r.group === 'chores' && !r.tend) auto.push('no unit at work in the snapshots here');
    if (r.group === 'dark' && r.notes.length) auto.push(r.notes.join('; '));
    R.push(C.box(`\`${r.file}\` - ${r.what}: ${SHOT_CHECKS[r.group] || (r.group.startsWith('deck') ? DECK_CHECK : 'reads as itself; nothing out of place')}${auto.length ? ' [' + auto.join('; ') + ']' : ''}`));
  }
  if (tour.compare && tour.compare.length) R.push('', '## Changed since the earlier run (--compare)', '', ...tour.compare.map((f) => C.box(`${f}: look again`)));
  return R.join('\n') + '\n';
}
if (args.review) C.reviewOnly(args.review, judge, reviewMd);

// ---------------------------------------------------------------------------------------------- output paths (CLIENT 10.1)
// Everything this tool writes goes outside the repository (hollow_shots_common.mjs: this checkout, the main one, every
// other worktree): the world (--data, required) and the shots (--out, default <data>/shots) - else exit 2 with a one-line
// reason, before anything is written. --dry-run prints the paths and stops.
if (!args.data) C.refuse(TOOL, '--data <dir> is required (the world is written there; outside the repository)');
const data = path.resolve(args.data);
const out = path.resolve(args.out || path.join(data, 'shots'));
C.guardPaths(TOOL, ROOT, [['data dir', data], ['out dir', out]]);
const GPU = C.parseGpu(args.gpu);
if (GPU.error) C.refuse(TOOL, GPU.error);
// --found names a size and a doctrine the server knows (its own lists), or it is refused: the server drops a word it does
// not know in silence and founds its own roll, and the tour would show another hive than the one asked for
let FOUND = null;
if (args.found !== undefined) {
  const w = C.foundWords(ROOT);
  FOUND = C.parseFound(args.found, w.sizes, w.doctrines);
  if (FOUND.error) C.refuse(TOOL, FOUND.error);
}
console.log('data: ' + data);
console.log('out: ' + out);
if (args['dry-run']) process.exit(0);
const { chromium } = createRequire(import.meta.url)('playwright');
const port = +(args.port || 8792);
const W = +(args.width || 1280), H = +(args.height || 720);
const FPS = args.fps === undefined ? 6 : +args.fps;
const WEATHER = args.weather || 'clear';
const COMPARE = args.compare ? path.resolve(args.compare) : null;
fs.mkdirSync(out, { recursive: true });
const base = `http://127.0.0.1:${port}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
const only = args.only ? String(args.only).split(',') : null;
const wantGroup = (g) => !only || only.includes(g);

async function api(p, body) {
  const r = await fetch(base + '/api/' + p, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {});
  return r.json();
}
async function apiGet(p, q) {
  const qs = new URLSearchParams(q || {}).toString();
  const r = await fetch(base + '/api/' + p + (qs ? '?' + qs : ''));
  let body = null;
  try { body = await r.json(); } catch (e) { body = null; }
  return { code: r.status, body };
}
// the session's tools key (hollow_admin.key in the world's own folder: the newest under the data dir)
function findKey() {
  let best = null;
  const walk = (d, depth) => {
    if (depth > 5) return;
    let ents = [];
    try { ents = fs.readdirSync(d, { withFileTypes: true }); } catch (e) { return; }
    for (const e of ents) {
      const p = path.join(d, e.name);
      if (e.isDirectory()) walk(p, depth + 1);
      else if (e.name === 'hollow_admin.key') { const t = fs.statSync(p).mtimeMs; if (!best || t > best[0]) best = [t, p]; }
    }
  };
  walk(data, 0);
  return best ? fs.readFileSync(best[1], 'utf8').trim() : null;
}
// Every shot's pos is the camera itself (the eye: the tour puts the player's feet EYE below it). A camera at c looking at t:
// the game's yaw (0 looks toward -z) and pitch; look is kept so a camera found inside a wall can be moved toward it.
const EYE = 1.62;
const aim = (c, t) => ({ pos: c, yaw: Math.atan2(c[0] - t[0], c[2] - t[2]), pitch: Math.atan2(t[1] - c[1], Math.hypot(t[0] - c[0], t[2] - c[2]) || 1e-6), look: t });
// a camera `back` blocks out from point p along facing f (looking back at p), `up` above it, pitched (moved toward p if it
// is inside a wall, keeping its aim)
function facing(p, f, back, up, pitch, o) {
  const [dx, dz] = DIRS[((f | 0) % 4 + 4) % 4];
  const cx = o ? o[0] : p[0] + 0.5, cz = o ? o[2] : p[2] + 0.5;     // (o: the model's own origin, where its geometry moves it off the cell)
  return { pos: [cx + dx * back, p[1] + up, cz + dz * back], yaw: Math.atan2(dx, dz), pitch: pitch === undefined ? -0.12 : pitch,
    look: [cx, p[1] + up, cz], fixedAim: true };
}

// ---------------------------------------------------------------------------------------------- the shot list
// from the plan message (decks, halls, portals, wells), the devices and the kinds' cameras
function deckShots(plan, deck) {
  const shots = [];
  const D = (plan.decks || []).find((d) => d.id === deck);
  if (!D) return shots;
  const feet = D.y0, eye = feet + EYE;
  const col = (plan.wells || []).find((w) => w.id === 'column');
  const axis = col ? [(col.box[0] + col.box[3] + 1) / 2, (col.box[2] + col.box[5] + 1) / 2] : [(plan.ext[0] + plan.ext[2]) / 2, (plan.ext[1] + plan.ext[3]) / 2];
  const halls = (plan.halls || []).filter((h) => h.deck === deck);
  const center = (b) => [(b[0] + b[3] + 1) / 2, (b[2] + b[5] + 1) / 2];
  // the foot of each stair run onto this deck, looking at the nearest hall
  (plan.portals || []).filter((p) => p.b === deck).forEach((p, i) => {
    const c = center(p.box);
    const near = halls.filter((h) => ['hall', 'landing', 'quarters'].includes(h.kind)).map((h) => [Math.hypot(center(h.box)[0] - c[0], center(h.box)[1] - c[1]), h]).sort((a, b) => a[0] - b[0])[0];
    const t = near ? center(near[1].box) : axis;
    shots.push(Object.assign({ name: `deck${deck}_stair_${i}`, group: 'deck' + deck, what: `the foot of ${p.id}, into the deck`, hour: 13, wait: 5, ground: true }, aim([c[0], eye, c[1]], [t[0], eye - 0.3, t[1]])));
  });
  // every hall from inside its edge nearest the column, toward its centre
  for (const h of halls.filter((x) => ['hall', 'landing', 'quarters', 'mezzanine'].includes(x.kind))) {
    const b = h.box, c = center(b);
    const sx = b[3] + 1 - b[0], sz = b[5] + 1 - b[2];
    const inset = Math.max(0.8, Math.min(1.6, Math.min(sx, sz) / 4));
    const dx = axis[0] - c[0], dz = axis[1] - c[1];
    let cam;
    if (Math.abs(dx) / sx > Math.abs(dz) / sz) cam = [dx > 0 ? b[3] + 1 - inset : b[0] + inset, c[1]];
    else cam = [c[0], dz > 0 ? b[5] + 1 - inset : b[2] + inset];
    const y = Math.max(b[1], feet) + EYE;
    shots.push(Object.assign({ name: `deck${deck}_hall_${h.id}`, group: 'deck' + deck, what: `${h.name} (${h.kind}), from inside its edge nearest the column`, hour: 13, wait: 4,
      vol: sx * sz * (b[4] + 1 - b[1]), hall: h, ground: true }, aim([cam[0], y, cam[1]], [c[0], y - 0.4, c[1]])));
  }
  // the Long Throat from one end
  const th = halls.find((x) => x.kind === 'throat' || /^throat/.test(x.id));
  if (th) {
    const b = th.box, sx = b[3] + 1 - b[0], sz = b[5] + 1 - b[2], c = center(b), y = Math.max(b[1], feet) + EYE;
    const from = sx >= sz ? [b[0] + 1, c[1]] : [c[0], b[2] + 1], to = sx >= sz ? [b[3], c[1]] : [c[0], b[5]];
    shots.push(Object.assign({ name: `deck${deck}_throat`, group: 'deck' + deck, what: `${th.name} from one end`, hour: 13, wait: 5, ground: true }, aim([from[0], y, from[1]], [to[0], y - 0.3, to[1]])));
  }
  // the column landing: in, up, down
  if (col) {
    const ang = deck * 1.9, r = 6.4, p = [axis[0] + Math.sin(ang) * r, eye, axis[1] + Math.cos(ang) * r];
    const inn = aim(p, [axis[0], eye - 0.2, axis[1]]);
    shots.push(Object.assign({ name: `deck${deck}_column_in`, group: 'deck' + deck, what: 'the column landing, looking in', hour: 13, wait: 5, ground: true }, inn));
    shots.push({ name: `deck${deck}_column_up`, group: 'deck' + deck, what: 'the column landing, looking up', hour: 13, wait: 2, pos: p, yaw: inn.yaw, pitch: 1.15, look: inn.look, fixedAim: true, ground: true });
    shots.push({ name: `deck${deck}_column_down`, group: 'deck' + deck, what: 'the column landing, looking down', hour: 13, wait: 2, pos: p, yaw: inn.yaw, pitch: -1.15, look: inn.look, fixedAim: true, ground: true });
  }
  return shots;
}

// ---------------------------------------------------------------------------------------------- PNG reading (--compare)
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
function print(img) {
  const blocks = new Float64Array(64), cnt = new Float64Array(64), hist = new Float64Array(64);
  for (let y = 0; y < img.h; y++) {
    for (let x = 0; x < img.w; x++) {
      const i = (y * img.w + x) * img.bpp, L = 0.2126 * img.px[i] + 0.7152 * img.px[i + 1] + 0.0722 * img.px[i + 2];
      const b = Math.min(7, Math.floor(y / img.h * 8)) * 8 + Math.min(7, Math.floor(x / img.w * 8));
      blocks[b] += L; cnt[b]++; hist[Math.min(63, Math.floor(L / 4))]++;
    }
  }
  let mean = 0;
  for (let b = 0; b < 64; b++) { blocks[b] = cnt[b] ? blocks[b] / cnt[b] : 0; mean += blocks[b] / 64; }
  const tot = hist.reduce((a, v) => a + v, 0) || 1;
  return { hash: Array.from(blocks, (v) => (v > mean ? 1 : 0)), hist: Array.from(hist, (v) => v / tot) };
}

// ---------------------------------------------------------------------------------------------- the run
async function main() {
  const t0 = Date.now();
  const srv = spawn('python3', ['-B', 'main.py', '--no-browser', '--port', String(port), '--data', data], { cwd: ROOT, stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  let log = '';
  srv.stdout.on('data', (d) => { log = (log + d).slice(-20000); });
  srv.stderr.on('data', (d) => { log = (log + d).slice(-20000); });
  const stop = () => { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } };
  process.on('exit', stop);
  for (let i = 0; i < 300; i++) { try { await api('state'); break; } catch (e) { await sleep(200); } }
  const saves = (await api('saves')).saves || [];
  const name = args.world || 'HollowTour';
  const have = saves.find((s) => s.name === name);
  if (have) await api('load', { dir: have.dir });
  else await api('new', { name, seed: String(args.seed || 4242), size: 2048, party: false, start: 'town', player_name: 'Camera', world: { hollow: 'always' } });
  for (;;) {
    const st = await api('state');
    if (st.job && st.job.error) throw new Error('world job failed: ' + st.job.error + '\n' + log.slice(-3000));
    if (st.job && st.job.done && st.session) break;
    await sleep(500);
  }
  const tWorld = (Date.now() - t0) / 1000;
  console.log(`world ready in ${tWorld.toFixed(1)}s`);
  if (FPS) await api('settings', { graphics: { max_fps: FPS } });
  const { browser, gpu } = await C.launchBrowser(chromium, { gpu: GPU.gpu, channel: 'chromium', soft: ['--disable-accelerated-2d-canvas'] });
  console.log(gpu.note);
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: +(args.scale || 1) });
  const errors = [];
  // (a console error names its resource where it has one; the favicon the browser asks for by itself and the game's
  // server does not have is not the game's error: kept apart)
  const ignored = [];
  page.on('console', (m) => {
    if (m.type() !== 'error' && !C.GL_LOST.test(m.text())) return;
    const u = (m.location && m.location() && m.location().url) || '';
    if (/\/favicon\.ico(\?|$)/.test(u)) { ignored.push(m.text() + ' (' + u + ')'); return; }
    errors.push(m.text() + (u && /Failed to load resource/.test(m.text()) ? ' (' + u + ')' : ''));
  });
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.addInitScript(() => {
    try { localStorage.setItem('sentient_mature_ok', '1'); } catch (e) { /* private mode */ }
    window.AudioContext = undefined; window.webkitAudioContext = undefined;     // (no sound in a tour: CLIENT 10.4)
  });
  await page.goto(base + '/');
  await page.waitForFunction(() => window.__boot && window.__boot.menu, null, { timeout: 180000 });
  await page.evaluate(() => window.__boot.startGame());
  await page.waitForFunction(() => window.__boot.game && window.__boot.game.player && window.__boot.game.player.ready, null, { timeout: 180000 });
  await page.evaluate(() => {
    const g = window.__boot.game;
    g.link.send({ t: 'creative', on: true });
    // (the notices the server sends, kept for the tour: a founding refused says why)
    window.__notes = [];
    const n0 = g.ui.notify.bind(g.ui);
    g.ui.notify = (k, t) => { window.__notes.push([k, String(t)]); return n0(k, t); };
  });
  let key = null;
  for (let i = 0; i < 40 && !key; i++) { key = findKey(); if (!key) await sleep(500); }
  const notes = [];
  if (!key) notes.push('no hollow_admin.key under the data dir: the plan and activation calls are refused (403)');

  // ---- the hive: founded for the tour (size:doctrine) near the start, or the world's first
  const dbg = async () => (await apiGet('hollow/debug')).body || { hives: [] };
  let hive = null, found = null;
  if (args.hive) {
    hive = (await dbg()).hives.find((h) => h.id === args.hive) || null;
    if (!hive) throw new Error('no hive ' + args.hive + ' in this world (it has: ' + (await dbg()).hives.map((h) => h.id).join(', ') + ')');
  } else if (FOUND) {
    const { size, doctrine } = FOUND;
    const before = new Set((await dbg()).hives.map((h) => h.id));
    // where to ask: with --found-here the camera's own spot first (sited exactly there, or refused with a word why); then
    // beside the towns, the start's first (the server sites a hive near the town nearest the spot it is given; a town with
    // no room - the world's own hive already there, the ground - is passed over for the next, as the server's roll does)
    const ppos = await page.evaluate(() => window.__boot.game.player.pos.slice());
    const wm = await api('worldmap.json').catch(() => null);
    const towns = ((wm && wm.towns) || []).filter((t) => !t.destroyed && Number.isFinite(t.x) && Number.isFinite(t.z))
      .map((t) => ({ name: t.name, x: t.x, z: t.z, d: Math.hypot(t.x - ppos[0], t.z - ppos[2]) })).sort((x, y) => x.d - y.d);
    const tries = [];
    if (args['found-here']) tries.push({ here: true, pos: ppos, where: 'the camera\'s spot' });
    for (const t of towns.slice(0, +(args['found-towns'] || 8))) tries.push({ here: false, pos: [t.x, ppos[1], t.z], where: 'beside ' + t.name });
    if (!towns.length) tries.push({ here: false, pos: ppos, where: 'beside the town nearest the start' });
    for (const tr of tries) {
      await page.evaluate(() => { window.__notes.length = 0; });
      await page.evaluate((m) => window.__boot.game.link.send(m), { t: 'hollow_admin', op: 'hive_found', pos: tr.pos, here: tr.here, size: size || undefined, doctrine: doctrine || undefined });
      const tf = Date.now();
      let a = null;
      while (!a) {
        const said = await page.evaluate(() => window.__notes.map((x) => x[1]));
        a = C.foundAnswer(said, (await dbg()).hives.filter((h) => !before.has(h.id)), FOUND, Date.now() - tf);
        if (!a) await sleep(2000);
      }
      if (a.error) throw new Error(`founding ${tr.where}: ${a.error}\n` + log.slice(-2000));
      if (a.refused) notes.push(`founding ${tr.where} refused: ${a.refused}`);
      hive = a.hive || null;
      console.log(hive ? `founded ${tr.where} in ${Math.round((Date.now() - tf) / 1000)} s` : notes[notes.length - 1]);
      if (hive) { found = { size, doctrine, here: tr.here, where: tr.where, tries: tries.indexOf(tr) + 1, seconds: Math.round((Date.now() - tf) / 1000), got: { size: hive.size, doctrine: hive.doctrine } }; break; }
    }
    if (!hive) throw new Error('no hive could be founded for the tour: ' + notes.join('; ') + '\n' + log.slice(-2000));
  } else {
    for (let i = 0; i < 120 && !hive; i++) { const d = await dbg(); hive = d.hives[0] || null; if (!hive) await sleep(1000); }
    if (!hive) throw new Error('no hive grew');
  }
  console.log(`hive ${hive.id} (${hive.size} ${hive.doctrine})${found ? ' founded for the tour in ' + found.seconds + ' s' : ''}`);
  // its plan (a v2 hive's comes once it stands) and its devices
  let plan = null;
  for (let i = 0; i < 120 && key; i++) {
    const r = await apiGet('hollow/plan', { hive: hive.id, key });
    if (r.code === 200 && r.body && r.body.halls) { plan = r.body; break; }
    if (r.code === 403) { notes.push('GET /api/hollow/plan refused (403)'); break; }
    await sleep(1000);
  }
  if (!plan) notes.push('no plan message for ' + hive.id + ' (a v1 hive has none): only the surface, kinds, ufo groups');
  const hv = (await apiGet('hollow/devices', { hive: hive.id })).body;
  console.log(`${hv.devices.length} devices; plan: ${plan ? plan.halls.length + ' halls, ' + plan.portals.length + ' stair runs, ' + plan.decks.length + ' decks' : 'none'}`);
  const metas = await page.evaluate(async () => {
    const DV = await import('/js/hollow/devices.js');
    const o = {};
    for (const k of DV.DEVICE_KINDS) { const M = DV.kindMeta(k); o[k] = { cam: M.cam, view: M.view, v1: M.v1, stub: M.stub, seats: M.seats.length, at: M.at || null }; }
    return o;
  });

  // ---- the shots
  const shots = [];
  const add = (s) => { if (wantGroup(s.group) || (only && only.includes(s.name))) shots.push(s); };
  const c = [hv.x, hv.y, hv.z], a = hv.a || {};
  add({ name: 'air_day', group: 'surface', what: 'the compound from the air by day', pos: [c[0] + 0.5, c[1] + 48, c[2] + 70], yaw: 0, pitch: -0.62, hour: 12 });
  add({ name: 'air_night', group: 'surface', what: 'the compound from the air at night', pos: [c[0] + 0.5, c[1] + 48, c[2] + 70], yaw: 0, pitch: -0.62, hour: 23 });
  if (a.gate_out) {
    const gx = a.gate_out[0] + 0.5, gz = a.gate_out[2] + 0.5, ox = gx - (c[0] + 0.5), oz = gz - (c[2] + 0.5), ol = Math.hypot(ox, oz) || 1;
    add({ name: 'gate', group: 'surface', what: 'the gate from outside', pos: [gx + ox / ol * 9, a.gate_out[1] + 3.2, gz + oz / ol * 9], yaw: Math.atan2(ox, oz), pitch: -0.08, hour: 17 });
  }
  if (a.pad) add({ name: 'pad', group: 'surface', what: 'the landing pad', pos: [a.pad[0] + 0.5, a.pad[1] + 9, a.pad[2] + 16], yaw: 0, pitch: -0.45, hour: 21 });
  const deckList = [];
  if (plan) for (const d of [1, 2, 3]) deckList.push(...deckShots(plan, d));
  // the kinds first, while the hive's people are still where its founding (or the last save) put them: the Cantor moves
  // them on as the tour goes, and a device read as occupied at the start may be empty half an hour later (each kinds shot
  // reads the devices again in any case)
  const standinShots = [];
  const byKind = {};
  for (const d of hv.devices) (byKind[d.kind] = byKind[d.kind] || []).push(d);
  for (const [kind, list] of Object.entries(byKind)) {
    if (kind === 'pen' || kind === 'stand') continue;
    const occ = list.filter((x) => x.occ && x.occ.length);
    const d = occ[0] || list[0];
    const M = metas[kind] || { cam: [4.5, 1.8, -0.15] };
    // (cam [back, up, pitch]: up is above the anchor; a kind hung from the ceiling - its middle below its anchor, the cradle
    // 3.3 m down - is framed from its middle instead)
    const [back, up0, pitch] = M.cam || [4.5, 1.8, -0.15];
    const up = (Array.isArray(M.at) && M.at[1] < 0 ? M.at[1] : 0) + up0;
    add(Object.assign({ name: 'kind_' + kind, group: 'kinds', what: `${kind} with its occupant live`, hour: 13, wait: 4, dev: d, kind, nid: d.occ && d.occ[0], cam: [back, up, pitch] },
      facing(d.a, d.f, back, up, pitch)));
    // (a stand-in shot: an occupied device of the kind whose occupant is not in the snapshot - chosen at the shot from the
    // places the crowd draws as stand-ins near the first candidate; the last occupied device first, away from the live one)
    const cands = (occ.length ? occ : list).slice().reverse().map((x) => ({ id: x.id, a: x.a, f: x.f }));
    if (M.seats) standinShots.push(Object.assign({ name: 'standin_' + kind, group: 'standins', what: `${kind}: its occupants drawn by the crowd`, hour: 13, wait: 4, dev: cands[0], kind, standin: true,
      cands, cam: [back * 1.4, up, pitch] }, facing(cands[0].a, cands[0].f, back * 1.4, up, pitch)));
  }
  deckList.forEach(add);
  standinShots.forEach(add);
  const big = deckList.filter((s) => s.vol).sort((x, y) => y.vol - x.vol).slice(0, 6);
  for (const s of big) add(Object.assign({}, s, { name: s.name.replace('_hall_', '_night_'), group: 'night', what: s.what + ' at 23 h', hour: 23 }));
  for (const s of big) add(Object.assign({}, s, { name: s.name.replace('_hall_', '_dark_'), group: 'dark', what: s.what + ' with the hive\'s power at 0.1', hour: 23, dark: true }));
  const colW = plan && (plan.wells || []).find((w) => w.id === 'column');
  if (colW) {
    const b = colW.box, ax = (b[0] + b[3] + 1) / 2, az = (b[2] + b[5] + 1) / 2, top = b[4] - 2, bot = b[1] + 1.6;
    for (let i = 0; i < 8; i++) {
      const y = top - (top - bot) * i / 7, ang = i * Math.PI / 4, r = 6.3;
      add(Object.assign({ name: 'column_' + i, group: 'column', what: `the Vital Column, ${i + 1} of 8 down`, hour: 13, wait: 3 }, aim([ax + Math.sin(ang) * r, y, az + Math.cos(ang) * r], [ax, y - 1.2, az])));
    }
  }
  if (plan) add({ name: 'chores', group: 'chores', what: 'a hall where a unit is at work', hour: 13, wait: 3, chores: true, pos: [c[0] + 0.5, c[1] + 4, c[2] + 0.5], yaw: 0, pitch: -0.3 });
  if (a.pad) add({ name: 'ufo_sky', group: 'ufo', what: 'a harrow-ship over the pad', pos: [a.pad[0] + 0.5, a.pad[1] + 4, a.pad[2] + 40], yaw: 0, pitch: 0.25, hour: 22.5, wait: 9,
    send: [{ t: 'hollow_admin', op: 'ufo_fly', pos: [a.pad[0] + 20, a.pad[2] + 10] }] });
  console.log(`${shots.length} shots: ${GROUPS.map((g) => g + ' ' + shots.filter((s) => s.group === g).length).filter((x) => !/ 0$/.test(x)).join(', ')}`);

  // ---- in the page: place the camera; the numbers of a frame
  await page.evaluate(C.installHands);
  await page.evaluate(C.installDecks);
  await page.evaluate(() => {
    const g = window.__boot.game;
    const EYE = 1.62;
    window.__place = ({ p, yaw, pitch, hour, weather }) => {
      g.player.noclip = true; g.player.fly = true; g.player.renderViewmodel = () => {};
      g.player.setPos([p[0], p[1] - EYE, p[2]]); g.player.vel = [0, 0, 0]; g.player.yaw = yaw; g.player.pitch = pitch;
      if (hour !== undefined) g.link.send({ t: 'chat', text: '/time ' + hour });
      if (weather && weather !== 'auto') g.link.send({ t: 'weather_set', kind: weather, seconds: 3000 });
      const ui = document.getElementById('ui'); if (ui) ui.style.visibility = 'hidden';
    };
    window.__ready = () => {
      const w = g.world, [cx, cz] = [Math.floor(g.player.pos[0]) >> 4, Math.floor(g.player.pos[2]) >> 4];
      let ok = 0, all = 0;
      for (let dx = -3; dx <= 3; dx++) for (let dz = -3; dz <= 3; dz++) { all++; const ch = w.chunk(cx + dx, cz + dz); if (ch && ch.meshes.length && !ch.dirty) ok++; }
      return ok >= all - 2 && w.loading.size === 0;
    };
    // a clear spot for the camera (a head-and-shoulders box round the eye - 1 m below it to 0.2 m above, 0.4 m wide - by the
    // game's own collision, physics.js), from p toward the look point t (up to `inward` of the way: 80 % for a hall, 40 % for
    // a device framed by its cam - nearer would fill the frame with her), then back from it (3 m); with ground, the eye put
    // 1.62 above the floor found under the spot (4 m down, 2 m up). null: none.
    // (a camera spot for a device: clear of blocks, and of the people and other devices standing round it - a loom's side
    // in a row of looms is the next worker's head)
    window.__isFree = async (p, skip) => {
      const PH = await import('/js/physics.js');
      if (PH.collides(g.world, p[0], p[1] - 1.0, p[2], 0.2, 1.2)) return false;
      for (const e of g.entities.map.values()) { const q = e.obj && e.obj.position; if (q && Math.hypot(q.x - p[0], q.z - p[2]) < 1.2 && Math.abs(q.y + 1 - p[1]) < 1.6) return false; }
      const D = g.hollow && g.hollow.devices;
      for (const d of (D && D._list) || []) { if (d.key === skip || !d.vis || !Number.isFinite(d.ox)) continue; if (Math.hypot(d.ox - p[0], d.oz - p[2]) < 1.2 && Math.abs(d.oy + 1 - p[1]) < 2.2) return false; }
      return true;
    };
    window.__clear = async ({ p, t, ground, inward }) => {
      const PH = await import('/js/physics.js');
      const w = g.world;
      const solid = (x, y, z) => PH.blockBoxes(w, Math.floor(x), y, Math.floor(z)).length > 0;
      const free = (x, y, z) => !PH.collides(w, x, y - 1.0, z, 0.2, 1.2);
      const dx = t[0] - p[0], dz = t[2] - p[2], L = Math.hypot(dx, dz), ux = L > 1e-6 ? dx / L : 0, uz = L > 1e-6 ? dz / L : 0;
      const steps = [];
      for (let d = 0; d <= L * (inward || 0.8) + 1e-9; d += 0.5) steps.push(d);
      for (let d = -0.5; d >= -3; d -= 0.5) steps.push(d);
      for (const d of steps) {
        const x = p[0] + ux * d, z = p[2] + uz * d;
        let y = p[1];
        if (ground) {
          const f0 = Math.floor(p[1] - EYE);
          for (const k of [0, -1, -2, -3, -4, 1, 2]) {
            const by = f0 + k - 1;
            if (solid(x, by, z) && !solid(x, by + 1, z) && !solid(x, by + 2, z)) { y = by + 1 + EYE; break; }
          }
        }
        if (free(x, y, z)) return { pos: [x, y, z], moved: Math.hypot(x - p[0], y - p[1], z - p[2]) };
      }
      return null;
    };
    // the ms of n frames the game drew (its own frame, the fps cap lifted), or of as many as `most` ms hold, 3 at the least.
    // Each with its draw finished: a pixel read back waits for that; finish() in Chromium does not (on SwiftShader it came
    // back in 0.1 ms from a draw that took 1.5 s), and a frame timed with it is its script alone
    window.__measure = (n, most) => new Promise((ok) => {
      const gl = g.renderer.getContext(), orig = g._frame, cap = g.settings.graphics.max_fps, ms = [], px = new Uint8Array(4);
      const drawn = () => { g.renderer.setRenderTarget(null); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); };
      g.settings.graphics.max_fps = 0;
      drawn();                                                                // (what was still being drawn before)
      let last = g.last;
      const t0 = performance.now(), done = () => { g._frame = orig; g.settings.graphics.max_fps = cap; ok(ms); };
      const tmo = setTimeout(done, 60000);
      g._frame = (t) => {
        const a = performance.now();
        orig(t);
        if (g.last !== last) { drawn(); ms.push(performance.now() - a); last = g.last; }
        if (ms.length >= n || (ms.length >= 3 && performance.now() - t0 > most)) { clearTimeout(tmo); done(); }
      };
    });
    window.__stats = () => {
      const D = g.hollow && g.hollow.devices, S = g.hollow && g.hollow.standins, info = g.renderer.info;
      const L = D ? D._list : [];
      const tiers = { 0: 0, 1: 0, 2: 0, 3: 0 };
      for (const d of L) if (d.vis) tiers[d.tierN] = (tiers[d.tierN] || 0) + 1;
      let rows = 0;
      for (const b of (D && D._batchList) || []) rows += b.count || 0;
      let live = 0, held = 0, aliens = 0, tend = 0;
      const at = (a) => (Array.isArray(a) ? a.map(Math.floor).join(',') : '');
      const inHold = new Map(), hands = [];
      for (const e of g.entities.map.values()) {
        const s = e.last || {};
        if (s.hold) { held++; if (e.model && e.model.group && e.model.group.visible) { live++; const k = at(s.hold.at); if (!inHold.has(k)) inHold.set(k, []); inHold.get(k).push(e.model); } }
        if (s.al) aliens++;
        if (s.tend) tend++;
      }
      // (a unit at work beside a captive drawn live: how near its hands come to her, and whether a service row names its point)
      for (const e of g.entities.map.values()) {
        const t = e.last && e.last.tend;
        if (!t || !e.model || !e.model.j || !e.model.group.visible || !inHold.has(at(t.at))) continue;
        const K = g.hollow && g.hollow.kindDef ? g.hollow.kindDef(t.k) : null, svc = K && K.service, row = !!(svc && (svc[t.j] || svc._)), q = window.__hands(e.model, inHold.get(at(t.at)));
        if (q.near !== null) hands.push({ unit: e.id, kind: t.k, job: t.j, row, posed: (e.model.chore && e.model.chore.style) || null, near: +q.near.toFixed(3), torso: +q.torso.toFixed(3) });
      }
      const dk = window.__decks(D, window.__plan, g.player.pos[1]), cut = window.__headless(g.camera, [...inHold.values()].flat()).length;
      return { draws: info.render.calls, tris: info.render.triangles, programs: info.programs ? info.programs.length : null, tiers, batchRows: rows,
        crowd: S && S.crowd ? S.crowd.used : null, impostors: D && D.imp ? D.imp.n : null, liveModels: live, held, aliens, tend, hands, cut, deckCulling: dk.culling, hiddenByDecks: dk.hidden,
        strayDecks: dk.stray, deck: dk.deck, decksSeen: dk.sees, wells: dk.wells };
    };
    // where a device's model stands (its anchor cell + 0.5, moved by its tile geometry's ax: a v2 device can stand metres
    // off its cell) - null until the device is known to the browser
    window.__devOrigin = (a) => {
      const D = g.hollow && g.hollow.devices, d = D && D.devAt ? D.devAt(a[0], a[1], a[2]) : null;
      return d && Number.isFinite(d.ox) && Number.isFinite(d.oz) ? [d.ox, d.oy, d.oz] : null;
    };
    // every built device of a kind: its occupied places, and how they are drawn (live, by the crowd, as stand-ins)
    window.__kindPeople = (kind) => {
      const D = g.hollow && g.hollow.devices, S = g.hollow && g.hollow.standins, out = { devices: 0, places: 0, live: 0, crowd: 0, standin: 0 };
      for (const d of (D && D._list) || []) {
        if (d.kind !== kind || !d.vis) continue;
        out.devices++;
        out.places += Array.isArray(d.occ) ? d.occ.filter(Boolean).length : 0;
        if (S && S.drawn) for (const [k, v] of S.drawn) if (k.startsWith(d.key + ':')) { if (v === 'live') out.live++; else if (v === 'crowd') out.crowd++; else if (v === 'standin') out.standin++; }
      }
      return out;
    };
    // a device's occupants: live (her model at the anchor) or drawn by the crowd
    window.__devPeople = (at) => {
      const D = g.hollow && g.hollow.devices, S = g.hollow && g.hollow.standins;
      const dev = D ? D.devAt(at[0], at[1], at[2]) : null;
      const out = { built: !!(dev && dev.vis), live: [], standin: 0, crowd: 0, liveSlots: 0, occ: dev && Array.isArray(dev.occ) ? dev.occ.filter(Boolean).length : 0 };
      for (const e of g.entities.map.values()) {
        const h = e.last && e.last.hold;
        if (h && Array.isArray(h.at) && Math.floor(h.at[0]) === at[0] && Math.floor(h.at[1]) === at[1] && Math.floor(h.at[2]) === at[2] && e.model && e._shown) out.live.push(e.id);
      }
      if (S && S.drawn && dev) for (const [k, v] of S.drawn) if (k.startsWith(dev.key + ':')) { if (v === 'standin') out.standin++; else if (v === 'crowd') out.crowd++; else if (v === 'live') out.liveSlots++; }
      return out;
    };
  });
  if (plan) await page.evaluate((p) => { window.__plan = p; }, plan);

  // ---- the shots, one by one
  const tour = { tool: TOOL, when: new Date().toISOString(), tree: C.treeOf(ROOT), out, only, world: name, hive: { id: hive.id, size: hive.size, doctrine: hive.doctrine, devices: hv.devices.length, plan: !!plan },
    found, gpu, frameNote: gpu.note, fps: FPS, weather: WEATHER, worldSeconds: +tWorld.toFixed(1), notes, shots: [] };
  let darkPower = null;
  // a camera inside a wall sees through it: moved toward what it looks at (or on to the floor under it) until clear
  const clearCam = async (s, rec) => {
    if (!s.look) return;
    // a device framed by its cam: on its model's own origin when its geometry moves it off its anchor cell
    if (s.cam && s.dev && s.dev.a && !s.atOrigin) {
      const o = await page.evaluate((a) => window.__devOrigin(a), s.dev.a);
      s.atOrigin = true;
      if (o && Math.hypot(o[0] - (s.dev.a[0] + 0.5), o[2] - (s.dev.a[2] + 0.5)) > 0.75) {
        s.origin = o;
        const v = facing(s.dev.a, s.dev.f, s.cam[0], s.cam[1], s.cam[2], o);
        Object.assign(s, { pos: v.pos, yaw: v.yaw, pitch: v.pitch, look: v.look });
        rec.pos = v.pos.map((x) => +x.toFixed(2)); rec.yaw = +v.yaw.toFixed(3); rec.pitch = +v.pitch.toFixed(3);
        rec.notes.push(`framed on its model (${Math.hypot(o[0] - (s.dev.a[0] + 0.5), o[2] - (s.dev.a[2] + 0.5)).toFixed(1)} m off its anchor cell)`);
        await page.evaluate((q) => window.__place(q), { p: s.pos, yaw: s.yaw, pitch: s.pitch });
        await page.waitForFunction(() => window.__ready(), null, { timeout: 60000, polling: 500 }).catch(() => rec.notes.push('not every chunk meshed in time'));
      }
    }
    // a device framed by its cam: inside a wall there, the other sides of the device are tried first (its two sides, then
    // behind it), at the same distance and height
    const devKey = s.dev && s.dev.a ? s.dev.a.join(',') : null;
    if (s.cam && s.dev && s.dev.a && !(await page.evaluate(([p, k]) => window.__isFree(p, k), [s.pos, devKey]))) {
      for (const k of [1, 3, 2]) {
        const v = facing(s.dev.a, ((s.dev.f | 0) + k) & 3, s.cam[0], s.cam[1], s.cam[2], s.origin);
        if (await page.evaluate(([p, kk]) => window.__isFree(p, kk), [v.pos, devKey])) {
          Object.assign(s, { pos: v.pos, yaw: v.yaw, pitch: v.pitch, look: v.look });
          rec.pos = v.pos.map((x) => +x.toFixed(2)); rec.yaw = +v.yaw.toFixed(3); rec.pitch = +v.pitch.toFixed(3);
          rec.notes.push(k === 2 ? 'framed from behind (a wall where its front view would be)' : 'framed from its side (a wall where its front view would be)');
          await page.evaluate((o) => window.__place(o), { p: s.pos, yaw: s.yaw, pitch: s.pitch });
          await page.waitForFunction(() => window.__ready(), null, { timeout: 60000, polling: 500 }).catch(() => rec.notes.push('not every chunk meshed in time'));
          return;
        }
      }
    }
    const fix = await page.evaluate((o) => window.__clear(o), { p: s.pos, t: s.look, ground: !!s.ground, inward: s.fixedAim ? 0.4 : 0.8 });
    if (!fix) { rec.notes.push('no clear spot for the camera here (inside the walls all the way in)'); return; }
    if (fix.moved <= 0.05) return;
    const v = s.fixedAim ? { pos: fix.pos, yaw: s.yaw, pitch: s.pitch } : aim(fix.pos, s.look);
    Object.assign(s, { pos: v.pos, yaw: v.yaw, pitch: v.pitch });
    rec.pos = v.pos.map((x) => +x.toFixed(2)); rec.yaw = +v.yaw.toFixed(3); rec.pitch = +v.pitch.toFixed(3); rec.moved = +fix.moved.toFixed(2);
    await page.evaluate((o) => window.__place(o), { p: s.pos, yaw: s.yaw, pitch: s.pitch });
    await page.waitForFunction(() => window.__ready(), null, { timeout: 60000, polling: 500 }).catch(() => rec.notes.push('not every chunk meshed in time'));
  };
  // the camera framed on another device of the shot's kind (its cam)
  const reaim = async (s, rec, d) => {
    const v = facing(d.a, d.f, s.cam[0], s.cam[1], s.cam[2]);
    Object.assign(s, v, { dev: d, atOrigin: false, origin: null });
    rec.pos = v.pos.map((x) => +x.toFixed(2)); rec.yaw = +v.yaw.toFixed(3); rec.pitch = +v.pitch.toFixed(3);
    await page.evaluate((o) => window.__place(o), { p: v.pos, yaw: v.yaw, pitch: v.pitch });
    await page.waitForFunction(() => window.__ready(), null, { timeout: 120000, polling: 500 }).catch(() => rec.notes.push('not every chunk meshed in time'));
    await clearCam(s, rec);
  };
  for (const s of shots) {
    const tw = Date.now();
    const err0 = errors.length;
    const rec = { name: s.name, group: s.group, what: s.what, file: s.name + '.png', pos: s.pos.map((v) => +v.toFixed(2)), yaw: +s.yaw.toFixed(3), pitch: +s.pitch.toFixed(3), hour: s.hour, notes: [] };
    try {
      if (s.dark && darkPower === null) {
        await page.evaluate(() => window.__boot.game.link.send({ t: 'hollow_admin', op: 'power', v: 0.1 }));
        await sleep(3000);
        const d = (await dbg()).hives.find((h) => h.id === hive.id);
        darkPower = d ? d.power : null;
        if (!(darkPower <= 0.15)) notes.push(`hollow_admin power 0.1 not taken by the server (the hive's power stays ${darkPower}): the dark shots are at its own power`);
      }
      if (s.dark && !(darkPower <= 0.15)) rec.notes.push('power op unavailable: shot at the hive\'s own power');
      await page.evaluate((o) => window.__place(o), { p: s.pos, yaw: s.yaw, pitch: s.pitch, hour: s.hour, weather: WEATHER });
      await page.waitForFunction(() => window.__ready(), null, { timeout: 180000, polling: 500 }).catch(() => rec.notes.push('not every chunk meshed in time'));
      await clearCam(s, rec);
      if (s.send) await page.evaluate((msgs) => { const g = window.__boot.game; for (const m of msgs) g.link.send(m); }, s.send);
      if (s.standin) {
        // the first of the kind's occupied devices near here whose places the crowd draws as stand-ins (her not in the
        // snapshot); the camera moves to it if it is not the one planned
        await sleep(2000);
        const got = await page.evaluate((cands) => {
          for (const c of cands) { const q = window.__devPeople(c.a); if (q.built && q.standin + q.crowd > 0) return { c, standin: q.standin, crowd: q.crowd }; }
          return null;
        }, s.cands);
        const pick = got && got.c;
        if (pick && got.standin > 0 && pick.id !== s.dev.id) await reaim(s, rec, pick);
        else if (pick && got.standin === 0) {
          // (drawn by the crowd because she is far - past its radius: the camera stays where it is and turns to her; nearer,
          // her live model would take over from the figure)
          const v = aim(s.pos, [pick.a[0] + 0.5, pick.a[1] + 1, pick.a[2] + 0.5]);
          Object.assign(s, { yaw: v.yaw, pitch: v.pitch, dev: pick });
          rec.yaw = +v.yaw.toFixed(3); rec.pitch = +v.pitch.toFixed(3);
          rec.notes.push(`${pick.id} drawn by the crowd from here (far): the camera turned to it`);
          await page.evaluate((q) => window.__place(q), { p: s.pos, yaw: s.yaw, pitch: s.pitch });
        }
        rec.kind = s.kind; rec.dev = (pick || s.dev).id;
        if (!pick) {
          // (the server brings the hive's people within 72 m of the player into the world, up to 88: below that cap every
          // occupant near the camera is live and the crowd draws nobody here - said so, and the gate does not judge it)
          const k = await page.evaluate((kind) => window.__kindPeople(kind), s.kind);
          rec.kindPeople = k;
          if (k.live > 0 && k.standin + k.crowd === 0) { rec.allLive = true; rec.notes.push(`every ${s.kind} occupant near here is in the snapshot (${k.live} live of ${k.places} places): the server brings the hive's people within 72 m into the world, so no stand-in to draw`); }
          else if (k.places === 0) { rec.nobody = true; rec.notes.push(`nobody held in any ${s.kind} built near here: nothing for the crowd to draw`); }
          else rec.notes.push(`no ${s.kind} near here drawn by the crowd (${k.places} occupied places built, ${k.live} live)`);
        }
      }
      if (s.kind && !s.standin) {
        // her live: the hive's devices read again (the Cantor moves people: the list read at the start is old by now) and
        // the occupied device of the kind nearest the planned one framed; she is activated by the server and followed to the
        // device it says holds her; one moved to another kind's device meanwhile gives way to the next occupant (three tries);
        // then waited for (her hold at the anchor, her model built and shown)
        rec.kind = s.kind;
        const tried = new Set();
        let held = null;
        for (let t = 0; t < 3 && !held; t++) {
          const now = ((await apiGet('hollow/devices', { hive: hive.id })).body || {}).devices || [];
          const near = (d) => Math.hypot(d.a[0] - s.dev.a[0], d.a[1] - s.dev.a[1], d.a[2] - s.dev.a[2]);
          const occNow = now.filter((d) => d.kind === s.kind && d.occ && d.occ.some((n) => n && !tried.has(n))).sort((x, y) => near(x) - near(y));
          if (!occNow.length) break;
          if (occNow[0].id !== s.dev.id) await reaim(s, rec, occNow[0]); else s.dev = occNow[0];
          s.nid = s.dev.occ.find((n) => n && !tried.has(n));
          tried.add(s.nid);
          if (!key) break;
          let r = null;
          for (let i = 0; i < 6; i++) {
            r = await apiGet('hollow/activate', { nid: s.nid, key });
            if (r.code !== 200 || !r.body || !r.body.pending) break;
            await sleep(1500);
          }
          rec.activate = r ? { code: r.code, ok: r.body && r.body.ok, active: r.body && r.body.active, pending: r.body && r.body.pending, hold: r.body && r.body.hold, nid: s.nid } : null;
          const holdId = r && r.body && r.body.hold;
          if (!r || r.code !== 200 || !r.body.ok) { rec.notes.push(`${s.nid} not activated (${r ? r.code : '?'})`); continue; }
          if (!holdId || holdId === s.dev.id) { held = s.dev; break; }
          const there = now.find((d) => d.id === holdId);
          if (there && there.kind === s.kind) { rec.notes.push(`${s.nid} is held in ${holdId} now: framed there`); await reaim(s, rec, there); held = there; }
          else rec.notes.push(`${s.nid} is held in ${holdId} now (${there ? there.kind : 'not in the list'}): the next`);
        }
        rec.dev = s.dev.id;
        if (held) {
          const live = await page.waitForFunction((at) => window.__devPeople(at).live.length > 0, s.dev.a, { timeout: 20000, polling: 500 }).then(() => true, () => false);
          rec.live = live;
          if (!live) rec.notes.push('she never came live within 20 s (a stand-in, or nobody drawn)');
        } else {
          rec.live = false;
          rec.notes.push(!key ? 'no key: not activated' : tried.size ? 'nobody of the kind could be framed live' : 'empty: none of the kind holds anyone now');
        }
      }
      if (s.chores) {
        const ok = await page.waitForFunction(() => window.__stats().tend > 0, null, { timeout: 20000, polling: 1000 }).then(() => true, () => false);
        if (!ok) rec.notes.push('no unit at work: no entity with tend in the snapshots on this tree');
        else {
          const at = await page.evaluate(() => { for (const e of window.__boot.game.entities.map.values()) if (e.last && e.last.tend) return [e.pos, e.last.tend.at]; return null; });
          if (at) {
            const v = aim([at[0][0] + 3, at[0][1] + 2.2, at[0][2] + 3], [at[0][0], at[0][1] + 1, at[0][2]]);
            Object.assign(s, v);
            rec.pos = v.pos.map((x) => +x.toFixed(2)); rec.yaw = +v.yaw.toFixed(3); rec.pitch = +v.pitch.toFixed(3);
            await page.evaluate((o) => window.__place(o), { p: v.pos, yaw: v.yaw, pitch: v.pitch });
            await clearCam(s, rec);
          }
        }
      }
      await sleep((s.wait || 3) * 1000);
      // the clock ran on while the shot waited (and a busy server sends the new clock late): the hour again, until the
      // browser's own clock is at it
      if (s.hour !== undefined) {
        await page.evaluate((hour) => window.__boot.game.link.send({ t: 'chat', text: '/time ' + hour }), s.hour);
        const atHour = await page.waitForFunction((hour) => {
          const e = window.__boot.game.env, d = (((e.tod || 0) * 24 - hour) % 24 + 24) % 24;
          return Math.min(d, 24 - d) < 0.12;
        }, s.hour, { timeout: 45000, polling: 250 }).then(() => true, () => false);
        if (!atHour) rec.notes.push(`the clock did not reach ${s.hour} h in time`);
        await sleep(300);
      }
      await page.evaluate(({ p, yaw, pitch, eye }) => { const g = window.__boot.game; g.player.setPos([p[0], p[1] - eye, p[2]]); g.player.yaw = yaw; g.player.pitch = pitch; if (g.env.settle) g.env.settle(); },
        { p: s.pos, yaw: s.yaw, pitch: s.pitch, eye: EYE });
      await sleep(500);
      await page.evaluate(() => {
        const g = window.__boot.game;
        g.scene.traverse((o) => { if ((o.isLine || o.isLineSegments) && o.visible && !o.userData.keepInShots) o.visible = false; });
        if (g.player.outline) g.player.outline.visible = false;
      });
      const ms = await page.evaluate(([n, most]) => window.__measure(n, most), [30, 6000]);
      const st = await page.evaluate(() => window.__stats());
      if (s.dev) rec.people = await page.evaluate((at) => window.__devPeople(at), s.dev.a);
      if (s.standin && rec.people) { rec.standins = rec.people.standin; if (!rec.people.standin && !rec.people.crowd && !rec.allLive && !rec.nobody) rec.notes.push('no crowd figure drawn at this device'); }
      const file = path.join(out, s.name + '.png');
      await page.screenshot({ path: file, timeout: 240000 });
      const mean = ms.length ? ms.reduce((x, y) => x + y, 0) / ms.length : null;
      Object.assign(rec, st, { frameMs: mean === null ? null : +mean.toFixed(1), frameP90: ms.length ? +ms.slice().sort((x, y) => x - y)[Math.floor(ms.length * 0.9)].toFixed(1) : null,
        frames: ms.length, seconds: +((Date.now() - tw) / 1000).toFixed(1) });
      rec.flagged = st.draws > FLAG_DRAWS || st.tris > FLAG_TRIS;
      rec.errors = errors.slice(err0);
      console.log(`${file}  ${rec.seconds}s  ${st.draws} draws ${Math.round(st.tris / 1000)}k tris ${rec.frameMs} ms${rec.flagged ? '  FLAGGED' : ''}${rec.notes.length ? '  (' + rec.notes.join('; ') + ')' : ''}`);
    } catch (e) {
      rec.error = String(e && e.message || e);
      console.log(`${s.name}: ${rec.error}`);
    }
    rec.notes = [...new Set(rec.notes)];
    tour.shots.push(rec);
  }
  if (darkPower !== null && darkPower <= 0.15) await page.evaluate(() => window.__boot.game.link.send({ t: 'hollow_admin', op: 'power', v: 1 }));
  tour.darkPower = darkPower;
  tour.errors = [...new Set(errors)];
  tour.ignored = [...new Set(ignored)];
  tour.seconds = Math.round((Date.now() - t0) / 1000);
  await browser.close();
  if (!args.keep) { await api('quit', {}).catch(() => null); await sleep(500); }
  stop();

  // ---- --compare, the files
  let compare = null;
  if (COMPARE) {
    compare = [];
    for (const r of tour.shots) {
      const f = path.join(out, r.file), prev = path.join(COMPARE, r.file);
      if (!fs.existsSync(f)) continue;
      if (!fs.existsSync(prev)) { compare.push({ file: r.file, new: true, flagged: false }); continue; }
      try {
        const A = readPng(f), B = readPng(prev);
        if (A.w !== B.w || A.h !== B.h) { compare.push({ file: r.file, sizeChanged: true, flagged: true }); continue; }
        const pa = print(A), pb = print(B);
        const bits = pa.hash.reduce((x, v, k) => x + (v !== pb.hash[k] ? 1 : 0), 0);
        compare.push({ file: r.file, bits, histL1: +pa.hist.reduce((x, v, k) => x + Math.abs(v - pb.hist[k]), 0).toFixed(3), flagged: bits > 10 });
      } catch (e) { compare.push({ file: r.file, error: e.message, flagged: false }); }
    }
    fs.writeFileSync(path.join(out, 'compare.json'), JSON.stringify(compare, null, 1));
    tour.compare = compare.filter((x) => x.flagged).map((x) => x.file);
    tour.compared = compare.length;
  }
  // ---- the gates, the files, the exit code
  judge(tour);
  fs.writeFileSync(path.join(out, 'tour.json'), JSON.stringify(tour, null, 1));
  const esc = (x) => String(x).replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
  const HTML = [`<!DOCTYPE html><html><head><meta charset="utf-8"><title>hollow tour</title><style>body{background:#111;color:#ddd;font:13px monospace;margin:16px}
.bad{color:#ff7070} h2{color:#cfe8d0;margin:20px 0 4px} img{max-width:100%;border:1px solid #333}</style></head><body>`,
  `<h1>The tour: ${esc(hive.id)} (${esc(hive.size)} ${esc(hive.doctrine)})</h1><p>${esc(tour.when)} - ${esc(tour.tree)} - ${esc(tour.frameNote)}${notes.length ? '<br>' + notes.map(esc).join('<br>') : ''}</p>`,
  ...tour.gates.map((g) => `<div class="${g.ok === false ? 'bad' : ''}">${C.gateWord(g)}: ${esc(g.what)}</div>`)];
  for (const r of tour.shots) {
    const bad = r.flagged || r.error || (r.errors && r.errors.length);
    HTML.push(`<h2 class="${bad ? 'bad' : ''}">${esc(r.name)}</h2><p>${esc(r.what)}${r.error ? '' : ` - ${r.draws} draws, ${Math.round((r.tris || 0) / 1000)}k tris, ${r.frameMs} ms/frame, devices by tier ${esc(JSON.stringify(r.tiers || {}))}, crowd ${r.crowd}, impostors ${r.impostors}, live ${r.liveModels}`}${r.notes && r.notes.length ? ' - ' + esc(r.notes.join('; ')) : ''}${r.error ? ' - failed: ' + esc(r.error) : ''}</p>${r.error ? '' : `<img src="${esc(r.file)}" loading="lazy">`}`);
  }
  HTML.push('</body></html>');
  fs.writeFileSync(path.join(out, 'index.html'), HTML.join('\n'));
  fs.writeFileSync(path.join(out, 'review.md'), reviewMd(tour));
  for (const g of tour.gates) console.log(`gate ${C.gateWord(g)}: ${g.what}`);
  console.log(path.join(out, 'tour.json'));
  console.log(path.join(out, 'review.md'));
  if (tour.errors.length) console.log('browser errors:\n  ' + tour.errors.slice(0, 30).join('\n  ')); else console.log('no browser errors');
  const code = C.exitOf(tour.gates);
  console.log(`done: ${tour.shots.filter((r) => !r.error).length} shots in ${tour.seconds} s, exit ${code}`);
  process.exit(code);
}

main().catch((e) => { console.error(e); process.exit(1); });
