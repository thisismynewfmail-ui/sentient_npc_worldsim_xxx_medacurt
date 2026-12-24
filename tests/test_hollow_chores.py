"""The Hollow at work, the factory's landmarks and the people's walk in the browser (plan WP-26: CLIENT 7, 8.4, 11.1 #11-#12,
11.3's chore checks; integration 2.4; audit 2 #5), run in Node.js on the browser's own modules (hollow/chores.js,
person.js, hollow/index.js, hollow/fx.js, audio.js, hollow/poses.js) with a stand-in for the page:

  * chores.js: the 17 styles of CLIENT 7.2, each with its cycle; integration 2.4's canonical jobs (ECONOMY 6.3's chores,
    N-10's actions, the v1 jobs, the logistics' collect, haul and sort) each with a style of CHORE_STYLES; a row's 'tend'
    (or no style, or junk) means the job's own style, an unknown job today's work; it imports nothing; chorePose makes
    no typed array and next to nothing on the heap a call (CLIENT 0.2 #3);
  * every style, for every caste (the Cantor tall and upright, the Drone squat and hunched): finite for 3 s at 30 fps;
    the reaching styles bring the hand (or its tool's tip) within 0.35 m of the service point - both hands for the
    two-handed ones, once a cycle for the cyclic ones (a lever's pull, a crank's turn, a stroke, a lift) - with the
    caste's hunch added after as person.js does; the legs together (no sideways swing, both legs alike) unless it walks;
    its prop in the right hand (a tool of the hive's on the grip, an item as setHeld has it; a lifted thing only from the
    grasp to the setting down); its chore published (this.chore: the style, the cycle advancing at its rate);
  * every service row of every registered kind (KIND.service): a style of CHORE_STYLES, a point, a prop; worked by the
    right caste in front of it, finite and reaching;
  * junk targets, styles and jobs never throw and stay finite; unknown jobs fall back - the hub's serviceTarget
    (index.js) takes the kind's row, else its service._, else the device's middle; a chore whose device no record knows
    (a gullet, a vault) works in front of its anchor cell's near face;
  * where a hand goes (decisions.md, Dec 19): a point no service row names is never reached for - a guiding job watches,
    the hub's fallback (the device's middle, no near face given) is watched, a point whose near face is given is worked
    at arm's length in front of it; every kind that holds someone, all round it: no hand nor tool tip within 0.3 m of
    her body, none over the device's footprint;
  * the called walk (audit 2 #5, CLIENT 4.6): shorter steps (x 0.7), the arms close to the sides and barely swinging,
    the head bowed, the lids at 0.6; standing called, no fidget; a walk without the call unchanged;
  * the long skirt (WP-19's measure, person.js's fix): on every seat of SEATS and standing, a long skirt's and a gown's
    lowest point never below her soles' plane (0.5 cm) nor the floor;
  * the landmarks (CLIENT 8.4, 11.1 #12): the Heart's beat and the Lung's breath of the nearest of several, at most two
    graphs beside the devices' nearest three, louder nearer, halved a deck boundary, silent when the Heart stops or the
    breath is held; walking away frees every node; dispose too;
  * the effects (11.1 #12): every hollow_* of CLIENT 8.2 and junk variants run without an error with and without a sound
    card (the full table, with the rings' light rule, is test_hollow_ufo_client.py's).

    python tests/test_hollow_chores.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


# integration 2.4's canonical tend.j names, ECONOMY 6.3's chores and the logistics' hands (WP-15)
JOBS = ["put", "turn", "service", "unjam", "read", "round", "take", "water", "refill", "breathe", "restart", "call", "collect", "carry", "launch",
        "spark", "cut", "tonic", "grow", "keep", "brine", "wake", "apply", "tools", "install", "meet", "free_capsule", "goods", "repair", "elute",
        "regrow", "crack", "skin", "inspect", "study", "crown", "scrape", "resin", "bowl", "crank", "answer", "haul", "sort"]
CASTES = ["cantor", "pilot", "seeker", "reaper", "keeper", "wright", "sentinel", "drone", "mask"]

RUN_JS = r"""
// the page: canvases that hold pixels (the skin and face painters write and read them back)
class Ctx2D { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} fillRect() {} drawImage() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Ctx2D(this)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
globalThis.window = { innerWidth: 1280, innerHeight: 720, addEventListener() {}, removeEventListener() {} };
globalThis.Image = class { constructor() { this.complete = true; this.width = 16; this.height = 16; } };
// counting typed arrays (from here on)
const TA = { n: 0 };
for (const name of ['Float32Array', 'Float64Array', 'Uint16Array', 'Uint32Array', 'Int32Array', 'Uint8Array']) {
  const Base = globalThis[name];
  globalThis[name] = class extends Base { constructor(...a) { super(...a); TA.n++; } };
}
const fs = await import('node:fs');
const v8 = await import('node:v8');
const IN = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const fails = [];
console.warn = (...a) => { fails.push(a.map((x) => String(x && x.stack || x)).join(' ')); };
console.error = console.warn;
let NOW = 1000;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
const timers = [];
globalThis.setTimeout = (fn, ms) => { const t = { fn, at: NOW + (ms || 0) / 1000, live: true }; timers.push(t); return t; };
globalThis.clearTimeout = (t) => { if (t) t.live = false; };
function tick(dt) { NOW += dt; for (const t of timers) if (t.live && t.at <= NOW) { t.live = false; t.fn(); } }
const THREE = await import('three');
const C = await import('./js/hollow/chores.js');
const P = await import('./js/person.js');
const PO = await import('./js/hollow/poses.js');
const { setReg } = await import('./js/reg.js');
setReg({ clothes: IN.clothes, items: {} });
const out = {};
const MS = out._ms = {};
const G = (name, fn) => { const t0 = Date.now(); try { out[name] = fn(); } catch (e) { out[name] = { err: String(e && e.stack || e).slice(0, 2000) }; } MS[name] = Date.now() - t0; };
const fin = (v) => typeof v === 'number' && Number.isFinite(v);
const man = { sex: 'm', age: 36, h: 1.82, w: 80, fat: 0.18, build: 0.3, skin: '#c99a76', eye: '#4a3020', hair: '#2a2018', hairstyle: { style: 'crew' },
  face: { shoulders: 0.3 }, outfit: {}, seed: 4711, form: 'classic' };
const alienApp = (caste, seed = 1234) => Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a',
  alien: { form: 'true', caste, rank: 2, hue: '#5dff8a', seed, variant: null } });
const TIP = { wand: 0.33, hook: 0.3, scraper: 0.25 };
const V = () => new THREE.Vector3();
// the model's world: its joints' places as drawn (its group at the origin, facing -z)
const jointsFinite = (m) => { m.group.updateMatrixWorld(true); const v = V(); for (const k in m.j) { m.j[k].getWorldPosition(v); if (![v.x, v.y, v.z].every(fin)) return false; } return true; };
const curFinite = (m) => Object.values(m.cur).every((v) => typeof v !== 'number' || fin(v)) && fin(m.headPitch) && fin(m.headYaw);
// the right hand's working end: its grip, or the tip of the long tool it holds (the tool runs down the grip's -y)
function handR(m, out) { const tl = m.chore && m.chore.style !== 'pour' && m.chore.style !== 'lift' && m.chore.style !== 'carry' ? (TIP[m.toolKey] || 0) : 0;
  return m.j.gripR.localToWorld(out.set(0, -tl / m.s, 0)); }
function handL(m, out) { return m.j.gripL.getWorldPosition(out); }

// ================================================================== A. chores.js alone
G('unit', () => {
  const R = {};
  R.styles = C.CHORE_STYLES.slice();
  R.reachIn = C.REACH_STYLES.every((s) => C.CHORE_STYLES.includes(s));
  R.cycles = C.CHORE_STYLES.every((s) => fin(C.CHORE_CYCLE[s]) && C.CHORE_CYCLE[s] >= 0) && Object.keys(C.CHORE_CYCLE).every((s) => C.CHORE_STYLES.includes(s));
  R.tools = C.CHORE_TOOLS.slice();
  R.jobs = {};
  for (const j of IN.jobs) R.jobs[j] = C.jobStyle(j);
  R.jobsOwn = C.CHORE_JOBS.filter((j) => !C.CHORE_STYLES.includes(C.jobStyle(j)));
  R.resolve = { row: C.resolveStyle('lever', 'cut'), tendRow: C.resolveStyle('tend', 'cut'), none: C.resolveStyle(null, 'collect'), junk: C.resolveStyle('nonsense', 'haul'),
    unknownJob: C.resolveStyle(null, 'zzz'), tendUnknown: C.resolveStyle('tend', 'zzz'), proto: C.resolveStyle(null, '__proto__'), objJob: C.resolveStyle(7, {}) };
  R.props = { cut: C.jobProp('cut'), inspect: C.jobProp('inspect'), haul: C.jobProp('haul'), crack: C.jobProp('crack'), nope: C.jobProp('nope') };
  return R;
});

// ================================================================== B. nothing made a call (CLIENT 0.2 #3)
G('alloc', () => {
  const m = new P.HumanModel(alienApp('wright'));
  const stand = { B: m.B, s: m.s, dims: m.dims, alien: m.alien, app: m.app, t: 3.3 };
  const p = {}, o = {}, T = { style: 'crank', fwd: 0.55, up: 1.0, side: 0.1, prop: null }, s = { anim: 'work', tend: { k: 'x', j: 'turn', at: [0, 0, 0] }, speed: 0 };
  const run = (n) => { for (let i = 0; i < n; i++) { stand.t += 1 / 30; p.chestX = 0.01; p.spineX = 0; C.chorePose(stand, p, s, T, 1 / 30, o); } };
  run(8000);                                          // (warm: the solver's state made, the code optimised)
  const ta0 = TA.n;
  const per = [];
  for (let r = 0; r < 8; r++) {
    const a = v8.getHeapSpaceStatistics().find((x) => x.space_name === 'new_space').space_used_size;
    run(200);
    const b = v8.getHeapSpaceStatistics().find((x) => x.space_name === 'new_space').space_used_size;
    if (b >= a) per.push((b - a) / 200);                // (a scavenge in between: that sample is skipped)
  }
  // every style once more, its first call made (the state on `out` is made once per unit, then kept)
  const ta1 = TA.n;
  for (const st of C.CHORE_STYLES) { T.style = st; run(40); }
  return { typed: TA.n - ta0, typedStyles: TA.n - ta1, perCall: per.length ? Math.min(...per) : -1, samples: per.length };
});

// ================================================================== C. every style, every caste
// the points the styles work (metres in the unit's frame: forward, up, to its right), as devices put them; reach_up's
// at what the caste can reach (its shoulder plus most of its arm: a hook adds its length)
const PTS = { tend: [0.55, 1.0, 0.0], valve: [0.5, 1.0, 0.05], lever: [0.5, 1.05, 0.15], thread: [0.45, 1.05, 0.0], low: [0.5, 0.18, 0.0], lift: [0.5, 0.85, 0.0],
  carry: [0.5, 1.0, 0.0], tap: [0.5, 1.3, 0.1], probe: [0.8, 1.2, 0.1], crank: [0.55, 1.0, 0.2], scrape: [0.5, 1.4, 0.0], pour: [0.5, 1.0, 0.0], brace: [0.45, 1.2, 0.0],
  guide: [0.5, 1.0, 0.25], read: [0.6, 1.4, 0.0], watch: [1.5, 1.2, 0.5] };
