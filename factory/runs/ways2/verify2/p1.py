import sys,os,json,math,random,copy; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import test_hollow_transit as T
from sentient.hollow import ways as W, logistics as L, economy as ECO, alarm as AL
from sentient.items import items as I
GH,DAY=T.GH,T.DAY
def sec(x): print("\n==",x)
sec("counting: passed() against brute force, any step, loop and open")
rng=random.Random(2); bad=n=0
for _ in range(400):
    lp=rng.random()<.5
    w=W.Way(rng.randrange(60),{"id":"x","m":"rack","loop":lp,"pitch":rng.choice((1.2,1.6,2.0,2.4)),"mix":[["haem",3],["silk",1]],"pts":[[0,0,0,2],[rng.uniform(8,30),0,0,2],[rng.uniform(8,30),0,rng.uniform(8,20),2],[0,0,12,2]]})
    s=rng.uniform(0,w.len); S0=rng.uniform(0,500); D=rng.uniform(0,3*w.len); 
    ev=[]
    for k in range(w.slots):
        # crossing when k*pitch+S = s mod len
        m=(s-k*w.pitch-S0)%w.len
        while m<=D:
            if m>1e-9: ev.append((m,k))
            m+=w.len
    ev.sort(); c=0; g=None
    for m,k in ev:
        if w.rule[k] is None: g=c
        else: c+=1
    got=w.passed(s,S0,S0+D); n+=1
    if got[0]!=c or (g is not None and got[1]!=g) : bad+=1; bad<4 and print(got,(c,g),lp)
