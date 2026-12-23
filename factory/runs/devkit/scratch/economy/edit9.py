import os, subprocess
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("| the row's strict form, one Kind a row. 12 failures at 4bf2378 are not yours (`DK/scratch/server/registry_4bf2378.log`) |","| the row's strict form, one Kind a row, your kind in every shared registry; 0 failures on the preview since 10:42 UTC (12 at 4bf2378: merge first) |")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
