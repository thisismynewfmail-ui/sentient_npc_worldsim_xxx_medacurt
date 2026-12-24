"""F6 at a woman whose record alone says it (the entry behind): what the check answers, what the ship does."""
import sys, os, types
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import test_hollow_nopreg as T
M = T.M
for preg in (None, "entry", "record"):
    H, hive = T.stand()
    n = T.adult(H, preg)
    for nm in ("ufo_check", "_place_of", "nearest_hive"):
        setattr(H, nm, types.MethodType(getattr(M.HollowManager, nm), H))
    try:
        r = H.ufo_check("w1")
    except Exception as e:
        r = repr(e)
    print(preg, "check:", r, "| ship would set out:", H.ships._eligible("w1"))
