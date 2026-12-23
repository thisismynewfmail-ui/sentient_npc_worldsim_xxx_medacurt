import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
c=K.Ctx("murmur",5)
for secs in (24.,30.,44.,46.):
    b=c.bed(mind=False,near=False); h=b.put("rested",out=True,end_t=None); h.sm["taken"]["end_t"]=b.now+20
    b.run(secs,every=2.)
    v=b.panel(0,"held").vals if h.held else {}
    print("far, end at 20 s, after",secs,round(h.med["hoarse"],4),b.dev["st"],v.get("whose"),(v.get("cost") or {}).get("rate"),"held",h.held,"on",b.dev["proc"]["s"][0]["on"])
