from common import *
import importlib.util, random
c=ctx(2)
sp=importlib.util.spec_from_file_location("ks",R+"/tests/kinds/somnarium.py"); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
# 1. is a rostered sleeper kept past the exit rule?  group sleep / off / whose shift is next
now=A.shift_start(A.shift_n(400000.0))+350.0
som={"id":"som","kind":"somnarium","deck":3,"hall":"rest","slots":4,"free":1,"on":True}
shelf={"id":"shelf","kind":"shelfward","deck":3,"hall":"rest","slots":40,"free":40,"on":True}
for grp in ("sleep","off"):
  w=T._woman(grp,now,kind="somnarium",dev="som",st="hold",roster="galley",group=grp,held_h=6.5,med={"strain":0.18,"tone":.8,"bone":1.0})
  s=T._snap(c,now,[w],[som,shelf],needs={}); d=A._Decision(s,now,random.Random(1))
  print("rostered,",grp,"held 6.5 h, strain .18 -> exit",[(e[2][:3],e[3]) for e in A._exit_list(d)])
# 2. earliest a sleeper can meet the bell that is hers: hours in bed until the row's exit
rule=KS.compile_rule(S.ROW["exit"][0][0])
for k in (1.0,0.9,0.75,0.5):
  for s0 in (0.3,0.45,0.6,0.8):
    h=0.0; st=s0
    while not rule({"med":{"strain":st},"body":None,"held_h":h}): h+=0.1; st=max(0,s0-0.06*k*h)
    print("canopy factor",k,"strain in",s0,"-> leaves after %.1f gh"%h, "" if h<=8 else "PAST THE NEXT BELL (her bed is not free for the next shift)", "| her own next shift is 16 gh after she lay down; the Keeper's call-up opens at 15" if s0==.6 else "")
