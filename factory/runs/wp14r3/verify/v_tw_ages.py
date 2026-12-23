"""wp14r3-v: tests/test_hollow_town_watch.py exactly as it stands, with every set_age printed (who, from, to, in which
section) and the mother of sec_birth_clear named with the age she had when she was picked."""
import importlib.util
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("ttw", os.path.join(ROOT, "tests", "test_hollow_town_watch.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
real = T.set_age


def set_age(o, age):
    f = sys._getframe(1).f_code.co_name
    print("     [ages] %s: %s (%s) %.2f -> %.2f" % (f, o.id, o.sex, o.age, age), flush=True)
    return real(o, age)


T.set_age = set_age
real_b = T.sec_birth_clear


def sec_birth_clear():
    pool = T.young_folk(400)
    first = next((o for o in pool if o.sex == "f" and not o.sleeping), None)
    print("     [ages] at the start of sec_birth_clear the first woman of the list is %s, aged %s" % (
        getattr(first, "id", None), round(first.age, 2) if first is not None else None), flush=True)
    print("     [ages] ... and women of 18 to 45 in that list, awake: %s" % [
        (o.id, round(o.age, 1)) for o in pool if o.sex == "f" and 18.0 <= o.age <= 45.0 and not o.sleeping][:8], flush=True)
    return real_b()


T.SECTIONS = [(n, sec_birth_clear if f is real_b else f) for n, f in T.SECTIONS]
if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(T.main())
