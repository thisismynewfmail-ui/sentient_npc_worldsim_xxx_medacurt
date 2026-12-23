"""The Censer in a real session: founded with its row live, its chunks loaded, women of a town stood under it, the clock on, its panel opened, saved and loaded."""
import sys, os, time, tempfile, shutil, json, traceback
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
def main():
    import test_hollow_growth as TG
    from sentient.app import App
    from sentient.core import errors
    from sentient.hollow import devices as D, economy as ECO, dev_censer as DC
    errors.reset(); data=tempfile.mkdtemp(prefix="v_censer_"); app=None; t0=time.time()
    def P(*a): print("[%4.0f]"%(time.time()-t0),*a,flush=True)
    try:
        app=App(R,data); app.settings["llm"]["enabled"]=False; app.settings["gameplay"]["autosave_minutes"]=0
        app.new_world({"name":"Censer","seed":4242,"size":2048,"party":False,"world":{"hollow":"off"}})
        while not (app.job.get("done") or app.job.get("error")): time.sleep(.2)
        P("world",app.job.get("error"))
        s=app.session; s.stop(); ws=TG.FakeWS(); conn=app.connect(ws); s._handle(conn,{"t":"join","mature":True})
        TG.load_round(s,s.player.pos[0],s.player.pos[2],2); s.player.body.immortal=True; TG.ticks(s,40)
        H=s.hollow; h=TG.found_v2(s,H,"harvest","medium",11); P("hive",h and h["id"],h and h.get("gen"))
        if "eco" not in h or not h["eco"]: ECO.init_eco(h,H.plans[h["id"]],s.clock.t)
        cs=[d for d in h["devices"].values() if d["kind"]=="censer"]; P("censers",[(d["id"],d["a"],d.get("hang"),d.get("hall")) for d in cs])
        d=cs[0]; k=D.KINDS["censer"]; a=d["a"]
        s.player.gamemode="creative"
        s.player.pos=[a[0]+1.5,float(a[1]),a[2]+.5]; TG.load_round(s,a[0],a[2],2); TG.ticks(s,20)
        P("block there",s.world.get(*a),"tile",{x:(s.world.tile(*a) or {}).get(x) for x in ("kind","dev","st","g")} if hasattr(s.world,"tile") else "-")
        c=k.gills(d); hang=d.get("hang"); P("hang cell air?",s.world.get(*[int(x) for x in hang]))
        folk=[n for n in s.npcs.active.values() if n.d.get("ahold") is None and not D._eco() is None and getattr(n,"age",0)>=18 and n.id not in h.get("units",())]
        from sentient.hollow import is_hollow
        folk=[n for n in folk if not is_hollow(n)][:5]; P("adults of a town in the world",len(folk))
        spots=[[c[0]+dx,float(a[1]),c[2]+dz] for dx,dz in ((0,2),(1,-2),(0,4),(-1,0),(0,-4))]
        n0=k.look(d)["n"]; rows=[]
        for i in range(2400):
            s.player.pos=[a[0]+1.5,float(a[1]),a[2]+.5]
            for n,p in zip(folk,spots):
                n.pos[:]=p
                if i<1200: n.mind.emotions.update(fear=1.0,anxiety=1.0,anger=.6)
            s._tick(.05)
            if i%200==0: rows.append((i//20,d["st"].get("dq"),d["st"].get("hz"),k.look(d)["n"]-n0,[round(n.body.sedation,2) for n in folk],[round(n.mind.emotions.get("fear",0),2) for n in folk], k.held_back(H,k.below(H,d))))
        for r in rows: P(r)
        P("clock scale", s.clock.t)
        # the hive's work by hand, so the breath certainly comes
        for i in range(140):
            for n,p in zip(folk,spots): n.pos[:]=p; n.mind.emotions.update(fear=1.0,anxiety=1.0,anger=.6)
            s.clock.t+=1; k.work(H,h,d,1.0,s.clock.t); s._tick(.05)
        P("by hand: st",d["st"],"breaths",k.look(d)["n"],"held by",k.held_back(H,k.below(H,d)),"below",len(k.below(H,d)))
        P("sedation",[(round(n.body.sedation,2),round(n.body.consciousness,2)) for n in folk],"stress",[round(getattr(n.mind,"stress",0),2) for n in folk])
        P("effects saved",[json.dumps(n.body.to_json()["effects"]) for n in folk][:2])
        mgr=s.npcs; n=folk[0]
        for i in range(60):
            n.pos[:]=spots[0]; s.clock.t+=1; k.work(H,h,d,1.0,s.clock.t)
        P("before: fear",round(n.mind.emotions["fear"],3),"eye",k.look(d)["eyes"].get(n.id),"hz",d["st"]["hz"])
        nid=n.id; raw=k.look(d)["eyes"][nid][0]; mgr.release(nid); P("released; in the world:",nid in mgr.active)
        for i in range(8): s.clock.t+=50; k.work(H,h,d,50.0,s.clock.t)
        P("eye while away",k.look(d)["eyes"].get(nid),"hz",d["st"]["hz"])
        d["st"]["cap"]=True
        m=mgr.activate(nid); P("back: fear",round(m.mind.emotions["fear"],3))
        for i in range(400): s.clock.t+=1; k.work(H,h,d,1.0,s.clock.t)
        P("haze gone hz",d["st"]["hz"],"fear",round(m.mind.emotions["fear"],3),"her own was",raw)
        P("errors",errors.counts())
    except Exception: traceback.print_exc()
    finally:
        try: app and app.unload()
        except Exception: traceback.print_exc()
        shutil.rmtree(data,ignore_errors=True)
if __name__=="__main__":
    import multiprocessing; multiprocessing.freeze_support(); main()
