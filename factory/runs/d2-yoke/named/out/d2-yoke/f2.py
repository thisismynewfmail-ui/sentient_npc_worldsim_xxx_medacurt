import sys,os
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K
for kind in ("yoke","loom"):
  for prof in ("rested","worst","spent"):
    for scale in (40.,200.):
      b=K.Ctx(kind,seed=7).bed(); w=b.fill(prof); e0=w[0].body.energy; lo=9; t=0; last=None; why=[]
      def look(bed):
          global lo,t,last
          x=w[0]
          if x.held: lo=min(lo,x.body.energy); last=(x.body.energy,bed.dev["st"].get("lock"),x.body.consciousness); t=bed.now-t0
          return not x.held
      t0=b.now; b.run(2400,scale=scale,until=look)
      print(kind,prof,"x%d"%scale,"start %.2f lowest while held %.3f"%(e0,lo),"held %.1f gh"%(t/50),"last",last)
