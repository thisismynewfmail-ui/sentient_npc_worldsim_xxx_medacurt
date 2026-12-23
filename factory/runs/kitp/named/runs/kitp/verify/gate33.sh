F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd $F/out/kitp-v/ovl_new; : > $F/out/kitp-v/gate33.txt
for k in $(python3 -B -c "
import sys;sys.path.insert(0,'.')
from sentient.hollow import kindspec as K;print(*K.FACTORY_KEYS)"); do
 $F/plan/bin/hrun kitp-v light 300 tests/test_hollow_panel_kind.py --kind $k --not-live >> $F/out/kitp-v/gate33.txt 2>&1; done; cat $F/out/kitp-v/gate33.txt
