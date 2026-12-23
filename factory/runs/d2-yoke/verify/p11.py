from lib import *
print('== past session far, through the real beat with nobody to move her (HELD_BOUND .5 gh)')
for far in (1,0):
    bed,a,b=pair(); a.unpin(); b.unpin()
    t=bed.now
    for w,h in((a,1.),(b,8.)):
        w.ah['end_t']=t+h*GH; w.sm['taken']['end_t']=t+h*GH
    if far: bed.leave(a); bed.leave(b)
    else: a.pin(**OFF); b.pin(**OFF)
    bed.run(GH,every=5.); s0=b.med['strain']; w0=bed.made('water'); bed.run(20.,every=5.)
    print('far' if far else 'near','20 s after her session ended: B strain +%.4f water %.2f'%(b.med['strain']-s0,bed.made('water')-w0),bed.dev['occ'],bed.k._going(bed.dev,bed.now))
print('== the lone thirst: unconscious both'); 
bed,a,b=pair(); a.set(sedation=.95); b.set(sedation=.95); s0=a.med['strain']; w0=bed.made('water'); bed.run(GH); print('two sedated out cold, an hour: water %.2f strain +%.3f cons %.2f %.2f'%(bed.made('water')-w0,a.med['strain']-s0,a.body.consciousness,b.body.consciousness),a.mode,a.held)
bed,a,b=pair(mind=True,pin=False); a.set(sedation=.95); bed.run(30.); print('with a mind: mode',a.mode,a.m,'unc',a.body.unconscious,bed.dev['st']['sr'],bed.k.vals(bed.H,bed.hive,bed.dev,0,a.n,a.sm)['who'],a.said[-2:])
