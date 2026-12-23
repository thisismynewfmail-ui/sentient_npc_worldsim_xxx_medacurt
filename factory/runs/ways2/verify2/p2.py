import sys,os,json,math,random,copy; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import test_hollow_transit as T, hollowstand as HS
from sentient.hollow import ways as W, logistics as L, economy as ECO, alarm as AL
from sentient.items import items as I
GH,DAY=T.GH,T.DAY
def sec(x): print("\n==",x)
al=[]; o=AL.raise_alarm
AL.raise_alarm=lambda H,h,why,lv,by,**k:(al.append((why,round(lv,3),by)),o(H,h,why,lv,by,**k))[1]
sec("free == what take gives, every stock, full and scarce, with a care reserve")
for res in list(W.VESSELS):
    for amt in (0,2,1e6):
        ways=copy.deepcopy(T.WAYS); ways[1]["mix"]=[[res,1]]
        H,h=T.rig(player=T.LOOMS,ways=ways); 
        if res in ("gems","geodes"): 
            for _ in range(int(min(amt,40))): 
                try: L.put(h,res,1)
                except Exception as e: pass
        elif res=="hoard": h["vault_q"]=[I.make("bread",1) for _ in range(int(min(amt,120)))]
        else:
            ECO.draw(h,res,1e9)
            if amt: ECO.put(h,res,min(amt,ECO.cap_of(h,res)))
        T.go(H,h,5); wrong=0; n=0; sh=0
        for k in range(12):
            ld=W.load_of(h,"loop3",k); 
            if ld["res"]!=res: continue
            sh=max(sh,ld["n"]); f=ld["free"]; got=sum(i.get("n",1) for i in W.take(H,h,"loop3",k,99,H.s.player.id)); n+=1; wrong+=got!=f
        if wrong or amt==1e6: print("  ",res,amt,"racks",n,"shown up to",sh,"take != free:",wrong)
sec("a player's hand on what the hive stopped: every verb, every state")
p=None
for st0 in ("run","slow","halt","jam","cut"):
    row=[]
    for verb in ("start","slow","halt","jam","cut"):
        H,h=T.rig(player=T.LOOMS); T.go(H,h,5); p=H.s.player.id
        if st0!="run": W._act(H,h,"loop3",st0,"u1","x",3.0)
        a=[3,p] if verb=="jam" else [p]; ok=getattr(W,verb)(H,h,"loop3",*a); T.go(H,h,8); s=W.state(h,"loop3"); s1=s["st"]
        ok2=W.start(H,h,"loop3",p); row.append("%s:%s->%s, start:%s->%s"%(verb,ok,s1,ok2,W.state(h,"loop3")["st"]))
    print(st0,row)
sec("chains: player cannot end faster than the hive had it")
bad=0
for s in range(3000):
    rng=random.Random(s); 
    if s%300==0: H,h=T.rig(player=T.LOOMS); T.go(H,h,5)
    r=h["ways"]["w"]["loop3"]; W.clear(H,h,"loop3","hive"); r["wear"]=0.1
    st0=rng.choice(("slow","halt")); W._act(H,h,"loop3",st0,"u1","x")
    seq=[]
    for _ in range(rng.randint(1,7)):
        v=rng.choice(("start","slow","halt")); seq.append(v); getattr(W,v)(H,h,"loop3",p); 
        if rng.random()<.2: h["ways"]=json.loads(json.dumps(h["ways"])); W.forget(); W.advance(H,h); r=W._state(h)["w"]["loop3"]
        H.s.clock.t+=1
        st=W.state(h,"loop3")["st"]
        if st=="run" or (st0=="halt" and st=="slow"): bad+=1; bad<4 and print(st0,seq,st); break
print("faster than the hive had it:",bad,"of 3000")
sec("missort: every order; found once; nothing left")
for seq in (["missort"],["missort","halt","start"],["halt","missort","start"],["missort","slow"],["slow","missort","start"],["missort","jam"],["missort","u:halt"],["jam","missort"],["missort","save"]):
    H,h=T.rig(player=T.LOOMS); T.go(H,h,5); al.clear()
    for v in seq:
        if v=="save": h["ways"]=json.loads(json.dumps(h["ways"])); W.forget(); W.advance(H,h)
        elif v=="u:halt": W.halt(H,h,"loop3","u1")
        elif v=="jam": W.jam(H,h,"loop3",3,p)
        else: getattr(W,v)(H,h,"loop3",p)
    W.clear(H,h,"loop3","hive"); r=h["ways"]["w"]["loop3"]; print(seq,al,[r[k] for k in ("lv","by","mis","mby","mlv","held")])
sec("missort by a hidden player leaves no name"); 
hid=AL.hidden; AL.hidden=lambda H,by:True; al.clear(); H,h=T.rig(player=T.LOOMS); T.go(H,h,5); W.missort(H,h,"loop3",p); W.cut(H,h,"loop3",p); W.clear(H,h,"loop3","hive"); W.tip(H,h,"loop3",2,p); r=h["ways"]["w"]["loop3"]; print("by",r["mby"],"alarms",al); AL.hidden=hid
sec("words by method")
for m in W.KINDS:
    ways=copy.deepcopy(T.WAYS); ways[1]["m"]=m; H,h=T.rig(player=T.LOOMS,ways=ways); ECO.put(h,"silk",60); T.go(H,h,5)
    class N: id="z"; d={}
    n=HS.woman(H,"n1"); n.pos=[16.5,26.,-10.5]; W.halt(H,h,"loop3","u1"); H.s.clock.t+=9; W.advance(H,h); print(m,"|",W.tell(H,h,n))
sec("lines filled in: kin and own")
from sentient.hollow.klines import ways as KW
for k in ("own","kin"):
    for t,rows in KW.LINES[k].items():
        for a,b in rows: 
            if " her" in a.lower() or " his" in a.lower() or "hers" in a: print("  pronoun:",a)
