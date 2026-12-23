import sys, os, json, copy, traceback
W=os.environ.get("TREE","/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d3-tally-m")
sys.path[:0]=[W+"/tests",W]
import kinds as K
from kinds import tally as TT
from sentient.hollow import dev_tally as T, alarm as AL, alien_mind as AM
from sentient.core import errors
ctx=K.Ctx("tally",seed=5)
def sec(name):
    def d(f):
        print("\n==",name)
        try: f()
        except Exception: traceback.print_exc()
    return d
def spies(b):
    g,u=TT.alarms(b); e,u2=TT.told(b); return g,e,lambda:(u(),u2())
def free(b,her):
    b.let_out(her,"freed"); b.H.escaped(her.nid,b.hive) if hasattr(b.H,"escaped") else TT.lost(her)
    print(" band on her still:",her.med.get("band"),"in captives",her.nid in b.hive["captives"])
@sec("A1 creative free under a tangled / dark drum, back to survival, then it turns")
def _():
    for how in ("tangle","dark","plain-beat","no-beat"):
        b=ctx.bed(others=("cradle",)); her=b.put("rested",dev=b.other("cradle")); k=TT.band(b,her); b.far(5.0)
        b.H.s.player.gamemode="creative"
        if how=="tangle": b.act("tangle"); b.far(5.0)
        if how=="dark": b.band("failed")
        free(b,her); g,e,u=spies(b)
        if how!="no-beat": b.far(30.0,steps=6)
        b.H.s.player.gamemode="survival"
        if how=="tangle": b.far(T.TANGLE_S,steps=10)
        if how=="dark": b.band("ok") if False else None
        if how=="dark":
            try: b.band("full")
            except Exception as x: print("band",x)
        b.far(120.0,steps=24); r=b.hive["census"].get(k); print(how,"raised",g,"told",e,"rec",{x:r.get(x) for x in("dim","hush","q")} if r else r,"turning",T.turning(b.hive,b.dev,b.now)); u()
@sec("A4 hush through a save; heard again; then a true loss is told")
def _():
    b=ctx.bed(others=("cradle",)); her=b.woman("rested"); k=TT.band(b,her); b.far(5.0); b.H.s.player.gamemode="creative"; TT.lost(her); b.far(5.0); b.H.s.player.gamemode="survival"
    j=json.loads(json.dumps(b.hive)); b.hive.clear(); b.hive.update(j); b.dev=b.hive["devices"][b.dev["id"]]; b.D.index_hive(b.hive)
    g,e,u=spies(b); b.far(100.0,steps=20); print("silent",g,e,b.hive["census"][k].get("dim")); TT.band(b,her); b.far(5.0); print("back",b.hive["census"][k].get("hush"),b.hive["census"][k]["dim"]); TT.lost(her); b.far(100.0,steps=20); print("true loss",g); u()
@sec("A7 one carried band, three women lost, Keeper beside")
def _():
    b=ctx.bed(); ws=[b.woman("rested") for _ in range(3)]; ks=[TT.band(b,w) for w in ws]; b.far(5.0); [TT.lost(w) for w in ws]
    p=b.H.s.player; p.inv=TT.Pack([{"k":"hive_band","n":1}]); p.pos=[b.hive["x"]+3.5,b.hive["y"]+1.0,b.hive["z"]+3.5]; b.unit("keeper"); TT.keeper_at(b,[p.pos[0]+1,p.pos[1],p.pos[2]])
    g,e,u=spies(b); a0=b.hive.get("alarm")
    for i in range(6): b.far(5.0); print(i,len(g),round(b.hive.get("alarm"),3))
    u()
@sec("A8 carried, then dropped, then picked up: a flicker, calls kept")
def _():
    b=ctx.bed(); her=b.woman("rested"); k=TT.band(b,her); fl=TT.floor(b); b.far(5.0); TT.lost(her); p=b.H.s.player; p.pos=[b.hive["x"]+3.5,b.hive["y"]+1.0,b.hive["z"]+3.5]; b.unit("keeper"); TT.keeper_at(b,[p.pos[0]+25,p.pos[1],p.pos[2]]); g,e,u=spies(b)
    for i in range(20):
        if i%2: p.inv=TT.Pack([]); fl.things["e%d"%i]=TT.Lying("e%d"%i,p.pos)
        else: p.inv=TT.Pack([{"k":"hive_band","n":1}]); fl.things.clear()
        b.far(5.0)
    r=b.hive["census"][k]; print(r,g,e); u()
