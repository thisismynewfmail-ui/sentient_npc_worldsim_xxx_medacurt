"""sl.py size var frame x0 z0 x1 z1 y0 y1 : columns: free(.) solid(#) mixed(+) over y0..y1, B body, own frame; way.. """
from vp import *
s,v,fr=sys.argv[1:4]; x0,z0,x1,z1,y0,y1=map(int,sys.argv[4:10])
d='harvest'
h=pickle.load(open('%s/%s_%s_%s.pkl'%(O,s,d,v),'rb')); W.place(h); sp=h.way_space; f=h.frame(fr) if fr!='-' else h
print('      '+''.join(str(abs(x)%10) for x in range(x0,x1+1)))
for z in range(z0,z1+1):
    r=''
    for x in range(x0,x1+1):
        X,Z=f.cell(x,z); c=[sp.solid(X,y,Z) for y in range(y0,y1+1)]
        ch='#' if all(c) else '+' if any(c) else '.'
        if ch=='.' and any(b[0]<X+1 and b[3]>X and b[2]<Z+1 and b[5]>Z and b[1]<y1+1 and b[4]>y0 for b in sp.boxes): ch='B'
        r+=ch
    print('%5d '%z+r)
