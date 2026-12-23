"""Mutation runner: apply one textual mutation to a scratch copy of the branch, run the named panel sections, restore."""
import os, sys, subprocess, shutil
M = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp21a/verify/mut"
DV = os.path.join(M, "sentient/hollow/devices.py")
MG = os.path.join(M, "sentient/hollow/manager.py")
MUTS = [
    ("M1 RX: no give_back in _leftovers", DV, "            if how != \"death\":\n                self.give_back(hive, dev, slot, how, nid, n)\n",
     "            pass\n", ["sec_rx"]),
    ("M2 F3: no bound in the world", DV, "            if over == \"bound\":\n                self._bound_out(n, k, hive, dev, ah, now)\n                return\n",
     "            if over == \"bound\":\n                over = \"ended\"\n", ["sec_clock"]),
    ("M3 F-6: on_freed writes the alarm itself", MG, "            AL.raise_alarm(self, hive, \"freed\", level, by, nid=nid, pos=pos)\n",
     "            hive[\"alarm\"] = min(1.0, float(hive.get(\"alarm\", 0.0)) + level)\n", ["sec_menu"]),
    ("M4 F-1: bg not clipped at her end", DV, "                out = fn(self, H, hive, dev, slot, nid, sm, min(_num(dtc, 0.0), end - t0), min(_num(now, 0.0), end))\n",
     "                out = fn(self, H, hive, dev, slot, nid, sm, _num(dtc, 0.0), _num(now, 0.0))\n", ["sec_clock"]),
    ("M5 free_person refusal removed", MG, "                if sequence_release(dev.get(\"kind\")):\n",
     "                if False and sequence_release(dev.get(\"kind\")):\n", ["sec_menu"]),
    ("M6 RX guard: no hold_marks after the release hooks", DV, "            if m is not None:\n                put = hold_marks(b, m, hard=False)\n                if put:\n                    _guarded_note(getattr(k, \"kind\", \"?\"), \"release\", put, nid)\n",
     "            pass\n", ["sec_rx"]),
    ("M7 F-1: end_t never set at put", DV, "        if e is not None:\n            ah[\"end_t\"] = e                          # (her session's clock: F-1 - only ever lowered from here on)\n",
     "        pass\n", ["sec_clock"]),
    ("M8 lower_end raises too", DV, "        if f < _num(ah[\"end_t\"], math.inf):\n            ah[\"end_t\"] = round(f, 1)\n",
     "        ah[\"end_t\"] = round(f, 1)\n", ["sec_clock"]),
]
for name, path, old, new, secs in MUTS:
    src = open(path).read()
    if src.count(old) != 1:
        print("SKIP %s: anchor found %d times" % (name, src.count(old)))
        continue
    open(path, "w").write(src.replace(old, new))
    try:
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run([sys.executable, "-B", "tests/test_hollow_panel.py"] + secs, cwd=M, env=env,
                           capture_output=True, text=True, timeout=600)
        fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
        print("%s -> rc %d, %d FAIL%s" % (name, r.returncode, len(fails), (": " + fails[0][:200]) if fails else ""))
    finally:
        open(path, "w").write(src)
