out.r=[];
{ const slot=1; dev.occ=[null,'w1',null];
for (const h of [1.5,1.67,1.92]) for (const [mode,sg,sa,em] of [['walk',0,0,['fear',.8]],['resist',.6,0,['fear',1]],['stumble',.3,.4,['sadness',1]],['despair',0,1,['sadness',1]],['collapse',0,1,['sadness',1]]]) {
  const m=sit(slot,h,'slim').model; const boxes=boxesOf(m).filter(b=>b.part==='shin+foot'); const rows=[];
  run(mode,sg,sa,em,60,(i)=>{ if(i<20)return; game.scene.updateMatrixWorld(true); const r=[];
    for(const sd of ['L','R']){ let lo=9,at=null,over=-9; for(const bx of boxes.filter(b=>b.side===sd)) for(let k=0;k<8;k++){ const b=bx.b; corner.set(b.c[0]+(k&1?.5:-.5)*b.s[0],b.c[1]+(k&2?.5:-.5)*b.s[1],b.c[2]+(k&4?.5:-.5)*b.s[2]).applyMatrix4(bx.o.matrixWorld); D._toLocal(dev,corner,corner); if(corner.y<lo){lo=corner.y;at=corner.z;} 
       const ry=0.5-Math.sqrt(Math.max(0,(3.53-0.035)**2-corner.z**2)); over=Math.max(over,ry-corner.y);} r.push(+lo.toFixed(3),+at.toFixed(2),+over.toFixed(3)); } rows.push(r); });
  out.r.push([h,mode,rows]); } }
