"""The Hollow's people in the browser (docs/hollow.md: Appearance, NPC snapshot fields, hold kinds), run in Node.js on the
browser's own modules (person.js, skin.js, face.js, hollow/alien.js, hollow/poses.js, entities.js) with a stand-in for
the page's canvas - and, where Playwright is installed, in headless Chromium to compile the shaders for real:

  * a true form builds for every caste (and the Stalker, an unknown caste, junk fields): taller and thinner than the man
    its look was grown from (the Cantor tallest, the Drone shortest), the same joints, the caste's own pieces, a glow
    material with a program cache key of its own whose shader code finds every anchor it patches;
  * every hold kind poses the body as the contract has it - the berth lies, the frame stands with the wrists a little
    out (a struggle moves them), the cocoon crosses the arms, the loom and the memory loom sit (the hands at the loom
    work in turn; the memory loom reclines, holds the head back and the eyes open), the cradle curls and turns the
    figure on its side (and puts it back when the hold ends), the organ tips the head back on a hum, the wheel walks
    in place, the maw trembles with the arms out, the echo sits upright on its low bench and speaks, the beam turns,
    the sling reclines; unknown kinds and modes are harmless (no NaN, no throw);
  * the Echo Cistern (audit A1; decisions: the Echo seated): seated, never kneeling - the soles on the floor, the knees
    well above it, the thighs about level, for a short, a middling and a tall woman - the head about level, the mouth
    moving only as she speaks and her face never held open; inside the neutral envelope (G9, CLIENT 5.5) over the 32
    modes and unknown ones x struggle and sag 0 or 1 x many moments; in its device (devices.js) she sits on the bench
    and the resonator plate rests at the side of her jaw, clear of her throat and her mouth;
  * poses v2 (plan WP-19): G9 over every device pose and every registered one x the 32 modes x struggle and sag 0 or 1 x
    every kick at several ages, the figure's turn included; the arc's jolt never sags (audit E3) and no fasciculation
    moves anyone; poses registered here prove the guard (legs apart, lying undeclared - judged hold by hold -, on her side
    without a declared `curl`, a sag at the jolt are caught; a pose that throws or writes NaN leaves her standing still,
    keeping nothing it wrote before it broke, its turn off); holdGroupMath (a recline about the seated hips, the
    device's rc winning, exact zeros after), holdLying, holdSpeed and HOLD_KINDS through the registry; a registered
    pose's own checks; SEATS the same table as biomech's SEAT_DEFS (no hammock; the car's low seat);
  * the crowd agreement (CLIENT 11.3): a live woman and her crowd figure (standins.js), posed by the same hold from the
    same clock, within 2 cm at 12 joints for every v1 stand-in pose and mood at three heights;
  * the Sorting Maw keeps every solid part of it clear of her body (no feeler on her: audit A2), and nothing of the
    Memory Loom is inside her head (no needle: audit D4);
  * the Lithic Cocoon (WP-V1IMG, the content gate: no pod round her): built round women of 1.50, 1.67 and 1.92 m - slim,
    broad, in a long skirt, in a long dress - at every facing, its resin bands (hips, shins, both upper arms) reach round
    her and never pass through her (G9: her surface sampled 6 mm apart, every mesh, never inside a band's solid), lie at
    her joints' heights, keep off her chest, and round a stand-in (the crowd's figure) never enter its boxes; nothing of
    its static body (voxelised as drawn) stands in front of her middle (no shell round her) or comes within a centimetre
    of her body, her clothes, her hat or her hair, nor of the crowd's figure of her - every mode of hers, with the
    feelings that move her body at their strongest, and with her head following someone who walks round behind her (long
    hair, the widest brims - sunk back in grief, cold and pain, too - a cloak, the fullest dress, every geode grown);
    nothing of it is inside her head; her feelings changing while it holds her, the bands go with her, never through her,
    as close as before, and are fitted anew only as she moves; an empty cocoon draws its bands back into its tracks;
  * the device panel (devpanel.js) says what she is doing in the echo, the Maw and the Memory Loom in the server's words
    (captive_mind.WORDS) for every mode of hers, looked up by the mode her snapshot carries (the echo's rage as 'struggle');
  * the gear: the Thrall Crown (crownPoint at the nape), the hive mark, the throat clamp (collarPoint at the throat,
    gripPoint at the right hand); a steel collar taken off leaves no ring behind; a punishing crown brightens over a
    moment (measured over whole throbs, the same in every run: its phase is the wearer's own);
  * at work (anim 'work': the Hollow at a machine, a rescuer at a stand): standing, legs together, both hands forward at
    the work in small motions, the head bent to it - for every caste and for people;
  * a Mask's tells: the green glint only in the dark, fading slowly (never a jump), long stares between blinks; the
    glow and the crown's pulse within 2 Hz and +-22 %; the cloak turns the materials transparent and back;
  * dispose frees every geometry, material and texture a model made, and none of the shared ones;
  * entities.js: the wheel's walk in place (the speed from hold.sp), the hold hook (holdPlace every frame, null once the
    hold ends), a harrow-ship whose model the hub makes later (asked again a second later, not every frame; then updated
    every frame), never picked; a berth captive picked lying, a frame captive standing; true-form name tags in green
    with the caste.

  * every registered pose (a kind's own, pose_<key>.js): G9 with the extras its device gives it, at three heights; the jolt a
    flinch; its own `checks`, asserted; the crowd's figure within 2 cm of her;
  * the machine and her body: no solid part of any kind inside her or through her skirt, at every seat of it.

    python tests/test_hollow_people.py [--no-browser]
    ... --kind <key>[,<key>]        the last two for these kinds alone, in full (seconds, no browser)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

import clientjs                      # noqa: E402 - beside this file
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


THREE = os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")


def copy_modules(tmp, stub_models=None):
    """The browser's modules as .mjs in tmp (web/js/hollow in tmp/hollow, the arsenal's web/js/weapons in tmp/weapons),
    their imports pointed at each other and three."""
    for sub in ("", "hollow", "weapons", "kit", "fauna", "folk"):
        src = os.path.join(ROOT, "web", "js", sub)
        os.makedirs(os.path.join(tmp, sub), exist_ok=True)
        for fn in sorted(os.listdir(src)):
            if not fn.endswith(".js"):
                continue
            with open(os.path.join(src, fn), "r", encoding="utf-8") as f:
                txt = f.read()
            txt = clientjs.mjs(txt)
            with open(os.path.join(tmp, sub, fn[:-3] + ".mjs"), "w", encoding="utf-8") as f:
                txt = re.sub(r"import '(\.\.?/(?:[a-z_]+/)*[a-z_]+)\.js'", r"import '\1.mjs'", txt)     # (poses_all.js imports for effect)
                f.write(txt.replace("from 'three'", "from 'file://%s'" % THREE))
    if stub_models:
        with open(os.path.join(tmp, "models.mjs"), "w", encoding="utf-8") as f:
            f.write(stub_models.replace("from 'three'", "from 'file://%s'" % THREE))


# a page with canvases that hold pixels (the skin and face painters write and read them back)
PAGE_STUB = r"""
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} fillRect() {} drawImage() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Ctx2D(this)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
await import('./folk/index.mjs');                          // (the people as the game draws them: `new HumanModel` makes one of those)
"""

PEOPLE_JS = PAGE_STUB + r"""
const THREE = await import('three');
const P = await import('./person.mjs');
const A = await import('./hollow/alien.mjs');
const PO = await import('./hollow/poses.mjs');
const out = {};
const man = { sex: 'm', age: 36, h: 1.82, w: 80, fat: 0.18, build: 0.3, skin: '#c99a76', eye: '#4a3020', hair: '#2a2018', hairstyle: { style: 'crew' },
  face: { shoulders: 0.3 }, outfit: {}, seed: 4711, form: 'classic' };
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: { hips: 0.4, bust: 0.2 },
  outfit: {}, seed: 909, form: 'slim' };
const alienApp = (caste, extra = {}) => Object.assign({}, man, { hairstyle: { style: 'bald' }, outfit: {}, form: 'skinny', glow: '#5dff8a',
  alien: Object.assign({ form: 'true', caste, rank: 2, hue: '#5dff8a', seed: 1234, variant: null }, extra) });
const finite = (m) => Object.values(m.cur).every((v) => typeof v !== 'number' || Number.isFinite(v)) && Number.isFinite(m.headPitch) && Number.isFinite(m.headYaw);
const run = (m, s, secs, each) => { const n = Math.round(secs * 30); for (let i = 0; i < n; i++) { m.update(1 / 30, s, { worldPos: new THREE.Vector3(), dist: 4 }); if (s.hold) m.holdPlace(s.hold, 1 / 30); if (each) each(m, i); } };

// ---------------------------------------------------------------------------------------------- true forms
try {
  // (the frame a true form is grown on: person.js's own, not the people's of folk/model.js)
  const Folk = P.HumanModel.Person; P.HumanModel.Person = null; const frame = new P.HumanModel(man); P.HumanModel.Person = Folk; const human = new P.HumanModel(man);
  run(human, { anim: 'idle' }, 1);
  out.man = { H: frame.dims.H, upperArm: frame.B.upperArm, chestW: frame.B.chestW, key: frame.mat.customProgramCacheKey(), joints: Object.keys(frame.j).sort() };
  out.castes = {};
  const list = A.CASTE_NAMES.map((c) => [c, alienApp(c)]).concat([['stalker', alienApp('reaper', { variant: 'stalker' })], ['unknown', alienApp('zzz')],
    ['junk', alienApp('wright', { seed: NaN, hue: 'red', rank: 'x' })]]);
  for (const [name, app] of list) {
    const m = new P.HumanModel(app);
    run(m, { anim: 'walk', speed: 1.5, cloak: name === 'stalker' ? 1 : 0 }, 1.5);
    m.group.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(m.group);
    out.castes[name] = { H: m.dims.H, top: box.max.y, upperArm: m.B.upperArm, chestW: m.B.chestW, headK: m.j.head.scale.x, joints: Object.keys(m.j).sort(),
      pieces: m.skin.pieces.map((p) => p.name), glow: !!(m.skin.glow && m.skin.glow.texture), face: m.face.constructor.name, faceGlow: !!m.face.glowTex,
      key: m.mat.customProgramCacheKey(), faceKey: m.faceMat.customProgramCacheKey(), transparent: m.mat.transparent, cloak: m.mat.userData.uCloak.value,
      finite: finite(m), hinges: m.hinges.length };
  }
  // the shader: the glow program patches the real three.js basic shader at anchors that exist
  const glow = P.glowShadedMaterial({ map: new THREE.Texture() }, new THREE.Texture(), A.alienLook(alienApp('reaper')));
  const sh = { uniforms: {}, vertexShader: THREE.ShaderLib.basic.vertexShader, fragmentShader: THREE.ShaderLib.basic.fragmentShader };
  glow.onBeforeCompile(sh);
  out.shader = { glowMap: sh.fragmentShader.includes('texture2D( uGlowMap, vMapUv )'), light: sh.fragmentShader.includes('uniform vec3 uSunDir;'),
    decl: sh.fragmentShader.includes('uniform sampler2D uGlowMap;'), lit: sh.fragmentShader.includes('min( lit, vec3( 1.25 ) )'),
    vert: sh.vertexShader.includes('vWN = normalize'), uniforms: ['uGlowMap', 'uGlow', 'uCloak', 'uShim', 'uHue', 'uLight', 'uSunDir'].every((k) => k in sh.uniforms),
    key: glow.customProgramCacheKey() };
} catch (e) { out.castesError = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- the holds
try {
  const H = {};
  const pose = (k, hold, extra = {}, secs = 2.5) => {
    const { app, ...ex } = extra;                    // (app: another body than the woman's)
    const m = new P.HumanModel(app || woman);
    const s = Object.assign({ anim: 'idle', pose: 'hold', expr: ['scared', 0.4], hold: Object.assign({ k }, hold) }, ex);
    const tr = { elL: [], elR: [], hipLX: [], phase0: m.phase, spin: [], open: [], keys: new Set(), pitch: [], yaw: [] };
    run(m, s, secs, (mm) => { tr.elL.push(mm.cur.elL); tr.elR.push(mm.cur.elR); tr.hipLX.push(mm.cur.hipLX); tr.spin.push(mm.spinA || 0); tr.keys.add(mm.face.key);
      tr.pitch.push(mm.headPitch); tr.yaw.push(Math.abs(mm.headYaw)); });
    const c = m.cur;
    const range = (a) => Math.max(...a.slice(30)) - Math.min(...a.slice(30));
    let corr = 0; { const a = tr.elL.slice(30), b = tr.elR.slice(30), ma = a.reduce((x, y) => x + y) / a.length, mb = b.reduce((x, y) => x + y) / b.length;
      let sab = 0, saa = 0, sbb = 0; for (let i = 0; i < a.length; i++) { sab += (a[i] - ma) * (b[i] - mb); saa += (a[i] - ma) ** 2; sbb += (b[i] - mb) ** 2; } corr = sab / Math.sqrt(saa * sbb || 1); }
    const r = { lie: c.lie, rootX: m.root.rotation.x, hipLX: c.hipLX, hipRX: c.hipRX, knL: c.knL, shLX: c.shLX, shLY: c.shLY, shRY: c.shRY, shLZ: c.shLZ, shRZ: c.shRZ,
      elL: c.elL, spineX: c.spineX || 0, hipsY: m.j.hips.position.y, legLen: m.B.legLen, headPitch: m.headPitch, gx: m.group.rotation.x, gz: m.group.rotation.z,
      phase: m.phase - tr.phase0, elRange: range(tr.elL), hipRange: range(tr.hipLX), corr, spun: Math.abs(tr.spin[tr.spin.length - 1] - tr.spin[0]), finite: finite(m),
      keys: [...tr.keys], // (folk/face.js: what the face is drawn from - how open the eyes are first, how wide the mouth is open the eleventh)
      mouths: [...tr.keys].map((k) => (+k.split('|')[1].split(',')[10] < 0.25 ? 'shut' : 'o')), openings: [...tr.keys].map((k) => +k.split('|')[1].split(',')[10]), lids: [...tr.keys].map((k) => (+k.split('|')[1].split(',')[0] < 0.2 ? 1 : 0)),
      // the head over the run, once settled (after the first second): its lowest and highest pitch, its widest turn
      pitchMin: Math.min(...tr.pitch.slice(30)), pitchMax: Math.max(...tr.pitch.slice(30)), yawMax: Math.max(...tr.yaw.slice(30)) };
    // where the legs are, in metres above her soles' plane (the model stands at the origin): the lower knee, the soles
    // (the ankles: the shin's box ends there), the thighs' undersides (level thighs: the hip joint less half their depth)
    m.group.updateMatrixWorld(true);
    const wy = (j) => m.j[j].getWorldPosition(new THREE.Vector3()).y;
    Object.assign(r, { kneeY: Math.min(wy('kneeL'), wy('kneeR')), soleY: Math.max(Math.abs(wy('ankleL')), Math.abs(wy('ankleR'))),
      thighLow: wy('hips') - m.B.legD / 2 * m.s, H: m.dims.H });
    if (extra.end) { m.holdPlace(null, 0); r.after = [m.group.rotation.x, m.group.rotation.y, m.group.rotation.z, m.group.position.x, m.group.position.y, m.group.position.z]; }
    return r;
  };
  H.berth = pose('berth', { m: 'doze', ey: 0 });
  H.berthPanic = pose('berth', { m: 'panic', sg: 0.9, ey: 1 }, {}, 8);
  H.frame = pose('frame', { m: 'endure', sg: 0, sa: 0 });
  H.frameStruggle = pose('frame', { m: 'struggle', sg: 1, sa: 0 });
  H.frameSag = pose('frame', { m: 'sag', sg: 0, sa: 1 });
  H.cocoon = pose('cocoon', { m: 'claustro', sg: 0.5 });
  H.loom = pose('loom', { m: 'work' }, { crown: [0.9, 0.2] });
  H.loomResist = pose('loom', { m: 'resist' }, { crown: [1, 0.9] });
  H.memory = pose('memory', { m: 'relive', ey: 1 }, {}, 12);
  H.cradle = pose('cradle', { m: 'drift' }, { end: true });
  H.organ = pose('organ', { m: 'hum', ey: 0.6 });
  H.wheel = pose('wheel', { m: 'walk', sp: 1.3 }, { anim: 'walk', crown: [0.9, 0.3] });
  H.maw = pose('maw', { m: 'terror' });
  H.echo = pose('echo', { m: 'speak' });
  // (the echo: her own fear, crying or surprise never holds her mouth open; a short and a tall woman sit as well)
  H.echoQuiet = pose('echo', { m: 'silence' }, { expr: ['scared', 0.9] });
  H.echoCry = pose('echo', { m: 'despair', sa: 1 }, { expr: ['crying', 0.9] });
  H.echoHum = pose('echo', { m: 'hum', sg: 1 }, { expr: ['surprised', 0.9] });
  H.echoShort = pose('echo', { m: 'watch' }, { app: Object.assign({}, woman, { h: 1.5 }) });
  H.echoTall = pose('echo', { m: 'rage', sg: 1 }, { app: Object.assign({}, woman, { h: 1.92 }) });
  H.echoSeat = PO.ECHO_SEAT;
  // (a look target never lifts or turns the echo's head - someone high above her, someone at her side: the plate holds it)
  H.echoLookUp = pose('echo', { m: 'speak' }, { look: [0, 3.4, -0.5] });
  H.echoLookSide = pose('echo', { m: 'speak' }, { look: [2.5, 1.4, 0.3] });
  H.beam = pose('beam', { m: 'limp', ey: 0 });
  H.sling = pose('sling', { m: 'limp', ey: 0 }, { lead: ['u1', 3, 1], end: true });
  H.standing = (() => { const m = new P.HumanModel(woman); run(m, { anim: 'idle' }, 2); return { hipsY: m.j.hips.position.y, legLen: m.B.legLen }; })();
  // the harmless: kinds and modes nobody knows, junk numbers, a hold that is not an object
  H.odd = [];
  for (const [k, mode] of [['zzz', 'watch'], ['frame', '__proto__'], ['frame', 'constructor'], ['loom', 7], ['beam', null], ['organ', 'toString'], [7, 'struggle'], ['wheel', 'walk']]) {
    try { const r = pose(k, { m: mode, sg: 'x', sa: NaN, ey: Infinity, sp: -5 }); H.odd.push({ k: String(k), mode: String(mode), ok: r.finite, lie: r.lie }); }
    catch (e) { H.odd.push({ k: String(k), mode: String(mode), err: String(e) }); }
  }
  try { const m = new P.HumanModel(woman); run(m, { anim: 'idle', pose: 'hold', hold: 'berth' }, 1); run(m, { anim: 'idle', pose: 'hold', hold: null }, 1); H.notObject = finite(m); }
  catch (e) { H.notObject = String(e); }
  H.lying = { berth: PO.holdLying({ k: 'berth' }), cradle: PO.holdLying({ k: 'cradle' }), frame: PO.holdLying({ k: 'frame' }), proto: PO.holdLying({ k: '__proto__' }) };
  // a Display Stand's field still poses its person (display_pose.js: the arms out by the field's cur); a hold beside it is
  // ignored (the stand wins), and nothing of the Hollow's turns the figure
  { const m = new P.HumanModel(woman);
    run(m, { anim: 'idle', pose: 'display', held: 'stick', disp: { m: 'watch', sg: 0, sa: 0, ey: 1, cur: [0.5, 0.2, 10, 0] }, hold: { k: 'berth', m: 'doze' } }, 3);
    H.display = { shLZ: m.cur.shLZ, lie: m.cur.lie, hipsY: m.j.hips.position.y, legLen: m.B.legLen, held: m.heldKey, finite: finite(m) }; }
  out.holds = H;
} catch (e) { out.holdsError = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- G9: the neutral envelope
// (CLIENT 5.5) for the echo: holdPose itself, every one of the 32 modes and unknown ones x sg, sa in {0, 1} x many moments x
// a short, a middling and a tall woman - every target inside the envelope, always seated (the soles on the floor, the knees
// well above it, the thighs about level), the head never tipped back, the mouth moving only in the talking modes, never an
// open-mouthed face (EXPRS / OPEN: face.js's expressions, read by the Python side), the figure never turned
try {
  const EXPRS = /*EXPRS*/[], OPEN = new Set(/*OPEN*/[]);
  const base = () => ({ chestX: 0.01, spineX: 0, spineZ: 0, chestY: 0, chestZ: 0, shLX: 0.03, shLZ: -0.08, shRX: 0.03, shRZ: 0.08, elL: 0.22, elR: 0.22,
    wrL: 0, wrR: 0, shLY: 0, shRY: 0, hipLX: 0, hipRX: 0, knL: 0, knR: 0, anL: 0, anR: 0, hipLZ: 0, hipRZ: 0, headZ: 0, pelvisY: 0, pelvisZ: 0 });
  const outside = (p, o) => {
    const why = [];
    if (!Object.values(p).every((v) => typeof v !== 'number' || Number.isFinite(v)) || ![o.hipsY, o.lean, o.lie, o.talk, o.lids].every(Number.isFinite)) why.push('not finite');
    if (Math.abs(p.hipLZ) > 0.08 || Math.abs(p.hipRZ) > 0.08 || p.hipLZ - p.hipRZ < -0.16) why.push('legs apart');
    if (!(p.hipLX >= -0.6 && p.hipLX <= 2.4 && p.hipRX >= -0.6 && p.hipRX <= 2.4) || Math.abs(p.hipLX - p.hipRX) > 0.9) why.push('hips');
    if (!(p.knL >= -2.45 && p.knL <= 0.05 && p.knR >= -2.45 && p.knR <= 0.05)) why.push('knees');
    if (!(p.shLZ >= -0.7 && p.shLZ <= 0.2 && p.shRZ >= -0.2 && p.shRZ <= 0.7)) why.push('arms wide');
    if (!(p.shLX >= -0.6 && p.shLX <= 2.6 && p.shRX >= -0.6 && p.shRX <= 2.6)) why.push('arms');
    if ((p.spineX || 0) + (p.chestX || 0) + (o.lean || 0) < -0.75) why.push('bent over');
    if (o.lie) why.push('lying');
    return why;
  };
  const own = (t, k) => Object.prototype.hasOwnProperty.call(t, k);
  const G = { n: 0, bad: [], kneeMin: 1e9, soleMax: 0, thighOff: 0, headMin: 1e9, headMax: -1e9, talkBad: [], faceBad: [], turned: 0, faces: 0 };
  const modes = Object.keys(PO.MODES).concat(['rage', 'zzz', '__proto__', 'constructor']);
  for (const h of [1.5, 1.67, 1.92]) {
    const m = new P.HumanModel(Object.assign({}, woman, { h }));
    const S = m.s, B = m.B;
    for (const mode of modes) for (const sg of [0, 1]) for (const sa of [0, 1]) for (const t of [0, 0.37, 1.3, 2.9, 7.7, 15.1, 33.3, 61.9]) {
      m.t = t;
      const p = base(), hold = { k: 'echo', m: mode, sg, sa };
      const o = PO.holdPose(m, p, { anim: 'idle', pose: 'hold', expr: ['scared', 0.8], hold }, hold, 1 / 30);
      G.n++;
      const why = outside(p, o);
      if (why.length && G.bad.length < 12) G.bad.push([h, mode, sg, sa, t, why.join(' ')]);
      const knee = (o.hipsY - B.thighLen * Math.cos(Math.min(p.hipLX, p.hipRX))) * S;
      const sole = Math.max(Math.abs(o.hipsY - B.thighLen * Math.cos(p.hipLX) - B.shinLen * Math.cos(p.hipLX + p.knL)),
        Math.abs(o.hipsY - B.thighLen * Math.cos(p.hipRX) - B.shinLen * Math.cos(p.hipRX + p.knR))) * S;
      G.kneeMin = Math.min(G.kneeMin, knee); G.soleMax = Math.max(G.soleMax, sole);
      G.thighOff = Math.max(G.thighOff, Math.abs(p.hipLX - Math.PI / 2), Math.abs(p.hipRX - Math.PI / 2));
      G.headMin = Math.min(G.headMin, p.headX || 0); G.headMax = Math.max(G.headMax, p.headX || 0);
      const talk = own(PO.MODES, mode) ? PO.MODES[mode].talk || 0 : 0;
      if (o.talk !== talk && G.talkBad.length < 8) G.talkBad.push([mode, o.talk]);
      if (t === 0 && sg === 0 && sa === 0) {
        for (const ex of EXPRS.concat([null, 'nonsense'])) {
          const sx = ex === null ? null : [ex, 0.9];
          const q = PO.holdPose(m, base(), { anim: 'idle', pose: 'hold', expr: sx, hold }, hold, 1 / 30);
          const face = q.expr || sx || ['neutral', 0];              // (as person.js picks it: the pose's face, else her own)
          G.faces++;
          if (OPEN.has(face[0]) && G.faceBad.length < 8) G.faceBad.push([mode, ex, face[0]]);
        }
        PO.holdGroup(m, hold, 1 / 30);
        if (m.group.rotation.x || m.group.rotation.z || m.group.position.y) G.turned++;
      }
    }
  }
  out.g9 = G;
} catch (e) { out.g9Error = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- at work (anim 'work')
try {
  const W = {};
  const workPose = (app, anim = 'work') => {
    const m = new P.HumanModel(app);
    const tr = { shLX: [], elL: [], elR: [] };
    run(m, { anim }, 3, (mm) => { tr.shLX.push(mm.cur.shLX); tr.elL.push(mm.cur.elL); tr.elR.push(mm.cur.elR); });
    const c = m.cur, rng = (a) => Math.max(...a.slice(30)) - Math.min(...a.slice(30));
    return { shLX: c.shLX, shRX: c.shRX, shLZ: c.shLZ, shRZ: c.shRZ, elL: c.elL, elR: c.elR, hipLX: c.hipLX, hipRX: c.hipRX, knL: c.knL, knR: c.knR,
      lie: c.lie || 0, headX: c.headX || 0, elRange: Math.max(rng(tr.elL), rng(tr.elR)), shRange: rng(tr.shLX), finite: finite(m) };
  };
  for (const [name, app] of [['wright', alienApp('wright')], ['keeper', alienApp('keeper')], ['drone', alienApp('drone')], ['woman', woman], ['man', man]]) {
    W[name] = workPose(app);
    W[name].idle = workPose(app, 'idle');            // (a caste's own stance - a Drone's crouch - is its idle one too)
  }
  out.work = W;
} catch (e) { out.workError = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- the gear
try {
  const G = {};
  const m = new P.HumanModel(woman);
  run(m, { anim: 'idle', crown: [0.9, 0.2], mark: 1, lead: ['u3', 3, 0] }, 1);
  m.group.updateMatrixWorld(true);
  const head = m.j.head.getWorldPosition(new THREE.Vector3());
  const cp = m.crownPoint(new THREE.Vector3()), kp = m.collarPoint(new THREE.Vector3()), gp = m.gripPoint(new THREE.Vector3());
  const hand = m.j.elbowR.localToWorld(new THREE.Vector3(0, -m.B.lowerArm, 0));
  G.on = { crown: !!m.crown, mark: m.markKind, clamp: !!m.clamp, crownBehind: cp.z - head.z, crownBelow: cp.y - head.y - 0.2, collarFront: kp.z - head.z, collarY: kp.y - head.y,
    grip: gp.distanceTo(hand), gripSide: gp.x };
  run(m, { anim: 'idle', mark: 2 }, 0.2);
  G.off = { crown: !!m.crown, crownPoint: m.crownPoint(new THREE.Vector3()), mark: m.markKind, clamp: !!m.clamp, collarPoint: m.collarPoint(new THREE.Vector3()) };
  m.setCollar(true); const steel = !!m.collarPoint(new THREE.Vector3()); m.setCollar(false);
  G.collar = { steel, after: m.collarPoint(new THREE.Vector3()) };
  // the crown's light: a punishment brightens it over a moment (no jump); its throb within 2 Hz and +-22 %
  // (the level before and after is a mean over whole throbs - 3 s, more than a cycle of the slowest throb - so where in its
  //  cycle a sample falls cannot decide it; the phase is the person's own, so a second run is the same to the last value)
  const crownRun = () => {
    const c = new P.HumanModel(woman);
    const before = [], op = [];
    run(c, { anim: 'idle', crown: [0.9, 0] }, 3, (mm) => before.push(mm.crown.userData.glow.opacity));
    run(c, { anim: 'idle', crown: [0.9, 1] }, 6, (mm) => op.push(mm.crown.userData.glow.opacity));
    return { before, op };
  };
  const { before, op } = crownRun(), again = crownRun();
  const late = op.slice(90);
  const avg = (a) => a.reduce((x, y) => x + y, 0) / a.length;
  let jumps = 0; for (let i = 1; i < op.length; i++) jumps = Math.max(jumps, Math.abs(op[i] - op[i - 1]));
  jumps = Math.max(jumps, Math.abs(op[0] - before[before.length - 1]));
  let cross = 0; const mean = avg(late); for (let i = 1; i < late.length; i++) if ((late[i] - mean) * (late[i - 1] - mean) < 0) cross++;
  G.pulse = { maxStep: jumps, hz: cross / 2 / (late.length / 30), amp: (Math.max(...late) - Math.min(...late)) / 2 / mean, first: op[0], last: op[op.length - 1],
    before: avg(before), after: mean, rise1s: avg(op.slice(0, 30)), same: JSON.stringify(op) === JSON.stringify(again.op) && JSON.stringify(before) === JSON.stringify(again.before) };
  out.gear = G;
} catch (e) { out.gearError = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- tells, glow, cloak
try {
  const T = {};
  const maskApp = Object.assign({}, man, { mask: { tell: 0.8 } });
  const glint = (light) => {
    const m = new P.HumanModel(maskApp);
    m.setLight(light);
    let mx = 0, step = 0, last = 0;
    for (let i = 0; i < 60 * 90; i++) {
      m.update(1 / 60, { anim: 'idle' }, { worldPos: new THREE.Vector3(), dist: 4 });
      const o = m.glint && m.glint.visible ? m.glint.userData.dot.opacity : 0;
      mx = Math.max(mx, o); step = Math.max(step, Math.abs(o - last)); last = o;
    }
    return { max: mx, step };
  };
  T.night = glint(0.15); T.dark = glint(0.06); T.day = glint(1.0); T.room = glint(0.6);
  // blinks: long stares, then a slow blink or a flutter
  const tl = new A.MaskTells(77, 0.8);
  let closedAt = [], wasOpen = true;
  for (let i = 0; i < 60 * 240; i++) { const r = tl.step(1 / 60); const shut = r.open < 0.5; if (shut && wasOpen) closedAt.push(i / 60); wasOpen = !shut; }
  const gaps = []; for (let i = 1; i < closedAt.length; i++) gaps.push(closedAt[i] - closedAt[i - 1]);
  T.blinks = { n: closedAt.length, longGaps: gaps.filter((g) => g > 4).length, quick: gaps.filter((g) => g < 0.4).length };
  // a true form's glowing eyes: the same long stares, but never a flutter (a flicker of light)
  const tt = new A.MaskTells(77, 0.2, { flutter: false });
  closedAt = []; wasOpen = true;
  for (let i = 0; i < 60 * 240; i++) { const r = tt.step(1 / 60); const shut = r.open < 0.5; if (shut && wasOpen) closedAt.push(i / 60); wasOpen = !shut; }
  const tg = []; for (let i = 1; i < closedAt.length; i++) tg.push(closedAt[i] - closedAt[i - 1]);
  T.trueBlinks = { n: closedAt.length, quick: tg.filter((g) => g < 2).length };
  // a person's blinks stay as they were (every few seconds)
  const hm = new P.HumanModel(man); let hb = 0, hw = true;
  for (let i = 0; i < 60 * 60; i++) { hm.update(1 / 60, { anim: 'idle' }, {}); const shut = +hm.face.key.split('|')[1].split(',')[0] < 0.3; if (shut && hw) hb++; hw = !shut; }
  T.humanBlinks = hb;
  // the true form's glow: a slow breath within +-22 % and 2 Hz
  const al = new P.HumanModel(alienApp('reaper'));
  const g = [];
  for (let i = 0; i < 60 * 20; i++) { al.update(1 / 60, { anim: 'idle' }, {}); g.push(al.mat.userData.uGlow.value); }
  const gm = g.reduce((a, b) => a + b) / g.length; let gc = 0; for (let i = 1; i < g.length; i++) if ((g[i] - gm) * (g[i - 1] - gm) < 0) gc++;
  T.glow = { amp: (Math.max(...g) - Math.min(...g)) / 2 / gm, hz: gc / 2 / 20 };
  // the cloak: transparent while cloaked (a program switch: needsUpdate), opaque again after
  const st = new P.HumanModel(alienApp('reaper', { variant: 'stalker' }));
  const v0 = st.mat.version;
  run(st, { anim: 'idle', cloak: 1 }, 3);
  T.cloak = { on: st.mat.transparent && st.faceMat.transparent, value: st.mat.userData.uCloak.value, depthWrite: st.mat.depthWrite, bumped: st.mat.version > v0, shim: st.mat.userData.uShim.value };
  run(st, { anim: 'idle', cloak: 0 }, 4);
  T.cloak.offAgain = !st.mat.transparent && st.mat.userData.uCloak.value === 0 && st.mat.depthWrite;
  const hu = new P.HumanModel(woman); run(hu, { anim: 'idle', cloak: 1 }, 1); T.humanCloak = hu.mat.transparent;
  out.tells = T;
} catch (e) { out.tellsError = String(e.stack || e); }

// ---------------------------------------------------------------------------------------------- dispose
try {
  const freed = new Set();
  for (const C of [THREE.BufferGeometry, THREE.Material, THREE.Texture]) {
    const f = C.prototype.dispose;
    C.prototype.dispose = function () { freed.add(this); return f.call(this); };
  }
  const D = {};
  for (const [name, app, s] of [['alien', alienApp('cantor'), { anim: 'idle', cloak: 0.5 }], ['captive', woman, { anim: 'idle', pose: 'hold', hold: { k: 'frame', m: 'endure' }, crown: [1, 1], mark: 1, lead: ['u', 3, 0] }],
    ['mask', Object.assign({}, man, { mask: { tell: 1 } }), { anim: 'idle' }]]) {
    const m = new P.HumanModel(app);
    m.setLight(0.1);
    if (m.tells) { m.tells.nextGlint = 0; m.tells.nextBlink = 1e9; }
    run(m, s, 2);
    const own = new Set(), shared = new Set();
    const tex = (t) => { if (t && t.isTexture) (t.isShared ? shared : own).add(t); };
    m.group.traverse((o) => {
      if (o.geometry) (o.geometry.userData.shared ? shared : own).add(o.geometry);
      for (const mt of o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []) {
        own.add(mt); tex(mt.map);
        for (const u of Object.values(mt.userData || {})) if (u && u.value && u.value.isTexture) tex(u.value);
      }
    });
    tex(m.face.tex); tex(m.face.glowTex); tex(m.skin.texture); if (m.skin.glow) tex(m.skin.glow.texture);
    m.dispose();
    D[name] = { own: own.size, leaked: [...own].filter((o) => !freed.has(o)).map((o) => o.type || o.constructor.name), shared: shared.size,
      sharedFreed: [...shared].filter((o) => freed.has(o)).length, glint: !!m.glint };
  }
  out.dispose = D;
} catch (e) { out.disposeError = String(e.stack || e); }
console.log(JSON.stringify(out));
"""

# The echo, the Maw and the Memory Loom drawn round a woman posed by poses.js (devices.js with a stand-in world, as the
# game has them: her place the server's Kind.body_at, the device's facing hers): where the echo's plate rests on her head and
# its bench under her, how near the Maw's solid parts come to her body, and whether anything of the Memory Loom is inside
# her head. The page's canvases take any drawing call (the devices' pictures and the skin painter draw into them).
DEVICES_JS = r"""
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} fillRect() {} drawImage() {} }
const LENIENT = { get: (t, k) => (k in t ? t[k] : () => {}) };
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), LENIENT)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import('three');
const P = await import('./person.mjs');
const { DeviceVisuals } = await import('./hollow/devices.mjs');
const out = {};
try {
  const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' },
    face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
  // ---- a stand-in world: a deck floor, the three anchors with their tiles
  const NAMES = ['air', 'hollow_deck', 'hdev_echo', 'hdev_maw', 'hdev_memory'];
  const reg = { blocks: NAMES.map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: name === 'hdev_memory' ? 'chair' : 'carpet' })) };
  const H = 192, Y = 40, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
  const chunks = new Map();
  const chunkOf = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }); return chunks.get(k); };
  const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz),
    get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: (x, y, z) => (at(x, z) ? at(x, z).meta[idx(x, y, z)] : 0),
    getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
  const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null },
    player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
  const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  const people = [];
  const place = (kind, x, z, f, up, mode, st, app = woman, id = 'p_' + kind, more = {}) => {
    for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) chunkOf(x + dx, z + dz).ids[idx(x + dx, Y - 1, z + dz)] = 1;
    const c = chunkOf(x, z), i = idx(x, Y, z);
    c.ids[i] = NAMES.indexOf('hdev_' + kind); c.meta[i] = f;
    c.tiles[String(i)] = { type: 'hdev', kind, dev: 'h1:' + kind, v: 1, f, occ: [id], pw: 1, st, cfg: {} };
    const model = new P.HumanModel(app), obj = new THREE.Group();
    obj.add(model.group);
    obj.position.set(x + 0.5, Y + up, z + 0.5);
    obj.rotation.y = Math.atan2(-DIRS[f][0], -DIRS[f][1]);          // (Kind.body_at: facing the device's way)
    game.scene.add(obj);
    const e = { id, model, obj, last: { name: 'Mara', hold: Object.assign({ k: kind, m: mode, at: [x, Y, z], s: 0, f }, more) } };
    game.entities.map.set(e.id, e);
    people.push(e);
    return e;
  };
  // the echo: a woman of 1.50, 1.67 and 1.92 m in every mode her snapshot carries, each with the mind's struggle and sag
  // for it and the struggle and the despair at their worst (ECHO_MODES, from captive_mind), facing two ways in turn - all
  // within the devices' full detail of the camera below
  const ECHO_MODES = /*ECHO_MODES*/[];
  const EC = [];
  for (const h of [1.5, 1.67, 1.92]) for (const [md, sg, sa] of ECHO_MODES) {
    const i = EC.length, x = 4 + 6 * (i % 8), z = 16 + 8 * Math.floor(i / 8), f = 1 + (i % 2);
    const e = place('echo', x, z, f, 0.0625, md, { on: 1 }, Object.assign({}, woman, { h }), 'p_echo' + i, { sg, sa });
    EC.push({ e, x, z, h, md, sg, sa, f, r: { slab: null, visible: true, pMin: [1e9, 1e9, 1e9], pMax: [-1e9, -1e9, -1e9], toMouth: 1e9, toThroat: 1e9,
      inside: 0, n: 0, deep: -1e9, thigh: 0, soles: 0, hipIn: 1e9, shin: 0 } });
  }
  const M = place('maw', 20, 8, 0, 0.0625, 'terror', { busy: true });
  const L = place('memory', 32, 8, 2, 0.5, 'relive', { on: 1, img: ['town', 'face'] });
  const L2 = place('memory', 44, 8, 3, 0.5, 'despair', { on: 1 }, Object.assign({}, woman, { h: 1.5 }));
  const D = new DeviceVisuals(game, null);
  for (const c of chunks.values()) D.onChunk(c);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(26, Y + 2, 20); cam.lookAt(26, Y + 1, 8); cam.updateMatrixWorld();
  const step = (n) => {
    for (let i = 0; i < n; i++) {
      for (const e of people) e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold: e.last.hold }, { worldPos: e.obj.position, dist: 6 });
      D.update(1 / 30, cam);
    }
    game.scene.updateMatrixWorld(true);
  };
  step(90);
  // every vertex of a device's solid parts (lit materials: static, living, instanced), in the world
  const solids = new Set(['chitin', 'bone', 'flesh', 'metal', 'sinew', 'throat', 'resin'].map((k) => D.S.m[k]));
  const vertsIn = (roots, fn) => {
    const Mx = new THREE.Matrix4(), I = new THREE.Matrix4(), q = new THREE.Vector3();
    for (const root of roots) root.traverse((o) => {
      if (!o.isMesh || !o.visible || !solids.has(o.material)) return;
      const pos = o.geometry.attributes.position, n = o.isInstancedMesh ? o.count : 1;
      for (let k = 0; k < n; k++) {
        if (o.isInstancedMesh) { o.getMatrixAt(k, I); Mx.multiplyMatrices(o.matrixWorld, I); } else Mx.copy(o.matrixWorld);
        for (let i = 0; i < pos.count; i++) fn(q.fromBufferAttribute(pos, i).applyMatrix4(Mx), o);
      }
    });
  };
  const verts = (vis, fn) => vertsIn([vis.grp, vis.att], fn);
  // vertices inside her head (its box in its own frame, skin pixels) deeper than `lim`: for the Memory Loom a graze, 0.6 px,
  // 3 cm (the hair's layer is 0.25 px, and a box head's top corners - a round head has none - reach its halo, which rests on
  // her hair there: 0.35-0.4 px at the worst of a 'relive' head's turn; a finger or a needle into her head goes 1.5 px and
  // more); for the echo's cistern, which only rests a plate beside her jaw, the hair's layer itself
  const inHead = (e, vis, lim = 0.6) => {
    const h = new THREE.Vector3(), hj = e.model.j.head; let n = 0, all = 0, deep = 0;
    verts(vis, (q) => { all++; h.copy(q); hj.worldToLocal(h); const d = Math.min(4 - Math.abs(h.x), h.y, 8 - h.y, 4 - Math.abs(h.z)); if (d > lim) n++; deep = Math.max(deep, d); });
    return [n, all, deep];
  };
  // ---- the echo, every case: where the plate is on her head, how near it and its arm come to her mouth and her throat,
  // anything of the cistern inside her head; the bench under her - its top, its slab (the bone within 3 cm of the top) in
  // her own frame: her hips over it, her shins clear of it, her thighs on its top, her soles on the carpet
  const v = new THREE.Vector3(), hl = new THREE.Vector3(), ql = new THREE.Vector3();
  const echoAt = (c) => {
    const vis = D.devAt(c.x, Y, c.z).vis, j = c.e.model.j, mm = c.e.model, o = c.e.obj, r = c.r;
    if (!r.slab) {
      let top = -1e9;
      verts(vis, (q, ob) => { if (ob.material === D.S.m.bone) top = Math.max(top, q.y); });
      const s = [1e9, -1e9, 1e9, -1e9];
      verts(vis, (q, ob) => { if (ob.material !== D.S.m.bone || q.y < top - 0.03) return; ql.copy(q); o.worldToLocal(ql);
        s[0] = Math.min(s[0], ql.x); s[1] = Math.max(s[1], ql.x); s[2] = Math.min(s[2], ql.z); s[3] = Math.max(s[3], ql.z); });
      Object.assign(r, { slab: s, benchTop: top - Y, topL: top - o.position.y });
    }
    r.visible = r.visible && vis.plate.visible && vis.arm.visible;
    hl.copy(vis.plate.getWorldPosition(v)); j.head.worldToLocal(hl);
    for (let i = 0; i < 3; i++) { r.pMin[i] = Math.min(r.pMin[i], hl.getComponent(i)); r.pMax[i] = Math.max(r.pMax[i], hl.getComponent(i)); }
    const mouth = j.head.localToWorld(new THREE.Vector3(0, 1.25, -4.1)), throat = j.head.localToWorld(new THREE.Vector3(0, -0.6, -1.7));
    vertsIn([vis.att], (q, ob) => { if (ob.material !== D.S.m.chitin) return; r.toMouth = Math.min(r.toMouth, q.distanceTo(mouth)); r.toThroat = Math.min(r.toThroat, q.distanceTo(throat)); });
    const [n, all, deep] = inHead(c.e, vis, 0.25);
    r.inside = Math.max(r.inside, n); r.n = all; r.deep = Math.max(r.deep, deep);
    r.thigh = Math.max(r.thigh, Math.abs(j.hips.getWorldPosition(v).y - Y - mm.B.legD / 2 * mm.s - r.benchTop));
    r.soles = Math.max(r.soles, Math.abs(j.ankleL.getWorldPosition(v).y - Y - 0.0625), Math.abs(j.ankleR.getWorldPosition(v).y - Y - 0.0625));
    const loc = (jn) => o.worldToLocal(j[jn].getWorldPosition(new THREE.Vector3()));
    const hp = loc('hips'), [x0, x1, z0, z1] = r.slab;
    r.hipIn = Math.min(r.hipIn, hp.x - x0, x1 - hp.x, hp.z - z0, z1 - hp.z);
    for (const [kn, an] of [['kneeL', 'ankleL'], ['kneeR', 'ankleR']]) {
      const k = loc(kn), a = loc(an);
      for (let t = 0; t <= 10; t++) {
        const px2 = k.x + (a.x - k.x) * t / 10, py = k.y + (a.y - k.y) * t / 10, pz = k.z + (a.z - k.z) * t / 10;
        if (px2 > x0 && px2 < x1 && pz > z0 && pz < z1 && py < r.topL && py > r.topL - 0.09) r.shin++;
      }
    }
  };
  // ---- the Maw: the nearest of its solid parts to her body (her trunk and limbs as lines from joint to joint); the Memory
  // Loom: anything of it inside her head (a middling and a short woman); the echo as above - each the worst of twelve
  // moments over two seconds (a body's own clock starts anywhere: her motion at every phase of the mode's)
  const ab = new THREE.Vector3(), ap = new THREE.Vector3();
  const dseg = (q, a, b) => { ab.subVectors(b, a); const t = Math.max(0, Math.min(1, ap.subVectors(q, a).dot(ab) / Math.max(1e-9, ab.lengthSq()))); return ap.copy(a).addScaledVector(ab, t).distanceTo(q); };
  const mj = M.model.j, B = M.model.B, w = (jn, x = 0, y = 0, z = 0) => mj[jn].localToWorld(new THREE.Vector3(x, y, z));
  out.maw = { near: 1e9, what: '', n: 0 };
  out.memory = [[L, 32], [L2, 44]].map(([e, x]) => ({ e, x, H: e.model.dims.H, inside: 0, n: 0, deep: 0 }));
  for (let r = 0; r < 12; r++) {
    if (r) step(5);
    const body = [[w('hips'), w('chest')], [w('chest'), w('head', 0, 8, 0)], [w('shoulderL'), w('elbowL')], [w('elbowL'), w('elbowL', 0, -B.lowerArm, 0)],
      [w('shoulderR'), w('elbowR')], [w('elbowR'), w('elbowR', 0, -B.lowerArm, 0)], [w('hipL'), w('kneeL')], [w('kneeL'), w('ankleL')], [w('hipR'), w('kneeR')], [w('kneeR'), w('ankleR')]];
    let mn = 0;
    verts(D.devAt(20, Y, 8).vis, (q, o) => { mn++; for (const [a, b] of body) { const d = dseg(q, a, b); if (d < out.maw.near) { out.maw.near = d; out.maw.what = (o.isInstancedMesh ? 'instanced ' : '') + (o.name || o.geometry.type); } } });
    out.maw.n = mn;
    for (const me of out.memory) { const [n, all, deep] = inHead(me.e, D.devAt(me.x, Y, 8).vis); me.inside = Math.max(me.inside, n); me.n = all; me.deep = Math.max(me.deep, deep); }
    for (const c of EC) echoAt(c);
  }
  for (const me of out.memory) delete me.e;
  out.echo = EC.map((c) => Object.assign({ h: c.h, md: c.md, sg: c.sg, sa: c.sa, f: c.f }, c.r));
  out.errors = [...D._errs.keys()];
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""

