"""The package's suite with only some of its Node runs (for working on one section): one.py <root> <modes, comma separated>
The checks that need a run left out fail or say so; look at the ones of the runs asked for."""
import os, sys
root, modes = os.path.abspath(sys.argv[1]), tuple(sys.argv[2].split(","))
path = os.path.join(root, "tests", "test_hollow_factory_client.py")
src = open(path, encoding="utf-8").read()
def rep(a, b):
    global src
    assert src.count(a) == 1, a
    src = src.replace(a, b)
rep('for mode in ("all", "heap", "people")}', 'for mode in %r}' % (modes,))
rep('res["heap"] = outs["heap"].get("steady")', 'res["heap"] = outs.get("heap", {"steady": {"err": "left out"}}).get("steady")')
rep('res["people"] = outs["people"]', 'res["people"] = outs.get("people", {"memoryReal": {"err": "left out"}, "memoryLive": {"err": "left out"}, "cradleReal": {"err": "left out"}})')
sys.argv = [path]
exec(compile(src, path, "exec"), {"__name__": "__main__", "__file__": path})
