import sys, time, json
root = sys.argv[1]
sys.path.insert(0, root); sys.path.insert(0, root + "/tests")
t = time.process_time()
import test_hollow_factory_client as T
d = T.server_data()
print("server_data cpu", round(time.process_time() - t, 2)); t = time.process_time()
T.hold_against_v2(d["geo"])
print("v2 cpu", round(time.process_time() - t, 2), T.LAYOUTS, T.ODD_LAYOUTS)
print({k: sorted(v) for k, v in d["geo"].items()}); print(json.dumps(d["geo"]["dynamo"]))
