import sys; sys.argv=["x"]
exec(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/own_draft.py").read().split('if __name__')[0])
ctx=m.Ctx("lexicon"); x=ctx.bed(near=False,mind=False); w=x.put("rested",out=True)
sm=x.H.s.npcs.index[w.nid]; print(sm.get("taken"), {k:v for k,v in sm.items() if k not in("med",)}, w.ah)
x.far(100,1); print(sm["med"]["hoarse"], x.dev.get("on"), x.dev["st"], x.dev["occ"]); x.far(300,1); print(sm["med"]["hoarse"],x.dev["st"], x.dev.get("sat"),x.dev["proc"].get("voice"))
from sentient.items import items as I
print([k for k,d in I.ITEMS.items() if "money" in (d.get("tags") or ())][:5])
