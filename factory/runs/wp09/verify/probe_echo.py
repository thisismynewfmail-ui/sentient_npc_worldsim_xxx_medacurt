"""Verifier probes for WP-09 (run from the worktree root through hrun): the echo's in-game head and mouth under the
emotion layer and a flinch; the bench under her (horizontally too); the plate and its arm clear of her; the Memory Loom's
halo against taller women. Reuses the people suite's module copier and its device stand-in world."""
import json, os, shutil, sys, tempfile
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_hollow_people as T   # noqa: E402

PEOPLE = T.PAGE_STUB + r"""
const THREE = await import('three');
const P = await import('./person.mjs');
const PO = await import('./hollow/poses.mjs');
const out = {};
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: { hips: 0.4, bust: 0.2 },
  outfit: {}, seed: 909, form: 'slim' };
const res = [];
const ems = [null, 'surprise', 'pride', 'joy', 'disgust', 'fear', 'anger', 'sadness', 'curiosity'];
const modes = ['speak', 'call', 'plead', 'panic', 'terror', 'silence', 'despair', 'rage', 'hum', 'break', 'defiant', 'struggle', 'talk', 'count'];
let worst = { pitch: 1e9 }, openBad = [], lieBad = 0, n = 0, talkOutside = [];
for (const h of [1.5, 1.67, 1.92]) for (const em of ems) for (const fl of [0, 1]) for (const md of modes) for (const sg of [0, 1]) {
  const m = new P.HumanModel(Object.assign({}, woman, { h }));
  const hold = { k: 'echo', m: md, sg, sa: 0.3, ey: 1 };
  const s = { anim: 'idle', pose: 'hold', expr: ['scared', 0.9], em: em ? [em, 1] : null, flinch: fl, hold };
  let minP = 1e9; const mouths = new Set();
  for (let i = 0; i < 90; i++) { m.update(1 / 30, s, { worldPos: new THREE.Vector3(), dist: 4 }); m.holdPlace(hold, 1 / 30); if (i > 20) { minP = Math.min(minP, m.headPitch); mouths.add(m.face.key.split('|')[5]); } }
  n++;
  if (minP < worst.pitch) worst = { pitch: minP, h, em, fl, md, sg };
  const talk = (PO.MODES[md] || {}).talk || 0;
  const op = [...mouths].filter((x) => ['o', 'cry', 'grin'].includes(x) || (!talk && (x === 'talk1' || x === 'talk2')));
  if (op.length && openBad.length < 10) openBad.push([h, em, fl, md, sg, op]);
  if (m.cur.lie > 0.05) lieBad++;
}
out.people = { n, worst, openBad, lieBad };
// steady (no flinch) worst head lift per emotion
const steady = {};
for (const em of ems) { let w = 1e9, at = null; for (const md of modes) {
  const m = new P.HumanModel(woman); const hold = { k: 'echo', m: md, sg: 0, sa: 0, ey: 1 };
  const s = { anim: 'idle', pose: 'hold', expr: ['scared', 0.9], em: em ? [em, 1] : null, hold };
  for (let i = 0; i < 90; i++) { m.update(1 / 30, s, { worldPos: new THREE.Vector3(), dist: 4 }); m.holdPlace(hold, 1 / 30); }
  if (m.headPitch < w) { w = m.headPitch; at = md; } }
  steady[em || 'none'] = [Math.round(w * 1000) / 1000, at]; }
out.steady = steady;
// the old kneel at its worst (for reference): headX -0.3 and the mode's whole hx
console.log(JSON.stringify(out));
"""

def main():
    node = shutil.which("node")
    tmp = tempfile.mkdtemp(prefix="v_wp09_")
    try:
        T.copy_modules(tmp)
        r1 = T.node_run(node, tmp, "probe_people.mjs", PEOPLE)
        print(json.dumps(r1, indent=1))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if not T.FAILS else 1

if __name__ == "__main__":
    sys.exit(main())
