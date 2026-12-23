"""a kind whose module does not load AND whose row reads a dial / is capped by volume alone: does the husk register?"""
import sys, os, traceback
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,'tests')]; sys.dont_write_bytecode=True
import hollowstand as HS
from sentient.hollow import devices as D, kindspec as K
def go(what, **row):
    HS.standin_kind("zzz", slots=1, holds=True, pose="zzz", **row)
    K.SPECS["zzz"]["live"]=True
    D.KINDS.pop("zzz")
    try:
        D.load_kinds(); print(what, "-> husk", type(D.KINDS.get("zzz")).__name__)
    except Exception as e: print(what, "-> load_kinds RAISED", type(e).__name__, e)
    HS.forget_kind("zzz")
go("plain")
go("volume alone", session={"kind":"session","cap_vol":{"ml":300.0}})
ch={"job":"tend","caste":("drone",),"when":[["dev.p.haze",">",0.1]],"w":1.0}
try: go("dial in a chore", chores=(ch,))
except Exception as e: print("row", e)
try: go("dial in an exit", exit=(([["dev.p.haze",">",0.1]],"pen","done"),))
except Exception as e: print("row", e)
