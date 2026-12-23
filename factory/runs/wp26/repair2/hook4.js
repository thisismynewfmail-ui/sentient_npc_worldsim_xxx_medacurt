for (const clk of [0,1]) { nth=clk; const m=begin('drone'); const B=m.B,S=m.s, shoulder=(B.legLen+B.torsoH-1.5)*S, arm=(B.upperArm+B.lowerArm-2.8)*S; const pt=[0.35,shoulder+0.75*arm+0.22,0.05]; const l=V(),sh=V();
 const T={style:'reach_up',fwd:pt[0],up:pt[1],side:pt[2],prop:'hook',row:true}; console.log('clk',clk);
 for (let i=0;i<24;i++){ m.update(1/30,{anim:'work',tend:{k:'x',j:null,at:[0,0,0]},tendT:T,yaw:0,speed:0},{worldPos:V()}); const o=m._co; m.group.updateMatrixWorld(true); handL(m,l); m.j.shoulderL.getWorldPosition(sh);
 console.log(i,'L f u s',(-l.z).toFixed(2),l.y.toFixed(2),l.x.toFixed(2),'sh',(-sh.z).toFixed(2),sh.y.toFixed(2),sh.x.toFixed(2),'X',o.hL[2].toFixed(2),'U',o.hL[0].toFixed(2),'pt',[...o.hL.slice(4,7)].map(x=>x.toFixed(2)).join(' '),'ofs',[...o.hL.slice(7,10)].map(x=>x.toFixed(2)).join(' '),'q',['shLX','shLY','shLZ','elL'].map(k=>m.cur[k].toFixed(2)).join(' '));}
 m.dispose(); }
