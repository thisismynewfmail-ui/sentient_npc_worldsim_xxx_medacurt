import sys; X='/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-throatway/tree'
sys.path[:0]=[X,X+'/tests']
import kinds, kinds.throatway as K
import sentient.hollow.dev_throatway as M
from sentient.hollow import economy as ECO, logistics as LG
c=kinds.Ctx('throatway',1)
M_,M.CH=M.CH,None
w=K.Net(c); her=w.put(); w.bed.run(12); print(w.k.trip(her.dev), w.st['spine_d3']['deck'], ECO.deck_of_pos(w.bed.hive,w.bed.H.s.npcs.index[w.keeper]['pos']), w.bed.H.s.npcs.index[w.keeper])
M.CH=M_
w=K.Net(c); b=w.bed; her=w.put(); w.until(20.0, lambda: w.ph(her) == "fly"); b.beside(w.st["spine_d2"])
g=b.act("reroute", None, [w.k.trip(her.dev)["cid"], "here"], dev=w.st["spine_d2"]); print(g, b.H.freed, her.dev)
w=K.Net(c); b=w.bed
LG.gullet_put(b.hive, 2, {"n": {"plates": 3.0}, "q": [{"k": "bread", "n": 2}]}); b.line("pneuma",0.0); b.run(1.0,every=1.0); b.beside(w.st['spine_d2'])
print(b.H.s.player.inv.slots, b.act("goods",None,0,dev=w.st['spine_d2']).text, b.H.s.player.inv.slots, b.items)
