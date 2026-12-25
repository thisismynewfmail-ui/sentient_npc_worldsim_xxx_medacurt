import sys,os,random
sys.path.insert(0,os.path.join(os.getcwd(),"tests")); sys.path.insert(0,os.getcwd())
import kinds as K
from kinds import ECO, D, GH
def mk(**kw):
    c=K.Ctx("palate",4711) 
    return c.bed(**kw)
def show(b,t):
    d=b.dev;p=d.get("proc") or {}
    print("  %-34s on=%s run=%.2f q=%.2f sat=%s pend=%s b=%s sick=%s nau=%.3f gel=%.3f food=%.1f water=%.2f"%(t,d["st"].get("on"),p.get("run",0),p.get("q",0),d.get("sat"),d.get("pend"),p.get("b"),p.get("sick"),p.get("nau",0),b.made("gel"),b.stock("food"),b.eco["line"]["water"]))
print("A. drought with a taster, she leaves, water back")
b=mk(mind=False); h=b.put("rested"); b.run(20); show(b,"working")
b.line("water",0.0); b.run(60); show(b,"dry")
b.let_out(h,"freed"); b.run(20); show(b,"dry, empty")
b.line("water",0.8); b.stock("food",40.0); b.run(1000); show(b,"water back 20 gh, empty")
h=b.put("rested"); b.run(20); show(b,"a woman in")
print("B. empty gut, no water at all")
b=mk(mind=False); b.run(20); b.line("water",0.0); b.run(1000); show(b,"dry 20 gh, empty")
print("C. watched: nausea against the exit at 0.4")
b=mk(mind=False); h=b.put("rested")
mx=0; hit=0
for i in range(1300):
    b.run(1.0)
    n=h.body.nausea; mx=max(mx,n); hit+= n>=0.4
    if i%100==0: show(b,"t=%d body %.4f"%(i,n))
print("max body nausea",mx,"seconds at >=0.4:",hit)
