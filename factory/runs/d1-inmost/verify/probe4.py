import sys, os, traceback, json, random
ROOT=os.getcwd(); sys.path[:0]=[ROOT, ROOT+"/tests"]
import hollowstand as HS
from sentient.hollow import devices as D
from sentient.hollow.hive2 import *
import sentient.hollow.hive2 as H2, inspect
print([n for n in dir(H2) if not n.startswith("_")][:40])
