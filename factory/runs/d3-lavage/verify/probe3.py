import os, sys, random, json, copy, math
R="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-lavage-run"
sys.path[:0]=[R, R+"/tests"]; os.chdir(R)
import kinds as K
from sentient.core import errors
from sentient.hollow import kindspec as KS, economy as ECO, devices as D
seed=int(sys.argv[1]) if len(sys.argv)>1 else 5
ctx=K.Ctx("lavage", seed); k=ctx.k
print("== G real-session arrival: newcomers put at now by put_record, device worked by the beat")
b=ctx.bed(mind=False,near=False); b.run(20); t0=b.now
hs=[]
for w in (5,5,30,5):
    b.H.s.clock.t+=w; hs.append(b.put("rested",out=True,hygiene=.3))
t=b.H.s.clock.t; b._beat(t-t0,"work")
print([w and (round(b.dev["proc"]["d"]-w["o"],1), w["out"] and round(w["out"]-t0,1)) for w in b.dev["proc"]["w"]], "joined at +5,+10,+40,+45; ends", [round(h.sm["taken"]["end_t"]-t0,1) for h in hs])
b.H.s.clock.t+=20; b._beat(20,"work"); print([h.sm["taken"].get("end_t") and round(h.sm["taken"]["end_t"]-t0,1) for h in hs], "now", b.now-t0)
print("== H junk saved proc")
for junk in ({"d":"x"},{"w":"x"},{"w":[1,2,3,4]},{"d":float("nan")},{"d":None,"t":"a"},{"owe":[1]},{"owe":{"zz":None}},{"owe":{"zz":["a","b"]}},{"w":[{"id":"w0"}]*4},{"held_t":"x"},{"hc":None}):
    errors.counts() ; e0=dict(errors.counts())
    b=ctx.bed(mind=False); h=b.put("rested"); b.run(3)
    p=b.dev["proc"]
    for kk,v in junk.items():
        if kk=="w" and isinstance(v,list) and isinstance(v[0],dict): v=[{"id":o} for o in b.dev["occ"]]
        p[kk]=v
    try: b.run(70)
    except Exception as ex: print("RAISED",junk,repr(ex)[:100]); continue
    e1=dict(errors.counts()); print(str(junk)[:60], "held", h.held, "new errors", {x:e1[x]-e0.get(x,0) for x in e1 if e1[x]!=e0.get(x,0)}, "d",b.dev["proc"].get("d"))
print("== I save round trip mid walk")
b=ctx.bed(mind=False); hs=b.fill("rested"); b.run(15)
s=json.loads(json.dumps(b.dev)); print("same", s==b.dev, "nan-free", "NaN" not in json.dumps(b.dev))
b.dev["st"]=s["st"]; b.dev["proc"]=s["proc"]; b.run(60); print(errors.counts())
print("== J rest of the machine: jam+vent+halt+broken; who starts it")
import itertools
for seq in itertools.permutations(["vent","halt","jam"],3):
    b=ctx.bed(mind=False); out=[]
    for v in seq: r=b.act(v); out.append((v,bool(r.ok),r.code))
    j=b.open_chores(); 
    for x in j: b.do(x)
    out.append((j,b.k.why(b.dev),b.open_chores())); print(seq,out)
print("== K the hive's unseen hand")
b=ctx.bed(mind=False,near=False); b.unit("wright"); b.k._halt(b.hive,b.dev); b.far(50*4,steps=40); print("halt 4 gh:", b.k.why(b.dev))
b=ctx.bed(mind=False,near=False); b.unit("keeper"); b.k._halt(b.hive,b.dev); b.far(50*4,steps=40); print("halt 4 gh, a keeper only:", b.k.why(b.dev))
print("== L vent then settle: is it counted as stopped (eats, power)?")
b=ctx.bed(mind=False); b.fill("rested"); b.act("vent"); u=b.used("torque"); b.run(30); print("vent torque used", b.used("torque")-u, "v", b.dev["st"]["v"], "tile on", b.tile().get("st",{}).get("on"), b.k.lamp(b.H,b.hive,b.dev), b.D.running(b.hive,b.dev) if hasattr(b.D,"running") else "")
print("== M hygiene over the cap"); b=ctx.bed(mind=False); h=b.put("rested",hygiene=0.99); b.run(45); print(h.body.hygiene)
