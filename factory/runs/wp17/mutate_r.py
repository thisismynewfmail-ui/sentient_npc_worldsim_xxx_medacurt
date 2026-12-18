"""WP-17 repair mutations (plan.md 4.2): each guard of sentient/hollow/background.py removed in a scratch copy of the
tree; tests/test_hollow_background.py must go red (a FAIL line other than the suite's own wall-time check) for every
one.  M1-M18 the builder's (anchors moved with the repair), V19-V32 the verifier's, R1-R7 the repair's own guards.

    PYTHONDONTWRITEBYTECODE=1 python3 -B mutate_r.py <worktree> <scratch dir> [M1,V19,...]
"""
import os
import shutil
import subprocess
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
REL = "sentient/hollow/background.py"
MUT = {
    "M1 landings ignore the I/O budget":
        ("        if not _spend(hive, now, 1, 1):\n            break\n", "        _spend(hive, now, 1, 1)\n"),
    "M2 the queue ignores the I/O budget":
        ("        if not _spend(hive, now, op[\"loads\"], op[\"writes\"]):\n            break\n",
         "        _spend(hive, now, op[\"loads\"], op[\"writes\"])\n"),
    "M3 no round robin (the same slice every beat)":
        ("    hive[\"_cur\"] = (start + k) % n\n", "    hive[\"_cur\"] = 0\n"),
    "M4 the slice half the size":
        ("int(math.ceil(n * dtc / CURSOR_FULL - 1e-9))", "int(math.ceil(n * dtc / (2 * CURSOR_FULL) - 1e-9))"),
    "M5 a new device's clock starts a day back":
        ("    t0 = now - dtc\n    for dev in devs.values():", "    t0 = now - GAME_DAY\n    for dev in devs.values():"),
    "M6 her clock does not stop at her ETA":
        ("        if stop and nid in stop:\n", "        if False:\n"),
    "M7 a move may land on a dark deck":
        ("dev.get(\"on\", True) is False or _deck_dark(hive, dev):", "dev.get(\"on\", True) is False:"),
    "M8 minors and men may be moved":
        ("    if not target_ok(sm.get(\"sex\"), sm.get(\"age\")):\n        return \"not an adult woman\"\n", ""),
    "M9 no order when she came into the world first":
        ("                if nid in mgr.active:\n                    _to_order(H, hive, m, now)\n            except Exception:",
         "            except Exception:"),
    "M10 no slot reserved":
        ("    reserve(dev, slot, nid)\n    lst.append(m)\n", "    lst.append(m)\n"),
    "M11 reservations never lifted":
        ("    want = set()\n    for m in _mv(hive):", "    return\n    want = set()\n    for m in _mv(hive):"),
    "M12 the moves message ignores the deck":
        ("            if lg[\"deck\"] != pd or lg[\"t1\"]", "            if lg[\"t1\"]"),
    "M13 no steps on a long turn":
        ("    n = max(1, min(SUB_MAX, int(dtc / CURSOR_FULL + 0.5))) if out else 1", "    n = 1"),
    "M14 bg before work (the stub's order lost)":
        ("        try:\n            if k.work(H, hive, dev, t1 - t0, t1):\n                touched = True\n"
         "        except Exception:\n            errors.report(\"a Hollow device at work\", who=dev.get(\"id\"))\n"
         "        for slot, nid, sm, s0, e in out:",
         "        for slot, nid, sm, s0, e in out:"),
    "M15 near only inside the bounds":
        ("    return \"near\" if d <= NEAR_PAD else", "    return \"near\" if d <= 0 else"),
    "M16 a failing woman to a working kind":
        ("    if not (getattr(k, \"recovery\", False) or getattr(k, \"passage\", False)) and D.failing(H, nid):\n"
         "        return \"failing\"\n", ""),
    "M17 the mending read and written at once, not queued":
        ("                _mend(H, hive, dev, slot, nid, sm, now)\n",
         "                H.devices._mend_record(hive, dev, slot, nid, sm, now)\n"),
    "M18 the old place not worked to the ETA before the landing":
        ("            work_one(H, hive, d, eta, stop)         # (each place to the ETA",
         "            pass  # work_one(H, hive, d, eta, stop)         # (each place to the ETA"),
    "V19 a landing may take a slot reserved for someone else":
        ("    r = reserved(dev, slot)\n    return r is None or r == nid\n", "    return True\n"),
    "V20 a woman no longer the hive's still lands":
        ("    if sm is None or not sm.get(\"alive\") or not _ours(hive, nid, sm):\n        return True\n    to = m.get(\"to\")",
         "    if sm is None:\n        return True\n    to = m.get(\"to\")"),
    "V21 a pen's list keeps a woman who landed":
        ("    _out_of_pens(hive, nid)\n    _set_clock(d2, s2, nid, min(now, t_sw))", "    _set_clock(d2, s2, nid, min(now, t_sw))"),
    "V22 a failing woman's fallbacks not limited to recovery":
        ("        if fail and kind not in D.RECOVERY:\n            continue\n", ""),
    "V23 the landing's clock in the new place starts now, not at the ETA":
        ("    _set_clock(d2, s2, nid, min(now, t_sw))", "    _set_clock(d2, s2, nid, now)"),
    "V24 a broken device accepted as a landing":
        ("    if dev is None or dev.get(\"broken\") or dev.get(\"on\", True) is False or _deck_dark(hive, dev):",
         "    if dev is None or _deck_dark(hive, dev):"),
    "V25 a broken device accepted for a move":
        ("    if dev.get(\"broken\") or dev.get(\"on\", True) is False:\n        return \"down\"\n", ""),
    "V26 left_world does nothing":
        ("    _set_clock(dev, slot, nid, _num(now))\n    return True\n\n\n# ====", "    return True\n\n\n# ===="),
    "V27 on_return does nothing":
        ("    _work_her(H, hv, dev, slot, nid, sm, _num(now))\n    return True", "    return True"),
    "V28 the remote tier treated as far":
        ("\"far\" if d <= FAR_R else \"remote\"", "\"far\""),
    "V29 the moves message includes women in the world":
        ("        if m[\"id\"] in mgr.active:\n            continue\n        got = []", "        got = []"),
    "V30 the moves message ignores the 72 m radius":
        (" or _seg_dist(p, lg[\"from\"], lg[\"to\"]) > MOVES_R:", ":"),
    "V31 a dead occupant's place not freed in the cursor":
        ("            dev[\"occ\"][slot] = None                 # (died, or the record is gone: the place is free)\n"
         "            H.devices._leftovers(hive, dev, slot, nid, None, None, \"death\" if sm is not None else \"gone\")\n"
         "            H.devices.touch(dev)\n            continue\n        s0 = start",
         "            continue\n        s0 = start"),
    "V32 the old place released before the ETA (moves land at planning)":
        ("        if eta <= now:\n            out[m[\"id\"]] = eta", "        out[m[\"id\"]] = eta"),
    "R1 an own clock past the turn's end dropped (finding 1)":
        ("        if slot in ahead:\n            _set_clock(dev, slot, nid, ahead[slot])     # (... hers where it stands "
         "past the turn's end: kept)\n        elif e < now:", "        if e < now:"),
    "R2 stale moves kept (finding 7)":
        ("    return _loose(sm) or _place_id(H, hive, m.get(\"id\"), sm) != m.get(\"from\")", "    return False"),
    "R3 a pending move planned for a loose woman (finding 7)":
        ("    if _loose(sm):\n        return \"loose\"\n", ""),
    "R4 the moves message reads the legs raw (finding 4)":
        ("        for lg in _legs_of(m):                      # (read leniently",
         "        for lg in m.get(\"legs\") or ():                      # (read leniently"),
    "R5 a move with no time it could land at kept (finding 4)":
        ("                if _num(m.get(\"eta\"), None) is None or _gone(H, hive, m, sm):",
         "                if _gone(H, hive, m, sm):"),
    "R6 the order reads the legs raw (finding 4)":
        ("    left = [{k: lg[k] for k in (\"kind\", \"from\", \"to\", \"deck\", \"t0\", \"t1\")} for lg in _legs_of(m) "
         "if lg[\"t1\"] > now]",
         "    left = [dict(lg) for lg in m.get(\"legs\") or () if _num(lg.get(\"t1\")) > now]"),
    "R7 the remote tier back at the 120 s beat (finding 2, 3)":
        ("EVERY = {\"near\": 1.0, \"far\": 20.0, \"remote\": 20.0}", "EVERY = {\"near\": 1.0, \"far\": 20.0, \"remote\": 120.0}"),
}


