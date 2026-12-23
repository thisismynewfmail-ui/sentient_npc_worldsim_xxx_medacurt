import sys, os, json
E='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d5-consoler'
sys.path[:0]=[E+"/tests",E]
import kinds as K, importlib
C=importlib.import_module("kinds.consoler")
src=C.CLEAR
src=src.replace("[{ form: 'slim', fat: 0.2 }, { form: 'classic', fat: 0.6, face: { hips: 1.8, bust: 1.5 } }]", "DATA.builds")
src=src.replace("[['endure', 0, 1], ['endure', 0, 0], ['resist', 1, 0], ['calm', 0, 1], ['despair', 0, 1]]","DATA.modes")
src=src.replace("sg, sa: 0","sg, sa: DATA.sa").replace("kick: null","kick: (i%40)<12?DATA.kick:null").replace("b <= 20)","b <= DATA.bmax && b >= DATA.bmin)")
src=src.replace("i < 160","i < DATA.n").replace("0.05","DATA.dt")
src=src.replace("out.sort((a, b) => b[0] - a[0]);","out.sort((a, b) => b[0] - a[0]); const by={}; for(const o of out){const k=o[1]+'|'+o[2]+'|'+o[5]; if(!by[k]) by[k]=o;}")
src=src.replace("worst: out.slice(0, 3)","worst: out.slice(0, 3), by: Object.values(by).slice(0,16)")
assert "DATA.builds" in src and "DATA.modes" in src
print("subs", [q in src for q in ("DATA.sa","DATA.kick","DATA.bmax","DATA.n;","DATA.dt")])
outfit={"slim":{"form":"slim","fat":0.0},"broad":{"form":"classic","fat":1.0,"face":{"hips":2,"bust":1.5}},"skirt":{"form":"classic","fat":0.4,"outfit":{"bottom":"long_skirt"}},"robe":{"form":"classic","fat":0.4,"outfit":{"top":"robe","outer":"cloak"}}}
modes=[["endure",0,1],["calm",0,1],["endure",0,1],["resist",1,0],["endure",0,1],["struggle",1,0],["despair",0,1],["listen",0,1],["talk",0,1],["talk",0,0],["panic",1,1],["resist",1,1],["calm",0,0]]
with K.as_live("consoler"):
    x=K.Ctx("consoler",7)
    base={"three":"file://"+os.path.join(E,"web","lib","three.module.min.js"),"builds":list(outfit.values()),"modes":modes,"sa":1,"kick":None,"dt":0.05,"n":120,"bmin":1,"bmax":20}
    def go(tag,**kw):
        d=dict(base,**kw); r=x.node(src,d,timeout=500)
        print("==",tag, r and (r["n"],r["errors"]));
        for o in (r or {}).get("by",[]): print("  ",o)
    src2=src.replace("if (i % 8) continue;","if (i > 40 && i % 8) continue;")
    std=[{"form":"slim","fat":0.2},{"form":"classic","fat":0.6,"face":{"hips":1.8,"bust":1.5}}]
    src=src2.replace("const k=o[1]+'|'+o[2]+'|'+o[5];","const k=o[2]+'|'+o[3]+'|'+o[4]+'|'+o[5]+'|'+o[6];")
    hs=[1.5,1.67,1.92]
    go("own builds: endure hand down -> resist, hand lifted (as tick does it)",heights=hs,builds=std,sa=0,n=160,modes=[["endure",0,1],["resist",1,0]])
    go("resist while hand down -> hand lifted",heights=hs,builds=std,sa=0,n=160,modes=[["endure",0,1],["resist",1,1],["resist",1,0]])
    go("light resist sg .25",heights=hs,builds=std,sa=0,n=160,modes=[["endure",0,1],["resist",0.25,1],["resist",0.25,0]])
    go("the package's own order",heights=hs,builds=std,sa=0,n=160,modes=[["endure",0,1],["endure",0,0],["resist",1,0],["calm",0,1],["despair",0,1]])
    go("own test order, thin outfits, 60 fps", heights=hs,builds=[{"form":"slim","fat":0.0}],dt=0.0167,n=300,sa=0,modes=[["endure",0,1],["resist",1,0]])
    go("back down: resist lifted -> hand down", heights=hs,builds=std,sa=0,n=160,modes=[["resist",1,0],["resist",1,1],["endure",0,1],["calm",0,0],["calm",0,1]])
