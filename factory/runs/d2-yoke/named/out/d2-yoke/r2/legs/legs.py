import sys,tempfile,shutil,re; sys.path.insert(0,sys.path[0]); import _mods
repo,own,carry=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); allg='all' in sys.argv
rest=float(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4]!='all' else own*.7
pose=open(repo+'/web/js/hollow/pose_yoke.js').read()
if own: pose=re.sub(r'own: [\d.]+, carry: [\d.]+, rest: [\d.]+','own: %g, carry: %g, rest: %g'%(own,carry,rest),pose); pose=re.sub(r'const LOW = [\d.]+','const LOW = %g'%carry,pose)
tmp=tempfile.mkdtemp(); p=tmp+'/pose_yoke.js'; open(p,'w').write(pose)
three,key=_mods.draft(repo,tmp,repo+'/web/js/hollow/kind_yoke.js',p); C=_mods.clothes(repo)
g=[[k.split(':')[-1],s] for s in ('outer_bottom','outer_top','jacket') for k in C if C[k].get('slot')==s] if allg else [['long_skirt','outer_bottom'],['work_dress','outer_top'],['pencil_skirt','outer_bottom'],['robe','outer_top']]
r=_mods.run(tmp,three,'legs.mjs',{'key':key,'slot':0,'clothes':C,'garments':g,'heights':[1.5,1.67,1.92],'modes':[['work',0],['work',1],['endure',0],['defiant',0]]}); shutil.rmtree(tmp)
print(r['errors'][:2]); by={}
for k,v in r['res'].items():
    n,h,m=k.split(); a=by.setdefault(n,{}).setdefault(m,[-9,-9,'']); 
    if v[0]>a[0]: a[0]=v[0]
    if v[1]>a[1]: a[1]=v[1]; a[2]=v[2]
for n,x in by.items(): print('%-22s'%n,'  '.join('%s %.2f/%.2f'%(m,v[0],v[1]) for m,v in x.items()), x['work1'][2])
