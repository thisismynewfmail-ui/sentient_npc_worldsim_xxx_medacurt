import sys,math,json,re
src,dst,var,st=sys.argv[1:5]
s=open(src).read()
g=''
if var=='outer':
    ax=(0,0,-4); sc=[]
    for x,z in ((0,0),(0,-8),(4,-4),(-4,-4)):
        dx,dz=ax[0]-x,ax[2]-z; sc.append([x,.64,z,round(math.atan2(-dx,-dz),4)])
    g=", g: "+json.dumps({"var":"outer","sp":13,"ax":ax,"sc":sc})
s,n=re.subn(r"demo: \{ st: \{.*?\}, st2: \{.*?\}", "demo: { st: %s, st2: %s%s"%(st,st,g), s); assert n==1
open(dst,'w').write(s)
