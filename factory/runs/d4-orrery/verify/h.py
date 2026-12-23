import sys, os, json, copy, math, random
R="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-orrery-server"
sys.path[:0]=[R, R+"/tests"]
os.chdir(R)
import kinds as K
from sentient.hollow import panel as P, economy as ECO, devices as D, kindspec as KS, panel_math as PM, dev_cradle as DC
from sentient.core import errors
def ctx(seed=1): 
    c=K.Ctx("orrery",seed=seed); return c
def rec(b): return b.k.look(b.dev,0)
def loss(h,b):
    return h.body.blood_loss if h.n is not None else (DC.blood_now(h.med,b.now) or 0.0)
