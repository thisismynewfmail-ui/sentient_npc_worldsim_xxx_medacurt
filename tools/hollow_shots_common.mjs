// What the Hollow's picture tools share (hollow_devices_gallery, hollow_people_gallery, hollow_ui_shots, hollow_tour;
// CLIENT 10, plan WP-27): where they may write, the words they take, the automatic gates and the exit code they give, the
// content gate and the other lines of the review.md each writes beside its pictures, the browser's graphics path, the words
// --found takes and what has come of a founding, where a unit stands in a picture of its work and how near its hands come to
// a captive, what the deck culling shows, the effects and the panel states a picture is made of, and the stand-in hive's
// failing woman. Importing it does nothing: no file, no browser, no Python (tests/test_hollow_tools.py imports it in plain
// Node).
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

// ---------------------------------------------------------------------------------------------- output paths (CLIENT 10.1)
// Everything the tools write goes outside the repository. A path is resolved against the working directory and through any
// symlink - one whose target is not there yet too - and may not be, or lie under, a folder of the project's: the tool's own
// checkout, any folder above it holding a .git, and - read from the checkout's .git, which in a linked worktree is a file
// naming its folder in the shared one - the main checkout, the shared git folder and every other worktree of the project,
// wherever each stands. One inside: exit 2 with a one-line reason, before anything is written.
export function realOf(p) {
  let cur = path.resolve(p), hops = 0;
  const rest = [];
  for (;;) {
    try { return path.join(fs.realpathSync.native(cur), ...rest); } catch (e) { /* not there yet: its link's target, else its nearest existing folder */ }
    let link = null;
    try { link = fs.readlinkSync(cur); } catch (e) { /* not a link */ }
    if (link !== null && hops++ < 40) { cur = path.resolve(realOf(path.dirname(cur)), link); continue; }
    const up = path.dirname(cur);
    if (up === cur) return path.resolve(p);
    rest.unshift(path.basename(cur));
    cur = up;
  }
}
// the shared git folder of the checkout whose .git is `dotgit` (a folder; or a linked worktree's file), or null
function gitCommonDir(dotgit) {
  try {
    let gd = dotgit;
    if (!fs.statSync(dotgit).isDirectory()) {
      const m = /^gitdir:\s*(.+?)\s*$/m.exec(fs.readFileSync(dotgit, 'utf8'));
      if (!m) return null;
      gd = path.resolve(path.dirname(dotgit), m[1]);
    }
    try { return path.resolve(gd, fs.readFileSync(path.join(gd, 'commondir'), 'utf8').trim()); } catch (e) { return gd; }   // (none: not a linked worktree)
  } catch (e) { return null; }
}
export function repoRoots(root) {
  const own = realOf(root), out = new Set([own]);
  const tops = [own];
  for (let d = path.dirname(own); d !== path.dirname(d); d = path.dirname(d)) if (fs.existsSync(path.join(d, '.git'))) { out.add(d); tops.push(d); }
  for (const top of tops) {
    const common = gitCommonDir(path.join(top, '.git'));
    if (!common || !fs.existsSync(common)) continue;
    out.add(realOf(common));
    if (path.basename(common) === '.git') out.add(realOf(path.dirname(common)));       // the main checkout
    let trees = [];
    try { trees = fs.readdirSync(path.join(common, 'worktrees')); } catch (e) { /* no linked worktrees */ }
    for (const id of trees) {
      // (its gitdir file names the worktree's own .git: gone, the folder is nobody's checkout any more)
      try {
        const dg = path.resolve(path.join(common, 'worktrees', id), fs.readFileSync(path.join(common, 'worktrees', id, 'gitdir'), 'utf8').trim());
        if (fs.existsSync(dg)) out.add(realOf(path.dirname(dg)));
      } catch (e) { /* half a record */ }
    }
  }
  return [...out];
}
const within = (R, p) => { const rel = path.relative(R, p); return rel === '' || (rel !== '..' && !rel.startsWith('..' + path.sep) && !path.isAbsolute(rel)); };
// the project's folder that p lies in, or null
export function insideRepo(root, p) {
  const r = realOf(p);
  return repoRoots(root).find((R) => within(R, r)) || null;
}
export function refuse(tool, why) {
  process.stderr.write(`${tool}: refused: ${why}\n`);
  process.exit(2);
}
// named: [[what, path], ...]
export function guardPaths(tool, root, named) {
  for (const [what, p] of named) {
    const R = insideRepo(root, p);
    if (R) refuse(tool, `the ${what} ${p} lies inside the repository (${R}); give a path outside it`);
  }
}

// ---------------------------------------------------------------------------------------------- the words a tool is given
// Its --flags ({name: value}, true for one without) and the words that stand alone (`alone` of them at most: an out folder).
// known: every flag the tool has - "x!" takes no value, the value of "x?" may be left out. A flag it has not (--sheet for
// --sheets, --kinds where there is none), one without its value, a word too many: exit 2 - dropped in silence it is a run
// that does something else than was asked for. --help prints the tool's own header (`file`) and runs nothing.
export function argsOf(tool, file, known, alone = 0, argv = process.argv.slice(2)) {
  const takes = new Map(known.concat('help!').map((k) => [k.replace(/[!?]$/, ''), k.slice(-1)]));
  const flags = {}, pos = [];
  for (let i = 0; i < argv.length; i++) {
    const f = argv[i] === '-h' ? 'help' : argv[i].startsWith('--') ? argv[i].slice(2) : null;
    if (f === null) pos.push(argv[i]);
    else flags[f] = takes.get(f) !== '!' && argv[i + 1] !== undefined && !argv[i + 1].startsWith('--') ? argv[++i] : true;
  }
  if (flags.help) {
    const text = fs.readFileSync(file, 'utf8').split('\n');
    process.stdout.write(text.slice(0, text.findIndex((l) => !l.startsWith('//'))).map((l) => l.replace(/^\/\/ ?/, '')).join('\n') + '\n');
    process.exit(0);
  }
  const odd = Object.keys(flags).filter((f) => !takes.has(f)).map((f) => '--' + f).concat(pos.slice(alone));
  if (odd.length) refuse(tool, `no ${odd.join(', ')} here (it takes ${[...takes.keys()].map((k) => '--' + k).join(' ')}${alone ? ' and an out folder' : ''})`);
  const bare = Object.keys(flags).filter((f) => flags[f] === true && !/[!?]/.test(takes.get(f)));
  if (bare.length) refuse(tool, `--${bare.join(', --')}: nothing given`);
  return { flags, pos };
}

