import sys,os,math,random
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]; sys.argv=sys.argv[:1]
from sentient.hollow import panel_math as PM, panel as P
def old(v,d=0):
    f=PM._double(v)
    if f is None: return math.nan
    return f
import subprocess
# reference: the generic path, reached by a float subclass (type(v) is not float)
class FF(float): pass
R=random.Random(4); bad=0
cs=[0.0,-0.0,0.5,-0.5,0.005,-0.005,1e300,-1e300,1e299,1.7e308,5e-324,-5e-324,2**52+.5,2**53,-0.004,-0.006,math.inf,-math.inf]
import struct
for i in range(400000):
    x=cs[i] if i<len(cs) else (struct.unpack('d',struct.pack('Q',R.getrandbits(64)))[0] if i%2 else R.uniform(-1e4,1e4))
    for d in (0,1,2,3,9):
        a,b=PM.round_d(x,d),PM.round_d(FF(x),d)
        if struct.pack('d',a)!=struct.pack('d',b) and not(a!=a and b!=b):
            bad+=1
            if bad<9: print("DIFF",x,d,a,b)
print("round diffs",bad, "q inf",P.q(math.inf),P.q(math.nan),P.q(-math.inf),P.q([math.inf,1.005]), PM.round_d(1e308,9))
# service chore of a registered table with a thin row
from sentient.hollow import devices as D,kindspec as KS
import hollowstand as HS
import test_hollow_panel_ground as G
G.kind("tk_sv",P.Controls(verbs=[P.Verb("free","release",on="slot",label="Free her",fx="free"),P.Verb("hush","sabotage",label="Hush it",effect="stop")],dials=[P.Dial("pace","Pace")]))
print("row",KS.SPECS["tk_sv"]["verbs"],"jobs",[c["job"] for c in KS.chores_for("tk_sv",2)])
