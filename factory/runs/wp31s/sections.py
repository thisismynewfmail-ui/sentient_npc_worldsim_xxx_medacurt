"""Processor time of each section of tests/test_hollow_registry.py, in the tree it is started from."""
import contextlib, io, os, sys, time
sys.path.insert(0, os.path.join(os.getcwd(), "tests")); sys.path.insert(0, os.getcwd())
CPU = time.process_time
t = CPU()
import test_hollow_registry as T
out = [("import of the suite and the registry", CPU() - t)]
t = CPU()
import sentient.hollow.devices
out.append(("the game's imports (devices, with every kind's class)", CPU() - t))
seed = 20261214
for name, args in (("shared_numbers", ()), ("rows_validate", ()), ("block_pin", ()), ("validator_refusals", ()), ("dsl_semantics", ()),
                   ("compiled_equals_test", (seed,)), ("todays_values", ()), ("v1_tables", (seed,)), ("other_sites", (seed,)),
                   ("gallery_rested", ()), ("r1_r2_r10", ()), ("r11_world", (seed,)), ("accessors", ()), ("strings", ()),
                   ("factory_shared", ()), ("factory_items", ()), ("docs_index", ()), ("dump_roundtrip", ()), ("clean_import", ())):
    t = CPU()
    with contextlib.redirect_stdout(io.StringIO()):
        getattr(T, name)(*args)
    out.append((name, CPU() - t))
for n, s in out:
    print("%-55s %.3f" % (n, s))
print("%-55s %.3f" % ("all", sum(s for _, s in out)))
