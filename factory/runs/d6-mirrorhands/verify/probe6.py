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

from sentient.hollow import alarm as AL
real=AL.hidden
for hid in (False,True):
    AL.hidden=(lambda H,by=None:True) if hid else real
    for acts in ((('scramble',None),('sleeves',0),('free',0)),(('spool',None),)):
        bed,her=mod._weaver(ctx,others=('loom',)); bed.run(105 if acts[0][0]=='spool' else 40,scale=5); bed.hive['alarm']=0.0
        r=[bed.act(v,slot=s).ok for v,s in acts]; print('hidden',hid,acts,r,'alarm',bed.hive.get('alarm'),'sab',bed.dev.get('sab'),'held',her.held,'freed',{k:v for k,v in bed.hive.items() if 'freed' in k or 'missing' in k})
        bed.run(100,scale=5); print('    later alarm',bed.hive.get('alarm'))
