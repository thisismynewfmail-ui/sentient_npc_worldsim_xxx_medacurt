import os,sys
R=os.environ.get("TREE","/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium-v/merged")
sys.path[:0]=[R+"/tests",R]; os.chdir(R); sys.dont_write_bytecode=True
import kinds as K
from kinds import D,ECO,KS,P,CM
from sentient.hollow import alloc as A, dev_somnarium as S
import sentient.hollow.dev_somnarium
def ctx(seed=3): return K.Ctx("somnarium",seed)
