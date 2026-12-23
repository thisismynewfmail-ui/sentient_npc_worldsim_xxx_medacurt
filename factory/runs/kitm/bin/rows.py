"""Every kspec row through the strict loader, one by one (the loader itself stops at the first)."""
import sys, os, importlib, types, re
sys.path.insert(0, os.getcwd()); sys.dont_write_bytecode = True
src = open("sentient/hollow/kindspec.py").read()
import sentient.hollow
from sentient.hollow import kspec
m = types.ModuleType("sentient.hollow.kindspec"); m.__package__ = "sentient.hollow"; m.__file__ = "sentient/hollow/kindspec.py"
sys.modules["sentient.hollow.kindspec"] = m
src = re.sub(r"(?m)^_load\(\)\s*$", "", src)
exec(compile(src, m.__file__, "exec"), m.__dict__)
bad = 0
for k in kspec.KINDS:
    try: m._K(**importlib.import_module("sentient.hollow.kspec." + k).ROW)
    except Exception as e: bad += 1; print(k, type(e).__name__, e)
print(len(kspec.KINDS), "rows,", bad, "refused")
