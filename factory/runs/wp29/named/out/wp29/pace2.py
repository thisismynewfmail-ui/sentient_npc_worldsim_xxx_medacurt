# is the in-suite pace slowed by the machine or by the suite's own heap?  outside process samples at the same time
import sys, subprocess, time, random, gc, json
sys.path[:0]=['tools','tests']
src=open('tests/test_hollow_balance.py').read()
ns={'random':random,'time':time}; exec(src[src.index('class Pace'):src.index('pace = Pace()')],ns)
if len(sys.argv)>1:
    p=ns['Pace']()
    t0=time.time()
    while time.time()-t0<float(sys.argv[1]): p.take(1); time.sleep(.1)
    g=sorted(p.got); print('outside ms n/min/med/max',len(g),[round(x*1e3,2) for x in (g[0],g[len(g)//2],g[-1])]); sys.exit()
import hollow_economy as E
def show(w):
    p=ns['Pace'](); p.take(20); a=sorted(p.got)[10]
    gc.disable(); q=ns['Pace'](); q.take(20); b=sorted(q.got)[10]; gc.enable()
    print(w,'gc on %.2f  gc off %.2f  objects %d'%(a*1e3,b*1e3,len(gc.get_objects())),flush=True)
show('before')
o=subprocess.Popen([sys.executable,'-B',__file__,'7'])
for s in ('small','large'):
    c=time.process_time(); w=time.time(); r=E.run_cell(s,'labor',3,3.0,rule='short',wide=3); print(s,'cpu',round(time.process_time()-c,2),'wall',round(time.time()-w,2)); show('after '+s)
o.wait(); show('alone after')