# The Lithic Cocoon round person.js's women, posed by poses.js through their hold as the game has them (the content gate:
# no person enclosed in a sac or pod, no shell round her - the coordinator's decision on WP-18's note 12; G9: the bands
# never through her at any height 1.50-1.92 m): women of 1.50, 1.67 and 1.92 m - slim, broad, in a long skirt, in a long
# dress - in cocoons at every facing (A); the same heights in every mode a cocoon captive's snapshot carries (B); the body
# language that snapshot carries with them - fear, anxiety, sadness, shame and boredom at their strongest, in the modes
# they come with, on women of every build and outfit, braided, a long curtain of hair, a high ponytail, twin tails (E); more
# hairstyles bowed in despair (H); one empty cocoon; and stand-ins (the crowd's figure, long back hair) in the modes the
# crowd shows them (S). Measured on the rendered geometry: her surface (every triangle of every mesh she has, clipped to
# each band's height and sampled 6 mm apart) against each band's solid (the ribbon as written, segment by segment: the
# convex prism between two of its rings); how near each band comes to her front; anything of a band across her chest; the
# bands' heights against her joints; her whole surface and a stand-in's boxes (sampled 8 mm apart, through two seconds of
# her mode) against the cocoon's static body as drawn (every part of kindDef('cocoon').parts(1) and its veins, voxelised
# 5 mm a side and grown by a voxel; its crystals as grown); the cocoon's solid parts (its static body, the bands, the geodes)
# against her head through two seconds of every mode; how far forward its static body comes; the empty cocoon's bands.
COCOON_JS = r"""
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} fillRect() {} drawImage() {} }
const LENIENT = { get: (t, k) => (k in t ? t[k] : () => {}) };
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), LENIENT)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import('three');
const P = await import('./person.mjs');
await import('./folk/index.mjs');                          // (her as the game draws her: `new HumanModel` makes one of those)
const { setReg } = await import('./reg.mjs');
const { DeviceVisuals, cocoonBands, kindDef } = await import('./hollow/devices.mjs');
const { Figure, parseLook, lookString } = await import('./hollow/standins.mjs');
setReg({ clothes: /*CLOTHES*/{} });
const out = {};
try {
  // (always dressed, as whoever a hive holds is: shirt, trousers and boots under whatever else a case has her wear)
  const WORN = { outer_top: { k: 'clothes:button_shirt', col: '#8a8478' }, outer_bottom: { k: 'clothes:work_trousers', col: '#4a4a52' }, feet_outer: { k: 'clothes:work_boots', col: '#3a2e24' } };
  const wearing = (o) => { const r = Object.assign({}, WORN, o), t = r.outer_top.k; if (/dress|gown/.test(t) && !(o && o.outer_bottom)) delete r.outer_bottom; return r; };
  const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' },
    face: { hips: 0.4, bust: 0.2 }, outfit: wearing(), seed: 909, form: 'slim' };
  const LOOKS = { slim: {}, broad: { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, hairstyle: { style: 'long_straight' } },
    skirt: { outfit: wearing({ outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, outer_top: { k: 'clothes:blouse', col: '#d8d0c0' } }) },
    dress: { outfit: wearing({ outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } }) } };
  const NAMES = ['air', 'hollow_deck', 'hdev_cocoon'];
  const reg = { blocks: NAMES.map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: 'carpet' })) };
  const H = 192, Y = 40, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
  const chunks = new Map();
  const chunkOf = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }); return chunks.get(k); };
  const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz),
    get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: (x, y, z) => (at(x, z) ? at(x, z).meta[idx(x, y, z)] : 0),
    getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
  const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null },
    player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
  const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  const people = [];
  const place = (x, z, f, app, md, sg, sa, id, lk, em, st) => {
    for (let dx = -2; dx <= 2; dx++) for (let dz = -2; dz <= 2; dz++) chunkOf(x + dx, z + dz).ids[idx(x + dx, Y - 1, z + dz)] = 1;
    const c = chunkOf(x, z), i = idx(x, Y, z);
    c.ids[i] = 2; c.meta[i] = f;
    c.tiles[String(i)] = { type: 'hdev', kind: 'cocoon', dev: 'h1:cocoon:' + (id || 'empty'), v: 1, f, occ: [app || lk ? id : null], pw: 1, st: st || { grow: 0.7, cr: 7 }, cfg: {} };
    if (lk) c.tiles[String(i)].lk = [lk];
    if (!app) return null;
    const model = new P.HumanModel(app), obj = new THREE.Group();
    obj.add(model.group);
    obj.position.set(x + 0.5, Y + 0.0625, z + 0.5);                // (Kind.body_at: upright on the anchor's carpet, facing its way)
    obj.rotation.y = Math.atan2(-DIRS[f][0], -DIRS[f][1]);
    game.scene.add(obj);
    const e = { id, model, obj, em: em || null, last: { name: 'Mara', hold: { k: 'cocoon', m: md, at: [x, Y, z], s: 0, f, sg, sa } } };
    game.entities.map.set(id, e);
    people.push(e);
    return e;
  };
  const dress = (base, h, look, hair) => { const a = Object.assign({}, base, { h }, LOOKS[look] || {}); if (hair) a.hairstyle = { style: hair }; return a; };
  // A: every height and look, four facings; B: every height in every mode; E: the body language in its modes; H: more
  // hairstyles bowed in despair; G: her gaze turned to the side, long hair and wide hats; C: her state changing after the
  // bands are fitted; an empty cocoon; S: stand-ins
  const A = [], B = [], E = [], HS = [], G = [], C = [];
  let n = 0;
  for (const h of [1.5, 1.67, 1.92]) for (const look of Object.keys(LOOKS)) {
    const x = 4 + 4 * (n % 14), z = 8, f = n % 4, app = Object.assign({}, woman, { h }, LOOKS[look]);
    A.push({ e: place(x, z, f, app, 'endure', 0, 0, 'ca' + n), x, z, f, h, look });
    n++;
  }
  const MODES = /*COCOON_MODES*/[];
  const SGSA = {};
  for (const [md, sg, sa] of MODES) if (!SGSA[md]) SGSA[md] = [sg, sa];
  n = 0;
  for (const h of [1.5, 1.67, 1.92]) for (const [md, sg, sa] of MODES) {
    const x = 4 + 4 * (n % 14), z = 13 + 5 * Math.floor(n / 14), f = (n + 1) % 4;
    B.push({ e: place(x, z, f, Object.assign({}, woman, { h }), md, sg, sa, 'cb' + n), x, z, f, h, md, sg, sa, inside: 0, deep: -1e9 });
    n++;
  }
  const EM = [['fear', 'call', 'slim', 'braid'], ['fear', 'claustro', 'broad', 'long_straight'], ['fear', 'call', 'skirt', 'high_ponytail'],
    ['anxiety', 'call', 'broad', 'long_straight'], ['anxiety', 'claustro', 'slim', 'braid'], ['sadness', 'despair', 'slim', 'braid'],
    ['sadness', 'limp', 'broad', 'long_straight'], ['sadness', 'endure', 'dress', 'twin_tails'], ['shame', 'despair', 'skirt', 'high_ponytail'],
    ['boredom', 'endure', 'broad', 'long_straight'], ['boredom', 'despair', 'slim', 'braid']];
  n = 0;
  for (const h of [1.5, 1.67, 1.92]) for (const [emo, md, look, hair] of EM) {
    const x = 4 + 4 * (n % 14), z = 28 + 5 * Math.floor(n / 14), f = (n + 2) % 4, [sg, sa] = SGSA[md] || [0, 0];
    E.push({ e: place(x, z, f, dress(woman, h, look, hair), md, sg, sa, 'ce' + n, null, [emo, 1.0]), x, z, f, h, md, look: look + ' ' + hair, em: emo, inside: 0, deep: -1e9 });
    n++;
  }
  n = 0;
  for (const h of [1.5, 1.92]) for (const hair of ['ponytail', 'side_ponytail', 'twin_braids', 'hime', 'long_waves', 'bun_sticks', 'space_buns']) {
    const x = 4 + 4 * (n % 14), z = 43 + 5 * Math.floor(n / 14), f = (n + 3) % 4, [sg, sa] = SGSA.despair || [0, 0];
    HS.push({ e: place(x, z, f, dress(woman, h, n % 2 ? 'broad' : 'slim', hair), 'despair', sg, sa, 'ch' + n, null, ['sadness', 1.0]), x, z, f, h, md: 'despair',
      look: hair, em: 'sadness', inside: 0, deep: -1e9 });
    n++;
  }
  // G: her gaze on someone who walks round behind her from one side to the other in two seconds (the snapshot's `look`: a
  // head turns 1.22 rad each way, bows 0.6 and tips back 0.5 toward them): low at her feet, level with her eyes, or up on a
  // catwalk, with the feeling she shows - her hair swings out to the side past the towers' edges and the arm clamps, a wide
  // brim's corners sweep 0.76 m round the tallest woman's head and drop behind her as she looks up. Long hair of every kind
  // (every second one already turned to them when the bands are fitted), then the widest hats of the wardrobe, a hooded
  // cloak and the fullest dress on the broadest build; every geode grown as far as it grows.
  const GZ = [['sadness', 'despair', 0.6], [null, 'endure', 0.6], ['pride', 'plead', -0.5], ['sadness', 'muffled', 0.15]];
  const BROADEST = { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: -1.2, thighs: 1.5, leg_ratio: -1.5 } };
  const GC = [];
  n = 0;
  for (const h of [1.5, 1.92]) for (const hair of ['twin_braids', 'braid', 'twin_tails', 'long_straight', 'side_ponytail', 'warrior_braid', 'ponytail', 'long_loose']) for (let q = 0; q < 2; q++) {
    const [emo, md, pitch] = GZ[(n + (n >> 2)) % 4];
    GC.push({ h, md, emo, pitch, early: q === 1, what: hair + (q ? ' (turned when fitted)' : ''), app: dress(woman, h, n % 3 === 2 ? 'broad' : 'slim', hair) });
    n++;
  }
  for (const h of [1.5, 1.92]) for (const [slot, item, hair, look, pitches] of [['hat', 'sun_hat', 'long_straight', 'slim', [-0.5, 0.15]], ['hat', 'sou_wester', 'bob', 'broad', [-0.5, 0.15]],
    ['hat', 'straw_hat', 'braid', 'slim', [-0.5, 0.6]], ['hat', 'fedora', 'bob', 'slim', [0.15]], ['jacket', 'elder_hooded_cloak', 'twin_braids', 'broad', [0.6]], ['outer_top', 'maid_dress', 'ponytail', '', [0.15]]]) for (const pitch of pitches) {
    const app = Object.assign(dress(look ? woman : Object.assign({}, woman, BROADEST), h, look, hair), { outfit: wearing({ [slot]: { k: 'clothes:' + item, col: '#5a4a3a' } }) });
    GC.push({ h, md: pitch < 0 ? 'plead' : 'endure', emo: pitch < 0 ? 'pride' : null, pitch, early: n % 2 === 1, what: item + ' ' + hair, app });
    n++;
  }
  // (the widest hats again, on a woman who looks up while grief, cold and pain, each alone or all at once, sink her back: her
  // brim then drops furthest behind her, 0.94 m back and as low as her shoulder blades)
  for (const [h, item, hair, look, emo, md, hurt] of [[1.5, 'sun_hat', 'long_straight', 'slim', 'grief', 'endure', 1], [1.5, 'sou_wester', 'bob', 'broad', 'sadness', 'despair', 0], [1.67, 'sou_wester', 'braid', 'slim', 'grief', 'plead', 1],
    [1.67, 'straw_hat', 'twin_tails', 'broad', null, 'call', 1], [1.8, 'sun_hat', 'ponytail', 'slim', 'grief', 'endure', 1], [1.92, 'sou_wester', 'bob', 'broad', 'grief', 'endure', 1], [1.92, 'sun_hat', 'long_waves', 'slim', 'sadness', 'despair', 0],
    [1.92, 'straw_hat', 'twin_braids', 'slim', 'grief', 'call', 1],
    // (and in the restless modes, where a brim swings widest: in a panic, calling, listening; the tallest hat too)
    [1.92, 'sun_hat', 'bob', 'slim', 'grief', 'claustro', 1], [1.92, 'sou_wester', 'bob', 'broad', 'grief', 'listen', 1], [1.92, 'top_hat', 'bob', 'slim', 'grief', 'call', 1], [1.8, 'sun_hat', 'bob', 'slim', 'grief', 'listen', 1],
    [1.8, 'sou_wester', 'bob', 'slim', 'grief', 'claustro', 1], [1.67, 'sou_wester', 'bob', 'slim', 'grief', 'listen', 1], [1.5, 'sun_hat', 'bob', 'slim', 'grief', 'listen', 1], [1.5, 'sou_wester', 'bob', 'slim', 'grief', 'call', 1]]) {
    GC.push({ h, md, emo, hurt, pitch: -0.5, early: n % 2 === 1, what: item + ' ' + hair, app: Object.assign(dress(woman, h, look, hair), { outfit: wearing({ hat: { k: 'clothes:' + item, col: '#5a4a3a' } }) }) });
    n++;
  }
  GC.forEach((q, k) => {
    const x = 4 + 4 * (k % 14), z = 53 + 4 * Math.floor(k / 14), f = k % 4, [sg, sa] = SGSA[q.md] || [0, 0];
    const e = place(x, z, f, q.app, q.md, sg, sa, 'cg' + k, null, q.emo ? [q.emo, 1.0] : null, { grow: 1, cr: 9 });
    e.gaze = { h: q.h, pitch: q.pitch, from: k % 4 < 2 ? -1.4 : 1.4, early: q.early };
    if (q.hurt) e.cold = e.pain = 1.0;
    G.push({ e, x, z, f, h: q.h, md: q.md, look: q.what, em: q.hurt ? (q.emo ? q.emo + ', ' : '') + 'cold and pain' : q.emo, inside: 0, deep: -1e9 });
  });
  // C: what she feels changing after the bands are fitted. Grief, shivering with cold and in pain, all at once, sink her
  // furthest back (her shoulders 10-12 cm); pride throws her chest out furthest forward: from the one to the other in a
  // quarter of a second, each way, the slightest and the broadest, 1.50 and 1.92 m, in a dress, a cloak and with bare arms
  const SUNK = { em: ['grief', 1.0], cold: 1.0, pain: 1.0 }, PROUD = { em: ['pride', 1.0], cold: 0, pain: 0 };
  n = 0;
  for (const h of [1.5, 1.92]) for (const [what, look, hair, wear] of [['slim', 'slim', 'braid', null], ['broadest', '', 'long_straight', null], ['long dress', 'dress', 'twin_tails', null],
    ['hooded cloak', 'broad', 'twin_braids', { jacket: { k: 'clothes:elder_hooded_cloak', col: '#5a4a3a' } }]]) for (const down of [true, false]) {
    const x = 4 + 4 * (n % 14), z = 73 + 4 * Math.floor(n / 14), f = n % 4, app = dress(look ? woman : Object.assign({}, woman, BROADEST), h, look, hair), [sg, sa] = SGSA.endure || [0, 0];
    if (wear) app.outfit = wearing(wear);
    const e = place(x, z, f, app, 'endure', sg, sa, 'cc' + n);
    Object.assign(e, down ? PROUD : SUNK);
    C.push({ e, x, z, f, h, md: 'endure', look: what + ' ' + hair, em: down ? 'proud, then grief, cold and pain' : 'grief, cold and pain, then proud', then: down ? SUNK : PROUD, inside: 0, deep: -1e9 });
    n++;
  }
  place(4, 48, 0, null);
  // S: stand-ins (a tile's look and no live woman: the crowd draws her) of three heights, the slightest and the broadest build
  const S = [];
  [[150, -3], [167, 0], [192, 3], [150, 3], [192, -3]].forEach(([h, b], k) => {
    const lk = lookString({ skin: 0xc9a27e, hair: 0x3a2a1a, hl: 3, top: 0x6b6458, sl: 2, bot: 0x4a4038, bk: 2, shoe: 0x2a2420, h, b, seed: 7 + k });
    const x = 8 + 4 * k, z = 48, f = k % 4;
    place(x, z, f, null, 'endure', 0, 0, 'cs' + k, lk);
    S.push({ x, z, f, h, b, lk });
  });
  const D = new DeviceVisuals(game, null);
  for (const c of chunks.values()) D.onChunk(c);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(30, Y + 6, 43); cam.lookAt(30, Y + 1, 33); cam.updateMatrixWorld();      // (every cocoon within 45 m: built near)
  // the point she looks at after `tk` frames: two metres off, turned from her own facing - in front of her until the bands are
  // fitted (or already beside her), then beside her, then walking round behind her to her other side - and high or low enough
  // for the pitch (her eyes 0.9 of her height up)
  let tick = 0;
  const lookAt = (e, tk) => {
    const g = e.gaze, u = Math.max(0, Math.min(1, (tk - 100) / 45)), a = e.obj.rotation.y + (tk < 50 && !g.early ? 0 : g.from * (1 - 2 * u));
    return [e.obj.position.x - Math.sin(a) * 2, e.obj.position.y + g.h * 0.9 - Math.tan(g.pitch) * 2, e.obj.position.z - Math.cos(a) * 2];
  };
  const step = (k) => {
    for (let i = 0; i < k; i++) {
      tick++;
      for (const e of people) e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: e.em || undefined, cold: e.cold || undefined, pain: e.pain || undefined, yaw: e.obj.rotation.y,
        look: e.gaze ? lookAt(e, tick) : undefined, hold: e.last.hold }, { worldPos: e.obj.position, dist: 6 });
      D.update(1 / 30, cam);
    }
    game.scene.updateMatrixWorld(true);
  };
  step(100);
  const V = new THREE.Vector3(), W2 = new THREE.Vector3();
  // the cocoon's static body, every vertex in its own frame (all its materials)
  const kg = D._kg('cocoon').base, statics = [];
  let zmin = 1e9;
  for (const m in kg) { const pa = kg[m].attributes.position; for (let i = 0; i < pa.count; i++) { statics.push(pa.getX(i), pa.getY(i), pa.getZ(i)); zmin = Math.min(zmin, pa.getZ(i)); } }
  out.staticFront = zmin;
  // a band's solid: the convex prism between each two of its rings, as planes (inside: n.p < d) with a box round it
  const bandSolid = (pos, start, R, np) => {
    const segs = [], ring = np + 1;
    for (let i = 0; i + 1 < R; i++) {
      const a = start + i * ring * 3, b = a + ring * 3;
      let ca = [0, 0, 0], cb = [0, 0, 0];
      for (let k = 0; k < np; k++) for (let d = 0; d < 3; d++) { ca[d] += pos[a + k * 3 + d] / np; cb[d] += pos[b + k * 3 + d] / np; }
      const T = [cb[0] - ca[0], cb[1] - ca[1], cb[2] - ca[2]], tl = Math.hypot(...T);
      if (tl < 1e-4) continue;
      const pl = [], lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      pl.push([-T[0] / tl, -T[1] / tl, -T[2] / tl, -(T[0] * ca[0] + T[1] * ca[1] + T[2] * ca[2]) / tl]);
      pl.push([T[0] / tl, T[1] / tl, T[2] / tl, (T[0] * cb[0] + T[1] * cb[1] + T[2] * cb[2]) / tl]);
      for (let k = 0; k < np; k++) {
        const p0 = [pos[a + k * 3], pos[a + k * 3 + 1], pos[a + k * 3 + 2]], p1 = [pos[a + (k + 1) * 3], pos[a + (k + 1) * 3 + 1], pos[a + (k + 1) * 3 + 2]], q0 = [pos[b + k * 3], pos[b + k * 3 + 1], pos[b + k * 3 + 2]];
        const u = [p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]], w = [q0[0] - p0[0], q0[1] - p0[1], q0[2] - p0[2]];
        let nn = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
        const l = Math.hypot(...nn);
        if (l < 1e-12) continue;
        nn = nn.map((c) => c / l);
        if (nn[0] * (p0[0] - ca[0]) + nn[1] * (p0[1] - ca[1]) + nn[2] * (p0[2] - ca[2]) < 0) nn = nn.map((c) => -c);
        pl.push([nn[0], nn[1], nn[2], nn[0] * p0[0] + nn[1] * p0[1] + nn[2] * p0[2]]);
        for (const p of [p0, q0]) for (let d = 0; d < 3; d++) { lo[d] = Math.min(lo[d], p[d]); hi[d] = Math.max(hi[d], p[d]); }
      }
      segs.push({ pl, lo, hi });
    }
    // (found by the 3 cm square of the floor plan they lie over or within 3 cm of: a sample asks only the few near it)
    segs.at = Array.from({ length: 64 * 64 }, () => null);
    const sq = (v) => Math.max(0, Math.min(63, Math.floor((v + 0.96) / 0.03)));
    for (const sg of segs) for (let a = sq(sg.lo[0] - 0.03); a <= sq(sg.hi[0] + 0.03); a++) for (let b = sq(sg.lo[2] - 0.03); b <= sq(sg.hi[2] + 0.03); b++) (segs.at[a * 64 + b] || (segs.at[a * 64 + b] = [])).push(sg);
    return segs;
  };
  // how deep p is inside a band (> 0), or about how far outside it (< 0: the farthest of its faces' planes it is beyond),
  // over the segments within 3 cm of it
  const depthIn = (segs, p) => {
    let best = -1e9;
    const near = segs.at[Math.max(0, Math.min(63, Math.floor((p[0] + 0.96) / 0.03))) * 64 + Math.max(0, Math.min(63, Math.floor((p[2] + 0.96) / 0.03)))];
    if (!near) return best;
    for (const sg of near) {
      if (p[0] < sg.lo[0] - 0.03 || p[0] > sg.hi[0] + 0.03 || p[1] < sg.lo[1] - 0.03 || p[1] > sg.hi[1] + 0.03 || p[2] < sg.lo[2] - 0.03 || p[2] > sg.hi[2] + 0.03) continue;
      let d = 1e9;
      for (const q of sg.pl) { d = Math.min(d, q[3] - (q[0] * p[0] + q[1] * p[1] + q[2] * p[2])); if (d <= best) break; }
      best = Math.max(best, d);
    }
    return best;
  };
  // a polygon clipped to y0 <= y <= y1 (arrays of [x, y, z])
  const clipY = (poly, y0, y1) => {
    const cut = (pts, v, keepAbove) => { const o = []; for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length], da = keepAbove ? a[1] - v : v - a[1], db = keepAbove ? b[1] - v : v - b[1];
      if (da >= 0) o.push(a); if ((da >= 0) !== (db >= 0)) { const t = da / (da - db); o.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]); } } return o; };
    return cut(cut(poly, y0, true), y1, false);
  };
  // the points of a triangle (a, b, c: [x, y, z]) sampled every `h` m into fn(x, y, z)
  const triSamples = (a, b, c, h, fn) => {
    const N = Math.max(1, Math.min(120, Math.ceil(Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2]), Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2])) / h)));
    for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) fn(a[0] + (b[0] - a[0]) * i / N + (c[0] - a[0]) * j / N, a[1] + (b[1] - a[1]) * i / N + (c[1] - a[1]) * j / N, a[2] + (b[2] - a[2]) * i / N + (c[2] - a[2]) * j / N);
  };
  // her surface in the device's frame: every triangle of every mesh of hers (`only`: of the parts it names), clipped to
  // [y0, y1], sampled every `h` m
  const herSamples = (e, dev, y0, y1, h, fn, tag, keep, only) => {
    e.model.group.traverse((o) => {
      if (!o.isMesh || !o.geometry) return;
      for (let q = o; q; q = q.parent) if (q.visible === false) return;
      // (the part a mesh hangs on - or, one skin over all her bones, the bone a triangle's first corner follows most: 'head',
      // 'elbowL', ..., 'hinge_' and its name for one that swings: hair, a sash, a cape)
      let part = null, partOf = null;
      if (tag || only) {
        if (o.isSkinnedMesh) {
          const si = o.geometry.attributes.skinIndex, sw = o.geometry.attributes.skinWeight, hangs = new Set(e.model.chains.list.flatMap((c) => c.bones));
          const nm = o.skeleton.bones.map((q) => (hangs.has(q) ? 'hinge_' : '') + (q.name || '?'));
          partOf = (i) => { let k = 0; for (let j = 1; j < 4; j++) if (sw.getComponent(i, j) > sw.getComponent(i, k)) k = j; return nm[si.getComponent(i, k)]; };
        } else { let q = o.parent; while (q && !q.name) q = q.parent; part = q ? q.name : '?'; if (only && !only(part)) return; }
      }
      const pa = o.geometry.attributes.position, ix = o.geometry.index, nt = ix ? ix.count / 3 : pa.count / 3, L = [];
      for (let i = 0; i < pa.count; i++) { V.fromBufferAttribute(pa, i); if (o.isSkinnedMesh) o.applyBoneTransform(i, V); V.applyMatrix4(o.matrixWorld); D._toLocal(dev, V, W2); L.push([W2.x, W2.y, W2.z]); }
      for (let t = 0; t < nt; t++) {
        if (partOf) { part = partOf(ix ? ix.getX(t * 3) : t * 3); if (only && !only(part)) continue; }
        const tri = [L[ix ? ix.getX(t * 3) : t * 3], L[ix ? ix.getX(t * 3 + 1) : t * 3 + 1], L[ix ? ix.getX(t * 3 + 2) : t * 3 + 2]];
        if (Math.max(tri[0][1], tri[1][1], tri[2][1]) < y0 || Math.min(tri[0][1], tri[1][1], tri[2][1]) > y1) continue;
        if (keep && !keep(tri)) continue;
        const poly = clipY(tri, y0, y1);
        for (let k = 1; k + 1 < poly.length; k++) triSamples(poly[0], poly[k], poly[k + 1], h, (x, y, z) => fn([x, y, z], part));
      }
    });
  };
  const local = (dev, obj) => D._toLocal(dev, obj.getWorldPosition(V), W2).clone();
  // ---- the bands against her (G9): her surface in each band's slab against its solid (`only`: of the parts it names)
  const bandsAgainst = (c, only) => {
    const dev = D.devAt(c.x, Y, c.z), cb = cocoonBands(dev), m = c.e.model, s = m.s, r = { h: c.h, look: c.look, f: c.f, md: c.md, em: c.em, built: !!(dev && dev.vis), reach: cb ? cb.reach : null };
    if (!cb) return r;
    let start = 0;
    const solids = cb.rings.map((R) => { const sg = bandSolid(cb.pos, start, R, cb.np); start += R * (cb.np + 1) * 3; return sg; });
    r.bands = [];
    const xin = cb.xin;
    for (let b = 0; b < 4; b++) {
      const [y0, y1] = cb.bands[b].slab, solid = b < 2 ? [solids[b]] : [solids[2], solids[3]];
      let inside = 0, deep = -1e9, nS = 0, herFront = 1e9;
      herSamples(c.e, dev, y0 - 0.01, y1 + 0.01, 0.006, (p) => {
        nS++;
        for (const sd of solid) { const d = depthIn(sd, p); if (d > 0.001) inside++; deep = Math.max(deep, d); }
        if (p[1] >= y0 && p[1] <= y1 && (b < 2 || (b === 2 ? p[0] <= -xin : p[0] >= xin))) herFront = Math.min(herFront, p[2]);
      }, false, null, only);
      // the band's own front (its vertices that are in front of her middle; for a clamp, those on its side)
      let bandFront = 1e9;
      const s0 = cb.rings.slice(0, b).reduce((a, R) => a + R * (cb.np + 1), 0), nv = cb.rings[b] * (cb.np + 1);
      for (let k = 0; k < nv; k++) { const z = cb.pos[(s0 + k) * 3 + 2]; bandFront = Math.min(bandFront, z); }
      r.bands.push({ inside, deep: +deep.toFixed(4), n: nS, herFront: +herFront.toFixed(3), bandFront: +bandFront.toFixed(3), slab: [+y0.toFixed(3), +y1.toFixed(3)] });
    }
    // the joints (her frame is the device's): the bands' heights against them; anything of a band across her chest
    const hips = local(dev, m.j.hips), knee = local(dev, m.j.kneeL), sh = local(dev, m.j.shoulderL), chest = local(dev, m.j.chest), neck = local(dev, m.j.neck);
    r.joints = { hips: hips.y, knee: knee.y, shoulder: sh.y, s };
    let across = 0;
    const half = m.B.chestW / 2 * s;
    for (let k = 0; k < cb.pos.length / 3; k++) { const x = cb.pos[k * 3], y = cb.pos[k * 3 + 1], z = cb.pos[k * 3 + 2]; if (y > chest.y && y < neck.y && Math.abs(x) < half && z < 0) across++; }
    r.across = across;
    return r;
  };
  out.A = A.map((c) => bandsAgainst(c));
  out.EB = E.map((c) => bandsAgainst(c));
  // ---- the cocoon's static body as drawn near: every part of kindDef('cocoon').parts(1), of every material, before they are
  // merged, and its veins - in a voxel grid 5 mm a side over the space she can reach. A voxel is the cocoon's if its centre
  // is inside one of its closed parts (ray parity along x, part by part: a part counts as closed when it has no open edge
  // but on a level loop, which a level ray never crosses) or if any of its surface passes through it; the grid is then grown
  // by a voxel each way, so a sample of her surface in a marked voxel is inside the cocoon or within about a centimetre of it.
  // (The window: 0.8 m to each side, the floor to 2.4 m, 0.25 m in front of her middle to 1.15 m behind it - a sample of hers
  // that leaves it at a side, above or behind is counted, and none may; what is in front of it or under the floor is nowhere
  // near the cocoon)
  const VS = 0.005, GX0 = -0.8, GY0 = 0, GZ0 = -0.25, NXg = 320, NYg = 480, NZg = 280;
  const gid = (ix, iy, iz) => (iy * NZg + iz) * NXg + ix;
  const occ = new Uint8Array(NXg * NYg * NZg);
  const PRT = [], PP = kindDef('cocoon').parts(1).base;
  for (const mat in PP) for (const g of PP[mat]) PRT.push({ name: mat + PRT.length, g });
  if (D.S.g.cocoonVeins) PRT.push({ name: 'veins', g: D.S.g.cocoonVeins });
  const triOf = (g) => { const pa = g.attributes.position, ix = g.index, nt = ix ? ix.count / 3 : pa.count / 3, T = new Float64Array(nt * 9);
    for (let t = 0; t < nt; t++) for (let k = 0; k < 3; k++) { const i = ix ? ix.getX(t * 3 + k) : t * 3 + k; T[t * 9 + k * 3] = pa.getX(i); T[t * 9 + k * 3 + 1] = pa.getY(i); T[t * 9 + k * 3 + 2] = pa.getZ(i); }
    return T; };
  const closedForX = (T) => {
    const key = (o) => Math.round(T[o] * 1e5) + ',' + Math.round(T[o + 1] * 1e5) + ',' + Math.round(T[o + 2] * 1e5), ids = new Map(), Y0 = [], E = new Map();
    const vid = (o) => { const k = key(o); if (!ids.has(k)) { ids.set(k, ids.size); Y0.push(T[o + 1]); } return ids.get(k); };
    for (let t = 0; t < T.length / 9; t++) { const v = [vid(t * 9), vid(t * 9 + 3), vid(t * 9 + 6)];
      for (let k = 0; k < 3; k++) { const a = v[k], b = v[(k + 1) % 3]; if (a === b) continue; const ek = a < b ? a + ',' + b : b + ',' + a; E.set(ek, (E.get(ek) || 0) + 1); } }
    for (const [ek, cnt] of E) if (cnt % 2) { const [a, b] = ek.split(',').map(Number); if (Math.abs(Y0[a] - Y0[b]) > 1e-5) return false; }
    return true;
  };
  let nClosed = 0;
  PRT.forEach((p, pi) => {
    const T = triOf(p.g), id = Math.min(255, pi + 1);
    p.closed = closedForX(T);
    if (p.closed) {
      nClosed++;
      // ray parity along +x through every voxel centre of each row (y, z) the part's shadow covers
      const rows = new Map();
      for (let t = 0; t < T.length / 9; t++) {
        const o = t * 9, ylo = Math.min(T[o + 1], T[o + 4], T[o + 7]), yhi = Math.max(T[o + 1], T[o + 4], T[o + 7]), zlo = Math.min(T[o + 2], T[o + 5], T[o + 8]), zhi = Math.max(T[o + 2], T[o + 5], T[o + 8]);
        // (a row a voxel beyond each side too: the ray runs a hair off the voxels' centres - never a crossing missed)
        const iy0 = Math.max(0, Math.ceil((ylo - GY0) / VS - 0.5) - 1), iy1 = Math.min(NYg - 1, Math.floor((yhi - GY0) / VS - 0.5) + 1);
        const iz0 = Math.max(0, Math.ceil((zlo - GZ0) / VS - 0.5) - 1), iz1 = Math.min(NZg - 1, Math.floor((zhi - GZ0) / VS - 0.5) + 1);
        for (let iy = iy0; iy <= iy1; iy++) for (let iz = iz0; iz <= iz1; iz++) { const k = iy * NZg + iz; let L = rows.get(k); if (!L) rows.set(k, L = []); L.push(t); }
      }
      for (const [k, L] of rows) {
        const iy = Math.floor(k / NZg), iz = k % NZg, py = GY0 + (iy + 0.5) * VS + 1.3e-7, pz = GZ0 + (iz + 0.5) * VS + 2.1e-7, xs = [];
        for (const t of L) {
          const o = t * 9, ay = T[o + 1], az = T[o + 2], by = T[o + 4], bz = T[o + 5], cy = T[o + 7], cz = T[o + 8];
          const d = (by - ay) * (cz - az) - (bz - az) * (cy - ay);
          if (Math.abs(d) < 1e-14) continue;
          const u = ((py - ay) * (cz - az) - (pz - az) * (cy - ay)) / d, v = ((by - ay) * (pz - az) - (bz - az) * (py - ay)) / d;
          if (u < 0 || v < 0 || u + v > 1) continue;
          xs.push(T[o] + (T[o + 3] - T[o]) * u + (T[o + 6] - T[o]) * v);
        }
        if (xs.length < 2) continue;
        xs.sort((a, b) => a - b);
        for (let i = 0; i + 1 < xs.length; i += 2) {
          const ix0 = Math.max(0, Math.ceil((xs[i] - GX0) / VS - 0.5)), ix1 = Math.min(NXg - 1, Math.floor((xs[i + 1] - GX0) / VS - 0.5));
          for (let ix = ix0; ix <= ix1; ix++) occ[gid(ix, iy, iz)] = id;
        }
      }
    }
    // every surface, sampled 3.5 mm apart
    for (let t = 0; t < T.length / 9; t++) {
      const o = t * 9;
      triSamples([T[o], T[o + 1], T[o + 2]], [T[o + 3], T[o + 4], T[o + 5]], [T[o + 6], T[o + 7], T[o + 8]], 0.0035, (x, y, z) => {
        const ix = Math.floor((x - GX0) / VS), iy = Math.floor((y - GY0) / VS), iz = Math.floor((z - GZ0) / VS);
        if (ix >= 0 && ix < NXg && iy >= 0 && iy < NYg && iz >= 0 && iz < NZg) occ[gid(ix, iy, iz)] = id;
      });
    }
  });
  // grown by a voxel along x (axis 0), z (1) and y (2), never across the grid's edges
  const grow = (src, dst, axis) => {
    dst.set(src);
    const sy = NXg * NZg;
    for (let iy = 0; iy < NYg; iy++) for (let iz = 0; iz < NZg; iz++) {
      const o = (iy * NZg + iz) * NXg;
      for (let ix = 0; ix < NXg; ix++) {
        const v = src[o + ix];
        if (!v) continue;
        if (axis === 0) { if (ix > 0 && !dst[o + ix - 1]) dst[o + ix - 1] = v; if (ix < NXg - 1 && !dst[o + ix + 1]) dst[o + ix + 1] = v; }
        else if (axis === 1) { if (iz > 0 && !dst[o - NXg + ix]) dst[o - NXg + ix] = v; if (iz < NZg - 1 && !dst[o + NXg + ix]) dst[o + NXg + ix] = v; }
        else { if (iy > 0 && !dst[o - sy + ix]) dst[o - sy + ix] = v; if (iy < NYg - 1 && !dst[o + sy + ix]) dst[o + sy + ix] = v; }
      }
    }
  };
  const g1 = new Uint8Array(occ.length), nearG = new Uint8Array(occ.length);
  grow(occ, g1, 0); grow(g1, nearG, 1); grow(nearG, g1, 2); nearG.set(g1);
  // (and 4 cm cells marked wherever a voxel is: a triangle of hers whose box meets none is nowhere near the cocoon, and is
  // not sampled)
  const CS = 8, NXc = Math.ceil(NXg / CS), NYc = Math.ceil(NYg / CS), NZc = Math.ceil(NZg / CS), coarse = new Uint8Array(NXc * NYc * NZc);
  for (let iy = 0; iy < NYg; iy++) for (let iz = 0; iz < NZg; iz++) { const o = (iy * NZg + iz) * NXg, oc = ((iy >> 3) * NZc + (iz >> 3)) * NXc;
    for (let ix = 0; ix < NXg; ix++) if (nearG[o + ix]) coarse[oc + (ix >> 3)] = 1; }
  const cellsOf = (lo, hi, fn) => {
    const a0 = Math.max(0, Math.floor((lo[0] - GX0) / VS / CS)), a1 = Math.min(NXc - 1, Math.floor((hi[0] - GX0) / VS / CS));
    const b0 = Math.max(0, Math.floor((lo[1] - GY0) / VS / CS)), b1 = Math.min(NYc - 1, Math.floor((hi[1] - GY0) / VS / CS));
    const c0 = Math.max(0, Math.floor((lo[2] - GZ0) / VS / CS)), c1 = Math.min(NZc - 1, Math.floor((hi[2] - GZ0) / VS / CS));
    for (let b = b0; b <= b1; b++) for (let c = c0; c <= c1; c++) for (let a = a0; a <= a1; a++) if (fn((b * NZc + c) * NXc + a)) return true;
    return false;
  };
  const triBox = (tri, m) => [[Math.min(tri[0][0], tri[1][0], tri[2][0]) - m, Math.min(tri[0][1], tri[1][1], tri[2][1]) - m, Math.min(tri[0][2], tri[1][2], tri[2][2]) - m],
    [Math.max(tri[0][0], tri[1][0], tri[2][0]) + m, Math.max(tri[0][1], tri[1][1], tri[2][1]) + m, Math.max(tri[0][2], tri[1][2], tri[2][2]) + m]];
  const vox = (p) => { const ix = Math.floor((p[0] - GX0) / VS), iy = Math.floor((p[1] - GY0) / VS), iz = Math.floor((p[2] - GZ0) / VS);
    return ix >= 0 && ix < NXg && iy >= 0 && iy < NYg && iz >= 0 && iz < NZg ? gid(ix, iy, iz) : iz < 0 || iy < 0 ? -1 : -2; };
  out.grid = { parts: PRT.length, closed: nClosed, open: PRT.filter((p) => !p.closed).map((p) => p.name), marked: occ.reduce((a, v) => a + (v ? 1 : 0), 0) };
  // a device's crystals as grown (instances of the crystal - a hexagonal prism 0.75 tall under a cone, r 0.5 - scaled and
  // turned): each as an affine map from its unit shape into the device's frame
  const crystalsOf = (dev) => {
    const cr = dev.vis.crystals, L = [], Mi = new THREE.Matrix4(), Mw = new THREE.Matrix4();
    const loc = (x, y, z) => { V.set(x, y, z).applyMatrix4(Mw); D._toLocal(dev, V, W2); return [W2.x, W2.y, W2.z]; };
    for (let k = 0; k < cr.count; k++) {
      cr.getMatrixAt(k, Mi); Mw.multiplyMatrices(cr.matrixWorld, Mi);
      const o = loc(0, 0, 0), ex = loc(1, 0, 0).map((v, i) => v - o[i]), ey = loc(0, 1, 0).map((v, i) => v - o[i]), ez = loc(0, 0, 1).map((v, i) => v - o[i]);
      const M3 = new THREE.Matrix3().set(ex[0], ey[0], ez[0], ex[1], ey[1], ez[1], ex[2], ey[2], ez[2]).invert();
      const sx = Math.hypot(...ex), sy = Math.hypot(...ey), sz = Math.hypot(...ez);
      L.push({ o, inv: M3.elements.slice(), c: [o[0] + ey[0] * 0.5, o[1] + ey[1] * 0.5, o[2] + ey[2] * 0.5], rad: 0.5 * Math.hypot(sy, Math.max(sx, sz)) + 0.02, sr: Math.min(sx, sz), sy });
    }
    // (found by a 10 cm hash of the space round them: most of her samples are nowhere near a crystal; and the 4 cm cells
    // round them, for her triangles)
    L.coarse = new Set();
    for (const C of L) cellsOf([C.c[0] - C.rad - 0.02, C.c[1] - C.rad - 0.02, C.c[2] - C.rad - 0.02], [C.c[0] + C.rad + 0.02, C.c[1] + C.rad + 0.02, C.c[2] + C.rad + 0.02], (k) => { L.coarse.add(k); return false; });
    L.cells = new Map();
    L.forEach((C, i) => {
      for (let a = Math.floor((C.c[0] - C.rad) / 0.1); a <= Math.floor((C.c[0] + C.rad) / 0.1); a++)
        for (let b = Math.floor((C.c[1] - C.rad) / 0.1); b <= Math.floor((C.c[1] + C.rad) / 0.1); b++)
          for (let d = Math.floor((C.c[2] - C.rad) / 0.1); d <= Math.floor((C.c[2] + C.rad) / 0.1); d++) {
            const key = (a + 50) * 10000 + (b + 50) * 100 + (d + 50);
            if (!L.cells.has(key)) L.cells.set(key, []);
            L.cells.get(key).push(i);
          }
    });
    return L;
  };
  // is p inside a crystal or within m of it?
  const inCrystal = (L, p, m) => {
    const near = L.cells.get((Math.floor(p[0] / 0.1) + 50) * 10000 + (Math.floor(p[1] / 0.1) + 50) * 100 + (Math.floor(p[2] / 0.1) + 50));
    if (!near) return false;
    for (const i of near) {
      const C = L[i];
      if (Math.hypot(p[0] - C.c[0], p[1] - C.c[1], p[2] - C.c[2]) > C.rad) continue;
      const d = [p[0] - C.o[0], p[1] - C.o[1], p[2] - C.o[2]], e = C.inv;   // (column-major)
      const ux = e[0] * d[0] + e[3] * d[1] + e[6] * d[2], uy = e[1] * d[0] + e[4] * d[1] + e[7] * d[2], uz = e[2] * d[0] + e[5] * d[1] + e[8] * d[2];
      const mr = m / C.sr, my = m / C.sy, r = Math.hypot(ux, uz);
      if (uy < -my || uy > 1 + my) continue;
      if (r <= 0.5 + mr - (uy > 0.75 ? 2 * (uy - 0.75) : 0)) return true;
    }
    return false;
  };
  // her surface against the static body and the crystals: the samples in a marked voxel (which part), any inside the
  // body itself, any within 1 cm of a crystal
  const bodyAgainst = (c, acc) => {
    const dev = D.devAt(c.x, Y, c.z);
    if (!dev || !dev.vis) { acc.err = 'not built'; return; }
    const CR = c.cr || (c.cr = crystalsOf(dev));
    const keep = (tri) => { const [lo, hi] = triBox(tri, 0.012); acc.tri++; if (vox([lo[0], lo[1] + 0.012, hi[2]]) === -2 || vox([hi[0], hi[1], hi[2]]) === -2) acc.off++;
      const k = cellsOf(lo, hi, (i) => coarse[i] || CR.coarse.has(i)); if (k) acc.kept++; return k; };
    herSamples(c.e, dev, -1, 4, 0.008, (p, part) => {
      acc.n++;
      const g = vox(p);
      if (g < 0) { if (g === -2) acc.off++; return; }
      if (nearG[g]) { acc.near++; if (occ[g]) acc.inside++; if (acc.ex.length < 3) acc.ex.push([part, PRT[nearG[g] - 1].name, p.map((v) => +v.toFixed(3))]); }
      if (inCrystal(CR, p, 0.01)) { acc.cryst++; if (acc.ex.length < 3) acc.ex.push([part, 'crystal', p.map((v) => +v.toFixed(3))]); }
    }, true, keep);
  };
  const acc0 = () => ({ n: 0, near: 0, inside: 0, cryst: 0, ex: [], tri: 0, kept: 0, off: 0 });
  for (const c of A) { c.body = acc0(); bodyAgainst(c, c.body); }
  // B, E, H: her head against the cocoon's solid parts (its static body, the bands, the geodes) and her whole surface
  // against its static body, through two seconds of each mode
  const HI = new THREE.Matrix4();
  const inHead = (e, lists) => { HI.copy(e.model.j.head.matrixWorld).invert(); let k = 0, deep = -1e9; for (const pts of lists) for (let i = 0; i < pts.length; i += 3) { V.set(pts[i], pts[i + 1], pts[i + 2]).applyMatrix4(HI);
    const d = Math.min(4 - Math.abs(V.x), V.y, 8 - V.y, 4 - Math.abs(V.z)); if (d > 0.6) k++; deep = Math.max(deep, d); } return [k, deep]; };
  const worldOf = (dev, arr) => { const o = []; for (let i = 0; i < arr.length; i += 3) { V.set(arr[i], arr[i + 1], arr[i + 2]); D._toWorld(dev, V); o.push(V.x, V.y, V.z); } return o; };
  const Mi = new THREE.Matrix4(), Mw = new THREE.Matrix4();
  const headAgainst = (c) => {
    const dev = D.devAt(c.x, Y, c.z), pts = worldOf(dev, cocoonBands(dev).pos), cr = dev.vis.crystals, cp = cr.geometry.attributes.position;
    if (!c.sw) c.sw = Float64Array.from(worldOf(dev, statics));                   // (it stands still)
    for (let k = 0; k < cr.count; k++) { cr.getMatrixAt(k, Mi); Mw.multiplyMatrices(cr.matrixWorld, Mi); for (let i = 0; i < cp.count; i++) { V.fromBufferAttribute(cp, i).applyMatrix4(Mw); pts.push(V.x, V.y, V.z); } }
    const [k, deep] = inHead(c.e, [c.sw, pts]);
    c.inside = Math.max(c.inside, k); c.deep = Math.max(c.deep, deep); c.n = (c.sw.length + pts.length) / 3;
  };
  const ROUNDS = B.concat(E, HS, G, C);
  for (const c of ROUNDS) c.body = acc0();
  for (const c of A.concat(B, E, HS)) c.fits0 = cocoonBands(D.devAt(c.x, Y, c.z)).fits;
  for (const c of G) { c.turn = [9, -9]; c.pitch = [9, -9]; c.band = { inside: 0, deep: -1e9, ex: [] }; }
  for (let r = 0; r < 12; r++) {
    if (r) step(5);
    for (const c of ROUNDS) {
      headAgainst(c);
      if (r % 2 === 0) bodyAgainst(c, c.body);
      if (c.band && r % 2 === 0) {
        // (her whole surface at the end, before that her head and her hair, which are what turns)
        const m = c.e.model, q = bandsAgainst(c, r === 10 ? null : (part) => part === 'head' || part.startsWith('hinge_'));
        c.turn = [Math.min(c.turn[0], m.headYaw), Math.max(c.turn[1], m.headYaw)]; c.pitch = [Math.min(c.pitch[0], m.headPitch), Math.max(c.pitch[1], m.headPitch)];
        (q.bands || []).forEach((x, b) => { c.band.inside += x.inside; c.band.deep = Math.max(c.band.deep, x.deep); if (x.inside && c.band.ex.length < 4) c.band.ex.push([r, b, x.inside, x.deep, +m.headYaw.toFixed(2)]); });
        c.band.reach = q.reach; c.band.across = (c.band.across || 0) + (q.across || 0);
      }
    }
    if (r % 4 === 3) for (const c of A) bodyAgainst(c, c.body);
  }
  // C: her state changes: the bands against her whole surface as she sinks or straightens (every frame of the first fifth of
  // a second, when she moves fastest, then every third), then through two seconds of the new one (her body and her head
  // against the cocoon too), and how many fits those took
  const fitsOf = (c) => cocoonBands(D.devAt(c.x, Y, c.z)).fits;
  const seen = (c, i) => { const q = bandsAgainst(c); (q.bands || []).forEach((x, b) => { c.band.inside += x.inside; c.band.deep = Math.max(c.band.deep, x.deep); if (x.inside && c.band.ex.length < 4) c.band.ex.push([i, b, x.inside, x.deep]); });
    c.band.n++; c.band.across += q.across || 0; c.band.last = q; };
  const shoulderZ = (c) => local(D.devAt(c.x, Y, c.z), c.e.model.j.shoulderL).z;
  for (const c of C) { c.band = { inside: 0, deep: -1e9, ex: [], n: 0, across: 0 }; seen(c, 0); c.z0 = shoulderZ(c); c.fits = [fitsOf(c)]; Object.assign(c.e, c.then); }
  for (let i = 1; i <= 15; i++) { step(1); if (i <= 6 || i % 3 === 0) for (const c of C) seen(c, i); }
  step(30);
  for (const c of C) c.fits.push(fitsOf(c));
  for (let r = 0; r < 6; r++) { step(10); for (const c of C) { headAgainst(c); if (r % 2) { seen(c, 45 + 10 * (r + 1)); bodyAgainst(c, c.body); } } }
  for (const c of C) { c.fits.push(fitsOf(c)); c.dz = shoulderZ(c) - c.z0; }
  // (and what the bands of everyone else cost while nothing of her changed: her fits in the rounds and since)
  out.fits = [...new Set(A.concat(B, E, HS))].map((c) => [c.h, c.md || 'endure', c.look || 'slim braid', c.em || null, fitsOf(c) - c.fits0]);
  const summ = (c) => ({ h: c.h, md: c.md, look: c.look || 'slim braid', em: c.em || null, inside: c.inside, deep: +c.deep.toFixed(3), n: c.n, body: c.body });
  out.B = B.map(summ); out.E = E.map(summ); out.HS = HS.map(summ);
  out.C = C.map((c) => Object.assign(summ(c), { band: c.band, fits: c.fits, dz: +c.dz.toFixed(3) }));
  out.G = G.map((c) => Object.assign(summ(c), { turn: c.turn, pitch: c.pitch, band: c.band, cr: D.devAt(c.x, Y, c.z).vis.crystals.count }));
  out.Abody = A.map((c) => ({ h: c.h, look: c.look, f: c.f, body: c.body }));
  out.EB2 = E.map((c) => bandsAgainst(c));
  // S: the crowd's figure for each stand-in (standins.js's Figure, its look the tile's, posed in the cocoon at the seat as the
  // crowd poses it): its boxes' surfaces against the bands; and through two seconds of each mode the crowd shows her in
  // (the kind's standin modes), against the static body and the crystals
  const FACES = [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [3, 2, 6, 7], [0, 3, 7, 4], [1, 5, 6, 2]], C8 = [[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]];
  const boxTris = (F, fn) => {
    const T = F.boxes, Q = new THREE.Vector3();
    for (let k = 0; k < T.length / 7; k++) {
      const M = F.J[T[k * 7]];
      const P8 = C8.map((s8) => { Q.set(T[k * 7 + 1] + s8[0] * T[k * 7 + 4] / 2, T[k * 7 + 2] + s8[1] * T[k * 7 + 5] / 2, T[k * 7 + 3] + s8[2] * T[k * 7 + 6] / 2).applyMatrix4(M); return [Q.x, Q.y, Q.z]; });
      for (const fc of FACES) for (const tri of [[P8[fc[0]], P8[fc[1]], P8[fc[2]]], [P8[fc[0]], P8[fc[2]], P8[fc[3]]]]) fn(tri, k);
    }
  };
  const SMODES = [['endure', 0.08, 0.2], ['doze', 0, 0.5], ['claustro', 0.9, 0], ['despair', 0.1, 0.6]];
  out.S = S.map((c) => {
    const dev = D.devAt(c.x, Y, c.z), cb = cocoonBands(dev), r = { h: c.h, b: c.b, reach: cb ? cb.reach : null };
    if (!cb) return r;
    const F = new Figure();
    F.reset(parseLook(c.lk, 'x'), 0);
    F.world.makeTranslation(0, 0.0625, 0);
    F.pose({ k: 'cocoon', m: 'endure', sg: 0, sa: 0, ey: 1, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 }, 0);
    let start = 0;
    const solids = cb.rings.map((R) => { const sg = bandSolid(cb.pos, start, R, cb.np); start += R * (cb.np + 1) * 3; return sg; });
    let inside = 0, deep = -1e9;
    boxTris(F, (tri) => {
      for (let b = 0; b < 4; b++) {
        const [y0, y1] = cb.bands[b].slab, poly = clipY(tri, y0 - 0.01, y1 + 0.01);
        for (let q = 1; q + 1 < poly.length; q++) triSamples(poly[0], poly[q], poly[q + 1], 0.006, (x, y, z) => {
          const d = depthIn(solids[b], [x, y, z]);
          if (d > 0.001) inside++;
          deep = Math.max(deep, d);
        });
      }
    });
    r.inside = inside; r.deep = +deep.toFixed(4);
    const CR = crystalsOf(dev), body = acc0();
    for (const [md, sg, sa] of SMODES) {
      const G = new Figure();
      G.reset(parseLook(c.lk, 'x'), 0);
      G.world.makeTranslation(0, 0.0625, 0);
      const hold = { k: 'cocoon', m: md, sg, sa, ey: 1, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
      for (let t = 0; t < 12; t++) {
        G.pose(hold, t ? 1 / 6 : 0);
        boxTris(G, (tri, k) => { const [lo, hi] = triBox(tri, 0.012); body.tri++; if (vox([lo[0], lo[1] + 0.012, hi[2]]) === -2 || vox(hi) === -2) body.off++; if (!cellsOf(lo, hi, (i) => coarse[i] || CR.coarse.has(i))) return; body.kept++;
          triSamples(tri[0], tri[1], tri[2], 0.008, (x, y, z) => {
          const p = [x, y, z], g = vox(p);
          body.n++;
          if (g >= 0 && nearG[g]) { body.near++; if (occ[g]) body.inside++; if (body.ex.length < 3) body.ex.push([md + ' box' + k, PRT[nearG[g] - 1].name, p.map((v) => +v.toFixed(3))]); }
          if (inCrystal(CR, p, 0.01)) { body.cryst++; if (body.ex.length < 3) body.ex.push([md + ' box' + k, 'crystal', p.map((v) => +v.toFixed(3))]); }
        }); });
      }
    }
    r.body = body;
    return r;
  });
  // the empty cocoon: its bands drawn back into the tracks
  const de = D.devAt(4, Y, 48), ce = cocoonBands(de);
  let ez = 1e9;
  if (ce) for (let k = 0; k < ce.pos.length / 3; k++) ez = Math.min(ez, ce.pos[k * 3 + 2]);
  out.empty = { reach: ce ? ce.reach : null, front: ez, crystals: de && de.vis ? de.vis.crystals.count : null };
  out.errors = [...D._errs.keys()];
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""


# What the device panel says she is doing in the echo, the Maw and the Memory Loom (devpanel.js's doingWords, which it shows
# when her mode changes while it is open): asked for each kind with every mode name the server has, against the server's
# own tables (panel_words_checks)
PANEL_JS = r"""
const { doingWords } = await import('./hollow/devpanel.mjs');
const Q = /*Q*/[];
console.log(JSON.stringify(Q.map(([k, m]) => [k, m, doingWords(k, m) || null, doingWords('', m) || null])));
"""
PANEL_KINDS = ("echo", "maw", "memory")

# a stand-in for the 3D models (entities.js only): it keeps the speeds it was driven with and the holds it was placed in
MODELS_STUB = r"""
import * as THREE from 'three';
export function makeItemMesh() { return new THREE.Group(); }
class Stub { constructor(s) { this.group = new THREE.Group(); this.speeds = []; this.holds = []; this.dims = { H: 1.7 }; }
  update(dt, s) { this.speeds.push(s.speed); } setLight() {} dispose() { if (this.group.parent) this.group.parent.remove(this.group); }
  holdPlace(h) { this.holds.push(h ? h.k : null); } }
