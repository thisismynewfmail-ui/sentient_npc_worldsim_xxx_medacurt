"""The kind's own checks alone.  own.py <tree>"""
import sys, os
R = sys.argv[1]; sys.path[:0] = [R, R + "/tests"]; os.chdir(R)
import kinds as K
from kinds import orrery as M
c = K.Ctx("orrery", seed=3)
bad = [0, 0]
def check(ok, msg="", *a):
    bad[0 if ok else 1] += 1
    if not ok or "ession" in msg or "record" in msg or "then from" in msg: print("ok " if ok else "BAD", msg)
    return ok
c.check = check
M.checks(c)
print("ok %d, bad %d" % tuple(bad))
