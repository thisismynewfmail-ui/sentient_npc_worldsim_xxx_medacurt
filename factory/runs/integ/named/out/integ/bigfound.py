import os,sys,time,tempfile
ROOT=os.getcwd(); sys.path.insert(0,ROOT); sys.path.insert(0,os.path.join(ROOT,"tests"))
from smoke_server import http
from sentient.app import App
from sentient.net.server import serve
from wsclient import WSClient
if __name__=="__main__":
    seed=int(sys.argv[1]); data=tempfile.mkdtemp(); app=App(ROOT,data); app.settings["llm"]["endpoint"]="http://127.0.0.1:9/v1"; app.llm.configure()
    srv,th,port=serve(app,os.path.join(ROOT,"web"),"127.0.0.1",8873)
    http(port,"/api/new",{"name":"B","seed":seed,"size":4096})
    while not (http(port,"/api/state")[1].get("job") or {}).get("done"): time.sleep(.5)
    ws=WSClient("127.0.0.1",port); ws.wait(lambda m:m.get("t")=="hello"); ws.send({"t":"join"}); ws.wait(lambda m:m.get("t")=="welcome",60)
    s=app.session; H=s.hollow; time.sleep(3); print(len(s.towns),"towns", {i:(h["size"],h["doctrine"]) for i,h in H.hives.items()})
    for size in ("large","medium"):
        for tw in s.towns:
            t=time.time(); n=len(H.hives); ws.drain(); ws.send({"t":"hollow_admin","op":"hive_found","pos":[tw["x"],64,tw["z"]],"size":size,"doctrine":"harvest"})
            m=ws.wait(lambda m:m.get("t")=="notify" and "grow" in str(m.get("text")),300); print(size,tw["name"],round(time.time()-t,1),m["text"],flush=True)
            if len(H.hives)>n: break
    os._exit(0)
