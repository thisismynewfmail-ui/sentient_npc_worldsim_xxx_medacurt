import sys, tempfile, json, shutil
import _mods
repo = sys.argv[1]; tmp = tempfile.mkdtemp()
three, key = _mods.draft(repo, tmp, "mirrorhands")
r = _mods.run(tmp, three, "probe.mjs", {"key": key, "slot": 0, "clothes": _mods.clothes(repo)})
shutil.rmtree(tmp)
if r:
    print("pad top", r["padTop"], "her lowest", r["under"])
    for x in r["rows"]: print(x)
    print(json.dumps(r["power"], indent=0)); print(r["errors"])
