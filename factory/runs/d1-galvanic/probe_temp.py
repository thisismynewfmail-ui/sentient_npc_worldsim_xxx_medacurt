import sys,os; sys.dont_write_bytecode=True
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import kinds as K, test_hollow_kind as T
r=T.Run("galvanic",5)
for sc,step in ((1,.5),(20,10),(60,30)):
  for who in ("rested","worst"):
    b=r.ctx("t").bed(); b.put(who); w=b.last; hi=0
    try:
        for dt in b._walk(1200.0,scale=float(sc)):
            hi=max(hi,w.body.temp)
        print(sc,who,"max temp",round(hi,2),"end",round(w.body.temp,2),"held",w.held)
    except Exception as e: print(sc,repr(e))
b=r.ctx("t").bed(mind=False); b.put("rested"); w=b.last; w.pin(strain=0.0); hi=0
for dt in b._walk(2400.0,scale=60.0): hi=max(hi,w.body.temp)
print("two days kept",round(hi,2),w.held)
import inspect
n=w.n
for d in (100,1200):
    w2=r.ctx("u").bed(); w2.put("rested"); h=w2.last
    try: h.body.update(d); print("one step",d,round(h.body.temp,2))
    except Exception as e: print(repr(e)[:200])
