import sys, os, tempfile, shutil
sys.path[:0]=[os.getcwd(), os.getcwd()+"/tests"]
import test_hollow_people as T
T.fit_checks=lambda r:None; T.fit_run=lambda *a:None
T.one_kind(shutil.which("node"), [sys.argv[1]]); print("FAILS", T.FAILS)
