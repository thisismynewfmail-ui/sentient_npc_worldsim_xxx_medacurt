"""Shared by check_pose.py, check_fit.py and sketch.py: the browser's modules copied out of a checkout as .mjs (three.js from its
web/lib), a pose module of your own laid over them, and Node run on a script beside them. Reads the checkout, never writes it."""
import json
import os
import re
import shutil
import subprocess
import sys

REPO = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"


def subs(repo):
    """Every folder under web/js (main keeps adding some)."""
    d = os.path.join(repo, "web", "js")
    return sorted(x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x)))


def copy(repo, tmp, extra=()):
    """web/js (and hollow/) as .mjs in tmp; extra: files laid over hollow/ (pose_<key>.js, kind_<key>.js of a draft)."""
    three = os.path.join(repo, "web", "lib", "three.module.min.js")
    src = {}
    for sub in [""] + subs(repo):
        d = os.path.join(repo, "web", "js", sub)
        for fn in os.listdir(d):
            if fn.endswith(".js"):
                src[(sub, fn)] = os.path.join(d, fn)
    for f in extra:
        src[("hollow", os.path.basename(f))] = f
    for sub in subs(repo):
        os.makedirs(os.path.join(tmp, sub), exist_ok=True)
    for (sub, fn), path in src.items():
        with open(path, encoding="utf-8") as f:
            t = f.read()
        # (import '...', import ... from '...', export ... from '...': all three forms)
        t = re.sub(r"(from|import)\s+'((?:\.\.?/)+(?:[a-z_0-9]+/)?[a-zA-Z_0-9]+)\.js'", r"\1 '\2.mjs'", t)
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


def edit(path, fn):
    s = open(path, encoding="utf-8").read()
    n = fn(s)
    assert n != s, "nothing changed in " + path
    open(path, "w", encoding="utf-8").write(n)


def draft(repo, tmp, kind, pose=None):
    """The checkout's modules in tmp with a draft kind (and pose) laid over them and registered; (three.js, the kind's key)."""
    key = re.sub(r"^kind_|\.js$", "", os.path.basename(kind))
    three = copy(repo, tmp, [f for f in (kind if kind.endswith(".js") else None, pose) if f])
    hol = os.path.join(tmp, "hollow")
    aggs = [os.path.join(hol, "kinds_%s.mjs" % x) for x in ("fold", "works", "engine", "every")]
    if kind.endswith(".js") and not any("kind_%s.mjs" % key in re.sub(r"//.*", "", open(p, encoding="utf-8").read()) for p in aggs):
        edit(aggs[0], lambda s: "import * as __k from './kind_%s.mjs';\n" % key + ("collect({ %s: __k, " % key).join(s.rsplit("collect({", 1)))
    if pose:
        nm, p = os.path.basename(pose)[:-3], os.path.join(hol, "poses_all.mjs")
        if nm not in re.sub(r"//.*", "", open(p, encoding="utf-8").read()):
            edit(p, lambda s: s + "\nimport './%s.mjs';\n" % nm)
    # (her boxes and her skirts' rings kept on her geometry, in the copy: person.js itself does not need them)
    edit(os.path.join(tmp, "person.mjs"), lambda s: s.replace("  box(c, s, F, opts = {}) {", "  box(c, s, F, opts = {}) {\n    (this.boxes || (this.boxes = [])).push({ c: c.slice(), s: s.slice(), rot: opts.rot ? opts.rot.slice() : null });", 1)
         .replace("    g.computeBoundingSphere();\n    return g;", "    g.computeBoundingSphere(); g.userData.boxes = this.boxes;\n    return g;", 1)
         .replace("    const P = this.pos, N = this.nor;\n", "    const P = this.pos, N = this.nor; this.rings = rings;\n", 1))
    src = open(os.path.join(tmp, "person.mjs"), encoding="utf-8").read()
    assert all(x in src for x in ("this.boxes = []", "g.userData.boxes", "this.rings = rings")), "person.js changed: the three replacements above no longer fit"
    return three, key
