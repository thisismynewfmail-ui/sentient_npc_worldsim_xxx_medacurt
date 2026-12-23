"""WP-22 verifier probe 12: decisions per unit of time (WP-17's finding routed to WP-22: v1's 15 % a decision moves 4x
fewer women remote).  The live berth row's exits roll ["roll", "<", 0.15] once per decision in alloc's exit list:
the chance a game hour then depends on the decision interval (near 30 s, remote 120 s).  Run from the worktree root."""
import os
import random
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

from sentient.hollow import alloc as A     # noqa: E402
from sentient.hollow import kindspec as K  # noqa: E402

GH = K.GAME_HOUR
NOW = 400000.0


def woman(nid):
    return {"nid": nid, "sex": "f", "age": 30.0, "alive": True, "st": "hold", "kind": "berth", "dev": "b_" + nid,
            "deck": 1, "hall": "h", "world": False, "med": {"plasma": 0.0, "strain": 0.0}, "body": None, "mind": None,
            "idx": {"read": False}, "ledger": {"t": NOW - 3600.0, "g": {"c": 1.0}}, "held_h": 100.0, "moved_t": NOW - 99999}


def hour_rate(every, trials=400):
    """The share of berth women whose 'needed' exit fired within one game hour of decisions every `every` clock s."""
    fired = 0
    per_hour = GH / every
    for t in range(trials):
        n_dec = int(per_hour) + (1 if random.Random(t).random() < per_hour - int(per_hour) else 0)
        hit = False
        for d in range(n_dec):
            now = NOW + d * every
            devs = [{"id": "b_w%d" % t, "kind": "berth", "deck": 1, "hall": "h", "slots": 1, "free": 0, "on": True},
                    {"id": "mem1", "kind": "memory", "deck": 1, "hall": "h", "slots": 1, "free": 1, "on": True}]
            s = {"now": now, "doctrine": "harvest", "size": "medium", "cands": [woman("w%d" % t)], "devices": devs,
                 "movers": {"world": 5, "calls": 0, "bg": 5}}
            ex = A.exits(s, random.Random(t * 1000 + d), now)
            if any(getattr(e, "why", None) == "needed" or (isinstance(e, (tuple, list)) and "needed" in e) for e in ex):
                hit = True
                break
        fired += hit
    return fired / float(trials)


near, remote = hour_rate(30.0), hour_rate(120.0)
print(("ok   " if abs(near - remote) < 0.05 else "BAD  ")
      + "P20 the berth's 'needed' exit (roll < 0.15 a decision): a game hour of decisions every 30 s fires for %.0f %% of "
        "the women, every 120 s for %.0f %% (the same rule watched or not would give the same share)"
      % (100 * near, 100 * remote))
