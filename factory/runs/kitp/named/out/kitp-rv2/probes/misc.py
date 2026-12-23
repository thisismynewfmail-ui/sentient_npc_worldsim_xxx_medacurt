import sys,os,random,math,struct
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]; sys.argv=sys.argv[:1]
from sentient.hollow import panel_math as PM, devices as D, kindspec as KS, panel as P
import hollowstand as HS
def old(v,d=0):
    f=PM._double(v)
    if f is None: return math.nan
    if not math.isfinite(f): return f
    p=10**PM._dec(d); t=f*p+0.5
    if not math.isfinite(t): return t/p
    return PM._z(math.floor(t)/p)
r=random.Random(5); bad=0
sp=[0.0,-0.0,-0.4,-0.5,.5,1e299,1e300,-1e300,1.7e308,-1.7e308,5e-324,math.inf,-math.inf,math.nan,2.**53,1e22,-1e-9]
for i in range(600000):
    v=sp[i%len(sp)] if i<400 else struct.unpack("d",r.randbytes(8))[0] if i%3==0 else r.uniform(-1000,1000)
    d=r.randrange(0,10)
    a,b=PM.round_d(v,d),old(v,d)
    if struct.pack("d",a)!=struct.pack("d",b) and not(a!=a and b!=b): bad+=1; print(v,d,a,b) if bad<5 else 0
print("round_d differs",bad)
cls=type("K",(D.Kind,),dict(kind="tk_sv",slots=1,holds=True,label="Sv",describe="A test kind.",controls=P.Controls(verbs=[P.Verb("free","release",on="slot",label="Free her",fx="free"),P.Verb("hush","sabotage",label="Hush it",effect="stop")],dials=[P.Dial("pace","Pace")])))
HS.standin_kind("tk_sv",cls=cls,slots=1,st={"on":1})
KS.SPECS["tk_sv"].update(verbs={"free":"release"},effects={})
print("registered: jobs",[c["job"] for c in KS.chores_for("tk_sv",2)],"row untouched",KS.SPECS["tk_sv"]["verbs"])
for k in KS.live_kinds():
    K=D.KINDS.get(k)
    if getattr(K,"controls",None) is None: continue
    row=KS.SPECS[k]; print(k,"row==table",row["verbs"]==K.verbs,row["effects"]==K.effects)
