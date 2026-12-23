"""The repair's mutations (in-process, nothing written): each rule this repair adds or proves is taken out of the code in
memory, and the bundle's own suites must turn red - test_hollow_framework2 and test_hollow_registry run whole (main()).
MB1/MB4/MB5/MB6r/MB7/MB9 are the verifier's (mut_v2.py, mut_v3.py; MB5 its own run showed missed too); MR1-MR3 are the
repair's own rules.  Prints CAUGHT or MISSED per mutation.  Run from the worktree root (hrun wp13 light ...)."""
import contextlib
import importlib.util
import inspect
import io
import os
import sys
import textwrap

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tests", path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


FW = load("tfw2", "test_hollow_framework2.py")
RG = load("treg", "test_hollow_registry.py")
from sentient.hollow import devices as D          # noqa: E402
from sentient.hollow import kindspec as K         # noqa: E402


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
    return list(mod.FAILS)


def patched(cls, meth, old, new=None):
    """cls.meth with the source text `old` replaced by `new` (each must occur exactly once; old may be a list of
    (old, new) pairs): (apply, undo)."""
    fn = getattr(cls, meth)
    src = textwrap.dedent(inspect.getsource(fn))
    for o, n_ in (old if isinstance(old, list) else [(old, new)]):
        assert src.count(o) == 1, (meth, o, src.count(o))
        src = src.replace(o, n_)
    ns = {}
    exec(compile(src, D.__file__, "exec"), D.__dict__, ns)
    return (lambda: setattr(cls, meth, ns[meth])), (lambda: setattr(cls, meth, fn))


def mutate(name, apply, undo):
    apply()
    try:
        a, b = run_main(FW), run_main(RG)
    finally:
        undo()
    fails = a + b
    print(("CAUGHT " if fails else "MISSED ") + name, ("(%d) %s" % (len(fails), fails[0][:150])) if fails else "",
          flush=True)
    return bool(fails)


res = {}
# -- the verifier's ---------------------------------------------------------------------------------------------------
ob = D.Kind.body_at


def mb1(self, dev, slot, n=None):
    a = dev["a"]
    return [a[0] + 0.5, a[1] + 0.0625, a[2] + 0.5], D.yaw_of(dev.get("f", 0))


res["MB1"] = mutate("MB1 Kind.body_at ignores the spec's slot cells (sc)", lambda: setattr(D.Kind, "body_at", mb1),
                    lambda: setattr(D.Kind, "body_at", ob))
ohf = D.held_flags
res["MB4"] = mutate("MB4 devices.held_flags returns nothing",
                    lambda: setattr(D, "held_flags", lambda kind, gen=1: {"sitting": False, "working": False,
                                                                           "lies": False}),
                    lambda: setattr(D, "held_flags", ohf))
ohf2 = D.held_flags
res["MB4b"] = mutate("MB4b devices.held_flags ignores the hive's generator (always gen 1)",
                     lambda: setattr(D, "held_flags", lambda kind, gen=1: ohf2(kind, 1)),
                     lambda: setattr(D, "held_flags", ohf2))
orc = D.recovery_kinds
res["MB5"] = mutate("MB5 recovery_kinds ignores the generator (the let-out reads v1 rows in a v2 hive)",
                    lambda: setattr(D, "recovery_kinds", lambda vital=None, gen=1: orc(vital, 1)),
                    lambda: setattr(D, "recovery_kinds", orc))
ap, un = patched(D.Devices, "put_record",
                 'self._leftovers(h2, d2, old["slot"], nid, None, by, "transfer")', "pass")
res["MB6r"] = mutate("MB6r put_record's move off the old place skips its leftovers (her old look stays)", ap, un)
ap, un = patched(D.Devices, "_update_held", 'self._look_slot(dev, ah["slot"], self._look_live(n))', "pass")
res["MB7"] = mutate("MB7 _update_held's re-occupation writes no look", ap, un)
ors = K.rested


def a9():
    def bad(med, for_kinds=(), purged=False, gen=1, body=None):
        import traceback
        st = traceback.extract_stack(limit=3)
        if any(f.name == "_rested" and f.filename.endswith("gallery.py") for f in st):
            for_kinds = tuple("staff" if f == "show" else f for f in for_kinds)
        return ors(med, for_kinds, purged, gen, body)
    K.rested = bad


res["MB9"] = mutate("MB9 gallery._rested's show gate swapped for the staff gate (only the gallery's call)", a9,
                    lambda: setattr(K, "rested", ors))
okw = K.kinds_with_hook
res["MB3"] = mutate("MB3 cantor._order without the feeders",
                    lambda: setattr(K, "kinds_with_hook", lambda hook, gen=1: () if hook == "serve" else okw(hook, gen)),
                    lambda: setattr(K, "kinds_with_hook", okw))
# -- the repair's own rules -------------------------------------------------------------------------------------------
ap, un = patched(D.Devices, "_leftovers", "self._look_slot(dev, slot, None)", "pass")
res["MR1"] = mutate("MR1 Devices._leftovers leaves the leaver's look on her freed place", ap, un)
ap, un = patched(D.Devices, "_leftovers", "(not occ[slot] or occ[slot] == nid)", "True")
res["MR1b"] = mutate("MR1b Devices._leftovers clears the look of whoever holds the place", ap, un)
ap, un = patched(D.Devices, "state", [('"lk": [lk[i] if occ[i] and i < len(lk)', '"lk": [lk[i] if i < len(lk)'),
                                      ("lk[i] = None ", "pass ")])
res["MR2"] = mutate("MR2 state() publishes and keeps a look on a free place", ap, un)
ap, un = patched(D.Devices, "_update_held", "look = self._look_live(n)", "look = None")
res["MR3"] = mutate("MR3 the first touch writes no look", ap, un)
ap, un = patched(D.Devices, "_update_held", "lk[ah[\"slot\"]] == look)", "lk[ah[\"slot\"]])")
res["MR3b"] = mutate("MR3b the first touch keeps a stale look (writes only a missing one)", ap, un)
print("SUMMARY caught %d of %d: missed %s" % (sum(res.values()), len(res), sorted(k for k, v in res.items() if not v)))
