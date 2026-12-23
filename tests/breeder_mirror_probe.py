"""The Breeder's browser mirror, the Python side (tests/breeder_mirror_probe.js's twin): the same inputs through
breeder_cfg, and the same JSON shape printed.  The two outputs must be identical - that is the mirror proven.

    python tests/breeder_mirror_probe.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sentient.sim import breeder_cfg as BC   # noqa: E402

CLEAN_A = {"fertility": 12.5, "running": True, "color": "#00FF88", "pause": 999, "face": 400, "junk": 1}
CLEAN_B = {"fertility": "x", "running": "yes", "color": "red", "pause": None}
CLEAN_C = {"fertility": 30.0, "pause": 5.0, "running": False, "face": 180.0, "color": "#ff5d8f"}
ROUNDS = [[12.345, 1], [2.5, 0], [-0.05, 1], [0.145, 2], [7.0, 0]]
PAINS = [30, 5, 600, 0, 12.5]

mirror = {
    "clean": [{"cfg": BC.clean_cfg(CLEAN_A)[0], "changed": BC.clean_cfg(CLEAN_A)[1]},
              {"cfg": BC.clean_cfg(CLEAN_B)[0], "changed": BC.clean_cfg(CLEAN_B)[1]},
              {"cfg": BC.clean_cfg(CLEAN_C, CLEAN_A)[0], "changed": BC.clean_cfg(CLEAN_C, CLEAN_A)[1]}],
    "round": [BC.round_d(v, d) for v, d in ROUNDS],
    "pain": [BC.pain_for(f) for f in PAINS],
}
print(json.dumps({"mirror": mirror}, sort_keys=True))
