import sys, json, os
root=os.getcwd(); sys.path[:0]=[root+"/tests",root]
import test_hollow_people as T
r=T.fit_run("node", None); json.dump(r,open(sys.argv[1],"w")); T.fit_checks(r)
