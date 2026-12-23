# makes variant shots by editing THIS verifier worktree's kind (restored after)
import subprocess,sys,os,re
W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d2-orchard-client'; F='/tmp/claude-0/s/700943689241/scratchpad/factory'
P=W+'/web/js/hollow/kind_orchard.js'; src=open(P).read()
V={'a':dict(view='[1.6, 6.5, 0.10, 3.6, 5.0]',detail='[-0.9, 0.6, 2.4, 2.6, 0.25, 2.6]'),
   'b':dict(view='[1.4, 5.5, 0.05, 2.1, 1.2]',detail='[-1.5, 2.2, -1.2, 3.2, 0.05, 0.4]')}
try:
  for k,v in V.items():
    s=re.sub(r"view: \[[^\]]*\], detail: \[[^\]]*\]", "view: %s, detail: %s"%(v['view'],v['detail']), src)
    assert s!=src
    open(P,'w').write(s)
    subprocess.run([F+'/plan/bin/hrun','d2-orchard-v','browser','600','node','tools/hollow_devices_gallery.mjs','--kinds','orchard','--sheets','device','--size','640x480','--port','8952','--out',F+'/out/d2-orchard-v/'+k],cwd=W)
finally: open(P,'w').write(src)
