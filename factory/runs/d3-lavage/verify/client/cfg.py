import sys,json
sys.path[:0]=['.','tests']
import inspect
from sentient.hollow import panel as P
print([n for n in dir(P) if 'cfg' in n or 'look' in n.lower() or 'preset' in n.lower()])
for n in ('clean_cfg','cfg_of','look_defaults'):
    if hasattr(P,n): print(inspect.getsource(getattr(P,n)))
