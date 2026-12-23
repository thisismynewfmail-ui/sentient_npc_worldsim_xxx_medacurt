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
def a():
    "A rest then 2 gh: strain by step size, in and out of the world (want 0.03 = 1 gh worked)"
    for scale in (1,5,40,200):
        bed,her=mod._weaver(ctx); s0=strain(her); l0=mod._lib(bed)
        r=bed.act('rest'); s0=strain(her); l0=mod._lib(bed)
        bed.run(100.0,scale=scale); print(' in  scale',scale,r.ok,'dstrain',round(strain(her)-s0,4),'dlib',round(mod._lib(bed)-l0,4),'rest',bed.dev['st']['rest'])
    for steps in (100,20,8,3,1):
        bed,her=mod._weaver(ctx,out=True); r=bed.act('rest'); s0=strain(her); l0=mod._lib(bed)
        bed.far(100.0,steps=steps); print(' out steps',steps,r.ok,'dstrain',round(strain(her)-s0,4),'dlib',round(mod._lib(bed)-l0,4))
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
                bed.dev['tray']['hands']=1; bed.dev['proc'].update(fresh=True,spool={'skill':'crafting','sk':0,'who':'Ada','bad':0.8})
                bed.k.install(bed.H,bed.hive,bed.dev,'hive',t)
                h=0
                while not loom.get('flaw') and h<5000:
                    bed.k._looms(lab,bed.hive,bed.dev,t+h*GH,t+(h+1)*GH); h+=1
                out.append(h)
                loom['rep_t']=t+h*GH+1; bed.k._looms(lab,bed.hive,bed.dev,t+h*GH+2,t+h*GH+3)
            print(' ',loom['id'],out)
    finally: ECO.running=real
@sec
def c():
    "reel full, tray full, then she is changed: what of the full reel"
    bed,her=mod._weaver(ctx); bed.run(4.3*GH if 0 else 100.,scale=5)
    print('after 2h tray',bed.tray('hands'),'rec',bed.dev['st']['rec'])
    print('held',her.held,'reel',bed.dev['proc'].get('reel'))
@sec
def d():
    "session end, whole life at full and in one step, in/out"
    for scale in (1,5,40,200):
        bed,her=mod._weaver(ctx); bed.run(3.3*GH,scale=scale); print(' in',scale,'held',her.held,'strain',strain(her),'lib',round(mod._lib(bed),4),'tray',bed.tray('hands'),'rec',bed.dev['st']['rec'],'made',bed.made('hands'))
    for steps in (200,10,1):
        bed,her=mod._weaver(ctx,out=True); bed.far(3.3*GH,steps=steps); print(' out',steps,'strain',strain(her),'lib',round(mod._lib(bed),4),'tray',bed.tray('hands'),'rec',bed.dev['st']['rec'],'end',(her.sm.get('taken') or {}).get('end_t'),'now',bed.now)
@sec
def e():
    "json round trip mid-session"
    bed,her=mod._weaver(ctx); bed.run(60,scale=5); bed.act('warm'); bed.act('rest'); bed.run(10,scale=5)
    s=json.dumps(bed.dev); d2=json.loads(s); print(' equal',d2==bed.dev, len(s)); print(' ',bed.dev['proc'])
@sec
def f():
    "offers and junk"
    bed,her=mod._weaver(ctx,others=('loom',)); bed.run(20,scale=5)
    print({k:getattr(v,'why',v) if not isinstance(v,dict) else v.get('why') for k,v in bed.offers(0).items()})
    for v in ('install','collect','start','x',None,5,float('nan'),[],{}, 'rest'):
        for arg in (None,float('nan'),'a',{'x':1},-3):
            try: r=bed.act(v,arg=arg)
            except Exception as ex: print('RAISE',v,arg,type(ex).__name__,ex); continue
            if r.ok: print(' ok',v,arg)
    for sl in (-1,1,7,'0',None,float('nan')):
        for v in ('sleeves','free','rest'):
            try: r=bed.act(v,slot=sl)
            except Exception as ex: print('RAISE',v,sl,type(ex).__name__,ex); continue
            if r.ok: print(' ok slot',v,sl)
    print('errors',getattr(errors,'recent',None) and list(errors.recent)[-3:])
@sec
def g():
    "exposure forecast against what happens"
    for pre in (None,'warm','rest'):
        bed,her=mod._weaver(ctx); bed.run(2,scale=1)
        if pre: bed.act(pre)
        s0=strain(her); x=bed.k.exposure(bed.H,bed.hive,bed.dev,0,her.n,None); bed.run(3.0*GH,scale=5); print(' ',pre,x,'real',round(strain(her)-s0,4))
@sec
def h():
    "worst body, 3 gh and 1 game day out"
    for who in ('worst','drained','old','thin'):
        for out in (False,True):
            bed=ctx.bed(others=ctx.CARE); her=bed.put(who,out=out)
            try: bed.run(1200.,scale=40)
            except Exception as ex: print('RAISE',ex)
            b=her.body if her.n is not None else None
            print(' ',who,out,'held',her.held,'strain',strain(her),b and dict(e=round(b.energy,2),th=round(b.thirst,2),hu=round(b.hunger,2),temp=round(getattr(b,'core_temp',getattr(b,'temp',0)),2),c=b.conscious if hasattr(b,'conscious') else None))
