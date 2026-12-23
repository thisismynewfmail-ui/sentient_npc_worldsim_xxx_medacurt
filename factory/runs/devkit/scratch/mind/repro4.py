"""What the running game does with a broken text module: (a) a syntax slip, (b) a line of 120 characters."""
import sys, importlib, io, contextlib, traceback
W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.dont_write_bytecode = True
sys.path[:0] = [W, W + "/tests"]
import sentient.hollow as pk, os
draft = sys.argv[1]
base = os.path.join(draft, "sentient/hollow")
pk.__path__.insert(0, base)
import sentient.hollow.kspec as a, sentient.hollow.klines as b
for m, sub in ((a, "kspec"), (b, "klines")):
    m.__path__.insert(0, os.path.join(base, sub)); m.KINDS = tuple(m.KINDS) + ("demo",)
e = io.StringIO()
with contextlib.redirect_stderr(e):
    for name in ("sentient.hollow.captive_mind", "sentient.hollow.manager", "sentient.app"):
        try:
            importlib.import_module(name); print("   import %-32s fine" % name)
        except BaseException as x:
            print("   import %-32s %s: %s" % (name, type(x).__name__, str(x)[:110]))
    CM = sys.modules.get("sentient.hollow.captive_mind")
    if CM is not None and hasattr(CM, "_cl"):
        cl = CM._cl()
        print("   captive_mind._cl():", cl, "| what a woman in the HARVEST FRAME says then: %r" % CM._line(None, "frame.struggle", None))
print("   reported:", [x[:150] for x in e.getvalue().split("\n") if "Error" in x or "Hollow" in x][:3])
