import sys,os,time
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K
P=[p for p in (list(getattr(K,"PROFILES",{})) or ["rested","worst"])]
bad=0;n=0;t=time.time()
for prof in P:
  for scale in (40.0,200.0):
    for out in (False,True):
      ctx=K.Ctx("yoke",seed=7); b=ctx.bed()
      try: w=b.fill(prof,out=out)
      except Exception as e: print("put",prof,out,str(e)[:90]); continue
      lo=[1,1,1];st=0
      for _ in range(48):
          b.run(50.0,scale=scale)
          for x in w:
              if x.held is None and x.n is None: continue
              m=x.med; st=max(st,m.get("strain",0))
              if x.body is not None:
                  lo[0]=min(lo[0],x.body.energy); lo[1]=min(lo[1],x.body.blood/x.body.blood_max); 
          for i,x in enumerate(w):
              alive=(x.n is None or x.n.alive) and x.sm.get("alive",True)
              if not alive: print("DEAD",prof,scale,out); bad+=1
      n+=1
      if st>0.8+1e-6: print("strain",prof,st); bad+=1
      print("%-14s x%d out=%d energy>=%.2f blood>=%.2f strain<=%.2f held at end %s"%(prof,scale,out,lo[0],lo[1],st,[bool(x.held) for x in w]))
print("runs",n,"bad",bad,"%.0fs"%(time.time()-t))
