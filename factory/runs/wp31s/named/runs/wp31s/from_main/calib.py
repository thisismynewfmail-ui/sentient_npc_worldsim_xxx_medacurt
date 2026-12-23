"""How long the fixed piece of work of the two suites' time bounds takes, and a second generator's build beside it: the fastest and
the usual of many, in processor time.  Run in hrun's timed lane from a tree's root."""
import ast, copy, json, os, sys, time
sys.path.insert(0, os.getcwd())
src = open("tests/test_hive_gen2.py", encoding="utf-8").read()
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "fixed_work")
ns = {"CPU": time.process_time, "time": time, "json": json, "copy": copy}
exec(compile(ast.Module([fn], []), "fixed_work", "exec"), ns)
work = ns["fixed_work"]


def show(what, t):
    t = sorted(t)
    print("%-22s n %3d  fastest %7.1f ms  a tenth under %7.1f  median %7.1f  slowest %7.1f" % (
        what, len(t), t[0] * 1e3, t[len(t) // 10] * 1e3, t[len(t) // 2] * 1e3, t[-1] * 1e3))
    return t


print("load", os.getloadavg(), "cores", sorted(os.sched_getaffinity(0)), "nice", os.nice(0))
a = show("fixed work", [work() for _ in range(250)])
from sentient.hollow import hive_gen2 as G2
for size, doc in (("small", "harvest"), ("medium", "choir"), ("large", "transport"), ("large", "harvest")):
    ts = []
    for _ in range(4):
        t0 = time.process_time(); G2.build_hive2(1234, doc, size); ts.append(time.process_time() - t0)
    show("build %s/%s" % (size, doc), ts)
b = show("fixed work again", [work() for _ in range(250)])
lo = min(a[0], b[0])
print("88 of the fastest: %.2f s;  90: %.2f s;  175: %.2f s" % (88 * lo, 90 * lo, 175 * lo))
