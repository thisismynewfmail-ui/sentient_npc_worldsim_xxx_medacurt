import { CFG, THREE, D, dev, game, sit, run, K, M } from './_device.mjs';
sit(0,1.67,'slim');run('endure',0,0,60);const v=dev.vis,R=[];
const pts=[];const parts=K.parts(1).base;const T=new THREE.Triangle(),a=new THREE.Vector3(),b=new THREE.Vector3(),c=new THREE.Vector3(),q=new THREE.Vector3(),tris=[];
for(const m of ['chitin','bone'])parts[m].forEach((g,gi)=>{const P=g.attributes.position,I=g.index;const n=I?I.count:P.count;for(let i=0;i<n;i+=3){const t=[0,1,2].map(k=>new THREE.Vector3().fromBufferAttribute(P,I?I.getX(i+k):i+k));tris.push([new THREE.Triangle(...t),m+gi]);}});
const near=(p,skip)=>{let bd=[9,''];for(const [t,n] of tris){if(skip&&skip(n))continue;t.closestPointToPoint(p,q);const d=q.distanceTo(p);if(d<bd[0])bd=[d,n];}return bd;};
const lg=D.S.g.thornLimbs,LP=lg.attributes.position,K0=lg.attributes.aK;
function pieceGap(k){let mn=[9,''];const e=v.limbDv.uBones[k];for(let i=0;i<LP.count;i++){if(Math.round(K0.getX(i))!==k)continue;a.fromBufferAttribute(LP,i).applyMatrix4(e);const d=near(a);if(d[0]<mn[0])mn=d;}return [+(mn[0]*100).toFixed(1),mn[1]];}
for(const g of [1,0]){dev.st.gall=g;run('endure',0,0,200);R.push(['gall',g,'gap cm of each gall to the nearest machine surface',[7,8,9].map(pieceGap)]);}
R.push(['wheel gap',pieceGap(6)],['pin gap unbound',pieceGap(10)]);dev.st.bind=1;run('endure',0,0,120);R.push(['pin gap bound',pieceGap(10)]);
// the back pad: which chitin part is it; how near does any OTHER part come to it
for(const [i,g] of parts.chitin.entries()){g.computeBoundingBox();const B=g.boundingBox;const s=B.getSize(new THREE.Vector3()),m=B.getCenter(new THREE.Vector3());
 if(Math.abs(m.x)<0.05&&s.x<0.6&&s.x>0.2&&m.y<1.4&&m.y>0.5&&m.z<0.7){let mn=[9,''];const P=g.attributes.position;for(let j=0;j<P.count;j++){a.fromBufferAttribute(P,j);const d=near(a,(n)=>n==='chitin'+i);if(d[0]<mn[0])mn=d;}R.push(['pad part',i,'size',s.toArray().map(x=>+x.toFixed(2)),'centre',m.toArray().map(x=>+x.toFixed(2)),'nearest other part cm',+(mn[0]*100).toFixed(1),mn[1]]);}}
console.log(JSON.stringify(R));
