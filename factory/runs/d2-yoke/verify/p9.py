from lib import *
bed,a,b=pair(frac='l_forearm') if 0 else pair(); a.set(frac='l_forearm'); v=bed.k.vals(bed.H,bed.hive,bed.dev,0,a.n,a.sm); print('broken forearm shown',v['bones'],a.body.parts['l_forearm']['frac'])
for size,doc in (('small','labor'),('medium','labor'),('large','labor'),('large','archive')):
    bed=C.bed(mind=False,size=size,doctrine=doc,nominal=False); bed.act('foul'); 
    e=bed.eco; e['line']['water']=1.0; e['water_u']=KT._water_cap(bed.hive); print(size,doc,'cap',e['water_u'],end=' ')
    bed.run(4*GH,every=10.); print('after 4h',round(e['line']['water'],3),'panel curve says',bed.k.vals(bed.H,bed.hive,bed.dev,None,None,None)['dry']['pts'][:4])
