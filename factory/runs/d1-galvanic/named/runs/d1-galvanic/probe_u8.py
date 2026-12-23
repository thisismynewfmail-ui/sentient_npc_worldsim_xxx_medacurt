import sys,os; sys.dont_write_bytecode=True
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import kinds as K, test_hollow_kind as T
from sentient.hollow import dev_galvanic as G
from kinds import ECO
for who in ("rested","worst"):
    r=T.Run("galvanic",1446029388); ctx=r.ctx()
    for name,turns in (("day",12),("mid",120),("sec",1200)):
        b=ctx.beds(1,mind=False)[0]; b.H.s.clock.t+=1e6; b.fill(who,out=True)
        row=[]
        for i in range(12):
            b.far(100.0,turns//12)
            m=b.women["w0"].sm["med"]
            row.append((round(m["strain"],3),int(b.dev["st"]["on"]),round((b.dev.get("proc") or {}).get("quiet") or 0,2),round(b.women["w0"].sm.get("body",{}).get("energy",-1),2) if isinstance(b.women["w0"].sm.get("body"),dict) else None))
        print(who,name,row)
