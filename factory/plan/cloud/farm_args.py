#!/usr/bin/env python3
"""farm_args.py <package id> - prints the Workflow args of one device package for a helper machine (fp_packages.js), with this machine's own session URL."""
import json, os, sys
F = '/tmp/claude-0/s/700943689241/scratchpad/factory'
if os.environ.get('S'): F = os.environ['S'] + '/factory'
pid = sys.argv[1]
if os.path.exists(f'{F}/runs/launch/pkg_{pid}.json'):        # a coordinator's package (ways2, kitp ...): its launch file is complete but for the session
    a = json.load(open(f'{F}/runs/launch/pkg_{pid}.json')); s = open(f'{F}/farm_session.txt').read().strip()
    assert s.startswith('https://claude.ai/code/session_'), 'write your session URL into farm_session.txt first'
    a['session'] = s; print(json.dumps(a)); sys.exit(0)
key = pid.split('-', 1)[1]
a = json.load(open(f'{F}/runs/launch/dev_{key}.json'))
p = a['packages'][0]; assert p['id'] == pid
p['resume'] = True
p['extra'] = f"EARLY START: read {F}/runs/devkit/EARLY_START.md right after the coordinator notes. You work on a helper machine of the build farm: {F}/plan/cloud/REMOTE.md says how it keeps in step (its loop moves factory-next and the handbook; the branch fp/<other package> is always the newest pushed one)."
s = open(f'{F}/farm_session.txt').read().strip()
assert s.startswith('https://claude.ai/code/session_'), 'write your session URL into farm_session.txt first'
print(json.dumps({'base': 'factory-next', 'session': s, 'packages': [p]}))
