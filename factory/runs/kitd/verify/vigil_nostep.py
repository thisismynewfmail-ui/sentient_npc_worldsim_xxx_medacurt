"""the vigil's scene through Devices._body: exertion .1, warmth 1.37, 476 clock s saved up; also starting states"""
import sys, os
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,'tests')]; sys.dont_write_bytecode=True
import hollowstand as HS
from sentient.hollow import devices as D
from sentient.life import body as BD
D.BODY_STEP=1e9
for ex in (0.08,0.1,0.5,1.0):
  for adr in (0.,1.):
    H=HS.stand_h(); hive=HS.v2_hive(H,kinds=())
    class V(D.Kind):
        warmth=1.37; exertion=ex
    HS.standin_kind("vv",V,slots=1,holds=True,pose="vv",body={"fed":True,"warmth":1.37,"exertion":ex,"stasis":False,"posture":"seated"})
    dev=HS.device(H,hive,"vv"); n=HS.woman(H,"w",seed=3); H.s.npcs.active["w"]=n
    H.devices.put(n,dev["id"],None,"a1")
    k=D.KINDS["vv"]; hi=0; lo=99
    n.body.temp=37.2; n.body.adrenaline=adr; H.s.clock.scale=1.0
    o=BD.Body.tick
    def t(self,*a,**kw):
        global hi,lo; r=o(self,*a,**kw); hi=max(hi,self.temp); lo=min(lo,self.temp); return r
    BD.Body.tick=t
    for _ in range(30):
        ah=n.d.get("ahold")
        if not ah: break
        n.body.adrenaline=adr
        H.devices._body(n,k,hive,dev,ah,H.devices._rt(n,H.now()),476.0,H.now())
    BD.Body.tick=o
    print("exertion",ex,"adr",adr,"hottest %.2f coldest %.2f alive %s held %s failing %s"%(hi,lo,n.alive,bool(n.d.get("ahold")),n.d.get("failing")))
    HS.forget_kind("vv")
