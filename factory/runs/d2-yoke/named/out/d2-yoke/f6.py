import sys,os
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K
for mode in("survival","creative"):
    for v,slot in(("foul",None),("latch",None),("miscount",None),("lamp",None),("scale",None),("free",0),("both",None)):
        b=K.Ctx("yoke",seed=3).bed(mind=False); b.fill("rested"); b.run(5); b.H.s.player.gamemode=mode
        b.hive["alarm"]=0.0
        if v in("free","both"): b.act("level"); b.run(1)
        r=b.act(v,slot); sab=dict(b.dev.get("sab") or {}); hi=float(b.hive.get("alarm") or 0)
        for _ in range(12):
            b.run(50); hi=max(hi,float(b.hive.get("alarm") or 0))
        print("%-9s %-9s ok=%-5s alarm at most %.3f in 12 gh, sab %s"%(mode,v,getattr(r,"ok",r),hi,list(sab)))
# 60x, two game days, kept fit: what repeats
from kinds import CM
import collections
cnt=collections.Counter(); of=CM._force
def fo(rt,kd,mode,secs,now): cnt[mode]+=1; return of(rt,kd,mode,secs,now)
CM._force=fo
b=K.Ctx("yoke",seed=5).bed(); w=b.fill("rested"); 
for x in w: x.pin(energy=.9,hunger=.1,thirst=.1,strain=.1)
n0=[len(getattr(x.n.mind,"memories",[]) or []) for x in w if x.n]
t0=b.now; k=0
while b.now-t0<2400:
    b.run(60.0,scale=60.0)
    for x in w:
        if x.n and not x.held: b.try_put(x)
print("forced modes in 40 real s at 60x",dict(cnt))
for x in w:
    if x.n:
        ms=getattr(x.n.mind,"memories",None) or []
        c=collections.Counter((getattr(m,"text",None) or (m.get("text") if isinstance(m,dict) else str(m)))[:60] for m in ms)
        print("memories",len(ms),c.most_common(5))
