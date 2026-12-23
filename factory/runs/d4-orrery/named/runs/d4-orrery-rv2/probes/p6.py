from h import *
exec(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-orrery-rv2/probes/p5.py").read().split("print(\"== leave")[0].replace("from h import *",""))
for o in (0,1):
  print("== ret without clamp / clamp only, then session end; out=%d"%o)
  c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
  r=b.act("ret",0); print("ret first:",r.ok,getattr(r,"code",None),getattr(r,"text",None)); 
  r=b.act("clamp",0)
  if o: b.leave(h)
  for t in (150,55,20,50,200,600):
    (b.far(t,max(1,t//10)) if o else b.run(t)); show("+%d"%t,b,h)
    if not h.held: break
print("== clamped, then her body fails (soft floor): is her bowl returned while eased?")
for clamp in (0,1):
  c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
  if clamp: b.act("clamp",0)
  h.set(blood_loss=0.37); l0=loss(h,b)
  b.run(3); print("clamped",clamp,"ease",h.ah.get("ease") if h.held else None,"held",h.held); show("3s",b,h); b.run(27);  show("30s",b,h)
print("== clamped, own stops (con<.6, loss>.12, hr) : bowl home?")
for name,kw in (("con",dict(consciousness=0.5)),("loss",dict(blood_loss=0.2))):
  c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); b.act("clamp",0)
  h.set(**kw); b.run(25); show(name,b,h); print(b.k.vals(b.H,b.hive,b.dev,0,h.n,None)["proj"], b.panel(0,"held").vals.get("bowl"))
print("== warm verb: what changes in her numbers?")
for w in (0,1):
  c=ctx(3); b=c.bed(); h=b.put("rested"); b.run(30)
  if w: print(b.act("warm",0).ok)
  b.run(150); print(w,{k:round(getattr(h.body,k),4) for k in ("temp","hr","energy")}, {k:round(v,3) for k,v in h.n.mind.emotions.items() if v>0.02}, h.ah.get("m"), (h.ah.get("cm") or {}).get("warm_line"))
