"""Sections up to the noise one; every bad goal of a minor printed with the walker's age and the stack that set it."""
import os, sys, traceback, math
ROOT=os.getcwd(); sys.path.insert(0,ROOT); f=os.path.join(ROOT,"tests","test_hollow_town_watch.py")
if __name__=="__main__":
    import types, multiprocessing
    T=types.ModuleType("ttw"); T.__file__=f; exec(compile(open(f,encoding="utf-8").read(),f,"exec"),T.__dict__)
    from sentient.ai import actions as A
    from sentient.hollow import route as RT
    go0=A.Action.go; seen=[0]
    def go(self,npc,ctx,goal,*a,**k):
        r=go0(self,npc,ctx,goal,*a,**k)
        tr=T.X.travellers
        if tr and npc in tr[:2] and self.goal is not None and seen[0]<12:
            h=RT.minor_hive(T.X.H,(self.goal[0]+.5,self.goal[1],self.goal[2]+.5))
            if h is not None:
                seen[0]+=1
                print("BADGOAL",T.X.s.tick_n,npc.id,npc.age,(T.X.s.npcs.index[npc.id] or {}).get("age"),self.name,goal,self.goal,r,ctx.minor_refused(npc,goal),"".join(traceback.format_stack(limit=6)[:-1]),flush=True)
        return r
    A.Action.go=go
    want=("sec_true_form","sec_back","sec_minors","sec_minor_travel","sec_minor_noise")
    T.SECTIONS=[x for x in T.SECTIONS if x[1].__name__ in want or getattr(x[1],"__wrapped__",x[1]).__name__ in want]
    print([x[0] for x in T.SECTIONS])
    ages={}
    sys.exit(T.main())
