for (const clk of [0.1,0.7,0.35,0.9,5.5]) { const m=new P.HumanModel(alienApp('drone')); m.t=clk; for(let i=0;i<6;i++) m.update(1/30,IDLE,{worldPos:V()}); const pt=PTS.low,l=V(),r=V();
 const T={style:'low',fwd:pt[0],up:pt[1],side:pt[2],prop:null,row:true}; console.log('clk',clk,pt.join(' ')); let n=0;
 for (let i=0;i<160;i++){ m.update(1/30,i<110?{anim:'work',tend:{k:'x',j:null,at:[0,0,0]},tendT:T,yaw:0,speed:0}:IDLE,{worldPos:V()}); const o=m._co; m.group.updateMatrixWorld(true); handL(m,l); tipR(m,r); const p=Math.max(-l.z,-r.z)-pt[0];
 if (p>0.08&&n++<6) console.log(i,'past',p.toFixed(3),'L',(-l.z).toFixed(2),l.y.toFixed(2),l.x.toFixed(2),'R',(-r.z).toFixed(2),r.y.toFixed(2),r.x.toFixed(2),'X',o.hR[2].toFixed(2),o.hL[2].toFixed(2),'U',o.hR[0].toFixed(2),o.hL[0].toFixed(2),'tg',[...o.tg].map(x=>x.toFixed(2)).join(' '),'hip',m.cur.hipLX.toFixed(2),'lean',m.cur.lean.toFixed(2),'q',['shLX','shLY','shLZ','elL'].map(k=>m.cur[k].toFixed(2)).join(' '));}
 m.dispose(); }
