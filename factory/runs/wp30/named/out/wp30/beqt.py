import sys,os,time,tempfile,shutil,random,json,math,collections
sys.path[:0]=[os.getcwd(),"tests"]
import test_hollow_factory_world as T
from sentient.core import errors
from sentient.hollow import economy as ECO, logistics as L
def dump(run,hid,tag):
    H=run.H; h=H.hives[hid]; v=ECO.view(h); lg=L._st(h)
    ents=collections.Counter()
    for e in run.s.entities.list if hasattr(run.s.entities,"list") else run.s.entities.items.values():
        if getattr(e,"owner",None)=="hive:"+hid: ents[e.item["k"]]+=e.item.get("n",1)
    sh=lambda d:{k:round(x,2) for k,x in d.items() if isinstance(x,(int,float)) and abs(x)>.005}
    print("==",tag,"line",sh(v["line"]),"fb",v["fb"])
    print("  stock",sh({k:x for k,x in v["stock"].items() if isinstance(x,(int,float))}))
    print("  pipe",L.pipeline(h),"items",dict(ents))
    tr=collections.Counter()
    for d in h["devices"].values():
        for r,x in (d.get("tray") or {}).items(): tr[d["kind"]+":"+r]+=x
    print("  trays",sh(tr),"line",[b["n"] for b in lg["line"]],"gullet",[b["n"] for b in lg["gullet"]],"fly",len(lg["fly"]))
    st=h["eco"]["stats"]; print("  made",{k:(sh(x) if isinstance(x,dict) else x) for k,x in st.items() if k in("made","used","spill","looted","debt")},flush=True)
class B(T.Ledger):
    def __init__(self,H,h):
        super().__init__(H,h); self.k=collections.Counter(); self.n=0; self.last={}; self.trans=collections.Counter(); self.mv=collections.Counter(); self.on=0; self.lat=[]; self.osince={}
    def sample(self):
        super().sample(); H=self.H; h=H.hives[self.id]; self.n+=1; now=H.now()
        for d in h["devices"].values():
            for o in d.get("occ") or ():
                if o: self.k[d["kind"]]+=1; self.k["ACT:"+d["kind"]]+= o in H.s.npcs.active
        self.k["pen"]+=self.rows[-1]["pen"]; self.k["loose"]+=self.rows[-1]["loose"]
        self.k["orders"]+=len(h.get("orders") or ()); self.k["moves"]+=len(h.get("moves") or ()); self.k["act"]+=sum(1 for x in h["captives"] if x in H.s.npcs.active)
        for x in h["captives"]:
            st=(H.s.npcs.index[x].get("taken") or {}); w=(st.get("dev") or st.get("pen") or st.get("stage") or "?"); w=w if "pen" in str(w) else w
            kd=(H.devices.get(w)[1] or {}).get("kind") if isinstance(w,str) and H.devices.get(w)[1] else ("pen" if "pen" in str(w) else str(w))
            if self.last.get(x) not in (None,kd): self.trans[(self.last[x],kd)]+=1
            self.last[x]=kd
        cur=set()
        for o in list(h.get("orders") or ())+list(h.get("moves") or ()):
            key=(o["id"],o["to"],round(o.get("t",0))); cur.add(key); self.osince.setdefault(key,(now,o.get("why"),"eta" in o and "legs" in o))
        for key in list(self.osince):
            if key not in cur: t,why,m=self.osince.pop(key); self.lat.append((str(why).split(":")[0],now-t))
    def show(self):
        print("  mean occ",{k:round(v/self.n,1) for k,v in sorted(self.k.items())}); print("  moves",self.trans.most_common(24))
        by=collections.defaultdict(list); [by[w].append(t) for w,t in self.lat]
        print("  waited (why: n, mean clock s)",{w:(len(v),round(sum(v)/len(v))) for w,v in by.items()},flush=True)
def tracing(H,hid):
    from sentient.hollow import background as BG
    from sentient.hollow import alien_actions as AA
    prev={}
    t0=[None]
    def look(tag=""):
        h=H.hives[hid]; now=H.now(); t0[0]=t0[0] or now; cur={}
        for o in h.get("orders") or (): cur[o["id"]]=("order",o["to"],o.get("why"),o.get("by"))
        for m in h.get("moves") or (): cur[m["id"]]=("move",m["to"],m.get("why"),round(m["eta"]-now))
        for x in h["captives"]:
            tk=H.s.npcs.index[x].get("taken") or {}; cur[x]=(cur.get(x,(None,)*4))[:3]+(tk.get("dev") or tk.get("pen") or tk.get("stage"), "ACT" if x in H.s.npcs.active else "out")
        for x,v in cur.items():
            if prev.get(x)!=v: ev.append((round(now-t0[0]),x,prev.get(x),v))
            prev[x]=v
    ev=[]
    return look,ev
def main():
    seed=int(sys.argv[1]) if len(sys.argv)>1 else 4242
    T.only_live("v1"); data=tempfile.mkdtemp(prefix="beq_"); run=T.Run(data).new(seed); s=run.s
    run.around(s.player.pos[0],s.player.pos[2],2); run.ticks(20)
    towns=sorted((t for t in s.towns if not t.get("destroyed")),key=lambda t:math.hypot(t["x"]-s.player.pos[0],t["z"]-s.player.pos[2]))
    h=next((h for h in (run.H.found_hive(t,random.Random(seed+j),"labor","small") for j,t in enumerate(towns[:14])) if h),None)
    print("small at",h["x"],h["y"],h["z"])
    if "small" not in sys.argv: h=T.beside(run,h,"large","harvest",seed+100)
    hid=h["id"]; print(hid,h["x"],h["y"],h["z"])
    s.player.pos=T.aside(run.H); run.ticks(5); run.unload(); twin=data+"_t"; shutil.copytree(data,twin)
    for where,d in((hid,data),(None,twin)):
        run=T.Run(d).load(); look,ev=tracing(run.H,hid); st0=run.H.step
        def step(dt,st0=st0,look=look): st0(dt); look()
        run.H.step=step
        b=B(run.H,run.H.hives[hid])
        for q in range(2 if 'short' in sys.argv else 4):
            T.a_day(run,[b],6.0,where); dump(run,hid,("watched" if where else "alone")+" h%d %s"%((q+1)*6,b.line()))
        b.show()
        import collections as C
        for x in sorted({e[1] for e in ev})[:12]:
            print("HER",x); [print("   ",e[0],e[2],"->",e[3]) for e in ev if e[1]==x][:60]
        print("errors",errors.counts()); run.unload()
    shutil.rmtree(data,ignore_errors=True); shutil.rmtree(twin,ignore_errors=True)
if __name__=="__main__":
    import multiprocessing; multiprocessing.freeze_support(); main()
