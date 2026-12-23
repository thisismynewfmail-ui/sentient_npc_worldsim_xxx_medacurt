import os,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"probe1.py")).read().split('@sec("1 ')[0]
exec(src)
for s in (.3,.5,.54,.58,.6):
  for out in (0,1):
    b=ctx().bed(mind=False).equip(); h=b.put("rested",out=bool(out)); b.run(1) if not out else b.far(1)
    if out: h.sm.setdefault("med",{})["strain"]=s
    else: h.set(strain=s)
    g=b.act("salve",slot=0); print("out" if out else "in",s,"->",round(h.med["strain"],4),g.ok,g.code,g.text)
