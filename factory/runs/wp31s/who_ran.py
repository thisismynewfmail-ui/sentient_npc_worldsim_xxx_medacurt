"""Every finished run of a suite, by any package, on a tree that holds the 33 stubs: newest last.
    python3 -B who_ran.py [since HHMMSS] suite ..."""
import glob, os, re, sys
since = sys.argv[1]
R = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs"
for suite in sys.argv[2:]:
    rows = []
    for f in glob.glob(R + "/*/logs/*_%s.log" % suite):
        b = os.path.basename(f)
        if b[:6] < since or os.path.getmtime(f) < 1798010000 - 86400 * 30:
            continue
        txt = open(f, encoding="utf-8", errors="replace").read()
        m = re.search(r"^# cwd (\S+)", txt, re.M)
        cwd = m.group(1) if m else "?"
        stub = os.path.exists(cwd + "/sentient/hollow/kspec/carousel.py")
        rc = re.search(r"^# rc=(\d+)\s+(\d+)s", txt, re.M)
        st = re.search(r"^# start (\S+)", txt, re.M)
        fails = [ln for ln in txt.split("\n") if ln.startswith("FAIL")]
        import datetime
        day = datetime.datetime.utcfromtimestamp(os.path.getmtime(f)).strftime("%m-%d")
        if day != "12-23":
            continue
        rows.append((b[:6], f.split("/runs/")[1].split("/")[0], os.path.basename(cwd), "stubs" if stub else "-", "rc=%s %ss" % rc.groups() if rc else "not finished", fails))
    print("=== %s" % suite)
    for r in sorted(rows):
        print("  %s %-10s %-14s %-5s %s%s" % (r[0], r[1], r[2], r[3], r[4], "".join("\n        " + x[:230] for x in r[5][:5])))
