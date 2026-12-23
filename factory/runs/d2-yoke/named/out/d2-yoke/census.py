import sys,os,collections
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K
from sentient.hollow import social
for tie in (0,0.7):
    C=collections.Counter(); EV=collections.Counter(); tot=0; en=[]; w=0; said=collections.Counter()
    for seed in range(12):
        b=K.Ctx("yoke",seed=seed).bed(); a,c=b.fill("rested")
        while tie and social.tie(b.H,a.nid,c.nid)<tie: social.bond(b.H,a.nid,c.nid,.1,b.now)
        for _ in range(80):
            b.run(5)
            for x in (a,c):
                if x.held: C[x.mode]+=1; tot+=1
        en.append((round(a.med["strain"],2),round(a.body.energy,2) if a.body else None)); w+=b.made("water")
        for t,n,e in b.events: EV[e]+=1
        for l in a.said: said[l]+=1
    print(tie,{k:round(v/tot,2) for k,v in C.most_common()},dict(EV)); print(en, "water/gh",w/12/8, "lines",len(said), said.most_common(4))
