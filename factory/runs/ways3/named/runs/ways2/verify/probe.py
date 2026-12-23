import sys,os,json,math,random,copy
ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import test_hollow_transit as T
from sentient.hollow import ways as W, logistics as L, economy as ECO
from sentient.items import items as I
GH=T.GH; DAY=T.DAY
print("GH",GH,"DAY",DAY)
def sec(n): print("\n==",n)
sec("parcel on a way that is cut")
H,h=T.rig(player=(30.5,46.0,45.5)); T.go(H,h,20)
def halls(): return W.hall_of(h,"ring1")
def sendone():
    for k in range(60):
        r=W.send(H,h,"ring1",k,[I.make("bread",5)],"west_gallery",H.s.player.id)
        if r: return r
f0=ECO.stock_of(h,"food"); r=sendone(); print("sent",r,"food",f0)
W.cut(H,h,"ring1",H.s.player.id)
print("ride",h["ways"]["ride"],"sent list",h["ways"]["sent"],"food",ECO.stock_of(h,"food"))
sec("parcel arriving normally: where does it go")
H,h=T.rig(player=(30.5,46.0,45.5)); T.go(H,h,20); f0=ECO.stock_of(h,"food"); v0=len(h.get("vault_q") or [])
sendone(); W.send(H,h,"ring1",20,[I.make("splint",2)],"west_gallery",H.s.player.id); m0=ECO.stock_of(h,"medicine")
T.go(H,h,300); print("food",f0,"->",ECO.stock_of(h,"food"),"medicine",m0,"->",ECO.stock_of(h,"medicine"),"vault",v0,len(h.get("vault_q") or []),"sent",h["ways"]["sent"])
sec("jam days owed after a long stand (torque 0 for N days, then back)")
for N in (1,5,20):
    tot=0; first=0; nJ=0
    for s in range(200):
        H,h=T.rig(player=T.LOOMS,torque=0.0,units=()); h["seed"]=1000+s; T.W.forget()
        W.advance(H,h); 
        for r in h["ways"]["w"].values(): r["wear"]=0.9
        H.s.clock.t+=N*DAY; W.advance(H,h)
        T.lines(h,torque=0.6); H.s.clock.t+=1; W.advance(H,h); H.s.clock.t+=1; W.advance(H,h)
        c=0
        # keep mending at once: how many jams within 2 clock seconds x up to 30
        for _ in range(30):
            j=[k for k,r in h["ways"]["w"].items() if r["st"]=="jam"]
            c+=len(j)
            if not j: break
            for k in j: W.clear(H,h,k,"hive")
            H.s.clock.t+=1; W.advance(H,h)
        nJ+=c; first=max(first,c)
    print("days stood",N,"jams within a minute of the shaft's return, mean per hive (4 ways)",nJ/200,"worst",first)
sec("missort found?")
H,h=T.rig(player=T.LOOMS); T.go(H,h,5); p=H.s.player.id
al=[]; from sentient.hollow import alarm as AL
o=AL.raise_alarm
def spy(*a,**k): al.append(a[2:5]); return o(*a,**k)
AL.raise_alarm=spy
W.missort(H,h,"loop3",p); W.halt(H,h,"loop3",p); W.start(H,h,"loop3",p); W.clear(H,h,"loop3","hive"); print("missort,halt,start,clear alarms",al)
al.clear(); W.slow(H,h,"loop3",p); r=h["ways"]["w"]["loop3"]; W._set(W._net(h).ways["loop3"],r,H.now(),"jam",.6,.6,"worn"); W.clear(H,h,"loop3","hive"); print("slowed by player then worn jam",al)
al.clear(); W.missort(H,h,"loop3",p); H.s.clock.t+=7*GH; W.advance(H,h); print("missort expired: by/lv left",h["ways"]["w"]["loop3"]["by"],h["ways"]["w"]["loop3"]["lv"]); W.halt(H,h,"loop3","u1"); W.clear(H,h,"loop3","hive"); print("later halt by u1, mended:",al)
W.cut(H,h,"loop3",p); print("jam on a cut way",W.jam(H,h,"loop3",5,p),W.state(h,"loop3")["st"])
W.clear(H,h,"loop3","hive")
sec("tools racks")
ways=copy.deepcopy(T.WAYS); ways[1]["mix"]=[["tools",1]]
H,h=T.rig(player=T.LOOMS,ways=ways); ECO.put(h,"tools",30); T.go(H,h,5)
sh=[(k,W.load_of(h,"loop3",k)["n"]) for k in range(20)]; k=next((k for k,n in sh if n),None); print("stock",ECO.stock_of(h,"tools"),"slot",k,sh[:8])
if k is not None: print("take",W.take(H,h,"loop3",k,3,p),"tip",W.tip(H,h,"loop3",k,p),"after",W.load_of(h,"loop3",k))
sec("near vs far with transit counted")
got={}
for name,where,step in (("near",T.LOOMS,1.0),("far",T.FAR,10.0)):
    H,h=T.rig(player=where,units=("wright",)); T.go(H,h,5); d=T.dev_of(h,"loom:1"); b0=T.total(h,"silk"); u=0
    s0=ECO.stock_of(h,"silk")
    for k in range(300):
        L.put(h,"silk",.35,d); T.go(H,h,10,step)
        if ECO.stock_of(h,"silk")>60: x=ECO.draw(h,"silk",40); u+=x
    print(name,"home",ECO.stock_of(h,"silk")-s0+u,"tray",d["tray"].get("silk"),"pipeline",L.pipeline(h).get("silk"),"spill",h["eco"]["stats"].get("spill"))
sec("message size as the app sends it")
from sentient.net.websocket import dumps
ms=[]
ways=[]
for i in range(64):
    w=copy.deepcopy(T.WAYS[i%3]); w["id"]="d2.sanguine.%02d"%i; ways.append(w)
H,h=T.rig(player=T.LOOMS,ways=ways)
H.s.app.broadcast=lambda m: ms.append(len(dumps(m).encode() if isinstance(dumps(m),str) else dumps(m)))
H.s.tick_n=0
for i in range(400):
    H.s.tick_n+=10; H.s.clock.t+=.5; W.tick(H,.5)
    if i%30==0: L.put(h,"silk",3,T.dev_of(h,"loom:1")); H.logi.beat(h)
print(len(ms),max(ms))
