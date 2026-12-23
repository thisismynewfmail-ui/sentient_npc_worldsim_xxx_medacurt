"""The models of the arsenal, built in Node.js by the browser's own code (web/js/weapons/wmodel.js, reload.js, ammo.js)
from thousands of weapons out of the server's own generator (sentient/items/weapongen.py) - every maker's take on every
archetype, many times over:

  * every one holds together: no piece of it hangs in the air touching nothing;
  * no size or place in it is missing or absurd;
  * the hand has something to hold: there is a grip under the grip's anchor, and something for the other hand of a long
    gun to take hold of;
  * it has the moving parts its reload works (a magazine that comes out, a cylinder, barrels that break open, a ramrod...),
    and all through that reload every number stays finite, the moving parts end up where they began, and it makes a sound;
  * every ammunition item and component has a model of its own.

    python tests/test_weapon_models.py [how many of each kind]
"""
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sentient.items import weapongen as WG  # noqa: E402
from sentient.items.items import ITEMS  # noqa: E402

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


SCRIPT = r"""
import fs from 'node:fs';
import * as THREE from 'three';
import { weaponKit } from './js/weapons/wmodel.js';
import { feedOf, reloadAt, reloadSounds, trips } from './js/weapons/reload.js';
import { ammoSpec, AMMO_KEYS } from './js/weapons/ammo.js';

const D = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const warns = [];
console.warn = (...a) => warns.push(a.map((x) => (x && x.stack) || String(x)).join(' '));

// ---- do two boxes touch (either may be turned)?  separating axes, with `slack` texels to spare
const e = new THREE.Euler(), q = new THREE.Quaternion();
function obb(b) {
  const h = [0, 1, 2].map((i) => (b.b[i] - b.a[i]) / 2);
  const c = new THREE.Vector3((b.a[0] + b.b[0]) / 2, (b.a[1] + b.b[1]) / 2, (b.a[2] + b.b[2]) / 2);
  const ax = [new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1)];
  if (b.rot) {
    e.set(b.rot[0] || 0, b.rot[1] || 0, b.rot[2] || 0); q.setFromEuler(e);
    const pv = b.piv ? new THREE.Vector3(...b.piv) : c.clone();
    c.sub(pv).applyQuaternion(q).add(pv);
    for (const a of ax) a.applyQuaternion(q);
  }
  return { h, c, ax, r: Math.hypot(...h) };
}
const L = new THREE.Vector3(), T = new THREE.Vector3();
function apart(A, B, slack) {
  T.copy(B.c).sub(A.c);
  if (T.length() > A.r + B.r + slack) return true;
  const axes = [...A.ax, ...B.ax];
  for (const a of A.ax) for (const b of B.ax) { L.crossVectors(a, b); if (L.lengthSq() > 1e-6) axes.push(L.clone().normalize()); }
  for (const n of axes) {
    let ra = 0, rb = 0;
    for (let i = 0; i < 3; i++) { ra += A.h[i] * Math.abs(A.ax[i].dot(n)); rb += B.h[i] * Math.abs(B.ax[i].dot(n)); }
    if (Math.abs(T.dot(n)) > ra + rb + slack) return true;
  }
  return false;
}
// the pieces that touch nothing leading back to the biggest box
function floating(boxes) {
  const O = boxes.map(obb), n = O.length;
  if (!n) return ['nothing at all'];
  let root = 0, vol = -1;
  O.forEach((o, i) => { const v = o.h[0] * o.h[1] * o.h[2]; if (v > vol) { vol = v; root = i; } });
  const seen = new Uint8Array(n); seen[root] = 1;
  const q2 = [root];
  while (q2.length) { const i = q2.pop(); for (let j = 0; j < n; j++) if (!seen[j] && !apart(O[i], O[j], 0.3)) { seen[j] = 1; q2.push(j); } }
  const out = [];
  for (let i = 0; i < n; i++) if (!seen[i]) out.push((boxes[i].name || '-') + ' ' + JSON.stringify([boxes[i].a, boxes[i].b].map((v) => v.map((x) => Math.round(x * 10) / 10))));
  return out;
}
const near = (boxes, p, d) => { const P = { h: [d, d, d], c: new THREE.Vector3(...p), ax: [new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1)], r: d * 1.8 }; return boxes.some((b) => !apart(obb(b), P, 0)); };

const bad = { floating: [], numbers: [], hold: [], feed: [], reload: [] };
const feeds = {};
for (const w of D.weapons) {
  const K = weaponKit(w);
  const id = `${w.f} ${w.a} ${w.pk} ${JSON.stringify(w.pt)} s=${w.s}`;
  const fl = floating(K.boxes);
  if (fl.length) bad.floating.push(id + '\n        ' + fl.slice(0, 4).join('\n        '));
  if (K.boxes.some((b) => ![...b.a, ...b.b].every((v) => Number.isFinite(v) && Math.abs(v) < 400)) || Object.values(K.anchors).some((a) => !a.every(Number.isFinite))) bad.numbers.push(id);
  // what the hands hold
  if (!near(K.boxes, K.anchors.grip, 2.5)) bad.hold.push(id + '  nothing at its grip');
  if (D.twoHanded.includes(w.a)) {
    const f = K.anchors.fore;
    if (!f) bad.hold.push(id + '  nowhere for the other hand');
    else if (!near(K.boxes, f, 3)) bad.hold.push(id + '  nothing at its foregrip ' + JSON.stringify(f));
  }
  // its reload
  if (!w.st.ammo) continue;
  const parts = {};
  for (const b of K.boxes) if (b.name) parts[b.name] = true;
  const feed = feedOf(w, parts);
  (feeds[w.a] || (feeds[w.a] = {}))[feed] = (feeds[w.a][feed] || 0) + 1;
  const need = { mag: 'mag', drum: 'mag', battery: null, cell: null, belt: 'mag', cylinder: 'cyl', break: 'brk', muzzle: 'rod', tube: null }[feed];
  if (need && !parts[need]) bad.feed.push(id + `  loads by ${feed}, but has no ${need}`);
  if (!K.anchors.magwell && feed !== 'muzzle' && !parts.mag) bad.feed.push(id + `  loads by ${feed}, but nowhere is marked for the rounds to go in`);
  if (feed === 'muzzle' && !K.anchors.muzzle) bad.feed.push(id + '  loads at the muzzle, but has none');
  const n = Math.min(12, w.st.mag);
  const R = {};
  let snd = 0, ok = true;
  for (let i = 0; i <= 200; i++) {
    reloadAt(feed, i / 200, n, !!parts.mag, R);
    for (const v of Object.values(R)) if (typeof v === 'number' && !Number.isFinite(v)) ok = false;
    if (i) snd += reloadSounds(feed, (i - 1) / 200, i / 200, n).length;
  }
  if (!ok || snd < 1 + trips(feed, n)) bad.reload.push(id + `  ${feed}: ${snd} sounds, finite ${ok}`);
  // (at its end nothing is left out of its place)
  if (Math.abs(R.drop) + Math.abs(R.open) + Math.abs(R.out) + Math.abs(R.up) + Math.abs(R.rack) + Math.abs(R.tip) > 1e-6 || R.gone || R.has) bad.reload.push(id + `  ${feed} ends with ` + JSON.stringify(R));
}
const ammo = {};
for (const k of D.ammo) {
  const s = ammoSpec(k);
  if (!s) { ammo[k] = 'no model'; continue; }
  const K = weaponKit(s), fl = floating(K.boxes);
  ammo[k] = K.boxes.length < 2 ? 'too plain' : fl.length && !D.loose.includes(k) ? 'in pieces: ' + fl[0] : null;
}
process.stdout.write(JSON.stringify({ n: D.weapons.length, bad, feeds, ammo, keys: AMMO_KEYS, warns: [...new Set(warns)].slice(0, 5) }));
"""


