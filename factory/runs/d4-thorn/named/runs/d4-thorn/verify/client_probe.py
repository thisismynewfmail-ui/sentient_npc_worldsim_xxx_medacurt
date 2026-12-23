import sys,os,json,tempfile,shutil,subprocess
L='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look'; sys.path.insert(0,L); import _mods
W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d4-thorn-client'
scr=sys.argv[1]; tmp=tempfile.mkdtemp(prefix='vthorn_')
three,key=_mods.draft(W,tmp,W+'/web/js/hollow/kind_thorn.js',W+'/web/js/hollow/pose_thorn.js')
cfg={"key":"thorn","slot":0,"clothes":_mods.clothes(W)}
for src,n in ((scr,'p.mjs'),(L+'/_device.mjs','_device.mjs')):
    t=open(src).read().replace("/*CFG*/{}",json.dumps(cfg)).replace("import('three')","import('file://%s')"%three).replace("from 'three'","from 'file://%s'"%three)
    open(os.path.join(tmp,n),'w').write(t)
r=subprocess.run(['node','--expose-gc',os.path.join(tmp,'p.mjs')],capture_output=True,text=True,cwd=tmp)
print(r.stderr[-2000:]); 
try:
    for x in json.loads(r.stdout.strip().splitlines()[-1]): print(json.dumps(x))
except Exception as e: print(r.stdout[-2000:],e)
shutil.rmtree(tmp)
