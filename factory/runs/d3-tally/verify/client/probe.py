import sys,tempfile,shutil,json
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-tally/verify/client"); import run
for k in sys.argv[1:]:
    t=tempfile.mkdtemp(); p=run.start("/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-tally-client",t,k); o,e=p.communicate(timeout=280)
    try:
        for a,b in json.loads(o.strip().splitlines()[-1])["probe"].items(): print(k,a,json.dumps(b)[:1500])
    except Exception: print(k,(e or o)[-1500:])
    shutil.rmtree(t)
