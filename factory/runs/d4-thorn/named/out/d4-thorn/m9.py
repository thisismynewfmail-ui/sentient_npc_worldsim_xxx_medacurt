import re
p='web/js/hollow/kind_thorn.js'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
print(s.count('st.on !== false ? dev.pwK : 0'), s.count('dev.glowK'))
LIVE='live = st.on !== false ? c01(dev.pw * 5) : 0, run = live * dev.pwK'
r('run = st.on !== false ? dev.pwK : 0',LIVE,3)
i=s.index('  frame(D, dev, v, f) {')
a,b=s[:i],s[i:]
a=a.replace('dev.glowK','(0.25 + 0.75 * live) * dev.glowK'); b=b.replace('dev.glowK','lit')
s=a+b
r('''    // 1. her fever, in the roots''','''    const lit = (0.25 + 0.75 * live) * dev.glowK, cfg = dev.cfg;
    // 1. her fever, in the roots''')
r('dev.ph += TAU * 0.4 * dt;','dev.ph += TAU * 0.4 * dt * live;')
r('* pulse * (0.35 + 0.65 * run) * lit','* pulse * lit')
r('''    // (the one tree in the hive with a fire of its own colour, unless the player gave the device another)
    if (v.hue !== dev.look.hue) { v.hue = dev.look.hue; if (v.hue === HIVE_GLOW) setHex(dev.u.uGlowC, '#ff5a1a'); }''',
'''    // (the one tree in the hive with a fire of its own colour, its cosmetic `ember`, unless the player gave the whole device a hue)
    if (v.hue !== dev.look.hue || v.ember !== cfg.ember) { v.hue = dev.look.hue; v.ember = cfg.ember; setHex(dev.u.uGlowC, v.hue === HIVE_GLOW ? v.ember : v.hue, EMBER); }''')
r('v.fanDv.uInner += glowStep((0.05 + 0.32 * s.tmp) * lit - v.fanDv.uInner);','v.fanDv.uInner += glowStep((0.05 + 0.32 * s.tmp) * 2 * c01(cfg.leaf, 0.5) * lit - v.fanDv.uInner);   // (the cosmetic `leaf`)')
r('s.beat += dt * TAU * (0.09','s.beat += dt * live * TAU * (0.09')
r('s.down += dt * (0.25 + 0.75 * run);','s.down += dt * (s.down < 10 ? run : 0.25 + 0.75 * run);')
r("v.hue = null;","v.hue = null; v.ember = null;")
r("const FRONDS = 12, VIALS = 6;","const FRONDS = 12, VIALS = 6, EMBER = '#ff5a1a';")
r("_: ['probe', [-0.6, 0.9, 0.7], 'wand']","_: ['tend', [-0.6, 0.9, 0.7]]")
open(p,'w').write(s)
p='sentient/hollow/dev_thorn.py'; s=open(p).read()
r('#ff8a3a','#ff5a1a',2)
r('''        if not isinstance(dev["st"].get("clue"), dict):
            P.ensure_clues(H, hive, dev)                                # (the glyph's three rings show before any panel is open)
''','')
open(p,'w').write(s)
