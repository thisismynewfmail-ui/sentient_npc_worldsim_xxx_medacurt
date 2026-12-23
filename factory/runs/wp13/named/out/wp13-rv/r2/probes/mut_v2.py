"""My own mutations (in-process, nothing written): does a suite turn red when the rule goes?"""
import contextlib, copy, importlib.util, inspect, io, os, sys, textwrap, types
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tests", path))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
FW = load("tfw2", "test_hollow_framework2.py")
RG = load("treg", "test_hollow_registry.py")
from sentient.hollow import devices as D, kindspec as K, cantor as C
def run(name, suite_mod, sections, apply, undo):
    suite_mod.FAILS.clear()
    apply()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for s in sections:
                s()
    except Exception as e:
        suite_mod.FAILS.append("raised %r" % e)
    finally:
        undo()
    print(("CAUGHT " if suite_mod.FAILS else "MISSED ") + name, suite_mod.FAILS[:1])
def all_fw():
    return [FW.look_grammar, lambda: FW.looks_written(5), FW.geometry, FW.power_and_state, FW.temp_band, FW.consoles,
            FW.hold_k, FW.records, FW.session_end, FW.cage_blame]
def all_rg():
    return [lambda: RG.r11_world(20261214), RG.r1_r2_r10]
# MB1: Kind.body_at ignores the spec's slot cells (sc)
ob = D.Kind.body_at
def mb1(self, dev, slot, n=None):
    a = dev["a"]; return [a[0] + 0.5, a[1] + 0.0625, a[2] + 0.5], D.yaw_of(dev.get("f", 0))
run("MB1 Kind.body_at ignores sc (stubs' bodies all on the anchor)", FW, all_fw(), lambda: setattr(D.Kind, "body_at", mb1), lambda: setattr(D.Kind, "body_at", ob))
# MB2: the berth's 0.15 roll drawn twice (the roll first in each rule)
be = copy.deepcopy(K.SPECS["berth"]["exit"])
def a2():
    K.SPECS["berth"]["exit"] = [([["roll", "<", 0.15], ["idx.read", "is", False]], ("memory",), "needed"),
                                ([["roll", "<", 0.15], ["idx.read", "is", True]], ("@wants", "frame"), "needed")]
def u2(): K.SPECS["berth"]["exit"] = be
run("MB2 berth roll drawn twice", RG, all_rg(), a2, u2)
# MB3: _order without the feeders (a crowned worker sent to the vine is not walked by her crown)
okw = K.kinds_with_hook
run("MB3 _order: no feeders", RG, all_rg(), lambda: setattr(K, "kinds_with_hook", lambda hook, gen=1: () if hook == "serve" else okw(hook, gen)), lambda: setattr(K, "kinds_with_hook", okw))
# MB4: held flags all False (the echo no longer sits; the loom no longer sits/works)
ohf = D.held_flags
run("MB4 held_flags all False", FW, all_fw(), lambda: setattr(D, "held_flags", lambda kind, gen=1: {"sitting": False, "working": False, "lies": False}), lambda: setattr(D, "held_flags", ohf))
run("MB4b held_flags all False (registry suite)", RG, all_rg(), lambda: setattr(D, "held_flags", lambda kind, gen=1: {"sitting": False, "working": False, "lies": False}), lambda: setattr(D, "held_flags", ohf))
# MB5: the vital floor's let-out ignores the generator (a v2 hive's berth takes 'air')
orc = D.recovery_kinds
run("MB5 recovery_kinds ignores gen", FW, all_fw(), lambda: setattr(D, "recovery_kinds", lambda vital=None, gen=1: orc(vital, 1)), lambda: setattr(D, "recovery_kinds", orc))
# MB6: put_record's move off the old place keeps the old look
src = inspect.getsource(D.Devices.put_record)
assert "self._look_slot(d2, old[\"slot\"], None)" in src
src6 = textwrap.dedent(src).replace("self._look_slot(d2, old[\"slot\"], None)", "pass")
ns = {}
exec(compile(src6, D.__file__, "exec"), D.__dict__, ns)
opr = D.Devices.put_record
run("MB6 put_record's move keeps the old place's look", FW, all_fw(), lambda: setattr(D.Devices, "put_record", ns["put_record"]), lambda: setattr(D.Devices, "put_record", opr))
# MB7: _update_held's re-occupation writes no look
src = inspect.getsource(D.Devices._update_held)
key = "self._look_slot(dev, ah[\"slot\"], self._look_live(n))"
if key in src:
    src7 = textwrap.dedent(src).replace(key, "pass")
    ns7 = {}
    exec(compile(src7, D.__file__, "exec"), D.__dict__, ns7)
    ouh = D.Devices._update_held
    run("MB7 _update_held re-occupation writes no look", FW, all_fw(), lambda: setattr(D.Devices, "_update_held", ns7["_update_held"]), lambda: setattr(D.Devices, "_update_held", ouh))
# MB8: state() publishes a look only where... (reverse: publishes looks for empty places) - already the code; skip
# MB9: gallery _rested ignores the show mark
from sentient.hollow import gallery as G
ors = K.rested
run("MB9 gallery show gate = staff gate", RG, all_rg() + [RG.accessors], lambda: setattr(K, "rested", lambda med, for_kinds=(), purged=False, gen=1, body=None: ors(med, tuple("staff" if f == "show" else f for f in for_kinds), purged, gen, body)), lambda: setattr(K, "rested", ors))
# MB10: cantor.ask's recovery kinds = cradle only
orf = K.recovery_for
run("MB10 recovery_for(None,1) = cradle only", RG, all_rg(), lambda: setattr(K, "recovery_for", lambda need=None, gen=1: ("cradle",)), lambda: setattr(K, "recovery_for", orf))
