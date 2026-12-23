"""How often does a ring nobody has touched strike and stutter, near the player?  And the same ring out of the world."""
import os, sys, random
ROOT=os.environ.get("LROOT","/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d1-lung-server")
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
for seed in [int(x) for x in sys.argv[1].split(",")]:
    for who in ("rested","calm"):
        for scale in (1.0,):
            random.seed(seed); ctx=TK.Run("lung",seed,verbose=False).ctx()
            bed=ctx.bed(mind=True); six=[bed.put(who) for _ in range(6)]
            rh=[];modes={};mask=[]
            for i in range(110):
                bed.run(3,scale=scale)
                rh.append(bed.eco["line"]["rhythm"]); mask.append(bin(bed.dev["st"]["mask"]).count("1"))
                for h in six:
                    if h.held: modes[h.mode]=modes.get(h.mode,0)+1
            tot=sum(modes.values()) or 1
            random.seed(seed); c2=TK.Run("lung",seed,verbose=False).ctx(); far=c2.bed(mind=True)
            s2=[far.put(who,out=True) for _ in range(6)]; far.run(330)
            print(seed,who,"stutters in 330 s:",bed.dev["st"]["stut"],"first at",(bed.dev["proc"].get("log") or [["",0,0]])[0][2]-5000,"mean rhythm %.2f"%(sum(rh)/len(rh)),"last %.2f"%rh[-1],"| out of the world %.2f"%far.eco["line"]["rhythm"],"| masks %.1f"%(sum(mask)/len(mask)),"| share of time",{k:round(v/tot,2) for k,v in modes.items()},"docile",[round(h.med.get("docile",0) or 0,2) for h in six],flush=True)
