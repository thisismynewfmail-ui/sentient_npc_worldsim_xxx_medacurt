import os,sys
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from sentient.hollow import hive_gen2 as G
for size,xs,zs,y in (("large",range(-1,10),range(34,60),-14),("large",range(56,65),range(22,48),-14)):
  h=G.build(77,"harvest",size)
  print(size)
  for z in zs: print(z," ".join("%4s"%(h.bid(x,y,z)) for x in xs),"|"," ".join("s" if h.standable(x,y,z) else "." for x in xs), "| r"," ".join("R" if (x,y,z) in h.reserved else "." for x in xs))
