from lib import *
import collections
from sentient.hollow import alarm as AL
print('== drink, unconscious / asleep')
bed,a,b=pair(); a.set(thirst=.4); a.body.consciousness=.1; a.body.unconscious=True
r=bed.act('drink',slot=a.slot); print(r,a.body.thirst,a.body.unconscious)
print('going with an unconscious woman'); s0=a.med['strain'];w0=bed.made('water')
for i in range(20): a.body.consciousness=.1;a.body.unconscious=True; bed.run(1.0)
print(bed.k._going(bed.dev,bed.now),bed.dev['st']['sr'],'strain+',a.med['strain']-s0,'water',bed.made('water')-w0,'ease',a.ah.get('ease'), a.body.unconscious)
print('== eased')
bed,a,b=pair(); 
for v in (0.3,0.33,0.36):
    bed,a,b=pair(); a.set(blood_loss=v); bed.run(3.0); print(v,a.held and a.ah.get('ease'),bed.k._going(bed.dev,bed.now),'st',bed.dev['st']['sr'],'eco',ECO.made(bed.H,bed.hive,bed.dev,'water',1.),{k:x for k,x in bed.panel(slot=1).vals.items() if k in('state','load','other','who','exposure','toll','word')})
print('== hidden vs survival')
for gm in ('survival','creative'):
    for v in ('foul','latch','miscount','lamp','scale','free','both','sigil'):
        bed,a,b=pair(); bed.equip(); bed.H.s.player.gamemode=gm
        if v in('free','both'): bed.act('level')
        n0=copy.deepcopy(bed.hive.get('alarm')); r=bed.act(v,slot=0 if v=='free' else None); bed.run(100.0)
        print(gm,v,r.ok,'alarm',n0,bed.hive.get('alarm'),'rec',{k:bed.hive.get(k) for k in('sab','sabotage','records','freed','seen_p') if bed.hive.get(k)}, 'found',bed.dev.get('found'))
    bed=C.bed(mind=False); bed.equip(); bed.H.s.player.gamemode=gm
    r1=bed.act('ov_open'); r2=bed.act('ov_push'); bed.wait(30); bed.run(60.0); print(gm,'governor',r1,r2,'broken',bed.dev.get('broken'),bed.hive.get('alarm'))
