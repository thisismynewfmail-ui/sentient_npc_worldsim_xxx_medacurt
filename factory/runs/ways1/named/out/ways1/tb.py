from vp import *
s,vs,fr,ids=sys.argv[1:5]
for v in map(int,vs.split(',')):
    h=pickle.load(open('%s/%s_harvest_%d.pkl'%(O,s,v),'rb')); f=h.frame(fr)
    print(s,v,h.var.forms, fr,{fr:f.room_box(fr) if fr in h.rooms else None})
    for t in h.tubes:
        if t['id'] in ids.split(','): print('  ',t['id'],t['r'],[tuple(round(a,2) for a in ((lambda q:(q[0],p[1],q[1]))([c+.5 for c in f.own(p[0]-.5,p[2]-.5)]))) for p in t['pts']])
