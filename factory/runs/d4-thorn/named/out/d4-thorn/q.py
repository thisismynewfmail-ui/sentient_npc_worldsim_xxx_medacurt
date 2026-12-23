# the client gate without the heap run: quick
import sys, json, tempfile, shutil, importlib.util
F='/tmp/claude-0/s/700943689241/scratchpad/factory'; W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn'
s=importlib.util.spec_from_file_location('r',F+'/runs/devkit/demo/client/run.py'); r=importlib.util.module_from_spec(s); s.loader.exec_module(r)
t=tempfile.mkdtemp(prefix='thornq_')
try:
    so,se=r.start(W,t,'thorn').communicate(timeout=200)
    try: a=json.loads(so.strip().splitlines()[-1])
    except Exception: print((se or so)[-1800:]); raise SystemExit
    if a.get('err'): print('ERR',a['err'][:1500]); raise SystemExit
    try: r.judge(a,{'alloc':{'heapPerFrame':0},'frameMs':{'thorn':0}},'thorn')
    except Exception as e: print('judge',repr(e)); print(json.dumps(a)[:3000])
finally: shutil.rmtree(t,ignore_errors=True)
