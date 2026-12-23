import os, sys
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT); sys.path.insert(0,os.path.dirname(__file__))
src=open(os.path.join(os.path.dirname(__file__),"old_bg.py")).read()
import types; T=types.ModuleType("old_bg"); T.__file__=os.path.join(ROOT,"tests","x.py"); sys.modules["old_bg"]=T; exec(compile(src,"old_bg","exec"),T.__dict__)
import hollowstand as HS
T.register()
with HS.lives(): T.sec_b6(); T.sec_b6_three()
print("pace",HS.Pace(30).slow())
