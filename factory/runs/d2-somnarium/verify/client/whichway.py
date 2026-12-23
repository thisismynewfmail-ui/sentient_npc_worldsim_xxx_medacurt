import tempfile,shutil,sys
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-somnarium/verify/client")
import _mods
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d2-somnarium-client"; t=tempfile.mkdtemp()
three,key=_mods.draft(W,t,W+"/web/js/hollow/kind_somnarium.js",W+"/web/js/hollow/pose_somnarium.js")
print(_mods.run(t,three,"whichway.mjs",{"key":key,"all":True,"clothes":_mods.clothes(W)})); shutil.rmtree(t)
