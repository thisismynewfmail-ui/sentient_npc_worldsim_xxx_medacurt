from vp import *
s,vs,fr=sys.argv[1:4]
for v in map(int,vs.split(',')):
    h=pickle.load(open('%s/%s_harvest_%d.pkl'%(O,s,v),'rb')); f=h.frame(fr)
    print(s,v,{k:h.var.forms.get(k) for k in('warm','sanguine','coil')}, {r:f.room_box(r) for r in sys.argv[4].split(',') if r in h.rooms})
    if len(sys.argv)>5:
        b=f.room_box(sys.argv[4].split(',')[0])
        for d in h.specs:
            if d.get('hall') in sys.argv[4].split(',') : 
                a=d['a']; o=f.own(a[0],a[2]); print('   ',d['id'],(round(o[0]),a[1],round(o[1])),end='')
        print()
