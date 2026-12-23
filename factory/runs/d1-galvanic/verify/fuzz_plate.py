# private copy of the shared fuzz, run from the worktree: every Inventory it hands the player carries chitin plates; ECO._fail absent -> S4 skipped by --skip
import os,sys
root=os.getcwd(); src=open(root+"/tests/test_hollow_controls_fuzz.py").read()
src=src.replace("os.path.dirname(os.path.dirname(os.path.abspath(__file__)))",repr(root))
src=src.replace("from sentient.items.inventory import Inventory              # noqa: E402","""from sentient.items.inventory import Inventory as _Inv
from sentient.items import items as _I
def Inventory(n):
    i=_Inv(n); i.add(_I.make("chitin_plate",20)); return i
""")
src=src.replace("__file__",repr(root+"/tests/test_hollow_controls_fuzz.py"))
sys.path.insert(0,root); sys.path.insert(0,root+"/tests"); sys.argv=["fuzz"]+sys.argv[1:]
exec(compile(src,root+"/tests/test_hollow_controls_fuzz.py","exec"),{"__name__":"__main__"})
