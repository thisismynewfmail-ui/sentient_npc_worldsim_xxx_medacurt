import json
for h,m,rows in json.load(open("/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/clip/dyn.json"))["r"]:
    st=[min(r[0],r[3]) for r in rows]
    print(h,m,"lowest foot over time: min %.3f max %.3f | deepest in tread circle: max %.3f median %.3f"%(min(st),max(st),max(max(r[2],r[5]) for r in rows),sorted(max(r[2],r[5]) for r in rows)[len(rows)//2]))
    if h==1.92 and m=="walk": print(rows[:14])
