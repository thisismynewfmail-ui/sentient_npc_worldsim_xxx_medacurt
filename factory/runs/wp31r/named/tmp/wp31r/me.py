import sys; sys.path[:0]=["tests","."]
import random; random.seed(7)
import test_hollow_kind as T, kinds as K
from kinds import ECO,GH
key=sys.argv[1]; res=sys.argv[2]; hours=float(sys.argv[3]); scale=float(sys.argv[4])
import contextlib
with K.as_live(key):
    r=T.Run(key,7) if hasattr(T,"Run") else None
    bed=T.full_of_fit(r,"rates")
    last=[None,0]
    def look():
        g=T.amount(bed,res,{})
        s=(round(ECO.rate(bed.hive,bed.dev),3),T.own_units(bed,res),bed.tray(res),[o for o in bed.dev["occ"]],bed.line("torque"))
        t=(bed.now-bed.t0)/GH
        if s!=last[0] or g!=last[1]:
            if n[0]<int(sys.argv[5]): print("%.2f"%t,g,s,{k:v for k,v in bed.dev["proc"].items() if k in("quiet","spent","ref","s")}, round(ECO.study(bed.hive,"designs_p"),3)); n[0]+=1
            last[:]=s,g
    n=[0]
    T.works(r,bed,hours,{res:1.0},scale,look=look)
