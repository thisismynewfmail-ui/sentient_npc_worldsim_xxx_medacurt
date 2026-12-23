import re, sys
log = open(sys.argv[1], encoding='utf-8').read(); doc = open(sys.argv[2], encoding='utf-8').read()
ln = [l for l in log.split('\n') if 'vertex counts (full / far' in l][0]
got = {}
for m in re.finditer(r'(\S+) (\d+)/(\d+)', ln): got[m.group(1)] = (int(m.group(2)), int(m.group(3)))
i = doc.index('| part | full / far |'); j = doc.index('\n\n', i)
tab = doc[i:j]
pairs = [(int(a), int(b)) for a, b in re.findall(r'(\d+) / (\d+)', tab)]
print(len(got), 'printed;', len(pairs), 'pairs in the table')
print('in the table, not printed:', sorted(set(pairs) - set(got.values())))
miss = {k: v for k, v in got.items() if v not in pairs}
print('printed, not in the table:', miss)
