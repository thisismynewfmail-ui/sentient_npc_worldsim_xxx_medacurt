p = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/06_look.md"
s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)
rep("(4) one small picture (5.1), look, change, again; (5) all sheets once,",
    "(4) `sketch.py`: nine views of it in seconds WITHOUT a browser (5.1); look, change, again, ten times if you like; (5) one small sheet, then all sheets once,")
rep("""1. `check_pose.py`, `check_fit.py` (seconds). 2. Your kind in Node:""", """0. **`sketch.py`** (4 s of CPU, no browser, no hrun; drafts welcome): your real device, moving parts and all, round real women, drawn by a small rasteriser in Node with the true base colours and plain light:

       cd $DK/demo/look && PYTHONDONTWRITEBYTECODE=1 python3 -B sketch.py $W/web/js/hollow/kind_<key>.js $W/web/js/hollow/pose_<key>.js --repo $W --out $F/runs/<id>/sk.png [--size 480x360] [--mode struggle:1] [--occ 3] [--empty]

   Cells: 1 `view` by day, 2 by night, 3 the other side, 4 her right side, 5 behind, 6 above, 7 the very pixels of 30 m by night (x4), 8 the value map (its shares are printed: 6.3), 9 `detail` with `demo.st2`. Read it with the Read tool. Settle silhouette, mass, values, joints and fit HERE; three browser slots serve everybody.
1. `check_pose.py`, `check_fit.py` (seconds). 2. Your kind in Node:""")
rep("3. One small sheet: `cd $W &&", "3. One small sheet, for what the sketch cannot show (shader surface, glows, membranes, glass, the night, stand-ins): `cd $W &&")
open(p, "w", encoding="utf-8").write(s)
print(len(s.splitlines()), "lines", len(s), "chars")
