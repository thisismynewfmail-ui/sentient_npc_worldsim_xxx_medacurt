import sys; R=sys.argv[1]; sys.path[:0]=[R,R+'/tests']
import test_hollow_ground as G
tot={}
for seed in (3,4,5,6,7,8):
    out=[]
    for d,s in (("labor","small"),("harvest","medium"),("archive","medium")):
        H,h,rows=G.alone(d,s,seed=seed); late=[r for r in rows if r[0]>=24]
        low=min(min(r[2]) for r in late); mean=sum(sum(r[2])/len(r[2]) for r in late)/len(late)
        out.append('%s low %.2f mean %.3f wheel %2d looms %2d yoke %2d W%d'%(d[:4],low,mean,sum(1 for r in late if r[1].get('dynamo')),sum(1 for r in late if r[1].get('loom')),sum(1 for r in late if r[1].get('yoke',0)>=2),len(h['captives'])))
        t=tot.setdefault(d,[0,0]); t[0]+=low; t[1]+=mean
    print(seed,' | '.join(out),flush=True)
print({k:[round(x/6,3) for x in v] for k,v in tot.items()})
