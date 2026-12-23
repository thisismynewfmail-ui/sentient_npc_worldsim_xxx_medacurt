p='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn/web/js/hollow/kind_thorn.js'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b)
r("[[0, 0.2, 0.95], [0, 0.32, 0.5], [0, 0.38, 0.0], [0, 0.42, -0.26]], (t) => 0.2 - 0.1 * t","[[0, 0.2, 0.95], [0, 0.26, 0.5], [0, 0.3, 0.0], [0, 0.34, -0.26]], (t) => 0.19 - 0.09 * t")
r("LEAN - 0.17).translate(0, 0.62, SEAT[2] + 0.41)","LEAN - 0.1).translate(0, 0.62, SEAT[2] + 0.4)")
r("[s * 0.47, 0.765, -0.06]","[s * 0.48, 0.76, -0.06]")
r("[-1, 0.98, 0.036, 0.5], [1, 1.04, 0.032, 0.42]","[-1, 0.98, 0.04, 0.25], [1, 1.04, 0.036, 0.31]")
r("y < 1.2 ? 0.34 : 0.62]], w, { q: h, tip: 0.35,","y < 1.2 ? 0.2 : 0.62]], w, { q: h, k: 0.62, tip: 0.5,")
r("s * (y < 1.2 ? 0.56 : 0.5)","s * (y < 1.2 ? 0.52 : 0.5)")
open(p,'w').write(s)
