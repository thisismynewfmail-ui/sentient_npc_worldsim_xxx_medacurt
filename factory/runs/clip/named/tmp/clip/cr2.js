// the deepest points of the pressed bed inside her, with where in the box
out.r=[]; dev.occ=['w0'];
for (const [h,look] of [[1.67,'long skirt'],[1.92,'long skirt'],[1.92,'broad and long-haired'],[1.92,'wide sleeves']]) { const m=sit(0,h,look).model; let boxes=null; const best={};
 for (const [mode,sg,sa,em,kick] of [['drift',0,0,['fear',.8],null],['panic',1,0,['fear',1],'scream']]) run(mode,sg,sa,em,120,(i)=>{ if(i<20)return; game.scene.updateMatrixWorld(true); if(!boxes)boxes=boxesOf(m);
   const G1=grid(); lay(G1,dev.vis.grp,false,''); 
   for(const bx of boxes) near(G1,m,bx,0,(k,d,w)=>{ const key=bx.o.parent.name+' '+bx.b.s.map(v=>+v.toFixed(1)); if(names[G1.who[k]]==='flesh (moving)'&&d>(best[key]||[0])[0]) best[key]=[+d.toFixed(3),mode,i,[G1.xyz[k*3],G1.xyz[k*3+1],G1.xyz[k*3+2]].map(v=>+v.toFixed(2)),+w.y.toFixed(1)]; }); },kick);
 out.r.push([h,look,dev.vis.low.n,dev.vis.low.nodes.length,boxes.length,best]); }
