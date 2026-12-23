import sys,os; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import hollowstand as HS, test_hollow_logistics as TL, test_hollow_transit as T
from sentient.hollow import kindspec as KS
o=TL.rig; T.TL.rig=lambda kinds=None,player=TL.FAR: o(kinds=kinds or tuple(KS.SPECS),player=player)
T.w3(); T.w4(); T.w10()
