from h import *
import collections
print("== real mind at 60x: memories, spoken")
for sc in (1,60):
    c=ctx(2); b=c.bed(); h=b.put("rested"); M=collections.Counter(); b.run(245,scale=float(sc),until=lambda _:M.update([h.ah.get('m')]) if h.held else None); print(sc,dict(M))
    print("  disgust",round(h.n.mind.emotions.get("disgust",0),3), "events",len(b.events))
print("== twin: clamped by player vs not, blood loss .30 by a wound, bowl at 250: loss over 60 s")
for v in (None,"clamp","dial"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
    if v=="clamp": print(b.act("clamp",0).ok)
    h.set(blood_loss=0.30); w=[]
    for i in range(6): b.run(10); w.append(round(loss(h,b),3))
    print(v,w,"bowl",rec(b)["bowl"],"ease",(h.ah or {}).get("ease"),"held",h.held)
print("== out of world the same: clamp on the panel, then away with loss .30")
for v in (None,"clamp"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
    if v: b.act("clamp",0)
    b.leave(h); h.med["bl"]=0.30; h.med["bl_t"]=b.now; b.far(60,6); print(v,round(loss(h,b),3),"bowl",rec(b)["bowl"],"stop",rec(b)["stop"], h.held)
print("== after all clamps: unscrewed bowl at 1e9 -> can the release be finished?")
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); b.dev["proc"]["s"][0]["bowl"]=1e9; b.act("clamp",0); b.act("ret",0); b.run(60); print(rec(b)["bowl"], b.act("withdraw",0).ok, "override",b.act("override",0).ok, "loss",loss(h,b))