export class HumanModel extends Stub { constructor(app) { super(); this.app = app; } }
export class CreatureModel extends Stub {}
export function setPersonOptions() {}
export function shadedMaterial() { return new THREE.MeshBasicMaterial(); }
"""

ENTITIES_JS = r"""
let NOW = 0;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
class Node_ {}
globalThis.Node = Node_;
class Txt extends Node_ { constructor(t) { super(); this.t = t; this.parentNode = null; } get textContent() { return this.t; } remove() {} }
class El extends Node_ {
  constructor(tag) { super(); this.tagName = tag; this.childNodes = []; this.parentNode = null; this.style = {}; this.className = ''; }
  appendChild(c) { this.childNodes.push(c); c.parentNode = this; return c; } removeChild(c) { this.childNodes = this.childNodes.filter((x) => x !== c); return c; }
  replaceChildren() { this.childNodes = []; } remove() {} set innerHTML(v) { this.childNodes = []; }
  get textContent() { return this.childNodes.map((c) => c.textContent).join(' '); } set textContent(v) { this.childNodes = [new Txt(String(v))]; }
  setAttribute() {} addEventListener() {} }
globalThis.document = { createElement: (t) => new El(t), createTextNode: (t) => new Txt(t), getElementById: () => new El('div'), querySelectorAll: () => [] };
globalThis.window = { innerWidth: 800, innerHeight: 600 };
const THREE = await import('three');
const { Entities } = await import('./entities.mjs');
const out = {};
try {
  let ufoAsks = 0, ufoUpdates = [];
  const ufoModel = { group: new THREE.Group(), update: (dt, s, ctx) => ufoUpdates.push(ctx && ['dist', 'cam', 'now', 'rt'].every((k) => k in ctx) && dt > 0), dispose() {} };
  const game = { link: { send() {} }, world: { lightAt: () => [15, 0], get: () => 0, getMeta: () => 0 }, env: { daylight: 1 }, settings: { gameplay: { show_names: true } },
    admin: { active: false }, hollow: { ufoModel: () => { ufoAsks++; return NOW >= 11.5 ? ufoModel : null; } } };
  const E = new Entities(game);
  E.labels = new El('div');
  E.onApps({ w1: { h: 1.7 }, w2: { h: 1.7 }, w3: { h: 1.7 }, a1: { h: 1.8 }, h1: { h: 1.7 } });
  const cam = new THREE.PerspectiveCamera(70, 800 / 600, 0.05, 1200);
  cam.position.set(0, 1.6, 6); cam.lookAt(0, 1.2, 0); cam.updateMatrixWorld();
  let tick = 100, held = true;
  const snap = () => {
    const list = [
      { id: 'w1', type: 'npc', p: [0, 0, 0], yaw: 0, anim: 'walk', pose: 'hold', hold: { k: 'wheel', m: 'walk', sp: 1.3 }, name: 'Ada' },
      { id: 'w2', type: 'npc', p: [3, 0, 0], yaw: 0, anim: 'idle', pose: held ? 'hold' : null, hold: held ? { k: 'cradle', m: 'drift' } : undefined, name: 'Bea' },
      { id: 'w3', type: 'npc', p: [-3, 0, 0], yaw: 0, anim: 'idle', pose: 'hold', uncon: true, hold: { k: 'frame', m: 'limp' }, name: 'Cid' },
      { id: 'h1', type: 'npc', p: [0, 0, -3], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'berth', m: 'doze' }, name: 'Dot' },
      { id: 'a1', type: 'npc', p: [2.5, 0, 2], yaw: 0, anim: 'idle', name: 'Vex-7 of the Choir', al: 1, cst: 'reaper' },
      { id: 'u1', type: 'ufo', p: [0, 1.5, 3], yaw: 0, st: 'hover', beam: 0, lights: 1 },
    ];
    tick += 2; E.onSnapshot({ t: 'ents', tick, list });
  };
  NOW = 10;
  let frames = 0, ufoFramesAfter = 0;
  for (let i = 0; i < 180; i++) {
    if (i % 6 === 0) snap();
    if (i === 120) held = false;
    NOW += 1 / 60; E.update(1 / 60, cam); frames++;
    if (E.map.get('u1') && E.map.get('u1').model) ufoFramesAfter++;
  }
  const m = (id) => E.map.get(id).model;
  out.wheel = { speeds: m('w1').speeds.slice(-20), holds: m('w1').holds.slice(-3) };
  const w2 = m('w2').holds;
  out.cradle = { first: w2.slice(0, 3), last: w2.slice(-3), nulls: w2.filter((h) => h === null).length, held: w2.filter((h) => h === 'cradle').length };
  out.ufo = { asks: ufoAsks, updates: ufoUpdates.length, framesAfter: ufoFramesAfter, allCtx: ufoUpdates.every(Boolean), label: !!E.map.get('u1').label };
  // picking: a ray straight through the ship never picks it; the berth captive is picked as lying (low and wide), the
  // frame captive out cold as standing
  const o = (x, y, z) => new THREE.Vector3(x, y, z);
  const d = (x, y, z) => new THREE.Vector3(x, y, z).normalize();
  const pu = E.pick(o(0, 1.5, 6), d(0, 0, -1), 10);
  out.pick = { ufo: pu ? pu.e.id : null,
    berthLow: (E.pick(o(0.9, 0.3, -1), d(0, 0, -1), 10) || { e: {} }).e.id,
    frameChest: (E.pick(o(-3, 1.4, 4), d(0, 0, -1), 10) || { e: {} }).e.id };
  const a1 = E.map.get('a1');
  out.label = { text: a1.label ? a1.label.textContent : null, color: a1.label ? a1.label.style.color : null,
    plain: E.map.get('w1').label ? E.map.get('w1').label.style.color : null };
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""

