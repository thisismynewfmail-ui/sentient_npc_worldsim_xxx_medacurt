import fs from 'node:fs';
import * as M from '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-ways3/web/js/hollow/ways_math.js';
const J=JSON.parse(fs.readFileSync(new URL('./ways_vectors.json',import.meta.url)));
for(const w of J.paths){const F=M.fillet(w.pts,w.loop);let d=0;for(const a of w.at){const q=M.at(F,a[0]);d=Math.max(d,Math.hypot(q[0]-a[1],q[1]-a[2],q[2]-a[3]))}console.log(w.name,JSON.stringify(w.pts).slice(0,160),'len',F.len,w.len,'dlen',Math.abs(F.len-w.len),'max point err m',d)}
let b=0;for(const m of J.mix32)if(M.mix32(m[0],m[1])!==m[2])b++;console.log('mix32 wrong',b,'of',J.mix32.length);
let g=0,e=0,r=0,n=0;for(const s of J.slot){const [i,k,q,N,gap,emp,res,u,nn]=s;const x=M.slot(i,k,J.slot_mix,Object.fromEntries(J.slot_mix.map(a=>[a[0],q/20])));if(x.gap!==gap)g++;if(x.empty!==emp)e++;if(!gap&&!emp&&x.res!==res)r++;if(Math.floor(N*x.f+.5)!==nn)n++}
console.log('slots wrong: gap',g,'empties',e,'res',r,'n',n,'of',J.slot.length);
for(const s of J.speed)console.log(M.speed(s[1],s[2],s[4],s[3])-s[5],M.metres(s[0],s[1],s[2],s[4],s[3])-s[6]);
