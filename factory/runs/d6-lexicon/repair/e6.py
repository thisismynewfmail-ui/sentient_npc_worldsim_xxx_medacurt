import re
P='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon/web/js/hollow/kind_lexicon.js'
s=open(P,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
rep("const FALL = 0.5,","// (a glow moved toward aim[0], at most 0.2 a frame - the light rule, glowStep's - and written here: a step returned is a number too)\nconst glowTo = (dv) => { const d = aim[0] - dv.uI; dv.uI += d > 0.2 ? 0.2 : d < -0.2 ? -0.2 : d; };\nconst FALL = 0.5,")
rep("v.earDv.uI += glowStep((0.03 + 0.25 * s.ask + 0.62 * s.talk) * glow - v.earDv.uI);","aim[0] = (0.03 + 0.25 * s.ask + 0.62 * s.talk) * glow; glowTo(v.earDv);")
rep("v.threadDv.uI += glowStep(0.85 * run * dev.glowK * (0.88 + 0.12 * Math.sin(s.phase * 1.7)) - v.threadDv.uI);","aim[0] = 0.85 * run * dev.glowK * (0.88 + 0.12 * Math.sin(s.phase * 1.7)); glowTo(v.threadDv);")
rep("v.plaqueDv.uI += glowStep((dark || cf.glyphs === false && told < 0 ? 0 : 1.2 * glow) - v.plaqueDv.uI);","aim[0] = dark || (cf.glyphs === false && told < 0) ? 0 : 1.2 * glow; glowTo(v.plaqueDv);")
open(P,'w',encoding='utf-8').write(s)