# the shaders compiled for real (headless Chromium): a person and a true form, two programs, no errors
BROWSER_JS = r"""
const { chromium } = (await import('node:module')).createRequire(process.cwd() + '/')('playwright');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage();
const errors = [];
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
page.on('pageerror', (e) => errors.push(String(e)));
await page.goto(process.argv[2]);
const res = await page.evaluate(async () => {
  const THREE = await import('three');
  const P = await import('/js/person.js');
  const canvas = document.createElement('canvas'); canvas.width = 64; canvas.height = 64;
  const r = new THREE.WebGLRenderer({ canvas });
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, 1, 0.1, 20);
  cam.position.set(0, 1, 5); cam.lookAt(0, 1, 0);
  const man = { sex: 'm', age: 30, h: 1.8, hairstyle: { style: 'bald' }, outfit: {}, seed: 5 };
  const human = new P.HumanModel(man);
  const alien = new P.HumanModel(Object.assign({}, man, { form: 'skinny', glow: '#5dff8a', alien: { form: 'true', caste: 'reaper', rank: 2, hue: '#5dff8a', seed: 9, variant: 'stalker' } }));
  alien.group.position.x = 1;
  scene.add(human.group, alien.group);
  for (const m of [human, alien]) m.update(0.03, { anim: 'idle', cloak: m === alien ? 1 : 0 }, {});
  for (let i = 0; i < 30; i++) alien.update(0.1, { anim: 'idle', cloak: 1 }, {});
  r.render(scene, cam);
  const gl = r.getContext();
  const keys = r.info.programs.map((p) => p.cacheKey);
  const out = { programs: keys.length, person: keys.filter((k) => k.includes('person-shaded-v3') && !k.includes('person-shaded-v3-glow')).length,
    glow: keys.filter((k) => k.includes('person-shaded-v3-glow')).length, glError: gl.getError(), transparent: alien.mat.transparent };
  human.dispose(); alien.dispose(); r.dispose();
  return out;
});
console.log(JSON.stringify({ res, errors }));
await browser.close();
"""


# the mouths the echo may never hold (face.js's shapes): open, crying, a grin's open lips - and the talking frames outside speech
OPEN_MOUTHS = {"o", "cry", "grin", "talk1", "talk2"}


def face_exprs():
    """face.js's expressions, and those whose mouth stands open (read from its EXPR table, so the test follows the face)."""
    with open(os.path.join(ROOT, "web", "js", "face.js"), encoding="utf-8") as f:
        src = f.read()
    body = src[src.index("const EXPR = {"):]
    body = body[:body.index("};")]
    rows = re.findall(r"^\s*(\w+): \['\w+', \[[^\]]*\], '(\w+)'\]", body, re.M)
    return [n for n, _ in rows], [n for n, mouth in rows if mouth in OPEN_MOUTHS]


def people_js():
    names, opened = face_exprs()
    check(len(names) >= 20 and {"surprised", "scared", "humming"} <= set(opened),
          "face.js's expressions read (%d; the open-mouthed: %s)" % (len(names), ", ".join(opened)))
    return PEOPLE_JS.replace("/*EXPRS*/[]", json.dumps(names)).replace("/*OPEN*/[]", json.dumps(opened))


def node_run(node, tmp, name, js, limit=300):
    with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
        f.write(js.replace("import('three')", "import('file://%s')" % THREE))
    r = subprocess.run([node, os.path.join(tmp, name)], capture_output=True, text=True, timeout=limit, cwd=tmp)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        check(False, "%s ran in Node (%s)" % (name, r.stderr.strip()[-1200:] or r.stdout.strip()[-1200:]))
        return None


