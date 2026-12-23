"""p6 with background.TURNS_MAX raised (60: a stepped device's turn every 20 s in a one-day step too) and SUB_MAX - is
the one-day step's divergence the coarser turns?"""
import os, sys
WT = sys.argv[1]
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests")); sys.dont_write_bytecode = True
from sentient.hollow import background as BG
BG.TURNS_MAX = int(os.environ.get("TMAX", "60"))
BG.SUB_MAX = int(os.environ.get("SMAX", str(BG.SUB_MAX)))
sys.argv = [sys.argv[0], WT]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "p6_d6_steps.py")).read())
