"""The people suite's fit, round the people the GAME draws (folk/): her body as model._boxes, her cloth as the drape's own triangles.  folkfit.py <tree> [old]"""
import sys, os, json, shutil, tempfile
R=os.path.abspath(sys.argv[1]); sys.path[:0]=[R,R+"/tests"]; os.chdir(R)
import test_hollow_people as T
js=T.FIT_JS
def r(a,b):
    global js; assert js.count(a)==1,(js.count(a),a); js=js.replace(a,b)
if "old" not in sys.argv:
    r("const PO = await import('./hollow/poses.mjs');","const PO = await import('./hollow/poses.mjs'); await import('./folk/index.mjs');")
    r("function boxesOf(m) {","function boxesOf(m) { const pt = { head: 'head', chest: 'torso', abdomen: 'torso', pelvis: 'torso' };\n  return m._boxes().map((b) => ({ o: m.j[b.j], part: pt[b.part] || (/upper_arm/.test(b.part) ? 'upper arm' : /forearm/.test(b.part) ? 'forearm+hand' : /thigh/.test(b.part) ? 'thigh' : 'shin+foot'), side: b.j.slice(-1), b: { c: b.c, s: b.s, rot: null }, rot: null })); }\nfunction boxesOld(m) {")
    r("function clothOf(G, m, fn) {","""const TA = new THREE.Triangle(), Q = new THREE.Vector3(), PP = new THREE.Vector3();
function clothOf(G, m, fn) {
  for (const sk of m.skirts) {
    const mesh = sk.mesh; mesh.updateWorldMatrix(true, false); const pa = sk.geo.attributes.position, ix = sk.geo.index, had = new Set();
    let ymax = -1e9; for (let i = 0; i < pa.count; i++) ymax = Math.max(ymax, pa.getY(i));
    for (let t = 0; t < ix.count; t += 3) {
      for (const [v, k] of [[TA.a, 0], [TA.b, 1], [TA.c, 2]]) { v.fromBufferAttribute(pa, ix.getX(t + k)).applyMatrix4(mesh.matrixWorld); D._toLocal(dev, v, v); }
      const e = 0.005, L0 = ['x', 'y', 'z'].map((q) => Math.floor((Math.min(TA.a[q], TA.b[q], TA.c[q]) - e) / CELL)), H0 = ['x', 'y', 'z'].map((q) => Math.floor((Math.max(TA.a[q], TA.b[q], TA.c[q]) + e) / CELL));
      TA.getNormal(Q); const wall = Math.abs(Q.y) > 0.7 ? 'top' : Math.abs(Q.x) > 0.6 ? 'side' : (TA.a.z + TA.b.z + TA.c.z) / 3 > seat0.z ? 'back' : 'front';
      for (let x = L0[0]; x <= H0[0]; x++) for (let y = L0[1]; y <= H0[1]; y++) for (let z = L0[2]; z <= H0[2]; z++) {
        const a = G.cells.get(((x + 512) * 1024 + (y + 512)) * 1024 + z + 512);
        if (a) for (const i of a) { if (had.has(i)) continue; PP.set(G.xyz[i * 3], G.xyz[i * 3 + 1], G.xyz[i * 3 + 2]); TA.closestPointToPoint(PP, W); if (W.distanceTo(PP) < e) { had.add(i); fn(i, wall); } }
      }
    }
  }
}
function clothOld(G, m, fn) {""")
r("        if (!boxes) boxes = boxesOf(m);","        if (!boxes) boxes = boxesOf(m);\n        measure(m, h, look, mode);")
r("function clothOf(G, m, fn) {",'''const RINGMIN = out.ring = [9, 9, 9], BACK = out.back = {};
function measure(m, h, look, mode) {
  const g = m.body || null, C = [0, 2.48, -0.1], RG = [[0.7, 0.34], [0.9, -0.77], [1.1, 0.85]], CR = [0.36, 0.1, -0.34], ck = dev.vis.s.crook, hd = m.j.head;
  const chk = (v) => { D._toLocal(dev, v, v); for (let i = 0; i < 3; i++) { const a = RG[i][1] + CR[i] * ck, x = v.x - C[0], y = v.y - C[1], z = v.z - C[2], u = x * Math.cos(a) + y * Math.sin(a), n = -x * Math.sin(a) + y * Math.cos(a), d = Math.hypot(Math.hypot(u, z) - RG[i][0], n) - 0.04 * RG[i][0]; if (d < RINGMIN[i]) { RINGMIN[i] = d; out.ringAt = out.ringAt || []; out.ringAt[i] = [h, look, mode, +ck.toFixed(2)]; } } };
  if (g && g.isSkinnedMesh) { const y0 = hd.getWorldPosition(new THREE.Vector3()).y, n = g.geometry.attributes.position.count, q = new THREE.Vector3(); for (let i = 0; i < n; i++) { g.getVertexPosition(i, q); q.applyMatrix4(g.matrixWorld); if (q.y > y0 - 0.1) chk(q); } }
  // how far her shoulders are from the back's pad: the chest box's back face, its top edge, along the pad's normal
  const b = m._boxes ? m._boxes()[1] : null; if (b) { const q = new THREE.Vector3(0, b.c[1] + b.s[1] * 0.25, b.c[2] + b.s[2] / 2).applyMatrix4(m.j.chest.matrixWorld); let best = 9; const P4 = []; dev.vis.back.traverse((o) => { if (o.isMesh) { const pa = o.geometry.attributes.position, w = new THREE.Vector3(); for (let i = 0; i < pa.count; i += 2) { w.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); best = Math.min(best, w.distanceTo(q)); } } }); if (mode === 'endure') { const k = h + ' tilt ' + dev.st.tilt; BACK[k] = Math.max(BACK[k] || 0, +best.toFixed(3)); } }
}
function clothOf(G, m, fn) {''')
# (adult looks; the hair of no use here)
js=js.replace("hairstyle: { style: 'twin_tails' }","hairstyle: { style: 'bun' }")
if "print" in sys.argv: print(js); sys.exit()
tilts=[(1,0),(0,0),(0.4,1)]
node=shutil.which("node"); tmp=tempfile.mkdtemp(prefix="folkfit_")
import re
bad=0
try:
    T.fit_modules(tmp)
    k=os.path.join(tmp,"hollow","kind_orrery.mjs"); src=open(k).read()
    for (a,ca),(b,cb) in (((1,0),(0.4,1)),((0,0),(0.7,0))):
        s=re.sub(r"tilt: 1, cw: 0, fl: 2","tilt: %s, cw: %d, fl: 2"%(a,ca),src); s=re.sub(r"tilt: 0.4, cw: 1, fl: 1","tilt: %s, cw: %d, fl: 1"%(b,cb),s); open(k,"w").write(s)
        cfg={"clothes":T.clothes_templates(),"key":"orrery","every":4,"h":0.008,"heights":[1.55,1.67,1.8,1.92],"looks":["slim","broad and long-haired","long skirt","dress"],"modes":[["endure",0,0],["struggle",1,0],["panic",1,0],["despair",0,1]]}
        res=T.node_run(node,tmp,"ff.mjs",js.replace("/*CFG*/{}",json.dumps(cfg)))
        if not res: sys.exit(1)
        seat=res["seats"][0]; print("== tilt %s and %s: %d moments, %d points, errors %s"%(a,b,seat["moments"],seat["points"],res["errors"]))
        print('  rings', [round(x,3) for x in res.get('ring',[])], res.get('ringAt'), ' shoulders to the back', res.get('back'))
        lim=0.32e-4*seat["moments"]/res["h"]**2
        for q,v in seat["hits"]:
            if v["v"]>T.fit_limit(q): bad+=1; print("  BODY %s %.1f cm at %s %s"%(q,v["v"]*100,v["at"],v["where"]))
        for q,v in seat["cloth"]:
            print("  %s %s n=%d (limit %d) at %s %s"%("CLOTH" if v["n"]>lim else "cloth ok",q,v["n"],lim,v["at"],v["where"])); bad+=v["n"]>lim
finally: shutil.rmtree(tmp,ignore_errors=True)
print("BAD %d"%bad)
