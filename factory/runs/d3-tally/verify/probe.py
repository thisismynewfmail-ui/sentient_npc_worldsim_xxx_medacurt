import sys, os, copy, json, traceback, random
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-tally-server"
sys.path[:0]=[W+"/tests",W]
import kinds as K
from kinds import tally as TT
from sentient.hollow import dev_tally as T, alarm as AL, alien_mind as AM
from sentient.hollow import devices as D, economy as ECO, panel as P
from sentient.core import errors
SEED=int(os.environ.get("FUZZ_SEED","77"))
ctx=K.Ctx("tally",seed=SEED)
def sec(name):
    def deco(f):
        print("\n==",name)
        try: f()
        except Exception: traceback.print_exc()
        return f
    return deco
class SpyAM:
    def __enter__(s):
        s.got=[]; s.real=AM.on_alarm
        def on(H,hive,why,nid,by,pos=None): s.got.append((why,nid,by,pos and [round(v,1) for v in pos])); return s.real(H,hive,why,nid,by,pos=pos)
        AM.on_alarm=on; return s
    def __exit__(s,*a): AM.on_alarm=s.real
def keeper(b,pos):
    u=b.unit("keeper"); k=TT.Seen(pos); b.H.s.npcs.active[u]=k; return k

@sec("P1 creative player frees her: is the hive told 60 s later?")
def _():
    for mode in ("survival","creative"):
        b=ctx.bed(others=("cradle",)); b.H.s.player.gamemode=mode
        her=b.put("rested",dev=b.other("cradle")); k=TT.band(b,her); b.far(5.0)
        with SpyAM() as s:
            a0=b.hive.get("alarm",0)
            b.let_out(her,"freed")
            b.H.escaped(her.nid,b.hive) if hasattr(b.H,"escaped") else TT.lost(her)
            print(mode,"alarm right after",a0,b.hive.get("alarm"),"captives",her.nid in b.hive["captives"],"band",her.med.get("band"))
            a1=b.hive.get("alarm",0); s.got.clear()
            b.far(70.0,steps=14)
            print(mode,"after 70 s: alarm",a1,"->",b.hive.get("alarm"),"minds told",s.got,"dim",b.hive["census"].get(k,{}).get("dim"))

@sec("P2 a hidden player's dropped band sends the Keepers?")
def _():
    for mode in ("survival","creative"):
        b=ctx.bed(); b.H.s.player.gamemode=mode
        her=b.woman("rested"); k=TT.band(b,her); fl=TT.floor(b); b.far(5.0); TT.lost(her)
        spot=[b.dev["a"][0]+1.5,b.dev["a"][1],b.dev["a"][2]-1.5]
        e=TT.Lying("e1",spot); e.thrown_by=b.H.s.player.id; fl.things["e1"]=e
        u=keeper(b,[spot[0]+20,spot[1],spot[2]])
        with SpyAM() as s:
            b.far(60.0,steps=12); print(mode,"called:",s.got,"census",{x:b.hive["census"][k].get(x) for x in("stray","dim","calls")})
            u.pos=list(spot); b.far(5.0); print(mode,"found:",s.got,"alarm",b.hive.get("alarm"),"log",[x.get("k") if isinstance(x,dict) else x for x in b.dev.get("plog") or b.dev.get("log") or []][-3:])

@sec("P2b the creative band after a save and reload (thrown_by is not saved)")
def _():
    from sentient.sim.entities import ItemEntity
    b=ctx.bed(); b.H.s.player.gamemode="creative"
    her=b.woman("rested"); k=TT.band(b,her); fl=TT.floor(b); b.far(5.0); TT.lost(her)
    spot=[b.dev["a"][0]+1.5,b.dev["a"][1],b.dev["a"][2]-1.5]
    fl.things["e1"]=TT.Lying("e1",spot)   # thrown_by None as after load
    b.far(5.0); u=keeper(b,spot)
    with SpyAM() as s: b.far(5.0); print("alarm",b.hive.get("alarm"),s.got)

@sec("P3 a freed woman who has died, and a lone band")
def _():
    b=ctx.bed(); her=b.woman("rested"); k=TT.band(b,her); fl=TT.floor(b); b.far(5.0)
    TT.lost(her); b.hive["captives"].remove(her.nid)
    b.H.s.npcs.index[her.nid]["alive"]=False; her.n.state="dead"
    fl.things["e1"]=TT.Lying("e1",[b.dev["a"][0]+1.5,b.dev["a"][1],b.dev["a"][2]-1.5])
    b.far(100.0,steps=20); print("record of the dead woman still lit:",b.hive["census"].get(k))

@sec("P4 a band carried in survival: is anyone ever sent?")
def _():
    b=ctx.bed(); her=b.woman("rested"); k=TT.band(b,her); b.far(5.0); TT.lost(her)
    b.H.s.player.inv=TT.Pack([{"k":"hive_band","n":1}]); b.H.s.player.pos=[b.hive["x"]+3.5,b.hive["y"]+1,b.hive["z"]+3.5]; keeper(b,[b.hive["x"]+4.0,b.hive["y"]+1,b.hive["z"]+3.5])
    with SpyAM() as s:
        b.far(3*1200.0,steps=720); r=b.hive["census"][k]; print("3 game days carried, a keeper beside the player: told",s.got,"dim",r["dim"],"stray",r.get("stray"),r["col"],r["why"])

