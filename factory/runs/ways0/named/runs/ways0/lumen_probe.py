"""lumen_probe.py <kind>...: what the runner's bed books as used lumen in one game hour, and what of it the power window burnt.
Two readings a kind: its row as it is, and the same row with nothing in `eats`."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
import test_hollow_kind as T
from sentient.hollow import economy as ECO, kindspec as KS

def read(kind, eats):
    row = KS.SPECS[kind]
    KS.SPECS[kind] = dict(row, eats=eats)
    power = [0.0]
    real = ECO.power_settle
    def spy(H, hive, occ, h, now, devs=None, beat=None):
        win = real(H, hive, occ, h, now, devs=devs, beat=beat)
        power[0] += win.used["dark"] + win.used["dis_c"] + win.used["dis_o"]
        return win
    ECO.power_settle = spy
    try:
        r = T.Run(kind, 7, False)
        r.at = "U-E"
        with T.K.as_live(kind) as r.lacks:
            bed = T.full_of_fit(r, "eats")
            for x in list(bed.holds):
                if x == "stock:lumen":
                    bed.stock("lumen", 4.0)
            u0, p0 = bed.used("lumen"), power[0]
            T.works(r, bed, 1.0, {})
            return bed.used("lumen") - u0, power[0] - p0
    finally:
        ECO.power_settle = real
        KS.SPECS[kind] = row

for k in sys.argv[1:]:
    own = dict(KS.SPECS[k]["eats"] or {})
    for name, eats in (("its row %s" % own, own), ("nothing in eats", {})):
        a, p = read(k, eats)
        print("%-9s %-32s booked as used %.4f, of it the power window %.4f, the rest %.4f" % (k, name, a, p, a - p))
