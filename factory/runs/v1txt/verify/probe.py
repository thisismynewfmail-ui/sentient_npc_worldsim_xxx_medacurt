import sys,importlib.util,subprocess
sys.path.insert(0,'.')
from sentient.hollow import captive_lines as N, alloc as A
def old(path,name):
    s=subprocess.run(['git','show','5cbce99d^:'+path],capture_output=True,text=True).stdout
    g={'__name__':name,'__file__':path,'__package__':'sentient.hollow'}; exec(compile(s,path,'exec'),g); return g
O=old('sentient/hollow/captive_lines.py','x')
for T in ('LINES','THOUGHTS'):
    a,b=O[T],getattr(N,T)
    for k in sorted(set(k for k in list(a)+list(b) if k.startswith('cocoon'))):
        print(T,k,len(a.get(k,())),len(b.get(k,())),'maxlen',max(len(s) for p in b[k] for s in (p if isinstance(p,tuple) else (p,))))
    print(T,'other keys changed since:',[k for k in a if not k.startswith('cocoon') and a[k]!=b.get(k)])
from sentient.hollow.kspec import cocoon as R
RO=old('sentient/hollow/kspec/cocoon.py','y')['ROW']
print([k for k in R.ROW if R.ROW[k]!=RO.get(k)],[k for k in RO if k not in R.ROW])
print([n for n in dir(A) if 'expos' in n.lower()])
