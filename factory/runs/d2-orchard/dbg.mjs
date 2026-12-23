import { conduit, sweep, rootFlare, spineColumn, frameAt, mergeX, longBone, ribBand, boneKnot, FLAT } from './hollow/biomech.mjs';
import K from './hollow/kind_orchard.mjs';
const tri=(g)=>g?(g.index?g.index.count:g.attributes.position.count)/3:0;
const p=K.parts(1).base; for(const m in p){const h={};for(const g of p[m]){const t=tri(g);h[t]=(h[t]||0)+1}console.log(m,JSON.stringify(h))}
const pf=K.parts(.45).base; for(const m in pf){const h={};for(const g of pf[m]){const t=tri(g);h[t]=(h[t]||0)+1}console.log('far',m,JSON.stringify(h))}
const D={S:{g:{},m:{mv(){return{}}}},_nearGroup(){return{add(){}}},_memb(v,d){return d},_mesh(){return{}},_farGeo(){},_inst(){return{}},_points(n){return{geometry:{attributes:{size:{array:[],}}}}},_flex(){return{}}};
try{K.build(D,{u:{},seed:3},{grp:{},att:{}})}catch(e){console.log(e.message)}
for(const k in D.S.g){const g=D.S.g[k];g.computeBoundingBox();console.log(k,tri(g),JSON.stringify(g.boundingBox))}
