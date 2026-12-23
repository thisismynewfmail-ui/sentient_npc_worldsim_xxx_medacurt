#!/bin/bash
# finding 1's patch for tether.js on a scratch copy that has this branch's loom: the threads through entities.js, tether.js's own
# suite with it, and with each guard of it taken out
export PYTHONDONTWRITEBYTECODE=1
T=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/tree_f1; cd $T
cp /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/pieces/tether_new.js $T/web/js/hollow/tether.js
echo "== the threads, put in / settled / let go, both stand cells (deepest px in her head, frames over 0.6)"
python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp18/rv/rvh.py $T /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp18/rv/p_filament2.mjs all --people > /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/fil2_f1.out 2>&1
python3 -B - <<'EOP'
import json
t=open('/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/fil2_f1.out').read(); l=[x for x in t.splitlines() if x.startswith('{')]
if not l: print(t[-1500:])
else:
    for r in json.loads(l[0])['fil2']: print(r)
EOP
echo "== tether.js's own suite, patched"
python3 -B tests/test_hollow_ufo_client.py | grep -n "FAIL\|filament\|ALL OK\|FAILED"
echo "== the same suite, tether.js as it is"
cp /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/tree_f3b/web/js/hollow/tether.js $T/web/js/hollow/tether.js
python3 -B tests/test_hollow_ufo_client.py | grep -n "FAIL\|filaments hang\|ALL OK\|FAILED"
mut() { python3 -B - "$1" "$2" <<'EOP'
import sys
p='/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/tree_f1/web/js/hollow/tether.js'; s=open('/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/pieces/tether_new.js',encoding='utf-8').read()
assert s.count(sys.argv[1])==1, sys.argv[1]
open(p,'w',encoding='utf-8').write(s.replace(sys.argv[1],sys.argv[2]))
EOP
python3 -B tests/test_hollow_ufo_client.py | grep -n "FAIL\|ALL OK\|FAILED" | cut -c1-420; }
echo "== not waiting for the ring to be on her"; mut "if (!H || !H.on)" "if (!H)"
echo "== the threads' ends at the scalp, 8 px"; mut "8.4, 4 * Math.sin(a)" "8, 4 * Math.sin(a)"
echo "== 3 % of slack, set within 2 cm"; mut "if (Math.abs(ch.L - span * 1.01) > 0.004) ch.setLength(Math.max(0.05, span * 1.01));" "if (Math.abs(ch.L - span * 1.03) > 0.02) ch.setLength(Math.max(0.05, span * 1.03));"
echo "== the ring's own radius not used"; mut "k = H.r / l" "k = 0.3 / l"
cp /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/pieces/tether_new.js $T/web/js/hollow/tether.js
