import os,sys,subprocess,tempfile,shutil
V=sys.argv[1]; tree=sys.argv[2]
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/client")
import run as R
s=open(V+"/rv2_haze.mjs").read()
i=s.index("const res=[];")
s=s[:i]+'''
const rows=[];
for (const hang of [[2,6,4],[-5,3,1]]) {
  const g=makeGame(),D=new DeviceVisuals(g,null),cam=g.camera; M.demo.g={h:hang}; const p=place(g,8,8);
  for(const c of g.world.chunks.values())D.onChunk(c);
  const d=D.devAt(...p); let st={dq:.5,hz:0,ch:.75,cap:0,crack:0,br:2,on:1}; d.st={...st}; look(cam,d.mid,[6,1,8]); steps(D,cam,240);
  const v=d.vis; let y=v.coal.position.y, jumpLit=0, step=0, u=v.coalDv.uI; const uI=v.coalDv;
  const run=(name,ch,pw)=>{ st={...st,...ch}; d.st={...st}; if(pw!==undefined)d.pw=pw; steps(D,cam,360,()=>{ if(v.coal.position.y!==y){ if(uI.uI>.2||u>.004)jumpLit++; y=v.coal.position.y;} step=Math.max(step,Math.abs(uI.uI-u)); u=uI.uI; });
    rows.push([hang.join(),name,'halo',+uI.uI.toFixed(2),'at y',+y.toFixed(2),'veins',+v.veinDv.uI.toFixed(2),'root',+v.gdv.uI.toFixed(2),'visible',v.coal.visible]); };
  run('working',{}); run('capped, off',{cap:1,on:0,br:2.5}); run('capped, no power',{},0); run('capped, power back',{},.9); run('uncapped',{cap:0,on:1,br:2}); run('off, not capped',{on:0}); run('capped cracked',{cap:1,crack:1,ch:0}); 
  rows.push(['halo moved while lit',jumpLit,'biggest step',+step.toFixed(3),'errors',[...D._errs.keys()]]); D.dispose();
}
console.log(rows.map((r)=>JSON.stringify(r)).join('\\n')); process.exit(0);
'''
h=tempfile.mkdtemp(); shutil.copy(os.path.join(R.HERE,"run.py"),h); open(h+"/check.mjs","w").write(s); R.HERE=h
t=tempfile.mkdtemp(); q=R.start(tree,t,"censer"); print(*q.communicate())
