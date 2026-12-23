import sys
T=sys.argv[1]; sys.path[:0]=[T+"/tests",T]
src=open(T+"/tests/test_hollow_safety.py").read()
a="            hits = [r for r in reached[n0:] if r[0] == kd]\n"
assert a in src
src=src.replace(a,a+"            if kd=='drover': print('DROVER hits',hits[:12],len(hits),'freed',[f for f in freed if f[0]==kd],'st diff',{k:(st0.get(k),dev['st'].get(k)) for k in set(st0)|set(dev['st']) if st0.get(k)!=dev['st'].get(k)},'occ',occ0,dev['occ'])\n")
sys.argv=[T+"/tests/test_hollow_safety.py","--unit"]
exec(compile(src,T+"/tests/test_hollow_safety.py","exec"),{"__name__":"__main__","__file__":T+"/tests/test_hollow_safety.py"})
