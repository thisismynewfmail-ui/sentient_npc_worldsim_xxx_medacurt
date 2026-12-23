"""My own check of R-9's three conditions on docs/hollow.md: kinds table = SPECS keys; hold.k covers the poses; the modes."""
import re, sys
sys.path.insert(0, '.')
from sentient.hollow import kindspec as K
doc = open('docs/hollow.md', encoding='utf-8').read()
def table(after, stop='\n\n'):
    i = doc.index(after); j = doc.index('\n|', i); k = doc.index(stop, j)
    return [ln for ln in doc[j+1:k].split('\n') if ln.startswith('|')]
rows = table('### The device kinds (dev_*.py)', '\n\nThe gallery')
keys = [r.split('|')[1].strip() for r in rows[2:]]
print('kinds rows', len(keys), keys)
specs = list(K.SPECS)
print('SPECS', len(specs), specs)
print('missing', [k for k in specs if k not in keys], 'extra', [k for k in keys if k not in specs], 'dup', len(keys)-len(set(keys)))
hk = table('### `hold.k` kinds and poses')
hkeys = [r.split('|')[1].strip().strip('`') for r in hk[2:]]
print('hold.k', hkeys)
poses = set()
for k, s in K.SPECS.items():
    b = s.get('body') or {}
    p = b.get('pose', s.get('pose'))
    slots = s.get('slots')
    if s.get('holds', True) is False: continue
    for q in (p if isinstance(p, (list, tuple)) else [p]):
        if q: poses.add(q)
print('poses', sorted(poses), 'not covered', sorted(p for p in poses if p not in hkeys))
m = re.search(r'`hold\.m` \(mode\) drives.*?struggle: (.*?)\. Unknown', doc, re.S)
modes = [x.strip() for x in re.sub(r'\s+', ' ', m.group(1)).split(',')]
print('modes', len(modes), len(set(modes)))
