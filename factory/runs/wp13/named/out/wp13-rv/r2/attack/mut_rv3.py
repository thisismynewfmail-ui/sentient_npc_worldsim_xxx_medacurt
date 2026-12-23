"""The proposed tests (fixtry/tests/test_hollow_framework2.py: looks_places, junk_records) against the mutations the
trunk's suites missed, and against single halves of the proposed repair taken out again.  Run from fixtry/."""
import contextlib, importlib.util, inspect, io, os, re, sys, textwrap
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("tfw2", os.path.join(ROOT, "tests", "test_hollow_framework2.py"))
FW = importlib.util.module_from_spec(spec); spec.loader.exec_module(FW)
from sentient.hollow import devices as D
from sentient.hollow import background as BG
from sentient.hollow import manager as M


def run():
    FW.FAILS.clear()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        FW.looks_written(20261218); n = len(FW.FAILS)
        FW.looks_places(20261218); FW.junk_records()
    return FW.FAILS[:n], FW.FAILS[n:]


def patched(owner, meth, pairs, glb):
    fn = getattr(owner, meth)
    src = textwrap.dedent(inspect.getsource(fn))
    for o, n_ in pairs:
        assert src.count(o) == 1, (meth, o, src.count(o))
        src = src.replace(o, n_)
    ns = {}
    exec(compile(src, glb["__file__"], "exec"), glb, ns)
    return owner, meth, ns[meth], owner.__dict__.get(meth, fn) if isinstance(owner, type) else fn


T = "            self._look_slot(dev, ah[\"slot\"], look)\n            self.touch(dev)"
R = "        self._look_slot(dev, ah[\"slot\"], self._look_live(n))\n        self.touch(dev)\n"
MUTS = [
 ("MX1 _leftovers clears place 0", D.Devices, "_leftovers", [("self._look_slot(dev, slot, None)", "self._look_slot(dev, 0, None)")]),
 ("MX2 state() fills from place 0's woman", D.Devices, "state", [('hl = (idx.get(nid) or {}).get("hl")', 'hl = (idx.get(occ[0]) or {}).get("hl")')]),
 ("MX3 first touch not pushed", D.Devices, "_update_held", [(T, T.split("\n")[0])]),
 ("MX4 first touch writes place 0", D.Devices, "_update_held", [(T, T.replace('ah["slot"]', "0"))]),
 ("MX5 put writes place 0", D.Devices, "_put", [("self._look_slot(dev, slot, self._look_live(n))", "self._look_slot(dev, 0, self._look_live(n))")]),
 ("MX6 put_record writes place 0", D.Devices, "put_record", [("self._look_slot(dev, slot, self._look_rec(sm, rec))", "self._look_slot(dev, 0, self._look_rec(sm, rec))")]),
 ("MX7 a short list never grows", D.Devices, "_look_slot", [("    while len(lk) < n:\n        lk.append(None)\n", "")]),
 ("MY2 re-occupation not pushed", D.Devices, "_update_held", [(R, R.split("\n")[0] + "\n")]),
 ("MY6 re-occupation writes place 0", D.Devices, "_update_held", [(R, R.replace('ah["slot"]', "0"))]),
 ("MZ1 _consoles iterates anything (the trunk's)", D.Devices, "_consoles", [("(raw if isinstance(raw, (list, tuple)) else ())", "(raw or ())")]),
 ("MZ2 _consoles lets an infinite cell out", D.Devices, "_consoles", [(", OverflowError", "")]),
 ("MZ3 a junk frame is skipped (the trunk's shift)", D.Devices, "geometry", [("for b in (self._frame(dev, i) for i in range(len(body)))]", "for b in body if isinstance(b, (list, tuple)) and len(b) >= 4]")]),
 ("MZ4 a junk frame stays junk", D.Devices, "_frame", [("if not (isinstance(b, (list, tuple)) and len(b) >= 4 and all(map(_is_num, b[:4]))):", "if not (isinstance(b, (list, tuple)) and len(b) >= 4):")]),
 ("MZ5 a body that is no list is read", D.Devices, "geometry", [("if isinstance(body, (list, tuple)) and body:", "if body:")]),
]
print("clean:", run())
miss = 0
for name, owner, meth, pairs in MUTS:
    o, m, new, old = patched(owner, meth, pairs, (D if owner is D.Devices else BG).__dict__)
    setattr(o, m, staticmethod(new) if isinstance(old, staticmethod) else new)
    try:
        before, after = run()
    finally:
        setattr(o, m, old)
    miss += not after
    print(("CAUGHT " if after else "MISSED ") + name, "| the old looks section: %d red | new: %d red: %s" % (len(before), len(after), (after or [""])[0][:110]), flush=True)
print("clean again:", run(), "missed", miss, "of", len(MUTS))
