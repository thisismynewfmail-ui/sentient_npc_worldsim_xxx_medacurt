// triangles of each generator call, by the kind's own source line
import fs from 'node:fs';import path from 'node:path';import os from 'node:os';import {execSync} from 'node:child_process';
const T=process.argv[2];const d=fs.mkdtempSync(path.join(os.tmpdir(),'cnt'));fs.cpSync(T+'/web/js',d+'/js',{recursive:true});
fs.mkdirSync(d+'/node_modules/three',{recursive:true});fs.writeFileSync(d+'/node_modules/three/package.json','{"name":"three","type":"module","main":"i.js"}');fs.copyFileSync(T+'/web/lib/three.module.min.js',d+'/node_modules/three/i.js');fs.writeFileSync(d+'/package.json','{"type":"module"}');
let s=fs.readFileSync(d+'/js/hollow/kind_galvanic.js','utf8');
s=s.replace(/^export default KIND;/m,'export default KIND; export const __c=CNT;');
s=s.replace(/^import \{ TAU \}/m,`import { TAU }`);
const names=['sweep','latheX','rootFlare','boneKnot','tendonWrap','webbing','ribBand','vertebralArch','seatGeo','discs'];
let body=s.split('\n').map((l,i)=>{ if(l.startsWith('import')||l.startsWith('function')||l.startsWith('//'))return l; for(const n of names) l=l.replace(new RegExp('(?<![\\w.])'+n+'\\(','g'),`C_('${n}',${i+1},${n})(`); return l;}).join('\n');
const k=body.indexOf('// ---- the plan');
body=body.slice(0,k)+"const CNT={};const tri=(g)=>g&&g.isBufferGeometry?(g.index?g.index.count:g.attributes.position.count)/3:g?Object.values(g).reduce((a,x)=>a+tri(x),0):0;const C_=(n,l,f)=>(...a)=>{const r=f(...a);const k2=l+' '+n;(CNT[k2]=CNT[k2]||[0,0]);CNT[k2][0]++;CNT[k2][1]+=typeof r==='object'?tri(r):0;return r;};\n"+body.slice(k);
fs.writeFileSync(d+'/js/hollow/kind_galvanic.js',body);
const m=await import(d+'/js/hollow/kind_galvanic.js');
for(const q of [1,.45]){for(const k in m.__c)delete m.__c[k];m.default.parts(q,'');console.log('q',q);const e=Object.entries(m.__c).sort((a,b)=>b[1][1]-a[1][1]);console.log(e.slice(0,26).map(([a,b])=>a+': '+b[0]+'x = '+Math.round(b[1])).join('\n'));}
fs.rmSync(d,{recursive:true});
