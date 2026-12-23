import sys,os
sys.path[:0]=[os.getcwd()+"/tests",os.getcwd()]
import kinds as K
from sentient.hollow import economy as ECO
ctx=K.Ctx("bellows",5)
bed=ctx.bed(mind=False)
print("units in the bed:",type(bed.hive.get("units")),len(bed.hive.get("units") or ()), "targets(occ={})", ECO._targets(bed.hive,{}).get("ichor"))
# release mid-draw: fault, power dark, then see 'still' ; override with player; body no worse
for way in ("override",):
    bed=ctx.bed(); her=bed.put("rested"); bed.run(100); b0=her.body.blood; print(bed.act("override",0).ok, bed.dev["occ"], bed.dev["proc"], bed.dev["st"], round(her.body.blood-b0,1))
# valve then Wright restart then end
bed=ctx.bed(mind=False); her=bed.put("rested",out=True); bed.far(5*1200,steps=50); print("far 5 days:",bed.made("ichor"),bed.dev["proc"],bed.dev["occ"], her.med.get("plasma"))
# valve on an out-of-world woman
bed=ctx.bed(mind=False); her=bed.put("rested",out=True); bed.far(100,steps=10); print(bed.act("valve",0).ok); bed.far(30,steps=3); print(bed.dev["proc"]["s"][0]); print({v:bed.act(v,0).ok for v in("withdraw","free")}, bed.dev["occ"], her.med)
# drip on an out of world woman: water drawn though nothing done?
bed=ctx.bed(mind=False); her=bed.put("rested",out=True); w=bed.eco["water_u"]; r=bed.act("drip",0); print("drip out of world:",r.ok,getattr(r,"text",None),"water",w-bed.eco["water_u"])
