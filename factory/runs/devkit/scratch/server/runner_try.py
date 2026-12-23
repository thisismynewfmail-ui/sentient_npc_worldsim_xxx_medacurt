"""The per-kind runner (fp/wp31r's files, copied to this folder) over the demo kind: python3 -B runner_try.py [--only U3,U8]"""
import os, sys, types
S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import D, KS
M.mount()
def load(name, src, path):
    m = types.ModuleType(name); m.__file__ = path; sys.modules[name] = m
    exec(compile(open(os.path.join(S, src)).read(), path, "exec"), m.__dict__); return m
lib = load("kinds", "wp31r_lib.py", M.ROOT + "/tests/kinds/__init__.py"); lib.__path__ = []
import kinds_demo; sys.modules["kinds.demo"] = kinds_demo; lib.demo = kinds_demo
if not lib._SPECS: lib._SPECS.update(demo=[{"kind": "demo", "a": [0, 0, 0], "f": 0, "stand": [0, 0, -2], "room": "sanguine", "deck": 2, "hall": "sanguine", "slots": 2, "sc": [[-1, 0, 0, 0], [1, 0, 0, 0]], "var": 0, "id": "dm0"}])
run = load("runner", "runner_src.py", M.ROOT + "/tests/test_hollow_kind.py")
run.kind_file = lambda kind: kinds_demo if kind == "demo" else None      # (the file would be tests/kinds/demo.py)
sys.exit(run.main(["--kind", "demo"] + sys.argv[1:]))
