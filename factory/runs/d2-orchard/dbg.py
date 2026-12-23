import sys,os,subprocess,tempfile
sys.path.insert(0,'/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look')
import _mods
W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/orchard-scratch'
t=tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(__file__)))
_mods.copy(W,t)
open(t+'/x.mjs','w').write(open(sys.argv[1]).read())
r=subprocess.run(['node',t+'/x.mjs'],capture_output=True,text=True);print(r.stdout[-6000:],r.stderr[-2000:])
import shutil;shutil.rmtree(t)
