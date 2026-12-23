"""the pose steps of the figures kept in broken devices, per kind, with the device's distance and tier: still_diag.py <tree>"""
import os, shutil, sys, tempfile
tree=os.path.abspath(sys.argv[1]); HERE=os.path.dirname(os.path.abspath(__file__))
tmp=tempfile.mkdtemp(prefix='still_'); os.makedirs(tmp+'/web')
shutil.copytree(tree+'/web/js',tmp+'/web/js'); shutil.copytree(tree+'/tests',tmp+'/tests',ignore=shutil.ignore_patterns('__pycache__'))
for d in ('sentient','tools'): os.symlink(os.path.realpath(tree+'/'+d),tmp+'/'+d)
os.symlink(os.path.realpath(tree+'/web/lib'),tmp+'/web/lib')
p=tmp+'/tests/test_hollow_factory_client.py'; s=open(p,encoding='utf-8').read()
a="      r.still = KS.filter((k, i) => { const F = figs(k, 0)[0]; return !(F && F.n > n0[i] + 3); });\n"
assert s.count(a)==1
s=s.replace(a,"      r.still = KS.map((k, i) => { const F = figs(k, 0)[0], d = W.hub.devices.devAt(...W.at[k + ':0']); return k + ' steps ' + (F ? F.n - n0[i] : null) + ' at ' + (d ? d.dist.toFixed(1) + ' m, tier ' + d.tierN + ' shown ' + d.shown + ' see ' + d.see + ' seed ' + (d.seed & 3) + ' vis ' + !!d.vis + ' tile broken ' + !!(d.st && d.st.broken) + ' gBroken ' + d.gBroken + ' hid ' + W.hub.standins._hid.has(d.key) : null) + (F ? ' figdist ' + F.dist.toFixed(1) + ' block ' + F.block : ''); });\n")
open(p,'w',encoding='utf-8').write(s)
q=open(HERE+'/one.py',encoding='utf-8').read()
os.system('cd %s && PYTHONDONTWRITEBYTECODE=1 python3 -B %s %s all 2>&1 | grep "breathing" | cut -c1-4500' % (tmp, HERE+'/one.py', tmp))
shutil.rmtree(tmp,ignore_errors=True)
