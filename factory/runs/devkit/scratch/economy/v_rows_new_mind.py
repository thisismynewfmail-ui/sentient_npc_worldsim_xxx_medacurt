"""Which rows - the handbook's demos and the builders' drafts - does the stricter row check (kindspec._mind since be08c17, 11:11 UTC)
refuse?  Rows only, read from their backup branches; nothing is registered."""
import subprocess, sys, types, re, os
TREE = os.environ["HOLLOW_TREE"]; sys.path[:0] = [TREE, TREE + "/tests"]
from sentient.hollow import kindspec as KS
REPO = "/home/user/sentient_npc_worldsim_xxx_medacurt"
refs = [l for l in subprocess.run(["git", "-C", REPO, "for-each-ref", "--format=%(refname)", "refs/remotes/origin"], capture_output=True, text=True).stdout.split() if re.search(r"wip/d[1-6]-[a-z]+$", l)]
ok, bad = [], []
for ref in refs:
    key = ref.rsplit("-", 1)[-1]
    r = subprocess.run(["git", "-C", REPO, "show", "%s:sentient/hollow/kspec/%s.py" % (ref, key)], capture_output=True, text=True)
    m = types.ModuleType("k"); m.__package__ = "sentient.hollow.kspec"
    try:
        exec(compile(r.stdout, key, "exec"), m.__dict__)
        KS._K(**dict(m.ROW)); ok.append(key)
    except Exception as e:
        bad.append((key, str(e)[:210]))
print("taken:", len(ok), " ".join(sorted(ok)))
for k, e in sorted(bad): print("refused:", k, "|", e)
