cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/kitp-rv2/ovl
for k in $(python3 -B -c "
import sys;sys.path.insert(0,'.')
from sentient.hollow import kindspec as K;print(*K.FACTORY_KEYS)"); do
 /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun kitp-rv2 light 400 tests/test_hollow_panel_kind.py --kind $k --not-live > /tmp/claude-0/s/700943689241/scratchpad/factory/out/kitp-rv2/g_$k.log 2>&1; c=$?; echo "$k rc $c"; grep -a '^FAIL' /tmp/claude-0/s/700943689241/scratchpad/factory/out/kitp-rv2/g_$k.log | cut -c1-500; done; echo GATE33 DONE