const TWO = ['tend', 'valve', 'thread', 'reach_up', 'low', 'lift', 'pour', 'brace', 'read'];
const CYCLIC = ['lever', 'crank', 'scrape', 'lift'];
G('styles', () => {
  const R = { rows: [], bad: [] };
  for (const caste of IN.castes) {
    for (const style of C.CHORE_STYLES) {
      for (const variant of style === 'reach_up' ? ['hand', 'hook'] : ['own']) {
        const m = new P.HumanModel(alienApp(caste));
        const B = m.B, S = m.s;
        const shoulder = (B.legLen + B.torsoH - 1.5) * S, arm = (B.upperArm + B.lowerArm - 2.8) * S;
        let pt = PTS[style];
        if (style === 'reach_up') pt = [0.35, shoulder + (variant === 'hook' ? 0.75 * arm + 0.22 : 0.75 * arm), 0.05];
        const T = { style, fwd: pt[0], up: pt[1], side: pt[2], prop: variant === 'hook' ? 'hook' : null, row: true };     // (a service row's point)
        const s = { anim: 'work', tend: { k: 'x', j: null, at: [0, 0, 0] }, tendT: T, yaw: 0, speed: 0 };
        const tgt = new THREE.Vector3(pt[2], pt[1], -pt[0]);
        const hr = V(), hl = V();
        let finite = true, worstR = 0, worstL = 0, bestR = 9, bestL = 9, legs = 0, hipZ = 0, kSeen = [], nSeen = new Set(), propSeen = new Set(), heldSeen = new Set();
        const cyc = C.CHORE_CYCLE[style] || 0;
        const cycBest = [];                          // the nearest the hand came in each whole cycle (the cyclic styles)
        let cycleN = -1, cb = 9, whole = false;      // (a cycle counted only from its start to its end: none partial)
        for (let i = 0; i < (CYCLIC.includes(style) ? 45 + 270 : 90 + 60); i++) {
          m.update(1 / 30, s, { worldPos: V(), dist: 4 });
          if (!curFinite(m)) finite = false;
          if (i < 45) continue;                        // (the first 1.5 s: settling from standing)
          if (i % 5 === 0 && !jointsFinite(m)) finite = false;
          m.group.updateMatrixWorld(true);
          handR(m, hr); handL(m, hl);
          const dR = hr.distanceTo(tgt), dL = hl.distanceTo(tgt);
          worstR = Math.max(worstR, dR); worstL = Math.max(worstL, dL); bestR = Math.min(bestR, dR); bestL = Math.min(bestL, dL);
          const c = m.cur;
          legs = Math.max(legs, Math.abs(c.hipLX - c.hipRX), Math.abs(c.knL - c.knR), Math.abs((c.anL || 0) - (c.anR || 0)));
          hipZ = Math.max(hipZ, Math.abs(c.hipLZ || 0), Math.abs(c.hipRZ || 0));
          if (m.chore) { kSeen.push(m.chore.k); nSeen.add(m.chore.n);
            if (m.chore.n !== cycleN) { if (cycleN >= 0 && whole) cycBest.push(cb); whole = cycleN >= 0; cycleN = m.chore.n; cb = 9; }
            cb = Math.min(cb, dR); }
          propSeen.add(m.toolKey || '-'); heldSeen.add(m.heldKey || '-');
        }
        const reach = C.REACH_STYLES.includes(style);
        const row = { caste, style, variant, finite, worstR: +worstR.toFixed(3), worstL: +worstL.toFixed(3), bestR: +bestR.toFixed(3), bestL: +bestL.toFixed(3),
          legs: +legs.toFixed(3), hipZ: +hipZ.toFixed(3), chore: m.chore ? m.chore.style : null, props: [...propSeen], held: [...heldSeen], cycBest: cycBest.map((x) => +x.toFixed(3)),
          cyc, nCycles: nSeen.size, kOk: kSeen.every((k) => k >= 0 && k < 1), reach, two: TWO.includes(style), cyclic: CYCLIC.includes(style), H: +m.dims.H.toFixed(2) };
        R.rows.push(row);
        m.dispose();
      }
    }
  }
  // the chore's cycle at its rate: k advances 1 / cycle a second (the device's reaction keeps time with it)
  {
    const m = new P.HumanModel(alienApp('wright'));
    const s = { anim: 'work', tend: { k: 'x', j: 'unjam', at: [0, 0, 0] }, tendT: { style: null, fwd: 0.5, up: 1.0, side: 0, prop: null, row: true }, yaw: 0 };
    m.update(1 / 30, s, { worldPos: V() });
    const k0 = m.chore.k + m.chore.n, t0 = m.t;
    for (let i = 0; i < 75; i++) m.update(1 / 30, s, { worldPos: V() });
    R.rate = { style: m.chore.style, cycles: +(m.chore.k + m.chore.n - k0).toFixed(4), want: +((m.t - t0) / C.CHORE_CYCLE.lever).toFixed(4) };
    // not at work: no chore published, nothing of it in the hand
    m.update(1 / 30, { anim: 'idle', yaw: 0 }, { worldPos: V() });
    R.after = { chore: m.chore, tool: m.toolKey, held: m.heldKey };
    m.dispose();
  }
  // on the move (a crate carried): the gait's legs, the hands still before the chest
  {
    const m = new P.HumanModel(alienApp('drone'));
    const s = { anim: 'work', speed: 1.2, tend: { k: 'gullet', j: 'haul', at: [0, 0, 0] }, tendT: { style: null, fwd: 0.6, up: 0.9, side: 0, prop: null }, yaw: 0 };
    let swing = 0;
    for (let i = 0; i < 90; i++) { m.update(1 / 30, s, { worldPos: V() }); if (i > 30) swing = Math.max(swing, Math.abs(m.cur.hipLX - m.cur.hipRX)); }
    R.walk = { style: m.chore && m.chore.style, swing: +swing.toFixed(3), tool: m.toolKey };
    m.dispose();
  }
  return R;
});

// ================================================================== C2. the props: a tool on the grip, an item as held; the tool's geometry shared
G('props', () => {
  const R = {};
  const m = new P.HumanModel(alienApp('wright'));
  const s = (st, prop, j = null) => ({ anim: 'work', tend: { k: 'x', j, at: [0, 0, 0] }, tendT: { style: st, fwd: 0.5, up: 1.1, side: 0, prop }, yaw: 0 });
  const run = (st, n = 30) => { for (let i = 0; i < n; i++) m.update(1 / 30, st, { worldPos: V() }); };
  run(s('probe', null)); R.probe = { tool: m.toolKey, mesh: !!m.j.gripR.getObjectByName('tool_wand'), held: m.heldKey };
  const geo = m.toolMesh.children[0].geometry; let freed = 0; geo.addEventListener('dispose', () => freed++);
  run(s('reach_up', 'hook')); R.hook = { tool: m.toolKey, wandGone: !m.j.gripR.getObjectByName('tool_wand'), mesh: !!m.j.gripR.getObjectByName('tool_hook') };
  run(s('tap', 'design_slate')); R.item = { tool: m.toolKey, held: m.heldKey };
  run(s(null, null, 'haul')); R.haul = { tool: m.toolKey, style: m.chore.style };
  run(s('scrape', null)); R.scrape = { tool: m.toolKey };
  run(s('pour', null)); R.pour = { tool: m.toolKey };
  // a lift: the thing in the hands only from the grasp to the setting down (put in the hand once, shown in place)
  const shown = new Set(), hidden = new Set();
  for (let i = 0; i < 200; i++) {
    m.update(1 / 30, s('lift', 'haem_flask'), { worldPos: V() });
    (m.heldKey === 'haem_flask' && m.heldMesh && m.heldMesh.visible ? shown : hidden).add(Math.round(m.chore.k * 20) / 20);
  }
  R.lift = { shownAt: [...shown].sort((a, b) => a - b), hiddenAt: [...hidden].sort((a, b) => a - b) };
  // what the snapshot holds shows when the chore names no prop; nothing while held in a device
  run({ anim: 'work', held: 'bread', tend: { k: 'x', j: 'zzz', at: [0, 0, 0] }, tendT: { style: null, fwd: 0.5, up: 1, side: 0, prop: null }, yaw: 0 });
  R.snapHeld = { held: m.heldKey, tool: m.toolKey };
  m.dispose();
  R.sharedKept = freed === 0 && geo.userData.shared === true;
  // nothing made a frame by the props (CLIENT 0.2 #3; the verifier's P2): 20 s of steady lifting - a row's item, a crate of
  // goods - and a held wand make no Object3D, material or geometry (three's own id counters, read before and after); the
  // crate's light eases in and out (<= 0.2 a frame) while it comes and goes; a model disposed frees every tool it made
  // (the ones put down too) and an item let go frees its material
  const ids = () => [new THREE.Object3D().id, new THREE.Material().id, new THREE.BufferGeometry().id];
  R.steady = {};
  for (const [name, T, job] of [['item', { style: 'lift', fwd: 0.5, up: 0.9, side: 0, prop: 'haem_flask', row: true }, 'collect'],
    ['crate', { style: null, fwd: 0.5, up: 0.9, side: 0, prop: null, row: true }, 'goods'], ['wand', { style: null, fwd: 0.6, up: 1.1, side: 0, prop: null, row: true }, 'inspect']]) {
    const mm = new P.HumanModel(alienApp('drone'));
    const st = { anim: 'work', tend: { k: 'x', j: job, at: [0, 0, 0] }, tendT: T, yaw: 0, speed: 0 };
    for (let i = 0; i < 120; i++) mm.update(1 / 30, st, { worldPos: V() });
    const a = ids();
    let step = 0, prev = null, top = 0, low = 1, comes = 0, was = null;
    for (let i = 0; i < 600; i++) {
      mm.update(1 / 30, st, { worldPos: V() });
      const g = mm.toolMesh && mm.toolMesh.userData.glow;
      if (g) { const op = g.visible && mm.toolMesh.visible ? g.material.opacity : 0; if (prev !== null) step = Math.max(step, Math.abs(op - prev)); prev = op; top = Math.max(top, op); low = Math.min(low, op); }
      const on = !!((mm.heldMesh && mm.heldMesh.visible) || (mm.toolMesh && mm.toolMesh.visible));
      if (was !== null && on && !was) comes++;
      was = on;
    }
    const b = ids();
    const mats = [];
    for (const k in (mm._tools || {})) mm._tools[k].traverse((o) => { if (o.material) mats.push(o.material); });
    if (mm.heldMesh) mm.heldMesh.traverse((o) => { if (o.material) mats.push(o.material); });
    const uniq = [...new Set(mats)], gone = new Set();
    for (const mt of uniq) mt.addEventListener('dispose', () => gone.add(mt));
    mm.dispose();
    R.steady[name] = { obj: b[0] - a[0] - 1, mat: b[1] - a[1] - 1, geo: b[2] - a[2] - 1, step: +step.toFixed(3), top: +top.toFixed(2), low: +low.toFixed(2), comes,
      prop: T.prop || C.jobProp(job), mats: uniq.length, freed: gone.size };
  }
  // a unit going from chore to chore (a wand, a scraper, a crate, a wand again ...): each tool made the first time only
  {
    const mm = new P.HumanModel(alienApp('wright'));
    const st = (j) => ({ anim: 'work', tend: { k: 'x', j, at: [0, 0, 0] }, tendT: { style: null, fwd: 0.6, up: 1.1, side: 0, prop: null, row: true }, yaw: 0, speed: 0 });
    const round = () => { for (const j of ['inspect', 'crack', 'goods', 'cut']) for (let i = 0; i < 20; i++) mm.update(1 / 30, st(j), { worldPos: V() }); };
    round();
    const a = ids();
    for (let r = 0; r < 4; r++) round();
    const b = ids();
    R.rounds = { obj: b[0] - a[0] - 1, mat: b[1] - a[1] - 1, geo: b[2] - a[2] - 1, tools: Object.keys(mm._tools || {}).sort() };
    mm.dispose();
  }
  return R;
});

// ================================================================== D. junk never throws, stays finite
G('junk', () => {
  const R = { thrown: [], nonfinite: [] };
  const Ts = [null, undefined, 7, 'x', {}, { style: 'valve' }, { style: 'nope', fwd: NaN, up: Infinity, side: -Infinity }, { style: 'lift', fwd: 1e9, up: -1e9, side: 1e9, prop: 7 },
    { style: '__proto__', fwd: '0.5', up: '1', side: null, prop: {} }, { style: 'reach_up', fwd: 0, up: 0, side: 0 }, { style: 'low', fwd: -3, up: 5, side: 0.2, prop: 'hook' },
    { style: ['tap'], fwd: 0.5, up: 1, side: 0, prop: 'wand' }];
  const tends = [null, 7, { k: 3, j: 7, at: 'x' }, { k: 'x', j: '__proto__', at: [NaN, 0, 0] }, { j: 'haul', at: [1e12, 1e12, 1e12] }, { j: 'cut' }];
  for (const caste of ['wright', 'drone', 'cantor']) {
    const m = new P.HumanModel(alienApp(caste));
    for (const T of Ts) for (const td of tends) {
      try {
        for (let i = 0; i < 6; i++) m.update(1 / 30, { anim: 'work', tend: td, tendT: T, yaw: i * 0.7, speed: i === 3 ? 2 : 0 }, { worldPos: V() });
        if (!curFinite(m) || !jointsFinite(m)) R.nonfinite.push([caste, JSON.stringify(T), JSON.stringify(td)]);
      } catch (e) { R.thrown.push([caste, String(T && T.style), String(e).slice(0, 200)]); }
    }
    // chorePose called alone with junk models and states
    for (const mm of [null, {}, { B: null }, { B: m.B, s: NaN, dims: null, alien: 'x', app: null, t: NaN }]) {
      try { C.chorePose(mm, {}, null, null, NaN, {}); C.chorePose(mm, null, {}, {}, 0, null); } catch (e) { R.thrown.push(['chorePose', String(e).slice(0, 200)]); }
    }
    m.dispose();
  }
  return R;
});

