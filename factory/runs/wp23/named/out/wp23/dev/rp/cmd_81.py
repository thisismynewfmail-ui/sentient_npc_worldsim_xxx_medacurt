from collections import Counter
h=x.h
print(Counter((d["kind"], T.C.deck_of(h,d), "full" if any(d.get("occ") or ()) else "free", bool(d.get("stand")), bool(d.get("broken"))) for d in h["devices"].values() if d.get("slots")))
print(len(h["captives"]), [ (n, n in x.mgr.active) for n in h["captives"]])
ds=[]
for far in (None,None,None,1,2,3):
    r=T.room(x, ("berth","memory","echo"),1,[d["id"] for d in ds],away=None if far is None else ds[far]); print(far, r and r["id"], r and r["stand"])
    if r is None: break
    ds.append(r)
print([(d["id"],d["stand"],d["occ"],T.off(ds[1],d)) for d in h["devices"].values() if d["kind"] in ("berth","memory","echo")])
