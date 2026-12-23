import sys
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d3-tally-m"
sys.path[:0]=[W,W+"/tests"]
import test_hollow_growth as G
from sentient.hollow import devices as D, dev_tally as T, alarm as AL
from sentient.core import errors
def scene(X):
    H,h,s=X.H,X.h,X.s; dev=[d for d in h["devices"].values() if d["kind"]=="tally"][0]; idx=s.npcs.index
    held=[n for n in T.held_nids(h) if T.held_nids(h)[n] is not None]; print("held",len(held))
    for i,n in enumerate(held[:4]): idx[n].setdefault("med",{})["band"]="b:%s:%d"%(h["id"],i)
    def run(k,d=5.0):
        for _ in range(k): s.clock.t+=d; H.devices.work(h,d,s.clock.t); G.ticks(s,1)
    run(3); print("census",{k:(r["name"],r["dev"],r["dim"]) for k,r in T.census(h).items()})
    s.player.gamemode="creative"; from sentient.hollow import player_hidden; print("hidden",player_hidden(s))
    nid=held[0]; d2=T.held_nids(h)[nid]; got=[]; real=AL.raise_alarm
    def spy(HH,hv,why,lv,by,nid=None,pos=None,noise=None):
        r=real(HH,hv,why,lv,by,nid=nid,pos=pos,noise=noise); got.append((why,lv,by,nid,r)); return r
    AL.raise_alarm=spy
    a0=h.get("alarm"); H.devices.free_slot_by(h,d2,d2["occ"].index(nid),s.player.id,None); H.escaped(nid,h); a1=h.get("alarm"); print("freed by the hidden player:",a0,"->",a1,got)
    got.clear(); run(270); print("PLAIN raised",got); got.clear()
    # a second one, the drum tangled by the hidden player first
    s.player.gamemode='creative'; lit={r['nid'] for r in T.census(h).values() if not r['dim']}; nid=[n for n,dd in T.held_nids(h).items() if dd is not None and n in lit][0]; print('second',nid); H.devices.by_kind if hasattr(H.devices,"by_kind") else None
    from sentient.hollow import economy as ECO
    H.devices.KINDS if hasattr(H.devices,"KINDS") else None
    kk=D.KINDS["tally"]; ECO.sabotage(H,h,dev,"freeze:census:1",s.player.id); kk.do_tangle(H,h,dev,None,None,s.player.id,None)
    run(2); d2=T.held_nids(h)[nid]; H.devices.free_slot_by(h,d2,d2["occ"].index(nid),s.player.id,None); H.escaped(nid,h); run(2); got.clear(); s.player.gamemode="survival"
    run(280); print("TANGLED raised",got, [ (r["dim"],r.get("hush")) for r in T.census(h).values() if r["nid"]==nid], "her band", (idx[nid].get("med") or {}).get("band")); r=T.census(h).get("b:%s:0"%h["id"]); print("a game day on: raised",got,"rec",r and (r["dim"],r.get("q")))
    # survival: the panel in a real session
    s.player.gamemode="survival"
    print("errors",errors.counts())
if __name__=="__main__":
    G.WORLD=[("tally",scene)]; G.world(int(sys.argv[1]))
