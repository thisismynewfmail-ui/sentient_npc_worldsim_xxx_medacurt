import os, sys
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import kinds as K
from sentient.hollow import economy as ECO
c=K.Ctx("bloom",9)
def donor(bed):
    her=bed.put("rested",mob={"t":bed.now-2400,"n":0,"last":None,"bar":False}); bed.dev["proc"]["s"][0]["rib"]=1e9; return her
# partial record of an older save, one key short
bed=c.bed(mind=False); her=donor(bed); del bed.dev["proc"]["s"][0]["ease_t"]; bed.run(3)
print("ease_t missing: h",bed.dev["proc"]["s"][0]["h"])
# stops, printed temps, out of the world cannot know temp; bg blood loss
bed=c.bed(mind=False); her=donor(bed); bed.run(10); t=[]
for i in range(20): her.set(temp=38.5); bed.run(1); t.append(round(her.body.temp,2))
print("temps",min(t),max(t),"h",bed.dev["proc"]["s"][0]["h"],"fl+",sum(bed.dev["proc"]["fl"]),"ichor eaten",bed.used("ichor"),"eco_units",bed.k.eco_units(bed.hive,bed.dev,"ichor",[{"failing":False}]))
# wither with nothing banked, and 1 banked
for b in (0.,1.,3.,5.):
    bed=c.bed(mind=False); donor(bed); bed.free("bloom"); bed.hive["eco"]["stock"]["bloom"]=b; bed.dev["proc"]["fl"]=[.2,0,0,0,0]; r=bed.act("wither"); print("bank",b,"->",ECO.stock_of(bed.hive,"bloom"),r.code)
