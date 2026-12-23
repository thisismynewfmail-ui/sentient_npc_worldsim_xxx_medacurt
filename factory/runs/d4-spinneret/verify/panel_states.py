"""Panel readings of the spinneret in several states, on the stand-in v2 hive. usage: panel_states.py <worktree> <out.json>"""
import sys, json
W = sys.argv[1]; sys.path[:0] = [W, W + "/tests"]
import hollowstand as HS
from sentient.hollow import devices as D, panel as P, economy as ECO
from sentient.core import errors
out = {}
def fresh():
    H = HS.stand_h(); hive = HS.v2_hive(H)
    dev = [d for d in hive["devices"].values() if d["kind"] == "spinneret"]
    dev = dev[0] if dev else HS.device(H, hive, "spinneret", deck=2)
    w = HS.woman(H, "w1", seed=145, age=31.0); ah = HS.hold_in(H, hive, dev, w, 0)
    k = D.KINDS["spinneret"]
    k.on_enter(H, hive, dev, 0, w, ah, H.now())
    return H, hive, dev, w, ah, k
def run(X, secs, ease=False):
    H, hive, dev, w, ah, k = X
    for _ in range(int(secs)):
        H.s.clock.t += 1.0
        now = H.now()
        (k.ease if ease else k.tick)(H, hive, dev, 0, w, ah, 1.0, now); ah["last"] = now
        k.work(H, hive, dev, 1.0, now)
def show(name, X):
    H, hive, dev, w, ah, k = X
    r = {t: P.spec(H, hive, dev, None, 0, t, H.devices) for t in ("held", "machine", "hive", "tamper", "looks")}
    out[name] = {"spec": r, "st": dict(dev["st"])}
    v = {**r["held"]["vals"], **r["machine"]["vals"], **r["tamper"]["vals"]}
    print("==", name, "| st", dev["st"], "| place", dev["proc"]["s"][0])
    for q in ("toll", "word", "arms", "bleed", "circuit", "count", "pull", "spindles", "strand", "gland", "bobbins", "pulses", "state", "lamp", "out", "pump"):
        print("   ", q, json.dumps(v.get(q))[:200])
X = fresh(); run(X, 65); show("an hour in", X)
X[0]["x"] if 0 else None
H, hive, dev, w, ah, k = X
w.d["med"]["plt"] = 0.35; run(X, 3); show("at the platelet floor", X)
X = fresh(); run(X, 65); X[4]["ease"] = "blood loss"; run(X, 20, True); show("eased: body failing", X)
X = fresh(); run(X, 65); H, hive, dev, w, ah, k = X; k.do_toggle(H, hive, dev, None, None, None, None); dev["jam"] = True; run(X, 5); show("sealed", X)
X = fresh(); run(X, 80); H, hive, dev, w, ah, k = X; k.do_rinse(H, hive, dev, 0, None, None, None); run(X, 16); show("rinsed", X); k.do_withdraw(H, hive, dev, 0, None, None, None); run(X, 2); show("lines withdrawn", X)
print("tile st has any word of the lines:", [x for x in dev["st"] if "line" in x], "snap", H.devices.snap(w))
json.dump(out, open(sys.argv[2], "w"), default=str)
print("errors", errors.counts())
