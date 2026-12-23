import sys, os, json, math, copy, time
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
import kinds as K
from kinds import censer as T
from sentient.hollow import dev_censer as DC, economy as ECO, devices as D
ctx=K.Ctx("censer",5); k=ctx.k
def P(*a): print(*a, flush=True)
def life(bed,secs,mind=False):
    for _ in range(int(secs)):
        for h in bed.women.values():
            if h.n is None: continue
            h.n.body.tick(1.0,{"temp_c":20.0,"exertion":0.0,"warmth":0.4})
            if mind:
                try: h.n.mind.decay(1.0)
                except TypeError as e: P("mind.tick",e); return
        bed.far(1)
# A fear with the real mind's decay, with and without a breath
for cap in (True,False):
    bed=ctx.bed(); w=[T.under(bed,r=1+i,turn=i,**T.WILD) for i in range(4)]; bed.dev["st"]["cap"]=cap
    r=[]
    for i in range(8): life(bed,30,True); r.append((round(w[0].feel("fear"),3),bed.dev["st"]["hz"]))
    P("A cap",cap,r)
# B compounding: a purge after each breath (haze clears), fear untouched by anything else
bed=ctx.bed(); w=[T.under(bed,r=1+i,turn=i,**T.WILD) for i in range(4)]; r=[]
T.loud(bed)
last=0
for i in range(1100):
    life(bed,1)
    pr=k.look(bed.dev)
    if pr["n"]!=last: last=pr["n"]; r.append((i,"breath",last,round(w[0].feel("fear"),3)))
    if pr["b0"] is not None and bed.now-pr["b0"]>60: bed.act("purge"); r.append((i,"purge",round(w[0].feel("fear"),3)))
P("B",r, w[0].body.alive)
# C crack during leftover haze; refill while capped; restart while dark; canister after crack
bed=ctx.bed(); T.loud(bed); bed.act("brake"); bed.act("cap"); r=bed.act("crack"); P("C crack while capped",r,bed.dev["st"], "open",list(bed.open_chores()))
P("C refill",bed.do("refill"),bed.dev["st"],"open",list(bed.open_chores()))
bed.band("shed",deck=1); P("C restart in dark",bed.do("restart"),bed.dev["st"])
# D resin conservation: crack & canister & refill
bed=ctx.bed(); bed.holds={}; bed.eco["stock"]["resin"]=0.4; k.proc(bed.dev)["doses"]=3; bed.away(); bed.unit("wright"); bed.far(1200,5); P("D no resin",k.look(bed.dev)["doses"],bed.eco["stock"]["resin"])
bed=ctx.bed(); bed.holds={}; bed.eco["stock"]["resin"]=4.0; k.proc(bed.dev).update(doses=0,low_t=bed.now); bed.away(); bed.unit("wright"); bed.far(400,1); P("D pour",k.look(bed.dev)["doses"],bed.eco["stock"]["resin"])
# proc doses<6 but low_t None (a migrated/given record): refilled unseen?
bed=ctx.bed(); bed.holds={}; bed.eco["stock"]["resin"]=4.0; bed.dev["proc"]={}; bed.dev["st"]["ch"]=0.1; bed.away(); bed.unit("wright"); bed.far(1200,20); P("D record without low_t",k.look(bed.dev)["doses"],k.look(bed.dev)["low_t"],bed.eco["stock"]["resin"])
# E reach through walls: a loose woman in the next hall, and one on the floor below
bed=ctx.bed(); T.loud(bed); a=T.under(bed,r=4,**T.QUIET); c=k.gills(bed.dev); up=T.under(bed,r=4,**T.QUIET); up.n.pos[1]=c[1]+1.9; lo=T.under(bed,r=4,**T.QUIET); lo.n.pos[1]=c[1]-6.7
bed.far(80,80); P("E eff",[len(x.body.effects) for x in (a,up,lo)], "hang",bed.dev.get("hang"),"a",bed.dev["a"],"c",c)
for i,sp in enumerate(ctx.specs()):
    b=ctx.bed(var=i) if False else None
    P("E spec",{x:sp.get(x) for x in ("a","anchor","hang","hall","room","deck","var","f")})
# F perf
bed=ctx.bed(); 
for i in range(60): T.under(bed,r=1+(i%9),turn=i,**T.WILD)
bed.far(60,60); p=bed.panel()
t=time.perf_counter()
for _ in range(200): k.vals(bed.H,bed.hive,bed.dev,None,None,None)
t1=time.perf_counter()
for _ in range(200): k.work(bed.H,bed.hive,bed.dev,0.001,bed.now)
P("F vals ms %.3f work ms %.3f"%((t1-t)*5,(time.perf_counter()-t1)*5))
# G two censers over one woman (gallery S and N both reach?) + others' sedate(0.35)
from sentient.hollow import dev_cradle as C
bed=ctx.bed(); T.loud(bed); her=T.under(bed,**T.QUIET); life(bed,120); C.sedate(her.body,0.35,600); her.n.pos[0]+=50; P("G another's 0.35 for 600 s lands on our entry:",her.body.effects)
# H brake then hive's knowledge; dial and brake survive crack
bed=ctx.bed(); T.loud(bed,1.0); bed.act("dial",arg=["thr",0.95]); bed.far(300,300); P("H thr .95 full loud breaths",k.look(bed.dev)["n"], "dq",bed.dev["st"]["dq"])