print("wrong",bad,"of",n)
sec("jams owed: many ways of standing, saved in between; most jams a way a day")
for how in ("jam","halt","cut","torque","torque+save","flicker"):
    most=0; first=0; tot=0
    for s in range(60):
        H,h=T.rig(player=T.LOOMS,units=()); h["seed"]=s*7+1; W.forget(); W.advance(H,h)
        for r in h["ways"]["w"].values(): r["wear"]=1.4
        if how in ("jam","halt","cut"):
            for k in list(h["ways"]["w"]): W._act(H,h,k,how,"u","x",3.0)
        elif how!="flicker": T.lines(h,torque=0.0); W.advance(H,h)
        t0=H.s.clock.t
        while H.s.clock.t<t0+6.3*DAY:
            H.s.clock.t+=DAY*random.Random(s).uniform(.1,2)
            if how=="flicker":
                T.lines(h,torque=0.0); W.advance(H,h); H.s.clock.t+=DAY*.4; W.advance(H,h); T.lines(h,torque=.6)
                for k in h["ways"]["w"]: W.clear(H,h,k,"hive")
            W.advance(H,h)
            if how.endswith("save"): h["ways"]=json.loads(json.dumps(h["ways"])); W.forget()
        T.lines(h,torque=0.6)
        for k in h["ways"]["w"]: W.clear(H,h,k,"hive")
        H.s.clock.t+=1; W.advance(H,h); first+=sum(r["st"]=="jam" for r in h["ways"]["w"].values())
        days={}
        for j in range(900):
            for k,r in h["ways"]["w"].items():
                r["wear"]=max(r["wear"],1.3)
                if r["st"]=="jam":
                    d=(k,int(r["ts"]//DAY)); 
                    days[d]=days.get(d,0)+1; W.clear(H,h,k,"hive")
            H.s.clock.t+=4; W.advance(H,h)
        most=max([most]+list(days.values())); tot+=sum(days.values())
    print(how,"jam within 1 s:",first,"of 240 ways; most a way a day",most,"total",tot)
sec("hoist crate: every deck, slow, halted/jammed/saved/removed/tipped before its bucket; conservation")
bad=0; states=set()
for s in range(150):
    rng=random.Random(s); H,h=T.rig(player=T.LOOMS); T.go(H,h,5); 
    for d in (2,3): L.gullet_put(h,d,{"n":{"plates":rng.randint(3,14)*1.0},"q":[]})
    p0=T.total(h,"plates"); gone=0
    for j in range(260):
        H.s.clock.t+=rng.choice((.25,.5,3,11)); H.logi.beat(h)
        S=W.metres(h["ways"]["w"]["lift"],H.now()) if "lift" in h["ways"]["w"] else 0
        for x in list(h["ways"]["ride"]):
            if x["w"]!="lift": continue
            aboard=S>=x["S0"]-1e-6; ld=W.load_of(h,"lift",x["k"]); row=[r for r in W.msg(h)["ride"] if r[:2]==["lift",x["k"]]]
            states.add((aboard,ld["ride"] is not None, bool(row) and row[0][4]==0))
        u=rng.random(); r=None
        if u<.02: W.halt(H,h,"lift","u1")
        elif u<.04: W.slow(H,h,"lift","u1")
        elif u<.06: W.jam(H,h,"lift",3,"p")
        elif u<.07: W.cut(H,h,"lift","p")
        elif u<.2: W.clear(H,h,"lift","hive")
        elif u<.23: h["ways"]=json.loads(json.dumps(h["ways"])); W.forget()
        elif u<.24: 
            pl=H.plans[h["id"]]; H.plans[h["id"]]=dict(pl,ways=[w for w in T.WAYS if w["id"]!="lift"] if rng.random()<.5 else copy.deepcopy(T.WAYS)); W.advance(H,h)
        elif u<.27:
            k=rng.choice([x["k"] for x in h["ways"]["ride"]] or [0]); b=h["eco"]["stats"].get("tipped",{}).get("plates",0); W.tip(H,h,"lift",k,"p"); gone+=h["eco"]["stats"].get("tipped",{}).get("plates",0)-b
        elif u<.30:
            k=rng.choice([x["k"] for x in h["ways"]["ride"]] or [0]); gone+=sum(i["n"] for i in W.take(H,h,"lift",k,2,"p") if i["k"]=="chitin_plate")
        e=abs(T.total(h,"plates")+gone-p0)
        if e>1e-3: bad+=1; print("seed",s,"step",j,"off",e,u); break
print("unconserved",bad,"(aboard, load_of has ride, msg load 0):",states)
sec("parcels: fate, over random events")
bad=0; fates={}
for s in range(200):
    rng=random.Random(s); H,h=T.rig(player=(30.5,46.0,45.5)); T.go(H,h,10); f0=ECO.stock_of(h,"food"); v0=len(h.get("vault_q") or [])
    r=next(filter(None,(W.send(H,h,"ring1",k,[I.make("bread",5)],"west_gallery",H.s.player.id) for k in range(60))),None)
    if not r: print("not sent",s); continue
    T.go(H,h,rng.uniform(0,25)); how=rng.choice(("cut","gone","cutsave","none","junk"))
    x=[x for x in h["ways"]["ride"]]
    if how.startswith("cut"): 
        if how=="cutsave": h["ways"]=json.loads(json.dumps(h["ways"])); W.forget(); W.advance(H,h)
        W.cut(H,h,"ring1",H.s.player.id)
    elif how=="gone": H.plans[h["id"]]=dict(H.plans[h["id"]],ways=[w for w in T.WAYS if w["id"]!="ring1"]); W.advance(H,h)
    elif how=="junk": h["ways"]["w"]["ring1"]="x"; h["ways"]=json.loads(json.dumps(h["ways"])); W.forget(); W.advance(H,h)
    arrived=not x; T.go(H,h,400)
    df=ECO.stock_of(h,"food")-f0; lies=sum(i["n"] for i in h["vault_q"][v0:] if i["k"]=="bread"); sent=len(h["ways"]["sent"])
    key=(how,"was there" if arrived else "on the way","food %+g"%round(df),"lies %d"%lies,"thanked %d"%sent); fates[key]=fates.get(key,0)+1
for k in sorted(fates): print("  ",k,fates[k])
