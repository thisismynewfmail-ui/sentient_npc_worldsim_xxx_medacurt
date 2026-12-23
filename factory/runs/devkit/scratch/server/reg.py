"""The registry suite with the demo kind in it: what a live new kind meets today."""
import sys, os
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import CM, D, ECO, HS, KS, P, errors
M.mount()
import test_hollow_registry as R
import inspect
names = [n for n, f in vars(R).items() if callable(f) and getattr(f, "__module__", "") == "test_hollow_registry" and n not in ("check", "main", "fixture")]
print(names)
import io, contextlib
for fn in ("rows_validate", "block_pin", "todays_values", "r1_r2_r10", "strings"):
    f = getattr(R, fn, None)
    if f is None: print("no", fn); continue
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            f()
        except TypeError as e:
            try: f()
            except Exception as e2: print("EXC", repr(e2))
        except Exception as e: print("EXC", repr(e))
    for ln in buf.getvalue().splitlines():
        if "FAIL" in ln or "EXC" in ln or "Traceback" in ln: print(fn, "|", ln[:600])
    print(fn, "lines", len(buf.getvalue().splitlines()))
