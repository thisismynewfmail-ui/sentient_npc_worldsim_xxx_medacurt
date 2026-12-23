import json, sys
root, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, root); sys.dont_write_bytecode = True
from sentient.hollow import hive_gen2 as G
p = G.build_hive2(1234, "harvest", "small")
json.dump(p["tubes"], open(out, "w"))
