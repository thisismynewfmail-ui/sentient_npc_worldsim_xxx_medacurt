import sys, os, tempfile, time, traceback, shutil
sys.path[:0]=[os.getcwd()+"/tests",os.getcwd()]
import test_hollow_growth as G
from sentient.app import App
from sentient.core import errors
from sentient.persist import writer
from sentient.hollow import economy as ECO, dev_carillon as DC
def main():
    global bad
    data=tempfile.mkdtemp(prefix="hollow_car_"); app=None
    def ck(c,w):
        global bad; bad+=not c; print("ok  " if c else "FAIL",w,flush=True); return c
    try:
        app=App(G.ROOT,data); app.settings["llm"]["enabled"]=False; app.settings["gameplay"]["autosave_minutes"]=0
        app.new_world({"name":"Bells","seed":41,"size":2048,"party":False,"world":{"hollow":"off"}})
        while not (app.job.get("done") or app.job.get("error")): time.sleep(.2)
        s=app.session; s.stop(); ws=G.FakeWS(); conn=app.connect(ws); s._handle(conn,{"t":"join","mature":True})
        G.load_round(s,s.player.pos[0],s.player.pos[2],2); s.player.body.immortal=True; G.ticks(s,40)
        H=s.hollow; h=G.found_v2(s,H,"labor","large",73); ck(h is not None,"a v2 hive founded")
        if "eco" not in h: ECO.init_eco(h,H.plans[h["id"]],s.clock.t)
        dev=next((d for d in h["devices"].values() if d["kind"]=="carillon"),None)
        if ck(dev is not None,"the hive has its Carillon: %s"%(dev and {k:dev.get(k) for k in ("id","a","st","peal","stand","hall")})):
            a=dev['a']; s.player.pos=[a[0]+.5,a[1]+.05,a[2]+2.5]
            try: G.load_round(s,a[0],a[2],2)
            except Exception: traceback.print_exc()
            c0=dev["st"].get("call",0); t0=time.time(); G.ticks(s,600)
            print("600 ticks %.1f s, clock %.0f"%(time.time()-t0,s.clock.t),dev["st"],dev.get("proc"))
            k=H.devices.kind("carillon") if hasattr(H.devices,"kind") else DC.Carillon
            from sentient.hollow import devices as D
            k=D.KINDS["carillon"] if hasattr(D,"KINDS") and isinstance(D.KINDS,dict) else k
            n0=dev["st"]["call"]; ok=k.play(H,h,dev,"work","hive"); ck(ok and dev["st"]["call"]==n0+1,"it rings when the hive asks (%s)"%ok)
            ck(isinstance(dev["st"].get("clue"),dict),"its drum wears its pins %s"%dev["st"].get("clue"))
            spec=H.devices.panel_spec(s.player if False else h,dev) if False else None
            s._handle(conn,{"t":"hdev_open","pos":list(a)}); G.ticks(s,60)
            ms=[m for m in getattr(ws,"msgs",getattr(ws,"sent",[])) if isinstance(m,dict)]
            kinds={}; 
            for m in ms: kinds[m.get("t")]=kinds.get(m.get("t"),0)+1
            print({k:v for k,v in kinds.items() if "hdev" in str(k) or k=="fx"})
            ck(any(m.get("t")=="fx" and m.get("kind")=="hollow_peal" for m in ms) ,"the peal reached the player's browser")
        ck(not errors.counts(),"no error reported (%s)"%(errors.counts(),))
    except Exception: traceback.print_exc(); bad+=1
    finally:
        try: app and app.unload()
        except Exception: traceback.print_exc()
        writer.flush(); shutil.rmtree(data,ignore_errors=True)
    print("%d failed"%bad); sys.exit(1 if bad else 0)


bad=0
if __name__=='__main__': main()
