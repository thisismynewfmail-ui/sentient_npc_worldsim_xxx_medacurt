import sys, os, json, copy, traceback
ROOT=os.getcwd(); sys.path[:0]=[ROOT, ROOT+"/tests"]
import tests.kinds as K
from sentient.hollow import cantor as CANTOR, economy as ECO, devices as D, panel as P, captive_mind as CM
import sentient.hollow.dev_inmost as DI
from sentient.core import errors
ctx=K.Ctx("inmost",int(os.environ.get("FUZZ_SEED","5"))); GH=50.0
def sec(name):
    def w(f):
        print("==",name)
        try: f()
        except Exception: traceback.print_exc(limit=6)
    return w
@sec("context keys that feel()/scores() read")
def _():
    seen={}
    o1,o2=DI.Inmost.feel,DI.Inmost.scores
    def f(self,H,n,ah,rt,cm,c,now,dt): seen["feel"]={k:(type(c[k]).__name__) for k in c}; seen["dev"]=c.get("dev","<absent>"); return o1(self,H,n,ah,rt,cm,c,now,dt)
    def s(self,c,d,cm,now): seen["amb"]=c.get("amb","<absent>"); seen["night"]=c.get("night","<absent>"); return o2(self,c,d,cm,now)
    DI.Inmost.feel=f; DI.Inmost.scores=s
    bed=ctx.bed(); h=bed.put("rested"); bed.hive["alarm"]=0.8; bed.run(30); print(sorted(seen.get("feel",{}))); print("dev",str(seen.get("dev"))[:60],"amb",seen.get("amb"),"night",seen.get("night"))
    DI.Inmost.feel=o1; DI.Inmost.scores=o2
@sec("warm: a cold woman, and a normal one, twin beds")
def _():
    for t in (36.2,36.6,37.0):
        r=[]
        for w in (0,1):
            bed=ctx.bed(); h=bed.put("rested"); bed.run(5)
            if w: ok=bed.act("dial",None,["warm",36.9])
            h.body.temp=t; h.set(fear=0.5); fs=[]
            for _ in range(8): bed.run(25); fs.append(round(h.feel("fear"),4))
            r.append((round(h.body.temp,3),fs))
        print("  temp",t,"no dial",r[0]); print("         dial   ",r[1])
@sec("alarm -> hold: share of time in each mode with the alarm on, off")
def _():
    from collections import Counter
    for al in (0.0,0.6):
        cnt=Counter(); hs=[]
        for s in range(8):
            bed=K.Ctx("inmost",100+s).bed(); h=bed.put("rested"); bed.run(100)
            for _ in range(100):
                bed.hive["alarm"]=al; bed.run(2); cnt[h.mode]+=1; hs.append(bed.dev["proc"]["her"]["hold"])
        print("  alarm",al,dict(cnt),"mean hold %.3f"%(sum(hs)/len(hs)))
@sec("P3 halt: one 1200 s step against 1 s steps, out of the world")
def _():
    out=[]
    for steps in (1,10,1200):
        bed=ctx.bed(mind=False); a=bed.put("rested"); bed.run(4*GH); bed.act("cut",0); bed.run(20)
        h=bed.put("rested",out=True); g=bed.gained("lumen"); s0=bed.dev["proc"].get("halt")
        bed.far(450,steps=steps); pr=bed.dev["proc"]
        out.append((steps,s0,pr.get("halt"),round(pr["flow"],4),round(bed.gained("lumen")-g,4),bed.dev["st"]["bpm"],bed.dev["st"]["ho"])); 
    for o in out: print("  steps %d halt0 %s halt %s flow %s lumen %s bpm %s ho %s"%o)
