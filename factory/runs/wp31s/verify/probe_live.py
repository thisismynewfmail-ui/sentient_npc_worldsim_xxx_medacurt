import sys; sys.path.insert(0,'.')
from sentient.hollow import kindspec as K, hive_gen2 as G
from sentient.world import blocks as B
from sentient.items import items as I
off=[k for k in K.SPECS if not K.live(k)]
print("off",len(off))
for k in ("haem_flask","clot_silk","ichor_vial","serum_vial","bloom_flask","hush_resin","hive_band","mimic_reel","design_slate","hand_spool","drip_flask","home_gel","voice_reed"):
    it=I.ITEMS[k]; print(k,{a:it[a] for a in it if a in("cat","potion","food","use","sprite")})
