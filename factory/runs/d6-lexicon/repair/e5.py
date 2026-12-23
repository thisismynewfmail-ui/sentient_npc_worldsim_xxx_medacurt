P='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon/web/js/hollow/kind_lexicon.js'
s=open(P,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
rep("0.016, { q, segs: 26, tip: 0.2,","0.016, { q: q * 0.6, segs: 26, tip: 0.2,")
rep("radial: 9, segs: 13 })];","radial: 8, segs: 13 })];")
rep("{ radial: 6, nseg: 18, cap: true, up: [0, 1, 0]","{ radial: 6, nseg: 14, cap: true, up: [0, 1, 0]")
rep("[-0.36, 0.27, -0.66], [0, 0.297, -0.69], [0.36, 0.27, -0.66]","[-0.36, 0.275, -0.66], [0, 0.306, -0.69], [0.36, 0.275, -0.66]")
rep("q: far ? 0.45 : 0.75, k, keel","q: far ? 0.45 : 0.7, k, keel")
open(P,'w',encoding='utf-8').write(s)
