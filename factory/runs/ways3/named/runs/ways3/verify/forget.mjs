import fs from 'node:fs';
const R='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-ways3';
let s=fs.readFileSync(R+'/tests/hollow_ways_client.mjs','utf8');
s=s.slice(0,s.indexOf('for (const k of Object.keys(T))')).replace("path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')","'"+R+"'")+`
{const S=hive();say(S,0.9,'run',{v0:0.9});look(S,onRing(0.1,28,Y2+2),onRing(0.5,28,Y2+4));step(S,90);console.log('before',S.W._rn,S.W.nets.size);S.hub.decks.forget('h');step(S,200);console.log('after the plan is forgotten: racks drawn',S.W._rn,'nets',S.W.nets.size);}
{ // the binding ring (v1.1): one loop out 28.55, back 27.45, return wheels r .55 at feet+5.5
 const y=Y2+5.5,r1=28.55,r2=27.45,pts=[],g=0.09;const N=24;for(let i=0;i<=N;i++){const a=g+(2*Math.PI-2*g)*i/N;pts.push([MX+r1*Math.cos(a),y,MZ+r1*Math.sin(a),i===0||i===N?0.55:20]);}for(let i=N;i>=0;i--){const a=g+(2*Math.PI-2*g)*i/N;pts.push([MX+r2*Math.cos(a),y,MZ+r2*Math.sin(a),i===0||i===N?0.55:20]);}
 const w={id:'ring',m:'rack',deck:2,decks:[2],loop:true,pts,pitch:2,rock:[],mix:MIX,st:[],k:.9,wheels:[[MX+28,y,MZ+2,0.55]]};
 const S=hive([w]);say(S,0.9,'run',{v0:0.9});look(S,onRing(0.4,28,Y2+2),onRing(0.05,28,Y2+5));step(S,120);console.log('one long loop: slots',S.W.way('h','ring').slots,'drawn',S.W._rn,'wheel meshes drawn',S.W.wheel.n,'errors',S.W.errors);}
process.exit(0)`;
const f='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways3/verify/_forget_run.mjs';fs.writeFileSync(f,s);await import(f);
