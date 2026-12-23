"""Probe: the economy API under junk input, v1 hives and odd records - nothing may raise or go non-finite."""
import os, sys, json, math, traceback
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import economy as ECO

H = HS.stand_h()
hive = HS.v2_hive(H)
HS.fill(H, hive, 20, seed=3)
dev = sorted(hive["devices"].values(), key=lambda d: d["id"])[0]
v1 = HS.v1_hive(H, hid="v1h")
bad = []
def t(name, fn, *a, **k):
    try:
        r = fn(*a, **k)
        s = json.dumps(r, allow_nan=False, default=str)
        return r
    except Exception as e:
        bad.append((name, type(e).__name__, str(e)[:120]))
        return None

nan, inf = float("nan"), float("inf")
for res in ("gel", "lumen", "water", "salt", "haem", "sap", "faces", "money", "nonsense", None, 5):
    for amt in (nan, inf, -inf, -3, 0, 1e308, "x", None):
        t("put %r %r" % (res, amt), ECO.put, hive, res, amt)
        t("draw %r %r" % (res, amt), ECO.draw, hive, res, amt)
        t("draw care %r %r" % (res, amt), ECO.draw, hive, res, amt, care=True)
for line in ("sap", "heat", "power", "nonsense", None, 3):
    t("level %r" % line, ECO.level, hive, line, dev)
    t("level v1 %r" % line, ECO.level, v1, line, dev)
for d in (dev, {}, {"kind": None}, {"kind": "frame", "deck": "x"}, {"kind": "zzz"}):
    for h in (hive, v1, {}, None):
        for fn in (ECO.power_at, ECO.band, ECO.rate, ECO.mult, ECO.power_factor):
            t("%s %r" % (fn.__name__, d.get("kind") if isinstance(d, dict) else d), fn, h, d)
for fn in (ECO.view, ECO.levels_msg, ECO.care_reserve, ECO.fallbacks, ECO.care_critical):
    t(fn.__name__, fn, hive); t(fn.__name__ + " v1", fn, v1); t(fn.__name__ + " {}", fn, {})
t("needs", ECO.needs, H, hive); t("needs v1", ECO.needs, H, v1)
for dtc in (nan, inf, -5, 0, "x", None, 1e9):
    t("settle %r" % dtc, ECO.settle, H, hive, dtc, H.now())
for now in (nan, inf, None, "x", -1e9):
    t("settle now %r" % now, ECO.settle, H, hive, 1.0, now)
for key in ("stop", "jam", "break", "line_zero:sap:1", "nerve_zero:2:1", "stock_spoil:haem:2", "stale:ledger", None, 5,
            "take:lumen_cell:1", "", "line_zero:water:0", "line_zero:heat@deck:0", "line_zero:mainspring@dev:0"):
    d2 = dict(dev, occ=[None] * len(dev["occ"]))
    t("sabotage %r" % key, ECO.sabotage, H, hive, d2, key, "p", H.now())
    t("sabotage v1 %r" % key, ECO.sabotage, H, v1, d2, key, "p", H.now())
for key in ("take:lumen_cell:1", "take:lumen_cell:n", "take:tray", "take:hoard", "take:salt:1", "take:gems:3", None,
            "stop", "take:hollow_gel:2"):
    for n in (None, nan, -1, 1e300, "x"):
        t("take_loot %r n=%r" % (key, n), ECO.take_loot, H, hive, dev, key, "p", n=n)
        t("take_loot v1 %r n=%r" % (key, n), ECO.take_loot, H, v1, dev, key, "p", n=n)
t("black_start junk", ECO.black_start, hive, "x", H.now())
t("black_start 9", ECO.black_start, hive, 9, H.now())
t("dark_moves", ECO.dark_moves, H, hive, H.now())
t("dark_moves v1", ECO.dark_moves, H, v1, H.now())
t("tagged junk", ECO.tagged, hive, None)
t("tag junk", ECO.tag, hive, "line:sap", nan, "p")
t("study junk", ECO.study, hive, None)
t("learn junk", ECO.learn, hive, "lexicon", nan, sub=None)
t("learn junk2", ECO.learn, hive, "mimic", nan)
# after all of it: the record still plain JSON, every number finite
try:
    json.dumps(hive, allow_nan=False)
    print("hive record: plain JSON, finite")
except Exception as e:
    print("hive record NOT plain finite JSON:", e)
    def walk(x, p=""):
        if isinstance(x, float) and not math.isfinite(x): print("  non-finite at", p, x)
        elif isinstance(x, dict):
            for k, v in x.items(): walk(v, p + "/" + str(k))
        elif isinstance(x, list):
            for i, v in enumerate(x): walk(v, p + "/%d" % i)
    walk(hive)
print("lumen", hive["lumen"], type(hive["lumen"]).__name__, "stock min", min(hive["eco"]["stock"].values()))
print("%d problems" % len(bad))
for b in bad[:60]:
    print("  ", b)
