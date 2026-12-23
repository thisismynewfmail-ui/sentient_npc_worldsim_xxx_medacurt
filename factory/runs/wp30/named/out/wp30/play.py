"""WP-30: play a factory hive on the real server, as the browser would: F6 found, fly over the decks, panels, a wall, a vault, a day away, back."""
import sys, os, json, time, math, tempfile, urllib.request, collections, shutil
ROOT=os.getcwd(); sys.path[:0]=[ROOT, ROOT+"/tests"]
from wsclient import WSClient
def main():
    from sentient.app import App
    from sentient.net.server import serve
    from sentient.core import errors
    from sentient.world import blocks as B
    data=tempfile.mkdtemp(prefix="play-"); PORT=8861
    app=App(ROOT,data); app.settings["llm"]["endpoint"]="http://127.0.0.1:9/v1"; app.llm.configure()
    app.settings["gameplay"]["autosave_minutes"]=0
    srv,th,port=serve(app,os.path.join(ROOT,"web"),"127.0.0.1",PORT)
    T0=time.time()
    def say(*a): print("[%5.0fs]"%(time.time()-T0),*a,flush=True)
    def api(path,body=None):
        r=urllib.request.Request("http://127.0.0.1:%d%s"%(port,path),data=json.dumps(body).encode() if body is not None else None,method="POST" if body is not None else "GET"); r.add_header("Content-Type","application/json")
        try:
            with urllib.request.urlopen(r,timeout=60) as f:
                d=f.read(); return f.status,(json.loads(d) if "json" in f.headers.get("Content-Type","") else d)
        except urllib.error.HTTPError as e: return e.code,e.read()[:200]
    def job():
        while True:
            j=api("/api/state")[1].get("job") or {}
            if j.get("error"): raise RuntimeError(j)
            if j.get("done"): return
            time.sleep(.3)
    api("/api/new",{"name":"Play","seed":4242,"size":2048,"world":{"hollow":"off"}}); job()
    s=app.session
    ws=WSClient("127.0.0.1",port); ws.wait(lambda m:m.get("t")=="hello"); ws.send({"t":"join","mature":True}); ws.wait(lambda m:m.get("t")=="welcome")
    got=collections.Counter(); keep=[]
    def pump():
        for m in ws.drain():
            k=m.get("t") if m.get("t")!="hollow" else "hollow:"+str(m.get("kind")); got[k]+=1
            if k not in("ents","hud"): keep.append(m)
    def last(t,**kw):
        pump()
        for m in reversed(keep):
            if m.get("t")==t and all(m.get(k)==v for k,v in kw.items()): return m
    def at(p):
        ws.send({"t":"input","p":p,"yaw":0,"pitch":0,"noclip":True,"fly":True})
    def load(c):
        for dx in(-1,0,1):
            for dz in(-1,0,1):
                for _ in range(40):
                    if api("/chunk?cx=%d&cz=%d&wait=3"%((int(c[0])>>4)+dx,(int(c[2])>>4)+dz))[0]==200: break
                    time.sleep(.1)
    def rest(sec):
        t=time.time()
        while time.time()-t<sec:
            time.sleep(.05); pump()
    ws.send({"t":"creative","on":True}); rest(.5)
    H=s.hollow
    # a site the same way the world test picks: beside the nearest town, through F6's own message
    p=s.player.pos; hid=None
    towns=sorted((t for t in s.towns if not t.get("destroyed")),key=lambda t:math.hypot(t["x"]-p[0],t["z"]-p[2]))
    ws.send({"t":"hollow_admin","op":"hive_found","pos":[1349,1519],"here":True,"size":"small","doctrine":"labor"})
    t=time.time()
    while not H.hives and time.time()-t<240: rest(.5)
    pump(); say("founding told:",[m["text"] for m in keep if m.get("t")=="notify"][-3:])
    if not H.hives: return
    h=next(iter(H.hives.values())); hid=h["id"]
    def book(w):
        idx=s.npcs.index; st=collections.Counter((idx[n].get("taken") or {}).get("stage") for n in h["captives"] if n in idx)
        occ=collections.Counter(d["kind"] for d in h["devices"].values() for o in d.get("occ") or () if o)
        say(w,"| %d women"%len(h["captives"]),dict(st),dict(occ),"banks",[round(b,2) for b in h["eco"]["power"]["bank"]],"moves",len(h.get("moves") or ()),"orders",len(h.get("orders") or ()),
            "active",sum(1 for n in h["captives"]+h["units"] if n in s.npcs.active),"tick",s.tick_n)
    for _ in range(30):
        if not H._fills: break
        rest(1)
    book("founded %s (%s)"%(h["name"],hid))
    decks=[[c for c in d if c] for d in h["a"].get("spawn_by_deck") or ()]
    # fly over every deck
    for i,d in enumerate(decks):
        for c in d[::max(1,len(d)//3)][:3]:
            at([c[0]+.5,c[1]+.1,c[2]+.5]); rest(2.5)
        book("deck %d"%(i+1))
    say("told so far",dict(got))
    sp=collections.defaultdict(list)
    for m in keep:
        if m.get("t")=="say": sp[m["id"]].append(m["text"])
    for u in list(h["units"])+[x for x in sp if x not in h["units"] and x not in h["captives"]]:
        n=s.npcs.active.get(u); d=n.d if n else {}
        if sp.get(u): say("  says",u,d.get("name"),d.get("species"),(d.get("hollow") or {}).get("caste"),d.get("hollow",{}).get("form"),[round(q) for q in n.pos] if n else None,"goal",str(getattr(n,"goal",None))[:80],sp[u][:4])
    say("fights",collections.Counter((m.get("a"),m.get("t2"),(m.get("res") or {}).get("why")) for m in keep if m.get("t")=="combat").most_common(5))
    # panels
    res=collections.Counter(); seen=set()
    for d in h["devices"].values():
        if d["kind"] in seen or not d.get("stand"): continue
        seen.add(d["kind"]); c=d["stand"]; load(c); at([c[0]+.5,c[1]+.05,c[2]+.5]); rest(.6); n0=len(keep)
        ws.send({"t":"use_block","x":d["a"][0],"y":d["a"][1],"z":d["a"][2],"face":1}); rest(.6)
        op=[m for m in keep[n0:] if m.get("t")=="hdev_open"]
        res[d["kind"]]=1 if op else 0
        if op:
            m=op[0]; verbs=[x for x in json.dumps(m).split('"a": "')[1:]]
            ws.send({"t":"hdev_act","pos":m["pos"],"a":"inspect","slot":0,"rid":7}); rest(.3)
            ws.send({"t":"hdev_close","pos":m["pos"]})
        else: say("  no panel:",d["kind"],d["a"],[m for m in keep[n0:] if m.get("t") in("notify","hdev_close")][:3])
    say("panels opened",dict(res))
    # break a wall
    w=s.world; dug=None
    c=decks[0][0]; at([c[0]+.5,c[1]+.1,c[2]+.5]); rest(1.0)
    wall=B.ID["hollow_carapace"] if hasattr(B,"ID") else None
    for r in range(2,14):
        for dx,dz in((r,0),(-r,0),(0,r),(0,-r)):
            x,y,z=c[0]+dx,c[1]+1,c[2]+dz; bid=w.get(x,y,z)
            if bid and B.BLOCKS[bid]["name"] in("hollow_carapace","hollow_bone","hollow_flesh","hollow_resin"): dug=(x,y,z,B.BLOCKS[bid]["name"]); break
        if dug: break
    if dug:
        x,y,z,nm=dug; at([x+.5-(1 if x>c[0] else -1 if x<c[0] else 0)*1.5,y-1+.05,z+.5-(1 if z>c[2] else -1 if z<c[2] else 0)*1.5]); rest(.5)
        ws.send({"t":"dig","x":x,"y":y,"z":z}); rest(1.0)
        say("dug",dug,"now",w.get(x,y,z),"growth notes",{k:v for k,v in h["eco"]["growth"].items() if k in("walls","wall","holes","repair")})
    # loot the vault
    va=[d for d in (h.get("vaults") or h["a"].get("vaults") or [])]
    say("vaults",va[:3])
    done=False
    for v in va:
        a=v.get("a") if isinstance(v,dict) else v
        load(a); at([a[0]-.7,a[1]+.05,a[2]+.5]); rest(2.0); n0=len(keep)
        ws.send({"t":"use_block","x":a[0],"y":a[1],"z":a[2],"face":1}); rest(1.0)
        m=next((m for m in keep[n0:] if m.get("t")=="container"),None)
        if not m: say("  vault not open",a,[x for x in keep[n0:] if x.get("t") not in("snd","fx")][:4]); continue
        inv=[(i,it) for i,it in enumerate(m["inv"]) if it]; say("vault holds",[(it["k"],it.get("n"),it.get("owner")) for i,it in inv][:12])
        for i,it in inv[:4]:
            b0=dict(h["eco"]["stock"]); ws.send({"t":"inv","op":"quick","a":"c:%d"%i}); rest(.4)
            say("  took",it["k"],it.get("n"),"stock change",{k:round(h["eco"]["stock"][k]-b0[k],3) for k in b0 if abs(h["eco"]["stock"][k]-b0[k])>1e-6})
        rest(3); say("refreshes",sum(1 for m in keep[n0:] if m.get("t")=="container" and m.get("refresh")),"looted",h["eco"]["stats"].get("looted"),"short",h["eco"]["stats"].get("looted_short"))
        ws.send({"t":"close"}); done=True; break
    book("before leaving")
    # leave for a day
    at([h["x"]+900.0,120.0,h["z"]]); s.clock.scale=40.0; t0=s.clock.t; tk=s.tick_n
    while s.clock.t<t0+1200: rest(1.0)
    s.clock.scale=1.0; book("a day away (%d ticks)"%(s.tick_n-tk))
    c=decks[1][0]; at([c[0]+.5,c[1]+.1,c[2]+.5]); rest(8); book("back")
    if dug: say("the wall now",w.get(*dug[:3]), "alarm",h.get("alarm"))
    ws.send({"t":"hollow_admin","op":"power","hive":hid,"v":0.1}); rest(5); book("power held at 0.1")
    ws.send({"t":"hollow_admin","op":"power","hive":hid,"v":1}); rest(3); book("power let go")
    say("save",api("/api/save",{})[0]); st=json.dumps(h["eco"]["stock"]); api("/api/quit",{}); job
    api("/api/load",{"dir":"Play"}); job(); H=app.session.hollow; h=H.hives[hid]; s=app.session; say("loaded; the stock the same:",json.dumps(h["eco"]["stock"])==st)
    say("told",dict(got)); say("errors",errors.counts())
    api("/api/quit",{}); srv.shutdown(); shutil.rmtree(data,ignore_errors=True)
if __name__=="__main__":
    import multiprocessing; multiprocessing.freeze_support(); main()
