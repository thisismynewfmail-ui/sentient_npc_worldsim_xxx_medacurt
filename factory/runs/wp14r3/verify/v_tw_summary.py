"""Summarize the verifier's town-watch runs: rc, the follower's last phase, far behind, the birth walk-out, the man."""
import re, sys, glob, os
L = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp14r3-v/logs"
pat = sys.argv[1] if len(sys.argv) > 1 else "*_test_hollow_town_watch.log"
for f in sorted(glob.glob(os.path.join(L, pat))):
    t = open(f, errors="replace").read()
    hs = re.search(r"PYTHONHASHSEED=(\d+)", t)
    cwd = re.search(r"# cwd (\S+)", t).group(1)
    tree = "branch" if cwd.endswith("v-wp14r3") else os.path.basename(cwd)
    res = re.search(r"^(ALL OK in \d+s|\d+ FAILED in \d+s)", t, re.M)
    fol = re.search(r"she follows \(([\d.]+) m from the player after (\d+) ticks; Follow on (\d+) of them.*?frights cut short: (\d+)", t)
    far = re.search(r"far behind \((\d+) m, on the ground at .*?\(([\d.]+) m from it", t)
    walk = re.search(r"once she walks clear the child comes \(after (\d+) ticks, (\d+) of them clear.*?stands beside her \(([-\d.]+) m\)", t)
    man = re.search(r"one of 30 \(a man\) comes back where he was saved \(([\d.None]+) m; first in the world at tick (\w+)", t)
    fails = re.findall(r"^FAIL (.{0,160})", t, re.M)
    print("%s %-10s HS=%-4s %-16s follower %s far %s walk %s man %s" % (
        os.path.basename(f)[:13], tree, hs.group(1) if hs else "unset", res.group(1) if res else "?",
        fol.groups() if fol else None, far.groups() if far else None, walk.groups() if walk else None,
        man.groups() if man else None))
    for x in fails:
        print("      FAIL " + x)
