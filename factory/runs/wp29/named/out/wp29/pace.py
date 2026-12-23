import sys
sys.path[:0]=['tools','tests']
import hollowstand as HS, time
import importlib.util
src=open('tests/test_hollow_balance.py').read()
i=src.index('class Pace'); j=src.index('pace = Pace()')
import random
ns={'random':random,'time':time}; exec(src[i:j],ns)
p=ns['Pace'](); p.take(40); g=sorted(p.got); print('mine ms min/med/max',[round(x*1000,2) for x in (g[0],g[20],g[-1])])
