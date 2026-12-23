# proof: with the panel's reach 9 m (a console at the stern would do the same) the creative suite is green again
import os,sys,runpy
R=os.getcwd(); sys.path[:0]=[R,os.path.join(R,"tests")]
import sentient.hollow.devices
from sentient.hollow import panel as P
P.OPEN_R=9.0; P.PANEL_R=11.0
sys.argv=["tests/test_hollow_creative.py"]
runpy.run_path(os.path.join(R,"tests/test_hollow_creative.py"),run_name="__main__")
