import sys,os,json,copy; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
from sentient.hollow import dev_murmur as M
c=K.Ctx("murmur",int(sys.argv[1]))
# creative: cut + cowl + free
for gm in ("survival","creative"):
    b=c.bed(mind=False); h=b.put("rested"); b.run(5)
    b.H.s.player.gamemode=gm
    r=b.act("cut",arg=2); r2=b.release(h); b.run(3)
    print(gm,"cut",r.ok,"bits",M.cut_bits(b.hive,b.dev),"released",r2,"alarm",b.hive.get("alarm"),"sab",b.dev.get("sab"),"hold by",[x.get("by") for x in b.hive["eco"]["hold"]])
# mind on, full beat, a game day, near and far: never held past the bound, hoarse bounded
for near in (True,False):
    b=c.bed(mind=near,near=near,nominal=False,others=("cradle","vine","berth")); hs=[b.put("rested",out=not near)]
    held=0; mx=0
    for i in range(300):
        b.run(4.0,hive="full")
        if hs[0].held and hs[0].dev is b.dev: held+=4
        mx=max(mx,(hs[0].med or {}).get("hoarse",0))
    print("full beat near" if near else "full beat far","in the seat",held,"max hoarse",round(mx,3),"notes",(b.hive.get("notes") or {}).get(hs[0].nid),"occ",b.dev["occ"])
# after a cut, removal of the device: does the hold stay?
b=c.bed(mind=False); b.act("cut",arg=1); print("empty seat cut", M.cut_bits(b.hive,b.dev), b.offers().keys())
# service while she is held & the mended log/st
b=c.bed(mind=False); h=b.put("rested"); b.act("cut",arg=1); b.act("cut",arg=3); b.run(3); print("service",b.do("service"),b.dev["st"]["cut"]); b.run(2); print(b.dev["st"]["cut"],[e["text"] for e in b.D.logs[b.dev["id"]]][-3:])
