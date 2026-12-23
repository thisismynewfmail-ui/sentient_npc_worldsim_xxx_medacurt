import os,sys
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from sentient.hollow import hive_gen2 as G
from sentient.hollow.dev_lavage import Lavage as K
seen=set()
for size in ("small","medium","large"):
  for seed in (77,5,123,9):
    try: h=G.build_hive2(seed,"harvest",size)
    except Exception as e: print(size,seed,repr(e)); continue
    ds=h.get("devices") or h.get("devs") or []
    ds=ds.values() if isinstance(ds,dict) else ds
    L=[d for d in ds if d.get("kind")=="lavage"]
    if not L and not seen: print(list(h)[:40])
    for d in L:
      a=d["a"]; f=d.get("f",0); st=d.get("stand"); var=d.get("var") or (d.get("g")or{}).get("var")
      dev=dict(d); dev["var"]=var
      from sentient.hollow import devices as DV
      dx,dz=DV.DIRS[f]
      cells={}
      for s in range(4):
        for p in (-3,99):
          x,z,_,_=K.stand_at(dev,s,p); w=(a[0]+.5+dx*z-dz*x, a[2]+.5+dz*z+dx*x); cells[(s,p)]=(int(w[0]//1),int(w[1]//1))
      other=[(q["kind"],tuple(q.get("stand") or ())) for q in ds if q is not d and q.get("stand") and tuple((q["stand"][0],q["stand"][2])) in cells.values() and abs(q["stand"][1]-a[1])<3]
      sv=None
      if st:
        X=st[0]-a[0]; Z=st[2]-a[2]; along=X*dx+Z*dz; across=-X*dz+Z*dx; sv=(across,-along)
      key=(size,var,sv,str(other))
      if key not in seen: seen.add(key); print(size,seed,d.get("id"),a,f,var,"path",len(d.get("path")or()),"stand local(x,z)",sv,"on others' stands",other)
