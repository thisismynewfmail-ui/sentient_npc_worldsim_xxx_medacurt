"""Each guard of the repair broken in turn, in a scratch tree given as argv[1] (never the branch): the own checks must turn red."""
import re, subprocess, sys
W = sys.argv[1]; P = W + "/sentient/hollow/dev_bloom.py"
src = open(P, encoding="utf-8").read()
M = [
 ("no stop on fever or blood loss", 'if temp is not None and f_(temp, 37.0) >= HOT:', 'if False:'),
 ("no stop on blood loss", 'return "loss" if f_(loss) >= LOST else None', 'return None'),
 ("a tonic for a feverish woman", '            return False                                     # (nor to', '            pass                                     # (nor to'),
 ("session_done drops what the step gives back", '                self.lend(H, s, n, med, out, now)\n                if ev', '                if ev'),
 ("wither spoils the bank", 'effect="stock_spoil:bloom:session"', 'effect="stock_spoil:bloom:flask"'),
 ("draws without ichor", 'return "ichor" if p.get("dry") else ""', 'return ""'),
 ("draws with every flask ripe, and starts again when one is taken", '        why = self.full(hive, dev, s) if s["drawing"] else None', '        why = None', '            why = self.full(hive, dev, s)\n        if why', '            why = None\n        if why', ' or h >= glass - 1e-9:', ':'),
 ("room made later is hers to fill", ', f_(s["cap"]) - f_(s["set"]))', ', 1e9)'),
 ("a slower clamp keeps her longer (hours)", 'return round(min(COLLECT_H, self.share(dev) / (CELLS_H * max(1.0, f_(dev.get("mx"), 1.0)))), 6)', 'return COLLECT_H'),
 ("her hours settled at the pace of the moment", 'max(1.0, f_(dev.get("mx"), 1.0))', 'max(1e-6, ECO._rest_rate(dev))'),
 ("warmed, she gives more", '1.0 if s and s["slow"] else ', ''),
 ("frosted, the draw begins again on her", '        if s["drawing"]:                                     # (her part is over with', '        if False:                                     # (her part is over with'),
 ("the exposure ignores the glass", '                h = min(h, self.room(hive, dev, s) / max(1e-9, CELLS_H * self.sets(hive, dev)))', '                pass'),
 ("wither takes the fullest whatever is chosen", 'p, i = self.known(H, dev), arg\n', 'p = self.proc(dev); i = max(range(FLASKS), key=lambda k: p["fl"][k])\n'),
 ("the tile's tray never moves", 'dev["st"]["tray"] = int(max(0.0,', 'dev["st"]["tray"] = 0 * int(max(0.0,'),
 ("a visit for nothing costs a cycle", '(1e-6 if why == "chill" else SCARCE_H) and not bar', '0.0 and not bar'),
 ("the meter reckons again", 'round(clamp(s["set"]), 3) if held', 'round(clamp(CELLS_H * s["h"] * self.drive(hive, dev)), 3) if held'),
 ("the mark goes at the first growth", 'min(1.0, f_(p.get("wth0")) + REGROWN)', '0.5'),
 ("chill keeps the mark", 'dev["st"].update(chill=1, wth=-1, col=0.0, sep=0.0)', 'dev["st"].update(chill=1, col=0.0, sep=0.0)'),
 ("a broken record is left broken", 'elif not sound(p["s"][0]):', 'elif False:'),
 ("the store is not there", None),
 ("the lines stay in after a finished cycle", '                    s["lines"] = False\n            return -back, ev', '                    pass\n            return -back, ev'),
 ("the lines never say they run home", '2 if home else 1', '1'),
 ("the thorn is never up", 'else 1 if s["mode"] == "tonic" and not s["ret"] else 0', 'else 0'),
]
if len(sys.argv) > 2: M = [m for m in M if any(w in m[0] for w in sys.argv[2:])]
bad = 0
try:
    for name, *reps in M:
        s = src
        row = None
        if reps[0] is None:
            row = open(W + "/sentient/hollow/kspec/bloom.py", encoding="utf-8").read()
            assert 'stores={"bloom": 3.0}' in row
            open(W + "/sentient/hollow/kspec/bloom.py", "w", encoding="utf-8").write(row.replace('stores={"bloom": 3.0}', 'stores={}'))
        else:
            for a, b in zip(reps[::2], reps[1::2]):
                assert s.count(a) == 1, (name, s.count(a), a)
                s = s.replace(a, b)
            open(P, "w", encoding="utf-8").write(s)
        out = subprocess.run([sys.executable, "-B", "tests/test_hollow_kind.py", "--kind", "bloom", "--only", "OWN"], cwd=W, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin:/usr/local/bin", "PYTHONDONTWRITEBYTECODE": "1", "FUZZ_SEED": "11"}).stdout
        red = [l for l in out.splitlines() if l.startswith("FAIL OWN")]
        bad += not red
        print("%-5s %s: %d red; %s" % ("RED" if red else "GREEN", name, len(red), (red or [""])[0][10:150]))
        if row is not None:
            open(W + "/sentient/hollow/kspec/bloom.py", "w", encoding="utf-8").write(row)
finally:
    open(P, "w", encoding="utf-8").write(src)
print("every mutation caught" if not bad else "%d NOT caught" % bad)
