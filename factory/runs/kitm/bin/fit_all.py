"""The suite's own fit and poses over every kind of the checkout it is run in: fit_all.py <out.json>"""
import sys, os, json, time, tempfile, shutil
sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.getcwd()]
import test_hollow_people as T
t = time.time(); node = shutil.which("node"); r = T.fit_run(node, None); json.dump(r, open(sys.argv[1], "w")); print("fit %.0f s" % (time.time() - t)); T.fit_checks(r)
t = time.time(); tmp = tempfile.mkdtemp(); T.copy_modules(tmp); p = T.poses_run(node, tmp, None); print("poses %.0f s" % (time.time() - t)); T.poses_checks(p); shutil.rmtree(tmp)
