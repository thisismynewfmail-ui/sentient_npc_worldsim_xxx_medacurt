import sys,os,json
sys.path.insert(0,os.getcwd())
from sentient.hollow import kindspec as KS
a=json.loads(json.dumps(KS.dump()))
from sentient.hollow import devices as D
D.load_kinds()
b=json.loads(json.dumps(KS.dump()))
def df(x,y,p=""):
    if type(x)!=type(y): print(p,str(x)[:200],"|",str(y)[:300]);return
    if isinstance(x,dict):
        for k in sorted(set(x)|set(y)):
            if x.get(k)!=y.get(k): df(x.get(k),y.get(k),p+"."+k)
    elif x!=y: print(p,str(x)[:300],"|",str(y)[:600])
df(a,b)
