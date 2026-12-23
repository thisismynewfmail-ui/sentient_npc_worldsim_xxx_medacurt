import sys, tempfile, json, shutil, _mods
repo, script = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp(prefix="v_")
h = repo + "/web/js/hollow/"
three, key = _mods.draft(repo, tmp, h + "kind_drover.js", h + "pose_drover.js")
r = _mods.run(tmp, three, script, {"key": key, "slot": 0, "all": True, "modes": [["walk", 0, 0]], "heights": [1.67], "clothes": _mods.clothes(repo)})
print(json.dumps(r, indent=None)); shutil.rmtree(tmp)
