"""The integration commit 5ae8ec6's R-11 change: with manager.band_record a no-op (a pre-filled captive never banded),
does test_hollow_registry go red?  And with band_record also writing v1's mark?"""
import contextlib, importlib.util, io, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("treg", os.path.join(ROOT, "tests", "test_hollow_registry.py"))
RG = importlib.util.module_from_spec(spec); spec.loader.exec_module(RG)
from sentient.hollow import manager as M
def run():
    RG.FAILS.clear(); argv = sys.argv[:]; sys.argv = [RG.__file__]
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try: RG.main()
            except SystemExit: pass
    finally: sys.argv = argv
    return list(RG.FAILS)
ob = M.band_record
M.band_record = lambda hive, d, nid: None
f = run(); M.band_record = ob
print(("CAUGHT" if f else "MISSED"), "prefill never bands", f[:1])
def marked(hive, d, nid):
    ob(hive, d, nid)
    if isinstance(d.get("med"), dict): d["med"]["mark"] = "glyph"
M.band_record = marked
f = run(); M.band_record = ob
print(("CAUGHT" if f else "MISSED"), "prefill bands AND marks", f[:1])
