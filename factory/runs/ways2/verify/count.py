import sys,os; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import test_hollow_transit as T
from sentient.hollow import ways as W
H,h=T.rig(player=T.LOOMS); T.go(H,h,5)
net,w,r=W._way(h,"loop3"); e=W.near(H,(16.5,25.,-9.5),hive=h)[0]
class R:
    def random(self): return .3
H.s.npcs.rng=R()
class N: id="x"; d={}
for real in (12,30,79,80,81,100):
    print("racks really gone by",real,"she says",W._sees(net,h,N,w,r,e,real*w.pitch+.01,H.now(),"count"))