@sec("P4 unseen keep and bleed: 1200 s")
def _():
    for steps in (1,10,60,1200):
        bed=ctx.bed(mind=False); h=bed.put("rested",out=True); bed.away(); bed.unit("keeper"); bed.unit("wright")
        g=ECO.stock_of(bed.hive,"gel"); bed.far(550,steps=steps); pr=bed.dev["proc"]
        r=("keep",steps,round(pr["unkept_h"],3),"gel used %.3f"%(g-ECO.stock_of(bed.hive,"gel")))
        bed=ctx.bed(mind=False); h=bed.put("rested",out=True); bed.run(3*GH); bed.away(); bed.unit("wright")
        bed.effect("line_zero:flow:2"); bed.dev["st"]["bleed"]=2; bed.dev["proc"]["bled_until"]=bed.now+100; bed.dev["proc"]["cock_t"]=bed.now
        l=bed.gained("lumen"); bed.far(300,steps=steps); print("  ",*r,"| bled: flow %.4f lumen %.4f bleed %s"%(bed.dev["proc"]["flow"],bed.gained("lumen")-l,bed.dev["st"]["bleed"]))
@sec("P9 junk in the saved record")
def _():
    junk=[None,"x",[],{},-1e9,float("nan"),float("inf"),True,[[]]]
    bad=set()
    for key in ("her","flow","temper","who","unkept_h","halt","halt_t","cock_t","bled_until","tap_t","handover_t"):
        for j in junk+[{"fear":"a"},{"fear":1}]:
            for occ in (0,1):
                bed=ctx.bed(mind=False)
                if occ: bed.put("rested",out=True); 
                bed.dev["proc"][key]=copy.deepcopy(j)
                for f in ("work","vals","amb"):
                    try:
                        if f=="work": bed.k.work(bed.H,bed.hive,bed.dev,20.0,bed.now)
                        elif f=="vals": 
                            v=bed.k.vals(bed.H,bed.hive,bed.dev,0,None,None); json.dumps(v,allow_nan=False)
                        else: bed.k.amb(bed.H,bed.hive,{"st":dict(bed.dev["st"])},{},bed.now)
                    except Exception as e: bad.add((key,repr(j)[:20],"occ%d"%occ,f,repr(e)[:90]))
    print("  crashes",len(bad)); [print("   ",b) for b in sorted(bad)[:40]]
    for key in ("bpm","fl","tp","ho","stop","bleed"):
        for j in junk:
            bed=ctx.bed(mind=False); bed.put("rested",out=True); bed.dev["st"][key]=copy.deepcopy(j)
            try: bed.k.vals(bed.H,bed.hive,bed.dev,0,None,None); bed.k.work(bed.H,bed.hive,bed.dev,20.0,bed.now); json.dumps(bed.k.vals(bed.H,bed.hive,bed.dev,0,None,None),allow_nan=False)
            except Exception as e: print("    st",key,repr(j),repr(e)[:90])
@sec("P13 tap")
def _():
    bed=ctx.bed(mind=False); h=bed.put("rested"); bed.run(12*GH if False else 9*GH,scale=5); print("  tray",bed.dev.get("tray"),"lumen",ECO.stock_of(bed.hive,"lumen") if hasattr(ECO,"stock_of") else "")
    a0=bed.hive["alarm"]
    for i in range(3): r=bed.act("tap"); print("  tap",r, bed.items[-1:] ,bed.dev.get("tray"), "alarm+",bed.hive["alarm"]-a0)
    bed.stock("lumen",20) ; bed.run(10); bed.dev["proc"]["tap_t"]=-1e9; print("  with bank", bed.act("tap"), bed.dev.get("tray"))
@sec("P5 eased on blood")
def _():
    bed=ctx.bed(); h=bed.put("rested"); bed.run(200); h.set(blood_loss=0.375,fear=0.05); bed.run(2); 
    her0=dict(bed.dev["proc"]["her"]); h.set(fear=0.95); bed.hive["alarm"]=0.7; bed.run(20)
    print("  held",h.held,"ease",h.held and h.ah.get("ease"),"before",her0,"after",bed.dev["proc"].get("her"),"real fear %.2f hr %.0f"%(h.feel("fear"),h.body.hr),bed.tile()["st"])
print("errors:", [str(x)[:200] for x in list(getattr(errors,"RECENT",[]) or [])][:5])
