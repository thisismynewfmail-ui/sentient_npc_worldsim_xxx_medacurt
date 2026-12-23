import sys,os
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K
b=K.Ctx("yoke",seed=3).bed(mind=False); b.H.s.clock.t+=1e6; b.fill("rested",out=True)
k=b.k; o=k.bg
def bg(H,hive,dev,slot,nid,sm,dtc,now):
    print("bg",slot,nid,dtc,now,dev["occ"],sm["med"].get("strain")); r=o(H,hive,dev,slot,nid,sm,dtc,now); print(" ->",sm["med"].get("strain"),k._going(dev,now-dtc/2),dev["proc"]["s"]); return r
k.bg=bg
import importlib; DY=importlib.import_module("sentient.hollow.dev_yoke")
b.far(1200,1); print(DY._STEP, b.dev["occ"], b.D.KINDS if 0 else "")
