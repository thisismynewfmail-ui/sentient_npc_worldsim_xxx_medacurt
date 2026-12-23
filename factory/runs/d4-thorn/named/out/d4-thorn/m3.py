p='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn/web/js/hollow/kind_thorn.js'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b)
r("longBone([-0.62, 0.46, -0.735], [0.63, 0.465, -0.745], { q: far ? q : 0.6, r: 0.045","longBone([-0.62, 0.43, -0.735], [0.63, 0.435, -0.745], { q: far ? q : 0.6, r: 0.043")
r("scale(1, 0.82, 1)","scale(1, 0.72, 1)")
r("[s * 0.47, 0.785, -0.06], [s * 0.435, 0.835, -0.32]","[s * 0.47, 0.765, -0.06], [s * 0.435, 0.85, -0.32]")
r("c.pad.translate(0, SEAT[1] - 0.55, SEAT[2])","c.pad.translate(0, SEAT[1] - 0.575, SEAT[2])")
open(p,'w').write(s)
