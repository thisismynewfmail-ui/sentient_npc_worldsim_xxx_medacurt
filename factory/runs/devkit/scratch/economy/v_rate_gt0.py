"""What `if rate > 0` instead of a share costs: the demo's `equal` with the wrong effort().  It ends "1 FAILED" on purpose:
near = far no longer holds for the starving hive (strain .1036 against .1100)."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
sys.argv = ["run_demo.py", "equal"]
import run_demo as R
import dev_demo
def wrong(hive, dev):
    if not dev_demo.ECO.running(dev) or dev_demo.reeds(dev) <= 0.0: return 0.0
    return 1.0 if dev_demo.ECO.rate(hive, dev) > 0 else 0.0
dev_demo.effort = wrong
R.main()
