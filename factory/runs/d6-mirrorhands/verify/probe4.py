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
    "past her session's end, out of the world, the hive loaded (Devices.work)"
    bed,her=mod._weaver(ctx,out=True)
    for i in range(12):
        t=bed.now; bed.run(25.,scale=5)
        if i>4: print('  ',bed.now,'end',(her.sm.get('taken') or {}).get('end_t'),'strain',strain(her),'lib',round(mod._lib(bed),3),'held',her.held)
@sec
def q():
    "hives' own Devices.work direct in one step, past the end"
    bed,her=mod._weaver(ctx,out=True); D=bed.D
    end=her.sm['taken']['end_t']; D.work(bed.hive,400.,end+250.); print('  strain',strain(her),'(3 gh = .09) lib',mod._lib(bed))
