import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
def main():
    import test_hollow_castes2 as T
    from sentient.hollow import alien_actions as AA, chores as C, cantor as CT
    tk=T.ticks; st={"n":0}
    def ticks(x,n,fn=None,every=5):
        st["n"]+=1; k=st["n"]
        def f(i):
            r=fn(i)
            if i%600==0 and n in (6000,9000) and k>2:
                for c in ("wright","drone"):
                    print("   ",k,i,c,[(u,C.home_deck(x.H,x.h,u),C.deck_at(x.h,x.mgr.active[u].pos),getattr(T.act(x,u),"name",None),getattr(T.act(x,u),"kw",{}).get("job") or (getattr(T.act(x,u),"kw",{}).get("chore") or {}).get("job"),(x.mgr.active[u].d["hollow"].get("goods"),x.mgr.active[u].d["hollow"].get("crate"),len(x.mgr.active[u].d["hollow"].get("haul") or ()))) for u in x.H.units_of(x.h,c)])
                print("    fb",x.h["eco"].get("fb"),[ (b or {}).get("n") for b in (x.h["eco"].get("logi") or {}).get("gullet") or ()],flush=True)
            return r
        r=tk(x,n,f if fn else None,every)
        if n==10:
            print("not still",[(u,x.mgr.active[u].d["hollow"]["caste"],getattr(T.act(x,u),"name",None),getattr(T.act(x,u),"uninterruptible",None),getattr(x.mgr.active[u],"hv_rt",{}).get("freeze_t"),x.H.now(),x.mgr.active[u].body.unconscious) for u in x.h["units"] if getattr(T.act(x,u),"name",None)!="hollow_still"])
        return r
    T.ticks=ticks
    T.main(["777","--only","K"])
if __name__=="__main__": main()
