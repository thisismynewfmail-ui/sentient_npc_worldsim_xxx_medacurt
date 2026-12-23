import os, sys, json
R="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-lavage-run"
sys.path[:0]=[R, R+"/tests"]; os.chdir(R)
import kinds as K
from sentient.core import errors
ctx=K.Ctx("lavage",7)
b=ctx.bed(); h=b.put("rested",hygiene=.3); r=b.act("vent"); 
seen=[]
for _ in range(50):
    b.run(1)
    if h.ah: seen.append((h.ah.get("in"), b.k.body_text(h.n,b.now)[:60], round(h.feel("discomfort"),2), round(h.feel("contentment"),2)))
last=None
for i,s in enumerate(seen):
    if s[:2]!=last: print(i+1,s); last=s[:2]
print("vented: hyg", round(h.body.hygiene,2), "events", sorted(b.words()), "memories", [m if isinstance(m,str) else str(m)[:160] for m in (h.memories if not callable(h.memories) else h.memories())][-3:])
print("said", [x for x in (h.said if not callable(h.said) else h.said())][-6:])
b=ctx.bed(); h=b.put("rested"); b.run(3); b.act("halt"); b.run(3); print("halted:", b.k.body_text(h.n,b.now))
b=ctx.bed(var="short"); h=b.put("rested"); b.run(26); print("short lane:", [str(m)[:160] for m in (h.memories if not callable(h.memories) else h.memories())][-2:]); print([x for x in (h.said if not callable(h.said) else h.said())])