// ================================================================== E. the registered kinds' service tables
const DV = await import('./js/hollow/devices.js');
G('kinds', () => {
  const R = { kinds: 0, rows: 0, bad: [], reach: [] };
  const list = typeof DV.DEVICE_KINDS === 'object' && DV.DEVICE_KINDS ? (Array.isArray(DV.DEVICE_KINDS) ? DV.DEVICE_KINDS : Object.keys(DV.DEVICE_KINDS)) : [];
  for (const k of list) {
    const K = DV.kindDef ? DV.kindDef(k) : null;
    if (!K || !K.service || typeof K.service !== 'object') continue;
    R.kinds++;
    for (const j of Object.keys(K.service)) {
      const row = K.service[j];
      R.rows++;
      const okRow = Array.isArray(row) && (typeof row[0] === 'string') && Array.isArray(row[1]) && row[1].length >= 3 && row[1].every(fin) && (row[2] === undefined || row[2] === null || typeof row[2] === 'string');
      if (!okRow || !C.CHORE_STYLES.includes(row[0])) { R.bad.push([k, j, JSON.stringify(row)]); continue; }
      // worked in front of it by a Wright (the row's point 0.45 m ahead of its feet, at the row's height)
      const m = new P.HumanModel(alienApp('wright'));
      const T = { style: row[0], fwd: 0.45, up: row[1][1], side: 0, prop: row[2] || null, row: true };
      const s = { anim: 'work', tend: { k, j, at: [0, 0, 0] }, tendT: T, yaw: 0 };
      const tgt = new THREE.Vector3(0, row[1][1], -0.45), hr = V();
      let best = 9, ok = true;
      for (let i = 0; i < 120; i++) { m.update(1 / 30, s, { worldPos: V() }); if (!curFinite(m)) ok = false; if (i > 45) { m.group.updateMatrixWorld(true); best = Math.min(best, handR(m, hr).distanceTo(tgt)); } }
      R.reach.push([k, j, row[0], +best.toFixed(3), ok]);
      m.dispose();
    }
  }
  return R;
});

// ================================================================== F. unknown jobs fall back (the hub's serviceTarget, index.js)
const HUB = await import('./js/hollow/index.js');
G('fallback', () => {
  const R = {};
  const devs = new Map();
  const dev = { key: '10,60,10', kind: 'zz_kind', pos: [10, 60, 10], f: 0, mid: new THREE.Vector3(10.5, 61.2, 10.5) };
  devs.set(dev.key, dev);
  const defs = { zz_kind: { service: { pull: ['lever', [0.3, 1.1, -0.6]], _: ['tap', [0, 1.3, -0.5], 'design_slate'] } }, zz_bare: { service: { pull: ['lever', [0, 1, 0]] } } };
  const hub = Object.create(HUB.Hollow.prototype);
  Object.assign(hub, { game: {}, _errs: new Set(), devices: { devs, devAt: (x, y, z) => devs.get(x + ',' + y + ',' + z) || null }, _sv: new THREE.Vector3() });
  hub.kindDef = (k) => defs[k] || null;
  const e = { pos: [10.5, 60, 11.6], obj: { rotation: { y: 0 } } };
  // the frame a row's point is in: the model's own - where the layout puts it, dev.ox/oy/oz: a row of places drawn about
  // its middle, 7 m off its anchor -, or with 'a' the anchor cell's; the table the device's own layout gives (layoutOf)
  // before its kind's; a device record without a frame (older) the anchor's. In the world, from the unit's own frame back
  const at8 = { key: '30,60,10', kind: 'zz_row', pos: [30, 60, 10], f: 1, ox: 30.5, oy: 60, oz: 17.5, mid: new THREE.Vector3(30.5, 61, 17.5), service: null };
  defs.zz_row = { service: { pull: ['lever', [1, 1.2, -0.5]], dust: ['scrape', [1, 1.2, -0.5], null, 'a'] } };
  at8.K = defs.zz_row; devs.set(at8.key, at8);
  const world = (j, yaw = 0) => {
    const u = { pos: [31.5, 60, 16], obj: { rotation: { y: yaw } } }, r = hub.serviceTarget({ k: 'zz_row', j, at: at8.pos }, u, {});
    if (!r) return null;
    const s = Math.sin(yaw), c = Math.cos(yaw);
    return [u.pos[0] + r.side * c - r.fwd * s, u.pos[1] + r.up, u.pos[2] - r.side * s - r.fwd * c].map((x) => +x.toFixed(3)).concat([r.style, r.row]);
  };
  R.frame = { model: world('pull'), turned: world('pull', 2.2), anchor: world('dust') };
  at8.service = { pull: ['tap', [0, 5, 0]] };
  R.frame.layout = world('pull');
  at8.service = null; delete at8.ox;
  R.frame.old = world('pull');
  const st = (j, k = 'zz_kind') => { const o = {}; const r = hub.serviceTarget({ k, j, at: dev.pos }, e, o); return r ? { style: r.style, prop: r.prop, fwd: +r.fwd.toFixed(3), up: +r.up.toFixed(3), side: +r.side.toFixed(3) } : null; };
  R.row = st('pull'); R.unknown = st('zzz'); R.proto = st('__proto__');
  dev.kind = 'zz_bare'; R.noDefault = st('zzz', 'zz_bare');
  R.noDevice = (() => { const o = {}; return hub.serviceTarget({ k: 'zz_kind', j: 'pull', at: [99, 60, 99] }, e, o); })();
  // the styles person.js then works: the row's, the default's, the job's own for a row that names none, today's work
  R.resolved = { row: C.resolveStyle(R.row && R.row.style, 'pull'), unknown: C.resolveStyle(R.unknown && R.unknown.style, 'zzz'),
    noDefault: C.resolveStyle(R.noDefault && R.noDefault.style, 'zzz'), noDefaultJob: C.resolveStyle(R.noDefault && R.noDefault.style, 'collect') };
  // a chore no device answers for (a gullet, a vault: s.tend alone): worked in front of the near face of its anchor cell
  // (FACE_GAP before it), never inside it (the cell may be a device's with a woman held in it) - at the unit's own
  // working height
  const m = new P.HumanModel(alienApp('drone'));
  const wp = new THREE.Vector3(4.5, 60, 5.4);
  const at = [4, 60, 4];                                   // (the anchor cell's middle 0.9 m ahead of its feet, 0.5 m up - a gullet's mouth)
  const s = { anim: 'work', tend: { k: 'gullet', j: 'sort', at }, yaw: 0 };
  const Hd = m.dims.H, face = 0.9 - C.NEAR_FACE, wu = Math.min(Math.max(0.5, 0.45 * Hd), 0.75 * Hd);
  let best = 9, deep = 0; const hr = V(), hl = V(), tgt = new THREE.Vector3(0, wu, -(face - C.FACE_GAP));
  for (let i = 0; i < 150; i++) {
    m.update(1 / 30, s, { worldPos: wp });
    if (i > 45) { m.group.updateMatrixWorld(true); handR(m, hr); handL(m, hl); best = Math.min(best, hr.distanceTo(tgt)); deep = Math.max(deep, -hr.z, -hl.z); }
  }
  R.anchor = { style: m.chore && m.chore.style, named: m.chore && m.chore.named, best: +best.toFixed(3), deep: +deep.toFixed(3), face: +face.toFixed(3), finite: curFinite(m),
    T: (() => { const t = m._tendTarget(s, { worldPos: wp }); return t ? { row: t.row, face: t.face } : null; })() };
  // which points a row named: the hub's mark (row), else a style of its own or a prop - never the hub's fallback ('tend', no
  // prop); a point no row names worked only in front of a near face the target gives (T.face), else watched
  const nm = (T, j = 'restart') => { const o = {}; C.chorePose({ B: m.B, s: m.s, dims: m.dims, alien: m.alien, app: m.app, t: 1 }, {}, { tend: { k: 'x', j, at: [0, 0, 0] } }, T, 1 / 30, o); return [o.named, o.style]; };
  R.named = { fallback: nm({ style: 'tend', fwd: 0.9, up: 1.2, side: 0, prop: null }), marked: nm({ style: 'tend', fwd: 0.9, up: 1.2, side: 0, prop: null, row: true }),
    ownStyle: nm({ style: 'lever', fwd: 0.6, up: 1.1, side: 0, prop: null }), prop: nm({ style: 'tend', fwd: 0.6, up: 1.1, side: 0, prop: 'canister' }),
    unmarked: nm({ style: 'lever', fwd: 0.9, up: 1.1, side: 0, prop: 'wand', row: false }), guide: nm({ style: 'tend', fwd: 0.9, up: 1.2, side: 0, prop: null }, 'put'),
    guideRow: nm({ style: 'guide', fwd: 0.5, up: 1.2, side: 0.2, prop: null }, 'put'), tooNear: nm({ style: 'tend', fwd: 0.6, up: 1.2, side: 0, prop: null, face: 0.5 }),
    behind: nm({ style: 'tend', fwd: 0.12, up: 1.2, side: 1.2, prop: null, face: 0.5 }), junk: nm(null), junkObj: nm({ fwd: 'x' }),
    face: nm({ style: 'tend', fwd: 0.9, up: 1.2, side: 0, prop: null, face: 0.3 }), faceUnmarked: nm({ style: 'lever', fwd: 0.9, up: 1.1, side: 0, prop: 'wand', row: false, face: 0.3 }),
    faceJunk: nm({ style: 'tend', fwd: 0.9, up: 1.2, side: 0, prop: null, face: 'x' }), faceNeg: nm({ style: 'tend', fwd: 0.9, up: 1.2, side: 0, prop: null, face: -0.3 }),
    guideFace: nm({ style: 'tend', fwd: 0.9, up: 1.2, side: 0, prop: null, face: 0.3 }, 'put') };
  // without a tend at all: today's generic work, no chore
  const m2 = new P.HumanModel(alienApp('wright'));
  for (let i = 0; i < 20; i++) m2.update(1 / 30, { anim: 'work', yaw: 0 }, { worldPos: V() });
  R.plain = { chore: m2.chore, hipLX: +m2.cur.hipLX.toFixed(3), hipRX: +m2.cur.hipRX.toFixed(3) };
  m.dispose(); m2.dispose();
  return R;
});

// ================================================================== G. the called walk (audit 2 #5)
G('called', () => {
  const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: { hips: 0.4 }, outfit: {}, seed: 909, form: 'slim' };
  const walk = (called, speed = 0.8, secs = 4) => {
    const m = new P.HumanModel(woman);
    let opens = [];
    const fu = m.face.update.bind(m.face);
    m.face.update = (o) => { opens.push(o.open); return fu(o); };
    let swing = 0, shZ = 0, ph0 = 0, ph1 = 0, el = 0;
    for (let i = 0; i < secs * 30; i++) {
      if (i === 60) ph0 = m.phase;
      m.update(1 / 30, { anim: speed > 0 ? 'walk' : 'idle', speed, called: called ? 1 : 0, yaw: 0 }, { worldPos: V(), dist: 4 });
      if (i >= 60) { swing = Math.max(swing, Math.abs(m.cur.hipLX - m.cur.hipRX)); shZ = Math.max(shZ, Math.abs(m.cur.shLZ), Math.abs(m.cur.shRZ)); el = Math.max(el, m.cur.elL, m.cur.elR); }
    }
    ph1 = m.phase;
    const lids = Math.max(...opens.slice(-20));
    const r = { swing: +swing.toFixed(3), shZ: +shZ.toFixed(3), el: +el.toFixed(3), cadence: +((ph1 - ph0) / (secs * 30 - 60) * 30).toFixed(3), pitch: +m.headPitch.toFixed(3), lids: +lids.toFixed(3),
      finite: curFinite(m) };
    m.dispose();
    return r;
  };
  const R = { plain: walk(false), called: walk(true), stillPlain: walk(false, 0), stillCalled: walk(true, 0) };
  // standing called: no fidget (her pose holds still: the joints' targets settle)
  const m = new P.HumanModel(woman);
  let drift = 0;
  for (let i = 0; i < 600; i++) {
    m.update(1 / 30, { anim: 'idle', called: 1, yaw: 0 }, { worldPos: V() });
    if (i > 120) drift = Math.max(drift, Math.abs(m.cur.shRX - 0.03), Math.abs(m.cur.elR - 0.3) > 0.4 ? 1 : 0);
  }
  R.stillDrift = +drift.toFixed(3);
  m.dispose();
  return R;
});

