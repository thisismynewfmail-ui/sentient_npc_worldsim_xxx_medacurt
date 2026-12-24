import fs from 'node:fs';import path from 'node:path';import os from 'node:os';
const T=process.argv[2];const d=fs.mkdtempSync(path.join(os.tmpdir(),'cnt'));fs.cpSync(T+'/web/js',d+'/js',{recursive:true});
fs.mkdirSync(d+'/node_modules/three',{recursive:true});fs.writeFileSync(d+'/node_modules/three/package.json','{"name":"three","type":"module","main":"i.js"}');fs.copyFileSync(T+'/web/lib/three.module.min.js',d+'/node_modules/three/i.js');fs.writeFileSync(d+'/package.json','{"type":"module"}');
const K=(await import(d+'/js/hollow/kind_galvanic.js')).default;for(const q of [1,.45]){const P=K.parts(q,'').base;let s=0;for(const k in P){const n=P[k].reduce((a,g)=>a+(g.index?g.index.count:g.attributes.position.count)/3,0);s+=n;console.log(q,k,n);}console.log('total',s);}
fs.rmSync(d,{recursive:true});
