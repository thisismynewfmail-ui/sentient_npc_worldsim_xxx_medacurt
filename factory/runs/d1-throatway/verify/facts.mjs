// where the clue's quad is against the dark strip, and the palms against the hull
import { register } from 'node:module';
const W=process.argv[2];
register('data:text/javascript,'+encodeURIComponent(`export function resolve(s,c,n){return s==='three'?{url:'file://${W}/web/lib/three.module.min.js',shortCircuit:true}:n(s,c)}`));
const B=await import('file://'+W+'/web/js/hollow/biomech.js');
const AX=.219+.85, WY=AX+.965*1.16+.17, WZ=.3;
const g=B.sweep([[-0.33, WY, WZ + 0.055], [0, WY + 0.02, WZ + 0.045], [0.33, WY, WZ + 0.055]], 0.1, { radial: 8, nseg: 8, cap: true, q: 1, profile: (u) => [0.34 * Math.cos(u), Math.sin(u)], up: [0, 1, 0] });
g.computeBoundingBox(); const b=g.boundingBox; console.log('strip: height',(b.max.y-b.min.y).toFixed(3),'depth',(b.max.z-b.min.z).toFixed(3),'front z',b.min.z.toFixed(3),'; sign z',(WZ-.012).toFixed(3),'height .15');
const y=.42+.56-.219-.85, r=Math.sqrt(.85**2-y*y); console.log('palm x 0.44, hull wall there x', r.toFixed(2)); 
const a=.98; console.log('hatch lip when open edge x',(.87*Math.cos(a)).toFixed(2),'y over the seat',(AX+.87*Math.sin(a)-.42).toFixed(2),'; hand EDGE x .47 y .50 ..34');
