import sys, os, json, copy
R=os.getcwd(); sys.path[:0]=[R+'/tests',R]; sys.dont_write_bytecode=True
import kinds as K, importlib
from sentient.core import errors
mod=importlib.import_module('kinds.mirrorhands')
seed=int(sys.argv[1]) if len(sys.argv)>1 else 4711
ctx=K.Ctx('mirrorhands',seed); GH=50.0
def strain(h): return round(h.med.get('strain') or 0,5)
def head(s): print('\n==',s)
import traceback
def sec(f):
    head(f.__doc__)
    try: f()
    except Exception: traceback.print_exc()
@sec
def b():
    "same loom, mended and given a false pattern ten times: working hours to each fault"
    import types
    from sentient.hollow import economy as ECO
    bed,her=mod._weaver(ctx,others=('loom','loom','loom'))
    looms=[d for d in bed.hive['devices'].values() if d['kind']=='loom']
    lab=types.SimpleNamespace(devices=types.SimpleNamespace(log=lambda *a,**k:None))
    real=ECO.running; ECO.running=lambda d:True
    try:
        for loom in looms:
            out=[]
            for rnd in range(6):
                t=bed.now+rnd*1e5
                bed.dev['proc']['inst']={}
                loom.pop('flaw',None); loom.pop('rep_t',None)
                # the install code path
                bed.dev.setdefault('tray',{})['hands']=1; bed.dev['proc'].update(fresh=True,spool={'skill':'crafting','sk':0,'who':'Ada','bad':0.8})
                bed.k.install(bed.H,bed.hive,bed.dev,'hive',t)
                h=0
                while not loom.get('flaw') and h<5000:
                    bed.k._looms(lab,bed.hive,bed.dev,t+h*GH,t+(h+1)*GH); h+=1
                out.append(h)
                loom['rep_t']=t+h*GH+1; bed.k._looms(lab,bed.hive,bed.dev,t+h*GH+2,t+h*GH+3)
            print(' ',loom['id'],out)
    finally: ECO.running=real

@sec
def a2():
    "rest then one hour more in world at 40x, many ticks (want .06 of 3 gh, i.e. 2 gh worked)"
    for scale in (5,20,40):
        for ph in (0,13,27):
            bed,her=mod._weaver(ctx); bed.run(ph or 1,scale=1); bed.act('rest'); s0=strain(her); t0=bed.now
            bed.run(120.0,scale=scale); print(' ',scale,ph,'dstrain/h worked by body',round((strain(her)-s0)/.03,3),'want',round(((bed.now-t0)-50)/50,3))
@sec
def i():
    "junk through the panel message itself"
    bed,her=mod._weaver(ctx); p=bed.panel(0)
    print([m for m in dir(bed.D) if 'msg' in m or 'verb' in m or 'panel' in m or m.startswith('on_')], [m for m in dir(p) if not m.startswith('__')])
@sec
def j():
    "a full reel behind a full cradle, then another woman"
    bed,her=mod._weaver(ctx); bed.dev.setdefault('tray',{})['hands']=1; bed.dev['proc']['fresh']=False
    bed.dev['proc']['spool']={'skill':'crafting','sk':0,'who':'Ada','bad':0.0}
    bed.run(2.5*GH,scale=5); print(' ',bed.dev['proc']['reel'],bed.dev['st'],bed.k.vals(bed.H,bed.hive,bed.dev,0,her.n,None)['reel'])
    bed.dev['tray']['hands']=0; bed.dev['proc']['spool']=None
    bed.act('sleeves',slot=0); print(bed.act('free',slot=0).ok); bed.run(20,scale=5); print('  empty:',bed.tray('hands'),bed.dev['proc']['reel'],bed.dev['st'])
    b=bed.put('rested'); bed.run(10,scale=5); print('  next:',bed.tray('hands'),bed.dev['proc']['reel'],bed.dev['st'])
@sec
def k():
    "stealing the spool: do the looms learn her anyway?"
    from sentient.hollow import economy as ECO
    bed,her=mod._weaver(ctx,others=('loom',)); loom=bed.other('loom'); m0=ECO.mult(bed.hive,loom)
    bed.run(2.05*GH,scale=5); print('  before',mod._lib(bed),ECO.mult(bed.hive,loom)/m0,'installed',bed.dev['proc'].get('inst'))
    print(bed.act('spool').ok,mod._lib(bed)); bed.run(.9*GH,scale=5); print('  after',mod._lib(bed),ECO.mult(bed.hive,loom)/m0,'installed',bed.dev['proc'].get('inst'))
@sec
def l():
    "all taken: her end"
    for out in (False,True):
        bed,her=mod._weaver(ctx,out=out); bed.eco['study']['hands']={'crafting':0.97}
        e0=(her.sm.get('taken') or {}).get('end_t'); bed.run(30,scale=5); print('  end',e0,'->',(her.sm.get('taken') or {}).get('end_t'),'now',bed.now,'lib',mod._lib(bed),'held',her.held)
@sec
def m():
    "a false spool under 0.3: background hands' spool, faults?"
    bed,her=mod._weaver(ctx,others=('loom',),out=True); bed.away(); bed.far(2.95*GH,steps=30); print('  ',bed.dev['proc'].get('spool'),bed.dev['proc'].get('inst'),bed.tray('hands'))
@sec
def n():
    "creative: hidden player"
    bed,her=mod._weaver(ctx,others=('loom',)); 
    print([x for x in dir(bed) if 'creat' in x or 'hid' in x], [x for x in dir(bed.H) if 'hid' in x or 'creat' in x])
@sec
def o():
    "save+reload twin: same future"
    bed,her=mod._weaver(ctx); her.pin(spoil=.4); bed.run(37,scale=5); bed.act('rest')
    tw=bed.twin(); tw.dev.update(json.loads(json.dumps(tw.dev)))
    for b in (bed,tw): b.run(100,scale=5)
    print(bed.dev['proc']==tw.dev['proc'] and bed.dev['st']==tw.dev['st'],bed.dev['proc']['reel'],tw.dev['proc']['reel'])
