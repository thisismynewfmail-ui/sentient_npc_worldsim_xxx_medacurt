import sys,traceback,builtins
sys.path.insert(0,sys.argv[1])
import importlib.abc
class F(importlib.abc.MetaPathFinder):
    def find_spec(s,n,p,t=None):
        if n=='sentient.life': traceback.print_stack(limit=30)
        return None
sys.meta_path.insert(0,F())
import sentient.hollow.kindspec
