import os, sys
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import walk as W
from sentient.world import blocks as B
seen=set()
for size,doc in (("large","transport"),("small","labor")):
    plan=G2.build_hive2(1234,doc,size)
    cells=G2.overlay(plan,present=(lambda s: not s["id"].startswith("grow:")),standins=True)
    w=W.World(plan["grid"],plan["columns"],plan["y_max"],overlay=cells)
    def ch(x,y,z):
        b=w.get(x,y,z)
        if b is None: return '?'
        if not b: return '.'
        n=B.BLOCKS[b]['name'] if isinstance(B.BLOCKS[b],dict) else str(b)
        return {'hollow_socket':'S','hollow_bars':'B','hollow_deck':'D'}.get(n, 'T' if n.startswith('hdev') else '#')
    al=[a["spec"] for a in plan["alcoves"] if a.get("spec") and a["spec"].get("kind")=="throatway"]
    for d in [d for d in plan["devices"] if d["kind"]=="throatway"]+al:
        if (size=="small") and d['var'] in seen: continue
        seen.add(d['var'])
        a,f=d['a'],d['f']; dx,dz={0:(0,-1),1:(1,0),2:(0,1),3:(-1,0)}[f]
        # local: -z = facing; +x right = facing rotated clockwise
        rx,rz=-dz,dx
        s=d['stand']; sx,sz=s[0]-a[0],s[2]-a[2]
        print(size,d['var'],'a',a,'f',f,'stand local x %d z %d'%(sx*rx+sz*rz,-(sx*dx+sz*dz)),'fp',d.get('fp'))
        for y in (3,2,1,0,-1):
            print('  y%+d '%y,'  '.join(''.join(ch(a[0]+rx*lx-dx*lz,a[1]+y,a[2]+rz*lx-dz*lz) for lx in range(-3,4)) for lz in range(-3,4)))
print('rows: groups lz=-3 (front) .. +3 (behind), in each group lx=-3..3')
