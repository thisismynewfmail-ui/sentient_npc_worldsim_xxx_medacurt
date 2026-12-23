import os, sys, random, json, copy, math
R="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-lavage-run"
sys.path[:0]=[R, R+"/tests"]; os.chdir(R)
import kinds as K
from sentient.core import errors
ctx=K.Ctx("lavage", int(sys.argv[1]) if len(sys.argv)>1 else 5)
k=ctx.k
def st(b): 
    return [ (round(k.along(b.dev,i),2), round((b.dev["proc"]["w"][i] or {}).get("q",0),3), (b.dev["proc"]["w"][i] or {}).get("out")) for i in range(4)]
print("== A far joins at different times inside one unworked beat")
for how in ("onebeat","stepped"):
    b=ctx.bed(mind=False, near=False); t0=b.now
    hs=[]
    for i in range(3):
        hs.append(b.put("rested", out=True))
        if how=="stepped": b.far(12,steps=12)
        else: b.H.s.clock.t += 12
    if how=="onebeat": b.far(0.001)
    print(how, "t+%.0f"%(b.now-t0), st(b), "end", [round(h.sm["taken"]["end_t"]-t0,1) for h in hs], [w and round(w["o"],2) for w in b.dev["proc"]["w"]])
    b.far(100, steps=1)
    print("   after 100", [(None if s[2] is None else round(s[2]-t0,1)) for s in st(b)])
print("== B who reaches the end inside her clock: one stopper; on foot; dial down; short")
def pass_(var, n, stop=0, torque=None, dial=None, secs=150, out=False):
    b=ctx.bed(var=var, mind=False, near=not out)
    if torque is not None: b.free("torque"); b.line("torque", torque)
    hs=[b.put("rested", hygiene=0.3, out=out) for _ in range(n)]
    ids=[h.nid for h in hs]; t0=b.now
    if stop: hs[0].pin(stop=1.0)
    if dial is not None:
        r=b.act("dial", arg=["floor",dial]); 
        if not r.ok: print("dial", r)
    ends=[(h.ah or {}).get("end_t") for h in hs] if not out else [h.sm["taken"]["end_t"] for h in hs]
    res={}
    while b.now-t0<secs:
        b.run(1.0)
        for i,h in enumerate(hs):
            if i not in res and h.ah and b.now>=ends[i]:
                res[i]=(round(ends[i]-t0,1), bool(h.ah.get("done")), round(k.along(b.dev,h.slot),1), round(h.body.hygiene,2))
    return res
for var in ("long","short"):
    print(var,"plain",pass_(var,4)); print(var,"one stopper",pass_(var,4,stop=1)); print(var,"foot",pass_(var,4,torque=0.1)); print(var,"dial .2",pass_(var,4,dial=0.2)); print(var,"alone stopper", pass_(var,1,stop=1)); print(var,"alone foot",pass_(var,1,torque=0.1))
print("== C owed for ever / lost")
for days in (2,4):
    b=ctx.bed(mind=False, near=False)
    o=b.put("rested", out=True, hygiene=0.3)
    b.far(60); b.D.release_record(o.nid,"bound")
    b.far(1200*days, steps=60)
    b.come(o); h0=o.n.body.hygiene; b.run(5)
    print("far %d game days, then seen: hygiene %.2f -> %.2f"%(days,h0,o.n.body.hygiene), "owe", b.dev["proc"].get("owe"))
b=ctx.bed(mind=False, near=False)
o=b.put("rested", out=True, hygiene=0.3); b.far(60)
print("record hygiene at session end, still in place:", o.rec["body"].get("hygiene"))
b.come(o); b.run(2); print("  seen in place ->", o.n.body.hygiene)
b=ctx.bed(mind=False, near=False)
o=b.put("rested", out=True, hygiene=0.3); b.far(60); b.D.release_record(o.nid,"bound")
b.D.on_block_broken(*b.dev["a"], None, 0, None, "test"); b.come(o); h0=o.n.body.hygiene; b.run(20, hive="work"); print("machine broken after:", round(h0,2), round(o.n.body.hygiene,2), b.dev.get("broken"), b.dev["proc"].get("owe"))
print("errors", errors.counts())
