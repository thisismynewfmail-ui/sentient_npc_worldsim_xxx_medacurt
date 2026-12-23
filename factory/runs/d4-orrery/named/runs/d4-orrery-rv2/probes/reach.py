import sys, os, json, tempfile, subprocess, shutil
R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import test_hollow_chores as T
i=T.RUN_JS.index("// ================================================================== A. chores.js alone")
js=T.RUN_JS[:i]+r"""
const rows=[];
const {KINDS={}} = {};
const K = (await import('./js/hollow/kind_orrery.js')).default;
for (const [job,r] of Object.entries(K.service)) for (const caste of ['wright','drone']) for (const [sx,sz] of [[0,-1],[0.25,-1],[-0.25,-1],[0,-1.2],[0,-0.85],[0.3,-1.2],[-0.3,-1.2]]) {
  const m = new P.HumanModel(alienApp(caste)); const p=r[1]; const d=Math.hypot(p[0]-sx,p[2]-sz);
  const s={anim:'work',tend:{k:'x',j:job,at:[0,0,0]},tendT:{style:r[0],fwd:d,up:p[1],side:0,prop:r[2]||null,row:true},yaw:0,speed:0};
  let best=9; const v=V();
  for(let i=0;i<200;i++){ m.update(1/30,s,{worldPos:V()}); m.group.updateMatrixWorld(true); handR(m,v); best=Math.min(best,Math.hypot(v.x,v.y-p[1],v.z+d)); handL(m,v); best=Math.min(best,Math.hypot(v.x,v.y-p[1],v.z+d)); }
  rows.push([job,caste,sx,sz,+d.toFixed(2),m.chore.style,+best.toFixed(2)]); m.dispose();
}
console.log(JSON.stringify(rows)); console.log(fails.slice(0,3).join('|'));
"""
T.RUN_JS=js
tmp=tempfile.mkdtemp(); T.write_modules(tmp)
json.dump({"clothes":T.clothes(),"jobs":T.JOBS,"castes":T.CASTES},open(tmp+"/in.json","w"))
r=subprocess.run(["node",tmp+"/run.mjs",tmp+"/in.json"],capture_output=True,text=True,cwd=tmp); print(r.stderr[-800:])
for x in json.loads(r.stdout.splitlines()[0]) if r.stdout else []: print(x)
shutil.rmtree(tmp)
