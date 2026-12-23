from h import *
def drive(b,h,hrs,t=1.0):
    for x in hrs:
        h.body.hr=x; h.body.consciousness=1.0; b.k.tick(b.H,b.hive,b.dev,0,h.n,h.ah,t,b.now)
print("== the latch from other sides")
for name,pre,post,dt in (("race only after the clamp",[80]*3,[135]*3+[125]*70,1),("clamp in the middle of the wait",[135]*20,[125]*45,1),
   ("clamp when at 125 held",[135]*3+[125]*10,[125]*55,1),("under 122 resets",[135]*3+[125]*10,[121]+[125]*100,1),("4 s steps",[135]*2,[125]*16,4),("200x: 10 s steps",[135],[125]*7,10)):
  for v in (None,"clamp"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
    drive(b,h,pre,dt)
    if v: assert b.act("clamp",0).ok
    drive(b,h,post,dt); r=rec(b); print(name,v,"stop",r["stop"],"bowl %.0f"%r["bowl"],"hr_s",r["hr_s"],"wait",r["wait"],"loss %.3f"%loss(h,b))
print("== clamped + racing, device saved and loaded in between")
for v in (None,"clamp"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); drive(b,h,[135]*5)
    if v: b.act("clamp",0)
    drive(b,h,[126]*20); b.dev["proc"]=json.loads(json.dumps(b.dev["proc"])); drive(b,h,[126]*60); r=rec(b); print(v,r["stop"],r["bowl"])
print("== tense shares: ml, gauge, st.sp, proc.sp; governor .5; short power")
for gov in (1.0,0.5):
  for t in (0.0,0.33,0.66,1.0):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(20)
    if gov<1: b.act("dial",None,["gov",gov])
    b.run(40); m0=rec(b)["ml"]; 
    for i in range(50):
        h.ah["tense"]=t; h.body.hr=80; b.k.tick(b.H,b.hive,b.dev,0,h.n,h.ah,1.0,b.now+i+1)
    v=b.k.vals(b.H,b.hive,b.dev,0,h.n,None); print(gov,t,"ml %.1f"%(rec(b)["ml"]-m0),"gauge",v["ml_h"],"sp",b.dev["st"]["sp"],v["wait"],v["proj"],"exp",b.k.exposure(b.H,b.hive,b.dev,0,h.n,None))
print("== real mind: does she ever fight, and does sp follow")
import collections
for sd in (2,3):
    c=ctx(sd); b=c.bed(); h=b.put("rested"); L=[]; b.run(240,until=lambda _:L.append((h.ah.get('m'),round(b.k.tense(h.ah),2),b.dev['st']['sp'])) and False if h.held else None)
    d=collections.defaultdict(list); [d[m].append((t,s)) for m,t,s in L]; print(sd,{k:(len(x),round(sum(a for a,_ in x)/len(x),2),round(sum(s for _,s in x)/len(x),2)) for k,x in d.items()})
