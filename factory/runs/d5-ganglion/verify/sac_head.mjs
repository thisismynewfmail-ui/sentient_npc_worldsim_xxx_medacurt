// how low the sac's drawn skin hangs over her head, against the top of her head at three heights
import fs from 'node:fs';
const src=fs.readFileSync(process.argv[2]+'/web/js/hollow/kind_ganglion.js','utf8');
const KC=[0,2.38,0.13],KR=[0.9,0.6,0.66];
const LOBES=eval(src.match(/const LOBES = (\[[\s\S]*?\]\]);/)[1]);
function skin(pol,az){let m=1;for(const L of LOBES){const cd=Math.cos(pol)*Math.cos(L[0])+Math.sin(pol)*Math.sin(L[0])*Math.cos(az-L[1]);m+=L[2]*Math.exp(-((Math.acos(Math.max(-1,Math.min(1,cd)))/L[3])**2));}
 return[KC[0]+KR[0]*Math.sin(pol)*Math.cos(az)*m,KC[1]+KR[1]*Math.cos(pol)*m,KC[2]+KR[2]*Math.sin(pol)*Math.sin(az)*m];}
for(const [h,x,z0,z1,top] of [[1.5,.2,-.45,.05,1.14],[1.67,.24,-.5,.05,1.27],[1.92,.28,-.57,.06,1.45]]){let lo=9,at;for(let p=1.6;p<3.14;p+=.01)for(let a=-3.14;a<3.14;a+=.02){const q=skin(p,a);if(Math.abs(q[0])<x&&q[2]>z0-.13+.1&&q[2]<z1-.13+.1&&q[1]<lo){lo=q[1];at=q;}}
 console.log(h,'head+hair top y',(0.64+top).toFixed(2),'lowest skin over her head',lo.toFixed(3),at.map(v=>+v.toFixed(2)),'overlap',(0.64+top-lo).toFixed(3));}
{const v=(p,a,k)=>{const q=skin(p,a);return q.map((c,i)=>(KC[i]+(c-KC[i])*k).toFixed(2));};console.log('JOINT',v(2.0,-0.6,1.12),'ROD_AT',v(1.78,-1.16,1.1));}
