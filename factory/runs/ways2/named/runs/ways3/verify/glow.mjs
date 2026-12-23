// steps of light given by the drawn racks (light mesh k) and of the frame when loads change in sight via setLoad
import fs from 'node:fs';
const J='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-ways3/tests/hollow_ways_client.mjs';
let s=fs.readFileSync(J,'utf8');const cut=s.indexOf('for (const k of Object.keys(T))');
const V=`
{ const S=hive(); look(S,onRing(0.1,28,Y2+2),onRing(0.5,28,Y2+4)); say(S,0.9,'run',{v0:0.9,q:20}); step(S,120);
 // nearest drawn rack 6..12 m
 let j=-1; for(let i=0;i<S.W._rn;i++) if(S.W._rd[i]>6&&S.W._rd[i]<12) {j=i;break;}
 const A=S.W._flat[j],k=S.W._rk[j]; const sum=()=>{let m=0;for(let q=0;q<S.W.light.n;q++)m+=S.W.light.A[q*4+3];return m};
 S.W.setLoad('h',A.id,k,null,0); step(S,1); const a=sum(); step(S,1); const a2=sum(); S.W.setLoad('h',A.id,k,'lumen',12); step(S,1); const b=sum();
 console.log('setLoad lumen in sight: summed glow',a.toFixed(3),'->',a2.toFixed(3),'(no change) ->',b.toFixed(3),'in one frame; step',(b-a2).toFixed(3));
}
{ // whole-frame light steps of individual racks as they are seen, keyed by position
 const S=hive(); look(S,onRing(0.1,28,Y2+2),onRing(0.5,28,Y2+4)); say(S,0.9,'run',{v0:0.9,q:20}); step(S,120);
 const A0=S.W.way('h','out'); let maxb=0; 
 // a camera that stands; mesh colour of vLL etc
 const seen=()=>{const m=new Map();for(let q=0;q<S.W._rn;q++)m.set(S.W._flat[q].id+':'+S.W._rk[q],S.W._rd[q]);return m};
 let p=seen(),pop=0,far=0;for(let i=0;i<1200;i++){step(S);const n=seen();for(const [k,d] of n)if(!p.has(k)){pop++;if(d<40)far++}p=n}console.log('racks appearing in 20 s',pop,'nearer than 40 m',far);
}
{ // a wall: rack visible bins toggling: time from out of a wall to shown
 const S=hive();say(S,0.9,'run',{v0:0.9});look(S,onRing(0.1,28,Y2+2),onRing(0.5,28,Y2+4));step(S,90);console.log('budget low/normal',S.W.budget());S.W.low=true;step(S,90);console.log(S.W.budget());}
{ // reversed or resync error close to 1.5 pitch: eased, speed?
 const S=hive();say(S,0.9,'run',{v0:0.9});look(S,onRing(0.1,28,Y2+2),onRing(0.5,28,Y2+4));step(S,90);const A=S.W.way('h','out');const s0=A.z[6];say(S,0.9,'run',{S:s0-2.5,v0:0.9});let last=A.z[6],back=0,mn=0;for(let i=0;i<200;i++){step(S);const v=A.z[6]-last;last=A.z[6];if(v<0)back++;mn=Math.min(mn,v)}console.log('resync 2.5 m behind: frames running backwards',back,'worst',(mn*60).toFixed(2),'m/s');}
{ const S=hive();say(S,0,'halt',{v0:0});look(S,onRing(0.1,28,Y2+2),onRing(0.5,28,Y2+4));step(S,90);const A=S.W.way('h','out');const s0=A.z[6];say(S,0,'halt',{v0:0,S:s0-0.5});let last=A.z[6],back=0;for(let i=0;i<200;i++){step(S);const v=A.z[6]-last;last=A.z[6];if(v<-1e-6)back++}console.log('halted, 0.5 m correction: frames backwards',back);}
process.exit(0);`;
s=s.slice(0,cut)+V; s=s.replace("path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')","'/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-ways3'");
const f='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways3/verify/_glow_run.mjs';fs.writeFileSync(f,s);await import(f);
