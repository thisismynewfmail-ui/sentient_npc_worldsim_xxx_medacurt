from h import *
import collections
print("== event gaps in real s at 60x and 200x, flask pressure")
for sc in (1,20,60,200):
  for sd in (1,2):
    c=ctx(sd); b=c.bed(); h=b.put("rested"); M=collections.Counter()
    b.run(245,scale=float(sc),until=lambda _:M.update([h.ah.get('m')]) if h.held else None)
    ev=collections.defaultdict(list)
    for e in b.events: ev[e[2]].append(e[0])
    print(sc,dict(M),{k:[round((y-x)/sc,2) for x,y in zip(v,v[1:])] for k,v in ev.items()})
print("== loss peak, other masses, near/out, starting loss, far then near, scale changes")
for mass in (40.0,44.0,48.0,70.0,95.0):
  for sc in (200,400):
    for l in (0.0,0.05,0.1,0.118):
      for out in (0,1):
        c=ctx(); b=c.bed(mind=False); h=b.put("rested",mass=mass)
        if not out: h.set(blood_loss=l)
        w=[0]
        if out:
          b.leave(h) if h.n is not None else None
          h.med["bl"]=l; h.med["bl_t"]=b.now
          for i in range(30):
            if h.held: b.far(sc*0.05*4,1); w.append(loss(h,b)) if h.held else None
        else: b.run(400.0,scale=float(sc),until=lambda _:w.append(loss(h,b)) if h.held else None)
        if max(w)>0.1201 or l==0: print(mass,sc,l,out,"peak %.4f"%max(w),"held",h.held)
