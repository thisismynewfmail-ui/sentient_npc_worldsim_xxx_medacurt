"""(r2: the wall-clock checks are left out of the count - on a loaded machine they alone turned every run red - and more
mutations of my own at the end.)  Re-verifier's own mutations (in memory, nothing written): sides of the repair the repairer did not mutate - a slot
index wrong on a device of several places, a missing push, the background cursor's and the manager's calls, the
dynamo's walker cells.  test_hollow_framework2 and test_hollow_registry run whole per mutation; CAUGHT or MISSED.
Run from the worktree root."""
import contextlib, importlib.util, inspect, io, os, sys, textwrap
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tests", path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


FW = load("tfw2", "test_hollow_framework2.py")
RG = load("treg", "test_hollow_registry.py")
from sentient.hollow import devices as D            # noqa: E402
from sentient.hollow import dev_basic as DB         # noqa: E402
from sentient.hollow import background as BG        # noqa: E402
from sentient.hollow import manager as M            # noqa: E402


def run_main(mod):
    mod.FAILS.clear()
    argv = sys.argv[:]
    sys.argv = [mod.__file__]
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try:
                mod.main()
            except SystemExit:
                pass
    finally:
        sys.argv = argv
    import re
    TIMING = re.compile(r"run in under|runs in under|geometry ran in")
    return [f for f in mod.FAILS if not TIMING.search(f)]


def patched(owner, meth, pairs, glb):
    fn = getattr(owner, meth)
    src = textwrap.dedent(inspect.getsource(fn))
    for o, n_ in pairs:
        assert src.count(o) == 1, (meth, o, src.count(o))
        src = src.replace(o, n_)
    ns = {}
    exec(compile(src, glb["__file__"], "exec"), glb, ns)
    orig = owner.__dict__.get(meth, fn) if isinstance(owner, type) else fn   # (a staticmethod restored as one)
    return (lambda: setattr(owner, meth, ns[meth])), (lambda: setattr(owner, meth, orig))


def mutate(name, ap_un):
    ap, un = ap_un
    ap()
    try:
        fails = run_main(FW) + run_main(RG)
    finally:
        un()
    print(("CAUGHT " if fails else "MISSED ") + name, ("(%d) %s" % (len(fails), fails[0][:140])) if fails else "", flush=True)
    return bool(fails)


res = {}
ONLY = set(sys.argv[1:])
_mutate = mutate
def mutate(name, ap_un):
    if ONLY and name.split()[0] not in ONLY:
        return True
    return _mutate(name, ap_un)
res["MX1"] = mutate("MX1 _leftovers clears slot 0's look instead of the freed slot's",
                    patched(D.Devices, "_leftovers", [("self._look_slot(dev, slot, None)", "self._look_slot(dev, 0, None)")],
                            D.__dict__))
res["MX2"] = mutate("MX2 state() fills every slot from slot 0's woman's cached look",
                    patched(D.Devices, "state", [('hl = (idx.get(nid) or {}).get("hl")',
                                                  'hl = (idx.get(occ[0]) or {}).get("hl")')], D.__dict__))
res["MX3"] = mutate("MX3 the first touch writes her look without a push (no touch)",
                    patched(D.Devices, "_update_held", [("""            self._look_slot(dev, ah["slot"], look)
            self.touch(dev)""", """            self._look_slot(dev, ah["slot"], look)""")], D.__dict__))
res["MX4"] = mutate("MX4 the first touch writes her look on slot 0, not her own",
                    patched(D.Devices, "_update_held", [("""            self._look_slot(dev, ah["slot"], look)
            self.touch(dev)""", """            self._look_slot(dev, 0, look)
            self.touch(dev)""")], D.__dict__))
res["MX5"] = mutate("MX5 put() writes her look on slot 0, not hers",
                    patched(D.Devices, "_put", [("self._look_slot(dev, slot, self._look_live(n))",
                                                 "self._look_slot(dev, 0, self._look_live(n))")], D.__dict__))
res["MX6"] = mutate("MX6 put_record writes her look on slot 0, not hers",
                    patched(D.Devices, "put_record", [("self._look_slot(dev, slot, self._look_rec(sm, rec))",
                                                       "self._look_slot(dev, 0, self._look_rec(sm, rec))")], D.__dict__))
