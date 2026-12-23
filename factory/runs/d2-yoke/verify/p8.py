from lib import *
print('== reload mid session')
def life(reload):
    random.seed(1); bed,a,b=pair(); a.unpin();b.unpin(); bed.run(100.); bed.act('level'); bed.leave(a); bed.leave(b)
    bed.run(100.,every=10.)
    if reload:
        d=json.loads(json.dumps(bed.dev)); bed.dev.clear(); bed.dev.update(d)
        import sentient.hollow.dev_yoke as Y; Y._STEP.clear()
    bed.run(150.,every=10.); bed.come(a); bed.come(b); bed.run(5.0); return a.med['strain'],b.med['strain'],a.body.energy,bed.made('water')
print(life(0)); print(life(1))
print('== foul, latch at her stop: does load rise after any player verb while worn')
for v in ('foul','latch','miscount','lamp','scale','true','level','sigil'):
    bed,a,b=pair(); bed.equip(); a.pin(energy=.05); bed.run(3.0); s0=a.med['strain'],b.med['strain']; r=bed.act(v); bed.run(60.); print(v,r.ok,r.code,'%.4f %.4f'%(a.med['strain']-s0[0],b.med['strain']-s0[1]))
print('== one leaves by every way: the other, the beam')
for way in WAYS:
    bed,a,b=pair(); 
    try: ok=bed.let_out(a,way)
    except Exception as e: print(way,'EXC',repr(e)[:200]); continue
    s0=b.med['strain']; bed.run(20.); print(way,ok,a.alive,'b held',b.held,'+%.4f'%(b.med['strain']-s0),bed.k._going(bed.dev,bed.now)[1],bed.dev.get('occ'))
print('== fit survives new women; service'); bed,a,b=pair(); bed.act('true'); print(bed.dev['proc'].get('fit'))
print('== lamp repeat', bed.act('lamp'), bed.act('lamp'), 'scale', bed.act('scale'), bed.act('scale'))
print('== seen level when fouled with nobody', )
bed=C.bed(mind=False); print(bed.act('foul'),bed.dev['st'],bed.open_chores())
bed.away(); bed.unit(); bed.run(2.2*GH,every=10.); print('unseen restart',bed.dev['st'],ECO.running(bed.dev))
