import subprocess,re
W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d2-orchard-client'; F='/tmp/claude-0/s/700943689241/scratchpad/factory'
P=W+'/web/js/hollow/kind_orchard.js'; src=open(P).read()
def run(k,s,sheet='device'):
    assert s!=src; open(P,'w').write(s)
    subprocess.run([F+'/plan/bin/hrun','d2-orchard-v','browser','600','node','tools/hollow_devices_gallery.mjs','--kinds','orchard','--sheets',sheet,'--size','640x480','--port','8953','--out',F+'/out/d2-orchard-v/'+k],cwd=W)
try:
  fast=src.replace("const s = v.s, dr = dev.st.dr, tx = dev.st.tx | 0, slow = 1 - Math.exp(-s.dt * 0.5)","const s = v.s, dr = dev.st.dr, tx = dev.st.tx | 0, slow = 1")
  assert fast!=src
  # two transfusions on, settled; low broth in st2
  c=fast.replace("fr: 0.7, tx: 0, warm: 0.4","fr: 0.7, tx: 10, warm: 0.4").replace("detail: [-0.95, 1.5, 1.0, 2.9, 0.5, 0.05]","detail: [0, 2.2, 0, 5.2, 0.05, 0.4]")
  run('c',c)
finally: open(P,'w').write(src)
