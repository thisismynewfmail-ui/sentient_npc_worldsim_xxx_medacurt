"""only the swallow section, with an optional patch of the section's text: sw.py <worktree> [old=>new file]"""
import sys, os, json, runpy
root = sys.argv[1]; os.chdir(root); sys.path.insert(0, root + '/tests'); sys.path.insert(0, root)
import test_hollow_decks as T
j = T.RUN_JS
a = j.index("// ---------------------------------------------------------------- 1. deck culling")
b = j.index("// ---------------------------------------------------------------- 2b. the swallow")
c = j.index("// ---------------------------------------------------------------- 3. tanks, buds")
s = j[b:c]
if len(sys.argv) > 2:
    ns = {}
    exec(open(sys.argv[2]).read(), ns)
    s = ns['patch'](s)
T.RUN_JS = j[:a] + s + "\nconsole.log(JSON.stringify(out));\n"
def judge(res): print(json.dumps(res, indent=1))
T.judge = judge
T.main()
