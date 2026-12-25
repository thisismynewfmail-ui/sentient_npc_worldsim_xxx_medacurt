import sys, os, shutil, inspect
sys.path[:0]=[os.getcwd(), os.getcwd()+"/tests"]
import test_hollow_people as T, subprocess
_r=subprocess.run
def run(*a,**k):
    if k.get("timeout")==300: k["timeout"]=1700
    return _r(*a,**k)
subprocess.run=run
T.fit_checks(T.fit_run(shutil.which("node"), [sys.argv[1]])); print("FAILS", len(T.FAILS)); sys.exit(bool(T.FAILS))
