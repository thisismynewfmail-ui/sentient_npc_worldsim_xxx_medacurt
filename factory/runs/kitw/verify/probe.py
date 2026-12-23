import sys, random, types
sys.path[:0]=[".","tests"]
import test_hollow_minds2 as T
CM,SOC,KS=T.CM,T.SOC,T.KS
T.strand_kind() if hasattr(T,"strand_kind") else None
K=T.KIND
H=T.fresh_cm_world(5)
# 1 conversation carried on by other talk
def talk(seq):
    n,dev,k=T.held(H,"p%d"%random.random().__hash__(),K,1)
    T.tick_n(H,n,dev,k,2); ctx=type("C",(),{"s":H.s,"now":lambda s:H.now()})(); out=[]
    for w,t in seq:
        H.s.clock.t+=w; n.hollow_cm["hope"]=.3; CM._reply(random.Random(1),n,t,ctx,None); out.append((w,t[:12],round(n.hollow_cm["hope"]-.3,3)))
    return out
print("1 promise, talk going on without a gap:",talk([(0,"I will help you"),(30,"What is your name?"),(30,"how are you?"),(30,"I will help you")]))
# 2 full memory, first hive memory
n,dev,k=T.held(H,"m",K,2)
while len(n.mind.memories)<n.mind.mem.CAP: n.mind.remember(H.now(),"life","mine %d"%len(n.mind.memories),None,"home",.8,1.0)
print("2 hive memories at full:",T.texts_of(n))
for i in range(5): CM.remember(H,n,"machine did %d"%i,-.4,.4)
print("  after 5 device memories:",T.texts_of(n))
n2,dev,k=T.held(H,"m2",K,3)
for i in range(60): CM.remember(H,n2,"machine did %d"%i,-.4,.4); H.s.clock.t+=30
t=T.texts_of(n2); print("  60 different in 1800 s: kept",len(t),"entry memory kept:",[x for x in t if "put me in" in x], t[-1])
# re-hold: equal memory of an earlier hold must be a new one
CM.remember(H,n2,"same",-.3,.3); H.s.clock.t+=500
n2.d["ahold"]["t"]=H.now(); CM.remember(H,n2,"same",-.3,.3); print("  second hold copies:",T.texts_of(n2).count("same"))
# save/load of memory after joins/drops
print("  json ok",len(n2.mind.to_json().get("mem",n2.mind.to_json().get("memories",[])) ))
# 3 dim: transfer while out, release out of world
n,dev,k=T.held(H,"d",K,4); T.tick_n(H,n,dev,k,2); n.body.unconscious=True; n.d["ahold"]["phrase_ev"]="help"; T.tick_n(H,n,dev,k,2)
print("3 dim flag",n.d["ahold"].get("dim")); CM.on_release(H,n,n.d["ahold"],"loose",None); print("  release:",[x for x in T.texts_of(n)][-3:])
# 4 body unconscious while thoughts/talk; wake again
n,dev,k=T.held(H,"e",K,4); T.tick_n(H,n,dev,k,2); n.body.unconscious=True
T.tick_n(H,n,dev,k,3,events={0:["collapse"],1:[("phrase","help")],2:["bogus",None,5]}); n.body.unconscious=False; T.tick_n(H,n,dev,k,3); print("4",T.texts_of(n), n.ahold_rt.get("cm"))
# 5 fill
print("5",[CM._fill(x,noun="N%",town="T",kin="K") for x in ("a 5 %% in %(noun)s","%","%(noun)","%(kin)s's")])
