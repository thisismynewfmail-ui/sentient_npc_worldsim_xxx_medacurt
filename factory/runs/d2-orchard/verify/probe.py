import sys,os,tempfile,subprocess
sys.path.insert(0,'/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/client')
import run as R
W=sys.argv[1]
with tempfile.TemporaryDirectory() as t:
    p=R.start(W,t,'orchard'); p.wait()
    s=open(t+'/check.mjs').read(); i=s.index('{\n  // ---------------------------------------------------------------- the contract')
    s=s[:i]+r'''
const g=makeGame(),D=new DeviceVisuals(g,null),cam=g.camera,p=place(g,8,8);
for(const c of g.world.chunks.values())D.onChunk(c);
const d=D.devAt(...p);look(cam,d.mid,[2.5,.8,3]);
d.st={...st0};steps(D,cam,900);
const v=d.vis,snap=()=>JSON.stringify({fruit:Array.from(v.fruit.instanceColor.array.slice(0,6)).map(x=>+x.toFixed(3)),lit:Array.from(v.light.instanceColor.array.slice(0,3)).map(x=>+x.toFixed(3)),uI:v.lit.uI,glowI:v.fruitDv.uGlowI,glowC:v.fruitDv.uGlowC,gulp:v.gulp.uBA,vein:v.web.uVeinC});
console.log('base        ',snap());
const cfg0=d.cfg;
d.cfg={...cfg0,fruit:'#3060ff',veins:1};D._looks(d);steps(D,cam,600);console.log('fruit,veins ',snap());
d.cfg={...cfg0,lk_hue:'#3060ff'};D._looks(d);steps(D,cam,600);console.log('lk_hue      ',snap());
d.cfg=cfg0;D._looks(d);d.st={...st0,on:false};const f0=v.fell;steps(D,cam,1200);console.log('on:false 20s',snap(),'drops fell',v.fell-f0);
d.st={...st0,tx:63};steps(D,cam,1200);console.log('tx 63       ',snap());
d.st={...st0,fr:0};steps(D,cam,1200);console.log('fr 0        ',snap());
// valves shut at once: where do the drops stop
d.st={...st0};steps(D,cam,1200);const seen=[];
for(let r=0;r<6;r++){d.st={...st0};steps(D,cam,200+r*37);d.st={...st0,dr:[0,0,0,0,0,0]};steps(D,cam,900);seen.push(Array.from(v.ph).map(x=>+x.toFixed(2)));}
console.log('phases of drops standing still 15 s after the valves shut (>0.7 = in mid-air)',JSON.stringify(seen));
// a swallow on a pour?
d.st={...st0,fr:.2};steps(D,cam,1200);const a=v.s.gulp;d.st={...st0,fr:.6};steps(D,cam,1);console.log('gulp phase before/after a pour',a,v.s.gulp);
console.log('light in distance: near group vis');
'''
    open(t+'/check.mjs','w').write(s)
    r=subprocess.run([R.NODE,t+'/check.mjs','file://'+t,'orchard'],capture_output=True,text=True);print(r.stdout,r.stderr[-1500:])