def people_checks(res):
    if res.get("castesError"):
        check(False, "true forms built (%s)" % res["castesError"][:900])
    else:
        man, C = res["man"], res["castes"]
        ok = all(c["finite"] for c in C.values())
        check(ok and len(C) == 12, "a true form builds and walks for every caste, the Stalker, an unknown caste and junk fields (%s)" % ", ".join(sorted(C)))
        check(all(c["joints"] == man["joints"] for c in C.values()), "the same skeleton as a person's (every animation and pose still works)")
        tall = {k: round(c["H"], 2) for k, c in C.items()}
        check(max(tall, key=tall.get) == "cantor" and min(tall, key=tall.get) == "drone" and all(1.5 < h < 2.7 for h in tall.values()),
              "taller than the man its look was grown from (%.2f m), the Cantor tallest, the Drone shortest: %s" % (man["H"], tall))
        check(all(c["upperArm"] > man["upperArm"] and c["chestW"] < man["chestW"] + 0.5 for c in C.values()) and all(c["headK"] < 0.9 for c in C.values()),
              "longer limbs, a narrower build and a smaller head than the man's")
        check(all(abs(c["top"] - c["H"]) / c["H"] < 0.12 for c in C.values()), "the whole figure (cranium included) stands about as tall as its height says: %s"
              % {k: round(c["top"], 2) for k, c in C.items()})
        own = {"cantor": "crest", "sentinel": "plateL", "keeper": "apron", "wright": "tendrilL0", "pilot": "hood", "drone": "hump", "seeker": "clawL0", "reaper": "clawL0"}
        check(all(p in C[k]["pieces"] for k, p in own.items()) and all("cranium" in c["pieces"] and "tube0" in c["pieces"] for c in C.values())
              and "crest" not in C["reaper"]["pieces"] and "apron" not in C["cantor"]["pieces"],
              "every true form has its cranium and dorsal tubes, every caste its own pieces (crest, plates, apron, tendrils, hood, hump)")
        check(all(c["glow"] and c["face"] == "AlienFace" and c["faceGlow"] for c in C.values()), "a glow map for the carapace and an AlienFace with glowing eyes")
        keys = {c["key"] for c in C.values()} | {c["faceKey"] for c in C.values()}
        check(keys == {"person-shaded-v3-glow"} and man["key"] == "person-shaded-v3", "the glow material has a program cache key of its own (%s vs %s)" % (keys, man["key"]))
        st = C["stalker"]
        check(st["transparent"] and st["cloak"] > 0.9 and not C["reaper"]["transparent"], "a cloaking Stalker is drawn translucent (cloak %.2f), an uncloaked one is not" % st["cloak"])
        sh = res["shader"]
        check(all(sh[k] for k in ("glowMap", "light", "decl", "lit", "vert", "uniforms")),
              "the glow material patches three.js's own shader at anchors that exist (the person's lighting, then the glow map): %s" % sh)
    if res.get("holdsError"):
        check(False, "the hold poses ran (%s)" % res["holdsError"][:900])
        return
    H = res["holds"]
    check(all(v["finite"] for k, v in H.items() if isinstance(v, dict) and "finite" in v), "every hold kind poses without a NaN")
    check(H["berth"]["lie"] > 0.95 and abs(H["berth"]["rootX"] + 1.5708) < 0.08 and abs(H["berth"]["shLZ"]) < 0.2 and abs(H["berth"]["hipLX"]) < 0.1,
          "berth: lying supine, arms at the sides, legs straight (lie %.2f)" % H["berth"]["lie"])
    check(H["berthPanic"]["lie"] > 0.95 and H["berthPanic"]["elRange"] > 0.02, "berth: a struggle in slow motion while lying (elbow range %.3f)" % H["berthPanic"]["elRange"])
    f, fs, fa = H["frame"], H["frameStruggle"], H["frameSag"]
    check(f["lie"] < 0.05 and -0.35 < f["shLZ"] < -0.15 and 0.15 < f["shRZ"] < 0.35 and abs(f["hipLX"]) < 0.1,
          "frame: upright, the wrists clamped a little out from the sides (shLZ %.2f, shRZ %.2f)" % (f["shLZ"], f["shRZ"]))
    check(fs["elRange"] > 0.25 and f["elRange"] < 0.05, "frame: a struggle pulls at the cuffs (elbow range %.2f, still %.3f)" % (fs["elRange"], f["elRange"]))
    check(fa["headPitch"] > f["headPitch"] + 0.15 and fa["hipsY"] < f["hipsY"] - 0.3, "frame: sagging, the head lolls and the knees give (pitch %.2f / %.2f)" % (fa["headPitch"], f["headPitch"]))
    co = H["cocoon"]
    check(co["shLY"] < -1 and co["shRY"] > 1 and co["elL"] > 1.6 and co["lie"] < 0.05, "cocoon: upright with the arms crossed over the chest")
    lo, lr = H["loom"], H["loomResist"]
    check(abs(lo["hipLX"] - 1.5) < 0.1 and lo["knL"] < -1.3 and lo["hipsY"] < lo["legLen"] * 0.6 and lo["shLX"] > 0.6,
          "loom: seated, forearms forward into the sleeves (hips %.2f, shLX %.2f)" % (lo["hipLX"], lo["shLX"]))
    check(lo["corr"] < -0.5 and lo["elRange"] > 0.15, "loom: the hands worked in turn (correlation %.2f)" % lo["corr"])
    me = H["memory"]
    check(abs(me["hipLX"] - 1.5) < 0.1 and me["spineX"] > 0.1 and me["headPitch"] < -0.2 and me["lids"] and max(me["lids"]) == 0,
          "memory: seated, reclined, the head held back, the eyes held open (never a blink in 12 s: lids %s)" % sorted(set(me["lids"])))
    cr = H["cradle"]
    check(cr["hipLX"] > 1.7 and cr["knL"] < -2 and cr["shLX"] > 1 and abs(cr["gz"]) > 1.2,
          "cradle: curled (hips %.2f, knees %.2f, arms round the knees) and turned on her side (%.2f rad)" % (cr["hipLX"], cr["knL"], cr["gz"]))
    check(cr["after"] and all(abs(v) < 1e-9 for v in cr["after"]), "cradle: the figure is put back upright when the hold ends")
    og = H["organ"]
    check(og["headPitch"] < -0.25 and "o" in og["mouths"], "organ: the head tilted back, the mouth open on the hum (pitch %.2f, mouths %s)" % (og["headPitch"], sorted(set(og["mouths"]))))
    wh = H["wheel"]
    check(wh["phase"] > 6 and wh["hipRange"] > 0.5 and wh["lie"] < 0.05, "wheel: walking in place at the step speed (phase %.1f, thigh range %.2f)" % (wh["phase"], wh["hipRange"]))
    mw = H["maw"]
    check(mw["shLZ"] < -0.3 and mw["shRZ"] > 0.3 and mw["elRange"] > 0.01, "maw: rigid, arms a little out, trembling (shLZ %.2f, tremble %.3f)" % (mw["shLZ"], mw["elRange"]))
    ec, seat = H["echo"], H["echoSeat"]
    check(ec["lie"] < 0.05 and abs(ec["hipLX"] - 1.5708) < 0.4 and ec["kneeY"] > 0.2 and ec["soleY"] < 0.03 and ec["hipsY"] < H["standing"]["hipsY"] * 0.6,
          "echo: seated upright, never kneeling - the thighs about level (%.2f rad), the soles on the floor (%.3f m), the knees %.2f m above it, "
          "the hips %.1f px up (%.1f standing)" % (ec["hipLX"], ec["soleY"], ec["kneeY"], ec["hipsY"], H["standing"]["hipsY"]))
    check(abs(ec["thighLow"] - seat) < 0.03, "echo: she sits on the low bench's top (her thighs' undersides %.3f m over her soles; the bench %.2f m)" % (ec["thighLow"], seat))
    check(-0.2 <= ec["headPitch"] <= 0.3 and len(set(ec["openings"])) >= 3 and max(ec["openings"]) >= 0.3,
          "echo: the head about level (pitch %.2f), the mouth working as she is made to speak (%s)" % (ec["headPitch"], sorted(set(ec["openings"]))))
    for k, where in (("echoLookUp", "high above her"), ("echoLookSide", "at her side")):
        lk = H[k]
        check(-0.2 <= lk["pitchMin"] and lk["pitchMax"] <= 0.3 and lk["yawMax"] < 0.05
              and max(abs(lk["pitchMin"] - ec["headPitch"]), abs(lk["pitchMax"] - ec["headPitch"])) < 0.02,
              "echo: a look target %s neither lifts nor turns her head (pitch %.2f .. %.2f, %.2f without one; turned at most %.3f rad)"
              % (where, lk["pitchMin"], lk["pitchMax"], ec["headPitch"], lk["yawMax"]))
    held_open = {k: sorted(set(H[k]["mouths"]) & OPEN_MOUTHS) for k in ("echoQuiet", "echoCry", "echoHum")}
    check(not any(held_open.values()), "echo: silent, her mouth stays closed - afraid, crying, surprised or on a hum, never held open (%s)"
          % {k: sorted(set(H[k]["mouths"])) for k in held_open})
    for k in ("echoShort", "echoTall"):
        e2 = H[k]
        check(e2["soleY"] < 0.03 and e2["kneeY"] > 0.2 and abs(e2["hipLX"] - 1.5708) < 0.4 and abs(e2["thighLow"] - seat) < 0.03 and e2["lie"] < 0.05,
              "echo, a %.2f m woman: seated on the bench as well (the soles %.3f m, the knees %.2f m up, the thighs %.2f rad, their undersides %.3f m)"
              % (e2["H"], e2["soleY"], e2["kneeY"], e2["hipLX"], e2["thighLow"]))
    bm = H["beam"]
    check(bm["spun"] > 0.5 and bm["headPitch"] > 0.3, "beam: floating limp, turning slowly (turned %.2f rad, head %.2f)" % (bm["spun"], bm["headPitch"]))
    sl = H["sling"]
    check(sl["gx"] > 0.3 and all(abs(v) < 1e-9 for v in sl["after"]), "sling: floating limp and reclined (%.2f rad), upright again after" % sl["gx"])
    odd = H["odd"]
    check(all(o.get("ok") and o.get("lie", 1) < 0.05 for o in odd) and H["notObject"] is True,
          "unknown kinds and modes, junk numbers and a hold that is not an object are harmless: %s" % [o.get("err") or "%s/%s" % (o["k"], o["mode"]) for o in odd])
    check(H["lying"] == {"berth": True, "cradle": True, "frame": False, "proto": False}, "berth and cradle are lying holds, others (and '__proto__') are not")
    d = H["display"]
    check(d["finite"] and abs(d["shLZ"] + 1.4) < 0.1 and d["lie"] < 0.05 and abs(d["hipsY"] - d["legLen"]) < 0.01 and d["held"] is None,
          "a Display Stand's field still poses its person as before (arms out %.2f, never lying, holding nothing); a hold beside it is ignored" % d["shLZ"])


def g9_checks(res):
    """G9 (CLIENT 5.5) for the echo, on holdPose itself."""
    if res.get("g9Error"):
        check(False, "the echo's envelope ran (%s)" % res["g9Error"][:900])
        return
    G = res.get("g9")
    if not G:
        check(False, "the echo's envelope was measured")
        return
    check(G["n"] >= 3000 and not G["bad"], "G9: the echo stays inside the neutral envelope over the 32 modes and unknown ones x struggle and sag 0 or 1 x "
          "8 moments x three heights (%d poses; outside it: %s)" % (G["n"], G["bad"][:4]))
    check(G["kneeMin"] > 0.2 and G["soleMax"] < 0.03 and G["thighOff"] < 0.4,
          "G9: the echo always seated - the soles on the floor (within %.3f m), never a knee near it (the knees at least %.2f m up), the thighs within "
          "%.2f rad of level" % (G["soleMax"], G["kneeMin"], G["thighOff"]))
    check(G["headMin"] >= -0.2 and G["headMax"] <= 0.5, "G9: the echo's head never tipped back (headX %.2f .. %.2f)" % (G["headMin"], G["headMax"]))
    check(not G["talkBad"], "G9: her mouth moves only in the talking modes - made to speak, pleading, calling, talking, counting (%s)" % G["talkBad"])
    check(G["faces"] >= 2000 and not G["faceBad"], "G9: never an open-mouthed face, whatever she feels (%d faces; %s)" % (G["faces"], G["faceBad"][:3]))
    check(G["turned"] == 0, "G9: the echo's figure is never turned (%d)" % G["turned"])


