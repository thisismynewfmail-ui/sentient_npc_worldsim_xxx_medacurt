"""Every draft model (newest branch that has one) through run.py's `on / no power / off` check alone. Reads git, writes only its temporary folder."""
import json, os, re, shutil, subprocess, sys, tempfile, time
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit"; REPO = "/home/user/sentient_npc_worldsim_xxx_medacurt"
sys.path.insert(0, D + "/demo/client"); import run as R
KEYS = ("galley galvanic inmost lung stepmill throatway arbour orchard palate somnarium vigil yoke carillon carousel drover lavage shelfward tally bellows bloom orrery spinneret "
        "thorn censer consoler ganglion ignition murmur lattice lexicon mimic mindseye mirrorhands").split()
only = sys.argv[1:] or KEYS
git = lambda *a: subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True).stdout
refs = [l.split(" ") for l in git("for-each-ref", "--sort=-committerdate", "--format=%(refname:short) %(objectname:short) %(committerdate:format:%H:%M)", "refs/heads", "refs/remotes").splitlines()]
tmp = tempfile.mkdtemp(prefix="drafts_"); t0 = time.time()
try:
    p = R.start(R.PREVIEW, tmp, "demo"); p.communicate(timeout=200)          # (lays the copy out: the counting three, js/, data.json)
    src = open(tmp + "/check.mjs").read()
    for part in ("size", "run", "steady"):
        a = "out.%s = G(() => {" % part; assert a in src; src = src.replace(a, a + " return {};", 1)
    open(tmp + "/check.mjs", "w").write(src)
    for k in only:
        f, stub, got = tmp + "/js/hollow/kind_%s.js" % k, None, None
        for b in refs:
            if re.search(r"-%s($|[^a-z])" % k, b[0]):
                txt = git("show", "%s:web/js/hollow/kind_%s.js" % (b[1], k))
                if txt.count("\n") > 60 and "stubKind(" not in txt: got = (b, txt); break
        if not got: print("%-12s no model on a branch" % k); continue
        keep, three = {}, lambda t: t.replace("from 'three'", "from 'file://%s/three_counted.mjs'" % tmp)
        pf, pose = tmp + "/js/hollow/pose_%s.js" % k, git("show", "%s:web/js/hollow/pose_%s.js" % (got[0][1], k))
        for path, txt in ((f, got[1]), (pf, pose)):
            if txt: keep[path] = open(path).read() if os.path.exists(path) else None; open(path, "w").write(three(txt))
        q = subprocess.run([R.NODE, tmp + "/check.mjs", "file://" + tmp, k], capture_output=True, text=True, timeout=120)
        for path, txt in keep.items():
            if txt is None: os.remove(path)
            else: open(path, "w").write(txt)
        try: whole = json.loads(q.stdout.strip().splitlines()[-1]); o, w = whole["on"], whole.get("flow") or {}
        except Exception: print("%-12s %s does not run: %s" % (k, got[0][1], [l for l in (q.stderr or q.stdout).splitlines() if "Error" in l][:1])); continue
        if o.get("err"): print("%-12s %s ERR %s" % (k, got[0][1], o["err"][:200])); continue
        bad = (["absent `on` differs: %s" % o["absent"]] if o["absent"] and o["same"] else []) + ["%s: %s" % (n, " ".join(x)) for n, x in (("moves without power", o["dark"]["moves"]), ("shines without power", o["dark"]["lit"]),
              ("moves when off", o["off"]["moves"]), ("shines when off", o["off"]["lit"]), ("CURRENT RACES", w.get("bad") or ([w["err"][:120]] if w.get("err") else [])), ("POPS", w.get("pops") or []),
              ("ARM", ["%s %s" % (q, x) for q, x in (whole.get("arm") or {}).items() if q == "err" or x.get("junk") or x.get("hit") or (x.get("her") is not None and x["her"] < 0.4)])) if x]
        print("%-12s %s %s  %s" % (k, got[0][1], got[0][2], " | ".join(bad) if bad else "clean"), flush=True)
finally: shutil.rmtree(tmp, ignore_errors=True)
print("%.0f s" % (time.time() - t0))
