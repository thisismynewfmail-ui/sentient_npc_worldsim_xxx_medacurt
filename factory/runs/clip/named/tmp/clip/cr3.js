out.r=[]; dev.occ=['w0']; const m=sit(0,1.67,'long skirt').model; run('drift',0,0,['fear',.8],120,()=>game.scene.updateMatrixWorld(true));
const L=dev.vis.low; for(let i=0;i<L.n;i++) out.r.push([L.nodes[L.of[i]].parent.name,L.nodes[L.of[i]].parent.parent.name,[...L.box.slice(i*6,i*6+6)].map(v=>+v.toFixed(1)),[...L.B.slice(i*5,i*5+5)].map(v=>+v.toFixed(2))]);
out.b=boxesOf(m).filter(b=>/tail/.test(b.o.parent.name)).map(b=>{const p=b.o.geometry.attributes.position; return [b.o.parent.name,b.b,b.o.geometry.userData.boxes.length,p.count,b.o.parent.position.toArray()];});
const q=dev.vis.bed.G; out.g=[]; for(const [x,z] of [[-.8,-.32],[-.75,-.29],[-.7,-.2],[-.65,-.15]]) out.g.push([x,z,q.y[Math.round((x-q.x0)/q.h)*q.nz+Math.round((z-q.z0)/q.h)],dev.vis.bed.topAt(x,z)]);
