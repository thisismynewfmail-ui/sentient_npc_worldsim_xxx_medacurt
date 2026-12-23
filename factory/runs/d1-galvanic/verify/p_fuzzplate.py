# the shared fuzz with a plate in the walker's pack: does the String's way out pass I-OUT / I-PREFIX?
import sys,os,runpy
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import re
src=open("tests/test_hollow_controls_fuzz.py").read()
i=src.find("class Walker"); print(src[i:i+1800])
