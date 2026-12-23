out.r=[]; dev.occ=['w0'];
const HAIRS=['braid','long_straight','twin_tails','high_ponytail','long_waves','hime','ponytail'];
const env={body:{},hair:{},cloth:{}};
const LK=[['slim','braid'],['broad and long-haired','long_straight'],['long skirt','twin_tails'],['dress','high_ponytail'],['wide sleeves','long_waves'],['wide sleeves','hime'],['slim','ponytail']];
for (const h of [1.5,1.67,1.92]) for (const [look,hair] of LK) {
  const L=LOOKS[look]; const sv=L.hairstyle; L.hairstyle={style:hair};
  const m=sit(0,h,look).model; L.hairstyle=sv; const boxes=boxesOf(m); const mn={body:[9],hair:[9],cloth:[9]};
  for (const [mode,sg,sa,em,kick] of [['drift',.1,.2,['sadness',1]],['struggle',1,0,['fear',1],'jolt'],['despair',0,1,['sadness',1]]])
  run(mode,sg,sa,em,45,(i)=>{ if(i<30||i%5)return; game.scene.updateMatrixWorld(true);
    const inv2=new THREE.Matrix4().copy(dev.vis.rockIn.matrixWorld).invert();
    const pt=(x,y,z,mw,cls,nm)=>{ corner.set(x,y,z).applyMatrix4(mw).applyMatrix4(inv2); const key=Math.round(corner.x*10)+','+Math.round(corner.z*10); const o=env[cls]; if(!(key in o)||corner.y<o[key][0]) o[key]=[+corner.y.toFixed(3),h,look,hair,nm]; if(corner.y<mn[cls][0]) mn[cls]=[+corner.y.toFixed(3),+corner.x.toFixed(2),+corner.z.toFixed(2),nm]; };
    for (const bx of boxes) { const b=bx.b; let q=bx.o,hg=false; while(q){ if(q.name&&q.name.startsWith('hinge_'))hg=true; q=q.parent; } const cls=hg||bx.part==='hair'?'hair':'body'; const c=[];
      for(let a=0;a<=4;a++)for(let bb=0;bb<=4;bb++)for(let d=0;d<=4;d++){ pt(b.c[0]+(a/4-.5)*b.s[0],b.c[1]+(bb/4-.5)*b.s[1],b.c[2]+(d/4-.5)*b.s[2],bx.o.matrixWorld,cls,bx.part); } }
    for (const sk of m.skirts){ const p=sk.geo.attributes.position; sk.mesh.updateWorldMatrix(true,false); for(let k=0;k<p.count;k++) pt(p.getX(k),p.getY(k),p.getZ(k),sk.mesh.matrixWorld,'cloth','skirt'); }
  });
  out.r.push([h,look,hair,mn]);
}
out.env=env;
