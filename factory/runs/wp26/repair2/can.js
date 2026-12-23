for (const [caste,f] of [['drone',0.45],['wright',0.45]]) { const m = begin(caste); let prev=null; console.log('==',caste,f);
 const T={ style:'pour', fwd: f, up: 1, side: 0, prop:'canister', row: true };
 for (let i = 0; i < 260; i++) { m.update(1/30, i<175 ? { anim:'work', tend:{k:'x',j:'refill',at:[0,0,0]}, tendT:T, yaw:0, speed:0 } : IDLE, { worldPos: V() });
  if (toolIn(m)!=='canister') { prev=null; continue; } m.group.updateMatrixWorld(true);
  const qn=m.toolMesh.getWorldQuaternion(new THREE.Quaternion()), gq=m.j.gripR.getWorldQuaternion(new THREE.Quaternion());
  const t=prev?prev[0].angleTo(qn)*57.3:0, g=prev?prev[1].angleTo(gq)*57.3:0; prev=[qn,gq];
  if (t>15) console.log(i,'turn',t.toFixed(0),'grip',g.toFixed(0),'over',m._co.over.toFixed(2),'up',m._upright.toFixed(2),'tip',m._co.tip.toFixed(2),'on',m._co.on,'X',m._co.hR[2].toFixed(2),'U',m._co.hR[0].toFixed(2),'hands',m._hands,'q',m.cur.shRX.toFixed(2),m.cur.shRY.toFixed(2),m.cur.shRZ.toFixed(2),m.cur.elR.toFixed(2)); }
 m.dispose(); }
