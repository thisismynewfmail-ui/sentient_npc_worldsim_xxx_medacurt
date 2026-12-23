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
    # per time sample: the deepest corner inside chest; and the steady lifted gap to the chest
    t=src.replace("if (d > -0.01) out.push","if (d > DATA.thr) out.push").replace("const k=o[2]+'|'+o[3]+'|'+o[4]+'|'+o[5]+'|'+o[6];","const k=o[2]+'|'+o[3]+'|'+o[4]+'|'+(o[7]);").replace("slice(0,16)","slice(0,60)").replace("for (const [name, j] of Object.entries(e.model.j))","for (const [name, j] of Object.entries(e.model.j).filter((q)=>q[0]===DATA.limb))")
    def tm(tag,limb,h,build,modes,thr,lo,hi):
        d=dict(base,heights=[h],builds=[build],modes=modes,sa=0,n=160,thr=thr,limb=limb); r=x.node(t,d,timeout=500)
        rows=sorted((o[7],o[5],o[0]) for o in r["by"] if lo<=o[7]<=hi); print("==",tag,r["errors"],[(round(a*0.05,2),m,round(v*100,1)) for a,m,v in rows])
    for N in (160,400):
      for h in hs:
        for bn,b in (("slim",std[0]),("classic",std[1])):
          for ht in ("resist",):
            mm=[["endure",0,1],["resist",1,0]]*4
            tt=src.replace("const k=o[2]+'|'+o[3]+'|'+o[4]+'|'+o[5]+'|'+o[6];","const k=o[2]+'|'+o[8];").replace("mode, hand, i]","mode, hand, i, cyc]").replace("dev.st = Object.assign","cyc++; dev.st = Object.assign").replace("let n = 0;","let n = 0, cyc = 0;").replace("slice(0,16)","slice(0,60)").replace("if (d > -0.01)","if (d > 0 && hand===0)")
            r=x.node(tt,dict(base,heights=[h],builds=[b],modes=mm,sa=0,n=N),timeout=500)
            d={}
            for o in r["by"]: d.setdefault(o[2],[]).append((o[8]//2, round(o[0]*100,1)))
            print("hold %.0f s"%(N*0.05),h,bn,r["errors"],{k:sorted(v) for k,v in d.items()})
