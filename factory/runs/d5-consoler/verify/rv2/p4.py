import sys, json, copy, math, random
E='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d5-consoler'
sys.path[:0]=[E+"/tests",E]
import kinds as K
from kinds import *
from sentient.core import errors
import importlib
C=importlib.import_module("kinds.consoler")
seed=int(sys.argv[1]) if len(sys.argv)>1 else 5150
def sec(t): print("\n== "+t)
def ctx(): return K.Ctx("consoler",seed)
with K.as_live("consoler"):
    x=ctx(); k=x.k
    b=x.bed(mind=False); h=b.put("rested",fear=.9); b.run(5)
    r=b.act("song",None,C._tune(b)); print("song",r,"sab",b.dev.get("sab"),"alarm",b.hive.get("alarm"))
    r=b.act("song",None,[0.0,1.0,0.0]); print("bad song after",r,"sab",b.dev.get("sab"))
    b=x.bed(mind=False); h=b.put("rested",fear=.9); b.run(5); r=b.act("song",None,[0.99,0.99,0.99]); print("bad first",r,"sab",b.dev.get("sab"))
    # reed with an empty bank, second woman's voice
    b=x.bed(mind=False); h=b.put("rested",fear=.9); C._kin_voice(b,h); b.run(20); b.let_out(h,"freed"); b.run(2)
    h=b.put("rested",fear=.9); C._kin_voice(b,h,name="Bertha"); b.stock("voices",0.0); b.run(20)
    print("bank",b.stock("voices"),"vc",b.dev["st"]["vc"],k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["voice_of"])
    # creative: hidden player
    b=x.bed(mind=False); h=b.put("rested",fear=.9); b.run(5); b.H.s.player.gamemode="creative"; b.equip("iron_ingot")
    a0=json.dumps(b.hive.get("alarm"));
    for vb in ("collar","free"):
        r=b.act(vb,0 if vb=="free" else None,P.clue_st(b.H,b.hive,b.dev)["collar"] if vb=="collar" else None); print("creative",vb,r,"sab",b.dev.get("sab"),"alarm",a0,json.dumps(b.hive.get("alarm")))
