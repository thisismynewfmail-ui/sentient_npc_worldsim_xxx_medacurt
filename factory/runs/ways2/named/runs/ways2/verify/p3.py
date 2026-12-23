import sys,os,copy; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import test_hollow_transit as T
from sentient.hollow import ways as W, logistics as L, economy as ECO, alarm as AL
GH=T.GH; DAY=T.DAY
al=[]; o=AL.raise_alarm
def spy(*a,**k): al.append((a[2],a[3],a[4])); return o(*a,**k)
AL.raise_alarm=spy
print("== a ride with k beyond slots / RIDES cap from junk"); 
H,h=T.rig(player=T.LOOMS); T.go(H,h,5); p=H.s.player.id
print("== count said vs racks really passed")
class N: pass
seen=[]
import random
ns=H.s.npcs
n=N(); n.id="z"; n.d={}; n.pos=W._net(h).world(W._net(h).ways["loop3"].at(3.0)[:3])
class R:
    def random(self): return 0.3
    def __getattr__(self,k): return getattr(random,k)
ns.rng=R()
w=W._net(h).ways["loop3"]; r=h["ways"]["w"]["loop3"]
for racks in (12,20,45,100):
    S0=W.metres(r,H.now())-racks*w.pitch
    k0=0
    e=W.near(H,n.pos,hive=h)[0]
    got=W._sees(W._net(h),h,n,w,r,e,racks*w.pitch,H.now(),"count"); print(" slots gone by",racks,"she says",got, "racks among them",sum(1 for j in range(racks) if w.rule[(e["slot"]+1+j)%w.slots] is not None))
print("== tray gems ride taken / tools ride taken")
for res in ("tools","food","medicine"):
    ways=copy.deepcopy(T.WAYS); 
    H,h=T.rig(player=T.LOOMS); T.go(H,h,5); st=W._state(h); r=h["ways"]["w"]["loop3"]
    st["ride"].append({"id":99,"w":"loop3","k":1,"S0":0,"S1":1e6,"d":3,"res":res,"n":4,"dev":None,"goods":{"n":{res:4.0},"q":[]}})
    print(res,W.take(H,h,"loop3",1,2,p))
print("== parcel taken back; parcel at creative"); 
print("== torque fail with player's halt; need"); 
H,h=T.rig(player=T.LOOMS); T.go(H,h,5); print("need before",W.need(h)); W.halt(H,h,"loop2",p); print("need after halt of an empty way",W.need(h))
print("== clear of a way by the player:",W.clear(H,h,"loop2",p))
print("== a halted way far away: found and answered"); H,h=T.rig(player=T.LOOMS); T.go(H,h,5); W.halt(H,h,"loop2",H.s.player.id); H.s.player.pos=list(T.FAR); al.clear(); T.go(H,h,3*GH,10); print(al,W.state(h,"loop2")["st"])
