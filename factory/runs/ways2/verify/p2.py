import sys,os,json,math,copy; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import test_hollow_transit as T
from sentient.hollow import ways as W, logistics as L, economy as ECO
GH=T.GH; DAY=T.DAY
H,h=T.rig(player=T.LOOMS); T.go(H,h,5); p=H.s.player.id
print("== player slows a way one of the hive halted: ", end="")
W.halt(H,h,"loop3","unit1"); H.s.clock.t+=20; W.advance(H,h); print("start by player",W.start(H,h,"loop3",p),"v",W.state(h,"loop3")["v"],end=" ")
print("slow by player",W.slow(H,h,"loop3",p)); H.s.clock.t+=20; W.advance(H,h); s=W.state(h,"loop3"); print("   then",s["st"],round(s["v"],3))
print("== cut then jam shortens the mend", end=" "); W.clear(H,h,"loop3","hive"); W.cut(H,h,"loop3",p); print(W.jam(H,h,"loop3",3,p),W.state(h,"loop3")["st"])
W.clear(H,h,"loop3","hive")
print("== hoist crate before its loading station")
H,h=T.rig(player=T.LOOMS); T.go(H,h,5); st=L._st(h)
wid=[w["id"] for w in T.WAYS if w["m"]=="hoist"][0]
for d in (2,3):
    L._merge(st["gullet"][d-1],{"n":{"plates":10.0},"q":[]})
b=h["ways"]["w"]
seen=0
for i in range(200):
    H.s.clock.t+=0.5; H.logi.beat(h)
    now=H.now(); S=W.metres(h["ways"]["w"][wid],now)
    for x in h["ways"]["ride"]:
        if x["w"]==wid and "goods" in x and S<x["S0"]-.05:
            seen+=1
            if seen<4:
                net=W._net(h); w=net.ways[wid]; here=w.at((x["k"]*w.pitch+S)%w.len)[:3]; at=w.at((x["k"]*w.pitch+x["S0"])%w.len)[:3]
                print("  aboard",round(x["S0"]-S,2),"m before loading; slot is at",[round(c,1) for c in here],"station",[round(c,1) for c in at],"msg row",[r for r in W.msg(h)["ride"] if r[0]==wid][:1],"load_of",W.load_of(h,wid,x["k"])["n"],W.load_of(h,wid,x["k"])["res"])
print("  ticks seen so",seen, "gullets",[g for g in st["gullet"]])
print("== long jam in sight for 5 days, wear, then mended by the Wright, near")
n=0;tot=0
for s in range(100):
    H,h=T.rig(player=T.LOOMS,units=()); h["seed"]=s; W.forget(); W.advance(H,h)
    r=h["ways"]["w"]["loop3"]; r["wear"]=1.3; W.jam(H,h,"loop3",3,"u")
    H.s.clock.t+=5*DAY; W.advance(H,h); W.clear(H,h,"loop3","hive"); H.s.clock.t+=1; W.advance(H,h); 
    n+=h["ways"]["w"]["loop3"]["st"]=="jam"; 
print("  jammed again within 1 clock second of the mend:",n,"of 100")
print("== gel on a ride: take one vessel")
from sentient.hollow import kindspec as K
for res in ("gel","ichor","tools","gems"): print("  ",res,"rides in a tray:",res in L.RIDES, end=";")
print(); print("  kinds with tray of non-ITEM:",{k:list((ECO.row(k) or {}).get("tray") or {}) for k in K.KINDS} if hasattr(K,"KINDS") else "?")
print("== ways in the need/caps with creative"); 
