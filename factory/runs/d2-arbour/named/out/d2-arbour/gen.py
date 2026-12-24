import sys; sys.path.insert(0,'.'); sys.path.insert(0,'tests')
import kinds as KT
c=KT.Ctx("arbour")
r=c.node("""
import * as B from './js/hollow/biomech.js';
const n=g=>(g.index?g.index.count:g.attributes.position.count)/3, o={};
for(const [seg,nv,h] of [[9,4,.13],[6,3,.13],[6,2,.13],[5,2,.13]]) for(const roots of [2,3]) o['flare'+seg+nv+roots]=n(B.rootFlare([0,0,0],[0,1,0],.04,{q:.7,seed:1,h,roots,seg,nv}));
for(const q of [.2,.35,.5]) for(const k of [0,1]) {o['long'+q+k]=n(B.longBone([0,0,0],[0,.5,0],{q,r:.03,ends:1.55,knobs:k})); o['knot'+q]=n(B.boneKnot([0,0,0],.03,{q}));}
for(const s of [[6,5],[5,5]]) o['tend'+s]=n(B.tendonWrap([[0,0,0],[0,1,0],[0,2,0]],.1,.3,.04,{q:.5,turns:1.2,radial:3,segs:s[0]}));
for(const v of [{},{lam:false},{q:.3},{trans:0}]) o['vert'+JSON.stringify(v)]=n(B.vertebralArch([[0,0,0],[0,1,0],[0,2,0],[0,3,0]],{q:.5,pitch:.4,...v,vert:{r:.09,h:.17,proc:.15,trans:.09,artic:false,...v}}));
console.log(JSON.stringify(o));""")
for k,v in r.items(): print(k,v)
