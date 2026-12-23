"""How far the middle of her hand (person.js grip joints, taken to the pose's bar) is from the DRAWN oar, live, over some strokes; and with the lead taken out."""
import sys,os,json,tempfile,shutil
R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import test_hollow_people as T
js=T.FIT_JS; i=js.index("// ---- each seat in turn")
js=js[:i]+"""
const O = K.oar, res = {}, A0 = new THREE.Vector3(), A1 = new THREE.Vector3(), G = new THREE.Vector3();
for (const slot of [0, 1]) for (const lead of [1, 0]) {
  game.entities.map.clear(); dev.occ = M.seats.map((_, s) => (s === slot ? 'w' + s : null)); dev.st = demo.st;
  const hx = K.hx; if (!lead) D.S; const e = sit(slot, 1.67, 'slim'), m = e.model; let worst = 0, sum = 0, n = 0;
  const run2 = (k, each) => run('row', 0, 0, k, each);
  if (!lead) K.hx = function (d, dv, v, s, out) { hx.call(this, d, dv, v, s, out); out.fi = v.a.fi[s]; out.li = v.a.li[s]; };
  run2(400, (t) => { if (t < 100) return; game.scene.updateMatrixWorld(true);
    const B = m.B, a = dev.vis.a, b = slot % 2 ? -1 : 1, f = a.fi[slot], l = a.li[slot];
    for (const side of ['L', 'R']) { G.set(0, -(B.lowerArm - 0.3), -0.3).applyMatrix4(m.j['elbow' + side].matrixWorld); D._toLocal(dev, G, G);
      const inner = (side === 'L') === (b > 0), r = O.hand[inner ? 0 : 1], z = [-3, -1, 1, 3][slot >> 1] + O.pz;
      const x = b * ((2 - O.px) + r * Math.cos(f) ), y = 0.46 + O.py + r * l, zz = z - r * Math.sin(f);
      const d = Math.hypot(G.x - x, G.y - y, G.z - zz); worst = Math.max(worst, d); sum += d; n++; } });
  K.hx = hx; res[(slot ? 'odd' : 'even') + (lead ? ' lead' : ' no lead')] = [worst, sum / n];
}
console.log(JSON.stringify(res));
"""
node=shutil.which("node"); tmp=tempfile.mkdtemp(prefix="hands_"); T.fit_modules(tmp)
print(T.node_run(node,tmp,"h.mjs",js.replace("/*CFG*/{}",json.dumps({"clothes":T.clothes_templates(),"key":"galley","h":.01})))); shutil.rmtree(tmp)
