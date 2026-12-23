// every reaching style x caste x a grid of named points x frame rates, from standing, every frame there and back
const RES={}; const bad=[]; let n=0, watched=0; const ST=C.REACH_STYLES;
const FPS=[30,60,12]; let seed=+process.env.SEED||5; const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const castes=IN.castes; const units={}; for (const c of castes) units[c]=new P.HumanModel(alienApp(c));
const a=V(),b=V();
for (let q=0;q<(+process.env.N||2500);q++){ const caste=castes[Math.floor(rnd()*castes.length)], style=ST[Math.floor(rnd()*ST.length)], fps=FPS[Math.floor(rnd()*3)], m=units[caste];
 const f=0.35+rnd()*0.8, sd=(rnd()-0.5)*0.9, u=style==='low'?0.05+rnd()*0.4:style==='reach_up'?1.3+rnd()*1.1:0.6+rnd()*1.0, prop=style==='reach_up'?[null,'hook','wand'][Math.floor(rnd()*3)]:null;
 m.t=rnd()*10; C.choreDrop(m._co); m._hands=0; m.setTool(null); m.setHeld(null); m.cur={}; for(let i=0;i<3;i++) m.update(1/30,IDLE,{worldPos:V()});
 const L=Math.hypot(f,sd), T={style,prop,row:true,fwd:f,up:u,side:sd}; let past=-9,at=0,which='',stl=null,reach=9,lateR=0,maxj=0,on=-1; const work=Math.round(fps*2.4);
 let pq=null;
 for(let i=0;i<work+Math.round(1.4*fps);i++){ m.update(1/fps,i<work?{anim:'work',tend:{k:'x',j:'zz',at:[0,0,0]},tendT:T,yaw:0,speed:0}:IDLE,{worldPos:V()}); if(i===0) stl=m.chore.style; if(stl==='watch') break; m.group.updateMatrixWorld(true); tipR(m,a); handL(m,b);
  for (const [w,x] of [['R',a],['L',b]]) { const p=(x.x*sd-x.z*f)/L-L; if(p>past){past=p;at=i/fps;which=w+(m._co.hR[2]).toFixed(1);} }
  if(m.chore&&m.chore.on){ if(on<0) on=i/fps; if(i/fps>on+0.4) lateR=Math.max(lateR,m.chore.reach); } }
 if(stl==='watch'){watched++;continue;} n++;
 const K=style+(prop?':'+prop:''); const r=RES[K]||(RES[K]=[0,0,0,0,-9]); r[0]++; r[4]=Math.max(r[4],past); if(past>0.1) {r[1]++; } if(lateR>0.35) r[2]++; if(on<0) r[3]++;
 if(past>0.1||on<0) bad.push([past.toFixed(2),K,caste,fps,'f',f.toFixed(2),'u',u.toFixed(2),'s',sd.toFixed(2),'t',at.toFixed(2),which,'reach',lateR.toFixed(2),'on',on.toFixed(2)].join(' ')); }
console.log('worked',n,'watched',watched,'[n, past>.1, reach>.35, never on, worst past]'); for (const k in RES) console.log(k,RES[k].map(x=>+x.toFixed(3)).join(' ')); bad.sort((x,y)=>parseFloat(y)-parseFloat(x)); console.log(bad.length); bad.slice(0,25).forEach(x=>console.log(x));
