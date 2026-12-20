"""Run a JS probe against a repository's browser modules (web/js, web/js/hollow) in Node, three.js from its file.
usage: python3 -B harness.py <repo_root> <probe.mjs> [json_in]
The probe is copied in as run.mjs next to js/; it reads process.argv[2] (json_in path or '') and prints JSON last."""
import os, shutil, subprocess, sys, tempfile, json

def main():
    root, probe = sys.argv[1], sys.argv[2]
    jin = sys.argv[3] if len(sys.argv) > 3 else ''
    three = "file://" + os.path.join(root, "web", "lib", "three.module.min.js")
    tmp = tempfile.mkdtemp(prefix="wp26v_", dir=os.environ.get("TMPDIR"))
    try:
        for sub in ("", "hollow"):
            src = os.path.join(root, "web", "js", sub); dst = os.path.join(tmp, "js", sub)
            os.makedirs(dst, exist_ok=True)
            for fn in os.listdir(src):
                if fn.endswith(".js"):
                    txt = open(os.path.join(src, fn), encoding="utf-8").read()
                    open(os.path.join(dst, fn), "w", encoding="utf-8").write(txt.replace("from 'three'", "from '%s'" % three))
        open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
        txt = open(probe, encoding="utf-8").read().replace("import('three')", "import('%s')" % three)
        open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8").write(txt)
        if not jin:
            sys.path.insert(0, root)
            from sentient.items import clothing
            jin = os.path.join(tmp, "in.json")
            json.dump({"clothes": clothing.client_templates()}, open(jin, "w"))
        r = subprocess.run(["node", "--expose-gc", os.path.join(tmp, "run.mjs"), jin], capture_output=True, text=True, timeout=900, cwd=tmp)
        sys.stdout.write(r.stdout)
        if r.returncode != 0 or r.stderr.strip():
            sys.stderr.write(r.stderr[-6000:])
        return r.returncode
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    sys.exit(main())
