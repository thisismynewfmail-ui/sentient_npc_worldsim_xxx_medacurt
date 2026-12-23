import sys,traceback; sys.path[:0]=["tests","."]
import kinds as K
bed=K.Ctx("thorn",1,reach=None).bed(mind=False); bed.put("rested")
try: bed.act(["fan"],0)
except Exception: traceback.print_exc(limit=-4)
