import json
C=[]
def c(l,**k): C.append(dict(label=l,**k))
B=dict(tgt=[0,.95,-.5],dist=2.9,az=.45,el=.14)
c('running close',**B)
c('broken from running close',st=dict(broken=1,on=False,sr=0,lock=1),**B)
c('broken wide',st=dict(broken=1,on=False,sr=0,lock=1))
c('off close',st=dict(on=False,sr=0,lock=1),**B)
c('pw0 close',pw=0,**B)
c('fouled running women close',day=1,st=dict(vlv=1,on=False,sr=0,lock=1),**B)
for d in (20,45,60,75,95):
    c('%d m night'%d,dist=d,el=.15); c('%d m day'%d,dist=d,el=.15,day=1)
json.dump(dict(cells=C,cols=4),open('/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-v-client/c5.json','w'))