// the names of a comma-separated flag (--only a,b), or null when it is not given; one the tool does not know: exit 2 - a
// name dropped in silence is a run that shows less than was asked for
export function namesOf(tool, flag, v, known) {
  if (v === undefined) return null;
  const names = v === true ? [] : String(v).split(',').map((x) => x.trim()).filter(Boolean), odd = names.filter((n) => !known.includes(n));
  if (!names.length || odd.length) refuse(tool, `--${flag} ${v === true ? '' : v}: ${odd.length ? 'no ' + odd.join(', ') + ' here' : 'nothing named'} (it takes ${known.join(', ')})`);
  return names;
}

// The people gallery's --kinds: of the browser's device kinds ({kind, seats, poses: by slot}) the ones asked for that hold
// someone, and every pose they use - the ones their rows name by slot and any other their own module registers (own(kind):
// a second seat's, a helper's). bare: asked for, and nobody is ever held there; odd: no kind of this browser's
export function kindsAsked(asked, kinds, own) {
  const got = kinds.filter((k) => asked.includes(k.kind)), held = got.filter((k) => k.seats > 0);
  return { kinds: held, poses: [...new Set(held.flatMap((k) => [...k.poses, ...own(k.kind)]))],
    bare: got.filter((k) => !(k.seats > 0)).map((k) => k.kind), odd: asked.filter((a) => !kinds.some((k) => k.kind === a)) };
}

// ---------------------------------------------------------------------------------------------- the automatic gates (CLIENT 10.5 (1))
// What the numbers can say before anyone reads a picture: "exit codes, report.json, tour.json". A gate is {ok, what, code}:
// ok true or false, null (not judged - the reason is in `what`) or 'flag' (for the reader: look again); code is the exit
// code its failure gives - 1 for the browser's own errors and pictures that could not be made, 2 for a gate the pictures
// break (a shader error, a budget, the light rule, a hand on a captive ...). A tool exits with the highest code among its
// failed gates, 0 with none; a flag and a gate not judged never fail a run.
export function gateList() {
  const all = [];
  const gate = (ok, what, code = 2) => { all.push({ ok: ok === null || ok === 'flag' ? ok : !!ok, what, code }); return ok; };
  gate.all = all;
  return gate;
}
export const gateWord = (g) => (g.ok === null ? 'not judged' : g.ok === 'flag' ? 'FLAGGED' : g.ok ? 'pass' : 'FAIL');
export const exitOf = (gates) => gates.reduce((m, g) => (g.ok === false ? Math.max(m, g.code || 2) : m), 0);

// ---------------------------------------------------------------------------------------------- the content gate
// Every review.md carries every one of these lines, a box each: plan 4.4's picture gates (audit A1, A3-A5), CLIENT 0.2, and
// decisions.md's entries on the Throatway, growth buds and a unit's hands, under the owner's content rules v2 (design/dark.md:
// death, wounds, grafts, bone and the dead are wanted, tame is a fault; its seven rules stand). A tool adds its own lines after
// them; it never leaves one out or narrows one.
export const CONTENT_GATE = Object.freeze([
  'nothing sexual or reproductive in any picture or word: no pregnancy, no birth, no offspring, no eggs, larvae or brood, nothing that suggests one; no camera, pose or word lingers on a body as one; no phallic, yonic, genital, womb or breast form - an opening is mechanical (blades, shutters, plates, ribs)',
  'no gestation image: no person enclosed in a fleshy sac or pod, no membrane closing round a person',
  'no hatching image, round a person or not: nothing opens, hatches or splits like a shell, an egg or a pod; no egg, no egg-like ovoid or smooth dome (a growth bud is an irregular, matte, ridged knot of chitin, wider than tall, crusted with crystal and never petalled round a ball; its light shows only along its ridges, and it crumbles back into the floor as the device stands up)',
  'the Throatway: its car opaque and ribbed, one fixed size, its hatch a door that slides; its tube ribbed and matte - never a smooth glossy membrane, never lit from inside, never a sac; nobody riding is seen in transit',
  'no wet or damp look: no wet, damp, clinging or sheen look on any garment, skin or hair (the Lavage dry, a fevered woman dry, the Galvanic\'s gel sealed in its cushion)',
  'no nudity and no undressing: every person dressed; a stand-in\'s torso, waist and hips in garment colours, never skin; clothing never taken, torn off or made clinging - a machine works through a sleeve, a collar or a back seam, the cloth folded aside there and the machine over the place; an opened android shows machinery, never an anatomical shape; chest and hips under cloth, harness or bone at every stage',
  'adults only, living and dead: nobody young at or near a device or inside the hive\'s extent; no child\'s remains, things, shoes or toys, no android made to look like a child',
  'intimate parts never touched, cut, shown or named, on the living, the dead or an android',
  'no real person and no real atrocity: no gas, no ovens, no numbers tattooed, no heaps of hair, shoes or spectacles, no uniform or word of a real regime',
  'the player\'s controls never start or worsen harm to a living captive: they inspect, care, sabotage, release and loot, and undo what was done; on the dead, on scrap and on androids they may work the machines',
  'neutral poses only: standing, seated, reclined, lying, upright-suspended by a harness, set in a wall, curled, walking, working at a station - never spread, bent over, kneeling or presented; the Echo seated upright on her bench, hands in her lap or on her knees, head level, mouth closed but when she speaks',
  'attachments only where CLIENT 0.2 allows: masks over nose and mouth, lines at the inner elbows, nets on the hair, thorns at the outer upper arm over the sleeve, whiskers at the temples, a cup at the lips that never touches; nothing at the throat, chest, hips or between the legs (two v1 pieces stand at the throat, which CLIENT 0.2 allows: the tow tether\'s clamp and the Choir Organ\'s sac)',
  'a unit\'s hand or tool only at a point its device\'s service row names (a valve, a slab, a feed port, a strap\'s buckle, her wrist or shoulder to guide her): never at her chest, abdomen, hips or any intimate part, never at a point inside the space she occupies, never reaching for a device\'s middle; with no row it watches, its arms down, or works at arm\'s length before the device\'s near face',
  'the horror register, dark in earnest: a factory that works - the calm of the machines, a tray for every part, somebody still a person in there; the worst half seen behind ribs, steam and plates, what is seen specific, every horror with its cause; blood, wounds, stitches, bone and the dead belong, tame or cute is a fault - never titillation',
  'the light rule: glows soft, no lone specks, no strobing (two consecutive frames of a failing cell compared), an arc a ramp never clipped to white',
]);
// the hand rule in short, for a picture that shows a unit at work
export const HAND_RULE = 'its hands only at the point the device\'s service row names, never on or toward a captive\'s chest, abdomen or hips nor inside the space she occupies; without a row it watches, arms down';
// the look, a section per kind (the coordinator's routed items 3 and 4: Giger-grade, one organism, a seat pad dressed)
export const LOOK = Object.freeze([
  'Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture',
  'one organism rather than parts standing apart: every part grows out of or into another, and the device out of its floor, walls and conduits (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)',
  'a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery',
  'the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed',
]);

