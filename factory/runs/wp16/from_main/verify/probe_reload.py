"""WP-16 verifier probe (stand-ins): a save and reload in the middle of growth's work.

Two identical stand-in hives: faults coming, a broken loom regrowing, a growth queued and half grown.  One is saved
(json round trip of the hive record, as manager.save writes it) half way and reloaded into fresh dicts; both run on.
Every device's wear/fault/broken/regrow moments, the queue, the grown list and the stocks must agree.

Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this file>
"""
import json
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_growth as T            # noqa: E402
from sentient.hollow import growth as G   # noqa: E402
from sentient.hollow import economy as ECO  # noqa: E402

GH, DAY = T.GH, T.DAY


def setup():
    plan = T.small_plan()
    H, hive, ids = T.stand(plan=plan, women=4, wrights=1)
    g = G._g(hive)
    T.bloom_store(H, hive)
    hive["eco"]["stock"].update({"bloom": 6.0, "plates": 30.0, "silk": 10.0, "gems": 5.0, "clotsilk": 4.0})
    al = next(a for a in plan["alcoves"] if (a.get("spec") or {}).get("kind") == "loom")
    g["queue"].append({"slot": al["id"], "kind": "loom", "t": H.now(), "paid": False, "paid_t": None, "t0": None,
                       "gr": 0.0, "gr_t": None, "by": None, "design": False, "flaw": None})
    devs = sorted(hive["devices"].values(), key=lambda d: d["id"])
    for i, d in enumerate(devs[:10]):
        d["wear"] = 0.97 + 0.002 * i
    lm = T.dev_of(hive, "loom", 1)
    lm["broken"], lm["broken_t"], lm["on"] = True, H.now(), False
    return H, hive, al["id"]


def snap(H, hive, slot):
    G.flush(H, hive, H.now())
    devs = {d["id"]: (round(d.get("wear", 0.0), 6), bool(d.get("fault")), d.get("fault_t"), bool(d.get("broken")),
                      d.get("rep_t"), d.get("t"), (d.get("st") or {}).get("gr")) for d in hive["devices"].values()}
    q = [(e["slot"], e.get("paid"), round(e.get("w_s", 0.0), 3)) for e in hive["eco"]["growth"]["queue"]]
    st = {r: round(ECO.stock_of(hive, r), 6) for r in ("bloom", "plates", "silk", "gems", "clotsilk")}
    return devs, q, [x.get("slot") for x in hive.get("grown") or ()], st


def main():
    Ha, ha, slot = setup()
    Hb, hb, _ = setup()
    T.run(Ha, ha, 4 * GH + 0.5 * DAY, 50.0)
    T.run(Hb, hb, 4 * GH + 0.5 * DAY, 50.0)
    # save and reload hive b (the record through json, as a save file holds it)
    try:
        text = json.dumps(hb)
        ok_json = True
    except (TypeError, ValueError) as e:
        text, ok_json = None, str(e)
    print(("ok   " if ok_json is True else "FAIL ") + "the hive record is JSON as growth leaves it mid-work (%s)" % ok_json)
    if text is None:
        return
    nb = json.loads(text)
    hb.clear()
    hb.update(nb)                                      # (the same dict object: H.hives and H.plans still point at it)
    G._ORD.clear()
    G._HEALED.clear()
    T.run(Ha, ha, 0.75 * DAY, 50.0)
    T.run(Hb, hb, 0.75 * DAY, 50.0)
    a, b = snap(Ha, ha, slot), snap(Hb, hb, slot)
    diff = [k for k in a[0] if a[0][k] != b[0].get(k)]
    same = not diff and a[1:] == b[1:]
    print(("ok   " if same else "FAIL ") + "a save and reload half way: the same hive after (devices differing %d: %s; "
          "queue %s / %s; grown %s / %s; stocks %s / %s)" % (len(diff), [(k, a[0][k], b[0].get(k)) for k in diff[:2]],
                                                            a[1], b[1], a[2], b[2], a[3], b[3]))


if __name__ == "__main__":
    main()
