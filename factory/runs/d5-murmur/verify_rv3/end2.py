import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
c=K.Ctx("murmur",5)
for every in (1.,20.,40.):
    b=c.bed(mind=False,near=False); h=b.put("rested",out=True,end_t=None); h.sm["taken"]["end_t"]=b.now+20
    b.run(20,every=every if every<=20 else 20); a=(round(h.med["hoarse"],4),b.dev["st"]["ph"]); b.run(40.,every=every)
    v=b.panel(0,"held").vals
    print("own runner, step",every,a,(round(h.med["hoarse"],4),b.dev["st"]["ph"]),b.dev["st"],v["whose"],v["cost"]["rate"],"held",h.held)
    # and the live framework's older beat (Devices.work)
    b=c.bed(mind=False,near=False); h=b.put("rested",out=True); h.sm["taken"]["end_t"]=b.now+20; now=b.now
    for i in range(int(60/every)+1):
        now+=every; b.now if 0 else None; b.H.s.clock.t=now if hasattr(b.H.s.clock,"t") else now
        b.D.work(b.hive,every,now)
    print("Devices.work, step",every,(round(h.med["hoarse"],4),b.dev["st"]["ph"]),b.dev["st"],"end",b.dev["proc"]["s"][0]["end"],"now",now)
