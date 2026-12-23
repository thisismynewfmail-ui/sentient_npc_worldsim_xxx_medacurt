import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
def main():
    import test_hollow_castes2 as T
    from sentient.hollow import alien_actions as AA, chores as C
    AAH=AA.HollowLead; o1=AAH._by_tube; o2=AAH._board; o3=AAH._walk_on
    def bt(self,npc,ctx,her,goal):
        r=o1(self,npc,ctx,her,goal); print("  why",self.hive["eco"].get("fb"),(self.hive["eco"].get("line") or {}).get("pneuma"),[(d["id"],d["occ"],C.usable(d)) for k in C.transit_kinds() for d in C.of_kind(self.H,self.hive,k)]); print("by_tube",npc.id,self.v2,self.on_foot,self.to,C.deck_at(self.hive,npc.pos),C.deck_at(self.hive,goal),C.ride(self.H,self.hive,her.id,npc.pos,goal) is not None,r,flush=True); return r
    def wo(self,npc,ctx,her):
        import traceback
        h=self.hive
        print("walk_on",npc.id,self.board_t,[(u,C._keeper_ok(self.H,h,u,her.id,ctx.now()),C.home_deck(self.H,h,u),C.deck_at(h,self.H.s.npcs.active[u].pos),AA.hv(self.H.s.npcs.active[u]).get("lead"),getattr(self.H.s.npcs.brains[u].current,"name",0)) for u in self.H.units_of(h,"keeper")],h["orders"],flush=True); traceback.print_stack(limit=3)
        return o3(self,npc,ctx,her)
    AAH._by_tube=bt; AAH._walk_on=wo
    from sentient.hollow import devices as D
    ot=T.turned; op=D.Devices.put
    def put(self,n,did,slot,by=None,how="keeper",**k):
        r=op(self,n,did,slot,by=by,how=how,**k)
        if TRACE:
            import traceback
            print("PUT",getattr(n,"id",n),did,by,how,"->",r,round(self.H.now(),1)); traceback.print_stack(limit=6)
        return r
    D.Devices.put=put
    TRACE=[]
    def turned(x,*devs):
        TRACE.append(1)
        for d,*_ in devs: print("TURN",d["id"],d["occ"],[n.id for n in x.mgr.active.values() if (n.d.get("ahold") or {}).get("dev")==d["id"]])
        print([(u,x.mgr.active[u].d["hollow"].get("lead"),getattr(T.act(x,u),"name",0),getattr(T.act(x,u),"kw",0)) for u in T.keepers(x)],x.h["orders"],flush=True)
        return ot(x,*devs)
    T.turned=turned
    T.main(["777","--only","C4"])
if __name__=="__main__": main()
