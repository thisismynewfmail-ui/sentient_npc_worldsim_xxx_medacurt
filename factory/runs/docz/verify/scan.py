"""The words suite's own document scan over all four pages: every hit, marked + when its line is new or changed."""
import os, sys, subprocess, re
root = os.path.abspath(sys.argv[1]); sys.path.insert(0, root); sys.path.insert(0, os.path.join(root, 'tests'))
sys.dont_write_bytecode = True
import test_hollow_words as W
def added(p):
    out = subprocess.run(['git', '-C', root, 'diff', '-U0', 'factory..HEAD', '--', p], capture_output=True, text=True).stdout
    s = set()
    for m in re.finditer(r'^@@ -\S+ \+(\d+)(?:,(\d+))? @@', out, re.M):
        a, n = int(m.group(1)), int(m.group(2) or 1); s.update(range(a, a + n))
    return s
for p in ('docs/client.md', 'docs/testing.md', 'docs/README.md', 'docs/hollow.md'):
    text = open(os.path.join(root, p), encoding='utf-8').read()
    src = W.Source(root, p)
    hits = W.scan_doc(src); add = added(p); L = text.split('\n')
    print('==', p, len(hits), 'hits,', len(add), 'new lines')
    if p == 'docs/hollow.md': continue
    for off, name, word in hits:
        ln = src.line_of(off)
        print('  ', '+' if ln in add else ' ', ln, name, repr(word), '...', text[max(0, off-60):off+60].replace('\n', ' '))
