"""The folk bodies (web/js/folk: how the game draws people) at the oar: hands' miss, loom through her boxes, soles. Run from the worktree's root; -v each case."""
import sys,os,json,tempfile,shutil,re
R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import test_hollow_people as T
js=T.PAGE_STUB+r"""
const THREE = await import('three');
const P = await import('./person.mjs');
(await import('./reg.mjs')).setReg({ clothes: CLOTHES });
await import('./hollow/poses_all.mjs');
const G = await import('./hollow/pose_galley.mjs'), O = G.OAR;
const FORMS = [['slim', {}], ['skinny', { form: 'skinny' }], ['sturdy', { form: 'sturdy', fat: 0.42, face: { bust: 1.2, hips: 1.2 } }], ['curvy', { form: 'thin_skin', fat: 0.3, face: { bust: 1.5, hips: 1.5 } }]];
const v = new THREE.Vector3(), im = new THREE.Matrix4(), out = [];
for (const h of [1.5, 1.67, 1.8, 1.92]) for (const [fn, x] of FORMS) for (const s of [0, 1]) {
  const app = Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.24, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909, form: 'slim' }, x);
  const m = new P.HumanModel(app), b = s ? -1 : 1, r = { h, fn, s, folk: !!m.B.grip, miss: 0, at: '', pen: {}, soles: [], elb: [9, -9] };
  for (const [mode, sh] of [['row', 0], ['row', 1]]) for (const u of sh ? [0.2] : [0, 0.1, 0.2, 0.3, 0.45, 0.6, 0.75, 0.9]) {
    const hold = { k: 'galley', m: mode, s, u, ship: sh, at: [0, 0, 0] };
    for (let i = 0; i < 40; i++) { m.update(1 / 20, { anim: 'idle', pose: 'hold', hold }, { worldPos: m.group.position, dist: 4 }); m.holdPlace(hold, 1 / 20); }
    m.group.updateMatrixWorld(true);
    const back = u < G.DRIVE ? 0 : (u - G.DRIVE) / (1 - G.DRIVE), t = Math.PI * (u < G.DRIVE ? u / G.DRIVE : 1 + back), fi = O.amp * Math.cos(t), li = O.lift * Math.sin(Math.PI * back);
    const oar = (q, o) => o.set(b * (q * Math.cos(fi) - O.px), O.py + q * li, O.pz - q * Math.sin(fi));
    if (!sh) for (const sd of ['L', 'R']) {
      v.set(0, -(m.B.lowerArm - 0.3), -0.3).applyMatrix4(m.j['elbow' + sd].matrixWorld);
      const q = O.hand[(sd === 'L') === (b > 0) ? 0 : 1], p = oar(q, new THREE.Vector3()), d = p.distanceTo(v);
      if (d > r.miss) { r.miss = d; r.at = sd + (((sd === 'L') === (b > 0)) ? 'in' : 'out') + ' u' + u; }
      const e = -m.j['elbow' + sd].rotation.x || 0; const ea = Math.abs(m.j['elbow' + sd].rotation.x); r.elb = [Math.min(r.elb[0], ea), Math.max(r.elb[1], ea)];
    }
    if (!sh) for (const bx of m._boxes ? m._boxes() : []) {
      if (/head/.test(bx.j)) continue;
      im.copy(m.j[bx.j].matrixWorld).invert(); const S = m.s; let worst = 0;
      for (let q = -0.1; q <= O.end; q += 0.03) for (let a = 0; a < 6; a++) {
        const p = oar(q, new THREE.Vector3()); p.y += 0.024 * Math.sin(a * 1.047); p.z += 0.024 * Math.cos(a * 1.047); p.applyMatrix4(im);
        const d = Math.min(...[0, 1, 2].map((i) => bx.s[i] / 2 - Math.abs(p.getComponent(i) - bx.c[i]))) * S; if (d > worst) worst = d;
      }
      const K = bx.part.replace(/^[lr]_/, ''); if (worst > (r.pen[K] || [0])[0]) r.pen[K] = [worst, 'u' + u];
    }
    if (u === 0.2 || u === 0 || u === 0.45) { v.set(0, 0, 0).applyMatrix4(m.j.ankleL.matrixWorld); const a = v.clone(); v.set(0, 0, -m.B.foot * 0.6).applyMatrix4(m.j.ankleL.matrixWorld); r.soles.push([sh, u, +a.y.toFixed(3), +a.z.toFixed(3), +v.y.toFixed(3), +v.z.toFixed(3)]); }
  }
  out.push(r);
}
console.log(JSON.stringify(out));
"""
node=shutil.which("node"); tmp=tempfile.mkdtemp(prefix="ff_"); T.copy_modules(tmp)
p=tmp+"/hollow/pose_galley.mjs"; t=open(p).read()
for a in sys.argv[1:]:
    if a.startswith("-"): continue
    o,n=a.split("=>"); assert t.count(o)>=1,o; t=t.replace(o,n)
open(p,"w").write(t)
r=T.node_run(node,tmp,"h.mjs",js.replace("CLOTHES",json.dumps(T.clothes_templates()))); shutil.rmtree(tmp)
w=max(r,key=lambda c:c["miss"]); print("folk",r[0]["folk"],"worst miss %.0f mm"%(w["miss"]*1000),w["h"],w["fn"],w["s"],w["at"], "| elbow",[round(min(c["elb"][0] for c in r),2),round(max(c["elb"][1] for c in r),2)])
pen={}
for c in r:
    for k,(d,u) in c["pen"].items():
        if d>pen.get(k,(0,))[0]: pen[k]=(d,u,c["h"],c["fn"],c["s"])
for k,v_ in sorted(pen.items()): print("   loom in %-10s %.1f cm %s"%(k,v_[0]*100,v_[1:]))
for c in r:
    if "-v" in sys.argv: print(c["h"],c["fn"],c["s"],"miss %.0f"%(c["miss"]*1000),c["at"],{k:round(v[0]*100,1) for k,v in c["pen"].items()},c["soles"])
