import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("Read on `factory-next` 4bf2378. Every number","Read on `factory-next` 4bf2378 (a2bab73, 10:42 UTC, changed no file cited here). Every number")
sub("--seed 3 --out <outside the repo>` (`fp/wp29`) | the balance: your line or stock neither starves nor floods |","--seed 3 --out <outside the repo> [--as-live <key>]` (`fp/wp29`) | the balance: your line or stock neither starves nor floods. `--as-live` runs a row before its class exists; run again into the same directory and the page's last line says what your change moved |")
sub("| `fp/wp30` 6725e32 | the v2 beat in the game:","| `fp/wp30` 35c970b | the v2 beat in the game:")
sub("| `fp/wp23` f63debe | `chores.py`, the castes, the unseen hand,","| `fp/wp23` 94400aa | `chores.py`, the castes, the unseen hand, crowns that grip x (.7 + .3 nerve) of their deck,")
sub("| `fp/integ` 97c9df0 |","| `fp/integ` a239b43 |")
sub("| `fp/wp31r` d01ac2e | `test_hollow_kind.py`: U-E, U-W, U-C are in; `--world` and `--self-test` to come |","| `fp/wp31r` cc91ddd | `test_hollow_kind.py`: U-E, U-W, U-C, `--self-test` are in; `--world` to come |")
sub("| `fp/wp29` ff4ea88 | `tools/hollow_economy.py` with scenarios and targets |","| `fp/wp29` d265480 | `tools/hollow_economy.py`: scenarios, targets, `--as-live` |")
sub("| `fp/wp21b` 2e82ea1 |","| `fp/wp21b` bd3de52 |")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))
