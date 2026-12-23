from lib import *
import sys
s=sys.argv[1]; p,sp=load(s)
for r in sys.argv[2:]:
    n,_,h=r.partition(':'); amap(sp,n,p,[float(q) for q in h.split(',')])
