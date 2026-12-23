import sys, traceback, time
sys.path[:0] = ['.', 'tests']
import kinds as K, importlib
M = importlib.import_module('kinds.thorn')
ctx = K.Ctx('thorn', seed=int(sys.argv[2]) if len(sys.argv) > 2 else 5)
fs = [M._fever, M._hard, M._ways, M._course, M._press, M._hands, M._far, M._keeper]
t = time.time()
for f in fs:
    if len(sys.argv) > 1 and sys.argv[1] not in ('all', f.__name__): continue
    a = len(ctx.results)
    try: f(ctx)
    except Exception: traceback.print_exc(limit=-4)
    for ok, w in ctx.results[a:]: print('ok  ' if ok else 'FAIL', f.__name__, w)
print('%.1fs' % (time.time() - t))
