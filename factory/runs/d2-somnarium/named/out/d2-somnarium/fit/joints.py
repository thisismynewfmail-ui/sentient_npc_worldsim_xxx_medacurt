import sys, tempfile, _mods, json
W=sys.argv[1]; tmp=tempfile.mkdtemp(prefix="d2somn_j_")
three,key=_mods.draft(W,tmp,W+"/web/js/hollow/kind_somnarium.js",W+"/web/js/hollow/pose_somnarium.js")
r=_mods.run(tmp,three,"joints.mjs",{"key":key,"slot":0,"clothes":_mods.clothes(W)})
import shutil; shutil.rmtree(tmp)
print(r["errors"]); [print(k.ljust(18),v) for k,v in r["r"].items()]
