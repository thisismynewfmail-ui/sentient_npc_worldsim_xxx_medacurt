import sys,os
sys.path[:0]=["tests","."]
import kinds as K, random
from kinds import *
random.seed(7)
ctx=K.Ctx("spinneret",7) if hasattr(K,"Ctx") else None
