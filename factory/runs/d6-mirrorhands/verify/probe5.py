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
def care():
    "every player's act against a twin that was not touched: strain, pain, energy, end, over 3 gh"
    import math
    def st(b,h):
        x=dict(strain=strain(h),end=(h.sm.get('taken') or {}).get('end_t')or 0, held=h.held)
        if h.n is not None: x.update(pain=round(h.body.pain,3),energy=round(h.body.energy,3),temp=round(h.body.temperature if hasattr(h.body,'temperature') else 0,2))
        return x
    for out in (False,True):
      for verbs in (('rest',),('warm',),('rest','warm'),('sleeves',),('scramble',),('spool',),('warm','scramble')):
        bed,her=mod._weaver(ctx,others=ctx.CARE,out=out); bed.run(105 if 'spool' in verbs else 20,scale=5); tw=bed.twin(); h2=[h for h in getattr(tw,'hers',[]) or [] if h.nid==her.nid]
        rs=[bed.act(v,slot=0 if v=='sleeves' else None).ok for v in verbs]
        a=[];b=[]
        for i in range(6):
            bed.run(20,scale=5); tw.run(20,scale=5); a.append(strain(her)); t=tw.H.s.npcs; n=t.active.get(her.nid); b.append(round(((n.d['med'] if n else t.index[her.nid]['med']).get('strain') or 0),5))
        print('  out' if out else '  in ',verbs,rs,'acted',a[-1],'twin',b[-1],'worse at',[i for i in range(6) if a[i]>b[i]+1e-6])
@sec
def rep():
    "resting again and again: never past her end, never more strain"
    bed,her=mod._weaver(ctx); e=her.sm['taken']['end_t']
    for i in range(20):
        bed.act('rest'); bed.run(20,scale=5)
    print('  end',e,her.sm['taken'].get('end_t'),'strain',strain(her),'now',bed.now,her.held)
