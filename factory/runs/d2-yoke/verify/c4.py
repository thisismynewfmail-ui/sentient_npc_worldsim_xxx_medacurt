import json
C=[]
base=dict(day=0,phase=.8,settle=200)
V=dict(front=dict(tgt=[0,.95,-.5],dist=2.9,az=.45,el=.14),back=dict(tgt=[0,1,.8],dist=3.4,az=2.7,el=.3))
for n,cfg in (('base',{}),('base again',{}),('cistern red',dict(cistern='#ff4040')),('Deep',dict(cistern='#4090a0')),('orbit red',dict(orbit='#ff4040')),('glow',dict(lk_hue='#ff4040')),('int0',dict(lk_light=0)),('vein',dict(lk_vein='#40ff40')),('membrane',dict(lk_membrane=1.0)),('haze',dict(lk_haze=1.0)),('spark',dict(lk_sparks=1.0))):
    for v,k in V.items(): C.append(dict(label=n+' '+v,cfg=cfg,**base,**k))
json.dump(dict(cells=C,cols=4),open('../c4.json','w'))
