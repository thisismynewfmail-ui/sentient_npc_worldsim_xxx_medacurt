"""each kind's row made wrong in one field: do the module, the husk/stub, the plan tables and a held woman's save survive?"""
import sys, os, json, io, contextlib
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,'tests')]; sys.dont_write_bytecode=True
key=sys.argv[1]
import importlib
mod=importlib.import_module("sentient.hollow.kspec."+key) if False else None
import importlib.util
# poison the row before kindspec loads it
import types
p=os.path.join(R,"sentient/hollow/kspec/%s.py"%key)
import sentient.hollow.kspec as KS0  # may import kindspec via the package