res["MX7"] = mutate("MX7 _look_slot never grows a short looks list (an old record's)",
                    patched(D.Devices, "_look_slot", [("""    while len(lk) < n:
        lk.append(None)
""", "")], D.__dict__))
res["MX8"] = mutate("MX8 background.work_one frees a dead woman's place without _leftovers (no look cleared)",
                    patched(BG, "work_one", [('            H.devices._leftovers(hive, dev, slot, nid, None, None, "death" if sm is not None else "gone")\n', "")],
                            BG.__dict__))
res["MX9"] = mutate("MX9 manager._heal frees a place without _leftovers",
                    patched(M.HollowManager, "_heal", [('                self.devices._leftovers(hive, dev, slot, nid, None, None, "death" if sm is not None else "gone")\n', "")],
                            M.__dict__))
res["MX10"] = mutate("MX10 Devices.make places the walkers on the spec's LOCAL walk cells",
                     patched(D.Devices, "make", [('walk = dev.get("walk")', 'walk = spec.get("walk")')], D.__dict__))
odb = DB.Dynamo.body_at


def fb(self, dev, slot, n=None):
    d2 = dict(dev)
    d2.pop("walk", None)
    return odb(self, d2, slot, n)


res["MX11"] = mutate("MX11 Dynamo.body_at ignores the walker cells (always the axle fallback)",
                     ((lambda: setattr(DB.Dynamo, "body_at", fb)), (lambda: setattr(DB.Dynamo, "body_at", odb))))
res["MX12"] = mutate("MX12 transfer within a device leaves the old slot's look (no _leftovers in _let_go)",
                     patched(D.Devices, "_let_go", [("            self._leftovers(hive, dev, s, n.id, n, by, why)     # (never another woman's place: hers only)\n", "            pass\n")],
                             D.__dict__))
res["MX13"] = mutate("MX13 release_record leaves her look (no _leftovers)",
                     patched(D.Devices, "release_record", [("                self._leftovers(hive, dev, s, nid, None, by, why)\n", "                pass\n")],
                             D.__dict__))
# --- mine (r2)
GEO = """[[_r3(b[0] - ox), _r3(b[1] - oy), _r3(b[2] - oz), round(float(b[3]), 4)] for b in body
                       if isinstance(b, (list, tuple)) and len(b) >= 4]"""
import inspect as _i
_gs = textwrap.dedent(_i.getsource(D.Devices.geometry))
_line = [l for l in _gs.splitlines() if "isinstance(b, (list, tuple)) and len(b) >= 4" in l][0]
res["MY1"] = mutate("MY1 geometry() no longer skips a body frame that is no list of four (a partial record raises)",
                    patched(D.Devices, "geometry", [(_line, "]" * _line.count("]"))], D.__dict__))
res["MY2"] = mutate("MY2 the re-occupation of a lost place is not pushed (no touch)",
                    patched(D.Devices, "_update_held", [("""        self._look_slot(dev, ah["slot"], self._look_live(n))
        self.touch(dev)
""", """        self._look_slot(dev, ah["slot"], self._look_live(n))
""")], D.__dict__))
res["MY3"] = mutate("MY3 state() trusts a saved g that is no dict (an old or partial record)",
                    patched(D.Devices, "state", [("if not isinstance(g, dict):", "if g is None:")], D.__dict__))
res["MY4"] = mutate("MY4 _leftovers clears the look only when the leaver still holds the place",
                    patched(D.Devices, "_leftovers", [("(not occ[slot] or occ[slot] == nid)", "(occ[slot] == nid)")], D.__dict__))
res["MY5"] = mutate("MY5 _consoles keeps a console whose device is not the hive's",
                    patched(D.Devices, "_consoles", [("        if did in devs:\n            out[c] = did", "        out[c] = did")], D.__dict__))
res["MY6"] = mutate("MY6 the re-occupation writes her look on place 0",
                    patched(D.Devices, "_update_held", [("""        self._look_slot(dev, ah["slot"], self._look_live(n))
        self.touch(dev)
""", """        self._look_slot(dev, 0, self._look_live(n))
        self.touch(dev)
""")], D.__dict__))
print("SUMMARY caught %d of %d: missed %s" % (sum(res.values()), len(res), sorted(k for k, v in res.items() if not v)))
