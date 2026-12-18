"""Verifier probe: a worst-case body (vitals at the floor, NaN, inf) and an out-of-world occupant (index mirror
only): the values stay JSON (no NaN/Infinity), nothing raises, phrases are not offered beyond sight, the vitals are
null out of the world."""
import os, sys, json, math
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM
reports = []
orig = P.errors.report
P.errors.report = lambda *a, **kw: reports.append(a)
r = TP.Rig(kinds=("orrery", "tk_lab", "tk_ward"))
H = r.H
n = r.women[("tk_lab", 0)]
b = n.body
b.hr, b.sys_bp, b.spo2, b.temp, b.pain, b.consciousness = float("nan"), float("inf"), 49.0, 28.5, 1.0, 0.0
b.blood = 0.0
b.energy, b.thirst, b.hunger = -5.0, float("inf"), 1.0
n.mind.stress = float("nan")
conn = TP.Conn("b")
dev = r.dev["tk_lab"]; r.near(dev)
bad = []
for tab in ("held", "machine", "hive", "tamper", "looks"):
    m = TP.open_panel(H, conn, dev, focus=0, tab=tab)
    s = json.dumps(m)
    if "NaN" in s or "Infinity" in s:
        bad.append(tab)
print("worst-case body: tabs with NaN/Infinity in the spec:", bad, " vit:", m and TP.open_panel(H, conn, dev, focus=0, tab="held")["vals"].get("vit"))
# out of the world: the NPC leaves active; the index mirror keeps her
n2 = r.women[("tk_lab", 1)]
del H.s.npcs.active[n2.id]
H.s.npcs.index[n2.id]["taken"]["end_t"] = H.now() + 100.0
m = TP.open_panel(H, conn, dev, focus=1, tab="held")
off = TP.offers(H, conn)
print("out of world: vit =", m["vals"].get("vit"), " who =", m["vals"].get("h.who"), " speak offered:",
      ("speak", 1) in off.entries, " free offered:", ("free", 1) in off.entries)
e = P.exposure(H, r.hive, dev, 1)
print("out of world exposure:", e)
res = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="free", slot=1, rid=5)
print("free an out-of-world woman ->", res and res["code"], " occ:", dev["occ"])
P.errors.report = orig
print("reports:", len(reports), [str(x)[:120] for x in reports[:3]])
