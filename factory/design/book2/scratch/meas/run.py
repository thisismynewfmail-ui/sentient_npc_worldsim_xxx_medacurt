import os,sys,subprocess
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path.insert(0,W); sys.path.insert(0,W+"/tests")
import test_androids_client as C
JS=C.HEAD_JS+r"""
const M=await import(R+'js/android/model.js'),RG=await import(R+'js/android/plant/rig.js'),CG=await import(R+'js/android/plant/cargo.js'),P=await import(R+'js/person.js');
const G='777777700000',tri=(g)=>g.index?g.index.count/3:g.attributes.position.count/3;
const cnt=(o)=>{let t=0,d=0,v=0;o.traverseVisible((m)=>{if(m.isMesh&&m.geometry&&m.geometry.attributes.position){const n=tri(m.geometry);if(n){t+=n;d++;v+=m.geometry.attributes.position.count;}}});return [Math.round(t),d,v];};
const st=(L)=>{const a=(i)=>L.map(x=>x[i]).sort((x,y)=>x-y);const f=(q)=>[q[0],q[q.length>>1],q[q.length-1]];return 'n='+L.length+' tris '+f(a(0))+' draws '+f(a(1))+' verts '+f(a(2));};
console.error=()=>{};
for(const c of ['basic','fembot','nandroid','labor','tracked','errand']){const W=[],H=[],B=[],A=[],Lg=[],T=[],PG=[];let ms=0,mb=0;
 for(let i=0;i<20;i++){const q=3;const head=D.lookOf(c,i,'head',q,G),body=D.bodyOf(c,i,q);
  let t0=performance.now();const m=new P.HumanModel({android:1,sex:'f',age:30,seed:7+i,head,body,outfit:{},dirt:0.2});ms+=performance.now()-t0;W.push(cnt(m.group));m.dispose();
  const h=new P.HumanModel({android:1,sex:'f',age:30,seed:7+i,head,body:null,outfit:{},dirt:0.2});H.push(cnt(h.group));h.dispose();
  const tl=D.lookOf(c,i,'torso',q,G);const lt=M.loose(tl);T.push(cnt(lt.group));lt.dispose();
  if(c!=='tracked'&&c!=='errand'){for(const s of ['l_arm']){const l=M.loose(D.lookOf(c,i,s,q,G));A.push(cnt(l.group));l.dispose();const g=CG.partGeo(D.lookOf(c,i,s,q,G));PG.push([tri(g.geo),1,g.geo.attributes.position.count]);}const l=M.loose(D.lookOf(c,i,'l_leg',q,G));Lg.push(cnt(l.group));l.dispose();}
 }
 console.log(c,'\n whole',st(W),'build ms',(ms/20).toFixed(1),'\n head ',st(H),'\n torso',st(T));if(A.length)console.log(' arm  ',st(A),'\n leg  ',st(Lg),'\n armBaked',st(PG));}
{const t0=performance.now();const g=CG.pressed([D.lookOf('nandroid',1,'head',2,G),D.bodyOf('nandroid',1,2)],[.5,.5,.5],3,null);console.log('cube tris',tri(g),'verts',g.attributes.position.count,'ms',(performance.now()-t0).toFixed(0));}
{const r=new RG.Rig({});const a=new RG.Arm(r,'a','',[0,0,0],{L1:20,L2:18,T:6,h:6,r:2,tool:'claw3',seed:3});console.log('Rig Arm unbaked',cnt(r.root));const g=new THREE.Group();r.bake(g);console.log('Rig Arm baked',cnt(g));}
// what a baked whole body costs as one geometry
{const {bake}=await import(R+'js/android/machines.js');for(const c of ['basic','fembot','nandroid','labor']){const m=new P.HumanModel({android:1,sex:'f',age:30,seed:9,head:D.lookOf(c,2,'head',2,G),body:D.bodyOf(c,2,2),outfit:{},dirt:0.2});const t0=performance.now();const g=bake([m.group]);console.log('statue',c,tri(g),g.attributes.position.count,'bytes',Object.values(g.attributes).reduce((s,a)=>s+a.array.byteLength,0),'ms',(performance.now()-t0).toFixed(1));}}
process.exit(0);
"""
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),"m.mjs"); open(f,"w").write(JS)
r=subprocess.run(["node",f,os.path.join(W,"web")],capture_output=True,text=True); print(r.stdout[-9000:]); print(r.stderr[-1500:])
