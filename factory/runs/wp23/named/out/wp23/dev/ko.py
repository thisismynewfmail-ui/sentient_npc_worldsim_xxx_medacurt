import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
def main():
    import test_hollow_castes2 as T
    from sentient.life import body as BD
    tk=T.ticks; seen={}
    def ticks(x,n,fn=None,every=5):
        def f(i):
            for u in (x.h or {}).get("units",()):
                a=x.mgr.active.get(u)
                if a is None: continue
                k=(a.body.unconscious,a.state)
                if seen.get(u)!=k and (a.body.unconscious or u in seen):
                    b=a.body
                    print("KO",u,a.d["hollow"]["caste"],k,[round(v,2) for v in a.pos],"hp",round(b.health(),2),"blood",b.blood,"energy",b.energy,"hunger",b.hunger,"effects",b.effects,"combat",getattr(a,"combat",None),{k:round(p["hp"],1) for k,p in b.parts.items()},x.H.now(),flush=True)
                    seen[u]=k
            return fn(i) if fn else False
        return tk(x,n,f,1 if fn is None else every)
    T.ticks=ticks
    T.main(["777","--only","C8"])
if __name__=="__main__": main()