def main():
    src = open(os.path.join(SRC, REL)).read()
    caught = n = 0
    for name, (a, b) in MUT.items():
        tag = name.split()[0]
        if ONLY and tag not in ONLY:
            continue
        n += 1
        d = os.path.join(OUT, tag)
        if os.path.exists(d):
            shutil.rmtree(d)
        cnt = src.count(a)
        if cnt != 1:
            print("%-66s NOT APPLIED (%d matches)" % (name, cnt), flush=True)
            continue
        shutil.copytree(SRC, d, ignore=shutil.ignore_patterns(".git", "web", "userdata", "docs", "__pycache__", "*.pyc"))
        if tag == "M14":
            tail = "                    errors.report(\"a Hollow device: a background occupant\", who=nid)\n"
            assert src.count(tail) == 1
            mut = src.replace(a, b).replace(tail, tail + "        try:\n            if k.work(H, hive, dev, t1 - t0, t1):\n"
                                            "                touched = True\n        except Exception:\n"
                                            "            errors.report(\"a Hollow device at work\", who=dev.get(\"id\"))\n", 1)
        else:
            mut = src.replace(a, b)
        open(os.path.join(d, REL), "w").write(mut)
        r = subprocess.run([sys.executable, "-B", "tests/test_hollow_background.py"], cwd=d, capture_output=True,
                           text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=900)
        fails = [ln for ln in r.stdout.splitlines() if ln.startswith("FAIL") and not ln.startswith("FAIL the suite ran")]
        ok = r.returncode != 0 and bool(fails)
        caught += ok
        print("%-66s rc=%d %2d FAIL  %s" % (name, r.returncode, len(fails),
                                            (fails[0][:110] if fails else "-- NOT CAUGHT --")), flush=True)
        shutil.rmtree(d)
    print("caught %d of %d" % (caught, n), flush=True)


if __name__ == "__main__":
    main()
