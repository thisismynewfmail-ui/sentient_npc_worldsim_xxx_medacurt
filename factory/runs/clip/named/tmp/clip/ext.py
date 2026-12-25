import sys, json, os
root=os.getcwd(); sys.path[:0]=[root+"/tests",root]
import test_hollow_people as T, tempfile
key=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else 'endure'
tmp=tempfile.mkdtemp(prefix="clip_ext_"); T.fit_modules(tmp)
js=T.FIT_JS; i=js.index("// ---- each seat in turn: the heights")
js=js[:i]+r'''
const L=new THREE.Vector3(); let rows=[];
for (const h of [1.5,1.67,1.92]) for (const look of Object.keys(LOOKS)) { const e=sit(0,h,look), m=e.model; dev.occ=M.seats.map((_,s)=>s===0?'w0':null); D.seatOf(dev,0,seatW);D._toLocal(dev,seatW,seat0);
 const st={foot:[1e9,-1e9,1e9,-1e9],body:[1e9,-1e9,1e9,-1e9],skirt:[1e9,-1e9,1e9,-1e9]}; const hem=[];
 run(MODE_,1,0,['fear',1],41,(i)=>{ if(i<20) return; game.scene.updateMatrixWorld(true); bonesOf(m);
  const put=(k,y,z)=>{const q=st[k];q[0]=Math.min(q[0],y);q[1]=Math.max(q[1],y);q[2]=Math.min(q[2],z);q[3]=Math.max(q[3],z);};
  for(const bx of boxesOf(m)) for(let k=0;k<8;k++){const p=bx.c[k];let y=0,z=0;for(const [b,w] of bx.W[k]){const e=BM[b];y+=w*(e[1]*p[0]+e[5]*p[1]+e[9]*p[2]+e[13]);z+=w*(e[2]*p[0]+e[6]*p[1]+e[10]*p[2]+e[14]);} put(bx.foot?'foot':'body',y,z);}
  for(const sk of m.skirts){Lm.makeRotationY(dev.yaw).setPosition(dev.ox,dev.oy,dev.oz).invert();Li.multiplyMatrices(Lm,sk.mesh.matrixWorld);const p=sk.mesh.geometry.attributes.position;for(let k=0;k<p.count;k++){L.fromBufferAttribute(p,k).applyMatrix4(Li);put('skirt',L.y,L.z);}
   if(i===40){const n=sk.N*4;for(let r=0;r<p.count/n;r++){let a=9,b=-9,c=9,d=-9,x=0;for(let k=r*n;k<(r+1)*n;k++){L.fromBufferAttribute(p,k).applyMatrix4(Li);a=Math.min(a,L.y);b=Math.max(b,L.y);c=Math.min(c,L.z);d=Math.max(d,L.z);x=Math.max(x,Math.abs(L.x));}hem.push([a,b,c,d,x].map(v=>+v.toFixed(2)));}}}
 });
 const f=(q)=>q.map(v=>Math.abs(v)>9?null:+v.toFixed(3)); rows.push([h,look,'foot y,z',f(st.foot),'body',f(st.body),'skirt',f(st.skirt),hem,'B',[m.B.legLen*m.s,m.dims.H].map(v=>+v.toFixed(3)), seat0.toArray().map(v=>+v.toFixed(3))]); }
console.log(JSON.stringify(rows));
'''.replace("MODE_",json.dumps(mode))
r=T.node_run("node",tmp,"ext.mjs",js.replace("/*CFG*/{}",json.dumps({"key":key,"clothes":T.clothes_templates(),"h":0.03,"every":5})))
for x in r or []: print(json.dumps(x))
