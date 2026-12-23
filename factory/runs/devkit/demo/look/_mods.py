"""Shared by check_pose.py and check_fit.py: the browser's modules copied out of a checkout as .mjs (three.js from its
web/lib), a pose module of your own laid over them, and Node run on a script beside them. Reads the checkout, never writes it."""
import json
import os
import re
import shutil
import subprocess
import sys

REPO = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"


def copy(repo, tmp, extra=()):
    """web/js (and hollow/) as .mjs in tmp; extra: files laid over hollow/ (pose_<key>.js, kind_<key>.js of a draft)."""
    three = os.path.join(repo, "web", "lib", "three.module.min.js")
    src = {}
    for sub in ("", "hollow"):
        d = os.path.join(repo, "web", "js", sub)
        for fn in os.listdir(d):
            if fn.endswith(".js"):
                src[(sub, fn)] = os.path.join(d, fn)
    for f in extra:
        src[("hollow", os.path.basename(f))] = f
    os.makedirs(os.path.join(tmp, "hollow"), exist_ok=True)
    for (sub, fn), path in src.items():
        with open(path, encoding="utf-8") as f:
            t = f.read()
        # (import '...', import ... from '...', export ... from '...': all three forms)
        t = re.sub(r"(from|import)\s+'((?:\.\.?/)+(?:hollow/)?[a-z_0-9]+)\.js'", r"\1 '\2.mjs'", t)
        t = t.replace("from 'three'", "from 'file://%s'" % three)
        with open(os.path.join(tmp, sub, fn[:-3] + ".mjs"), "w", encoding="utf-8") as f:
            f.write(t)
    return three


def run(tmp, three, script, cfg, timeout=600):
    """Node on `script` (a .mjs beside this file) in tmp, cfg as its CFG; its last line parsed as JSON, or None."""
    here = os.path.dirname(os.path.abspath(sys.modules[__name__].__file__))
    for name in (script, "_device.mjs"):
        with open(os.path.join(here, name), encoding="utf-8") as f:
            t = f.read().replace("/*CFG*/{}", json.dumps(cfg)).replace("import('three')", "import('file://%s')" % three)
        with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
            f.write(t)
    r = subprocess.run([shutil.which("node"), "--expose-gc", os.path.join(tmp, script)], capture_output=True, text=True, timeout=timeout, cwd=tmp)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        print("FAIL Node: " + (r.stderr.strip()[-2500:] or r.stdout.strip()[-2500:]))
        return None


def clothes(repo):
    """The server's clothes templates (a long skirt, a dress): what the skin painter draws them from."""
    sys.path.insert(0, repo)
    from sentient.items import clothing as C
    return C.client_templates()
