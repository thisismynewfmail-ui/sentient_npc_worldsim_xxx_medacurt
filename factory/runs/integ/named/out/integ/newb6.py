import os, sys
ROOT=os.getcwd(); sys.path.insert(0,os.path.join(ROOT,"tests")); sys.path.insert(0,ROOT)
import test_hollow_background as T, hollowstand as HS
T.register()
with HS.lives(): T.sec_b6(); T.sec_b6_three()
print("pace",HS.Pace(30).slow())
