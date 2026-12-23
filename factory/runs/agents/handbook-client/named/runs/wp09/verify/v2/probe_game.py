"""Verifier probe (WP-09, round 1): the echo as person.js shows her in the game (holdPose under the emotion layer, a
flinch, a look target, a spoken line): the head's pitch (person.js clamps it to -0.5..0.6), the mouths seen when she is
not speaking, never lying, the soles on the floor; for every server mode of the echo (speak, silence, struggle = rage,
despair, limp, talk, enter). Run from the worktree root."""
import json, os, shutil, sys, tempfile
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_hollow_people as T   # noqa: E402

JS = T.PAGE_STUB + r"""
const THREE = await import('three');
const P = await import('./person.mjs');
const PO = await import('./hollow/poses.mjs');
const out = { n: 0, minPitch: 1e9, maxPitch: -1e9, worst: null, openBad: [], lie: 0, soleMax: 0, lookMoved: 0, speechTalk: 0 };
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
const ems = [null, 'surprise', 'pride', 'joy', 'fear', 'anger', 'sadness', 'disgust', 'shame', 'curiosity'];
const modes = ['speak', 'silence', 'struggle', 'despair', 'limp', 'talk', 'enter', 'faint'];
const exprs = [['scared', 0.9], ['surprised', 0.9], ['crying', 0.9], ['pain', 0.9], ['angry', 0.9], ['happy', 0.9], ['humming', 0.9], null];
for (const h of [1.5, 1.67, 1.92]) for (const em of ems) for (const md of modes) for (const fl of [0, 1]) for (const ex of [0, 1, 2, 3, 4, 5, 6, 7]) {
  if (ex > 2 && em) continue;
  const m = new P.HumanModel(Object.assign({}, woman, { h }));
  const sg = md === 'struggle' ? 0.85 : 0.1, sa = md === 'limp' ? 1 : md === 'despair' ? 0.6 : 0.1;
  const hold = { k: 'echo', m: md, sg, sa, ey: md === 'limp' ? 0 : 1 };
  const s = { anim: 'idle', pose: 'hold', expr: exprs[ex], em: em ? [em, 1] : null, flinch: fl, cold: 0.6, pain: 0.6, hold, look: [3, 3, -2] };
  let lo = 1e9, hi = -1e9; const mouths = new Set();
  for (let i = 0; i < 75; i++) {
    m.update(1 / 30, s, { worldPos: new THREE.Vector3(0, 0, 0), dist: 4 }); m.holdPlace(hold, 1 / 30);
    if (i > 25) { lo = Math.min(lo, m.headPitch); hi = Math.max(hi, m.headPitch); mouths.add(m.face.key.split('|')[5]); }
  }
  out.n++;
  if (lo < out.minPitch) { out.minPitch = lo; out.worst = { h, em, md, fl, ex: exprs[ex] }; }
  out.maxPitch = Math.max(out.maxPitch, hi);
  const talk = (PO.MODES[md] || {}).talk || 0;
  const open = [...mouths].filter((x) => ['o', 'cry', 'grin'].includes(x) || (!talk && (x === 'talk1' || x === 'talk2')));
  if (open.length && out.openBad.length < 10) out.openBad.push([h, em, md, fl, exprs[ex], open]);
  if (m.cur.lie > 0.05) out.lie++;
  m.group.updateMatrixWorld(true);
  const wy = (j) => m.j[j].getWorldPosition(new THREE.Vector3()).y;
  out.soleMax = Math.max(out.soleMax, Math.abs(wy('ankleL')), Math.abs(wy('ankleR')));
}
// a look target far above: does it move her head? (the echo holds it: look false)
{ const m = new P.HumanModel(woman), hold = { k: 'echo', m: 'silence', sg: 0, sa: 0, ey: 1 };
  for (const look of [null, [0, 9, -3], [0, -3, -3], [5, 1, 0]]) {
    const s = { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold, look };
    for (let i = 0; i < 60; i++) m.update(1 / 30, s, { worldPos: new THREE.Vector3(), dist: 4 });
    if (look) out.lookMoved = Math.max(out.lookMoved, Math.abs(m.headPitch - out._p0), Math.abs(m.headYaw)); else out._p0 = m.headPitch;
  } }
// a spoken line (s.speech) moves the mouth: speech is speech
{ const m = new P.HumanModel(woman), hold = { k: 'echo', m: 'silence', sg: 0, sa: 0, ey: 1 }; const ms = new Set();
  for (let i = 0; i < 60; i++) { m.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], speech: 'Let me go', hold }, { worldPos: new THREE.Vector3(), dist: 4 }); ms.add(m.face.key.split('|')[5]); }
  out.speechTalk = [...ms]; }
// steady (no flinch): the most raised head per emotion over the echo's server modes
const steady = {};
for (const em of ems) { let w = 1e9, at = null; for (const md of modes) {
  const m = new P.HumanModel(woman); const hold = { k: 'echo', m: md, sg: 0.1, sa: 0.1, ey: 1 };
  const s = { anim: 'idle', pose: 'hold', expr: ['scared', 0.9], em: em ? [em, 1] : null, hold };
  for (let i = 0; i < 75; i++) { m.update(1 / 30, s, { worldPos: new THREE.Vector3(), dist: 4 }); if (i > 25 && m.headPitch < w) { w = m.headPitch; at = md; } } }
  steady[em || 'none'] = [Math.round(w * 1000) / 1000, at]; }
out.steady = steady;
console.log(JSON.stringify(out));
"""

def main():
    node = shutil.which("node")
    tmp = tempfile.mkdtemp(prefix="v2_game_")
    try:
        T.copy_modules(tmp)
        res = T.node_run(node, tmp, "game.mjs", JS)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps(res, indent=1)[:5000])
    return 0

sys.exit(main())
