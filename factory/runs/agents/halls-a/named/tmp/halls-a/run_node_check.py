import sys, os
W=sys.argv[1]; name=sys.argv[2]
sys.path.insert(0,W); sys.path.insert(0,W+'/tests'); os.chdir(W); sys.dont_write_bytecode=True
import importlib.util
sp=importlib.util.spec_from_file_location('tt','tests/%s.py'%name); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
m.node_check()
