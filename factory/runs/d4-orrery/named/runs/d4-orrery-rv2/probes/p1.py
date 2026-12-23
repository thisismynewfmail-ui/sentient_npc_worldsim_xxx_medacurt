from h import *
GH=50.0
print("== profiles x scale x in/out: worst loss, hb, outside")
for who in K.PROFILES:
    for out in (0,1):
        for sc in ((40,200) if not out else (0,)):
            c=ctx(); b=c.bed(mind=False); h=b.put(who,out=bool(out)) if True else None
            l0=loss(h,b); hb0=h.med.get("hb",0); w=[l0]; hbm=[hb0]
            def u(b_):
                if h.held: w.append(loss(h,b)); hbm.append(h.med.get("hb",0))
                return False
            if out:
                for i in range(48): b.far(50.0,1); u(b)
            else: b.run(2400.0,scale=float(sc),until=u)
            r=rec(b)
            print("%-9s out=%d sc=%3d loss0 %.3f max %.3f  hb0 %.3f max %.3f held=%s ml=%.0f stop=%s end-loss %.3f"%(who,out,sc,l0,max(x or 0 for x in w),hb0 or 0,max(x or 0 for x in hbm),h.held,r["ml"],r["stop"],loss(h,b)))

