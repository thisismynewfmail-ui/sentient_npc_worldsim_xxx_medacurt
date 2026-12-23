// where the 26 puffs are at the first instant of a breath (kind_censer.js frame, step 7): the formula evaluated at several clock times
const TAU=Math.PI*2,PUFFS=26,SLITS=6,LIFE=40; let s=77; const r=()=>{s=(s*16807)%2147483647;return s/2147483647};
const E=[];for(let i=0;i<PUFFS;i++)E.push([(i%SLITS)/SLITS*TAU+(r()-.5)*.7,2.6+3.6*r(),r(),2.6+1.6*r()]);
for(const t of [100,113.3,777]){let near=0,far=0,mx=0;for(let i=0;i<PUFFS;i++){const e=E[i],p=((t/LIFE+i/PUFFS+e[2]*.05)%1+1)%1,out=1-(1-p)*(1-p),R=.45+e[1]*out;if(R<1.2)near++;if(R>2.5)far++;mx=Math.max(mx,R);}
console.log('breath begins at t',t,': within 1.2 m of the axis',near,'beyond 2.5 m',far,'farthest',mx.toFixed(1));}
