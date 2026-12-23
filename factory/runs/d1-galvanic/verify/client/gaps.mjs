import * as THREE from 'three';
const K=(await import(process.argv[2]+'/js/hollow/kind_galvanic.js')).default;
const b=K.parts(1,'').base;
const tris={};
for(const m in b){tris[m]=[];for(const g0 of b[m]){const g=g0.index?g0.toNonIndexed():g0;const p=g.attributes.position;const L=[];for(let i=0;i<p.count;i+=3)L.push(new THREE.Triangle(new THREE.Vector3().fromBufferAttribute(p,i),new THREE.Vector3().fromBufferAttribute(p,i+1),new THREE.Vector3().fromBufferAttribute(p,i+2)));tris[m].push(L);}}
function near(P,skipR){const v=new THREE.Vector3(...P),q=new THREE.Vector3();const r=[];for(const m in tris)tris[m].forEach((L,i)=>{let d=9;for(const t of L){if(t.getArea()<1e-9)continue;t.closestPointToPoint(v,q);d=Math.min(d,q.distanceTo(v));}r.push([+d.toFixed(3),m,i,L.length]);});r.sort((a,b)=>a[0]-b[0]);return r.slice(0,5);}
const show=(n,P)=>console.log(n,P,JSON.stringify(near(P)));
show('arm start (r .034), seat 1 right',[-5+.64,.45,.36]);
show('arm start, seat 1 left',[-5-.64,.45,.36]);
show('cord start (r .052)',[-8.45,1.75,.5]);
show('cushion middle',[-5+.33,.64+.285,-.16-.12]);
show('last disc / flare, axis rim',[10+.44,.3,0]);
show('spine end',[10.2,2.86,0]);
show('claw butt',[10+.25+.05*Math.cos(.5),3.05,.1*Math.sin(.5)]);
show('rail start',[-7.6,2.5,.72]);
let n=0;for(const m in tris)for(const L of tris[m])n+=L.length;console.log('tris',n);
