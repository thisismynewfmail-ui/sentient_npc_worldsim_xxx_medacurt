"""the cord, the swinging body and the hall: which solid cells do they pass through in a real medium harvest hive?"""
import os,sys,math; sys.path.insert(0,os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import walk as W
from sentient.world import blocks as B
plan=G2.build_hive2(1234,'harvest','medium')
cells=G2.overlay(plan,present=(lambda s:not s["id"].startswith("grow:")),standins=True)
w=W.World(plan["grid"],plan["columns"],plan["y_max"],overlay=cells)
F={0:(0,-1),1:(1,0),2:(0,1),3:(-1,0)}
def lab(b): 
    r=B.BLOCKS[b] if hasattr(B,'BLOCKS') and b is not None else b
    return getattr(r,'label',None) or getattr(r,'key',None) or str(b)
for d in plan["devices"]:
    if d["kind"]!="censer": continue
    a,h,f=d["a"],d["hang"],d["f"]; yaw=-f*math.pi/2; c,s=round(math.cos(yaw)),round(math.sin(yaw))
    g=[h[i]-a[i] for i in range(3)]; low=g[1]<4.5; top=g[1]+(1 if low else 3)
    lh=(g[0]*c-g[2]*s,g[0]*s+g[2]*c)
    W2=lambda x,y,z:(a[0]+.5+x*c+z*s,a[1]+y,a[2]+.5-x*s+z*c)
    pts=[]; hook=(.35,top-.12,-.28); root=(lh[0],top-.1,lh[1]); mid=((hook[0]+root[0])/2,top-(.3 if low else .5),(hook[2]+root[2])/2)
    def line(p,q,tag): 
        for i in range(60): t=i/59; pts.append((tag,)+W2(*[p[k]+(q[k]-p[k])*t for k in range(3)]))
    line((.33,1.4,-.3),hook,'rise'); line(hook,mid,'run'); line(mid,root,'run')
    k=.54 if low else 1; L=.34 if low else 1.9
    for y,r in ((-.3,.95),(-.9,.62),(-1.8,.42),(-2.9,.75)):
        for sw in (-.105,0,.105):
            for i in range(16): t=i/16*6.283; yy=(-L+y*k); pts.append(('body',)+W2(lh[0]+math.cos(t)*r*k-yy*sw,top+yy,lh[1]+math.sin(t)*r*k))
    hit={}
    for tag,x,y,z in pts:
        q=(math.floor(x),math.floor(y),math.floor(z)); b=w.get(*q)
        if b is None or b: hit.setdefault((tag,q,lab(b)),0); hit[(tag,q,lab(b))]+=1
    print(d.get("hall") or d.get("room"),'a',a,'hang',h,'top',a[1]+top); [print('   ',k,n) for k,n in hit.items()]
