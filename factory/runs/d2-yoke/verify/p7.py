from lib import *
print('== natural unconsciousness')
for kw in (dict(sedation=.95),dict(blood_loss=.34,energy=.3),dict(temp=33.5),dict(bac=.35),dict(spo2=.6)):
    bed,a,b=pair(); a.set(**kw); s0=a.med['strain']; bed.run(10.0)
    if not a.held: print(kw,'let go'); continue
    print(kw,'cons %.2f'%a.body.consciousness,'unc',a.body.unconscious,'coll',getattr(a.body,'collapsed',None),'ease',a.ah.get('ease'),'failing',a.sm.get('failing'),'going',bed.k._going(bed.dev,bed.now),'strain+ %.4f'%(a.med['strain']-s0))
print('== is any offered drink for sedated'); bed,a,b=pair(); a.set(sedation=.95); bed.run(5.0); print(bed.act('drink',slot=a.slot), a.body.consciousness)
print('== wear with an eased bias, near/far, entry .72')
for far in (0,1):
    bed,a,b=pair(); print(bed.act('dial',arg=['bias',.4]), end=' ')
    a.set(energy=.72); b.set(energy=.72); bed.run(1.0)
    if far: a.unpin(); b.unpin(); bed.leave(a); bed.leave(b)
    w0=bed.made('water'); s0=a.med['strain']; bed.run(7.5*GH,every=10.); print('far' if far else 'near','water %.2f strain %.3f'%(bed.made('water')-w0,a.med['strain']-s0),bed.k._going(bed.dev,bed.now),'en',a.body.energy if a.n else None)
print('== the partner out of the world, 6h: what the panel and her mind read of her energy')
bed,a,b=pair(); b.unpin(); bed.leave(b); bed.run(6*GH); print('a',a.body.energy); p=bed.panel(slot=b.slot); print({k:v for k,v in p.vals.items() if 'en' in k or 'tired' in k or k=='pair'}, bed.k.vals(bed.H,bed.hive,bed.dev,0,a.n,a.sm)['ptired'],bed.k.vals(bed.H,bed.hive,bed.dev,0,a.n,a.sm)['pair']); 
q=bed.k.look(bed.dev,1); print('look en',q['en']); bed.come(b); bed.run(1.0); print('true',b.body.energy)
print('== parted by the real beat')
bed,a,b=pair(); a.pin(defy=1.0); b.pin(defy=1.0); bed.run(1.4*GH,every=5.,hive='full'); d=bed.dev['proc'].get('defy'); print(d,bed.hive.get('notes'),bed.dev['occ'],[m for m in bed.hive.get('moves',[])],a.events[-6:],b.events[-6:])
