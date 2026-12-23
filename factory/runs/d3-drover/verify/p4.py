import sys,copy,json,math
sys.path[:0]=[sys.argv[1]+"/tests",sys.argv[1]]
import kinds as K
from sentient.core import errors
from sentient.hollow import dev_drover as DR, economy as ECO, devices as DV
GH=50.0; seen=[]
def rep(*a,**k):
    import traceback; seen.append((a,traceback.format_exc()[-300:]))
errors.report=rep
ctx=K.Ctx("drover",int(sys.argv[2]) if len(sys.argv)>2 else 7)
print("== real session ends out of the world, through the framework's beat; then a second shift put out of the world")
b=ctx.bed(mind=False); b.away()
for r in range(4):
    q=[b.put("rested",out=True,tone=.3) for _ in range(6)]
    e=[x.sm["taken"].get("end_t") for x in q]
    b.run(2*GH,hive="full"); g=round(q[0].sm["med"]["tone"]-.3,3)
    t=0
    while any(x.held and x.dev is b.dev for x in q) and t<12*GH: b.run(20,hive="full"); t+=20
    print("shift",r,"gain after 2 gh",g,"left after",t,"end-now0",round(e[0]-(b.now-t-2*GH)),"vmax",b.dev["proc"].get("vmax"),"occ",b.dev["occ"],"tone",round((q[0].sm.get("med")or{}).get("tone",0),3))
    for x in q:
        if x.held: b.let_out(x,"record")
print("== the same in the world")
b=ctx.bed(mind=False)
q=[b.put("rested",tone=.3) for _ in range(6)]
for i,x in enumerate(q): 
    x.ah["end_t"]=b.now+10+7*i; x.sm["taken"]["end_t"]=x.ah["end_t"]
b.run(80,hive="full"); print([x.held for x in q],b.dev["proc"].get("vmax"),"errors",len(seen),seen[:1])
print("== stall in the row: sit flag, and the wright's restart; unseen restart after lock")
b=ctx.bed(mind=False); h=b.put("rested"); b.run(3); b.act("lock"); b.away(); print("open chores",b.open_chores() if hasattr(b,'open_chores') else None)
b.unit("wright"); b.run(3.2*GH); print("unseen restart: on",ECO.running(b.dev),b.dev["proc"].get("locked"),b.dev["st"]["w"]*4)
print("== floor-like: worst woman, long 200x steps")
for who in ("worst","spent","old","hurt","drained"):
    for sc in (40,200):
        b=ctx.bed(mind=False); 
        try: h=b.put(who)
        except Exception as e: print(who,"refused",e); continue
        b.run(4*GH,scale=sc); n=h.n
        print(who,sc,"held",h.held,"energy %.2f temp %.2f con %.2f"%(h.body.energy,h.body.temp,h.body.consciousness),"ease",h.ah.get("ease") if h.held else None,"rest",b.k.look(b.dev,h.slot)["rest"] if h.held else None)
print("== save round trip mid-stumble with NaN check"); b=ctx.bed(mind=False); q=[b.put("rested",energy=.5) for _ in range(4)]; b.act("ease",0); b.k.place(b.dev,1)["trip"]=.99; b.run(4); s=json.dumps(b.dev,allow_nan=False); d2=json.loads(s); print("equal",d2==json.loads(json.dumps(b.dev)),len(s)); 
print("errors",len(seen),seen[:1])
