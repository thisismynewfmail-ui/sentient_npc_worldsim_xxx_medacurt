import sys,os,random,time,tempfile
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
def main():
    from sentient.app import App
    for seed in (777,4242,31337,5):
        data=tempfile.mkdtemp(); app=App(os.getcwd(),data); app.settings["llm"]["enabled"]=False
        app.new_world({"name":"C","seed":seed,"size":2048,"party":False,"world":{"hollow":"off"}})
        while not (app.job.get("done") or app.job.get("error")): time.sleep(.2)
        s=app.session; s.stop(); p=s.player
        T=sorted((t for t in s.towns if not t.get("destroyed")),key=lambda t:(t["x"]-p.pos[0])**2+(t["z"]-p.pos[2])**2)
        for doc in ("labor","harvest"):
            got=None
            for i,t in enumerate(T):
                h=s.hollow.found_hive(t,random.Random(seed+i),doc,"small")
                if h: got=(i,h["id"]); s.hollow.hives.pop(h["id"]); break
            print(seed,doc,len(T),[round(v) for v in p.pos],got,flush=True)
        app.unload()
if __name__=="__main__": main()
