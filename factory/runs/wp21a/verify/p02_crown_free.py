"""Probe P2/P3: a crowned worker (loom, dynamo) freed through her device's panel (the real door) - her body before and
after (head pain, sedation, consciousness: D4's extended I-RX 'no body field worse after a release') and, in creative
mode, the hive's alarm (F-6).  Stand-in hive (the fuzz's Walker), no world."""
import os, sys, json
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_controls_fuzz as F
from sentient.hollow import devices as DV, panel as P

def body_view(n):
    b = n.body
    parts = getattr(b, "parts", {}) or {}
    return {"head_pain": round(float((parts.get("head") or {}).get("pain", 0.0) or 0.0), 3),
            "sedation": [e for e in (getattr(b, "effects", None) or []) if isinstance(e, list) and e and e[0] == "sedation"],
            "conscious": round(float(b.consciousness), 3),
            "scar": (n.d.get("hollow_scar") or {}).get("sev")}

for kind in ("loom", "dynamo"):
    for mode in ("survival", "creative"):
        W = F.Walker(kind, 99, witness=False)
        H, hive, dev = W.H, W.hive, W.dev
        H.s.player.gamemode = mode
        nid = dev["occ"][0]
        n = H.s.npcs.active.get(nid)
        n.d["crown"] = {"hive": hive["id"], "by": "a1", "t": H.now(), "grip": 0.85, "will": 0.0}
        hive["alarm"] = 0.0
        f0 = int((hive.get("stats") or {}).get("freed", 0))
        before = body_view(n)
        conn = F.Conn("p2")
        ent = F.view(W, conn, dev, 0, "held")
        r = F.act(W, conn, dev, "free", 0, ent.get(("free", 0)), None, 1)
        after = body_view(n)
        print(json.dumps({"kind": kind, "mode": mode, "code": (r or {}).get("code"), "out": dev["occ"][0] != nid,
                          "crown_left": bool(n.d.get("crown")), "alarm": hive.get("alarm"),
                          "freed_count_delta": int((hive.get("stats") or {}).get("freed", 0)) - f0,
                          "before": before, "after": after,
                          "pack": str(H.s.player.inv.to_json())[:200] if hasattr(H.s.player.inv, "to_json") else None}))
