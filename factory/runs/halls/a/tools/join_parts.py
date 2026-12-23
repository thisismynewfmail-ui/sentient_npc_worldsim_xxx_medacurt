"""join_parts.py: stdin hollow/index.js with merge conflicts, stdout the file with both sides kept: the lines of both, and the one line `this.parts = [...]` with the names of both in order.
Anything else in a conflict that is not an added line: exit 1."""
import re, sys
s = sys.stdin.read()
def join(m):
    a, b = [x.split('\n')[:-1] for x in (m.group(1), m.group(2))]
    out = []
    for l in a + b:
        q = re.match(r"(\s*this\.parts = \[)(.*)(\]\.filter\(Boolean\);.*)$", l)
        if not q: out.append(l) if l not in out else None; continue
        i = next((i for i, o in enumerate(out) if 'this.parts = [' in o), None)
        if i is None: out.append(l); continue
        p = re.match(r"(\s*this\.parts = \[)(.*)(\]\.filter\(Boolean\);.*)$", out[i]); have = p.group(2).split(', ')
        new = q.group(2).split(', ')
        for k, n in enumerate(new):
            if n not in have: have.insert(have.index(new[k - 1]) + 1 if k else 0, n)
        out[i] = p.group(1) + ', '.join(have) + p.group(3)
    if any('=' in l and not re.match(r"\s*(import |this\.\w+ = this\._make|this\.parts = \[|//)", l) for l in out): sys.exit(1)
    return '\n'.join(out) + '\n'
s = re.sub(r"<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n", join, s, flags=re.S)
sys.exit(1) if '<<<<<<<' in s else sys.stdout.write(s)