// ================================================================== H. the long skirt on every seat
G('skirt', () => {
  const outfit = (bottom, top) => ({ outer_bottom: bottom ? { k: 'cloth:' + bottom, col: '#5a3a6a', col2: '#2a2a3a', pat: 'solid', n: 1, q: 2, slot: 'outer_bottom', seed: 77 } : undefined,
    outer_top: { k: 'cloth:' + (top || 'frilly_blouse'), col: '#d8d0c0', col2: '#2a2a3a', pat: 'solid', n: 1, q: 2, slot: 'outer_top', seed: 78 },
    feet_outer: { k: 'cloth:ankle_boots', col: '#2a2420', n: 1, q: 2, slot: 'feet_outer', seed: 79 } });
  const woman = (h, bottom, top) => ({ sex: 'f', age: 30, h, w: 60, fat: 0.22, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bob' }, face: {}, outfit: outfit(bottom, top), seed: 515, form: 'slim' });
  const seats = Object.keys(PO.SEATS).filter((k) => !PO.SEATS[k].lying);
  let SEAT_H = 0.46;
  PO.registerPose('zz_wp26_seat', { pose(p, o, X) { PO.seatLow(p, X.B, o, X.px, SEAT_H); PO.arms(p, 0.1, 0.3); o.look = false; } });
  const lowest = (m) => { m.group.updateMatrixWorld(true); let lo = Infinity; const v = V();
    for (const sk of m.skirts) { const a = sk.geo.attributes.position; for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(sk.mesh.matrixWorld); lo = Math.min(lo, v.y); } }
    return m.skirts.length ? lo : null; };
  const R = { rows: [], seats };
  for (const [bottom, top] of [['long_skirt', null], ['elder_skirt', null], [null, 'gown'], [null, 'robe'], ['mini_skirt', null]]) {
    for (const h of [1.5, 1.67, 1.85]) {
      for (const where of seats.concat(['stand', 'walk'])) {
        const m = new P.HumanModel(woman(h, bottom, top));
        const hold = seats.includes(where) ? { k: 'zz_wp26_seat', m: 'endure', sg: 0, sa: 0, ey: 1 } : null;
        if (hold) SEAT_H = PO.SEATS[where].h;
        for (let i = 0; i < 60; i++) {
          m.update(1 / 30, hold ? { anim: 'idle', pose: 'hold', hold } : { anim: where === 'walk' ? 'walk' : 'idle', speed: where === 'walk' ? 1.4 : 0 }, { worldPos: V() });
          if (hold) m.holdPlace(hold, 1 / 30);
        }
        const lo = lowest(m);
        const v = V(), ank = Math.min(m.j.ankleL.getWorldPosition(v).y, m.j.ankleR.getWorldPosition(v).y);
        R.rows.push({ cloth: bottom || top, h, where, skirts: m.skirts.length, lo: lo === null ? null : +lo.toFixed(4), ank: +ank.toFixed(4) });
        m.dispose();
      }
    }
  }
  // on her side in the Hush Cradle (holdGroup turns the whole of her, rz 1.45): no floor in her hips' frame - the cloth hangs
  // as it does, never carried out along a sideways "floor" past the bed's edges (the verifier's P3: a gown flared to 0.58 m
  // behind her and 0.68 m before her; the bed's back edge is 0.40 m)
  R.cradle = [];
  for (const [bottom, top] of [['long_skirt', null], [null, 'gown']]) for (const h of [1.5, 1.67, 1.85]) for (const md of ['endure', 'limp', 'panic', 'sleep']) {
    if (!PO.MODES[md]) continue;
    const m = new P.HumanModel(woman(h, bottom, top));
    const hold = { k: 'cradle', m: md, sg: 0, sa: 0, ey: 1 };
    for (let i = 0; i < 45; i++) { m.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, { worldPos: V() }); m.holdPlace(hold, 1 / 30); }
    m.group.updateMatrixWorld(true);
    let zf = Infinity, zb = -Infinity; const v = V();
    for (const sk of m.skirts) { const a = sk.geo.attributes.position; for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(sk.mesh.matrixWorld); zf = Math.min(zf, v.z); zb = Math.max(zb, v.z); } }
    let kf = Infinity;                                       // (how far her own legs reach before her, the shoes with them)
    for (const J of ['hipL', 'hipR', 'kneeL', 'kneeR']) m.j[J].traverse((o) => {
      const a = o.isMesh && o.geometry.attributes.position;
      if (a && !m.skirts.some((sk) => sk.mesh === o)) for (let i = 0; i < a.count; i++) kf = Math.min(kf, v.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld).z);
    });
    R.cradle.push({ cloth: bottom || top, h, md, skirts: m.skirts.length, zf: +zf.toFixed(3), zb: +zb.toFixed(3), kf: +kf.toFixed(3) });
    m.dispose();
  }
  return R;
});

// ================================================================== I. the landmarks (CLIENT 8.4, 11.1 #12)
function fakeCard() {
  const made = { nodes: 0, connected: 0, disconnected: 0, live: new Set() };
  const bad = (v) => { if (!Number.isFinite(v)) throw new TypeError('non-finite audio value'); };
  const param = (v = 0) => ({ _v: v, get value() { return this._v; }, set value(x) { bad(x); this._v = x; },
    setValueAtTime(x, t) { bad(x); bad(t); return this; }, linearRampToValueAtTime(x, t) { bad(x); bad(t); return this; },
    exponentialRampToValueAtTime(x, t) { bad(x); bad(t); if (x <= 0) throw new RangeError('exponential ramp to ' + x); return this; },
    setTargetAtTime(x, t, c) { bad(x); bad(t); bad(c); this._v = x; return this; }, cancelScheduledValues() { return this; } });
  const node = (extra) => { made.nodes++; const n = Object.assign({ connect() { made.connected++; made.live.add(n); }, disconnect() { made.disconnected++; made.live.delete(n); } }, extra); return n; };
  return { currentTime: 0, sampleRate: 44100, state: 'running', made,
    createGain: () => node({ gain: param(1) }),
    createOscillator: () => node({ type: 'sine', frequency: param(440), detune: param(0), start(t = 0) { bad(t); }, stop(t = 0) { bad(t); } }),
    createBiquadFilter: () => node({ type: 'lowpass', frequency: param(350), Q: param(1), gain: param(0) }),
    createBufferSource: () => node({ buffer: null, loop: false, playbackRate: param(1), start(t = 0, o = 0) { bad(t); bad(o); }, stop(t = 0) { bad(t); } }),
    createBuffer: (c, n, r) => ({ getChannelData: () => new Float32Array(n) }), resume() {} };
}
const { Audio } = await import('./js/audio.js');
const { HollowFx } = await import('./js/hollow/fx.js');
G('landmarks', () => {
  const au = new Audio({});
  au.ctx = fakeCard(); au.master = au.ctx.createGain(); au.noise = au.ctx.createBuffer(1, 10, 44100);
  const beats = [], breaths = [];
  const beat0 = au.hollowBeat.bind(au), breath0 = au.hollowBreath.bind(au);
  au.hollowBeat = (g, k) => { beats.push([NOW, g, k]); return beat0(g, k); };
  au.hollowBreath = (g) => { const h = breath0(g); if (h) { breaths.push(h); const set = h.set, stop = h.stop; h.lastG = 0; h._stopped = false;
    h.set = (gg, ph) => { h.lastG = gg; return set(gg, ph); }; h.stop = () => { h._stopped = true; return stop(); }; } return h; };
  const breathNodesLive = () => breaths.reduce((n, h) => n + h.nodes.filter((x) => au.ctx.made.live.has(x)).length, 0);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(70, 1.6, 0.05, 1200);
  const devs = new Map();
  const rec = (key, kind, pos, st) => { const d = { key, kind, pos, st, pw: 1, v: 1, vis: null, mid: new THREE.Vector3(pos[0] + 0.5, pos[1] + 0.5, pos[2] + 0.5) }; devs.set(key, d); return d; };
  // three Hearts and two Lungs of different hives at different distances, and other kinds about (never landmarks)
  const H1 = rec('h1', 'inmost', [30, 40, 0], { bpm: 72, fl: 0.5 }), H2 = rec('h2', 'inmost', [0, 40, 60], { bpm: 120 }), H3 = rec('h3', 'inmost', [150, 40, 0], { bpm: 50 });
  const L1 = rec('l1', 'lung', [0, 40, 20], { ph: 0.2, per: 8 }), L2 = rec('l2', 'lung', [-90, 40, 0], { ph: 0.6, per: 10 });
  rec('o1', 'frame', [2, 40, 2], {}); rec('o2', 'carillon', [3, 40, 3], { call: 1 });
  const hub = { devices: { devs } };
  const g = { scene, camera, audio: au, admin: null, env: { daylight: 1 } };
  const F = new HollowFx(g, hub);
  const R = {};
  const step = (secs, fn) => { for (let i = 0; i < secs * 60; i++) { tick(1 / 60); au.ctx.currentTime += 1 / 60; if (fn) fn(i); camera.updateMatrixWorld(); F.update(1 / 60, camera); } };
  camera.position.set(0, 40.5, 0);
  step(10);
  const near = beats.filter((b) => b[0] > NOW - 9);
  R.near = { beats: near.length, gain: near.length ? +near[near.length - 1][1].toFixed(4) : 0, graphs: breaths.length, breathG: breaths.length ? +breaths[0].lastG.toFixed(4) : 0,
    heart: F.lm.heart && F.lm.heart.key, lung: F.lm.lung && F.lm.lung.key };
  // two deck boundaries between: halved twice
  hub.deckSteps = () => 2;
  const b0 = beats.length;
  step(4);
  R.decks = { gain: beats.length > b0 ? +beats[beats.length - 1][1].toFixed(4) : 0, breathG: breaths.length ? +breaths[breaths.length - 1].lastG.toFixed(4) : 0 };
  delete hub.deckSteps;
  // the Heart stopped (its tile) - silence; the breath held - its graph let go
  H1.st = { bpm: 72, stop: 1 }; H2.st = { bpm: 120, stop: 1 }; H3.st = { bpm: 50, stop: 1 };
  L1.st = { ph: 0.2, per: 8, still: 1 }; L2.st = { ph: 0.6, per: 10, still: 1 };
  const b1 = beats.length;
  step(5);
  R.stopped = { beats: beats.length - b1, breathLive: breaths.filter((h) => h.lastG > 0 && !h._stopped).length };
  // started again; then a hollow_heart 'stop' effect: silent at once (before the tile says so)
  H1.st = { bpm: 72 }; L1.st = { ph: 0.4, per: 8 }; L1.v = 2;
  step(3);
  const b2 = beats.length;
  F.onFx({ kind: 'hollow_heart', pos: [30.5, 40.5, 0.5], what: 'stop' });
  step(1.2);
  R.fxStop = { beatsAfter: beats.length - b2 };
  step(3);
  R.restarted = { beats: beats.length - b2 };
  // walking away: past 220 m nothing is heard and every node of the breath is let go
  camera.position.set(0, 40.5, 600);
  step(3);
  R.away = { heart: F.lm.heart, lung: F.lm.lung, breath: !!F.lm.breath, liveNodes: breathNodesLive(), graphs: breaths.length, stopped: breaths.filter((h) => h._stopped).length };
  // back, then disposed: the graph freed
  camera.position.set(0, 40.5, 0);
  step(2);
  const hadBreath = !!F.lm.breath;
  F.dispose();
  step(1.5);
  R.disposed = { hadBreath, breath: !!F.lm.breath, liveNodes: breathNodesLive() };
  // no sound card: no graph, no beat, no error
  const g2 = { scene, camera, audio: new Audio({}), admin: null, env: { daylight: 1 } };
  const F2 = new HollowFx(g2, hub);
  for (let i = 0; i < 120; i++) { tick(1 / 60); F2.update(1 / 60, camera); }
  R.quiet = { breath: !!F2.lm.breath };
  F2.dispose();
  return R;
});

