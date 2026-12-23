import sys
sys.path[:0]=['.','tests']
from sentient.hollow import dev_lavage as L, panel as P
C=L.Lavage.controls
print('one slider moved on a fresh machine ->',P.clean_cfg(C,{"lk_hum":0.4},{}))
print('presets',C.presets)
import subprocess
