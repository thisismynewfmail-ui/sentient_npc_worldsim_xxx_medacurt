from vp import *
s,v,fr,sub=sys.argv[1:5]
h=pickle.load(open('%s/%s_harvest_%s.pkl'%(O,s,v),'rb')); f=h.frame(fr)
for d in h.specs:
    if any(q in d['id'] for q in sub.split(',')):
        b=d.get('fp'); 
        if b: 
            p=f.own(b[0],b[2]);q=f.own(b[3],b[5]); print(d['id'],[min(p[0],q[0]),b[1],min(p[1],q[1]),max(p[0],q[0]),b[4],max(p[1],q[1])],d.get('hall'))
