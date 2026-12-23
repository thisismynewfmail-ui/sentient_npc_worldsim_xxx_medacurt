import sys, pickle, time
sys.path.insert(0, '.')
from sentient.hollow import hive_gen2 as G2
out = sys.argv[1]
for a in sys.argv[2:]:
    s, d = a.split(':')
    t = time.process_time(); t0=time.time(); h = G2.build(1234, d, s); p = G2._assemble(h, h.reach, True, t0); p['_reach']=set(h.reach); print(a, round(time.process_time()-t, 2), p['extent'], p['radius'], p['stats'])
    pickle.dump(p, open('%s/%s_%s.pkl' % (out, s, d), 'wb'), 4)
