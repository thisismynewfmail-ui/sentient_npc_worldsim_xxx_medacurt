"""rp1_judge.py [commit]: the first verdict's client findings, judged on the Thorn's client files of a commit (default: the worktree).
The boughs do what st.bough says (wait, tap, miss, are drawn home when skipped, latched, pinned, dark), the line goes round her arm, the
tips and the dust show st.ch, the wheel st.vi, the galls and the back are joined to the tree, the hands reach their rests."""
import json, os, re, shutil, subprocess, sys, tempfile
W = '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn'; V = os.path.dirname(os.path.abspath(__file__))
L = '/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look'; sys.path.insert(0, L); import _mods
d = tempfile.mkdtemp(prefix='rp1_'); f = []
def git(p):
    return subprocess.run(['git', '-C', W, 'show', sys.argv[1] + ':' + p], capture_output=True, text=True, check=True).stdout if len(sys.argv) > 1 else open(W + '/' + p).read()
for n in ('kind_thorn.js', 'pose_thorn.js'):
    open(d + '/' + n, 'w').write(git('web/js/hollow/' + n))
def probe(name):
    t = tempfile.mkdtemp(prefix='rp1t_')
    three, _ = _mods.draft(W, t, d + '/kind_thorn.js', d + '/pose_thorn.js'); cfg = {"key": "thorn", "slot": 0, "clothes": _mods.clothes(W)}
    for src, n in ((V + '/' + name, 'p.mjs'), (L + '/_device.mjs', '_device.mjs')):
        s = open(src).read().replace("/*CFG*/{}", json.dumps(cfg)).replace("import('three')", "import('file://%s')" % three).replace("from 'three'", "from 'file://%s'" % three)
        open(os.path.join(t, n), 'w').write(s)
    r = subprocess.run(['node', '--expose-gc', t + '/p.mjs'], capture_output=True, text=True, cwd=t); shutil.rmtree(t)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: print('FAIL', name, 'broke:', r.stderr[-300:]); f.append(name); return []
def ck(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok: f.append(what)
cm = lambda s: float(s.split()[0])
for x in probe('rp1_probe.mjs'):
    if str(x[0]).startswith('line:'): ck(max(x[1].values(), default=0) <= 1.01, 'the line, 27 women and moods: deepest in her %s cm' % x[1])
    elif isinstance(x[0], float) or isinstance(x[0], int): ck(min(map(cm, x[4])) >= 3 and max(map(cm, x[6])) <= 1.5 and x[8] < 0, '%s %s: waits %s off, taps %s, home again' % (x[0], x[1], x[4], x[6]))
    elif x[1] == 'at 5 s': ck(x[2] > 3 and x[4] < 0, '%s: on their way (%s), drawn home (%s)' % (x[0], x[2], x[4]))
    elif x[0] == 'missed': ck(min(map(cm, x[1])) > 10 and x[3] == 1, 'missed: the tips %s from her, the drop falls' % x[1])
    elif x[0].startswith('tip'): ck(x[1] != x[2] and 0.4 < x[4] < 0.6, 'tips clear at 0 charges, amber at 2; dust %s' % x[4])
    elif x[0].startswith('vials'): ck(all(a == b for a, b in x[1]), 'the wheel holds st.vi: %s' % x[1])
for x in probe('client_probe3.mjs'):
    if x[0] == 'gall': ck(max(g[0] for g in x[3]) <= 0.6, 'galls at %s: gaps %s' % (x[1], x[3]))
    if x[0] == 'pad part': ck(x[7] <= 2.01, 'back part %s: %s cm from the next' % (x[1], x[7]))
r = subprocess.run([sys.executable, '-B', L + '/check_pose.py', d + '/pose_thorn.js', '--repo', W], capture_output=True, text=True)
ck(r.returncode == 0, 'check_pose ' + '; '.join(l for l in r.stdout.splitlines() if l.startswith('FAIL')))
shutil.rmtree(d); print(len(f), 'failed'); sys.exit(bool(f))
