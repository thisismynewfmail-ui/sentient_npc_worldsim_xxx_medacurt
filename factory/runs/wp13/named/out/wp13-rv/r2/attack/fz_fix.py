"""The record fuzz on the proposed repair (cwd = fixtry/), only the fields it touches (consoles, body, occ, a of a device and of a v2 device)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fz_records as F
F.DEV_KEYS = [k for k in F.DEV_KEYS if k in ("body", "occ", "a")]
F.HIVE_KEYS = ["consoles"]
F.AH_KEYS = []
F.IX_KEYS = []
if __name__ == "__main__":
    F.main(sys.argv[1])
