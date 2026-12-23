import sys, os, json, copy, random, time, traceback
W=os.environ["TREE"]; sys.path[:0]=[W+"/tests",W]
import kinds as K
from kinds import tally as TT
from sentient.hollow import dev_tally as T, panel as P
from sentient.hollow.hive2 import ROOM_TITLES
from sentient.core import errors
ctx=K.Ctx("tally",seed=11)
def sec(n):
    def d(f):
        print("\n==",n)
        try: f()
        except Exception: traceback.print_exc()
    return d
def spies(b):
    g,u=TT.alarms(b); e,u2=TT.told(b); return g,e,lambda:(u(),u2())
def free(b,her): b.let_out(her,"freed"); b.H.escaped(her.nid,b.hive) if hasattr(b.H,"escaped") else TT.lost(her)
@sec("B1 broken / switched off, freed hidden, back, mended")
def _():
    for how in ("broken","off"):
        for hidden in (1,0):
            b=ctx.bed(others=("cradle",)); her=b.put("rested",dev=b.other("cradle")); k=TT.band(b,her); b.far(5.0)
            if hidden: b.H.s.player.gamemode="creative"
            if how=="broken": b.dev["broken"]=1
            else: b.dev["on"]=False
            b.far(5.0); free(b,her); g,e,u=spies(b); b.far(5.0); b.H.s.player.gamemode="survival"; b.far(300.0,steps=10)
            b.dev["broken"]=0; b.dev["on"]=True; b.far(120.0,steps=24); print(how,"hidden" if hidden else "seen",g,e,b.hive["census"][k].get("dim")); u()
@sec("B2 freed long before, hidden in and out twice, tangle in between; true loss elsewhere still told")
def _():
    b=ctx.bed(others=("cradle",)); a=b.put("rested",dev=b.other("cradle")); c=b.woman("rested"); ka,kc=TT.band(b,a),TT.band(b,c); b.far(5.0)
    p=b.H.s.player; p.gamemode="creative"; b.act("tangle"); free(b,a); b.far(5.0); p.gamemode="survival"; b.far(20.0,steps=4); p.gamemode="creative"; b.far(5.0); p.gamemode="survival"
    b.far(T.TANGLE_S,steps=10); g,e,u=spies(b); b.far(5.0); TT.lost(c); b.far(100.0,steps=20); print("only c told:",[(x[3]) for x in g],a.nid,c.nid); u()
@sec("B3 hidden drop from height: falling when the mode changes")
def _():
    b=ctx.bed(); her=b.woman("rested"); k=TT.band(b,her); fl=TT.floor(b); b.far(5.0); TT.lost(her); p=b.H.s.player; p.gamemode="creative"
    a=b.dev["a"]; L=TT.Lying("e1",[a[0]+1.5,a[1]+1.4,a[2]-1.5]); fl.things["e1"]=L; b.far(1.0); p.gamemode="survival"; L.pos[1]=a[1]+0.0
    u_=TT.keeper_at(b,[a[0]+22,a[1],a[2]]); g,e,u=spies(b); b.far(60.0,steps=12); print("vial hush",b.hive["census"][k].get("hush"),g,e); u()
@sec("B4 junk fuzz: every field, every hook, 1500 rounds")
def _():
    R=random.Random(3); J=[None,True,-1,0,1e308,float("nan"),float("inf"),"","x",[],[1],["a"],{}, {"a":1},[[1,2,3]],[None]*3]
    bad={}
    b=ctx.bed(others=("cradle",)); her=b.woman("rested"); k=TT.band(b,her); fl=TT.floor(b); b.far(5.0); base=copy.deepcopy(b.hive["census"]); pr0=copy.deepcopy(b.dev["proc"]); st0=copy.deepcopy(b.dev["st"]); tr=copy.deepcopy(b.dev["tray"])
    for i in range(1500):
        b.hive["census"]=c=copy.deepcopy(base); c["z"]=dict(base[k]); r=c["z"]; ch=[]
        for f in R.sample(["name","col","why","deck","dev","kind","hall","pos","t","q","dim","silent","stray","fooled","fd","hush","calls","called","rt"],3): r[f]=R.choice(J); ch.append((f,r[f]))
        b.dev["proc"]=dict(pr0); b.dev["st"]=dict(st0); b.dev["tray"]=dict(tr)
        for f in R.sample(["hid_t","hid_b","tangle_until","dim_t","sort_t","sig"],1): b.dev["proc"][f]=R.choice(J); ch.append((f,b.dev["proc"][f]))
        fl.things.clear()
        if R.random()<.5: fl.things["e1"]=TT.Lying("e1",[b.dev["a"][0]+1.5,b.dev["a"][1],b.dev["a"][2]-1.5])
        b.H.s.player.gamemode=R.choice(["creative","survival"])
        for nm,fn in (("work",lambda:b.k.work(b.H,b.hive,b.dev,5.0,b.now)),("vals",lambda:b.k.vals(b.H,b.hive,b.dev,None,None,None)),("find",lambda:b.k.find(b.H,b.hive,b.dev,her.sm["name"][:4],"name",0)),("rounds",lambda:b.k.read_rounds(b.H,b.hive,b.dev,by="hive")),("work2",lambda:b.k.work(b.H,b.hive,b.dev,3000.0,b.now))):
            try: fn()
            except Exception as x: bad.setdefault((nm,type(x).__name__,traceback.extract_tb(x.__traceback__)[-1].name,traceback.extract_tb(x.__traceback__)[-1].lineno),[]).append(ch)
    b.H.s.player.gamemode="survival"
    for kk,v in bad.items(): print(kk,len(v),v[0])
@sec("B5 finder lines for every hall and deck")
def _():
    out=[]
    for h in ROOM_TITLES:
        for d in (0,1,2,3,None): out.append((T.hall_words({"hall":h,"deck":d})+("" if d is None else ", deck %s"%d)))
    out=sorted(set(out),key=len); print(len(out),out[-6:],[o for o in out if "(" in o][:5]); print(max(len(x) for x in out if "deck" in x))
@sec("B6 cost: 90 bands, 60 floor bands, creative and after")
def _():
    b=ctx.bed(); ws=[b.woman("rested") for _ in range(60)]; [TT.band(b,w) for w in ws]; fl=TT.floor(b)
    for i in range(60): fl.things["e%d"%i]=TT.Lying("e%d"%i,[b.dev["a"][0]+i%9-4,b.dev["a"][1],b.dev["a"][2]-i//9])
    b.far(5.0)
    for m in ("creative","survival"):
        b.H.s.player.gamemode=m; t=time.perf_counter(); [b.k.work(b.H,b.hive,b.dev,1.0,b.now) for _ in range(50)]; print(m,round((time.perf_counter()-t)*20,2),"ms")
@sec("B7 one-beat proof: note_hidden() closes the gap when called")
def _():
    b=ctx.bed(others=("cradle",)); her=b.put("rested",dev=b.other("cradle")); TT.band(b,her); b.far(5.0); b.H.s.player.gamemode="creative"; free(b,her); T.note_hidden(b.H,b.hive,b.dev); b.H.s.player.gamemode="survival"; g,e,u=spies(b); b.far(100.0,steps=20); print(g,e); u()
print("\nerrors:",errors.counts())
