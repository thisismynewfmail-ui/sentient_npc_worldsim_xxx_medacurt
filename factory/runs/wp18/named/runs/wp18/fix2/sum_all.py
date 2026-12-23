import json, sys
t = open(sys.argv[1]).read(); line = [l for l in t.splitlines() if l.startswith('{')]
if not line: print(t[-3000:]); raise SystemExit
L = json.loads(line[0])['live']
if isinstance(L, dict): print(L); raise SystemExit
for r in L:
    worst = {}
    for p, q in r['M'].items():
        ph = p.split()[0]
        if ph not in worst or q[0] > worst[ph][0]: worst[ph] = q + [p.split()[1]]
    bad = any(q[2] for q in r['M'].values())
    print('%s %-8s %s stand %-12s %-7s %s %s' % ('**' if bad else '  ', r['k'], r['tag'], r['stand'], r['mode'], '  '.join('%s %5.2f px %s x%d (%s m)' % (p, q[0], q[1], q[2], q[3]) for p, q in worst.items()), r['errs'] or ''))
