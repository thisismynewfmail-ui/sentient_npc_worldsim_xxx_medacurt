import re, sys, subprocess
for p in ('hollow.md','client.md','testing.md','README.md'):
    L = open('docs/'+p, encoding='utf-8').read().split('\n'); fence=False; block=[]; start=1; bad=[]
    def flush(s, b):
        t='\n'.join(b)
        if not t.strip(): return
        cells = t.split('\n') if t.lstrip().startswith('|') else re.split(r'\n(?=\s*(?:[*-]|\d+\.) )', t)
        ln = s
        for c in cells:
            if c.count('`') % 2: bad.append(('backticks', ln, c.strip()[:90]))
            nc = re.sub(r'`[^`]*`', '', c)
            if nc.count('**') % 2: bad.append(('bold', ln, c.strip()[:90]))
            for a, b2 in (('(', ')'), ('[', ']')):
                if nc.count(a) != nc.count(b2): bad.append((a+b2, ln, '%d/%d %s' % (nc.count(a), nc.count(b2), c.strip()[:70])))
            ln += c.count('\n') + 1
    for i, l in enumerate(L, 1):
        if l.startswith('```'): fence = not fence; flush(start, block); block=[]; start=i+1; continue
        if fence: continue
        if not l.strip(): flush(start, block); block=[]; start=i+1
        else:
            if not block: start=i
            block.append(l)
    flush(start, block)
    print('==', p, len(bad)); 
    for b in bad: print('  ', b)