def device_checks(res, seat):
    """The echo, the Maw and the Memory Loom drawn round a posed woman (DEVICES_JS)."""
    if not res:
        return
    if res.get("error"):
        check(False, "the devices ran round posed people (%s)" % res["error"][:900])
        return
    E = res["echo"]
    if not E:
        check(False, "the echo was drawn round posed women")
        return
    who = lambda c: "%.2f m, %s" % (c["h"], c["md"])                   # noqa: E731
    lo, hi = [min(c["pMin"][i] for c in E) for i in range(3)], [max(c["pMax"][i] for c in E) for i in range(3)]
    check(all(c["visible"] for c in E) and 3.9 <= lo[0] and hi[0] <= 4.9 and 0.0 <= lo[1] and hi[1] <= 2.6 and -3.6 <= lo[2] and hi[2] <= -0.4,
          "the echo's resonator plate rests at the side of her jaw - women of 1.50, 1.67 and 1.92 m in every mode her snapshot carries (%s; "
          "%d cases, twelve moments each): in her head's frame x %.2f..%.2f, y %.2f..%.2f, z %.2f..%.2f px, on its right side at the jaw line"
          % (", ".join(sorted({c["md"] for c in E})), len(E), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    mo, th, wi = min(E, key=lambda c: c["toMouth"]), min(E, key=lambda c: c["toThroat"]), max(E, key=lambda c: (c["inside"], c["deep"]))
    check(mo["toMouth"] > 0.12 and th["toThroat"] > 0.12 and wi["inside"] == 0 and min(c["n"] for c in E) > 100,
          "... the plate and its arm clear of her mouth (%.2f m at the nearest: %s) and her throat (%.2f m: %s); nothing of the cistern inside her "
          "head beyond her hair (%d vertices at the worst: %s; the deepest %.2f px)"
          % (mo["toMouth"], who(mo), th["toThroat"], who(th), wi["inside"], who(wi), wi["deep"]))
    tb, tt, so = (max(E, key=lambda c: abs(c["benchTop"] - (0.0625 + seat))), max(E, key=lambda c: c["thigh"]), max(E, key=lambda c: c["soles"]))
    check(abs(tb["benchTop"] - (0.0625 + seat)) < 0.005 and tt["thigh"] < 0.03 and so["soles"] < 0.03,
          "the echo's low bench: its top %.3f m over the floor (the seat %.2f m over her soles), her thighs' undersides on it (%.3f m off at the "
          "worst: %s), her soles on the carpet (%.3f m)" % (tb["benchTop"], seat, tt["thigh"], who(tt), so["soles"]))
    hp, sh = min(E, key=lambda c: c["hipIn"]), max(E, key=lambda c: c["shin"])
    check(hp["hipIn"] >= 0.05 and sh["shin"] == 0,
          "... and it stands under her, in her own frame: her hips over its slab (at least %.2f m inside its edges: %s; the slab x %.2f..%.2f, "
          "z %.2f..%.2f m), her shins clear of it (%d points of a shin inside it at the worst)" % ((hp["hipIn"], who(hp)) + tuple(hp["slab"]) + (sh["shin"],)))
    m = res["maw"]
    check(m["near"] > 0.3 and m["n"] > 1000, "the Sorting Maw: none of its solid parts within 0.3 m of her trunk and limbs - no feeler on her (the nearest, %s, "
          "%.2f m; %d vertices)" % (m["what"], m["near"], m["n"]))
    for me in res["memory"]:
        check(me["inside"] == 0 and me["n"] > 100, "the Memory Loom, a %.2f m woman: nothing of it inside her head, at most resting on her hair - no needle, "
              "no finger into it (%d of %d vertices deeper than 0.6 px; the deepest %.2f px)" % (me["H"], me["inside"], me["n"], me["deep"]))
    check(not res["errors"], "... drawn without an error (%s)" % res["errors"][:3])


def cocoon_checks(res):
    """The Lithic Cocoon round person.js's women (COCOON_JS): the content gate (no pod, no shell round her, nothing across
    her chest), G9 (its bands never through her at any height 1.50-1.92 m) and its static body clear of her - her body,
    clothes and hair, with the body language her snapshot carries, and the crowd's figure of her."""
    if not res:
        return
    if res.get("error"):
        check(False, "the cocoon ran round posed women (%s)" % res["error"][:900])
        return
    A, B, E, HS = res["A"], res["B"], res["E"], res["HS"]
    who = lambda c: "%.2f m %s f%d" % (c["h"], c["look"], c["f"])                  # noqa: E731
    check(len(A) == 12 and all(c["built"] and c["reach"] == 1 for c in A) and not res["errors"],
          "the Lithic Cocoon built round women of 1.50, 1.67 and 1.92 m - slim, broad, in a long skirt, in a long dress - at every "
          "facing, its bands reaching round each (%s; %s)" % ([(who(c), c["reach"]) for c in A if not (c["built"] and c["reach"] == 1)], res["errors"][:3]))
    bad = [(who(c), b, x["inside"], x["deep"]) for c in A for b, x in enumerate(c.get("bands") or []) if x["inside"]]
    worst = max((x["deep"] for c in A for x in c.get("bands") or []), default=None)
    few = [(who(c), b, x["n"]) for c in A for b, x in enumerate(c.get("bands") or []) if x["n"] < 400]
    check(not bad and not few and worst is not None and worst > -0.03, "G9: no band passes through her - her surface (every mesh: body, "
          "clothes, hair; sampled 6 mm apart in each band's height) never inside a band's solid deeper than 1 mm, hips, shins and both upper "
          "arms, every woman (%s; at the nearest %.1f mm %s; %s)" % (bad[:4], abs(1000 * worst) if worst is not None else -1,
                                                                    "inside" if worst is not None and worst > 0 else "clear of her", few[:3]))
    # (with the body language her snapshot carries - fitted as she settles, then two seconds of her mode and her feeling)
    ewho = lambda c: "%.2f m %s %s %s" % (c["h"], c["look"], c.get("md"), c.get("em"))      # noqa: E731
    EB = (res.get("EB") or []) + (res.get("EB2") or [])
    ebad = [(ewho(c), b, x["inside"], x["deep"]) for c in EB for b, x in enumerate(c.get("bands") or []) if x["inside"]]
    eworst = max((x["deep"] for c in EB for x in c.get("bands") or []), default=None)
    check(len(EB) == 2 * len(E) >= 66 and all(c["reach"] == 1 for c in EB) and not ebad and eworst is not None and eworst < 0,
          "... and with the body language her snapshot carries - fear, anxiety, sadness, shame and boredom at their strongest, in the modes "
          "they come with, 1.50-1.92 m, every build and outfit - as fitted and two seconds on (%d cases; %s; at the nearest %.1f mm clear)"
          % (len(EB), ebad[:4], abs(1000 * eworst) if eworst is not None else -1))
    loose = [(who(c), b, x["herFront"], x["bandFront"]) for c in A for b, x in enumerate(c.get("bands") or [])
             if not (0.004 < x["herFront"] - x["bandFront"] < 0.05)]
    check(not loose, "... and each band holds her: its front 4-50 mm in front of hers in its height (hips, shins; a clamp in front of her "
          "upper arm) (%s)" % loose[:4])
    lo = []
    for c in A:
        j, s, sl = c["joints"], c["joints"]["s"], [x["slab"] for x in c["bands"]]
        want = [(j["hips"] + 1.0 * s, j["hips"] + 3.0 * s), (j["knee"] - 4.2 * s, j["knee"] - 2.2 * s), (j["shoulder"] - 3.7 * s, j["shoulder"] - 1.8 * s)]
        for b, (y0, y1) in enumerate(sl):
            w0, w1 = want[min(b, 2)]
            if not (w0 - 0.002 <= y0 and y1 <= w1 + 0.002):
                lo.append((who(c), b, (y0, y1), (round(w0, 3), round(w1, 3))))
    check(not lo, "the bands at her own joints' heights: low round her hips (under her elbows), mid-shin, round her upper arms below the "
          "deltoid - fitted to each woman (%s)" % lo[:4])
    check(not any(c["across"] for c in A + EB), "nothing of any band across her chest: no band in front of it between her chest and neck "
          "joints within her chest's width, with or without her body language (%s)" % [(ewho(c), c["across"]) for c in A + EB if c["across"]][:4])
    check(res["staticFront"] >= 0.08, "no shell round her: nothing of the cocoon's static body in front of her middle (every vertex of its back-shell, "
          "towers, spine, ribs, crest, tracks, roots and tendrils at z >= 0.08 m in its frame; the nearest %.3f m)" % res["staticFront"])
    # her body, clothes and hair against the cocoon's static body as drawn (finding 1 of the verifier: a braid buried in the old
    # shell's middle, long skirts through its flanks, a broad tall woman's arms and hips through its towers and tracks)
    G = res.get("grid") or {}
    check(G.get("parts", 0) >= 30 and G.get("closed", 0) >= G.get("parts", 0) - 12 and all(n.startswith(("bone", "cart")) for n in G.get("open", [])),
          "the cocoon's static body voxelised as drawn: every part of kindDef('cocoon').parts(1) and its veins (%s parts; %s closed and filled by "
          "ray parity - the whole back-shell, its tracks, horns, ribs, spurs, roots and tendrils, the spine's core and ribs; marked by their "
          "surfaces only, the vertebrae, the clamps and the crest's webbing: %s; %s voxels of 5 mm)" % (G.get("parts"), G.get("closed"), G.get("open"), G.get("marked")))
    Ab = res.get("Abody") or []
    def body_bad(rows, name):
        # (off: samples or triangles of hers that left the grid's window, unseen: none may)
        return [(name(c), c["body"]["near"], c["body"]["inside"], c["body"]["cryst"], c["body"]["off"], c["body"]["ex"][:2]) for c in rows
                if c["body"]["near"] or c["body"]["cryst"] or c["body"]["off"] or c["body"]["tri"] < 400 or c["body"].get("err")]
    abad = body_bad(Ab, who)
    check(len(Ab) == 12 and not abad, "her body, clothes and hair never inside the cocoon's static body nor within a centimetre of it - its "
          "back-shell, towers, lips, tracks, spine, ribs, crest, roots and veins, and its crystals - women of 1.50, 1.67 and 1.92 m, slim, broad, "
          "a long skirt, a long dress, braided and long-haired, at every facing (her surface sampled 8 mm apart wherever it comes within 4 cm "
          "of the cocoon, four times in two seconds: %d of her triangles, %d sampled, %d samples; %s)"
          % (sum(c["body"]["tri"] for c in Ab), sum(c["body"]["kept"] for c in Ab), sum(c["body"]["n"] for c in Ab), abad[:3]))
    bname = lambda c: "%.2f m %s %s %s" % (c["h"], c["look"], c.get("md"), c.get("em") or "")   # noqa: E731
    rbad = body_bad(B + E + HS, bname)
    check(len(B) >= 27 and len(E) >= 30 and len(HS) >= 12 and not rbad,
          "... nor in any mode a cocoon captive shows (claustro's thrashing, calling with the head thrown back, despair's bowed head swinging a "
          "braid or a tail behind her), with fear, anxiety, sadness, shame and boredom at their strongest, nor with a ponytail, twin braids, "
          "a hime cut, long waves or buns, through two seconds of each (%d cases; %d triangles near it, %d samples; %s)"
          % (len(B) + len(E) + len(HS), sum(c["body"]["kept"] for c in B + E + HS), sum(c["body"]["n"] for c in B + E + HS), rbad[:3]))
    # her gaze: the snapshot's `look` turns her head up to 1.22 rad either way, bows it 0.6 and tips it back 0.5 (a braid or a tail then
    # swings out beside her, a wide brim's corners sweep round her and drop behind her)
    Gz = res.get("G") or []
    gname = lambda c: "%.2f m %s, %s %s" % (c["h"], c["look"], c["md"], c["em"] or "")   # noqa: E731
    gbad = body_bad(Gz, gname)
    still = [(gname(c), c["turn"], c["cr"]) for c in Gz if c["turn"][0] > -1.1 or c["turn"][1] < 1.1 or c["cr"] != 36]
    check(len(Gz) >= 66 and sum(1 for c in Gz if "cold and pain" in (c["em"] or "")) >= 14 and not gbad and not still and min(c["pitch"][0] for c in Gz) < -0.45 and max(c["pitch"][1] for c in Gz) > 0.55,
          "... nor wherever she looks: her head following someone who walks round behind her from one side to the other, low at her feet, level "
          "or up on a catwalk (turned %.2f to %.2f rad, bowed %.2f, tipped back %.2f), with braids, tails and long loose hair, the widest hats' "
          "brims - on a woman grief, cold and pain have sunk back, too, looking up from under them, in a panic, calling and listening - a hooded cloak and the fullest dress on the "
          "broadest build, 1.50 to 1.92 m, every geode grown (%d cases; %d triangles near it, %d samples; %s)" % (min((c["turn"][0] for c in Gz), default=0), max((c["turn"][1] for c in Gz), default=0), max((c["pitch"][1] for c in Gz), default=0),
                                   -min((c["pitch"][0] for c in Gz), default=0), len(Gz), sum(c["body"]["kept"] for c in Gz), sum(c["body"]["n"] for c in Gz), (gbad + still)[:3]))
    gband = [(gname(c), c["band"]) for c in Gz if c["band"]["inside"] or c["band"].get("reach") != 1 or c["band"]["across"] or c["band"]["deep"] >= 0]
    check(len(Gz) >= 66 and not gband, "... and no band through her hair as it swings, nor across her chest, while her head turns - fitted as she "
          "looks ahead, or already turned (%d cases, six times each; %s; at the nearest %.1f mm clear)"
          % (len(Gz), gband[:3], abs(1000 * max((c["band"]["deep"] for c in Gz), default=-1))))
    # her state changing while it holds her (the snapshot's em, cold, pain): her shoulders go back or forward with it, the bands with them
    Cs = res.get("C") or []
    cname = lambda c: "%.2f m %s: %s" % (c["h"], c["look"], c["em"])   # noqa: E731
    cbad = body_bad(Cs, cname)
    check(len(Cs) == 16 and not cbad, "... nor when what she feels changes while it holds her: from pride to grief, shivering with cold and in pain, all "
          "at once, or back - her shoulders %s cm toward the shell or away from it - slim, the broadest build, a long dress, a hooded cloak, 1.50 and "
          "1.92 m, through two seconds before and after (%d cases; %d triangles near it, %d samples; %s)"
          % ("/".join("%.0f" % (100 * v) for v in (min((c["dz"] for c in Cs), default=0), max((c["dz"] for c in Cs), default=0))), len(Cs),
             sum(c["body"]["kept"] for c in Cs), sum(c["body"]["n"] for c in Cs), cbad[:3]))
    still = [(cname(c), c["dz"]) for c in Cs if not (c["dz"] > 0.07 if c["em"].startswith("proud") else c["dz"] < -0.07)]
    cband = [(cname(c), {k: c["band"][k] for k in ("inside", "deep", "across", "ex")}) for c in Cs
             if c["band"]["inside"] or c["band"]["deep"] >= 0 or c["band"]["across"] or c["band"]["n"] < 12 or c["band"]["last"].get("reach") != 1]
    check(len(Cs) == 16 and not still and not cband, "... and the bands go with her: none of them inside her in the half second in which she "
          "sinks or straightens - every frame while she moves fastest - nor in the two seconds after (%d cases, %d moments each; %s; at the nearest %.1f mm clear)"
          % (len(Cs), min((c["band"]["n"] for c in Cs), default=0), (still + cband)[:3], abs(1000 * max((c["band"]["deep"] for c in Cs), default=-1))))
    slack = [(cname(c), b, x["herFront"], x["bandFront"]) for c in Cs for b, x in enumerate(c["band"]["last"].get("bands") or [])
             if not (0.004 < x["herFront"] - x["bandFront"] < 0.05)]
    # (a fit scans her whole figure: made when she moves, never frame after frame while she only breathes, trembles or shivers)
    busy = [(cname(c), c["fits"]) for c in Cs if not (1 <= c["fits"][1] - c["fits"][0] <= 40 and c["fits"][2] - c["fits"][1] <= 6)] + [c for c in res.get("fits") or [] if c[4] > 6]
    check(len(Cs) == 16 and not slack and len(res.get("fits") or []) >= 80 and not busy, "... holding her again as close as before (each band's front 4-50 mm "
          "in front of hers), fitted anew only as she moves: %s fits in the second and a half of a change, at most %d in the two seconds after it, and "
          "at most %d in five seconds of any mode and feeling that does not change - breathing, trembling (%s)"
          % ("-".join(str(f([c["fits"][1] - c["fits"][0] for c in Cs] or [0])) for f in (min, max)), max((c["fits"][2] - c["fits"][1] for c in Cs), default=0),
             max((c[4] for c in res.get("fits") or []), default=-1), (slack + busy)[:4]))
    St = res.get("S") or []
    sbad = [(c["h"], c["b"], c["body"]["near"], c["body"]["cryst"], c["body"]["off"], c["body"]["ex"][:2]) for c in St
            if c["body"]["near"] or c["body"]["cryst"] or c["body"]["off"] or c["body"]["tri"] < 400]
    check(len(St) == 5 and not sbad, "... nor the crowd's figure of her (a woman held out of the world: 1.50, 1.67 and 1.92 m, the slightest and "
          "the broadest, her back hair long) in every mode the crowd shows her in - enduring, dozing, in a panic, in despair - through two seconds "
          "of each (%d box faces, %d near it, %d samples; %s)" % (sum(c["body"]["tri"] for c in St), sum(c["body"]["kept"] for c in St), sum(c["body"]["n"] for c in St), sbad[:3]))
    # (not a vertex of it within her head's box at all - the towers' inner walls lean out of a head's way and the spine arches
    # back behind it; the nearest approach is printed, in px of her head)
    hd = [(c["h"], c["md"], c["em"], c["inside"], c["deep"]) for c in B + E + HS + Gz + Cs if c["inside"] or c["deep"] >= 0 or c["n"] < 1000]
    check(len(B) >= 27 and len(Gz) >= 66 and not hd, "her head and face free: nothing of the cocoon (its static body, the bands, the geodes) inside her head in "
          "two seconds of every mode a cocoon captive shows, women of 1.50, 1.67 and 1.92 m, and with the body language her snapshot carries "
          "(fear and anxiety throwing her head back as she calls, sadness and shame bowing it), her gaze turned as far as it turns and her feelings "
          "changing (%d cases; %s; at the nearest %.2f px clear of her head's box)"
          % (len(B) + len(E) + len(HS) + len(Gz) + len(Cs), hd[:4], -max((c["deep"] for c in B + E + HS + Gz + Cs), default=0)))
    check(len(St) == 5 and all(c["reach"] == 1 and c.get("inside") == 0 and c.get("deep", 0) < 0 for c in St),
          "... and round a stand-in (a woman held out of the world, the crowd's figure from the tile's look: 1.50, 1.67, 1.92 m, the slightest "
          "and the broadest build), its bands reach round the figure and never into its boxes (%s)"
          % [(c["h"], c["b"], c["reach"], c.get("inside"), c.get("deep")) for c in St])
    Em = res["empty"]
    check(Em["reach"] == 0 and Em["front"] >= 0.1 and Em["crystals"] == 28, "empty, its bands lie drawn back into the tracks - no shell standing "
          "open, nothing of it in front of the place where she would stand (the bands' nearest point z %.3f m; reach %s); its geodes as "
          "grown (%s crystals)" % (Em["front"], Em["reach"], Em["crystals"]))


def cocoon_modes(cm):
    """The modes a cocoon captive's snapshot carries - her own (KIND_MODES, shown through SPEC), talking with you,
    unconscious - each with the mind's struggle and sag for it, and the panic's struggle and the despair's sag at their worst."""
    modes = [[cm._hm("cocoon", m), cm.SPEC[m][1], cm.SPEC[m][2]] for m in cm.KIND_MODES["cocoon"] + ("talk", "limp")]
    return modes + [[cm._hm("cocoon", "claustro"), 1, 0], [cm._hm("cocoon", "despair"), 0, 1]]


def clothes_templates():
    """The server's clothes templates (the skin painter draws a long skirt or a dress from them)."""
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    from sentient.items import clothing as C
    return C.client_templates()


def captive_mind():
    """The server's captive mind, for its tables: the modes a snapshot carries, their struggle and sag, the panel's words."""
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    import sentient.hollow.captive_mind as cm
    return cm


def echo_modes(cm):
    """The modes an echo captive's snapshot carries - her own (KIND_MODES, shown through SPEC), talking with you,
    unconscious - each with the mind's struggle and sag for it, and the rage's struggle and the despair's sag at their worst."""
    modes = [[cm._hm("echo", m), cm.SPEC[m][1], cm.SPEC[m][2]] for m in cm.KIND_MODES["echo"] + ("talk", "limp")]
    return modes + [[cm._hm("echo", "rage"), 1, 0], [cm._hm("echo", "despair"), 0, 1]]


def panel_queries(cm):
    """What to ask devpanel.js: each kind with every mode name the server has - a mind's mode, the mode a snapshot shows
    for it, a plain word's."""
    names = set(cm.SPEC) | {v[0] for v in cm.SPEC.values()} | set(cm.PLAIN_WORDS) | set(cm.HM_OVER.values())
    return [[k, m] for k in PANEL_KINDS for m in sorted(names | set(cm.KIND_MODES[k]))]


def panel_words_checks(res, cm):
    """While the panel is open it follows her mode by her snapshot's hold.m, which shows the mind's mode by
    captive_mind.SPEC's first field (_hm: the echo's rage as 'struggle'). For every mode the mind has in each kind, the
    panel's words for the mode her snapshot then carries are the server's (captive_mind.WORDS; WP-08 names the Memory Loom's
    needles filaments), and the kind keeps no words under a mode its snapshot never carries (they could never be shown)."""
    if not res:
        return
    got = {(k, m): (w, base) for k, m, w, base in res}
    for k in PANEL_KINDS:
        shown = {}
        for m in cm.KIND_MODES[k]:
            hm = cm._hm(k, m)
            want = cm.WORDS[(k, m)].replace("needles", "filaments")
            shown[m] = (hm, got.get((k, hm), (None, None))[0], want[:1].upper() + want[1:])
        bad = {m: "%r, not %r" % (v[1], v[2]) for m, v in shown.items() if v[1] != v[2]}
        check(not bad, "the device panel, %s: as her mode changes it says what the server says, for every mode of hers (%s)%s"
              % (k, ", ".join(m if v[0] == m else "%s shown as %s" % (m, v[0]) for m, v in shown.items()), "; wrong: %s" % bad if bad else ""))
        carried = {cm._hm(k, m) for m in cm.KIND_MODES[k] + ("talk", "limp")} | {"enter"}
        stray = sorted(m for (k2, m), (w, base) in got.items() if k2 == k and w != base and m not in carried)
        check(not stray, "the device panel, %s: no words of its own under a mode her snapshot never carries there (%s)" % (k, stray or "none"))


def gear_checks(res):
    if res.get("gearError"):
        check(False, "the gear ran (%s)" % res["gearError"][:900])
        return
    G = res["gear"]
    on, off = G["on"], G["off"]
    check(on["crown"] and on["crownBehind"] > 0.1 and on["crownBelow"] < 0, "the Thrall Crown, its cable plug at the nape (%.2f m behind the head's middle)" % on["crownBehind"])
    check(on["mark"] == 1 and off["mark"] == 2, "the hive mark: the glowing sigil, then the scar")
    check(on["clamp"] and on["collarFront"] < -0.09 and on["collarY"] < 0.15, "the throat clamp, the tether fixed at its front (collarPoint %.2f m in front)" % on["collarFront"])
    check(on["grip"] < 0.12 and on["gripSide"] > 0, "gripPoint: at the right hand (%.3f m from it)" % on["grip"])
    check(not off["crown"] and off["crownPoint"] is None and not off["clamp"] and off["collarPoint"] is None, "crown and clamp come off with the snapshot (no points left)")
    check(G["collar"]["steel"] and G["collar"]["after"] is None, "a steel collar taken off leaves no ring for collarPoint")
    p = G["pulse"]
    check(p["maxStep"] < 0.08 and p["after"] > p["before"] + 0.3 and p["rise1s"] < p["after"] - 0.05,
          "a punishing crown brightens over a moment, never in a jump (its glow %.2f -> %.2f, the first second %.2f; largest step %.3f)"
          % (p["before"], p["after"], p["rise1s"], p["maxStep"]))
    check(p["same"], "the crown's throb is the same in every run (its phase from her appearance, not chance)")
    check(p["hz"] <= 2.0 and p["amp"] <= 0.23, "the crown's throb: %.2f Hz, +-%.0f %% (at most 2 Hz, +-22 %%)" % (p["hz"], p["amp"] * 100))


def work_checks(res):
    if res.get("workError"):
        check(False, "the work animation ran (%s)" % res["workError"][:900])
        return
    W = res.get("work")
    if not W:
        check(False, "the work animation was measured")
        return
    for name in ("wright", "keeper", "drone", "woman", "man"):
        w = W[name]
        i = w["idle"]
        # (standing: legs together and straight - a true form's caste bends them a little, as it stands everywhere -
        #  never a kneel or a squat)
        check(w["finite"] and w["lie"] < 0.05 and abs(w["hipLX"] - w["hipRX"]) < 0.05 and abs(w["knL"] - w["knR"]) < 0.05
              and abs(w["hipLX"]) < 0.25 and abs(w["knL"]) < 0.35,
              "at work (anim 'work'), %s: standing, legs together (hips %.2f/%.2f, knees %.2f/%.2f)" % (name, w["hipLX"], w["hipRX"], w["knL"], w["knR"]))
        check(w["shLX"] > 0.6 and w["shRX"] > 0.6 and 0.6 < w["elL"] < 1.5 and 0.6 < w["elR"] < 1.5 and abs(w["shLZ"]) < 0.3 and abs(w["shRZ"]) < 0.3
              and w["headX"] - i["headX"] > 0.15 and w["shLX"] - i["shLX"] > 0.4,
              "... both hands forward at the work, elbows bent, the head bent to it (shoulders %.2f/%.2f, %.2f idle; elbows %.2f/%.2f; "
              "head %.2f, %.2f idle)" % (w["shLX"], w["shRX"], i["shLX"], w["elL"], w["elR"], w["headX"], i["headX"]))
        check(0.05 < w["elRange"] < 0.6 and w["shRange"] < 0.4,
              "... busy in small motions, never a sweep (elbows move %.2f, shoulders %.2f)" % (w["elRange"], w["shRange"]))


def tells_checks(res):
    if res.get("tellsError"):
        check(False, "the tells ran (%s)" % res["tellsError"][:900])
        return
    T = res["tells"]
    check(T["night"]["max"] > 0.3 and T["dark"]["max"] > 0.3 and T["day"]["max"] == 0 and T["room"]["max"] == 0,
          "a Mask's glint shows in the dark (night %.2f, pitch dark %.2f), never in daylight or a lit room" % (T["night"]["max"], T["dark"]["max"]))
    check(max(T["night"]["step"], T["dark"]["step"]) < 0.06, "the glint fades in and out slowly, never a jump (largest step a frame %.3f)" % max(T["night"]["step"], T["dark"]["step"]))
    b = T["blinks"]
    check(b["n"] >= 8 and b["longGaps"] >= b["n"] * 0.5 and b["quick"] >= 1, "a Mask blinks after long stares, slowly or in a flutter (%s)" % b)
    check(T["humanBlinks"] >= 8, "a person still blinks every few seconds (%d a minute)" % T["humanBlinks"])
    check(T["trueBlinks"]["n"] >= 8 and T["trueBlinks"]["quick"] == 0, "a true form's glowing eyes blink slowly after long stares, never in a flutter (%s)" % T["trueBlinks"])
    g = T["glow"]
    check(g["amp"] <= 0.22 and g["hz"] <= 2, "the true form's glow breathes slowly: %.2f Hz, +-%.0f %%" % (g["hz"], g["amp"] * 100))
    c = T["cloak"]
    check(c["on"] and c["value"] > 0.9 and not c["depthWrite"] and c["bumped"] and c["offAgain"] and c["shim"] > 0,
          "the cloak: transparent while cloaked (the program switched), opaque again after; a Stalker's faint shimmer (%s)" % c)
    check(not T["humanCloak"], "a person never cloaks")


def dispose_checks(res):
    if res.get("disposeError"):
        check(False, "dispose ran (%s)" % res["disposeError"][:900])
        return
    for name, d in res["dispose"].items():
        check(not d["leaked"] and d["sharedFreed"] == 0 and d["own"] > 5,
              "dispose (%s): frees all %d of its own geometries, materials and textures (left: %s) and none of the %d shared" % (name, d["own"], d["leaked"][:6], d["shared"]))
    check(res["dispose"]["mask"]["glint"], "(the Mask's glint was built before it was freed)")


def entity_checks(res):
    if not res:
        return
    if res.get("error"):
        check(False, "entities.js ran (%s)" % res["error"][:900])
        return
    check(res["wheel"]["speeds"] and all(abs(s - 1.3) < 1e-9 for s in res["wheel"]["speeds"]), "the wheel: the gait driven at hold.sp while the body stays put (%s)" % res["wheel"]["speeds"][-3:])
    c = res["cradle"]
    check(c["held"] > 30 and c["nulls"] == 1 and c["last"][-1] is None, "the hold hook: holdPlace every frame of the hold, and once with null when it ends (%s)" % c)
    u = res["ufo"]
    check(1 <= u["asks"] <= 4, "a harrow-ship with no model yet is asked for again about once a second, not every frame (%d asks)" % u["asks"])
    check(u["updates"] == u["framesAfter"] and u["updates"] > 10 and u["allCtx"] and not u["label"], "the harrow-ship updated every frame with {dist, cam, now, rt}, no label")
    p = res["pick"]
    check(p["ufo"] != "u1" and p["berthLow"] == "h1" and p["frameChest"] == "w3",
          "picking: never the ship; a berth captive as lying, a frame captive out cold as standing (%s)" % p)
    lb = res["label"]
    check(lb["text"] and "Vex-7" in lb["text"] and "Reaper" in lb["text"] and lb["color"] == "#9dffbe" and not lb["plain"],
          "a true form's name tag: its designation and caste, in green (%s, %s)" % (lb["text"], lb["color"]))


class PageHandler(SimpleHTTPRequestHandler):
    """web/ as it is, but '/' is a bare page: the import map and nothing else (no game boots)"""
    def __init__(self, *a, **k):
        super().__init__(*a, directory=os.path.join(ROOT, "web"), **k)

    def do_GET(self):
        if self.path == "/":
            body = b'<!DOCTYPE html><html><head><script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script></head><body></body></html>'
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()

    def log_message(self, *a):
        pass


def browser_part(node):
    probe = subprocess.run([node, "-e", "require('playwright')"], capture_output=True, text=True, cwd=ROOT)
    if probe.returncode != 0:
        print("     (the browser part skipped: Playwright is not installed for Node)")
        return
    srv = ThreadingHTTPServer(("127.0.0.1", 0), PageHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    tmp = tempfile.mkdtemp(prefix="hollow_people_br_")
    try:
        with open(os.path.join(tmp, "br.mjs"), "w", encoding="utf-8") as f:
            f.write(BROWSER_JS)
        r = subprocess.run([node, os.path.join(tmp, "br.mjs"), "http://127.0.0.1:%d/" % srv.server_address[1]], capture_output=True, text=True,
                           timeout=180, cwd=ROOT)
        try:
            out = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the browser part ran (%s)" % (r.stderr.strip()[-900:] or r.stdout.strip()[-900:]))
            return
    finally:
        srv.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    res, errs = out["res"], out["errors"]
    check(res["person"] >= 1 and res["glow"] >= 1 and res["glError"] == 0 and not errs,
          "in a browser: a person's program and the glow program compile, separately (%d programs, %s)" % (res["programs"], errs[:2] or "no errors"))
    check(res["transparent"], "in a browser: the cloaked program compiles too")



# ---------------------------------------------------------------------------------------------- poses v2 (plan WP-19)
# G9 (CLIENT 5.5) over every pose the browser knows - the 10 device poses of the v1 kinds and every registered one - x the
# 32 modes and unknown ones x struggle and sag 0 or 1 x every kick (and none) at several ages x several moments; the arc's
# jolt never sags (audit E3: a flinch at its sound and light only, never the knees or the head down); no fasciculation;
# synthetic poses registered here prove the guard (legs apart, lying where it may not, a sag under the jolt are caught; a
# pose that throws or writes NaN leaves her standing still, finite); holdGroupMath, holdLying, holdSpeed and HOLD_KINDS
# through the registry; SEATS the same table as biomech's SEAT_DEFS.
REGISTRY_JS = PAGE_STUB + r"""
const P = await import('./person.mjs');
const PO = await import('./hollow/poses_all.mjs');
const BM = await import('./hollow/biomech.mjs');
const out = {};
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909, form: 'slim' };
const base = () => ({ chestX: 0.01, spineX: 0, spineZ: 0, chestY: 0, chestZ: 0, shLX: 0.03, shLZ: -0.08, shRX: 0.03, shRZ: 0.08, elL: 0.22, elR: 0.22,
  wrL: 0, wrR: 0, shLY: 0, shRY: 0, hipLX: 0, hipRX: 0, knL: 0, knR: 0, anL: 0, anR: 0, hipLZ: 0, hipRZ: 0, headZ: 0, pelvisY: 0, pelvisZ: 0 });
const finite = (p, o) => Object.values(p).every((v) => typeof v !== 'number' || Number.isFinite(v)) && [o.hipsY, o.lean, o.lie, o.talk, o.lids, o.spin].every(Number.isFinite);
// the envelope (CLIENT 5.5): reasons a target is outside it
const outside = (p, o, g, lyingOk, curlOk) => {
  const why = [];
  if (!finite(p, o) || ![g.rx, g.rz, g.pivot, g.ox, g.oy, g.oz].every(Number.isFinite)) why.push('not finite');
  if (Math.abs(p.hipLZ) > 0.08 || Math.abs(p.hipRZ) > 0.08 || p.hipLZ - p.hipRZ < -0.16) why.push('legs apart');
  if (!(p.hipLX >= -0.6 && p.hipLX <= 2.4 && p.hipRX >= -0.6 && p.hipRX <= 2.4) || Math.abs(p.hipLX - p.hipRX) > 0.9) why.push('hips');
  if (!(p.knL >= -2.45 && p.knL <= 0.05 && p.knR >= -2.45 && p.knR <= 0.05)) why.push('knees');
  if (!(p.shLZ >= -0.7 && p.shLZ <= 0.2 && p.shRZ >= -0.2 && p.shRZ <= 0.7)) why.push('arms wide');
  if (!(p.shLX >= -0.6 && p.shLX <= 2.6 && p.shRX >= -0.6 && p.shRX <= 2.6)) why.push('arms');
  if ((p.spineX || 0) + (p.chestX || 0) + (o.lean || 0) < -0.75) why.push('bent over');
  if (o.lie && !lyingOk) why.push('lying');
  if (o.lie && (p.hipLX > 1.7 || p.hipRX > 1.7)) why.push('lying, legs raised');
  if (!(g.rx >= -0.05 && g.rx <= 0.65)) why.push('turned back');
  if (Math.abs(g.rz) > (curlOk ? 1.6 : 0.05)) why.push('on her side');
  return why;
};
const KICK_AGES = [0, 0.05, 0.12, 0.3, 0.8, 1.6, 2.9];
const TIMES = [0, 0.37, 1.3, 2.9, 7.7, 15.1, 33.3];
const modes = Object.keys(PO.MODES).concat(['rage', 'zzz', '__proto__', 'constructor']);
// a pose's sweep: every mode x sg, sa x (no kick + every kick x ages) x moments; for the jolt, the same moment without it
// (lying is allowed hold by hold - only where holdLying says that very hold lies; turning her on her side only for a pose
// that curls: the cradle, or a registered pose that declares `curl`)
function sweep(k, opts = {}) {
  const m = new P.HumanModel(woman), g = {}, R = { n: 0, bad: [], sag: [], fascSame: true };
  const def = PO.poseDef(k), curl = !!opts.curl || !!(def && def.curl);
  const kicks = [null].concat(PO.KICKS);
  for (const mode of modes) for (const sg of [0, 1]) for (const sa of [0, 1]) for (const t of TIMES) for (const kick of kicks) {
    for (const ka of kick ? KICK_AGES : [-1]) {
      m.t = t;
      const hold = { k, m: mode, sg, sa, s: 1, kick, ka, u: 0.5, rc: 0.45, st: 2, sk: 3, tmp: 0.8, bp: 0.5, sup: 0, sat: 0, perch: 0, car: 0, lim: 1, cup: 0, ship: 0, drn: 0.5 };
      const p = base(), o = PO.holdPose(m, p, null, hold, 1 / 30);
      PO.holdGroupMath(m, hold, g);
      R.n++;
      const lying = PO.holdLying(hold) || !!opts.lyingOk;
      const why = outside(p, o, g, lying, curl || lying);
      if (why.length && R.bad.length < 8) R.bad.push([k, mode, sg, sa, t, kick, ka, why.join(' ')]);
      if (kick === 'jolt') {
        const q = base(), o2 = PO.holdPose(m, q, null, Object.assign({}, hold, { kick: null, ka: -1 }), 1 / 30);
        const kneeDown = Math.max(q.knL - p.knL, q.knR - p.knR), headDown = (p.headX || 0) - (q.headX || 0), hipsDown = o2.hipsY - o.hipsY;
        if ((kneeDown > 0.01 || headDown > 0.01 || hipsDown > 0.01) && R.sag.length < 6) R.sag.push([k, mode, sg, sa, t, ka, +kneeDown.toFixed(3), +headDown.toFixed(3)]);
      }
    }
    if (sg === 0 && sa === 0) {
      // a fasciculation sent anyway (the hub refuses it): the pose does not move for it
      const h1 = { k, m: mode, sg, sa, s: 1 }, h2 = Object.assign({}, h1, { kick: 'fasc', ka: 0.05 });
      m.t = t; const a = base(); PO.holdPose(m, a, null, h1, 1 / 30);
      m.t = t; const b = base(); PO.holdPose(m, b, null, h2, 1 / 30);
      if (JSON.stringify(a) !== JSON.stringify(b)) R.fascSame = false;
    }
  }
  return R;
}
// one mode of a pose at rest: is she drawn lying where that hold does not declare it? (G9's lying rule, hold by hold)
function sweep1(k, mode) {
  const m = new P.HumanModel(woman), g = {};
  const hold = { k, m: mode, sg: 0, sa: 0, s: 1 }, p = base(), o = PO.holdPose(m, p, null, hold, 1 / 30);
  PO.holdGroupMath(m, hold, g);
  return outside(p, o, g, PO.holdLying(hold), false).includes('lying');
}
try {
  const D = ['berth', 'frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'wheel', 'maw', 'echo'];
  out.builtin = {};
  for (const k of D) out.builtin[k] = sweep(k, { curl: k === 'cradle' });
  // poses registered as the kinds' modules do: a good one, and the faults G9 must catch
  const reg = (name, def) => PO.registerPose(name, def);
  const good = reg('zz_good', { pose(p, o, C) { PO.recline(p, C.B, o, C.px, 0.4, 0.2, 0.75); PO.restArms(p); PO.flinch(p, PO.kickEnv(C.hold, 'jolt', 0.06, 0.12, 0.5));
    if (C.md.talk) p.headY = (p.headY || 0) + 0.3 * C.side; }, recline: 0.4, head: 0.6,
    checks(T) { const r = T.pose({ k: 'zz_good', m: 'endure' }); return [[Math.abs(r.gx - 0.4) < 0.02, 'the couch leans her back 0.4 rad (' + r.gx.toFixed(3) + ')']]; } });
  const spread = reg('zz_spread', { pose(p, o) { PO.stand(p); PO.arms(p, 0.1); p.hipLZ = -0.3; p.hipRZ = 0.3; o.follow = true; } });
  const lies = reg('zz_lies', { pose(p, o) { PO.lieBack(p, o); } });
  const sags = reg('zz_sags', { pose(p, o, C) { PO.stand(p); PO.arms(p, 0.1); const k = PO.kickEnv(C.hold, 'jolt', 0.06, 0.4, 1.4); p.knL -= 0.3 * k; p.knR -= 0.3 * k; p.headX = (p.headX || 0) + 0.3 * k; o.follow = true; } });
  const bed = reg('zz_bed', { pose(p, o, C) { if (C.hold.m === 'watch') { PO.stand(p); PO.arms(p, 0.08); o.follow = true; } else PO.lieBack(p, o); },
    lying: (h) => h.m !== 'watch' });
  const walker = reg('zz_walk', { pose(p, o, C) { PO.walkLegs(p, C.m, 0.3); PO.arms(p, 0.08); o.follow = true; }, speed: 0.6 });
  const pacer = reg('zz_pace', { pose(p, o, C) { PO.walkLegs(p, C.m, 0.3); PO.arms(p, 0.08); o.follow = true; }, speed: (h) => (h.sat ? 0 : 0.9) });
  // lying declared only by mode (dozing, enduring) but drawn lying in every mode; curled on her side by its own group turn,
  // declared (curl) and not lying - G9 judges each hold by what that hold declares
  const lieSome = reg('zz_lie_some', { pose(p, o) { PO.lieBack(p, o); }, lying: (h) => h.m === 'doze' || h.m === 'endure' });
  const curler = reg('zz_curl', { pose(p, o, C) {
    p.hipLX = 2.0; p.hipRX = 1.9; p.knL = -2.3; p.knR = -2.35; p.anL = -0.3; p.anR = -0.3; p.hipLZ = 0; p.hipRZ = 0;
    p.shLX = 1.25; p.shRX = 1.25; p.shLY = -0.45; p.shRY = 0.45; p.shLZ = 0.1; p.shRZ = -0.1; p.elL = 1.45; p.elR = 1.45;
    p.spineX = (p.spineX || 0) - 0.3; p.chestX = (p.chestX || 0) - 0.3; p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
    o.hipsY = C.B.legLen * 0.45; o.look = false; o.headLying = true; },
    curl: true, group(mm, h, g) { g.rz = 1.45; g.pivot = (mm.B ? mm.B.legLen * 0.45 : 6) * (mm.s || 0.055); } });
  const curlUndeclared = reg('zz_curl_undeclared', { pose(p, o) { PO.stand(p); PO.arms(p, 0.08); o.follow = true; },
    group(mm, h, g) { g.rz = 1.45; g.pivot = 0.3; } });
  const thrower = reg('zz_throw', { pose() { throw new Error('a broken pose module'); } });
  const nanner = reg('zz_nan', { pose(p) { p.shLX = NaN; p.knL = Infinity; } });
  const refused = [reg('berth', { pose() {} }), reg('Zz-bad', { pose() {} }), reg('zz_good', { pose() {} }), reg('zz_none', {}), reg('zz_good', null)];
  out.registry = { good, spread, lies, sags, bed, walker, pacer, thrower, nanner, lieSome, curler, curlUndeclared, refused, kinds: PO.holdKinds(), registered: PO.registeredPoses(),
    builtinsFirst: PO.HOLD_KINDS.slice(0, 12), errors: PO.POSE_ERRORS.slice() };
  out.reg = {};
  for (const k of ['zz_good', 'zz_spread', 'zz_lies', 'zz_sags', 'zz_bed', 'zz_walk', 'zz_lie_some', 'zz_curl', 'zz_curl_undeclared']) out.reg[k] = sweep(k);
  // the lying faults of zz_lie_some, by mode: never in the two modes it declares, in every other
  const ls = new Set(), lsOk = new Set();
  for (const mode of modes) { const r = sweep1('zz_lie_some', mode); (r ? ls : lsOk).add(mode); }
  out.lieSomeModes = { lying: [...ls].length, ok: [...lsOk].sort() };
  out.modes = modes;
  // a broken pose: standing still, finite, the error kept
  const m = new P.HumanModel(woman);
  const broken = {};
  for (const k of ['zz_throw', 'zz_nan']) { const p = base(), o = PO.holdPose(m, p, null, { k, m: 'endure' }, 1 / 30);
    broken[k] = { finite: finite(p, o), lie: o.lie, follow: o.follow, shLZ: p.shLZ, hipLX: p.hipLX }; }
  out.broken = broken;
  out.brokenErrors = PO.POSE_ERRORS.slice();
  // a pose that bends her, turns her head and sets her carriage, then breaks - it throws, writes NaN into a joint, or NaN
  // into its carriage: nothing it wrote is kept. She is drawn exactly as a pose that broke before writing anything
  // (zz_throw), inside G9, and the figure is not turned (its recline, its group) while the pose stays broken
  const bend = (p, o) => {
    p.spineX = -1.2; p.chestX = -0.4; p.chestZ = 0.3; p.chestY = 0.4; p.spineZ = 0.3; p.headX = 1.18; p.headY = 1.0; p.headZ = 0.5; p.neckX = 0.4;
    p.pelvisY = 0.3; p.pelvisZ = 0.2; p.shLX = 2.0; p.shLY = -1.2; p.shRZ = 0.6; p.elL = 2.0; p.knL = -2.0; p.hipLX = 1.6; p.hipLZ = -0.4; p.anR = 0.9; p.wrL = 0.7;
    o.lean = 0.5; o.lie = 1; o.spin = 2; o.follow = false; o.look = false; o.headLying = true; o.lids = 0; o.noBlink = true; o.talk = 1; o.hipsY = 3;
    PO.face(o, 'scared', 1); PO.gaze(o, 0.9, 0.9);
  };
  reg('zz_bend_throw', { pose(p, o) { bend(p, o); throw new Error('bent, then broken'); }, recline: 0.5 });
  reg('zz_bend_nan', { pose(p, o) { bend(p, o); p.hipRX = NaN; }, group(mm, h, g) { g.rz = 1.4; g.pivot = 0.5; } });
  reg('zz_bend_carriage', { pose(p, o) { bend(p, o); o.hipsY = NaN; }, recline: 0.3 });
  const JKEYS = ['chestX', 'spineX', 'spineZ', 'chestY', 'chestZ', 'shLX', 'shLY', 'shLZ', 'shRX', 'shRY', 'shRZ', 'elL', 'elR', 'wrL', 'wrR', 'hipLX', 'hipRX',
    'hipLZ', 'hipRZ', 'knL', 'knR', 'anL', 'anR', 'pelvisY', 'pelvisZ', 'headX', 'headY', 'headZ', 'neckX'];
  const snapP = (p) => JKEYS.map((k) => (typeof p[k] === 'number' ? +p[k].toFixed(9) : String(p[k])));
  const snapO = (o) => [o.hipsY, o.lean, o.lie, o.spin, o.follow, o.look, o.headLying, o.lids, o.noBlink, o.talk, o.expr ? o.expr.join(':') : null, o.gaze ? o.gaze.join(':') : null];
  const bent = {};
  for (const mode of ['endure', 'panic', 'doze', 'talk', 'zzz']) for (const t of [0.4, 7.7]) {
    const mr = new P.HumanModel(woman); mr.t = t;
    const pr = base(), orf = PO.holdPose(mr, pr, null, { k: 'zz_throw', m: mode, s: 1 }, 1 / 30);
    const ref = JSON.stringify([snapP(pr), snapO(orf)]);
    for (const k of ['zz_bend_throw', 'zz_bend_nan', 'zz_bend_carriage']) {
      const mm = new P.HumanModel(woman); mm.t = t;
      const hold = { k, m: mode, s: 1 }, p = base(), o = PO.holdPose(mm, p, null, hold, 1 / 30), g = {};
      PO.holdGroupMath(mm, hold, g);
      const why = outside(p, o, g, false, false);
      const r = bent[k] || (bent[k] = { n: 0, diff: [], out: [], turn: [] });
      r.n++;
      if (JSON.stringify([snapP(p), snapO(o)]) !== ref && r.diff.length < 2) r.diff.push([mode, t, { spineX: p.spineX, chestX: p.chestX, headX: p.headX, headY: p.headY, lean: o.lean, lie: o.lie }]);
      if (why.length && r.out.length < 2) r.out.push([mode, t, why.join(' ')]);
      if ((g.rx !== 0 || g.rz !== 0 || g.pivot !== 0) && r.turn.length < 2) r.turn.push([mode, t, g.rx, g.rz, g.pivot]);
    }
  }
  out.bent = bent;
  // the registered pose's own checks, through the suite's toolkit
  const T = { pose: (hold, secs = 2) => { const mm = new P.HumanModel(woman); for (let i = 0; i < secs * 30; i++) { mm.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, {}); mm.holdPlace(hold, 1 / 30); }
    return { gx: mm.group.rotation.x, gz: mm.group.rotation.z, lie: mm.cur.lie || 0 }; } };
  out.checks = {};
  for (const name of PO.registeredPoses()) { const def = PO.poseDef(name); if (def && typeof def.checks === 'function') { try { out.checks[name] = def.checks(T); } catch (e) { out.checks[name] = [[false, String(e)]]; } } }
  // the group turn through the registry: a recline about the seated hips, hold.rc winning (clamped); zeros on a null hold
  const g = {};
  PO.holdGroupMath(m, { k: 'zz_good' }, g); const rec = { rx: g.rx, pivot: g.pivot };
  PO.holdGroupMath(m, { k: 'zz_good', rc: 0.55 }, g); const rc = g.rx;
  PO.holdGroupMath(m, { k: 'zz_good', rc: 9 }, g); const rcMax = g.rx;
  PO.holdGroupMath(m, null, g); const nul = [g.rx, g.rz, g.pivot, g.ox, g.oy, g.oz];
  for (let i = 0; i < 60; i++) m.holdPlace({ k: 'zz_good', m: 'endure' }, 1 / 30);
  const turned = [m.group.rotation.x, m.group.position.y, m.group.position.z];
  m.holdPlace(null, 0);
  const back = [m.group.rotation.x, m.group.rotation.y, m.group.rotation.z, m.group.position.x, m.group.position.y, m.group.position.z, m.holdTurn];
  out.group = { rec, rc, rcMax, nul, turned, back, seatH: 0.04 + m.B.legD * 0.3 * m.s };
  out.lying = { bed: PO.holdLying({ k: 'zz_bed', m: 'doze' }), bedWatch: PO.holdLying({ k: 'zz_bed', m: 'watch' }), lies: PO.holdLying({ k: 'zz_lies' }),
    good: PO.holdLying({ k: 'zz_good' }), cradle: PO.holdLying({ k: 'cradle' }), berth: PO.holdLying({ k: 'berth' }), junk: PO.holdLying({ k: 7 }) };
  // a pace that reads the model (her height, her legs): given in her own body as in the crowd's - her cycle runs on
  reg('zz_stride', { pose(p, o, C) { PO.walkLegs(p, C.m, 0.3); PO.arms(p, 0.08); o.follow = true; }, speed: (h, md) => 0.5 + md.s * 2 });
  const sm = new P.HumanModel(woman), ph0 = sm.phase;
  for (let i = 0; i < 30; i++) sm.update(1 / 30, { anim: 'idle', hold: { k: 'zz_stride', m: 'endure' } });
  const strode = (sm.phase - ph0) / Math.PI * sm.dims.legLen * 1.15, wants = 0.5 + sm.s * 2;
  out.speed = { live: [+strode.toFixed(3), +wants.toFixed(3)], walk: PO.holdSpeed({ k: 'zz_walk' }), walkSp: PO.holdSpeed({ k: 'zz_walk', sp: 1.4 }), walkJunk: PO.holdSpeed({ k: 'zz_walk', sp: 'x' }), pace: PO.holdSpeed({ k: 'zz_pace' }),
    paceSat: PO.holdSpeed({ k: 'zz_pace', sat: 1 }), good: PO.holdSpeed({ k: 'zz_good' }), wheel: PO.holdSpeed({ k: 'wheel' }), wheelSp: PO.holdSpeed({ k: 'wheel', sp: 9 }) };
  // SEATS (poses.js) and SEAT_DEFS (biomech.js): one table
  const sb = {};
  for (const k of new Set(Object.keys(PO.SEATS).concat(Object.keys(BM.SEAT_DEFS)))) {
    const a = PO.SEATS[k], b = BM.SEAT_DEFS[k];
    sb[k] = !a || !b ? 'missing' : (a.h === b.h && (a.back || 0) === (b.back || 0) && JSON.stringify(a.arm || null) === JSON.stringify(b.arm || null) && !!a.lying === !!b.lying) ? 'same' : 'differs';
  }
  out.seats = { sb, hammock: 'hammock' in PO.SEATS, capsule: PO.SEATS.capsule };
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""

# The crowd agreement (CLIENT 11.3): for each v1 device kind's stand-in hold, a live HumanModel and a crowd figure
# (standins.js, its look from the woman's appearance) posed by the same hold for 3 s from the same clock: 12 joint world
# positions within 2 cm - standing, seated, curled on her side, lying, walking on the wheel.
AGREE_JS = PAGE_STUB + r"""
const THREE = await import('three');
const P = await import('./person.mjs');
const S = await import('./hollow/standins.mjs');
const out = {};
try {
  const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.2, build: 0, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 4242, form: 'slim' };
  const J12 = ['head', 'chest', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'wristL', 'wristR', 'kneeL', 'kneeR', 'ankleL', 'ankleR'];
  const v = new THREE.Vector3(), w = new THREE.Vector3();
  const res = {};
  for (const kind of Object.keys(S.V1_STANDINS)) {
    const spec = S.standinSpec(kind, null);
    for (const mode of [spec.mood.on].concat(spec.mood.mix.map((x) => x[0]))) {
      for (const h of [1.52, 1.67, 1.86]) {
        const app = Object.assign({}, woman, { h });
        const look = S.lookOfApp(app, null);
        const hold = { k: S.poseOfSlot(spec.pose, 0), m: mode, sg: 0, sa: 0, ey: NaN, at: [0, 60, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
        const m = new P.HumanModel(app);
        const obj = new THREE.Group(); obj.add(m.group); obj.position.set(3.5, 60.0625, -2.5); obj.rotation.y = 0.7;
        const F = new S.Figure(); F.reset(look, 0);
        obj.updateMatrixWorld(true); F.world.copy(obj.matrixWorld);
        m.t = 0; F.M.t = 0;
        let worst = 0, worstJ = '';
        for (let i = 0; i < 120; i++) {
          m.holdPlace(hold, 1 / 40);
          m.update(1 / 40, { anim: 'idle', pose: 'hold', hold }, {});
          F.pose(hold, 1 / 40);
          if (i < 90) continue;
          obj.updateMatrixWorld(true);
          for (const j of J12) {
            m.j[j].getWorldPosition(v); F.point(j, 0, 0, 0, w);
            const d = v.distanceTo(w);
            if (d > worst) { worst = d; worstJ = j; }
          }
        }
        const key = kind + ':' + mode + ':' + h;
        res[key] = { worst: +worst.toFixed(4), j: worstJ, s: [m.s, F.M.s], ph: [m.holdPh, F.M.holdPh] };
      }
    }
  }
  out.agree = res;
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""


def registry_checks(res):
    if not res or res.get("error"):
        check(False, "the poses v2 registry ran (%s)" % ((res or {}).get("error") or "no result")[:1200])
        return
    B = res["builtin"]
    bad = {k: v["bad"][:2] for k, v in B.items() if v["bad"]}
    n = sum(v["n"] for v in B.values())
    check(n > 100000 and not bad, "G9: the ten device poses stay inside the neutral envelope over the 32 modes and unknown ones x struggle and sag 0 "
          "or 1 x every kick at seven ages and none x seven moments, their figure's turn included (%d targets; %s)" % (n, bad or "none outside"))
    sag = {k: v["sag"][:2] for k, v in B.items() if v["sag"]}
    check(not sag, "the arc's jolt never sags a device pose: no knee bends further, the head never drops, the hips never sink (%s)" % (sag or "none"))
    check(all(v["fascSame"] for v in B.values()) and "fasc" not in res["registry"]["kinds"], "no fasciculation: a 'fasc' kick moves no pose (audit E3)")
    R, G = res["registry"], res["reg"]
    check(R["good"] and R["spread"] and R["lies"] and R["sags"] and R["bed"] and R["walker"] and R["thrower"] and R["nanner"] and not any(R["refused"]),
          "registerPose takes a kind's pose module, refuses a built-in name, a bad name, a second pose of a taken name and a pose without its function (%s)" % R["refused"])
    check(R["kinds"][:12] == R["builtinsFirst"] and all(k in R["kinds"] for k in ("zz_good", "zz_walk")) and R["kinds"].count("zz_good") == 1,
          "HOLD_KINDS is derived: the built-in kinds, then every registered pose once (%s)" % R["kinds"][12:])
    check(not G["zz_good"]["bad"] and not G["zz_good"]["sag"] and not G["zz_bed"]["bad"] and not G["zz_walk"]["bad"],
          "G9 over the registry: a registered couch pose (with a flinch at the jolt), a bed by mode and a walker stay inside the envelope (%s)"
          % ([G[k]["bad"][:1] for k in ("zz_good", "zz_bed", "zz_walk")]))
    ls = res["lieSomeModes"]
    lb = [x for x in G["zz_lie_some"]["bad"] if "lying" in x[-1]]
    check(lb and ls["ok"] == ["doze", "endure"] and ls["lying"] == len(res["modes"]) - 2,
          "G9 judges lying hold by hold: a pose that declares lying only dozing or enduring but lies in every mode is caught in the %d others, "
          "never in those two (%s)" % (ls["lying"], ls["ok"]))
    check(not G["zz_curl"]["bad"] and any("on her side" in x[-1] for x in G["zz_curl_undeclared"]["bad"]),
          "a registered pose that declares `curl` may turn her on her side (its group turn) without lying; one that does not declare it is "
          "caught (%s, %d caught)" % (G["zz_curl"]["bad"][:1], len(G["zz_curl_undeclared"]["bad"])))
    sp = [x for x in G["zz_spread"]["bad"] if "legs apart" in x[-1]]
    li = [x for x in G["zz_lies"]["bad"] if "lying" in x[-1]]
    sg = G["zz_sags"]["sag"]
    check(sp and li and sg, "... and it catches a registered pose with the legs apart (%d), one lying though it is no lying kind (%d) and one that sags at the "
          "jolt (%d)" % (len(G["zz_spread"]["bad"]), len(G["zz_lies"]["bad"]), len(sg)))
    b = res["broken"]
    check(all(v["finite"] and v["lie"] == 0 and v["follow"] for v in b.values()) and any("zz_throw" in e for e in res["brokenErrors"]),
          "a pose module that throws or writes NaN leaves her standing still, every value finite; the error is kept (%s)" % b)
    bt = res["bent"]
    check(sorted(bt) == ["zz_bend_carriage", "zz_bend_nan", "zz_bend_throw"] and all(v["n"] == 10 and not v["diff"] and not v["out"] and not v["turn"] for v in bt.values()),
          "a pose module that bends her, turns her head and sets her carriage before it breaks (a throw, NaN in a joint, NaN in its carriage) "
          "keeps nothing of it: she is drawn exactly as a pose that broke before writing anything, inside G9, the figure not turned (its "
          "recline or group off while it is broken) - 5 modes x 2 moments each (%s)" % {k: (v["diff"] or v["out"] or v["turn"] or "same") for k, v in bt.items()})
    ck = res["checks"]
    check(ck.get("zz_good") and all(c[0] for c in ck["zz_good"]), "a registered pose's own checks run through the suite (%s)" % ck)
    g = res["group"]
    check(abs(g["rec"]["rx"] - 0.4) < 1e-9 and abs(g["rec"]["pivot"] - g["seatH"]) < 1e-9 and abs(g["rc"] - 0.55) < 1e-9 and g["rcMax"] == 0.65,
          "holdGroupMath: a recline about the seated hips (pivot %.3f m); the device's rc wins, clamped to 0.65 (%s)" % (g["seatH"], g))
    check(g["nul"] == [0, 0, 0, 0, 0, 0] and g["turned"][0] > 0.35 and all(x == 0 for x in g["back"][:6]) and g["back"][6] is None,
          "holdGroup turns the figure for a reclining pose and puts it back to exact zeros when the hold ends (%s)" % g["back"])
    ly = res["lying"]
    check(ly == {"bed": True, "bedWatch": False, "lies": False, "good": False, "cradle": True, "berth": True, "junk": False},
          "holdLying: the berth and the cradle, a registered pose that declares it (by its mode, for one that lies in some); never a pose that "
          "does not declare it, whatever it draws (%s)" % ly)
    s2 = res["speed"]
    check(s2["walk"] == 0.6 and s2["walkSp"] == 1.4 and s2["walkJunk"] == 0.6 and s2["pace"] == 0.9 and s2["paceSat"] == 0 and s2["good"] is None
          and s2["wheel"] == 1.1 and s2["wheelSp"] == 3, "holdSpeed: a registered walker's pace (hold.sp wins), a pace by its hold, none for a seated pose, the wheel's (%s)" % s2)
    check(abs(s2["live"][0] - s2["live"][1]) < 0.02 and s2["live"][1] > 0.55, "... and a pace that reads her model (m.s, m.dims) moves her own legs as it moves the crowd's (%s m walked in a second, %s asked)" % tuple(s2["live"]))
    se = res["seats"]
    check(all(v == "same" for v in se["sb"].values()) and not se["hammock"] and se["capsule"]["h"] == 0.11,
          "SEATS and biomech's SEAT_DEFS are one table: every seat the same height, back and arm rests; no hammock (audit A3); the car's seat 0.11 m (%s)" % se["sb"])


def agree_checks(res):
    if not res or res.get("error"):
        check(False, "the crowd agreement ran (%s)" % ((res or {}).get("error") or "no result")[:1200])
        return
    A = res["agree"]
    worst = max(A.values(), key=lambda r: r["worst"])
    bad = {k: (v["worst"], v["j"]) for k, v in A.items() if v["worst"] > 0.02}
    check(len(A) >= 45 and not bad, "the crowd agreement: a live woman and her crowd figure, posed by the same hold, within 2 cm at 12 joints for every v1 "
          "stand-in pose and mood at 1.52, 1.67 and 1.86 m (%d cases; worst %.4f m at %s; %s)" % (len(A), worst["worst"], worst["j"], bad or "all within"))
    check(all(abs(v["s"][0] - v["s"][1]) < 1e-9 and abs(v["ph"][0] - v["ph"][1]) < 1e-9 for v in A.values()),
          "... the same scale and her own phase (from her seed) in both")

# ---------------------------------------------------------------------------------------------- every registered pose
# (a kind's own: web/js/hollow/pose_<key>.js through poses_all.js) judged as the built-in ones are: G9 over the 35 modes x
# struggle and sag 0 or 1 x the kicks x moments, with every set of extras its gallery rows show (what the device's hx gives
# her pose) and at three heights; the jolt a flinch, never a sag; its own `checks` (asserted here: a pose that brings none is
# named too); the crowd's figure within 2 cm of the live woman. The whole sweep with --kind, a thinned one over all of them.
POSES_JS = PAGE_STUB + r"""
const CFG = /*CFG*/{};
const THREE = await import('three');
const P = await import('./person.mjs');
const PO = await import('./hollow/poses_all.mjs');
const SI = await import('./hollow/standins.mjs');
(await import('./reg.mjs')).setReg({ clothes: CFG.clothes });
/*OUTSIDE*/
const HEIGHTS = [1.5, 1.67, 1.92];
const AGES = CFG.full ? KICK_AGES : [0.05, 0.3, 1.6], WHEN = CFG.full ? TIMES : [0, 2.9, 15.1];
const at = (h) => Object.assign({}, woman, { h });
const J12 = ['head', 'chest', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'wristL', 'wristR', 'kneeL', 'kneeR', 'ankleL', 'ankleR'], v = new THREE.Vector3(), w = new THREE.Vector3();
const T = { pose: (hold, secs = 2) => { const mm = new P.HumanModel(woman); for (let i = 0; i < secs * 30; i++) { mm.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, {}); mm.holdPlace(hold, 1 / 30); }
  return { gx: mm.group.rotation.x, gz: mm.group.rotation.z, lie: mm.cur.lie || 0 }; } };
const out = { registered: PO.registeredPoses(), poses: {} };
for (const k of out.registered) {
  if (CFG.only && !CFG.only.includes(k)) continue;
  const r = out.poses[k] = { n: 0, bad: [], sag: [], sets: 0, checks: null, agree: [0, ''], errs: [] }, def = PO.poseDef(k), g = {};
  try {
    const sets = [{}];
    for (const row of Array.isArray(def.gallery) ? def.gallery : []) { const c = Object.assign({}, row.hold || {}); for (const x of ['m', 'sg', 'sa', 'ey', 'k']) delete c[x];
      if (!sets.some((x) => JSON.stringify(x) === JSON.stringify(c))) sets.push(c); }
    r.sets = sets.length;
    for (const h of HEIGHTS) {
      const m = new P.HumanModel(at(h));
      for (const cb of sets) for (const s of [0, 1]) for (const mode of modes) for (const sg of [0, 1]) for (const sa of [0, 1]) for (const t of WHEN) for (const kick of [null].concat(PO.KICKS)) for (const ka of kick ? AGES : [-1]) {
        if (s && !CFG.full && kick) continue;
        m.t = t;
        const hold = Object.assign({}, cb, { k, m: mode, sg, sa, s, kick, ka }), p = base(), o = PO.holdPose(m, p, null, hold, 1 / 30), hips = o.hipsY;
        PO.holdGroupMath(m, hold, g);
        r.n++;
        const lying = PO.holdLying(hold), why = outside(p, o, g, lying, !!def.curl || lying);
        if (m.poseBroken) why.push('it threw or wrote NaN');
        if (why.length && r.bad.length < 6) r.bad.push([h, mode, 'sg ' + sg, 'sa ' + sa, 't ' + t, kick ? kick + ' ' + ka : '', JSON.stringify(cb), why.join(' + ')].join(' | '));
        if (kick === 'jolt') {
          const q = base(), o2 = PO.holdPose(m, q, null, Object.assign({}, hold, { kick: null, ka: -1 }), 1 / 30);
          if ((Math.max(q.knL - p.knL, q.knR - p.knR) > 0.01 || (p.headX || 0) - (q.headX || 0) > 0.01 || o2.hipsY - hips > 0.01) && r.sag.length < 4) r.sag.push([h, mode, 't ' + t, 'age ' + ka].join(' | '));
        }
      }
    }
    if (typeof def.checks === 'function') { try { r.checks = def.checks(T); } catch (e) { r.checks = [[false, 'checks(T) threw: ' + (e && e.message)]]; } }
    for (const mode of CFG.full ? ['endure', 'watch', 'doze', 'despair', 'listen'] : ['endure', 'despair']) for (const h of [1.52, 1.86]) for (const cb of sets) {
      const app = Object.assign(at(h), { seed: 4242 }), hold = Object.assign({ k, m: mode, sg: 0, sa: 0, ey: NaN, at: [0, 60, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 }, cb);
      const m = new P.HumanModel(app), obj = new THREE.Group(); obj.add(m.group); obj.position.set(3.5, 60, -2.5); obj.rotation.y = 0.7;
      const F = new SI.Figure(); F.reset(SI.lookOfApp(app, null), 0); obj.updateMatrixWorld(true); F.world.copy(obj.matrixWorld);
      m.t = 0; F.M.t = 0;
      for (let i = 0; i < 100; i++) {
        m.holdPlace(hold, 1 / 40); m.update(1 / 40, { anim: 'idle', pose: 'hold', hold }, {}); F.pose(hold, 1 / 40);
        if (i < 90) continue;
        obj.updateMatrixWorld(true);
        for (const j of J12) { m.j[j].getWorldPosition(v); F.point(j, 0, 0, 0, w); const d = v.distanceTo(w); if (d > r.agree[0]) r.agree = [d, [mode, h, j, JSON.stringify(cb)].join(' ')]; }
      }
    }
  } catch (e) { r.errs.push(String(e.stack || e).slice(0, 600)); }
}
out.errors = PO.POSE_ERRORS.slice();
console.log(JSON.stringify(out));
"""

# ---------------------------------------------------------------------------------------------- the machine and her body
# No solid part of a machine inside her body or through her skirt, over every kind and every seat of it: the real device
# (devices.js) round real women (person.js, two or three heights, long hair and a broad build, a long skirt, a dress), calm
# and struggling, in both of the kind's demo states, with a jolt: every solid surface (static parts, moving ones, instances,
# SKIN pieces) as points 8-12 mm (over all kinds 16-24) apart against every box of her body and the walls of her skirts.
# An attachment (vis.att) touches her on purpose and is not judged; a movement made only in a shader is not seen.
FIT_JS = r"""
const CFG = /*CFG*/{};
class Ctx2D { constructor(c) { this.c = c; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {} }
const LENIENT = { get: (t, k) => (k in t ? t[k] : () => {}) };
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), LENIENT)); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import('three');
const P = await import('./person.mjs');
(await import('./reg.mjs')).setReg({ clothes: CFG.clothes });
const { DeviceVisuals, kindDef, kindMeta } = await import('./hollow/devices.mjs');
await import('./hollow/poses_all.mjs');
const PO = await import('./hollow/poses.mjs');
const KEY = CFG.key, K = kindDef(KEY), M = kindMeta(KEY), out = { errors: PO.POSE_ERRORS.slice() };
if (!K) { console.log(JSON.stringify({ err: 'no kind ' + KEY + ' in devices.js' })); process.exit(0); }
if (M.stub) { console.log(JSON.stringify({ stub: true })); process.exit(0); }

// ---- a small world with the device in it
const H = 192, Y = 40, X0 = 8;
const idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y, chunks = new Map();
const chunkOf = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} }); return chunks.get(k); };
const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
const reg = { blocks: ['air', 'hollow_deck', 'hdev_' + KEY].map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: 'carpet' })) };
const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz), get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1),
  getMeta: () => 0, getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} },
  audio: null, on() { return () => {}; } };
for (let dx = -7; dx <= 7; dx++) for (let dz = -7; dz <= 7; dz++) chunkOf(X0 + dx, X0 + dz).ids[idx(X0 + dx, Y - 1, X0 + dz)] = 1;
const slot = 0, demo = M.demo || {}, poseOf = (s) => (Array.isArray(M.pose) ? M.pose[s] : M.pose || KEY);
const occ = M.seats.map(() => null);
const tile = { type: 'hdev', kind: KEY, dev: 'h1:' + KEY + ':1', v: 1, f: 0, occ, pw: 0.9, st: demo.st || {}, cfg: {}, g: demo.g };
{ const c = chunkOf(X0, X0), i = idx(X0, Y, X0); c.ids[i] = 2; c.tiles[String(i)] = tile; }
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
for (const c of chunks.values()) D.onChunk(c);
const dev = D.devAt(X0, Y, X0);
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();

// ---- the women: four builds and outfits, any height
const woman = (h, x) => Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909, form: 'slim' }, x);
const LOOKS = { slim: {}, 'broad and long-haired': { fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, hairstyle: { style: 'long_straight' } },
  'long skirt': { outfit: { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }, hairstyle: { style: 'twin_tails' } },
  dress: { outfit: { outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } }, hairstyle: { style: 'high_ponytail' } } };
const DT = 1 / 20, W0 = new THREE.Vector3();
// a woman in seat s (the one before her there is let go); {id, model, obj, last, s}
function sit(s, h, look) {
  const id = 'w' + s, old = game.entities.map.get(id), e = old || { id, model: null, obj: new THREE.Group(), pos: [0, 0, 0], em: ['fear', 0.8], last: { name: 'Mara', hold: null }, s };
  if (!old) { game.scene.add(e.obj); game.entities.map.set(id, e); } else if (e.model) { e.obj.clear(); if (e.model.dispose) e.model.dispose(); }
  e.model = new P.HumanModel(woman(h, LOOKS[look])); e.obj.add(e.model.group); e.h = h; e.look = look;
  return e;
}
// n steps of 1/20 s for everybody in her mode; `each(i)` after each; a jolt at step `jolt`
function run(mode, sg, sa, n, each, jolt = -1) {
  for (let i = 0; i < n; i++) {
    for (const e of game.entities.map.values()) {
      const y = D.seatOf(dev, e.s, W0), raw = { k: poseOf(e.s), m: mode, sg, sa, at: [X0, Y, X0], s: e.s, f: 0 };
      e.obj.position.copy(W0); e.obj.rotation.y = Number.isFinite(y) ? y : 0; e.last.hold = raw;
      const hold = Object.assign({}, dev.hx ? dev.hx[e.s] : null, raw, i === jolt ? { kick: 'jolt', ka: 0.1 } : { kick: null, ka: -1 });
      e.model.holdPlace(hold, DT); e.model.update(DT, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: e.em, hold }, { worldPos: e.obj.position, dist: 4 });
    }
    D.update(DT, cam);
    if (each) each(i);
  }
}
const nameOf = (o) => { const u = o.material.userData || {}; return (u.variantOf || Object.keys(D.S.m).find((k) => D.S.m[k] === o.material) || o.material.type); };
// ---- the machine's surface as points about 8 mm apart, in the frame of each mesh; the ones that move are carried every moment
const SOFT = new Set(['glow', 'glowSoft', 'corona', 'haze', 'glyph', 'fluid']);
const cache = new Map();
function points(geo, h) {                             // [x, y, z, aK, ...]: every triangle, a point each h metres
  const live = geo.attributes.position.usage === THREE.DynamicDrawUsage;      // (a flex tube: its points move, never kept)
  if (!live && cache.has(geo.uuid)) return cache.get(geo.uuid);
  const pa = geo.attributes.position, ix = geo.index, aK = geo.attributes.aK, n = Math.min(ix ? ix.count : pa.count, Number.isFinite(geo.drawRange.count) ? geo.drawRange.count : 1e9), L = [], had = new Set();
  const A = [0, 0, 0], B = [0, 0, 0], C = [0, 0, 0], rd = (i, o) => { o[0] = pa.getX(i); o[1] = pa.getY(i); o[2] = pa.getZ(i); }, d = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
  for (let t = 0; t + 2 < n; t += 3) {
    const i0 = ix ? ix.getX(t) : t, k = aK ? aK.getX(i0) : 0;
    rd(i0, A); rd(ix ? ix.getX(t + 1) : t + 1, B); rd(ix ? ix.getX(t + 2) : t + 2, C);
    const N = Math.max(1, Math.min(90, Math.ceil(Math.max(d(A, B), d(A, C), d(B, C)) / h)));
    for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) {
      const x = A[0] + (B[0] - A[0]) * i / N + (C[0] - A[0]) * j / N, y = A[1] + (B[1] - A[1]) * i / N + (C[1] - A[1]) * j / N, z = A[2] + (B[2] - A[2]) * i / N + (C[2] - A[2]) * j / N;
      const key = (((k * 4096 + Math.floor(x / h) + 2048) * 4096) + Math.floor(y / h) + 2048) * 4096 + Math.floor(z / h) + 2048;
      if (!had.has(key)) { had.add(key); L.push(x, y, z, k); }                         // (one point a cube of h: a dense mesh weighs no more than a coarse one)
    }
  }
  const P4 = Float32Array.from(L);
  if (!live) cache.set(geo.uuid, P4);
  return P4;
}
const V = new THREE.Vector3(), M4 = new THREE.Matrix4(), I4 = new THREE.Matrix4(), CELL = 0.05, seatW = new THREE.Vector3();
const seat0 = new THREE.Vector3();
const inRoom = (x, y, z) => Math.abs(x - seat0.x) < 0.95 && Math.abs(z - seat0.z) < (CFG.lying ? 1.5 : 1.05) && y < 2.3;
const cid = (x, y, z) => ((Math.floor(x / CELL) + 512) * 1024 + (Math.floor(y / CELL) + 512)) * 1024 + Math.floor(z / CELL) + 512;
function grid() { return { cells: new Map(), xyz: [], who: [] }; }
function put(G, x, y, z, who) { const c = cid(x, y, z), i = G.who.length; G.xyz.push(x, y, z); G.who.push(who); const a = G.cells.get(c); if (a) a.push(i); else G.cells.set(c, [i]); }
const skipped = new Set(), names = [];
function lay(G, root, wantStatic, tag) {
  const statics = new Set((dev.vis.statics || []).filter((s) => s.mesh.parent === dev.vis.grp).map((s) => s.mesh));
  root.traverse((o) => {
    if (!o.isMesh || !o.geometry.attributes.position) return;
    for (let q = o; q && q !== game.scene; q = q.parent) if (q.visible === false) return;
    if (statics.has(o) !== wantStatic) return;
    const nm = nameOf(o);
    if (SOFT.has(nm)) return;
    const st = (dev.vis.statics || []).find((s) => s.mesh === o), label = tag + (st ? (st.part === 'base' ? '' : st.part + '.') + st.mat : nm + (o.isInstancedMesh ? ' (instanced)' : ' (moving)'));
    let who = names.indexOf(label); if (who < 0) { who = names.length; names.push(label); }
    const P4 = points(o.geometry, wantStatic ? CFG.h : CFG.h * 1.5), bones = o.userData.dv && o.userData.dv.uBones, n = o.isInstancedMesh ? o.count : 1;
    o.updateWorldMatrix(true, false);
    for (let k = 0; k < n; k++) {
      M4.copy(o.matrixWorld); if (o.isInstancedMesh) { o.getMatrixAt(k, I4); M4.multiply(I4); }
      for (let i = 0; i < P4.length; i += 4) {
        V.set(P4[i], P4[i + 1], P4[i + 2]); if (bones) V.applyMatrix4(bones[Math.max(0, Math.min(23, Math.floor(P4[i + 3] + 0.5)))]);
        V.applyMatrix4(M4); D._toLocal(dev, V, V);
        if (inRoom(V.x, V.y, V.z)) put(G, V.x, V.y, V.z, who);
      }
    }
  });
}

// ---- her body as boxes (every box person.js built, base layer; clothes sit 1.3 cm outside it) and her skirts as walls
const partOf = (m, o) => { let q = o; while (q && !m.j[q.name]) q = q.parent; const n = q ? q.name : '?';
  return n === 'head' || n === 'neck' ? (o === m.meshes.head ? 'head' : 'hair') : /shoulder/.test(n) ? 'upper arm' : /elbow|wrist|grip/.test(n) ? 'forearm+hand' : /hip[LR]/.test(n) ? 'thigh' : /knee|ankle/.test(n) ? 'shin+foot' : 'torso'; };
const inv = new THREE.Matrix4(), W = new THREE.Vector3(), R3 = new THREE.Matrix4(), EU = new THREE.Euler();
function boxesOf(m) {                                 // [{o, part, side, c, s, rot, inv}]
  const L = [];
  m.group.traverse((o) => { if (!o.isMesh || !o.geometry.userData.boxes) return; for (let q = o; q; q = q.parent) if (q.visible === false) return;
    const part = partOf(m, o);
    o.geometry.userData.boxes.forEach((b, i) => { const mn = Math.min(...b.s); if (mn < 0.35) return;      // (a flat layer)
      const hair = part === 'head' && i > 1; L.push({ o, part: hair ? 'hair' : part, side: /L$/.test((o.parent && o.parent.name) || '') ? 'L' : /R$/.test((o.parent && o.parent.name) || '') ? 'R' : '', b,
        rot: b.rot ? new THREE.Matrix4().makeRotationFromEuler(EU.set(b.rot[0], b.rot[1], b.rot[2])).setPosition(b.c[0], b.c[1], b.c[2]).invert() : null }); }); });
  return L;
}
const corner = new THREE.Vector3(), lo = [0, 0, 0], hi = [0, 0, 0];
function near(G, m, bx, reach, fn) {                  // every point within `reach` m of the box: fn(i, how deep inside (> 0) or how far outside (< 0), m)
  const { o, b } = bx, s = m.s, r = reach / s;
  lo[0] = lo[1] = lo[2] = 1e9; hi[0] = hi[1] = hi[2] = -1e9;
  for (let k = 0; k < 8; k++) {
    corner.set((k & 1 ? 1 : -1) * (b.s[0] / 2 + r), (k & 2 ? 1 : -1) * (b.s[1] / 2 + r), (k & 4 ? 1 : -1) * (b.s[2] / 2 + r));
    if (bx.rot) corner.applyMatrix4(R3.copy(bx.rot).invert()); else { corner.x += b.c[0]; corner.y += b.c[1]; corner.z += b.c[2]; }
    corner.applyMatrix4(o.matrixWorld); D._toLocal(dev, corner, corner);
    lo[0] = Math.min(lo[0], corner.x); lo[1] = Math.min(lo[1], corner.y); lo[2] = Math.min(lo[2], corner.z); hi[0] = Math.max(hi[0], corner.x); hi[1] = Math.max(hi[1], corner.y); hi[2] = Math.max(hi[2], corner.z);
  }
  inv.copy(o.matrixWorld).invert();
  for (let x = Math.floor(lo[0] / CELL); x <= Math.floor(hi[0] / CELL); x++) for (let y = Math.floor(lo[1] / CELL); y <= Math.floor(hi[1] / CELL); y++) for (let z = Math.floor(lo[2] / CELL); z <= Math.floor(hi[2] / CELL); z++) {
    const a = G.cells.get(((x + 512) * 1024 + (y + 512)) * 1024 + z + 512);
    if (a) for (const i of a) {
      W.set(G.xyz[i * 3], G.xyz[i * 3 + 1], G.xyz[i * 3 + 2]); D._toWorld(dev, W); W.applyMatrix4(inv);
      if (bx.rot) W.applyMatrix4(bx.rot); else { W.x -= b.c[0]; W.y -= b.c[1]; W.z -= b.c[2]; }
      const ex = Math.abs(W.x) - b.s[0] / 2, ey = Math.abs(W.y) - b.s[1] / 2, ez = Math.abs(W.z) - b.s[2] / 2;
      const d = ex < 0 && ey < 0 && ez < 0 ? -Math.max(ex, ey, ez) : -Math.hypot(Math.max(0, ex), Math.max(0, ey), Math.max(0, ez));
      if (d * s > -reach) fn(i, d * s, W);
    }
  }
}
// a skirt's four walls (front, back, both sides), each ring to ring: how many points of the machine lie IN the cloth (+-5 mm)
function clothOf(G, m, fn) {
  for (const sk of m.skirts) {
    const R = sk.rings; if (!R) continue;
    const mesh = sk.mesh, s = m.s; mesh.updateWorldMatrix(true, false); inv.copy(mesh.matrixWorld).invert();
    const box = new THREE.Box3().setFromBufferAttribute(sk.geo.attributes.position), c = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9];
    for (let k = 0; k < 8; k++) { corner.set(k & 1 ? box.max.x : box.min.x, k & 2 ? box.max.y : box.min.y, k & 4 ? box.max.z : box.min.z).applyMatrix4(mesh.matrixWorld); D._toLocal(dev, corner, corner);
      c[0] = Math.min(c[0], corner.x); c[1] = Math.min(c[1], corner.y); c[2] = Math.min(c[2], corner.z); c[3] = Math.max(c[3], corner.x); c[4] = Math.max(c[4], corner.y); c[5] = Math.max(c[5], corner.z); }
    for (let x = Math.floor(c[0] / CELL); x <= Math.floor(c[3] / CELL); x++) for (let y = Math.floor(c[1] / CELL); y <= Math.floor(c[4] / CELL); y++) for (let z = Math.floor(c[2] / CELL); z <= Math.floor(c[5] / CELL); z++) {
      const a = G.cells.get(((x + 512) * 1024 + (y + 512)) * 1024 + z + 512);
      if (a) for (const i of a) {
        W.set(G.xyz[i * 3], G.xyz[i * 3 + 1], G.xyz[i * 3 + 2]); D._toWorld(dev, W); W.applyMatrix4(inv);
        for (let r = 0; r + 1 < R.length; r++) {
          const A = R[r], B = R[r + 1], seg = (y0, z0, y1, z1) => { const dy = y1 - y0, dz = z1 - z0, t = Math.max(0, Math.min(1, ((W.y - y0) * dy + (W.z - z0) * dz) / Math.max(1e-9, dy * dy + dz * dz))); return [Math.hypot(W.y - y0 - dy * t, W.z - z0 - dz * t), t]; };
          const f = seg(A.y[0], A.zf, B.y[0], B.zf), k = seg(A.y[1], A.zb, B.y[1], B.zb), e = 0.005 / s;
          if (f[0] < e && Math.abs(W.x) < A.w + (B.w - A.w) * f[1]) { fn(i, 'front'); break; }
          if (k[0] < e && Math.abs(W.x) < A.w + (B.w - A.w) * k[1]) { fn(i, 'back'); break; }
          const t = (f[1] + k[1]) / 2, zf = A.zf + (B.zf - A.zf) * t, zb = A.zb + (B.zb - A.zb) * t, wy = [A.y[0] + (B.y[0] - A.y[0]) * t, A.y[1] + (B.y[1] - A.y[1]) * t];
          const top = Math.max(A.y[0], A.y[1]), bot = Math.min(B.y[0], B.y[1]);
          if (W.z > zf && W.z < zb && W.y < top && W.y > bot && Math.abs(Math.abs(W.x) - (A.w + (B.w - A.w) * t)) < e && wy) { fn(i, 'side'); break; }
        }
      }
    }
  }
}

// ---- each seat in turn: the heights, the builds and outfits, her modes, both shown states
const PARTS = ['head', 'hair', 'upper arm', 'forearm+hand', 'thigh', 'shin+foot', 'torso'];
const flat = (map) => [...map].map(([k, v]) => [k, v]).sort((a, b) => b[1].v - a[1].v);
out.seats = [];
for (let slot = 0; slot < M.seats.length; slot++) {
  for (const e of game.entities.map.values()) { game.scene.remove(e.obj); if (e.model && e.model.dispose) e.model.dispose(); }
  game.entities.map.clear();
  dev.occ = M.seats.map((_, s) => (s === slot ? 'w' + s : null));
  D.seatOf(dev, slot, seatW); D._toLocal(dev, seatW, seat0);
  const MODES = CFG.modes, hits = new Map(), cloth = new Map(), deepest = [];
  const note = (map, key, v, extra) => { const o = map.get(key); if (!o || v > o.v) map.set(key, Object.assign({ v }, extra, { n: (o ? o.n : 0) + 1 })); else o.n++; };
  let G0 = null, moments = 0;
  for (const h of CFG.heights) for (const look of CFG.looks) {
    const m = sit(slot, h, look).model;
    let boxes = null;
    for (const st of [demo.st || {}, demo.st2].filter(Boolean)) for (const [mode, sg, sa] of MODES) {
      dev.st = st;
      run(mode, sg, sa, 41, (i) => {
        if (i < 20 || i % CFG.every) return;
              game.scene.updateMatrixWorld(true);
        if (!boxes) boxes = boxesOf(m);
        if (!G0) { G0 = grid(); lay(G0, dev.vis.grp, true, ''); }
        const G1 = grid(); lay(G1, dev.vis.grp, false, '');
        moments++;
        const where = [h, look, mode], pt = (G, k) => [G.xyz[k * 3], G.xyz[k * 3 + 1], G.xyz[k * 3 + 2]].map((v) => +v.toFixed(2));
        // (a machine deep in her makes a hundred thousand hits a moment: only the deepest of each part against each of hers is written)
        for (const G of [G0, G1]) for (const bx of boxes) {
          const low = -bx.b.s[1] / 2, arm = bx.part === 'forearm+hand', sits = bx.part === 'thigh' || bx.part === 'torso', foot = bx.part === 'shin+foot';
          near(G, m, bx, 0, (k, d, w) => {
            if (d <= 0.002) return;
            const spot = arm ? (w.y < low + 3.4 ? 1 : 0) : sits ? (G.xyz[k * 3 + 1] < seat0.y + 0.03 ? 1 : 0) : foot && w.y < low + 0.05 / m.s ? 1 : 0;
            const at = G.who[k] * 16 + PARTS.indexOf(bx.part) * 2 + spot;
            if (d <= (deepest[at] || 0)) return;
            deepest[at] = d;
            hits.set(names[G.who[k]] + ' | ' + (arm ? (spot ? 'hand (holds on)' : 'forearm') : bx.part + (spot ? (sits ? ' (sat on)' : ' (stood on)') : '')), { v: d, at: pt(G, k), where });
          });
        }
        for (const G of [G0, G1]) clothOf(G, m, (k, wall) => note(cloth, names[G.who[k]] + ' | ' + wall, 1, { at: pt(G, k), where }));
      }, sg ? 24 : -1);
    }
  }
  out.seats.push({ hits: flat(hits), cloth: flat(cloth).sort((a, b) => b[1].n - a[1].n), moments, points: G0 ? G0.who.length : 0, seat: [seat0.x, seat0.y, seat0.z] });
}
out.errors.push(...D._errs.keys()); out.h = CFG.h;
console.log(JSON.stringify(out));
"""


def pose_names(keys):
    """The hold kinds a kind's own pose module registers (pose_<key>.js; two in one module: the arbour's healer)."""
    out = []
    for k in keys:
        path = os.path.join(ROOT, "web", "js", "hollow", "pose_%s.js" % k)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                out += re.findall(r"registerPose\('([a-z_]+)'", f.read())
    return out


def client_stub(key):
    """Is the kind's client still the stub its package has not filled (kind_<key>.js: `export default stubKind(...)`)?"""
    with open(os.path.join(ROOT, "web", "js", "hollow", "kind_%s.js" % key), encoding="utf-8") as f:
        return "export default stubKind(" in f.read()


def poses_run(node, tmp, keys):
    """POSES_JS over the registered poses (those of `keys` alone, the whole sweep): three processes side by side."""
    hol = os.path.join(ROOT, "web", "js", "hollow")
    mods = keys or sorted(n[5:-3] for n in os.listdir(hol) if n.startswith("pose_") and n.endswith(".js"))
    names = pose_names(mods)
    stubs = {n for k in mods if os.path.exists(os.path.join(hol, "kind_%s.js" % k)) and client_stub(k) for n in pose_names([k])}
    outside = REGISTRY_JS[REGISTRY_JS.index("const woman = "):REGISTRY_JS.index("// a pose's sweep:")]
    cfg = {"full": bool(keys), "clothes": clothes_templates()}
    js = POSES_JS.replace("/*OUTSIDE*/", outside)
    parts = [names[i::3] for i in range(3) if names[i::3]] or [[]]
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(lambda ip: node_run(node, tmp, "poses_run%d.mjs" % ip[0], js.replace("/*CFG*/{}", json.dumps(dict(cfg, only=ip[1])))), enumerate(parts)))
    if not all(res):
        return None
    out = res[0]
    for r in res[1:]:
        out["poses"].update(r["poses"])
        out["errors"] += [e for e in r["errors"] if e not in out["errors"]]
    out["wanted"], out["stubs"] = names, stubs
    return out


def poses_checks(res):
    if not res:
        return                                   # (node_run said why)
    P = res["poses"]
    lost = [n for n in res["wanted"] if n not in P]
    check(not lost and not res["errors"] and not any(r["errs"] for r in P.values()), "every kind's pose module registers what it means to and none breaks (%d "
          "poses; %s)" % (len(P), lost or res["errors"][:3] or [r["errs"][0] for r in P.values() if r["errs"]][:2] or "none refused"))
    if not P:
        print("     (no kind's pose module registers a pose on this tree yet: nothing more to judge)")
        return
    for k, r in sorted(P.items()):
        check(r["n"] > 5000 and not r["bad"], "G9: %s stays inside the neutral envelope (%d targets, %d sets of extras, 1.50, 1.67 and 1.92 m)%s"
              % (k, r["n"], r["sets"], "".join("\n       " + b for b in r["bad"])))
        if r["sag"]:
            check(False, "%s: the jolt is a flinch, never a sag (%s)" % (k, r["sag"]))
        if k not in res["stubs"]:                # (a stub's placeholder pose has nothing of its own to prove yet)
            check(bool(r["checks"]), "%s brings its own checks (%d)" % (k, len(r["checks"] or [])))
        for ok, what in r["checks"] or []:
            check(ok, "%s, its own: %s" % (k, what))
        check(r["agree"][0] <= 0.02, "%s: the crowd's figure within 2 cm of the live woman (worst %.1f mm %s)" % (k, r["agree"][0] * 1000, r["agree"][1]))


# how deep a part may go, by what it meets (m): a pad gives 2 cm; her thighs sink about 4 cm into a pad whose top is the
# seat's height (poses.js seat()) and one foot rail serves soles of every length (5.5 cm); hair gives way to a rest; a hand
# (a box 0.16-0.2 m thick) closes round a bar
FIT_PAD, FIT_REST, FIT_LIMIT = 0.02, 0.055, {"hand (holds on)": 0.1, "hair": 0.1}


# v1's machines, drawn before this rule was a check: the deepest a part of each goes (cm, over the full sweep) and the
# number of parts in her skirt's walls, held to what they are (a centimetre and two
# parts' slack for the coarser sweep) - never worse; a factory kind has no line here
FIT_V1 = {"berth": (14.4, 11), "frame": (14.5, 3), "loom": (2.1, 0), "memory": (10.4, 1), "cradle": (7.6, 4), "organ": (26.4, 4),
          "dynamo": (13.0, 12), "echo": (3.2, 2)}


def fit_limit(k):
    return FIT_LIMIT.get(k.split(" | ")[-1], FIT_REST if k.endswith(" on)") else FIT_PAD)


def fit_faults(seat, h):
    """What a seat's run found against the rule: [text, ...]."""
    bad = ["%s %.1f cm at (%.2f, %.2f, %.2f) (%.2f m, %s, %s)" % ((k, v["v"] * 100) + tuple(v["at"]) + tuple(v["where"]))
           for k, v in seat["hits"] if v["v"] > fit_limit(k)]
    # (cloth: more than a stray point of one part in one wall of a skirt: a third of a square centimetre on average over her
    # moments, half of which she wears no skirt in)
    bad += ["through her skirt: %s, e.g. at (%.2f, %.2f, %.2f) (%.2f m, %s, %s)" % ((k,) + tuple(v["at"]) + tuple(v["where"]))
            for k, v in seat["cloth"] if v["n"] * h * h > 0.32e-4 * seat["moments"]]
    return bad


def fit_modules(tmp):
    """The modules again, with her boxes and her skirts' rings kept on her geometry (person.js itself does not need them)."""
    copy_modules(tmp)
    path = os.path.join(tmp, "person.mjs")
    with open(path, encoding="utf-8") as f:
        src = f.read()
    for a, b in (("  box(c, s, F, opts = {}) {", "  box(c, s, F, opts = {}) {\n    (this.boxes || (this.boxes = [])).push({ c: c.slice(), s: s.slice(), rot: opts.rot ? opts.rot.slice() : null });"),
                 ("    g.computeBoundingSphere();\n    return g;", "    g.computeBoundingSphere(); g.userData.boxes = this.boxes;\n    return g;"),
                 ("    const P = this.pos, N = this.nor;\n", "    const P = this.pos, N = this.nor; this.rings = rings;\n")):
        if a not in src:
            check(False, "person.js still builds her of boxes and rings as the fit reads them (%r not found)" % a.strip()[:60])
        src = src.replace(a, b, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(src)


def fit_run(node, keys):
    """{kind: FIT_JS's result} for `keys` (the whole sweep) or for every kind that holds someone (a thinned one)."""
    tmp = tempfile.mkdtemp(prefix="hollow_people_fit_")
    try:
        fit_modules(tmp)
        full = bool(keys)
        if not keys:
            keys = node_run(node, tmp, "fit_kinds.mjs", PAGE_STUB + "const D = await import('./hollow/devices.mjs');\n"
                            "console.log(JSON.stringify(D.DEVICE_KINDS.filter((k) => D.kindMeta(k).seats.length)));") or []
        cfg = {"clothes": clothes_templates(), "every": 4 if full else 20, "h": 0.008 if full else 0.016, "heights": [1.5, 1.67, 1.92] if full else [1.5, 1.92],
               "looks": ["slim", "broad and long-haired", "long skirt", "dress"] if full else ["broad and long-haired", "long skirt"],
               "modes": [["endure", 0, 0], ["struggle", 1, 0]] + ([["panic", 1, 0], ["despair", 0, 1]] if full else [])}
        with ThreadPoolExecutor(3) as ex:
            return dict(zip(keys, ex.map(lambda k: node_run(node, tmp, "fit_%s.mjs" % k, FIT_JS.replace("/*CFG*/{}", json.dumps(dict(cfg, key=k)))), keys)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def fit_checks(res):
    stubs = sorted(k for k, r in res.items() if r and r.get("stub"))
    for k, r in res.items():
        if not r or r.get("stub"):
            continue
        if r.get("err"):
            check(False, "the fit of %s ran (%s)" % (k, r["err"]))
            continue
        bad = [(s, fit_faults(seat, r["h"])) for s, seat in enumerate(r["seats"])]
        n = sum(seat["points"] for seat in r["seats"])
        if k in FIT_V1:
            deep = max([v["v"] * 100 for seat in r["seats"] for q, v in seat["hits"] if v["v"] > fit_limit(q)] or [0])
            walls = max(sum(1 for x in b if x.startswith("through")) for _, b in bad)
            check(not r["errors"] and n > 0 and deep <= FIT_V1[k][0] + 1.0 and walls <= FIT_V1[k][1] + 2, "%s (v1's, drawn before this rule) no deeper in her than "
                  "it was: %.1f cm of %.1f, %d parts through a skirt of %d (%s)" % (k, deep, FIT_V1[k][0], walls, FIT_V1[k][1], r["errors"][:2] or "no errors"))
            continue
        check(not r["errors"] and n > 0 and not any(b for _, b in bad), "nothing of %s inside her body or through her skirt, at every seat (%d; %d points of it within "
              "her reach)%s%s" % (k, len(bad), n, "".join("\n       seat %d: %s" % (s, x) for s, b in bad for x in b[:5]), " " + str(r["errors"][:2]) if r["errors"] else ""))
    if stubs:
        print("     (still a client stub, nothing to fit: %s)" % ", ".join(stubs))


def one_kind(node, keys):
    """--kind: the poses and the fit of these kinds alone, the whole sweep of both (no browser)."""
    tmp = tempfile.mkdtemp(prefix="hollow_people_")
    try:
        copy_modules(tmp)
        poses_checks(poses_run(node, tmp, keys))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    fit_checks(fit_run(node, keys))


def main():
    t0 = time.time()
    node = shutil.which("node")
    if not node:
        print("skipped: Node.js is not installed")
        return 0
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    from hollowstand import kinds_asked
    keys = kinds_asked()
    if keys:
        one_kind(node, keys)
        print("\n%d failure(s)  (%.0f s; --kind: the poses and the fit alone)" % (len(FAILS), time.time() - t0))
        return 1 if FAILS else 0
    tmp = tempfile.mkdtemp(prefix="hollow_people_")
    tmp2 = tempfile.mkdtemp(prefix="hollow_people_ent_")
    try:
        copy_modules(tmp)
        cm = captive_mind()
        res = node_run(node, tmp, "people.mjs", people_js())
        dev = node_run(node, tmp, "devices_run.mjs", DEVICES_JS.replace("/*ECHO_MODES*/[]", json.dumps(echo_modes(cm))))
        words = node_run(node, tmp, "panel_words.mjs", PANEL_JS.replace("/*Q*/[]", json.dumps(panel_queries(cm))))
        reg = node_run(node, tmp, "registry_run.mjs", REGISTRY_JS)
        agree = node_run(node, tmp, "agree_run.mjs", AGREE_JS)
        poses = poses_run(node, tmp, None)
        coc = node_run(node, tmp, "cocoon_run.mjs", COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(cocoon_modes(cm)))
                       .replace("/*CLOTHES*/{}", json.dumps(clothes_templates())), limit=900)
        copy_modules(tmp2, MODELS_STUB)
        ent = node_run(node, tmp2, "entities_run.mjs", ENTITIES_JS)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(tmp2, ignore_errors=True)
    if res:
        people_checks(res)
        g9_checks(res)
        device_checks(dev, ((res.get("holds") or {}).get("echoSeat")) or 0.2)
        gear_checks(res)
        work_checks(res)
        tells_checks(res)
        dispose_checks(res)
    panel_words_checks(words, cm)
    registry_checks(reg)
    agree_checks(agree)
    poses_checks(poses)
    fit_checks(fit_run(node, None))
    cocoon_checks(coc)
    entity_checks(ent)
    if "--no-browser" not in sys.argv:
        browser_part(node)
    print("\n%d failure(s)  (%.0f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
