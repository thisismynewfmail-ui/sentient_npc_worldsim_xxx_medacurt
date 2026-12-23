"""Repair tool: the union of every measured map, both sides folded together: for each |x| column and height, the deepest z of her."""
import json, glob, sys
O='/tmp/claude-0/s/700943689241/scratchpad/factory/out/v1img/repair/'
NX,NY,X0,G=81,116,-0.8,0.02
U=[-9999]*(NX*NY); L=['']*(NX*NY); rows=0
for p in sorted(glob.glob(O+'*.json')):
    d=json.load(open(p))
    if 'figs' in d:
        for f in d['figs']:
            r=f['r']
            for k,v in zip(r[0::2],r[1::2]):
                if v>U[k]: U[k]=v; L[k]=f['label']
    elif 'EC' in d:
        for cat,a in d['EC'].items():
            for k,v in enumerate(a):
                v=round(v*1000)
                if v>U[k]: U[k]=v; L[k]=cat
json.dump({'U':U,'L':L},open(O+'union.txt','w'))
f=lambda x,y:max(U[y*NX+40+x],U[y*NX+40-x])
print('  y\\x '+' '.join('%4d'%(2*x) for x in range(0,41,2)))
for y in range(108,14,-2): print('%5.2f '%(y*G)+' '.join('%4s'%('.' if f(x,y)<-900 else f(x,y)//10) for x in range(0,41,2)))
