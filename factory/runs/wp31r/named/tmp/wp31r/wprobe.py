import sys, math; sys.path[:0]=["tests","."]
import test_hollow_kind as T, kinds as K
from kinds import _world as W, D, LG
from sentient.world import blocks as B
import inspect
F="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp31r/worlds"
ks=["maw","carillon","lexicon"]
R={k:T.Run(k,2049240376) for k in ks}
with W.session(ks,2049240376,lambda s,t:print(s,t),F) as real:
    # maw
    r=R["maw"]; w=W.enter(real,r); orig=w.free_cell
    def fc(pos):
        ok=orig(pos)
        if not ok:
            x,y,z=int(math.floor(pos[0])),int(math.floor(pos[1]+.05)),int(math.floor(pos[2]))
            print("CELL",pos,[(i,(lambda b:(b,B.BLOCKS[b].name if hasattr(B.BLOCKS[b],'name') else B.BLOCKS[b]))(int(w.s.world.get(x,y+i,z)))) for i in (-2,-1,0,1,2)], "stand",w.dev.get("stand"),"a",w.dev["a"],"player",w.player.pos)
        return ok
    w.free_cell=fc; W.play(r,w)
    from sentient.hollow import dev_carillon as DC
    r=R["carillon"]; w=W.enter(real,r)
    print("BAR", DC.bar(w.hive,w.dev,"work",w.H.now()), w.dev["st"], w.dev["proc"], w.H.now())
    r=R["lexicon"]; w=W.enter(real,r)
    od=w.do
    def do(job,by=None,**kw):
        from sentient.hollow import dev_lexicon as LX
        print("DO",job,by,"pr",w.dev["proc"].get("load"),w.dev["proc"].get("want"),"q",w.dev["st"].get("q"),"open",K._open(w,w.chores()[job]),"hand",D.hive_hand(w.H,w.hive,by), w.H.s.npcs.active.get(by) is not None, "broken",w.dev.get("broken"),"Q_LOW",LX.Q_LOW)
        return od(job,by=by,**kw)
    w.do=do; W.play(r,w)