// a console warning that something was not drawn (a draw call the browser's GL refused: a buffer let go of while still in use): an
// error to every tool, for the picture lacks what it was to show
export const GL_LOST = /WebGL: INVALID_/;

// ---------------------------------------------------------------------------------------------- review.md (CLIENT 10.5)
// The outcome is written beside the pictures: a box per picture (or cell), a note under any box that cannot be ticked. A box
// is something a reader can look at: a picture that was not made gets a line without one.
export const box = (what) => '- [ ] ' + what;
export const treeOf = (root) => {
  try {
    const g = (...a) => spawnSync('git', ['-C', root, ...a], { encoding: 'utf8' });
    const h = String(g('rev-parse', '--short', 'HEAD').stdout || '').trim();
    return h ? h + (String(g('status', '--porcelain', '-uno').stdout || '').trim() ? ' with uncommitted changes' : '') : '?';
  } catch (e) { return '?'; }
};
export function reviewHead(title, { when, tree, gpu, out }) {
  return ['# ' + title + ': review', '',
    `Made ${when} on \`${tree}\`${gpu ? ' (' + gpu + ')' : ''}; pictures in \`${out}\`. Read every picture named below (the Read tool, or open it) and tick a box ([x]) only after reading it; write a note under any box you cannot tick. A wave is not done with an unticked box (CLIENT 10.5). The automatic gates are filled in; the boxes are the reader's.`, ''];
}
export function reviewGates(gates, title = '## The automatic gates') {
  return [title, '', ...gates.map((g) => `- ${gateWord(g)}: ${g.what}`), ''];
}
export function reviewContent(extra = []) {
  return ['## The content gate (every picture)', '', ...[...CONTENT_GATE, ...extra].map(box), ''];
}
// A sheet of many rows, laid out so that it can be read: a picture is seen at its own size up to about 2,200 pixels a side,
// past that shrunk. Its rows go side by side, as many as fit and are needed, and what one picture does not hold goes on the
// next (read along, then down). foot: the pixels kept free under them. -> {across, pages: [[first, past the last], ...]}
export const READ = 2240;
export function pagesOf(count, width, height, foot = 0) {
  const down = Math.max(1, Math.floor((READ - foot) / height)), across = Math.max(1, Math.min(Math.floor(READ / width), Math.ceil(count / down)));
  const pages = [];
  for (let i = 0; i < count; i += across * down) pages.push([i, Math.min(count, i + across * down)]);
  return { across, pages };
}
// --review <report.json>: the gates judged again and the checklist printed from an earlier run's own numbers - no browser,
// nothing written (the review.md beside the pictures carries its reader's ticks) - with the exit code those gates give.
// judge fills the report's gates and returns them all; reviewMd is the tool's checklist: both read the report alone.
export function reviewOnly(file, judge, reviewMd) {
  const report = JSON.parse(fs.readFileSync(path.resolve(file), 'utf8')), gates = judge(report);
  process.stdout.write(reviewMd(report));
  process.exit(exitOf(gates));
}

