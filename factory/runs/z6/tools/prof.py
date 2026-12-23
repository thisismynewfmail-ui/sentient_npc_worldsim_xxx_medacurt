"""prof.py <root> <variant> <size> <doctrine>: where one variant's proof spends its processor time."""
import cProfile, os, pstats, sys, time
root = sys.argv[1]
sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, root)
import test_hive_gen2 as T2
v, size, doc = int(sys.argv[2]), sys.argv[3], sys.argv[4]
t = time.process_time()
pr = cProfile.Profile(time.process_time)
pr.enable()
f, ex, row = T2.run_variant(v, size, doc)
pr.disable()
print(row); print(f, ex)
print("cpu %.1f s (with the profiler)" % (time.process_time() - t))
st = pstats.Stats(pr); st.sort_stats("cumulative")
rows = []
for (fn, ln, name), (cc, nc, tt, ct, cal) in st.stats.items():
    if "test_hive_gen2" in fn or "walk.py" in fn or "hive_gen2" in fn or "walkcheck" in fn or "stamp.py" in fn:
        rows.append((ct, tt, nc, "%s:%d %s" % (os.path.basename(fn), ln, name)))
for ct, tt, nc, w in sorted(rows, reverse=True)[:42]:
    print("%7.2f %7.2f %8d  %s" % (ct, tt, nc, w))
