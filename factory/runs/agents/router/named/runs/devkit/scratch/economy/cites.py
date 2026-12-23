import re, os
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
doc=open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md",encoding="utf-8").read()
def path(f):
    for d in ("sentient/hollow/","sentient/hollow/hive2/","tests/","tools/",""):
        p=os.path.join(W,d,f)
        if os.path.exists(p): return p
src={}
def line(f,n):
    p=path(f)
    if not p: return "NO FILE"
    if p not in src: src[p]=open(p,encoding="utf-8").read().split("\n")
    return src[p][n-1] if 0<n<=len(src[p]) else "OUT OF RANGE"
print("== file:line")
for i,l in enumerate(doc.split("\n"),1):
    for f,nums in re.findall(r"([a-z_0-9/]+\.py):(\d[\d, -]*)",l):
        for n in re.findall(r"\d+",nums): print("%4d %-16s %5s | %s"%(i,f,n,line(f,int(n)).strip()[:120]))
print("== `name` NNN")
for i,l in enumerate(doc.split("\n"),1):
    for name,n in re.findall(r"`([A-Za-z_\.]+)(?:\([^`]*\))?` (\d{2,4})\b",l):
        nm=name.split(".")[-1]; hits=[f for f in ("economy.py","cantor.py","alloc.py","background.py","logistics.py","devices.py","growth.py","kindspec.py","panel.py","beat2.py","table.py") if re.search(r"\b%s\b"%re.escape(nm),line(f,int(n)))]
        print("%4d %-22s %5s %s"%(i,name,n,hits or "??? "+line("economy.py",int(n)).strip()[:80]))
print("== (NNN) after a name or alone")
for i,l in enumerate(doc.split("\n"),1):
    for n in re.findall(r"\((\d{3,4})\)",l): print("%4d (%s) | %s"%(i,n,line("economy.py",int(n)).strip()[:110]))
    for n in re.findall(r", (\d{3,4})\)",l): print("%4d , %s) | %s"%(i,n,line("economy.py",int(n)).strip()[:110]))
