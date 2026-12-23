"""Each finding's guard taken out of a scratch copy of the tip, one at a time: the named sections must turn red."""
import os, sys, subprocess, shutil
O = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp21a"
M = os.path.join(O, "mut")
DV, MG, HO, ME, FZ = ("sentient/hollow/devices.py", "sentient/hollow/manager.py", "sentient/hollow/holds.py",
                      "sentient/hollow/dev_memory.py", "tests/test_hollow_controls_fuzz.py")
P = ["tests/test_hollow_panel.py"]
FUZZ = [FZ, "--kind", "tk_lab", "--skip", "S0,S2,S3,S4,S5"]
MUTS = [
 ("control panel", None, None, None, P + ["sec_rx", "sec_bg_clock", "sec_goal_session", "sec_register", "sec_menu", "sec_clock"], {}),
 ("F1a out of the world the v1 Cantor asked", DV, "            if not self._done_heard(CANTOR, hive, nid):\n                return False\n", "", P + ["sec_bg_clock"], {}),
 ("F1b reservations ignored", DV, "            if isinstance(r, str) and r not in active:\n                continue", "            if False:\n                continue", P + ["sec_bg_clock"], {}),
 ("F1c the bound does not wait for a move", DV, '        if any(isinstance(m, dict) and m.get("id") == nid for m in (hive or {}).get("moves") or ()):\n            return "ended"', '        if False:\n            return "ended"', P + ["sec_bg_clock"], {}),
 ("F2 the crown prised at a release", DV, 'CROWN_OFF_WITH = {"freed": "released",', 'CROWN_OFF_WITH = {"freed": "prised",', P + ["sec_rx"], {}),
 ("F3a holds' alarm past the door", HO, '        AL.raise_alarm(H, hive, "freed", 0.35, by, nid=nid)\n', '        hive["alarm"] = clamp(float(hive.get("alarm", 0.0)) + 0.35)\n', P + ["sec_menu"], {}),
 ("F3b holds' alarm heard in creative", HO, "        if AL.hidden(H, by):\n            return\n        st = hive", "        st = hive", P + ["sec_menu"], {}),
 ("F3c on_freed counts in creative", MG, "            if AL.hidden(self, by):\n                return\n", "", P + ["sec_menu"], {}),
 ("F4 the crown kept at the bound", DV, '"rescued": "released", "bound": "bound"}', '"rescued": "released"}', P + ["sec_bg_clock"], {}),
 ("F4b the crown never taken off at the bound", DV, 'not in CROWNED or why in CROWN_STAYS', 'not in CROWNED or why == "bound" or why in CROWN_STAYS', P + ["sec_bg_clock"], {}),
 ("F5 the fuzz's fill does not push", FZ, "    H.devices.touch(dev, now=True)\n    return out", "    return out", FUZZ, {"FUZZ_SEED": "12345"}),
 ("F5 control", None, None, None, FUZZ, {"FUZZ_SEED": "12345"}),
 ("F7 an eased reading marks nothing", ME, "    def session_done(self,", "    def _no_session_done(self,", P + ["sec_goal_session"], {}),
 ("F8 only an own bg wrapped", DV, '    rb = getattr(cls, "bg", None) ', '    rb = cls.__dict__.get("bg") ', P + ["sec_register"], {}),
 ("F9 no guard after the release hooks (the verifier's M6)", DV, '                put = hold_marks(b, m, hard=False)\n                if put:\n                    _guarded_note(getattr(k, "kind", "?"), "release", put, nid)', "                pass", P + ["sec_rx"], {}),
 ("F9b her condition not held", DV, '            for k, was in (m.get("cond") or {}).items():\n                if hasattr(b, k)', '            for k, was in ():\n                if hasattr(b, k)', P + ["sec_rx"], {}),
("T1 a values pass at four times its cost", "tests/test_hollow_panel.py", "                P.values(r.H, r.hive, dev, 0, tab, r.D)\n            cpu, wall", "                [P.values(r.H, r.hive, dev, 0, tab, r.D) for _q in range(4)]\n            cpu, wall", P + ["sec_budget"], {}),
 ("T1 control", None, None, None, P + ["sec_budget"], {}),
]
only = sys.argv[1:]
for name, rel, a, b, argv, env in MUTS:
    if only and not any(name.startswith(o) for o in only):
        continue
    src = None
    if rel:
        p = os.path.join(M, rel)
        src = open(p).read()
        if src.count(a) != 1:
            print("SKIP %s: anchor %d times" % (name, src.count(a)), flush=True)
            continue
        open(p, "w").write(src.replace(a, b))
    try:
        r = subprocess.run([sys.executable, "-B"] + argv, cwd=M, env=dict(os.environ, **env), capture_output=True, text=True, timeout=900)
        f = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
        print("%s -> rc %d, %d FAIL%s" % (name, r.returncode, len(f), ": " + f[0][:230] if f else (" " + r.stderr[-300:] if r.returncode else "")), flush=True)
    finally:
        if src is not None:
            open(p, "w").write(src)