@sec("P5 junk in the save")
def _():
    junk={"tray":[{"census":"x"},{"census":None},{"census":float("nan")},{"census":-5},{"census":1e9},None,[]],
          "st":[None,{"c":"x","sort":"y","tg":"z","dimv":None}],"proc":[None,{"tangle_until":"x","dim_t":None,"sort_t":[],"due":"q"}],
          "census":[[],{"a":None},{"a":{}},{"a":{"nid":"w0","col":"x","q":"y","t":None,"pos":"zz"}},{"a":{"nid":"w0","col":9,"name":None,"deck":"2","hall":7}},{"a":{"nid":[1]}},{"a":{"nid":"w0","col":1,"why":["x"]}},{"a":{"nid":"w0","col":2,"why":"drained","name":"","deck":1}}, {"a":{"nid":"w0","col":2,"why":"drained","name":"  ","deck":1}},{"a":{"nid":"w0","col":float("inf")}}]}
    for where,vals in junk.items():
        for v in vals:
            b=ctx.bed(others=("cradle",)); her=b.woman("rested"); TT.band(b,her)
            (b.hive if where=="census" else b.dev)[where]=copy.deepcopy(v)
            for nm,f in (("work",lambda:b.far(5.0,steps=2)),("vals",lambda:b.k.vals(b.H,b.hive,b.dev,None,None,None)),("find",lambda:b.k.find(b.H,b.hive,b.dev,"a","name",0)),("read",lambda:b.k.read_rounds(b.H,b.hive,b.dev,by="hive")),("collect",lambda:b.k.collect(b.H,b.hive,b.dev,by="hive"))):
                try: f()
                except Exception as e: print("CRASH",where,repr(v)[:70],nm,type(e).__name__,e, traceback.extract_tb(e.__traceback__)[-1][1:3])

@sec("P6 the hands through the real messages; junk; creative")
def _():
    for mode in ("survival","creative"):
        b=ctx.bed(others=("cradle",)); b.H.s.player.gamemode=mode
        her=b.put("rested",dev=b.other("cradle")); free=b.woman("rested"); k,kf=TT.band(b,her),TT.band(b,free); b.far(5.0)
        p=b.panel(tab="find")
        def fnd(q,by="name",page=0): return p._send({"t":"hdev_find","pos":list(b.dev["a"]),"q":q,"by":by,"page":page,"rid":9})
        nm=her.sm["name"]
        r=fnd(nm[:4]); print(mode,"find",[ (x["name"],x["acts"],x["place"],x["ago"],x["pos"],x["tone"]) for m in r if m.get("t")=="hdev_found" for x in m["rows"]])
        b.wait(2); r=fnd(free.sm["name"][:4]); print(mode,"free",[ (x["name"],x["acts"]) for m in r if m.get("t")=="hdev_found" for x in m["rows"]])
        with SpyAM() as s:
            print("silence held?",p.raw("silence",None,k)); print("silence free",p.raw("silence",None,kf), b.hive["census"][kf].get("silent"))
            b.wait(2); fnd(nm[:4]); a0=b.hive.get("alarm"); print("dim",p.raw("dim",None,k),"alarm",a0,b.hive.get("alarm"),s.got,"sab",b.dev.get("sab"))
            b.wait(2); fnd(nm[:4]); print("dim again",p.raw("dim",None,k))
        for a in (None,1,True,[],{},"zz",float("nan"),"b"*9999,[k]): 
            r=p.raw("dim",None,a); assert not r.ok,(a,r); r=p.raw("silence",None,a); assert not r.ok,(a,r)
        for q in (None,5,"","a","\x00\x01","x"*99,[],{}): b.wait(2); print("q",repr(q)[:20],[m.get("code") for m in fnd(q) if m.get("t")=="hdev_result"],end="; ")
        for by in ("nid",None,3): b.wait(2); print("by",by,[m.get("code") for m in fnd("Ma",by) if m.get("t")=="hdev_result"],end="; ")
        for pg in (-1,9999,1.5,"x",float("nan")): b.wait(2); print("pg",pg,[m.get("code") for m in fnd("Ma","name",pg) if m.get("t")=="hdev_result"],end="; ")
        print(); print("tangle",b.act("tangle"),b.dev.get("sab"),b.dev["st"]["tg"],"eco freeze",b.eco.get("freeze"),"alarm",b.hive.get("alarm"))
        inv=b.H.s.player.inv; b.tray("census",5.0); print("bands",b.act("bands"),"tray",b.tray("census"))

@sec("P7 the seams: whole save round trip in the middle of a tangle, dim, stray; errors")
def _():
    b=ctx.bed(others=("cradle",)); her=b.put("rested",dev=b.other("cradle")); k=TT.band(b,her); b.far(5.0); b.act("tangle"); b.far(20.0)
    j=json.loads(json.dumps(b.hive)); b.hive.clear(); b.hive.update(j); b.dev=b.hive["devices"][b.dev["id"]]; b.D.index_hive(b.hive); 
    b.far(20.0); print("tg",b.dev["st"]["tg"],b.dev["proc"]); b.far(40.0,steps=8); print("tg",b.dev["st"]["tg"],b.hive["census"][k])

@sec("P8 many: 300 bands - cost, size")
def _():
    import time
    b=ctx.bed(others=("cradle",)); b.H.s.npcs
    hs=[b.woman("rested") for _ in range(88)]
    for h in hs: TT.band(b,h); h.n.body.hunger=0.9
    b.far(1.0); t=time.perf_counter(); b.far(100.0,steps=100); t1=time.perf_counter(); print("work ms",(t1-t)*10)
    t=time.perf_counter(); 
    for _ in range(100): b.k.vals(b.H,b.hive,b.dev,None,None,None)
    print("vals ms",(time.perf_counter()-t)*10,"census KB",len(json.dumps(b.hive["census"]))/1024)
print("\nerrors:",errors.counts())
