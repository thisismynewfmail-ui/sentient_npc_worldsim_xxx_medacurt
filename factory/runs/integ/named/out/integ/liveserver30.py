"""The real server on a scratch world: found a small and a large v2 hive through F6's message, live near and far, open every
kind's panel, save, reload.  usage: liveserver.py [near_s far_s]"""
import json, os, shutil, sys, tempfile, time, collections, traceback
ROOT=os.getcwd(); sys.path.insert(0,ROOT); sys.path.insert(0,os.path.join(ROOT,"tests"))
from smoke_server import http
from wsclient import WSClient
BAD=[]
def check(c,w):
    print(("ok   " if c else "FAIL ")+w,flush=True)
    if not c: BAD.append(w)
    return c
def main():
    near_s,far_s=[float(x) for x in (sys.argv[1:3] or ("110","110"))]
    from sentient.app import App
    from sentient.net.server import serve
    from sentient.core import errors
    data=tempfile.mkdtemp(prefix="integ-live-")
    app=App(ROOT,data); app.settings["llm"]["endpoint"]="http://127.0.0.1:9/v1"; app.llm.configure()
    srv,th,port=serve(app,os.path.join(ROOT,"web"),"127.0.0.1",8872)
    def ready():
        while True:
            j=http(port,"/api/state")[1].get("job") or {}
            if j.get("done") or j.get("error"): return j
            time.sleep(.4)
    def seen(tag):
        e=list(errors._seen); check(not e,"%s: no error reported (%d: %s)"%(tag,len(e),[str(x)[:300] for x in e[:4]]))
    try:
        t=time.time(); http(port,"/api/new",{"name":"Live","seed":4242,"size":4096}); j=ready(); check(not j.get("error"),"world in %.0f s"%(time.time()-t))
        def join():
            ws=WSClient("127.0.0.1",port); ws.wait(lambda m:m.get("t")=="hello"); ws.send({"t":"join"}); w=ws.wait(lambda m:m.get("t")=="welcome",60); return ws,w
        ws,wel=join(); s=app.session; H=s.hollow; ws.send({"t":"creative","on":True})
        towns=sorted([t for t in s.towns if not t.get("destroyed")],key=lambda t:abs(t["x"]-wel["player"]["pos"][0])+abs(t["z"]-wel["player"]["pos"][2]))
        made=[]
        for size,doc in (("small","labor"),("large",sys.argv[3] if len(sys.argv)>3 else "harvest")):
            for tw in towns[:10]:
                before=set(H.hives); t=time.time()
                ws.send({"t":"hollow_admin","op":"hive_found","pos":[tw["x"],64,tw["z"]],"size":size,"doctrine":doc})
                mine=lambda: [i for i in set(H.hives)-before if H.hives[i]["size"]==size and H.hives[i]["doctrine"]==doc]
                while time.time()-t<400 and not mine():
                    if any(m.get("t")=="notify" and "No hive c" in str(m.get("text")) for m in ws.drain()): break
                    time.sleep(.5)
                new=mine()
                if new: made.append(new.pop()); break
            check(len(made)==(1 if size=="small" else 2),"founded %s %s in %.0f s"%(size,doc,time.time()-t))
        def held(h): return sum(1 for d in h["devices"].values() for o in d["occ"] if o)
        def pos(h,dy=-13): return [h["x"]+.5,h["y"]+dy+0.,h["z"]+.5]
        def live(secs,p,yaw=0):
            t=time.time(); c=collections.Counter()
            while time.time()-t<secs:
                ws.send({"t":"input","p":p,"yaw":yaw,"pitch":0,"noclip":True,"fly":True})
                for m in ws.drain(): c[(m.get("t"),m.get("kind") if m.get("t")=="hollow" else None)]+=1
                time.sleep(.2)
            return c
        for hid in made:
            h=H.hives[hid]; print("  ",hid,h.get("gen"),h["size"],h["doctrine"],"devices",len(h["devices"]),"held",held(h),"captives",len(H.captives_of(h)),"eco" in h)
        check(all(H.hives[i].get("gen")==2 for i in made),"both are v2 hives")
        big=H.hives[made[-1]]
        for hid in made:
            h=H.hives[hid]; c0=s.clock.t; tk=s.tick_n; w=time.time(); c=live(near_s,pos(h))
            dt=time.time()-w
            print("   near",hid,"clock +%.0f s, %.1f ticks/s"%(s.clock.t-c0,(s.tick_n-tk)/dt),{str(k[1] or k[0]):v for k,v in c.most_common(14)})
            eco=h.get("eco") or {}; print("   held",held(h),"power",json.dumps(eco.get("power"))[:300],"stock",json.dumps(eco.get("stock"))[:300])
        seen("near")
        c0=s.clock.t; far=[big["x"]+900.,90.,big["z"]+0.]; live(far_s,far); print("   far: clock +%.0f"%(s.clock.t-c0)); seen("far")
        for hid in made: print("  ",hid,"held",held(H.hives[hid]),"captives",len(H.captives_of(H.hives[hid])))
        # a panel of every kind
        opened,missing=0,[]; kinds={}
        for hid in made:
            for d in H.hives[hid]["devices"].values(): 
                if d["kind"]!="pen" and (d["kind"] not in kinds or any(d["occ"])): kinds[d["kind"]]=d
        for k,d in sorted(kinds.items()):
            a=d["a"]; st=d.get("stand") or a
            live(1.2,[st[0]+.5,st[1]+.01,st[2]+.5]); ws.drain(); ws.send({"t":"hdev_open","pos":a})
            try:
                m=ws.wait(lambda m: str(m.get("t")).startswith("hdev"),8); opened+=1
                if not (m.get("ctl") or m.get("controls") or m.get("tabs") or len(json.dumps(m))>800): print("   thin panel",k,json.dumps(m)[:300])
                ws.send({"t":"hdev_close","pos":a})
            except Exception as e: missing.append((k,str(e)[:160]))
        check(not missing,"a panel of each of the %d kinds opens (%d; %s)"%(len(kinds),opened,missing)); seen("panels")
        before={hid:(len(H.hives[hid]["devices"]),held(H.hives[hid]),json.dumps((H.hives[hid].get("eco") or {}).get("stock"),sort_keys=True)) for hid in made}
        check(http(port,"/api/save",{})[1]["ok"],"saved"); check(http(port,"/api/quit",{})[1]["ok"],"quit"); check(http(port,"/api/load",{"dir":"Live"})[1]["ok"],"loading"); j=ready(); check(not j.get("error"),"loaded %s"%j.get("error"))
        s=app.session; H=s.hollow; ws,_=join()
        for hid in made:
            h=H.hives.get(hid); check(h is not None and len(h["devices"])==before[hid][0] and abs(held(h)-before[hid][1])<=3,"%s after the load: %s devices, %s held (before %s)"%(hid,len((h or {}).get("devices",())),held(h) if h else None,before[hid][:2]))
        live(30,pos(H.hives[made[-1]])); seen("after the load")
        http(port,"/api/quit",{}); srv.shutdown()
    except Exception: traceback.print_exc(); BAD.append("exception")
    finally: shutil.rmtree(data,ignore_errors=True)
    print("%d FAILED"%len(BAD) if BAD else "all passed",flush=True); os._exit(1 if BAD else 0)
if __name__=="__main__":
    import multiprocessing; multiprocessing.freeze_support(); main()
