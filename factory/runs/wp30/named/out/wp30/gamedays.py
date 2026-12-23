"""test_hollow_ground's days with the beat as the game runs it (manager: a landing in every tick without a beat, turned_away after the decision; units given)"""
import sys
sys.path[:0]=[".","tests"]
import hollowstand as HS, test_hollow_ground as G
from sentient.hollow import beat2, background as BG
real=HS.run
def beat(H,hive,dtc,now):
    H.lands_between=True
    for _ in range(min(10,int(dtc))): BG.land_between(H,hive,now)
    out=beat2.run(H,hive,dtc,now); BG.turned_away(H,hive,now); return out
HS.run=lambda H,hive,secs,dt=50.0,world_dt=1.0,beat_=None,**k: real(H,hive,secs,dt=dt,world_dt=world_dt,beat=beat)
for s in [int(a) for a in sys.argv[1:]] or [3]:
    print("seed",s); G.days(s)
