import sys,os; sys.path[:0]=['.','tests']
import test_hollow_controls_fuzz as T
W=T.Walker('thorn',T.run_seed('thorn')^0x5bd1,witness=True); c=T.Conn('pre')
def show(tag):
    d=W.dev; e=T.view(W,c,d,0,'held'); print(tag,{k:v for k,v in d['proc'].items()}, d['st'].get('line'), {k:d.get(k) for k in ('on','pw','jam','fault')}, [k for k in e][:9])
show('0')
for i in range(20):
    W.advance(2.0)
    if i%4==3: show(i)
K=T.D.KINDS['thorn'] if hasattr(T,'D') else None
print(type(K)); 
import sentient.hollow.dev_thorn as M
for n in ('step','bg','update','work','session'):
    if n in M.Thorn.__dict__:
        def w(f,n):
            def g(self,*a,**k):
                r=f(self,*a,**k); print(n,[x for x in a if isinstance(x,(int,float))],r if not isinstance(r,dict) else '..'); return r
            return g
        setattr(M.Thorn,n,w(M.Thorn.__dict__[n],n))
print([n for n in M.Thorn.__dict__ if not n.startswith('_')])
W.advance(2.0)