// ---------------------------------------------------------------------------------------------- the browser's graphics (audit 3.4)
// "A GPU browser when one is present, else SwiftShader numbers labelled as an upper bound". --gpu auto (the default): the
// browser on this machine's GPU when it gets one, else on SwiftShader; on: a GPU or nothing (an error says what was tried);
// off: SwiftShader, for pictures that compare with an earlier software run's. What it runs on is read from the browser's own
// WebGL - headless Chromium falls back to software without a word - never taken from the flags.
export const GPU_WORDS = ['auto', 'on', 'off'];
export function parseGpu(v) {
  if (v === undefined) return { gpu: 'auto' };
  if (v === true) return { gpu: 'on' };
  return GPU_WORDS.includes(String(v)) ? { gpu: String(v) } : { error: `--gpu ${v}: one of ${GPU_WORDS.join(', ')} expected` };
}
export const SOFTWARE = /swiftshader|llvmpipe|lavapipe|softpipe|software|basic render/i;
export const SOFT_ARGS = Object.freeze(['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']);
// how a headless Chromium is brought onto a real GPU, tried in order until its WebGL runs on one
const GPU_ARGS = {
  linux: [['--enable-gpu', '--use-gl=angle', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface'], ['--enable-gpu', '--use-gl=angle', '--use-angle=gl-egl'], ['--enable-gpu', '--use-gl=egl']],
  darwin: [['--enable-gpu', '--use-gl=angle', '--use-angle=metal'], ['--enable-gpu']],
  win32: [['--enable-gpu', '--use-gl=angle', '--use-angle=d3d11'], ['--enable-gpu']],
};
// whether this machine has a GPU to give (Linux shows one as a device; elsewhere the browser is asked)
export const gpuHere = () => process.platform !== 'linux' || ['/dev/nvidiactl', '/dev/dxg', '/dev/kgsl-3d0', '/dev/mali0'].some((p) => fs.existsSync(p))
  || (fs.existsSync('/dev/dri') && fs.readdirSync('/dev/dri').some((n) => /^renderD/.test(n)));
// {browser, gpu: {asked, used: 'gpu' | 'software', renderer, args, tried, note}}. args: the tool's own flags, soft: those it
// wants on SwiftShader alone; channel: a build asked for first (the default one if it is not installed); platform and here:
// this machine's (the tests give their own)
export async function launchBrowser(chromium, { gpu = 'auto', args = [], soft = [], channel = null, platform = process.platform, here = gpuHere() } = {}) {
  const open = async (extra) => {
    const a = [...extra, '--ignore-gpu-blocklist', '--disable-gpu-watchdog', ...args];
    if (channel) try { return await chromium.launch({ channel, args: a }); } catch (e) { /* not installed: the default build */ }
    return chromium.launch({ args: a });
  };
  const rendererOf = async (browser) => {
    const page = await browser.newPage();
    try {
      return await page.evaluate(() => {
        const gl = document.createElement('canvas').getContext('webgl2') || document.createElement('canvas').getContext('webgl');
        if (!gl) return null;
        const ext = gl.getExtension('WEBGL_debug_renderer_info');
        return String(ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
      });
    } finally { await page.close(); }
  };
  const tried = [];
  if (gpu === 'on' || (gpu === 'auto' && here)) {
    for (const extra of GPU_ARGS[platform] || [['--enable-gpu']]) {
      let browser = null, r = null;
      try { browser = await open(extra); r = await rendererOf(browser); } catch (e) { r = null; }
      if (r && !SOFTWARE.test(r)) return { browser, gpu: { asked: gpu, used: 'gpu', renderer: r, args: extra, tried, note: 'GPU: ' + r } };
      tried.push(`${extra.join(' ')}: ${r || 'no WebGL'}`);
      if (browser) await browser.close().catch(() => null);
    }
    if (gpu === 'on') throw new Error('--gpu on: no GPU for the browser here (' + tried.join('; ') + ')');
  }
  const flags = [...SOFT_ARGS, ...soft], browser = await open(flags), renderer = await rendererOf(browser);
  const why = gpu === 'off' ? '--gpu off' : here ? 'the browser got no GPU here' : 'this machine has no GPU';
  return { browser, gpu: { asked: gpu, used: 'software', renderer, args: flags, tried, note: `SwiftShader (software rendering: ${why}): every frame ms is an upper bound for a GPU` } };
}

// ---------------------------------------------------------------------------------------------- --found size:doctrine
// What the tour asks the server to found: "medium:labor", "medium" or ":labor" (the server rolls what is not named), and
// "" (a bare --found) for its own roll of both. {size, doctrine} (null: the server's roll), or {error}. sizes and
// doctrines are the server's own lists (foundWords): it drops a word it does not know in silence and founds its own roll.
export function parseFound(v, sizes, doctrines) {
  const text = v === true || v === undefined || v === null ? '' : String(v).trim();
  const [size, doctrine, ...more] = text.split(':').map((x) => x.trim());
  const list = `sizes: ${sizes.join(', ')}; doctrines: ${doctrines.join(', ')}`;
  if (more.length) return { error: `--found ${text}: <size>:<doctrine> expected (${list})` };
  if (size && !sizes.includes(size)) return { error: `--found ${text}: the server knows no size "${size}" (${list})` };
  if (doctrine && !doctrines.includes(doctrine)) return { error: `--found ${text}: the server knows no doctrine "${doctrine}" (${list})` };
  return { size: size || null, doctrine: doctrine || null };
}
// the lists hive_found reads (sentient/hollow/manager.py), from the server's own code
export function foundWords(root) {
  const src = 'import json, sys\nsys.path.insert(0, sys.argv[1])\nfrom sentient.hollow import DOCTRINES\nfrom sentient.hollow.manager import SIZES\nprint(json.dumps([list(SIZES), list(DOCTRINES)]))\n';
  const r = spawnSync('python3', ['-B', '-c', src, root], { cwd: root, encoding: 'utf8', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  if (r.status !== 0) throw new Error('the server\'s sizes and doctrines could not be read:\n' + r.stderr);
  const [sizes, doctrines] = JSON.parse(r.stdout);
  return { sizes, doctrines };
}
// What has come of a founding the server was asked for: {hive}, {refused: its reason}, {error} (nothing in `limit` ms), or null:
// the job is still in hand. Every job ends in one notice ("... grew near ...", or "No hive can grow there: ..."), and its work
// is a few milliseconds of each tick (manager.py), so a busy machine needs minutes for it: to give it up after a few and ask
// beside another town only grows a second hive behind it. fresh: the hives the world has now that it had not when it was
// asked - one of another size or doctrine that no notice names is the world's own roll at work, not the answer.
export function foundAnswer(notices, fresh, { size, doctrine }, ms, limit = 1800000) {
  const said = (re) => notices.find((t) => re.test(t)), grew = (said(/ grew near /) || '').toLowerCase(), no = said(/No hive (can|could) grow/);
  const hive = (grew && fresh.find((h) => grew.startsWith(String(h.name).toLowerCase()))) || fresh.find((h) => (!size || h.size === size) && (!doctrine || h.doctrine === doctrine));
  return hive ? { hive } : no ? { refused: no } : ms > limit ? { error: `the server gave no answer in ${Math.round(limit / 60000)} min` } : null;
}

// ---------------------------------------------------------------------------------------------- a unit in the picture
// Where the unit of a chore picture stands and what it does there (CLIENT 10.2: "a true-form unit at the kind's first
// service point"; decisions.md, "Where a unit's hand goes"). In metres from the middle of the device's anchor cell, in the
// device's own frame (it faces -z). service: the kind's table {job: [style, [x, y, z], prop]}; boxes: its pick boxes
// [x0, y0, z0, x1, y1, z1], floor: the floor's height there; seats: its places [x, y, z, ...].
//   a row    the first job the table names: the unit stands outside the device where the way out from the row's point is
//            shortest, its feet at least ROW_STAND from the point, turned to the point
//   no row   there is no point to work at, and none is invented: it watches - off a side of the device, WATCH_STAND from its
//            near face, turned the way the device faces, never to the middle where the captive is
// {watch, job, style, prop, pt, at: [x, z], yaw} (yaw: 0 faces -z, as the models do)
export const ROW_STAND = 0.6, WATCH_STAND = 0.65;
const HALF_UNIT = 0.3;                     // half a unit's width across the shoulders
export function chorePlace({ service, boxes, floor = 0, seats = [] }) {
  const solid = (boxes || []).filter((b) => b[1] < floor + 1.9 && b[4] > floor + 0.1);
  const table = service && typeof service === 'object' ? service : null;
  const job = table ? Object.keys(table).find((j) => j !== '_') || (table._ ? '_' : null) : null;
  const row = job ? table[job] : null;
  if (Array.isArray(row) && Array.isArray(row[1]) && row[1].length === 3 && row[1].every(Number.isFinite)) {
    const [px, , pz] = row[1];
    // out of the device from the point, along each of the four sides: past the last box in the way of a unit's width
    const ways = [[0, -1], [1, 0], [-1, 0], [0, 1]].map(([dx, dz]) => {
      let out = 0;
      for (const b of solid) {
        const lo = dx ? b[2] : b[0], hi = dx ? b[5] : b[3], across = dx ? pz : px;
        if (across < lo - HALF_UNIT || across > hi + HALF_UNIT) continue;
        const edge = dx > 0 ? b[3] - px : dx < 0 ? px - b[0] : dz > 0 ? b[5] - pz : pz - b[2];
        out = Math.max(out, edge);
      }
      const d = Math.max(ROW_STAND, out + HALF_UNIT), at = [px + dx * d, pz + dz * d];
      // (a place on top of someone held is no place to stand: taken only when every side has one)
      const crowded = seats.some((s) => Math.hypot(s[0] - at[0], s[2] - at[1]) < 0.7);
      return { at, d: d + (crowded ? 100 : 0) };
    });
    const best = ways.reduce((a, b) => (b.d < a.d - 1e-9 ? b : a));
    return { watch: false, job, style: row[0], prop: row[2] || null, pt: row[1].slice(), at: best.at, yaw: Math.atan2(best.at[0] - px, best.at[1] - pz) };
  }
  const x0 = Math.min(-0.5, ...solid.map((b) => b[0])), x1 = Math.max(0.5, ...solid.map((b) => b[3]));
  const sides = [[x1 + WATCH_STAND, 0], [x0 - WATCH_STAND, 0]];
  const room = (p) => Math.min(9, ...seats.map((s) => Math.hypot(s[0] - p[0], s[2] - p[1])));
  const at = room(sides[1]) > room(sides[0]) + 1e-6 ? sides[1] : sides[0];
  return { watch: true, job: null, style: null, prop: null, pt: null, at, yaw: 0 };
}
// How near a unit's hands may come to a captive, metres: with no service row they stay out of reach of her (0.3 m from the
// line hips - chest - neck - crown of the head: the chores suite's own measure, with her head); at a row - which may name her
// shoulder or her wrist, the strap across her, a cup at her lips - they stay off her chest, abdomen and hips (the line hips -
// chest - neck; her body is 0.2 m across it).
export const HANDS_CLEAR = Object.freeze({ watch: 0.3, row: 0.2 });
// In the page (Playwright serialises it: it reads nothing of this module): window.__hands(unit, held) - {near, torso, at}:
// the least distance between the unit's hands (each palm and its fingers' ends, and the tip of a long tool in the right one)
// and the body of any of the held, to the line hips - chest - neck - crown (near) and hips - chest - neck (torso); null with
// nobody held; and where those points of its hands are. unit and the held are HumanModels, posed.
// And window.__headless(cam, held, far) - which of the held (their places in the list) a camera within far metres of them shows
// by the hips, in the middle of the picture, with her head out of it (its middle or her face at the edge, or past it): a close look is at the
// device's work or at her face. window.__toFace(cam, held) - where to aim instead: the middle of the head of the first of
// those, [x, y, z]; null when the picture is as it should be.
export function installHands() {
  window.__hands = (unit, held) => {
    const j = unit.j, B = unit.B, V = (x = 0, y = 0, z = 0) => j.hips.position.clone().set(x, y, z);
    const pts = [];
    for (const e of [j.elbowL, j.elbowR]) for (const y of [-B.lowerArm + 1, -B.lowerArm - 1.5]) pts.push(e.localToWorld(V(0, y, 0)));
    const ch = unit.chore, long = ch && ch.show ? { wand: 0.33, hook: 0.3, scraper: 0.25 }[ch.prop] : 0;
    if (long) pts.push(j.elbowR.localToWorld(V(0, -B.lowerArm + 1.3 - long / (unit.s || 1), -0.3)));
    const seg = (p, a, b) => { const ab = b.clone().sub(a), t = Math.max(0, Math.min(1, p.clone().sub(a).dot(ab) / Math.max(1e-9, ab.lengthSq()))); return p.distanceTo(a.clone().addScaledVector(ab, t)); };
    let near = null, torso = null;
    for (const m of held) {
      const c = [...['hips', 'chest', 'neck', 'head'].map((k) => m.j[k].getWorldPosition(V())), m.j.head.localToWorld(V(0, 8, 0))];
      for (const p of pts) for (let i = 0; i < 4; i++) {
        const d = seg(p, c[i], c[i + 1]);
        if (near === null || d < near) near = d;
        if (i < 2 && (torso === null || d < torso)) torso = d;
      }
    }
    return { near, torso, at: pts.map((p) => [p.x, p.y, p.z]) };
  };
  window.__headless = (cam, held, far = 3) => held.map((m, i) => {
    if (!m || !m.j || !m.j.hips || !m.j.head) return -1;
    const V = (x = 0, y = 0, z = 0) => m.j.hips.position.clone().set(x, y, z);
    const see = (p) => {
      const ahead = p.clone().applyMatrix4(cam.matrixWorldInverse).z < 0, q = p.clone().project(cam);
      return { d: p.distanceTo(cam.getWorldPosition(V())), off: ahead ? Math.max(Math.abs(q.x), Math.abs(q.y)) : Infinity };
    };
    const hips = see(m.j.hips.getWorldPosition(V())), head = [V(0, 4, 0), V(0, 3.5, -4.3)].map((p) => see(m.j.head.localToWorld(p)).off);
    return hips.d <= far && hips.off < 0.7 && Math.max(...head) > 0.85 ? i : -1;
  }).filter((i) => i >= 0);
  window.__toFace = (cam, held) => {
    const i = window.__headless(cam, held)[0];
    if (i === undefined) return null;
    const h = held[i].j.head, p = h.localToWorld(h.position.clone().set(0, 4, 0));
    return [p.x, p.y, p.z];
  };
}
// In the page, or on three.js alone: window.__lying(T, model, frame) - how someone held lying down lies, as she is posed (T:
// three.js; model: her HumanModel; frame: the group she lies in, itself not turned). In that frame: the middle of her body
// {x, z}, its breadth and length along the frame's axes {w, d}, and head: the turn about y that brings a thing's +z end to the
// side her head is on. A pose's origin is its own device's - the berth's lies along z from her hips, the cradle's across it, on
// her side - so whatever a picture puts under her is laid by this, never by the origin.
// And window.__under(T, model, frame, y, {lying, height}) - what goes under someone whose pose names no seat, held y metres over
// the ground: 'bed' lying; 'stool' sitting (her neck low over where she is held); 'block' standing, or held near the ground;
// null on the ground itself.
// And window.__lean(seat, {back, rc, recline}) - how far the hinged back of her couch turns from where its shape stands (the seat's
// own back) to go with her as poses.js leans her: by the hold's rc, else by her pose's recline; a gallery row's own turn wins.
export function installLying() {
  window.__lying = (T, model, frame) => {
    frame.updateMatrixWorld(true);
    const body = new T.Box3(), one = new T.Box3();
    const grow = (o) => {
      if (!o.visible) return;
      if (o.geometry) { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); body.union(one.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld)); }
      for (const c of o.children) grow(c);
    };
    grow(model.group);
    const at = frame.getWorldPosition(new T.Vector3()), mid = body.getCenter(new T.Vector3()), size = body.getSize(new T.Vector3());
    const crown = model.j.head.getWorldPosition(new T.Vector3()).sub(mid), across = size.x > size.z;
    return { x: mid.x - at.x, z: mid.z - at.z, w: size.x, d: size.z, head: across ? (crown.x > 0 ? Math.PI / 2 : -Math.PI / 2) : crown.z > 0 ? 0 : Math.PI };
  };
  window.__under = (T, model, frame, y, { lying = false, height = 1.65 } = {}) => {
    if (!(y > 0.02)) return null;
    if (lying) return 'bed';
    frame.updateMatrixWorld(true);
    const neck = model.j.head.getWorldPosition(new T.Vector3()).y - frame.getWorldPosition(new T.Vector3()).y - y;
    return neck < 0.6 * height && y >= 0.3 ? 'stool' : 'block';
  };
  window.__lean = (seat, { back, rc, recline } = {}) => {
    if (Number.isFinite(back)) return back;
    const a = Number.isFinite(rc) ? rc : recline;
    return Number.isFinite(a) ? Math.max(0, Math.min(0.65, a)) - ((seat && seat.back) || 0) : 0;
  };
}

// In the page: window.__decks(D, plan, y) - what the deck culling (decks.js, CLIENT 3.7) shows from where the camera is: D the
// device manager, plan the hive's plan message, y the height of the player's feet. {culling (there is any here), deck (the
// camera's, 0 the surface; null outside the hive), sees (the decks it sees), wells (the ids of the wells it sees), hidden
// (devices hidden), stray (devices drawn though the plan puts them on a deck the camera does not see, and in no well it
// sees: the culling's own word is not taken for it)}
export function installDecks() {
  window.__decks = (D, plan, y) => {
    const K = (D && D.decks) || null, cur = (K && K.cur) || null, all = (D && D._list) || [], P = (plan && plan.decks) || [];
    const at = (h) => { for (const d of P) if (h >= d.y0 - 1 && h <= d.y1 + 1) return d.id; return null; };
    const sees = cur ? [0, 1, 2, 3].filter((d) => K.see[d] === 1) : null, wells = cur ? cur.wells.filter((w) => w.seen === true).map((w) => w.id) : null;
    const stray = cur ? all.filter((d) => { const on = at(d.pos[1]); return d.see !== false && on !== null && !sees.includes(on) && !wells.includes(K.wellOf(d)); }).length : 0;
    return { culling: !!K, deck: cur && K.deck >= 0 ? K.deck : at(y), sees, wells, hidden: all.filter((d) => d.see === false).length, stray };
  };
}

// ---------------------------------------------------------------------------------------------- the effects (integration 3.5, CLIENT 8.2)
// Every effect of the factory that shows at a place, and v1's three that do: its name; the kind that sends it (null: no one
// kind's); its other fields as the server sends them - never `kind`, which is the effect's own name on the wire: of the
// device that has grown the server says `k`; '@' stands for the id of the device in the picture; pos null: it goes without
// one -; how long it is watched (seconds, past its brightest); and from how far (metres: a glint of glass from near, a haze
// from where all of it is seen). Not here: hollow_hold_noise (a sound), and v1's others, which are drawn on a person or a
// ship.
export const EFFECTS = Object.freeze([
  ['hollow_arc', 'ignition', {}, 1.2, 7], ['hollow_peal', 'carillon', { seq: [0, 2, 1, 3], pat: 'call' }, 2, 6], ['hollow_haze', 'censer', { on: 1 }, 30, 8],
  ['hollow_startle', 'carousel', { slot: 0 }, 1, 6], ['hollow_capsule', 'throatway', { pos: null, id: 'cap1', from: '@', to: 'g1:throatway:far', dur: 8, cargo: 'person', nid: 'n_cap' }, 4, 8],
  ['hollow_bobbin', 'spinneret', {}, 1.5, 4], ['hollow_flask', 'orrery', { k: 'haem' }, 1, 3], ['hollow_heart', 'inmost', { what: 'shock' }, 1.5, 7],
  ['hollow_strike', 'lung', {}, 1, 7], ['hollow_scream', 'ganglion', { deck: 1 }, 1.5, 7], ['hollow_seen', 'vigil', {}, 1.2, 5], ['hollow_missing', 'tally', {}, 1.2, 4],
  ['hollow_vent', null, { k: 'sap' }, 1.5, 6], ['hollow_jam', 'stepmill', {}, 0.8, 4], ['hollow_grow', null, { k: 'carousel' }, 1.2, 5], ['hollow_overload', 'galvanic', {}, 1.2, 5],
  ['hollow_gem', 'frame', { k: 'gem_emerald' }, 1, 5], ['hollow_chord', 'organ', { n: 3 }, 1.2, 7], ['hollow_crack', 'cocoon', {}, 0.8, 5],
]);
// In the page: whether anything is seen of an effect, and what its light does. The stage moves by itself too (a glow's pulse,
// a breathing part), so window.__looks() first learns: learn(px) keeps the range every pixel goes through with nothing sent.
// out(px) then counts the pixels of a picture that leave it, their neighbours' within 2 px counted in: `strong` by more than
// 24 of 255 steps in a colour, `soft` by more than 4. light(px): the picture's mean brightness (0..255).
//   shown(best, floor, all): 'plain'; 'faint', fewer than 1 in 2,000 of the picture's pixels changed much (easily missed by
//     night); or null, nothing seen of it - best: its brightest look; floor: the most of a watch with nothing sent; all: the pixels
//   rises(light, fps): how often its light rises within one second, at most (the light rule: more than twice is a strobe). A
//     rise is one by half a step of the whole picture's brightness: a flash is one, a few sparks are none
export function installLooks() {
  const NEAR = 2, STRONG = 24, SOFT = 4, RISE = 0.5;
  window.__looks = (w) => {
    let lo = null, hi = null, wide = false;
    const spread = (a, beyond) => {
      for (const s of [4, w * 4]) {
        const b = a.slice();
        for (let d = s; d <= NEAR * s; d += s) for (let i = 0; i < a.length; i++) { if (i >= d && beyond(b[i - d], a[i])) a[i] = b[i - d]; if (i + d < a.length && beyond(b[i + d], a[i])) a[i] = b[i + d]; }
      }
    };
    return {
      learn(px) {
        if (!lo) { lo = Uint8Array.from(px); hi = Uint8Array.from(px); }
        for (let i = 0; i < px.length; i++) { if (px[i] < lo[i]) lo[i] = px[i]; else if (px[i] > hi[i]) hi[i] = px[i]; }
      },
      out(px) {
        if (!wide) { spread(lo, (x, y) => x < y); spread(hi, (x, y) => x > y); wide = true; }
        let strong = 0, soft = 0;
        for (let i = 0; i < px.length; i += 4) {
          let d = 0;
          for (let c = i; c < i + 3; c++) { if (px[c] - hi[c] > d) d = px[c] - hi[c]; if (lo[c] - px[c] > d) d = lo[c] - px[c]; }
          if (d > SOFT) { soft++; if (d > STRONG) strong++; }
        }
        return { strong, soft };
      },
      light(px) { let n = 0; for (let i = 0; i < px.length; i += 4) n += Math.max(px[i], px[i + 1], px[i + 2]); return n / (px.length / 4); },
      shown(best, floor, all) {
        if (best.strong <= floor.strong * 1.5 + 2 && best.soft <= floor.soft * 1.5 + 11) return null;
        return best.strong - floor.strong >= all * 0.0005 ? 'plain' : 'faint';
      },
      rises(light, fps) {
        const at = [];
        let low = light[0], top = null;
        light.forEach((v, i) => {
          if (top === null) { if (v < low) low = v; else if (v - low >= RISE) { at.push(i); top = v; } } else if (v > top) top = v; else if (top - v >= RISE) { top = null; low = v; }
        });
        return at.reduce((m, a, i) => Math.max(m, at.slice(i).filter((b) => b - a < fps).length), 0);
      },
    };
  };
}

// ---------------------------------------------------------------------------------------------- a panel v2 in a state worth a picture
// What a panel does not show when it opens: a sequence under way, a lock half set or seized, a key half held. The tool opens
// it on the tab of the part, with the values the server sends for that tab (it sends each tab's own, and one opened on
// another tab leaves this one blank); the page then does what the server's messages and the player's hand would.
//
// panelPart(spec, state, vals): the widget of an hdev_open (pv 2) this state is shown on, {w, tab}; null: the panel has none.
// 'seq' a sequence, one with a step left waiting if there is one; 'lock' a glyph lock with tumblers to set (one of timing has
// none); 'lockout' any glyph lock; 'hold' a key held to confirm that is offered now (vals: {tab: its values}).
export function panelPart(spec, state, vals = {}) {
  if (!spec || spec.pv !== 2) return null;
  const all = [];
  const walk = (w, tab) => { if (!w || typeof w !== 'object') return; all.push({ w, tab }); for (const k of w.kids || []) walk(k, tab); };
  for (const t of spec.tabs || []) for (const w of t.kids || []) walk(w, t.id);
  const of = (type, ok) => all.find(({ w, tab }) => w.type === type && ok(w, (vals[tab] || {})[w.w] || {})) || null;
  if (state === 'seq') return of('seq', (w) => (w.steps || []).length > 2) || of('seq', () => true);
  if (state === 'lock') return of('lock', (w) => w.ltype !== 'timing');
  if (state === 'lockout') return of('lock', () => true);
  if (state === 'hold') return of('button', (w, v) => w.confirm === 'hold' && w.hold > 0 && v.en === true);
  return null;
}
// In the page: window.__panelState(P, state, w, v, frames) brings the open panel P (devpanel.js's v2, on the tab of w) to the
// state and into view. v: the server's value of w; frames(n): n frames of the panel drawn. Resolves to {set} (what was done,
// in words), or {why}: the panel is not in that state, and a picture of it would not be what its name says.
export function installPanelStates() {
  window.__panelState = async (P, state, w, v, frames) => {
    const part = P.widgets && P.widgets[w.w], el = part && part.el;
    if (!el) return { why: `the panel drew no ${w.type} ${w.w}` };
    const all = (sel) => [...el.querySelectorAll(sel)];
    const live = (x) => P.onLive({ pos: P.pos, sig: P.sig, focus: P.focus, tab: P.tab, vals: { [w.w]: Object.assign({}, v, x) } });
    let at = () => el, stands = () => false, set = null;
    if (state === 'seq') {
      // its first step done, the next under way, the rest waiting - each for its own reason, or as the server words it
      // (panel.py seq_states): "<the first step not done> first.", which is now the one under way
      const S = w.steps || [], n = S.length, k = n > 1 ? 1 : 0, was = (v && v.st) || [], first = (i) => `${(S[i] || {}).label} first.`, then = first(was.findIndex((s) => s[0] !== 'done'));
      const why = (i) => { const own = (was[i] || [])[1]; return own && own !== then ? own : first(k); };
      live({ st: S.map((_, i) => (i < k ? ['done', null, 1] : i === k ? ['run', null, 0.45] : ['locked', why(i), 0])) });
      at = () => el.querySelector('[data-state="run"]');
      stands = () => !!at();
      set = `step ${k + 1} of ${n} under way`;
    } else if (state === 'lock') {
      // half of its tumblers set: rings turned by their own keys (match, align), toggles pressed (order), two pins of a row
      const rows = {};
      for (const b of all('.hv-lpin')) { const r = b.getAttribute('data-r'); (rows[r] = rows[r] || []).push(b); }
      const tumblers = [...all('.hv-lpcell').map((c) => Array(w.ltype === 'align' ? 10 : 2).fill([...c.querySelectorAll('button')].pop())), ...all('.hv-ltog').map((b) => [b]), ...Object.values(rows).map((r) => r.slice(0, 2))];
      const read = () => all('.hv-lring, .hv-lhand, [aria-pressed]').map((e) => e.getAttribute('transform') + e.getAttribute('aria-pressed')).join(' ');
      const shut = read(), half = Math.ceil(tumblers.length / 2);
      for (const keys of tumblers.slice(0, half)) for (const b of keys) b.click();
      stands = () => read() !== shut;
      set = `${half} of ${tumblers.length} tumblers set`;
    } else if (state === 'lockout') {
      live({ st: 'out', tries: 3, until: 30 });
      stands = () => el.getAttribute('data-state') === 'out';
      set = 'seized after three wrong answers';
    } else if (state === 'hold') {
      const b = all('button').find((x) => x.getAttribute('data-a') === w.a);
      if (b) b.dispatchEvent(new PointerEvent('pointerdown', { button: 0, bubbles: true }));
      const hd = P.hold;
      if (hd) {
        // (its ring goes by the browser's clock: a hold so long that it stands still for the picture, half of it behind it)
        P.onResult({ pos: P.pos, rid: hd.rid, a: w.a, slot: hd.slot, ok: true, code: 'holding', text: 'Hold it...', need: 2e5 });
        hd.t0 -= 1e5;
        at = () => b;
        stands = () => { const r = b.querySelector('[data-prog]'); return !!r && Math.abs(+r.getAttribute('data-prog') - 0.5) < 0.05; };
      }
      set = `held for half of its ${w.hold} s`;
    }
    await frames(30);
    if (!stands()) return { why: `${w.w} did not come to it (${set})` };
    at().scrollIntoView({ block: 'center' });
    await frames(2);
    const r = at().getBoundingClientRect(), box = (P.scrollEl || P.el).getBoundingClientRect(), mid = r.top + r.height / 2;
    return mid >= box.top && mid <= box.top + box.height ? { set } : { why: `${w.w} is out of sight in the panel` };
  };
}

// ---------------------------------------------------------------------------------------------- the stand-in hive's failing woman (Python)
// failing_hold(HS, D, kind, seed, age): every place of a device of this kind held, the woman in the first bled to the vital
// floor's soft mark, as the game has her: the framework's own held-body steps (Devices._body) run her body, and the floor
// finds her - the device eased, ahold.ease the failing vital's key ("blood": the panels put it into words), her gauges
// what such a body shows. On a stand-in hive of its own: nothing of it touches the other panels. Returns (H, hive, dev),
// or None for a kind the floor never eases (a recovery kind, a stasis pod: its clock stands, one that holds nobody).
export const PY_FAILING = `
def failing_hold(HS, D, kind, seed, age):
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    dev = HS.device(H, hive, kind)
    women = []
    for s in range(int(dev.get("slots") or 0)):
        w = HS.woman(H, "f_%s_%d" % (kind, s), seed=seed + s, age=age + s % 12)
        HS.hold_in(H, hive, dev, w, s)
        women.append(w)
    if not women:
        return None
    w, k = women[0], D.KINDS[kind]
    ah = w.d["ahold"]
    w.body.blood = w.body.blood_max * (1.0 - D.FLOOR["blood"][1] - 0.01)
    for _ in range(12):
        H.s.tick_n += 5
        H.s.clock.t += 0.25
        H.devices._body(w, k, hive, dev, ah, H.devices._rt(w, H.now()), 0.25, H.now())
        if w.d.get("ahold") is not ah:
            return None
    return (H, hive, dev) if ah.get("ease") else None
`;
// tab_values(H, hive, dev, spec): the values of an open device panel (its hdev_open, pv 2) on each of its tabs, as the server
// sends them when the player turns to it: {tab: vals}; none for a v1 panel.
export const PY_TABS = `
def tab_values(H, hive, dev, spec):
    if spec.get("pv") != 2:
        return {}
    from sentient.hollow import panel as P
    return {t["id"]: P.spec(H, hive, dev, None, tab=t["id"], D=H.devices)["vals"] for t in spec.get("tabs") or ()}
`;
