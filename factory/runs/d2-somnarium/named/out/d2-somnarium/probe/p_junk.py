from common import *
import json,copy,math
from sentient.core import errors
c=ctx(5)
rep=[]; o=errors.report
def r(*a,**k):
    import traceback; rep.append((a,k,traceback.format_exc()[-300:])); return o(*a,**k)
errors.report=r
# save round trip mid-session
bed=c.bed(); L=[bed.put("rested") for _ in range(4)]; bed.run(130)
bed.act("wake",1)
d0=json.dumps(bed.dev,sort_keys=True); d=json.loads(d0); print("json ok", d["proc"])
bed.dev.clear(); bed.dev.update(d); bed.run(30); print("after reload",bed.dev["st"],len(rep))
# junk proc / st
for name,mut in dict(noproc=lambda d:d.pop("proc"),s_none=lambda d:d["proc"].__setitem__("s",None),s_junk=lambda d:d["proc"].__setitem__("s",[1,"x",None,{}]),
  part=lambda d:d["proc"].__setitem__("s",[{"id":d["occ"][0]}]*4),nan=lambda d:d["proc"]["s"][0].__setitem__("sl",float("nan")),wkjunk=lambda d:d["proc"]["s"][0].__setitem__("wk","x"),
  proc_none=lambda d:d.__setitem__("proc",None), st_none=lambda d:d.__setitem__("st",None), nojunkn=lambda d:d["proc"].__setitem__("n","q"), inf=lambda d:d["proc"]["s"][0].__setitem__("sl",float("inf"))).items():
    c=ctx(5); bed=c.bed(); L=[bed.put("rested") for _ in range(4)]; bed.run(20); rep.clear(); mut(bed.dev)
    try: bed.run(5); bed.panel(0); print(name,"errors",len(rep), rep[0][2] if rep else "")
    except Exception as e: print(name,"RAISED",type(e),e)
for name,ro in dict(junk=[1,2],s="x",d={"loom":5},d2={"loom":[None,[1],["a"]]},n=None).items():
    c=ctx(5); bed=c.bed(); L=[bed.put("rested") for _ in range(4)]; bed.run(5); rep.clear(); bed.eco["shift"]["roster"]=ro
    try: bed.run(5); bed.panel(0,"hive"); print("roster",name,"errors",len(rep), rep[0][2] if rep else "")
    except Exception as e: print("roster",name,"RAISED",type(e),e)
