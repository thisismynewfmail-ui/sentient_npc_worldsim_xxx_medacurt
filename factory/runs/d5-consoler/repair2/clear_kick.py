"""The package's CLEAR script under other conditions: 60 frames a second, half strength, heights to 1.98, five outfits, every way of pulling away."""
import sys, os, importlib
E='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d5-consoler'
sys.path[:0]=[E+"/tests",E]
import kinds as K
C=importlib.import_module("kinds.consoler")
src=C.CLEAR
a="[{ form: 'slim', fat: 0.2 }, { form: 'classic', fat: 0.6, face: { hips: 1.8, bust: 1.5 } }]"; assert a in src
src=src.replace(a,"DATA.builds").replace("0.05, ","DATA.dt, ").replace("(0.05, cam)","(DATA.dt, cam)").replace("d > -0.01","d > -0.02").replace("worst: out.slice(0, 3)","worst: out.filter((o, i) => out.findIndex((q) => q[3] === o[3] && q[5] === o[5]) === i).slice(0, 9)"); assert "findIndex" in src
B=[{"form":"slim","fat":0.0},{"form":"classic","fat":1.0,"face":{"hips":2,"bust":1.5}},{"form":"classic","fat":0.4,"outfit":{"bottom":"long_skirt"}},{"form":"classic","fat":0.4,"outfit":{"top":"robe","outer":"cloak"}}]
three="file://"+os.path.join(E,"web","lib","three.module.min.js")
kicks="kick: kick && i < 24 ? kick : null, ka: kick && i < 24 ? i * 0.05 : -1"; assert kicks in src, src[src.index("kick: kick"):][:120]
src=src.replace(kicks,"kick: kick && i * DATA.dt < 1.2 ? kick : null, ka: kick && i * DATA.dt < 1.2 ? i * DATA.dt : -1")
with K.as_live("consoler"):
    x=K.Ctx("consoler",7)
    for kick in ("scream","jolt"):
      for dt,sg,hold in ((1/60,1,180),(0.05,1,40)):
          st=[]
          for m in ("resist","struggle","defiant","panic","endure","despair","talk"):
              for frm in ("endure","calm",m): st+=[[frm,0 if frm!=m else sg,1,hold,0],[m,sg,0,int(hold*0.7),int(2/dt),kick]]
          r=x.node(src,{"heights":[1.5,1.67,1.92],"builds":B,"steps":st,"dt":dt,"kick":kick,"three":three},timeout=900)
          print(kick,"dt %.3f sg %.2f hold %d"%(dt,sg,hold), r and (r["n"],r["errors"],r["worst"]), flush=True)
