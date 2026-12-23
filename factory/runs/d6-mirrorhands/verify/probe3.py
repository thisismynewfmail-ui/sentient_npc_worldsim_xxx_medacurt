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
def p():
    "a failing woman out of the world: forecast against what bg does"
    bed,her=mod._weaver(ctx,out=True); her.sm['failing']={'v':'energy','t':bed.now}
    s0=strain(her); l0=mod._lib(bed); print('  exposure',bed.k.exposure(bed.H,bed.hive,bed.dev,0,None,her.sm),'vals rate',bed.k.vals(bed.H,bed.hive,bed.dev,0,None,her.sm)['rate'])
    bed.far(100.,steps=10); print('  dstrain',strain(her)-s0,'dlib',mod._lib(bed)-l0)
@sec
def q():
    "texts for a bone setter and a tailor"
    bed=ctx.bed(others=('loom','cradle'),mind=False); bed.eco['study']['hands']={}
    her=bed.woman('rested'); her.n.skills.clear(); her.n.skills['medicine']=.9; bed.put(her); bed.run(2.05*GH,scale=5)
    v=bed.k.vals(bed.H,bed.hive,bed.dev,0,her.n,None); print('  ',{k:v[k] for k in('trade','motion','spooln','whose')}); print(bed.do('install'),list(bed.dev['proc']['inst']))
    print('  log',bed.dev.get('log'), [m for m in bed.sent if 'log' in json.dumps(m,default=str)][-1:])
    p=bed.panel(0,'machine'); print([ (a,b) for a,b in p.vals.items() if 'log' in a or 'spool' in str(a) or 'whose' in str(a)])
    bed=ctx.bed(mind=False); bed.eco['study']['hands']={}; her=bed.woman('rested'); her.n.skills.clear(); her.n.skills['crafting']=.9; her.n.d['profession']='tailor'; bed.put(her); bed.run(5,scale=5)
    v=bed.k.vals(bed.H,bed.hive,bed.dev,0,her.n,None); print('  ',{k:v[k] for k in('trade','motion','word')},bed.dev['st'])
@sec
def r():
    "power off / broken / jammed / on False mid-session: does anything go on?"
    for what in ('off','broken'):
        for out in (False,True):
            bed,her=mod._weaver(ctx,out=out); bed.run(10,scale=5)
            if what=='off': bed.dev['proc']['stopped']=True; bed.dev['st']['on']=False; bed.dev['on']=False
            else: bed.dev['broken']=True
            s0,l0=strain(her),mod._lib(bed); bed.far(20) if out else bed.run(20,scale=5); print('  ',what,out,strain(her)-s0,mod._lib(bed)-l0)
@sec
def t():
    "all taken with a second trade; lower_end never raises"
    bed=ctx.bed(mind=False); bed.eco['study']['hands']={'crafting':.93}; her=bed.woman('rested'); her.n.skills.clear(); her.n.skills.update({'crafting':.99,'music':.4}); bed.put(her); bed.run(60,scale=5)
    print('  ',bed.eco['study']['hands'],bed.dev['proc']['s'][0]['skill'],bed.dev['proc']['reel'],bed.dev['st'])
@sec
def u():
    "scramble right after a spool was cut; and got"
    bed,her=mod._weaver(ctx); bed.run(2.0*GH+0.5,scale=1); print('  scramble offered?',('scramble',None) in bed.offers(0), bed.dev['proc']['reel'])
