from lib import *
# the hive's real use of water: n captives in vines-free pens + the beam stopped
for n in (0,20,60):
    bed=C.bed(mind=False,nominal=False); bed.act('foul')
    for i in range(0): pass
    for i in range(n):
        w=bed.woman('rested'); w.sm['taken']=dict(w.rec['taken'],stage='penned'); bed.hive.setdefault('pens',{}); bed.leave(w)
        bed.hive.setdefault('captives',[]).append(w.nid) if isinstance(bed.hive.get('captives',[]),list) else None
    e=bed.eco; e['water_u']=60.0; e['line']['water']=1.0
    ECO.settle(bed.H,bed.hive,0.0,bed.now); bed.run(6*GH,every=10.)
    print(n,'line after 6h',round(e['line']['water'],3),'curve at 6h',0.76, 'used',bed.used('water'))
