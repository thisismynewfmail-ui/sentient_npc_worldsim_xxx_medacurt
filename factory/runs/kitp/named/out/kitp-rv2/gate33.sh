cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/kitp-rv2/ovl; git init -q . 2>/dev/null
for k in $(python3 -B -c "
import sys;sys.path.insert(0,'.')
from sentient.hollow import kindspec as K;print(*K.FACTORY_KEYS)"); do
 /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun kitp-rv2 light 300 tests/test_hollow_panel_kind.py --kind $k --not-live; done
