"""What the runner's `fit` woman reads as, for the factors a kind may weigh by: her fear, her grades."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
TE.register_standins(); R.install()
R.borrowed("kinds", "tests/kinds/__init__.py", "fp/wp31r", need="Ctx")
T = R.borrowed("test_hollow_kind", "tests/test_hollow_kind.py", "fp/wp31r")
r = T.Run("demo") if hasattr(T, "Run") else None
print("FIT pins:", {k: v for k, v in T.FIT.items()})
