import sys,os; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import random, test_hollow_transit as T
O=random.Random
for s in (1,2,3,4,5,6):
    T.random.Random=lambda *_a,s=s: O(s)
    T.w4()
T.random.Random=O
