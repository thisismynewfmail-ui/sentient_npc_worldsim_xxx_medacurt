import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
def main():
    import test_hollow_castes2 as T
    from sentient.hollow import alien_mind as AM, alien_actions as AA, chores as C, cantor as CT
    o=AM._distress; cs=AM._calm_seat; co=CT.order; st={"on":0}
    def di(H,ctx,n,hive,see,now,add):
        if AM.AA.CH().role_kinds("calm")==("tt_calm",):
            tab=C.table(H,hive,"frantic")
            print("D",n.id,round(now,1),[(x.id,AM._in_terror(x),round(now-tab.get(x.id,[now])[0],1),round(now-C.table(H,hive,"told").get(x.id,now),1)) for _,x in see["taken"]],getattr(H.s.npcs.brains[n.id].current,"name",0),hive["orders"],flush=True)
        return o(H,ctx,n,hive,see,now,add)
    def cs2(H,hive,her,dev):
        r=cs(H,hive,her,dev)
        print("  seat",r and r["id"],[(d["id"],C.usable(d),d.get("stand"),AA.lit(hive,d),H.devices.free_slot(d,her.id)) for k in C.role_kinds("calm") for d in C.of_kind(H,hive,k)],flush=True); return r
    def co2(hive,x,*a,**k):
        r=co(hive,x,*a,**k); print("  order",x,"->",r,flush=True); return r
    AM._distress=di; AM._calm_seat=cs2; CT.order=co2
    from sentient.hollow import devices as D
    import traceback
    for nm in ("put","release"):
        def mk(nm,f):
            def g(self,n,*a,**k):
                r=f(self,n,*a,**k)
                if self.H.now()>25 and self.H.now()<60:
                    print("DEV",nm,getattr(n,"id",n),[x for x in a if isinstance(x,(str,int,type(None)))],k.get("by"),"->",r,round(self.H.now(),2),"".join(traceback.format_stack(limit=5)[:-1]),flush=True)
                return r
            return g
        setattr(D.Devices,nm,mk(nm,getattr(D.Devices,nm)))
    T.main(["777","--only","C6"])
if __name__=="__main__": main()
