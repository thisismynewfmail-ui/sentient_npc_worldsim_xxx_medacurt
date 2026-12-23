import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("- `when` sees `dev.st.*`, `dev.tray`, `dev.jam`, `dev.fault`...;","- `when` sees the whole device (`dev.st.*`, `dev.proc.*`, `dev.tray`, `dev.jam`, `dev.fault`...);")
sub("`dev.st.*`, `dev.proc.*`, `dev.tray`, `dev.wear` read their defaults, so such an exit never fires.","`dev.st.*`, `dev.proc.*`, `dev.tray`, `dev.wear` are not there, so such an exit never fires (with `is False` or `!=`: at once).")
sub("## 6. What is still moving (10:36 UTC)","## 6. What is still moving (10:45 UTC)")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
