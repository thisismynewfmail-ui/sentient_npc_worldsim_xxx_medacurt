from lib import *
bed,a,b=pair(); a.unpin(); b.unpin(); e0=a.body.energy; bed.leave(a);bed.leave(b)
bed.run(6*GH,every=50.); print('sm',a.sm['med']['strain'])
bed.come(a); bed.run(1.0); print('back',a.med['strain'],'energy',e0,a.body.energy)
bed,a,b=pair(); bed.run(6*GH); print('near',a.med['strain'],a.body.energy)