// ================================================================== I2. the landmarks follow the device: the handover, the eased breath, one owner
// (the verifier's findings 3 and 6): a Heart in a handover (ho) idles at 40 bpm, an eased Lung (ease) breathes x1.3 slower
// (CLIENT 6.20, 6.12); a kind that sounds its own landmark (KIND.sound.landmark: devices.js's landmark slots) is let do so
// while the manager sounds that device - fx.js stays quiet, its phase and its one graph kept - and fx.js's comes back the
// moment the manager lets it go; a kind that does not declare one is never yielded to (its own sound is ambient)
G('landmarks2', () => {
  const au = new Audio({});
  au.ctx = fakeCard(); au.master = au.ctx.createGain(); au.noise = au.ctx.createBuffer(1, 10, 44100);
  const beats = [];
  let br = null, made = 0;
  const beat0 = au.hollowBeat.bind(au), breath0 = au.hollowBreath.bind(au);
  au.hollowBeat = (g, k) => { beats.push(NOW); return beat0(g, k); };
  au.hollowBreath = (g) => { const h = breath0(g); if (h) { made++; br = h; const set = h.set; h.lastG = 0; h.lastPh = 0; h.set = (gg, ph) => { h.lastG = gg; h.lastPh = ph; return set(gg, ph); }; } return h; };
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(70, 1.6, 0.05, 1200);
  camera.position.set(0, 40.5, 0);
  const devs = new Map();
  const rec = (key, kind, pos, st) => { const d = { key, kind, K: null, pos, st, pw: 1, v: 1, vis: null }; devs.set(key, d); return d; };
  const H = rec('h1', 'inmost', [20, 40, 0], { bpm: 120, fl: 0.5 }), U = rec('l1', 'lung', [0, 40, 20], { ph: 0, per: 10 });
  const D = { devs, _loudA: [null, null, null, null, null], _loudN: 0 };
  const F = new HollowFx({ scene, camera, audio: au, admin: null, env: { daylight: 1 } }, { devices: D });
  const step = (secs) => { for (let i = 0; i < Math.round(secs * 60); i++) { tick(1 / 60); au.ctx.currentTime += 1 / 60; camera.updateMatrixWorld(); F.update(1 / 60, camera); } };
  const rate = (secs) => { const b0 = beats.length; step(secs); return +((beats.length - b0) / secs * 60).toFixed(1); };
  const breathRate = (secs) => { const p0 = br ? br.lastPh : 0; step(secs); return +((((br ? br.lastPh : 0) - p0) % 1 + 1) % 1 / secs).toFixed(4); };
  const R = {};
  step(1);
  R.bpm = rate(12);
  H.st = { bpm: 120, fl: 0.5, ho: 1 }; step(1);
  R.hoBpm = rate(12);
  H.st = { bpm: 120, fl: 0.5 };
  R.breathRate = breathRate(4);
  U.st = { ph: 0, per: 10, ease: 1 }; step(0.5);
  R.easedRate = breathRate(4);
  U.st = { ph: 0, per: 10 };
  // its kind declares the landmark and the manager sounds the device: fx.js quiet (no beat; the breath's one graph kept silent)
  H.K = { sound: { landmark: true, r: 90 } }; U.K = { sound: { landmark: true, r: 18 } };
  D._loudA[0] = H; D._loudA[1] = U; D._loudN = 2;
  step(0.5);
  const m0 = made;
  R.yieldBpm = rate(5); R.yieldBreath = br ? br.lastG : -1; R.graphKept = !!F.lm.breath;
  // the manager lets them go (out of its radius, the visuals gone): fx.js's back, the same graph
  D._loudN = 0;
  step(0.5);
  R.backBpm = rate(5); R.backBreath = br ? +br.lastG.toFixed(4) : -1; R.graphsMade = made - m0;
  // only the one in the manager's list is yielded: the Heart sounded by its kind, the Lung not
  D._loudA[0] = H; D._loudN = 1;
  step(0.5);
  R.oneBpm = rate(5); R.oneBreath = br ? +br.lastG.toFixed(4) : -1;
  // a kind with an ambient sound of its own (no landmark declared), sounded by the manager: never yielded to
  H.K = { sound: { r: 18 } }; U.K = { sound: { r: 18 } }; D._loudA[0] = H; D._loudA[1] = U; D._loudN = 2;
  step(0.5);
  R.ambientBpm = rate(5); R.ambientBreath = br ? +br.lastG.toFixed(4) : -1;
  F.dispose();
  return R;
});

// ================================================================== J. every effect of CLIENT 8.2 and junk, with and without a card
G('effects', () => {
  const R = { errors: [] };
  const KINDS = ['hollow_arc', 'hollow_peal', 'hollow_haze', 'hollow_startle', 'hollow_capsule', 'hollow_bobbin', 'hollow_flask', 'hollow_heart', 'hollow_strike', 'hollow_scream',
    'hollow_seen', 'hollow_missing', 'hollow_vent', 'hollow_jam', 'hollow_grow', 'hollow_overload', 'hollow_hold_noise'];
  const junkF = [{}, { pos: null }, { pos: [NaN, 0, 0] }, { pos: 'x', k: 7, what: {}, seq: 'abc', a: null, noise: 'x', id: {}, from: [], to: 3, dur: -1 }, { pos: [0, 60, 0], seq: [NaN, 1e9] },
    { pos: [1e9, 1e9, 1e9] }];
  for (const on of [false, true]) {
    const au = new Audio({});
    if (on) { au.ctx = fakeCard(); au.master = au.ctx.createGain(); au.noise = au.ctx.createBuffer(1, 10, 44100); }
    const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(70, 1.6, 0.05, 1200);
    camera.position.set(3, 61, 4); camera.lookAt(0, 60, 0); camera.updateMatrixWorld();
    const F = new HollowFx({ scene, camera, audio: au, admin: null, env: { daylight: 1 }, entities: { map: new Map() } }, {});
    const n0 = fails.length;
    for (const k of KINDS) for (const j of [{ pos: [0, 60.5, 0] }].concat(junkF)) {
      try { F.onFx(Object.assign({ kind: k }, j)); for (let i = 0; i < 4; i++) { tick(1 / 60); F.update(1 / 60, camera); } } catch (e) { R.errors.push(k + ': ' + e.message); }
    }
    for (let i = 0; i < 300; i++) { tick(1 / 60); F.update(1 / 60, camera); }
    R[on ? 'sound' : 'quiet'] = { warned: fails.slice(n0, n0 + 3), left: F.fx.length, nodes: on ? au.ctx.made.nodes : 0 };
    F.dispose();
  }
  return R;
});

