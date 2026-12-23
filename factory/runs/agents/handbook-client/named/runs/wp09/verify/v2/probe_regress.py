"""Verifier probe (WP-09, round 1): holdPose of every kind but the echo is unchanged from the base (e814499), joint by
joint, over every mode (and unknown ones) x sg, sa x moments x three heights; and the echo's own outputs are finite for
junk inputs (NaN sg/sa, a missing s, odd expr values). Run from the worktree root: python3 -B <this> <base_worktree>."""
import json, os, shutil, subprocess, sys, tempfile
ROOT = os.getcwd()
BASE = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_hollow_people as T   # noqa: E402

JS = T.PAGE_STUB + r"""
const THREE = await import('three');
const P = await import('./person.mjs');
const NEW = await import('./hollow/poses.mjs');
const OLD = await import('./hollow/poses_base.mjs');
const out = { n: 0, diff: [], kinds: NEW.HOLD_KINDS, oldKinds: OLD.HOLD_KINDS, junk: [], echoN: 0 };
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: { hips: 0.4, bust: 0.2 }, outfit: {}, seed: 909, form: 'slim' };
const base = () => ({ chestX: 0.01, spineX: 0, spineZ: 0, chestY: 0, chestZ: 0, shLX: 0.03, shLZ: -0.08, shRX: 0.03, shRZ: 0.08, elL: 0.22, elR: 0.22,
  wrL: 0, wrR: 0, shLY: 0, shRY: 0, hipLX: 0, hipRX: 0, knL: 0, knR: 0, anL: 0, anR: 0, hipLZ: 0, hipRZ: 0, headZ: 0, pelvisY: 0, pelvisZ: 0, headX: 0.05 });
const modes = Object.keys(NEW.MODES).concat(['rage', 'enter', 'zzz', '__proto__', 'constructor', '', null, 7]);
const kinds = NEW.HOLD_KINDS.filter((k) => k !== 'echo').concat(['zzz', '', 'toString']);
const same = (a, b) => (Number.isNaN(a) && Number.isNaN(b)) || a === b || JSON.stringify(a) === JSON.stringify(b);
for (const h of [1.5, 1.67, 1.92]) {
  const m = new P.HumanModel(Object.assign({}, woman, { h }));
  for (const k of kinds) for (const md of modes) for (const sg of [0, 0.5, 1]) for (const sa of [0, 1]) for (const t of [0, 0.37, 2.9, 33.3]) {
    m.t = t; m.phase = t * 1.3;
    const hold = { k, m: md, sg, sa, ey: 0.7, sp: 1.2 };
    const s = { anim: 'idle', pose: 'hold', expr: ['scared', 0.6], hold };
    const p1 = base(), p2 = base();
    const o1 = NEW.holdPose(m, p1, s, hold, 1 / 30), o2 = OLD.holdPose(m, p2, s, hold, 1 / 30);
    out.n++;
    const keys = new Set(Object.keys(p1).concat(Object.keys(p2)));
    for (const key of keys) if (!same(p1[key], p2[key]) && out.diff.length < 20) out.diff.push([h, k, md, sg, sa, t, 'p.' + key, p1[key], p2[key]]);
    const ok = new Set(Object.keys(o1).concat(Object.keys(o2)));
    for (const key of ok) if (!same(o1[key], o2[key]) && out.diff.length < 20) out.diff.push([h, k, md, sg, sa, t, 'o.' + key, o1[key], o2[key]]);
  }
  // the echo with junk: NaN struggle and sag, no s, odd faces, odd modes - every output finite, no throw
  for (const sg of [NaN, -5, 7, undefined, '1']) for (const s of [undefined, null, {}, { expr: 'scared' }, { expr: [3, 2] }, { expr: ['__proto__', 1] }, { expr: ['constructor', 1] }, { expr: ['hasOwnProperty', 1] }, { expr: [null] }]) {
    try {
      const p = base(), hold = { k: 'echo', m: 'speak', sg, sa: sg };
      const o = NEW.holdPose(m, p, s, hold, 1 / 30);
      out.echoN++;
      const bad = Object.entries(p).filter(([, v]) => typeof v === 'number' && !Number.isFinite(v)).map(([k2]) => k2);
      if (![o.hipsY, o.lean, o.talk, o.lids].every(Number.isFinite)) bad.push('o');
      if (!Array.isArray(o.expr) || typeof o.expr[0] !== 'string') bad.push('expr ' + JSON.stringify(o.expr));
      if (bad.length && out.junk.length < 10) out.junk.push([String(sg), JSON.stringify(s), bad]);
    } catch (e) { out.junk.push([String(sg), JSON.stringify(s), 'throw ' + String(e)]); }
  }
}
console.log(JSON.stringify(out));
"""

def main():
    node = shutil.which("node")
    tmp = tempfile.mkdtemp(prefix="v2_regress_")
    try:
        T.copy_modules(tmp)
        shutil.copy(os.path.join(BASE, "web", "js", "hollow", "poses.js"), os.path.join(tmp, "hollow", "poses_base.mjs"))
        res = T.node_run(node, tmp, "regress.mjs", JS)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps(res, indent=1)[:6000])
    ok = res and not res["diff"] and not res["junk"]
    print("RESULT", "ok" if ok else "FAIL")
    return 0 if ok else 1

sys.exit(main())
