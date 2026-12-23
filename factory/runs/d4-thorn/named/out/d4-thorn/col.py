import sys; sys.path[:0]=['.','tests']
import test_hollow_kind as T, kinds as K, importlib
from sentient.hollow import dev_thorn as TH, logistics as LG
o=TH.Thorn.collect
def c(self,H,hive,dev,by=None):
    print('collect',by,dev.get('tray'),LG.is_v2(hive)); 
    r=o(self,H,hive,dev,by); print('->',r); return r
TH.Thorn.collect=c
T.main() if hasattr(T,'main') else None