// ================================================================== K. where a hand goes: a point no service row names is never reached for
// (decisions.md, the coordinator's Dec 19 rule). Every registered kind that holds someone, a woman posed by its hold on
// each of its seats; a unit facing the device's middle from all round it at two distances (never standing inside the
// device's pick boxes, nor on her). Four ways, the first three without the kind's service table (so whatever rows a kind has or gets, the
// fallback is judged as the fallback): (1) the hub's own serviceTarget - every job falls back to the device's middle with
// no near face given: every one watched; (2) the same target with the near
// face of the device's pick boxes on the unit's way to its middle given as T.face (what a hub that knows the extent would
// give; the contract chores.js keeps): worked at arm's length in front of that face - no hand nor a long tool's tip ever
// over the device's footprint - or watched; (3) no device record at all (person.js's anchor fallback: its cell's near
// face); (4) with its service table: every row's point is a named point - clear of the body of every woman it holds, and a
// unit working it from wherever it can stand before it brings no hand nor tool tip to her. No hand nor tool tip comes near her body (hips to chest to neck to head); the guiding jobs always watch.
G('boundary', () => {
  const R = { kinds: [], cases: 0, worst: 9, worstAt: null, notWatched: [], named: 0, near: [], guide: [], skipped: 0, rows: { points: 0, cases: 0, inHer: [], near: [], unnamed: [], worst: 9, worstAt: null, nowhere: [] },
    face: { cases: 0, worked: 0, worst: 9, worstAt: null, inside: [], over: 0 }, noRecord: { cases: 0, worst: 9, worstAt: null } };
  const woman = (h) => ({ sex: 'f', age: 30, h, w: 60, fat: 0.22, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bob' }, face: {}, outfit: {}, seed: 515, form: 'slim' });
  const devs = new Map();
  const hub = Object.create(HUB.Hollow.prototype);
  Object.assign(hub, { game: {}, _errs: new Set(), devices: { devs, devAt: (x, y, z) => devs.get(x + ',' + y + ',' + z) || null }, _sv: new THREE.Vector3() });
  let table = null;
  hub.kindDef = () => table && { service: table };
  // a job a style, each worked by its caste (the guiding jobs a Keeper's, the lifting a Drone's); everywhere round the
  // device the three that reach farthest or swing widest: a wand's tip, a lift, a hook raised
  const ALL_J = [['put', 'keeper'], ['round', 'keeper'], ['inspect', 'wright'], ['restart', 'wright'], ['crack', 'wright'], ['collect', 'drone'], ['unjam', 'wright'],
    ['skin', 'wright'], ['study', 'cantor'], ['cut', 'wright'], ['water', 'drone'], ['turn', 'wright'], ['free_capsule', 'wright'], ['repair', 'wright'], ['goods', 'drone']];
  const FAR_J = [['inspect', 'wright'], ['collect', 'drone'], ['cut', 'wright']];
  const GUIDE = ['put', 'take', 'round', 'keep', 'meet', 'wake', 'tonic'];
  const seg = (p, a, b) => { const ab = V().subVectors(b, a), t = Math.max(0, Math.min(1, V().subVectors(p, a).dot(ab) / Math.max(1e-9, ab.lengthSq())));
    return p.distanceTo(a.clone().addScaledVector(ab, t)); };
  // the device's pick boxes that stand in a unit's band (0-1.5 m up; the device at [0, 40, 0], its frame unturned: its
  // origin the anchor cell's middle) - the near face on the level way from (ux, uz) to the middle, metres short of it
  const BAND = (b) => b[1] < 1.5 && b[4] > 0;
  const faceOf = (M, ux, uz, mx, mz) => {
    const dx = mx - ux, dz = mz - uz, L = Math.hypot(dx, dz);
    let te = Infinity;
    for (const b of M.pick) {
      if (!BAND(b)) continue;
      let t0 = -Infinity, t1 = Infinity, ok = true;
      for (const [p0, d, lo, hi] of [[ux, dx, 0.5 + b[0], 0.5 + b[3]], [uz, dz, 0.5 + b[2], 0.5 + b[5]]]) {
        if (Math.abs(d) < 1e-9) { if (p0 < lo || p0 > hi) ok = false; continue; }
        const ta = (lo - p0) / d, tb = (hi - p0) / d;
        t0 = Math.max(t0, Math.min(ta, tb)); t1 = Math.min(t1, Math.max(ta, tb));
      }
      if (ok && t0 <= t1 && t1 >= 0 && t0 <= 1) te = Math.min(te, Math.max(0, t0));
    }
    return te === Infinity ? 0 : (1 - te) * L;
  };
  // how far a point is over the device's footprint (metres in from its nearest edge; 0 outside it)
  const overDevice = (M, p) => { let d = 0; for (const b of M.pick) { if (!BAND(b)) continue;
    const m = Math.min(p.x - 0.5 - b[0], 0.5 + b[3] - p.x, p.z - 0.5 - b[2], 0.5 + b[5] - p.z); if (m > d) d = m; } return d; };
  const units = {};
  const unit = (caste) => units[caste] || (units[caste] = new P.HumanModel(alienApp(caste)));
  const hr = V(), hl = V();
  // mode: 'hub' (serviceTarget as it is), 'face' (... with its near face), 'none' (no device record)
  const run = (caste, job, kind, dev, M, ux, uz, body, mode, to = dev.mid) => {
    const yaw = Math.atan2(-(to.x - ux), -(to.z - uz));                    // (facing the device's middle, or its named point: a model faces -z at yaw 0)
    const k = unit(caste);
    const e = { pos: [ux, 40, uz], obj: { rotation: { y: yaw } } };
    const tend = { k: kind, j: job, at: dev.pos };
    const T = mode === 'none' ? null : hub.serviceTarget(tend, e, {});
    if (T && mode === 'face') T.face = faceOf(M, ux, uz, dev.mid.x, dev.mid.z);
    const s = { anim: 'work', tend, tendT: T, yaw, speed: 0 };
    const kr = new THREE.Group(); kr.position.set(ux, 40, uz); kr.rotation.y = yaw; kr.add(k.group);
    const wp = new THREE.Vector3(ux, 40, uz);
    let best = 9, over = 0;
    const frames = mode === 'hub' ? 30 : 96;                                // (watched from the first frame)
    for (let i = 0; i < frames; i++) {
      k.update(1 / 30, s, { worldPos: wp });
      if (i < 20) continue;
      kr.updateMatrixWorld(true);
      handR(k, hr); handL(k, hl);
      best = Math.min(best, body(hr), body(hl));
      over = Math.max(over, overDevice(M, hr), overDevice(M, hl));
    }
    kr.remove(k.group);
    return { best, over, style: k.chore && k.chore.style, named: !!(k.chore && k.chore.named) };
  };
  const kinds = DV.DEVICE_KINDS.filter((kk) => { const M = DV.kindMeta(kk); return M && M.seats.length && !M.stub; });
  R.kinds = kinds.slice();
  for (const kind of kinds) {
    const M = DV.kindMeta(kind);
    devs.clear();
    const dev = { key: '0,40,0', kind, pos: [0, 40, 0], f: 0, id: 'dK', mid: new THREE.Vector3(0.5 + M.at[0], 40 + M.at[1], 0.5 + M.at[2]) };
    devs.set(dev.key, dev);
    for (let si = 0; si < M.seats.length; si++) {
      const seat = M.seats[si];
      const w = new P.HumanModel(woman(1.67));
      const hold = { k: M.pose || kind, m: 'endure', sg: 0, sa: 0, ey: 1, at: dev.pos, s: si };
      const root = new THREE.Group(); root.position.set(0.5 + seat[0], 40 + seat[1], 0.5 + seat[2]); root.rotation.y = seat[3] || 0; root.add(w.group);
      for (let i = 0; i < 45; i++) { w.update(1 / 30, { anim: 'idle', pose: 'hold', hold, yaw: 0 }, { worldPos: V() }); w.holdPlace(hold, 1 / 30); }
      root.updateMatrixWorld(true);
      const J = {}; for (const kk of ['hips', 'chest', 'neck', 'head']) J[kk] = w.j[kk].getWorldPosition(V());
      const body = (p) => Math.min(seg(p, J.hips, J.chest), seg(p, J.chest, J.neck), seg(p, J.neck, J.head));
      // (4) the kind's own rows: the points it names
      table = (DV.kindDef(kind) || {}).service || null;
      for (const [job, row] of Object.entries(table || {})) {
        if (!Array.isArray(row) || !Array.isArray(row[1])) continue;
        const pt = V(0.5 + row[1][0], 40 + row[1][1], 0.5 + row[1][2]), dp = body(pt), W = R.rows;
        W.points++;
        if (dp < 0.3) W.inHer.push([kind, si, job, +dp.toFixed(3)]);
        let stood = 0;
        for (let a8 = 0; a8 < 8; a8++) {
          const ang = a8 * Math.PI / 4, ux = pt.x - Math.sin(ang) * 0.6, uz = pt.z - Math.cos(ang) * 0.6;
          if (M.pick.some((b) => ux > b[0] + 0.45 && ux < b[3] + 0.55 && uz > b[2] + 0.45 && uz < b[5] + 0.55 && b[1] < 1.5 && b[4] > 0.3)
            || ['hips', 'chest', 'head'].some((kk) => Math.hypot(ux - J[kk].x, uz - J[kk].z) < 0.5 && Math.abs(J[kk].y - 40.9) < 1.2)) continue;
          stood++;
          const q = run(GUIDE.includes(job) ? 'keeper' : 'wright', job, kind, dev, M, ux, uz, body, 'hub', pt), at = [kind, si, job, q.style, a8, +q.best.toFixed(3)];
          W.cases++;
          if (!q.named) W.unnamed.push(at);
          if (q.best < W.worst) { W.worst = q.best; W.worstAt = at; }
          if (q.best < 0.3) W.near.push(at);
        }
        if (!stood) W.nowhere.push([kind, si, job]);
      }
      const rows = table || {};
      table = null;
      let front = true;
      for (const rad of [0.9, 1.3]) for (let a8 = 0; a8 < 8; a8++) {
        const ang = a8 * Math.PI / 4, ux = dev.mid.x - Math.sin(ang) * rad, uz = dev.mid.z - Math.cos(ang) * rad;     // (a8 0: in front, -z)
        const inBox = M.pick.some((b) => ux > b[0] + 0.5 - 0.05 && ux < b[3] + 0.5 + 0.05 && uz > b[2] + 0.5 - 0.05 && uz < b[5] + 0.5 + 0.05 && 40 + b[1] < 41.5 && 40 + b[4] > 40);
        const onHer = ['hips', 'chest', 'head'].some((kk) => Math.hypot(ux - J[kk].x, uz - J[kk].z) < 0.5 && Math.abs(J[kk].y - 40.9) < 1.2);
        if (inBox || onHer) { R.skipped++; continue; }
        const jobs = front ? ALL_J : FAR_J;
        front = false;
        const at = [kind, si, null, null, +rad.toFixed(1), a8];
        for (const [job, caste] of jobs) {
          // (1) as the hub gives it today: no row, no near face - watched
          const r = run(caste, job, kind, dev, M, ux, uz, body, 'hub');
          R.cases++;
          if (r.named) R.named++;
          else if (r.style !== 'watch') R.notWatched.push([kind, si, job, r.style, rad, a8]);
          if (r.best < R.worst) { R.worst = r.best; R.worstAt = [kind, si, job, r.style, +rad.toFixed(1), a8]; }
          if (r.best < 0.3) R.near.push([kind, si, job, r.style, rad, a8, +r.best.toFixed(3)]);
          if (GUIDE.includes(job) && r.style !== 'watch') R.guide.push([kind, job, r.style]);
          // (2) with the device's near face given: in front of it, or watched
          const q = run(caste, job, kind, dev, M, ux, uz, body, 'face');
          R.face.cases++;
          if (q.style !== 'watch') R.face.worked++;
          if (q.best < R.face.worst) { R.face.worst = q.best; R.face.worstAt = [kind, si, job, q.style, +rad.toFixed(1), a8]; }
          if (q.best < 0.3) R.near.push(['(face) ' + kind, si, job, q.style, rad, a8, +q.best.toFixed(3)]);
          // (a hand at the face of a box met slantwise - the gap is kept along the unit's way - may lie a few cm over its
          // edge; a unit watching from close by keeps its hands by it)
          if (!rows[job] && !rows._) R.face.over = Math.max(R.face.over, q.style !== 'watch' ? q.over : 0);
          // (a job the kind names a point for never comes to this)
          if (q.over > 0.05 && q.style !== 'watch' && !rows[job] && !rows._) R.face.inside.push([kind, si, job, q.style, rad, a8, +q.over.toFixed(3)]);
          if (GUIDE.includes(job) && q.style !== 'watch') R.guide.push(['(face) ' + kind, job, q.style]);
        }
        // (3) no device record: the anchor cell's middle (person.js) and its near face, the farthest-reaching jobs, from near
        if (rad < 1) for (const [job, caste] of FAR_J) {
          const r = run(caste, job, kind, dev, M, ux, uz, body, 'none');
          R.noRecord.cases++;
          if (r.best < R.noRecord.worst) { R.noRecord.worst = r.best; R.noRecord.worstAt = [kind, si, job, r.style, rad, a8]; }
          if (r.best < 0.3) R.near.push(['(no record) ' + kind, si, job, r.style, rad, a8, +r.best.toFixed(3)]);
        }
      }
      w.dispose();
    }
  }
  for (const k in units) units[k].dispose();
  R.worst = +R.worst.toFixed(3); R.face.worst = +R.face.worst.toFixed(3); R.face.over = +R.face.over.toFixed(3); R.noRecord.worst = +R.noRecord.worst.toFixed(3);
  return R;
});

// ================================================================== L. a named point out of reach is watched, never bowed to (the verifier's P5)
G('far', () => {
  const R = { rows: [] };
  for (const caste of ['wright', 'keeper', 'drone']) {
    for (const [f, u] of [[0.6, 1.0], [1.8, 1.0], [2.5, 1.0], [3.5, 1.0], [1.2, 3.0], [0.6, -1.0]]) {
      const m = new P.HumanModel(alienApp(caste));
      const s = { anim: 'work', tend: { k: 'x', j: 'restart', at: [0, 0, 0] }, tendT: { style: 'tap', fwd: f, up: u, side: 0, prop: null, row: true }, yaw: 0, speed: 0 };
      for (let i = 0; i < 60; i++) m.update(1 / 30, s, { worldPos: V() });
      m.group.updateMatrixWorld(true);
      const head = m.j.head.getWorldPosition(V()), hips = m.j.hips.getWorldPosition(V());
      R.rows.push({ caste, f, u, style: m.chore.style, lean: +m.chore.lean.toFixed(3), torso: +Math.atan2(hips.z - head.z, head.y - hips.y).toFixed(3), pitch: +m.headPitch.toFixed(3) });
      m.dispose();
    }
  }
  // it comes back into reach (a unit arriving at its place): worked again - and the edge does not flicker: the point is
  // worked again only once well within it (FAR_BACK) and given up only once well past it (FAR_OUT)
  const m = new P.HumanModel(alienApp('wright'));
  const T = { style: 'lever', fwd: 2.0, up: 1.0, side: 0, prop: null, row: true };
  const s = { anim: 'work', tend: { k: 'x', j: 'unjam', at: [0, 0, 0] }, tendT: T, yaw: 0, speed: 0 };
  const step = (f, n = 3) => { T.fwd = f; for (let i = 0; i < n; i++) m.update(1 / 30, s, { worldPos: V() }); return m.chore.style; };
  let fIn = null, fOut = null;
  for (let f = 2.0; f >= 0.5; f -= 0.01) if (step(f) === 'lever') { fIn = f; break; }
  for (let f = 0.5; f <= 2.0; f += 0.01) if (step(f) === 'watch') { fOut = f; break; }
  R.edge = { fIn: fIn === null ? null : +fIn.toFixed(2), fOut: fOut === null ? null : +fOut.toFixed(2) };
  let flips = 0, last = null;
  if (fIn !== null && fOut !== null) {
    const mid = (fIn + fOut) / 2, amp = Math.max(0, (fOut - fIn) / 2 - 0.02);
    for (let i = 0; i < 240; i++) { const st = step(mid + amp * Math.sin(i * 0.4), 1); if (last !== null && st !== last) flips++; last = st; }
  }
  R.flips = flips;
  // another chore (the same style at another device): its reach judged afresh, not by the last one's - given up out of
  // reach at one, then a point inside the band at the next is worked
  if (fIn !== null && fOut !== null) {
    step(2.0, 5);
    const was = m.chore.style;
    s.tend = { k: 'x', j: 'unjam', at: [7, 0, 7] };
    R.next = [was, step((fIn + fOut) / 2, 2)];
    // another row of the same style at the same device (the point jumps): judged afresh as well
    step(2.0, 5);
    const was2 = m.chore.style;
    T.up = 1.3;
    R.jump = [was2, step((fIn + fOut) / 2, 2)];
  }
  m.dispose();
  return R;
});

out.fails = fails;
console.log(JSON.stringify(out));
"""


def write_modules(tmp):
    """The browser's modules (web/js and web/js/hollow) in tmp/js, three.js imported from its file."""
    three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
    for sub in [""] + sorted(d for d in os.listdir(os.path.join(ROOT, "web", "js")) if os.path.isdir(os.path.join(ROOT, "web", "js", d))):
        src = os.path.join(ROOT, "web", "js", sub)
        dst = os.path.join(tmp, "js", sub)
        os.makedirs(dst, exist_ok=True)
        for fn in os.listdir(src):
            if fn.endswith(".js"):
                with open(os.path.join(src, fn), "r", encoding="utf-8") as f:
                    txt = f.read()
                with open(os.path.join(dst, fn), "w", encoding="utf-8") as f:
                    f.write(txt.replace("from 'three'", "from '%s'" % three))
    with open(os.path.join(tmp, "package.json"), "w", encoding="utf-8") as f:
        f.write('{"type": "module"}')
    with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
        f.write(RUN_JS.replace("import('three')", "import('%s')" % three))


def clothes():
    from sentient.items import clothing
    return clothing.client_templates()


def main():
    t0 = time.time()
    # chores.js imports nothing (CLIENT 0.2 #6: the Node tests and person.js take it raw)
    with open(os.path.join(ROOT, "web", "js", "hollow", "chores.js"), "r", encoding="utf-8") as f:
        src = f.read()
    imports = [ln for ln in src.splitlines() if ln.lstrip().startswith("import ") or " from '" in ln and ln.lstrip().startswith("export ")]
    check(not imports, "chores.js imports nothing (%s)" % imports[:3])
    # fx.js lets a kind that sounds its own landmark do so while the device manager sounds it: it reads the manager's list of
    # the devices it sounds (devices.js _sounds: this._loudA[0..this._loudN)) - both must still be kept there
    with open(os.path.join(ROOT, "web", "js", "hollow", "devices.js"), "r", encoding="utf-8") as f:
        dsrc = f.read()
    check("this._loudA = " in dsrc and "this._loudN = " in dsrc and "so.landmark" in dsrc,
          "devices.js still keeps the list of the devices it sounds (_loudA, _loudN) and its landmark slots (sound.landmark): fx.js's one-owner rule reads them")
    node = shutil.which("node")
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 1 if FAILS else 0
    tmp = tempfile.mkdtemp(prefix="hollow_chores_")
    try:
        write_modules(tmp)
        with open(os.path.join(tmp, "in.json"), "w", encoding="utf-8") as f:
            json.dump({"clothes": clothes(), "jobs": JOBS, "castes": CASTES}, f)
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), os.path.join(tmp, "in.json")], capture_output=True, text=True, timeout=600, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the browser code ran in Node (%s)" % (r.stderr.strip()[-2000:] or r.stdout.strip()[-2000:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    def bad(name):
        v = res.get(name)
        if isinstance(v, dict) and v.get("err"):
            check(False, "%s ran (%s)" % (name, v["err"][:1500]))
            return True
        return v is None

    # ---- A. chores.js alone
    if not bad("unit"):
        U = res["unit"]
        check(len(U["styles"]) == 17 and U["styles"][0] == "tend" and set(U["styles"]) == {"tend", "valve", "lever", "thread", "reach_up", "low", "lift", "carry", "tap",
              "probe", "crank", "scrape", "pour", "brace", "guide", "read", "watch"}, "the 17 styles of CLIENT 7.2 (%s)" % U["styles"])
        check(U["reachIn"] and U["cycles"], "every reaching style is a style; every style has a cycle (0 for a still one), and only styles do")
        check(U["tools"] == ["wand", "hook", "scraper", "canister", "crate"], "the hive's tools: wand, hook, scraper, canister and a crate of goods (%s)" % U["tools"])
        missing = [j for j, s in U["jobs"].items() if s not in U["styles"]]
        check(not missing and not U["jobsOwn"], "every canonical job of integration 2.4 (and ECONOMY 6.3's chores, the logistics' collect, haul and sort) has a style "
              "(none missing: %s; %d jobs)" % (missing, len(U["jobs"])))
        J = U["jobs"]
        check(J["collect"] == "lift" and J["haul"] == "carry" and J["sort"] == "lift" and J["goods"] == "lift" and J["carry"] == "carry" and J["unjam"] == "lever"
              and J["restart"] == "tap" and J["crack"] == "scrape" and J["inspect"] == "probe" and J["study"] == "read" and J["put"] == "guide" and J["cut"] == "reach_up",
              "the jobs read as their work: collect/sort/goods lift, haul/carry carry, unjam pulls a lever, restart taps, crack scrapes, inspect probes, study reads, "
              "put guides, cut reaches up (%s)" % {k: J[k] for k in ("collect", "haul", "sort", "goods", "unjam", "restart", "crack", "inspect", "study", "put", "cut")})
        Rv = U["resolve"]
        check(Rv == {"row": "lever", "tendRow": "reach_up", "none": "lift", "junk": "carry", "unknownJob": "tend", "tendUnknown": "tend", "proto": "tend", "objJob": "tend"},
              "a row's own style wins; 'tend', none or junk means the job's own; an unknown job (or junk) today's work (%s)" % Rv)
        Pp = U["props"]
        check(Pp == {"cut": "hook", "inspect": "wand", "haul": "crate", "crack": "scraper", "nope": None}, "the jobs' own props (%s)" % Pp)

    # ---- B. nothing made a call
    if not bad("alloc"):
        A = res["alloc"]
        check(A["typed"] == 0 and A["typedStyles"] == 0, "chorePose makes no typed array in steady state, nor for each style's first call on a unit (%d, %d)"
              % (A["typed"], A["typedStyles"]))
        check(A["samples"] > 0 and 0 <= A["perCall"] <= 64, "chorePose makes next to nothing on the heap a call once optimised: %.1f bytes (%d clean samples; CLIENT 0.2 #3)"
              % (A["perCall"], A["samples"]))

    # ---- C. every style, every caste
    if not bad("styles"):
        Sx = res["styles"]
        rows = Sx["rows"]
        check(len(rows) == len(CASTES) * 18 and all(r["finite"] for r in rows), "every style for every caste (%d runs: 3 s at 30 fps after settling) finite (%s)"
              % (len(rows), [(r["caste"], r["style"]) for r in rows if not r["finite"]][:5]))
        far = []
        for r in rows:
            if not r["reach"]:
                continue
            if r["cyclic"]:
                okR = r["cycBest"] and max(r["cycBest"]) <= 0.35
            else:
                okR = r["worstR"] <= 0.35
            okL = (not r["two"]) or r["variant"] == "hook" or (r["bestL"] <= 0.35 if r["cyclic"] else r["worstL"] <= 0.35)
            if not (okR and okL):
                far.append((r["caste"], r["style"], r["variant"], r["worstR"], r["worstL"], r["cycBest"]))
        check(not far, "the reaching styles bring the hand (or its tool's tip) within 0.35 m of the service point for every caste - both hands for the two-handed, "
              "once a cycle for the cyclic - with the caste's hunch added after (%s)" % far[:6])
        worst = max((r["worstR"] for r in rows if r["reach"] and not r["cyclic"]), default=0)
        print("     (the worst steady reach over %d runs: %.3f m; tall Cantor %.2f m, squat Drone %.2f m)" % (len(rows), worst,
              next(r["H"] for r in rows if r["caste"] == "cantor"), next(r["H"] for r in rows if r["caste"] == "drone")))
        legs = [(r["caste"], r["style"], r["legs"], r["hipZ"]) for r in rows if r["legs"] > 0.02 or r["hipZ"] > 0.08]
        check(not legs, "the legs together at every style: both legs alike (within 0.02 rad) and never swung out (|hipZ| <= 0.08) (%s)" % legs[:5])
        noChore = [(r["caste"], r["style"]) for r in rows if r["chore"] != r["style"]]
        check(not noChore, "the unit publishes the chore it works (this.chore: the style), for a device's frame to time its reaction to (%s)" % noChore[:5])
        cyc = [(r["caste"], r["style"], r["nCycles"]) for r in rows if (r["cyc"] > 0 and r["cyc"] < 3.5 and r["nCycles"] < 2) or not r["kOk"]]
        check(not cyc, "the cycle runs (k in 0..1, whole cycles counted) (%s)" % cyc[:5])
        tools = {(r["style"], r["variant"]): r["props"] for r in rows if r["caste"] == "wright"}
        check("wand" in tools[("probe", "own")] and "scraper" in tools[("scrape", "own")] and "canister" in tools[("pour", "own")] and "hook" in tools[("reach_up", "hook")]
              and tools[("lever", "own")] == ["-"], "the styles' tools in the right hand (probe a wand, scrape a scraper, pour a canister, a row's hook; none for a lever) (%s)"
              % {k[0] + ':' + k[1]: v for k, v in tools.items() if v != ["-"]})
        rt = Sx["rate"]
        check(rt["style"] == "lever" and abs(rt["cycles"] - rt["want"]) < 0.02, "the cycle advances at its rate - an unjam's lever pulled every 2.5 s (%s)" % rt)
        af = Sx["after"]
        check(af["chore"] is None and af["tool"] is None and af["held"] is None, "the work done: no chore published, nothing of it left in the hand (%s)" % af)
        wk = Sx["walk"]
        check(wk["style"] == "carry" and wk["swing"] > 0.25 and wk["tool"] == "crate", "a crate hauled on the move: carried before the chest on the gait's legs (%s)" % wk)

    if not bad("props"):
        Pr = res["props"]
        check(Pr["probe"]["tool"] == "wand" and Pr["probe"]["mesh"] and Pr["probe"]["held"] is None, "a probe's wand made and put on the right grip (%s)" % Pr["probe"])
        check(Pr["hook"]["tool"] == "hook" and Pr["hook"]["wandGone"] and Pr["hook"]["mesh"], "another tool replaces it on the grip (%s)" % Pr["hook"])
        check(Pr["item"]["tool"] is None and Pr["item"]["held"] == "design_slate", "an item prop is held as items are (setHeld: heldKey), no tool with it (%s)" % Pr["item"])
        check(Pr["haul"] == {"tool": "crate", "style": "carry"} and Pr["scrape"]["tool"] == "scraper" and Pr["pour"]["tool"] == "canister",
              "a haul carries a crate; a scraper scrapes, a canister pours (%s %s %s)" % (Pr["haul"], Pr["scrape"], Pr["pour"]))
        lf = Pr["lift"]
        check(lf["shownAt"] and min(lf["shownAt"]) >= 0.3 and max(lf["shownAt"]) <= 0.95 and any(k < 0.3 for k in lf["hiddenAt"]),
              "a lifted thing is in the hands from the grasp (k 0.3) to the setting down (k 0.95), not while it reaches for it (%s)" % lf)
        check(Pr["snapHeld"] == {"held": "bread", "tool": None}, "a chore that names no prop shows what the snapshot holds (%s)" % Pr["snapHeld"])
        check(Pr["sharedKept"], "the tools' geometry is shared: a model freed (or a tool changed) never frees it")
        Sd = Pr["steady"]
        made = {k: (v["obj"], v["mat"], v["geo"]) for k, v in Sd.items()}
        check(all(v == (0, 0, 0) for v in made.values()) and Sd["item"]["comes"] >= 5 and Sd["crate"]["comes"] >= 5,
              "the props make nothing a frame: 20 s of steady lifting (a row's item, a crate of goods: in the hand %d and %d times) and a held wand make no "
              "Object3D, material or geometry - put in the hand once, shown and hidden in place (%s)" % (Sd["item"]["comes"], Sd["crate"]["comes"], made))
        check(Sd["crate"]["step"] <= 0.2 and Sd["crate"]["top"] >= 0.85 and Sd["crate"]["low"] <= 0.01 and Sd["wand"]["top"] >= 0.85 and Sd["wand"]["step"] <= 0.2,
              "the crate's light eases in and out as it comes and goes, never more than 0.2 a frame (step %.3f, %.2f..%.2f); a wand's comes up from dark (%s)"
              % (Sd["crate"]["step"], Sd["crate"]["low"], Sd["crate"]["top"], Sd["wand"]))
        Rd = Pr["rounds"]
        check((Rd["obj"], Rd["mat"], Rd["geo"]) == (0, 0, 0) and Rd["tools"] == ["crate", "hook", "scraper", "wand"],
              "a unit going from chore to chore makes each tool once and keeps it (four rounds of wand, scraper, crate, hook after the first: %s)" % Rd)
        check(all(v["mats"] >= 1 and v["freed"] == v["mats"] for v in Sd.values()),
              "a model disposed frees every material of its props - the tools it put down too (%s)" % {k: (v["mats"], v["freed"]) for k, v in Sd.items()})

    # ---- D. junk
    if not bad("junk"):
        J = res["junk"]
        check(not J["thrown"] and not J["nonfinite"], "junk targets, styles, jobs, states and models never throw and stay finite (%s %s)" % (J["thrown"][:3], J["nonfinite"][:3]))

    # ---- E. the registered kinds' rows
    if not bad("kinds"):
        K = res["kinds"]
        check(not K["bad"], "every service row of every registered kind: a style of CHORE_STYLES, a point, a prop (%s)" % K["bad"][:5])
        far = [r for r in K["reach"] if not r[4] or r[3] > 0.35]
        check(not far, "each row worked in front of it, finite and reaching (%d kinds, %d rows) (%s)" % (K["kinds"], K["rows"], far[:5]))
        print("     (%d registered kinds carry service tables today: %d rows; device packages add theirs, integration 2.4's jobs)" % (K["kinds"], K["rows"]))

    # ---- F. fallbacks
    if not bad("fallback"):
        Fb = res["fallback"]
        Fr = Fb["frame"]
        check(Fr == {"model": [31, 61.2, 18.5, "lever", True], "turned": [31, 61.2, 18.5, "lever", True], "anchor": [31, 61.2, 11.5, "scrape", True],
                     "layout": [30.5, 65, 17.5, "tap", True], "old": [31, 61.2, 11.5, "lever", True]},
              "a service point is on the machine, wherever the layout puts it: the model's own frame (7 m off its anchor, facing 1), with 'a' the anchor "
              "cell's; the table the device's layout gives before its kind's (%s)" % Fr)
        check(Fb["row"] and Fb["row"]["style"] == "lever" and Fb["unknown"] and Fb["unknown"]["style"] == "tap" and Fb["unknown"]["prop"] == "design_slate"
              and Fb["proto"] and Fb["proto"]["style"] == "tap", "the hub's serviceTarget: a job's row, an unknown job (or __proto__) the kind's service._ (%s %s)"
              % (Fb["row"], Fb["unknown"]))
        check(Fb["noDefault"] and Fb["noDefault"]["style"] == "tend" and Fb["noDevice"] is None, "no service._: today's work at the device's middle; no device known: no target (%s %s)"
              % (Fb["noDefault"], Fb["noDevice"]))
        Rv = Fb["resolved"]
        check(Rv == {"row": "lever", "unknown": "tap", "noDefault": "tend", "noDefaultJob": "lift"},
              "what person.js then works: the row, the default, today's work for an unknown job - its own style for a known one (%s)" % Rv)
        an = Fb["anchor"]
        check(an["style"] == "lift" and an["named"] is False and an["best"] <= 0.35 and an["deep"] <= an["face"] and an["finite"]
              and an["T"] == {"row": False, "face": 0.5},
              "a chore no device answers for (the hoard sorted at a gullet) works in its job's style in front of the near face of its anchor cell "
              "(person.js gives it: half a block) - never past it, the cell perhaps a device's with a woman held in it (%s)" % an)
        Nm = Fb["named"]
        check(Nm["fallback"] == [False, "watch"] and Nm["marked"] == [True, "tap"] and Nm["ownStyle"] == [True, "lever"] and Nm["prop"] == [True, "tap"]
              and Nm["unmarked"] == [False, "watch"], "a service row's point: the hub's mark (row), else a style of its own or a prop - the hub's fallback "
              "('tend', no prop) never, and row false overrides both; a point no row names with no near face given is watched (%s)" % Nm)
        check(Nm["face"] == [False, "tap"] and Nm["faceUnmarked"] == [False, "lever"] and Nm["faceJunk"] == [False, "watch"] and Nm["faceNeg"] == [False, "watch"]
              and Nm["guideFace"] == [False, "watch"],
              "given its near face, a point no row names is worked in front of it (a junk or negative face: watched; a guiding job: watched) (%s)" % Nm)
        check(Nm["guide"] == [False, "watch"] and Nm["guideRow"] == [True, "guide"] and Nm["tooNear"] == [False, "watch"] and Nm["behind"] == [False, "watch"]
              and Nm["junk"][1] == "watch" and Nm["junkObj"][1] == "watch",
              "a guiding job with no row watches (a row's guide still guides); no room before the near face, a point not ahead, junk: watched (%s)" % Nm)
        check(Fb["plain"]["chore"] is None and abs(Fb["plain"]["hipLX"] - Fb["plain"]["hipRX"]) < 0.01, "anim 'work' with no tend is today's work, legs together (%s)" % Fb["plain"])

    # ---- G. the called walk
    if not bad("called"):
        Cw = res["called"]
        pl, ca = Cw["plain"], Cw["called"]
        check(all(v["finite"] for v in (pl, ca, Cw["stillPlain"], Cw["stillCalled"])), "the walks stay finite")
        check(0.55 <= ca["swing"] / max(1e-6, pl["swing"]) <= 0.8 and ca["cadence"] > pl["cadence"] * 1.25,
              "the called walk's steps are shorter (x 0.7: swing %.3f against %.3f) and quicker for the same pace (cadence %.2f against %.2f)"
              % (ca["swing"], pl["swing"], ca["cadence"], pl["cadence"]))
        check(ca["shZ"] <= 0.035 and ca["shZ"] < pl["shZ"] and ca["el"] <= 0.31, "her arms hang close to her sides (|shZ| %.3f against %.3f), barely bent (%.2f)"
              % (ca["shZ"], pl["shZ"], ca["el"]))
        check(ca["pitch"] > 0.15 and pl["pitch"] < 0.1 and abs(ca["lids"] - 0.6) < 0.02 and pl["lids"] > 0.9,
              "her head bowed (%.2f against %.2f), her gaze unfocused - the lids at 0.6 (%.2f against %.2f)" % (ca["pitch"], pl["pitch"], ca["lids"], pl["lids"]))
        check(Cw["stillCalled"]["pitch"] > 0.15 and abs(Cw["stillCalled"]["lids"] - 0.6) < 0.02 and Cw["stillDrift"] < 0.05,
              "stopped on the way (an alarm): still bowed and half-lidded, no fidget (%s, drift %.3f)" % (Cw["stillCalled"], Cw["stillDrift"]))

    # ---- H. the skirt
    if not bad("skirt"):
        Sk = res["skirt"]
        rows = [r for r in Sk["rows"] if r["skirts"]]
        under = [r for r in rows if r["lo"] is not None and (r["lo"] < r["ank"] - 0.005 or r["lo"] < min(0.0, r["ank"]) - 0.005)]
        check(len(rows) >= 60 and not under, "a long skirt, a gown, a robe and a mini on every seat of SEATS (%s), standing and walking, at 1.50/1.67/1.85 m: never below "
              "her soles' plane (0.5 cm) nor the floor (%d with skirts; %s)" % (",".join(Sk["seats"]), len(rows), under[:4]))
        cr = [r for r in Sk["cradle"] if r["skirts"]]
        # (before her: against her own drawn-up knees, which reach 0.39 m at 1.50 m and 0.48 m at 1.85 m - the cloth goes round them)
        flare = [r for r in cr if r["zb"] > 0.40 or r["zf"] < r["kf"] - 0.08]
        check(len(cr) >= 12 and not flare, "on her side in the Hush Cradle (her whole figure turned) the floor rule is off: a long skirt and a gown hang as the cloth does, "
              "never flared past the bed's back edge (0.40 m) nor 0.08 m past her own knees (%d cases; back reach %.3f m at most, %.3f m past her knees) (%s)"
              % (len(cr), max([r["zb"] for r in cr] or [0]), max([r["kf"] - r["zf"] for r in cr] or [0]), flare[:3]))
        cap = [r for r in rows if r["where"] == "capsule" and r["cloth"] in ("long_skirt", "gown")]
        print("     (the transit car's 0.11 m seat: the lowest hem %s m, her soles %s m)" % ([r["lo"] for r in cap], [r["ank"] for r in cap]))

    # ---- I. the landmarks
    if not bad("landmarks"):
        Lm = res["landmarks"]
        nr = Lm["near"]
        # the nearest Heart 30 m off: 0.9 x (1 - 30/90) = 0.6; 72 bpm over ~9 s: ~10 beats; the nearest Lung 20 m: 0.5 x (1 - 20/60) = 0.333 at most (x its flow)
        check(nr["heart"] == "h1" and nr["lung"] == "l1" and 9 <= nr["beats"] <= 12 and abs(nr["gain"] - 0.6) < 0.01,
              "the nearest Heart of three beats at its tile's bpm, heard at 0.9 x (1 - d/90) (%s)" % nr)
        check(nr["graphs"] == 1 and 0 < nr["breathG"] <= 0.334, "the nearest Lung's breath: one persistent graph (at most two landmark graphs in all), at most 0.5 x (1 - d/60) (%s)" % nr)
        dk = Lm["decks"]
        check(abs(dk["gain"] - 0.15) < 0.01 and dk["breathG"] <= 0.334 * 0.25 + 1e-6, "two deck boundaries between: each landmark halved twice (%s)" % dk)
        check(Lm["stopped"]["beats"] == 0 and Lm["stopped"]["breathLive"] == 0, "the Heart stopped: silence (its absence is the alarm); the breath held: its graph let go (%s)"
              % Lm["stopped"])
        check(Lm["fxStop"]["beatsAfter"] == 0 and Lm["restarted"]["beats"] >= 2, "a hollow_heart stop silences it at once; the tile's beat resumes it (%s %s)"
              % (Lm["fxStop"], Lm["restarted"]))
        aw = Lm["away"]
        check(aw["heart"] is None and aw["lung"] is None and not aw["breath"] and aw["liveNodes"] == 0 and aw["stopped"] == aw["graphs"],
              "walking away past 220 m: nothing heard, every breath graph stopped and every node of it let go (%s)" % aw)
        check(Lm["disposed"]["hadBreath"] and not Lm["disposed"]["breath"] and Lm["disposed"]["liveNodes"] == 0 and not Lm["quiet"]["breath"],
              "disposed: the graph freed; without a sound card no graph is made (%s %s)" % (Lm["disposed"], Lm["quiet"]))

    if not bad("landmarks2"):
        L2 = res["landmarks2"]
        check(abs(L2["bpm"] - 120) <= 10 and abs(L2["hoBpm"] - 40) <= 6, "a Heart in a handover (ho) idles on its own slow beat: %.0f bpm against its tile's %.0f (CLIENT 6.20)"
              % (L2["hoBpm"], L2["bpm"]))
        ratio = L2["breathRate"] / max(1e-9, L2["easedRate"])
        check(abs(L2["breathRate"] - 0.1) <= 0.01 and abs(ratio - 1.3) <= 0.06, "an eased Lung (ease) breathes 1.3 times slower: %.4f of a breath a second against %.4f "
              "(x%.2f; CLIENT 6.12)" % (L2["easedRate"], L2["breathRate"], ratio))
        check(L2["yieldBpm"] == 0 and L2["yieldBreath"] == 0 and L2["graphKept"] and L2["backBpm"] >= 96 and L2["backBreath"] > 0 and L2["graphsMade"] == 0,
              "one owner a landmark: while the manager sounds a kind's own landmark (sound.landmark) fx.js is quiet (%s bpm, breath %s, its one graph kept), and "
              "back at once when the manager lets it go (%s bpm, breath %s, no new graph)" % (L2["yieldBpm"], L2["yieldBreath"], L2["backBpm"], L2["backBreath"]))
        check(L2["oneBpm"] == 0 and L2["oneBreath"] > 0 and L2["ambientBpm"] >= 96 and L2["ambientBreath"] > 0,
              "only the device the manager sounds as its landmark is yielded to (the Heart's %s bpm, the Lung's breath %s); a kind with only an ambient sound of "
              "its own never (%s bpm, breath %s)" % (L2["oneBpm"], L2["oneBreath"], L2["ambientBpm"], L2["ambientBreath"]))

    # ---- J. the effects
    if not bad("effects"):
        Ef = res["effects"]
        check(not Ef["errors"] and not Ef["quiet"]["warned"] and not Ef["sound"]["warned"], "every hollow_* of CLIENT 8.2 and junk variants run without an error, with and "
              "without a sound card (%s %s)" % (Ef["errors"][:3], Ef["sound"]["warned"][:2]))
        check(Ef["quiet"]["left"] == 0 and Ef["sound"]["left"] == 0 and Ef["sound"]["nodes"] > 30, "and end; with a card they are heard (%d nodes)" % Ef["sound"]["nodes"])
    # ---- K. where a hand goes
    if not bad("boundary"):
        Bd = res["boundary"]
        Fc = Bd["face"]
        check(len(Bd["kinds"]) >= 10 and Bd["cases"] >= 250 and Fc["cases"] >= 250 and Bd["noRecord"]["cases"] >= 90,
              "every kind that holds someone (%s), a woman on each seat, units all round it: %d cases through the hub's serviceTarget, as many with the "
              "device's near face given, %d with no device record (%d placements inside a device or on her skipped)"
              % (",".join(Bd["kinds"]), Bd["cases"], Bd["noRecord"]["cases"], Bd["skipped"]))
        check(not Bd["notWatched"] and Bd["named"] == 0,
              "the hub's fallback (no row, the device's middle) with no near face given is watched - every job, every caste, all round (%d named; %s)"
              % (Bd["named"], Bd["notWatched"][:4]))
        check(Fc["worked"] >= 100 and not Fc["inside"],
              "given the device's near face, a job is worked at arm's length in front of it (%d of %d cases) - no hand nor tool tip over the device's "
              "footprint (at most %.3f m over an edge met slantwise; 0.05 allowed) - or watched (%s)" % (Fc["worked"], Fc["cases"], Fc["over"], Fc["inside"][:6]))
        check(not Bd["near"] and Bd["worst"] >= 0.3 and Fc["worst"] >= 0.3 and Bd["noRecord"]["worst"] >= 0.3,
              "with no service row no hand nor tool tip ever comes within 0.3 m of a held woman's body (hips to chest to neck to head): worst %.3f m as the "
              "hub gives it (%s), %.3f m before the near face (%s), %.3f m with no device record (%s) (%s)"
              % (Bd["worst"], Bd["worstAt"], Fc["worst"], Fc["worstAt"], Bd["noRecord"]["worst"], Bd["noRecord"]["worstAt"], Bd["near"][:4]))
        Rw = Bd["rows"]
        check(not Rw["inHer"], "a point a kind's service row names is a point of the machine, never inside the space she occupies: 0.3 m and more off the "
              "line of her body (hips to chest to neck to head), at every seat (%d points; %s)" % (Rw["points"], Rw["inHer"][:12]))
        check(not Rw["unnamed"] and not Rw["near"], "... and a unit that works it from wherever it can stand before it brings no hand nor tool tip within 0.3 m of "
              "her body (%d cases, worst %.3f m %s; %s)" % (Rw["cases"], Rw["worst"], Rw["worstAt"], (Rw["unnamed"] + Rw["near"])[:12]))
        if Rw["nowhere"]:
            print("     (rows with no place to stand 0.6 m before their point: %s)" % Rw["nowhere"][:12])
        check(not Bd["guide"], "a guiding job (put, round) at a device with no row for it is watched, never a hand to her (%s)" % Bd["guide"][:4])

    # ---- L. out of reach
    if not bad("far"):
        Fr = res["far"]
        near_ok = [r for r in Fr["rows"] if r["f"] == 0.6 and r["u"] == 1.0]
        far_rows = [r for r in Fr["rows"] if r["f"] >= 1.8 or r["u"] >= 3.0 or r["u"] <= -1.0]
        bow = [r for r in far_rows if r["style"] != "watch" or abs(r["lean"]) > 0.05]
        check(all(r["style"] == "tap" for r in near_ok) and not bow,
              "a named point within reach is worked; one far out of reach (1.8-3.5 m ahead, 3 m up, 1 m under the floor) is watched, the torso upright - never a bow into the "
              "void (torso from upright %s against %s within reach) (%s)" % (sorted({r["torso"] for r in far_rows})[-1:], [r["torso"] for r in near_ok], bow[:3]))
        ed = Fr["edge"]
        check(ed["fIn"] is not None and ed["fOut"] is not None and ed["fOut"] - ed["fIn"] >= 0.05 and Fr["flips"] == 0,
              "coming into reach it is worked again, and the edge does not flicker: back to work at %s m, given up past %s m, no flip within the band (%d)"
              % (ed["fIn"], ed["fOut"], Fr["flips"]))
        check(Fr.get("next") == ["watch", "lever"] and Fr.get("jump") == ["watch", "lever"],
              "the next chore is judged afresh - at another device (%s), or another row at the same one (the point jumped: %s) - a point inside the band "
              "worked there after one given up" % (Fr.get("next"), Fr.get("jump")))

    check(not res.get("fails"), "nothing failed along the way (%s)" % (res.get("fails") or [])[:3])

    print("     (milliseconds a section: %s)" % res.get("_ms"))
    print("\n%d checks failed" % len(FAILS) if FAILS else "\nall passed", "(%.1f s)" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
