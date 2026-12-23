import sys; sys.path.insert(0,'.')
from sentient.hollow import kindspec as K, kspec
for i,k in enumerate(list(kspec.KINDS)[14:]):
    r=K.SPECS[k]; f=lambda a:(r.get(a) or {})
    print("\n##",485+i,r['block']['id'],k,r['name'],r['block']['label'],r['block']['shape'],r['alien'],'live',r['live'],'deck',r['deck'],'slots',r['slots'],r['holds'],r['capacity'],r['pose'],'crown',r['crowned'],'care',r['care'],'dist',r['distressing'],'tier',r['tier'],r['free_label'],f('body').get('posture'),f('doctrine').get('wants'))
    print("  ",r['describe'])
