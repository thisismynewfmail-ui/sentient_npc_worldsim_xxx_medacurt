import sys; sys.path[:0]=['.','tests']
from sentient.hollow import panel as P, devices
C=P.compiled('censer')
print('a new tile cfg {} -> after the player moves only the ember slider:', P.clean_cfg(C,{'ember':0.6},{}))