@sec("A9 player goes creative while carrying; then survival")
def _():
    b=ctx.bed(); her=b.woman("rested"); k=TT.band(b,her); b.far(5.0); TT.lost(her); p=b.H.s.player; p.inv=TT.Pack([{"k":"hive_band","n":1}]); p.pos=[b.hive["x"]+3.5,b.hive["y"]+1.0,b.hive["z"]+3.5]; g,e,u=spies(b); b.far(20.0,steps=4); p.gamemode="creative"; b.far(100.0,steps=20); print(b.hive["census"][k],g,e); u()
@sec("A10 death in every state; index gone")
def _():
    for how in ("held","pen","loose-active","index-gone"):
        b=ctx.bed(others=("cradle",)); her=b.put("rested",dev=b.other("cradle")) if how=="held" else b.woman("rested"); k=TT.band(b,her); fl=TT.floor(b); fl.things["e1"]=TT.Lying("e1",[b.dev["a"][0]+1.5,b.dev["a"][1],b.dev["a"][2]-1.5]); b.far(5.0); g,e,u=spies(b)
        if how=="index-gone": b.hive["captives"].remove(her.nid); b.H.s.npcs.index.pop(her.nid); b.H.s.npcs.active.pop(her.nid,None)
        else: b.H.s.npcs.index[her.nid]["alive"]=False; her.n.state="dead"
        b.far(100.0,steps=20); print(how,b.hive["census"].get(k),g,e); u()
@sec("A11 junk: st/proc/eco/cfg shapes; json of saved census rows")
def _():
    import math
    for path,vals in {("eco",):[None,[],{"freeze":[]},{"freeze":{"census":"x"}},{"freeze":"z","cantor_t":"q"}],("captives",):[None,[None],["zz"]],("devices",):[]}.items():
        for v in vals:
            b=ctx.bed(); TT.band(b,b.woman("rested")); b.hive[path[0]]=v
            for nm,f in (("work",lambda:b.k.work(b.H,b.hive,b.dev,5.0,b.now)),("service",lambda:b.k.service(b.H,b.hive,b.dev,by="hive"))):
                try: f()
                except Exception as x: print("CRASH",path,v,nm,repr(x))
    for row in ({"nid":"w0","rt":"x","stray":["a"]},{"nid":"w0","dev":[1],"kind":["x"],"why":"hungry","col":1},{"nid":"w0","calls":"x","called":None,"stray":{}},{"nid":"w0","hall":["x"]},{"nid":"w0","hall":{"a":1}},{"nid":"w0","deck":True},{"nid":"w0","name":["a"],"t":"x"}):
        for lone in (0,1):
            b=ctx.bed(); her=b.woman("rested"); TT.band(b,her); fl=TT.floor(b); b.hive["census"]={"a":copy.deepcopy(row)}; b.H.s.npcs.index[her.nid]
            row2=dict(row,nid=her.nid); b.hive["census"]={"a":copy.deepcopy(row2)}
            if lone: fl.things["e1"]=TT.Lying("e1",[b.dev["a"][0]+1.5,b.dev["a"][1],b.dev["a"][2]-1.5])
            for nm,f in (("work",lambda:b.k.work(b.H,b.hive,b.dev,5.0,b.now)),("vals",lambda:b.k.vals(b.H,b.hive,b.dev,None,None,None)),("find",lambda:b.k.find(b.H,b.hive,b.dev,"a","name",0)),("dark",lambda:[b.k.work(b.H,b.hive,b.dev,2000.0,b.now) for _ in range(3)])):
                try: f()
                except Exception as x: print("CRASH row",row,lone,nm,repr(x),traceback.extract_tb(x.__traceback__)[-1][1:3])
print("\nerrors:",errors.counts())
