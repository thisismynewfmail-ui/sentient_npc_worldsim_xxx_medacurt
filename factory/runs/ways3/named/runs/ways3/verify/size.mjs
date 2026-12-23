import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {pathToFileURL} from 'node:url';
const WEB='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-ways3/web';const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'wv-'));
fs.mkdirSync(tmp+'/js/hollow',{recursive:true});fs.writeFileSync(tmp+'/package.json','{"type":"module"}');
for(const f of fs.readdirSync(WEB+'/js'))if(f.endsWith('.js'))fs.writeFileSync(tmp+'/js/'+f,fs.readFileSync(WEB+'/js/'+f,'utf8').replaceAll("from 'three'",`from '${pathToFileURL(WEB+'/lib/three.module.min.js').href}'`));
for(const f of fs.readdirSync(WEB+'/js/hollow'))if(f.endsWith('.js'))fs.writeFileSync(tmp+'/js/hollow/'+f,fs.readFileSync(WEB+'/js/hollow/'+f,'utf8').replaceAll("from 'three'",`from '${pathToFileURL(WEB+'/lib/three.module.min.js').href}'`));
const V=await import(pathToFileURL(tmp+'/js/hollow/vessels.js').href);
const R=V.rackGeo();for(const [n,g] of [['trolley',R.trolley],['rack',R.rack],['mid',V.rackMid()],['hatch',V.hatchGeo()],['wheel',V.wheelGeo()]]){g.computeBoundingBox();const b=g.boundingBox;console.log(n,'x',b.min.x.toFixed(3),b.max.x.toFixed(3),'y',b.min.y.toFixed(3),b.max.y.toFixed(3),'z',b.min.z.toFixed(3),b.max.z.toFixed(3))}
fs.rmSync(tmp,{recursive:true});
