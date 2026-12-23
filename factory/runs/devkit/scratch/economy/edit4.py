import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("| `recovery` | `{treats, prio, rates}`: lowest `prio` first for a failing vital; never staffed by need |","| `recovery` | `{treats, prio, rates}`: lowest `prio` first for a failing vital; never staffed by need. The row's `rates` are a game HOUR's, `dev_cradle.drift(med, hours, rates)` wants a game DAY's: x 24. Your `tick` and `bg` apply them |")
sub("(`tone_r` is the framework's; a kind that names `tone` in `med` or `recovery.rates` moves it itself)","(`tone_r` is the framework's; a kind that names `tone` in `med`, or raises it by `recovery.rates`, moves it itself)")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
