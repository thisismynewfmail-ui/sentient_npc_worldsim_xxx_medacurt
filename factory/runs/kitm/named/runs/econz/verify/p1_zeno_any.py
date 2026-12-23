"""Verifier probe p1: a deck whose bank sits at a band boundary where its own band decides the slope's sign
(SHED idles the shed <= 2 kinds -> the bank climbs; DIM runs them -> it falls).  How many window events does one beat
take, how long does it take, and do 1 s / 20 s / 120 s beats agree?

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p1_zeno.py <worktree>
"""
import os
import sys
import time

WT = sys.argv[1]
sys.path.insert(0, WT)
sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402
from sentient.hollow import beat2                          # noqa: E402
from sentient.hollow import cantor as CANTOR               # noqa: E402
from sentient.core import errors                           # noqa: E402

CANTOR.decide = lambda *a, **kw: None
NOTES = []
_note = errors.note


def note(key, text, *a, **kw):
    NOTES.append(text)
    return _note(key, text, *a, **kw)


errors.note = note

GEN = float(os.environ.get("GEN", "0.178"))
HS.standin_kind("vz_gen", slots=0, holds=False, deck=(3,), shed=None, makes={"power": GEN}, needs_power=False)
HS.standin_kind("vz_knit", slots=1, deck=(1,), shed=1, draw=0.04)


def build():
    from sentient.hollow import devices as D
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=[])
    hive["size"], hive["doctrine"], hive["lumen"] = "small", "labor", 0
    devs = []
    k = 0
    for i, (kind, deck, n) in enumerate([("vz_gen", 3, 0), ("vz_knit", 1, 1), ("vz_knit", 1, 1)]):
        kd = D.KINDS.get(kind)
        dev = HS.device(H, hive, kind, deck=deck, i=100 + i, slots=max(n, kd.slots if kd is not None else 1))
        for s in range(n):
            w = HS.woman(H, "pz%d_%d" % (i, k), seed=9100 + k)
            assert HS.hold_out(H, hive, dev, w, s) is None
            k += 1
        devs.append(dev)
    pw = hive["eco"]["power"]
    pw["bank"] = [0.305, 1.0, 1.0]
    hive["eco"]["power"]["lumen_f"] = 0.0
    return H, hive, devs


fires = [0]
_fire = getattr(getattr(ECO, "_Window", None), "_fire", None)


def counted(self, *a, **kw):
    fires[0] += 1
    return _fire(self, *a, **kw)


if _fire is not None:
    ECO._Window._fire = counted


def run(dt, secs=240.0):
    H, hive, devs = build()
    pw = hive["eco"]["power"]
    fires[0] = 0
    del NOTES[:]
    t0 = time.perf_counter()
    beats = 0
    left = secs
    worst = 0.0
    while left > 1e-9:
        step = min(dt, left)
        H.s.clock.t += step
        b0 = time.perf_counter()
        beat2.run(H, hive, step, H.now())
        worst = max(worst, time.perf_counter() - b0)
        beats += 1
        left -= step
    took = time.perf_counter() - t0
    return {"dt": dt, "beats": beats, "events": fires[0], "events_per_beat": round(fires[0] / beats, 1),
            "ms_per_beat": round(1000 * took / beats, 2), "worst_ms": round(1000 * worst, 2),
            "bank": [round(b, 4) for b in pw["bank"]], "band": list(pw["band"]), "notes": len(NOTES),
            "mem_occ": [o for o in devs[1]["occ"]], "echo_occ": [o for o in devs[2]["occ"]]}


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "need":
        H, hive, devs = build()
        H.s.clock.t += 1.0
        beat2.run(H, hive, 1.0, H.now())
        pw = hive["eco"]["power"]
        print("need", pw["need"], "gen", pw["gen"], "supply", pw.get("supply"), "bank", pw["bank"], "band", pw["band"])
        for d in devs: print(d["kind"], d.get("st"), ECO.running(d), d["occ"])
    else:
        for dt in (1.0, 20.0, 120.0):
            print(run(dt))
        print("example note:", NOTES[:1])
