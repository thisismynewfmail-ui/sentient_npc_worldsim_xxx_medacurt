"""devkit's check_fit over every kind and seat of a checkout: fit_survey.py <repo> <out.json> [keys]"""
import sys, os, json, tempfile, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look"
sys.path.insert(0, D); import _mods
repo, out = sys.argv[1:3]
t = tempfile.mkdtemp(); three = _mods.copy(repo, t)
open(t + "/k.mjs", "w").write("await import('./hollow/poses_all.mjs'); const D = await import('./hollow/devices.mjs'); const o = {}; for (const k of D.DEVICE_KINDS) { const m = D.kindMeta(k); o[k] = m && m.seats ? m.seats.length : 0; } console.log(JSON.stringify(o));")
r = subprocess.run(["node", t + "/k.mjs"], capture_output=True, text=True); print(r.stderr[-800:]); seats = json.loads(r.stdout.strip().splitlines()[-1]); print(seats)
want = sys.argv[3].split(",") if len(sys.argv) > 3 else list(seats)
def one(ks):
    k, s = ks; t = tempfile.mkdtemp()
    try:
        th, key = _mods.draft(repo, t, k)
        return ks, _mods.run(t, th, "check_fit.mjs", {"key": k, "slot": s, "modes": [["endure", 0, 0], ["struggle", 1, 0]], "heights": [1.5, 1.92], "clothes": CL})
    except Exception as e: return ks, {"err": repr(e)[:400]}
    finally: shutil.rmtree(t, ignore_errors=True)
CL = _mods.clothes(repo); res = {}
with ThreadPoolExecutor(2) as ex:
    for (k, s), r in ex.map(one, [(k, s) for k in want for s in range(seats[k])]): res["%s:%d" % (k, s)] = r
json.dump(res, open(out, "w"))
LIM = {"hand (holds on)": .1, "hair": .1}
for ks, r in res.items():
    if not r or r.get("err"): print(ks, "ERR", (r or {}).get("err")); continue
    bad = [(n, v) for n, v in r["hits"] if not n.startswith("att:") and v["v"] > LIM.get(n.split(" | ")[-1], .055 if n.endswith(" on)") else .02)]
    big = [(n, v) for n, v in r["cloth"] if v["n"] > 6 * r["moments"] / 12]
    print(ks, len(bad), len(big), "; ".join("%s %.1fcm" % (n, v["v"] * 100) for n, v in bad[:4]), "| cloth", "; ".join("%s %d" % (n, v["n"] / r["moments"]) for n, v in big[:3]), r["errors"][:2])