def main():
    node = shutil.which("node")
    if not node:
        print("skipped: Node.js isn't installed")
        return 0
    each = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    rng = random.Random(11)
    weapons = []
    for fk, F in WG.FACTIONS.items():
        for ak in F["arch"]:
            for _ in range(each):
                weapons.append(WG.generate(seed=rng.getrandbits(32), faction=fk, archetype=ak, tech=0.95, rarity=rng.randrange(5))["w"])
    weapons.append(WG.make_shock_stick()["w"])
    # ammunition: what the arsenal fires, and what it is made of
    ammo = sorted({w["st"]["ammo"] for w in weapons if w["st"].get("ammo")} |
                  {k for k in ("casing_brass", "primer", "bullet_lead", "slug_steel", "cell_core", "gunpowder") if k in ITEMS})
    two = [a for a, d in WG.ARCH.items() if d["hand"] in ("pistol2", "rifle", "heavy", "polearm")]
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "js", "weapons"))
        for f in os.listdir(os.path.join(ROOT, "web", "js", "weapons")):
            src = open(os.path.join(ROOT, "web", "js", "weapons", f), encoding="utf-8").read()
            open(os.path.join(tmp, "js", "weapons", f), "w", encoding="utf-8").write(src)
        nm = os.path.join(tmp, "node_modules", "three")
        os.makedirs(nm)
        shutil.copy(os.path.join(ROOT, "web", "lib", "three.module.min.js"), os.path.join(nm, "three.mjs"))
        json.dump({"name": "three", "type": "module", "main": "three.mjs"}, open(os.path.join(nm, "package.json"), "w"))
        json.dump({"type": "module"}, open(os.path.join(tmp, "package.json"), "w"))
        open(os.path.join(tmp, "run.js"), "w", encoding="utf-8").write(SCRIPT)
        # (loose by nature: a pouch's spilled shot, a heap of parts, a few rounds stood together)
        json.dump({"weapons": weapons, "ammo": ammo, "twoHanded": two, "loose": ["lead_shot", "gunpowder", "primer", "bullet_lead", "casing_brass", "cartridge", "shell",
                                                                                              "ammo_scrap", "ammo_pistol"]},
                  open(os.path.join(tmp, "in.json"), "w"))
        r = subprocess.run([node, "run.js", "in.json"], cwd=tmp, capture_output=True, text=True, timeout=300)
    if r.returncode:
        print(r.stderr[-3000:])
        check(False, "the browser's model code runs")
        return 1
    R = json.loads(r.stdout)

    def group(k, what, show=6):
        b = R["bad"][k]
        check(not b, "%s (%d weapons%s)" % (what, R["n"], "" if not b else ", %d of them wrong" % len(b)))
        kinds = {}
        for line in b:
            kinds.setdefault(" ".join(line.split(" ")[:2]), []).append(line)
        for kk, ls in sorted(kinds.items(), key=lambda t: -len(t[1]))[:show]:
            print("     %3d  %s" % (len(ls), ls[0]))
    group("floating", "no piece of any of them hangs in the air", 40)
    group("numbers", "nothing in them is missing or absurd")
    group("hold", "there is something under every hand that holds them", 40)
    group("feed", "each has the parts its reload works", 20)
    group("reload", "every reload runs through and ends with everything back in its place")
    check(not R["warns"], "no model fell back on another's" + ("" if not R["warns"] else ": " + " | ".join(R["warns"])))
    wrong = {k: v for k, v in R["ammo"].items() if v}
    check(not wrong, "every kind of ammunition and component has a model (%d)%s" % (len(R["ammo"]), "" if not wrong else ": %s" % wrong))
    print("     loads by:", ", ".join("%s: %s" % (a, "/".join(sorted(f))) for a, f in sorted(R["feeds"].items())))
    print()
    print("ALL OK" if not FAILS else "%d FAILED" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
